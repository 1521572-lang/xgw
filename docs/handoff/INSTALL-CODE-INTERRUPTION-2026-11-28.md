# ThinkCentre · восстановление прерванного обновления XGW

Ubuntu 24.04 LTS amd64. Кандидат `08f21e2e09d0c9dbd6bde2369289e33fdaff0fc4`. Контроль `6113fc7d8cce8d5fa45aea033d02ec4b0b608425`, последняя подтверждённая рабочая ревизия шлюза. На `2aa1521` подтверждены три обычных отказа файловых операций, успешный повтор и обратная установка. Теперь проверяется внезапная остановка процесса после начала замены. Повторный запуск из архива должен восстановить прежние файлы до начала новой подготовки. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/62228f6e073fd045cbd65e57b4efe18b01f1ea00/docs/reports/2026-11-28T174520Z_install-code-rollback.md)

Flash сама запускает заданные команды и публикует обезличенный отчёт при любом исходе. При отсутствии терминала или доступа для чтения запросить доступ и выполнить доступные этапы. Стенд работает в двух непривилегированных временных префиксах. Каждый `SIGKILL` дочерний процесс отправляет самому себе в заданной точке. Сетевые настройки, ядра и штатные службы остаются вне сценария. Sudo нужен только для чтения хэшей настроек.

## Команды

