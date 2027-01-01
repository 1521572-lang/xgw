"""Установка и удаление на подставной системе: что меняется, что запоминается в
журнале и возвращается ли всё на место. На настоящих systemd и NetworkManager то
же самое проверяет tests/stand/test_machine.py."""

import json
import os
import shutil
import stat
from pathlib import Path

import fakexray
import pytest
from fakesys import FakeSystem

from xgw import config, cores, managed
from xgw import install as install_module
from xgw import paths as path_io
from xgw.generator import builder
from xgw.gui import bundle as gui_bundle
from xgw.install import (
    FP_UNIT,
    FP_USERS,
    SINGBOX_USER,
    UNIT_FILES,
    Facts,
    Installer,
    InstallError,
    Journal,
)
from xgw.net import cmd, nm, sleep, sysctl, ufw
from xgw.net.cmd import CommandError
from xgw.paths import Paths
from xgw.uninstall import Uninstaller
from xgw.xraycore.binary import BinaryError

REPO = Path(__file__).resolve().parents[1]
BEFORE_RULES = """*filter
:ufw-before-input - [0:0]
-A ufw-before-input -i lo -j ACCEPT
-A ufw-before-input -j ufw-not-local
-A ufw-not-local -j DROP
COMMIT
"""


def test_proton_update_uses_manifest_and_keeps_previous_code_on_error(box, tmp_path, monkeypatch):
    installer = box.installer()
    installer.source_root = tmp_path / "release"
    source = installer.source_root / "vpn_ui"
    shutil.copytree(REPO / "vpn_ui", source)
    (source / "rogue.py").write_text("raise RuntimeError()")
    config_before = box.paths.config_file.read_bytes()
    installer._code()
    target = box.paths.lib_dir / "xgw"
    installed = target / "_desktop/vpn_ui"
    expected = set(gui_bundle.MANIFEST.read_text().splitlines())
    assert {p.relative_to(installed).as_posix() for p in installed.rglob("*") if p.is_file()
            } == expected
    assert (installed / "assets/LICENSE.txt").is_file()
    assert (target / "gui/app.py").is_file()
    previous = (installed / "qt.py").read_bytes()
    (source / "qt.py").unlink()
    with pytest.raises(OSError, match=r"qt\.py"):
        installer._code()
    (source / "qt.py").symlink_to(REPO / "vpn_ui/qt.py")
    with pytest.raises(OSError, match=r"qt\.py"):
        installer._code()
    assert (installed / "qt.py").read_bytes() == previous
    assert not (box.paths.lib_dir / "xgw.new").exists()
    (source / "qt.py").unlink()
    (source / "qt.py").write_bytes(previous + b"\n# updated\n")

    replace = os.replace

    def fail_activation(src, dst):
        if src == box.paths.lib_dir / "xgw.new":
            raise OSError("activation failed")
        replace(src, dst)

    with monkeypatch.context() as patch:
        patch.setattr(os, "replace", fail_activation)
        with pytest.raises(OSError, match="activation failed"):
            installer._code()
    assert (installed / "qt.py").read_bytes() == previous
    installer._code()
    assert (installed / "qt.py").read_bytes() == (source / "qt.py").read_bytes()
    assert box.paths.config_file.read_bytes() == config_before


class Box:
    """Подставная машина: система, пути в tmp, конфиг шлюза с LAN."""

    def __init__(self, tmp_path: Path) -> None:
        self.paths = Paths(root=tmp_path)
        self.system = FakeSystem()
        self.proc = tmp_path / "proc" / "sys"
        for key in ("net/ipv4/ip_forward", "net/ipv6/conf/all/forwarding"):
            (self.proc / key).parent.mkdir(parents=True, exist_ok=True)
            (self.proc / key).write_text("0\n", encoding="ascii")
        self.cfg = config.Config()
        self.cfg.network.lan_if = "lan0"
        self.cfg.subscriptions = [config.Subscription(url="https://sub.example.net/abc")]
        self.paths.etc.mkdir(parents=True)
        self.paths.config_file.write_text("# конфиг\n", encoding="utf-8")
        fakexray.write(self.paths)  # конфиг Xray: установка его пишет до включения перехвата
        self.out: list[str] = []
        self.answers: list[bool] = []
        self.questions: list[str] = []
        self.xray_ok = True
        self.singbox_error = ""  # не пусто — загрузка sing-box не удаётся
        self.old_lan = self.system.add_profile("Wired connection 2", "lan0", active=True)
        # Чей браузер открыла установка (open_panel): пусто — открывать негде.
        self.opened_for: str | Exception = ""
        self.has_qt = True  # PyQt для значка в трее уже есть (0.1.18) — в своих тестах

    def ask(self, question: str) -> bool:
        self.questions.append(question)
        return self.answers.pop(0)

    def download(self, dest_dir: Path, version: str, **_route) -> tuple[str, Path]:
        dest_dir.mkdir(parents=True, exist_ok=True)
        (dest_dir / self.paths.xray_bin.name).write_bytes(b"xray")
        return "v26.3.27", dest_dir / self.paths.xray_bin.name

    def download_singbox(self, dest_dir: Path, version: str, **_route) -> tuple[str, Path]:
        if self.singbox_error:
            raise BinaryError(self.singbox_error)
        dest_dir.mkdir(parents=True, exist_ok=True)
        (dest_dir / "sing-box").write_bytes(b"sing-box")
        return f"v{version}", dest_dir / "sing-box"

    def installer(self) -> Installer:
        return Installer(
            self.cfg, self.paths, runner=self.system, out=self.out.append, ask=self.ask,
            source_root=REPO, proc_sys=self.proc, download=self.download,
            download_singbox=self.download_singbox,
            first_apply=lambda: self.xray_ok, which=self.system.which,
            chown=lambda *args: None, open_panel=self.open_panel,
            has_qt=lambda: self.has_qt,
        )

    def open_panel(self) -> str:
        if isinstance(self.opened_for, Exception):
            raise self.opened_for
        return self.opened_for

    def install(self, **kwargs) -> int:
        return self.installer().run(assume_yes=True, **kwargs)

    def uninstall(self, **kwargs) -> int:
        return Uninstaller(
            self.cfg, self.paths, runner=self.system, out=self.out.append, proc_sys=self.proc
        ).run(**kwargs)

    def text(self) -> str:
        return "\n".join(self.out)

    def forward(self) -> str:
        return (self.proc / "net/ipv4/ip_forward").read_text(encoding="ascii").strip()


@pytest.fixture()
def box(tmp_path, monkeypatch):
    # FakeSystem проверяет порядок файловых операций. Реальная запись всего дерева
    # на диск покрывается durability_box и отдельным сценарием в VM.
    monkeypatch.setattr(install_module.cores, "sync_bundle", lambda _directory: None)
    return Box(tmp_path)


@pytest.fixture()
def durability_box(tmp_path):
    return Box(tmp_path)


# --- журнал ---------------------------------------------------------------------


def test_journal_keeps_the_original_state(tmp_path):
    journal = Journal(tmp_path / "backup" / "install.json")
    assert journal.setdefault("sysctl", {"ip_forward": "0"}) == {"ip_forward": "0"}
    assert journal.setdefault("sysctl", {"ip_forward": "1"}) == {"ip_forward": "0"}
    journal.extend("sleep", ["sleep.target"])
    journal.extend("sleep", ["sleep.target", "suspend.target"])
    reloaded = Journal(tmp_path / "backup" / "install.json")
    assert reloaded.get("sleep") == ["sleep.target", "suspend.target"]
    assert "sysctl" in reloaded and "ufw" not in reloaded


# --- план и отказ -----------------------------------------------------------------


def test_plan_is_shown_and_nothing_changes_when_declined(box):
    box.answers = [False]
    assert box.installer().run() == 1
    text = box.text()
    for expected in ("План установки XGW", "пакеты из apt: dnsmasq-base", "пользователь xray",
                     "своя служба xgw-dhcp",
                     "профиль xgw-lan на lan0 — 192.168.50.1/24", "«Wired connection 2»",
                     "IPv6 на WAN (wan0)", "fail-closed", "sudo xgw uninstall",
                     "Отменено, в системе ничего не изменено"):
        assert expected in text, expected
    assert box.questions == ["Продолжить?"]
    assert not box.paths.journal_file.exists() and not box.paths.launcher.exists()
    assert not box.system.commands("nmcli", "connection") and not box.system.kernel.tables
    assert box.system.profile("Wired connection 2")["connection.autoconnect"] == "yes"


@pytest.mark.parametrize("missing", ["vpn_ui/qt.py", f"packaging/{UNIT_FILES[-1]}"])
def test_incomplete_update_stops_before_any_system_changes(box, tmp_path, missing):
    assert box.install() == 0
    config_before = box.paths.config_file.read_bytes()
    journal_before = box.paths.journal_file.read_bytes()
    launcher_before = box.paths.launcher.read_bytes()
    box.system.calls.clear()
    installer = box.installer()
    installer.source_root = release = tmp_path / "release"
    gui_bundle.copy_to_stage(REPO / "vpn_ui", release / "vpn_ui")
    shutil.copytree(REPO / "packaging", release / "packaging")
    (release / missing).unlink()

    assert installer.run(assume_yes=True, force=True) == 1
    assert "Установка не начата" in box.out[-1]
    assert Path(missing).name in box.out[-1]
    assert box.paths.config_file.read_bytes() == config_before
    assert box.paths.journal_file.read_bytes() == journal_before
    assert box.paths.launcher.read_bytes() == launcher_before
    assert box.system.calls == []


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        (lambda b: setattr(b.cfg.network, "lan_if", "wan0"), "интерфейс выхода в интернет"),
        (lambda b: (setattr(b.cfg, "subscriptions", []),
                    setattr(b.cfg.panel, "enabled", False)), "нет ни подписки"),
        (lambda b: b.cfg.subscriptions.__setitem__(
            0, config.Subscription(url="https://example.com/sub/TOKEN")), "подписка-пример"),
        (lambda b: b.system.devices["lan0"].update(state="unmanaged"), "unmanaged"),
        (lambda b: b.system.devices.pop("lan0"), "интерфейса lan0"),
        (lambda b: setattr(b.system, "nm_running", False), "NetworkManager не запущен"),
        (lambda b: setattr(b.cfg.network, "dhcp_range", "10.0.0.1,10.0.0.9"), "dhcp_range"),
    ],
)
def test_install_does_not_start_on_a_blocking_problem(box, change, expected):
    change(box)
    assert box.install() == 1
    assert expected in box.text() and "Установка не начата" in box.text()
    assert not box.paths.journal_file.exists()


def test_failed_diag_check_blocks_install_unless_forced(box):
    from xgw.diag import FAIL, Check

    installer = box.installer()
    installer.checks = lambda: [Check("Ядро", FAIL, "ядро не принимает правила перехвата")]
    assert installer.run(assume_yes=True) == 1
    assert "✗ Ядро: ядро не принимает правила перехвата" in box.text()
    assert installer.run(assume_yes=True, force=True) == 0


# --- установка --------------------------------------------------------------------


def test_install_configures_the_system_and_records_what_was_before(box):
    system, paths = box.system, box.paths
    assert box.install() == 0, box.text()
    assert "XGW установлен." in box.text()
    # Программа dnsmasq — из dnsmasq-base: пакет dnsmasq со штатной службой не нужен.
    assert "dnsmasq-base" in system.packages and "dnsmasq" not in system.packages
    assert "xray" in system.users
    # DHCP — своя служба со своим конфигом: в /etc/dnsmasq.d XGW больше ничего не кладёт.
    conf = (paths.etc / "dnsmasq.conf").read_text(encoding="utf-8")
    assert "interface=lan0" in conf and "port=0" in conf and "user=dnsmasq" in conf
    assert f"dhcp-leasefile={paths.var / 'dhcp.leases'}" in conf
    assert not (paths.root / "etc/dnsmasq.d/xgw.conf").exists()
    assert "dnsmasq.service" not in system.units

    lan_profile = system.profile(nm.PROFILE)
    assert lan_profile["device"] == "lan0" and lan_profile["ipv4.method"] == "manual"
    assert lan_profile["ipv4.addresses"] == "192.168.50.1/24"
    assert lan_profile["ipv4.never-default"] == "yes" and lan_profile["ipv6.method"] == "disabled"
    assert system.profile("Wired connection 2")["connection.autoconnect"] == "no"
    assert system.profile("wan")["ipv6.method"] == "disabled"
    assert ("nmcli", "device", "reapply", "wan0") in system.calls

    assert box.forward() == "1"
    assert "net.ipv4.ip_forward = 1" in paths.sysctl_file.read_text(encoding="utf-8")
    for unit in ("xgw-net.service", "xgw.service", "xgw-dhcp.service"):
        assert system.units[unit] == {"active": True, "enabled": True}, unit
    # Xray запускает первая генерация конфига (в тесте подменена).
    assert system.units["xgw-xray.service"]["enabled"]
    for unit in UNIT_FILES:
        assert (paths.systemd_dir / unit).read_text(encoding="utf-8") == (
            REPO / "packaging" / unit).read_text(encoding="utf-8")
    assert "tproxy to 127.0.0.1:12345" in system.kernel.table and system.kernel.rules
    assert (paths.lib_dir / "xgw" / "cli.py").exists()
    assert not list((paths.lib_dir / "xgw").rglob("__pycache__"))
    assert "/opt/xgw/lib" in paths.launcher.read_text(encoding="utf-8")
    assert paths.xray_bin.exists()

    journal = Journal(paths.journal_file)
    assert journal.get("packages") == ["dnsmasq-base"] and journal.get("user_created") is True
    assert "dnsmasq" not in journal.data  # штатную службу dnsmasq XGW не трогает
    assert journal.get("sysctl") == {
        "net.ipv4.ip_forward": "0", "net.ipv6.conf.all.forwarding": "0"}
    assert journal.get("nm_lan")["disabled"] == [{
        "uuid": box.old_lan, "name": "Wired connection 2", "autoconnect": "yes", "active": True}]
    assert journal.get("nm_wan")["ipv6_method"] == "auto"
    assert journal.get("sleep") == list(sleep.TARGETS)
    assert journal.get("capture") == {
        "mark_proxy": 1, "route_table": 100, "tun_route_table": 101, "tun_name": "xgwtun0",
    }
    assert journal.get("finished")
    assert paths.journal_file.stat().st_mode & 0o777 == 0o600
    assert paths.launcher.stat().st_mode & 0o777 == 0o755


