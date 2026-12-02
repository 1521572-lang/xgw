# ThinkCentre · P2 · закрепление FreePool после сбоев Xray и SQLite

Объединённый кандидат сохраняет прежний выход после перезапуска Xray и повторяет запись в SQLite на следующем обычном шаге после ошибки. Проверить порядок действий, если Xray успевает перезапуститься, пока запись ещё заблокирована. В отдельных отчётах прошли сценарии перезапуска и сохранения. В прогоне SQLite поля активного слота sing-box изменились во время штатной смены поколения рабочего шлюза. [Отчёт Xray](https://github.com/1521572-lang/xgw/blob/8342d8d560fd85f44efd208e8c9b6f2a0765d215/docs/reports/2026-12-02T094537Z_p2-freepool-pin-generation.md) · [Отчёт SQLite](https://github.com/1521572-lang/xgw/blob/c9c857edc77494b262777543a26bf9f65643f381/docs/reports/2026-12-02T103252Z_p2-freepool-pin-persistence.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `c997182f8116c6ae450d6a34b43073260db0e4f8` |
| Родитель для сравнения | `4aa4dae8d0362ab1d30a307cd2208064635f964b` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/freepool-pin-combined-20261202` |
| SHA-256 бандла | `3b699e8f48054f2bf2700901f90a323eb00c62ff1b5fd1b0700b6c58b1f90aeb` |

[Бандл кандидата](artifacts/xgw-freepool-pin-combined.bundle)

DeepSeek Harness выполняет задание вручную на ThinkCentre с Ubuntu 24.04 LTS от обычной учётной записи в приватном каталоге. Для автоматической очереди требуется зарегистрировать рецептуру парного прогона, проверки SQLite и отдельного процесса Xray. Штатные службы используются для чтения снимков. Фаза LIVE запускает отдельный Xray с синтетическим конфигом на loopback. Нужен Python 3.12 с PyQt6 и зависимостями из `tests/requirements-ci.txt`. При нестандартном пути к Xray задать `XGW_ACCEPTANCE_XRAY_BIN` абсолютным путём к бинарнику.

## 1. Закрепить оба дерева

Запустить в Bash из имеющегося полного клона XGW. При отказе PIN опубликовать причину, остальные фазы отметить `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-pool-pin.XXXXXXXX)
TREE=$D/candidate
BASE=$D/baseline
mkdir "$TREE" "$BASE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin docs/thinkcentre-updates
card=docs/handoff/P2-FREEPOOL-PIN-COMBINED-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H FETCH_HEAD -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-freepool-pin-combined.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 3b699e8f48054f2bf2700901f90a323eb00c62ff1b5fd1b0700b6c58b1f90aeb "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/freepool-pin-combined-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = c997182f8116c6ae450d6a34b43073260db0e4f8
test "$PARENT" = 4aa4dae8d0362ab1d30a307cd2208064635f964b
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
shared=( tests/test_freepool_traffic.py tests/test_daemon.py tests/test_daemon_main.py tests/test_speed.py tests/test_store.py )
phase BASELINE "$BASE" 14m "${pytest_run[@]}" --junitxml="$D/baseline.xml" \
    -k 'not (test_freepool_pin_persistence_ or test_set_meta_rolls_back_after_blocked_commit or test_freepool_pin_combined_)' "${shared[@]}"
phase CURRENT "$TREE" 14m "${pytest_run[@]}" --junitxml="$D/current.xml" \
    -k 'not (test_freepool_pin_persistence_ or test_set_meta_rolls_back_after_blocked_commit or test_freepool_pin_combined_)' "${shared[@]}"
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
phase RECONCILE "$TREE" 5m "${pytest_run[@]}" --junitxml="$D/reconcile.xml" \
    -k 'test_freepool_pin_generation_ or test_freepool_speed_requires_the_current_xray_run or test_freepool_pin_persistence_ or test_set_meta_rolls_back_after_blocked_commit or test_freepool_pin_combined_' \
    tests/test_freepool_traffic.py tests/test_daemon.py tests/test_store.py
xray=${XGW_ACCEPTANCE_XRAY_BIN:-/opt/xgw/xray/xray}
if [[ ! -x "$xray" && -z "${XGW_ACCEPTANCE_XRAY_BIN:-}" ]]; then
    xray=$(command -v xray || true)
fi
if [[ -f "$xray" && -x "$xray" ]]; then
    xray=$(realpath -- "$xray")
    phase XRAY_VERSION "$TREE" 10s "$xray" version
    phase LIVE "$TREE" 2m env "XGW_XRAY_BIN=$xray" "${pytest_run[@]}" --junitxml="$D/live.xml" \
        tests/test_api_integration.py::test_freepool_pin_generation_with_real_xray_restart
else
    echo XRAY_VERSION=BLOCKED_DEPENDENCY
    echo LIVE=BLOCKED_DEPENDENCY
fi
phase RELEASE "$TREE" 8m "${pytest_run[@]}" --junitxml="$D/release.xml" tests/test_build_release.py
phase UNIT_CI "$TREE" 70m bash tests/run_unit_ci.sh "$PY" "$D/ci"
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
| BASELINE / CURRENT / PARITY | Прогоны завершились кодом 0. Идентификаторы и исходы общей выборки совпали на родителе и кандидате. |
| RECONCILE | 11 из 11 без пропусков. Повторить пять проверок поколения Xray и пять проверок SQLite, включая реальную блокировку фиксации. В сочетанном сценарии первая запись заблокирована, Xray перезапускается, демон ждёт проб и повторно закрепляет выход. После снятия блокировки очередной шаг записывает его один раз. Вызовов Xray ровно два, дополнительных событий и переключений в дневнике нет. |
| LIVE | Один пройденный тест без пропусков. Указать версию Xray. После перезапуска отдельного процесса override исчезает, возвращается после проб, байты и mtime тестового конфига совпадают. |
| RELEASE | Все 17 контрактов сборки прошли. |
| UNIT_CI | Код 0, валидные JUnit и coverage XML, четыре Qt-группы. Указать число успешных и пропущенных тестов, причины пропусков и покрытие строк и ветвей. При повторе указать причину и оба исхода. |
| HOST_FIELDS | MATCH по снимкам до и после. При DIFFER указать службы, названия отличающихся полей и установленную причину. Если шлюз штатно сменил поколение, сохранить DIFFER и отдельно указать исходы технических фаз. |

## 3. Опубликовать результат

При любом исходе опубликовать один обезличенный Markdown `docs/reports/<UTC>_p2-freepool-pin-combined.md` в `docs/thinkcentre-updates`. Указать ID задания `P2-FREEPOOL-PIN-COMBINED-THINKCENTRE-2026-12-02`, SHA задания, кандидата, родителя и SHA-256 бандла, ОС, окно UTC, исход каждой фазы и первое расхождение. При недоступной записи или зависимостях указать `BLOCKED_ACCESS` или `BLOCKED_DEPENDENCY` для соответствующих фаз. Сырые журналы, JUnit, coverage и значения полей юнитов остаются в приватном каталоге. Вернуть ссылку и SHA отчёта.
