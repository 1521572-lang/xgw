# ThinkCentre · P2 · Tailscale R2 · неполный статус шлюза

Flash, выполните один изолированный проход. В [отчёте R1](https://github.com/1521572-lang/xgw/blob/fd37573d0511121cffd32449be2089013aced2d2/docs/reports/2026-12-12T1937Z_p2-tailscale-status.md) есть два вывода, которые требуют отдельных проверок. Пустое значение в stale_peers относилось к BackendState. В тесте адресов дублировались записи устройств. Теперь проверяем Running с неполным Self и повторы адресов самого шлюза. Рабочий шлюз, реальные CLI и профиль Tailscale, службы, настройки, телефон и APK не трогать. Без sudo, установки Tailscale и сетевых проб в tailnet. Тесты панели используют локальные фикстуры. При любом исходе опубликуйте один обезличенный отчёт.

Проверяем синтетические ответы по схемам 1.104.1 и 1.106.5. В [PeerStatus](https://github.com/tailscale/tailscale/blob/main/ipn/ipnstate/ipnstate.go) Online характеризует связь устройства с управлением. LastProtocol хранит историю. Назначенное правило выхода и наличие связи показываются отдельно.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-tailscale-status-r2-2026-12-12-3c852aec` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/3c852aeca452e43f1221e6d39b9d1e43e512143b) | `3c852aeca452e43f1221e6d39b9d1e43e512143b` |
| Родитель и предок бандла | `dc0c706c295e9664adf4a6278cb7619f343ca3a1` |
| Ветка бандла | `refs/heads/test/p2-tailscale-status-r2-20261212` |
| SHA-256 бандла | `054a8636dff12aaef9c955d7bcd08dceea00b2149cca8cb79405358f6c5d5610` |

## A. Закрепление

В Bash обычным пользователем из клона на Ubuntu 24.04 amd64 задайте полный SHA ТЗ из NEXT_STEP в `TASK_SHA` и абсолютный путь к Python с pytest в `TEST_PY`. Нужны PyQt6, QtSvg, Ruff и Node.js с node:test. Остановитесь при расхождении PIN.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
candidate=3c852aeca452e43f1221e6d39b9d1e43e512143b
parent=dc0c706c295e9664adf4a6278cb7619f343ca3a1
ref=refs/heads/test/p2-tailscale-status-r2-20261212
card=docs/handoff/P2-TAILSCALE-STATUS-R2-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-tailscale-status-r2.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /var/tmp/xgw-ts-status-r2.XXXXXXXX)
mkdir "$work"/{source,parent}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 054a8636dff12aaef9c955d7bcd08dceea00b2149cca8cb79405358f6c5d5610 "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
test "$(git bundle list-heads "$work/code.bundle")" = "$candidate $ref"
git -C "$repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$repo" rev-parse "$candidate^")" = "$parent"
git -C "$repo" diff --check "$parent" "$candidate"
files=(src/xgw/tailscale.py tests/test_tailscale.py tests/test_tailscale_t2.py)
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
# Отдельная копия кода родителя с одним модулем тестов из кандидата.
mkdir "$work/replay"
git -C "$repo" archive "$parent" | tar -xf - -C "$work/replay"
cp tests/test_tailscale.py "$work/replay/tests/test_tailscale.py"
(cd "$work/replay" && suite BEFORE tests/test_tailscale.py \
    -k 'missing_self_cannot_confirm_peer or deduplicates_self_addresses')
~~~

Проверьте JUnit и TAP. В BEFORE ожидается RC=1 и ровно семь падений на проверках результата. В шести случаях прежний код возвращает online=True вместо None. В седьмом остаются повторы адресов. Ошибка импорта, отсутствие тестов и тайм-аут не подтверждают дефект. Для этих же семи nodeid в STATUS требуются семь успешных результатов. Приложите к отчёту краткое сравнение. При расхождении укажите фактические результаты.

1. В STATUS ожидается 23/23, включая проверку обоих форматов. При Running и пропущенном, пустом или неверном Self устройство сохраняет имя и адрес. Его присутствие неизвестно. Для Self и Peer отдельно различите логическое true, строку "true", 1, 0, null и контейнеры. Проверьте, что при Self.Online=true доступны оба значения Peer.Online.
2. В card_forgets_presence_across_refreshes убедитесь, что после исчезновения Self карточка и API телефона сбрасывают статус устройства. Состояние службы остаётся running, правило direct и адрес сохраняются. После возврата Self статус восстанавливается. Отдельно проверьте Self.Online=false.
3. Проверьте однократный вывод IPv4 и эквивалентных написаний IPv6 с сохранением порядка первого появления. При подтверждённой связи шлюза конфликтующие статусы одного адреса устройства дают одно устройство с неизвестным статусом.
4. Сверьте CLIENT, DERP, PANEL, QT, WEB, PACKAGE с R1. STATUS входит в общие наборы. BEFORE считайте отдельно. Для живой проверки Xray в test_appapi ожидается пропуск без XGW_XRAY_BIN. При неожиданном сбое повторите точный nodeid отдельно и в исходнике родителя при наличии такого же теста. Используйте `(cd "$work/parent" && suite BASELINE '<nodeid>')` с разными именами файлов для повторов. Проверка JS не закрывает A4 на телефоне.

## C. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_p2-tailscale-status-r2.md`. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, версии ПО, ветку бандла, исходы PIN, Ruff, BEFORE, STATUS, CLIENT, DERP, PANEL, QT, WEB, PACKAGE, количество проверок и пропусков. При ошибке запишите первое воспроизведение и сравнение с родителем. Явно укажите синтетический источник статусов и отсутствие изменений рабочего шлюза. Адреса, ключи, имена устройств, пути, сырые JSON, XML и журналы оставьте локально. После сохранения результатов удалите только свой временный каталог.
