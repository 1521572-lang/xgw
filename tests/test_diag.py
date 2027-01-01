"""`xgw diag` на подставной системе: вердикты и советы."""

import json
import sys
from pathlib import Path

import fakexray
import pytest
from fakesys import FakeSystem

from xgw import config, diag, nfqws2
from xgw.diag import FAIL, OK, WARN, Diag
from xgw.net import nm, sysctl, ufw
from xgw.net.cmd import CommandError
from xgw.paths import Paths
from xgw.store import Store
from xgw.watch import status

LINUX = sys.platform.startswith("linux")


class Box:
    def __init__(self, tmp_path: Path) -> None:
        self.paths = Paths(root=tmp_path)
        self.paths.ensure()
        self.paths.config_file.write_text("# конфиг\n", encoding="utf-8")
        self.paths.config_file.chmod(0o600)
        self.system = FakeSystem()
        self.cfg = config.Config()
        self.cfg.network.lan_if = "lan0"
        self.release = tmp_path / "os-release"
        self.release.write_text(
            'PRETTY_NAME="Ubuntu 24.04.5 LTS"\nID=ubuntu\nVERSION_ID="24.04"\n', encoding="utf-8"
        )
        self.kwargs: dict = {}

    def diag(self, **kwargs) -> Diag:
        options = {
            "runner": self.system, "net": False, "which": lambda name: f"/usr/bin/{name}",
            "is_root": True, "os_release": self.release, "port_free": lambda port: True,
        }
        options.update(self.kwargs)
        options.update(kwargs)
        return Diag(self.cfg, self.paths, **options)

    def installed(self) -> None:
        self.paths.systemd_dir.mkdir(parents=True, exist_ok=True)
        (self.paths.systemd_dir / "xgw.service").write_text("[Service]\n", encoding="utf-8")


@pytest.fixture()
def box(tmp_path, monkeypatch):
    monkeypatch.delenv("XGW_XRAY_BIN", raising=False)
    monkeypatch.setattr(diag.validate.shutil, "which", lambda name: None)
    return Box(tmp_path)


def _by_name(checks) -> dict[str, list]:
    result: dict[str, list] = {}
    for check in checks:
        result.setdefault(check.name, []).append(check)
    return result


def test_render_counts_levels_and_shows_advice():
    text = diag.render([
        diag.Check("Xray", OK, "версия 26.3.27"),
        diag.Check("Сон", WARN, "не замаскирован", "sudo xgw install"),
        diag.Check("Порты", FAIL, "заняты"),
    ])
    assert "OK    Xray: версия 26.3.27" in text
    assert "WARN  Сон: не замаскирован\n      → sudo xgw install" in text
    assert text.endswith("Итог: OK — 1, WARN — 1, FAIL — 0".replace("FAIL — 0", "FAIL — 1"))


GRO_LISTING = ("generic-receive-offload: on\n"
               "rx-udp-gro-forwarding: on [requested off]\n"
               "rx-gro-list: off [fixed]\n")


def test_diag_reads_quic_buffers_and_wan_qdiscs_without_writing(box, tmp_path):
    read_limit, write_limit = sysctl.QUIC_BUFFERS
    (tmp_path / read_limit).parent.mkdir(parents=True)
    sysctl.write(read_limit, "212992", tmp_path)
    sysctl.write(write_limit, str(sysctl.QUIC_BUFFER_MIN), tmp_path)
    box.cfg.network.wan_if = "wan0"
    box.cfg.network.quic_buffer_tuning = True
    commands = []

    def runner(argv, **kwargs):
        if argv[0] == "tc":
            commands.append(argv)
            return '[{"kind":"cake","root":true},{"kind":"ingress"}]'
        return box.system(argv, **kwargs)

    checks = _by_name(box.diag(runner=runner, proc_sys=tmp_path).run())
    read, = checks["Буферы QUIC net.core.rmem_max"]
    write, = checks["Буферы QUIC net.core.wmem_max"]
    sqm, = checks["SQM WAN"]
    assert read.level == WARN and "212992 байт" in read.text
    assert write.level == OK and write.text == "8388608 байт"
    assert sqm.level == OK and sqm.text == "wan0: cake, ingress"
    assert commands == [["tc", "-j", "qdisc", "show", "dev", "wan0"]]
    assert sysctl.quic_buffer_size(read_limit, tmp_path) == 212992


def test_diag_marks_absent_or_invalid_buffer_and_unreadable_qdisc(box, tmp_path):
    read_limit, _ = sysctl.QUIC_BUFFERS
    (tmp_path / read_limit).parent.mkdir(parents=True)
    sysctl.write(read_limit, "invalid", tmp_path)
    box.cfg.network.wan_if = "wan0"
    checker = box.diag(proc_sys=tmp_path, runner=lambda *_args, **_kwargs: "null")
    assert [check.level for check in checker._quic_buffers()] == [WARN, WARN]
    assert checker._wan_sqm() == [diag.Check("SQM WAN", WARN, "дисциплина очереди не прочитана")]
    checker = box.diag(which=lambda _: None)
    assert checker._wan_sqm() == [diag.Check("SQM WAN", WARN, "tc недоступен")]


def test_diag_reads_gro_on_routing_interfaces_without_writing(box):
    box.cfg.network.wan_if = "primary"
    requested = []

    def runner(argv, **kwargs):
        if argv == ["ip", "-j", "route", "show", "default"]:
            return json.dumps([{"dev": "primary"}, {"dev": "lo"}, {"dev": 9}, {
                "nexthops": [{"dev": "multipath"}, {"dev": "lan0"}, {"dev": "primary"}],
            }])
        if argv == ["ip", "-j", "-6", "route", "show", "default"]:
            return json.dumps([{"dev": "ipv6-wan"}, {"dev": "tailscale0"}, {
                "dev": box.cfg.capture.tun_name,
            }])
        if argv[0] == "ethtool":
            assert argv[1] == "-k"
            requested.append(argv[2])
            if argv[2] == "ipv6-wan":
                raise CommandError("private diagnostic detail")
            return GRO_LISTING
        return box.system(argv, **kwargs)

    checks = box.diag(runner=runner, is_root=False).run()
    result = {check.name: check for check in checks if check.name.startswith("UDP GRO")}
    assert requested == ["primary", "multipath", "lan0", "ipv6-wan"]
    assert set(result) == {f"UDP GRO {name}" for name in requested}
    assert result["UDP GRO primary"].level == OK
    assert "rx-udp-gro-forwarding=on" in result["UDP GRO primary"].text
    assert "rx-gro-list=off [fixed]" in result["UDP GRO primary"].text
    assert result["UDP GRO ipv6-wan"].level == WARN
    assert "private diagnostic detail" not in result["UDP GRO ipv6-wan"].text


