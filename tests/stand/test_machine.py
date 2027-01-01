"""Этап 4 на «одноразовой машине»: установка, работа после перезагрузки, удаление.

Шлюз здесь — не пространство имён, а загруженная система в контейнере
systemd-nspawn (см. machine.py): настоящие systemd, NetworkManager, dnsmasq и
ufw. `xgw install` и `xgw uninstall` выполняются внутри него целиком, сеть
хоста не затрагивается.

    sudo -E XGW_XRAY_BIN=<путь к xray> pytest tests/stand/test_machine.py -q

Путь к xray можно дать и относительным (tools/xray/xray) — от каталога, откуда
запущен pytest.

Проверки идут по порядку и продолжают одна другую: первый запуск без конфига →
установка без подписки и всё остальное из панели (подписка, включение VPN, список
серверов) → удаление → установка с подпиской в config.toml → работа из LAN →
правка конфига → уведомление → перезагрузка → удаление.
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import re
import shutil
import sqlite3
import stat
import sys
import tarfile
import time
from contextlib import closing, contextmanager
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlencode

import machine as machine_mod
import netns
import pytest
from machine import Machine, MachineTopology
from stand import UUID, Stand, wait_for

# Абсолютный путь: внутри контейнера команды выполняются из «/», и относительный путь
# там указывал бы не туда.
_XRAY_ENV = os.environ.get("XGW_XRAY_BIN", "")
XRAY_BIN = str(Path(_XRAY_ENV).resolve()) if _XRAY_ENV else ""
_SINGBOX_ENV = os.environ.get("XGW_SINGBOX_BIN", "")
# sing-box (0.1.12) на «машине» необязателен: без него второе ядро выключено, как до 0.1.12.
SINGBOX_BIN = str(Path(_SINGBOX_ENV).resolve()) if _SINGBOX_ENV else ""
_RELEASE_ARCHIVE = os.environ.get("XGW_TEST_RELEASE_ARCHIVE")
_PREVIOUS_SOURCE = os.environ.get("XGW_TEST_PREVIOUS_SOURCE")
REPO = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PANEL_PORT = "8781"
LAUNCHER = "/usr/local/share/applications/xgw-panel.desktop"
STATUS_PAGE = "\n[status]\nlan_page = true\n"
VIA_VPN = netns.INET_IP
DIRECT = netns.GW_WAN_IP
VIA_VPN6 = netns.INET_IP6
DIRECT6 = netns.GW_WAN_IP6
UNITS = ("xgw-net", "xgw-xray", "xgw", "xgw-dhcp")

pytestmark = [
    pytest.mark.skipif(
        not XRAY_BIN or not Path(XRAY_BIN).exists(), reason="нет XGW_XRAY_BIN — стенд пропущен"
    ),
    pytest.mark.skipif(bool(machine_mod.unavailable()), reason=machine_mod.unavailable()),
]


def _snapshot(box: Machine) -> dict[str, str]:
    """Состояние системы, которое установка меняет, а удаление должно вернуть."""
    ruleset = box.sh("nft list ruleset")
    return {
        # Счётчики пакетов в правилах ufw меняются сами по себе.
        "nft": re.sub(r"packets \d+ bytes \d+", "", ruleset),
        "ip rule": box.sh("ip rule show"),
        "ip -6 rule": box.sh("ip -6 rule show"),
        "table 100": box.sh("ip route show table 100 2>/dev/null || true"),
        "table 100 v6": box.sh("ip -6 route show table 100 2>/dev/null || true"),
        "table 101": box.sh("ip route show table 101 2>/dev/null || true"),
        "tun link": box.sh("ip -br link show xgwtun0 2>&1 || true"),
        # Профиль lo NetworkManager создаёт заново при каждой загрузке.
        "profiles": box.sh(
            "nmcli -t -f NAME,UUID,AUTOCONNECT connection show | grep -v '^lo:' | sort"
        ),
        "wan ipv6": box.sh("nmcli -g ipv6.method connection show stand-wan"),
        "sysctl": box.sh(
            "cat /proc/sys/net/ipv4/ip_forward /proc/sys/net/ipv6/conf/all/forwarding"
        ),
        "sleep": box.sh(
            "systemctl is-enabled sleep.target suspend.target hibernate.target "
            "hybrid-sleep.target || true"
        ),
        "units": box.sh("systemctl list-unit-files 'xgw*' --no-legend || true"),
        "user": box.sh("getent passwd xray || true"),
        "ufw": box.sh("ufw status 2>/dev/null || true"),
        "ufw before.rules": box.sh("cat /etc/ufw/before.rules 2>/dev/null || true"),
        "files": box.sh(
            "ls -d /opt/xgw /usr/local/bin/xgw /etc/dnsmasq.d/xgw.conf /etc/xgw/dnsmasq.conf "
            "/etc/sysctl.d/90-xgw.conf "
            f"/var/lib/xgw /etc/xgw/xray /etc/xgw/sing-box {LAUNCHER} "
            "/usr/local/share/applications "
            "2>/dev/null || true"
        ),
    }


@pytest.fixture(scope="module")
def gw():
    """Машина с «заводской» системой и работающим «интернетом»; XGW ещё не установлен."""
    box = Machine()
    box.create()
    stand = Stand(box.share / "stand", Path(XRAY_BIN), mode="netns",
                  _topology=MachineTopology(box),
                  singbox_bin=Path(SINGBOX_BIN) if SINGBOX_BIN else None)
    # Команды шлюза — установленный `xgw` внутри контейнера, файлы — в его корне.
    stand.root = box.root
    stand.xgw = lambda *args, timeout=180: box.run("xgw", *args, check=False, timeout=timeout)
    try:
        stand.start()
        box.boot()
        box.prepare()
        # Перезагрузка — чтобы система была в устоявшемся виде: без профилей,
        # которые NetworkManager создаёт в памяти до появления настоящих.
        box.reboot()
        before = _snapshot(box)
        stand.set_subscription(stand.names)
        stand.write_config(capture=True, panel=True, extra=STATUS_PAGE)
        yield SimpleNamespace(box=box, stand=stand, before=before)
    finally:
        stand.stop()
        box.destroy()


def _xgw(gw, *args: str, timeout: float = 180):
    return gw.stand.xgw(*args, timeout=timeout)


def _state(gw) -> str:
    result = _xgw(gw, "status", "--json")
    if result.returncode != 0:
        return ""
    return json.loads(result.stdout).get("state") or ""


def _exit_ip(gw, *args: str) -> str:
    return gw.stand.exit_ip("lan", *args)


def _active(gw) -> dict[str, str]:
    out = gw.box.run("systemctl", "is-active", *UNITS, check=False).stdout.split()
    return dict(zip(UNITS, out, strict=False))


def _xray_main_pid(box: Machine) -> str:
    pid = box.run("systemctl", "show", "xgw-xray", "-p", "MainPID", "--value").stdout.strip()
    assert pid.isdecimal() and int(pid) > 0, f"xgw-xray MainPID={pid!r}"
    return pid


def _assert_xray_service(box: Machine) -> str:
    """Проверяет службу и отличает её от кратких вызовов CLI Xray."""
    pid = _xray_main_pid(box)

    def helpers() -> set[tuple[str, str, str]]:
        rows = set()
        command = box.run("ps", "-ww", "-C", "xray", "-o", "pid=,euser=,state=,args=")
        for line in command.stdout.splitlines():
            process, user, state, argv = line.split(maxsplit=3)
            binary, *args = argv.split()
            role = "unknown"
            if state == "Z":
                role = "exited"
            elif Path(binary).name == "xray":
                if args[:2] == ["run", "-test"]:
                    role = "config-test"
                elif args[:1] in (["api"], ["version"]):
                    role = args[0]
                elif binary == "/opt/xgw/xray/xray" and args[:1] == ["run"]:
                    role = "service"
            rows.add((process, user, role))
        short = {row for row in rows if row[2] in {"api", "version", "config-test", "exited"}}
        assert rows - short == {(pid, "xray", "service")}, sorted(rows)
        return short

    observed = helpers()
    if observed:
        print(f"Xray MainPID={pid}, краткие вызовы (PID, пользователь, тип): {sorted(observed)}")
        assert wait_for(lambda: not (observed & helpers()), 30), sorted(observed)
    return pid


def _install(gw, *args: str):
    return gw.box.run(
        "sh", str(REPO / "packaging/install.sh"), *args, check=False, timeout=300
    )


def _put_xray(box: Machine) -> None:
    """Xray и геоданные из каталога на хосте."""
    paths = box.root / "opt/xgw"
    machine_mod.copy_core_files("xray", Path(XRAY_BIN), paths / "xray")
    paths.chmod(0o755)


def _put_singbox(box: Machine) -> None:
    """sing-box — в /opt/xgw/sing-box, по той же причине, что и Xray: сети в контейнере нет."""
    if SINGBOX_BIN:
        paths = box.root / "opt/xgw"
        machine_mod.copy_core_files("sing-box", Path(SINGBOX_BIN), paths / "sing-box")
        paths.chmod(0o755)


def _put_config(gw) -> None:
    """Конфиг стенда — на место /etc/xgw/config.toml, Xray и sing-box — на свои места."""
    config = gw.box.root / "etc/xgw/config.toml"
    config.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(gw.stand.config_file, config)
    _put_xray(gw.box)
    _put_singbox(gw.box)
    gw.box.sh("chmod 600 /etc/xgw/config.toml")


def _panel(gw, *args: str) -> dict:
    """Запрос к панели с самого шлюза — как из браузера на этой машине."""
    result = gw.box.run(
        "python3", str(HERE / "panel_client.py"), PANEL_PORT, *args, check=False, timeout=60
    )
    return json.loads(result.stdout.strip().splitlines()[-1])


def _panel_token(gw) -> str:
    return gw.box.sh("cat /var/lib/xgw/panel-token").strip()


def _panel_state(gw) -> dict:
    return _panel(gw, "state", _panel_token(gw))


def _press(gw, name: str, **body) -> dict:
    return _panel(gw, "act", _panel_token(gw), name, json.dumps(body))


def _core_tags(gw) -> list[str]:
    """Теги серверов, которые сейчас заведены в работающий Xray."""
    servers = gw.stand.xgw_json("servers")
    return [node["tag"] for node in [*servers["members"], *servers["spares"]]]


def test_first_run_creates_the_config_and_changes_nothing_else(gw):
    box = gw.box
    first = _install(gw, "--yes")
    assert first.returncode == 1, first.stdout + first.stderr
    assert "Создан /etc/xgw/config.toml" in first.stdout
    assert box.sh("stat -c '%U:%G %a' /etc/xgw/config.toml").strip() == "root:root 600"
    example = (REPO / "config.example.toml").read_text(encoding="utf-8")
    assert (box.root / "etc/xgw/config.toml").read_text(encoding="utf-8") == example
    # Что делать дальше: команды xgw ещё нет — повторить установку из каталога проекта.
    assert "sudo sh packaging/install.sh" in first.stdout
    after = _snapshot(box)
    assert {key: after[key] for key in after if key != "files"} == {
        key: gw.before[key] for key in gw.before if key != "files"
    }
    # С подпиской-примером, если её раскомментировать, установка не начинается.
    (box.root / "etc/xgw/config.toml").write_text(
        example.replace("# [[subscriptions]]", "[[subscriptions]]").replace(
            '# url = "https://example.com/sub/TOKEN"', 'url = "https://example.com/sub/TOKEN"'),
        encoding="utf-8",
    )
    second = _install(gw, "--yes")
    assert second.returncode == 1 and "подписка-пример" in second.stdout
    assert "Установка не начата" in second.stdout


# --- путь «без терминала»: установка без подписки, дальше всё из панели ---------------


def test_install_without_a_subscription_holds_traffic(gw):
    box, stand = gw.box, gw.stand
    stand.write_config(capture=True, panel=True, subscription=False, extra=STATUS_PAGE)
    _put_config(gw)
    result = _install(gw, "--yes")
    assert result.returncode == 0, result.stdout + result.stderr
    out = result.stdout
    if os.environ.get("XGW_MACHINE_PREINSTALL_DNSMASQ") == "1":
        assert box.dnsmasq_preinstalled, "пакет dnsmasq не удалось поставить в контейнер заранее"
    # DHCP раздаёт своя служба xgw-dhcp: нужна только программа из dnsmasq-base (на Ubuntu
    # Desktop она уже стоит), пакет dnsmasq со штатной службой не нужен вовсе.
    assert "пакеты: dnsmasq" not in out
    assert box.run("dnsmasq", "--test", "--conf-file=/etc/xgw/dnsmasq.conf",
                   check=False).returncode == 0
    assert not (box.root / "etc/dnsmasq.d/xgw.conf").exists()
    assert "dnsmasq" in box.sh("ss -lunpH 'sport = :67'")
    lease = stand.lan("dhcp", "eth0")
    assert "error" not in lease, f"{lease}\n{box.journal('xgw-dhcp', 20)}"
    assert lease["router"] == netns.GW_LAN_IP
    # Аренда — в своём файле, его читает панель.
    assert wait_for(lambda: lease["ip"] in box.sh("cat /var/lib/xgw/dhcp.leases"), 10)
    if box.dnsmasq_preinstalled:
        # Штатную службу пакета dnsmasq XGW не трогает: она осталась выключенной.
        assert box.run("systemctl", "is-enabled", "dnsmasq.service",
                       check=False).stdout.strip() != "enabled"
    assert "подписок пока нет: добавьте подписку в локальной панели" in out
    assert "XGW установлен. До появления рабочего конфига Xray выход в интернет закрыт." in out
    token = _panel_token(gw)
    assert len(token) >= 24
    assert f"Панель управления: http://127.0.0.1:{PANEL_PORT}/\n" in out and token not in out
    assert box.sh("stat -c '%U:%G %a' /var/lib/xgw/panel-token").strip() == "root:root 600"

    # До первого применённого конфига защищённый трафик блокируется.
    active = _active(gw)
    assert active["xgw-xray"] != "active"
    assert [active[unit] for unit in ("xgw-net", "xgw", "xgw-dhcp")] == ["active"] * 3
    assert _exit_ip(gw) == ""
    assert stand.exit_ip("gw") == ""
    table = box.sh("nft list table ip xgw")
    assert "tproxy" not in table and "reject" in table
    assert box.sh("nft list table inet xgw_guard")

    # Ярлык в меню приложений: открывает панель, токена в нём нет.
    entry = box.sh(f"cat {LAUNCHER}")
    assert f"tray --open http://127.0.0.1:{PANEL_PORT}/" in entry and token not in entry
    assert "Icon=/opt/xgw/lib/xgw/ui/icon.svg" in entry
    assert box.sh("test -f /opt/xgw/lib/xgw/ui/icon.svg && echo есть").strip() == "есть"
    check = box.sh(
        f"command -v desktop-file-validate >/dev/null && desktop-file-validate {LAUNCHER}; true"
    )
    assert check.strip() == "", check
    printed = _xgw(gw, "panel")
    assert printed.returncode == 0 and "?login=" in printed.stdout and token not in printed.stdout


def test_panel_is_reachable_only_from_the_machine_itself_and_with_a_session(gw):
    box, stand = gw.box, gw.stand

    def sockets() -> str:
        return box.sh(f"ss -ltnH 'sport = :{PANEL_PORT}'")

    # Установка заканчивается перезапуском демона, а порт панели он открывает чуть
    # позже — на медленной машине между этими событиями проходят секунды.
    assert wait_for(lambda: f"127.0.0.1:{PANEL_PORT}" in sockets(), 10, step=0.3), (
        sockets(), box.journal("xgw", 40))
    listening = sockets()
    for elsewhere in ("0.0.0.0", "*", netns.GW_LAN_IP, netns.GW_WAN_IP):
        assert f"{elsewhere}:{PANEL_PORT}" not in listening, listening
    for address in (netns.GW_LAN_IP, netns.GW_WAN_IP):
        where = "lan" if address == netns.GW_LAN_IP else "inet"
        reply = stand.client(where, "get", f"http://{address}:{PANEL_PORT}/", "--timeout", "3")
        assert "error" in reply and reply.get("status", 0) != 200, reply

    assert wait_for(lambda: _panel(gw, "raw", "/").get("status") == 200, 30), box.journal("xgw")
    assert "sudo xgw panel" in _panel(gw, "raw", "/")["body"]
    assert _panel(gw, "raw", "/api/state")["status"] == 401
    assert "error" in _panel(gw, "state", "не-тот-токен")

    state = _panel_state(gw)
    assert state["subscriptions"] == [] and state["servers"] == [] and state["members"] == []
    assert state["capture"]["mode"] == "on" and state["capture"]["blocked"] is True
    assert state["lan"]["interface"] == "lan0"
    assert state["power"]["can_on"] is False and state["power"]["can_off"] is True
    assert _exit_ip(gw) == ""


def test_local_admin_access_survives_reboot_before_the_first_subscription(gw):
    gw.box.reboot()

    def login_required() -> bool:
        return _panel(gw, "raw", "/api/state").get("status") == 401

    assert wait_for(login_required, 60), gw.box.journal("xgw", 40)
    state = _panel_state(gw)
    assert state["subscriptions"] == state["members"] == []
    assert state["capture"]["mode"] == "on" and state["capture"]["blocked"] is True
    assert _active(gw) == {
        "xgw-net": "active", "xgw-xray": "inactive", "xgw": "active", "xgw-dhcp": "active",
    }
    assert _exit_ip(gw) == "" and gw.stand.exit_ip("gw") == ""


def test_sign_in_again_opens_a_one_time_link_in_the_users_browser(gw):
    """«Войти заново» у ярлыка «XGW»: pkexec запускает `xgw panel --login` от root, а
    браузер открывается у человека — xdg-open в его пользовательском менеджере systemd,
    по одноразовой ссылке. Окна пароля и браузера в контейнере нет: pkexec изображает
    PKEXEC_UID, браузер — заглушка xdg-open, сеанс GNOME — переменная WAYLAND_DISPLAY.
    Менеджер пользователя запускается напрямую (`systemctl start user@UID`), как это
    делает logind при входе: `loginctl enable-linger` в контейнере отвечает «Protocol
    driver not attached»."""
    box = gw.box
    box.sh(
        r"""
