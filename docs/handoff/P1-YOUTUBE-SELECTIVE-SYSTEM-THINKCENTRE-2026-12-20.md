# ThinkCentre · P1 · Установка и откат общего архива YouTube с VPN и FreePool в VM

Flash, по [отчёту о проверке архива](https://github.com/1521572-lang/xgw/blob/3836f8903b8ca4da3cfe6215b46a39488f50fc0c/docs/reports/2026-12-20T2305Z_p1-youtube-selective-release.md) две сборки совпали, прошли 135 проверок Qt и 15 проверок Node. Используйте сохранённый архив `12868960…`. База для обновления и отката — v0.2.0 `ae5c6b30…` из [отчёта об установке](../reports/2026-12-19T2343Z_p1-working-gateway-b5cbbdeb-update.md). Промежуточный FreePool `eca15d15…` на рабочем шлюзе не установлен. Кандидат изменяет только системный тест.

Установка, перезагрузка, восстановление и удаление относятся только к вложенному стенду одноразовой Ubuntu 24.04 VM. Для рабочего шлюза разрешена только проверка готовности в режиме чтения в конце ТЗ. Не выполнять на хосте `sudo`, `daemon-reload`, перезапуск служб, смену режима или обновление. Не обращаться к реальным сайтам и подпискам для проверки трафика. `APPLY=SKIPPED`. Опубликуйте один обезличенный отчёт при любом исходе.

| Поле | Закреплённое значение |
| --- | --- |
| ID | p1-youtube-selective-system-2026-12-20-1b08c49c |
| Отчёт приёмки архива | `3836f8903b8ca4da3cfe6215b46a39488f50fc0c` |
| ТЗ приёмки архива | `3062146cd63728c76048b033e848106c7cd2a912` |
| Кандидат со стендом | `1b08c49c77ef3680c0c64b9ef42a7ba181878669` |
| Родитель, кандидат архива | `6911124241835b31c2b8ce22f156f4b217a1a977` |
| Ref бандла | `refs/heads/codex/youtube-selective-system-20261220` |
| Бандл | `docs/handoff/artifacts/xgw-p1-youtube-selective-system.bundle` |
| SHA-256 бандла | `da57f2ca0f589c3f99578596394adb74b37d7ee58358aa08525ebc1771393719` |
| SHA-256 candidate.tar | `4d2124e5c841f8c3da91cb593d32751f6ab2b196aeb15a2ba373ecafc050e4ed` |
| SHA-256 архива обновления, размер | `128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452`, 2 212 673 байта |
| [Базовый архив v0.2.0](https://github.com/1521572-lang/xgw/releases/tag/v0.2.0), SHA-256 и размер | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, 2 210 773 байта |
| База по последнему отчёту установки | `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1`, отпечаток Qt `567839ff1b755248` |
| Xray 26.11.9, SHA-256 исполняемого файла | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| sing-box 1.14.9, SHA-256 исполняемого файла | `82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f` |

## A. Закрепление

В тестовом клоне задайте `TASK_SHA` по опубликованному коммиту ТЗ. Передайте кандидат, оба архива и два ранее проверенных бинарника ядер на отдельном диске только для чтения. Назовите архивы на диске `baseline.tar.gz` и `upgrade.tar.gz`, бинарники — `xray` и `sing-box`. Храните эти файлы и контрольные суммы в каталоге входов стенда.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
code=1b08c49c77ef3680c0c64b9ef42a7ba181878669
parent=6911124241835b31c2b8ce22f156f4b217a1a977
report=3836f8903b8ca4da3cfe6215b46a39488f50fc0c
ref=refs/heads/codex/youtube-selective-system-20261220
card=docs/handoff/P1-YOUTUBE-SELECTIVE-SYSTEM-THINKCENTRE-2026-12-20.md
bundle=docs/handoff/artifacts/xgw-p1-youtube-selective-system.bundle
pin=$(mktemp -d /var/tmp/xgw-youtube-system.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
git merge-base --is-ancestor 3062146cd63728c76048b033e848106c7cd2a912 "$report"
test "$(git log -1 --format=%H "$task" -- docs/reports/2026-12-20T2305Z_p1-youtube-selective-release.md)" = "$report"
git show 3062146cd63728c76048b033e848106c7cd2a912:docs/handoff/artifacts/xgw-p1-youtube-selective-release.bundle | sha256sum | grep -Fx 'f8491187ce9f97542d26428e29abc4b87ab7e16fe9c8be29f123ba969b760a68  -'
git merge-base --is-ancestor "$report" "$task"
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' da57f2ca0f589c3f99578596394adb74b37d7ee58358aa08525ebc1771393719 \
    "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git diff --name-only "$parent" "$code")" = tests/stand/test_machine.py
git show "$code:tests/stand/test_machine.py" | sha256sum | grep -Fx '6e2a26262f3b887df81a85f40154bbfdde8f13b3fe06f3585125803f249205b4  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
cat >"$pin/input/sources.sha256" <<'SUMS'
4d2124e5c841f8c3da91cb593d32751f6ab2b196aeb15a2ba373ecafc050e4ed  candidate.tar
ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236  baseline.tar.gz
128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452  upgrade.tar.gz
e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d  xray
82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f  sing-box
SUMS
printf 'INPUT_DIR=%s\n' "$pin/input"
~~~

Используйте копии из предыдущих приёмок. Задайте абсолютные пути `XGW_BASELINE_ARCHIVE`, `XGW_UPGRADE_ARCHIVE`, `XGW_XRAY_BIN`, `XGW_SINGBOX_BIN` и `XGW_NOBLE_IMAGE`. Все пять сумм должны совпасть до передачи диска гостю.

~~~bash
set -euo pipefail
[[ "$EUID" != 0 && "${XGW_NOBLE_IMAGE:?}" = /* ]]
install -m 0400 -- "${XGW_BASELINE_ARCHIVE:?}" "$pin/input/baseline.tar.gz"
install -m 0400 -- "${XGW_UPGRADE_ARCHIVE:?}" "$pin/input/upgrade.tar.gz"
install -m 0400 -- "${XGW_XRAY_BIN:?}" "$pin/input/xray"
install -m 0400 -- "${XGW_SINGBOX_BIN:?}" "$pin/input/sing-box"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
test "$(stat -c %s "$pin/input/baseline.tar.gz")" = 2210773
test "$(stat -c %s "$pin/input/upgrade.tar.gz")" = 2212673
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin/shutdown.py"
printf '%s  %s\n' c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8 "$pin/shutdown.py" | sha256sum --strict -c -
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$pin/accepted-image.sha256"
sha256sum --strict -c "$pin/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$XGW_NOBLE_IMAGE" "$pin/system.qcow2"
printf 'PIN=PASS IMAGE=PASS\n'
~~~

## B. Уточнение прав запуска Qt

В отчёте `3836f890` временная установка названа выполненной «под root гостя». [Раздел C ТЗ архива](https://github.com/1521572-lang/xgw/blob/3062146cd63728c76048b033e848106c7cd2a912/docs/handoff/P1-YOUTUBE-SELECTIVE-RELEASE-THINKCENTRE-2026-12-20.md#c-контракты-и-qt-из-временной-установки) требует `EUID != 0`. Проверьте сохранённый сценарий запуска и журналы. Уточните, с какими правами запускались `release_archive_gui` и дочерние тесты, и на чём основан вывод. Если выполнение от обычного пользователя подтверждено, укажите `QT_USER=CONFIRMED` и не повторяйте прогон.

Если привилегии подтвердить нельзя или использовался root, выполните только `PACKED_GUI` из раздела C указанного ТЗ в отдельном свежем госте принятого кеша Qt. Возьмите прежний `candidate.tar` от `6911124241835b31c2b8ce22f156f4b217a1a977` с SHA-256 `ede420bca5a56a11c922581f1926867d7c370d6f63d88936a588db3e6b933e3d` и тот же `upgrade.tar.gz`. Сверьте образ, кеш, инвентарь, хеши, изоляцию и выключение по прежней карточке. Перед командой проверки в том же Bash зафиксируйте `[[ "$EUID" != 0 ]] && printf 'PACKED_USER=NONROOT\n'`, при ненулевом коде остановите фазу. Запускайте без sudo со всеми 14 флагами. Ожидается `QT_USER=RECHECKED` при 46 группах, 135/135 и корректном завершении гостя. При отсутствии возможности проверки укажите `QT_USER=BLOCKED` и продолжите независимую системную репетицию. Не повторяйте сборки.

Уточните описание `PACKED_NODE`. В `tests/test_zapret2_web_refresh.cjs` читаются `zapret2.html`, `zapret2.js` и `app.js`. CSS проверяется по байтам архива и в системном тесте ниже. Воспроизведение видео в это задание не входит.

## C. Прогон внутри одноразовой VM

Подготовьте `$pin/system.qcow2` по [схеме предыдущего системного прогона](https://github.com/1521572-lang/xgw/blob/43a320d0a03518f3975b546851139e12ee7681b0/docs/reports/2026-12-20T2040Z_p1-freepool-reply-latency-system.md). Пакеты ставятся только в дочерний образ. Измерительный гость запускается с `-nic none`, отдельный диск входов с `readonly=on` монтируется с `ro,noatime`. Задайте `XGW_INPUT_DIR` на этом диске и `TEST_PY` из принятого окружения. Вложенный стенд systemd-nspawn использует локальную имитацию сети. Команды с sudo в этом разделе относятся исключительно к гостю.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /var/tmp/xgw-youtube-selective-system.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
test "$(stat -c %s "$XGW_INPUT_DIR/baseline.tar.gz")" = 2210773
test "$(stat -c %s "$XGW_INPUT_DIR/upgrade.tar.gz")" = 2212673
mkdir -m 700 -- "$work/candidate" "$work/baseline" "$work/xray" "$work/sing-box"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
tar -xzf "$XGW_INPUT_DIR/baseline.tar.gz" -C "$work/baseline"
install -m 0700 -- "$XGW_INPUT_DIR/xray" "$work/xray/xray"
install -m 0700 -- "$XGW_INPUT_DIR/sing-box" "$work/sing-box/sing-box"
cd "$work/candidate"
printf '%s  %s\n' 6e2a26262f3b887df81a85f40154bbfdde8f13b3fe06f3585125803f249205b4 tests/stand/test_machine.py | sha256sum --strict -c -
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
    timeout -k 5s 90s "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    --junitxml="$work/TARGET.xml" tests/test_noble_stand_cleanup.py tests/test_noble_vm_shutdown.py \
    2>&1 | tee "$work/TARGET.log" || test_rc=$?
printf 'TARGET RC=%s\n' "$test_rc"
machine_root="/var/lib/xgw-youtube-selective-system.${work##*.}"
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
    XGW_TEST_RELEASE_PANEL_HTTP=1 XGW_TEST_RELEASE_UNIT_TRANSITION=1 \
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

Ожидаются `TARGET` 10/10 и `SYSTEM` 1/1 без пропусков. Стенд проверяет пять основных состояний и девять отказов неполного архива, включая отсутствие каждого из `zapret2.html`, `zapret2.js` и `zapret2.css` по отдельности. Для каждого отказа проверьте код возврата, сохранение PID и состояний служб, конфигурации, правил LAN и юнитов. Обновление и откат должны сохранить исходные настройки и доступ через тестовый VPN. Проверьте восстановление локальных юнитов и их метаданных после перезагрузки контейнера.

Сверьте в том же госте полученные маркеры с двумя архивами. На каждом из 14 этапов ожидаются 636 файлов, проверка SQLite, совпадение комплекта Zapret2, пять HTTP-ответов и одиннадцать хешей кода и ресурсов. Поле `youtube_scope=true` должно появиться только на FRESH и UPGRADE. Везде режим остаётся выключенным. Проверка не отправляет команд переключения режима.

~~~bash
set -euo pipefail
audit_rc=0
/usr/bin/python3 -I -B - "$work/SYSTEM.log" "$XGW_INPUT_DIR" <<'PY' || audit_rc=$?
import hashlib
import re
import sys
import tarfile
from pathlib import Path

log, inputs = map(Path, sys.argv[1:])
lines = log.read_text().splitlines()
assets = {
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
rejected = ["REJECTED", "REJECTED_ZAPRET2_HTML", "REJECTED_ZAPRET2_CSS",
            "REJECTED_ZAPRET2_JS", "REJECTED_SIDEBAR", "REJECTED_GUI_CATALOG",
            "REJECTED_GUI_MAP", "REJECTED_GUI_WINDOW", "REJECTED_GUI_LOCATIONS"]
phases = ["FRESH", "PREVIOUS", *rejected, "UPGRADE", "RESTORE", "LOCAL_RESTORE"]
assert [s.split()[1] for s in lines if s.startswith("RELEASE_FILES ")] == phases
stamps = [s.split()[-1] for s in lines if s.startswith("RELEASE_GUI_STAMP FRESH ")]
assert len(stamps) == 1 and re.fullmatch("[0-9a-f]{16}", stamps[0])
assert stamps[0] != "567839ff1b755248"
for phase in phases:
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
print("AUDIT=PASS PHASES=14 REJECTED=9 HTTP=70 FILE_HASHES=154 STAMP=" + stamps[0])
PY
printf 'AUDIT RC=%s\n' "$audit_rc"
[[ "$test_rc" = 0 && "$system_rc" = 0 && "$cleanup_rc" = 0 && "$audit_rc" = 0 ]]
~~~

## D. Выключение VM

Выполните очистку и выключение при любом исходе. Проверьте отсутствие остатков стенда по `CLEANUP-AFTER.json`, сохраните JUnit, логи и итог аудита локально. Только в одноразовой VM запросите выключение один раз командой `sudo -n systemctl poweroff`. На хосте дождитесь выхода QEMU до 480 секунд, сохраните фактический код и последовательный журнал. После остановки QEMU выполните на хосте следующие команды.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin/system.qcow2" 2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
shutdown_rc=0
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json" || shutdown_rc=$?
sha256sum --strict -c "$pin/accepted-image.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
printf 'SHUTDOWN RC=%s\n' "$shutdown_rc"
~~~

## E. Свежая сверка готовности только чтением

Flash, после завершения VM повторите на ThinkCentre штатное чтение от обычного пользователя графической сессии, как в [предыдущем отчёте](../reports/2026-12-20T2040Z_p1-freepool-reply-latency-system.md). Не изменяйте рабочую систему. Если сессия недоступна, пропустите только `--session-desktop-entrypoint`, отметьте эту проверку как заблокированную. Не публикуйте приватные данные или содержимое JSON.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${pin:?}" = /* ]]
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
host_work=$(mktemp -d "$pin/readiness.XXXXXXXX")
mkdir -m 700 -- "$host_work/candidate" "$host_work/baseline"
tar -xf "$pin/input/candidate.tar" -C "$host_work/candidate"
tar -xzf "$pin/input/baseline.tar.gz" -C "$host_work/baseline"
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
    HOME="$HOME" XDG_DATA_HOME="${XDG_DATA_HOME-}" XDG_DATA_DIRS="${XDG_DATA_DIRS-}" \
    PYTHONPATH="$host_work/candidate:$host_work/candidate/src" \
    /usr/bin/python3 -B -P -m docs.helpers.release_archive_window_readiness \
    --archive "$pin/input/upgrade.tar.gz" --sha256 128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452 \
    --baseline "$host_work/baseline/xgw" --root / --systemd --unit-directives \
    --desktop-entrypoints --session-desktop-entrypoint \
    >"$host_work/READINESS.json" 2>"$host_work/READINESS.log"
printf 'READINESS=%s\n' "$host_work/READINESS.json"
~~~

Проверьте `ready` и `blocked_by` в результате. Код 0 подтверждает успешное чтение. Ожидается совпадение с базой 636/636, 10/10 установленных юнитов, девять отличий от кандидата, свежий `HEALTHY` и подтверждённая активная генерация. Отдельно укажите число `NeedDaemonReload=yes` среди пяти проверяемых юнитов. При любой блокировке укажите `HOST_READY=BLOCKED` и `WORKING_UPDATE=BLOCKED` с причинами. Даже при полном допуске рабочая установка и изменение systemd требуют отдельного решения владельца.

## F. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте один `docs/reports/<UTC>_p1-youtube-selective-system.md`. Укажите полные SHA ТЗ, предыдущего отчёта, кандидата и родителя, SHA-256 бандла, исходников, обоих архивов и ядер. Раздельно приведите `PIN`, `QT_USER`, уточнение Node, `IMAGE`, `PACKAGES`, `TARGET`, `SYSTEM`, `AUDIT`, `FILES`, `REJECTED`, `GUI`, `WEB`, `YOUTUBE_SCOPE`, `LAN`, `DB`, `ROLLBACK`, `CLEANUP`, `SHUTDOWN`, `HOST_READY` и `APPLY=SKIPPED`. Для каждой незавершённой фазы укажите причину. Результат системной репетиции отделите от допуска рабочего шлюза.

Сохраните оба архива и их контрольные суммы вне временного каталога для следующего этапа. Закройте временные стенды и удалите только созданные этим заданием временные материалы после сохранения результатов. Логи, конфигурации, URL входа и сведения об учётных записях оставьте локально.