@pytest.mark.parametrize(("listing", "message"), [
    (GRO_LISTING.replace("generic-receive-offload: on", "generic-receive-offload: off"),
     "generic-receive-offload=off"),
    (GRO_LISTING.replace("rx-gro-list: off", "rx-gro-list: on"), "rx-gro-list=on [fixed]"),
    ("generic-receive-offload: on\nrx-gro-list: off\n", "rx-udp-gro-forwarding=нет данных"),
    (GRO_LISTING + "rx-gro-list: on\n", "ethtool не вернул достоверные флаги"),
])
def test_gro_unknown_or_unfavorable_flags_warn(box, listing, message):
    box.cfg.capture.lan = False
    box.cfg.network.wan_if = "wan0"
    calls = []

    def runner(argv, **kwargs):
        calls.append(argv)
        return listing if argv[0] == "ethtool" else "[]"

    check, = box.diag(runner=runner)._udp_gro()
    assert check.level == WARN and message in check.text
    assert [argv for argv in calls if argv[0] == "ethtool"] == [["ethtool", "-k", "wan0"]]


def test_gro_reads_but_preserves_the_engine_journal(box):
    box.cfg.capture.lan = False
    box.cfg.network.wan_if = "wan0"
    journal = box.paths.run / nfqws2.OFFLOAD_JOURNAL
    journal.parent.mkdir(parents=True, exist_ok=True)
    original = json.dumps({
        "schema": 1, "interface": "wan0", "ifindex": 10, "address": "test",
        "flags": {"generic-receive-offload": True},
    })
    journal.write_text(original)

    def runner(argv, **kwargs):
        if argv[0] == "ip":
            return "[]"
        assert argv == ["ethtool", "-k", "wan0"]
        return GRO_LISTING

    check, = box.diag(runner=runner)._udp_gro()
    assert "есть снимок флагов Engine" in check.text
    assert journal.read_text() == original
    checker = box.diag(runner=runner, which=lambda name: None)
    assert checker._udp_gro() == [diag.Check("UDP GRO", WARN, "ethtool недоступен")]


@pytest.mark.parametrize("loaded,level", [(True, OK), (False, FAIL), (None, WARN)])
def test_independent_barrier_diagnostic(box, monkeypatch, loaded, level):
    box.installed()

    class CaptureStub:
        def __init__(self, *args, **kwargs):
            pass

        def mode(self):
            return "on"

        def guard_loaded(self):
            return loaded

    monkeypatch.setattr(diag, "Capture", CaptureStub)
    monkeypatch.setattr(diag.nft, "listing", lambda *args, **kwargs:
                        "counter packets 2 bytes 100\ncounter packets 3 bytes 200")
    check = box.diag()._barrier()[0]
    assert check.level == level
    if loaded:
        assert "5" in check.text and "соответствуют" in check.text
    elif loaded is None:
        assert "неизвестно" in check.text


def test_core_identity_checks_running_uid_and_all_capability_sets(box, monkeypatch, tmp_path):
    import pwd
    from types import SimpleNamespace

    box.installed()
    box.paths.singbox_config_file.write_text("{}", encoding="utf-8")
    monkeypatch.setattr(pwd, "getpwnam", lambda name: SimpleNamespace(pw_uid=910))
    proc = tmp_path / "proc" / "123"
    proc.mkdir(parents=True)
    props = "User=xgw-singbox\nMainPID=123\n"

    def runner(argv, **kwargs):
        if argv[:3] == ["systemctl", "show", "xgw-singbox.service"]:
            return props
        return box.system(argv, **kwargs)

    def write_status(uids="910 910 910 910", bounding="0", no_new_privs="1"):
        (proc / "status").write_text(
            f"Uid:\t{uids}\nCapInh:\t0\nCapEff:\t0\nCapPrm:\t0\nCapAmb:\t0\n"
            f"CapBnd:\t{bounding}\nNoNewPrivs:\t{no_new_privs}\n",
            encoding="utf-8",
        )

    write_status()
    checker = box.diag(runner=runner, proc=proc.parent)
    monkeypatch.setattr(diag.Capture, "mode", lambda _self: "off")
    assert checker._core_users()[0].level == OK
    write_status(bounding="1000")
    assert checker._core_users()[0].level == FAIL
    write_status(uids="0 910 910 910")
    assert checker._core_users()[0].level == FAIL
    write_status(no_new_privs="0")
    assert checker._core_users()[0].level == FAIL
    write_status()
    monkeypatch.setattr(diag.Capture, "mode", lambda _self: "on")
    for value, level in ((True, OK), (False, FAIL), (None, WARN)):
        monkeypatch.setattr(diag.nft, "singbox_output_exempt", lambda *_args, value=value: value)
        assert checker._core_users()[-1].level == level
    (proc / "status").unlink()
    assert checker._core_users()[0].level == WARN


@pytest.mark.skipif(not LINUX, reason="остальные проверки идут только в Linux")
def test_clean_machine_before_install_has_no_failures(box):
    checks = box.diag().run()
    assert not [check for check in checks if check.level == FAIL], diag.render(checks)
    by_name = _by_name(checks)
    assert by_name["Система"][0].level == OK and "Ubuntu 24.04.5" in by_name["Система"][0].text
    assert "сеть lan0 и эта машина" in by_name["Конфиг"][0].text
    assert by_name["Xray"][0].level == WARN and "xgw install загрузит" in by_name["Xray"][0].advice
    assert by_name["Ядро"][0].level == OK
    assert by_name["Файрвол"][0].level == OK
    assert "создаст установка" in by_name["LAN"][0].text
    assert by_name["Порты"][0].level == OK
    assert "Xray API" not in by_name and "Службы" not in by_name  # до установки нечего
    # Правила проверяются в отдельном пространстве имён, а не в сети машины.
    assert ("unshare", "-n", "nft", "-f", "-") in box.system.calls
    assert not box.system.kernel.tables


def test_not_linux_is_a_failure(box, monkeypatch):
    monkeypatch.setattr(diag.sys, "platform", "freebsd14")
    checks = box.diag()._system()
    assert checks[0].level == FAIL and "только в Linux" in checks[0].text


def test_other_system_and_no_root_are_warnings(box, monkeypatch):
    monkeypatch.setattr(diag.sys, "platform", "linux")
    box.release.write_text('PRETTY_NAME="Debian 13"\nID=debian\nVERSION_ID="13"\n')
    checks = box.diag(is_root=False)._system()
    assert [check.level for check in checks] == [WARN, WARN]
    assert "рабочая система XGW — Ubuntu 24.04 LTS" in checks[0].text
    assert checks[1].advice == "sudo xgw diag"
    assert box.diag(is_root=False)._kernel() == []


@pytest.mark.parametrize("version", ["24.04", "26.04"])
def test_tested_ubuntu_releases_are_ok(box, monkeypatch, version):
    # Отчёты с настоящей машины (Ubuntu 24.04.5) шли с лишним WARN с 0.1.4.
    monkeypatch.setattr(diag.sys, "platform", "linux")
    box.release.write_text(
        f'PRETTY_NAME="Ubuntu {version}.5 LTS"\nID=ubuntu\nVERSION_ID="{version}"\n')
    check = box.diag()._system()[0]
    assert check.level == OK and check.text.startswith(f"Ubuntu {version}.5 LTS, Python")
    assert ("стенд разработки" in check.text) == (version == "26.04")
    box.release.write_text('PRETTY_NAME="Ubuntu 22.04"\nID=ubuntu\nVERSION_ID="22.04"\n')
    assert box.diag()._system()[0].level == WARN


