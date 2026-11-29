# ThinkCentre · P1 · атомарный обмен каталогов при откате ядер

Проверить `e8add2607cbce69d32583d5ab372957b1670cc14` на ThinkCentre с Ubuntu 24.04 LTS amd64. При откате Xray и sing-box текущий и предыдущий каталоги меняются местами одной операцией Linux renameat2. Если запуск прежнего ядра не удался, выполняется обратный обмен. При отказе обратного обмена сохраняются оба комплекта, а автоматическое наблюдение выключается до сверки. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/fddaa748ddc56c4758af4cecac1806f1390a2d76/docs/handoff/artifacts/xgw-p1-core-rollback-exchange.bundle) · [renameat2(2)](https://man7.org/linux/man-pages/man2/rename.2.html)

Flash сама выполняет доступные фазы и публикует один обезличенный отчёт при любом исходе. Запросить доступ к терминалу при необходимости. Все команды выполняются обычной учётной записью. Рабочий XGW, конфиги, пакеты и systemd остаются вне стенда. Для проверки нужны Python 3.12, pytest и доступ к официальным релизам GitHub. Перезапуски и ошибки проверяются подставными адаптерами, подлинные бинарники проверяются в отдельном префиксе командами version и проверки конфигурации.

## Подготовка и контракты

Выполнять из полного клона в Bash. Если pytest находится в отдельной среде, задать XGW_TEST_PYTHON абсолютным путём к её Python. Если /var/tmp смонтирован с noexec, задать XGW_LAB_PARENT абсолютным путём к доступному каталогу с исполнением.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d "${XGW_LAB_PARENT:-/var/tmp}/xgw-rollback.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=e8add2607cbce69d32583d5ab372957b1670cc14
ART=fddaa748ddc56c4758af4cecac1806f1390a2d76
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
PY=/usr/bin/python3
TEST_PY=${XGW_TEST_PYTHON:-$PY}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-core-rollback-exchange.bundle" >"$D/code.bundle"
printf '%s  %s\n' '30a595101231231cfe2a467fea30f5b7ab4ebdab27ecbd9cf2452cee49e92a58' "$D/code.bundle" | sha256sum -c -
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
    timeout -k 8s 12m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    -q -rfEs --tb=short --junitxml="$D/contracts.xml" \
    tests/test_cores.py tests/test_binary.py tests/test_singbox.py tests/test_ops.py tests/test_singbox_attestation.py \
    >"$D/contracts.log" 2>&1 || contracts=$?
printf 'CONTRACTS_RC=%s\n' "$contracts"
tail -n 18 "$D/contracts.log"
~~~

## Откат официальных бинарников во временном префиксе

Для каждого ядра загрузить две конкретные версии штатным загрузчиком. Откат вызывается через Job.run с настоящим адаптером проверки версии и конфига. Для стенда запрещён вызов restart, поэтому systemd не участвует. Подходящий выпуск на рабочем шлюзе для этой фазы не требуется.

~~~bash
for core in xray sing-box; do
    rc=0
    env HOME="$D/home" TMPDIR="$D/tmp" timeout -k 10s 15m \
        "$PY" -I -B - "$D" "$core" >"$D/$core.lab.log" 2>&1 <<'PYTHON' || rc=$?
import hashlib
import os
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
active_name = cores.core_bin(paths, core).name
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
prior = cores.baseline(core)

for directory, expected in ((current, newer), (previous, prior)):
    tag, binary = loader.download_release(directory, expected)
    assert tag == f"v{expected}"
    assert cores.version_text(adapter.version(binary)) == expected
    print(core, "VERIFIED_INPUT", expected, flush=True)
conf_file.parent.mkdir(parents=True, exist_ok=True)
atomic_write_json(conf_file, conf)
verdict, detail = validate_config(conf, previous / active_name)
assert verdict is True, detail
print(core, "CONFIG_CHECK=PASS", flush=True)

cores.save_state(paths, {core: {"accepted": newer, "previous": prior, "watch_until": 0}})
job = cores.Job(cfg, paths, cores={core: adapter})
old_stat = (previous / active_name).stat()
with (current / active_name).open("rb") as original:
    old_digest = hashlib.file_digest(original, "sha256").hexdigest()
    assert job.run(core, "rollback") == 0
    original.seek(0)
    assert hashlib.file_digest(original, "sha256").hexdigest() == old_digest
active = current / active_name
assert active.stat().st_ino == old_stat.st_ino
assert cores.version_text(adapter.version(active)) == prior
assert not previous.exists() and not current.with_name(current.name + ".new").exists()
assert cores.load_state(paths)[core]["accepted"] == prior
assert cores.load_state(paths)["job"]["state"] == "ok"
print(core, "ROLLBACK=PASS", newer, "->", prior, flush=True)
PYTHON
    printf '%s_OFFICIAL_RC=%s\n' "$core" "$rc"
    if (( rc == 0 )); then grep -F 'ROLLBACK=PASS' "$D/$core.lab.log"; fi
done

if host_fields >"$D/after" && (( before )) && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

| Фаза | Что включить в отчёт |
|---|---|
| PREP | SHA карточки, кандидата и бандла, Ubuntu, Python, pytest и тип файловой системы стенда. |
| CONTRACTS | Код выхода, длительность, passed/failed/skipped. Отдельно указать атомарный обмен для обоих ядер, отказ первого и обратного обменов, ошибку запуска и её исключение, ошибку уборки неудачного комплекта после успешного запуска. |
| OFFICIAL | Для каждого ядра указать две версии, результат проверки конфига и код отката. При сбое зафиксировать первую причину и выполнить второй сценарий. |
| HOST_FIELDS | Совпадают ли состояния служб и доступные хеши бинарников. Указать поля, которые не удалось прочитать. |

Публиковать только агрегаты и обезличенную первую ошибку. PID, сырые логи, хеши и пути рабочих файлов оставить в приватном каталоге. Смена бинарника рабочей службы и восстановление после внезапной остановки остаются отдельными этапами.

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p1-core-rollback-exchange.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P1 atomic core rollback')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
