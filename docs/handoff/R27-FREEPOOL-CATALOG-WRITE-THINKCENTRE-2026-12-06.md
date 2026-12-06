# ThinkCentre · R-27 · стоимость записи каталога FreePool

Новые снимки пишутся компактным JSON. Проверенный предыдущий снимок
с готовым SHA-256 копируется в архив побайтно. При обновлении `last_attempt`
хранилище использует уже проверенную контрольную сумму каталога. Параллельные
записи сериализуются, запоздалый опрос сверяется с принятым снимком.
[Отчёт R-13/R-14](https://github.com/1521572-lang/xgw/blob/905402c42b719b5135eb7f6587a3b9c939d974dc/docs/reports/2026-12-06T1234Z_r13-r14-apply-storage.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p2-r27-freepool-catalog-write-2026-12-06-80cd5b6b |
| Кандидат | 80cd5b6b5950c427f83c462958e48fb547b58cf3 |
| Родитель · принятый R-13/R-14 | 0556e9502ea932eb188ef9d829ee1e1bb34ae8dd |
| Отчёт R-13/R-14 | 905402c42b719b5135eb7f6587a3b9c939d974dc |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/r27-freepool-catalog-write-20261206 |
| SHA-256 бандла | a8f906fae6faa78776636598176abb208c50e03adbe97ec2a25c29a3bbdebf91 |

[Бандл](artifacts/xgw-r27-freepool-catalog-write.bundle)

## A. Закрепление

Из полного клона XGW задайте `TASK_SHA` коммитом публикации ТЗ и
`TEST_PY` абсолютным путём к Python 3.12 с pytest и зависимостями.
На ThinkCentre используйте обычного пользователя и временный префикс.
При `PIN=FAIL` или `PIN=BLOCKED` отметьте остальные фазы `NOT_RUN`.

~~~bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r27.XXXXXXXX)
remote=https://github.com/1521572-lang/xgw.git
candidate=80cd5b6b5950c427f83c462958e48fb547b58cf3
parent=0556e9502ea932eb188ef9d829ee1e1bb34ae8dd
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/test/r27-freepool-catalog-write-20261206
test "$(id -u)" -ne 0
[[ "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" show "$TASK_SHA:docs/handoff/R27-FREEPOOL-CATALOG-WRITE-THINKCENTRE-2026-12-06.md" >/dev/null
git -C "$repo" show "$TASK_SHA:docs/handoff/artifacts/xgw-r27-freepool-catalog-write.bundle" \
    > "$work/code.bundle"
printf '%s  %s\n' a8f906fae6faa78776636598176abb208c50e03adbe97ec2a25c29a3bbdebf91 "$work/code.bundle" | sha256sum --strict -c -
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

## B. Контракты и смежная регрессия

~~~bash
cd "$work/src"
contracts_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 3s 600s "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -v -rs --tb=short --basetemp "$work/pt" --junitxml "$work/catalogue.xml" \
    tests/test_freepool_sources.py tests/test_freepool_refresh.py tests/test_freepool.py \
    tests/test_freepool_traffic.py tests/test_freepool_background.py || contracts_rc=$?
printf 'CONTRACTS_EXIT=%s\n' "$contracts_rc"
~~~

| Фаза | Критерий |
|---|---|
| `WRITE` | Текущий JSON читается с прежними полями, права `0600`. Проверенный предыдущий файл копируется в архив побайтно. Снимок прежней версии без SHA-256 при архивировании получает digest. |
| `REFRESH` | При 429 сохраняются каталог, время публикации и SHA-256, меняется только `last_attempt`. Расписание опроса сохраняется после перезапуска. Отказ записи нового снимка сохраняет текущий. |
| `CONCURRENT` | Когда новый опрос завершает запись, второй с более старым временем читает обновлённый снимок и отклоняется. Архив содержит предыдущий принятый снимок. |
| `REGRESSION` | Целостность снимков, три поколения, срок вариантов, частичный ответ и обработка повреждения сохраняются. |

## C. Замер стоимости записи на двух SHA

Используйте 2 000 синтетических строк. На каждом SHA выполните три серии
из пяти успешных и пяти ответов 429. Запишите отдельно для каждого типа
сумму байтов записанных временных файлов, медиану CPU без `tracemalloc`
и медиану пика выделений Python. Пик выделений и CPU измеряются в раздельных
сериях. Переименование уже записанных архивов в счётчик байтов не входит.

~~~bash
mkdir "$work/parent"
git -C "$work/repo" archive "$parent" | tar -xf - -C "$work/parent"
for revision in parent src; do
    PYTHONPATH="$work/$revision/src" timeout -k 3s 180s "$TEST_PY" -B - "$work" "$revision" <<'PYTHON'
import json
import statistics
import sys
import tempfile
import time
import tracemalloc
from pathlib import Path

from xgw import paths as path_module
from xgw.freepool.models import Backend, ProviderResult, Status, Variant
from xgw.freepool.store import PoolStore
from xgw.paths import Paths

work, revision = sys.argv[1:]
variants = [
    Variant("vpngate", Backend.SSTP, "sstp", f"node-{n}.example.invalid", "",
            443, "tcp", f"Тестовый узел {n}", "DE", hints=(("speed", "1000"),))
    for n in range(2000)
]
original_replace = path_module.os.replace

for run in range(1, 4):
    for measure in ("cpu", "heap"):
        with tempfile.TemporaryDirectory(dir=work) as directory:
            store = PoolStore(Paths(Path(directory)), strict_reads=True)
            status_fields = ("success", "limited")
            samples = {kind: [] for kind in status_fields}
            assert store.commit(ProviderResult("vpngate", Status.SUCCESS, variants, 100))
            writes = []

            def record(source, target, *args, **kwargs):
                file = Path(source)
                if file.name.startswith(".") and file.suffix == ".tmp":
                    writes.append(file.stat().st_size)
                return original_replace(source, target, *args, **kwargs)

            path_module.os.replace = record
            try:
                for index in range(1, 6):
                    when = 100 + 60 * index
                    polls = (
                        ("success", ProviderResult("vpngate", Status.SUCCESS, variants, when)),
                        ("limited", ProviderResult("vpngate", Status.RATE_LIMITED,
                                                   retrieved_at=when + 1)),
                    )
                    for kind, result in polls:
                        if measure == "heap":
                            tracemalloc.start()
                        writes.clear()
                        began = time.process_time()
                        try:
                            accepted = store.commit(result)
                            elapsed = time.process_time() - began
                            peak = tracemalloc.get_traced_memory()[1] if measure == "heap" else None
                        finally:
                            if measure == "heap":
                                tracemalloc.stop()
                        assert accepted == (kind == "success")
                        samples[kind].append((sum(writes), peak if measure == "heap" else elapsed))
            finally:
                path_module.os.replace = original_replace
            current = store.snapshot("vpngate")
            assert current["last_attempt"]["status"] == "RATE_LIMITED"
            assert current["retrieved_at"] == 400 and len(current["variants"]) == 2000
            assert [store.snapshot("vpngate", n)["retrieved_at"] for n in range(1, 4)] == [340, 280, 220]
            for kind, values in samples.items():
                row = {"revision": revision, "series": run, "status": kind, "metric": measure,
                       "written_bytes": sum(volume for volume, _ in values),
                       "median": statistics.median(value for _, value in values)}
                print(json.dumps(row))
PYTHON
done
~~~

## Отчёт

Опубликуйте `docs/reports/<UTC>_r27-freepool-catalog-write.md` в
`docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и
SHA-256 бандла, ОС, `PIN`, `WRITE`, `REFRESH`, `CONCURRENT`, `REGRESSION`,
`BENCH_JSON`, результаты трёх серий на каждом SHA, числа тестов и
первую обезличенную ошибку. Память в `BENCH_JSON` указывайте в байтах,
CPU в секундах. Синтетические каталоги и JUnit оставьте в тестовом префиксе.