def test_config_problems(box):
    missing = box.diag(config_error="конфиг не найден: /etc/xgw/config.toml")._config()[0]
    assert missing.level == FAIL and "xgw install создаст" in missing.advice
    checks = box.diag(config_warnings=["неизвестный ключ xray.foo проигнорирован"])._config()
    assert checks[0].level == WARN and "xray.foo" in checks[0].text
    if LINUX:
        box.paths.config_file.chmod(0o644)
        check = box.diag()._config()[0]
        assert check.level == WARN and "chmod 600" in check.advice


def test_missing_programs(box):
    missing = box.diag(which=lambda name: None if name == "nmcli" else "/usr/bin/x")._programs()
    assert missing[0].level == FAIL and "nmcli" in missing[0].text
    later = box.diag(which=lambda name: None if name in ("nft", "dnsmasq") else "/x")._programs()
    assert later[0].level == WARN and "nftables, dnsmasq-base" in later[0].text
    # DHCP раздаёт своя служба xgw-dhcp: хватает программы из dnsmasq-base, пакет dnsmasq
    # со штатной службой не нужен.
    assert box.diag()._programs()[0].level == OK
    box.cfg.network.lan_if = ""
    solo = box.diag(which=lambda name: None if name == "nmcli" else "/x")
    assert solo._programs()[0].level == OK  # для одной машины они не нужны


def test_xray_version_and_get_probe_support(box, monkeypatch):
    box.paths.xray_dir.mkdir(parents=True)
    box.paths.xray_bin.write_bytes(b"...httpMethod...")
    instance = box.diag()
    expected = diag.binary.parse_version(config.XRAY_VERSION)
    monkeypatch.setattr(diag.binary, "installed_version", lambda path: expected)
    assert instance._xray()[0].level == OK
    monkeypatch.setattr(diag.binary, "installed_version", lambda path: (25, 6, 8))
    old = instance._xray()[0]
    assert old.level == FAIL and "ниже 25.7.23" in old.text and "update-xray" in old.advice
    monkeypatch.setattr(diag.binary, "installed_version", lambda path: None)
    assert "не запускается" in instance._xray()[0].text
    monkeypatch.setattr(diag.binary, "installed_version", lambda path: expected)
    box.paths.xray_bin.write_bytes(b"xray without the field")
    assert "httpMethod в бинарнике нет" in instance._xray()[0].text


@pytest.mark.parametrize("version", [(26, 10, 21), (26, 10, 10), (27, 1, 1)])
def test_xray_unaccepted_version_is_a_failure(box, monkeypatch, version):
    """Диагностика различает состояние до установки и установленный выпуск."""
    box.paths.xray_dir.mkdir(parents=True)
    box.paths.xray_bin.write_bytes(b"...httpMethod...")
    monkeypatch.setattr(diag.binary, "installed_version", lambda path: version)
    other = box.diag()._xray()[0]
    assert other.level == FAIL and f"XGW работает только с Xray {config.XRAY_VERSION}" in other.text
    assert other.advice == "sudo xgw update-xray"
    before = box.diag(preinstall=True)._xray()[0]
    assert before.level == WARN and before.advice == "установка поставит нужную версию"
    box.cfg.xray.version = "latest"
    assert box.diag()._xray()[0].level == FAIL
    expected = diag.binary.parse_version(config.XRAY_VERSION)
    monkeypatch.setattr(diag.binary, "installed_version", lambda path: expected)
    assert box.diag()._xray()[0].level == OK


def test_kernel_refusing_the_rules_is_a_failure(box):
    box.system.refuse["unshare -n nft"] = "Error: Could not process rule: No such file or directory"
    check = box.diag()._kernel()[0]
    assert check.level == FAIL and "Could not process rule" in check.text
    assert "nft_tproxy" in check.advice


def test_kernel_check_without_unshare_checks_syntax_only(box):
    check = box.diag(which=lambda name: None if name == "unshare" else "/x")._kernel()[0]
    assert check.level == WARN and "синтаксис" in check.text
    assert box.system.kernel.commands("nft", "-c", "-f", "-")


def test_ufw_needs_rules_for_lan(box, monkeypatch):
    monkeypatch.setenv("LC_ALL", "ru_RU.UTF-8")
    monkeypatch.setenv("LANGUAGE", "ru")
    box.system.ufw_active = True
    before = ufw.before_rules(box.paths.root)
    before.parent.mkdir(parents=True)
    before.write_text(f"*filter\n{ufw.ANCHOR}\nCOMMIT\n", encoding="utf-8")
    check = _by_name(box.diag()._firewall())["ufw"][0]
    assert check.level == WARN and "ufw-not-local" in check.text
    assert "sudo ufw allow in on lan0" in check.advice
    assert "-i lan0 -m mark --mark 0x1 -j ACCEPT" in check.advice
    box.installed()
    assert _by_name(box.diag()._firewall())["ufw"][0].level == FAIL  # устройства уже без сети
    box.system.ufw_rules.append(("allow", "in", "on", "lan0"))
    ufw.add_tproxy_rule(before, "lan0", 1, box.paths.backup_dir, box.system)
    assert _by_name(box.diag()._firewall())["ufw"][0].level == OK
    # Без LAN ufw трафику самой машины не мешает.
    box.cfg.network.lan_if = ""
    assert "не мешает" in _by_name(box.diag()._firewall())["ufw"][0].text


def test_docker_forward_drop_and_nftables_service_are_reported(box):
    box.system.nft_chains = [
        {"family": "ip", "table": "filter", "name": "FORWARD", "hook": "forward",
         "policy": "drop"},
        {"family": "ip", "table": "filter", "name": "DOCKER-USER"},
        {"family": "ip", "table": "xgw", "name": "forward", "hook": "forward", "policy": "drop"},
    ]
    box.system.unit("nftables.service")["enabled"] = True
    by_name = _by_name(box.diag()._firewall())
    docker = by_name["Docker"][0]
    assert docker.level == WARN and "DOCKER-USER -i lan0" in docker.advice
    assert "flush ruleset" in by_name["nftables.service"][0].text
    # Своя цепочка forward с политикой drop — не «чужой файрвол».
    box.system.nft_chains = box.system.nft_chains[2:]
    box.system.unit("nftables.service")["enabled"] = False
    assert [check.level for check in box.diag()._firewall()] == [OK]


def test_foreign_input_drop_is_reported(box):
    box.system.nft_chains = [
        {"family": "inet", "table": "firewalld", "name": "filter_INPUT", "hook": "input",
         "policy": "drop"},
    ]
    check = box.diag()._firewall()[0]
    assert check.level == WARN and "inet firewalld" in check.text and "lan0" in check.advice


