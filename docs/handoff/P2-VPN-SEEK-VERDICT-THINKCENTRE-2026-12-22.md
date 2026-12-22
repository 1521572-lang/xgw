# ThinkCentre · P2 · Итог проверки воспроизведения через VPN после перемотки

Flash, по [отчёту `c1af4088`](https://github.com/1521572-lang/xgw/blob/c1af4088930792fda3f79c79290d7eaab127dc26/docs/reports/p2-playback-seek-flow-2026-12-22-39867e81.md) строгая проверка маршрута и перемотки на общей записи принята. [Сценарий VPN](https://github.com/1521572-lang/xgw/blob/ebdc637a075587db0bcf46478e24a21bc155e346/docs/helpers/selective_vpn_seek.sh) на предыдущей версии вызывает обычный диагностический режим. Он мог вернуть код 0 при отсутствии измерений или неподтверждённом маршруте. Теперь этап `flow-seek` использует `--seek-summary` и `--expect-route vpn`. Пустая сводка или отсутствующие замеры должны давать отказ до запроса журнала.

Проверьте [изолированный тест](https://github.com/1521572-lang/xgw/blob/ebdc637a075587db0bcf46478e24a21bc155e346/tests/test_selective_vpn_seek.py) в одной одноразовой VM. Тест берёт из Bash-сценария управляющую часть, обработку статусов и итоговое решение. Анализатор и пересчёт используют синтетические записи. В дочерней оболочке на PATH доступны только env, cmp и tee, а Python вызывается по абсолютному пути. Плеер, таймеры, соединения, запросы к службам, снимки, журнал и операции с правами root заменены функциями Bash. Проверяются ранние отказы, итоговый код и завершающие контроли.

**Не запускайте `selective_vpn_seek.sh` как программу и не подключайте через source.** Целиком его разрешено только разобрать через `bash -n`. Передачу управления тестируемым фрагментам выполняет только pytest в VM. Не искать и не читать приватные журналы старых прогонов. Не выполнять реальные play, curl, mpv, Xray, zapret2, захват или обращения к CDN. Требование относится и к хосту, и к гостю.

На хосте разрешены работа с тестовым клоном, дисками и VM, сверка контрольных сумм и публикация одного обезличенного отчёта. Без sudo, изменения приоритета или класса планирования QEMU. Не обращаться к рабочему XGW, панели, настройкам, трафику, журналам и systemd хоста. Все тесты запускает Flash от обычного пользователя в одноразовой Ubuntu 24.04 VM без сети. Сборку, переустановку, перезапуск, слияние и выпуск не выполнять. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Успешная регрессия не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-vpn-seek-verdict-2026-12-22-ebdc637a` |
| Предыдущий отчёт и ТЗ | `c1af4088930792fda3f79c79290d7eaab127dc26` и `b1c94216039bd633a3a94599992197eb3ea8395a` |
| Кандидат и родитель | `ebdc637a075587db0bcf46478e24a21bc155e346` и `39867e81cf3c79dbec5654ba5a5016082a182664` |
| Ветка бандла | `refs/heads/codex/vpn-seek-verdict-20261222` |
| Бандл | `docs/handoff/artifacts/xgw-p2-vpn-seek-verdict.bundle` |
| SHA-256 бандла | `ddff324addf484368e75e9c07874fcdbf01e83ef27e5797e69d5d95bee1b3fd1` |
| SHA-256 candidate.tar | `af8c52112ba787f628299a099595327f75c8ca3f9e9984b0aad9183f77fdb39a` |
| SHA-256 parent.tar | `aab6a2f62202d684ab081a6deea4e13c23d759df4a1d62155d484e26e6bc7c37` |
| Источник обновления и отчёт репетиции | `2c511d828a6972327407b59480b124e3420a3794` и [`3d82b624c58a83b994be010b698f3876e45f0f11`](https://github.com/1521572-lang/xgw/blob/3d82b624c58a83b994be010b698f3876e45f0f11/docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md) |
| main и integration/proton-ui-20261211 | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| SHA-256 qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 кеша Qt | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` |
| SHA-256 записи кеша и инвентаря | `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` и `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |

## A. Закрепление на хосте

До регистрации рецептуры и подписанной карточки запуск ручной. В полном тестовом клоне задайте `TASK_SHA` коммита публикации ТЗ и бандла из NEXT_STEP, абсолютные `XGW_NOBLE_IMAGE` и `XGW_QT_CACHE`. Сохраните первый отказ при несовпадении сумм и остановите зависимые фазы.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "${XGW_NOBLE_IMAGE:?}" = /* ]]
test "$(git rev-parse --is-shallow-repository)" = false
code=ebdc637a075587db0bcf46478e24a21bc155e346
parent=39867e81cf3c79dbec5654ba5a5016082a182664
accepted=2c511d828a6972327407b59480b124e3420a3794
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=c1af4088930792fda3f79c79290d7eaab127dc26
ref=refs/heads/codex/vpn-seek-verdict-20261222
card=docs/handoff/P2-VPN-SEEK-VERDICT-THINKCENTRE-2026-12-22.md
bundle=docs/handoff/artifacts/xgw-p2-vpn-seek-verdict.bundle
pin=$(mktemp -d /var/tmp/xgw-vpn-verdict.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^")" = 1b474d86d1dd2b29bc28a5caddc47a774372fd1c
test "$(git rev-parse "$report^^")" = b1c94216039bd633a3a94599992197eb3ea8395a
pair=docs/reports/p2-playback-seek-flow-2026-12-22-39867e81
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" | sha256sum | grep -Fx '2edf69f8cb2b4dc4ea2ecc9ec7db371af0e2fefb205636c3b94631c07534a32e  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '67205b5a2a89b4d2aaf5f4b643a376943ca7210ff119ff623da17fc7a8467b28  -'
git show b1c94216039bd633a3a94599992197eb3ea8395a:docs/handoff/P2-PLAYBACK-SEEK-FLOW-THINKCENTRE-2026-12-22.md | sha256sum | grep -Fx 'faee7bbdf49b16b50f7c4c559577f0aeb63e9ab9492eba7059d534a0b717ef1d  -'
git show b1c94216039bd633a3a94599992197eb3ea8395a:docs/handoff/artifacts/xgw-p2-playback-seek-flow.bundle | sha256sum | grep -Fx 'd47a5925922d9b1e0ee597bf8109a7b244da29f0a0d66e4143557fa6f9c5cff8  -'
git merge-base --is-ancestor 3d82b624c58a83b994be010b698f3876e45f0f11 "$report"
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md | sha256sum | grep -Fx '0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c  -'
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.json | sha256sum | grep -Fx '0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' ddff324addf484368e75e9c07874fcdbf01e83ef27e5797e69d5d95bee1b3fd1 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
diff - "$pin/changed" <<'CHANGED'
docs/helpers/selective_vpn_seek.sh
tests/test_selective_vpn_seek.py
CHANGED
git diff --exit-code "$accepted" "$code" -- src
git show "$code:tests/test_selective_vpn_seek.py" | sha256sum | grep -Fx '0d6bf21d461b4ea5bc8566e32d9254076f7425d760917a37f9680af1c9daaeeb  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/input/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' af8c52112ba787f628299a099595327f75c8ca3f9e9984b0aad9183f77fdb39a candidate.tar >"$pin/input/sources.sha256"
printf '%s  %s\n' aab6a2f62202d684ab081a6deea4e13c23d759df4a1d62155d484e26e6bc7c37 parent.tar >>"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
git -c http.version=HTTP/1.1 ls-remote --heads origin refs/heads/main refs/heads/integration/proton-ui-20261211 \
    | tee "$pin/target-heads.txt"
tar -xOf "$pin/input/candidate.tar" docs/helpers/release_integration_preflight.py >"$pin/tree.py"
tree_rc=0
/usr/bin/python3 -I -B "$pin/tree.py" --repo "$(git rev-parse --show-toplevel)" \
    --accepted "$accepted" --candidate "$code" --target "$target" \
    >"$pin/TREE.json" || tree_rc=$?
printf 'PIN=PASS TREE_RC=%s\n' "$tree_rc"
tar -xOf "$pin/input/candidate.tar" docs/helpers/noble_vm_shutdown.py >"$pin/shutdown.py"
printf '%s  %s\n' c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8 "$pin/shutdown.py" | sha256sum --strict -c -
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$pin/accepted-image.sha256"
sha256sum --strict -c "$pin/accepted-image.sha256"
[[ "${XGW_QT_CACHE:?}" = /* ]]
printf '%s  %s\n' \
    5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb unit-qt-base.qcow2 \
    dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 unit-qt-base.json \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt \
    >"$pin/cache.sha256"
(cd "$XGW_QT_CACHE" && sha256sum --strict -c "$pin/cache.sha256")
install -m 0400 -- "$XGW_QT_CACHE/unit-qt-environment.txt" "$pin/input/unit-qt-environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt >>"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
mkdir "$pin/tools"
tar -xf "$pin/input/candidate.tar" -C "$pin/tools" \
    docs/helpers/noble_vm_shutdown.py docs/helpers/noble_image_cache.py docs/helpers/noble_qt_image.py
(cd "$pin/tools" && env -i PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=. \
    /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
    --cache "$XGW_QT_CACHE" --work "$pin/guest" \
    --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    --image-sha256 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb \
    --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89)
test -f "$pin/guest/trial.qcow2"
~~~

По `TREE.json` ожидаются `ok=true`, 710/710 входов и пустые added/removed/changed относительно `2c511d82`. История 0/12 от принятого архива и 0/37 от `30bff0ad`. При изменении голов отметьте `TARGET_HEADS=CHANGED` и продолжите на закреплённых SHA. До создания диска сверьте `sources.sha256`, наличие `shutdown.py` и контрольные суммы из каталога кеша. Сохраните первый результат каждого этапа.

## B. Изолированная VM и проверки на фикстурах

Запустите `$pin/guest/trial.qcow2` с `-nic none` и последовательным журналом с загрузки. Диск входов `$pin/input` подключите с `readonly=on` и смонтируйте `ro,noatime`. Задайте внутри VM `XGW_INPUT_DIR` на этом диске и `TEST_PY` из принятого окружения Python 3.12. Используйте один Bash для команд гостя. Не прерывайте активный прогон по интервалу опроса отчётов. Для извлечения команд из карточки сохраняйте блоки целиком, включая импорты и маркеры heredoc.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" = 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
boot_id=$(cat /proc/sys/kernel/random/boot_id)
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf '%s  %s\n' af8c52112ba787f628299a099595327f75c8ca3f9e9984b0aad9183f77fdb39a "$XGW_INPUT_DIR/candidate.tar" \
    aab6a2f62202d684ab081a6deea4e13c23d759df4a1d62155d484e26e6bc7c37 "$XGW_INPUT_DIR/parent.tar" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-vpn-verdict.XXXXXXXX)
mkdir -m 700 -- "$work/parent"
tar -xf "$XGW_INPUT_DIR/parent.tar" -C "$work/parent"
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
sha256sum --strict -c - <<'FILES'
8d0c5dd251a7e093c0e295db7aaea39e68bd1cd1fb386534d1076ef2ea7adbcc  docs/helpers/selective_vpn_seek.sh
0d6bf21d461b4ea5bc8566e32d9254076f7425d760917a37f9680af1c9daaeeb  tests/test_selective_vpn_seek.py
FILES
(cd "$work/parent" && sha256sum --strict -c - <<'FILES'
1692b48ff324e0f3e30fd2a140db7c84dc012188eee4541d170612eab9bf6d5b  docs/helpers/selective_vpn_seek.sh
FILES
)
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
target=tests/test_selective_vpn_seek.py
test ! -e "$work/parent/$target"
install -m 0400 -- "$target" "$work/parent/$target"
cmp -- "$target" "$work/parent/$target"
bash -n "$work/parent/docs/helpers/selective_vpn_seek.sh"
bash -n "$work/src/docs/helpers/selective_vpn_seek.sh"
~~~

## C. Воспроизведение дефекта и проверка исправления в той же VM

В PARENT используется только новый файл тестов поверх неизменённого родителя. Ожидается 18 ложных успехов на уровне итогового кода Bash. После первого результата продолжайте независимые группы. Без автоматических повторов.

~~~bash
set -euo pipefail
run_seek_checks() {
    local label=$1 tree=$2 rc=0
    shift 2
    (
        cd "$tree" || exit 1
        env -i HOME="$work/home" TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" \
            XGW_ROOT="$work/root-$label" PATH=/usr/bin:/bin LANG=C.UTF-8 \
            PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
            timeout -k 10s 10m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
            -v --tb=short --junitxml="$work/$label.xml" "$@"
    ) >"$work/$label.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$label" "$rc" | tee -a "$work/rc.log"
}
run_seek_checks PARENT "$work/parent" "$target" -k test_reject_false_success
run_seek_checks TARGET "$work/src" "$target"
run_seek_checks REGRESSION "$work/src" tests/test_selective_admission.py \
    tests/test_selective_vpn_range.py tests/test_standalone_cdn_compare.py \
    tests/test_youtube_telemetry.py tests/test_desync_route_evidence.py \
    tests/test_media_range_proof.py tests/test_playback_seek_replay.py \
    tests/test_selective_probe_watch.py tests/test_playback_seek_flow.py
audit_rc=0
/usr/bin/python3 -I -B - "$work" <<'PY' >"$work/AUDIT.log" 2>&1 || audit_rc=$?
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

root = Path(sys.argv[1])
assert (root / "rc.log").read_text().splitlines() == [
    "PARENT RC=1", "TARGET RC=0", "REGRESSION RC=0",
]
def read(label):
    nodes = ET.parse(root / f"{label}.xml").findall(".//testcase")
    assert nodes and all(t.find("error") is None and t.find("skipped") is None for t in nodes), label
    names = {(t.attrib["classname"], t.attrib["name"]) for t in nodes}
    assert len(names) == len(nodes), label
    for t in nodes:
        failure = t.find("failure")
        if label == "PARENT":
            assert failure is not None and "assert 0 == 2" in failure.get("message", ""), t.attrib
        else:
            assert failure is None, t.attrib
    return names

parent = read("PARENT")
target = read("TARGET")
regression = read("REGRESSION")
groups = Counter(name.split("[", 1)[0] for _, name in parent)
assert groups == {"test_reject_false_success": 18}, groups
assert len(parent) == 18 and parent < target and len(target) == 40
assert Counter(name.split("[", 1)[0] for _, name in target - parent) == {
    "test_only_confirmed_vpn_passes": 3,
    "test_failed_precondition_blocks_player": 7,
    "test_late_failure_preserves_controls": 11,
    "test_step_log_failure_stops_run": 1,
}
modules = Counter(cls.split(".")[-1] for cls, _ in regression)
assert len(regression) == 358 and modules == {
    "test_selective_admission": 23, "test_selective_vpn_range": 9,
    "test_standalone_cdn_compare": 42, "test_youtube_telemetry": 43,
    "test_desync_route_evidence": 49, "test_media_range_proof": 33,
    "test_playback_seek_replay": 46, "test_selective_probe_watch": 56,
    "test_playback_seek_flow": 57,
}, modules
print(f"AUDIT=PASS REPRODUCED={len(parent)} TARGET={len(target)} REGRESSION={len(regression)}")
PY
printf 'AUDIT RC=%s\n' "$audit_rc" | tee -a "$work/rc.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
[[ "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)" ]]
printf 'BOOT_ID_SAME=1\n'
~~~

| Фаза | Условие приёмки |
| --- | --- |
| PARENT | RC=1, 18 ожидаемых отказов `assert 0 == 2`, ещё 22 исключено по `-k`. Каждый из 18 случаев вернул ложный код успеха 0. Любая иная причина отказа требует разбора. |
| TARGET | RC=0, 40/40. Исправленные 18 случаев должны вернуть код 2. Остальные 22 включают три положительных сценария по 20 этапов, семь ранних и одиннадцать поздних отказов, один отказ записи таблицы этапов. |
| REGRESSION | RC=0, 358/358 по девяти модулям. Ранее принятые 301 и 57 случаев. Укажите количество по каждому. |
| AUDIT | RC=0, проверены имена и причины отказов по JUnit. Ноль ошибок и пропусков. Подтвердите отсутствие внешних соединений, реального плеера и операций на хосте. |

Подтвердите `VPN_CONFIRMED` при Xray, sing-box и их сочетании. Укажите исходы для прямого, смешанного и частичного маршрута, неполной сводки, пустого журнала, отсутствия перемотки и смены конфигурации. При пустых исходных данных плеера запроса журнала быть не должно. При таймауте плеера сохраняется отказ даже при отдельном успешном подтверждении маршрута. Проверьте блокировку при неверных типах fresh и policy_matched, сохранение завершающих проверок VPN, HTTPS и настроек, обработку ошибки очистки и отказа записи steps.tsv. Успех в VM не подтверждает полевой результат T04/T12.

## D. Выключение и один отчёт

Сохраните JUnit, JSON, логи и коды отдельно. Проверьте отсутствие остатков процессов, временных файлов и установки XGW в госте. Сохраните сведения об очистке и совпадении boot_id без самого значения. Выключите гостя при любом исходе. Из гостя один раз выполните `sudo -n systemctl poweroff`, дождитесь завершения QEMU до 480 секунд. На хосте подставьте фактические `QEMU_RC` и `XGW_SERIAL_LOG` после остановки VM.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
sha256sum -- "$XGW_SERIAL_LOG" >"$pin/serial.sha256"
image_rc=0
qemu-img check -f qcow2 "$pin/guest/trial.qcow2" 2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
shutdown_rc=0
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json" || shutdown_rc=$?
sha256sum --strict -c "$pin/accepted-image.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
(cd "$XGW_QT_CACHE" && sha256sum --strict -c "$pin/cache.sha256")
sha256sum --strict -c "$pin/serial.sha256"
printf 'SHUTDOWN RC=%s\n' "$shutdown_rc"
[[ "$QEMU_RC" = 0 && "$image_rc" = 0 && "$shutdown_rc" = 0 ]]
~~~

При любом исходе опубликуйте в `docs/thinkcentre-updates` одну обезличенную пару `docs/reports/p2-vpn-seek-verdict-2026-12-22-ebdc637a.json` и `docs/reports/p2-vpn-seek-verdict-2026-12-22-ebdc637a.md` одним коммитом. Сохраните [структуру JSON](https://github.com/1521572-lang/xgw/blob/c1af4088930792fda3f79c79290d7eaab127dc26/docs/reports/p2-playback-seek-flow-2026-12-22-39867e81.json) с `schema=1`. Для общего PASS нужны PIN, TREE, успешная изоляция, воспроизведение 18 отказов на родителе, TARGET, REGRESSION, AUDIT, CLEANUP и SHUTDOWN. Недоступные входы при отсутствии ошибок дают BLOCKED.

Укажите `job_id=p2-vpn-seek-verdict-2026-12-22-ebdc637a`, `candidate`, `parent`, `task_sha` коммита этой карточки и бандла, `bundle_sha256`, `candidate_tar_sha256`, `parent_tar_sha256`, `prior_report_sha=c1af4088930792fda3f79c79290d7eaab127dc26`, `prior_task_sha=b1c94216039bd633a3a94599992197eb3ea8395a`, `archive_report_sha=3d82b624c58a83b994be010b698f3876e45f0f11`, `status`, `overall`, модель и версию обвязки. В `outcomes` и `phases` отразите фактические коды и длительности PIN, TREE, TARGET_HEADS, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, PARENT, TARGET, REGRESSION, AUDIT, CLEANUP, SHUTDOWN. Для трёх групп pytest укажите `total`, `passed`, `failed`, `errors` и `skipped`. Для PARENT ожидается `rc=1` и 18 отказов, для TARGET и REGRESSION ожидается `rc=0`. Недоступные данные обозначьте null. Для HOST_SUDO, PRIORITY_CHANGE, UNIT_QT_RERUN, HOST_READY, HOST_RELOAD, LIVE_MEDIA и APPLY ожидается SKIPPED.

В Markdown включите полные SHA задания, кандидата, родителя и отчётов, SHA-256 бандла, candidate.tar, parent.tar, образа, кеша, JUnit, журналов групп, AUDIT и последовательного журнала. Не публикуйте пути, URL с параметрами, IP, настройки, журналы или сырые XML. Уберите только временные материалы своего задания. План и следующее ТЗ обновит разработчик.

Для нового отчёта запишите `started_at_utc`, `qemu_exit_at_utc` и `finished_at_utc` с хоста в формате `YYYY-MM-DDTHH:MM:SSZ`. После выхода QEMU и завершения всех проверок, перед коммитом в корне клона проверьте новую пару. При отсутствии запуска VM значение `qemu_exit_at_utc` равно null. Исправляйте ошибки переноса, не меняйте фактические результаты.

~~~bash
/usr/bin/python3 -I -B - "$task" <<'PY'
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

path = Path("docs/reports/p2-vpn-seek-verdict-2026-12-22-ebdc637a.json")
row = json.loads(path.read_bytes())
md = path.with_suffix(".md").read_text(encoding="utf-8")
assert row["task_sha"] == sys.argv[1] and row["candidate"] == "ebdc637a075587db0bcf46478e24a21bc155e346"
assert row["parent"] == "39867e81cf3c79dbec5654ba5a5016082a182664" and row["prior_report_sha"] == "c1af4088930792fda3f79c79290d7eaab127dc26"
assert row["bundle_sha256"] == "ddff324addf484368e75e9c07874fcdbf01e83ef27e5797e69d5d95bee1b3fd1"
assert row["prior_task_sha"] == "b1c94216039bd633a3a94599992197eb3ea8395a" and row["archive_report_sha"] == "3d82b624c58a83b994be010b698f3876e45f0f11"
assert row["job_id"] == path.stem and row["schema"] == 1
assert all(row[k] in md for k in ("candidate", "task_sha", "parent", "bundle_sha256", "prior_report_sha"))
if row["overall"] == "PASS":
    assert row["candidate_tar_sha256"] == "af8c52112ba787f628299a099595327f75c8ca3f9e9984b0aad9183f77fdb39a"
    assert row["parent_tar_sha256"] == "aab6a2f62202d684ab081a6deea4e13c23d759df4a1d62155d484e26e6bc7c37"
    parent = row["phases"]["PARENT"]
    assert parent["rc"] == 1 and parent["total"] == parent["failed"] == 18
    assert parent["passed"] == parent["errors"] == parent["skipped"] == 0
    for label, count in (("TARGET", 40), ("REGRESSION", 358)):
        phase = row["phases"][label]
        assert phase["rc"] == phase["failed"] == phase["errors"] == phase["skipped"] == 0
        assert phase["total"] == phase["passed"] == count
    assert row["phases"]["AUDIT"]["rc"] == 0
def utc(key):
    return datetime.strptime(row[key], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
start, end = utc("started_at_utc"), utc("finished_at_utc")
assert start <= end <= datetime.now(timezone.utc)
if row["qemu_exit_at_utc"] is not None or row["overall"] == "PASS":
    assert start <= utc("qemu_exit_at_utc") <= end
print("PUBLIC_FIELDS=PASS")
PY
~~~
