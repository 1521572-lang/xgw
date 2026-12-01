# ThinkCentre · восстановление состояния демона XGW

На рабочем `b508a1b8` подтверждено чтение JSON балансировщика. Следующий шаг P2 закрепляет поведение демона перед выделением компонентов. DeepSeek Harness самостоятельно сверяет четыре группы контрактов в приватном префиксе на ThinkCentre с Ubuntu 24.04 LTS. Перезапуск демона и reload моделируются тестами. Рабочий шлюз используется для контрольного чтения полей служб. [Отчёт по рабочему Xray](https://github.com/1521572-lang/xgw/blob/c59476bad0d181a927431df86a08cd5af4410906/docs/reports/2026-12-01T023803Z_p2-xray-balancer-post-install.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `b508a1b8e255a9af0d0515879bf337a3f8db9f2d` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/xray-balancer-json-20261201` |
| SHA-256 бандла | `9ddc873e39c3a1a44e21fdb95c163b7068194d3ceff1fed26ca0ca0b7af8e137` |

[Бандл кандидата](https://github.com/1521572-lang/xgw/blob/2bd593fef5a560c81eecedc9555f37acac55ac32/docs/handoff/artifacts/xgw-xray-balancer-json.bundle)

1. Из приватного клона сверь SHA-256 бандла, `git bundle verify` и полный SHA импортированного кандидата. Извлеки полное дерево через `git archive`. Задай `TREE` абсолютным путём к дереву, `D` абсолютным путём к новому приватному каталогу с правами 0700. Для отдельного окружения pytest задай `XGW_TEST_PYTHON` абсолютным путём к его Python.
2. Прочитай `ActiveState`, `SubState`, `InvocationID`, `ExecMainStartTimestampMonotonic` и `NRestarts` для `xgw`, `xgw-xray` и sing-box по действующему слоту до и после. Сравнение опубликуй как `HOST_FIELDS=MATCH`, `DIFFER` или `UNAVAILABLE`.
3. Запусти группы контрактов по команде ниже. У каждой группы свой временный префикс, журнал и JUnit. При ненулевом коде дождись итогов остальных групп и прочитай журналы локально.

~~~bash
(
set -eu
umask 077
cd "$TREE"
test_python=${XGW_TEST_PYTHON:-/usr/bin/python3}
failures=0

run_phase() {
    label=$1
    shift
    phase=$(mktemp -d "$D/$label.XXXXXXXX")
    mkdir "$phase/home" "$phase/tmp" "$phase/run"
    rc=0
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$phase/home" TMPDIR="$phase/tmp" \
        XDG_RUNTIME_DIR="$phase/run" XGW_ROOT="$phase/xgw" PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 5s 240s "$test_python" -B -P -m pytest \
        -o addopts= -p no:cacheprovider -q -rs --tb=short \
        --basetemp "$phase/pytest" --junitxml="$phase/results.xml" "$@" \
        >"$phase/pytest.log" 2>&1 || rc=$?
    printf '%s_RC=%s\n' "$label" "$rc"
    if [ "$rc" -ne 0 ]; then failures=1; fi
}

run_phase RESTART_DB \
    tests/test_daemon_main.py::test_main_survives_a_daemon_restart \
    tests/test_daemon.py::test_media_budget_stops_before_overrun_and_survives_restart \
    tests/test_store.py::test_scan_body_window_retries_and_quota_across_restart
run_phase RELOAD_HANDOFF \
    tests/test_daemon.py::test_reloaded_settings_keep_the_watchdog_state \
    tests/test_daemon.py::test_reloaded_settings_keep_the_first_check_results \
    tests/test_daemon.py::test_daemon_reload_keeps_background_handoff_without_waiting \
    tests/test_daemon.py::test_freepool_worker_publishes_only_for_compatible_reload
run_phase APPLY_RECOVERY \
    tests/test_applier.py::test_interrupted_api_call_sets_dirty_before_the_first_change \
    tests/test_applier.py::test_same_config_recovery_preserves_last_good_when_restart_fails \
    tests/test_applier.py::test_rollback_to_last_good_when_new_config_does_not_start
run_phase RUNTIME_VIEW tests/test_install_code_runtime.py
exit "$failures"
)
~~~

| Фаза | Условие приёмки |
| --- | --- |
| `RESTART_DB` | Три теста. После нового экземпляра демона восстанавливается ранее выбранный основной сервер, а данные бюджета и повторов читаются из SQLite. |
| `RELOAD_HANDOFF` | Семь тестов. При передаче между экземплярами сохраняются состояние watchdog и результаты первой проверки. Совместимый фоновый результат принимается, несовместимый отклоняется. |
| `APPLY_RECOVERY` | Три теста. Признак незавершённого API-применения появляется до первого изменения, а восстановление использует подтверждённую конфигурацию. |
| `RUNTIME_VIEW` | Девять тестов. Для штатного слота нужны согласованные сведения из статуса, временного состояния и полей службы. Противоречие блокирует допуск. |

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p2-daemon-state-boundaries.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, `PIN`, все четыре группы и `HOST_FIELDS`. Для каждой группы приведи число прошедших, пропущенных, упавших, код выхода и причину блокировки, если она есть. Приватные файлы и журналы остаются у исполнителя.

`xgw-acceptance-v1` не содержит этой матрицы восстановления. Один Markdown допустим для текущего ручного прогона. Для автоматического запуска нужна регистрация фазы на ThinkCentre.