def test_network_manager_checks(box):
    system = box.system
    system.devices["lan0"]["state"] = "unmanaged"
    check = box.diag()._nm()[0]
    assert check.level == FAIL and "renderer: NetworkManager" in check.advice
    system.devices["lan0"]["state"] = "disconnected"
    del system.devices["lan0"]
    assert "интерфейса lan0 нет; есть: wan0" in box.diag()._nm()[0].text
    system.devices["lan0"] = {"type": "ethernet", "state": "connected"}
    box.cfg.network.lan_if = "wan0"
    assert box.diag()._nm()[0].level == FAIL
    box.cfg.network.lan_if = "lan0"
    system.add_profile("hotspot", "lan0", **{"ipv4.method": "shared"})
    shared = box.diag()._nm()
    assert shared[0].level == WARN and "shared" in shared[0].text
    system.add_profile(nm.PROFILE, "lan0", active=True)
    assert f"профиль {nm.PROFILE} активен" in box.diag()._nm()[-1].text
    system.nm_running = False
    assert box.diag()._nm()[0].level == FAIL
    box.cfg.network.lan_if = ""
    assert box.diag()._nm()[0].level == WARN  # без LAN это лишь предупреждение


def test_ports_busy_by_another_program(box, monkeypatch):
    monkeypatch.setattr(diag.sys, "platform", "linux")
    instance = box.diag(port_free=lambda port: port != 10086)
    instance._xray_up = False
    assert instance._ports()[0].level == OK  # порт из старого TOML не нужен новой установке
    box.paths.xray_config_file.parent.mkdir(parents=True, exist_ok=True)
    box.paths.xray_config_file.write_text(
        '{"metrics": {"listen": "127.0.0.1:10086"}}', encoding="utf-8",
    )
    check = instance._ports()[0]
    assert check.level == FAIL and "metrics 10086" in check.text and "ss -ltnp" in check.advice
    assert "api" not in check.text  # API Xray — сокет, порта у него нет
    instance._xray_up = True
    assert instance._ports()[0].level == OK  # заняты самим Xray


def test_can_bind_detects_a_listening_socket():
    import socket

    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        port = listener.getsockname()[1]
        assert not diag.can_bind(port)
    assert diag.can_bind(port)


def test_time_sleep_and_ipv6(box, monkeypatch):
    monkeypatch.setattr(diag, "_user_exists", lambda name: name == "_chrony")
    monkeypatch.setattr(diag, "_chrony_uses_nts", lambda: True)
    synced = box.diag()._time()
    assert synced[0].level == OK and "_chrony" in synced[0].text and "NTS" in synced[0].text
    box.system.time_synced = False
    unsynced = box.diag()._time()[0]
    assert unsynced.level == WARN and "restart chrony" in unsynced.advice
    # Ubuntu 24.04: время синхронизирует systemd-timesyncd — подсказка о нём, не о chrony.
    monkeypatch.setattr(diag, "_user_exists", lambda name: name == "systemd-timesync")
    assert "restart systemd-timesyncd" in box.diag()._time()[0].advice
    monkeypatch.setattr(diag, "_user_exists", lambda name: False)
    assert "не найден пользователь службы времени" in box.diag()._time()[-1].text

    sleepy = box.diag()._sleep()[0]
    assert sleepy.level == WARN and "gsettings" in sleepy.advice
    box.cfg.network.disable_sleep = False
    assert box.diag()._sleep()[0].level == OK
    # Без роутера сон не маскируется, и немаскированный сон — не замечание.
    box.cfg.network.disable_sleep = True
    box.cfg.network.lan_if = ""
    alone = box.diag()._sleep()[0]
    assert alone.level == OK and "сон не трогается" in alone.text
    box.cfg.network.lan_if = "lan0"

    assert box.diag()._ipv6()[0].level == OK
    box.system.ipv6_global = ["wan0"]
    assert box.diag()._ipv6()[0].level == WARN
    box.installed()
    after = box.diag()._ipv6()[0]
    # Не «nmcli connection modify»: профилю из netplan это сбросило бы привязку к карте.
    assert after.level == FAIL and "sudo xgw net up" in after.advice
    assert "nmcli" not in after.advice


def test_tun_needs_the_device_and_a_loose_reverse_path_filter(box, tmp_path):
    box.cfg.capture.method = "tun"
    proc = tmp_path / "proc"
    for where, value in (("all", "2"), ("xgwtun0", "0"), ("default", "2")):
        (proc / "net/ipv4/conf" / where).mkdir(parents=True)
        (proc / "net/ipv4/conf" / where / "rp_filter").write_text(value + "\n")
    device = tmp_path / "tun"
    box.kwargs.update(proc_sys=proc, dev_tun=device)

    missing = box.diag()._tun()
    assert [c.level for c in missing] == [FAIL] and "modprobe tun" in missing[0].advice
    device.write_text("")
    ok = box.diag()._tun()
    assert [c.level for c in ok] == [OK] and "xgwtun0" in ok[0].text

    (proc / "net/ipv4/conf/all/rp_filter").write_text("1\n")
    strict = box.diag()._tun()
    assert [c.level for c in strict] == [OK, WARN]
    assert "rp_filter" in strict[1].text and "rp_filter=2" in strict[1].advice
    # Ядро берёт наибольшее из conf.all и значения интерфейса: 2 у TUN (его ставит XGW)
    # делает проверку мягкой и при строгом conf.all.
    (proc / "net/ipv4/conf/xgwtun0/rp_filter").write_text("2\n")
    assert [c.level for c in box.diag()._tun()] == [OK]
    (proc / "net/ipv4/conf/all/rp_filter").write_text("0\n")
    (proc / "net/ipv4/conf/xgwtun0/rp_filter").write_text("1\n")  # строгий у самого интерфейса
    assert [c.level for c in box.diag()._tun()] == [OK, WARN]
    (proc / "net/ipv4/conf/all/rp_filter").write_text("2\n")
    assert [c.level for c in box.diag()._tun()] == [OK]  # max(2, 1) = 2 — мягкая

    box.cfg.capture.method = "tproxy"  # не TUN — проверок нет
    assert box.diag()._tun() == []
    box.cfg.capture.method = "tun"
    box.cfg.capture.local = False
    assert box.diag()._tun() == []


def test_proxied_ipv6_is_checked_through_the_capture_state(box, monkeypatch):
    box.cfg.network.ipv6 = "proxy"
    box.system.ipv6_global = ["wan0"]  # при ipv6 = proxy это не повод для тревоги
    monkeypatch.setattr(diag.sysctl, "ipv6_usable", lambda *_a: True)
    assert box.diag()._ipv6()[0].level == OK  # до установки: просто сказано, что будет
    box.cfg.capture.local = False
    assert box.diag()._ipv6()[0].level == WARN
    box.cfg.capture.local = True

    state = {"mode": "on", "loaded": True, "ipv6": True}

    class FakeCapture:
        def __init__(self, *_a, **_k):
            pass

        def describe(self):
            return dict(state)

    monkeypatch.setattr(diag, "Capture", FakeCapture)
    box.installed()
    assert box.diag()._ipv6()[0].level == OK
    state["loaded"] = False
    check = box.diag()._ipv6()[0]
    assert check.level == FAIL and "xgw net up" in check.advice
    state.update(loaded=True, ipv6=False)  # правила для IPv6 не собраны
    assert box.diag()._ipv6()[0].level == FAIL
    state.update(mode="off")
    assert box.diag()._ipv6()[0].level == WARN and "xgw enable" in box.diag()._ipv6()[0].advice
    monkeypatch.setattr(diag.sysctl, "ipv6_usable", lambda *_a: False)
    assert "ядре выключен" in box.diag()._ipv6()[0].text