Запустить из полного клона XGW обычным пользователем. При отдельном окружении pytest задать абсолютный путь в `XGW_TEST_PYTHON`. `PRIVATE_ARTIFACTS` указывает на закрытые журналы и временные префиксы.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 && $(dpkg --print-architecture) == amd64 ]]
REPO=$(git rev-parse --show-toplevel)
CODE=08f21e2e09d0c9dbd6bde2369289e33fdaff0fc4
BASELINE=6113fc7d8cce8d5fa45aea033d02ec4b0b608425
HANDOFF=c8b08484ff7759baf3e54ac4d832650e7754c653
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
BUNDLE=docs/handoff/artifacts/xgw-install-code-interruption.bundle
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
D=$(mktemp -d "${TMPDIR:-/tmp}/xgw-handoff.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\nCANDIDATE %s\nOS %s\n' "$D" "$CODE" "$PRETTY_NAME"

git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:$BUNDLE" >"$D/code.bundle"
if ! git -C "$REPO" cat-file -e "$BASE^{commit}"; then
    git -C "$REPO" fetch --no-tags origin "$BASE"
fi
printf '%s  %s\n' 'a1f91666bdd2ebeba256be584af9fcebf9e7cb6e4354f39953dab2e286f7b532' "$D/code.bundle" | sha256sum --check --status -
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
import os
import signal
import subprocess
import sys
from pathlib import Path

work = Path(sys.argv[1])
candidate = work / "unpacked/xgw"
baseline = work / "baseline"
unavailable = work / "invalid-source"
settings_content = {"config.toml": b'[free_pool]\nmode = "observe"\n',
                    "panel.json": b"{}\n"}

installer = """
import os
import signal
import sys
from pathlib import Path

from xgw.config import Config
from xgw.install import Installer
from xgw.paths import Paths

source, prefix = map(Path, sys.argv[1:3])
phase = sys.argv[3]
paths = Paths.from_env()
assert paths.root == prefix and paths.root != Path("/")
installer = Installer(Config(), paths, source_root=source)
replace = os.replace

def interrupt(origin, destination):
    replace(origin, destination)
    if ((phase == "CUT_PACKAGE" and destination == paths.lib_dir / "xgw.old")
            or (phase == "CUT_PACKAGING" and origin == paths.opt / "packaging.new")
            or (phase == "CUT_RESTORE" and origin == paths.opt / "packaging.old")
            or (phase == "CUT_LAUNCHER" and destination == paths.launcher)):
        os.kill(os.getpid(), signal.SIGKILL)

os.replace = interrupt
installer._code()
"""

def run(source, prefix, phase="", invalid=False):
    env = {**os.environ, "XGW_ROOT": str(prefix), "PYTHONPATH": str(source / "src")}
    return subprocess.run(
        [sys.executable, "-B", "-P", "-c", installer, str(unavailable if invalid else source),
         str(prefix), phase], env=env, capture_output=True, text=True, timeout=40,
    )

def footprint(prefix):
    opt = prefix / "opt/xgw"
    entries = [*(opt / "lib/xgw").rglob("*"), *(opt / "packaging").rglob("*"),
               opt / "config.example.toml", prefix / "usr/local/bin/xgw"]
    return {
        path.relative_to(prefix): (hashlib.sha256(path.read_bytes()).digest(),
                                   path.stat().st_mode & 0o777)
        for path in entries if path.is_file() and "__pycache__" not in path.parts
    }

def init(prefix):
    etc = prefix / "etc/xgw"
    etc.mkdir(parents=True)
    for name, data in settings_content.items():
        (etc / name).write_bytes(data)

def verify_restored(prefix, expected):
    assert footprint(prefix) == expected
    assert {name: (prefix / "etc/xgw" / name).read_bytes()
            for name in settings_content} == settings_content
    opt = prefix / "opt/xgw"
    assert not any(path.exists() for path in (
        opt / ".install-code-pending.json", opt / "lib/xgw.new", opt / "lib/xgw.old",
        opt / "packaging.new", opt / "packaging.old", opt / "config.example.toml.new",
        opt / "config.example.toml.old", prefix / "usr/local/bin/.xgw.install.old",
    ))

def stopped(prefix, phase, invalid=False):
    result = run(candidate, prefix, phase, invalid)
    assert result.returncode == -signal.SIGKILL, (phase, result.returncode, result.stderr)
    assert (prefix / "opt/xgw/.install-code-pending.json").is_file()

def recover(prefix, expected):
    result = run(candidate, prefix, invalid=True)
    assert result.returncode == 1 and "Proton UI" in result.stderr, result.stderr
    verify_restored(prefix, expected)

prefix = work / "installed"
init(prefix)
first = run(baseline, prefix)
assert first.returncode == 0, first.stderr
old = footprint(prefix)
assert len(old) > 400
verify_restored(prefix, old)
print("BASELINE=PASS", flush=True)

for phase in ("CUT_PACKAGE", "CUT_PACKAGING", "CUT_LAUNCHER"):
    stopped(prefix, phase)
    if phase == "CUT_PACKAGING":
        stopped(prefix, "CUT_RESTORE", invalid=True)
        print("CUT_RESTORE=PASS", flush=True)
    recover(prefix, old)
    print(f"{phase}=PASS", flush=True)

empty = work / "first-install"
init(empty)
stopped(empty, "CUT_LAUNCHER")
recover(empty, {})
print("FIRST_INSTALL=PASS", flush=True)

again = run(candidate, prefix)
assert again.returncode == 0, again.stderr
new = footprint(prefix)
assert new != old
verify_restored(prefix, new)
env = {**os.environ, "XGW_ROOT": str(prefix), "PYTHONDONTWRITEBYTECODE": "1"}
env.pop("PYTHONPATH", None)
subprocess.run([str(prefix / "usr/local/bin/xgw"), "pool", "sources", "--leases", "--json"],
               env=env, check=True, capture_output=True, timeout=10)
print("RETRY=PASS", flush=True)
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
    grep -E '^(BASELINE|CUT_PACKAGE|CUT_PACKAGING|CUT_RESTORE|CUT_LAUNCHER|FIRST_INSTALL|RETRY)=PASS$' \
        "$D/MATRIX.log" || true
else
    echo 'MATRIX=NOT_RUN manifest failed' | tee -a "$D/status"
fi
compare HOST_SETTINGS settings | tee -a "$D/status"
compare HOST_FIELDS fields | tee -a "$D/status"
BASH
~~~

## Критерии

- `COMPILE`, `INSTALL_REGRESSIONS`, `FREEPOOL_REGRESSIONS` и `MANIFEST` проходят. Указать число тестов, пропуски и причину первого отказа. Прежние сценарии ошибок файловых операций проверяются в установочных контрактах.
- `BASELINE`, `CUT_PACKAGE`, `CUT_PACKAGING`, `CUT_RESTORE` и `CUT_LAUNCHER` дают `PASS`. Подтвердить прекращение тестового процесса на замене Python-пакета, активации служебных файлов, записи launcher и между шагами восстановления. Повтор с намеренно неполным источником возвращает прежние хэши и права до отказа подготовки. После восстановления рабочая запись операции и резервные пути убраны.
- `FIRST_INSTALL=PASS`. После обрыва на первой установке возвращено исходное состояние без установленного кода, тестовые настройки сохранены. `RETRY=PASS` подтверждает, что исправный архив после возврата ставит новый код и его launcher запускает диагностику.
- `HOST_SETTINGS` и `HOST_FIELDS` совпадают. Если доступ на чтение отсутствует, указать `UNKNOWN`. Публиковать исходы, версии, времена, SHA ревизий и безопасные причины. Сбой питания, отказ носителя и перезапуск штатного демона требуют отдельных проверок.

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_install-code-interruption.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre interrupted installer recovery')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
