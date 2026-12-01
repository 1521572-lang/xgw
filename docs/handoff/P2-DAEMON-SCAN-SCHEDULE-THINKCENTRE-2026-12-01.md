# ThinkCentre · период сканирования по суточному бюджету

На кандидате `12d52ee9a9602a3917ffd8d36407e229a15954b4` ThinkCentre подтвердил историю проб и счётчики пауз. Новый кандидат рассчитывает период планового сканирования запасных и остаток суточного лимита в модуле статуса, рядом с расчётом бюджета. Демон читает журнал, обновляет текущий период и сообщает об изменениях. [Отчёт о статистике темпа](https://github.com/1521572-lang/xgw/blob/73645bc3a482777f3bd8108de97b6ca06c2a3019/docs/reports/2026-12-01T064328Z_p2-daemon-scan-pacing-status.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `c916b3e8c914b1e94f4f65a70af5fb4113cd58d9` |
| Родитель | `12d52ee9a9602a3917ffd8d36407e229a15954b4` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/daemon-scan-schedule-20261201` |
| SHA-256 бандла | `5a91b249b911c8beb8440ade39534c54827f6fbfc14c2446ccb9f5a3819c82e4` |

[Бандл кандидата](artifacts/xgw-daemon-scan-schedule.bundle)

DeepSeek Harness самостоятельно выполняет проверку на ThinkCentre с Ubuntu 24.04 LTS от обычной учётной записи в приватном префиксе. Тесты используют синтетические данные и подставной системный слой. Рабочие службы используются только для контрольного чтения.

1. Закрепи коммит ветки `docs/thinkcentre-updates`, из которого берёшь ТЗ и бандл. В приватном клоне сверь SHA-256, `git bundle verify`, указанный ref, полные SHA кандидата и родителя. Извлеки полное дерево кандидата через `git archive`. Укажи `PIN`.
2. Приватно прочитай `ActiveState`, `SubState`, `InvocationID`, `ExecMainStartTimestampMonotonic` и `NRestarts` для `xgw`, `xgw-xray` и sing-box в действующем слоте до и после. Опубликуй `HOST_FIELDS=MATCH`, `DIFFER` или `UNAVAILABLE`.
3. Задай `TREE` абсолютным путём к извлечённому дереву, `D` абсолютным путём к новому приватному каталогу с правами 0700. Для отдельного окружения pytest задай `XGW_TEST_PYTHON` абсолютным путём к его Python. Запусти группы командой ниже.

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
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 5s 12m "$test_python" -B -P -m pytest \
        -o addopts= -p no:cacheprovider -q -rs --tb=short \
        --basetemp "$phase/pytest" --junitxml="$phase/results.xml" "$@" \
        >"$phase/pytest.log" 2>&1 || rc=$?
    printf '%s_RC=%s\n' "$label" "$rc"
    if [ "$rc" -ne 0 ]; then failures=1; fi
}

run_phase BUDGET_AND_PACING tests/test_scan_pacing.py \
    tests/test_runtime.py::test_probe_budget_matches_spec_example \
    tests/test_runtime.py::test_probe_budget_of_the_default_url_fits_the_daily_limit \
    tests/test_runtime.py::test_probe_budget_uses_the_measured_size \
    tests/test_runtime.py::test_budget_does_not_advise_cuts_while_the_probe_size_is_a_guess \
    tests/test_store.py::test_ledger_purposes_and_migration_of_old_journal \
    tests/test_store.py::test_ledger_stretches_spare_scans_only_past_the_room
run_phase DAEMON tests/test_daemon.py tests/test_daemon_main.py tests/test_watchdog_progress_gate.py
run_phase RELEASE_LAYOUT tests/test_build_release.py
exit "$failures"
)
~~~

`BUDGET_AND_PACING=PASS` требует три параметра `test_spare_scan_schedule_reserves_budget_for_members_and_devices` и два параметра `test_daemon_scan_period_uses_ledger_or_keeps_forecast`. Проверь исходный период при неизвестном размере пробы, размер из URL и приоритет измеренного размера. Сверь резерв бюджета на проверки участников и устройств, растяжение периода по журналу и сохранение прогнозного периода при ошибке чтения журнала. Остальные тесты подтверждают оценку бюджета, учёт трафика по назначению, очередь, темп и отсрочку.

`DAEMON=PASS` покрывает обычный цикл, круг резерва, восстановление основного сервера и передачу фоновой работы при reload. `RELEASE_LAYOUT=PASS` подтверждает состав архива. Для каждой группы проверь JUnit и приведи число прошедших, пропусков и код выхода. Ожидаемые числа прошедших тестов — 39, 222 и 17, без пропусков.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p2-daemon-scan-schedule.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, `PIN`, все три группы и `HOST_FIELDS`. Для блокеров укажи фазу и обезличенную причину. Приватные файлы, JUnit и журналы остаются у исполнителя.

Для автоматической очереди требуется зарегистрировать на ThinkCentre рецептуру с полной матрицей `BUDGET_AND_PACING`, `DAEMON` и `RELEASE_LAYOUT`. Текущая `xgw-acceptance-v1` поддерживает общий `daemon-contracts`. Настоящее ТЗ запускается вручную, один Markdown допустим для отчёта.