set -e
id walker >/dev/null 2>&1 || useradd --create-home walker
systemctl start "user@$(id -u walker).service"
cat > /usr/local/bin/xdg-open <<'EOF'
#!/bin/sh
echo "user=$(id -un) url=$1" >> "$HOME/xdg-open.log"
EOF
chmod 755 /usr/local/bin/xdg-open
"""
    )
    try:
        uid = box.sh("id -u walker").strip()

        def manager() -> bool:
            state = box.run("systemctl", "is-active", f"user@{uid}.service", check=False)
            return state.stdout.strip() == "active"

        assert wait_for(manager, 30), box.journal(f"user@{uid}.service")

        def login():
            return box.run("env", f"PKEXEC_UID={uid}", "xgw", "panel", "--login", check=False)

        # Человек вошёл только по SSH: графического сеанса нет — честный отказ.
        refused = login()
        assert refused.returncode == 1 and "нет графического сеанса" in refused.stderr, refused
        box.run("systemctl", "--user", "--machine=walker@", "set-environment",
                "WAYLAND_DISPLAY=wayland-0")
        opened = login()
        assert opened.returncode == 0 and "вход выполнен" in opened.stdout, opened

        def logged() -> str:
            return box.sh("cat /home/walker/xdg-open.log 2>/dev/null", check=False).strip()

        assert wait_for(logged, 20), box.sh("journalctl -n 30 --no-pager", check=False)
        line = logged().splitlines()[-1]
        prefix = f"user=walker url=http://127.0.0.1:{PANEL_PORT}/?login="
        assert line.startswith(prefix) and _panel_token(gw) not in line, line
        code = line[len(prefix):]
        first = _panel(gw, "raw", f"/?login={code}")
        assert first["status"] == 303, first
        assert _panel(gw, "raw", f"/?login={code}")["status"] == 403  # второй раз не годится
        assert box.sh("stat -c '%U %a' /run/xgw/panel-login").strip() == "root 700"
    finally:
        box.sh(
            'systemctl stop "user@$(id -u walker).service"; rm -f /usr/local/bin/xdg-open; '
            "userdel -r walker 2>/dev/null; true"
        )


def test_subscription_added_in_the_panel_resumes_vpn_and_keeps_manual_control(gw):
    box, stand = gw.box, gw.stand
    added = _press(gw, "add", text=stand.subscription_url(), allow_http=True)
    assert added["ok"] and "получаю серверы" in added["text"], added

    def ready() -> bool:
        state = _panel_state(gw)
        return len(state.get("members") or []) == 2 and state.get("state") == "HEALTHY"

    # Демон сам заметил новую подписку, получил серверы и запустил Xray.
    assert wait_for(ready, 90), box.journal("xgw", 60)
    assert _active(gw)["xgw-xray"] == "active"
    _assert_xray_service(box)
    rights = box.sh("stat -c '%U:%G %a' /etc/xgw/panel.json /etc/xgw/xray/config.json")
    assert rights.splitlines() == ["root:root 600", "root:xray 640"]

    state = _panel_state(gw)
    (sub,) = state["subscriptions"]
    assert sub["managed"] and sub["host"] == netns.INET_IP and sub["secure"] is False
    assert sub["servers"] == 3 and sub["error"] == "" and sub["fetched"]
    assert sub["quota"]["total"] == 100_000_000_000  # квота из заголовка ответа
    text = json.dumps(state, ensure_ascii=False)
    assert "s3cr3t-stand-token" not in text and UUID not in text
    assert sorted(server["status"] for server in state["servers"]) == ["member", "member", "spare"]
    assert all(len(server["fingerprint"]) == 8 for server in state["servers"])
    assert "s3cr3t-stand-token" not in box.journal("xgw", 300)

    # После первого рабочего конфига включённый перехват возобновляется сам.
    assert wait_for(lambda: _exit_ip(gw) == VIA_VPN, 20), "перехват не возобновился"
    assert stand.exit_ip("gw") == VIA_VPN
    assert "tproxy to 127.0.0.1:12345" in box.sh("nft list table ip xgw")
    state = _panel_state(gw)
    assert state["capture"]["mode"] == "on" and state["power"]["can_off"] is True
    assert sum(1 for server in state["servers"] if server.get("selected")) == 1

    assert _press(gw, "power", on=False)["ok"]
    assert wait_for(lambda: _exit_ip(gw) == DIRECT, 5, step=0.2)
    assert _panel_state(gw)["power"]["can_on"] is True
    pressed = _press(gw, "power", on=True)
    assert pressed["ok"] and "перехват включён" in pressed["text"], pressed
    assert wait_for(lambda: _exit_ip(gw) == VIA_VPN, 10, step=0.2)


@contextmanager
def _standalone_fixture_config(gw, *, binary: str | None = None):
    from xgw.paths import atomic_write_text

    path = gw.box.root / "etc/xgw/config.toml"
    original = path.read_text(encoding="utf-8")
    assert "[zapret2]" not in original and "[desync]" not in original
    section = '\n[zapret2]\nmode = "standalone"\ndomains = ["full:standonly.test"]\n'
    if binary is not None:
        section += f'binary = "{binary}"\n'
    atomic_write_text(path, original + section, mode=0o600)
    try:
        yield
    finally:
        atomic_write_text(path, original, mode=0o600)


def _assert_test_vpn_restored(gw):
    from xgw import zapret2

    def vpn_confirmed() -> bool:
        state = _panel_state(gw)
        return (state.get("state") == "HEALTHY" and bool(state.get("members"))
                and (state.get("zapret2") or {}).get("gateway_route") is None)

    assert wait_for(vpn_confirmed, 120), gw.box.journal("xgw", 60)
    assert not zapret2.standalone(gw.stand.applied())
    assert wait_for(lambda: _exit_ip(gw) == VIA_VPN, 30)
    assert gw.stand.exit_ip("gw") == VIA_VPN


def test_unavailable_standalone_worker_is_unconfirmed_and_vpn_can_return(gw):
    from xgw import zapret2

    box, stand = gw.box, gw.stand
    missing_worker = "/opt/xgw/stand-missing-worker"
    box.run("test", "!", "-e", missing_worker)

    def awaiting_worker() -> bool:
        state = _panel_state(gw)
        selected = state.get("zapret2") or {}
        return (selected.get("gateway_route") == "standalone_pending"
                and selected.get("reason") == "dependency_missing"
                and selected.get("policy_matched") is True)

    with _standalone_fixture_config(gw, binary=missing_worker):
        assert wait_for(awaiting_worker, 120), box.journal("xgw", 60)
        state = _panel_state(gw)
        assert state["state"] == "DEGRADED" and state["zapret2"]["without_vpn"] is False
        config = stand.applied()
        assert zapret2.standalone(config) and not zapret2.active(config)
        assert any(rule.get("domain") == ["full:standonly.test"]
                   and rule.get("outboundTag") == "block" for rule in config["routing"]["rules"])
        assert config["metrics"] == {"tag": "metrics"}
        assert wait_for(lambda: _exit_ip(gw) == DIRECT, 30)
        assert stand.exit_ip("gw") == DIRECT
    _assert_test_vpn_restored(gw)


def test_installed_standalone_confirms_its_worker_and_withdraws_on_stop(gw):
    from xgw import zapret2, zapret2_bundle
    from xgw.config import Zapret2

    box, stand = gw.box, gw.stand
    box.run("test", "-x", f"/opt/xgw/{zapret2_bundle.RELATIVE}/nfqws2")
    queue = Zapret2().queue_num
    probe = '''
import sys
from xgw.desync.worker import verify_owner
from xgw.net.cmd import run
sys.exit(not verify_owner(run, sys.argv[1], int(sys.argv[2])))
'''

    def ownership() -> bool:
        result = box.run("env", "PYTHONPATH=/opt/xgw/lib", "python3", "-P", "-c", probe,
                         zapret2.UNIT, str(queue), check=False)
        assert result.returncode in (0, 1), result.stderr
        assert not result.stderr, result.stderr
        return result.returncode == 0

    def gate_open() -> bool:
        result = box.run("nft", "-j", "list", "set", "inet", "xgw_guard", zapret2.LIVE)
        return any(
            item.get("set", {}).get("elem") for item in json.loads(result.stdout)["nftables"]
        )

    def standalone_confirmed() -> bool:
        state = _panel_state(gw)
        selected = state.get("zapret2") or {}
        return (state.get("state") == "HEALTHY" and selected.get("gateway_route") == "standalone"
                and selected.get("without_vpn") is True and selected.get("policy_matched") is True)

    def withdrawn() -> bool:
        state = _panel_state(gw)
        selected = state.get("zapret2") or {}
        return (state.get("state") == "DEGRADED" and selected.get("reason") == "worker_down"
                and selected.get("gateway_route") == "standalone_pending"
                and selected.get("without_vpn") is False)

    with _standalone_fixture_config(gw):
        assert wait_for(standalone_confirmed, 120), (
            box.journal("xgw", 60) + box.journal(zapret2.UNIT)
        )
        assert ownership() and gate_open() and zapret2.active(stand.applied())
        assert wait_for(lambda: _exit_ip(gw) == DIRECT, 30)
        assert stand.exit_ip("gw") == DIRECT

        box.run("systemctl", "stop", zapret2.UNIT)
        assert wait_for(withdrawn, 60), box.journal("xgw", 60)
        assert not ownership() and not gate_open() and not zapret2.active(stand.applied())

    _assert_test_vpn_restored(gw)


def test_servers_are_switched_off_and_removed_from_the_panel(gw):
    box = gw.box
    servers = _panel_state(gw)["servers"]
    spare = next(server for server in servers if server["status"] == "spare")
    member = next(server for server in servers if server["status"] == "member")
    last = next(s for s in servers if s["status"] == "member" and s is not member)
    xray_pid = _xray_main_pid(box)

    def row(fingerprint: str) -> dict:
        return next(
            (s for s in _panel_state(gw)["servers"] if s["fingerprint"] == fingerprint), {})

    # Убрать запасной: шлюз перестаёт его проверять, обновление подписки его не возвращает.
    removed = _press(gw, "servers", fingerprints=[spare["fingerprint"]], mode="removed")
    assert removed["ok"], removed
    assert wait_for(lambda: spare["tag"] not in _core_tags(gw), 40), box.journal("xgw")
    state = _panel_state(gw)
    assert [server["fingerprint"] for server in state["removed"]] == [spare["fingerprint"]]
    assert spare["fingerprint"] not in [server["fingerprint"] for server in state["servers"]]
    assert _press(gw, "refresh")["ok"]
    assert wait_for(lambda: not _panel_state(gw)["busy"]["refresh"], 40)
    time.sleep(3)
    assert spare["tag"] not in _core_tags(gw)

    # Отключить участника: из ядра он уходит, в списке остаётся — отключённым.
    assert _press(gw, "servers", fingerprints=[member["fingerprint"]], mode="disabled")["ok"]
    assert wait_for(lambda: _core_tags(gw) == [last["tag"]], 40), box.journal("xgw")
    assert wait_for(lambda: row(member["fingerprint"]).get("pending") is False, 20)
    assert row(member["fingerprint"])["status"] == "disabled"
    config_text = (box.root / "etc/xgw/xray/config.json").read_text(encoding="utf-8")
    assert member["tag"] not in config_text and spare["tag"] not in config_text
    # Через API, без перезапуска Xray и без нового запроса подписки; трафик идёт.
    assert _xray_main_pid(box) == xray_pid
    events = [event["detail"] for event in _panel_state(gw)["events"]]
    assert any("изменение настроек: применено через API" in text for text in events), events
    assert _exit_ip(gw) == VIA_VPN

    # Последний включённый сервер отключить нельзя.
    refused = _press(gw, "servers", fingerprints=[last["fingerprint"]], mode="disabled")
    assert not refused["ok"] and "ни одного включённого сервера" in refused["text"]
    assert _core_tags(gw) == [last["tag"]]

    # Вернуть оба: снова два участника и запасной.
    both = [member["fingerprint"], spare["fingerprint"]]
    assert _press(gw, "servers", fingerprints=both, mode="enabled")["ok"]
    assert wait_for(lambda: len(_core_tags(gw)) == 3, 40), box.journal("xgw")
    state = _panel_state(gw)
    assert state["removed"] == []
    assert sorted(server["status"] for server in state["servers"]) == ["member", "member", "spare"]
    assert _xray_main_pid(box) == xray_pid
    assert wait_for(lambda: _state(gw) == "HEALTHY", 60), _xgw(gw, "status").stdout
    assert _exit_ip(gw) == VIA_VPN


def test_device_is_taken_around_the_vpn_and_back_from_the_panel(gw):
    """Переключатель устройства в панели: аренда DHCP закрепляется, адрес попадает в
    набор bypass4, устройство выходит напрямую, остальные — через VPN; демон не
    теряет это при перезагрузке правил."""
    box, stand = gw.box, gw.stand
    mac = "02:00:00:00:00:51"
    lease = stand.lan("dhcp", "eth0", "--mac", mac)
    assert "error" not in lease, f"{lease}\n{box.journal('xgw-dhcp', 20)}"
    ip = lease["ip"]
    stand.run_in("lan", "ip", "addr", "add", f"{ip}/24", "dev", "eth0")  # адрес «получен»
    try:
        assert wait_for(lambda: mac in [d["mac"] for d in _panel_state(gw)["devices"]], 20)
        assert stand.exit_ip("lan", "--bind", ip) == VIA_VPN

        pressed = _press(gw, "device", mac=mac, bypass=True)
        assert pressed["ok"] and "идёт мимо VPN" in pressed["text"], pressed
        assert ip in box.sh("nft list set ip xgw bypass4")
        assert f"dhcp-host={mac},{ip}" in box.sh("cat /etc/xgw/dnsmasq.conf")
        assert box.sh("stat -c '%U:%G %a' /etc/xgw/panel.json").strip() == "root:root 600"
        assert wait_for(lambda: stand.exit_ip("lan", "--bind", ip) == DIRECT, 10, step=0.3)
        assert _exit_ip(gw) == VIA_VPN  # остальные устройства — через VPN
        (device,) = [d for d in _panel_state(gw)["devices"] if d["mac"] == mac]
        assert device["bypass"] is True and device["managed"] is True

        # Правила пропали (чужой сбой) — демон загружает их заново, уже с этим устройством.
        box.sh("nft delete table ip xgw")
        assert wait_for(lambda: _exit_ip(gw) == VIA_VPN, 30, step=1), box.journal("xgw", 40)
        assert stand.exit_ip("lan", "--bind", ip) == DIRECT

        back = _press(gw, "device", mac=mac, bypass=False)
        assert back["ok"] and "снова идёт через VPN" in back["text"], back
        assert ip not in box.sh("nft list set ip xgw bypass4")
        assert mac not in box.sh("cat /etc/xgw/dnsmasq.conf")
        assert wait_for(lambda: stand.exit_ip("lan", "--bind", ip) == VIA_VPN, 10, step=0.3)
        assert json.loads(box.sh("cat /etc/xgw/panel.json"))["devices"] == []
    finally:
        stand.run_in("lan", "ip", "addr", "del", f"{ip}/24", "dev", "eth0")


def test_uninstall_after_the_panel_keeps_only_the_users_settings(gw):
    box = gw.box
    result = _xgw(gw, "uninstall", "--yes", timeout=300)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "ярлык панели удалён" in result.stdout and "panel.json" in result.stdout
    after = _snapshot(box)
    for key, value in gw.before.items():
        assert after[key] == value, f"{key}:\n--- было\n{value}\n--- стало\n{after[key]}"
    # Остаются только настройки пользователя: конфиг и подписки, добавленные в панели.
    assert sorted(path.name for path in (box.root / "etc/xgw").iterdir()) == [
        "config.toml", "panel.json"]
    assert _exit_ip(gw) == ""  # шлюза больше нет


def test_diag_before_install_has_no_failures(gw):
    # Обычный путь установки с подпиской в config.toml. Подготовка работает и
    # в отдельном проходе, когда сценарий установки через панель не запускался.
    (gw.box.root / "etc/xgw/panel.json").unlink(missing_ok=True)
    gw.stand.write_config(capture=True, panel=True, extra=STATUS_PAGE)
    _put_config(gw)
    result = gw.box.run(
        "env", f"PYTHONPATH={REPO / 'src'}", "python3", "-P", "-m", "xgw", "diag", check=False
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "FAIL — 0" in result.stdout
    assert "ядро принимает правила TPROXY" in result.stdout
    # ufw включён, правил для LAN ещё нет — diag должен это видеть.
    assert "ufw: включён и запрещает входящие" in result.stdout
    assert "профиль xgw-lan создаст установка" in result.stdout


def _prepare_daemon_restart_inputs(gw) -> None:
    """Готовит подписку и адреса проверки для штатного юнита в изоляции."""
    config = gw.box.root / "etc/xgw/config.toml"
    subscription = Path("/etc/xgw/r05-stand-subscription.txt")
    target = gw.box.root / subscription.relative_to("/")
    shutil.copyfile(gw.stand.subscription, target)
    target.chmod(0o600)
    text = config.read_text(encoding="utf-8")
    replacements = {
        gw.stand.subscription.as_uri(): subscription.as_uri(),
        "[probe]\n": "[probe]\nurls = []\n",
        "[watchdog]\n": "[watchdog]\nwan_checks = []\n",
        "[dns]\n": "[dns]\nbootstrap_extra = []\n",
    }
    for old, new in replacements.items():
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    config.write_text(text, encoding="utf-8")


def test_install(gw):
    box = gw.box
    result = _install(gw, "--yes")
    assert result.returncode == 0, result.stdout + result.stderr
    out = result.stdout
    assert "План установки XGW" in out and "XGW установлен." in out
    assert "ufw: ufw allow in on lan0" in out
    assert f"Панель управления: http://127.0.0.1:{PANEL_PORT}/\n" in out
    assert _panel_token(gw) not in out
    assert box.sh(f"stat -c '%U:%G %a' {LAUNCHER}").strip() == "root:root 644"

    assert _active(gw) == dict.fromkeys(UNITS, "active")
    # Xray — от пользователя xray и только с двумя возможностями.
    pid = _assert_xray_service(box)
    caps = box.sh(f"grep '^CapEff:' /proc/{pid}/status").split()[1]
    assert int(caps, 16) == (1 << 12) | (1 << 10)  # CAP_NET_ADMIN, CAP_NET_BIND_SERVICE
    rights = box.sh(
        "stat -c '%U:%G %a' /etc/xgw/config.toml /etc/xgw/xray /etc/xgw/xray/config.json "
        "/var/lib/xgw /usr/local/bin/xgw"
    ).splitlines()
    assert rights == ["root:root 600", "root:xray 2750", "root:xray 640", "root:root 700",
                      "root:root 755"]
    assert not box.sh("find /opt/xgw -perm /022 ! -type l")  # ничего, куда пишут не root

    # Сеть: профиль LAN, прежние профили отключены, IPv6 на WAN выключен.
    devices = box.sh("nmcli -t -f DEVICE,STATE,CONNECTION device")
    assert "lan0:connected:xgw-lan" in devices and "wan0:connected:stand-wan" in devices
    assert f"{netns.GW_LAN_IP}/24" in box.sh("ip -br addr show lan0")
    profiles = box.sh("nmcli -t -f NAME,AUTOCONNECT connection show")
    assert "old-lan:no" in profiles and "xgw-lan:yes" in profiles and "stand-wan:yes" in profiles
    assert box.sh("nmcli -g ipv6.method connection show stand-wan").strip() == "disabled"
    assert box.sh("nmcli -g ipv4.never-default connection show xgw-lan").strip() == "yes"
    # Файл профиля находит та же функция, что убирает XGW хоста из корня стенда: и без
    # журнала, по имени в файле (keyfile или файл netplan — смотря по NetworkManager).
    assert machine_mod.xgw_profile_files(box.root), box.sh(
        "ls /etc/netplan /etc/NetworkManager/system-connections"
    )
    assert "default" not in box.sh("ip route show dev lan0")
    assert box.sh("cat /proc/sys/net/ipv4/ip_forward").strip() == "1"
    assert box.sh("systemctl is-enabled sleep.target suspend.target || true").split() == [
        "masked", "masked"
    ]
    table = box.sh("nft list table ip xgw")
    assert "tproxy to 127.0.0.1:12345" in table and "masquerade" in table
    assert "fwmark 0x1 lookup 100" in box.sh("ip rule show")
    ufw = box.sh("ufw status")
    assert "on lan0" in ufw and "ALLOW FWD" in ufw
    # Без этой строки ufw отбрасывал бы перехваченные пакеты устройств (ufw-not-local).
    assert "-A ufw-before-input -i lan0 -m mark --mark 0x1 -j ACCEPT" in box.sh(
        "cat /etc/ufw/before.rules"
    )

    assert wait_for(lambda: _state(gw) == "HEALTHY", 60), _xgw(gw, "status").stdout


def _ufw_forward_rules(box: Machine) -> list[tuple[str, ...]]:
    return sorted(tuple(line.split()) for line in box.sh("ufw status").splitlines()
                  if "ALLOW FWD" in line)


def test_second_install_changes_nothing_and_keeps_the_original_state(gw):
    box = gw.box
    journal = box.root / "var/lib/xgw/backup/install.json"
    first = json.loads(journal.read_text(encoding="utf-8"))
    xray_pid = _xray_main_pid(box)
    forward = _ufw_forward_rules(box)
    assert len(forward) == len(set(forward)), forward
    for family in (False, True):
        sources = [row[-1] for row in forward if ("(v6)" in row) == family]
        if not family or sources:
            assert sorted(sources) == ["fpv+", "lan0"], forward
    result = _install(gw, "--yes")
    assert result.returncode == 0, result.stdout + result.stderr
    second = json.loads(journal.read_text(encoding="utf-8"))
    # Пакетов установка могла не ставить вовсе (dnsmasq-base уже был) — тогда записи о
    # них нет ни в одном журнале.
    for key in ("sysctl", "nm_lan", "nm_wan", "packages", "user_created", "sleep"):
        assert second.get(key) == first.get(key), key
    assert [item["autoconnect"] for item in second["nm_lan"]["disabled"]] == ["yes"]
    assert _xray_main_pid(box) == xray_pid  # Xray не перезапускался
    assert box.sh("nmcli -t -f NAME connection show").count("xgw-lan") == 1
    assert box.sh("cat /etc/ufw/before.rules").count("-i lan0 -m mark --mark 0x1") == 1
    assert _ufw_forward_rules(box) == forward
    assert wait_for(lambda: _state(gw) == "HEALTHY", 60), _xgw(gw, "status").stdout


def test_lan_device_works_through_the_installed_gateway(gw):
    stand = gw.stand
    assert _exit_ip(gw) == VIA_VPN
    assert stand.exit_ip("gw") == VIA_VPN  # и сама машина
    assert _exit_ip(gw, "--bind", netns.LAN_BYPASS_IP) == DIRECT  # устройство в обход
    reply = stand.lan("dns", "8.8.8.8", "example.com")
    assert reply["answers"] == [netns.INET_IP] and reply["from"] == "8.8.8.8"

    # Адреса раздаёт служба xgw-dhcp: из диапазона и по статической аренде.
    lease = stand.lan("dhcp", "eth0")
    assert lease["router"] == lease["dns"] == netns.GW_LAN_IP
    assert 110 <= int(lease["ip"].rsplit(".", 1)[1]) <= 150
    assert stand.lan("dhcp", "eth0", "--mac", netns.LAN_BYPASS_MAC)["ip"] == netns.LAN_BYPASS_IP


def _singbox_system_pid(box: Machine) -> str:
    from xgw.install import SINGBOX_USER

    assert box.run("systemctl", "is-active", "xgw-singbox", check=False).stdout.strip() == "active"
    pid = box.run("systemctl", "show", "-p", "MainPID", "--value", "xgw-singbox").stdout.strip()
    assert int(pid) > 1
    assert box.run("ps", "-o", "user:32=", "-p", pid).stdout.strip() == SINGBOX_USER
    fields = dict(line.split(":", 1) for line in box.run("cat", f"/proc/{pid}/status")
                  .stdout.splitlines() if ":" in line)
    for key in ("CapInh", "CapPrm", "CapEff", "CapBnd", "CapAmb"):
        assert int(fields[key], 16) == 0, key
    assert fields["NoNewPrivs"].strip() == "1"
    return pid


@pytest.mark.skipif(not SINGBOX_BIN, reason="нет XGW_SINGBOX_BIN — проверка sing-box пропущена")
def test_singbox_runs_under_systemd_as_the_service_user(gw):
    """Выделенный UID sing-box, права конфига и перечитывание без смены PID."""
    from xgw import cores
    from xgw.install import SINGBOX_USER
    from xgw.paths import Paths

    box = gw.box
    pid = _singbox_system_pid(box)
    rights = box.sh("stat -c '%U:%G %a' /etc/xgw/sing-box /etc/xgw/sing-box/config.json")
    assert rights.splitlines() == [f"root:{SINGBOX_USER} 2750", f"root:{SINGBOX_USER} 640"]
    assert box.sh("stat -c '%U:%G %a' /var/lib/xgw/sing-box.last-good.json 2>/dev/null || true"
                  ).strip() in ("", "root:root 640", "root:root 600")
    config = json.loads((box.root / "etc/xgw/sing-box/config.json").read_text(encoding="utf-8"))
    assert config["inbounds"] and "secret" in json.dumps(config)
    assert _active(gw)["xgw-xray"] == "active"  # Xray и sing-box работают рядом

    reload = box.run("systemctl", "reload", "xgw-singbox", check=False)
    assert reload.returncode == 0, reload.stdout + reload.stderr
    time.sleep(1.5)
    assert _singbox_system_pid(box) == pid
    assert _exit_ip(gw) == VIA_VPN  # и интернет через шлюз работает

    result = _xgw(gw, "diag")
    binary = cores.core_bin(Paths(box.root), "sing-box")
    version = cores.version_text(cores.read_version("sing-box", binary))
    assert version and f"sing-box: версия {version}" in result.stdout, result.stdout
    assert "sing-box: конфиг: принят sing-box check" in result.stdout, result.stdout
    errors = box.sh("journalctl -u xgw-singbox -p err --no-pager -o cat | head -5 || true")
    assert errors.strip() == "", errors
    servers = _xgw(gw, "servers").stdout
    assert "[xray]" in servers, servers
    assert box.sh("journalctl -u xgw -n 300 --no-pager -o cat").count("Traceback") == 0


def test_disable_gives_direct_internet_and_enable_returns_vpn(gw):
    started = time.monotonic()
    assert _xgw(gw, "disable").returncode == 0
    assert wait_for(lambda: _exit_ip(gw) == DIRECT, 5, step=0.2), "прямой интернет не появился"
    assert time.monotonic() - started < 5.0
    assert _xgw(gw, "enable").returncode == 0
    assert wait_for(lambda: _exit_ip(gw) == VIA_VPN, 5, step=0.2)


def test_status_page_is_read_only_and_needs_the_token(gw):
    stand, box = gw.stand, gw.box
    url = f"http://{netns.GW_LAN_IP}:8780"
    token = box.sh("cat /var/lib/xgw/status-token").strip()
    assert len(token) >= 20
    assert stand.lan("get", f"{url}/")["status"] == 403
    assert stand.lan("get", f"{url}/?token={token}")["status"] == 403
    entered = stand.lan("get", f"{url}/login", "--form", urlencode({"token": token}))
    assert entered["status"] == 303 and entered["location"] == "/"
    assert "HttpOnly" in entered["set-cookie"] and token not in entered["set-cookie"]
    cookie = entered["set-cookie"].split(";")[0]
    page = stand.lan("get", f"{url}/", "--header", f"Cookie: {cookie}", "--body")
    assert page["status"] == 200
    for text in ("HEALTHY", "proxy-", "Устройства (аренды DHCP)", netns.LAN_BYPASS_IP,
                 "мимо VPN"):
        assert text in page["body"], text
    assert UUID not in page["body"]
    # Слушает только адрес шлюза в LAN: со стороны провайдера страницы нет.
    listening = box.sh("ss -ltnH 'sport = :8780'")
    assert f"{netns.GW_LAN_IP}:8780" in listening and "0.0.0.0:8780" not in listening
    outside = stand.client("inet", "get", f"http://{netns.GW_WAN_IP}:8780/", "--timeout", "3")
    assert outside.get("status", 0) != 200 and "error" in outside


def test_config_change_is_picked_up_without_restarting_the_daemon(gw):
    stand, box = gw.stand, gw.box
    pid = box.sh("systemctl show xgw -p MainPID --value").strip()
    stand.write_config(capture=True, max_members=3, panel=True, extra=STATUS_PAGE)
    text = stand.config_file.read_text(encoding="utf-8").replace(
        "192.168.50.150", "192.168.50.160"
    )
    (box.root / "etc/xgw/config.toml").write_text(text, encoding="utf-8")

    def three_members() -> bool:
        return len(stand.xgw_json("servers")["members"]) == 3

    # Демон сам замечает правку и применяет её через API: Xray не перезапускается.
    xray_pid = _xray_main_pid(box)
    assert wait_for(three_members, 40), box.journal("xgw")
    assert box.sh("systemctl show xgw -p MainPID --value").strip() == pid
    assert _xray_main_pid(box) == xray_pid
    assert "настройки перечитаны" in box.journal("xgw", 200)
    # Конфиг, записанный демоном, по-прежнему читается пользователем xray.
    assert box.sh("stat -c '%U:%G %a' /etc/xgw/xray/config.json").strip() == "root:xray 640"
    # `xgw apply` доводит до конфига и DHCP: диапазон адресов изменился.
    applied = _xgw(gw, "apply")
    assert applied.returncode == 0, applied.stderr
    assert "dnsmasq: настройки DHCP обновлены" in applied.stdout
    assert "192.168.50.160" in box.sh("cat /etc/xgw/dnsmasq.conf")
    assert _active(gw)["xgw-dhcp"] == "active"


def test_desktop_notification_is_sent_from_the_sandboxed_daemon(gw):
    """Xray остановлен → демон (служба с урезанными правами) зовёт notify-send от
    имени пользователя графической сессии и сам запускает Xray снова."""
    box = gw.box
    box.sh(
        r"""
