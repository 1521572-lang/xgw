# ThinkCentre · P1 · пробное сведение веток XGW

Проверить `3cdb09eee8942d54d95e535d7b7418d952e1918d` на ThinkCentre с Ubuntu 24.04 LTS amd64. Кандидат объединяет локальную рабочую ветку с закреплёнными main и integration/zapret2-batch1. Сравнить историю и дерево, прогнать общий набор с покрытием, собрать пакет и проверить встроенный Qt и Proton из распакованного архива. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/3323cd8aea6e7abaac36af597165964fb557fcdb/docs/handoff/artifacts/xgw-p1-release-integration.bundle)

Flash сама выполняет доступные фазы и публикует один обезличенный Markdown-отчёт при любом исходе. Запросить терминал или доступ к зависимостям при необходимости. Все команды выполняются обычной учётной записью, с временным HOME и префиксом XGW. Сеть, службы и действующий пакет на шлюзе сохраняются. Ветка кандидата передана в Git bundle. Готовый дистрибутив и рабочие ветки остаются вне публикации.

## Подготовка и Git

Выполнять из полного клона в одной Bash-сессии. Нужны системный Python 3.12, PyQt6 с QtSvg, OpenSSL, iproute2 и venv с pytest/coverage из tests/requirements-ci.txt. Для фазы сборки также нужны GCC, make, pkg-config и зависимости Linux-пакета. Если уже имеется Python такого окружения, задать XGW_TEST_PYTHON абсолютным путём к нему.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-integrate.XXXXXXXX)
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=3cdb09eee8942d54d95e535d7b7418d952e1918d
ART=3323cd8aea6e7abaac36af597165964fb557fcdb
COMMON=9e4c025efb5404086ae601f3dc535a9e881521dd
WORK=754fab5ce3e361819b4acbf0a2454729866d75fd
MAIN=71ba93b15a430460f275817ac41dc9cf373cbfef
INTEGRATION=43ae326c377d429704c7ff417c17ea8539504a14
GUI=48f7ebae15096c40aaa4b82b7f3b19488ab24dd3
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-release-integration.bundle" >"$D/code.bundle"
printf '%s  %s\n' '78e75de1c2333a3cc653b546bc040993184e33cc9575d1afc199d3a7912beb4e' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$COMMON^{commit}" || git -C "$REPO" fetch --no-tags origin "$COMMON"
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/test/release-integration-20261129
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
for commit in "$MAIN" "$INTEGRATION" "$GUI" "$WORK"; do
    git -C "$REPO" merge-base --is-ancestor "$commit" "$CODE"
done
git -C "$REPO" diff --name-only "$WORK" "$CODE" >"$D/tree-diff"
printf '%s\n' docs/reports/2026-11-26T052503Z_flowseal-policy-scope.md \
    docs/reports/2026-11-26T052638Z_flowseal-policy-scope.md >"$D/expected"
cmp "$D/expected" "$D/tree-diff"
echo GIT_TREE=PASS
mkdir "$D"/{tree,tmp,home,unpacked}
git -C "$REPO" archive "$CODE" | tar -xf - -C "$D/tree"

host_fields() {
    local svc info
    for svc in xgw.service xgw-panel-read.service xgw-xray.service xgw-singbox.service \
               xgw-singbox-blue.service xgw-singbox-green.service; do
        info=$(timeout 5 systemctl show "$svc" -p LoadState -p ActiveState -p MainPID) ||
            [[ $info == *LoadState=not-found* ]] || return 1
        [[ $info == *LoadState=* && $info == *ActiveState=* && $info == *MainPID=* ]] || return 1
        printf '%s\n%s\n' "$svc" "$info"
    done
}
before=0
host_fields >"$D/before" && before=1
~~~

## Общий прогон

~~~bash
cd "$D/tree"
py=${XGW_TEST_PYTHON:-$D/env/bin/python}
if [[ -z ${XGW_TEST_PYTHON:-} ]] &&
   /usr/bin/python3 -m venv --system-site-packages "$D/env"; then
    timeout -k 5s 5m "$py" -m pip install --disable-pip-version-check -r tests/requirements-ci.txt \
        >"$D/deps.log" 2>&1 || echo PY_DEPS_SETUP_FAILED
