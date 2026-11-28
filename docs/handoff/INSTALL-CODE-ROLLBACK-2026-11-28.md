# ThinkCentre · возврат файлов при ошибке обновления XGW

Ubuntu 24.04 LTS amd64. Кандидат `2aa15217a1512a4a09578f8d21737977de8c8b71`. Контроль `6113fc7d8cce8d5fa45aea033d02ec4b0b608425`, последняя подтверждённая рабочая ревизия шлюза. В диагностике FreePool приняты оба формата `pool sources --leases`. Следующий шаг проверяет поставку накопленных изменений и восстановление прежнего набора при ошибке обновления. Установщик готовит Python, Proton, служебные файлы и пример TOML до паузы демона. Если активация файлов или запись launcher завершается ошибкой, прежние файлы возвращаются. [Отчёт диагностики FreePool](https://github.com/1521572-lang/xgw/blob/b358b5e7c875a5f805ad1deb8c81a51fe034520c/docs/reports/2026-11-28T153540Z_freepool-r50-source-leases.md)

Flash сама запускает команды и публикует обезличенный отчёт при любом исходе. При отсутствии терминала или доступа для чтения запросить доступ и выполнить остальные фазы. Установка выполняется только через `Installer._code()` в новом непривилегированном префиксе. Команды работают с обычной файловой системой ThinkCentre и тестовым TOML. Сетевую конфигурацию, ядра и штатные службы не менять. Sudo используется только для контрольного чтения хэшей настроек.

## Команды

Запустить из полного клона XGW обычным пользователем. При отдельном окружении pytest задать абсолютный путь в `XGW_TEST_PYTHON`. `PRIVATE_ARTIFACTS` указывает на закрытые журналы и временный установочный префикс.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 && $(dpkg --print-architecture) == amd64 ]]
REPO=$(git rev-parse --show-toplevel)
CODE=2aa15217a1512a4a09578f8d21737977de8c8b71
BASELINE=6113fc7d8cce8d5fa45aea033d02ec4b0b608425
HANDOFF=bd0423898fc1ee14b55c892f81e971fcdc1e4a89
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
BUNDLE=docs/handoff/artifacts/xgw-install-code-rollback.bundle
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
D=$(mktemp -d "${TMPDIR:-/tmp}/xgw-handoff.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\nCANDIDATE %s\nOS %s\n' "$D" "$CODE" "$PRETTY_NAME"

git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:$BUNDLE" >"$D/code.bundle"
if ! git -C "$REPO" cat-file -e "$BASE^{commit}"; then
    git -C "$REPO" fetch --no-tags origin "$BASE"
fi
printf '%s  %s\n' '0f698067b0ac2871dc6f9e13c569085b288752d5e61052a8623635d7a611ed54' "$D/code.bundle" | sha256sum --check --status -
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]

mkdir "$D/tree" "$D/tmp" "$D/baseline"
git -C "$REPO" archive "$CODE" src tests packaging docs/helpers third_party vpn_ui README.md \
    pyproject.toml config.example.toml |
    tar -x -C "$D/tree"
git -C "$REPO" archive "$BASELINE" src packaging vpn_ui config.example.toml |
    tar -x -C "$D/baseline"
cd "$D/tree"
export PYTHONPATH="$PWD:$PWD/src:$PWD/tests" TMPDIR="$D/tmp" XGW_ROOT="$D/test-root"
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTEST_ADDOPTS=
unset XGW_XRAY_BIN XGW_SINGBOX_BIN XGW_TEST_FREEPOOL_XRAY PYTHONOPTIMIZE

run() {
    local label=$1 rc=0
    shift
    "$@" >"$D/$label.log" 2>&1 || rc=$?
    printf '%s=%s\n' "$label" "$rc" | tee -a "$D/status"
}

fields() {
    local unit data
    for unit in xgw.service xgw-xray.service xgw-singbox.service \
                xgw-singbox-blue.service xgw-singbox-green.service; do
        data=$(timeout -k 1 4 systemctl show "$unit" -p LoadState -p ActiveState -p MainPID) ||
            [[ "$data" == *'LoadState=not-found'* ]] || return 1
        [[ "$data" == *'LoadState='* && "$data" == *'ActiveState='* && "$data" == *'MainPID='* ]] ||
            return 1
        printf '%s\n%s\n' "$unit" "$data"
    done
}

settings() {
    sudo -n /usr/bin/timeout -k 2 8 /usr/bin/sha256sum /etc/xgw/config.toml /etc/xgw/panel.json
}

compare() {
    local label=$1
    shift
    if [[ -f "$D/$label.before" ]] &&
       "$@" >"$D/$label.after" 2>"$D/$label.after.err"; then
        if cmp -s "$D/$label.before" "$D/$label.after"; then
            printf '%s=MATCH\n' "$label"
        else
            printf '%s=DRIFT\n' "$label"
        fi
    else
        printf '%s=UNKNOWN\n' "$label"
    fi
}