set -e
id tester >/dev/null 2>&1 || useradd --create-home tester
uid=$(id -u tester)
mkdir -p /run/user/$uid && touch /run/user/$uid/bus && chown tester /run/user/$uid
# Настоящей графической сессии в контейнере нет: её изображает loginctl-заглушка.
cat > /usr/local/bin/loginctl <<EOF
#!/bin/sh
case "\$1" in
  list-sessions) echo '[{"session":"7","uid":$uid,"user":"tester","class":"user"}]' ;;
  show-session) printf 'Type=wayland\nActive=yes\nRemote=no\n' ;;
esac
EOF
# Заглушка notify-send пишет в журнал: у службы с ProtectSystem=strict файловая
# система доступна только на чтение, а сокеты (журнал, шина D-Bus) работают.
cat > /usr/local/bin/notify-send <<'EOF'
#!/bin/sh
logger -t xgw-notify-stub -- "user=$(id -un) bus=$DBUS_SESSION_BUS_ADDRESS args=$*"
EOF
chmod 755 /usr/local/bin/loginctl /usr/local/bin/notify-send
"""
    )
    try:
        box.run("systemctl", "stop", "xgw-xray")

        def shown() -> str:
            return box.sh("journalctl -t xgw-notify-stub -o cat --no-pager", check=False).strip()

        assert wait_for(shown, 30), box.journal("xgw")
        uid = box.sh("id -u tester").strip()
        text = shown()
        assert f"user=tester bus=unix:path=/run/user/{uid}/bus" in text
        assert "--urgency=critical XGW: Xray не отвечает" in text
        # Уведомление — запись уровня warning: `journalctl -p warning` её находит.
        warnings = box.sh("journalctl -u xgw -p warning -o cat --no-pager", check=False)
        assert "Xray не отвечает" in warnings, box.sh(
            "journalctl -u xgw -n 40 -o json --no-pager", check=False
        )
        # Та же проверка — строкой «Журнал» в xgw diag (D1 отчёта 0.1.10).
        assert "OK    Журнал: предупреждения демона — с уровнем warning" in _xgw(gw, "diag").stdout
        # Демон поднял Xray сам, шлюз снова в строю.
        assert wait_for(lambda: _state(gw) == "HEALTHY", 60), _xgw(gw, "status").stdout
        assert wait_for(lambda: _exit_ip(gw) == VIA_VPN, 20)
    finally:
        box.sh("rm -f /usr/local/bin/loginctl /usr/local/bin/notify-send")


def test_diag_after_install_and_log_export_without_secrets(gw):
    box = gw.box
    result = _xgw(gw, "diag")
    assert result.returncode == 0, result.stdout
    services = ("xgw-net, xgw-xray, xgw-singbox, xgw, xgw-dhcp работают" if SINGBOX_BIN
                else "xgw-net, xgw-xray, xgw, xgw-dhcp работают")
    for text in (services,
                 "Перехват: включён, правила загружены",
                 "ufw: включён, правила для lan0 есть", "профиль xgw-lan активен",
                 "цели сна замаскированы", "через Xray: 65536 Б"):
        assert text in result.stdout, text

    exported = _xgw(gw, "logs", "--export", "--out", "/var/local/xgw-logs.tar.gz")
    assert exported.returncode == 0, exported.stderr
    # Под sudo (SUDO_UID/SUDO_GID) архив отдаётся вызвавшему: открыть его можно без sudo.
    owner = box.sh(
        "SUDO_UID=4321 SUDO_GID=4322 /usr/local/bin/xgw logs --export "
        "--out /var/local/xgw-sudo.tar.gz >/dev/null && "
        "stat -c '%u:%g %a' /var/local/xgw-sudo.tar.gz && rm -f /var/local/xgw-sudo.tar.gz",
        timeout=180,
    )
    assert owner.strip() == "4321:4322 600", owner
    data = (box.root / "var/local/xgw-logs.tar.gz").read_bytes()
    members: dict[str, str] = {}
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        for member in archive.getmembers():
            members[member.name] = archive.extractfile(member).read().decode("utf-8")
    token = box.sh("cat /var/lib/xgw/status-token").strip()
    for name, text in members.items():
        assert UUID not in text, name
        assert token not in text, name
    assert "xgw.daemon" in members["xgw-logs/journal.txt"]
    assert "****6661" in members["xgw-logs/xray-config.json"]
    assert "table ip xgw" in members["xgw-logs/network.txt"]
    assert "Итог: OK" in members["xgw-logs/diag.txt"]
    if SINGBOX_BIN:
        # Конфиг второго ядра в архиве есть, но пароли, ключи и секрет Clash API скрыты.
        singbox = members["xgw-logs/singbox-config.json"]
        assert '"secret": "***"' in singbox and "password" in singbox
        assert '"password": "***"' in singbox
        assert not re.search(r'"password": "[^*]', singbox)
        assert UUID not in singbox


def test_everything_comes_up_after_reboot_rules_before_network(gw):
    """Перезагрузка. Заодно — живая машина 14.10: пакет ubuntu-fan (ставится вместе с
    docker.io) кладёт в /etc/dnsmasq.d строку bind-interfaces, и штатный dnsmasq с
    конфигом XGW после перезагрузки не запускался. Своя служба DHCP этот каталог не
    читает: тот же файл ей не мешает."""
    box = gw.box
    box.sh("mkdir -p /etc/dnsmasq.d && printf 'bind-interfaces\\n' > /etc/dnsmasq.d/ubuntu-fan")
    try:
        box.reboot()
        assert wait_for(lambda: _active(gw) == dict.fromkeys(UNITS, "active"), 60), _active(gw)
        if SINGBOX_BIN:  # второе ядро поднимается само, как и Xray
            assert wait_for(lambda: box.run("systemctl", "is-active", "xgw-singbox",
                                            check=False).stdout.strip() == "active", 60)
        assert "cannot set" not in box.journal("xgw-dhcp", 50)
        _came_up_after_reboot(gw)
    finally:
        box.sh("rm -f /etc/dnsmasq.d/ubuntu-fan")


def _came_up_after_reboot(gw) -> None:
    box = gw.box

    def moment(unit: str) -> int:
        return int(box.sh(f"systemctl show {unit} -p ActiveEnterTimestampMonotonic --value"))

    # Правила загружены раньше, чем начала подниматься сеть.
    assert 0 < moment("xgw-net.service") <= moment("network-pre.target")
    assert moment("xgw-net.service") < moment("NetworkManager.service")
    assert "tproxy to 127.0.0.1:12345" in box.sh("nft list table ip xgw")
    assert "lan0:connected:xgw-lan" in box.sh("nmcli -t -f DEVICE,STATE,CONNECTION device")
    assert wait_for(lambda: _state(gw) == "HEALTHY", 90), _xgw(gw, "status").stdout
    assert wait_for(lambda: _exit_ip(gw) == VIA_VPN, 20)
    assert gw.stand.lan("dhcp", "eth0")["router"] == netns.GW_LAN_IP


def test_installed_daemon_sandbox_survives_restart(gw):
    """Проверяет действующий юнит демона и работу маршрута после его перезапуска."""
    from xgw.paths import Paths

    box = gw.box
    unit = "xgw.service"
    expected = {
        "ActiveState": "active",
        "SubState": "running",
        "UMask": "0077",
        "NoNewPrivileges": "yes",
        "PrivateTmp": "yes",
        "ProtectSystem": "strict",
        "ProtectHome": "read-only",
        "MemoryDenyWriteExecute": "yes",
    }

    def effective_daemon() -> str:
        output = box.run("systemctl", "show", unit,
                         *("-p" + key for key in (*expected, "MainPID"))).stdout
        fields = dict(line.split("=", 1) for line in output.splitlines())
        assert {key: fields.get(key) for key in expected} == expected
        pid = fields["MainPID"]
        assert pid.isdecimal() and int(pid) > 1, pid
        rows = box.run("cat", f"/proc/{pid}/status").stdout.splitlines()
        kernel = dict(line.split(":", 1) for line in rows if ":" in line)
        assert {key: kernel[key].strip() for key in ("Umask", "NoNewPrivs", "Seccomp")} == {
            "Umask": "0077", "NoNewPrivs": "1", "Seccomp": "2",
        }
        capabilities = (1 << 6) | (1 << 7) | (1 << 12) | (1 << 13)
        assert int(kernel["CapBnd"], 16) == capabilities, kernel["CapBnd"]
        return pid

    status_file = str(Paths(Path("/")).status_file)

    def fresh_snapshot(since: float) -> dict | None:
        # /run контейнера смонтирован отдельно от оверлея его корня.
        result = box.run("cat", status_file, check=False)
        if result.returncode != 0:
            return None
        snapshot = json.loads(result.stdout)
        if snapshot.get("daemon") and snapshot.get("updated", 0) > since:
            return snapshot
        return None

    def healthy(since: float) -> bool:
        snapshot = fresh_snapshot(since) or {}
        subscription = next(
            (entry for entry in snapshot.get("subscriptions", []) if entry["name"] == "stand"), {},
        )
        return (snapshot.get("state") == "HEALTHY"
                and (subscription.get("last_ok_ts") or 0) > since
                and not subscription.get("cache_reason"))

    configured = time.time()
    _prepare_daemon_restart_inputs(gw)
    assert wait_for(lambda: healthy(configured), 90), box.journal(unit)
    daemon = effective_daemon()
    xray = _xray_main_pid(box)
    assert _exit_ip(gw) == VIA_VPN

    started = time.time()
    box.run("systemctl", "restart", unit, timeout=120)
    # systemd может показать новый MainPID, пока дочерний процесс ещё готовится к exec.
    assert wait_for(lambda: fresh_snapshot(started), 60), box.journal(unit)
    assert effective_daemon() != daemon
    assert _xray_main_pid(box) == xray
    assert wait_for(lambda: healthy(started), 90), box.journal(unit)
    assert _xray_main_pid(box) == xray
    assert _exit_ip(gw) == VIA_VPN
    assert gw.stand.exit_ip("gw") == VIA_VPN


def test_installed_xray_metrics_are_group_only(gw):
    box = gw.box
    metrics_socket = "/run/xgw-xray/metrics.sock"
    applied = json.loads(box.run("cat", "/etc/xgw/xray/config.json").stdout)
    assert applied["metrics"] == {"tag": "metrics"}
    assert applied["routing"]["rules"][0] == {
        "type": "field", "inboundTag": ["xgw-metrics-in"], "outboundTag": "metrics",
    }
    probe = '''
import sys
from pathlib import Path
sys.path.insert(0, "/opt/xgw/lib")
from xgw.xraycore.metrics import fetch_metrics
try:
    snapshot = fetch_metrics(Path(sys.argv[1]), timeout=3)
except PermissionError:
    sys.exit(77)
assert "stats" in snapshot and "observatory" in snapshot
'''
    uid = box.run("id", "-u", "nobody").stdout.strip()
    gid = box.run("id", "-g", "nobody").stdout.strip()
    xray_gid = box.run("id", "-g", "xray").stdout.strip()
    assert gid != xray_gid
    reader = ["setpriv", f"--reuid={uid}", f"--regid={gid}", "--no-new-privs"]

    def assert_access() -> None:
        assert box.run("stat", "-c", "%U:%G %a", metrics_socket).stdout.strip() == "xray:xray 660"
        legacy_port = gw.stand.ports["metrics"]
        assert not box.run("ss", "-H", "-ltn", f"sport = :{legacy_port}").stdout.strip()
        command = ["python3", "-I", "-c", probe, metrics_socket]
        box.run(*reader, f"--groups={xray_gid}", *command)
        denied = box.run(*reader, "--clear-groups", *command, check=False)
        assert denied.returncode == 77, denied.stderr

    assert_access()
    xray = _xray_main_pid(box)
    box.run("systemctl", "stop", "xgw", "xgw-xray", timeout=120)
    box.run("test", "!", "-S", metrics_socket)
    restarted = time.time()
    box.run("systemctl", "start", "xgw-xray", "xgw", timeout=120)
    assert wait_for(lambda: box.run("test", "-S", metrics_socket, check=False).returncode == 0, 30)
    assert _xray_main_pid(box) != xray
    assert_access()

    def healthy() -> bool:
        result = box.run("cat", "/run/xgw/status.json", check=False)
        snapshot = json.loads(result.stdout) if result.returncode == 0 else {}
        return (snapshot.get("state") == "HEALTHY" and snapshot.get("updated", 0) > restarted)

    assert wait_for(healthy, 90), box.journal("xgw")
    assert wait_for(lambda: _exit_ip(gw) == VIA_VPN, 60), box.journal("xgw-xray")


def test_uninstall_returns_the_system_to_its_original_state(gw):
    box = gw.box
    result = _xgw(gw, "uninstall", "--yes", timeout=300)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "XGW удалён" in result.stdout and "✗" not in result.stdout

    after = _snapshot(box)
    for key, value in gw.before.items():
        assert after[key] == value, f"{key}:\n--- было\n{value}\n--- стало\n{after[key]}"
    # Подписка пользователя остаётся; служба DHCP и её конфиг — нет.
    assert (box.root / "etc/xgw/config.toml").exists()
    assert not (box.root / "etc/xgw/dnsmasq.conf").exists()
    assert box.run("systemctl", "is-active", "xgw-dhcp", check=False).stdout.strip() != "active"
    assert box.run("systemctl", "is-active", "dnsmasq", check=False).stdout.strip() != "active"
    assert not box.sh("pgrep -x xray || true")
    # Прежний профиль карты снова подключается сам.
    assert "old-lan:yes" in box.sh("nmcli -t -f NAME,AUTOCONNECT connection show")
    # Шлюза больше нет: устройство за ним в интернет не выходит.
    assert _exit_ip(gw) == ""


@pytest.mark.skipif(
    not (_RELEASE_ARCHIVE and _PREVIOUS_SOURCE),
    reason="нужны XGW_TEST_RELEASE_ARCHIVE и XGW_TEST_PREVIOUS_SOURCE",
)
def test_release_archive_install_upgrade_and_restore(request, tmp_path):
    """Проверяет опубликованный архив и возврат на прежний выпуск в отдельной системе."""
    from xgw import cores, zapret2_bundle
    from xgw.generator.singbox import bridge_target
    from xgw.install import UNIT_FILES
    from xgw.paths import Paths, atomic_write_bytes
    from xgw.watch.panel import PANEL_UI_FILES

    allow_newer = os.environ.get("XGW_TEST_ALLOW_NEWER_CORES") == "1"
    candidates = {"xray": XRAY_BIN}
    if SINGBOX_BIN:
        candidates["sing-box"] = SINGBOX_BIN
    staged = {}
    versions = {}
    for core, source in candidates.items():
        staged[core] = machine_mod.copy_core_files(
            core, Path(source), tmp_path / "cores" / core,
        )
        versions[core] = machine_mod.offline_core_version(
            core, staged[core], allow_newer=allow_newer,
        )
        print(f"RELEASE_CORE {core} {versions[core]}", flush=True)

    gw = request.getfixturevalue("gw")
    box = gw.box
    paths = Paths(box.root)
    if "sing-box" in staged:
        # The LAN request has a single eligible VPN exit that requires the bridge.
        gw.stand.add_singbox_server("hk", "hysteria2")
        gw.stand.set_subscription(("hk",))
    etc = box.root / "etc/xgw"
    config_file = etc / "config.toml"
    panel_file = etc / "panel.json"
    installed_code = box.root / "opt/xgw/lib/xgw"
    installed_gui = installed_code / "_desktop/vpn_ui"
    unit_dir = box.root / "etc/systemd/system"
    local_rollback = os.environ.get("XGW_TEST_RELEASE_LOCAL_UNIT_ROLLBACK") == "1"
    unit_transition = os.environ.get("XGW_TEST_RELEASE_UNIT_TRANSITION") == "1" or local_rollback
    sidebar_check = os.environ.get("XGW_TEST_RELEASE_GUI_SIDEBAR") == "1"
    gui_catalog = os.environ.get("XGW_TEST_RELEASE_GUI_CATALOG") == "1"
    gui_assets = os.environ.get("XGW_TEST_RELEASE_GUI_ASSETS") == "1"
    gui_window = os.environ.get("XGW_TEST_RELEASE_GUI_WINDOW") == "1"
    gui_locations = os.environ.get("XGW_TEST_RELEASE_GUI_LOCATIONS") == "1"
    youtube_ui = os.environ.get("XGW_TEST_RELEASE_YOUTUBE_SELECTIVE") == "1"
    panel_snapshot = os.environ.get("XGW_TEST_RELEASE_PANEL_SNAPSHOT") == "1"
    freepool_web = os.environ.get("XGW_TEST_RELEASE_FREEPOOL_WEB") == "1"
    selective_routes = os.environ.get("XGW_TEST_RELEASE_SELECTIVE_ROUTES") == "1"
    if selective_routes:
        assert freepool_web
        route_probe = (REPO / "docs/helpers/release_selective_probe.py").read_text(encoding="utf-8")
    pool_replies = os.environ.get("XGW_TEST_RELEASE_POOL_REPLIES") == "1"
    mobile_group = os.environ.get("XGW_TEST_RELEASE_MOBILE_GROUP") == "1"
    status_only = os.environ.get("XGW_TEST_RELEASE_STATUS_ONLY") == "1"
    subscription_picker = os.environ.get("XGW_TEST_RELEASE_SUBSCRIPTION_PICKER") == "1"
    hidden_subscription = os.environ.get("XGW_TEST_RELEASE_SUBSCRIPTION_HIDDEN") == "1"
    assert not hidden_subscription or subscription_picker
    assert not (status_only and subscription_picker)
    status_pair = status_only or subscription_picker
    if subscription_picker:
        picker_probe = (REPO / "docs/helpers/release_subscription_probe.py").read_text(
            encoding="utf-8")
    if status_pair:
        assert mobile_group and gui_assets
    if mobile_group:
        assert pool_replies and panel_snapshot
        mobile_probe = (REPO / "docs/helpers/release_mobile_probe.py").read_text(encoding="utf-8")
    if pool_replies:
        assert selective_routes and gui_catalog
        pool_probe = (REPO / "docs/helpers/release_pool_replies_probe.py").read_text(
            encoding="utf-8")
    if freepool_web:
        assert panel_snapshot and os.environ.get("XGW_TEST_RELEASE_PANEL_GATE") == "1"
    if panel_snapshot:
        from docs.helpers import release_panel_snapshot as snapshot_check

        assert youtube_ui
    if youtube_ui:
        assert os.environ.get("XGW_TEST_RELEASE_PANEL_HTTP") == "1"
        assert gui_catalog and gui_assets and sidebar_check
    assert not installed_code.exists()
    release = box.share / "archive"
    previous = box.share / "previous"
    with tarfile.open(Path(_RELEASE_ARCHIVE).resolve(), "r:gz") as archive:
        archive.extractall(release, filter="data")
    release /= "xgw"
    previous_source = Path(_PREVIOUS_SOURCE).resolve()
    for name in ("src", "packaging"):
        shutil.copytree(previous_source / name, previous / name)
    if (previous_source / "src/xgw/gui/proton-files.txt").is_file():
        shutil.copytree(previous_source / "vpn_ui", previous / "vpn_ui")
    shutil.copyfile(previous_source / "config.example.toml", previous / "config.example.toml")
    previous_bundle = previous_source / zapret2_bundle.RELATIVE
    if previous_bundle.is_dir():
        shutil.copytree(previous_bundle, previous / zapret2_bundle.RELATIVE)
    if status_pair:
        from docs.helpers import install_code_readiness as readiness

        old = readiness.manifest(previous)
        new = readiness.manifest(release)
        assert old.keys() == new.keys() and len(old) == 636
        changed = {readiness.PACKAGE / "watch/status.py"}
        if subscription_picker:
            from docs.helpers import release_web_rollback as audit

            changed.update(readiness.PACKAGE / name for name in ("gui/listing.py", "gui/pages.py"))
            desktop = readiness.PACKAGE / "_desktop"
            changed.update(desktop / path for path in audit.PICKER_FILES.values())
            changed.update(desktop / "vpn_ui/xgw" / name for name in ("sidebar.py", "catalog.py"))
        if hidden_subscription:
            changed.add(readiness.PACKAGE / "watch/panel.py")
        assert {name for name in old if old[name] != new[name]} == changed

    def put_cores():
        accepted = {}
        for core, source in staged.items():
            machine_mod.copy_core_files(core, source, cores.core_dir(paths, core))
            if versions[core] != cores.baseline(core):
                accepted[core] = {"accepted": versions[core]}
        paths.opt.chmod(0o755)
        # Фикстура воспроизводит состояние шлюза после штатной приёмки ядра.
        # Она записывается только в корне контейнера и убирается при uninstall.
        if accepted:
            cores.save_state(paths, accepted)

    def install(source):
        run = box.run("sh", str(source / "packaging/install.sh"), "--yes", check=False,
                      timeout=300)
        assert run.returncode == 0, run.stdout + run.stderr
        assert _active(gw) == dict.fromkeys(UNITS, "active")
        assert wait_for(lambda: _state(gw) == "HEALTHY", 90), _xgw(gw, "status").stdout
        assert wait_for(lambda: _exit_ip(gw) == VIA_VPN, 30)
        if "sing-box" in staged:
            _singbox_system_pid(box)
            state = json.loads(_xgw(gw, "status", "--json").stdout)
            member, = state["members"]
            assert member["core"] == "sing-box" and member["tag"].startswith("proxy-hk-")
            xray = json.loads(paths.xray_config_file.read_text(encoding="utf-8"))
            outbound, = (row for row in xray["outbounds"] if row["tag"] == member["tag"])
            bridge = bridge_target(outbound)
            assert bridge is not None
            peer, _variant = bridge
            singbox = json.loads(paths.singbox_config_file.read_text(encoding="utf-8"))
            inbound, = (row for row in singbox["inbounds"]
                        if (row.get("listen"), row.get("listen_port"))
                        == (peer["address"], peer["port"]))
            assert (inbound["type"], inbound["listen"]) == ("socks", "127.0.0.1")
            rule, = (row for row in singbox["route"]["rules"]
                     if inbound["tag"] in row.get("inbound", []))
            target, = (row for row in singbox["outbounds"] if row["tag"] == rule["outbound"])
            assert target["type"] == "hysteria2"
        for core, binary in staged.items():
            assert cores.core_bin(paths, core).read_bytes() == binary.read_bytes(), core
            if versions[core] != cores.baseline(core):
                assert cores.accepted(paths, core) == cores.parse(versions[core])

    def check_gui(source):
        manifest = source / "src/xgw/gui/proton-files.txt"
        if not manifest.is_file():
            assert not installed_gui.exists()
            return
        expected = manifest.read_text().splitlines()
        actual = sorted(p.relative_to(installed_gui).as_posix()
                        for p in installed_gui.rglob("*")
                        if p.is_file() and "__pycache__" not in p.parts)
        assert actual == sorted(expected)
        for name in expected:
            assert (installed_gui / name).read_bytes() == (source / "vpn_ui" / name).read_bytes()

    def check_release():
        check_gui(release)
        for name in PANEL_UI_FILES:
            asset = (release / "src/xgw/ui" / name).read_bytes()
            assert asset and (installed_code / "ui" / name).read_bytes() == asset, name
        for name in UNIT_FILES:
            assert (unit_dir / name).read_bytes() == (
                release / "packaging" / name
            ).read_bytes()
        zapret2_bundle.validate(box.root / "opt/xgw" / zapret2_bundle.RELATIVE)
        assert _panel_state(gw)["zapret2"]["mode"] == "off"

    def installed_units():
        return {name: (unit_dir / name).read_bytes() for name in UNIT_FILES}

    def unit_metadata(directory):
        result = {}
        for name in UNIT_FILES:
            info = (directory / name).stat()
            result[name] = (stat.S_IMODE(info.st_mode), info.st_uid, info.st_gid)
        return result

    def copy_units(destination, contents, metadata):
        for name, body in contents.items():
            mode, uid, gid = metadata[name]
            atomic_write_bytes(
                destination / name, body, mode=mode, owner=(uid, gid), strict_sync=True,
            )

    def model_local_fragments():
        omitted = {
            "xgw.service": {
                "MemoryDenyWriteExecute", "SystemCallErrorNumber", "SystemCallFilter", "UMask",
            },
            "xgw-core-recover@.service": {"CapabilityBoundingSet", "PrivateNetwork", "UMask"},
        }
        for name, keys in omitted.items():
            path = unit_dir / name
            lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
            assert keys <= {line.partition("=")[0] for line in lines}
            path.write_text("".join(line for line in lines if line.partition("=")[0] not in keys),
                            encoding="utf-8")
        net = unit_dir / "xgw-net.service"
        net.write_bytes(net.read_bytes() + b"\n# Simulated local comment.\n")
        box.run("systemctl", "daemon-reload")
        print("RELEASE_UNITS_LOCAL_MODEL_OK", flush=True)

    def check_release_unit_properties():
        def properties(unit, *keys):
            output = box.run("systemctl", "show", unit, *("-p" + key for key in keys)).stdout
            return dict(line.split("=", 1) for line in output.splitlines())

        assert properties("xgw.service", "ActiveState", "UMask", "MemoryDenyWriteExecute",
                          "NeedDaemonReload") == {
            "ActiveState": "active", "UMask": "0077", "MemoryDenyWriteExecute": "yes",
            "NeedDaemonReload": "no",
        }
        for kind in ("xray", "sing-box"):
            unit = f"xgw-core-recover@{kind}.service"
            effective = properties(
                unit, "PrivateNetwork", "UMask", "ReadWritePaths", "NeedDaemonReload",
            )
            assert effective["PrivateNetwork"] == "yes" and effective["UMask"] == "0077", unit
            assert effective["NeedDaemonReload"] == "no", unit
            writable = {path.removeprefix("-") for path in effective["ReadWritePaths"].split()}
            assert "/etc/xgw/xray" in writable, unit
        print("RELEASE_UNITS_EFFECTIVE_OK", flush=True)

    def check_panel_http(source, phase):
        if os.environ.get("XGW_TEST_RELEASE_PANEL_HTTP") != "1":
            return
        panel_url = f"http://127.0.0.1:{PANEL_PORT}"

        def check_assets(assets, *options):
            outputs = []
            requests = []
            for name, url, kind in assets:
                expected = (source / "src/xgw/ui" / name).read_bytes()
                assert expected and (installed_code / "ui" / name).read_bytes() == expected, (
                    phase, name,
                )
                response_body = box.share / f"served-{phase}-{name}"
                requests.extend(("--output", str(response_body), url))
                outputs.append((name, kind, response_body, expected))
            response = box.run(
                "curl", "--noproxy", "*", "--fail", "--silent", "--show-error",
                "--retry", "5", "--retry-connrefused", "--retry-max-time", "15",
                "--max-time", "10", "--write-out", "%{http_code}\n",
                *options, *requests, check=False, timeout=30 * len(outputs),
            )
            statuses = response.stdout.strip().splitlines()
            assert response.returncode == 0 and statuses == ["200"] * len(outputs), (
                phase, response.returncode, statuses,
            )
            for name, kind, response_body, expected in outputs:
                assert response_body.read_bytes() == expected, (phase, name)
                digest = hashlib.sha256(expected).hexdigest()
                print(f"RELEASE_PANEL_{kind} {phase} SHA256={digest}", flush=True)

        static = [("app.js", f"{panel_url}/app.js", "JS")]
        if freepool_web:
            static.append(("app.css", f"{panel_url}/app.css", "CSS"))
        if youtube_ui:
            static.extend([
                ("zapret2.js", f"{panel_url}/zapret2.js", "ZAPRET2_JS"),
                ("zapret2.css", f"{panel_url}/zapret2.css", "ZAPRET2_CSS"),
            ])
        check_assets(static)
        login = _xgw(gw, "panel", timeout=30)
        assert login.returncode == 0, (phase, "one-time panel URL")
        urls = [word for word in login.stdout.split() if word.startswith(f"{panel_url}/?login=")]
        assert len(urls) == 1, (phase, "one-time panel URL")
        # Fetch both pages in the same visit, without persisting the fixture's login.
        pages = [("index.html", urls[0], "HTML")]
        if youtube_ui:
            pages.append(("zapret2.html", f"{panel_url}/zapret2", "ZAPRET2_HTML"))
        check_assets(pages, "--location", "--max-redirs", "1", "--cookie-jar", "/dev/null")

    gui_stamps = {}
    marker_day = None

    def check_installed_interfaces(source, phase):
        check_panel_http(source, phase)
        if youtube_ui:
            panel_state = _panel_state(gw)
            card = panel_state["zapret2"]
            assert card["mode"] == "off" and card["without_vpn"] is False, phase
            if source == release or status_pair:
                assert card["youtube_scope"] is True, phase
            else:
                assert "youtube_scope" not in card, phase
            scope = "TRUE" if source == release or status_pair else "ABSENT"
            print(f"RELEASE_YOUTUBE_SCOPE {phase} SCOPE={scope} MODE=off", flush=True)
            if status_pair:
                nodes = panel_state["nodes"]
                counts = {key: len(panel_state[key]) for key in ("members", "spares")}
                matched = all(nodes.get(key) == value for key, value in counts.items())
                if source == release:
                    assert matched and counts["members"] > 0, phase
                print(f"RELEASE_STATUS_COUNTS {phase} {'MATCH' if matched else 'STALE'}",
                      flush=True)
        if gui_catalog:
            from docs.helpers import install_code_readiness as readiness

            expected_files = readiness.manifest(source)
            assert readiness.installed_matches(expected_files, box.root), phase
            bundle = zapret2_bundle.RELATIVE
            assert zapret2_bundle.validate(paths.opt / bundle) == (
                zapret2_bundle.validate(source / bundle)
            ), phase
            with closing(sqlite3.connect(paths.db_file.as_uri() + "?mode=ro", uri=True)) as db:
                assert db.execute("PRAGMA quick_check").fetchall() == [("ok",)], phase
                if panel_snapshot:
                    assert (marker_day is None) == (phase == "FRESH"), phase
                    rows = dict(db.execute(
                        "SELECT key, value FROM meta WHERE key IN (?, ?)",
                        (snapshot_check.BUDGET_KEY, snapshot_check.CHECK_KEY),
                    ))
                    marker = snapshot_check.verify(panel_state, rows, marker_day)
                    print(f"RELEASE_PANEL_SNAPSHOT {phase} META={marker} PIN=EMPTY EVENTS=OK",
                          flush=True)
            print(f"RELEASE_FILES {phase} MATCH={len(expected_files)} BUNDLE=MATCH DB=OK",
                  flush=True)
        if not (sidebar_check or gui_assets or gui_window or gui_locations or gui_catalog):
            return
        files = {}
        if sidebar_check:
            files["SIDEBAR"] = ("vpn_ui/xgw/sidebar.py", "_desktop/vpn_ui/xgw/sidebar.py")
        if gui_catalog:
            files["GUI_CATALOG"] = ("vpn_ui/xgw/catalog.py", "_desktop/vpn_ui/xgw/catalog.py")
        if youtube_ui:
            for label, name in (
                ("GUI_OPERATIONS", "gui/operations.py"),
                ("GUI_ZAPRET2", "gui/zapret2.py"),
                ("ZAPRET2_CONTROL", "watch/zapret2_control.py"),
                ("ZAPRET2_MANAGEMENT", "watch/zapret2_management.py"),
            ):
                files[label] = (f"src/xgw/{name}", name)
        if panel_snapshot:
            files["PANEL_CODE"] = ("src/xgw/watch/panel.py", "watch/panel.py")
            files["PANEL_NETCHECK"] = ("src/xgw/watch/panel_netcheck.py", "watch/panel_netcheck.py")
        if subscription_picker:
            for label, path in audit.PICKER_FILES.items():
                files[label] = (path, "_desktop/" + path)
        if status_pair:
            files["STATUS"] = ("src/xgw/watch/status.py", "watch/status.py")
        if selective_routes:
            files["ROUTE_BUILDER"] = ("src/xgw/generator/builder.py", "generator/builder.py")
            files["ROUTE_SELECTIVE"] = ("src/xgw/zapret2.py", "zapret2.py")
        if pool_replies:
            files["GUI_LISTING"] = ("src/xgw/gui/listing.py", "gui/listing.py")
            files["GUI_PAGES"] = ("src/xgw/gui/pages.py", "gui/pages.py")
        if gui_window:
            files["GUI_WINDOW"] = ("vpn_ui/xgw/window.py", "_desktop/vpn_ui/xgw/window.py")
        if gui_locations:
            files["GUI_LOCATIONS"] = ("vpn_ui/xgw/locations.py", "_desktop/vpn_ui/xgw/locations.py")
        if gui_assets:
            files.update({
                "LAUNCHER": ("vpn_ui/main_xgw.py", "_desktop/vpn_ui/main_xgw.py"),
                "GUI_MANIFEST": ("src/xgw/gui/proton-files.txt", "gui/proton-files.txt"),
                "GUI_MAP": (
                    "vpn_ui/assets/map_points.json", "_desktop/vpn_ui/assets/map_points.json"
                ),
            })
        expected = {}
        for label, (original, installed) in files.items():
            original_path = source / original
            installed_path = installed_code / installed
            if label == "GUI_LOCATIONS" and source == previous and not original_path.is_file():
                assert not installed_path.exists() and not installed_path.is_symlink(), (
                    phase, label
                )
                expected[label] = None
                continue
            contents = original_path.read_bytes()
            assert contents and installed_path.read_bytes() == contents, (phase, label)
            expected[label] = hashlib.sha256(contents).hexdigest()

        probe = """
