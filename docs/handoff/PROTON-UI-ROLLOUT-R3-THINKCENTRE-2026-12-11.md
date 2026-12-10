# ThinkCentre · интерфейс Proton · подписи и визуальная проверка

На `0d6a39f0` прошли 345 уникальных автоматических проверок, включая WEB 264/264. Отрисовка главного окна подтверждена в двух темах и с системным заголовком. При ширине окна около 1000 px в отчёте заметили обрезанные подписи «Выбрать сервер» и «Автовыбор XGW». Браузер и интерактивные сценарии остались открытыми. [Отчёт второго прогона](https://github.com/1521572-lang/xgw/blob/7033d31621277ef4792fd2d1652193af17f645a2/docs/reports/2026-12-10T2051Z_proton-ui-rollout-r2.md)

В кандидате кнопки перенесены в отдельные строки. Проверка геометрии использует ширину окна 1000 px и ширину боковой панели 200 и 280 px. Расширенный тест Qt открывает все семь встроенных разделов, проверяет компактную рейку на 720 px, возврат к карте и Escape.

| Поле | Закреплённое значение |
|---|---|
| ID | `proton-ui-rollout-r3-2026-12-11-d7a6c071` |
| Кандидат | `d7a6c07129da375c8a7202b927a72c8a30e3cb2b` |
| Родитель и предок бандла | `d25e7d9bf35f1d1f7f4ff1ed249390c552519d39` |
| Ветка бандла | `refs/heads/test/proton-ui-rollout-r3-20261211` |
| SHA-256 бандла | `383777dcf283e0c6592bf976b867519599ed4ba59aaa643840e000e8cb652f6e` |

## A. Стенд и закрепление

Используйте обычного пользователя в одноразовой VM Ubuntu 24.04 amd64, абсолютный `TEST_PY` с pytest, PyQt6, QtSvg и полный `TASK_SHA` коммита публикации карточки. Для графических этапов подготовьте `xvfb-run` с xauth и XCB Qt, а для браузера задайте абсолютный `BROWSER_PY` с установленным Playwright и его Firefox. Если нужно подготовить браузер, выполните `"$BROWSER_PY" -m playwright install --with-deps firefox` в госте до прогона. Для архива нужны штатные сборочные пакеты. [Зависимости сборки](https://github.com/1521572-lang/xgw/blob/d7a6c07129da375c8a7202b927a72c8a30e3cb2b/packaging/README.md) · [Установка браузеров Playwright](https://playwright.dev/python/docs/browsers#install-browsers)

~~~bash
#!/usr/bin/env bash
set -euo pipefail
umask 077
. /etc/os-release
test "$ID" = ubuntu
test "$VERSION_ID" = 24.04
test "$(uname -m)" = x86_64
systemd-detect-virt --vm --quiet
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
parent=d25e7d9bf35f1d1f7f4ff1ed249390c552519d39
candidate=d7a6c07129da375c8a7202b927a72c8a30e3cb2b
ref=refs/heads/test/proton-ui-rollout-r3-20261211
card=docs/handoff/PROTON-UI-ROLLOUT-R3-THINKCENTRE-2026-12-11.md
artifact=docs/handoff/artifacts/xgw-proton-ui-rollout-r3.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-proton-ui-rollout-r3.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 383777dcf283e0c6592bf976b867519599ed4ba59aaa643840e000e8cb652f6e \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -c http.version=HTTP/1.1 -C "$work/git" fetch --depth=1 --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Автопроверка и архив

Выполните сразу после закрепления. FOCUSED повторяется в DESKTOP. При подсчёте уникальных тестов учтите и повторы в X11_DESKTOP.

~~~bash
export PYTHONPATH="$PWD/src:$PWD"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    timeout -k 5s "$limit" "$@" >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
suite() {
    local label=$1 limit=$2
    shift 2
    phase "$label" "$limit" env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN \
        XGW_ROOT="$work/root-$label" QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 \
        "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs --tb=short \
        --basetemp "$work/$label" --junitxml="$work/$label.xml" "$@"
}
phase QT_DEPS 30s "$TEST_PY" -B -c 'from PyQt6 import QtCore, QtSvg, QtWidgets; print(QtCore.QT_VERSION_STR)'
phase LINT 90s ruff check \
    src/xgw/gui/theme.py vpn_ui/theme/qss_builder.py \
    vpn_ui/xgw/panels.py vpn_ui/xgw/sidebar.py vpn_ui/xgw/tools_window.py vpn_ui/xgw/window.py \
    tests/test_vpn_ui_window.py
suite FOCUSED 120s tests/test_vpn_ui_window.py \
    -k 'test_embedded_sections or test_sidebar_action_labels'
suite DESKTOP 480s tests/test_vpn_ui_window.py tests/test_vpn_ui_sidebar.py \
    tests/test_vpn_ui_map_visibility.py tests/test_gui_qt.py
suite WEB 600s tests/test_panel.py tests/test_zapret2_panel.py
suite PACKAGE 300s tests/test_build_release.py
phase ARCHIVE 600s "$TEST_PY" -B packaging/build_release.py --output "$work/dist"
if [[ -d "$work/dist" ]]; then
    (cd "$work/dist" && phase SHA256 90s sha256sum --strict -c -- ./*.tar.gz.sha256)
    (cd "$work/dist" && phase ARCHIVE_DIGEST 90s sha256sum -- ./*.tar.gz)
else
    printf 'SHA256 NOT_RUN (ARCHIVE)\n'
fi
~~~

## C. Интерактивный Qt в X11

Фаза использует Qt Test для нажатий и проверки видимости, сохраняя серии снимков в частном каталоге. Визуально сверьте по четырём снимкам целые подписи, читабельность и расстояние между кнопками.

~~~bash
mkdir -p "$work/screens"
phase X11_DESKTOP 240s xvfb-run -a -s '-screen 0 1600x1000x24' \
    env QT_QPA_PLATFORM=xcb XGW_UI_QT=PyQt6 XGW_ROOT="$work/root-x11" \
    XGW_SIDEBAR_SCREENSHOTS="$work/screens" \
    "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs \
    --basetemp "$work/x11" --junitxml="$work/X11_DESKTOP.xml" \
    tests/test_vpn_ui_window.py \
    -k 'test_sidebar_action_labels or test_embedded_sections or test_map_tracks or test_connection_card'
~~~

## D. Визуальная проверка Web в Firefox

Автоматизация открывает обычное окно Firefox в Xvfb, два чистых контекста и только локальную демо-панель. Сверьте по снимкам обе темы, страницу входа, главную панель и zapret2. Отдельно укажите доступность фокуса с клавиатуры и результат проверки переключателя.

~~~bash
test -x "${BROWSER_PY:?Укажите абсолютный путь к Python с Playwright и Firefox}"
[[ "$BROWSER_PY" = /* ]]
cat >"$work/browser-visual.py" <<'PYTHON'
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

import panel_demo

work = Path(sys.argv[1])
screens = work / "screens"
screens.mkdir(exist_ok=True)
panel = panel_demo.build(work / "browser-gateway", 8791, "work")
panel.start()
colors = {"light": "#f5f4f2", "dark": "#16141c"}

def assert_theme(page, theme):
    background = page.locator("html").evaluate(
        "element => getComputedStyle(element).getPropertyValue('--bg').trim()"
    )
    assert background == colors[theme], f"background ({theme}): {background}"

def keyboard_outline(page, selector):
    page.keyboard.press("Tab")
    focus = page.locator(selector + ":focus-visible")
    expect(focus).to_be_focused()
    assert focus.evaluate("element => getComputedStyle(element).outlineStyle") == "solid"

try:
    base = f"http://127.0.0.1:{panel.port}"
    with sync_playwright() as playwright:
        browser = playwright.firefox.launch(headless=False)
        try:
            print("FIREFOX", browser.version, flush=True)
            for scheme, other in (("dark", "light"), ("light", "dark")):
                context = browser.new_context(color_scheme=scheme, viewport={"width": 1200, "height": 900})
                try:
                    context.route("**/*", lambda route: route.continue_()
                                  if route.request.url.startswith(base + "/") else route.abort())
                    page = context.new_page()
                    page.set_default_timeout(10000)
                    errors = []
                    page.on("pageerror", lambda _error: errors.append("pageerror"))
                    page.on("console", lambda entry: errors.append("console.error")
                            if entry.type == "error" else None)

                    page.goto(base + "/", wait_until="domcontentloaded")
                    expect(page.locator(".login-card")).to_be_visible()
                    assert_theme(page, scheme)
                    page.screenshot(path=screens / f"web-login-{scheme}.png", animations="disabled")

                    code = panel_demo.new_login(panel.paths)
                    response = context.request.get(f"{base}/?login={code}", max_redirects=0)
                    assert response.status == 303, "demo login redirect"
                    response.dispose()
                    with page.expect_response(lambda r: r.url == base + "/api/state" and r.ok):
                        page.goto(base + "/", wait_until="domcontentloaded")
                    expect(page.locator("#hero")).to_be_visible()
                    assert_theme(page, scheme)
                    keyboard_outline(page, ".top a")
                    page.screenshot(path=screens / f"web-home-{scheme}.png", animations="disabled")

                    with page.expect_response(lambda r: r.url == base + "/api/zapret2/overview" and r.ok):
                        page.goto(base + "/zapret2", wait_until="domcontentloaded")
                    select = page.locator("#theme")
                    expect(select).to_have_value("system")
                    assert_theme(page, scheme)
                    keyboard_outline(page, ".zm-brand")
                    page.screenshot(path=screens / f"web-zapret2-system-{scheme}.png", animations="disabled")
                    for theme in (other, scheme, "system"):
                        select.select_option(theme)
                        expect(page.locator("html")).to_have_attribute("data-zm-theme", theme)
                        assert_theme(page, scheme if theme == "system" else theme)
                    assert not errors, errors[:4]
                    print(f"WEB_VISUAL {scheme} PASS", flush=True)
                finally:
                    context.close()
        finally:
            browser.close()
finally:
    panel.stop()
PYTHON
phase WEB_VISUAL 240s xvfb-run -a -s '-screen 0 1600x1000x24' \
    env -u MOZ_HEADLESS -u WAYLAND_DISPLAY PYTHONPATH="$PWD/tests:$PYTHONPATH" \
    "$BROWSER_PY" -B "$work/browser-visual.py" "$work"
~~~


Опубликуйте один отчёт `<UTC>_proton-ui-rollout-r3.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исход закрепления, версии Python, Qt, ruff и Firefox, результаты фаз, первую ошибку и SHA-256 готового архива. Отдельно укажите, какие элементы и снимки были просмотрены, а что осталось открытым. Скриншоты, одноразовые ссылки, cookies, файлы сеанса и сырые сетевые журналы сохраняйте в частном каталоге VM. Состояние рабочего шлюза в рамках этой карточки не меняется.