manifest() {
    timeout -k 5 120 "$TEST_PY" -I -B - "$PWD" "$D" <<'PY'
import runpy
import sys
import tarfile
from pathlib import Path

source, work = map(Path, sys.argv[1:])
build = runpy.run_path(str(source / "packaging/build_release.py"))
stage = work / "manifest-source"
build["stage_sources"](source, stage)
archive = work / "manifest.tar.gz"
build["write_archive"](stage, archive)
unpacked = work / "unpacked"
unpacked.mkdir()
with tarfile.open(archive) as stream:
    stream.extractall(unpacked, filter="data")
for rel in ("src/xgw/install.py", "src/xgw/freepool/pool.py", "packaging/xgw.service",
            "config.example.toml", "vpn_ui/qt.py"):
    assert (unpacked / "xgw" / rel).read_bytes() == (source / rel).read_bytes()
PY
}

matrix() {
    timeout -k 5 240 "$TEST_PY" -I -B - "$D" <<'PY'
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

work = Path(sys.argv[1])
prefix = work / "installed"
candidate = work / "unpacked/xgw"
baseline = work / "baseline"
opt = prefix / "opt/xgw"
lib = opt / "lib/xgw"
etc = prefix / "etc/xgw"
launcher = prefix / "usr/local/bin/xgw"
etc.mkdir(parents=True)
settings = {
    etc / "config.toml": b'[free_pool]\nmode = "observe"\nproviders = ["igareck"]\n',
    etc / "panel.json": b"{}\n",
}
for path, data in settings.items():
    path.write_bytes(data)

installer = """
import os
import shutil
import sys
from pathlib import Path

from xgw.config import Config
from xgw.install import Installer
from xgw.paths import Paths

source, prefix = map(Path, sys.argv[1:3])
paths = Paths.from_env()
assert paths.root == prefix and paths.root != Path("/")
fault = sys.argv[3]
installer = Installer(Config(), paths, source_root=source)
if source.name == "baseline":
    assert not fault
    installer._code()
    sys.exit(0)
real_copytree, real_replace = shutil.copytree, os.replace
failure = "injected activation failure"
switch = []

def copytree(origin, target, *args, **kwargs):
    if fault == "COPY_PACKAGING" and origin == source / "packaging":
        target.mkdir()
        (target / "partial").touch()
        raise OSError(failure)
    return real_copytree(origin, target, *args, **kwargs)

def replace(origin, target):
    if ((fault == "ACTIVATE_EXAMPLE" and origin == paths.opt / "config.example.toml.new")
            or (fault == "WRITE_LAUNCHER" and target == paths.launcher)):
        raise OSError(failure)
    return real_replace(origin, target)

shutil.copytree, os.replace = copytree, replace
try:
    installer._code(before_switch=lambda: switch.append(1))
except OSError as exc:
    if not fault or str(exc) != failure:
        raise
    assert switch == ([] if fault == "COPY_PACKAGING" else [1])
else:
    assert not fault and switch == [1]
"""

def install(source, fault=""):
    env = {**os.environ, "XGW_ROOT": str(prefix), "PYTHONPATH": str(source / "src")}
    subprocess.run([sys.executable, "-B", "-P", "-c", installer,
                    str(source), str(prefix), fault], env=env, check=True, timeout=50)

def footprint():
    manifest = {}
    entries = [*lib.rglob("*"), *(opt / "packaging").rglob("*"),
               opt / "config.example.toml", launcher]
    for path in sorted(entries):
        if path.is_file() and "__pycache__" not in path.parts:
            mode = path.stat().st_mode & 0o777
            manifest[path.relative_to(prefix)] = (hashlib.sha256(path.read_bytes()).digest(), mode)
    return manifest

def verify_clean():
    assert {path: path.read_bytes() for path in settings} == settings
    assert all(not path.exists() for path in (
        opt / "lib/xgw.new", opt / "lib/xgw.old",
        opt / "packaging.new", opt / "packaging.old",
        opt / "config.example.toml.new", opt / "config.example.toml.old",
    ))

install(baseline)
verify_clean()
before = footprint()
assert len(before) > 400 and (lib / "install.py").read_bytes() != (
    candidate / "src/xgw/install.py"
).read_bytes()
print("BASELINE=PASS", flush=True)

for fault in ("COPY_PACKAGING", "ACTIVATE_EXAMPLE", "WRITE_LAUNCHER"):
    install(candidate, fault)
    verify_clean()
    assert footprint() == before, fault
    print(f"{fault}=PASS", flush=True)

install(candidate)
verify_clean()
assert (lib / "install.py").read_bytes() == (candidate / "src/xgw/install.py").read_bytes()
assert (lib / "freepool/pool.py").read_bytes() == (candidate / "src/xgw/freepool/pool.py").read_bytes()
assert footprint() != before
env = {**os.environ, "XGW_ROOT": str(prefix), "PYTHONDONTWRITEBYTECODE": "1"}
env.pop("PYTHONPATH", None)
payload = json.loads(subprocess.check_output(
    [str(launcher), "pool", "sources", "--leases", "--json"], env=env, timeout=10,
))
assert payload["mode"] == "observe" and payload["sources"][0]["leases"] == {"fresh": 0, "stale": 0}
print("RETRY=PASS", flush=True)
print("INSTALLED_LEASES=PASS", flush=True)

install(baseline)
verify_clean()
assert footprint() == before
print("OLD_ARCHIVE_REINSTALL=PASS", flush=True)
PY
}

