# ThinkCentre · P1 · сохранность обновления ядер при ошибке записи

На ThinkCentre с Ubuntu 24.04 LTS amd64 проверить `aa375df73ebf745432aa9f4395dce4d4cfef9e31`. Один проход охватывает порядок fsync, ошибки записи, восстановление реальных комплектов и порядок запуска временных юнитов. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/daf6411ba8edc30110d91b6cc28503abfd3f6dca/docs/handoff/artifacts/xgw-p1-core-update-durability.bundle) · [Отчёт о восстановлении при запуске](https://github.com/1521572-lang/xgw/blob/a1d0a10b4237f429d7830c582e8aa1c8bdbe554d/docs/reports/2026-11-29T194457Z_p1-core-update-durability.md) · [fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html)

Flash выполняет все доступные фазы, запрашивает доступ к терминалу при необходимости и публикует один обезличенный отчёт при любом исходе. Временные префиксы работают от обычной учётной записи. Ошибка EIO подставляется одному процессу Python в заданном месте. Рабочий шлюз участвует в контрольном снимке. Физическое отключение питания и перезагрузка штатного хоста проверяются в отдельном окне.

## Подготовка и контракты

Выполнять из полного клона в Bash. Если pytest находится в отдельной среде, задать XGW_TEST_PYTHON абсолютным путём к её Python. Если /var/tmp смонтирован с noexec, задать XGW_LAB_PARENT абсолютным путём к доступному каталогу с исполнением.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d "${XGW_LAB_PARENT:-/var/tmp}/xgw-core-durability.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=aa375df73ebf745432aa9f4395dce4d4cfef9e31
ART=daf6411ba8edc30110d91b6cc28503abfd3f6dca
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
PY=/usr/bin/python3
TEST_PY=${XGW_TEST_PYTHON:-$PY}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-core-update-durability.bundle" >"$D/code.bundle"
printf '%s  %s\n' '92650ebe65fbf6ccc0df5d496b1487246f9aca64834168a0597af072940e55b2' "$D/code.bundle" | sha256sum -c -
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
    tests/test_cores.py tests/test_binary.py tests/test_singbox.py tests/test_ops.py tests/test_singbox_attestation.py tests/test_install.py tests/test_singbox_generations.py tests/test_build_release.py tests/test_paths.py \
    >"$D/contracts.log" 2>&1 || contracts=$?
printf 'CONTRACTS_RC=%s\n' "$contracts"
tail -n 18 "$D/contracts.log"
~~~

## Ошибка записи и восстановление официальных комплектов

Сценарий проверяет официальные бинарники и выполняет штатное Job.run в отдельном префиксе. Ошибка EIO наступает при fsync после первого обмена или после переноса прежнего комплекта в .prev. Затем изолированная очередь /run начинается заново, а восстановление выбирает версию по оставшемуся журналу. Повреждённый журнал Xray должен сохранить комплекты и заблокировать только Xray.

~~~bash
cat >"$D/boot_lab.py" <<'PYTHON'
import errno
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

workspace, core, case, action = Path(sys.argv[1]), *sys.argv[2:]
sys.path.insert(0, str(workspace / "tree" / "src"))
from xgw import cli, config, cores
from xgw.generator import singbox as singbox_config, validate as xray_config
from xgw.paths import Paths, atomic_write_json
from xgw.sbcore import binary as singbox
from xgw.xraycore import binary as xray

paths = Paths(workspace / f"{case}-{core}-root")
os.environ["XGW_ROOT"] = str(paths.root)
target = cores.core_dir(paths, core)
active = cores.core_bin(paths, core)
previous = cores.prev_dir(paths, core)
staging = target.with_name(target.name + ".new")
pending = target.with_name(target.name + ".pending.json")
prior = cores.baseline(core)
if core == "xray":
    loader, newer = xray, "26.11.9"
    conf_file, validate = paths.xray_config_file, xray_config.validate_config
    conf = {"outbounds": [{"protocol": "freedom", "tag": "direct"}]}
else:
    loader, newer = singbox, "1.14.5"
    conf_file, validate = paths.singbox_config_file, singbox_config.validate_config
    conf = {"outbounds": [{"type": "direct", "tag": "direct"}]}

old_cache, new_cache = (workspace / f"{core}-{v}" for v in (prior, newer))
def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()

if action == "prepare":
    for directory, version in ((old_cache, prior), (new_cache, newer)):
        tag, binary = loader.download_release(directory, version)
        assert tag == f"v{version}"
        assert cores.version_text(cores.read_version(core, binary)) == version
        ok, detail = validate(conf, binary)
        assert ok is True, detail
    print(core, "OFFICIAL_CONFIG=PASS", prior, newer, flush=True)
    sys.exit(0)

record = paths.var / "boot-lab.json"
trace = paths.var / "recovery-invocations"
started = paths.var / "consumer-started"
if action == "stage":
    paths.ensure()
    paths.config_file.touch()
    shutil.copytree(old_cache, target)
    atomic_write_json(conf_file, conf)
    original_inode = target.stat().st_ino

    class OfflineAdapter:
        def configured(self):
            return False

        def restart(self):
            raise AssertionError("restart forbidden in this lab")

        def release(self, version, route):
            return {"tag": f"v{version}"}

        def download(self, dest, version, release, route):
            shutil.copytree(new_cache, dest)
            return release["tag"], dest / active.name

    class OfflineXray(OfflineAdapter, cores.XrayAdapter):
        pass

    class OfflineSingbox(OfflineAdapter, cores.SingboxAdapter):
        pass

    cfg = config.Config()
    adapter = (OfflineXray if core == "xray" else OfflineSingbox)(cfg, paths)
    job = cores.Job(cfg, paths, cores={core: adapter}, ways=[{}])
    sync = cores.sync_directory
    sync_points = []
    fault = 2 if case == "verified" else 1

    def sync_with_error(directory):
        if directory == target.parent:
            sync_points.append(directory)
            if len(sync_points) == fault:
                raise OSError(errno.EIO, "injected directory fsync error")
        sync(directory)

    cores.sync_directory = sync_with_error
    try:
        assert job.run(core, "update", newer) == 1
    finally:
        cores.sync_directory = sync
    assert len(sync_points) == fault
    entry = cores.load_state(paths)
    assert entry["job"]["state"] == "failed"
    assert "injected directory fsync error" in entry["job"]["text"]
    assert entry.get(core, {}).get("accepted") != newer
    journal = json.loads(pending.read_text(encoding="utf-8"))
    phase = "verified" if case == "verified" else "activating"
    assert journal["phase"] == phase
    assert active.is_file() and digest(active) == digest(new_cache / active.name)
    original = previous if phase == "verified" else staging
    assert original.stat().st_ino == original_inode
    assert digest(original / active.name) == digest(old_cache / active.name)
    if core == "xray" and case == "broken":
        journal["old_inode"] = -1
        atomic_write_json(pending, journal)
    atomic_write_json(record, {"original": original_inode})
    print(core, "INJECTED_EIO=PASS", phase, flush=True)
    atomic_write_json(paths.cores_request_file, {"would_be_lost_on_boot": True})
    paths.run.rename(paths.run.with_name("xgw-pre-boot"))
    paths.run.mkdir()
    assert list(paths.run.iterdir()) == []
    sys.exit(0)

if action == "recover":
    with trace.open("a", encoding="utf-8") as handle:
        handle.write("recover\n")
    assert not paths.cores_request_file.exists()
    sys.exit(cli.main(["cores", "recover", core, "--before-start"]))

if action == "blocked":
    assert not started.exists()
    assert pending.exists()
    assert digest(active) == digest(new_cache / active.name)
    assert digest(staging / active.name) == digest(old_cache / active.name)
    assert trace.read_text(encoding="utf-8") == "recover\n"
    print(core, "RECOVERY_REFUSAL=PASS", flush=True)
    sys.exit(0)

assert action == "verify"
started.touch()
assert not pending.exists() and not staging.exists()
expected = newer if case == "verified" else prior
entry = cores.load_state(paths)
assert entry["job"]["state"] == "ok" and entry["job"]["reason"] == "boot"
assert entry[core]["accepted"] == expected
assert cores.version_text(cores.read_version(core, active)) == expected
ok, detail = validate(conf, active)
assert ok is True, detail
original = previous if case == "verified" else target
assert original.stat().st_ino == json.loads(record.read_text())["original"]
assert digest(original / active.name) == digest(old_cache / active.name)
assert digest(active) == digest((new_cache if case == "verified" else old_cache) / active.name)
assert trace.read_text(encoding="utf-8") == "recover\n"
atomic_write_json(paths.var / "boot-lab-result.json", {
    "core": core, "case": case, "version": expected, "inode": "MATCH", "content": "MATCH",
})
print(core, "BOOT_DISK=PASS", case, expected, flush=True)
PYTHON

lab() {
    timeout -k 5s 8m "$PY" -I -B "$D/boot_lab.py" "$D" "$@"
}
for core in xray sing-box; do
    rc=0
    lab "$core" prepare prepare >"$D/$core.prepare.log" 2>&1 || rc=$?
    printf '%s_PREPARE_RC=%s\n' "$core" "$rc"
    if (( rc == 0 )); then touch "$D/$core.ready"; tail -n 1 "$D/$core.prepare.log"; fi
done
~~~

## Порядок запуска и отказ отдельно по ядру

Временные пользовательские юниты повторяют Type, RemainAfterExit, Requires и After штатной схемы. Потребитель выполняет version и проверку тестового конфига первым после восстановления. Второй запуск потребителя проверяет, что восстановление на той же активации не повторилось. Если пользовательский менеджер недоступен, выполнить те же дисковые проверки прямым вызовом и отметить SYSTEMD=NOT_RUN.

~~~bash
sys_user() { timeout -k 2s 75s systemctl --user "$@"; }
manager=0
if [[ -n ${XDG_RUNTIME_DIR:-} ]] && sys_user show-environment >/dev/null 2>&1; then manager=1; fi
grep -Fx 'Type=oneshot' packaging/xgw-core-recover@.service
grep -Fx 'RemainAfterExit=yes' packaging/xgw-core-recover@.service
grep -Fx 'ExecStart=/usr/local/bin/xgw cores recover %i --before-start' packaging/xgw-core-recover@.service

run_case() (
    case_name=$1 core=$2
    lab "$core" "$case_name" stage || exit 1
    blocked=0
    if [[ $case_name == broken && $core == xray ]]; then blocked=1; fi
    if (( ! manager )); then
        rc=0
        lab "$core" "$case_name" recover || rc=$?
        if (( blocked )); then
            [[ $rc == 1 ]] && lab "$core" "$case_name" blocked
        else
            (( rc == 0 )) && lab "$core" "$case_name" verify
        fi
        exit $?
    fi

    if [[ $core == xray ]]; then source_unit=packaging/xgw-xray.service
    else source_unit=packaging/xgw-singbox.service; fi
    grep -Fx "Requires=xgw-core-recover@$core.service" "$source_unit" >/dev/null || exit 1
    grep -E "^After=.* xgw-core-recover@$core\.service($| )" "$source_unit" >/dev/null || exit 1
    prefix=xgw-boot-lab-${D##*.}-$case_name-$core
    unit_dir="$XDG_RUNTIME_DIR/systemd/user"
    mkdir -p -- "$unit_dir" || exit 1
    template="$unit_dir/$prefix-recover@.service"
    consumer="$prefix-consumer.service"
    recovery="$prefix-recover@$core.service"
    owned_template=0
    owned_consumer=0
    cleanup_case() {
        if (( owned_consumer )); then
            sys_user stop "$consumer" >/dev/null 2>&1 || true
            sys_user reset-failed "$consumer" >/dev/null 2>&1 || true
            rm -f -- "$unit_dir/$consumer"
        fi
        if (( owned_template )); then
            sys_user stop "$recovery" >/dev/null 2>&1 || true
            sys_user reset-failed "$recovery" >/dev/null 2>&1 || true
            rm -f -- "$template"
        fi
        sys_user daemon-reload >/dev/null
    }
    trap cleanup_case EXIT
    (
        set -o noclobber
        cat >"$template" <<UNIT
[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart="$PY" -I -B "$D/boot_lab.py" "$D" %i "$case_name" recover
TimeoutStartSec=45s
UNIT
    ) || exit 1
    owned_template=1
    (
        set -o noclobber
        cat >"$unit_dir/$consumer" <<UNIT
[Unit]
Requires=$recovery
After=$recovery
[Service]
Type=oneshot
ExecStart="$PY" -I -B "$D/boot_lab.py" "$D" "$core" "$case_name" verify
TimeoutStartSec=45s
UNIT
    ) || exit 1
    owned_consumer=1
    sys_user daemon-reload || exit 1
    first=0
    sys_user start "$consumer" || first=$?
    if (( blocked )); then
        (( first != 0 )) && lab "$core" "$case_name" blocked || exit 1
        echo SYSTEMD_DEPENDENCY_BLOCK=PASS
    else
        (( first == 0 )) || exit 1
        sys_user is-active --quiet "$recovery" || exit 1
        sys_user start "$consumer" || exit 1
        cat "$D/$case_name-$core-root/var/lib/xgw/boot-lab-result.json" || exit 1
        echo SYSTEMD_ORDER_AND_ONCE=PASS
    fi
)

for case_name in activating verified broken; do
    for core in xray sing-box; do
        if [[ ! -f $D/$core.ready ]]; then printf '%s_%s=NOT_RUN\n' "$core" "$case_name"; continue; fi
        rc=0
        run_case "$case_name" "$core" >"$D/$case_name.$core.log" 2>&1 || rc=$?
        printf '%s_%s_RC=%s\n' "$core" "$case_name" "$rc"
        tail -n 5 "$D/$case_name.$core.log"
    done
done
if (( ! manager )); then echo SYSTEMD=NOT_RUN; fi
if host_fields >"$D/after" && (( before )) && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

| Фаза | Что включить в отчёт |
|---|---|
| PREP | SHA бандла и кандидата, Ubuntu, Python, pytest, тип ФС стенда и доступность systemd. |
| CONTRACTS | Код, продолжительность, passed/failed/skipped. Отдельно подтвердить `test_update_syncs_files_layout_and_state_before_retiring_the_journal`, четыре случая `test_update_keeps_a_recoverable_layout_when_directory_sync_fails`, оба случая `test_update_requires_durable_journal_and_accepted_state` и отказ fsync отдельного geoip.dat. |
| ACTIVATING / VERIFIED | Исход по обоим ядрам и стадиям. Код Job.run после EIO, стадия журнала перед запуском, отсутствие записи о принятой версии до восстановления, какая версия фактически достигла потребителя, совпали ли inode и содержимое, повторилось ли восстановление при втором запуске. |
| BROKEN | Xray сохранил оба комплекта и не запустил потребителя. Исправный sing-box в том же менеджере стартовал независимо. |
| HOST_FIELDS | Контрольный снимок до/после и недоступные поля. Подтвердить уборку временных юнитов. |

Указывать первую обезличенную ошибку и выполнять независимые сценарии. Сырые логи, идентификаторы процессов и хеши рабочих бинарников оставить в закрытом каталоге. Этот стенд проверяет порядок сохранения и обработку ошибок записи. Физическое прерывание питания остаётся отдельным критерием.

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p1-core-update-durability.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P1 core update durability')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