import hashlib
import json
import sys
from importlib.util import find_spec
from pathlib import Path

sys.path.insert(0, "/opt/xgw/lib")
from xgw.gui.bundle import MANIFEST, import_root

package = Path("/opt/xgw/lib/xgw")
root = import_root()
assert root == package / "_desktop"
sys.path.insert(0, str(root))
paths = {label: package / name for label, name in json.loads(sys.argv[1]).items()}
observed = {
    label: hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
    for label, path in paths.items()
}
for label, module in (
    ("SIDEBAR", "vpn_ui.xgw.sidebar"),
    ("GUI_CATALOG", "vpn_ui.xgw.catalog"),
    ("GUI_BACKEND", "vpn_ui.xgw.backend"),
    ("GUI_OVERVIEW", "vpn_ui.xgw.overview"),
    ("GUI_LISTING", "xgw.gui.listing"),
    ("GUI_PAGES", "xgw.gui.pages"),
    ("GUI_WINDOW", "vpn_ui.xgw.window"),
    ("GUI_LOCATIONS", "vpn_ui.xgw.locations"),
    ("GUI_OPERATIONS", "xgw.gui.operations"),
    ("GUI_ZAPRET2", "xgw.gui.zapret2"),
    ("ZAPRET2_CONTROL", "xgw.watch.zapret2_control"),
    ("ZAPRET2_MANAGEMENT", "xgw.watch.zapret2_management"),
    ("PANEL_CODE", "xgw.watch.panel"),
    ("PANEL_NETCHECK", "xgw.watch.panel_netcheck"),
    ("STATUS", "xgw.watch.status"),
):
    if label not in paths:
        continue
    spec = find_spec(module)
    if observed[label] is None:
        assert spec is None
        continue
    assert spec is not None and spec.origin is not None
    assert Path(spec.origin).resolve() == paths[label]
