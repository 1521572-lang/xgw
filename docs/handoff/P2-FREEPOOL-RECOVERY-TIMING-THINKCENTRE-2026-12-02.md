# ThinkCentre · P2 · срочные перепроверки и обновление каталогов FreePool

Новый кандидат отсчитывает 5 минут молчания выхода и 30 минут между запросами на внеплановое обновление каталогов по монотонным часам. Первое подтверждённое закрытие пула запрашивает обновление сразу, если фоновые задачи разрешены. Перед планированием проверок демон сверяет срочную очередь с применённым составом. Если снятый выход вернулся в состав, время его молчания отсчитывается заново. При перечитывании настроек трафик через пул должен оставаться активным, чтобы сохранить историю молчания и срочность. Интервал обновления каталогов переносится при любом перечитывании настроек.

Родитель `8b9bd93e` принят на ThinkCentre. Паритет составил 312 из 312, ожидание первых проб 7 из 7. В полном непривилегированном наборе прошли 3 675 тестов, 42 штатно пропущены. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/fd239cb3928ba5970303c3ff22fca6aedc1e5dfa/docs/reports/2026-12-02T063920Z_p2-freepool-traffic-wait.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `a20f2a028566c5310b3a199f63dc59b2e95e7bdb` |
| Родитель для сравнения | `8b9bd93e000af41d74342fba35c6f5a62a7ed54b` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/freepool-recovery-timing-20261202` |
| SHA-256 бандла | `8c3d4138aefdebe4ecc7dddca2eb5ee9d7f4a81eadd52f9a964424a81007de80` |

[Бандл кандидата](artifacts/xgw-freepool-recovery-timing.bundle)

Исполнитель — тестовая модель на ThinkCentre с Ubuntu 24.04 LTS. Все фазы выполняются от обычной учётной записи в приватных префиксах. Часы, результаты проб и API Xray в целевых сценариях подставные. Для полного набора нужен Python 3.12 с PyQt6 и зависимостями из `tests/requirements-ci.txt`. Рабочий шлюз используется для чтения полей служб.

## 1. Закрепить оба дерева

Запустить в Bash из имеющегося полного клона XGW. При расхождении PIN записать первый отказ и остановить исполнение кандидата.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-pool-recovery.XXXXXXXX)
TREE=$D/candidate
BASE=$D/baseline
mkdir "$TREE" "$BASE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin docs/thinkcentre-updates
card=docs/handoff/P2-FREEPOOL-RECOVERY-TIMING-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H FETCH_HEAD -- "$card")
bundle=docs/handoff/artifacts/xgw-freepool-recovery-timing.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 8c3d4138aefdebe4ecc7dddca2eb5ee9d7f4a81eadd52f9a964424a81007de80 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/freepool-recovery-timing-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = a20f2a028566c5310b3a199f63dc59b2e95e7bdb
test "$PARENT" = 8b9bd93e000af41d74342fba35c6f5a62a7ed54b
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
    -k 'not test_freepool_recovery_timing_' "${shared[@]}"
phase CURRENT "$TREE" 14m "${pytest_run[@]}" --junitxml="$D/current.xml" \
    -k 'not test_freepool_recovery_timing_' "${shared[@]}"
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
phase RECOVERY "$TREE" 5m "${pytest_run[@]}" --junitxml="$D/recovery.xml" \
    -k 'test_freepool_recovery_timing_ or test_silent_pool_server_is_rechecked_out_of_turn' \
    tests/test_freepool_traffic.py tests/test_daemon.py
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
| BASELINE / CURRENT / PARITY | Прогоны и сравнение завершились кодом 0. Все прежние идентификаторы и исходы совпали. В отчёте указать количества и причины пропусков. Подтвердить прежние проверки ожидания первых проб, восстановления выхода и дневника перепроверок. |
| RECOVERY | 7 из 7 без пропусков. Проверить перевод системных часов в обе стороны, границы 300 и 1 800 с, закрытие на нулевой отметке монотонных часов, паузу и возобновление фоновых задач, удаление срочности и истории для снятого выхода до планирования фоновой работы, повторное появление выхода и перенос состояния при активном перечитывании настроек. Указать исход существующего сценария с подсчётом `rechecked`, `refreshed` и `dropped`. |
| RELEASE | Код 0 и результаты контрактов сборки. |
| UNIT_CI | Код 0, валидные JUnit и coverage XML, четыре Qt-группы. Привести прошедшие тесты, штатные пропуски и покрытие строк и ветвей. |
| HOST_FIELDS | MATCH по снимкам до и после. При DIFFER указать имя службы и поля без значения. |

## 3. Опубликовать результат

Опубликовать один обезличенный Markdown `docs/reports/<UTC>_p2-freepool-recovery-timing.md` в `docs/thinkcentre-updates` при любом исходе. Указать SHA карточки, кандидата и родителя, SHA-256 бандла, ОС, окно UTC, таблицу фаз и первое расхождение. При недоступной зависимости указать `BLOCKED_DEPENDENCY` для её фазы. Сырые журналы, JUnit, coverage и значения полей штатных служб оставить в приватном каталоге. Вернуть ссылку и SHA отчёта.
