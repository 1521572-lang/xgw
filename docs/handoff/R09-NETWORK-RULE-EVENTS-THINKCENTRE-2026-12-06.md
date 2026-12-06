# ThinkCentre · R-09 · события при одновременной записи правил

`Capture` и `zapret2.Runtime.gate` раньше завершали общее окно `nft monitor`
независимо друг от друга. Кандидат учитывает обе записи. Секунда ожидания
событий отсчитывается от выхода последней операции, в том числе при ошибке.
Диспетчер сохраняет одну проверку правил на завершение окна, включая событие,
которое уже ожидало объединения повторов. События сети и пробуждения от сна
обрабатываются отдельно. [Отчёт M4b R2](https://github.com/1521572-lang/xgw/blob/d73a82888041de8ddb293d2ef42332df82f74cbc/docs/reports/2026-12-06T1130Z_wave-m4b-vpn-server-dns-refresh-r2.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p2-r09-network-rule-events-2026-12-06-ee9f36e6 |
| Кандидат | ee9f36e66bc24a95337e7829b9070f4ea8c0b7b3 |
| Родитель · принятый M4b R2 | dff767fb7266e27b0d8b4d03b354ba7c7b45cdb0 |
| Отчёт M4b R2 | d73a82888041de8ddb293d2ef42332df82f74cbc |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/r09-network-rule-events-20261206 |
| SHA-256 бандла | 98f630cd5f4f16fabe89819c98c77601af5e2b40575296040a63d72beb2ab66a |

[Бандл](artifacts/xgw-r09-network-rule-events.bundle)

## A. Закрепление

Из полного клона XGW задайте `TASK_SHA` коммитом публикации ТЗ и
`TEST_PY` абсолютным путём к Python 3.12 с pytest и зависимостями.
На ThinkCentre используйте обычного пользователя и временный префикс.
При ошибке закрепления опубликуйте `PIN=FAIL` или `PIN=BLOCKED` и
отметьте остальные фазы `NOT_RUN`.

~~~bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r09.XXXXXXXX)
remote=https://github.com/1521572-lang/xgw.git
candidate=ee9f36e66bc24a95337e7829b9070f4ea8c0b7b3
parent=dff767fb7266e27b0d8b4d03b354ba7c7b45cdb0
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/test/r09-network-rule-events-20261206
test "$(id -u)" -ne 0
[[ "${TEST_PY:?}" = /* ]]
test -x "$TEST_PY"
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" show "$TASK_SHA:docs/handoff/R09-NETWORK-RULE-EVENTS-THINKCENTRE-2026-12-06.md" >/dev/null
git -C "$repo" show "$TASK_SHA:docs/handoff/artifacts/xgw-r09-network-rule-events.bundle" \
    > "$work/code.bundle"
printf '%s  %s\n' 98f630cd5f4f16fabe89819c98c77601af5e2b40575296040a63d72beb2ab66a "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" cat-file -e "$base^{commit}"
git clone --quiet --shared --no-checkout "$repo" "$work/repo"
git -C "$work/repo" bundle verify "$work/code.bundle"
git -C "$work/repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/repo" rev-parse "$candidate^")" = "$parent"
mkdir "$work/src"
git -C "$work/repo" archive "$candidate" | tar -xf - -C "$work/src"
cd "$work/src"
export XGW_ROOT="$work/root"
export PYTHONPATH="$work/src/src:$work/src/tests"
printf 'TASK_SHA=%s\nCANDIDATE_SHA=%s\nWORK=%s\n' "$TASK_SHA" "$candidate" "$work"
~~~

## B. Контракты и смежная регрессия

Команды используют подставные `nft`, часы и монитор. Нативный тест
`test_monitor_events_arrive_while_process_runs` требует отдельной
системной фазы с привилегиями. В данном прогоне он снят явно.

~~~bash
cd "$work/src"
run_suite() {
    local name=$1
    local seconds=$2
    shift 2
    local rc=0
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 3s "${seconds}s" "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
        -v -rs --tb=short --basetemp "$work/pt-$name" --junitxml "$work/$name.xml" "$@" || rc=$?
    printf '%s_EXIT=%s\n' "$name" "$rc"
}
run_suite CONTRACTS 120 \
    tests/test_net.py::test_own_rule_loads_open_the_quiet_window \
    tests/test_net.py::test_rule_window_waits_for_capture_and_gate_writers \
    tests/test_events.py::test_rule_check_already_waiting_for_debounce_waits_for_a_new_rule_write \
    tests/test_events.py::test_events_in_the_own_load_window_are_checked_once_it_closes
run_suite REGRESSION 600 tests/test_net.py tests/test_zapret2.py tests/test_events.py \
    --deselect=tests/test_events.py::test_monitor_events_arrive_while_process_runs
run_suite WATCHDOG 240 \
    tests/test_daemon.py::test_daemon_reloads_missing_rules \
    tests/test_daemon.py::test_rules_failure_is_reported_once \
    tests/test_daemon.py::test_guard_reloads_rules_after_a_conncheck_update \
    tests/test_daemon.py::test_daemon_reload_keeps_background_handoff_without_waiting
~~~

| Фаза | Критерий |
|---|---|
| `OVERLAP` | Пока одновременно идут полная загрузка правил и запись gate, преждевременного пробуждения нет. Проверьте оба порядка завершения. Отказ `nft` у gate закрывает только его операцию. Окно закрывается через секунду после выхода последнего писателя. |
| `RULE_WAKE` | В окно попадает чтение уже ожидающего события и удаление правила из XGW. События сети и сна будят немедленно. По закрытии окна правила проверяются один раз. Вне окна отдельные серии обрабатываются как раньше. |
| `REGRESSION` | Прежний разбор событий, перезапуск монитора, ограниченная очередь, изменение gate и загрузка правил сохраняют свои контракты. |
| `WATCHDOG` | Демон восстанавливает недостающие правила и сохраняет действующий порядок при отказе либо перечитывании настроек. |

## Отчёт

Опубликуйте `docs/reports/<UTC>_r09-network-rule-events.md` в
`docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и
SHA-256 бандла, ОС, `PIN`, `OVERLAP`, `RULE_WAKE`, `REGRESSION`,
`WATCHDOG`, числа тестов и пропусков, коды и первую обезличенную ошибку.
JUnit остаётся на ThinkCentre. Укажите нативную системную фазу как `NOT_RUN`.
