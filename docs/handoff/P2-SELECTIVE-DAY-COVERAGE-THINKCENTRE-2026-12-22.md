# ThinkCentre · P2 · Полнота суточной записи Selective для T12

Flash, по [отчёту `53302f6d`](https://github.com/1521572-lang/xgw/blob/53302f6d155d8b450d7d75ad7a36334e3e7bf644/docs/reports/p2-selective-fallback-evidence-2026-12-22-914d1a65.md) принят анализ автоматического возврата на синтетических данных. Для T04 нужны полевые свидетельства. Пока нет согласованного окна, проверьте отдельно [анализатор суточного журнала](https://github.com/1521572-lang/xgw/blob/9bbed8171543eea93450debc19a7aa0571e200e2/docs/helpers/selective_day_evidence.py) и [его проверки](https://github.com/1521572-lang/xgw/blob/9bbed8171543eea93450debc19a7aa0571e200e2/tests/test_selective_day_evidence.py). Штатные команды monitor и analyze и файлы поставки остаются без изменений.

Вход нового анализатора — один закрытый от других пользователей файл JSONL от монитора с минутным шагом. Журнал читается в памяти без подключения к сессии. Для оценки полноты приняты границы от 86 400 до 90 000 с, одна подтверждённая ревизия Selective, исходный подтверждённый диапазон CDN и непрерывный учёт бюджета через UTC. Для этого сценария разрыв от двух периодов опроса (120 с) считается потерей покрытия. Отдельно показаны время переходов, неподтверждённое время, контроль истечения CDN, причины fallback и суточные расходы. Сохранение наблюдений при fallback и blocked допустимо. `day_record_complete` относится к полноте записи и не доказывает непрерывную доступность сервиса, воспроизведение или работу обычного VPN.

**В VM только pytest.** Использовать синтетические записи и виртуальные часы из тестов. Реальный монитор, системный таймер, плеер, запросы и рабочие журналы не нужны. Не ждать сутки. Реальный этап `DAY_SELECTIVE=NOT_RUN` остаётся открытым до согласования и успешных полевых проверок короткого просмотра, обычного VPN и возврата после отказа.

На хосте разрешены работа с тестовым клоном, дисками и VM, сверка контрольных сумм и публикация одного обезличенного отчёта. Без sudo, изменения приоритета или класса планирования QEMU. Не обращаться к рабочему XGW, панели, настройкам, трафику, журналам и systemd хоста. Все тесты запускает Flash от обычного пользователя в одноразовой Ubuntu 24.04 VM без сети. Сборку, переустановку, перезапуск, слияние и выпуск не выполнять. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Успешная регрессия не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-selective-day-coverage-2026-12-22-9bbed817` |
| Предыдущий отчёт и ТЗ | `53302f6d155d8b450d7d75ad7a36334e3e7bf644` и `0fcb6b807b691557931ad272b5ff1fedf0b5b5a0` |
| Кандидат и родитель | `9bbed8171543eea93450debc19a7aa0571e200e2` и `914d1a65402b33434448bf882bbbb53b78ee0bd0` |
| Ветка бандла | `refs/heads/codex/selective-day-coverage-20261222` |
| Бандл | `docs/handoff/artifacts/xgw-p2-selective-day-coverage.bundle` |
| SHA-256 бандла | `2b2a3f365adf8ebea14467d51c2a1332e9374bb92ebb160de83b7e873887b637` |
| SHA-256 candidate.tar | `47921662da29ea98f9cbe64c05c2601b9347d550a500c26077f2281bd4bb4766` |
| SHA-256 parent.tar | `4267e4e7b3b465507386f4724ee0312da142aedbffdf2b4da309a492a8479699` |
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
code=9bbed8171543eea93450debc19a7aa0571e200e2
parent=914d1a65402b33434448bf882bbbb53b78ee0bd0
accepted=2c511d828a6972327407b59480b124e3420a3794
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=53302f6d155d8b450d7d75ad7a36334e3e7bf644
ref=refs/heads/codex/selective-day-coverage-20261222
card=docs/handoff/P2-SELECTIVE-DAY-COVERAGE-THINKCENTRE-2026-12-22.md
bundle=docs/handoff/artifacts/xgw-p2-selective-day-coverage.bundle
pin=$(mktemp -d /var/tmp/xgw-day-coverage.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^")" = 0eef6472fc1571655d2f1812b7fa7100617bcb4a
test "$(git rev-parse "$report^^")" = 0fcb6b807b691557931ad272b5ff1fedf0b5b5a0
pair=docs/reports/p2-selective-fallback-evidence-2026-12-22-914d1a65
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" | sha256sum | grep -Fx '4d0245203bb9403951cb59cad387d67a2a737c9eed8c6fee0adb1fc93773341c  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '5817101a158eb1e87e4c2c75798079fb489d64e10a3c62bff7c6053c4bb8656d  -'
git show 0fcb6b807b691557931ad272b5ff1fedf0b5b5a0:docs/handoff/P2-SELECTIVE-FALLBACK-EVIDENCE-THINKCENTRE-2026-12-22.md | sha256sum | grep -Fx '0b81eef5b7fb70f6f6f1936082930f0f0c7c683e73bfcc0d5b6a47b54b88567c  -'
git show 0fcb6b807b691557931ad272b5ff1fedf0b5b5a0:docs/handoff/artifacts/xgw-p2-selective-fallback-evidence.bundle | sha256sum | grep -Fx '5b1b1b0e4f158e20c4713ec708a2fc36948544088da714e70ea0e20815a3f6b4  -'
git merge-base --is-ancestor 3d82b624c58a83b994be010b698f3876e45f0f11 "$report"
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md | sha256sum | grep -Fx '0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c  -'
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.json | sha256sum | grep -Fx '0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 2b2a3f365adf8ebea14467d51c2a1332e9374bb92ebb160de83b7e873887b637 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
diff - "$pin/changed" <<'CHANGED'
docs/helpers/selective_day_evidence.py
tests/test_selective_day_evidence.py
CHANGED
git diff --exit-code "$accepted" "$code" -- src
git show "$code:tests/test_selective_day_evidence.py" | sha256sum | grep -Fx 'be7044350c5d2166cac1da123b20d4c518ec7ed8d6f3f543f94a15a7d68599e3  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/input/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 47921662da29ea98f9cbe64c05c2601b9347d550a500c26077f2281bd4bb4766 candidate.tar >"$pin/input/sources.sha256"
printf '%s  %s\n' 4267e4e7b3b465507386f4724ee0312da142aedbffdf2b4da309a492a8479699 parent.tar >>"$pin/input/sources.sha256"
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

По `TREE.json` ожидаются `ok=true`, 710/710 входов и пустые added/removed/changed относительно `2c511d82`. История 0/16 от принятого архива и 0/41 от `30bff0ad`. При изменении голов отметьте `TARGET_HEADS=CHANGED` и продолжите на закреплённых SHA. До создания диска сверьте `sources.sha256`, наличие `shutdown.py` и контрольные суммы из каталога кеша. Сохраните первый результат каждого этапа.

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
printf '%s  %s\n' 47921662da29ea98f9cbe64c05c2601b9347d550a500c26077f2281bd4bb4766 "$XGW_INPUT_DIR/candidate.tar" \
    4267e4e7b3b465507386f4724ee0312da142aedbffdf2b4da309a492a8479699 "$XGW_INPUT_DIR/parent.tar" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-day-coverage.XXXXXXXX)
mkdir -m 700 -- "$work/parent"
tar -xf "$XGW_INPUT_DIR/parent.tar" -C "$work/parent"
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
sha256sum --strict -c - <<'FILES'
7da7475b009f4dc6452271cf6f3da44e1bdc390c40106b2effe49215598685aa  docs/helpers/selective_day_evidence.py
be7044350c5d2166cac1da123b20d4c518ec7ed8d6f3f543f94a15a7d68599e3  tests/test_selective_day_evidence.py
FILES
(cd "$work/parent" && sha256sum --strict -c - <<'FILES'
f3f9ea626c808739b1a6445aec27fe21bcf0d1460b218d8b10a147220142d8c7  src/xgw/desync/client.py
1e63d3291ed43b0974730522d292b5483da2b3ae9be5de218eafa918224b0f2b  src/xgw/desync/monitor_budget.py
FILES
)
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
target=tests/test_selective_day_evidence.py
test ! -e "$work/parent/$target"
install -m 0400 -- "$target" "$work/parent/$target"
cmp -- "$target" "$work/parent/$target"
~~~

## C. Длительность и достоверное покрытие

В PARENT добавляется только новый модуль тестов. В 26 журналах штатный анализ показывает одновременно 86 400 с и одну пару отметок сброса бюджета. Это проверка смысла двух полей. На тех же входах кандидат должен указать причину неполноты записи. После первого результата продолжайте независимые группы. Без автоматических повторов.

~~~bash
set -euo pipefail
run_day_checks() {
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
run_day_checks PARENT "$work/parent" "$target" \
    -k test_elapsed_and_reset_pair_alone
run_day_checks TARGET "$work/src" "$target"
run_day_checks REGRESSION "$work/src" \
    tests/test_desync_monitor_budget.py tests/test_desync_monitor_expiry.py \
    tests/test_desync_monitor_policy.py tests/test_desync_monitor_queue.py \
    tests/test_desync_monitor_recovery.py \
    tests/test_zapret2_panel.py::test_monitor_tracks_cdn_expiry_from_panel_without_leaking_probe \
    tests/test_zapret2_panel.py::test_monitor_ignores_missing_or_malformed_cdn_deadline \
    tests/test_zapret2_panel.py::test_monitor_records_a_selected_recovery_without_a_cdn_deadline \
    tests/test_zapret2_panel.py::test_monitor_waits_for_daemon_to_confirm_new_policy \
    tests/test_zapret2_panel.py::test_selective_monitor_admission_fails_before_creating_journal \
    tests/test_zapret2_panel.py::test_selective_monitor_starts_from_panel_range_and_records_later_fallback \
    tests/test_desync_jobs.py::test_job_and_monitor_keep_only_the_cdn_range_proof \
    tests/test_desync_jobs.py::test_monitor_whitelist_excludes_private_payload \
    tests/test_desync_jobs.py::test_monitor_keeps_only_sanitized_tls_wait \
    tests/test_desync_jobs.py::test_monitor_analysis_preserves_gaps_and_does_not_claim_playback \
    tests/test_desync_jobs.py::test_monitor_separates_policy_from_state_and_reads_legacy_journals \
    tests/test_desync_jobs.py::test_monitor_counts_distinct_probe_attempts_and_bounded_fallback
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
assert groups == {"test_elapsed_and_reset_pair_alone": 26}, groups
assert len(parent) == 26 and parent < target and len(target) == 76
assert Counter(name.split("[", 1)[0] for _, name in target - parent) == {
    "test_partial_day_rejected": 26,
    "test_real_monitor_format_with_virtual_day": 2,
    "test_expiry_is_independent_of_coverage": 4,
    "test_window_edges": 5,
    "test_unusable_journal": 13,
}
def cases(rows, prefix):
    return {name.split("[", 1)[1] for _, name in rows if name.startswith(prefix + "[")}
assert cases(parent, "test_elapsed_and_reset_pair_alone") == cases(
    target, "test_partial_day_rejected")
modules = Counter(cls.split(".")[-1] for cls, _ in regression)
assert len(regression) == 168 and modules == {
    "test_desync_monitor_budget": 23, "test_desync_monitor_expiry": 26,
    "test_desync_monitor_policy": 12, "test_desync_monitor_queue": 43,
    "test_desync_monitor_recovery": 36, "test_zapret2_panel": 22, "test_desync_jobs": 6,
}, modules
print(f"AUDIT=PASS ELAPSED_ONLY={len(parent)} TARGET={len(target)} REGRESSION={len(regression)}")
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
| PARENT | RC=0, 26/26, ещё 50 исключено по `-k`. |
| TARGET | RC=0, 76/76. 26 исходных примеров и 26 отказов зачёта, два журнала штатного формата на виртуальных часах, четыре сценария истечения CDN, пять проверок границ и 13 проверок файлов. |
| REGRESSION | RC=0, 168/168 по семи модулям. Перечислите количества по каждому. |
| AUDIT | RC=0. В JUnit совпадают идентификаторы всех 26 пар. Ноль отказов pytest, ошибок и пропусков. |

Укажите отдельно исходы для `selective/off` и `selective/auto`. В каждом виртуальном дне ожидается 1 441 отсчёт и одна подтверждённая смена UTC. Состояния занимают 86 100 с active, 60 с fallback, 60 с blocked, ещё 180 с относятся к переходам. Ожидается 0 неподтверждённых секунд. Проверьте неполные записи при разрывах 120 и 600 с, смене ревизии, ошибке API, возврате часов или счётчика назад, несогласованном бюджете и оборванной последней строке. Отдельно укажите различие между наблюдаемым истечением CDN и реакцией демона, сохранность входных байтов, отсутствие секретов в результате и отсутствие обращений к панели.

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

При любом исходе опубликуйте в `docs/thinkcentre-updates` одну обезличенную пару `docs/reports/p2-selective-day-coverage-2026-12-22-9bbed817.json` и `docs/reports/p2-selective-day-coverage-2026-12-22-9bbed817.md` одним коммитом. Сохраните [структуру JSON](https://github.com/1521572-lang/xgw/blob/53302f6d155d8b450d7d75ad7a36334e3e7bf644/docs/reports/p2-selective-fallback-evidence-2026-12-22-914d1a65.json) с `schema=1`. Для общего PASS нужны PIN, TREE, успешная изоляция, подтверждение 26 примеров на родителе, TARGET, REGRESSION, AUDIT, CLEANUP и SHUTDOWN. Недоступные входы при отсутствии ошибок дают BLOCKED.

Укажите `job_id=p2-selective-day-coverage-2026-12-22-9bbed817`, `candidate`, `parent`, `task_sha` коммита этой карточки и бандла, `bundle_sha256`, `candidate_tar_sha256`, `parent_tar_sha256`, `prior_report_sha=53302f6d155d8b450d7d75ad7a36334e3e7bf644`, `prior_task_sha=0fcb6b807b691557931ad272b5ff1fedf0b5b5a0`, `archive_report_sha=3d82b624c58a83b994be010b698f3876e45f0f11`, `status`, `overall`, модель и версию обвязки. В `outcomes` и `phases` отразите фактические коды и длительности PIN, TREE, TARGET_HEADS, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, PARENT, TARGET, REGRESSION, AUDIT, CLEANUP, SHUTDOWN. Для трёх групп pytest укажите `total`, `passed`, `failed`, `errors` и `skipped`. Для всех трёх групп ожидается `rc=0`. Недоступные данные обозначьте null. Для HOST_SUDO, PRIORITY_CHANGE, UNIT_QT_RERUN, HOST_READY, HOST_RELOAD, LIVE_MEDIA и APPLY ожидается SKIPPED. Отдельно укажите `DAY_SELECTIVE=NOT_RUN`.

В Markdown включите полные SHA задания, кандидата, родителя и отчётов, SHA-256 бандла, candidate.tar, parent.tar, образа, кеша, JUnit, журналов групп, AUDIT и последовательного журнала. Не публикуйте пути, URL с параметрами, IP, настройки, журналы или сырые XML. Уберите только временные материалы своего задания. План и следующее ТЗ обновит разработчик.

Для нового отчёта запишите `started_at_utc`, `qemu_exit_at_utc` и `finished_at_utc` с хоста в формате `YYYY-MM-DDTHH:MM:SSZ`. После выхода QEMU и завершения всех проверок, перед коммитом в корне клона проверьте новую пару. При отсутствии запуска VM значение `qemu_exit_at_utc` равно null. Исправляйте ошибки переноса, не меняйте фактические результаты.

~~~bash
/usr/bin/python3 -I -B - "$task" <<'PY'
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

path = Path("docs/reports/p2-selective-day-coverage-2026-12-22-9bbed817.json")
row = json.loads(path.read_bytes())
md = path.with_suffix(".md").read_text(encoding="utf-8")
assert row["task_sha"] == sys.argv[1] and row["candidate"] == "9bbed8171543eea93450debc19a7aa0571e200e2"
assert row["parent"] == "914d1a65402b33434448bf882bbbb53b78ee0bd0" and row["prior_report_sha"] == "53302f6d155d8b450d7d75ad7a36334e3e7bf644"
assert row["bundle_sha256"] == "2b2a3f365adf8ebea14467d51c2a1332e9374bb92ebb160de83b7e873887b637"
assert row["prior_task_sha"] == "0fcb6b807b691557931ad272b5ff1fedf0b5b5a0" and row["archive_report_sha"] == "3d82b624c58a83b994be010b698f3876e45f0f11"
assert row["job_id"] == path.stem and row["schema"] == 1
assert all(row[k] in md for k in ("candidate", "task_sha", "parent", "bundle_sha256", "prior_report_sha"))
if row["overall"] == "PASS":
    assert row["candidate_tar_sha256"] == "47921662da29ea98f9cbe64c05c2601b9347d550a500c26077f2281bd4bb4766"
    assert row["parent_tar_sha256"] == "4267e4e7b3b465507386f4724ee0312da142aedbffdf2b4da309a492a8479699"
    for label, count in (("PARENT", 26), ("TARGET", 76), ("REGRESSION", 168)):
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