def test_ipv6_proxy_leaves_ipv6_on_wan_and_loads_its_rules(box):
    box.cfg.network.ipv6 = "proxy"
    box.answers = [False]
    assert box.installer().run() == 1
    plan = box.text()
    assert "IPv6 самой машины пойдёт через Xray" in plan and "будет отключён" not in plan

    assert box.install() == 0, box.text()
    system = box.system
    assert system.profile("wan")["ipv6.method"] == "auto"  # чужой профиль не тронут
    assert ("nmcli", "device", "reapply", "wan0") not in system.calls
    assert "nm_wan" not in Journal(box.paths.journal_file).data
    # Перехват IPv6 машины загружен: отдельные правило и маршрут и своя таблица.
    assert "tproxy ip6 to [::1]:12345" in system.kernel.table6
    assert system.kernel.rules6 and system.kernel.route6

    assert box.uninstall() == 0, box.text()
    assert system.kernel.tables == {} and system.kernel.rules6 == [] and not system.kernel.route6


def test_ipv6_mode_changes_on_update_preserve_wan_profile(box):
    assert box.install() == 0
    assert box.system.profile("wan")["ipv6.method"] == "disabled"
    box.cfg.network.ipv6 = "proxy"
    assert box.install() == 0, box.text()
    assert box.system.profile("wan")["ipv6.method"] == "disabled"  # текущее состояние сохранено
    assert Journal(box.paths.journal_file).get("nm_wan")["ipv6_method"] == "auto"
    assert "обратная миграция IPv6 при обновлении не выполняется" in box.text()
    box.cfg.network.ipv6 = "off"
    assert box.install() == 0
    assert box.system.profile("wan")["ipv6.method"] == "disabled"
    assert Journal(box.paths.journal_file).get("nm_wan")["ipv6_method"] == "auto"
    assert box.system.kernel.rules6 == [] and "tproxy" not in box.system.kernel.table6


def _netplan_wan(box: "Box") -> Path:
    """Профиль WAN описан в /etc/netplan (как у серверов и cloud-init): ipv6.method ignore."""
    box.system.profile("wan").update({
        "filename": "/run/NetworkManager/system-connections/netplan-wan0.nmconnection",
        "ipv6.method": "ignore",
    })
    key = box.proc / "net/ipv6/conf/wan0/disable_ipv6"
    key.parent.mkdir(parents=True, exist_ok=True)
    key.write_text("0\n", encoding="ascii")
    return key


@pytest.mark.parametrize("lan_if", ["lan0", ""])
def test_netplan_wan_gets_ipv6_off_by_sysctl_and_back(box, lan_if):
    """WIN-03: после nmcli modify NetworkManager 1.46 переписал профиль WAN из netplan с
    `match: {}`, и после удаления XGW и перезагрузки он встал на карту LAN. Теперь такой
    профиль не меняется: IPv6 на карте выключает sysctl, удаление его возвращает."""
    box.cfg.network.lan_if = lan_if
    key = _netplan_wan(box)
    assert box.install() == 0, box.text()
    system = box.system
    assert system.profile("wan")["ipv6.method"] == "ignore"
    assert not [call for call in system.commands("nmcli", "connection", "modify")
                if system.uuid_of("wan") in call]
    assert key.read_text(encoding="ascii").strip() == "1"
    text = box.paths.sysctl_file.read_text(encoding="utf-8")
    assert "net/ipv6/conf/wan0/disable_ipv6 = 1" in text
    assert ("net.ipv4.ip_forward = 1" in text) == bool(lan_if)  # форвардинг — только с LAN
    assert "IPv6 на wan0 отключён" in box.text() and "описан в netplan" in box.text()
    journal = Journal(box.paths.journal_file)
    assert journal.get("nm_wan")["sysctl"] is True
    assert journal.get("sysctl")["net/ipv6/conf/wan0/disable_ipv6"] == "0"

    assert box.install() == 0, box.text()  # повторная установка ничего не портит
    assert key.read_text(encoding="ascii").strip() == "1"
    assert Journal(box.paths.journal_file).get("sysctl")["net/ipv6/conf/wan0/disable_ipv6"] == "0"

    box.out.clear()
    assert box.uninstall() == 0, box.text()
    assert key.read_text(encoding="ascii").strip() == "0"
    assert not box.paths.sysctl_file.exists()
    assert system.profile("wan")["ipv6.method"] == "ignore"
    assert "IPv6 на wan0 — как до установки" in box.text() and "✗" not in box.text()


def test_netplan_wan_ipv6_boot_setting_is_preserved_when_proxy_is_selected(box):
    key = _netplan_wan(box)
    assert box.install() == 0
    box.cfg.network.ipv6 = "proxy"
    assert box.install() == 0, box.text()
    assert key.read_text(encoding="ascii").strip() == "1"
    text = box.paths.sysctl_file.read_text(encoding="utf-8")
    assert "net/ipv6/conf/wan0/disable_ipv6 = 1" in text
    assert Journal(box.paths.journal_file).get("nm_wan")["sysctl"] is True


def test_second_install_keeps_the_original_state_in_the_journal(box):
    assert box.install() == 0
    first = Journal(box.paths.journal_file).data
    assert box.install() == 0, box.text()
    second = Journal(box.paths.journal_file).data
    for key in ("sysctl", "nm_lan", "nm_wan", "packages", "user_created", "fp_users_created",
                "singbox_user_created", "panel_read_user_created", "sleep"):
        assert second[key] == first[key], key
    # Профиль один, а не по одному на каждый запуск.
    assert sum(1 for item in box.system.profiles.values()
               if item["connection.id"] == nm.PROFILE) == 1
    # Оба ядра, работники пула и читатель панели создаются по одному разу.
    assert [call[-1] for call in box.system.commands("useradd")] == [
        SINGBOX_USER, "xgw-vpn", "xgw-fps", "xgw-panel-read", "xray"]


def test_install_and_uninstall_quic_buffers_in_machine_only_mode(box):
    read_limit, write_limit = sysctl.QUIC_BUFFERS
    floor = sysctl.QUIC_BUFFER_MIN
    (box.proc / read_limit).parent.mkdir(parents=True)
    sysctl.write(read_limit, "212992", box.proc)
    sysctl.write(write_limit, str(floor), box.proc)
    box.cfg.network.lan_if = ""
    box.cfg.network.quic_buffer_tuning = True

    assert box.install() == 0, box.text()
    assert sysctl.quic_buffer_size(read_limit, box.proc) == floor
    assert not box.paths.sysctl_file.exists()
    journal = box.paths.run / "quic-buffers.json"
    assert json.loads(journal.read_text()) == {read_limit: 212992}
    assert box.uninstall() == 0, box.text()
    assert sysctl.quic_buffer_size(read_limit, box.proc) == 212992
    assert sysctl.quic_buffer_size(write_limit, box.proc) == floor
    assert not journal.exists()


def test_machine_only_mode_does_not_touch_lan_things(box):
    box.cfg.network.lan_if = ""
    assert box.install() == 0, box.text()
    assert "dnsmasq-base" not in box.system.packages
    assert not (box.paths.etc / "dnsmasq.conf").exists()
    assert not box.system.units.get("xgw-dhcp.service", {}).get("enabled")
    assert not box.paths.sysctl_file.exists() and box.forward() == "0"
    assert nm.PROFILE not in [item["connection.id"] for item in box.system.profiles.values()]
    assert box.system.profile("Wired connection 2")["connection.autoconnect"] == "yes"
    assert "chain output" in box.system.kernel.table  # перехват трафика самой машины
    assert "Роутер:" not in box.text()
    # Сон не трогается: без роутера уснувшая машина никого без интернета не оставляет.
    assert not box.system.commands("systemctl", "mask")
    assert "sleep" not in Journal(box.paths.journal_file).data
    assert "сон не трогается" in box.text() and "замаскирован" not in box.text()
    assert "gsettings" not in box.text()
    box.out.clear()
    assert box.uninstall() == 0, box.text()
    assert not box.system.commands("systemctl", "unmask") and "размаскирован" not in box.text()


def test_sleep_mask_follows_the_router(box):
    """Маску со сна снимает и повторная установка уже без роутера (или с
    disable_sleep = false), а не только удаление; с роутером она возвращается."""
    assert box.install() == 0
    assert "сон замаскирован" in box.text() and "gsettings" in box.text()
    assert Journal(box.paths.journal_file).get("sleep") == list(sleep.TARGETS)

    box.cfg.network.lan_if = ""
    box.out.clear()
    box.answers = [False]
    assert box.installer().run() == 1
    assert "маска, поставленная прошлой установкой, будет снята" in box.text()
    assert not box.system.commands("systemctl", "unmask")  # план показан, система не тронута

    box.out.clear()
    assert box.install() == 0, box.text()
    assert box.system.calls.count(("systemctl", "unmask", *sleep.TARGETS)) == 1
    assert "сон размаскирован" in box.text() and "gsettings" not in box.text()
    assert "sleep" not in Journal(box.paths.journal_file).data
    assert box.install() == 0  # повторно снимать нечего
    assert box.system.calls.count(("systemctl", "unmask", *sleep.TARGETS)) == 1

    box.cfg.network.lan_if = "lan0"
    assert box.install() == 0
    assert Journal(box.paths.journal_file).get("sleep") == list(sleep.TARGETS)
    box.cfg.network.disable_sleep = False
    assert box.install() == 0
    assert box.system.calls.count(("systemctl", "unmask", *sleep.TARGETS)) == 2
    assert "sleep" not in Journal(box.paths.journal_file).data


def test_capture_stays_off_when_xray_did_not_start(box):
    box.xray_ok = False
    assert box.install() == 0
    assert "Xray не запущен, поэтому перехват не включён" in box.text()
    assert "XGW установлен, но Xray пока не запущен." in box.text()
    # Шлюз остаётся роутером, но ничего не перехватывает: интернет работает напрямую.
    assert "tproxy" not in box.system.kernel.table and "masquerade" in box.system.kernel.table
    assert not box.system.kernel.rules
    assert box.installer().capture.mode() == "off"


def test_reinstall_keeps_capture_enabled_even_if_xray_is_down(box):
    assert box.install() == 0
    box.out.clear()
    box.xray_ok = False
    assert box.install() == 1
    assert "перехват не готов после установки" in box.text()
    assert "выбранный режим сохранён" in box.text()
    assert box.installer().capture.mode() == "on"
    assert "tproxy" in box.system.kernel.table
    assert box.system.units["xgw.service"]["active"]


def test_ufw_rules_are_added_only_after_confirmation(box):
    box.system.ufw_active = True
    before = ufw.before_rules(box.paths.root)
    before.parent.mkdir(parents=True)
    before.write_text(BEFORE_RULES, encoding="utf-8")

    box.answers = [True, False]
    assert box.installer().run() == 0
    assert "ufw включён. Добавить правила" in box.questions[1]
    assert box.system.ufw_rules == [] and before.read_text(encoding="utf-8") == BEFORE_RULES
    assert "правила ufw не добавлены" in box.text()

    assert box.install() == 0
    assert box.system.ufw_rules == [
        ("allow", "in", "on", "lan0"),
        ("route", "allow", "in", "on", "lan0", "out", "on", "wan0"),
        ("route", "allow", "in", "on", "fpv+", "out", "on", "wan0"),
    ]
    lines = before.read_text(encoding="utf-8").splitlines()
    rule = "-A ufw-before-input -i lan0 -m mark --mark 0x1 -j ACCEPT"
    assert lines.index(rule) == lines.index(ufw.ANCHOR) - 1  # до перехода в ufw-not-local
    assert box.system.ufw_reloads == 1
    assert (box.paths.backup_dir / "ufw-before.rules").read_text(encoding="utf-8") == BEFORE_RULES

    assert box.install() == 0  # повтор не плодит строки
    assert before.read_text(encoding="utf-8").count(rule) == 1
    assert box.uninstall() == 0
    assert box.system.ufw_rules == [] and before.read_text(encoding="utf-8") == BEFORE_RULES


