# ThinkCentre · P1 · происхождение архивов Xray и sing-box

Проверить `8bc3aebd469a65ee4f4dbcc687440ea773a07833` на ThinkCentre с Ubuntu 24.04 LTS amd64. Загрузчики требуют совпадения тега с выбранной версией. Для Xray 26.10.21 и sing-box 1.14.3 закреплены SHA-256 официальных архивов Linux amd64 и arm64. При подготовке содержимое архивов сверено с GitHub API и для Xray также с .dgst. Базовые архивы, фактически установленные версии и результат проверки временных бинарников записать отдельно. Подписи издателей и обновление рабочего шлюза остаются отдельными задачами. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/fcfea5c3db07c2cf68ba3768c68824b6dd418454/docs/handoff/artifacts/xgw-p1-core-release-integrity.bundle) · [Выпуск Xray](https://github.com/XTLS/Xray-core/releases/tag/v26.10.21) · [Выпуск sing-box](https://github.com/SagerNet/sing-box/releases/tag/v1.14.3) · [Поле digest GitHub](https://docs.github.com/en/rest/releases/assets#get-a-release-asset)

Flash сама выполняет все доступные фазы и публикует один обезличенный отчёт при любом исходе. Нужны обычная учётная запись, Python 3.12, pytest и доступ к GitHub. Если терминал недоступен, запросить доступ. Рабочие бинарники, конфиги, systemd и сеть шлюза не изменять. Все загрузки и проверка конкретной базовой версии идут во временном каталоге. Системные пакеты во время ТЗ не устанавливать.

## Подготовка и фиксация состояния

Фазы выполнять в одной оболочке Bash. Если /var/tmp смонтирован с noexec, до начала задать XGW_LAB_PARENT равным абсолютному пути к доступному каталогу с исполнением. Если pytest установлен в виртуальном окружении, задать XGW_TEST_PYTHON абсолютным путём к его Python.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d "${XGW_LAB_PARENT:-/var/tmp}/xgw-core.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=8bc3aebd469a65ee4f4dbcc687440ea773a07833
ART=fcfea5c3db07c2cf68ba3768c68824b6dd418454
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
PY=/usr/bin/python3
TEST_PY=${XGW_TEST_PYTHON:-$PY}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-core-release-integrity.bundle" >"$D/code.bundle"
printf '%s  %s\n' '41dc3b76c1d38b0ae4fec669f631a58fcf3b9026614e2e431372513fd9cd7ac5' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
mkdir "$D"/{tree,home}
git -C "$REPO" archive "$CODE" | tar -xf - -C "$D/tree"
cd "$D/tree"

host_fields() {
    local svc out path
    for svc in xgw.service xgw-xray.service xgw-singbox.service xgw-singbox-blue.service xgw-singbox-green.service; do
        out=$(timeout 5 systemctl show "$svc" -p LoadState -p ActiveState -p MainPID) ||
            [[ $out == *LoadState=not-found* ]] || return 1
        [[ $out == *LoadState=* && $out == *ActiveState=* && $out == *MainPID=* ]] || return 1
        printf '%s\n%s\n' "$svc" "$out"
    done
    for path in /opt/xgw/xray/xray /opt/xgw/sing-box/sing-box; do
        if [[ -r $path ]]; then sha256sum "$path" || return 1; else printf '%s unreadable\n' "$path"; fi
    done
}
before=0
host_fields >"$D/before" && before=1

kernel=$(uname -r)
printf 'KERNEL_RELEASE=%s KERNEL_RUNNING_BUILD=%s\n' "$kernel" "$(uname -v)"
if info=$(dpkg-query -W -f='${source:Package} ${source:Version} ${db:Status-Status}' \
    "linux-modules-$kernel" 2>/dev/null) && read -r source build status <<<"$info" &&
    [[ $source == linux-hwe-7.0 && $status == installed ]]; then
    printf 'KERNEL_SOURCE=%s KERNEL_BUILD=%s\n' "$source" "$build"
    if dpkg --compare-versions "$build" ge '7.0.0-43.43~24.04.1'; then
        echo KERNEL_CVE_2026_98432=FIXED_BUILD
    else
        echo KERNEL_CVE_2026_98432=BELOW_FIXED_BUILD
    fi
else
    echo KERNEL_CVE_2026_98432=REQUIRES_PACKAGE_SERIES_CHECK
    printf 'KERNEL_PACKAGE=%s\n' "${info:-UNKNOWN}"
fi
sysctl -n net.mptcp.enabled 2>/dev/null || true

"$PY" -I -B - <<'PYTHON'
import sys
from pathlib import Path
sys.path.insert(0, str(Path("src").resolve()))
from xgw import cores
from xgw.paths import Paths

paths = Paths(Path("/"))
for core in cores.CORES:
    path = cores.core_bin(paths, core)
    if not path.is_file():
        installed = "ABSENT_OR_UNREADABLE"
    else:
        installed = cores.version_text(cores.read_version(core, path)) or "UNREADABLE"
    print(core, "BASELINE", cores.baseline(core), "INSTALLED_ON_DISK", installed)
PYTHON
~~~

Для другого семейства ядра сверить версию исходного пакета с его строкой для Ubuntu noble в бюллетене. Если запущенный образ не удалось связать с пакетом, записать UNKNOWN. Значение net.mptcp.enabled записать как настройку хоста. Область исправления определяется версией пакета. [Бюллетень Canonical](https://ubuntu.com/security/CVE-2026-98432)

## Контракты и официальные архивы

~~~bash
tests_rc=0
env -u XGW_XRAY_BIN HOME="$D/home" XGW_ROOT="$D/test-root" QT_QPA_PLATFORM=offscreen \
    PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 10s 20m "$TEST_PY" -B -P -m pytest \
    -o addopts= -p no:cacheprovider -q -rfEs --tb=short --junitxml="$D/contracts.xml" \
    tests/test_binary.py tests/test_singbox.py tests/test_cores.py tests/test_ops.py tests/test_install.py \
    >"$D/contracts.log" 2>&1 || tests_rc=$?
printf 'CONTRACTS_RC=%s\n' "$tests_rc"
tail -n 16 "$D/contracts.log"

for core in xray sing-box; do
    archive_rc=0
    timeout -k 5s 7m "$PY" -I -B - "$D" "$core" >"$D/$core.log" 2>&1 <<'PYTHON' || archive_rc=$?
import sys
from pathlib import Path
sys.path.insert(0, str(Path("src").resolve()))
from xgw import cores
from xgw.sbcore import binary as singbox
from xgw.xraycore import binary as xray

root, core = Path(sys.argv[1]), sys.argv[2]
loader = xray if core == "xray" else singbox
expected = cores.baseline(core)
tag, binary = loader.download_release(root / core, expected)
assert tag == f"v{expected}"
print(core, "ARCHIVE_VERIFIED", tag, flush=True)
actual = cores.version_text(cores.read_version(core, binary))
assert actual == expected, (core, "VERSION_MISMATCH", actual, expected)
print(core, "VERSION_MATCH", actual, flush=True)
PYTHON
    printf '%s_ARCHIVE_RC=%s\n' "$core" "$archive_rc"
    if [[ $core == xray ]]; then xray_rc=$archive_rc; fi
done

if [[ $xray_rc == 0 ]]; then
    precheck_rc=0
    env HOME="$D/home" XGW_ROOT="$D/test-root" XGW_XRAY_BIN="$D/xray/xray" \
        PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 5s 2m "$TEST_PY" -B -P -m pytest \
        -o addopts= -p no:cacheprovider -q -rfEs --tb=short \
        tests/test_cores.py::test_xray_precheck_with_the_real_binary \
        >"$D/xray-precheck.log" 2>&1 || precheck_rc=$?
    printf 'XRAY_PRECHECK_RC=%s\n' "$precheck_rc"
else
    echo XRAY_PRECHECK=NOT_RUN
fi

if host_fields >"$D/after" && (( before )) && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

Проверка Xray с --test использует скачанный и сверенный бинарник по XGW_XRAY_BIN. Если на шлюзе стоит более новая версия, учитывать её как INSTALLED_ON_DISK и продолжать сценарий с временной базовой версией. При отказе доступа, DNS или GitHub выполнить доступные фазы, записать конкретный блокер и не подставлять рабочий бинарник взамен временного.

| Фаза | Что включить в отчёт |
|---|---|
| PREP | Документ и SHA кандидата, SHA-256 бандла, Ubuntu, Python и pytest. |
| INVENTORY | Базовая и установленная версия каждого ядра. Для ядра Linux указать исходный пакет и сборку запущенного образа, строку бюллетеня и результат сверки. |
| CONTRACTS | Passed, failed, skipped, длительность и код выхода. Отдельно перечислить несовпадение тега, конфликт хешей и сохранение файлов при отказе. |
| OFFICIAL_XRAY / OFFICIAL_SING_BOX | Для каждого архива — версия, ARCHIVE_VERIFIED, VERSION_MATCH или первая конкретная ошибка. Для Xray — результат отдельного precheck и число исполнившихся тестов. |
| HOST_FIELDS | Совпадение полей служб и доступных хешей рабочих бинарников. Указать непроверенные поля. Приватные пути, хеши рабочих файлов, PID и сырые журналы оставить на машине. |

## Публикация

Flash публикует один обезличенный отчёт при любом исходе. Включить SHA карточки и кандидата, UTC, версии Ubuntu, Python и pytest, исходы фаз и агрегаты. Задать абсолютный путь к подготовленному Markdown в `REPORT_SRC`. Выполнить из полного клона XGW. При недостатке прав записи запросить доступ и повторить с тем же отчётом.

~~~bash
(
    set -euo pipefail
    umask 077
    [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
    ref=refs/heads/docs/thinkcentre-updates
    repo=$(git rev-parse --show-toplevel)
    pub=$(mktemp -d)
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p1-core-release-integrity.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P1 core release integrity')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
