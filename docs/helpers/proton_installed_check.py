"""Check the installed XGW web panel without sending configuration commands."""

import argparse
import json
import os
import re
import subprocess
from contextlib import closing
from pathlib import Path

from playwright.sync_api import Error, expect, sync_playwright


TIMEOUT_MS = 15_000
PALETTES = {"light": "#f5f4f2", "dark": "#16141c"}


class CheckFailed(ValueError):
    pass


def require(condition, stage):
    if not condition:
        raise CheckFailed(stage)


def login_ticket():
    result = subprocess.run(
        ["sudo", "-n", "/usr/local/bin/xgw", "panel", "--gui-login"],
        capture_output=True, check=True, timeout=20,
    )
    data = json.loads(result.stdout)
    require(isinstance(data, dict), "ticket_shape")
    port, code = data.get("port"), data.get("code")
    require(type(port) is int and 0 < port < 65536, "ticket_port")
    require(isinstance(code, str) and re.fullmatch(r"[A-Za-z0-9_-]{16,128}", code),
            "ticket_format")
    return f"http://127.0.0.1:{port}", code


def goto(page, url):
    reply = page.goto(url, wait_until="domcontentloaded", timeout=TIMEOUT_MS)
    require(reply is not None and reply.status == 200 and page.url == url, "html")


def require_theme(page, theme):
    expect(page.locator("html")).to_have_css("color-scheme", theme)
    color = page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()")
    require(color == PALETTES[theme], "theme_palette")


def check_page(page, base, path, api_path, ready):
    with page.expect_response(
        lambda reply: reply.url == base + api_path and reply.request.method == "GET",
        timeout=TIMEOUT_MS,
    ) as pending:
        goto(page, base + path)
    require(pending.value.status == 200, "api_status")
    status = page.locator(ready)
    expect(status).to_be_visible()
    expect(status).not_to_have_text(re.compile(r"^\s*(?:Загрузка…)?\s*$"))


def check_theme(browser, theme, source):
    with closing(browser.new_context(color_scheme=theme, service_workers="block")) as context:
        base, code = login_ticket()
        writes, errors = [], []

        def read_only(route):
            request = route.request
            if request.method not in ("GET", "HEAD"):
                writes.append(request.method)
                route.abort()
            elif request.url.startswith(base + "/"):
                route.continue_()
            else:
                route.abort()

        context.route("**/*", read_only)
        page = context.new_page()
        page.set_default_timeout(TIMEOUT_MS)
        page.on("pageerror", lambda _: errors.append(True))
        goto(page, base + "/")
        expect(page.locator(".login-card")).to_be_visible()
        require_theme(page, theme)
        print(f"WEB_LOGIN_{theme.upper()}=PASS", flush=True)

        response = context.request.get(f"{base}/?login={code}", max_redirects=0, timeout=TIMEOUT_MS)
        require(response.status == 303 and response.headers.get("location") == "/", "login_exchange")
        response.dispose()
        for asset in ("app.css", "zapret2.css"):
            response = context.request.get(f"{base}/{asset}", max_redirects=0, timeout=TIMEOUT_MS)
            require(response.status == 200 and response.body() == (source / asset).read_bytes(), "asset")
            response.dispose()

        check_page(page, base, "/", "/api/state", "#power-title")
        expect(page.locator("#banner")).to_be_hidden()
        require_theme(page, theme)
        print(f"WEB_STATE_{theme.upper()}=PASS", flush=True)

        check_page(page, base, "/zapret2", "/api/zapret2/overview", "#state")
        expect(page.locator("#retry-overview")).to_be_hidden()
        require_theme(page, theme)
        other = "light" if theme == "dark" else "dark"
        page.locator("#theme").select_option(other)
        require_theme(page, other)
        page.locator("#theme").select_option("system")
        require_theme(page, theme)
        require(not writes and not errors, "browser_events")
        print(f"WEB_ZAPRET2_{theme.upper()}=PASS", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="pinned release src/xgw/ui directory")
    args = parser.parse_args()
    phase = "BROWSER"
    try:
        require(os.geteuid() != 0, "user_session")
        with sync_playwright() as playwright:
            with closing(playwright.firefox.launch()) as browser:
                for theme in PALETTES:
                    phase = theme.upper()
                    check_theme(browser, theme, args.source)
    except CheckFailed as exc:
        print(f"WEB_INSTALLED=FAIL PHASE={phase} CHECK={exc}", flush=True)
        return 1
    except (AssertionError, Error, OSError, ValueError, subprocess.SubprocessError):
        # Exceptions can contain a login URL or live data from the panel.
        print(f"WEB_INSTALLED=FAIL PHASE={phase}", flush=True)
        return 1
    print("WEB_INSTALLED=PASS", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
