# ThinkCentre · P2 · Причина неполного ответа GET /api/state · R2

Flash, в [первом прогоне](https://github.com/1521572-lang/xgw/blob/f348c36f8c26de28df8d9d4d79aa147f0b22f0e7/docs/reports/2026-12-21T0735Z_p2-panel-state-profile.md) у DELETE с писателем во втором порядке combined получил один неполный HTTP 200 и 127 успешных чтений метаданных из 128. Сравнение недействительно. В `08e21c88` метод sample выдавал только ok, mismatch или http_error. Счётчики SQLite не попадали в классификацию ответа. Установить причину по опубликованным агрегатам пока нельзя.

Проверьте новую привязку каждого ответа к попытке чтения по номеру локального запроса. Она работает только в стенде, не меняет тело ответа и таймаут SQLite. Прогрев теперь отделяется по номеру запроса, включая неудачные попытки. В STATE писатель обновляет только служебный ключ `_xgw_panel_profile`. Изменение pin и бюджета проверяется в STATE_RESTORE. Проведите один новый замер с прежней нагрузкой и прежним строгим критерием. Реальную блокировку в контрольной базе DELETE создавать только в отдельном STATE_LOCK после чтения событий и до запроса метаданных. Помощник выполняет это автоматически.

**Граница работы.** Одноразовая Ubuntu 24.04 VM без сети. На хосте только тестовый клон, хеши, диски VM, QEMU со штатным приоритетом и публикация отчёта. Никаких sudo на хосте, смены приоритета, операций systemd хоста, обращений к рабочим файлам, панели, трафику, резервной копии отката. Не снимать новую копию БД. Не менять журнал рабочей БД, не устанавливать, не сливать и не пересобирать архив. Нарушение границы исключает общий PASS.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-state-profile-r2-2026-12-21-f1673499` |
| Предыдущий отчёт | `f348c36f8c26de28df8d9d4d79aa147f0b22f0e7` |
| Предыдущее ТЗ | `77865fafe14e19a69fdbc0a9c7a904b8a5d9af08` |
| Кандидат | `f167349983651270dae132b32a0fbebcca9b1038` |
| Родитель и предок бандла | `08e21c887e5bfd5de702e55cd6c8f76fd6bd414f` |
| Ветка бандла | `refs/heads/codex/panel-state-read-evidence-20261221` |
| Бандл | `docs/handoff/artifacts/xgw-p2-panel-state-profile-r2.bundle` |
| SHA-256 бандла | `7e38b3ea9a46d65066cb5e7cb8fc95584124cde5126e6d51c34e88b4521ac9c9` |
| SHA-256 candidate.tar | `7201fa61816483785a1ab5e81385e3cd9af4e0afc0124f2ddda3300e12d31be6` |
| main и integration/proton-ui-20261211 | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Ревизия принятого архива и отчёт | `6911124241835b31c2b8ce22f156f4b217a1a977` и `3836f8903b8ca4da3cfe6215b46a39488f50fc0c` |
| SHA-256 принятого архива обновления | `128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452` |
| SHA-256 qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 кеша Qt | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` |
| SHA-256 записи кеша и инвентаря | `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` и `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| Предыдущий профиль SQLite | `0089702237581fef4eb157ac681d05a9462824fd` |

## A. Закрепление и сравнение поставки

В полном тестовом клоне задайте `TASK_SHA` коммита этой карточки и бандла, абсолютные `XGW_NOBLE_IMAGE` и `XGW_QT_CACHE` из первого профиля. Работайте в новом оверлее. Сверьте образ и все входы до и после.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "${XGW_NOBLE_IMAGE:?}" = /* ]]
test "$(git rev-parse --is-shallow-repository)" = false
code=f167349983651270dae132b32a0fbebcca9b1038
parent=08e21c887e5bfd5de702e55cd6c8f76fd6bd414f
accepted=6911124241835b31c2b8ce22f156f4b217a1a977
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=f348c36f8c26de28df8d9d4d79aa147f0b22f0e7
ref=refs/heads/codex/panel-state-read-evidence-20261221
card=docs/handoff/P2-PANEL-STATE-PROFILE-R2-THINKCENTRE-2026-12-21.md
bundle=docs/handoff/artifacts/xgw-p2-panel-state-profile-r2.bundle
pin=$(mktemp -d /var/tmp/xgw-panel-state.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
git merge-base --is-ancestor 77865fafe14e19a69fdbc0a9c7a904b8a5d9af08 "$report"
git merge-base --is-ancestor "$report" "$task"
git merge-base --is-ancestor 3836f8903b8ca4da3cfe6215b46a39488f50fc0c "$task"
test "$(git log -1 --format=%H "$task" -- docs/reports/2026-12-21T0735Z_p2-panel-state-profile.md)" = "$report"
git show 77865fafe14e19a69fdbc0a9c7a904b8a5d9af08:docs/handoff/artifacts/xgw-p2-panel-state-profile.bundle | sha256sum | grep -Fx 'cb7be331a1cfc428d43faf6df77f7d9db21f4c34e12a62437064c37188351e57  -'
git merge-base --is-ancestor 0089702237581fef4eb157ac681d05a9462824fd "$task"
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 7e38b3ea9a46d65066cb5e7cb8fc95584124cde5126e6d51c34e88b4521ac9c9 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
printf '%s\n' docs/helpers/panel_state_profile.py tests/test_panel_state_profile.py | diff - "$pin/changed"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 7201fa61816483785a1ab5e81385e3cd9af4e0afc0124f2ddda3300e12d31be6 candidate.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
git ls-remote --heads origin refs/heads/main refs/heads/integration/proton-ui-20261211 \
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

В `TREE.json` ожидаются `ok=true`, 710/710 входов, пустые added/removed/changed **относительно `69111242`**, расхождения 0/6 для принятого архива и 0/11 для общей вершины обеих веток. Сравнение состава с v0.2.0 уже показало девять изменений. Запишите фактические головы обеих веток и при расхождении отметьте `TARGET_HEADS=CHANGED`. Остальные независимые фазы выполните на закреплённых SHA. При нарушении PIN или изоляции не запускайте код.

## B. Проверка причин неполного ответа в госте

Загрузите `$pin/guest/trial.qcow2` с `-nic none` и последовательным журналом с начала загрузки. Передайте `$pin/input` через отдельный диск `readonly=on`, монтирование `ro,noatime`. Задайте в госте `XGW_INPUT_DIR` и `TEST_PY` из принятого окружения. Запускать обычным пользователем.

Если сохранился исходный лог STATE из первого прогона, передайте его отдельно только для чтения. Задайте абсолютный `XGW_R1_LOG` в госте. Сверьте его хеш до и после. Если такого файла нет, оставьте переменную пустой. Не запускайте старый профиль заново. По старой строке нужны именно `meta_busy` и `meta_errors`, а также `meta_reads`, `warmup_failures`, `outcomes` и число коммитов. Старые `outcomes.busy` и `outcomes.sqlite_error` сами по себе ничего не доказывают.

Можно передать только уже подготовленную переносимую частную копию `state.snapshot` в формате DELETE с отдельной строкой `<sha256>  state.snapshot` в `snapshot.sha256` на другом диске `readonly=on`. Если она доступна, задайте `XGW_SNAPSHOT_DIR` внутри гостя. При отсутствии оставьте переменную пустой и запишите `SNAPSHOT_PROFILE=NOT_AVAILABLE`. Код на временной копии подставляет тестовые события, закрепление, бюджет и диагностику. Входные диски неизменяемы. Файл копии, её хеш и журналы в Git не добавлять.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" = 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf '%s  %s\n' 7201fa61816483785a1ab5e81385e3cd9af4e0afc0124f2ddda3300e12d31be6 "$XGW_INPUT_DIR/candidate.tar" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-state.XXXXXXXX)
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"

run_panel_phase() {
    local label=$1 rc=0
    shift
    env -i HOME="$work/home" TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" \
        XGW_ROOT="$work/root-$label" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        timeout -k 10s 30m "$TEST_PY" -B -P -u -m "$@" >"$work/$label.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$label" "$rc" | tee -a "$work/rc.log"
}
pt=(pytest -o addopts= -p no:cacheprovider -q --tb=short)
run_panel_phase TARGET "${pt[@]}" --junitxml="$work/TARGET.xml" tests/test_panel_state_profile.py
run_panel_phase STATE docs.helpers.panel_state_profile --synthetic --requests 128 --workers 6
run_panel_phase CONTRACT "${pt[@]}" --junitxml="$work/CONTRACT.xml" \
    tests/test_panel.py::test_state_reads_pin_and_probe_budget_once_per_request \
    tests/test_panel.py::test_state_keeps_missing_meta_distinct_from_a_sqlite_failure \
    tests/test_panel.py::test_state_validates_both_meta_fields_independently \
    tests/test_panel.py::test_zapret2_budget_matches_in_both_authenticated_views \
    tests/test_panel.py::test_state_keeps_database_events_when_snapshot_events_are_damaged \
    tests/test_store.py::test_set_meta_rolls_back_after_blocked_commit
if [[ -n "${XGW_R1_LOG:-}" ]]; then
    [[ "$XGW_R1_LOG" = /* && -f "$XGW_R1_LOG" && ! -L "$XGW_R1_LOG" ]]
    [[ "$(findmnt -n -o OPTIONS --target "$XGW_R1_LOG")" =~ (^|,)ro(,|$) ]]
    sha256sum "$XGW_R1_LOG" >"$work/r1.sha256"
    old_rc=0
    "$TEST_PY" -I -B - "$XGW_R1_LOG" >"$work/R1.json" <<'PY' || old_rc=$?
import json, sys
with open(sys.argv[1], encoding="utf-8") as f:
    rows = [json.loads(s[14:]) for s in f if s.startswith("STATE_PROFILE ")]
if len(rows) != 16:
    raise SystemExit(2)
row, = [r for r in rows if r["source"] == "synthetic" and r["journal"] == "delete"
        and r["writer"] is True and r["batch"] == 2 and r["reader"] == "combined"]
keys = ("meta_reads", "meta_busy", "meta_errors", "warmup_failures", "writer_commits")
summary = {k: row[k] for k in keys}
for key in ("ok", "mismatch", "busy", "sqlite_error", "http_error"):
    summary[key] = row["outcomes"][key]
if not all(type(n) is int and n >= 0 for n in summary.values()):
    raise SystemExit(2)
if (row["requests"], row["workers"], row["ok"], summary["ok"], summary["mismatch"],
        summary["meta_reads"], summary["writer_commits"]) != (128, 6, False, 127, 1, 127, 83):
    raise SystemExit(2)
print(json.dumps(summary))
PY
    sha256sum --strict -c "$work/r1.sha256"
    printf 'R1 RC=%s\n' "$old_rc" | tee -a "$work/rc.log"
else
    printf 'R1=NOT_AVAILABLE\n' | tee -a "$work/rc.log"
fi
if [[ -n "${XGW_SNAPSHOT_DIR:-}" ]]; then
    [[ "$XGW_SNAPSHOT_DIR" = /* ]]
    [[ "$(findmnt -n -o OPTIONS --target "$XGW_SNAPSHOT_DIR")" =~ (^|,)ro(,|$) ]]
    verify_panel_input() (
        cd "$XGW_SNAPSHOT_DIR"
        [[ ! -L state.snapshot && -f state.snapshot && ! -L snapshot.sha256 ]]
        [[ "$(cat snapshot.sha256)" =~ ^[0-9a-f]{64}[[:space:]][[:space:]]state\.snapshot$ ]]
        sha256sum --strict -c -- snapshot.sha256
    )
    verify_panel_input
    run_panel_phase SNAPSHOT_PROFILE docs.helpers.panel_state_profile \
        --snapshot "$XGW_SNAPSHOT_DIR/state.snapshot" --requests 128 --workers 6
    verify_panel_input
else
    printf 'SNAPSHOT_PROFILE=NOT_AVAILABLE\n' | tee -a "$work/rc.log"
fi
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
sha256sum "$work"/*.xml
~~~

Проверить каждый код в `rc.log`. Продолжение после ошибки нужно для независимых фаз. Код последней команды не заменяет результат проверки. Если есть уже установленный Ruff, проверьте два изменённых файла через `ruff check --no-cache`. При его отсутствии напишите `LINT=NOT_AVAILABLE`, ничего не скачивайте.

| Фаза | Критерий |
| --- | --- |
| R1 | Если есть лог, зафиксируйте агрегаты из R1.json. При несовпадении исходной строки отметьте R1=UNVERIFIED. Недоступность лога не блокирует новый замер. Отдельного кода SQLite или перечня полей у R1 нет. |
| TARGET | 33/33. Помимо прежних проверок нужны раздельные исходы занятой и неисправной БД, прогрев с неудачной попыткой, ошибка на конкретном параллельном запросе, пропуск или дублирование чтения, расхождения диагностики, событий и pin. |
| STATE_LOCK | Две отдельные строки, combined и reused для DELETE. Ответы по порядку ok, busy, ok. Во втором HTTP 200 диагностированы только pin и budget. Требуются одна попытка, первичный код SQLite 5 или 6, длительность, неполных ответов ровно один. Для reused после ошибки opened=2, hits=1, idle=leased=0. Время и результаты этих контролей исключены из сравнения. |
| STATE | RC=0, 16 строк STATE_PROFILE с `ok=true`, 2 STATE_LOCK, 2 STATE_RESTORE и 4 STATE_COMPARE. У каждого замера своя рабочая копия. Каталог из 128 тестовых записей, пять участников, 3 200 событий истории плюс маркер, чтение последних 30. Это модель нагрузки панели. Список FreePool загружается другим маршрутом. |
| STATE_RESTORE | DELETE и WAL, для каждого семь true. Без cookie ответ 401 до чтения метаданных. На прогретом соединении записать переносимую копию, увидеть новые значения после фиксации, закрыть все соединения, завершить журнал через SQLite, восстановить базу в DELETE и увидеть прежние значения в новом экземпляре панели. |
| STATE_PROFILE | Четыре прогрева вне замера. В каждой строке 128/128 полных HTTP 200 и 128 чтений метаданных. Нет warmup_failures, ошибок, busy, mismatch, роста FD. Для reused сумма opened и hits равна 132, hits ≥ 4, idle_peak ≤ 4, leased и idle после завершения равны 0. С писателем больше одного коммита, без писателя 0. |
| STATE_COMPARE | В каждой паре одинаковы журнал, нагрузка, источник и параллельность. Сначала combined, reused, затем reused, combined. В `http_delta_us` первая и вторая пары показывают разность reused минус combined для медианы и p95. `both_lower` только при снижении обеих величин в обоих порядках. `inconclusive` допустим для стенда. `invalid` означает отказ. |
| Доказательства | Каждая строка имеет warmup_evidence для 4 запросов и evidence для 128. В каждой группе сумма пяти meta равна requests. Для успеха нужны все meta.ok, пустые failures, fields и sqlite_codes, incomplete_200=0. При отказе указать фазу, номер запроса, outcome, meta, attempts, sqlite_code, meta_us и фиксированные имена полей. Код SQLite может отсутствовать, не угадывать его. |
| CONTRACT | 7/7 штатных проверок выбора сервера, бюджета, событий и отката записи. Ранее принятые REUSE, LEGACY и 377 регрессий целиком не повторять. Общий модуль парного профиля не изменился. |
| SNAPSHOT_PROFILE | При наличии копии те же критерии, что у STATE, отдельно от синтетики. Если она отсутствует, статус NOT_AVAILABLE не блокирует приёмку стенда. |

В R2 `outcomes.busy` и `outcomes.sqlite_error` обозначают подтверждённую ошибку запроса метаданных даже при HTTP 200. `mismatch` означает расхождение без такой классификации. `incomplete_200` отдельно считает все разобранные ответы с неполным либо неверным содержимым. Эти показатели пересекаются. `meta_busy` и `meta_errors` исторически включают прогрев. Сопоставьте их с суммой двух групп. В рабочей нагрузке даже один busy, ошибка или неполный ответ оставляют строку неуспешной, сравнение invalid и STATE=FAIL. Контрольная блокировка не объясняет задним числом конкретный отказ R1.

Раздельно для DELETE и WAL, с писателем и без него, приведите медиану и p95 `http_ok` и `meta_latency`, обе разности HTTP, число коммитов и p95 писателя. HTTP включает получение всего тела, разбор JSON клиентом идёт после отметки времени. `meta_latency` охватывает только запрос двух полей. Отдельно укажите эффект в DELETE с писателем. Изменение знака, ухудшение p95 писателя или отсутствие сравнения на характерной копии не дают оснований внедрять пул. Даже `both_lower` в синтетике не означает согласования внедрения. Восстановление проверяется при остановленной тестовой панели.

## C. Завершение и отчёт

Сохраните JUnit, логи и код каждой фазы. До и после выключения сверьте входы. Из гостя один раз выполните `sudo -n systemctl poweroff`, дождитесь завершения QEMU до 480 секунд. На хосте подставьте фактические `QEMU_RC` и `XGW_SERIAL_LOG` после остановки VM.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin/guest/trial.qcow2" 2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
shutdown_rc=0
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json" || shutdown_rc=$?
sha256sum --strict -c "$pin/accepted-image.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
(cd "$XGW_QT_CACHE" && sha256sum --strict -c "$pin/cache.sha256")
printf 'SHUTDOWN RC=%s\n' "$shutdown_rc"
~~~

После остановки и сверки всех входов сохраните локально логи и JUnit. Удалите созданные временные диски и каталог подготовки. При любом результате опубликуйте один обезличенный `docs/reports/<UTC>_p2-panel-state-profile-r2.md` в `docs/thinkcentre-updates`. Запишите SHA отчёта R1, предыдущего и текущего ТЗ, кандидата, родителя и ветку. Укажите SHA-256 бандла, tar, образа, кеша и обоих JUnit, версии, длительность и коды всех фаз, PIN, TARGET_HEADS, TREE, IMAGE, PACKAGES, OFFLINE_GUEST, R1, TARGET, CONTRACT, STATE, STATE_LOCK, STATE_RESTORE, STATE_COMPARE, SNAPSHOT_PROFILE, LINT, CLEANUP, SHUTDOWN. Запишите SHA-256 нового журнала STATE, сохраните его локально. Зафиксируйте фактические HOST_SUDO, PRIORITY_CHANGE, HOST_RELOAD и APPLY, ожидаются SKIPPED. Не публикуйте cookie, токены, адреса, тела ответов, локальные пути, данные копии и сырые логи. Не повторяйте неуспешный этап до получения желаемого результата. При блокировке укажите причину и доступные свидетельства.