fi
python_ok=0
if [[ $py == /* && -x $py ]] &&
   "$py" -I -B -c 'import sys, pytest, coverage; from PyQt6 import QtCore, QtSvg, QtTest; assert sys.version_info[:2] == (3, 12)' &&
   command -v openssl >/dev/null && command -v ss >/dev/null; then
    python_ok=1
    ci_rc=0
    timeout -k 15s 55m bash tests/run_unit_ci.sh "$py" "$D/ci" >"$D/ci.log" 2>&1 || ci_rc=$?
    printf 'CI_RC=%s\n' "$ci_rc"
    tail -n 22 "$D/ci.log"
else
    echo CI=BLOCKED_DEPS
fi
~~~

## Сборка пакета и Qt из архива

Проверки пакета выполняются независимо от результата общего прогона. Для проверки окон тесты и фикстуры копируются рядом с распакованным кодом после сверки состава. Эта копия остаётся локальной.

~~~bash
archive_ok=0
if command -v gcc >/dev/null && command -v make >/dev/null &&
   pkg-config --exists lua5.4 libnetfilter_queue libnfnetlink libmnl zlib; then
    build_rc=0
    env HOME="$D/home" TMPDIR="$D/tmp" timeout -k 10s 8m /usr/bin/python3 -I -B \
        packaging/build_release.py --output "$D/dist" >"$D/build.log" 2>&1 || build_rc=$?
    printf 'BUILD_RC=%s\n' "$build_rc"
    archives=("$D"/dist/*.tar.gz)
    if (( build_rc == 0 && ${#archives[@]} == 1 )) && [[ -f ${archives[0]} ]] &&
        (cd "$D/dist" && sha256sum --check ./*.sha256) &&
        tar -xzf "${archives[0]}" -C "$D/unpacked"; then
        if (
            cd "$D/unpacked/xgw"
            /usr/bin/python3 -I -B - <<'PYTHON'
import sys
from pathlib import Path

root = Path.cwd()
sys.path.insert(0, str(root / "src"))
from xgw import zapret2_bundle
from xgw.gui import bundle

manifest = bundle.source_files(root / "vpn_ui")
actual = {path.relative_to(root / "vpn_ui") for path in (root / "vpn_ui").rglob("*") if path.is_file()}
assert set(manifest) == actual
zapret2_bundle.validate(root / zapret2_bundle.RELATIVE)
print("PROTON_MANIFEST", len(manifest))
print("NATIVE_BUNDLE=PASS")
PYTHON
        ); then archive_ok=1; fi
    fi
else
    echo BUILD=BLOCKED_TOOLCHAIN
fi

if (( archive_ok && python_ok )); then
    cd "$D/unpacked/xgw"
    [[ ! -e tests ]]
    cp -a "$D/tree/tests" tests
    gui_rc=0
    env HOME="$D/home" XDG_CONFIG_HOME="$D/home/config" XDG_DATA_HOME="$D/home/data" \
        XGW_ROOT="$D/gui-root" TMPDIR="$D/tmp" PYTHONPATH=.:src:tests QT_QPA_PLATFORM=offscreen \
        XGW_UI_QT=PyQt6 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 10s 10m "$py" -B -P -m pytest -o addopts= -p no:cacheprovider \
        -q -rfEs --tb=short --basetemp="$D/tmp/pt" --junitxml="$D/archive-gui.xml" tests/test_gui_qt.py \
        tests/test_vpn_ui_sidebar.py tests/test_vpn_ui_window.py tests/test_vpn_ui_map_visibility.py \
        >"$D/archive-gui.log" 2>&1 || gui_rc=$?
    printf 'ARCHIVE_GUI_RC=%s\n' "$gui_rc"
    tail -n 18 "$D/archive-gui.log"
else
    echo ARCHIVE_GUI=NOT_RUN
fi

if host_fields >"$D/after" && (( before )) && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

| Фаза | Что включить в отчёт |
|---|---|
| PREP / GIT_TREE | SHA карточки, кандидата и бандла, ОС, версии Python, pytest, PyQt6. Обе вершины слияния входят в историю, в дереве относительно WORK ровно два отчёта. |
| CI | Код и длительность полного прогона, passed, failed, skipped, все четыре группы GUI и покрытие. Указать наличие JUnit и coverage XML. |
| BUILD | Код выхода и SHA-256 архива, сверка манифеста Proton и встроенного бинарного комплекта. |
| ARCHIVE_GUI | Код и число реально исполненных проверок в каждой из четырёх групп. Пропуск группы или отсутствие JUnit оставляет фазу открытой. Отдельно подтвердить пересоздание темы при новом QApplication и начало анимации карточки за границей списка. Тесты работают с временными профилями. |
| HOST_FIELDS | Совпадение состояния служб. Сырые логи, XML, архив и пути оставить в приватном каталоге. |

Публиковать только отчёт. При любом сбое указать фазу, первую конкретную ошибку и результаты доступных шагов. Проверка CI выполняется на ThinkCentre. Запуск GitHub Actions и приёмка на рабочем шлюзе остаются отдельными этапами.

## Публикация

Flash публикует один обезличенный отчёт при любом исходе. Включить SHA карточки и кандидата, UTC, версии Ubuntu, Python, pytest, PyQt6 и GCC, исходы фаз и агрегаты. Задать абсолютный путь к подготовленному Markdown в `REPORT_SRC`. Выполнить из полного клона XGW. При недостатке прав записи запросить доступ и повторить с тем же отчётом.

~~~bash
(
    set -euo pipefail
    umask 077
    [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
    ref=refs/heads/docs/thinkcentre-updates
    repo=$(git rev-parse --show-toplevel)
    pub=$(mktemp -d)
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p1-release-integration.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P1 release integration rehearsal')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