@pytest.mark.parametrize(("locale", "language"), [("C", "C"), ("ru_RU.UTF-8", "ru")])
def test_ufw_preserves_owner_rules_across_reinstall(box, monkeypatch, locale, language):
    monkeypatch.setenv("LC_ALL", locale)
    monkeypatch.setenv("LANGUAGE", language)
    box.system.ufw_active = True
    wanted = ufw.wanted("lan0", "wan0")
    owner_rules = [tuple(wanted[0]), ("allow", "in", "on", "other0")]
    box.system.ufw_rules[:] = owner_rules
    before = ufw.before_rules(box.paths.root)
    before.parent.mkdir(parents=True)
    before.write_text(BEFORE_RULES, encoding="utf-8")

    assert box.install() == 0
    assert box.install() == 0
    assert box.system.ufw_rules == owner_rules + [tuple(rule) for rule in wanted[1:]]
    assert box.installer().journal.get("ufw") == wanted[1:]
    assert before.read_text(encoding="utf-8").count(ufw.MARKER) == 1

    assert box.uninstall() == 0
    assert box.system.ufw_rules == owner_rules
    assert before.read_text(encoding="utf-8") == BEFORE_RULES


def test_network_failure_rolls_everything_back(box):
    box.system.refuse["systemctl daemon-reload"] = "Failed to reload daemon"
    assert box.install() == 1
    text = box.text()
    assert "настройка сети не удалась" in text and "Возвращаю сеть" in text
    assert "Сеть возвращена в состояние до установки." in text
    system = box.system
    assert nm.PROFILE not in [item["connection.id"] for item in system.profiles.values()]
    assert system.profile("Wired connection 2")["connection.autoconnect"] == "yes"
    assert system.profile("Wired connection 2")["device"] == "lan0"
    assert system.profile("wan")["ipv6.method"] == "auto"
    assert box.forward() == "0" and not box.paths.sysctl_file.exists()
    assert not any((box.paths.systemd_dir / unit).exists() for unit in UNIT_FILES)
    assert not system.kernel.tables and not system.kernel.rules
    assert not (box.paths.etc / "dnsmasq.conf").exists()
    # Код и то, что установка не откатывает, остаются — повторный запуск о них помнит.
    assert box.paths.launcher.exists() and "xray" in system.users
    assert set(Journal(box.paths.journal_file).data) == {
        "packages", "user_created", "singbox_user_created", "fp_users_created",
        "panel_read_user_created"}


def test_system_failure_stops_before_the_network_is_touched(box):
    box.system.refuse["apt-get install"] = "E: Unable to locate package dnsmasq-base"
    assert box.install() == 1
    assert "установка остановлена" in box.text() and "Сеть не менялась" in box.text()
    assert not box.system.commands("nmcli", "connection", "add")
    assert not box.system.kernel.tables and box.forward() == "0"


# --- повторная установка на работающем шлюзе (отчёт 0.1.15, Д1 и Д2) ----------------


def _gateway_works(box: Box) -> None:
    system = box.system
    assert system.profile(nm.PROFILE)["device"] == "lan0"
    assert (box.paths.etc / "dnsmasq.conf").exists()
    for unit in ("xgw-net.service", "xgw-dhcp.service"):
        assert system.units[unit]["active"], unit
    assert all((box.paths.systemd_dir / unit).exists() for unit in UNIT_FILES)
    assert system.kernel.tables and system.kernel.rules and box.forward() == "1"


def test_slow_daemon_stop_does_not_undo_the_install(box):
    """Демон, занятый шагом, останавливался 79 с; установка ждала перезапуска 60 с, сочла
    это сбоем сети и откатила всё — дом почти 11 минут был без шлюза."""
    assert box.install() == 0
    box.out.clear()
    box.system.slow["systemctl restart xgw.service"] = 79.0
    assert box.install() == 0
    text = box.text()
    assert "Возвращаю сеть" not in text and "демон xgw запущен" in text
    _gateway_works(box)


def test_installer_waits_longer_than_systemd_stops_the_daemon():
    from xgw.install import DAEMON_STOP_TIMEOUT, DAEMON_STOP_WAIT

    unit = (REPO / "packaging" / "xgw.service").read_text(encoding="utf-8")
    stop = [line.split("=", 1)[1] for line in unit.splitlines()
            if line.startswith("TimeoutStopSec=")]
    assert stop == [f"{DAEMON_STOP_TIMEOUT:.0f}"]
    assert DAEMON_STOP_WAIT >= DAEMON_STOP_TIMEOUT + 20


@pytest.mark.parametrize("reinstall", [False, True], ids=["first", "reinstall"])
def test_daemon_that_does_not_start_leaves_the_network_working(box, reinstall):
    """Сеть, DHCP и правила продолжают работать при сбое запуска демона.

    На обновлении код 0 требует подтверждённого запуска ранее остановленного демона.
    """
    if reinstall:
        assert box.install() == 0
        box.out.clear()
    verb = "start" if reinstall else "restart"
    box.system.refuse[f"{verb} xgw.service"] = "Job for xgw.service failed"
    assert box.install() == (1 if reinstall else 0)
    text = box.text()
    assert "Возвращаю сеть" not in text and "демон xgw пока не запущен" in text
    assert "Job for xgw.service failed" in text
    if reinstall:
        assert "остановленный для обновления демон не запущен" in text
        assert box.system.commands("systemctl", "stop", "xgw.service")
        assert len(box.system.commands("systemctl", "start", "xgw.service")) == 2
    else:
        assert "Предупреждений:" in text
    _gateway_works(box)
    assert "finished" in Journal(box.paths.journal_file)


def test_failed_reinstall_keeps_the_working_gateway(box):
    """Откат к состоянию до XGW уместен после неудачной первой установки, но не поверх
    работающей: он убрал бы адрес LAN и DHCP, и устройства остались бы без интернета."""
    assert box.install() == 0
    box.out.clear()
    box.system.refuse["systemctl daemon-reload"] = "Failed to reload daemon"
    assert box.install() == 1
    text = box.text()
    assert "настройка сети не удалась" in text and "сеть не откатываю" in text
    assert "Возвращаю сеть" not in text and "sudo xgw disable" in text
    _gateway_works(box)
    assert box.system.units["xgw.service"]["active"]
    # Журнал помнит прошлую установку: следующий сбой тоже не откатит сеть.
    assert "finished" in Journal(box.paths.journal_file)


def test_reinstall_rejects_invalid_python_without_stopping_daemon(box, tmp_path):
    assert box.install() == 0
    paths = box.paths
    target = paths.lib_dir / "xgw"
    qt = target / "_desktop/vpn_ui/qt.py"
    installed = {path: path.read_bytes() for path in
                 (qt, target / "daemon.py", paths.config_file, paths.launcher)}
    installer = box.installer()
    installer.source_root = release = tmp_path / "release"
    gui_bundle.copy_to_stage(REPO / "vpn_ui", release / "vpn_ui")
    shutil.copytree(REPO / "packaging", release / "packaging")
    (release / "vpn_ui/qt.py").write_text("def broken(:\n", encoding="utf-8")

    def run(argv, **kwargs):
        if "compileall" in argv:
            return cmd.run(argv, **kwargs)
        return box.system(argv, **kwargs)

    installer.runner = run
    box.system.calls.clear()
    assert installer.run(assume_yes=True) == 1
    assert "SyntaxError" in box.text() and "qt.py" in box.text()
    assert {path: path.read_bytes() for path in installed} == installed
    assert not any((paths.lib_dir / name).exists() for name in ("xgw.new", "xgw.old"))
    assert not box.system.commands("systemctl", "stop", "xgw.service")
    assert not box.system.commands("systemctl", "start", "xgw.service")
    assert box.system.units["xgw.service"]["active"]
    _gateway_works(box)


@pytest.mark.parametrize(("damage", "name"), [
    ("missing", "index.html"),
    ("empty", "app.js"),
    ("symlink", "app.css"),
])
def test_install_rejects_incomplete_panel_before_preparing_machine(
    box, tmp_path, monkeypatch, damage, name,
):
    assets = tmp_path / "web"
    shutil.copytree(install_module.panel.UI_DIR, assets)
    asset = assets / name
    asset.unlink()
    if damage == "empty":
        asset.touch()
    elif damage == "symlink":
        asset.symlink_to(install_module.panel.UI_DIR / name)
    monkeypatch.setattr(install_module.panel, "UI_DIR", assets)

    before = box.paths.config_file.read_bytes()
    assert box.install(force=True) == 1
    assert "файл веб-панели" in box.text() and name in box.text()
    assert not box.system.calls
    assert not box.paths.launcher.exists() and not box.paths.journal_file.exists()
    assert box.paths.config_file.read_bytes() == before


def test_reinstall_rejects_missing_staged_panel_before_pausing_daemon(box, monkeypatch):
    assert box.install() == 0
    target = box.paths.lib_dir / "xgw"
    staged = target.with_name("xgw.new")
    asset = Path("ui/index.html")
    copytree = shutil.copytree
    previous = (target / asset).read_bytes()

    def omit_file(source, destination, *args, **kwargs):
        result = copytree(source, destination, *args, **kwargs)
        if destination == staged:
            (destination / asset).unlink()
        return result

    box.system.calls.clear()
    monkeypatch.setattr(shutil, "copytree", omit_file)
    assert box.install() == 1
    assert "файл веб-панели" in box.text() and asset.name in box.text()
    assert not box.system.commands("systemctl", "stop", "xgw.service")
    assert not box.system.commands("systemctl", "start", "xgw.service")
    assert (target / asset).read_bytes() == previous
    assert not staged.exists() and not box.installer()._code_pending().exists()
    assert box.system.units["xgw.service"]["active"]
    _gateway_works(box)


@pytest.mark.parametrize("stop_fails", [False, True])
def test_reinstall_compiles_before_stopping_daemon(box, stop_fails):
    assert box.install() == 0
    lib = box.paths.lib_dir
    installed_qt = lib / "xgw/_desktop/vpn_ui/qt.py"
    previous = installed_qt.read_bytes() + b"\n# previous version\n"
    installed_qt.write_bytes(previous)
    box.system.calls.clear()
    if stop_fails:
        box.system.refuse["systemctl stop xgw.service"] = "failed to stop xgw.service"

    assert box.install() == int(stop_fails)
    calls = box.system.calls
    compile_at, = (index for index, call in enumerate(calls) if "compileall" in call)
    stop_at = calls.index(("systemctl", "stop", "xgw.service"))
    start_at = calls.index(("systemctl", "start", "xgw.service"))
    assert compile_at < stop_at < start_at
    expected = previous if stop_fails else (REPO / "vpn_ui/qt.py").read_bytes()
    assert installed_qt.read_bytes() == expected
    assert not any((lib / name).exists() for name in ("xgw.new", "xgw.old"))
    assert box.system.units["xgw.service"]["active"]
    _gateway_works(box)


@pytest.mark.parametrize("phase", ["copy_packaging", "activate_example", "write_launcher"])
def test_reinstall_preserves_complete_previous_package_on_code_file_failure(
    box, tmp_path, monkeypatch, phase,
):
    assert box.install() == 0
    paths = box.paths
    assets = [paths.lib_dir / "xgw/daemon.py", paths.lib_dir / "xgw/_desktop/vpn_ui/qt.py",
              paths.opt / "packaging/xgw.service", paths.opt / "config.example.toml",
              paths.launcher]
    for path in assets:
        path.write_bytes(path.read_bytes() + b"\n# previous revision\n")
    before = {path: path.read_bytes() for path in [*assets, paths.config_file]}
    install = box.installer()
    install.source_root = release = tmp_path / "release"
    gui_bundle.copy_to_stage(REPO / "vpn_ui", release / "vpn_ui")
    shutil.copytree(REPO / "packaging", release / "packaging")
    shutil.copyfile(REPO / "config.example.toml", release / "config.example.toml")
    staged_example = paths.opt / "config.example.toml.new"

    real_copytree, real_replace = shutil.copytree, os.replace

    def copytree(source, destination, *args, **kwargs):
        if phase == "copy_packaging" and source == release / "packaging":
            destination.mkdir()
            (destination / "incomplete").touch()
            raise OSError("injected package failure")
        return real_copytree(source, destination, *args, **kwargs)

    def replace(source, destination):
        if ((phase == "activate_example" and source == staged_example)
                or (phase == "write_launcher" and destination == paths.launcher)):
            raise OSError("injected package failure")
        real_replace(source, destination)

    def leftovers():
        return [path for directory in (paths.opt, paths.lib_dir) for path in directory.iterdir()
                if path.suffix in (".new", ".old")]

    box.system.calls.clear()
    with monkeypatch.context() as patch:
        patch.setattr(shutil, "copytree", copytree)
        patch.setattr(os, "replace", replace)
        assert install.run(assume_yes=True) == 1

    assert "injected package failure" in box.text()
    assert {path: path.read_bytes() for path in before} == before
    assert not leftovers()
    stopped = box.system.commands("systemctl", "stop", "xgw.service")
    assert bool(stopped) == (phase != "copy_packaging")
    assert box.system.units["xgw.service"]["active"]
    _gateway_works(box)

    assert box.install() == 0
    assert all(path.read_bytes() != before[path] for path in assets)
    assert paths.config_file.read_bytes() == before[paths.config_file]
    assert not leftovers()