fields >"$D/HOST_FIELDS.before" 2>"$D/HOST_FIELDS.before.err" || rm -f -- "$D/HOST_FIELDS.before"
if sudo -n true 2>/dev/null; then
    settings >"$D/HOST_SETTINGS.before" 2>"$D/HOST_SETTINGS.before.err" ||
        rm -f -- "$D/HOST_SETTINGS.before"
fi
run COMPILE timeout -k 2 60 "$TEST_PY" -B -P -m compileall -q src vpn_ui
run INSTALL_REGRESSIONS timeout -k 4 360 "$TEST_PY" -B -P -m pytest -o addopts= \
    -p no:cacheprovider --color=no -q -rs -rfE --tb=short --show-capture=no \
    tests/test_install.py tests/test_build_release.py tests/test_freepool_sources.py
run FREEPOOL_REGRESSIONS timeout -k 4 240 "$TEST_PY" -B -P -m pytest -o addopts= \
    -p no:cacheprovider --color=no -q -rs -rfE --tb=short --show-capture=no \
    tests/test_freepool.py tests/test_freepool_targeted.py tests/test_freepool_traffic.py \
    tests/test_freepool_cancel.py tests/test_freepool_background.py tests/test_freepool_candidates.py \
    tests/test_freepool_backend.py tests/test_freepool_refresh.py
tail -n 10 "$D/INSTALL_REGRESSIONS.log"
tail -n 10 "$D/FREEPOOL_REGRESSIONS.log"
run MANIFEST manifest
if grep -qx 'MANIFEST=0' "$D/status"; then
    run MATRIX matrix
    grep -E '^(BASELINE|COPY_PACKAGING|ACTIVATE_EXAMPLE|WRITE_LAUNCHER|RETRY|INSTALLED_LEASES|OLD_ARCHIVE_REINSTALL)=PASS$' \
        "$D/MATRIX.log" || true
else
    echo 'MATRIX=NOT_RUN manifest failed' | tee -a "$D/status"
fi
compare HOST_SETTINGS settings | tee -a "$D/status"
compare HOST_FIELDS fields | tee -a "$D/status"
BASH
~~~

## Критерии

- `COMPILE`, `INSTALL_REGRESSIONS`, `FREEPOOL_REGRESSIONS` и `MANIFEST` проходят. Указать число тестов и пропусков и причину первого сбоя. `MANIFEST` проверяет частный архив кода по манифесту.
- `BASELINE=PASS` и все три отказа проходят. При `COPY_PACKAGING` подставной обработчик паузы ещё не вызывается. При `ACTIVATE_EXAMPLE` и `WRITE_LAUNCHER` он уже был вызван. После каждого отказа прежние файлы, их права, launcher и настройки совпадают, временные деревья удалены.
- `RETRY=PASS`, `INSTALLED_LEASES=PASS` и `OLD_ARCHIVE_REINSTALL=PASS`. Нормальный повтор устанавливает текущий код. Launcher нового префикса запускает диагностику FreePool. Переустановка старой ревизии восстанавливает проверяемые файлы и права. Проверка касается ошибок операций с файлами. Внезапное отключение питания и перезапуск штатных служб в этот сценарий не входят.
- `HOST_SETTINGS` и `HOST_FIELDS` совпадают. Если доступ на чтение отсутствует, указать `UNKNOWN`. Публиковать исходы, версии, времена, SHA и безопасные причины, без приватных путей, полных журналов и хэшей настроек.

## Автоматическая публикация

Flash публикует один обезличенный отчёт при любом исходе. Включить SHA карточки и кандидата, UTC, версии Ubuntu, Python и pytest, исходы фаз и агрегаты. Задать абсолютный путь к подготовленному Markdown в `REPORT_SRC`. Выполнить из полного клона XGW. При недостатке прав записи запросить доступ и повторить с тем же отчётом.

~~~bash
(
    set -euo pipefail
    umask 077
    [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
    ref=refs/heads/docs/thinkcentre-updates
    repo=$(git rev-parse --show-toplevel)
    pub=$(mktemp -d)
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_install-code-rollback.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre installer rollback')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