if "LAUNCHER" in paths:
    from vpn_ui import main_xgw

    assert Path(main_xgw.__file__).resolve() == paths["LAUNCHER"]
    assert MANIFEST == paths["GUI_MANIFEST"]
    stamp = getattr(main_xgw, "_instance_stamp", None)
    observed["STAMP"] = stamp(False) if stamp is not None else None
print(json.dumps(observed))
"""
        arguments = json.dumps({label: installed for label, (_, installed) in files.items()})
        observed = json.loads(
            box.run("python3", "-I", "-B", "-c", probe, arguments, timeout=30).stdout
        )
        if gui_assets:
            stamp = observed.pop("STAMP")
            if source == release or gui_catalog:
                assert isinstance(stamp, str) and re.fullmatch(r"[a-f0-9]{16}", stamp), phase
                assert gui_stamps.setdefault(source, stamp) == stamp, phase
                if gui_catalog and source == previous:
                    assert stamp != gui_stamps[release], phase
            else:
                assert stamp is None, phase
            print(f"RELEASE_GUI_STAMP {phase} {stamp or 'LEGACY'}", flush=True)
        assert observed == expected, phase
        if selective_routes:
            policy = box.run("python3", "-I", "-B", "-c", route_probe, timeout=30).stdout.strip()
            assert policy == ("R2" if source == release or status_pair else "V020"), phase
            print(f"RELEASE_ROUTE_POLICY {phase} {policy}", flush=True)
        if pool_replies:
            replies = box.run("python3", "-I", "-B", "-c", pool_probe, timeout=30).stdout.strip()
            assert replies == ("FRESH_ONLY" if source == release or status_pair else "V020"), phase
            print(f"RELEASE_POOL_REPLIES {phase} {replies}", flush=True)
        if mobile_group:
            policy = box.run("python3", "-I", "-B", "-c", mobile_probe, timeout=30).stdout.strip()
            if source == release or status_pair:
                assert policy == "LOCKED" and panel_state["mobile_lists"] is False, phase
                assert panel_state["mobile_servers"] == [], phase
            else:
                assert policy == "V020" and "mobile_lists" not in panel_state, phase
                assert "mobile_servers" not in panel_state, phase
            print(f"RELEASE_MOBILE_GROUP {phase} {policy}", flush=True)
        if subscription_picker:
            result = box.run("python3", "-I", "-B", "-c", picker_probe, timeout=30).stdout.strip()
            assert result == ("NUMBERED" if source == release else "LEGACY"), phase
            print(f"RELEASE_SUBSCRIPTION_PICKER {phase} {result}", flush=True)
        if hidden_subscription:
            result = box.run("python3", "-I", "-B", "-c", picker_probe, "--hidden",
                             timeout=30).stdout.strip()
            assert result == ("FILTERED" if source == release else "LEGACY"), phase
            print(f"RELEASE_HIDDEN_SUBSCRIPTION {phase} {result}", flush=True)
        for label, checksum in observed.items():
            state = "ABSENT" if checksum is None else f"SHA256={checksum}"
            print(f"RELEASE_{label} {phase} {state}", flush=True)

    def check_rejected_asset(asset, phase, marker):
        def daemon_pid():
            return int(box.run("systemctl", "show", "xgw.service", "-p", "MainPID", "--value")
                       .stdout.strip())

        pid = daemon_pid()
        active = _active(gw)
        installed_index = installed_code / "ui/index.html"
        before_index = installed_index.read_bytes()
        contents = asset.read_bytes()
        asset.unlink()
        try:
            rejected = box.run("sh", str(release / "packaging/install.sh"), "--yes", "--force",
                               check=False, timeout=60)
            details = rejected.stdout + rejected.stderr
            assert rejected.returncode == 1 and asset.name in details, details
            if asset.parent == release / "src/xgw/ui":
                assert "веб-панели" in details, details
        finally:
            asset.write_bytes(contents)
        assert pid > 0 and daemon_pid() == pid and _active(gw) == active
        assert installed_index.read_bytes() == before_index
        if unit_transition:
            assert installed_units() == local_units
            if phase == "REJECTED":
                print("RELEASE_UNITS_REJECTED_UNCHANGED", flush=True)
        assert (config_file.read_bytes(), panel_file.read_bytes()) == settings
        assert _exit_ip(gw) == VIA_VPN
        check_installed_interfaces(previous, phase)
        print(marker, flush=True)

    def uninstall():
        run = _xgw(gw, "uninstall", "--yes", timeout=300)
        assert run.returncode == 0, run.stdout + run.stderr
        assert not installed_code.exists()
        assert _snapshot(box) == gw.before
        assert _exit_ip(gw) == ""

    etc.mkdir(exist_ok=True)
    shutil.copyfile(gw.stand.config_file, config_file)
    config_file.chmod(0o600)
    put_cores()
    panel_file.write_text('{"sticky": false}\n', encoding="utf-8")
    panel_file.chmod(0o600)
    settings = (config_file.read_bytes(), panel_file.read_bytes())

    install(release)
    check_release()
    check_installed_interfaces(release, "FRESH")
    print("RELEASE_FRESH_OK", flush=True)
    uninstall()
    assert (config_file.read_bytes(), panel_file.read_bytes()) == settings

    put_cores()
    install(previous)
    check_gui(previous)
    if panel_snapshot:
        # Only seed the existing DB in the nested stand. Never replace pre-existing rows.
        root = box.root
        if (root != machine_mod.BASE / "root" or not root.is_mount()
                or root.parent.parent != Path("/var/lib") or not root.parent.name.startswith("xgw-")
                or paths.db_file.resolve(strict=True) != root / "var/lib/xgw/state.db"):
            pytest.fail("panel fixture requires the mounted disposable stand")
        marker_day = int(time.time() // snapshot_check.DAY_SECONDS)
        uri = paths.db_file.as_uri() + "?mode=rw"
        with closing(sqlite3.connect(uri, uri=True, timeout=10)) as db, db:
            db.executemany("INSERT INTO meta (key, value) VALUES (?, ?)",
                           snapshot_check.markers(marker_day).items())
        print("RELEASE_PANEL_FIXTURE_SEEDED", flush=True)
    check_installed_interfaces(previous, "PREVIOUS")
    if unit_transition:
        model_local_fragments()
        local_units = installed_units()
        if local_rollback:
            local_metadata = unit_metadata(unit_dir)
            unit_backup = tmp_path / "local-units"
            unit_backup.mkdir(mode=0o700)
            copy_units(unit_backup, local_units, local_metadata)
            assert unit_metadata(unit_backup) == local_metadata
            print("RELEASE_UNITS_BACKUP_OK", flush=True)
    if os.environ.get("XGW_TEST_RELEASE_PANEL_GATE") == "1":
        check_rejected_asset(release / "src/xgw/ui/index.html", "REJECTED",
                             "RELEASE_INCOMPLETE_PANEL_REJECTED")
    if freepool_web:
        for suffix in ("css", "js"):
            label = f"PANEL_{suffix.upper()}"
            check_rejected_asset(release / "src/xgw/ui" / f"app.{suffix}",
                                 f"REJECTED_{label}", f"RELEASE_INCOMPLETE_{label}_REJECTED")
    if youtube_ui:
        for suffix in ("html", "css", "js"):
            label = f"ZAPRET2_{suffix.upper()}"
            check_rejected_asset(release / "src/xgw/ui" / f"zapret2.{suffix}",
                                 f"REJECTED_{label}", f"RELEASE_INCOMPLETE_{label}_REJECTED")
    if sidebar_check:
        check_rejected_asset(release / "vpn_ui/xgw/sidebar.py", "REJECTED_SIDEBAR",
                             "RELEASE_INCOMPLETE_GUI_REJECTED")
    if gui_catalog:
        check_rejected_asset(release / "vpn_ui/xgw/catalog.py", "REJECTED_GUI_CATALOG",
                             "RELEASE_INCOMPLETE_GUI_CATALOG_REJECTED")
    if gui_assets:
        check_rejected_asset(release / "vpn_ui/assets/map_points.json", "REJECTED_GUI_MAP",
                             "RELEASE_INCOMPLETE_GUI_MAP_REJECTED")
    if gui_window:
        check_rejected_asset(release / "vpn_ui/xgw/window.py", "REJECTED_GUI_WINDOW",
                             "RELEASE_INCOMPLETE_GUI_WINDOW_REJECTED")
    if gui_locations:
        check_rejected_asset(release / "vpn_ui/xgw/locations.py", "REJECTED_GUI_LOCATIONS",
                             "RELEASE_INCOMPLETE_GUI_LOCATIONS_REJECTED")

    install(release)
    check_release()
    if unit_transition:
        check_release_unit_properties()
    check_installed_interfaces(release, "UPGRADE")
    assert (config_file.read_bytes(), panel_file.read_bytes()) == settings
    print("RELEASE_UPGRADE_OK", flush=True)

    install(previous)
    check_gui(previous)
    check_installed_interfaces(previous, "RESTORE")
    if unit_transition:
        restored_units = installed_units()
        baseline_units = {name: (previous / "packaging" / name).read_bytes() for name in UNIT_FILES}
        assert restored_units == baseline_units
        assert restored_units != local_units
        print("RELEASE_UNITS_BASELINE_OK", flush=True)
    if local_rollback:
        saved = {name: (unit_backup / name).read_bytes() for name in UNIT_FILES}
        assert saved == local_units and unit_metadata(unit_backup) == local_metadata
        copy_units(unit_dir, saved, local_metadata)
        box.reboot(timeout=120)
        assert installed_units() == local_units and unit_metadata(unit_dir) == local_metadata
        assert wait_for(lambda: _active(gw) == dict.fromkeys(UNITS, "active"), 60), _active(gw)
        assert wait_for(lambda: _state(gw) == "HEALTHY", 90), _xgw(gw, "status").stdout
        assert wait_for(lambda: _exit_ip(gw) == VIA_VPN, 30)
        if "sing-box" in staged:
            _singbox_system_pid(box)
        check_installed_interfaces(previous, "LOCAL_RESTORE")
        print("RELEASE_UNITS_LOCAL_RESTORE_OK", flush=True)
    assert (installed_code / "install.py").read_bytes() == (
        previous / "src/xgw/install.py"
    ).read_bytes()
    assert (config_file.read_bytes(), panel_file.read_bytes()) == settings
    print("RELEASE_RESTORE_OK", flush=True)
    if "sing-box" in staged:
        print("RELEASE_LAN_SINGBOX_OK", flush=True)
    uninstall()
    assert (config_file.read_bytes(), panel_file.read_bytes()) == settings
    print("RELEASE_REMOVAL_OK", flush=True)


def test_machine_only_mode_without_a_second_card(gw):
    """Без LAN-карты XGW защищает только саму машину: ни dnsmasq, ни профиля LAN,
    ни правил ufw — и удаление так же возвращает всё на место."""
    box, stand = gw.box, gw.stand
    stand.write_config(capture=True)
    text = stand.config_file.read_text(encoding="utf-8").replace(
        'lan_if = "lan0"', 'lan_if = ""'
    )
    config = box.root / "etc/xgw/config.toml"
    config.parent.mkdir(parents=True, exist_ok=True)
    config.write_text(text, encoding="utf-8")
    config.chmod(0o600)
    _put_xray(box)

    result = _install(gw, "--yes")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "XGW установлен." in result.stdout and "Роутер:" not in result.stdout
    capture = next((line for line in result.stdout.splitlines() if "• перехват:" in line), "")
    assert "эта машина" in capture and "сеть lan0" not in capture
    assert box.run("systemctl", "is-active", "xgw-net", "xgw-xray", "xgw",
                   check=False).stdout.split() == ["active"] * 3
    assert "xgw-lan" not in box.sh("nmcli -t -f NAME connection show")
    assert not (box.root / "etc/dnsmasq.d/xgw.conf").exists()
    assert not (box.root / "etc/xgw/dnsmasq.conf").exists()
    assert not (box.root / "etc/sysctl.d/90-xgw.conf").exists()
    assert box.sh("cat /proc/sys/net/ipv4/ip_forward").strip() == "0"
    assert box.sh("ufw status") == gw.before["ufw"]  # правила ufw для LAN не нужны
    table = box.sh("nft list table ip xgw")
    assert "chain output" in table and "tproxy to 127.0.0.1:12345" in table
    assert "lan0" not in table and "masquerade" not in table

    assert wait_for(lambda: _state(gw) == "HEALTHY", 60), _xgw(gw, "status").stdout
    assert stand.exit_ip("gw") == VIA_VPN  # трафик самой машины — через VPN
    assert stand.exit_ip("gw", "--mark", "2") == DIRECT  # метка mark_bypass — напрямую
    assert "Перехват: включён — эта машина" in _xgw(gw, "status").stdout

    removed = _xgw(gw, "uninstall", "--yes", "--purge", timeout=300)
    assert removed.returncode == 0, removed.stdout + removed.stderr
    after = _snapshot(box)
    for key, value in gw.before.items():
        assert after[key] == value, f"{key}:\n--- было\n{value}\n--- стало\n{after[key]}"
    assert not (box.root / "etc/xgw").exists()  # --purge убирает и конфиг
    assert stand.exit_ip("gw") == DIRECT


def test_ipv6_of_the_machine_goes_through_vpn_on_the_installed_system(gw):
    """network.ipv6 = "proxy" на настоящей системе (systemd, NetworkManager): установка
    оставляет IPv6 на WAN включённым, службы открывают TPROXY-inbound на ::1 под
    песочницей, трафик IPv6 самой машины идёт через VPN, демон возвращает пропавшую
    таблицу, а удаление возвращает систему в прежнее состояние."""
    box, stand = gw.box, gw.stand
    # IPv6 на стыке «интернета» и машины. Роутера с RA в контейнере нет, поэтому
    # адреса и маршрут ставятся вручную — NetworkManager их не трогает, пока профиль цел.
    enable = stand.run_in("inet", "sysctl", "-qw", "net.ipv6.conf.eth0.disable_ipv6=0")
    assert enable.returncode == 0, enable.stderr
    for address in (netns.INET_IP6, netns.INET_DNS_IP6):
        machine_mod._run(["ip", "-n", machine_mod.INET_NS, "-6", "addr", "replace",
                          f"{address}/64", "dev", "eth0", "nodad"])
    # IPv6 на wan0 мог остаться выключенным после прошлых проверок (ipv6 = off): на
    # NetworkManager 1.46 профиль после удаления XGW возвращается, а карта — только после
    # перезагрузки (ASSUMPTIONS, п. 168). Проверке нужен IPv6, включаем его явно.
    box.sh("sysctl -qw net.ipv6.conf.wan0.disable_ipv6=0")
    box.sh(f"ip -6 addr replace {netns.GW_WAN_IP6}/64 dev wan0 nodad "
           f"&& ip -6 route replace default via {netns.INET_IP6}")
    stand._spawn(
        "origin6", "inet",
        [sys.executable, str(HERE / "origin.py"), "--host", netns.INET_IP6,
         "--port", str(stand.origin_port)],
        "READY",
    )
    direct = stand.client("gw", "get", f"http://[{netns.INET_IP6}]:{stand.origin_port}/trace")
    assert direct.get("status") == 200 and f"ip={DIRECT6}" in direct.get("body", "").splitlines(), (
        direct, box.sh(f"ip -6 addr show dev wan0; ip -6 route get {netns.INET_IP6}", check=False),
    )

    stand.write_config(capture=True, ipv6="proxy")
    text = stand.config_file.read_text(encoding="utf-8").replace('lan_if = "lan0"', 'lan_if = ""')
    box.sh("mkdir -p /etc/xgw")
    (box.root / "etc/xgw/config.toml").write_text(text, encoding="utf-8")
    _put_xray(box)
    box.sh("chmod 600 /etc/xgw/config.toml")

    result = _install(gw, "--yes")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "IPv6 самой машины пойдёт через Xray" in result.stdout
    assert "будет отключён" not in result.stdout
    assert wait_for(lambda: _state(gw) == "HEALTHY", 60), _xgw(gw, "status").stdout

    # IPv6 на WAN не тронут (в отличие от ipv6 = off), перехват собран и загружен.
    assert box.sh("nmcli -g ipv6.method connection show stand-wan").strip() == "auto"
    table6 = box.sh("nft list table ip6 xgw6")
    assert "tproxy to [::1]:12345" in table6 and "chain loopback_guard" in table6
    assert "fwmark 0x1 lookup 100" in box.sh("ip -6 rule show")
    assert "[::1]:12345" in box.sh("ss -ltnH 'sport = :12345'")  # inbound открыт службой xray
    assert "tproxy-in6" in box.sh("cat /etc/xgw/xray/config.json")

    assert stand.exit_ip6("gw") == VIA_VPN6  # трафик IPv6 самой машины — через VPN
    assert stand.exit_ip6("gw", "--mark", "2") == DIRECT6  # метка mark_bypass — напрямую
    assert stand.exit_ip("gw") == VIA_VPN  # IPv4 — как раньше
    status = _xgw(gw, "status", "--json")
    assert json.loads(status.stdout)["capture"]["ipv6"] is True
    diag = _xgw(gw, "diag")
    assert "IPv6: IPv6 самой машины идёт через Xray" in diag.stdout, diag.stdout

    # Таблица пропала («чужой» сбой): демон возвращает её сам, и IPv6 снова под перехватом.
    box.sh("nft delete table ip6 xgw6")
    assert wait_for(lambda: "xgw6" in box.sh("nft list tables"), 40, step=2), box.journal("xgw")
    assert wait_for(lambda: stand.exit_ip6("gw") == VIA_VPN6, 20)

    removed = _xgw(gw, "uninstall", "--yes", "--purge", timeout=300)
    assert removed.returncode == 0, removed.stdout + removed.stderr
    after = _snapshot(box)
    for key, value in gw.before.items():
        assert after[key] == value, f"{key}:\n--- было\n{value}\n--- стало\n{after[key]}"
    assert "xgw6" not in box.sh("nft list tables")
    assert stand.exit_ip6("gw") == DIRECT6


def test_tun_method_on_the_installed_system(gw):
    """capture.method = "tun" на настоящей системе: интерфейс создаёт XGW до Xray, Xray
    от пользователя xray подключается к нему под песочницей systemd, трафик машины идёт
    через VPN, при остановке Xray закрыт (а не мимо), после перезагрузки всё на месте, а
    удаление убирает и интерфейс."""
    box, stand = gw.box, gw.stand
    stand.write_config(capture=True, method="tun")
    text = stand.config_file.read_text(encoding="utf-8").replace('lan_if = "lan0"', 'lan_if = ""')
    box.sh("mkdir -p /etc/xgw")
    (box.root / "etc/xgw/config.toml").write_text(text, encoding="utf-8")
    _put_xray(box)
    box.sh("chmod 600 /etc/xgw/config.toml")

    result = _install(gw, "--yes")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "TUN: постоянный интерфейс xgwtun0" in result.stdout
    assert wait_for(lambda: _state(gw) == "HEALTHY", 60), _xgw(gw, "status").stdout
    # Роутера нет — сон остаётся как был: без интернета уснувшая машина никого не оставит.
    assert "сон не трогается" in result.stdout and "сон замаскирован" not in result.stdout
    assert "masked" not in box.sh("systemctl is-enabled sleep.target suspend.target || true")

    link = box.sh("ip -d -br link show xgwtun0")
    assert "LOWER_UP" in link and "tun" in box.sh("ip -d link show xgwtun0")  # Xray подключён
    _assert_xray_service(box)
    rules = box.sh("ip rule show")
    assert "fwmark 0x1 iif lo lookup 101" in rules
    # Контейнеры Docker — меткой mark_containers в ту же таблицу TUN; TPROXY (таблица 100)
    # не нужен никому: LAN нет.
    assert "fwmark 0x3 lookup 101" in rules and "lookup 100" not in rules
    table = box.sh("ip route show table 101")
    assert "default dev xgwtun0" in table and "blackhole default metric 4096" in table
    nft_table = box.sh("nft list table ip xgw")
    prerouting = nft_table.split("chain prerouting {")[1].split("}")[0]
    assert "tproxy" not in prerouting and '"lo"' not in prerouting  # самой машине TPROXY не нужен
    containers = nft_table.split("chain containers {")[1].split("chain prerouting")[0]
    assert "tproxy" not in containers and "meta mark set 0x" in containers
    assert "tun-in" in box.sh("cat /etc/xgw/xray/config.json")

    assert stand.exit_ip("gw") == VIA_VPN  # трафик самой машины — через VPN
    assert stand.exit_ip("gw", "--mark", "2") == DIRECT  # метка mark_bypass — напрямую
    assert json.loads(_xgw(gw, "status", "--json").stdout)["capture"]["tun"] is True
    assert "через TUN" in _xgw(gw, "status").stdout
    diag = _xgw(gw, "diag").stdout
    assert "TUN: /dev/net/tun есть; интерфейс xgwtun0" in diag, diag
    assert "Сон: роутера нет (network.lan_if пуст) — сон не трогается" in diag, diag

    # Остановили Xray: интерфейс постоянный, поэтому трафик закрыт, а не уходит мимо VPN.
    # Вернули — он подключается к тому же интерфейсу, и ничего больше делать не нужно.
    index = box.sh("cat /sys/class/net/xgwtun0/ifindex").strip()
    box.sh("systemctl stop xgw")  # демон не должен сам поднять Xray посреди проверки
    box.sh("systemctl stop xgw-xray")
    # 26.3.27 оставляет интерфейс поднятым (NO-CARRIER), 26.10.10 выключает его: маршрут
    # через него пропадает, а запросы машины — в чёрную дыру, не мимо VPN. После запуска
    # xgw-xray.service маршрут возвращает сам (xgw net tun).
    assert "LOWER_UP" not in box.sh("ip link show xgwtun0")
    assert stand.exit_ip("gw") == ""
    box.sh("systemctl start xgw-xray")
    assert wait_for(lambda: stand.exit_ip("gw") == VIA_VPN, 40, step=2)
    assert box.sh("cat /sys/class/net/xgwtun0/ifindex").strip() == index
    box.sh("systemctl start xgw")

    # Перезагрузка: xgw-net.service создаёт интерфейс раньше Xray, и тот его не теряет.
    box.reboot()
    assert wait_for(lambda: _state(gw) == "HEALTHY", 120), _xgw(gw, "status").stdout
    assert wait_for(lambda: stand.exit_ip("gw") == VIA_VPN, 30, step=2)
    box.sh("systemctl stop xgw")
    box.sh("systemctl stop xgw-xray")
    assert "xgwtun0" in box.sh("ip -br link")  # создан XGW, а не Xray — иначе исчез бы
    assert stand.exit_ip("gw") == ""
    box.sh("systemctl start xgw-xray")
    assert wait_for(lambda: stand.exit_ip("gw") == VIA_VPN, 40, step=2)
    box.sh("systemctl start xgw")

    removed = _xgw(gw, "uninstall", "--yes", "--purge", timeout=300)
    assert removed.returncode == 0, removed.stdout + removed.stderr
    assert "интерфейс TUN убраны" in removed.stdout
    after = _snapshot(box)
    for key, value in gw.before.items():
        assert after[key] == value, f"{key}:\n--- было\n{value}\n--- стало\n{after[key]}"
    assert "does not exist" in after["tun link"] or "Cannot find" in after["tun link"]
    assert stand.exit_ip("gw") == DIRECT
