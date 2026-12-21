# ThinkCentre · P1 · Установка и откат архива с исправлением панели в VM

Flash, по [отчёту о приёмке архива](https://github.com/1521572-lang/xgw/blob/43812c80063433bc578274d2d8ac5ba72b51b222/docs/reports/2026-12-21T1000Z_p1-panel-snapshot-archive.md) две сборки совпали. Из временной установки прошли 18 проверок панели и 135 проверок Qt. Используйте сохранённый архив `7925cdf1…`. База для обновления и отката — v0.2.0 `ae5c6b30…` из [отчёта об установке](../reports/2026-12-19T2343Z_p1-working-gateway-b5cbbdeb-update.md). Промежуточный архив YouTube с VPN и FreePool `12868960…` храните отдельно. Имена архивов совпадают, различайте их по SHA-256. В кандидате изменены только стенд, его помощник и тесты. Сборку не повторять.

Установка, перезагрузка контейнера, восстановление и удаление относятся только к вложенному стенду одноразовой Ubuntu 24.04 VM. На хосте не использовать sudo, не менять приоритет, не обращаться к рабочей установке, службам, панели, БД, журналам и резервной копии. Никаких запросов к реальным подпискам или сайтам для проверки трафика. `APPLY=SKIPPED`. Опубликуйте один обезличенный отчёт при любом исходе.

| Поле | Закреплённое значение |
| --- | --- |
| ID | p1-panel-snapshot-rollback-2026-12-21-908d8683 |
| Отчёт приёмки архива | `43812c80063433bc578274d2d8ac5ba72b51b222` |
| ТЗ приёмки архива | `c3b551e497cf6ebfaadbff23b708bcfb308ee2b3` |
| Кандидат со стендом | `908d8683115d649937ee6997076a9820c1950e3a` |
| Родитель, кандидат архива | `a25e235f6ffe66ff9d935928684194a5c3382c75` |
| Ref бандла | `refs/heads/codex/panel-snapshot-rollback-20261221` |
| Бандл | `docs/handoff/artifacts/xgw-p1-panel-snapshot-rollback.bundle` |
| SHA-256 бандла | `660c5884bfda8a80916082493d9816290a92f780fde36dddf24c7b9c07db5d79` |
| SHA-256 candidate.tar | `92e8e9c653d9701089fbcbe0e83c1d562844ac9493c6cdf93314c68d2080e253` |
| SHA-256 архива обновления, размер | `7925cdf1ce22796cc6e115e1fbd2c2875eb07c2e38ed7840ad4fa961d555d1b6`, 2 212 910 байт |
| [Базовый архив v0.2.0](https://github.com/1521572-lang/xgw/releases/tag/v0.2.0), SHA-256 и размер | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, 2 210 773 байта |
| База по последнему отчёту установки | `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1`, отпечаток Qt `567839ff1b755248` |
| Xray 26.11.9, SHA-256 исполняемого файла | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| sing-box 1.14.9, SHA-256 исполняемого файла | `82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f` |

## A. Закрепление

В тестовом клоне задайте `TASK_SHA` по опубликованному коммиту ТЗ. Передайте кандидат, оба архива и два ранее проверенных бинарника ядер с файлами geoip.dat и geosite.dat из принятого комплекта Xray на отдельном диске только для чтения. Назовите архивы на диске `baseline.tar.gz` и `upgrade.tar.gz`, бинарники — `xray` и `sing-box`. Храните эти файлы и контрольные суммы в каталоге входов стенда.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
code=908d8683115d649937ee6997076a9820c1950e3a
parent=a25e235f6ffe66ff9d935928684194a5c3382c75
report=43812c80063433bc578274d2d8ac5ba72b51b222
ref=refs/heads/codex/panel-snapshot-rollback-20261221
card=docs/handoff/P1-PANEL-SNAPSHOT-ROLLBACK-THINKCENTRE-2026-12-21.md
bundle=docs/handoff/artifacts/xgw-p1-panel-snapshot-rollback.bundle
pin=$(mktemp -d /var/tmp/xgw-panel-snapshot-rollback.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
git merge-base --is-ancestor c3b551e497cf6ebfaadbff23b708bcfb308ee2b3 "$report"
test "$(git log -1 --format=%H "$task" -- docs/reports/2026-12-21T1000Z_p1-panel-snapshot-archive.md)" = "$report"
git show c3b551e497cf6ebfaadbff23b708bcfb308ee2b3:docs/handoff/artifacts/xgw-p1-panel-snapshot-archive.bundle | sha256sum | grep -Fx '73a927e54076358bae5ae1a2f6f91e0cee9c7b0f2fc3063a5a13fe5c4318648d  -'
git show "$report:docs/reports/2026-12-21T1000Z_p1-panel-snapshot-archive.md" | sha256sum | grep -Fx '67c41d00c6c3c4ce026b2f3033fea24df820d514a17dc8e87542df061e0888d2  -'
git merge-base --is-ancestor "$report" "$task"
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 660c5884bfda8a80916082493d9816290a92f780fde36dddf24c7b9c07db5d79 \
    "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
printf '%s\n' docs/helpers/release_panel_snapshot.py tests/stand/test_machine.py tests/test_release_panel_snapshot.py | diff - <(git diff --name-only "$parent" "$code")
git show "$code:tests/stand/test_machine.py" | sha256sum | grep -Fx 'bfffc06bbadaa265e52da551b68867d3d3abddf20addfa02eafb6d63b6778f3c  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
cat >"$pin/input/sources.sha256" <<'SUMS'
92e8e9c653d9701089fbcbe0e83c1d562844ac9493c6cdf93314c68d2080e253  candidate.tar
ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236  baseline.tar.gz
7925cdf1ce22796cc6e115e1fbd2c2875eb07c2e38ed7840ad4fa961d555d1b6  upgrade.tar.gz
e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d  xray
82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f  sing-box
283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4  geoip.dat
daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7  geosite.dat
SUMS
printf 'INPUT_DIR=%s\n' "$pin/input"
~~~

Используйте копии из предыдущих приёмок. Задайте абсолютные пути `XGW_BASELINE_ARCHIVE`, `XGW_UPGRADE_ARCHIVE`, `XGW_XRAY_BIN`, `XGW_SINGBOX_BIN` и `XGW_NOBLE_IMAGE`. Рядом с Xray нужны оба файла геоданных. Сверьте все семь сумм до передачи диска гостю. При недостающих или несовпадающих входах остановите зависимые шаги. Рабочие файлы ThinkCentre как источник не использовать.

~~~bash
set -euo pipefail
[[ "$EUID" != 0 && "${XGW_NOBLE_IMAGE:?}" = /* && "${XGW_XRAY_BIN:?}" = /* ]]
install -m 0400 -- "${XGW_BASELINE_ARCHIVE:?}" "$pin/input/baseline.tar.gz"
install -m 0400 -- "${XGW_UPGRADE_ARCHIVE:?}" "$pin/input/upgrade.tar.gz"
install -m 0400 -- "${XGW_XRAY_BIN:?}" "$pin/input/xray"
for geo in geoip.dat geosite.dat; do
    install -m 0400 -- "${XGW_XRAY_BIN%/*}/$geo" "$pin/input/$geo"
done
install -m 0400 -- "${XGW_SINGBOX_BIN:?}" "$pin/input/sing-box"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
test "$(stat -c %s "$pin/input/baseline.tar.gz")" = 2210773
test "$(stat -c %s "$pin/input/upgrade.tar.gz")" = 2212910
git show "$code:docs/helpers/noble_vm_shutdown.py" >"$pin/shutdown.py"
printf '%s  %s\n' c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8 "$pin/shutdown.py" | sha256sum --strict -c -
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$pin/accepted-image.sha256"
sha256sum --strict -c "$pin/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$XGW_NOBLE_IMAGE" "$pin/system.qcow2"
printf 'PIN=PASS IMAGE=PASS\n'
~~~

## B. Что проверяет стенд

При FRESH в базе нет записей `netcheck` и `zapret2_probe_budget`. При PREVIOUS один раз в существующую БД вложенного стенда вносятся две синтетические записи. Существующие ключи перезаписывать запрещено. Во всех дальнейших фазах требуется точное совпадение исходных строк и представления панели. Стенд сопоставляет уже полученный через HTTP ответ `GET /api/state` с метаданными через подключение SQLite только для чтения. Проверяются последняя длительность диагностики 0,125 с, расход 123 456 байт, остаток, лимит, время сброса, доступность событий и пустое закрепление. При переходе через полночь UTC ожидается `NEXT_DAY` с нулевым расходом в интерфейсе и сохранённой записью предыдущего дня в БД. Не менять часы. Отдельно проверяются пути и байты установленных `panel.py` и `panel_netcheck.py`.

В `PACKED_NODE` прошлого отчёта 15 сценариев читают `zapret2.html`, `zapret2.js` и `app.js`. Для CSS используется отдельная сверка. Ниже проверяется выдача `zapret2.css` по HTTP. Повторять Node и Qt не требуется. Переключение режима, просмотр видео и проверка маршрутизации реального YouTube в задание не входят.

## C. Прогон внутри одноразовой VM

Подготовьте `$pin/system.qcow2` по [схеме предыдущего системного прогона](https://github.com/1521572-lang/xgw/blob/cda4a0ff4c31610159e2e59b9af8fa7d2a0e1725/docs/reports/2026-12-21T0005Z_p1-youtube-selective-system.md). Из старого отчёта используйте только схему VM. Подготовку пакетов при необходимости завершите в дочернем образе до подключения диска входов. Измерительный гость запускается с `-nic none`, отдельный диск входов с `readonly=on` монтируется с `ro,noatime`. Задайте `XGW_INPUT_DIR` на этом диске и `TEST_PY` из принятого окружения. Вложенный стенд systemd-nspawn использует локальную имитацию сети. Команды с sudo в этом разделе относятся исключительно к гостю.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
boot_id=$(cat /proc/sys/kernel/random/boot_id)
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw && ! -e /etc/xgw && ! -e /var/lib/xgw ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /var/tmp/xgw-panel-snapshot-rollback.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
test "$(stat -c %s "$XGW_INPUT_DIR/baseline.tar.gz")" = 2210773
test "$(stat -c %s "$XGW_INPUT_DIR/upgrade.tar.gz")" = 2212910
mkdir -m 700 -- "$work/candidate" "$work/baseline" "$work/xray" "$work/sing-box"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
tar -xzf "$XGW_INPUT_DIR/baseline.tar.gz" -C "$work/baseline"
install -m 0700 -- "$XGW_INPUT_DIR/xray" "$work/xray/xray"
for geo in geoip.dat geosite.dat; do
    install -m 0600 -- "$XGW_INPUT_DIR/$geo" "$work/xray/$geo"
    cmp -- "$XGW_INPUT_DIR/$geo" "$work/xray/$geo"
done
install -m 0700 -- "$XGW_INPUT_DIR/sing-box" "$work/sing-box/sing-box"
cd "$work/candidate"
printf '%s  %s\n' bfffc06bbadaa265e52da551b68867d3d3abddf20addfa02eafb6d63b6778f3c tests/stand/test_machine.py | sha256sum --strict -c -
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/PACKAGES.log"
for package in systemd-container network-manager iproute2 nftables ufw dnsmasq-base \
    sstp-client curl dnsutils openssl liblua5.4-0 libnetfilter-queue1 libnfnetlink0 libmnl0 zlib1g; do
    test "$(dpkg-query -W -f='${db:Status-Status}' "$package")" = installed
done
for tool in systemd-nspawn machinectl nsenter ip nft nmcli ufw dnsmasq sstpc curl rg; do
    command -v "$tool"
done
test_rc=0
PYTHONPATH=. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 180s "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    --junitxml="$work/TARGET.xml" tests/test_noble_stand_cleanup.py tests/test_noble_vm_shutdown.py \
    tests/test_release_panel_snapshot.py \
    2>&1 | tee "$work/TARGET.log" || test_rc=$?
printf 'TARGET RC=%s\n' "$test_rc"
machine_root="/var/lib/xgw-panel-snapshot-rollback.${work##*.}"
observer="$work/candidate/docs/helpers/noble_stand_cleanup.py"
sudo -n /usr/bin/machinectl --version >/dev/null
/usr/bin/python3 -I -B "$observer" --root "$machine_root" | tee "$work/CLEANUP-BEFORE.json"
[[ ! -e "$machine_root" ]]
system_rc=0
sudo -n /usr/bin/timeout -k 30s 45m /usr/bin/env \
    "PYTHONPATH=$work/candidate/src:$work/candidate" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    "XGW_XRAY_BIN=$work/xray/xray" "XGW_SINGBOX_BIN=$work/sing-box/sing-box" \
    "XGW_MACHINE_DIR=$machine_root" "XGW_TEST_PREVIOUS_SOURCE=$work/baseline/xgw" \
    "XGW_TEST_RELEASE_ARCHIVE=$XGW_INPUT_DIR/upgrade.tar.gz" XGW_TEST_RELEASE_PANEL_GATE=1 \
    XGW_TEST_ALLOW_NEWER_CORES=1 XGW_TEST_RELEASE_GUI_CATALOG=1 XGW_TEST_RELEASE_YOUTUBE_SELECTIVE=1 \
    XGW_TEST_RELEASE_PANEL_SNAPSHOT=1 XGW_TEST_RELEASE_PANEL_HTTP=1 XGW_TEST_RELEASE_UNIT_TRANSITION=1 \
    XGW_TEST_RELEASE_LOCAL_UNIT_ROLLBACK=1 XGW_TEST_RELEASE_GUI_SIDEBAR=1 \
    XGW_TEST_RELEASE_GUI_ASSETS=1 XGW_TEST_RELEASE_GUI_WINDOW=1 XGW_TEST_RELEASE_GUI_LOCATIONS=1 \
    "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider -ra -s --tb=short \
    --basetemp="$work/pytest" --junitxml="$work/SYSTEM.xml" \
    tests/stand/test_machine.py::test_release_archive_install_upgrade_and_restore \
    2>&1 | tee "$work/SYSTEM.log" || system_rc=$?
printf 'SYSTEM RC=%s\n' "$system_rc"
cleanup_rc=0
timeout -k 5s 180s /usr/bin/python3 -I -B "$observer" --root "$machine_root" --wait-seconds 150 \
    | tee "$work/CLEANUP-AFTER.json" || cleanup_rc=$?
printf 'CLEANUP RC=%s\n' "$cleanup_rc"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

Ожидаются `TARGET` 33/33 (6 очистка, 4 выключение, 23 снимок панели) и `SYSTEM` 1/1 без пропусков. Стенд проверяет пять основных состояний и девять отказов неполного архива, включая отсутствие каждого из `zapret2.html`, `zapret2.js` и `zapret2.css` по отдельности. Для каждого отказа проверьте код возврата, сохранение PID и состояний служб, конфигурации, правил LAN и юнитов. Обновление и откат должны сохранить исходные настройки и доступ через тестовый VPN. Проверьте восстановление локальных юнитов и их метаданных после перезагрузки контейнера.

Сверьте в том же госте полученные маркеры с двумя архивами. На каждом из 14 этапов ожидаются 636 файлов, проверка SQLite, совпадение комплекта Zapret2, пять HTTP-ответов с веб-ресурсами, один маркер проверки состояния и тринадцать хешей кода и ресурсов. Поле `youtube_scope=true` должно появиться только на FRESH и UPGRADE. Во всех фазах Zapret2 выключен, VPN включён. Проверка не отправляет команд переключения режима.

~~~bash
set -euo pipefail
audit_rc=0
/usr/bin/python3 -I -B - "$work/SYSTEM.log" "$XGW_INPUT_DIR" <<'PY' || audit_rc=$?
import hashlib
import re
import sys
import tarfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

log, inputs = map(Path, sys.argv[1:])
for suite, expected in (
    ("TARGET", {"test_noble_stand_cleanup": 6, "test_noble_vm_shutdown": 4,
                "test_release_panel_snapshot": 23}),
    ("SYSTEM", {"test_machine": 1}),
):
    cases = ET.parse(log.parent / (suite + ".xml")).findall(".//testcase")
    assert Counter(c.get("classname").split(".")[-1] for c in cases) == expected, suite
    assert len({(c.get("classname"), c.get("name")) for c in cases}) == len(cases), suite
    assert not any(c.find(tag) is not None for c in cases
                   for tag in ("failure", "error", "skipped")), suite
    if suite == "SYSTEM":
        assert cases[0].get("name") == "test_release_archive_install_upgrade_and_restore"
lines = log.read_text().splitlines()
assets = {
    "PANEL_CODE": "src/xgw/watch/panel.py",
    "PANEL_NETCHECK": "src/xgw/watch/panel_netcheck.py",
    "PANEL_JS": "src/xgw/ui/app.js",
    "PANEL_HTML": "src/xgw/ui/index.html",
    "PANEL_ZAPRET2_JS": "src/xgw/ui/zapret2.js",
    "PANEL_ZAPRET2_CSS": "src/xgw/ui/zapret2.css",
    "PANEL_ZAPRET2_HTML": "src/xgw/ui/zapret2.html",
    "SIDEBAR": "vpn_ui/xgw/sidebar.py",
    "GUI_CATALOG": "vpn_ui/xgw/catalog.py",
    "GUI_WINDOW": "vpn_ui/xgw/window.py",
    "GUI_LOCATIONS": "vpn_ui/xgw/locations.py",
    "LAUNCHER": "vpn_ui/main_xgw.py",
    "GUI_MANIFEST": "src/xgw/gui/proton-files.txt",
    "GUI_MAP": "vpn_ui/assets/map_points.json",
    "GUI_OPERATIONS": "src/xgw/gui/operations.py",
    "GUI_ZAPRET2": "src/xgw/gui/zapret2.py",
    "ZAPRET2_CONTROL": "src/xgw/watch/zapret2_control.py",
    "ZAPRET2_MANAGEMENT": "src/xgw/watch/zapret2_management.py",
}

def hashes(name):
    with tarfile.open(inputs / name, "r:gz") as archive:
        return {key: hashlib.sha256(archive.extractfile("xgw/" + path).read()).hexdigest()
                for key, path in assets.items()}

base = hashes("baseline.tar.gz")
new = hashes("upgrade.tar.gz")
assert all(base[k] != new[k] for k in ("PANEL_CODE", "PANEL_NETCHECK"))
rejected = ["REJECTED", "REJECTED_ZAPRET2_HTML", "REJECTED_ZAPRET2_CSS",
            "REJECTED_ZAPRET2_JS", "REJECTED_SIDEBAR", "REJECTED_GUI_CATALOG",
            "REJECTED_GUI_MAP", "REJECTED_GUI_WINDOW", "REJECTED_GUI_LOCATIONS"]
phases = ["FRESH", "PREVIOUS", *rejected, "UPGRADE", "RESTORE", "LOCAL_RESTORE"]
assert [s.split()[1] for s in lines if s.startswith("RELEASE_FILES ")] == phases
stamps = [s.split()[-1] for s in lines if s.startswith("RELEASE_GUI_STAMP FRESH ")]
assert len(stamps) == 1 and re.fullmatch("[0-9a-f]{16}", stamps[0])
assert stamps[0] not in ("567839ff1b755248", "d49c2e9cad3037a2")
assert lines.count("RELEASE_PANEL_FIXTURE_SEEDED") == 1
assert [s.split()[1] for s in lines if s.startswith("RELEASE_PANEL_SNAPSHOT ")] == phases
for phase in phases:
    allowed = ("EMPTY",) if phase == "FRESH" else ("PRESERVED", "NEXT_DAY")
    assert sum(lines.count(f"RELEASE_PANEL_SNAPSHOT {phase} META={m} PIN=EMPTY EVENTS=OK")
               for m in allowed) == 1, phase
    upgraded = phase in ("FRESH", "UPGRADE")
    scope = "TRUE" if upgraded else "ABSENT"
    stamp = stamps[0] if upgraded else "567839ff1b755248"
    assert lines.count(f"RELEASE_FILES {phase} MATCH=636 BUNDLE=MATCH DB=OK") == 1, phase
    assert lines.count(f"RELEASE_GUI_STAMP {phase} {stamp}") == 1, phase
    assert lines.count(f"RELEASE_YOUTUBE_SCOPE {phase} SCOPE={scope} MODE=off") == 1, phase
    for key, digest in (new if upgraded else base).items():
        assert lines.count(f"RELEASE_{key} {phase} SHA256={digest}") == 1, (phase, key)
for name in ("PANEL", "ZAPRET2_HTML", "ZAPRET2_JS", "ZAPRET2_CSS", "GUI", "GUI_CATALOG",
             "GUI_MAP", "GUI_WINDOW", "GUI_LOCATIONS"):
    assert lines.count(f"RELEASE_INCOMPLETE_{name}_REJECTED") == 1, name
for name in ("FRESH_OK", "UPGRADE_OK", "RESTORE_OK", "LAN_SINGBOX_OK", "REMOVAL_OK",
             "UNITS_LOCAL_MODEL_OK", "UNITS_REJECTED_UNCHANGED", "UNITS_EFFECTIVE_OK",
             "UNITS_BASELINE_OK", "UNITS_BACKUP_OK", "UNITS_LOCAL_RESTORE_OK"):
    assert lines.count("RELEASE_" + name) == 1, name
print("AUDIT=PASS PHASES=14 REJECTED=9 HTTP=70 FILE_HASHES=182 PANEL_STATE=14 STAMP=" + stamps[0])
PY
printf 'AUDIT RC=%s\n' "$audit_rc"
[[ "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)" ]]
printf 'BOOT_ID_SAME=1\n'
[[ "$test_rc" = 0 && "$system_rc" = 0 && "$cleanup_rc" = 0 && "$audit_rc" = 0 ]]
~~~

## D. Выключение VM

Выполните очистку и выключение при любом исходе. Проверьте отсутствие остатков стенда по `CLEANUP-AFTER.json`, сохраните JUnit, логи и итог аудита локально. Только в одноразовой VM запросите выключение один раз командой `sudo -n systemctl poweroff`. На хосте дождитесь выхода QEMU до 480 секунд, сохраните фактический код и последовательный журнал. После остановки QEMU выполните на хосте следующие команды.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
sha256sum -- "$XGW_SERIAL_LOG" >"$pin/serial.sha256"
image_rc=0
qemu-img check -f qcow2 "$pin/system.qcow2" 2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
shutdown_rc=0
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json" || shutdown_rc=$?
sha256sum --strict -c "$pin/accepted-image.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
sha256sum --strict -c "$pin/serial.sha256"
printf 'SHUTDOWN RC=%s\n' "$shutdown_rc"
[[ "$shutdown_rc" = 0 && "$image_rc" = 0 && "$QEMU_RC" = 0 ]]
~~~

## E. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте один файл `docs/reports/<UTC>_p1-panel-snapshot-rollback.md`. Укажите полные SHA ТЗ, предыдущего отчёта, кандидата и родителя, SHA-256 бандла, исходников, обоих архивов, бинарников ядер и геоданных. Приведите `PIN`, `IMAGE`, `OFFLINE_GUEST`, `PACKAGES`, `TARGET`, `SYSTEM`, `AUDIT`, `FILES`, `PANEL_STATE`, `REJECTED`, `GUI`, `WEB`, `YOUTUBE_SCOPE`, `LAN`, `DB`, `ROLLBACK`, `CLEANUP`, `SHUTDOWN`, коды возврата и длительности. Для JUnit укажите число успешных, пропущенных, ошибок и отказов отдельно по каждому файлу. Для `PANEL_STATE` нужны число записей маркера подготовки и распределение EMPTY/PRESERVED/NEXT_DAY по этапам, для Qt — оба отпечатка и подтверждение восстановления исходного. Сверьте boot_id в пределах гостя до и после опыта, подтвердите совпадение без публикации самого значения. Укажите SHA-256 последовательного журнала. По каждой невыполненной фазе укажите причину. При отказе опишите первый несовпавший этап и обезличенную ошибку.

`HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`, `HOST_READY=SKIPPED`, `HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`. Рабочая установка и слияние в задание не входят. Сохраните оба архива и их суммы вне временного каталога для следующего этапа. Закройте стенды и удалите только временные материалы этого задания после сохранения результатов. Логи, конфигурации, URL входа и данные учётных записей оставьте локально.
