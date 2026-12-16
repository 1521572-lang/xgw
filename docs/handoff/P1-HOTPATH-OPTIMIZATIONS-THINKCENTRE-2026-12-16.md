# ThinkCentre · P1 · Приёмка оптимизаций горячих путей XGW

Flash, проверьте весь пакет ускорений на Ubuntu 24.04 в одной VM. Кандидат сохраняет изменения
из `f19e1ba7` и повторяет чтение инвентаря и флага паузы FreePool после временной ошибки с тем же
файлом. Сверьте два сценария на исходной оптимизации и кандидате, проверьте планы SQLite, полный
Unit and Qt и две сборки. Работы ведутся с одноразовым диском и синтетическими данными.
[План волны](../plans/MECHANISMS-2026-12-16.md) · [Последний принятый отчёт](https://github.com/1521572-lang/xgw/blob/6b34a237f01af38310101ae7c4c4a00034b6c95a/docs/reports/2026-12-16T0730Z_p2-gui-degraded-member-counts.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-hotpath-optimizations-2026-12-16-27f6bb0c` |
| Последний отчёт очереди | `6b34a237f01af38310101ae7c4c4a00034b6c95a` |
| Кандидат | `27f6bb0ce7d1619a5090cc3bef36e70284e8b511` |
| Родитель кандидата | `81050cf748a4ab0684b86f33f9ffbc8a70dde184` |
| Исходная оптимизация для воспроизведения | `f19e1ba764804265c5a3a0bd7e147bc5bbe278a0` |
| Предок бандла | `8ca9f9c30755e67552768018430ae0865b5766ef` |
| Ветка бандла | `refs/heads/codex/hotpath-optimizations-20261216` |
| SHA-256 бандла | `87f1c315465b07a574a4b6de1a300926e4d01a3035940ea29c13c619e96566bf` |
| SHA-256 candidate.tar | `3a3dde72a36b09f7b66264bb5ade0a4415a060b543e56e1a3951f8fd358e931e` |
| SHA-256 baseline.tar | `6a1c31adaec7e0620699b04c52664617b0a10f6df98e335e72316f8a974631cc` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки и абсолютный
`XGW_ACCEPTED_VM_IMAGE`. В гостя передайте оба tar и `sources.sha256` на отдельном диске только для
чтения. Запустите VM с созданным overlay без сетевого адаптера и ведите последовательный журнал с
начала загрузки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=27f6bb0ce7d1619a5090cc3bef36e70284e8b511
parent=81050cf748a4ab0684b86f33f9ffbc8a70dde184
baseline=f19e1ba764804265c5a3a0bd7e147bc5bbe278a0
prereq=8ca9f9c30755e67552768018430ae0865b5766ef
report=6b34a237f01af38310101ae7c4c4a00034b6c95a
shutdown=5644b5528aecd11b822af64de93e36363aadd1c9
ref=refs/heads/codex/hotpath-optimizations-20261216
card=docs/handoff/P1-HOTPATH-OPTIMIZATIONS-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p1-hotpath-optimizations.bundle
pin_dir=$(mktemp -d /tmp/xgw-hotpath-pins.XXXXXXXX)
git cat-file -e "$prereq^{commit}"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 87f1c315465b07a574a4b6de1a300926e4d01a3035940ea29c13c619e96566bf "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$parent^")" = "$baseline"
test "$(git rev-parse "$baseline^")" = "$prereq"
expected=$(printf '%s\n' src/xgw/engine.py src/xgw/freepool/store.py tests/test_hotpath_optimizations.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show "$shutdown:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline"
cat >"$pin_dir/sources.sha256" <<'SUMS'
3a3dde72a36b09f7b66264bb5ade0a4415a060b543e56e1a3951f8fd358e931e  candidate.tar
6a1c31adaec7e0620699b04c52664617b0a10f6df98e335e72316f8a974631cc  baseline.tar
SUMS
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-hotpath.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и полный Unit and Qt

Для гостя нужны Python 3.12, системные PyQt6/QtSvg, OpenSSL, iproute2 и venv с
`tests/requirements-ci.txt`. Для сборок нужны зависимости из `packaging/README.md`. При необходимости
подготовьте зависимости в одноразовой копии до начала прогона и перезапустите гостя без адаптера.
Задайте `TEST_PY` на Python этого venv, а `XGW_INPUT_DIR` на подключённый диск с исходниками.
Все блоки гостя выполняются одним Bash от обычного пользователя.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-hotpath.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in baseline candidate; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
mkdir -m 700 -- "$work/home" "$work/runtime" "$work/tmp"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" 2>&1 | tee "$work/PACKAGES.log"
install -m 0600 -- "$work/candidate/tests/test_hotpath_optimizations.py" \
    "$work/baseline/tests/test_hotpath_optimizations.py"
test_file=tests/test_hotpath_optimizations.py
targets=("$test_file::test_inventory_cache_retries_after_read_error_without_file_change"
    "$test_file::test_freepool_pause_cache_retries_after_read_error_without_file_change")

pytest_in_tree() (
    phase=$1
    tree=$2
    shift 2
    cd "$work/$tree" || exit
    timeout --kill-after=10s 5m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" TMPDIR="$work/tmp" XGW_ROOT="$work/root-$phase" \
        PYTHONPATH=.:src:tests QT_QPA_PLATFORM=offscreen PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
        --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log"
)
baseline_rc=0
pytest_in_tree BASELINE baseline "${targets[@]}" || baseline_rc=$?
printf 'BASELINE RC=%s\n' "$baseline_rc"
target_rc=0
pytest_in_tree TARGET candidate "$test_file" || target_rc=$?
printf 'TARGET RC=%s\n' "$target_rc"
unit_rc=0
bash "$work/candidate/tests/run_unit_ci.sh" "$TEST_PY" "$work/unit-qt" \
    2>&1 | tee "$work/UNIT-QT.log" || unit_rc=$?
printf 'UNIT_QT RC=%s\n' "$unit_rc"
~~~

`BASELINE` проходит критерий воспроизведения при коде `1` и двух отказах по утверждениям. При неизменном
файле `_singbox_inventory` возвращает `None` на второй попытке, а отмена фоновой пробы FreePool
остаётся `False`. `TARGET` ожидает 8/8. Оба сценария подтверждают успешное чтение с повторной
попытки и повторное использование успешного результата. `UNIT_QT` ожидает код `0`, полные JUnit и
покрытие из штатного CI, включая все Qt-группы. Укажите числа Passed/Failed/Skipped по группам.

## C. Планы SQLite и воспроизводимость архива

На синтетических базах сверьте журнал, сохранность данных при первом обновлении базы v1 и оба индекса.
Для новой базы и обновлённой v1 вывод планировщика должен показать `SEARCH` через `nodes_tag`
и `events_kind_id`. Для v1 до записи сохраните исходные планы, в которых индексы отсутствуют.

~~~bash
sqlite_check() (
    cd "$work/candidate" || exit
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" PYTHONPATH=src \
        "$TEST_PY" -B -P - "$work" <<'PY'
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from xgw.store import SCHEMA_VERSION, Store

queries = (
    ("nodes_tag", "SELECT source, name FROM nodes WHERE tag=? LIMIT 2", ("example",)),
    ("events_kind_id", "SELECT ts FROM events WHERE kind=? ORDER BY id DESC LIMIT 1", ("rotation",)),
)


def show_plans(label, store, indexed):
    db = store.conn
    assert db.execute("PRAGMA quick_check").fetchone()[0] == "ok"
    assert db.execute("PRAGMA user_version").fetchone()[0] == SCHEMA_VERSION == 1
    print(label, "journal_mode", db.execute("PRAGMA journal_mode").fetchone()[0])
    for index, sql, bindings in queries:
        plan = " | ".join(row[-1] for row in db.execute(f"EXPLAIN QUERY PLAN {sql}", bindings))
        print(label, index, plan)
        assert ("SEARCH" in plan and index in plan) == indexed


work = Path(sys.argv[1])
with closing(Store(work / "fresh.db")) as store:
    show_plans("fresh", store, indexed=True)

legacy = work / "legacy-v1.db"
with closing(Store(legacy)) as store:
    store.add_event("rotation", "before")
    store.set_meta("kept", "yes")
with closing(sqlite3.connect(legacy)) as db:
    db.execute("DROP INDEX nodes_tag")
    db.execute("DROP INDEX events_kind_id")
digest_before = legacy.read_bytes()
with closing(Store(legacy, read_only=True)) as store:
    show_plans("legacy-read-only", store, indexed=False)
assert legacy.read_bytes() == digest_before
with closing(Store(legacy)) as store:
    store.add_event("rotation", "after")
    assert store.get_meta("kept") == "yes"
    assert [row["detail"] for row in store.recent_events(2)] == ["after", "before"]
    show_plans("legacy-after-write", store, indexed=True)
print("SQLITE=PASS")
PY
)
sqlite_rc=0
sqlite_check 2>&1 | tee "$work/SQLITE.log" || sqlite_rc=$?
printf 'SQLITE RC=%s\n' "$sqlite_rc"

build_archives() (
    for pass in a b; do
        out="$work/dist-$pass"
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
            "$TEST_PY" -B "$work/candidate/packaging/build_release.py" --output "$out" || exit
        (cd "$out" && sha256sum --strict -c -- *.tar.gz.sha256) || exit
    done
    a=("$work"/dist-a/*.tar.gz)
    b=("$work"/dist-b/*.tar.gz)
    [[ "${#a[@]}" -eq 1 && "${#b[@]}" -eq 1 ]] || exit 1
    cmp -- "${a[0]}" "${b[0]}" || exit
    mkdir -- "$work/package" || exit
    tar -xf "${a[0]}" -C "$work/package" || exit
    for file in src/xgw/engine.py src/xgw/freepool/store.py src/xgw/store.py; do
        cmp -- "$work/candidate/$file" "$work/package/xgw/$file" || exit
    done
    sha256sum -- "${a[0]}" "${b[0]}" || exit
    printf 'PACK=PASS\n'
)
pack_rc=0
build_archives 2>&1 | tee "$work/PACK.log" || pack_rc=$?
printf 'PACK RC=%s\n' "$pack_rc"
~~~

В отчёте приведите версии компилятора, SQLite, Python и Qt, планы SQLite, оба SHA-256 архива
и итог сравнения файлов поставки с кандидатом. Сохраните логи и JUnit даже при неполном прогоне.

## D. Завершение гостя и отчёт

Выключите гостя из его консоли командой `sudo -n systemctl poweroff` и дождитесь процесса QEMU в
запустившем его Bash. При тайм-ауте 120 секунд сохраните последовательный журнал. Используйте
фактические `QEMU_RC`, `XGW_SERIAL_LOG` и `HOST_PY` в том же Bash на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-hotpath.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-hotpath-optimizations.md` с SHA ТЗ, отчёта,
кандидата, родителя и исходной оптимизации, хешами бандла, tar и образа, условиями и исходами
`PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET`, `UNIT_QT`, `SQLITE`, `PACK` и `SHUTDOWN`.
При `FAIL` или `BLOCKED` укажите фазу и ближайшее диагностическое сообщение. Для рабочего шлюза
укажите `APPLY=SKIPPED`.