@pytest.mark.parametrize("mode", [0o700, 0o755, 0o775])
def test_code_rollback_restores_lib_mode_after_launcher_replacement(box, monkeypatch, mode):
    installer = box.installer()
    installer._code()
    paths = box.paths
    paths.lib_dir.chmod(mode)
    paths.launcher.write_bytes(b"#!/bin/false\n")
    previous = paths.launcher.read_bytes()
    write = install_module.atomic_write_text

    def fail_after_write(path, text, **kwargs):
        assert path == paths.launcher
        assert stat.S_IMODE(paths.lib_dir.stat().st_mode) == 0o755
        write(path, text, **kwargs)
        raise OSError("launcher publication failed")

    with monkeypatch.context() as patch:
        patch.setattr(install_module, "atomic_write_text", fail_after_write)
        with pytest.raises(OSError, match="launcher publication failed"):
            installer._code()

    assert paths.launcher.read_bytes() == previous
    assert stat.S_IMODE(paths.lib_dir.stat().st_mode) == mode
    assert not installer._code_pending().exists()
    installer._code()
    assert stat.S_IMODE(paths.lib_dir.stat().st_mode) == 0o755


@pytest.mark.parametrize(("cut", "mode", "legacy"), [
    ("packaging_saved", 0o700, False),
    ("launcher_published", 0o775, False),
    ("launcher_published", 0o755, True),
])
def test_retry_recovers_interrupted_code_install_before_new_preparation(
    box, tmp_path, monkeypatch, cut, mode, legacy,
):
    install = box.installer()
    install._code()
    paths = box.paths
    paths.lib_dir.chmod(mode)
    assets = [paths.lib_dir / "xgw/daemon.py", paths.opt / "packaging/xgw.service",
              paths.opt / "config.example.toml", paths.launcher]
    for path in assets:
        path.write_bytes(path.read_bytes() + b"\n# prior revision\n")
    previous = {path: path.read_bytes() for path in [*assets, paths.config_file]}
    real_replace = os.replace

    def replace(source, destination):
        real_replace(source, destination)
        if ((cut == "packaging_saved" and destination == paths.opt / "packaging.old")
                or (cut == "launcher_published" and destination == paths.launcher)):
            raise SystemExit(23)

    with monkeypatch.context() as patch:
        patch.setattr(os, "replace", replace)
        with pytest.raises(SystemExit, match="23"):
            install._code()
    pending = install._code_pending()
    saved = json.loads(pending.read_text(encoding="utf-8"))
    assert saved["lib_mode"] == mode
    if legacy:
        del saved["lib_mode"]
        pending.write_text(json.dumps(saved), encoding="utf-8")
    assert assets[0].read_bytes() != previous[assets[0]]

    retry = box.installer()
    retry.source_root = tmp_path / "invalid-source"
    with pytest.raises(OSError, match="Proton UI"):
        retry._code()
    assert {path: path.read_bytes() for path in previous} == previous
    assert stat.S_IMODE(paths.lib_dir.stat().st_mode) == mode
    assert not install._code_pending().exists()
    assert not (paths.lib_dir / "xgw.old").exists()
    assert not (paths.launcher.parent / ".xgw.install.old").exists()
    assert not (paths.opt / "packaging.new").exists()


@pytest.mark.parametrize("failure", ["next_preparation", "stop", "restore", "journal"])
def test_reinstall_recovers_code_only_while_daemon_is_stopped(box, monkeypatch, failure):
    assert box.install() == 0
    installer = box.installer()
    paths = box.paths
    target = paths.lib_dir / "xgw"
    backup = target.with_name("xgw.old")
    pending = installer._code_pending()
    daemon = target / "daemon.py"
    previous = daemon.read_bytes()
    config = paths.config_file.read_bytes()
    launcher = paths.launcher.read_bytes()
    target.rename(backup)
    target.mkdir()
    daemon.write_bytes(b"# interrupted generation\n")
    record = (b'{"package": true, "launcher": true}'
              if failure != "journal" else b'{"launcher": true}')
    pending.write_bytes(record)

    active = box.system.units["xgw.service"]
    replace = os.replace
    activity_at_restore = []

    def restore(source, destination):
        if source == backup:
            activity_at_restore.append(active["active"])
            if failure == "restore":
                raise OSError("files could not be restored")
        replace(source, destination)

    def prepare(*, before_switch):
        assert failure == "next_preparation"
        assert not pending.exists()
        assert daemon.read_bytes() == previous
        raise OSError("next preparation failed")

    box.system.calls.clear()
    with monkeypatch.context() as patch:
        patch.setattr(os, "replace", restore)
        patch.setattr(installer, "_install_code", prepare)
        if failure == "stop":
            patch.setitem(box.system.refuse, "systemctl stop xgw.service", "stop failed")
        assert installer.run(assume_yes=True) == 1

    assert paths.config_file.read_bytes() == config
    assert paths.launcher.read_bytes() == launcher
    stop = ("systemctl", "stop", "xgw.service")
    start = ("systemctl", "start", "xgw.service")
    if failure == "next_preparation":
        assert activity_at_restore == [False]
        assert not pending.exists() and not backup.exists()
        assert box.system.calls.index(stop) < box.system.calls.index(start)
        assert active["active"]
    else:
        assert pending.read_bytes() == record and (backup / "daemon.py").read_bytes() == previous
        assert start not in box.system.calls
        assert (stop in box.system.calls) == (failure != "journal")
        assert active["active"] == (failure != "restore")
        if failure == "restore":
            assert activity_at_restore == [False]
            assert "восстановление файлов XGW не завершено" in box.text()
            assert box.install() == 0
            assert active["active"] and not pending.exists() and not backup.exists()
        else:
            assert not activity_at_restore
            assert daemon.read_bytes() == b"# interrupted generation\n"


def test_code_asset_sync_failure_stops_before_pausing_daemon(durability_box, monkeypatch):
    installer = durability_box.installer()
    installer._code()
    paths = durability_box.paths
    before = paths.launcher.read_bytes()
    synced = os.fsync
    paused = []

    def fail_staged_write(fd):
        if os.readlink(f"/proc/self/fd/{fd}").startswith(str(paths.lib_dir / "xgw.new") + "/"):
            raise OSError("staged code not synced")
        synced(fd)

    with monkeypatch.context() as patch:
        patch.setattr(os, "fsync", fail_staged_write)
        with pytest.raises(OSError, match="staged code not synced"):
            installer._code(before_switch=lambda: paused.append(True))
    assert not paused
    assert not installer._code_pending().exists()
    assert not (paths.lib_dir / "xgw.new").exists()
    assert paths.launcher.read_bytes() == before


def test_code_requires_durable_journal_before_replacing_files(durability_box, monkeypatch):
    installer = durability_box.installer()
    installer._code()
    paths = durability_box.paths
    target = paths.lib_dir / "xgw"
    previous_inode = target.stat().st_ino
    pending = installer._code_pending()
    sync = path_io.sync_directory

    def fail_journal_sync(directory):
        if directory == pending.parent and pending.exists():
            raise OSError("code journal not synced")
        sync(directory)

    with monkeypatch.context() as patch:
        patch.setattr(path_io, "sync_directory", fail_journal_sync)
        with pytest.raises(OSError, match="code journal not synced"):
            installer._code()
    assert target.stat().st_ino == previous_inode
    assert not target.with_name("xgw.old").exists()
    assert pending.exists()
    installer._code()
    assert not pending.exists()
    assert not target.with_name("xgw.old").exists()


def test_code_keeps_rollback_files_until_journal_removal_is_durable(durability_box, monkeypatch):
    installer = durability_box.installer()
    installer._code()
    paths = durability_box.paths
    pending = installer._code_pending()
    old_launcher = paths.launcher.with_name(".xgw.install.old")
    old_package = paths.lib_dir / "xgw.old"
    original = paths.launcher.read_bytes()
    sync = install_module.sync_directory

    def fail_retirement(directory):
        if directory == pending.parent and old_launcher.exists() and not pending.exists():
            raise OSError("code journal removal not synced")
        sync(directory)

    with monkeypatch.context() as patch:
        patch.setattr(install_module, "sync_directory", fail_retirement)
        with pytest.raises(OSError, match="code journal removal not synced"):
            installer._code()

    assert not pending.exists()
    assert old_launcher.read_bytes() == original
    assert old_package.is_dir()
    installer._code()
    assert not old_launcher.exists() and not old_package.exists()


# --- удаление ---------------------------------------------------------------------


def test_uninstall_returns_everything(box):
    assert box.install() == 0
    box.out.clear()
    assert box.uninstall() == 0, box.text()
    system, paths = box.system, box.paths
    assert "XGW удалён" in box.text() and "✗" not in box.text()
    assert [item["connection.id"] for item in system.profiles.values()] == [
        "wan", "Wired connection 2"]
    old = system.profile("Wired connection 2")
    assert old["connection.autoconnect"] == "yes" and old["device"] == "lan0"
    assert system.profile("wan")["ipv6.method"] == "auto"
    assert box.forward() == "0" and not paths.sysctl_file.exists()
    assert not system.kernel.tables and not system.kernel.rules and not system.kernel.route
    for unit in UNIT_FILES:
        assert not (paths.systemd_dir / unit).exists()
        if unit not in (FP_UNIT, "xgw-core-recover@.service"):
            # Шаблоны не включают. При удалении останавливаются их экземпляры.
            assert system.units[unit] == {"active": False, "enabled": False}
    assert ("systemctl", "stop", "xgw-fp@*.service") in system.calls
    assert ("systemctl", "stop", "xgw-core-recover@xray.service",
            "xgw-core-recover@sing-box.service") in system.calls
    assert not set(FP_USERS) & set(system.users)
    assert not (paths.etc / "dnsmasq.conf").exists()
    assert "dnsmasq.service" not in system.units  # штатную службу XGW не трогал
    assert "xray" not in system.users
    assert SINGBOX_USER not in system.users
    assert ("systemctl", "unmask", *sleep.TARGETS) in system.calls
    assert not paths.opt.exists() and not paths.var.exists() and not paths.launcher.exists()
    assert not paths.xray_config_dir.exists()
    assert paths.config_file.exists() and "Конфиг оставлен" in box.text()
    assert "sudo apt remove dnsmasq-base" in box.text()
    # Демон останавливается раньше, чем снимаются правила: иначе он вернул бы их.
    calls = system.calls
    assert calls.index(("systemctl", "disable", "--now", "xgw.service")) < calls.index(
        ("nft", "-f", "-"), calls.index(("systemctl", "disable", "--now", "xgw.service")))


def test_uninstall_keeps_panel_settings_but_not_their_lock_file(box):
    assert box.install() == 0
    store = managed.path_for(box.paths.config_file)
    assert managed.set_sticky(store, False)
    assert managed.lock_path(store).exists()
    assert box.uninstall() == 0, box.text()
    assert store.exists() and not managed.lock_path(store).exists()


def test_uninstall_purge_removes_the_config_too(box):
    assert box.install() == 0
    assert box.uninstall(purge=True) == 0
    assert not box.paths.etc.exists()


def test_uninstall_keeps_things_that_existed_before(box):
    system = box.system
    system.packages.update({"dnsmasq", "dnsmasq-base"})
    system.missing.discard("dnsmasq")
    system.users.add("xray")
    system.users.add(SINGBOX_USER)
    system.unit("dnsmasq.service").update(active=True, enabled=True)
    assert box.install() == 0
    # Своя служба DHCP не мешает штатной: та как работала, так и работает.
    assert system.units["dnsmasq.service"] == {"active": True, "enabled": True}
    assert box.uninstall() == 0
    assert "xray" in system.users  # пользователь был и до XGW
    assert SINGBOX_USER in system.users
    assert system.units["dnsmasq.service"] == {"active": True, "enabled": True}
    assert "sudo apt remove" not in box.text()


@pytest.mark.parametrize("before", [
    {"package": True, "enabled": False, "active": False},  # пакет dnsmasq поставил XGW
    {"package": False, "enabled": True, "active": True},  # dnsmasq работал и до XGW
])
def test_install_moves_an_old_setup_off_the_system_dnsmasq(box, before):
    """Установка до 0.1.4 раздавала DHCP штатной службой dnsmasq.service по файлу
    /etc/dnsmasq.d/xgw.conf (живая машина 14.10: пакет ubuntu-fan положил рядом
    bind-interfaces, и после перезагрузки dnsmasq не запустился). Повторная установка
    убирает файл, возвращает штатную службу в состояние до XGW, переносит аренды и
    включает свою службу xgw-dhcp."""
    system, paths = box.system, box.paths
    system.packages.update({"dnsmasq", "dnsmasq-base"})
    system.missing.discard("dnsmasq")
    system.unit("dnsmasq.service").update(active=True, enabled=True)  # её включил пакет
    legacy = paths.root / "etc/dnsmasq.d/xgw.conf"
    legacy.parent.mkdir(parents=True)
    legacy.write_text("port=0\nbind-dynamic\n", encoding="utf-8")
    leases = paths.root / "var/lib/misc/dnsmasq.leases"
    leases.parent.mkdir(parents=True)
    leases.write_text("1760000000 aa:bb:cc:dd:ee:ff 192.168.50.120 phone *\n", "utf-8")
    paths.journal_file.parent.mkdir(parents=True)
    paths.journal_file.write_text(
        __import__("json").dumps({"dnsmasq": before, "packages": ["dnsmasq"]}), "utf-8")

    assert box.install() == 0, box.text()
    assert not legacy.exists()
    if before["active"]:
        assert system.units["dnsmasq.service"] == {"active": True, "enabled": True}
        assert ("systemctl", "restart", "dnsmasq.service") in system.calls
    else:
        assert system.units["dnsmasq.service"] == {"active": False, "enabled": False}
    assert "DHCP теперь раздаёт своя служба xgw-dhcp" in box.text()
    assert system.units["xgw-dhcp.service"] == {"active": True, "enabled": True}
    assert (paths.var / "dhcp.leases").read_text(encoding="utf-8") == leases.read_text("utf-8")
    journal = Journal(paths.journal_file)
    assert "dnsmasq" not in journal.data and journal.get("packages") == ["dnsmasq"]
    # Повтор — штатная служба больше не трогается.
    calls = len(system.commands("systemctl", "restart", "dnsmasq.service"))
    assert box.install() == 0
    assert len(system.commands("systemctl", "restart", "dnsmasq.service")) == calls


