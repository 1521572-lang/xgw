# ThinkCentre · R-13/R-14 · блокировка применения и временные файлы

`file_lock` ограничивает последний интервал опроса оставшимся временем
и пишет длительность ожидания при конкуренции в `xgw.paths` на уровне
DEBUG. При старте применения Xray или sing-box снимаются временные файлы
известных конфигураций, если их процесс-владелец уже завершился. Для новой
атомарной записи используется отдельное случайное имя с теми же правами
назначения. [Отчёт R-09](https://github.com/1521572-lang/xgw/blob/37e1362113e135f8b825e60502b19d3768852044/docs/reports/2026-12-06T1204Z_r09-network-rule-events.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p2-r13-r14-apply-storage-2026-12-06-0556e950 |
| Кандидат | 0556e9502ea932eb188ef9d829ee1e1bb34ae8dd |
| Родитель · принятый R-09 | ee9f36e66bc24a95337e7829b9070f4ea8c0b7b3 |
| Отчёт R-09 | 37e1362113e135f8b825e60502b19d3768852044 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/r13-r14-apply-storage-20261206 |
| SHA-256 бандла | 61a2333c9d3985ffa12cc66cddec441290d6855b6be84aea41fd9540a6ccabbf |

[Бандл](artifacts/xgw-r13-r14-apply-storage.bundle)

## A. Закрепление

Из полного клона XGW задайте `TASK_SHA` коммитом публикации ТЗ и
`TEST_PY` абсолютным путём к Python 3.12 с pytest и зависимостями.
На ThinkCentre используйте обычного пользователя и временный префикс.
При `PIN=FAIL` или `PIN=BLOCKED` отметьте остальные фазы `NOT_RUN`.

~~~bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r13.XXXXXXXX)
remote=https://github.com/1521572-lang/xgw.git
candidate=0556e9502ea932eb188ef9d829ee1e1bb34ae8dd
parent=ee9f36e66bc24a95337e7829b9070f4ea8c0b7b3
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/test/r13-r14-apply-storage-20261206
test "$(id -u)" -ne 0
[[ "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" show "$TASK_SHA:docs/handoff/R13-R14-APPLY-STORAGE-THINKCENTRE-2026-12-06.md" >/dev/null
git -C "$repo" show "$TASK_SHA:docs/handoff/artifacts/xgw-r13-r14-apply-storage.bundle" \
    > "$work/code.bundle"
printf '%s  %s\n' 61a2333c9d3985ffa12cc66cddec441290d6855b6be84aea41fd9540a6ccabbf "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" cat-file -e "$base^{commit}"
git clone --quiet --shared --no-checkout "$repo" "$work/repo"
git -C "$work/repo" bundle verify "$work/code.bundle"
git -C "$work/repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/repo" rev-parse "$candidate^")" = "$parent"
mkdir "$work/src"
git -C "$work/repo" archive "$candidate" | tar -xf - -C "$work/src"
cd "$work/src"
export XGW_ROOT="$work/root"
export PYTHONPATH="$work/src/src:$work/src/tests"
printf 'TASK_SHA=%s\nCANDIDATE_SHA=%s\nWORK=%s\n' "$TASK_SHA" "$candidate" "$work"
~~~

## B. Ожидание применения и файлы после остановки

Используются подставные Xray, API и сеть. Кандидат проверяется под `umask`
002 и 077. Тест аварийной остановки завершает только собственный дочерний
процесс с временным конфигом.

~~~bash
cd "$work/src"
run_suite() {
    local name=$1
    local seconds=$2
    shift 2
    local rc=0
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 3s "${seconds}s" "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
        -v -rs --tb=short --basetemp "$work/pt-$name" --junitxml "$work/$name.xml" "$@" || rc=$?
    printf '%s_EXIT=%s\n' "$name" "$rc"
}
for mask in 002 077; do
    (
        umask "$mask"
        run_suite "CONTRACTS-$mask" 180 tests/test_paths.py \
            tests/test_applier.py::test_apply_waits_for_file_lock \
            tests/test_applier.py::test_concurrent_apply_waits_for_writer_and_reuses_committed_config \
            tests/test_applier.py::test_apply_cleans_temporaries_only_after_the_writer_exits
    )
done
run_suite REGRESSION 600 tests/test_applier.py tests/test_singbox.py tests/test_singbox_generations.py
~~~

| Фаза | Критерий |
|---|---|
| `LOCK_WAIT` | Второе применение ждёт первое и читает уже записанную конфигурацию. При совпадении повторно API не вызывается. DEBUG показывает время ожидания. |
| `LOCK_TIMEOUT` | Занятость соблюдает бюджет опроса. Отказ ввода-вывода выходит сразу. После освобождения блокировка доступна. |
| `ATOMIC_RECOVERY` | Живой писатель сохраняет свой файл. После его остановки следующий apply удаляет осиротевшие временные файлы прежнего и нового форматов. Применённый конфиг и посторонний файл сохраняются. |
| `UMASK` | Временный файл конфига с `mode=0600` сохраняет эти права при `umask` 002 и 077. |
| `REGRESSION` | Действующие пути применения, отката, API-only и смены поколения sing-box проходят. |

## C. Замер одинакового сценария на двух SHA

Для каждого SHA выполните три серии. Первый Applier удерживает общий
файл блокировки во время подставленного API-вызова. После первого
подтверждённого конфликта удерживайте блокировку ещё 350 мс. Замерьте
время от первого конфликта до возврата второго Applier. Отдельно
замерьте таймаут `0.25` с с интервалом опроса `0.20` с.

~~~bash
mkdir "$work/parent"
git -C "$work/repo" archive "$parent" | tar -xf - -C "$work/parent"
for revision in parent src; do
    PYTHONPATH="$work/$revision/src:$work/$revision/tests" \
        timeout -k 3s 90s "$TEST_PY" -B - "$work" "$revision" <<'PYTHON'
import json
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from test_applier import StubApi, _applier, _build, _with_extra_outbound
from xgw import paths as path_module
from xgw.paths import LockTimeout, Paths, file_lock

work, revision = sys.argv[1:]
original_lock = path_module._try_lock

for run in range(1, 4):
    with tempfile.TemporaryDirectory(dir=work) as directory:
        paths = Paths(Path(directory))
        paths.ensure()
        current = _build()[0].config
        paths.xray_config_file.write_text(json.dumps(current), encoding="utf-8")
        updated = _with_extra_outbound(current)
        first_api, second_api = StubApi(), StubApi()
        started, contended, release = threading.Event(), threading.Event(), threading.Event()
        conflicts = []
        first_add = first_api.add_outbounds

        def hold(outbounds):
            started.set()
            assert release.wait(5)
            first_add(outbounds)

        def record_conflict(handle):
            try:
                original_lock(handle)
            except BlockingIOError:
                conflicts.append(time.monotonic())
                contended.set()
                raise

        first_api.add_outbounds = hold
        path_module._try_lock = record_conflict
        try:
            with ThreadPoolExecutor(max_workers=2) as pool:
                first = pool.submit(_applier(paths, first_api).apply, updated)
                try:
                    assert started.wait(5)
                    second = pool.submit(_applier(paths, second_api).apply, updated)
                    assert contended.wait(5)
                    assert second_api.calls == []
                    time.sleep(0.35)
                finally:
                    release.set()
                outcome = second.result(timeout=5)
                waited = time.monotonic() - conflicts[0]
                assert first.result(timeout=5).mode == "api" and outcome.mode == "unchanged"
                assert not second_api.calls
        finally:
            path_module._try_lock = original_lock

        with file_lock(paths.lock_file):
            began = time.monotonic()
            try:
                with file_lock(paths.lock_file, timeout=0.25, poll=0.20):
                    raise AssertionError("вторая блокировка получена")
            except LockTimeout:
                timeout = time.monotonic() - began
        print(f"{revision} run={run} applied_wait_s={waited:.3f} timeout_s={timeout:.3f}")
PYTHON
done
~~~

## Отчёт

Опубликуйте `docs/reports/<UTC>_r13-r14-apply-storage.md` в
`docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и
SHA-256 бандла, ОС, `PIN`, `LOCK_WAIT`, `LOCK_TIMEOUT`, `ATOMIC_RECOVERY`,
`UMASK`, `REGRESSION`, результаты всех трёх пар, пропуски и первую
обезличенную ошибку. JUnit оставьте в закрытом каталоге ThinkCentre.
