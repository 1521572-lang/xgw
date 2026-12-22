# ThinkCentre · P2 · Подтверждение перемотки за край буфера по сохранённой записи

Flash, по [отчёту `0ecb165c`](https://github.com/1521572-lang/xgw/blob/0ecb165c1375f7270a72847633d7a0338af9370f/docs/reports/p2-media-range-proof-2026-12-22-5f6d4702.md) подтверждение диапазонов принято. Следующий критерий T04/T12 касается перемотки. Обычный `replay` проверяет совпадение пересчитанных метрик с сохранённой сводкой. Признак `seek_observed` сам по себе говорит лишь о наличии записи. В [помощнике](https://github.com/1521572-lang/xgw/blob/42cbfc98efec95ec768d0e657dd3e4d2dd8191cb/docs/helpers/headless_playback.py) появился дополнительный параметр `replay --require-seek-window 300`. Он требует подтверждения перемотки не менее чем на 480 секунд с выходом за край буфера и полного 300-секундного окна после неё. Поддерживаются окна 120, 300 и 900 секунд.

Проверьте [синтетические записи](https://github.com/1521572-lang/xgw/blob/42cbfc98efec95ec768d0e657dd3e4d2dd8191cb/tests/test_playback_seek_replay.py). При воспроизведении логики плеера первая растущая позиция 720p от пяти секунд задаёт цель как максимум из текущей позиции плюс 480 с и края буфера плюс 5 с. Отклонение от цели должно быть строго меньше трёх секунд. Позиция должна расти и находиться за границей буфера. Данные в первом кадре окна и сводке должны совпасть с восстановленными по журналу. Проверка не доказывает загрузку из сети или работу реального плеера.

Только pytest в VM. Не искать и не читать приватные журналы старых прогонов. Не выполнять реальные play, curl, mpv, Xray, zapret2, захват или обращения к CDN. Два сценария записи вызывают код `play` с подменами плеера, процесса, сокета и часов. В проверке профиля VPN используется локальный вывод Python. Без доступа к рабочему шлюзу или пользовательским данным.

На хосте разрешены работа с тестовым клоном, дисками и VM, сверка контрольных сумм и публикация одного обезличенного отчёта. Без sudo, изменения приоритета или класса планирования QEMU. Не обращаться к рабочему XGW, панели, настройкам, трафику, журналам и systemd хоста. Все тесты запускает Flash от обычного пользователя в одноразовой Ubuntu 24.04 VM без сети. Сборку, переустановку, перезапуск, слияние и выпуск не выполнять. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Успешная регрессия не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-playback-seek-replay-2026-12-22-42cbfc98` |
| Предыдущий отчёт и ТЗ | `0ecb165c1375f7270a72847633d7a0338af9370f` и `f59a96b095c8e952aa0b1107ae179b724bb66b9a` |
| Кандидат и родитель | `42cbfc98efec95ec768d0e657dd3e4d2dd8191cb` и `5f6d47028136415a9bcd0da5ca39dbe8f82cac4a` |
| Ветка бандла | `refs/heads/codex/playback-seek-replay-20261222` |
| Бандл | `docs/handoff/artifacts/xgw-p2-playback-seek-replay.bundle` |
| SHA-256 бандла | `c37ae1819f6b95d78e852f339ee5f9caff75d6106e33c28cb88da90d96d6ce2e` |
| SHA-256 candidate.tar | `9714295a1a4522d6b2f9ad2056aa471f4a37c540a7f6bd0d22f3773bdd541664` |
| SHA-256 parent.tar | `b4775ee1a542b54126de41649b5353ffe202cf52a635192ef0890b12053cdb8e` |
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
code=42cbfc98efec95ec768d0e657dd3e4d2dd8191cb
parent=5f6d47028136415a9bcd0da5ca39dbe8f82cac4a
accepted=2c511d828a6972327407b59480b124e3420a3794
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=0ecb165c1375f7270a72847633d7a0338af9370f
ref=refs/heads/codex/playback-seek-replay-20261222
card=docs/handoff/P2-PLAYBACK-SEEK-REPLAY-THINKCENTRE-2026-12-22.md
bundle=docs/handoff/artifacts/xgw-p2-playback-seek-replay.bundle
pin=$(mktemp -d /var/tmp/xgw-seek-replay.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^")" = d996c742cb2fc10626ea4bf954ca732a8200ca1f
test "$(git rev-parse "$report^^")" = f59a96b095c8e952aa0b1107ae179b724bb66b9a
pair=docs/reports/p2-media-range-proof-2026-12-22-5f6d4702
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" | sha256sum | grep -Fx '459249870929dfe9822ae51c745a3d334ec04fb3e7f344ffb6d0cff4db4ad68d  -'
git show "$report:$pair.json" | sha256sum | grep -Fx 'd7e79ed45bad204ed3dc30b5fcaac3261e5b1f46db468f8ae8dc9a77a57b54a5  -'
git show f59a96b095c8e952aa0b1107ae179b724bb66b9a:docs/handoff/P2-MEDIA-RANGE-PROOF-THINKCENTRE-2026-12-22.md | sha256sum | grep -Fx 'b8aa3268a8bc54a46c4a307faf1d87c83ecf7ff02fea260031bf3dbb451af6c7  -'
git show f59a96b095c8e952aa0b1107ae179b724bb66b9a:docs/handoff/artifacts/xgw-p2-media-range-proof.bundle | sha256sum | grep -Fx '2cae64c865859942b74207074c7bc44e7c79c267c244973ea85b83f4d7ee3909  -'
git merge-base --is-ancestor 3d82b624c58a83b994be010b698f3876e45f0f11 "$report"
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md | sha256sum | grep -Fx '0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c  -'
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.json | sha256sum | grep -Fx '0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' c37ae1819f6b95d78e852f339ee5f9caff75d6106e33c28cb88da90d96d6ce2e "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
diff - "$pin/changed" <<'CHANGED'
docs/helpers/headless_playback.py
tests/test_playback_seek_replay.py
CHANGED
git diff --exit-code "$accepted" "$code" -- src
git show "$code:tests/test_playback_seek_replay.py" | sha256sum | grep -Fx 'dd7dbecfb5cfb0737cd55ea2ec294a0368c3cdc2c5575a3f5357c35664b75e60  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/input/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 9714295a1a4522d6b2f9ad2056aa471f4a37c540a7f6bd0d22f3773bdd541664 candidate.tar >"$pin/input/sources.sha256"
printf '%s  %s\n' b4775ee1a542b54126de41649b5353ffe202cf52a635192ef0890b12053cdb8e parent.tar >>"$pin/input/sources.sha256"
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

По `TREE.json` ожидаются `ok=true`, 710/710 входов и пустые added/removed/changed относительно `2c511d82`. История 0/10 от принятого архива и 0/35 от `30bff0ad`. При изменении голов отметьте `TARGET_HEADS=CHANGED` и продолжите на закреплённых SHA. До создания диска сверьте `sources.sha256`, наличие `shutdown.py` и контрольные суммы из каталога кеша. Сохраните первый результат каждого этапа.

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
printf '%s  %s\n' 9714295a1a4522d6b2f9ad2056aa471f4a37c540a7f6bd0d22f3773bdd541664 "$XGW_INPUT_DIR/candidate.tar" \
    b4775ee1a542b54126de41649b5353ffe202cf52a635192ef0890b12053cdb8e "$XGW_INPUT_DIR/parent.tar" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-seek-replay.XXXXXXXX)
mkdir -m 700 -- "$work/parent"
tar -xf "$XGW_INPUT_DIR/parent.tar" -C "$work/parent"
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
sha256sum --strict -c - <<'FILES'
f1f290d8a0649a37d4b8984869c95abfb957cc67c3fc0d84be9132a8b3c24bad  docs/helpers/headless_playback.py
dd7dbecfb5cfb0737cd55ea2ec294a0368c3cdc2c5575a3f5357c35664b75e60  tests/test_playback_seek_replay.py
FILES
(cd "$work/parent" && sha256sum --strict -c - <<'FILES'
02f72dd2266de75d83e3911dc41e2918accf124228051a88efb57414c5f48f1f  docs/helpers/headless_playback.py
FILES
)
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
target=tests/test_playback_seek_replay.py
test ! -e "$work/parent/$target"
install -m 0400 -- "$target" "$work/parent/$target"
cmp -- "$target" "$work/parent/$target"
~~~

## C. Совместимость и строгая проверка в той же VM

В PARENT используется только новый файл тестов поверх неизменённого родителя. Ожидается успех прежней проверки совпадения метрик. Новый параметр применяется только на кандидате. После первого результата продолжайте независимые группы. Без автоматических повторов.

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
run_seek_checks PARENT "$work/parent" "$target" -k legacy_consistency
run_seek_checks TARGET "$work/src" "$target"
run_seek_checks REGRESSION "$work/src" tests/test_selective_admission.py \
    tests/test_selective_vpn_range.py tests/test_standalone_cdn_compare.py \
    tests/test_youtube_telemetry.py tests/test_desync_route_evidence.py \
    tests/test_media_range_proof.py
audit_rc=0
/usr/bin/python3 -I -B - "$work" <<'PY' >"$work/AUDIT.log" 2>&1 || audit_rc=$?
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

root = Path(sys.argv[1])
assert (root / "rc.log").read_text().splitlines() == [
    "PARENT RC=0", "TARGET RC=0", "REGRESSION RC=0",
]
def read(label):
    nodes = ET.parse(root / f"{label}.xml").findall(".//testcase")
    assert nodes and all(t.find("error") is None and t.find("skipped") is None for t in nodes), label
    names = {(t.attrib["classname"], t.attrib["name"]) for t in nodes}
    assert len(names) == len(nodes), label
    assert all(t.find("failure") is None for t in nodes), label
    return names

parent = read("PARENT")
target = read("TARGET")
regression = read("REGRESSION")
groups = Counter(name.split("[", 1)[0] for _, name in parent)
assert groups == {"test_legacy_consistency_is_not_a_seek_verdict": 16}, groups
assert len(parent) == 16 and parent < target and len(target) == 46
assert Counter(name.split("[", 1)[0] for _, name in target - parent) == {
    "test_seek_needs_evidence_beyond_the_marker": 16,
    "test_verified_seek_with_short_buffer_and_full_window": 3,
    "test_seek_does_not_override_playback_or_summary_failure": 4,
    "test_replay_cli_is_offline_and_does_not_echo_private_data": 5,
    "test_capture_to_replay_without_player": 2,
}
assert len(regression) == 199
assert {cls.split(".")[-1] for cls, _ in regression} == {
    "test_selective_admission", "test_selective_vpn_range", "test_standalone_cdn_compare",
    "test_youtube_telemetry", "test_desync_route_evidence",
    "test_media_range_proof",
}
print(f"AUDIT=PASS LEGACY={len(parent)} TARGET={len(target)} REGRESSION={len(regression)}")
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
| PARENT | RC=0, 16/16, ещё 30 исключено по `-k`. Прежняя проверка совпадения метрик проходит даже при противоречивых сведениях о перемотке. |
| TARGET | RC=0, 46/46. Сохранены 16 прежних результатов. Те же 16 журналов не подтверждают перемотку в строгом режиме. Три положительных окна, четыре отказа по сводке или воспроизведению, пять случаев CLI и две записи с имитацией плеера. |
| REGRESSION | RC=0, 199/199 по шести модулям. Предыдущие 33 целевых и 166 смежных случаев. Приведите фактическое количество по каждому. |
| AUDIT | RC=0, сверка имён и групп по JUnit. Ноль отказов, ошибок и пропусков. Подтвердите отсутствие внешних соединений и запуска реального плеера. |

В отчёте отдельно отразите отказ при смещении на три секунды, раннем достижении цели, отсутствии исходного измерения и неверном конце буфера. Для имитации записи ожидаются цели 485,25 и 605 секунд, по 136 измерений в зачётной фазе и по 120 секунд принятого времени. Подтвердите отказ CLI с кодом 2 для окна другой продолжительности, отсутствующего события, доступного другим пользователям журнала или подставленной строки. Личные данные не должны попасть в вывод. Внешний доступ, старые логи и реальное проигрывание не требуются.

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

При любом исходе опубликуйте в `docs/thinkcentre-updates` одну обезличенную пару `docs/reports/p2-playback-seek-replay-2026-12-22-42cbfc98.json` и `docs/reports/p2-playback-seek-replay-2026-12-22-42cbfc98.md` одним коммитом. Сохраните [структуру JSON](https://github.com/1521572-lang/xgw/blob/0ecb165c1375f7270a72847633d7a0338af9370f/docs/reports/p2-media-range-proof-2026-12-22-5f6d4702.json) с `schema=1`. Для общего PASS нужны PIN, TREE, успешная изоляция, совместимость на родителе, TARGET, REGRESSION, AUDIT, CLEANUP и SHUTDOWN. Недоступные входы при отсутствии ошибок дают BLOCKED.

Укажите `job_id=p2-playback-seek-replay-2026-12-22-42cbfc98`, `candidate`, `parent`, `task_sha` коммита этой карточки и бандла, `bundle_sha256`, `candidate_tar_sha256`, `parent_tar_sha256`, `prior_report_sha=0ecb165c1375f7270a72847633d7a0338af9370f`, `prior_task_sha=f59a96b095c8e952aa0b1107ae179b724bb66b9a`, `archive_report_sha=3d82b624c58a83b994be010b698f3876e45f0f11`, `status`, `overall`, модель и версию обвязки. В `outcomes` и `phases` отразите фактические коды и длительности PIN, TREE, TARGET_HEADS, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, PARENT, TARGET, REGRESSION, AUDIT, CLEANUP, SHUTDOWN. Для трёх групп pytest укажите `total`, `passed`, `failed`, `errors` и `skipped`. Во всех трёх группах ожидается `rc=0`. Недоступные данные обозначьте null. Для HOST_SUDO, PRIORITY_CHANGE, UNIT_QT_RERUN, HOST_READY, HOST_RELOAD, LIVE_MEDIA и APPLY ожидается SKIPPED.

В Markdown включите полные SHA задания, кандидата, родителя и отчётов, SHA-256 бандла, candidate.tar, parent.tar, образа, кеша, JUnit, журналов групп, AUDIT и последовательного журнала. Не публикуйте пути, URL с параметрами, IP, настройки, журналы или сырые XML. Уберите только временные материалы своего задания. План и следующее ТЗ обновит разработчик.

Для нового отчёта запишите `started_at_utc`, `qemu_exit_at_utc` и `finished_at_utc` с хоста в формате `YYYY-MM-DDTHH:MM:SSZ`. После выхода QEMU и завершения всех проверок, перед коммитом в корне клона проверьте новую пару. При отсутствии запуска VM значение `qemu_exit_at_utc` равно null. Исправляйте ошибки переноса, не меняйте фактические результаты.

~~~bash
/usr/bin/python3 -I -B - "$task" <<'PY'
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

path = Path("docs/reports/p2-playback-seek-replay-2026-12-22-42cbfc98.json")
row = json.loads(path.read_bytes())
md = path.with_suffix(".md").read_text(encoding="utf-8")
assert row["task_sha"] == sys.argv[1] and row["candidate"] == "42cbfc98efec95ec768d0e657dd3e4d2dd8191cb"
assert row["parent"] == "5f6d47028136415a9bcd0da5ca39dbe8f82cac4a" and row["prior_report_sha"] == "0ecb165c1375f7270a72847633d7a0338af9370f"
assert row["bundle_sha256"] == "c37ae1819f6b95d78e852f339ee5f9caff75d6106e33c28cb88da90d96d6ce2e"
assert row["prior_task_sha"] == "f59a96b095c8e952aa0b1107ae179b724bb66b9a" and row["archive_report_sha"] == "3d82b624c58a83b994be010b698f3876e45f0f11"
assert row["job_id"] == path.stem and row["schema"] == 1
assert all(row[k] in md for k in ("candidate", "task_sha", "parent", "bundle_sha256", "prior_report_sha"))
if row["overall"] == "PASS":
    assert row["candidate_tar_sha256"] == "9714295a1a4522d6b2f9ad2056aa471f4a37c540a7f6bd0d22f3773bdd541664"
    assert row["parent_tar_sha256"] == "b4775ee1a542b54126de41649b5353ffe202cf52a635192ef0890b12053cdb8e"
    for label, count in (("PARENT", 16), ("TARGET", 46), ("REGRESSION", 199)):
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