def test_uninstall_reports_a_failed_step_and_keeps_the_journal(box):
    assert box.install() == 0
    box.out.clear()
    box.system.nm_running = False
    assert box.uninstall() == 1
    assert "✗ NetworkManager" in box.text() and "Не всё удалось вернуть" in box.text()
    # Остальное возвращено, журнал цел — удаление можно повторить.
    assert box.forward() == "0" and not box.system.kernel.tables
    assert box.paths.journal_file.exists() and box.paths.opt.exists()
    box.system.nm_running = True
    assert box.uninstall() == 0
    assert box.system.profile("Wired connection 2")["connection.autoconnect"] == "yes"


@pytest.mark.parametrize(("directory", "purge"), [
    ("run", False), ("etc", True), ("opt", True), ("var", False),
])
def test_uninstall_reports_directory_removal_failure_and_allows_retry(
        box, monkeypatch, directory, purge):
    assert box.install() == 0
    paths = box.paths
    blocked = getattr(paths, directory)
    rmtree = shutil.rmtree

    def deny_removal(path, *args, **kwargs):
        if Path(path) == blocked:
            if not kwargs.get("ignore_errors"):
                raise PermissionError(13, "permission denied", str(blocked / "busy"))
            return
        return rmtree(path, *args, **kwargs)

    box.out.clear()
    with monkeypatch.context() as patch:
        patch.setattr(shutil, "rmtree", deny_removal)
        assert box.uninstall(purge=purge) == 1
    assert str(blocked) in box.text() and "permission denied" in box.text()
    assert "XGW удалён" not in box.text() and "файлы XGW удалены" not in box.text()
    assert f"повторите sudo xgw uninstall{' --purge' if purge else ''}." in box.text()
    assert blocked.exists()
    assert paths.opt.exists() == (directory != "var")
    assert paths.launcher.exists() == (directory != "var")
    assert paths.journal_file.exists()

    assert box.uninstall(purge=purge) == 0, box.text()
    assert not paths.opt.exists() and not paths.launcher.exists() and not paths.var.exists()
    assert paths.config_file.exists() == (not purge)
    assert box.system.calls.count(("userdel", "xray")) == 1


def test_uninstall_reports_launcher_removal_failure_after_code_cleanup(box, monkeypatch):
    assert box.install() == 0
    paths = box.paths
    unlink = Path.unlink

    def deny_removal(path, *args, **kwargs):
        if path == paths.launcher:
            raise PermissionError(13, "permission denied", str(path))
        return unlink(path, *args, **kwargs)

    box.out.clear()
    with monkeypatch.context() as patch:
        patch.setattr(Path, "unlink", deny_removal)
        assert box.uninstall() == 1
    assert str(paths.launcher) in box.text() and "XGW удалён" not in box.text()
    assert "из сохранённой копии" in box.text()
    assert paths.launcher.exists() and not paths.opt.exists()
    assert paths.journal_file.exists()
    assert box.uninstall() == 0 and not paths.launcher.exists()
    assert not paths.var.exists()


def test_uninstall_without_readable_config_uses_marks_from_the_journal(box):
    box.cfg.capture.mark_proxy = 7
    box.cfg.capture.route_table = 107
    assert box.install() == 0
    assert box.system.kernel.rules[0]["fwmark"] == "0x7"
    code = Uninstaller(
        None, box.paths, runner=box.system, out=box.out.append, proc_sys=box.proc
    ).run()
    assert code == 0 and not box.system.kernel.rules and not box.system.kernel.tables


def test_tun_method_is_announced_installed_and_removed(box):
    box.cfg.capture.method = "tun"
    box.answers = [False]
    assert box.installer().run() == 1
    assert "TUN: постоянный интерфейс xgwtun0" in box.text()
    assert not box.system.kernel.links  # план показан, система не тронута

    assert box.install() == 0, box.text()
    kernel = box.system.kernel
    assert kernel.links == {"xgwtun0": "tun"}
    # Машина — в TUN (iif lo), LAN — TPROXY (таблица 100), контейнеры — в ту же таблицу TUN
    # по своей метке.
    assert {(r["table"], r.get("iif"), r["fwmark"]) for r in kernel.rules} == {
        ("101", "lo", "0x1"), ("100", None, "0x1"), ("101", None, "0x3")}
    assert "tproxy to 127.0.0.1:12345" in kernel.table  # сеть LAN — по-прежнему TPROXY

    assert box.uninstall() == 0, box.text()
    assert "интерфейс TUN убраны" in box.text()
    assert kernel.links == {} and kernel.rules == [] and kernel.tables == {}


def test_uninstall_without_config_finds_the_tun_interface_in_the_journal(box):
    box.cfg.capture.method = "tun"
    box.cfg.capture.tun_name = "vpn7"
    box.cfg.capture.tun_route_table = 177
    fakexray.write(box.paths, fakexray.applied_config(tun="vpn7"))  # Xray слушает vpn7
    assert box.install() == 0
    kernel = box.system.kernel
    assert kernel.links == {"vpn7": "tun"} and "177" in {r["table"] for r in kernel.rules}
    code = Uninstaller(
        None, box.paths, runner=box.system, out=box.out.append, proc_sys=box.proc
    ).run()
    assert code == 0 and kernel.links == {} and not kernel.rules and not kernel.tables


def test_uninstall_on_a_clean_system_is_harmless(box):
    assert box.uninstall() == 0
    assert "XGW удалён" in box.text()
    assert box.system.profile("Wired connection 2")["connection.autoconnect"] == "yes"


# --- части: sysctl, сон, ufw --------------------------------------------------------


def test_sysctl_install_and_restore(box):
    previous = sysctl.install(box.paths, box.proc)
    assert previous == {"net.ipv4.ip_forward": "0", "net.ipv6.conf.all.forwarding": "0"}
    assert box.forward() == "1"
    sysctl.restore(previous, box.paths, box.proc)
    assert box.forward() == "0" and not box.paths.sysctl_file.exists()


def test_sleep_masks_only_what_was_not_masked(box):
    directory = box.paths.systemd_dir
    directory.mkdir(parents=True)
    os.symlink("/dev/null", directory / "sleep.target")
    assert sleep.is_masked("sleep.target", directory)
    assert not sleep.is_masked("suspend.target", directory)
    masked = sleep.mask(directory, box.system)
    assert masked == ["suspend.target", "hibernate.target", "hybrid-sleep.target"]
    assert box.system.calls[-1] == ("systemctl", "mask", *masked)
    box.system.calls.clear()
    sleep.unmask([*masked, "чужое.target"], box.system)
    assert box.system.calls == [("systemctl", "unmask", *masked)]


def test_ufw_before_rules_needs_the_anchor(tmp_path):
    system = FakeSystem()
    path = tmp_path / "before.rules"
    path.write_text("*filter\nCOMMIT\n", encoding="utf-8")
    with pytest.raises(CommandError, match="ufw-not-local"):
        ufw.add_tproxy_rule(path, "lan0", 1, tmp_path / "backup", system)
    assert system.ufw_reloads == 0 and path.read_text(encoding="utf-8") == "*filter\nCOMMIT\n"
    assert not ufw.remove_tproxy_rule(path, system)


def test_ufw_before_rules_follow_interface_and_mark(tmp_path):
    system = FakeSystem()
    path = tmp_path / "before.rules"
    path.write_text(BEFORE_RULES, encoding="utf-8")
    ufw.add_tproxy_rule(path, "lan0", 1, tmp_path / "backup", system)
    assert ufw.has_tproxy_rule(path, "lan0", 1) and not ufw.has_tproxy_rule(path, "lan0", 5)
    ufw.add_tproxy_rule(path, "enp3s0", 5, tmp_path / "backup", system)  # конфиг изменили
    text = path.read_text(encoding="utf-8")
    assert "-i enp3s0 -m mark --mark 0x5" in text and "lan0" not in text
    assert text.count(ufw.MARKER) == 1
    assert ufw.remove_tproxy_rule(path, system)
    assert path.read_text(encoding="utf-8") == BEFORE_RULES


def test_ufw_rules_without_known_wan():
    assert ufw.wanted("lan0", "") == [
        ["allow", "in", "on", "lan0"], ["route", "allow", "in", "on", "lan0"],
        ["route", "allow", "in", "on", "fpv+"]]


# --- панель: ярлык, токен, установка без подписки ------------------------------------


def test_install_sets_up_the_panel_and_uninstall_removes_the_launcher(box):
    from xgw.watch import panel

    assert box.install() == 0, box.text()
    desktop = box.paths.desktop_file
    entry = desktop.read_text(encoding="utf-8")
    token = panel.read_token(box.paths)
    launcher = box.paths.launcher.as_posix()
    assert f"Exec={launcher} tray --window http://127.0.0.1:8781/\n" in entry and token not in entry
    assert f"Exec={launcher} tray --open http://127.0.0.1:8781/\n" in entry  # правая кнопка
    # Браузер забыл вход — правая кнопка по ярлыку: окно пароля вместо терминала.
    assert "Actions=browser;login;\n" in entry and "[Desktop Action login]\n" in entry
    assert "Name[ru]=Войти заново\n" in entry
    assert f"Exec={box.paths.launcher.as_posix()} panel --login\n" in entry
    assert f"Icon={(box.paths.lib_dir / 'xgw' / 'ui' / 'icon.svg').as_posix()}\n" in entry
    for name in ("index.html", "login.html", "app.js", "app.css", "icon.svg"):
        assert (box.paths.lib_dir / "xgw" / "ui" / name).is_file(), name
    text = box.text()
    assert "панель управления — http://127.0.0.1:8781/" in text  # в плане
    assert "Панель управления: http://127.0.0.1:8781/\n" in text
    assert token not in text
    assert "sudo xgw panel" in text and "Вставьте в панели" not in text
    journal = Journal(box.paths.journal_file)
    assert journal.get("launcher") == str(desktop) and journal.get("launcher_dir") is True
    assert panel.token_file(box.paths).stat().st_mode & 0o777 == 0o600
    assert desktop.stat().st_mode & 0o777 == 0o644

    assert box.install() == 0  # повторная установка токен не меняет
    assert panel.read_token(box.paths) == token
    assert Journal(box.paths.journal_file).get("launcher_dir") is True
    assert box.uninstall() == 0, box.text()
    assert "ярлык панели удалён" in box.text()
    assert not desktop.exists() and not desktop.parent.exists()


def test_install_opens_the_panel_in_the_browser_of_whoever_ran_sudo(box):
    from xgw.desktop import DesktopError

    box.opened_for = "alice"
    assert box.install() == 0, box.text()
    text = box.text()
    assert "Панель уже открыта в браузере пользователя alice, вход выполнен" in text
    assert "Для первого входа выполните sudo xgw panel" not in text
    assert "«Войти заново»" in text

    box.out.clear()
    box.opened_for = DesktopError("браузер пользователя alice не открылся: нет xdg-open")
    assert box.install() == 0  # браузер — не повод считать установку неудачной
    text = box.text()
    assert "! панель в браузере не открылась: браузер пользователя alice" in text
    assert "Для первого входа выполните sudo xgw panel и откройте одноразовую ссылку" in text


def test_foreign_launchers_survive_uninstall(box):
    other = box.paths.desktop_file.with_name("other-app.desktop")
    other.parent.mkdir(parents=True)
    other.write_text("[Desktop Entry]\n", encoding="utf-8")
    assert box.install() == 0 and box.uninstall() == 0
    assert other.exists() and not box.paths.desktop_file.exists()


def test_install_with_the_panel_switched_off(box):
    box.cfg.panel.enabled = False
    assert box.install() == 0
    assert not box.paths.desktop_file.exists() and "Панель управления" not in box.text()
    assert "launcher" not in Journal(box.paths.journal_file)


def test_install_without_a_subscription_holds_and_points_to_the_panel(box):
    from xgw.net.capture import Capture

    box.cfg.subscriptions = []
    box.paths.xray_config_file.unlink()
    applied: list[bool] = []
    installer = box.installer()
    installer.first_apply = lambda: applied.append(True) or True
    assert installer.run(assume_yes=True) == 0, box.text()
    text = box.text()
    assert applied == []  # собирать конфиг пока не из чего
    assert "обычный выход в интернет закрыт" in text
    assert "После применения конфига VPN включится" in text
    capture = Capture(box.cfg, box.paths, runner=box.system, proc_sys=box.proc)
    assert capture.choice() is True and capture.effective_mode() == "blocked"
    assert capture.loaded() and capture.guard_loaded()
    assert box.install() == 0 and capture.effective_mode() == "blocked"
    assert box.system.units["xgw.service"]["active"]


# --- вопрос о сетевой карте к роутеру -------------------------------------------------


