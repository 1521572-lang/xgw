# ThinkCentre · P2 · совместимость статуса Tailscale

Flash, выполните один изолированный проход. [M4b принят](https://github.com/1521572-lang/xgw/blob/7313a3ef6436ad22a4b0c4cf5d622ffa63726d74/docs/reports/2026-12-12T1909Z_m4b-server-dns-age.md). Рабочий шлюз, реальные CLI и профиль Tailscale, службы, настройки, телефон и APK не трогать. Без sudo, установки Tailscale и сетевых проб в tailnet. Тесты панели используют локальные фикстуры. При любом исходе опубликуйте один обезличенный отчёт.

Проверяем синтетические ответы по схемам 1.104.1 и 1.106.5. В [PeerStatus](https://github.com/tailscale/tailscale/blob/main/ipn/ipnstate/ipnstate.go) Online характеризует связь устройства с управлением. LastProtocol хранит историю. Назначенное правило выхода и наличие связи показываются отдельно.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-tailscale-status-2026-12-12-d2f5f2a5` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/d2f5f2a5ac05595edd818556a5f2e54c09f40d9c) | `d2f5f2a5ac05595edd818556a5f2e54c09f40d9c` |
| Родитель и предок бандла | `3359502ec2cb14a2eb3b4c8e988732c2041e1333` |
| Ветка бандла | `refs/heads/test/p2-tailscale-status-20261212` |
| SHA-256 бандла | `1459677c29398e2a2a9d7797e247cba2586fa10cddf64a5ae82cbe6266f4abad` |

## A. Закрепление

В Bash обычным пользователем из клона на Ubuntu 24.04 amd64 задайте полный SHA ТЗ из NEXT_STEP в `TASK_SHA` и абсолютный путь к Python с pytest в `TEST_PY`. Нужны PyQt6, QtSvg, Ruff и Node.js с node:test. Остановитесь при расхождении PIN.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
candidate=d2f5f2a5ac05595edd818556a5f2e54c09f40d9c
parent=3359502ec2cb14a2eb3b4c8e988732c2041e1333
ref=refs/heads/test/p2-tailscale-status-20261212
card=docs/handoff/P2-TAILSCALE-STATUS-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-tailscale-status.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-ts-status.XXXXXXXX)
mkdir "$work"/{source,parent}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 1459677c29398e2a2a9d7797e247cba2586fa10cddf64a5ae82cbe6266f4abad "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
test "$(git bundle list-heads "$work/code.bundle")" = "$candidate $ref"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$repo" rev-parse "$candidate^")" = "$parent"
git -C "$repo" diff --check "$parent" "$candidate"
files=(android/app/src/main/assets/app.js android/app/src/main/assets/index.html
       src/xgw/diag.py src/xgw/gui/operations.py src/xgw/tailscale.py src/xgw/ui/app.js src/xgw/ui/index.html
       src/xgw/watch/panel.py tests/test_gui_qt.py tests/test_panel_reads_web.cjs
       tests/test_tailscale.py tests/test_tailscale_t2.py)
git -C "$repo" diff --name-only "$parent" "$candidate" >"$work/files"
printf '%s\n' "${files[@]}" | cmp - "$work/files"
git -C "$repo" archive "$parent" | tar -xf - -C "$work/parent"
git -C "$repo" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Контракты клиента и интерфейсов

При недоступности фазы укажите причину и продолжите независимые проверки. Одинаковой версией Ruff сравните замечания по правилу, файлу и содержимому строки с учётом сдвигов. Исходники не исправляйте.

~~~bash
python_files=()
for f in "${files[@]}"; do
    if [[ "$f" == *.py ]]; then python_files+=("$f"); fi
done
for tree in parent source; do
    rc=0
    (cd "$work/$tree" && ruff check --no-cache --output-format=json "${python_files[@]}") \
        >"$work/$tree-ruff.json" || rc=$?
    printf 'RUFF_%s RC=%s\n' "$tree" "$rc"
done
export QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 XDG_CONFIG_HOME="$work/config"
mkdir -p "$XDG_CONFIG_HOME"
suite() {
    local name=$1 rc=0
    shift
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        PYTEST_ADDOPTS= PYTHONPATH="$PWD:$PWD/src" XGW_ROOT="$work/root-$name" \
        timeout --kill-after=20s 900s "$TEST_PY" -B -m pytest -o addopts= \
        -p no:cacheprovider -q -rs --tb=short --basetemp "$work/tmp-$name" \
        --junitxml="$work/$name.xml" "$@" >"$work/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
    tail -n 10 "$work/$name.log"
}
suite STATUS tests/test_tailscale.py tests/test_tailscale_t2.py tests/test_gui_qt.py -k tailscale_status
suite CLIENT tests/test_tailscale.py tests/test_tailscale_t2.py tests/test_exit_node.py
suite DERP tests/test_tspu.py -k derp
suite PANEL tests/test_panel.py tests/test_appapi.py
suite QT tests/test_gui_qt.py
suite PACKAGE tests/test_build_release.py
if command -v node >/dev/null; then
    node --version
    rc=0
    node --test tests/test_panel_reads_web.cjs >"$work/web.log" 2>&1 || rc=$?
    printf 'WEB RC=%s\n' "$rc"
    tail -n 12 "$work/web.log"
else
    printf 'WEB=BLOCKED\n'
fi
~~~

Проверьте JUnit и TAP. Для STATUS ожидаются 16/16 без пропусков. В WEB должны быть выполнены оба новых случая Tailscale, включая отрисовку Android без нативного моста. Повторы STATUS входят в общие наборы. Укажите штатный пропуск живой проверки Xray в test_appapi при отсутствии XGW_XRAY_BIN. При сбое повторите точный nodeid отдельно и в исходнике родителя при наличии такого же теста. Для сравнения используйте `(cd "$work/parent" && suite BASELINE '<nodeid>')` с разными именами файлов для повторов.

1. Сравните ответы старого и расширенного формата. Проверьте Online=true, false, отсутствие, null и неверные типы, LastProtocol без подтверждённого сеанса, пустой Self, запуск без входа, пропущенный Peer, IPv6 без IPv4, ошибочные и повторяющиеся адреса. Только Self.Relay задаёт предпочтительный регион DERP.
2. Убедитесь, что после потери связи Self.Online=false запущенная служба не даёт ложного подтверждения текущей связи. При новом снимке устаревшие статусы исчезают. Сведения о протоколе, ключи устройств и ссылки входа не передаются в список устройств. В API телефона для Tailscale остаются только state, route, exit и peers.
3. Проверьте три состояния устройства в Qt, браузерном и мобильном JS, независимость правила VPN и отсутствие утверждения об одобрении выходного узла при неизвестном результате. Изменения настроек выполняются только подменёнными действиями тестовой среды.
4. Сверьте отсутствие изменений AndroidManifest.xml, targetSdk, Kotlin, APK и пути подключения к шлюзу по сравнению с родителем. Проверка JS не закрывает A4 на телефоне.

## C. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_p2-tailscale-status.md`. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, версии ПО, исходы PIN, Ruff, STATUS, CLIENT, DERP, PANEL, QT, WEB, PACKAGE, количество проверок и пропусков. При ошибке запишите первое воспроизведение и сравнение с родителем. Явно укажите синтетический источник статусов и отсутствие изменений рабочего шлюза. Адреса, ключи, имена устройств, пути, сырые JSON, XML и журналы оставьте локально. После сохранения результатов удалите только свой временный каталог.
