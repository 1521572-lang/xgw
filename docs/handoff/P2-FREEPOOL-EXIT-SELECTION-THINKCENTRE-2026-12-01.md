# ThinkCentre · P2 · выбор активного выхода FreePool

Новый кандидат выделяет выбор активного выхода из шага демона. Модуль принимает живых кандидатов, ручной выбор и параметры удержания. Демон по-прежнему применяет решение через API Xray и сохраняет подтверждённый выбор для панели и дневника. За один проход проверить совпадение действующих контрактов с родителем и отдельные сценарии отказа при закреплении и снятии закрепления.

На родителе `e941b509` ThinkCentre принял доставку учётных данных SSTP. Прошли 253 теста FreePool, 17 контрактов поставки и 3 655 тестов полного набора. Нативную фазу выполнили от root в изоляции по разрешению владельца. Вход на внешний сервер и трафик по туннелю остаются в M2б.3. [Основной отчёт](https://github.com/1521572-lang/xgw/blob/caede03811cb9c1e399ece86b116d2a46b90e52e/docs/reports/2026-12-01T174725Z_p2-freepool-sstp-credentials.md) · [Нативная фаза](https://github.com/1521572-lang/xgw/blob/d50dde16254821bcb33caf77020b233cf43a4f46/docs/reports/2026-12-01T175008Z_p2-freepool-sstp-credentials-root.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `6f924fa55f7c2093fda9b76ae14db714ef943f54` |
| Родитель для сравнения | `e941b5091afa616ec724fdb1b348be3d3fe91a9d` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/freepool-exit-selection-20261201` |
| SHA-256 бандла | `bc16e3866692cb93e3f18da1b704fc4a49158dc2b971450fb900bf321de506cf` |

[Бандл кандидата](artifacts/xgw-freepool-exit-selection.bundle)

Исполнитель — тестовая модель на ThinkCentre с Ubuntu 24.04 LTS. Все фазы идут от обычной учётной записи в приватных префиксах. В контрактах верхнего уровня используется подставное API Xray. Штатные службы нужны только для контрольного чтения. Для полного набора использовать Python 3.12 с PyQt6 и зависимостями из `tests/requirements-ci.txt`.

## 1. Закрепить оба дерева

Запустить в Bash из имеющегося полного клона XGW. При расхождении PIN записать первый отказ и остановить исполнение кандидата.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-choice.XXXXXXXX)
TREE=$D/candidate
BASE=$D/baseline
mkdir "$TREE" "$BASE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin docs/thinkcentre-updates
card=docs/handoff/P2-FREEPOOL-EXIT-SELECTION-THINKCENTRE-2026-12-01.md
TASK=$(git -C "$REPO" log -1 --format=%H FETCH_HEAD -- "$card")
bundle=docs/handoff/artifacts/xgw-freepool-exit-selection.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' bc16e3866692cb93e3f18da1b704fc4a49158dc2b971450fb900bf321de506cf "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/freepool-exit-selection-20261201
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = 6f924fa55f7c2093fda9b76ae14db714ef943f54
test "$PARENT" = e941b5091afa616ec724fdb1b348be3d3fe91a9d
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
git -C "$D/git" archive "$PARENT" | tar -xf - -C "$BASE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## 2. Прогнать фазы в одном сеансе

Задать `XGW_TEST_PYTHON` абсолютным путём к Python среды приёмки. При отказе отдельного этапа запустить остальные доступные фазы и сохранить коды.

~~~bash
PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
snapshot() {
    local slots
    slots=$(systemctl list-units --plain --no-legend --state=active 'xgw-singbox*.service' |
            awk '{print $1}' | sort) || return 1
    systemctl show -p Id -p LoadState -p ActiveState -p SubState -p InvocationID \
        -p ExecMainStartTimestampMonotonic -p NRestarts \
        xgw.service xgw-xray.service $slots
}
host_before=0
snapshot >"$D/before" || host_before=$?

phase() {
    local label=$1 checkout=$2 limit=$3 rc=0
    shift 3
    mkdir -p "$D/$label"/{home,tmp,run}
    (
        cd "$checkout"
        env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 HOME="$D/$label/home" \
            TMPDIR="$D/$label/tmp" XDG_RUNTIME_DIR="$D/$label/run" XGW_ROOT="$D/$label/xgw" \
            PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
            timeout -k 10s "$limit" "$@"
    ) >"$D/$label/log" 2>&1 || rc=$?
    printf '%s_RC=%d\n' "$label" "$rc"
    printf '%s\n' "$rc" >"$D/$label/return-code"
}
pytest_run=( "$PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q -rs )
shared=( tests/test_freepool_traffic.py tests/test_daemon.py tests/test_daemon_main.py tests/test_speed.py )
phase BASELINE "$BASE" 14m "${pytest_run[@]}" --junitxml="$D/baseline.xml" \
    -k 'not test_freepool_exit_retries_after_xray_api_failure' "${shared[@]}"
phase CURRENT "$TREE" 14m "${pytest_run[@]}" --junitxml="$D/current.xml" \
    -k 'not test_freepool_exit_retries_after_xray_api_failure' "${shared[@]}"
if test "$(cat "$D/BASELINE/return-code")" = 0 && test "$(cat "$D/CURRENT/return-code")" = 0; then
    phase PARITY "$TREE" 1m "$PY" -B -P - "$D" <<'PY'
import sys
from pathlib import Path

from docs.helpers.acceptance_test_gate import read

root = Path(sys.argv[1])
before = read(root / "baseline.xml", root / "baseline")
after = read(root / "current.xml", root / "candidate")
different = [node for node in sorted(before.keys() | after.keys())
             if before.get(node) != after.get(node)]
if different:
    raise SystemExit(f"First different outcome: {different[0]} ({len(different)} total)")
print(f"PARITY=PASS cases={len(before)}")
PY
else
    echo PARITY=NOT_RUN
fi
phase POLICY "$TREE" 5m "${pytest_run[@]}" --junitxml="$D/policy.xml" \
    tests/test_freepool_exit_selection.py \
    tests/test_freepool_traffic.py::test_freepool_exit_retries_after_xray_api_failure
phase RELEASE "$TREE" 8m "${pytest_run[@]}" --junitxml="$D/release.xml" tests/test_build_release.py
phase UNIT_CI "$TREE" 50m bash tests/run_unit_ci.sh "$PY" "$D/ci"
host_after=0
snapshot >"$D/after" || host_after=$?
if (( host_before || host_after )) || ! grep -q '^LoadState=loaded$' "$D/before" ||
   grep -q '^LoadState=not-found$' "$D/before" "$D/after"; then
    echo HOST_FIELDS=UNAVAILABLE
elif cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DIFFER
fi
~~~

| Фаза | Критерий PASS |
| --- | --- |
| BASELINE / CURRENT / PARITY | Оба прогона и сравнение завершились кодом 0. Все прежние идентификаторы и исходы совпали. В отчёте указать количества и причины пропусков. Подтвердить сценарии ручного сервера, жизни без прыжков, замены по скорости, закрытия пула, реакции на YouTube и восстановления закрепления после перезапуска демона. |
| POLICY | 12 из 12 без пропусков. Матрица проверяет пустой набор, живой ручной сервер, предпочтение страны, порог выигрыша и границу удержания. Отказ Xray на `pin` и `unpin` сохраняет прежний выбор, сводку, метаданные и дневник. Успешный повтор публикует переход один раз. |
| RELEASE | Код 0 и результаты контрактов сборки. |
| UNIT_CI | Код 0, валидные JUnit и coverage XML, четыре Qt-группы. Привести прошедшие тесты, штатные пропуски и покрытие строк и ветвей. |
| HOST_FIELDS | MATCH по снимкам до и после. При DIFFER указать имя службы и поля без значения. |

## 3. Опубликовать результат

Опубликовать один обезличенный Markdown `docs/reports/<UTC>_p2-freepool-exit-selection.md` в `docs/thinkcentre-updates` при любом исходе. Указать SHA карточки, кандидата и родителя, SHA-256 бандла, ОС, окно UTC, таблицу фаз и первое расхождение. При недоступной зависимости указать `BLOCKED_DEPENDENCY` для её фазы. Сырые журналы, JUnit, coverage и значения полей штатных служб оставить в приватном каталоге. Вернуть ссылку и SHA отчёта.