def _ask_lan(system, *answers):
    from xgw.install import choose_lan

    out: list[str] = []
    replies = iter(answers)

    def read(prompt: str) -> str:
        out.append(prompt)
        try:
            return next(replies)
        except StopIteration:
            raise EOFError from None

    return choose_lan(system, read=read, out=out.append), "\n".join(out)


def test_lan_question_offers_wired_cards_except_the_internet_one(box):
    box.system.devices["wlan0"] = {"type": "wifi", "state": "connected"}
    box.system.devices["lan1"] = {"type": "ethernet", "state": "unavailable"}
    chosen, text = _ask_lan(box.system, "9", "мимо", "2")
    assert chosen == "lan1"
    assert "1) lan0 — подключена" in text and "2) lan1 — кабель не подключён" in text
    assert "интернет идёт через wan0" in text and "wlan0" not in text and "wan0 —" not in text
    assert text.count("Введите номер из списка") == 2
    assert _ask_lan(box.system, "lan0")[0] == "lan0"  # можно и именем
    assert _ask_lan(box.system, "")[0] == ""  # Enter — роутера нет
    assert _ask_lan(box.system)[0] == ""  # ввод закрыт


def test_lan_question_is_skipped_when_there_is_no_second_card(box):
    del box.system.devices["lan0"]
    chosen, text = _ask_lan(box.system, "1")
    assert chosen == "" and "только эту машину" in text and "Номер" not in text
    box.system.nm_running = False
    assert _ask_lan(box.system, "1")[0] == ""


def test_chosen_card_is_written_into_a_fresh_config(tmp_path):
    from xgw.install import set_lan_if

    path = tmp_path / "config.toml"
    path.write_text((REPO / "config.example.toml").read_text(encoding="utf-8"), encoding="utf-8")
    assert set_lan_if(path, "enp4s0") is True
    cfg, warnings = config.load(path)
    assert cfg.network.lan_if == "enp4s0" and warnings == []
    assert path.read_text(encoding="utf-8").count("\n# ") > 20  # комментарии примера на месте
    assert path.stat().st_mode & 0o777 == 0o600
    before = path.read_text(encoding="utf-8")
    assert set_lan_if(path, "enp5s0") is False  # строки lan_if = "" уже нет — не трогаем
    assert set_lan_if(path, 'x"; rm') is False
    assert path.read_text(encoding="utf-8") == before


@pytest.mark.parametrize("newline", ["\n", "\r\n"], ids=["lf", "crlf"])
def test_tidy_config_preserves_toml_layout(box, newline):
    path = box.paths.config_file
    old_line = '  api_port = 10085   # прежний порт'
    original = newline.join([
        "# настройки пользователя",
        "[xray]",
        old_line,
        "metrics_port = 12087",
        "",
        "[[subscriptions]]",
        'name = """',
        "Подписка",
        'для теста"""',
        'url = "https://sub.example.net/x"',
    ])
    path.write_bytes(original.encode())
    installer = box.installer()
    installer._tidy_config()

    expected = original.replace(old_line, '  # не используется: api_port = 10085   # прежний порт')
    assert path.read_bytes() == expected.encode()
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    cfg, warnings = config.load(path)
    assert warnings == []
    assert cfg.xray.metrics_port == 12087
    assert cfg.subscriptions[0].name == "Подписка\nдля теста"

    prior_output = box.out[:]
    installer._tidy_config()
    assert path.read_bytes() == expected.encode() and box.out == prior_output


@pytest.mark.parametrize("original", [
    b'[xray]\r\nversion = """\r\n0.1.0"""\r\napi_port = 10085\r\n',
    b'[xray]\r\napi_port = 10085\r\n# \xff\r\n',
])
def test_tidy_config_preserves_uneditable_toml(box, original):
    path = box.paths.config_file
    path.write_bytes(original)
    box.installer()._tidy_config()
    assert path.read_bytes() == original and not box.out


def test_install_is_refused_when_the_lan_subnet_overlaps_the_wan_network(box):
    """Сеть провайдера — 192.168.50.0/24, как и lan_address по умолчанию: профиль
    xgw-lan дал бы второй карте адрес роутера провайдера. Установка не начинается —
    ни с --yes, ни с --force, — и в системе ничего не меняется."""
    box.system.addresses["wan0"] = ["192.168.50.37/24"]
    box.system.gateway = "192.168.50.1"
    profiles = dict(box.system.profiles)
    for force in (False, True):
        box.out.clear()
        assert box.install(force=force) == 1
        text = box.text()
        assert "✗ Конфликт подсетей: lan_address (192.168.50.1/24) пересекается с " \
               "интерфейсом wan0 (192.168.50.0/24)" in text
        assert "(например, на 192.168.60.1/24)" in text
        assert "сначала исправьте подсеть LAN" in text and "План установки" not in text
    assert box.system.profiles == profiles and box.system.units == {}
    assert not box.paths.journal_file.exists() and box.system.kernel.tables == {}

    box.cfg.network.lan_address = "192.168.60.1/24"
    box.cfg.network.dhcp_range = "192.168.60.100,192.168.60.200,12h"
    box.out.clear()
    assert box.install() == 0, box.text()
    assert box.system.profile("xgw-lan")["ipv4.addresses"] == "192.168.60.1/24"


def test_conflict_reported_by_diag_is_not_printed_twice(box):
    from xgw.diag import FAIL, Check

    box.system.addresses["wan0"] = ["192.168.50.37/24"]
    installer = box.installer()
    installer.checks = lambda: [
        Check("Подсеть LAN", FAIL, installer.subnet_conflict()),
        Check("Порты", FAIL, "заняты другой программой"),
    ]
    assert installer.run(assume_yes=True) == 1
    assert box.text().count("Конфликт подсетей") == 1 and "Порты: заняты" in box.text()


def test_lan_profile_is_not_created_if_the_conflict_appears_during_install(box):
    """Пока ставились пакеты, у машины появился адрес из подсети LAN (поднялся другой
    интерфейс): сеть не трогается, сделанное откатывается."""
    installer = box.installer()
    seen = {"count": 0}
    original = installer.subnet_conflict

    def conflict() -> str:
        seen["count"] += 1
        if seen["count"] > 1:
            box.system.addresses["usb0"] = ["192.168.50.9/24"]
        return original()

    installer.subnet_conflict = conflict
    assert installer.run(assume_yes=True) == 1
    assert "настройка сети не удалась: Конфликт подсетей" in box.text()
    assert "xgw-lan" not in [item["connection.id"] for item in box.system.profiles.values()]


def test_install_says_so_when_capture_waits_for_the_xray_inbound(box):
    """Xray отвечает, но в его конфиге нет inbound'а перехвата (собран при выключенном
    перехвате, а настройки с тех пор сменили): установка не рапортует «включён».
    capture.hold = "block" (по умолчанию): до перезапуска Xray мимо VPN ничего не уходит."""
    fakexray.write(box.paths, {"inbounds": [{"tag": "socks-in"}]})
    box.paths.systemd_dir.mkdir(parents=True, exist_ok=True)
    (box.paths.systemd_dir / "xgw.service").write_text("[Service]\n")
    Journal(box.paths.journal_file).set("finished", 1.0)
    assert box.install() == 1
    text = box.text()
    assert "правила nftables загружены, трафик заблокирован до перезапуска Xray" in text
    assert "! перехват пока не включён: в применённом конфиге Xray нет inbound tproxy-in" in text
    assert "Интернет закрыт, мимо VPN ничего не уходит" in text
    table = box.system.kernel.table
    assert "tproxy" not in table and "chain block_output" in table and "masquerade" in table
    assert "перехват не готов после установки" in text


# --- второе ядро (sing-box) --------------------------------------------------------------


def test_install_puts_sing_box_next_to_xray_with_its_own_service(box):
    box.answers = [False]
    assert box.installer().run() == 1
    assert f"sing-box {config.SINGBOX_VERSION} с GitHub" in box.text()
    assert "xgw-singbox" in box.text()
    box.out.clear()
    assert box.install() == 0, box.text()
    paths = box.paths
    assert paths.singbox_bin.read_bytes() == b"sing-box"
    assert box.system.units["xgw-singbox.service"]["enabled"]
    assert (paths.systemd_dir / "xgw-singbox.service").read_text(encoding="utf-8") == (
        REPO / "packaging" / "xgw-singbox.service").read_text(encoding="utf-8")
    assert f"sing-box v{config.SINGBOX_VERSION}" in box.text()
    assert paths.singbox_config_dir.exists()


def test_install_goes_on_when_sing_box_cannot_be_downloaded(box):
    box.singbox_error = "нет сети"
    assert box.install() == 0, box.text()
    assert not box.paths.singbox_bin.exists()
    assert "sing-box не загружен: нет сети" in box.text() and "xgw update-singbox" in box.text()


def test_install_skips_sing_box_when_the_core_is_switched_off(box):
    box.cfg.core.mode = "xray"
    box.answers = [False]
    box.installer().run()
    assert f"sing-box {config.SINGBOX_VERSION} с GitHub" not in box.text()
    box.singbox_error = "не должен вызываться"
    assert box.install() == 0, box.text()
    assert not box.paths.singbox_bin.exists() and "sing-box не загружен" not in box.text()


def test_uninstall_removes_sing_box_files_and_service(box):
    assert box.install() == 0, box.text()
    box.paths.singbox_config_file.write_text("{}", encoding="utf-8")
    assert box.uninstall() == 0, box.text()
    assert not box.paths.singbox_bin.exists() and not box.paths.singbox_config_dir.exists()
    assert not (box.paths.systemd_dir / "xgw-singbox.service").exists()
    assert "xgw-singbox.service" not in box.system.units or not box.system.units[
        "xgw-singbox.service"].get("enabled")
    for unit in ("xgw-panel-read.service", "xgw-panel-read.socket"):
        assert not (box.paths.systemd_dir / unit).exists()
    assert "xgw-panel-read" not in box.system.users


@pytest.mark.parametrize("unit, writable, caps", [
    ("xgw-net.service", "/var/lib/xgw /run/xgw", "CAP_NET_ADMIN CAP_NET_RAW"),
    ("xgw-dhcp.service", "/var/lib/xgw",
     "CAP_NET_ADMIN CAP_NET_BIND_SERVICE CAP_NET_RAW CAP_SETUID CAP_SETGID CAP_CHOWN CAP_KILL"),
])
def test_network_units_are_sandboxed(unit, writable, caps):
    """Правила и DHCP — службы от root: файловая система для них только для чтения, кроме
    своего состояния, и права — только сетевые (Ф2, оценку проверяет стенд машины)."""
    text = (REPO / "packaging" / unit).read_text(encoding="utf-8")
    settings = dict(
        line.split("=", 1) for line in text.splitlines() if "=" in line and line[0] != "#"
    )
    assert settings["ProtectSystem"] == "strict" and settings["ProtectHome"] == "yes"
    assert settings["PrivateTmp"] == "yes" and settings["NoNewPrivileges"] == "yes"
    assert settings["ReadWritePaths"] == writable
    assert settings["CapabilityBoundingSet"] == caps
    assert "ProtectKernelTunables" not in settings  # xgw net up пишет в /proc/sys/net
    assert "ProcSubset" not in settings  # и /proc/sys должен быть виден
    for key in ("ProtectKernelModules", "RestrictNamespaces", "RestrictSUIDSGID",
                "LockPersonality"):
        assert settings[key] == "yes", key
    assert "ProtectControlGroups" not in settings  # systemd 259: открыл бы /run на запись
    assert settings["SystemCallFilter"] == "@system-service"
    families = settings["RestrictAddressFamilies"].split()
    assert {"AF_NETLINK", "AF_INET", "AF_INET6", "AF_UNIX"} <= set(families)
    # TUN (capture.method = "tun") открывает /dev/net/tun — у правил устройства не скрыты.
    assert ("PrivateDevices" in settings) == (unit == "xgw-dhcp.service")


@pytest.mark.parametrize(("replaced", "mode", "restarts"), [
    (True, "unchanged", 1), (True, "api", 1), (True, "restart", 0),
    (False, "unchanged", 0), (False, "api", 0),
])
def test_reinstall_restarts_xray_when_its_file_was_replaced(
    box, monkeypatch, replaced, mode, restarts,
):
    """Установка поверх работающего шлюза кладёт новую версию Xray переименованием, и
    процесс остаётся на прежнем файле. Конфиг не поменялся (или поменялся через API) —
    Xray перезапускается, иначе шлюз работал бы на старой версии (п. 226). Перезапуск
    ради нового конфига уже был — второго нет."""
    from types import SimpleNamespace

    from xgw.install import engine as install_engine

    restarted: list[bool] = []
    applier = SimpleNamespace(
        service=SimpleNamespace(restart=lambda: restarted.append(True)),
        api=SimpleNamespace(balancer_info=lambda tag: {}),
    )
    assembly = SimpleNamespace(result=SimpleNamespace(nodes=[]))
    monkeypatch.setattr(install_engine, "bypass_mark", lambda cfg, log: None)
    monkeypatch.setattr(install_engine, "make_applier", lambda *args: applier)
    monkeypatch.setattr(install_engine, "collect", lambda *args, **kwargs: SimpleNamespace(
        quotas={}))
    monkeypatch.setattr(install_engine, "assemble", lambda *args, **kwargs: assembly)
    monkeypatch.setattr(install_engine, "apply_all", lambda *args, **kwargs: (
        SimpleNamespace(mode=mode), None))
    monkeypatch.setattr(install_engine, "persist", lambda *args: None)
    installer = box.installer()
    installer.xray_replaced = replaced
    assert installer._first_apply() is True
    assert len(restarted) == restarts
    assert ("Xray перезапущен на новой версии" in box.text()) is bool(restarts)


