# ThinkCentre · P1 · завершение демо-панели в тестах Qt из архива

Кандидат `0459c7068b020204f4690cca0054ea0e05c31a53` прошёл проверку дерева, 37 контрактов, сборку и полный CI. Первый запуск Qt из распакованного архива завершился кодом 139 после 13 тестов. Второй прошёл 37 из 37. В трассировке первого запуска был поток `keep_fresh`. Его наличие показывает, что поток оставался активным. Причина сегментации пока не установлена. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/b238e22ad9706e0db0adb56b8fc7b624f1aa72b1/docs/reports/2026-11-30T145452Z_p1-release-integration-refresh.md)

Кандидат `5619ad13fb0b17a823abe797756641dce153fc13` останавливает поток обновления демо-статуса и ждёт его выхода при `panel.stop()`. Отдельный тест проверяет повторный запуск панели. DeepSeek запускает проверки на ThinkCentre с Ubuntu 24.04 LTS amd64, при необходимости запрашивает терминал и публикует обезличенный результат при любом исходе. Для автоматической очереди требуется зарегистрированная рецептура сборки и Qt из архива. Выполни задание в сеансе исполнителя. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/833df32356f3ea7507767d5f02ea907e06a24a51/docs/handoff/artifacts/xgw-release-archive-gui-lifecycle.bundle)

## Подготовка

Выполняй блоки в одной оболочке Bash. Для PyQt6 и pytest используй имеющееся окружение, указав абсолютный путь к Python в `XGW_TEST_PYTHON`. Рабочий шлюз нужен для контрольного чтения состояния служб.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-archive-gui.XXXXXXXX)
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
PREVIOUS=0459c7068b020204f4690cca0054ea0e05c31a53
CODE=5619ad13fb0b17a823abe797756641dce153fc13
PY=${XGW_TEST_PYTHON:-/usr/bin/python3}

