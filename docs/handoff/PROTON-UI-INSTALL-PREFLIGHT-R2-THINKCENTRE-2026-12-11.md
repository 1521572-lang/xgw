# ThinkCentre · Proton · описание пула и фактическая база возврата

На `d7a6c071` пересборка побайтно совпала с R3, репетиция установки и отката прошла, настройки и SQLite сохранились. Сверка рабочего шлюза дала `DRIFT`: 87 расхождений, 3 отсутствующих файла и изменённый `xgw.service`. Полная фаза установки завершилась по таймауту. В изолированном окне при 280 px подтвердилось перекрытие описания, в том числе у родителя. [Отчёт подготовки установки](https://github.com/1521572-lang/xgw/blob/2561a80aae0421858d83a92409ef59aab5ec54db/docs/reports/2026-12-10T2206Z_proton-ui-install-preflight.md)

В кандидате высота описания рассчитывается по переносам текста при смене ширины, источника и оформления. Сверьте обе темы и возврат от короткого описания к длинному. На шлюзе снимите точную копию установленного пакета и изменённого юнита для проектирования возврата. Репетиция на исходном коде и сверка фактического комплекта дают отдельные результаты.

| Поле | Закреплённое значение |
|---|---|
| ID | `proton-ui-install-preflight-r2-2026-12-11-165b8091` |
| Кандидат | `165b8091452e538fec9bb70dd2600d5177daebda` |
| Родитель и предок бандла | `7e729539c10d2de4ad3e31f07561ee676e09720d` |
| Ветка бандла | `refs/heads/test/proton-ui-install-preflight-r2-20261211` |
| SHA-256 бандла | `57d6cbc0ceb4806e4d01cc90f3bb1c689d6312904c90e7c545c83d8ef07b13fe` |

## A. Закрепление

Запустите A и B в одном сеансе Bash в одноразовой Ubuntu 24.04 amd64 обычным пользователем. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest, PyQt6 и QtSvg. Подготовьте Xvfb с XCB и сборочные зависимости из предыдущего прогона.

~~~bash
#!/usr/bin/env bash
set -euo pipefail
umask 077
. /etc/os-release
test "$ID" = ubuntu
test "$VERSION_ID" = 24.04
test "$(uname -m)" = x86_64
systemd-detect-virt --vm --quiet
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
parent=7e729539c10d2de4ad3e31f07561ee676e09720d
candidate=165b8091452e538fec9bb70dd2600d5177daebda
ref=refs/heads/test/proton-ui-install-preflight-r2-20261211
card=docs/handoff/PROTON-UI-INSTALL-PREFLIGHT-R2-THINKCENTRE-2026-12-11.md
artifact=docs/handoff/artifacts/xgw-proton-ui-install-preflight-r2.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-proton-ui-preflight-r2.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 57d6cbc0ceb4806e4d01cc90f3bb1c689d6312904c90e7c545c83d8ef07b13fe \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -c http.version=HTTP/1.1 -C "$work/git" fetch --depth=1 --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Визуальный повтор, регрессии установки и новый архив

Не исключайте тесты из `INSTALL`. Дамп faulthandler при задержке и таблица длительностей помогут отличить зависание от общей продолжительности набора. Три отдельные попытки проверяют сценарий, на котором закончился прошлый прогон. Отдельно запишите исходы и пропуски.

~~~bash
export PYTHONPATH="$PWD/src:$PWD"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    timeout -k 5s "$limit" "$@" >"$work/$label.log" 2>&1 || rc=$?
    tail -n 50 "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
suite() {
    local label=$1 limit=$2
    shift 2
    phase "$label" "$limit" env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN \
        XGW_ROOT="$work/root-$label" QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 \
        "$TEST_PY" -B -m pytest -o addopts= -o faulthandler_timeout=90 -p no:cacheprovider \
        -vv -rs --tb=short --durations=25 --basetemp "$work/pytest-$label" \
        --junitxml="$work/$label.xml" "$@"
}
mkdir "$work/screens"
phase X11_DESKTOP 360s xvfb-run -a -s '-screen 0 1600x1000x24' \
    env QT_QPA_PLATFORM=xcb XGW_UI_QT=PyQt6 XGW_ROOT="$work/root-x11" \
    XGW_SIDEBAR_SCREENSHOTS="$work/screens" \
    "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q -rs \
    --basetemp "$work/x11" --junitxml="$work/X11_DESKTOP.xml" \
    tests/test_vpn_ui_window.py -k 'test_sidebar or test_embedded_sections'
suite DESKTOP 480s tests/test_vpn_ui_window.py tests/test_vpn_ui_sidebar.py tests/test_gui_qt.py
for attempt in 1 2 3; do
    suite "REJECT-$attempt" 180s \
        tests/test_install.py::test_reinstall_rejects_invalid_python_without_stopping_daemon
done
suite INSTALL 1200s tests/test_install.py
suite PACKAGE 360s tests/test_build_release.py tests/test_install_code_readiness.py
phase ARCHIVE 600s "$TEST_PY" -B packaging/build_release.py --output "$work/dist"
if [[ -d "$work/dist" ]]; then
    (cd "$work/dist" && phase SHA256 90s sha256sum --strict -c -- ./*.tar.gz.sha256)
    (cd "$work/dist" && phase ARCHIVE_DIGEST 90s sha256sum -- ./*.tar.gz)
fi
~~~

Просмотрите четыре снимка `sidebar-note-*.png`. В отчёте отметьте высоту по переносам, читаемость полного описания, зазор перед вкладками, подписи кнопок и возврат высоты после смены источника. Для нового архива выполните ту же репетицию установки файлов и отката, что в блоке B прежнего ТЗ, с уже собранным кандидатом и синтетической базой `c1900dc8`. Зафиксируйте SHA нового архива, совпадение настроек и целостность SQLite. [Блок репетиции](https://github.com/1521572-lang/xgw/blob/ec83119563156bcf7e8ea2636cb3942b8c69e8a1/docs/handoff/PROTON-UI-INSTALL-PREFLIGHT-THINKCENTRE-2026-12-11.md#b-установка-комплекта-и-возврат-в-префиксе-vm)

## C. Фактический комплект для возврата

Этот блок выполняется на ThinkCentre. Он читает установленный пакет и изменённый юнит и сохраняет локальную копию в каталоге исполнителя. Убедитесь, что сохраняются именно текущие файлы XGW. Держите архив и все журналы локально. Для рабочей установки предстоит сверить ещё зарегистрированные юниты, двоичные файлы ядер, конфигурацию сети и полную область изменений выбранного способа установки.

~~~bash
set -euo pipefail
umask 077
backup=$(mktemp -d "$HOME/xgw-current-payload.XXXXXXXX")
paths=(
    opt/xgw/lib/xgw
    opt/xgw/packaging
    opt/xgw/config.example.toml
    usr/local/bin/xgw
    etc/systemd/system/xgw.service
)
sudo -n tar --create --numeric-owner --exclude='*/__pycache__' \
    --directory=/ --file=- -- "${paths[@]}" >"$backup/current-payload.tar"
tar --list --file="$backup/current-payload.tar" >"$backup/paths.txt"
sudo -n tar --compare --numeric-owner --directory=/ --file="$backup/current-payload.tar" \
    >"$backup/compare.log" 2>&1
sha256sum -- "$backup/current-payload.tar" >"$backup/current-payload.sha256"
printf 'CURRENT_PAYLOAD=MATCH\n'
~~~

Проверьте возможность чтения архива и извлечения комплектных путей во временное дерево VM. Если какой-либо путь отсутствует или сравнение не прошло, зафиксируйте это отдельным результатом. Для будущего окна отметьте также наличие локальной консоли, тип незнакомого изменения `xgw.service` и возможность восстановить этот файл из архива. Сведения из хостовых файлов публикуйте только агрегатами. Рабочая проверка на этом шаге заканчивается сверкой и подготовкой материалов.

## Отчёт

Опубликуйте `<UTC>_proton-ui-install-preflight-r2.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите SHA карточки, бандла, кандидата, родителя и релизного архива, исходы Qt и установки, время отдельных попыток `REJECT`, первый стек при зависании, итог сверки копии фактического пакета и юнита. Скриншоты, хэши настроек, архив рабочего пакета и необработанные журналы оставьте внутри стенда.