def test_xray_counts_as_replaced_only_over_an_installed_one(box):
    """Первая установка: прежнего Xray нет — и перезапускать нечего."""
    installer = box.installer()
    installer._xray(Facts())
    assert installer.xray_replaced is False
    installer._xray(Facts(xray_version=(26, 10, 10)))
    assert installer.xray_replaced is True


# --- доработки по аудиту и перепроверке 0.2.0 ----------------------------------------------


def test_install_comments_out_config_lines_that_mean_nothing(box):
    box.paths.config_file.write_text(
        '[notify]\ndesktop = true\ntelegram_bot_token = "1:x"\n', encoding="utf-8")
    assert box.install() == 0, box.text()
    text = box.paths.config_file.read_text(encoding="utf-8")
    assert '# не используется: telegram_bot_token = "1:x"' in text and "desktop = true" in text
    assert "выключены строки" in box.text() and "notify.telegram_bot_token" in box.text()
    assert box.paths.config_file.stat().st_mode & 0o777 == 0o600
    box.out.clear()
    assert box.install() == 0, box.text()
    assert "выключены строки" not in box.text()


@pytest.mark.parametrize("unit", ["xgw-xray.service", "xgw-singbox.service"])
def test_core_units_are_sandboxed(unit):
    """Ядра работают от разных пользователей; модули и параметры ядра, журнал, часы, пространства
    имён и лишние семейства сокетов им не нужны (аудит, F-11; поведение под systemd с TUN,
    TPROXY и всеми протоколами sing-box проверено то же)."""
    text = (REPO / "packaging" / unit).read_text(encoding="utf-8")
    settings = dict(
        line.split("=", 1) for line in text.splitlines() if "=" in line and line[0] != "#"
    )
    expected_user = SINGBOX_USER if unit == "xgw-singbox.service" else "xray"
    assert settings["User"] == settings["Group"] == expected_user
    assert settings["NoNewPrivileges"] == "true"
    if unit == "xgw-singbox.service":
        assert settings["AmbientCapabilities"] == settings["CapabilityBoundingSet"] == ""
        assert not settings.get("SupplementaryGroups")
    for key in ("ProtectKernelTunables", "ProtectKernelModules", "ProtectKernelLogs",
                "ProtectClock", "ProtectHostname", "RestrictNamespaces",
                "RestrictRealtime", "RestrictSUIDSGID", "LockPersonality"):
        assert settings[key] == "yes", key
    assert "ProtectControlGroups" not in settings  # systemd 259: открыл бы /run на запись
    assert set(settings["RestrictAddressFamilies"].split()) == {
        "AF_UNIX", "AF_NETLINK", "AF_INET", "AF_INET6"}
    assert "PrivateDevices" not in settings  # Xray открывает /dev/net/tun


def test_daemon_unit_is_sandboxed():
    """Третий аудит 0.2.0: демону — те же ограничения, что ядрам, кроме параметров ядра (он
    пишет /proc/sys: форвардинг, rp_filter, BBR) и /dev (TUN); домашние каталоги — только
    чтение, сокеты — ещё и AF_PACKET (запись трафика). Что под ними работает всё, что делает
    демон, проверяет стенд (test_service_sandbox_allows_what_the_daemon_does)."""
    text = (REPO / "packaging" / "xgw.service").read_text(encoding="utf-8")
    settings = dict(
        line.split("=", 1) for line in text.splitlines() if "=" in line and line[0] != "#"
    )
    assert settings["ProtectSystem"] == "strict" and settings["ProtectHome"] == "read-only"
    assert settings["NoNewPrivileges"] == "true" and settings["PrivateTmp"] == "true"
    assert settings["UMask"] == "0077" and settings["MemoryDenyWriteExecute"] == "yes"
    assert settings["SystemCallErrorNumber"] == "EPERM"
    assert set(settings["SystemCallFilter"].removeprefix("~").split()) == {
        "@cpu-emulation", "@raw-io", "@reboot", "@swap",
    }
    assert settings["SystemCallFilter"].startswith("~")
    for key in ("ProtectKernelModules", "ProtectKernelLogs", "ProtectClock", "ProtectHostname",
                "RestrictNamespaces", "RestrictRealtime", "RestrictSUIDSGID", "LockPersonality"):
        assert settings[key] == "yes", key
    assert settings["SystemCallArchitectures"] == "native"
    assert set(settings["RestrictAddressFamilies"].split()) == {
        "AF_UNIX", "AF_NETLINK", "AF_INET", "AF_INET6", "AF_PACKET"}
    for key in ("ProtectKernelTunables", "PrivateDevices", "ProtectControlGroups", "ProtectProc"):
        assert key not in settings, key


@pytest.mark.parametrize(
    "unit", sorted(path.name for path in (REPO / "packaging").glob("*.service")))
def test_no_unit_opens_run_for_writing(unit):
    """ProtectControlGroups, ProtectKernelTunables и ProtectProc вместе с ProtectSystem=strict
    делают /run доступным на запись — и в systemd 255 (Ubuntu 24.04), и в 259 (третий и
    четвёртый аудит 0.2.0, ASSUMPTIONS п. 252, 253). ProtectControlGroups нет ни у одной
    службы; у службы с ProtectKernelTunables или ProtectProc /run закрыт явной строкой."""
    text = (REPO / "packaging" / unit).read_text(encoding="utf-8")
    lines = [line for line in text.splitlines() if line and line[0] != "#"]
    assert not any(line.startswith("ProtectControlGroups") for line in lines)
    if "ProtectSystem=strict" in lines and any(
            line.startswith(("ProtectKernelTunables=", "ProtectProc=")) for line in lines):
        assert "ReadOnlyPaths=/run" in lines


def test_xray_api_socket_is_open_only_to_the_xray_group():
    """Четвёртый аудит 0.2.0: API Xray — сокет в каталоге службы ядра; каталог и сокет —
    пользователя и группы xray (UMask), в группе — демон и задание обновления ядер (без
    CAP_DAC_OVERRIDE root подключается к сокету только как член группы)."""
    def settings(unit: str) -> dict[str, str]:
        text = (REPO / "packaging" / unit).read_text(encoding="utf-8")
        return dict(
            line.split("=", 1) for line in text.splitlines() if "=" in line and line[0] != "#"
        )

    core = settings("xgw-xray.service")
    assert core["User"] == core["Group"] == "xray"
    assert core["RuntimeDirectory"] == "xgw-xray" and core["RuntimeDirectoryMode"] == "0750"
    assert core["UMask"] == "0007"
    assert "RuntimeDirectoryPreserve" not in core  # каталог со старым сокетом убирается
    assert set(settings("xgw.service")["SupplementaryGroups"].split()) == {"xray", "xgw-panel-read"}
    assert settings("xgw-core.service")["SupplementaryGroups"] == "xray"
    reader = settings("xgw-panel-read.service")
    assert reader["User"] == reader["Group"] == "xgw-panel-read"
    assert "xray" not in reader.get("SupplementaryGroups", "").split()
    assert "-/run/xgw-xray" in reader["InaccessiblePaths"].split()
    assert Path(builder.API_SOCKET).parent.name == core["RuntimeDirectory"]


def test_panel_reader_is_installed_with_private_network_and_unix_activation(box):
    assert box.install() == 0, box.text()
    directory = box.paths.systemd_dir
    service = (directory / "xgw-panel-read.service").read_text(encoding="utf-8").splitlines()
    activation = (directory / "xgw-panel-read.socket").read_text(encoding="utf-8").splitlines()
    assert "PrivateNetwork=yes" in service
    assert "RestrictAddressFamilies=AF_UNIX" in service
    assert "ReadOnlyPaths=/run" in service
    assert "ListenStream=/run/xgw-panel-read.sock" in activation
    assert "SocketMode=0600" in activation
    assert not (directory / "xgw-panel-read.service.d").exists()


def test_install_refuses_to_replace_cores_with_an_open_update(box):
    pending = box.paths.opt / "xray.pending.json"
    pending.parent.mkdir(parents=True, exist_ok=True)
    pending.write_text("{}", encoding="utf-8")
    assert box.install() == 1, box.text()
    assert "сначала восстановите обновление xray" in box.text()
    assert pending.read_text(encoding="utf-8") == "{}"


@pytest.mark.parametrize("appeared", ["queued", "journal"])
def test_install_rechecks_core_updates_after_confirmation(box, appeared):
    paths = box.paths
    queued = paths.cores_request_file
    pending = paths.opt / "xray.pending.json"

    def confirm(_question):
        if appeared == "queued":
            path_io.atomic_write_json(queued, {"core": "xray", "action": "rollback"})
        else:
            path_io.atomic_write_json(pending, {"phase": "activating"})
        return True

    installer = box.installer()
    installer.ask = confirm
    assert installer.run() == 1, box.text()
    assert "Установка не начата" in box.text()
    assert not paths.journal_file.exists() and not paths.launcher.exists()
    assert not paths.xray_bin.exists() and not paths.singbox_bin.exists()
    if appeared == "queued":
        assert json.loads(queued.read_text()) == {"core": "xray", "action": "rollback"}
        assert "уже идёт обновление" in box.text()
    else:
        assert json.loads(pending.read_text()) == {"phase": "activating"}
        assert "сначала восстановите обновление xray" in box.text()


def test_install_reads_core_versions_under_lock_and_releases_it_before_network(box, monkeypatch):
    paths = box.paths
    installer = box.installer()
    accepted = (99, 0, 0)
    steps = []

    def confirm(_question):
        box.download(paths.xray_dir, "99.0.0")
        cores.save_state(paths, {"xray": {"accepted": "99.0.0"}})
        return True

    def versions(core, path):
        return accepted if core == "xray" and path.is_file() else None

    def system(facts):
        assert facts.xray_version == accepted and installer._xray_fits(facts.xray_version)
        assert "уже идёт" in cores.start(
            paths, "xray", "rollback",
            runner=lambda *_args, **_kwargs: pytest.fail("unexpected start"),
        )
        steps.append("system")

    def network(_facts, _assume_yes):
        with cores.core_changes(paths):
            steps.append("network")
        return True

    monkeypatch.setattr(cores, "read_version", versions)
    installer.ask = confirm
    monkeypatch.setattr(installer, "_system", system)
    monkeypatch.setattr(installer, "_network", network)
    monkeypatch.setattr(installer, "_summary", lambda *_args: None)
    assert installer.run() == 0, box.text()
    assert steps == ["system", "network"]


def test_boot_recovery_unit_orders_each_core_and_is_not_enabled(box):
    assert box.install() == 0, box.text()
    units = box.paths.systemd_dir
    template = (units / "xgw-core-recover@.service").read_text(encoding="utf-8")
    assert "RemainAfterExit=yes" in template
    assert "ExecStart=/usr/local/bin/xgw cores recover %i --before-start" in template
    settings = template.splitlines()
    assert [line for line in settings if line.startswith("CapabilityBoundingSet=")] == [
        "CapabilityBoundingSet=CAP_NET_ADMIN",
    ]
    assert "PrivateNetwork=true" in settings and "UMask=0077" in settings
    assert "[Install]" not in template
    for name, core in (("xgw-xray.service", "xray"), ("xgw-singbox.service", "sing-box")):
        recovery = f"xgw-core-recover@{core}.service"
        text = (units / name).read_text(encoding="utf-8")
        assert f"Requires={recovery}" in text
        assert any(line.startswith("After=") and recovery in line.split()
                   for line in text.splitlines())


def test_reinstall_notices_changed_service_files(box):
    assert box.install() == 0, box.text()
    installer = box.installer()
    installer._units()
    assert installer.units_changed == set()  # те же файлы — перезапускать нечего
    for unit in ("xgw-xray.service", "xgw-singbox.service"):
        path = box.paths.systemd_dir / unit
        path.write_text(path.read_text(encoding="utf-8").replace(
            "ProtectKernelTunables=yes\n", ""), encoding="utf-8")
    installer = box.installer()
    installer._units()
    assert installer.units_changed == {"xgw-xray.service", "xgw-singbox.service"}


