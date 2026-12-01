# ThinkCentre · выбор основного сервера

На кандидате `c916b3e8c914b1e94f4f65a70af5fb4113cd58d9` ThinkCentre принял расчёт периода сканирования по суточному бюджету. Следующий кандидат выделяет выбор основного сервера в модуль замеров скорости. Демон по-прежнему применяет решение и публикует событие. [Отчёт о периоде сканирования](https://github.com/1521572-lang/xgw/blob/9214c2b1ed90b6700b9e162d34812627c8c59d86/docs/reports/2026-12-01T071917Z_p2-daemon-scan-schedule.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `236bdcf300c6046130b85716709235ce040ffaf0` |
| Родитель | `c916b3e8c914b1e94f4f65a70af5fb4113cd58d9` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/daemon-main-choice-20261201` |
| SHA-256 бандла | `d7108278c4d76978632c3b5a27e95e9c59e4550d76cf17bf0d34c8c3cbab3654` |

[Бандл кандидата](artifacts/xgw-daemon-main-choice.bundle)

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

run_phase SELECTION \
    tests/test_speed.py::test_best_prefers_measured_speed_then_delay \
    tests/test_speed.py::test_choose_main_prefers_ready_candidates_and_reports_pending_measurements \
    tests/test_speed.py::test_choose_main_uses_previous_exit_even_when_all_candidates_are_cooling \
    tests/test_speed.py::test_faster_needs_the_gain \
    tests/test_speed.py::test_replacement_keeps_the_country
run_phase DAEMON tests/test_daemon.py tests/test_daemon_main.py tests/test_watchdog_progress_gate.py
run_phase RELEASE_LAYOUT tests/test_build_release.py
exit "$failures"
)
~~~

`SELECTION=PASS` требует оба контракта `test_choose_main_*`. Проверь приоритет доступного кандидата над недавно отказавшим, включение кандидата в момент истечения отсрочки, предварительный выбор при незавершённых замерах и возврат к общему пулу, когда отсрочены все кандидаты. При замене отказавшего основного проверь предпочтение той же страны и другой подписки среди доступных кандидатов.

`DAEMON=PASS` покрывает обычный цикл, замену отказавшего основного, ручное закрепление, восстановление после перезапуска, передачу состояния при reload и watchdog. `RELEASE_LAYOUT=PASS` подтверждает состав архива. Для каждой группы проверь JUnit и приведи число прошедших, число пропусков и код выхода. Ожидаемые числа прошедших тестов — 5, 222 и 17, без пропусков.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p2-daemon-main-choice.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, `PIN`, все три группы и `HOST_FIELDS`. Для блокеров укажи фазу и обезличенную причину. Приватные файлы, JUnit и журналы остаются у исполнителя.

Для автоматической очереди требуется зарегистрировать на ThinkCentre рецептуру с полной матрицей `SELECTION`, `DAEMON` и `RELEASE_LAYOUT`. Текущая `xgw-acceptance-v1` поддерживает общий `daemon-contracts`. Настоящее ТЗ запускается вручную, один Markdown допустим для отчёта.