def test_chrony_nts_detection(tmp_path):
    (tmp_path / "sources.d").mkdir()
    (tmp_path / "chrony.conf").write_text("pool ntp.ubuntu.com iburst\n# server x nts\n")
    assert not diag._chrony_uses_nts(tmp_path)
    (tmp_path / "sources.d" / "ubuntu.sources").write_text("pool 1.ntp.ubuntu.com iburst nts\n")
    assert diag._chrony_uses_nts(tmp_path)
    assert not diag._chrony_uses_nts(tmp_path / "нет")


def test_services_and_capture_after_install(box):
    box.installed()
    down = box.diag()._services()
    assert down[0].level == FAIL and "xgw-net.service" in down[0].text
    for unit in ("xgw-net.service", "xgw-xray.service", "xgw.service", "xgw-dhcp.service"):
        box.system.unit(unit)["active"] = True
    checks = box.diag()._services()
    assert checks[0].level == OK and "xgw-dhcp работают" in checks[0].text
    assert checks[1].level == FAIL and checks[1].advice == "sudo xgw net up"  # правил нет
    from xgw.net.capture import Capture

    proc = box.paths.root / "proc" / "sys"  # не настоящий /proc/sys: тест сеть не трогает
    (proc / "net/ipv4").mkdir(parents=True)
    (proc / "net/ipv4/ip_forward").write_text("0\n", encoding="ascii")
    capture = Capture(box.cfg, box.paths, runner=box.system, proc_sys=proc)
    box.kwargs.update(proc_sys=proc)  # diag смотрит то же «ядро»: IPv6 в нём нет
    fakexray.write(box.paths)  # Xray запущен с inbound'ом перехвата
    capture.enable()
    assert box.diag()._services()[1].level == OK
    capture.disable()
    off = box.diag()._services()[1]
    assert off.level == WARN and off.advice == "sudo xgw enable"


def test_route_conflict_diagnostic_shows_partial_read_error_alongside_warning(box, monkeypatch):
    box.installed()
    monkeypatch.setattr(diag.Capture, "describe", lambda self: {
        "mode": "on", "loaded": True, "early_rules": [100], "early_rules_known": False,
        "early_rules_error": "IPv6: непонятный ответ",
    })
    checks = _by_name(box.diag()._services())["Маршрутизация"]
    assert [check.level for check in checks] == [WARN, WARN]
    assert "pref 100" in checks[0].text
    assert "проверка ip rule неполная" in checks[1].text and "IPv6" in checks[1].text


def test_before_install_the_old_state_is_not_a_failure(box):
    """Установка поверх прежней версии (отчёт 0.1.4, G1): службы, которой у прежней версии
    нет, и правил без новой цепочки — не FAIL, а WARN: установка их и исправит. Иначе
    обновление шло бы только с --force."""
    box.installed()
    for unit in ("xgw-net.service", "xgw-xray.service", "xgw.service"):
        box.system.unit(unit)["active"] = True  # xgw-dhcp у прежней версии нет
    before = box.diag(preinstall=True)._services()
    assert [check.level for check in before] == [WARN, WARN]
    assert "xgw-dhcp.service" in before[0].text and "установка" in before[0].advice
    assert "правила не загружены" in before[1].text and "установка" in before[1].advice
    assert [check.level for check in box.diag()._services()] == [FAIL, FAIL]  # а в diag — FAIL


def test_tun_of_the_containers_is_checked_with_its_address(box, tmp_path, monkeypatch):
    """Интерфейс TUN нужен и контейнерам Docker: diag проверяет его и при capture.method =
    "tproxy", а интерфейс без адреса — FAIL (отчёт 0.1.4, G7: после перезагрузки его создал
    сам Xray, и контейнеры остались без интернета, а diag говорил, что всё в порядке)."""
    from xgw.net import lan, tun
    from xgw.net.capture import Capture

    device = tmp_path / "tun"
    device.write_text("")
    proc = box.paths.root / "proc" / "sys"
    (proc / "net/ipv4").mkdir(parents=True)
    (proc / "net/ipv4/ip_forward").write_text("0\n", encoding="ascii")
    box.kwargs.update(dev_tun=device, proc_sys=proc)
    assert box.diag()._tun() == []  # Docker нет — интерфейс никому не нужен
    sys_net = tmp_path / "sys-class-net"
    (sys_net / "docker0").mkdir(parents=True)
    monkeypatch.setattr(lan, "SYS_NET", sys_net)
    ok = box.diag()._tun()
    assert [c.level for c in ok] == [OK] and "для контейнеров Docker" in ok[0].text

    box.installed()
    fakexray.write(box.paths)  # Xray запущен с inbound'ом TUN
    capture = Capture(box.cfg, box.paths, runner=box.system, proc_sys=proc)
    assert capture.enable() == "on"
    assert [c.level for c in box.diag()._tun()] == [OK]
    kernel = box.system.kernel
    kernel.addresses.pop("xgwtun0")  # интерфейс пересоздал сам Xray — без адреса
    broken = box.diag()._tun()
    assert [c.level for c in broken] == [FAIL] and tun.ADDRESS in broken[0].text
    assert broken[0].advice == "sudo xgw net up"
    # Правила при этом на месте: строка «Перехват» не говорит «правила не загружены».
    rules = [c for c in box.diag()._services() if c.name == "Перехват"]
    assert [(c.level, c.text) for c in rules] == [(OK, "включён, правила загружены")]
    assert box.diag(preinstall=True)._tun()[0].level == WARN
    assert capture.up() == "on" and [c.level for c in box.diag()._tun()] == [OK]


def test_lan_path_fails_when_lan_packets_die(box):
    """Issue #1: пакеты устройств сети гибли до Xray (src_valid_mark = 1), а diag и панель
    говорили, что всё в порядке. Строка «Путь LAN» ловит это и без клиентов в сети."""
    from xgw.net import sysctl
    from xgw.net.capture import Capture

    proc = box.paths.root / "proc" / "sys"
    (proc / "net/ipv4/conf/all").mkdir(parents=True)
    (proc / "net/ipv4/ip_forward").write_text("0\n", encoding="ascii")
    (proc / sysctl.SRC_VALID_MARK).write_text("1\n", encoding="ascii")
    box.kwargs.update(proc_sys=proc)
    assert box.diag()._lan_path() == []  # не установлен — проверять нечего
    box.installed()
    fakexray.write(box.paths)
    kernel = box.system.kernel
    kernel.lan_links["lan0"], kernel.src_valid_mark = True, True
    capture = Capture(box.cfg, box.paths, runner=box.system, proc_sys=proc)
    assert capture.enable() == "on"
    ok = box.diag()._lan_path()
    assert [c.level for c in ok] == [OK] and "доходят до Xray" in ok[0].text
    kernel.routes(100)[:] = [r for r in kernel.routes(100) if r.get("type") != "throw"]
    broken = box.diag()._lan_path()
    assert [c.level for c in broken] == [FAIL] and "src_valid_mark = 1" in broken[0].text
    assert broken[0].advice.startswith("sudo xgw net up")


