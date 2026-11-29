# ThinkCentre · P1 · восстановление прерванного обновления ядер

Проверить `11eb00ef389fc76b85b5af01e641ede265309cc2` на ThinkCentre с Ubuntu 24.04 LTS amd64. В одном проходе выполнить контракты, остановить стендовые процессы на двух стадиях обновления официальных Xray и sing-box и проверить автоматический повтор через временный пользовательский юнит systemd. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/7194c218b5d563d705d5f039770236d25a268fc2/docs/handoff/artifacts/xgw-p1-core-update-recovery.bundle) · [Отчёт об атомарном обновлении](https://github.com/1521572-lang/xgw/blob/20eb8f5928062f778b7d3a4a49264fa6730ad367/docs/reports/2026-11-29T182944Z_p1-core-atomic-update.md)

Flash сама выполняет все доступные фазы, при необходимости запрашивает терминал и отправляет один обезличенный отчёт при любом исходе. Использовать обычную учётную запись, отдельные префиксы и синтетические конфиги. Для временного юнита нужен доступ к пользовательскому менеджеру systemd. Штатные службы и их файлы входят только в контрольный снимок. Приёмка охватывает остановку процесса. Проверка перезагрузки хоста и рабочей смены ядра ведётся отдельно.

## Подготовка и контракты

Выполнять из полного клона в Bash. Если pytest находится в отдельной среде, задать XGW_TEST_PYTHON абсолютным путём к её Python. Если /var/tmp смонтирован с noexec, задать XGW_LAB_PARENT абсолютным путём к доступному каталогу с исполнением.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d "${XGW_LAB_PARENT:-/var/tmp}/xgw-core-recovery.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=11eb00ef389fc76b85b5af01e641ede265309cc2
ART=7194c218b5d563d705d5f039770236d25a268fc2
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
PY=/usr/bin/python3
TEST_PY=${XGW_TEST_PYTHON:-$PY}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-core-update-recovery.bundle" >"$D/code.bundle"
printf '%s  %s\n' 'db74715adce46b1e8b42072ed3966ad47a686f6738837cb46ed936791a61602c' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
mkdir "$D"/{tree,home,tmp}
git -C "$REPO" archive "$CODE" | tar -xf - -C "$D/tree"
cd "$D/tree"

host_fields() {
    local svc info binary
    for svc in xgw.service xgw-panel-read.service xgw-xray.service xgw-singbox.service \
               xgw-singbox-blue.service xgw-singbox-green.service; do
        info=$(timeout 5 systemctl show "$svc" -p LoadState -p ActiveState -p MainPID) ||
            [[ $info == *LoadState=not-found* ]] || return 1
        [[ $info == *LoadState=* && $info == *ActiveState=* && $info == *MainPID=* ]] || return 1
        printf '%s\n%s\n' "$svc" "$info"
    done
    for binary in /opt/xgw/xray/xray /opt/xgw/sing-box/sing-box; do
        if [[ -r $binary ]]; then sha256sum "$binary" || return 1;
        else printf '%s unreadable\n' "$binary"; fi
    done
}
before=0
host_fields >"$D/before" && before=1
stat -f -c 'LAB_FS=%T' "$D"

contracts=0
env -u XGW_XRAY_BIN HOME="$D/home" XGW_ROOT="$D/test-root" \
    PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 8s 18m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    -q -rfEs --tb=short --junitxml="$D/contracts.xml" \
    tests/test_cores.py tests/test_binary.py tests/test_singbox.py tests/test_ops.py tests/test_singbox_attestation.py tests/test_install.py \
    >"$D/contracts.log" 2>&1 || contracts=$?
printf 'CONTRACTS_RC=%s\n' "$contracts"
tail -n 18 "$D/contracts.log"
~~~

## Официальные бинарники и восстановление при SIGKILL

Сценарий прерывает обновление в отдельном префиксе сразу после первого обмена и после перемещения прежнего комплекта в .prev. Временный юнит в следующей фазе использует тот же сценарий и проверенные файлы.

~~~bash
cat >"$D/recovery_lab.py" <<'PYTHON'
import hashlib
import json
import os
import shutil
import signal
import sys
from pathlib import Path

workspace, core, mode = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
sys.path.insert(0, str(workspace / "tree" / "src"))
from xgw import config, cores
from xgw.generator import singbox as singbox_config, validate as xray_config
from xgw.paths import Paths, atomic_write_json
from xgw.sbcore import binary as singbox
from xgw.xraycore import binary as xray

paths = Paths(workspace / f"{core}-{mode}-root")
paths.ensure()
os.environ["XGW_ROOT"] = str(paths.root)
cfg = config.Config()

class OfflineAdapter:
    def configured(self):
        return False

    def restart(self):
        raise AssertionError("restart forbidden in this lab")

class OfflineXray(OfflineAdapter, cores.XrayAdapter):
    pass

class OfflineSingbox(OfflineAdapter, cores.SingboxAdapter):
    pass

current, previous = cores.core_dir(paths, core), cores.prev_dir(paths, core)
staging = current.with_name(current.name + ".new")
pending = current.with_name(current.name + ".pending.json")
active = cores.core_bin(paths, core)
prior = cores.baseline(core)
if core == "xray":
    loader, adapter, newer = xray, OfflineXray(cfg, paths), "26.11.9"
    conf_file = paths.xray_config_file
    validate_config = xray_config.validate_config
    conf = {"outbounds": [{"protocol": "freedom", "tag": "direct"}]}
else:
    loader, adapter, newer = singbox, OfflineSingbox(cfg, paths), "1.14.5"
    conf_file = paths.singbox_config_file
    validate_config = singbox_config.validate_config
    conf = {"outbounds": [{"type": "direct", "tag": "direct"}]}

def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()

def valid(path):
    ok, details = validate_config(conf, path)
    assert ok is True, details

prior_cache = workspace / f"{core}-original"
next_cache = workspace / f"{core}-candidate"
if mode == "prepare":
    for directory, version in ((prior_cache, prior), (next_cache, newer)):
        tag, path = loader.download_release(directory, version)
        assert tag == f"v{version}"
        assert cores.version_text(adapter.version(path)) == version
        valid(path)
    print(core, "OFFICIAL_CONFIG=PASS", prior, newer, flush=True)
    sys.exit(0)

job = cores.Job(cfg, paths, cores={core: adapter}, ways=[{}])

def copy_verified(dest, version, release, route):
    shutil.copytree(next_cache, dest)
    return release["tag"], dest / active.name

adapter.release = lambda version, route: {"tag": f"v{version}"}
adapter.download = copy_verified
original_digest = digest(prior_cache / active.name)
candidate_digest = digest(next_cache / active.name)

def prepare():
    shutil.copytree(prior_cache, current)
    atomic_write_json(conf_file, conf)
    return current.stat().st_ino

def kill_self():
    os.kill(os.getpid(), signal.SIGKILL)

def update_until_killed():
    if mode == "verified":
        job._accept_update = lambda *_: kill_self()
    else:
        exchange = cores._exchange_core_dirs

        def stop_after_exchange(first, second):
            exchange(first, second)
            kill_self()

        cores._exchange_core_dirs = stop_after_exchange
    raise SystemExit(job.run(core, "update", newer))

def check_recovery(expected, original_inode):
    assert not paths.cores_request_file.exists()
    assert cores.run_request(cfg, paths, job=job) == 0
    assert not pending.exists() and not staging.exists()
    state = cores.load_state(paths)
    assert state["job"]["action"] == "recover" and state["job"]["state"] == "ok"
    assert state[core]["accepted"] == expected
    assert state[core].get("watch_until", 0) == 0
    assert cores.version_text(adapter.version(active)) == expected
    valid(active)
    if expected == newer:
        assert state[core]["previous"] == prior
        assert previous.stat().st_ino == original_inode
        assert digest(previous / active.name) == original_digest
        assert digest(active) == candidate_digest
    else:
        assert not previous.exists()
        assert current.stat().st_ino == original_inode
        assert digest(active) == original_digest
    assert job.recover() == 0

if mode == "systemd":
    invocation = os.environ["INVOCATION_ID"]
    launch = workspace / "systemd-launch"
    invocation_record = workspace / "first-invocation"
    if launch.exists():
        original_inode = prepare()
        atomic_write_json(invocation_record, {"id": invocation, "inode": original_inode})
        launch.unlink()
        update_until_killed()
    first = json.loads(invocation_record.read_text(encoding="utf-8"))
    assert invocation != first["id"], "expected new systemd invocation"
    assert json.loads(pending.read_text())["phase"] == "activating"
    assert staging.stat().st_ino == first["inode"]
    check_recovery(prior, first["inode"])
    atomic_write_json(workspace / "systemd-result", {"status": "PASS"})
    print("RECOVERY_SYSTEMD=PASS", flush=True)
    sys.exit(0)

assert mode in {"activating", "verified"}
original_inode = prepare()
pid = os.fork()
if pid == 0:
    update_until_killed()
_, status = os.waitpid(pid, 0)
assert os.WIFSIGNALED(status) and os.WTERMSIG(status) == signal.SIGKILL
assert json.loads(pending.read_text())["phase"] == mode
assert digest(active) == candidate_digest
if mode == "activating":
    assert not previous.exists() and staging.stat().st_ino == original_inode
    expected = prior
else:
    assert not staging.exists() and previous.stat().st_ino == original_inode
    expected = newer
check_recovery(expected, original_inode)
print(core, "RECOVERY=PASS", mode, expected, flush=True)
if mode == "verified":
    assert job.run(core, "rollback") == 0
    assert current.stat().st_ino == original_inode and digest(active) == original_digest
    print(core, "ROLLBACK_AFTER_RECOVERY=PASS", flush=True)
PYTHON
for core in xray sing-box; do
    for mode in prepare activating verified; do
        rc=0
        env HOME="$D/home" TMPDIR="$D/tmp" timeout -k 10s 10m "$PY" -I -B \
            "$D/recovery_lab.py" "$D" "$core" "$mode" >"$D/$core.$mode.log" 2>&1 || rc=$?
        printf '%s_%s_RC=%s\n' "$core" "$mode" "$rc"
        if (( rc == 0 )); then grep -E '=(PASS|FAIL)' "$D/$core.$mode.log"; fi
        if [[ $mode == prepare ]] && (( rc != 0 )); then break; fi
    done
done
~~~

## Перезапуск временного пользовательского юнита

Юнит проверяет Restart=on-abnormal и дизъюнкцию условий. Первый запуск убирает стартовый файл и обрывается после обмена. Второй допустим по оставшемуся журналу и выполняет cores.run_request без запроса, как в штатной службе. PID и идентификаторы запусков оставить в приватном каталоге.

~~~bash
unit_rc=0
if [[ -d $D/xray-original && -d $D/xray-candidate && -n ${XDG_RUNTIME_DIR:-} ]] &&
        systemctl --user show-environment >/dev/null 2>&1; then
    (
        set -euo pipefail
        grep -Fx 'Type=oneshot' packaging/xgw-core.service >/dev/null
        grep -Fx 'Restart=on-abnormal' packaging/xgw-core.service >/dev/null
        grep -Fx 'ConditionPathExists=|/opt/xgw/xray.pending.json' packaging/xgw-core.service >/dev/null
        unit=xgw-core-recovery-${D##*.}.service
        unit_dir="$XDG_RUNTIME_DIR/systemd/user"
        mkdir -p -- "$unit_dir"
        unit_file="$unit_dir/$unit"
        (
            set -o noclobber
            cat >"$unit_file" <<UNIT
[Unit]
Description=XGW isolated recovery acceptance
ConditionPathExists=|$D/systemd-launch
ConditionPathExists=|$D/xray-systemd-root/opt/xgw/xray.pending.json
[Service]
Type=oneshot
Restart=on-abnormal
RestartSec=3s
TimeoutStartSec=45s
ExecStart="$PY" -I -B "$D/recovery_lab.py" "$D" xray systemd
UNIT
        ) || exit 1
        cleanup_unit() {
            systemctl --user stop "$unit" >/dev/null 2>&1 || true
            systemctl --user reset-failed "$unit" >/dev/null 2>&1 || true
            rm -f -- "$unit_file"
            systemctl --user daemon-reload >/dev/null
        }
        trap cleanup_unit EXIT
        touch "$D/systemd-launch"
        systemctl --user daemon-reload || exit 1
        systemctl --user start --no-block "$unit" || exit 1
        timeout 90s bash -c 'until [[ -s $1 ]]; do sleep 1; done' _ "$D/systemd-result" || unit_rc=$?
        journalctl --user -u "$unit" --no-pager -n 40 >"$D/systemd.log" 2>&1 || true
        exit "$unit_rc"
    ) || unit_rc=$?
    printf 'SYSTEMD_RC=%s\n' "$unit_rc"
    if (( unit_rc == 0 )); then echo RECOVERY_SYSTEMD=PASS; fi
else
    echo RECOVERY_SYSTEMD=NOT_RUN
fi

if host_fields >"$D/after" && (( before )) && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

| Фаза | Что включить в отчёт |
|---|---|
| PREP | SHA коммита с бандлом, кандидата, SHA-256 бандла, ОС, Python, pytest, тип ФС стенда. |
| CONTRACTS | Код выхода, время и passed/failed/skipped. По JUnit подтвердить `test_service_recovers_interrupted_update_without_a_request`, `test_recovery_completes_verified_update`, `test_recovery_accepts_legacy_activation_marker`, `test_recovery_preserves_the_journal_and_bundles_on_failure` и `test_core_jobs_cannot_overlap`. |
| OFFICIAL | По каждому ядру версии и проверка конфигов, исход SIGKILL в activating и verified, версия и inode после восстановления, отсутствие журнала и повтор без изменений, откат принятой версии. |
| SYSTEMD | Код выхода, прошёл ли второй запуск по журналу без очереди, очищен ли временный юнит. Если пользовательский менеджер недоступен, отметить NOT_RUN и привести причину. |
| HOST_FIELDS | Совпали ли поля служб и доступные хеши до и после. Указать, какие поля прочитать не удалось. |

При сбое фазы указать первый обезличенный сбой и продолжить независимые фазы. Сырые логи, PID и хеши рабочих бинарников оставить в приватном каталоге. `xgw cores recover` выполняет ручное восстановление. При несовпадении каталогов и журнала контракт проверяет сохранность комплектов и запись ошибки.

## Публикация

Flash публикует один обезличенный отчёт при любом исходе. Включить SHA карточки и кандидата, UTC, версии Ubuntu, Python, pytest и проверенных ядер, исходы фаз и агрегаты. Задать абсолютный путь к подготовленному Markdown в `REPORT_SRC`. Выполнить из полного клона XGW. При недостатке прав записи запросить доступ и повторить с тем же отчётом.

~~~bash
(
    set -euo pipefail
    umask 077
    [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
    ref=refs/heads/docs/thinkcentre-updates
    repo=$(git rev-parse --show-toplevel)
    pub=$(mktemp -d)
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p1-core-update-recovery.md
    export GIT_INDEX_FILE="$pub/index"
    local_ref=refs/xgw-report/$(basename "$pub")
    cleanup() {
        git -C "$repo" update-ref -d "$local_ref"
        rm -f -- "$GIT_INDEX_FILE"
        rmdir -- "$pub"
    }
    trap cleanup EXIT
    blob=$(git -C "$repo" hash-object -w -- "$REPORT_SRC")
    for i in 1 2 3; do
        git -C "$repo" fetch --quiet --no-tags --no-write-fetch-head origin "$ref:$local_ref"
        tip=$(git -C "$repo" rev-parse "$local_ref")
        if prev=$(git -C "$repo" rev-parse --verify "$tip:$file" 2>/dev/null); then
            [[ $prev == "$blob" ]] || exit 1
            printf 'PUBLISHED %s %s\n' "$tip" "$file"
            exit 0
        fi
        git -C "$repo" read-tree "$tip"
        git -C "$repo" update-index --add --cacheinfo "100644,$blob,$file"
        tree=$(git -C "$repo" write-tree)
        commit=$(git -C "$repo" -c user.name='XGW acceptance' \
            -c user.email='1521572-lang@users.noreply.github.com' \
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P1 interrupted core update recovery')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