bundle_from() {
    local rev=$1 path=$2 digest=$3 ref=$4 expected=$5
    git -C "$REPO" fetch --no-tags origin "$rev"
    git -C "$REPO" show "$rev:$path" >"$D/input.bundle"
    printf '%s  %s\n' "$digest" "$D/input.bundle" | sha256sum -c -
    git -C "$REPO" bundle verify "$D/input.bundle"
    git -C "$REPO" fetch --no-tags "$D/input.bundle" "$ref"
    [[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$expected" ]]
}
if ! git -C "$REPO" cat-file -e "$PREVIOUS^{commit}"; then
    git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
    bundle_from 5a9a4539ffc0bcef57b59c9ad0dbc72300449246 \
        docs/handoff/artifacts/xgw-daemon-post-install-audit.bundle \
        301f3f20506c386be422ee208defa4ab3f218a8ee56589c3223ba10da79810a3 \
        refs/heads/feat/reproducible-proton-ui-and-manifest 6d64537c76cde464486fbfbe9e962141d3d125d5
    bundle_from 0283e6e536bae1e6c878fad6df50a06d0d09fc4d \
        docs/handoff/artifacts/xgw-release-integration-refresh.bundle \
        d618cc2d9ce673bf1d77dda094d5e3953668a7cde39e7ded027202fb7aba8b66 \
        refs/heads/test/release-integration-20261130 "$PREVIOUS"
fi
bundle_from 833df32356f3ea7507767d5f02ea907e06a24a51 \
    docs/handoff/artifacts/xgw-release-archive-gui-lifecycle.bundle \
    4e06d1a250403667f10a10f701e0b329cbee553374339b1013a6597d23049712 \
    refs/heads/test/release-archive-gui-lifecycle-20261130 "$CODE"
git -C "$REPO" merge-base --is-ancestor "$PREVIOUS" "$CODE"
git -C "$REPO" diff --exit-code "$PREVIOUS" "$CODE" -- src vpn_ui packaging
mkdir "$D/tree" "$D/unpacked" "$D/build-tmp"
git -C "$REPO" archive "$CODE" | tar -xf - -C "$D/tree"

snapshot() {
    timeout 5s systemctl show xgw.service xgw-xray.service -p Id -p LoadState -p ActiveState -p MainPID
}
before=0
snapshot >"$D/before" || before=$?
ulimit -c 0
printf 'PREP=PASS\nPRIVATE_ARTIFACTS=%s\n' "$D"
set +e
~~~

## Контракт завершения потока и сборка

Запусти контракт даже при отсутствии PyQt6. Компиляция использует уже установленные зависимости. Если их нет, зафиксируй `BUILD=BLOCKED_TOOLCHAIN`.

~~~bash
run_pytest() (
    set -e
    local source=$1 label=$2
    shift 2
    local state
    state=$(mktemp -d /tmp/xgw-gui.XXXXXXXX)
    trap 'rm -rf -- "$state"' EXIT
    mkdir -m 700 "$state/home" "$state/tmp" "$state/runtime"
    cd "$source"
    env HOME="$state/home" XDG_CONFIG_HOME="$state/home/config" XDG_DATA_HOME="$state/home/data" \
        TMPDIR="$state/tmp" XDG_RUNTIME_DIR="$state/runtime" XGW_ROOT="$state/xgw" \
        PYTHONPATH=.:src:tests QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 5s 5m "$PY" -B -P -X faulthandler \
        -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
        --basetemp="$state/pytest" --junitxml="$D/$label.xml" "$@"
) >"$D/$2.log" 2>&1

run_pytest "$D/tree" lifecycle tests/test_panel_demo.py \
    tests/test_appapi.py::test_demo_phone_server_for_the_emulator
printf 'LIFECYCLE_RC=%s\n' "$?"

archive_ok=0
if command -v cc >/dev/null && command -v make >/dev/null &&
   pkg-config --exists lua5.4 libnetfilter_queue libnfnetlink libmnl zlib; then
    (
        set -e
        cd "$D/tree"
        env TMPDIR="$D/build-tmp" timeout -k 10s 8m /usr/bin/python3 -I -B \
            packaging/build_release.py --output "$D/dist"
        cd "$D/dist"
        sha256sum -c ./*.sha256
        tar -xzf ./*.tar.gz -C "$D/unpacked"
        [[ ! -e "$D/unpacked/xgw/tests" ]]
        cp -a "$D/tree/tests" "$D/unpacked/xgw/tests"
    ) >"$D/build.log" 2>&1
    build_rc=$?
    if (( build_rc == 0 )); then archive_ok=1; fi
    printf 'BUILD_RC=%s\n' "$build_rc"
else
    printf 'BUILD=BLOCKED_TOOLCHAIN\n'
fi
~~~

## Повторяемость Qt

Сделай один запуск из исходников и все пять запусков из архива. Каждый идёт отдельным процессом с чистым профилем. Продолжай серию при любом коде предыдущего запуска. При сегментации сохрани pytest-лог с трассировкой и отметь номер запуска, прошедшие тесты и текущий поток из трассировки. Пропуск любой Qt-группы оставляет фазу открытой.

~~~bash
qt_tests=(tests/test_gui_qt.py tests/test_vpn_ui_sidebar.py
          tests/test_vpn_ui_window.py tests/test_vpn_ui_map_visibility.py)
if "$PY" -c 'import pytest; from PyQt6 import QtWidgets, QtSvg, QtTest' >"$D/qt-deps.log" 2>&1; then
    run_pytest "$D/tree" source-gui "${qt_tests[@]}"
    printf 'SOURCE_GUI_RC=%s\n' "$?"
    if (( archive_ok )); then
        for attempt in 1 2 3 4 5; do
            run_pytest "$D/unpacked/xgw" "archive-$attempt" "${qt_tests[@]}"
            printf 'ARCHIVE_GUI_%s_RC=%s\n' "$attempt" "$?"
        done
    else
        printf 'ARCHIVE_GUI=NOT_RUN\n'
    fi
else
    printf 'GUI=BLOCKED_QT_ENV\n'
fi

if snapshot >"$D/after" && (( before == 0 )) && cmp -s "$D/before" "$D/after"; then
    printf 'HOST_FIELDS=MATCH\n'
else
    printf 'HOST_FIELDS=CHANGED_OR_UNKNOWN\n'
fi
~~~

## Публикация

Опубликуй `docs/reports/<UTC>_p1-release-archive-gui-lifecycle.md` в `docs/thinkcentre-updates`. Укажи полный SHA карточки, кандидата, бандла и SHA-256, версии Ubuntu, Python и Qt. Для каждой фазы укажи код выхода, для серии Qt — числа прошедших, пропущенных и упавших по каждому из шести запусков. Для `PASS` нужны обе проверки жизненного цикла, собранный проверенный архив, шесть полных Qt-прогонов и совпадение полей служб. Повторные успехи сохраняются рядом с первым сбоем. Логи, XML и архив остаются на машине. Полный CI прежнего кандидата подтверждён отдельным отчётом. GitHub-hosted CI остаётся отдельным этапом.
