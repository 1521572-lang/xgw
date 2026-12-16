# ThinkCentre · P2 · Один запрос SQLite для двух полей панели

Проверьте, что GET /api/state читает закреплённый сервер и бюджет проб одним read-only
запросом и сразу закрывает соединение. Формат JSON и отдельные чтения трея и компактной
карточки сохраняют свой контракт. Сверьте три способа чтения на синтетической базе и
на согласованной копии: по соединению на SELECT, по соединению на запрос и новый
объединённый SQL. В предыдущем полном профиле режим `DELETE` с писателем дал
0,78–2,73 % `SQLITE_BUSY`. Применение `WAL` остаётся только на копии стенда.
[Принятый профиль](https://github.com/1521572-lang/xgw/blob/3efacd36ecd2e87efeb1cfaeeebe1b373f485271/docs/reports/2026-12-16T2310Z_p2-panel-sqlite-profile-r2.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-state-meta-2026-12-17-2a6abf53` |
| Предыдущий отчёт очереди | `3efacd36ecd2e87efeb1cfaeeebe1b373f485271` |
| Кандидат | `2a6abf53e64cce913acdc31ee0d40e1ef3635563` |
| Родитель и предок бандла | `c638fe4360ab8b239fddce50c1e502239a3e3daf` |
| Ветка бандла | `refs/heads/codex/panel-state-meta-20261217` |
| SHA-256 бандла | `f843f79ac322e13e2fa2310388d91977ed1d77a9b0d3c7dd772a6d1ea2e3e58f` |
| SHA-256 candidate.tar | `d0909c15a650ca6c7c0a9c32eb39214c7198d3f59e9faa408af68b5dd1a5df00` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки и абсолютный
`XGW_ACCEPTED_VM_IMAGE`. Передайте гостю `candidate.tar` и `sources.sha256`, затем, при наличии
снимка, `state.snapshot` и `snapshot.sha256` на отдельном диске только для чтения.
Запустите копию VM без сетевого адаптера и ведите последовательный журнал с загрузки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=2a6abf53e64cce913acdc31ee0d40e1ef3635563
parent=c638fe4360ab8b239fddce50c1e502239a3e3daf
report=3efacd36ecd2e87efeb1cfaeeebe1b373f485271
ref=refs/heads/codex/panel-state-meta-20261217
card=docs/handoff/P2-PANEL-STATE-META-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-panel-state-meta.bundle
pin_dir=$(mktemp -d /tmp/xgw-panel-state-meta-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' f843f79ac322e13e2fa2310388d91977ed1d77a9b0d3c7dd772a6d1ea2e3e58f "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/panel_sqlite_profile.py src/xgw/watch/panel.py tests/test_panel.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py \
    >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' d0909c15a650ca6c7c0a9c32eb39214c7198d3f59e9faa408af68b5dd1a5df00 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-panel-state-meta.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Согласованный снимок на ThinkCentre

Сделайте один ограниченный по времени снимок через проверенный SQLite Backup API. Исходная база
открывается с `mode=ro`. Из вывода сохраните `SOURCE_JOURNAL_MODE`. Контрольная сумма снимка
нужна только для передачи в гостя. Не публикуйте файл базы, строки SQL-результатов, контрольную
сумму снимка и любые конфиденциальные данные в GitHub. Если чтение заблокировано, продолжайте
на синтетической базе и отметьте `SNAPSHOT=BLOCKED`.

~~~bash
tar -xOf "$pin_dir/candidate.tar" docs/helpers/state_db_live_audit.py >"$pin_dir/db-audit.py"
snap_rc=0
sudo -n timeout -k 2s 40s /usr/bin/python3 -I -B "$pin_dir/db-audit.py" snapshot --report-journal \
    >"$pin_dir/state.snapshot" 2>"$pin_dir/SNAPSHOT.log" || snap_rc=$?
printf 'SNAPSHOT RC=%s\n' "$snap_rc"
if (( snap_rc == 0 )) && [[ -s "$pin_dir/state.snapshot" ]]; then
    (cd "$pin_dir" && sha256sum state.snapshot >snapshot.sha256)
else
    rm -f -- "$pin_dir/state.snapshot"
    printf 'SNAPSHOT=BLOCKED\n'
fi
~~~

## C. Профиль и регрессия в Ubuntu 24.04 VM

Задайте `TEST_PY` на абсолютный путь к Python 3.12 с pytest, `XGW_INPUT_DIR` на диск
с файлами. Тест использует по одной рабочей копии для `DELETE` и `WAL`. Он выполняет
`quick_check` исходной копии и обеих рабочих копий. Для фоновой записи используется
отдельный тестовый ключ. Число соединений в HTTP-сервере ограничено обычной настройкой панели.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /var/tmp/xgw-panel-sqlite.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate" "$work/home" "$work/runtime" "$work/tmp"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" 2>&1 | tee "$work/PACKAGES.log"
cd "$work/candidate"

run() (
    phase=$1 limit=$2
    shift 2
    rc=0
    timeout -k 15s "$limit" env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" TMPDIR="$work/tmp" XGW_ROOT="$work/root-$phase" \
        PYTHONPATH=.:src:tests QT_QPA_PLATFORM=offscreen PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "$TEST_PY" -B -P -u -m "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
)
run SYNTHETIC 15m docs.helpers.panel_sqlite_profile --synthetic --combined --requests 128 --workers 6
if [[ -f "$XGW_INPUT_DIR/snapshot.sha256" ]] &&
    (cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- snapshot.sha256); then
    run SNAPSHOT_PROFILE 15m docs.helpers.panel_sqlite_profile \
        --snapshot "$XGW_INPUT_DIR/state.snapshot" --combined --requests 128 --workers 6
    (cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- snapshot.sha256)
else
    printf 'SNAPSHOT_PROFILE=BLOCKED\n'
fi
run TARGET 10m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --junitxml="$work/TARGET.xml" \
    tests/test_panel.py::test_state_reads_pin_and_probe_budget_once_per_request \
    tests/test_panel.py::test_state_keeps_missing_meta_distinct_from_a_sqlite_failure \
    tests/test_panel.py::test_state_validates_both_meta_fields_independently
run REGRESSION 45m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --junitxml="$work/REGRESSION.xml" tests/test_panel.py tests/test_zapret2_panel.py \
    tests/test_store.py tests/test_hotpath_optimizations.py
~~~

В `TARGET` ожидаются четыре проверки без пропусков. Подтвердите один SQL-запрос и закрытие
соединения при каждом авторизованном GET /api/state, чтение свежих значений при следующем
GET, различие отсутствующих ключей и недоступной базы и независимый разбор двух полей.
`REGRESSION` проверяет панель, отдельное представление zapret2, хранилище и горячие пути.

Для каждого завершённого профиля ожидаются `SNAPSHOT_SCHEMA=PASS`, три `LOCK_PROBE=PASS`
и 24 строки `SQLITE_PROFILE`. Контроль держит `BEGIN EXCLUSIVE` на частной копии в
`DELETE` и требует `busy` при блокировке, `ok` после её освобождения. Вариант
`combined` выполняет тот же SQL, что панель. У `per_query` два соединения и два SQL-запроса,
у `per_request` одно и два, у `combined` одно и один. Во всех трёх случаях сверяются
значения, включая отсутствующие ключи, и закрытие HTTP-соединения.

В каждой строке `outcomes.ok` + `outcomes.busy` должны дать число запросов.
При фоне записи `busy` измеряется отдельно. `busy` без записи, `sqlite_error`, `mismatch`,
`http_error` и `warmup_failures` считаются ошибками. Дайте диапазоны медианы и p95
успешных SQLite- и HTTP-замеров, долю блокировок и изменение FD после остановки.
Отдельно приведите исходный режим и режим снимка. Сравнение времени относится к двум
полям и HTTP-обёртке. Полный `/api/state` проверяется на функциональную совместимость.

## D. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-panel-state-meta.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-panel-state-meta.md` с SHA ТЗ,
кандидата, родителя и предыдущего отчёта, хешами бандла, tar и образа, версиями SQLite/Python.
Укажите результаты `PIN`, `IMAGE`, `PACKAGES`, `SNAPSHOT`, `LOCK_PROBE`, `SYNTHETIC`,
`SNAPSHOT_PROFILE`, `TARGET`, `REGRESSION`, `SHUTDOWN`, первую неожиданную ошибку, если
она есть, и `APPLY=SKIPPED` для рабочего шлюза. Сохраните локально логи и JUnit. После проверки
удалите снимок и диски, которые его содержали.
