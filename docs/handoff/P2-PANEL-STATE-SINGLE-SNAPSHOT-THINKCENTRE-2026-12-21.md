# ThinkCentre · P2 · Единый снимок SQLite для GET /api/state

Flash, по [отчёту R2](https://github.com/1521572-lang/xgw/blob/e4b3c7d62a8ef7a41c2ab744e21c9e706688015a/docs/reports/2026-12-21T0810Z_p2-panel-state-profile-r2.md) в DELETE с писателем запрос № 72 вернул HTTP 200 без закрепления и бюджета. После чтения событий и диагностики панель открывала новое соединение и получила `SQLITE_BUSY` на этапе чтения двух полей. Код 5 и перечень полей подтверждены для R2. У R1 есть только общий счётчик `meta_busy=1` для BUSY и LOCKED.

Проверьте исправление в `75e1cafc`. Теперь запрос метаданных использует ту же транзакцию только для чтения, что события и последняя диагностика. Разбор закрепления и бюджета происходит после закрытия соединения. При недоступной БД значение бюджета остаётся неизвестным. Нет кэша, повторных попыток, изменения таймаута или режима журнала. Проверяем согласованность полей и отсутствие неполных ответов при прежней нагрузке. Новый код поставки требует отдельной приёмки. Не подменять им принятый архив `12868960…`.

**Граница работы.** Одноразовая Ubuntu 24.04 VM без сети. На хосте только тестовый клон, хеши, диски VM, QEMU со штатным приоритетом и публикация отчёта. Никаких sudo на хосте, смены приоритета, операций systemd хоста, обращений к рабочим файлам, панели, трафику, резервной копии отката. Не снимать новую копию БД. Не менять журнал рабочей БД, не устанавливать, не сливать и не пересобирать архив. Нарушение границы исключает общий PASS.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-state-single-snapshot-2026-12-21-75e1cafc` |
| Предыдущий отчёт | `e4b3c7d62a8ef7a41c2ab744e21c9e706688015a` |
| Предыдущее ТЗ | `2b3f82394a54f1a107b3792274403e3633602944` |
| Кандидат | `75e1cafc06902033b6fc6adad28c3c82676d4881` |
| Родитель и предок бандла | `f167349983651270dae132b32a0fbebcca9b1038` |
| Ветка бандла | `refs/heads/codex/panel-state-single-snapshot-20261221` |
| Бандл | `docs/handoff/artifacts/xgw-p2-panel-state-single-snapshot.bundle` |
| SHA-256 бандла | `a7ebd3179f67974317a269f6aace3a8222c907ff17ad049d08337e8e35e4b74f` |
| SHA-256 candidate.tar | `0bd64dc03d14c9199a8539d87a2125e688cfa7db2fb7fbf8abc5a95217e623e0` |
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
code=75e1cafc06902033b6fc6adad28c3c82676d4881
parent=f167349983651270dae132b32a0fbebcca9b1038
accepted=6911124241835b31c2b8ce22f156f4b217a1a977
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=e4b3c7d62a8ef7a41c2ab744e21c9e706688015a
ref=refs/heads/codex/panel-state-single-snapshot-20261221
card=docs/handoff/P2-PANEL-STATE-SINGLE-SNAPSHOT-THINKCENTRE-2026-12-21.md
bundle=docs/handoff/artifacts/xgw-p2-panel-state-single-snapshot.bundle
pin=$(mktemp -d /var/tmp/xgw-panel-state.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
git merge-base --is-ancestor 2b3f82394a54f1a107b3792274403e3633602944 "$report"
git merge-base --is-ancestor "$report" "$task"
git merge-base --is-ancestor 3836f8903b8ca4da3cfe6215b46a39488f50fc0c "$task"
test "$(git log -1 --format=%H "$task" -- docs/reports/2026-12-21T0810Z_p2-panel-state-profile-r2.md)" = "$report"
git show 2b3f82394a54f1a107b3792274403e3633602944:docs/handoff/artifacts/xgw-p2-panel-state-profile-r2.bundle | sha256sum | grep -Fx '7e38b3ea9a46d65066cb5e7cb8fc95584124cde5126e6d51c34e88b4521ac9c9  -'
git show "$report:docs/reports/2026-12-21T0810Z_p2-panel-state-profile-r2.md" | sha256sum | grep -Fx 'baeced650493221565720f2d6bca8ead57004dff3b2d112641e7201976e4f6c9  -'

git merge-base --is-ancestor 0089702237581fef4eb157ac681d05a9462824fd "$task"
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' a7ebd3179f67974317a269f6aace3a8222c907ff17ad049d08337e8e35e4b74f "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
printf '%s\n' docs/helpers/panel_state_profile.py src/xgw/watch/panel.py \
    src/xgw/watch/panel_netcheck.py tests/test_panel.py tests/test_panel_state_profile.py | diff - "$pin/changed"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 0bd64dc03d14c9199a8539d87a2125e688cfa7db2fb7fbf8abc5a95217e623e0 candidate.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
git ls-remote --heads origin refs/heads/main refs/heads/integration/proton-ui-20261211 \
    | tee "$pin/target-heads.txt"
tar -xOf "$pin/input/candidate.tar" docs/helpers/release_integration_preflight.py >"$pin/tree.py"
tree_rc=0
/usr/bin/python3 -I -B "$pin/tree.py" --repo "$(git rev-parse --show-toplevel)" \
    --accepted "$accepted" --candidate "$code" --target "$target" \
    >"$pin/TREE.json" || tree_rc=$?
printf 'PIN=PASS TREE_RC=%s\n' "$tree_rc"
test "$tree_rc" = 2
/usr/bin/python3 -I -B - "$pin/TREE.json" "$accepted" "$code" "$target" <<'PY'
import json
import sys
path, accepted, code, target = sys.argv[1:]
with open(path, encoding="utf-8") as source:
    tree = json.load(source)
assert tree["ok"] is False and tree["accepted"] == accepted and tree["candidate"] == code
assert tree["accepted_history"] == {"target": accepted, "target_only": 0, "candidate_only": 7}
assert tree["targets"] == [{"target": target, "target_only": 0, "candidate_only": 12}]
assert tree["release_inputs"] == {
    "accepted_count": 710, "candidate_count": 710, "added": [], "removed": [],
    "changed": ["src/xgw/watch/panel.py", "src/xgw/watch/panel_netcheck.py"],
}
print("TREE=EXPECTED_DELTA")
PY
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

В `TREE.json` преднамеренно ожидаются `ok=false` и RC=2 относительно `69111242`. Только при точном совпадении двух изменённых файлов и истории запишите `TREE=EXPECTED_DELTA`. Другой состав, сбой PIN или нарушение изоляции блокируют запуск. Запишите фактические головы обеих веток и при расхождении отметьте `TARGET_HEADS=CHANGED`. Для сравнения используйте закреплённые SHA.

## B. Проверка целостности и нагрузки в госте

Загрузите `$pin/guest/trial.qcow2` с `-nic none` и последовательным журналом с начала загрузки. Передайте `$pin/input` через отдельный диск `readonly=on`, монтирование `ro,noatime`. Задайте в госте `XGW_INPUT_DIR` и `TEST_PY` из принятого окружения. Запускать обычным пользователем.

В обоих предыдущих отчётах указан один и тот же `boot_id` гостя. По уже сохранённым первичным журналам R1 и R2 сверьте значения, если они записаны. Отметьте `BOOT_HISTORY=MATCH`, `CORRECTED` с исправленными данными или `NOT_AVAILABLE`. Сходство само по себе не доказывает повторное использование гостя. Старые прогоны не повторять. Для этой VM зафиксируйте фактический `boot_id` при старте и перед выключением, UTC и SHA-256 нового последовательного журнала. Снимите значение именно в госте.

Можно передать только уже подготовленную переносимую частную копию `state.snapshot` в формате DELETE с отдельной строкой `<sha256>  state.snapshot` в `snapshot.sha256` на другом диске `readonly=on`. Если она доступна, задайте `XGW_SNAPSHOT_DIR` внутри гостя. При отсутствии оставьте переменную пустой и запишите `SNAPSHOT_PROFILE=NOT_AVAILABLE`. Код на временной копии подставляет тестовые события, закрепление, бюджет и диагностику. Входные диски неизменяемы. Файл копии, её хеш и журналы в Git не добавлять.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
boot_id=$(cat /proc/sys/kernel/random/boot_id)
printf 'GUEST_BOOT_ID=%s\n' "$boot_id"
date -u
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" = 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf '%s  %s\n' 0bd64dc03d14c9199a8539d87a2125e688cfa7db2fb7fbf8abc5a95217e623e0 "$XGW_INPUT_DIR/candidate.tar" | sha256sum --strict -c -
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
run_panel_phase STATE docs.helpers.panel_state_profile --synthetic --single-snapshot \
    --requests 128 --workers 6
run_panel_phase REGRESSION "${pt[@]}" --junitxml="$work/REGRESSION.xml" \
    tests/test_panel.py tests/test_zapret2_panel.py tests/test_store.py \
    tests/test_hotpath_optimizations.py tests/test_netcheck.py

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
        --snapshot "$XGW_SNAPSHOT_DIR/state.snapshot" --single-snapshot --requests 128 --workers 6
    verify_panel_input
else
    printf 'SNAPSHOT_PROFILE=NOT_AVAILABLE\n' | tee -a "$work/rc.log"
fi
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
test "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)"
date -u
sha256sum "$work"/*.xml "$work/STATE.log"
~~~

Проверить каждый код в `rc.log`. Продолжение после ошибки нужно для независимых фаз. Код последней команды не заменяет результат проверки. Если есть уже установленный Ruff, проверьте пять изменённых файлов через `ruff check --no-cache`. При его отсутствии напишите `LINT=NOT_AVAILABLE`, ничего не скачивайте.

| Фаза | Критерий |
| --- | --- |
| TARGET | 40/40 в test_panel_state_profile.py. Включены оба восстановления, проверка HTTP и ошибки чтения нового пути, а также контроль отказа при единственной плохой строке. |
| REGRESSION | Все проверки без ошибок и пропусков. Ожидается 410 случаев по файлам в порядке запуска, 264 + 86 + 22 + 8 + 30. Итог сверить с JUnit. Отдельно указать оба сценария конкурентной записи и отказ при открытии БД. Проверить чтение пары одним SELECT, отсутствие второго соединения, независимость полей и восстановление после ошибки. |
| CONCURRENT | В `test_state_keeps_one_snapshot_while_writer_commits` проверить оба параметра. В DELETE первая попытка записи завершается ожидаемым BUSY на commit писателя, затем тот же commit успешен. В WAL запись завершается до конца чтения. В обоих случаях первый ответ содержит согласованные старые событие, сервер и бюджет, следующий содержит новые. |
| STATE_LOCK | Две отдельные строки, combined и reused для DELETE. Ответы по порядку ok, busy, ok. Во втором HTTP 200 диагностированы только pin и budget. Требуются одна попытка, первичный код SQLite 5 или 6, длительность, неполных ответов ровно один. Для reused после ошибки opened=2, hits=1, idle=leased=0. Время и результаты этих контролей исключены из сравнения. |
| STATE | RC=0, 16 строк STATE_PROFILE с `ok=true`, 2 STATE_LOCK, 2 STATE_RESTORE и CLEANUP=PASS. Для каждой комбинации DELETE/WAL × писатель да/нет четыре независимых серии, batch 1–4, reader=snapshot. По 128 серверов, пять участников, 3 200 событий истории плюс маркер, чтение последних 30. Для одного читателя STATE_COMPARE не строится. |
| STATE_RESTORE | DELETE и WAL, для каждого семь true. Без cookie ответ 401 до чтения метаданных. После записи видны новые значения. При остановленной панели восстанавливается копия в DELETE, новый экземпляр видит старые значения. |
| STATE_PROFILE | Для каждого замера шесть клиентов, четыре прогрева, затем 128/128 полных HTTP 200 и 128 чтений метаданных. Всего 2 048 измеренных запросов, в том числе 512 в DELETE с писателем. Нет warmup_failures, ошибок, busy, mismatch, роста FD и reuse_stats. С писателем больше одного коммита, без писателя 0. |
| Доказательства | Каждая строка имеет warmup_evidence для 4 запросов и evidence для 128. В каждой группе сумма пяти meta равна requests. Для успеха нужны все meta.ok, пустые failures, fields и sqlite_codes, incomplete_200=0. При отказе указать фазу, номер запроса, outcome, meta, attempts, sqlite_code, meta_us и фиксированные имена полей. Код SQLite может отсутствовать, не угадывать его. |
| SNAPSHOT_PROFILE | При наличии копии те же критерии, что у STATE, отдельно от синтетики. Если она отсутствует, статус NOT_AVAILABLE не блокирует приёмку стенда. |

Условия приёмки остаются строгими. Одна ошибка, неполное тело, пропуск или повторное чтение в нагрузке или прогреве означают отказ. При сбое открытия общего снимка возможны `attempts=0` и `meta=missing`. Отметьте поля событий и диагностики, не присваивайте этому случаю код SQLite без доказательств. В STATE_LOCK блокировка создаётся только для прежних читателей. Эти два контроля не входят в нагрузку. Сценарий с ожидающим писателем для нового кода запускается в REGRESSION.

По каждой серии приведите медиану и p95 `http_ok` и `meta_latency`, число коммитов и p95 писателя. HTTP включает получение всего тела, разбор JSON клиентом идёт после отметки времени. Для snapshot длительность SQL не включает открытие общей БД. Прямое сравнение этой длительности с combined R2 некорректно. Оцените отдельно DELETE с писателем. Фоновая запись меняет только служебный ключ. Успех синтетики не даёт разрешения менять рабочий шлюз.

## C. Завершение и отчёт

Сохраните JUnit, логи и код каждой фазы. До и после выключения сверьте входы. Из гостя один раз выполните `sudo -n systemctl poweroff`, дождитесь завершения QEMU до 480 секунд. На хосте подставьте фактические `QEMU_RC` и `XGW_SERIAL_LOG` после остановки VM.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
sha256sum "$XGW_SERIAL_LOG"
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

После остановки и сверки всех входов сохраните локально логи и JUnit. Удалите созданные временные диски и каталог подготовки. При любом результате опубликуйте один обезличенный `docs/reports/<UTC>_p2-panel-state-single-snapshot.md` в `docs/thinkcentre-updates`. Запишите SHA отчёта R2, предыдущего и текущего ТЗ, кандидата, родителя и ветку. Укажите SHA-256 бандла, tar, образа, кеша и обоих JUnit, версии, длительность и коды всех фаз, PIN, TARGET_HEADS, TREE, IMAGE, PACKAGES, OFFLINE_GUEST, BOOT_HISTORY, TARGET, REGRESSION, CONCURRENT, STATE, STATE_LOCK, STATE_RESTORE, SNAPSHOT_PROFILE, LINT, CLEANUP, SHUTDOWN. Запишите SHA-256 нового журнала STATE, сохраните его локально. Зафиксируйте фактические HOST_SUDO, PRIORITY_CHANGE, HOST_RELOAD и APPLY, ожидаются SKIPPED. Не публикуйте cookie, токены, адреса, тела ответов, локальные пути, данные копии и сырые логи. Не повторяйте неуспешный этап до получения желаемого результата. При блокировке укажите причину и доступные свидетельства.