def test_budget_uses_known_nodes(box):
    assert box.diag()._budget()[0].level == OK  # 5 участников по умолчанию — ~944 МБ
    box.cfg.filters.max_members = 8
    over = box.diag()._budget()[0]
    assert over.level == WARN and "больше лимита" in over.text
    from xgw.store import Store

    store = Store(box.paths.db_file)
    store.replace_nodes([
        {"fingerprint": "a", "tag": "proxy-a", "role": "proxy", "name": "A", "source": "main",
         "address": "a.example.com", "port": 443, "updated": 1},
    ])
    store.set_meta("quota", json.dumps({"main": {"total": 10**9, "upload": 0, "download": 0}}))
    store.close()
    quota = box.diag()._budget()[0]
    assert quota.level == WARN and "10 % остатка квоты" in quota.text
    assert "(с множителями серверов)" in quota.text
    # Квота относится к подписке своих серверов: проверки серверов другой (безлимитной)
    # подписки её не тратят.
    store = Store(box.paths.db_file)
    store.replace_nodes([
        {"fingerprint": "a", "tag": "proxy-a", "role": "proxy", "name": "A", "source": "free",
         "address": "a.example.com", "port": 443, "updated": 1},
    ])
    store.close()
    assert box.diag()._budget()[0].level == OK


def test_network_probes(box, monkeypatch):
    replies: dict = {}

    def fetch_url(url, **kwargs):
        if isinstance(replies.get("probe"), Exception):
            raise replies["probe"]
        return diag.fetch.FetchResult(200, {}, b"x" * replies.get("size", 65536), url)

    monkeypatch.setattr(diag.fetch, "fetch_url", fetch_url)
    monkeypatch.setattr(diag.engine, "healthy_http_in", lambda cfg: None)
    monkeypatch.setattr(diag.engine, "bypass_mark", lambda cfg, logger: None)
    box.cfg.probe.url = "https://probe.example.net/blob?bytes=65536"
    assert box.diag()._probe()[0].level == OK
    replies["size"] = 100
    short = box.diag()._probe()[0]
    assert short.level == WARN and "100 Б из 65536" in short.text
    replies["probe"] = diag.fetch.FetchError("не удалось получить probe.example.net: timeout")
    assert "напрямую не скачивается" in box.diag()._probe()[0].text

    answers = {"https://1.1.1.1/dns-query": True, "https://8.8.8.8/dns-query": True,
               "tls://77.88.8.8": True}
    box.cfg.dns.bootstrap_extra = []  # дополнительные резолверы (0.1.18) — в своём тесте

    def resolve(name, resolvers, mark=None):
        assert name == "probe.example.net"
        if not answers[resolvers[0]]:
            raise diag.fetch.ResolveError("таймаут")
        return ["203.0.113.5"]

    monkeypatch.setattr(diag.fetch, "resolve_domain", resolve)
    assert box.diag()._bootstrap()[0].level == OK
    answers["https://8.8.8.8/dns-query"] = False
    some = box.diag()._bootstrap()[0]
    assert some.level == WARN and "отвечают 2 из 3" in some.text
    answers.update(dict.fromkeys(answers, False))
    assert box.diag()._bootstrap()[0].level == FAIL
    box.cfg.probe.url = "http://203.0.113.9/64k"
    assert box.diag()._bootstrap() == []  # имён в конфиге нет — разрешать нечего


@pytest.mark.parametrize(("reachable", "expected"), [
    (True, "DNS_BLOCKED"),
    (False, "WAN_DOWN"),
    (None, "DNS_WAN_UNKNOWN"),
])
def test_bootstrap_distinguishes_dns_from_wan(box, monkeypatch, reachable, expected):
    box.cfg.watchdog.wan_check = "wan.example.net:443"
    box.cfg.watchdog.wan_checks = (
        ["203.0.113.3:443", "203.0.113.3:443", "[2001:db8::4]:443"]
        if reachable is not None else []
    )
    box.cfg.probe.url = "https://probe.example.net/"
    box.cfg.dns.bootstrap = ["https://192.0.2.1/private"]
    box.cfg.dns.bootstrap_extra = []
    calls = []

    def dns(name, entries, *, mark):
        assert name == "probe.example.net" and mark == 12
        raise diag.fetch.ResolveError("таймаут")

    def tcp(host, port, *, mark):
        calls.append((host, port, mark))
        return reachable and host == "2001:db8::4"

    monkeypatch.setattr(diag.fetch, "resolve_domain", dns)
    monkeypatch.setattr(diag.probes, "tcp_check", tcp)
    instance = box.diag()
    monkeypatch.setattr(instance, "_mark", lambda: 12)
    result, = instance._bootstrap()
    assert result.level == FAIL and result.text.startswith(expected)
    assert "/private" not in result.text
    assert calls == ([] if reachable is None else [
        ("203.0.113.3", 443, 12), ("2001:db8::4", 443, 12),
    ])


def test_bootstrap_wan_unavailable_without_bypass_on_installed_gateway(box, monkeypatch):
    box.installed()
    box.cfg.capture.local = True
    box.cfg.watchdog.wan_check = "203.0.113.3:443"

    def unexpected_tcp(*_args, **_kwargs):
        pytest.fail("unmarked probe may use the tunnel")

    monkeypatch.setattr(diag.probes, "tcp_check", unexpected_tcp)
    assert box.diag()._bootstrap_wan_status(None).startswith("DNS_WAN_UNKNOWN")


def test_bootstrap_treats_nxdomain_as_resolver_response(box, monkeypatch):
    box.cfg.probe.url = "https://probe.example.net/"
    box.cfg.dns.bootstrap = ["https://192.0.2.1/dns-query"]
    box.cfg.dns.bootstrap_extra = []

    def nx(*_args, **_kwargs):
        raise diag.fetch.NoSuchDomain("NXDOMAIN")

    monkeypatch.setattr(diag.fetch, "resolve_domain", nx)
    instance = box.diag()
    monkeypatch.setattr(instance, "_mark", lambda: 12)
    result, = instance._bootstrap()
    assert result.level == OK


def test_a_crashing_check_does_not_stop_the_rest(box, monkeypatch):
    instance = box.diag()
    monkeypatch.setattr(instance, "_sleep", lambda: 1 / 0)
    checks = instance.run()
    broken = [check for check in checks if "проверка не выполнена" in check.text]
    assert len(broken) == 1 and broken[0].name == "Сон" and broken[0].level == WARN
    assert any(check.name == "Трафик проверок" for check in checks)


