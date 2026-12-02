# ThinkCentre · XGW-203 · результат netmon при перечитывании настроек

При перечитывании настроек новый watchdog получает текущую фоновую проверку и её результат. Проверить доставку результата до и после reload, отбрасывание устаревших результатов DNS, DERP и WAN и запись в SQLite из потока watchdog. Родитель принят на ThinkCentre в совместной проверке Xray и SQLite. [Отчёт по родителю](https://github.com/1521572-lang/xgw/blob/2d52d0e7939e6bf14286ecdab540a5a46889e88c/docs/reports/2026-12-02T113703Z_p2-freepool-pin-combined.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `fe2914fcdfdf7b82d446cbe85d5b5d004f9733ee` |
| Родитель для сравнения | `c997182f8116c6ae450d6a34b43073260db0e4f8` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/netmon-reload-20261202` |
| SHA-256 бандла | `1c7de0b78cc599a74535ee9f5808fc75b8077a8fcbb2eaaacb3531f288cc1e40` |

[Бандл кандидата](artifacts/xgw-p2-netmon-reload.bundle)

DeepSeek Harness выполняет один ручной прогон на ThinkCentre с Ubuntu 24.04 LTS от обычной учётной записи в приватном каталоге. В целевых сценариях сетевые ответы подставляются, SQLite локальная, штатные службы используются для чтения снимков. Автоматический запуск парного сравнения и отдельной выборки netmon требует регистрации рецептуры на ThinkCentre.

## 1. Закрепить оба дерева

Запустить в Bash из имеющегося полного клона XGW. При отказе PIN опубликовать причину, остальные фазы отметить `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-netmon.XXXXXXXX)
TREE=$D/candidate
BASE=$D/baseline
mkdir "$TREE" "$BASE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin docs/thinkcentre-updates
card=docs/handoff/P2-NETMON-RELOAD-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H FETCH_HEAD -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p2-netmon-reload.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 1c7de0b78cc599a74535ee9f5808fc75b8077a8fcbb2eaaacb3531f288cc1e40 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/netmon-reload-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = fe2914fcdfdf7b82d446cbe85d5b5d004f9733ee
test "$PARENT" = c997182f8116c6ae450d6a34b43073260db0e4f8
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
git -C "$D/git" archive "$PARENT" | tar -xf - -C "$BASE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## 2. Прогнать фазы в одном сеансе

Укажи абсолютный путь к Python среды приёмки в `XGW_TEST_PYTHON`. При отказе одной фазы выполни остальные доступные фазы и сохрани их коды.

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
shared=( tests/test_daemon.py tests/test_daemon_main.py tests/test_freepool_wan_epoch.py tests/test_tspu.py )
phase BASELINE "$BASE" 18m "${pytest_run[@]}" --junitxml="$D/baseline.xml" \
    -k 'not test_netmon_reload_' "${shared[@]}"
phase CURRENT "$TREE" 18m "${pytest_run[@]}" --junitxml="$D/current.xml" \
    -k 'not test_netmon_reload_' "${shared[@]}"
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
phase NETMON_RELOAD "$TREE" 5m "${pytest_run[@]}" --junitxml="$D/netmon-reload.xml" \
    -k 'test_netmon_reload_' tests/test_daemon.py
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
| BASELINE / CURRENT / PARITY | Прогоны завершились кодом 0. Все идентификаторы и исходы общей выборки совпали на родителе и кандидате. Указать число успешных и пропущенных тестов и первое расхождение, если оно есть. |
| NETMON_RELOAD | 6 из 6 без пропусков. Совместимый результат DNS до и после reload записывается один раз из потока watchdog. При смене DNS старый результат отбрасывается, новый прогон начинается без ожидания прежнего срока. При отключении и повторном включении DERP прежний результат отбрасывается, совместимый DNS доставляется. Для WAN проверить сохранение результата при прежних параметрах и повтор пробы при смене trace URL. |
| HOST_FIELDS | MATCH по снимкам до и после. При DIFFER указать службы, названия отличающихся полей и установленную причину. При недоступных полях указать UNAVAILABLE. |

## 3. Опубликовать результат

При любом исходе опубликовать один обезличенный Markdown `docs/reports/<UTC>_p2-netmon-reload.md` в `docs/thinkcentre-updates`. Указать ID задания `P2-NETMON-RELOAD-THINKCENTRE-2026-12-02`, SHA задания, кандидата, родителя и SHA-256 бандла, ОС, окно UTC, исход каждой фазы и первое расхождение. При недоступной записи или зависимостях указать `BLOCKED_ACCESS` или `BLOCKED_DEPENDENCY` для соответствующих фаз. Сырые журналы, JUnit, адреса и значения полей юнитов остаются в приватном каталоге. Вернуть ссылку и SHA отчёта.
