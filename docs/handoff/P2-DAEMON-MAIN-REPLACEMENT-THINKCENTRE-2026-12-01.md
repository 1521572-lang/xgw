# ThinkCentre · плановая замена основного сервера

На кандидате `236bdcf300c6046130b85716709235ce040ffaf0` ThinkCentre принял выбор основного сервера. Следующий кандидат выделяет выбор плановой замены по выигрышу и времени удержания в модуль замеров скорости. Демон формирует список допустимых кандидатов, применяет решение и ведёт состояние. [Отчёт о выборе основного сервера](https://github.com/1521572-lang/xgw/blob/522e35d0cdcc46410686742fb4d7bcd48dccee40/docs/reports/2026-12-01T073630Z_p2-daemon-main-choice.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `b48a1da194164e19e92fdc9de9be7dc0bcda0d05` |
| Родитель | `236bdcf300c6046130b85716709235ce040ffaf0` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/daemon-main-replacement-20261201` |
| SHA-256 бандла | `fd586053b3b7ee1cac8ba38b467f5843e6b0e68cc5824ab6881ce4dbb1235387` |

[Бандл кандидата](artifacts/xgw-daemon-main-replacement.bundle)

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
    tests/test_speed.py::test_replacement_keeps_the_country \
    tests/test_speed.py::test_faster_replacement_respects_gain_and_hold \
    tests/test_speed.py::test_faster_replacement_evaluates_only_the_highest_ranked_candidate
run_phase DAEMON tests/test_daemon.py tests/test_daemon_main.py tests/test_watchdog_progress_gate.py
run_phase RELEASE_LAYOUT tests/test_build_release.py
exit "$failures"
)
~~~

`SELECTION=PASS` требует пять параметров `test_faster_replacement_respects_gain_and_hold` и `test_faster_replacement_evaluates_only_the_highest_ranked_candidate`. Проверь момент истечения удержания, достаточный и недостаточный выигрыш, замену при предварительном выборе и отсутствие замены без замера соперника. Сверь отказ от замены при пустом списке и когда лучший по рейтингу кандидат не проходит порог выигрыша.

`DAEMON=PASS` покрывает обычный цикл, удержание основного, продвижение запасного, замену после отказа, ручное закрепление, восстановление после перезапуска, передачу состояния при reload и watchdog. `RELEASE_LAYOUT=PASS` подтверждает состав архива. Для каждой группы проверь JUnit и приведи число прошедших, число пропусков и код выхода. Ожидаемые числа прошедших тестов — 11, 222 и 17, без пропусков.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p2-daemon-main-replacement.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, `PIN`, все три группы и `HOST_FIELDS`. Для блокеров укажи фазу и обезличенную причину. Приватные файлы, JUnit и журналы остаются у исполнителя.

Для автоматической очереди требуется зарегистрировать на ThinkCentre рецептуру с полной матрицей `SELECTION`, `DAEMON` и `RELEASE_LAYOUT`. Текущая `xgw-acceptance-v1` поддерживает общий `daemon-contracts`. Настоящее ТЗ запускается вручную, один Markdown допустим для отчёта.