def test_lan_subnet_conflict_is_a_failure_with_the_way_out(box):
    """lan_address по умолчанию совпал с сетью провайдера (192.168.50.0/24, шлюз
    192.168.50.1): установку с таким конфигом начинать нельзя."""
    assert box.diag()._lan_subnet_conflict() == [diag.Check(
        "Подсеть LAN", OK, "192.168.50.0/24 не пересекается с другими сетями машины")]
    box.system.addresses["wan0"] = ["192.168.50.37/24"]
    box.system.gateway = "192.168.50.1"
    (check,) = box.diag()._lan_subnet_conflict()
    assert check.level == FAIL and check.text == (
        "Конфликт подсетей: lan_address (192.168.50.1/24) пересекается с интерфейсом wan0 "
        f"(192.168.50.0/24). Измените lan_address и dhcp_range в {box.paths.config_file} "
        "(например, на 192.168.60.1/24)."
    )
    box.cfg.network.lan_address = "192.168.60.1/24"
    assert box.diag()._lan_subnet_conflict()[0].level == OK
    box.cfg.network.lan_if = ""  # только эта машина: подсети LAN нет вовсе
    assert box.diag()._lan_subnet_conflict() == []


@pytest.mark.skipif(not LINUX, reason="полный прогон проверок идёт только в Linux")
def test_lan_subnet_conflict_fails_the_whole_diag(box):
    box.system.addresses["wan0"] = ["192.168.50.37/24"]
    failed = [check for check in box.diag().run() if check.level == FAIL]
    assert [check.name for check in failed] == ["Подсеть LAN"]


def test_budget_check_shows_the_month_and_the_measured_probe(box):
    """Расход на проверки — в сутки и в месяц, от измеренного размера пробы."""
    (check,) = box.diag()._budget()
    assert check.level == OK and "~830 МБ в сутки при 5 участниках" in check.text
    # Замеры скорости — сверху: 5 безлимитных серверов × 10 МБ × 4 раза в сутки (раз в 6 ч,
    # 0.1.18; до неё — раз в час, issue #1).
    assert "сквозной проверкой и замером скорости — ~1279 МБ в сутки" in check.text
    assert "~38 ГБ в месяц (проба 57620 Б, по оценке)" in check.text
    store = Store(box.paths.db_file)
    status.remember_probe_size(store, box.cfg.probe.url, 87_533)
    store.set_meta("quota", json.dumps({"main": {"total": 100 * 10**9}}))
    store.close()
    (check,) = box.diag()._budget()
    assert check.level == WARN and "больше лимита 1024" in check.text
    assert "проба 87533 Б, измерено" in check.text
    assert "% квоты подписки «main»" in check.text


def test_dead_probe_url_is_named_by_diag(box, monkeypatch):
    """Через Xray probe.url не скачивается: diag отличает «не отвечает сам адрес» от
    «не работают серверы» той же проверкой, что и демон."""
    from xgw.watch.scan import ScanResult

    fakexray.write(box.paths, {
        "inbounds": [{"tag": "probe-nl-aaaa", "protocol": "http", "port": 20001,
                      "settings": {"accounts": [{"user": "xgw", "pass": "secret"}]}},
                     {"tag": "probe-de-bbbb", "protocol": "http", "port": 20002,
                      "settings": {"accounts": [{"user": "xgw", "pass": "secret"}]}}],
        "outbounds": [{"tag": "proxy-nl-aaaa"}, {"tag": "spare-de-bbbb"}],
    })
    answers = {"scan": ScanResult("", "CONNECT_FAIL", 0, 0.2, "HTTP 403", "http", 403),
               "direct": 403, "base": False}
    monkeypatch.setattr(diag.engine, "healthy_http_in", lambda cfg: ("127.0.0.1", 10809))
    monkeypatch.setattr(diag.engine, "bypass_mark", lambda cfg, logger: None)
    monkeypatch.setattr(
        diag.fetch, "fetch_url",
        lambda url, **kwargs: diag.fetch.FetchResult(answers["direct"], {}, b"Forbidden", url))
    monkeypatch.setattr(
        diag.probes, "http_get_via_proxy",
        lambda host, port, url, **kwargs: probes_result(answers, url, box.cfg))
    monkeypatch.setattr(diag.scan, "scan_node", lambda info, cfg, **kwargs: answers["scan"])

    def probes_result(state, url, cfg):
        if url == cfg.probe.trace_url:
            return diag.probes.DownloadResult(ok=state["base"])
        return diag.probes.DownloadResult(ok=False, kind="http", status=403, error="HTTP 403")

    found = box.diag()._probe()
    assert [check.level for check in found] == [WARN, FAIL, FAIL]
    assert "напрямую: HTTP 403" in found[0].text
    assert found[2].text.startswith(
        "Внимание: пробы всех серверов падают — вероятно, недоступны сами проверочные хосты")
    assert "другой probe.url" in found[2].advice

    # Один из серверов файл получил — значит, дело не в адресе пробы.
    replies = iter([answers["scan"], ScanResult("", "OK", 57620, 0.4)])
    monkeypatch.setattr(diag.scan, "scan_node", lambda info, cfg, **kwargs: next(replies))
    assert [check.level for check in box.diag()._probe()] == [WARN, FAIL]


def test_panel_sign_in_again_needs_pkexec_on_a_desktop(box, monkeypatch):
    """«Войти заново» у ярлыка спрашивает пароль через pkexec: без него — WARN с советом."""
    monkeypatch.setattr(diag.sys, "platform", "linux")
    ok = box.diag()._panel_login()
    assert [check.level for check in ok] == [OK] and "«Войти заново»" in ok[0].text
    missing = box.diag(which=lambda name: None if name == "pkexec" else "/x")._panel_login()
    assert missing[0].level == WARN and missing[0].advice == "sudo apt install pkexec"
    # Без рабочего стола (нет xdg-open) ярлык открывать некому — проверять нечего.
    assert box.diag(which=lambda name: None if name == "xdg-open" else "/x")._panel_login() == []
    box.cfg.panel.enabled = False
    assert box.diag()._panel_login() == []


def _journal_box(box, tmp_path, records, *, stream_ok=True, pid="4242"):
    """Работающая служба xgw: /proc/PID и вывод journalctl — подставные."""
    box.installed()
    fd = tmp_path / "proc" / pid / "fd"
    fd.mkdir(parents=True)
    (fd / "2").write_text("", encoding="utf-8")
    info = (fd / "2").stat()
    stream = f"{info.st_dev}:{info.st_ino}" if stream_ok else "1:2"
    (tmp_path / "proc" / pid / "environ").write_bytes(
        b"LANG=C.UTF-8\0JOURNAL_STREAM=" + stream.encode() + b"\0INVOCATION_ID=x\0")

    def runner(argv, *, input=None, timeout=15.0, check=True):
        if argv[:2] == ["systemctl", "show"]:
            return pid + "\n"
        if argv[0] == "journalctl":
            return "\n".join(json.dumps({"_TRANSPORT": "stdout", "PRIORITY": priority,
                                         "MESSAGE": message}) for priority, message in records)
        return ""

    return box.diag(runner=runner, proc=tmp_path / "proc")


def test_journal_levels_of_the_daemon(box, tmp_path):
    """D1 отчёта 0.1.10: предупреждения демона должны находиться по `journalctl -p
    warning`. Проверка смотрит условие (stderr — поток журнала) и сами записи."""
    good = [("6", "2026-10-17 15:49:01,000 INFO xgw.daemon: скан"),
            ("4", "2026-10-17 15:49:02,000 WARNING xgw.notify: pin: не отвечает")]
    checks = _journal_box(box, tmp_path, good)._journal()
    assert [(check.level, check.text) for check in checks] == [
        (OK, "предупреждения демона — с уровнем warning (journalctl -u xgw -p warning)")]