@pytest.mark.parametrize(("changed", "mode", "restarts", "singbox"), [
    ({"xgw-xray.service"}, "unchanged", 1, False),
    ({"xgw-xray.service"}, "restart", 0, False),
    ({"xgw-singbox.service"}, "unchanged", 0, True),
    ({"xgw-singbox.service"}, "api", 0, True),
    ({"xgw-singbox.service"}, "unchanged", 0, None),  # sing-box не работает
    (set(), "unchanged", 0, False),
])
def test_reinstall_restarts_cores_whose_service_files_changed(
    box, monkeypatch, changed, mode, restarts, singbox,
):
    """Ограничения службы действуют с запуска процесса: изменился файл службы — ядро
    перезапускается (Xray — если его не перезапустило само применение конфига, sing-box —
    systemctl try-restart, только если он работает)."""
    box.system.unit("xgw-singbox.service")["active"] = singbox is not None
    from types import SimpleNamespace

    from xgw.install import engine as install_engine

    restarted: list[bool] = []
    applier = SimpleNamespace(
        service=SimpleNamespace(restart=lambda: restarted.append(True)),
        api=SimpleNamespace(balancer_info=lambda tag: {}),
    )
    assembly = SimpleNamespace(result=SimpleNamespace(nodes=[]))
    monkeypatch.setattr(install_engine, "bypass_mark", lambda cfg, log: None)
    monkeypatch.setattr(install_engine, "make_applier", lambda *args: applier)
    monkeypatch.setattr(install_engine, "collect", lambda *args, **kwargs: SimpleNamespace(
        quotas={}))
    monkeypatch.setattr(install_engine, "assemble", lambda *args, **kwargs: assembly)
    monkeypatch.setattr(install_engine, "apply_all", lambda *args, **kwargs: (
        SimpleNamespace(mode=mode), None))
    monkeypatch.setattr(install_engine, "persist", lambda *args: None)
    installer = box.installer()
    installer.units_changed = set(changed)
    assert installer._first_apply() is True
    assert len(restarted) == restarts
    assert ("Xray перезапущен: файл его службы изменился" in box.text()) is bool(restarts)
    tried = box.system.commands("systemctl", "try-restart", "xgw-singbox.service")
    assert bool(tried) is bool(singbox)
    assert ("sing-box перезапущен: файл его службы изменился" in box.text()) is bool(singbox)


def test_core_config_permissions_use_separate_setgid_groups(box, monkeypatch):
    paths = box.paths
    paths.ensure()
    for directory in (paths.xray_config_dir, paths.singbox_config_dir):
        (directory / "config.pending.json").write_text("{}", encoding="utf-8")
    changed = []
    installer = box.installer()
    installer.chown = lambda path, user, group: changed.append((path, user, group))
    monkeypatch.setattr(os, "geteuid", lambda: 0)
    installer._permissions()
    assert paths.etc.stat().st_mode & 0o7777 == 0o755
    assert paths.var.stat().st_mode & 0o7777 == 0o700
    for directory, group in ((paths.xray_config_dir, "xray"),
                             (paths.singbox_config_dir, SINGBOX_USER)):
        assert (directory, "root", group) in changed
        assert directory.stat().st_mode & 0o7777 == 0o2750
        for item in directory.iterdir():
            assert (item, "root", group) in changed
            assert item.stat().st_mode & 0o7777 == 0o640


def test_failed_singbox_user_creation_is_not_recorded_as_owned(box):
    box.system.refuse[f"/usr/sbin/nologin {SINGBOX_USER}"] = "useradd failed"
    assert box.install() == 1
    assert not Journal(box.paths.journal_file).get("singbox_user_created")
    assert SINGBOX_USER not in box.system.users
    assert not box.system.commands("nft")


def test_rollback_retains_account_ownership_for_later_uninstall(box):
    box.system.refuse["systemctl daemon-reload"] = "reload failed"
    assert box.install() == 1
    journal = Journal(box.paths.journal_file)
    assert journal.get("singbox_user_created") is True
    assert set(journal.get("fp_users_created")) == set(FP_USERS)
    assert {SINGBOX_USER, "xray", *FP_USERS} <= box.system.users
    box.system.refuse.clear()
    assert box.uninstall() == 0, box.text()
    assert not {SINGBOX_USER, "xray", *FP_USERS} & box.system.users


def test_singbox_user_cleanup_can_be_retried_after_another_step_failed(box):
    box.system.users.add(SINGBOX_USER)
    uninstaller = Uninstaller(box.cfg, box.paths, runner=box.system, out=box.out.append)
    uninstaller.journal.set("singbox_user_created", True)
    uninstaller._user()
    uninstaller._user()
    assert box.system.commands("userdel", SINGBOX_USER) == [("userdel", SINGBOX_USER)]
    assert not uninstaller.journal.get("singbox_user_created")


def test_capture_is_refreshed_before_applying_main_config(box):
    installer = box.installer()
    events = []
    up = installer.capture.up

    def capture_up():
        events.append("capture")
        return up()

    installer.capture.up = capture_up
    installer.first_apply = lambda: events.append("apply") or True
    assert installer.run(assume_yes=True) == 0, box.text()
    assert events.index("capture") < events.index("apply")


@pytest.mark.parametrize("valid", [True, False])
def test_changed_singbox_unit_validates_generation_before_switching_xray(
    box, monkeypatch, valid,
):
    from types import SimpleNamespace

    from xgw.apply import singbox_generation as generations
    from xgw.apply.singbox import SingboxCore
    from xgw.install import engine as install_engine
    from xgw.paths import atomic_write_json

    paths = box.paths
    paths.ensure()
    old_config = {"outbounds": [{"type": "direct", "routing_mark": 2}]}
    new_config = {"outbounds": [{"type": "direct"}]}
    atomic_write_json(paths.singbox_config_file, old_config)
    events = []
    service = SimpleNamespace(
        is_active=lambda: True,
        restart=lambda: events.append("restart"),
        reload=lambda: events.append("reload"),
    )

    def prepare(core_arg, candidate, xray):
        assert core_arg is core and candidate == new_config
        events.append("validate")
        if not valid:
            raise ValueError("invalid generation")
        return SimpleNamespace(xray={**xray, "inbounds": []})

    def finish(core_arg, applier_arg, prepared):
        assert core_arg is core and applier_arg is applier
        events.append("switch")
        return applier_arg.apply(prepared.xray, force_now=True)

    core = SingboxCore(box.cfg, paths, service,
                       validator=lambda _: pytest.fail("unexpected in-place validation"))
    applier = SimpleNamespace(
        api=SimpleNamespace(balancer_info=lambda tag: {}),
        apply=lambda *args, **kwargs: events.append("xray")
        or SimpleNamespace(mode="api", detail=""),
    )
    assembly = SimpleNamespace(
        singbox=SimpleNamespace(config=new_config, reload=False),
        result=SimpleNamespace(config={}, nodes=[]),
    )
    monkeypatch.setattr(install_engine, "bypass_mark", lambda *args: None)
    monkeypatch.setattr(install_engine, "make_applier", lambda *args: applier)
    monkeypatch.setattr(install_engine, "make_singbox", lambda *args: core)
    monkeypatch.setattr(install_engine, "collect", lambda *args, **kwargs: SimpleNamespace(
        quotas={}))
    monkeypatch.setattr(install_engine, "assemble", lambda *args, **kwargs: assembly)
    monkeypatch.setattr(install_engine, "persist", lambda *args: None)
    monkeypatch.setattr(generations, "prepare", prepare)
    monkeypatch.setattr(generations, "finish", finish)
    installer = box.installer()
    installer.units_changed = {"xgw-singbox.service"}
    if valid:
        assert installer._first_apply() is True
    else:
        with pytest.raises(InstallError, match="invalid generation"):
            installer._first_apply()
    assert assembly.singbox.reload is True
    assert events == (["validate", "switch", "xray"] if valid else ["validate"])
    assert installer._singbox_migration_complete is valid
    assert assembly.result.config == ({"inbounds": []} if valid else {})
    assert core.read() == old_config  # поколениями управляют prepare/finish
    assert not box.system.commands("systemctl", "try-restart", "xgw-singbox.service")


def test_changed_singbox_unit_starts_an_unchanged_expected_config(box, monkeypatch):
    from types import SimpleNamespace

    from xgw.apply.singbox import SingboxCore
    from xgw.install import engine as install_engine
    from xgw.paths import atomic_write_json

    box.paths.ensure()
    candidate = {"outbounds": [{"type": "direct"}]}
    atomic_write_json(box.paths.singbox_config_file, candidate)
    core = SingboxCore(box.cfg, box.paths, SimpleNamespace(), validator=lambda c: (True, ""))
    applier = SimpleNamespace(
        api=SimpleNamespace(balancer_info=lambda tag: {}),
        apply=lambda *args, **kwargs: SimpleNamespace(mode="unchanged"),
    )
    assembly = SimpleNamespace(
        singbox=SimpleNamespace(config=candidate, reload=False),
        result=SimpleNamespace(config={}, nodes=[]),
    )
    monkeypatch.setattr(install_engine, "bypass_mark", lambda *args: None)
    monkeypatch.setattr(install_engine, "make_applier", lambda *args: applier)
    monkeypatch.setattr(install_engine, "make_singbox", lambda *args: core)
    monkeypatch.setattr(install_engine, "collect", lambda *args, **kwargs: SimpleNamespace(
        quotas={}))
    monkeypatch.setattr(install_engine, "assemble", lambda *args, **kwargs: assembly)
    monkeypatch.setattr(install_engine, "persist", lambda *args: None)
    installer = box.installer()
    installer.units_changed = {"xgw-singbox.service"}
    assert installer._first_apply() is True
    assert box.system.commands("systemctl", "restart", "xgw-singbox.service")


@pytest.mark.parametrize("uid,groups", [(0, {985}), (997, {985}),
                                        (996, {985, 986}), (996, {0, 985})])
def test_existing_singbox_identity_with_shared_privileges_is_rejected(box, uid, groups):
    box.system.users.update({"xray", SINGBOX_USER})
    box.system.user_ids[SINGBOX_USER] = (uid, 985)
    box.system.user_groups[SINGBOX_USER] = groups
    assert box.install(force=True) == 1
    assert "отдельный ненулевой UID" in box.text()
    assert not box.system.commands("nft")
    assert not box.system.commands("userdel")


def test_failed_migration_restores_unit_config_and_dac_before_restarting_old_worker(
    box, monkeypatch,
):
    from xgw.install import SINGBOX_UNIT

    box.paths.ensure()
    box.paths.systemd_dir.mkdir(parents=True, exist_ok=True)
    unit = box.paths.systemd_dir / SINGBOX_UNIT
    old_unit = "[Service]\nUser=xray\nCapabilityBoundingSet=CAP_NET_ADMIN\n"
    old_config = '{"outbounds":[{"type":"direct","routing_mark":2}]}\n'
    unit.write_text(old_unit, encoding="utf-8")
    box.paths.singbox_config_file.write_text(old_config, encoding="utf-8")
    box.paths.singbox_config_file.chmod(0o640)
    box.paths.singbox_config_dir.chmod(0o2750)
    installer = box.installer()
    # Box подменяет chown. Включаем ветку снимка DAC для root без запуска pytest от root.
    monkeypatch.setattr(os, "geteuid", lambda: 0)
    installer._permissions()
    unit.write_text("[Service]\nUser=xgw-singbox\n", encoding="utf-8")
    box.paths.singbox_config_file.write_text('{"new":true}', encoding="utf-8")
    installer.units_changed.add(SINGBOX_UNIT)
    installer._mark_singbox_restart()
    with pytest.raises(InstallError, match="восстановлены"):
        installer._abort_singbox_migration("synthetic restart failure")
    assert unit.read_text(encoding="utf-8") == old_unit
    assert box.paths.singbox_config_file.read_text(encoding="utf-8") == old_config
    assert box.paths.singbox_config_file.stat().st_mode & 0o7777 == 0o640
    assert SINGBOX_UNIT not in installer.units_changed
    assert box.system.commands("systemctl", "restart", SINGBOX_UNIT)


# --- п. 347, A-07: файл и работающие правила ufw ---------------------------------------------


def _ufw_reload(fails: int):
    """ufw reload: первые fails вызовов — ошибка; возвращает (запуск, вызовы)."""
    calls: list[list[str]] = []

    def run(argv, **kwargs):
        assert kwargs.get("check", True), "ошибка reload не должна игнорироваться"
        calls.append(list(argv))
        if len(calls) <= fails:
            raise CommandError("ufw: сбой")
        return "Firewall reloaded\n"

    return run, calls


def _before(tmp_path):
    path = tmp_path / "before.rules"
    path.write_text(BEFORE_RULES, encoding="utf-8")
    path.chmod(0o640)
    return path


def test_ufw_add_is_rolled_back_when_reload_fails(tmp_path):
    path = _before(tmp_path)
    run, calls = _ufw_reload(1)
    with pytest.raises(CommandError, match="откачено"):
        ufw.add_tproxy_rule(path, "lan0", 1, tmp_path / "backup", run)
    assert path.read_text(encoding="utf-8") == BEFORE_RULES and len(calls) == 2
    assert path.stat().st_mode & 0o777 == 0o640


def test_ufw_failed_rollback_is_reported(tmp_path):
    path = _before(tmp_path)
    run, _calls = _ufw_reload(2)
    with pytest.raises(CommandError, match="откат не подтверждён"):
        ufw.add_tproxy_rule(path, "lan0", 1, tmp_path / "backup", run)
    assert path.read_text(encoding="utf-8") == BEFORE_RULES


def test_ufw_remove_reports_a_failed_reload(tmp_path):
    path = _before(tmp_path)
    ufw.add_tproxy_rule(path, "lan0", 1, tmp_path / "backup", _ufw_reload(0)[0])
    added = path.read_text(encoding="utf-8")
    assert added != BEFORE_RULES
    run, calls = _ufw_reload(1)
    with pytest.raises(CommandError, match="откачено"):
        ufw.remove_tproxy_rule(path, run)
    assert path.read_text(encoding="utf-8") == added and len(calls) == 2
    assert (tmp_path / "backup" / "ufw-before.rules").exists()
    assert ufw.remove_tproxy_rule(path, _ufw_reload(0)[0]) is True
    assert path.read_text(encoding="utf-8") == BEFORE_RULES
