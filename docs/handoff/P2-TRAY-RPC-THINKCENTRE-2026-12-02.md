# ThinkCentre · XGW-206 · отзывчивость Qt-трея при задержке RPC

Опрос состояния и команды трея выполняются в фоновых потоках. Qt обрабатывает события, пока RPC ждёт ответа. Повторный щелчок по занятой команде подавляется. После команды новый опрос защищён от запоздавшего ответа прежнего запроса. Родитель принят на ThinkCentre в проверке передачи результата netmon при reload. [Отчёт по родителю](https://github.com/1521572-lang/xgw/blob/9904b6b3d64118b3e033b289dac8f1d94ce0e458/docs/reports/2026-12-02T122500Z_p2-netmon-reload.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `cbc3ba67d0a163a801be5bf7b5aa25e9db03df0a` |
| Родитель для сравнения | `fe2914fcdfdf7b82d446cbe85d5b5d004f9733ee` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/tray-rpc-20261202` |
| SHA-256 бандла | `2f27fad74619da61cf2aa36c1f55cb4c17dc333bb4821800e8c684875165348c` |

[Бандл кандидата](artifacts/xgw-p2-tray-rpc.bundle)

DeepSeek Harness запускает приёмку вручную на ThinkCentre с Ubuntu 24.04 LTS от обычной учётной записи в приватном каталоге. PyQt6 работает в режиме offscreen, тестовая панель слушает loopback и использует синтетический токен. Штатные службы используются для чтения снимков. Для автозапуска парного сравнения и отдельной выборки RPC требуется зарегистрировать рецептуру на ThinkCentre.

## 1. Закрепить оба дерева

Запустить в Bash из имеющегося полного клона XGW. При отказе PIN опубликовать причину, остальные фазы отметить `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-tray-rpc.XXXXXXXX)
TREE=$D/candidate
BASE=$D/baseline
mkdir "$TREE" "$BASE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin docs/thinkcentre-updates
card=docs/handoff/P2-TRAY-RPC-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H FETCH_HEAD -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p2-tray-rpc.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 2f27fad74619da61cf2aa36c1f55cb4c17dc333bb4821800e8c684875165348c "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/tray-rpc-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = cbc3ba67d0a163a801be5bf7b5aa25e9db03df0a
test "$PARENT" = fe2914fcdfdf7b82d446cbe85d5b5d004f9733ee
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
git -C "$D/git" archive "$PARENT" | tar -xf - -C "$BASE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## 2. Прогнать фазы в одном сеансе

Укажи абсолютный путь к Python 3.12 с PyQt6 и зависимостями тестов в `XGW_TEST_PYTHON`. При отказе одной фазы выполни остальные доступные фазы и сохрани их коды.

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
shared=( tests/test_tray.py tests/test_gui_qt.py )
phase BASELINE "$BASE" 10m "${pytest_run[@]}" --junitxml="$D/baseline.xml" \
    -k 'not test_tray_qt_' "${shared[@]}"
phase CURRENT "$TREE" 10m "${pytest_run[@]}" --junitxml="$D/current.xml" \
    -k 'not test_tray_qt_' "${shared[@]}"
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
phase TRAY_RPC "$TREE" 3m "${pytest_run[@]}" --junitxml="$D/tray-rpc.xml" \
    -k 'test_tray_qt_' tests/test_gui_qt.py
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

| Фаза | Критерий PASS |
| --- | --- |
| BASELINE / CURRENT / PARITY | Прогоны завершились кодом 0. Все идентификаторы и исходы общей выборки трея и окна Qt совпали на родителе и кандидате. Указать пропуски и первое расхождение, если оно есть. |
| TRAY_RPC | 3 из 3 без пропусков. Qt обрабатывает таймер, пока запросы ожидают ответа. За повторный щелчок уходит одна команда. Свежий снимок остаётся после более позднего старого ответа. Реальный тайм-аут HTTP на loopback показывает предупреждение и запускает повторный опрос. Ответ после закрытия не меняет трей. |
| RELEASE | Все 17 контрактов сборки прошли. |
| HOST_FIELDS | MATCH по снимкам до и после. При DIFFER указать службы, названия отличающихся полей и установленную причину. При недоступных полях указать UNAVAILABLE. |

## 3. Опубликовать результат

При любом исходе опубликовать один обезличенный Markdown `docs/reports/<UTC>_p2-tray-rpc.md` в `docs/thinkcentre-updates`. Указать ID задания `P2-TRAY-RPC-THINKCENTRE-2026-12-02`, SHA задания, кандидата, родителя и SHA-256 бандла, ОС, версию Qt, окно UTC, исход каждой фазы и первое расхождение. При недоступной записи или зависимостях отметить `BLOCKED_ACCESS` или `BLOCKED_DEPENDENCY` для соответствующих фаз. Сырые журналы, JUnit, значения токенов и полей юнитов остаются в приватном каталоге. Вернуть ссылку и SHA отчёта.
