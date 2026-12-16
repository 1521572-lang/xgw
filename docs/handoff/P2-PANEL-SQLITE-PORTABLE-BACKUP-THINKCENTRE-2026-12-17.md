# ThinkCentre · P2 · Резервная копия SQLite из DELETE и WAL

Проверьте, что `state_db_live_audit.py` создаёт один переносимый файл SQLite из источника в
`DELETE` или `WAL`. Копия должна включать подтверждённые записи, открываться read-only в
отдельном каталоге и проходить `quick_check` без файлов `-wal` и `-shm`. Исходник открывается
read-only, переключение в `DELETE` выполняется на частной копии. Проверьте два размера
страницы и отказ без частичного вывода при ограничении размера или времени.
[Предыдущая приёмка панели](https://github.com/1521572-lang/xgw/blob/c9436062836878533f8aa54485cdd7dac396d322/docs/reports/2026-12-16T2335Z_p2-panel-state-meta.md) ·
[SQLite Backup API](https://sqlite.org/backup.html).

Режим рабочей базы остаётся `DELETE`. По состоянию на 17 декабря Canonical публикует пакет
`3.45.1-1ubuntu2.13` с исправлением WAL-reset в `noble-proposed`. При сверке его не было в
`noble-updates` и `noble-security`. Уточните карманы без изменения репозиториев и пакетов
шлюза. Контракты проверяют обычное последовательное резервирование.
[Документация WAL и исправление SQLite](https://sqlite.org/wal.html#the_wal_reset_bug) ·
[Пакет Ubuntu](https://launchpad.net/ubuntu/+source/sqlite3/3.45.1-1ubuntu2.13).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-sqlite-portable-backup-2026-12-17-010f211b` |
| Предыдущий отчёт очереди | `c9436062836878533f8aa54485cdd7dac396d322` |
| Кандидат | `010f211b9be7171c98e0504a16aab5c76dfe450b` |
| Родитель и предок бандла | `e545c3ac0d1e90fe7fe188c6958eba4c3e682073` |
| Ветка бандла | `refs/heads/codex/panel-sqlite-portable-backup-20261217` |
| SHA-256 бандла | `211ba2e617a29884d50699a3e1c7e3af551248e03ce558f5158435f170427611` |
| SHA-256 candidate.tar | `18a1aa9db35305f7b6715467295126d3006e93a50b18a6faea6a9ca8015463db` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки и абсолютный
`XGW_ACCEPTED_VM_IMAGE`. Передайте гостю `candidate.tar`, `sources.sha256` и, при наличии
снимка, `state.snapshot` и `snapshot.sha256` на отдельном диске только для чтения.
Запустите копию VM без сетевого адаптера и ведите последовательный журнал с загрузки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=010f211b9be7171c98e0504a16aab5c76dfe450b
parent=e545c3ac0d1e90fe7fe188c6958eba4c3e682073
report=c9436062836878533f8aa54485cdd7dac396d322
ref=refs/heads/codex/panel-sqlite-portable-backup-20261217
card=docs/handoff/P2-PANEL-SQLITE-PORTABLE-BACKUP-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p2-panel-sqlite-portable-backup.bundle
pin_dir=$(mktemp -d /tmp/xgw-panel-sqlite-backup-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 211ba2e617a29884d50699a3e1c7e3af551248e03ce558f5158435f170427611 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/state_db_live_audit.py tests/test_state_db_live_audit.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 18a1aa9db35305f7b6715467295126d3006e93a50b18a6faea6a9ca8015463db candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-panel-sqlite-backup.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Снимок и версия пакета на ThinkCentre

Получите снимок через read-only Backup API с новым помощником. Если чтение заблокировано,
сохраните отметку `SNAPSHOT=BLOCKED` и выполните независимые проверки. Файл базы, его
контрольную сумму и SQL-результаты оставьте в закрытых артефактах до удаления временных копий.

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

Публичная проверка карманов записывает только сведения о публикации пакета.

~~~bash
python3 - <<'PYTHON'
import json
from urllib.parse import urlencode
from urllib.request import urlopen

api = "https://api.launchpad.net/1.0/ubuntu/+archive/primary"
for pocket in ("Proposed", "Updates", "Security"):
    query = urlencode({
        "ws.op": "getPublishedSources", "source_name": "sqlite3", "exact_match": "true",
        "version": "3.45.1-1ubuntu2.13", "distro_series": "https://api.launchpad.net/1.0/ubuntu/noble",
        "pocket": pocket, "status": "Published",
    })
    with urlopen(f"{api}?{query}", timeout=10) as reply:
        print(pocket, json.load(reply)["total_size"])
PYTHON
~~~

## C. Контракты в Ubuntu 24.04 VM

Задайте `TEST_PY` на Python 3.12 с pytest и `XGW_INPUT_DIR` на диск с входами.
Выполните проверку от обычной учётной записи в госте.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /var/tmp/xgw-sqlite-portable-backup.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate" "$work/home" "$work/runtime" "$work/tmp"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" 2>&1 | tee "$work/PACKAGES.log"
cd "$work/candidate"
dpkg-query -W -f='${Package} ${Version}\n' sqlite3 libsqlite3-0 2>&1 | tee "$work/SQLITE.log" || true
"$TEST_PY" -I -B -c 'import sqlite3; print("PYTHON_SQLITE=" + sqlite3.sqlite_version)'

if [[ -f "$XGW_INPUT_DIR/snapshot.sha256" ]] &&
    (cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- snapshot.sha256); then
    schema_rc=0
    PYTHONPATH=src timeout -k 5s 60s "$TEST_PY" -B -P -m docs.helpers.state_db_live_audit \
        inspect "$XGW_INPUT_DIR/state.snapshot" 2>&1 | tee "$work/SNAPSHOT_SCHEMA.log" || schema_rc=$?
    printf 'SNAPSHOT_SCHEMA RC=%s\n' "$schema_rc"
    (cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- snapshot.sha256)
else
    printf 'SNAPSHOT_SCHEMA=BLOCKED\n'
fi
run() (
    phase=$1 limit=$2
    shift 2
    rc=0
    timeout -k 15s "$limit" env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" TMPDIR="$work/tmp" XGW_ROOT="$work/root-$phase" \
        PYTHONPATH=.:src:tests QT_QPA_PLATFORM=offscreen PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
        --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
)
run TARGET 5m tests/test_state_db_live_audit.py
run REGRESSION 45m tests/test_store.py tests/test_hotpath_optimizations.py tests/test_panel.py
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

`TARGET` ожидает четыре пройденных проверки без пропусков. Подтвердите целостность,
чтение подтверждённой записи, два размера страницы, отсутствие sidecar-файлов в каталоге
восстановления, сохранение исходного режима и пустой вывод при превышении ограничений.
Снимок рабочей базы должен пройти `SCHEMA=PASS`.

## D. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-panel-sqlite-backup.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-panel-sqlite-portable-backup.md`
с SHA ТЗ, кандидата, родителя и предыдущего отчёта, хешами бандла, tar и образа, версиями SQLite/Python.
Укажите результаты `PIN`, `IMAGE`, `PACKAGES`, `SNAPSHOT`, `SNAPSHOT_SCHEMA`, `TARGET`,
`REGRESSION`, `SHUTDOWN`, карманы выпуска SQLite и `APPLY=SKIPPED` для рабочего шлюза.
Сохраните локально логи и JUnit. После проверки снимка удалите его и диски, которые его содержали.