def test_journal_warnings_saved_as_info_are_reported(box, tmp_path):
    bad = [("6", "2026-10-17 15:49:02,000 WARNING xgw.notify: pin: не отвечает"),
           ("6", "2026-10-17 15:49:03,000 ERROR xgw.notify: не доставлено")]
    check = _journal_box(box, tmp_path, bad)._journal()[0]
    assert check.level == WARN and check.text.startswith("2 предупреждений и ошибок демона")
    assert "JOURNAL_STREAM=" in check.text and "stderr демона" in check.text


def test_journal_stream_mismatch_and_stopped_daemon(box, tmp_path):
    check = _journal_box(box, tmp_path, [], stream_ok=False)._journal()[0]
    assert check.level == WARN and "не поток журнала" in check.text
    stopped = box.diag(runner=lambda argv, **kwargs: "0\n", proc=tmp_path / "none")
    assert stopped._journal() == []


# --- sing-box (второе ядро) --------------------------------------------------------------

FAKE_SINGBOX = """#!/bin/sh
case "$1" in version) echo "sing-box version {version}"; exit 0;; esac
for last in "$@"; do :; done
if grep -q BROKEN "$last"; then echo "FATAL decode config: unknown field" >&2; exit 1; fi
exit 0
"""


def _singbox(box, version=config.SINGBOX_VERSION):
    box.paths.singbox_bin.parent.mkdir(parents=True, exist_ok=True)
    box.paths.singbox_bin.write_text(FAKE_SINGBOX.format(version=version), encoding="utf-8")
    box.paths.singbox_bin.chmod(0o755)


@pytest.mark.skipif(not LINUX, reason="проверки идут только в Linux")
def test_singbox_states_in_diag(box):
    checks = box.diag()._singbox()
    assert checks[0].level == WARN and "xgw update-singbox" in checks[0].advice
    box.cfg.core.mode = "xray"
    assert box.diag()._singbox()[0].level == OK and "выключен" in box.diag()._singbox()[0].text
    box.cfg.core.mode = "auto"
    _singbox(box, "1.13.0")
    wrong = box.diag()._singbox()[0]
    assert wrong.level == FAIL and f"только с sing-box {config.SINGBOX_VERSION}" in wrong.text
    assert box.diag(preinstall=True)._singbox()[0].level == WARN
    _singbox(box)
    ok = box.diag()._singbox()
    assert [(check.name, check.level) for check in ok] == [("sing-box", OK)]  # конфига ещё нет
    assert f"версия {config.SINGBOX_VERSION}" in ok[0].text


@pytest.mark.skipif(not LINUX, reason="проверки идут только в Linux")
def test_singbox_config_is_checked_by_the_binary_and_its_journal_is_read(box):
    _singbox(box)
    box.installed()
    box.paths.singbox_config_dir.mkdir(parents=True, exist_ok=True)
    box.paths.singbox_config_file.write_text(json.dumps({"inbounds": []}), encoding="utf-8")
    checks = _by_name(box.diag()._singbox())
    assert checks["sing-box: конфиг"][0].level == OK
    box.paths.singbox_config_file.write_text('{"x": "BROKEN"}', encoding="utf-8")
    broken = _by_name(box.diag()._singbox())["sing-box: конфиг"][0]
    assert broken.level == FAIL and "unknown field" in broken.text
    box.paths.singbox_config_file.write_text("не JSON", encoding="utf-8")
    unreadable = _by_name(box.diag()._singbox())["sing-box: конфиг"][0]
    assert unreadable.level == FAIL and "не читается" in unreadable.text
    box.paths.singbox_config_file.write_text(json.dumps({"inbounds": []}), encoding="utf-8")
    # Службы: sing-box в списке только когда у него есть конфиг.
    box.system.units["xgw-singbox.service"] = {"active": False, "enabled": True}
    for unit in ("xgw-net.service", "xgw-xray.service", "xgw.service", "xgw-dhcp.service"):
        box.system.units[unit] = {"active": True, "enabled": True}
    services = box.diag()._services()
    assert services[0].level == FAIL and "xgw-singbox.service" in services[0].text
    box.paths.singbox_config_file.unlink()
    assert box.diag()._services()[0].level == OK


def test_foreign_flowtable_is_reported(box):
    """Пятый аудит: разгрузка (flow offload) пропускает пакеты установленных соединений мимо
    цепочек перехвата XGW — об этом WARN."""
    box.system.nft_flowtables = [
        {"family": "inet", "table": "fw", "name": "ft", "hook": "ingress", "dev": ["lan0"]},
    ]
    found = [check for check in box.diag()._firewall() if "flowtable" in check.text]
    assert len(found) == 1 and found[0].level == WARN and "inet fw ft" in found[0].text


def test_open_fail_mode_and_plain_http_subscription_are_warned(box):
    """capture.fail_mode = open и подписка по http на чужой адрес — WARN в «Конфиг»; http к
    своему конвертеру в LAN — нет."""
    box.cfg.capture.fail_mode = "open"
    box.cfg.subscriptions = [
        config.Subscription(name="far", url="http://sub.example.com/s"),
        config.Subscription(name="near", url="http://192.168.1.5:25500/s"),
    ]
    texts = [check.text for check in box.diag()._config() if check.level == WARN]
    assert any("fail_mode = open" in text for text in texts)
    plain = [text for text in texts if "подписка по http" in text]
    assert len(plain) == 1 and "far" in plain[0] and "near" not in plain[0]


def test_free_pool_backend_and_its_ufw_rule(box, monkeypatch):
    """«Бесплатный пул»: выключен — OK; бэкенд SSTP не годится — WARN с причиной (серверы
    SSTP тогда проверяются только доступностью адреса); при включённом ufw без правила для
    fpv+ — FAIL с готовой командой."""
    from xgw.freepool import backend as fpbackend

    assert box.diag()._free_pool() == [diag.Check("Бесплатный пул", OK,
                                                  "выключен — режим подписок")]
    box.cfg.free_pool.mode = "observe"
    assert box.diag(is_root=False)._free_pool()[0].level == WARN
    monkeypatch.setattr(fpbackend, "unavailable",
                        lambda *args, **kwargs: "нет клиента SSTP (пакет sstp-client — ставит "
                        "xgw install)")
    [check] = box.diag()._free_pool()
    assert check.level == WARN and "только доступностью адреса: нет клиента SSTP" in check.text
    monkeypatch.setattr(fpbackend, "unavailable", lambda *args, **kwargs: "")
    assert [check.level for check in box.diag()._free_pool()] == [OK]
    box.system.ufw_active = True
    checks = box.diag()._free_pool()
    assert [check.level for check in checks] == [OK, FAIL]
    assert checks[1].advice.startswith("sudo ufw route allow in on fpv+")
    box.system.ufw_rules.append(("route", "allow", "in", "on", "fpv+"))
    assert [check.level for check in box.diag()._free_pool()] == [OK]
