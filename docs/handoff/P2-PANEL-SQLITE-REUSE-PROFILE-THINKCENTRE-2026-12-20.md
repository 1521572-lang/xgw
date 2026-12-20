# ThinkCentre · P2 · Повторное использование соединений SQLite в стенде панели

Flash, сравните актуальный объединённый SELECT метаданных панели в двух режимах. Combined открывает read-only соединение на запрос. Reused выполняет тот же SELECT и повторно выдаёт освобождённые соединения, сохраняя до четырёх свободных дескрипторов. Лимит активных запросов задаёт штатный HTTP-сервер стенда. Код кандидата находится в помощнике профилирования. Применение на рабочем шлюзе не входит в эту карточку.

Предыдущая приёмка подтвердила закрытие соединения после каждого запроса и заметные задержки при записи в DELETE. Измеряем вклад повторного открытия соединений отдельно от блокировок SQLite. Замена файла базы проверяется после закрытия всех соединений: совместное использование пути двумя открытыми базами может смешать журналы, а соединение из пула должно выдаваться только одному потоку. [Принятый профиль](https://github.com/1521572-lang/xgw/blob/c9436062836878533f8aa54485cdd7dac396d322/docs/reports/2026-12-16T2335Z_p2-panel-state-meta.md) · [SQLite · замена открытого файла](https://www.sqlite.org/howtocorrupt.html#unlinking_or_renaming_a_database_file_while_in_use) · [Python 3.12 · sqlite3.connect](https://docs.python.org/3.12/library/sqlite3.html#sqlite3.connect).

| Поле | Закреплённое значение |
| --- | --- |
| ID | p2-panel-sqlite-reuse-profile-2026-12-20 |
| Предыдущий отчёт очереди | 733b907877a131396ee1d0bf1579486278e7dc65 |
| Принятый профиль метаданных панели | c9436062836878533f8aa54485cdd7dac396d322 |
| Кандидат | 793291664f16fbd9cc964bb78821a39ec59b3530 |
| Родитель и предок бандла | 9b33ebeb30af31f444d55f230e36b11f5c8ea4af |
| Ветка бандла | refs/heads/codex/panel-sqlite-reuse-profile-20261220 |
| SHA-256 бандла | 903b5bc7dd91efba5c3f0c0715a6c6071ea7ad381242597b5e125a87a4bbce35 |
| SHA-256 candidate.tar | b6434f6a3aa4d4129bce66eeb168534f79fae855dfd6fda9fc61e57383df2c11 |
| SHA-256 принятого qcow2 | b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 |

## A. Закрепление исходников

Из клона с доступом к GitHub задайте полный TASK_SHA коммита публикации и абсолютный XGW_ACCEPTED_VM_IMAGE. Передайте candidate.tar и sources.sha256 в VM на диске только для чтения. Загрузите одноразовый qcow2 с -nic none и включите последовательный журнал.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=793291664f16fbd9cc964bb78821a39ec59b3530
parent=9b33ebeb30af31f444d55f230e36b11f5c8ea4af
ref=refs/heads/codex/panel-sqlite-reuse-profile-20261220
card=docs/handoff/P2-PANEL-SQLITE-REUSE-PROFILE-THINKCENTRE-2026-12-20.md
artifact=docs/handoff/artifacts/xgw-p2-panel-sqlite-reuse-profile.bundle
pin_dir=$(mktemp -d /var/tmp/xgw-panel-sqlite-reuse.XXXXXXXX)
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
for report in 733b907877a131396ee1d0bf1579486278e7dc65 c9436062836878533f8aa54485cdd7dac396d322; do
    git merge-base --is-ancestor "$report" "$task"
done
for published in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$published")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 903b5bc7dd91efba5c3f0c0715a6c6071ea7ad381242597b5e125a87a4bbce35 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git diff --name-only "$parent" "$code")" = docs/helpers/panel_sqlite_profile.py
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' b6434f6a3aa4d4129bce66eeb168534f79fae855dfd6fda9fc61e57383df2c11 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
tar -xOf "$pin_dir/candidate.tar" docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-panel-sqlite-reuse.qcow2"
~~~

## B. Профиль и регрессия в изолированной VM

Укажите TEST_PY (Python 3.12 с pytest) и XGW_INPUT_DIR (read-only диск). Основной профиль использует синтетическую базу. Для проверки на характерном размере данных можно использовать уже подготовленную переносимую частную SQLite-копию с отдельной суммой snapshot.sha256 и именем state.snapshot. Передайте её на отдельном read-only диске XGW_SNAPSHOT_DIR, если копия доступна. Рабочие файлы ThinkCentre и резервная копия отката в задании не требуются. Полные данные, имена, значения и хеш частной копии не публикуются.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" == 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /var/tmp/xgw-panel-sqlite-reuse.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate" "$work/home" "$work/runtime" "$work/tmp"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" 2>&1 | tee "$work/PACKAGES.log"
cd "$work/candidate"
"$TEST_PY" -I -B -c 'import sqlite3; print("SQLITE", sqlite3.sqlite_version, "THREADSAFETY", sqlite3.threadsafety)'
run_phase() {
    local phase=$1 rc=0
    shift
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
        XDG_RUNTIME_DIR="$work/runtime" PYTHONPATH="$PWD:$PWD/src" \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 5s 12m "$TEST_PY" -B -P -u -m "$@" \
        >"$work/$phase.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
}
run_phase REUSE docs.helpers.panel_sqlite_profile --synthetic --reuse --requests 128 --workers 6
run_phase LEGACY docs.helpers.panel_sqlite_profile --synthetic --combined --requests 128 --workers 6
if [[ -n "${XGW_SNAPSHOT_DIR:-}" ]]; then
    [[ "$XGW_SNAPSHOT_DIR" = /* ]]
    [[ "$(findmnt -n -o OPTIONS --target "$XGW_SNAPSHOT_DIR")" =~ (^|,)ro(,|$) ]]
    (cd "$XGW_SNAPSHOT_DIR" && sha256sum --strict -c -- snapshot.sha256)
    run_phase SNAPSHOT_PROFILE docs.helpers.panel_sqlite_profile \
        --snapshot "$XGW_SNAPSHOT_DIR/state.snapshot" --reuse --requests 128 --workers 6
else
    printf 'SNAPSHOT_PROFILE=NOT_AVAILABLE\n'
fi
run_phase REGRESSION pytest -o addopts= -p no:cacheprovider -q --junitxml="$work/REGRESSION.xml" \
    tests/test_panel.py tests/test_zapret2_panel.py tests/test_store.py tests/test_hotpath_optimizations.py
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

## C. Критерии и сравнение

- REUSE и доступный SNAPSHOT_PROFILE. Требуются 16 строк SQLITE_PROFILE на фазу: 2 журнала × 2 режима писателя × 2 порядка × 2 способа чтения. Один SELECT в обоих вариантах. По 128 запросов в строке, сумма ok/busy 128, нет sqlite_error, mismatch, http_error и warmup_failures. Ожидается отсутствие busy без писателя. В DELETE с писателем фиксируйте долю busy вместе с хвостом и завершёнными коммитами.
- REUSE_PROBE. Все девять полей true. Видны оба свежих значения после коммита, соединение выдаётся одному потоку, четыре свободных дескриптора, запись отклоняется SQLite, соединение с ошибкой закрывается. При контролируемой замене оба файла закрыты перед сменой, новый пул читает восстановленные значения. LOCK_PROBE 2/2 (combined и reused) в DELETE: busy при эксклюзивной блокировке, ok после её снятия; вариант reused переоткрывает соединение после ошибки уже прогретого дескриптора.
- Ресурсы. В reused все reuse_stats.hits > 0, idle_peak ≤ 4, opened меньше числа запросов с учётом четырёх прогревочных, leased=0 и idle=0 после остановки. fd_delta_after_stop=0 в обеих группах. CLEANUP=PASS, проверка целостности SQLite проходит. WAL используется только на временной копии стенда с одним писателем и без параллельного ручного checkpoint.
- LEGACY. Прежняя команда --combined даёт 24 строки, LOCK_PROBE 3/3 и прежние названия полей. REGRESSION: прежняя группа из 371 проверки четырёх модулей, ожидается отсутствие падений. Укажите фактические числа и пропуски.
- Для каждой пары в DELETE и WAL запишите медиану и p95 SQLite и HTTP, число открытий и повторных выдач, busy и число коммитов писателя. Сравните оба порядка. Если медиана SQLite снижается, а хвост HTTP или busy ухудшаются, либо направления в двух порядках расходятся, отметьте результат как недостаточный для внедрения. При отсутствии существенного улучшения зафиксируйте, что текущий режим уже достаточно эффективен. Этот стенд измеряет SQL двух полей и его HTTP-обёртку. Перед любым внедрением отдельно нужны эффект на полном /api/state и совместимость со штатным восстановлением базы.

## D. Выключение VM и отчёт

Выключите гостя одним sudo -n systemctl poweroff. На хосте задайте QEMU_RC и XGW_SERIAL_LOG по фактическому завершению.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-panel-sqlite-reuse.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -I -B "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" | tee "$pin_dir/SHUTDOWN.json"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один docs/reports/<UTC>_p2-panel-sqlite-reuse-profile.md с SHA карточки, кандидата, родителя и предыдущего отчёта, хешами бандла, tar и образа. Укажите PIN, IMAGE, PACKAGES, REUSE, REUSE_PROBE, LOCK_PROBE, SNAPSHOT_PROFILE, LEGACY, REGRESSION, CLEANUP, SHUTDOWN и APPLY=SKIPPED. Приведите рассмотренные варианты и практический эффект отдельно от PASS/FAIL контрактов. При сбое сохраните первую причину, логи и JUnit локально. После проверки снимка уберите временные носители с его копиями.
