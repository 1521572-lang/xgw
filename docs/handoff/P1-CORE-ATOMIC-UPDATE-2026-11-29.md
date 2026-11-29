# ThinkCentre · P1 · атомарное обновление Xray и sing-box

Проверить кандидат `744276127d2a29136e08f274ec578a04a804ae22` на ThinkCentre с Ubuntu 24.04 LTS amd64. В одном проходе проверить обновление и откат обоих официальных ядер, сохранность прежнего комплекта при отказах и блокировку повторного запуска после принудительной остановки. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/29112193134469fe842ad9cf1b656bcb366a1b07/docs/handoff/artifacts/xgw-p1-core-atomic-update.bundle) · [Принятый откат](https://github.com/1521572-lang/xgw/blob/f181b046fda55fd4210dfc2f53468ae73a7db1c3/docs/reports/2026-11-29T180135Z_p1-core-rollback-exchange.md)

Flash сама выполняет доступные фазы, при необходимости запрашивает терминал и публикует один обезличенный отчёт при любом исходе. Использовать обычную учётную запись, временные префиксы и тестовые конфиги. Команды не требуют sudo. Требуются Python 3.12, pytest и доступ к официальным релизам GitHub. Сторонние процессы, systemd, рабочий XGW и файлы установленных ядер используются только для чтения полей контрольного снимка.

## Подготовка и контракты

Выполнять из полного клона в Bash. Если pytest находится в отдельной среде, задать XGW_TEST_PYTHON абсолютным путём к её Python. Если /var/tmp смонтирован с noexec, задать XGW_LAB_PARENT абсолютным путём к доступному каталогу с исполнением.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d "${XGW_LAB_PARENT:-/var/tmp}/xgw-core-update.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=744276127d2a29136e08f274ec578a04a804ae22
ART=29112193134469fe842ad9cf1b656bcb366a1b07
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
PY=/usr/bin/python3
TEST_PY=${XGW_TEST_PYTHON:-$PY}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-core-atomic-update.bundle" >"$D/code.bundle"
printf '%s  %s\n' '86f8e22a3a4e46be4366a7d023dab91eb8b2865e0e4fdd204b575d4763c5ac79' "$D/code.bundle" | sha256sum -c -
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

## Официальные бинарники и остановка стендового обновления

Для каждого ядра этот сценарий загружает исходную версию штатным загрузчиком. Затем команда Job.run скачивает следующий выпуск, проверяет конфиг, активирует его и возвращается на исходный выпуск. После этого повторяется обновление из уже проверенной локальной копии. Дочерний процесс завершает только себя сигналом SIGKILL сразу после обмена. Родитель проверяет состояния каталогов и пробует повторное обновление и ручной откат. При сбое одной фазы продолжить со вторым ядром и сохранить первую ошибку.

~~~bash
for core in xray sing-box; do
    rc=0
    env HOME="$D/home" TMPDIR="$D/tmp" timeout -k 10s 15m \
        "$PY" -I -B - "$D" "$core" >"$D/$core.lab.log" 2>&1 <<'PYTHON' || rc=$?
import hashlib
import json
import os
import shutil
import signal
import sys
from pathlib import Path

workspace, core = Path(sys.argv[1]), sys.argv[2]
sys.path.insert(0, str(workspace / "tree" / "src"))
from xgw import config, cores
from xgw.generator import singbox as singbox_config, validate as xray_config
from xgw.paths import Paths, atomic_write_json
from xgw.sbcore import binary as singbox
from xgw.xraycore import binary as xray

paths = Paths(workspace / f"{core}-root")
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

def valid(binary_path):
    verdict, detail = validate_config(conf, binary_path)
    assert verdict is True, detail

tag, binary_path = loader.download_release(current, prior)
assert tag == f"v{prior}" and binary_path == active
atomic_write_json(conf_file, conf)
valid(active)
assert cores.version_text(adapter.version(active)) == prior
original_inode, original_digest = current.stat().st_ino, digest(active)
job = cores.Job(cfg, paths, cores={core: adapter}, ways=[{}])
assert job.run(core, "update", newer) == 0
assert cores.version_text(adapter.version(active)) == newer
assert previous.stat().st_ino == original_inode
assert digest(previous / active.name) == original_digest
assert not staging.exists() and not pending.exists()
state = cores.load_state(paths)
assert state["job"]["state"] == "ok"
assert state[core]["accepted"] == newer and state[core]["previous"] == prior
assert state[core]["watch_until"] == 0
valid(active)
print(core, "UPDATE=PASS", prior, "->", newer, flush=True)
cache = workspace / f"{core}-verified"
shutil.copytree(current, cache)
candidate_digest = digest(cache / active.name)
assert job.run(core, "rollback") == 0
assert current.stat().st_ino == original_inode
assert digest(active) == original_digest
assert not previous.exists() and not staging.exists() and not pending.exists()
assert cores.load_state(paths)[core]["accepted"] == prior
valid(active)
print(core, "ROLLBACK=PASS", newer, "->", prior, flush=True)

def copy_verified(dest, version, release, route):
    shutil.copytree(cache, dest)
    return release["tag"], dest / active.name

adapter.release = lambda version, route: {"tag": f"v{version}"}
adapter.download = copy_verified
original_exchange = cores._exchange_core_dirs

def exchange_then_stop(first, second):
    original_exchange(first, second)
    os.kill(os.getpid(), signal.SIGKILL)

pid = os.fork()
if pid == 0:
    cores._exchange_core_dirs = exchange_then_stop
    os._exit(job.run(core, "update", newer))
_, status = os.waitpid(pid, 0)
assert os.WIFSIGNALED(status) and os.WTERMSIG(status) == signal.SIGKILL
assert json.loads(pending.read_text()) == {"from": prior, "to": newer}
assert staging.stat().st_ino == original_inode
assert digest(staging / active.name) == original_digest
assert digest(active) == candidate_digest
assert not cores.previous(paths, core) and not cores.watching(paths, core, job.now())
assert job.run(core, "update", prior) == 1
assert job.run(core, "rollback") == 1
assert "незавершённое обновление" in cores.load_state(paths)["job"]["text"]
assert digest(active) == candidate_digest and digest(staging / active.name) == original_digest
assert pending.exists() and not previous.exists()
print(core, "STOP_GUARD=PASS", flush=True)
PYTHON
    printf '%s_OFFICIAL_RC=%s\n' "$core" "$rc"
    grep -E ' (UPDATE|ROLLBACK|STOP_GUARD)=PASS' "$D/$core.lab.log" || true
done

if host_fields >"$D/after" && (( before )) && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

| Фаза | Что включить в отчёт |
|---|---|
| PREP | SHA коммита с бандлом, кандидата и SHA-256 бандла, Ubuntu, Python, pytest и тип ФС стенда. |
| CONTRACTS | Код выхода, время и passed/failed/skipped. Отдельно указать обмен обоих ядер, исключения при запуске и проверке, отказ первого, обратного обмена и переноса прежней версии, ошибку записи состояния, конкурентный запуск. |
| UPDATE / ROLLBACK | По каждому ядру указать версии, коды и результаты проверки конфига, inode и содержимого исходного комплекта. |
| STOP_GUARD | По каждому ядру указать фактический сигнал, версии в активном каталоге и .new, наличие .pending.json, два кода отказа и сохранность файлов. |
| HOST_FIELDS | Совпадение до и после, перечислить недоступные поля. |

Если фаза не стартовала, отметить NOT_RUN с первым блокером. Указать код возврата и первую обезличенную ошибку. Сырые логи, PID, пути и хеши рабочих файлов оставить в приватном каталоге. После успешной остановки стенда файлы .new и .pending.json являются ожидаемыми свидетельствами. Автоматическое восстановление после остановки и смена бинарника рабочей службы относятся к следующим этапам.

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p1-core-atomic-update.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P1 atomic core update')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
