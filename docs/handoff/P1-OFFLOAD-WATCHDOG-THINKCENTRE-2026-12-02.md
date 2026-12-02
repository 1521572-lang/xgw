# ThinkCentre · XGW-108 · восстановление offload первым шагом watchdog

Проверить, что первый шаг нового демона восстанавливает исходные флаги при выключенном Engine и без конфига Xray. Прервать прежний процесс через SIGKILL после первого изменения или после полного отключения offload. В каждом случае снимок должен существовать до первого `ethtool -K`. После восстановления сравнить флаги тестовой и контрольной пары veth. Повтор восстановления должен быть безопасен. [Предыдущая приёмка offload](https://github.com/1521572-lang/xgw/blob/59a315024580ef4f9303a1e65b5643454b80ba99/docs/reports/2026-12-02T160635Z_p1-offload-recovery.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `e6841574c051ad2da405ef51aa219baa67cdac55` |
| Родитель | `13020977a7116f99d425f36efa066349bbd90337` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/offload-watchdog-20261202` |
| SHA-256 бандла | `8a48ec6bafd6b3aa6f7df20f94d70ba88b4dfb0e6997a3632dde3bf46756a788` |

[Бандл кандидата](artifacts/xgw-p1-offload-watchdog.bundle)

DeepSeek Harness выполняет один ручной прогон на ThinkCentre с Ubuntu 24.04 LTS. Контракты используют временные файлы и подставные системные команды. Привилегированная фаза создаёт две пары veth в новом сетевом пространстве. Скрипт проверяет идентификатор пространства до создания интерфейсов. Проверка вызывает настоящий `Daemon.tick()` в тестовом префиксе с подставным статусом воркера и отключённой сборкой Xray. `ip` и `ethtool` работают с тестовыми интерфейсами. Рабочие службы используются для контрольного чтения. Для автозапуска нужна регистрация привилегированной фазы и группы контрактов на ThinkCentre.

## 1. Закрепить дерево кандидата

Запустить в Bash из имеющегося полного клона XGW. При отказе PIN опубликовать причину, остальные фазы отметить `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-offload.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-OFFLOAD-WATCHDOG-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-offload-watchdog.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 8a48ec6bafd6b3aa6f7df20f94d70ba88b4dfb0e6997a3632dde3bf46756a788 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/offload-watchdog-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = e6841574c051ad2da405ef51aa219baa67cdac55
test "$PARENT" = 13020977a7116f99d425f36efa066349bbd90337
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## 2. Прогнать фазы

Укажи абсолютный путь к Python 3.12 с pytest в `XGW_TEST_PYTHON`. При ошибке отдельной фазы выполни доступные фазы и сохрани их коды. Если точная команда `sudo -n` требует пароль, запроси его в окне или отметь фазу `BLOCKED_ACCESS`.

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
cd "$TREE"
phase() {
    local label=$1 rc=0
    shift
    mkdir -p "$D/$label"/{home,tmp,run}
    chmod 0700 "$D/$label/run"
    env -i PATH=/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C.UTF-8 HOME="$D/$label/home" \
        TMPDIR="$D/$label/tmp" XDG_RUNTIME_DIR="$D/$label/run" \
        XGW_ROOT="$D/$label/xgw" PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        timeout -k 10s 5m "$@" >"$D/$label/log" 2>&1 || rc=$?
    printf '%s_RC=%d\n' "$label" "$rc"
}
pytest_run=( "$PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q -rs )
phase CONTRACTS "${pytest_run[@]}" --junitxml="$D/contracts.xml" tests/test_nfqws2.py \
    tests/test_daemon.py -k 'test_nfqws2 or nfq or desync'
cat >"$D/offload-lab.sh" <<'BASH'
set -euo pipefail
D=$1 TREE=$2 PY=$3
test "$(readlink /proc/self/ns/net)" != "$4"
export HOME="$D" TMPDIR="$D" PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C.UTF-8
export PYTHONPATH="$TREE/src:$TREE/tests"
ip link add lab0 type veth peer name lab1
ip link add control0 type veth peer name control1
for dev in lab0 lab1 control0 control1; do ip link set "$dev" up; done
cat >"$D/offload-lab.py" <<'PYTHON'
import json
import os
import signal
import sys
from pathlib import Path

from test_daemon import Harness
from xgw import nfqws2
from xgw.config import Config
from xgw.net import cmd
from xgw.paths import Paths

state, mode, action = sys.argv[1:]
root = Path(state)
paths = Paths(root / "gateway")
journal = paths.run / nfqws2.OFFLOAD_JOURNAL

def flags(device):
    output = cmd.run(["ethtool", "-k", device])
    return {name: flag.enabled for name, flag in nfqws2.Offload.parse(output).items()}

def saved_flags():
    return json.loads((root / "baseline.json").read_text())

def runner(argv, **kwargs):
    if argv[:1] == ["systemctl"]:
        assert argv == ["systemctl", "is-active", nfqws2.UNIT], argv
        return "inactive"
    if argv[:2] == ["ethtool", "-K"]:
        assert argv[2] == "lab0"
        assert json.loads(journal.read_text())["flags"] == saved_flags()["lab0"]
        if action == "crash" and mode == "partial":
            cmd.run(argv[:5], **kwargs)
            os.kill(os.getpid(), signal.SIGKILL)
    return cmd.run(argv, **kwargs)

if action == "baseline":
    before = {name: flags(name) for name in ("lab0", "control0")}
    assert any(before["lab0"][name] for name in nfqws2.OFFLOADS if name in before["lab0"])
    (root / "baseline.json").write_text(json.dumps(before))
elif action == "crash":
    nfqws2.Offload(runner, journal=journal).disable("lab0")
    os.kill(os.getpid(), signal.SIGKILL)
else:
    before = saved_flags()
    assert journal.is_file()
    assert flags("lab0") != before["lab0"]
    assert flags("control0") == before["control0"]
    paths.ensure()
    daemon = Harness(Config(), paths)
    runtime = daemon._nfqws2.runtime
    runtime.runner = runtime.offload.runner = runner
    daemon._refresh = lambda *_args, **_kwargs: None
    try:
        assert daemon.cfg.zapret2.engine == "off"
        assert not paths.xray_config_file.exists()
        for _ in range(2):
            daemon.tick()
            assert {name: flags(name) for name in before} == before
            assert not journal.exists() and not paths.xray_config_file.exists()
        assert daemon._nfq_view == {"state": "off", "reason": "off"}
    finally:
        daemon.store.close()
    print(f"OFFLOAD_WATCHDOG={mode} PASS", flush=True)
PYTHON
for mode in partial complete; do
    mkdir "$D/$mode"
    "$PY" -B -P "$D/offload-lab.py" "$D/$mode" "$mode" baseline
    rc=0
    "$PY" -B -P "$D/offload-lab.py" "$D/$mode" "$mode" crash || rc=$?
    test "$rc" = 137
    "$PY" -B -P "$D/offload-lab.py" "$D/$mode" "$mode" recover
done
BASH

run_netns() {
    local rc=0 tool
    for tool in sudo unshare ip ethtool; do
        if ! command -v "$tool" >/dev/null; then
            echo RECOVERY=BLOCKED_DEPENDENCY
            return
        fi
    done
    uname -r >"$D/kernel-version"
    LC_ALL=C sudo -n -- /usr/bin/timeout -k 10s 3m /usr/bin/unshare --net --propagation private \
        /usr/bin/bash "$D/offload-lab.sh" "$D" "$TREE" "$PY" "$(readlink /proc/self/ns/net)" \
        >"$D/offload.log" 2>&1 || rc=$?
    printf 'RECOVERY_RC=%d\n' "$rc"
    if grep -Eq '^sudo: .*password is required|^sudo: .*not allowed|^sudo: .*not in the sudoers|^unshare: .*Operation not permitted' \
            "$D/offload.log"; then
        echo RECOVERY=BLOCKED_ACCESS
    elif (( rc == 0 )) && grep -Fxq 'OFFLOAD_WATCHDOG=partial PASS' "$D/offload.log" &&
         grep -Fxq 'OFFLOAD_WATCHDOG=complete PASS' "$D/offload.log"; then
        echo RECOVERY=PASS
    else
        echo RECOVERY=FAIL
    fi
}
run_netns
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
| CONTRACTS | Прошли 41 тест без пропусков. Привести число подтестов, если установленный pytest их показывает. Подтверждены запись снимка до первого изменения, отказ при недоступном или повреждённом снимке, сохранение снимка при неудаче, неприменение к одноимённой замене и восстановление после остановки старого обработчика до появления конфига Xray. |
| RECOVERY | Оба маркера PASS. В каждом прогоне первый процесс завершён SIGKILL, флаги до восстановления отличаются от исходных, первый шаг нового демона восстановил их и убрал снимок после сверки. Engine выключен, конфиг Xray отсутствует до и после шага. Контрольная пара сохранила свои флаги. Повтор восстановления оставил обе пары в исходном состоянии. |
| HOST_FIELDS | `MATCH` по снимкам до и после. При `DIFFER` указать службы, названия отличающихся полей и установленную причину. При недоступных полях указать `UNAVAILABLE`. |

## 3. Опубликовать результат

При любом исходе опубликовать обезличенный Markdown `docs/reports/<UTC>_p1-offload-watchdog.md` в `docs/thinkcentre-updates`. Указать ID `P1-OFFLOAD-WATCHDOG-THINKCENTRE-2026-12-02`, SHA задания, кандидата, родителя и SHA-256 бандла, ОС, версию ядра, исходные флаги временных интерфейсов без аппаратных адресов, время UTC, исход каждой фазы и первое расхождение. Привести числа успешных и пропущенных проверок. Недоступную зависимость отметить `BLOCKED_DEPENDENCY`, недоступную операцию записи или чтения — `BLOCKED_ACCESS`. Рабочие журналы, JUnit, значения полей юнитов и сведения о рабочих интерфейсах оставить в приватном каталоге. Вернуть ссылку и SHA отчёта.
