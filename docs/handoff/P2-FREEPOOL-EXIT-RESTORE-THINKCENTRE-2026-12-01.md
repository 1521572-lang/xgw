# ThinkCentre · P2 · восстановление выхода FreePool после старта демона

На родителе ThinkCentre принял выделение политики выбора выхода и повтор операции после отказа API Xray при смене активного сервера. Новый кандидат откладывает фиксацию восстановленного выхода до ответа API. Проверить на Ubuntu 24.04 LTS отказ первого закрепления и успешный повтор при наличии и отсутствии локального файла применённой конфигурации. Все сетевые действия в тестах подменены. Штатные службы используются для контрольного чтения. [Отчёт по родителю](https://github.com/1521572-lang/xgw/blob/8bd701fc9d1ef2e994a09ebf0be896066008de97/docs/reports/2026-12-01T184341Z_p2-freepool-exit-selection.md)

Исполнитель — DeepSeek Harness на ThinkCentre. Задание готово к ручному запуску от обычной учётной записи. Автозапуск требует регистрации рецептуры, которая сравнивает два закреплённых дерева и выполняет проверки восстановления выхода FreePool.

| Поле | Закрепление |
| --- | --- |
| Кандидат | `85acfb150931e4e55eb0603f506edae567aab886` |
| Родитель | `6f924fa55f7c2093fda9b76ae14db714ef943f54` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/freepool-exit-restore-20261201` |
| SHA-256 бандла | `6df1d9500c108d75d1b105655b80dde18c210994a7fffa9c3c704941a15b8227` |

[Бандл кандидата](artifacts/xgw-freepool-exit-restore.bundle)

## 1. Закрепить оба дерева

Начать в Bash из имеющегося полного клона XGW. При расхождении PIN опубликовать первое расхождение и завершить проверку до запуска кода.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-restore.XXXXXXXX)
TREE=$D/candidate
BASELINE=$D/baseline
mkdir "$TREE" "$BASELINE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin docs/thinkcentre-updates
PUBLISHED=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P2-FREEPOOL-EXIT-RESTORE-THINKCENTRE-2026-12-01.md
TASK=$(git -C "$REPO" log -1 --format=%H "$PUBLISHED" -- "$card")
bundle=docs/handoff/artifacts/xgw-freepool-exit-restore.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 6df1d9500c108d75d1b105655b80dde18c210994a7fffa9c3c704941a15b8227 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git \
        refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/freepool-exit-restore-20261201
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = 85acfb150931e4e55eb0603f506edae567aab886
test "$PARENT" = 6f924fa55f7c2093fda9b76ae14db714ef943f54
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
git -C "$D/git" archive "$PARENT" | tar -xf - -C "$BASELINE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## 2. Сравнить прежние контракты и проверить восстановление

Использовать Python 3.12 с pytest. Указать абсолютный путь к подготовленной среде в `XGW_TEST_PYTHON`. При отказе фазы выполнить остальные доступные.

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
filter='not test_freepool_exit_retries_after_xray_api_failure and not test_pool_boot_pin_is_retried_without_publishing_a_switch'
phase BASELINE "$BASELINE" 14m "${pytest_run[@]}" --junitxml="$D/baseline.xml" -k "$filter" "${shared[@]}"
phase CURRENT "$TREE" 14m "${pytest_run[@]}" --junitxml="$D/current.xml" -k "$filter" "${shared[@]}"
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
    tests/test_freepool_exit_selection.py \
    tests/test_freepool_traffic.py::test_freepool_exit_retries_after_xray_api_failure \
    tests/test_freepool_traffic.py::test_pool_boot_pin_is_retried_without_publishing_a_switch \
    tests/test_freepool_traffic.py::test_pool_server_after_restart_is_not_announced_again
phase RELEASE "$TREE" 8m "${pytest_run[@]}" --junitxml="$D/release.xml" tests/test_build_release.py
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

| Фаза | Критерий |
| --- | --- |
| PIN | Бандл, кандидат, родитель и оба дерева совпали с закреплением. |
| BASELINE / CURRENT / PARITY | В обоих прогонах прошли 308 общих тестов. Идентификаторы и исходы совпали. |
| RECOVERY | 15 из 15. При отказе первого закрепления сохранены прежние метаданные и ожидающий восстановления выход. Свойства подтверждённого выхода и события переключения не меняются. Следующий шаг закрепляет прежний выход один раз, с файлом конфигурации и без него. Подтверждены прежние проверки pin и unpin, обычное восстановление и матрица правил выбора. |
| RELEASE | 17 из 17 контрактов сборки. |
| HOST_FIELDS | MATCH по доступным полям одних и тех же служб. |

## 3. Опубликовать отчёт

При любом исходе опубликовать один обезличенный Markdown `docs/reports/<UTC>_p2-freepool-exit-restore.md` в `docs/thinkcentre-updates`. Включить SHA задания, кандидата, родителя и SHA-256 бандла, ОС, фазовые исходы, окно UTC и первое расхождение. Указать пропуски и причины. Журналы, JUnit и значения полей юнитов оставить в приватном каталоге. Вернуть ссылку и SHA отчёта.
