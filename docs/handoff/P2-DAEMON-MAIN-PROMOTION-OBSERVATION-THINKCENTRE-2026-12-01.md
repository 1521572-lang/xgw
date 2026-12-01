# ThinkCentre · подтверждение перевода запасного сервера

На кандидате `f457e0902156fd357e420f9c3423bd12e97a08b2` ThinkCentre принял выбор участника для замены запасным. Следующий кандидат выделяет состояние ожидающего подтверждения перевода и чтение результата наблюдения ядра. Демон управляет сроком ожидания, отсрочкой после отказа и выбором основного сервера. [Отчёт о переводе запасного сервера](https://github.com/1521572-lang/xgw/blob/54fe56f97a35a2a841c311e3f54908508c9829ba/docs/reports/2026-12-01T083432Z_p2-daemon-main-promotion.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `9761e7567e08834b2bafd4e4312fafc39038c47b` |
| Родитель | `f457e0902156fd357e420f9c3423bd12e97a08b2` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/daemon-main-promotion-observation-20261201` |
| SHA-256 бандла | `5da95f6ff24b72f7971a66547254a7d113a511a2b0172a9a452ef13e5cdc1871` |

[Бандл кандидата](artifacts/xgw-daemon-main-promotion-observation.bundle)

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
    limit=$2
    shift 2
    phase=$(mktemp -d "$D/$label.XXXXXXXX")
    mkdir "$phase/home" "$phase/tmp" "$phase/run"
    rc=0
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$phase/home" TMPDIR="$phase/tmp" \
        XDG_RUNTIME_DIR="$phase/run" XGW_ROOT="$phase/xgw" PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 5s "$limit" "$test_python" -B -P -m pytest \
        -o addopts= -p no:cacheprovider -q -rs --tb=short \
        --basetemp "$phase/pytest" --junitxml="$phase/results.xml" "$@" \
        >"$phase/pytest.log" 2>&1 || rc=$?
    printf '%s_RC=%s\n' "$label" "$rc"
    if [ "$rc" -ne 0 ]; then failures=1; fi
}

run_phase ROTATION_AND_SELECTION 12m \
    tests/test_rotation.py \
    tests/test_speed.py::test_best_prefers_measured_speed_then_delay \
    tests/test_speed.py::test_choose_main_prefers_ready_candidates_and_reports_pending_measurements \
    tests/test_speed.py::test_choose_main_uses_previous_exit_even_when_all_candidates_are_cooling \
    tests/test_speed.py::test_faster_needs_the_gain \
    tests/test_speed.py::test_replacement_keeps_the_country \
    tests/test_speed.py::test_faster_replacement_respects_gain_and_hold \
    tests/test_speed.py::test_faster_replacement_evaluates_only_the_highest_ranked_candidate
run_phase DAEMON 15m tests/test_daemon.py tests/test_daemon_main.py tests/test_watchdog_progress_gate.py
run_phase RELEASE_LAYOUT 12m tests/test_build_release.py
exit "$failures"
)
~~~

`ROTATION_AND_SELECTION=PASS` подтверждает действующие контракты выбора и замены. `DAEMON=PASS` требует пять параметров `test_pending_promotion_waits_for_kernel_observation` и `test_pending_promotion_survives_reload`. Проверь ожидание при отсутствии участника или результата на границе срока, завершение ожидания после границы, отсрочку после отказа ядра и подтверждение живого участника. Сверь перенос ожидающего перевода при reload и подтверждение новым экземпляром. Существующие контракты проверяют применение плана, нормальный цикл, закрепление и восстановление основного. Тест удержания теперь доводит часы до верхней границы фонового интервала замера. Локально при множителе 1,2 прежний тест падал, обновлённый проходит.

`RELEASE_LAYOUT=PASS` подтверждает состав архива. Для каждой группы проверь JUnit и приведи число прошедших, число пропусков и код выхода. Ожидаемые числа прошедших тестов — 24, 228 и 17, без пропусков. Лимит группы `DAEMON` составляет 15 минут. В предыдущем прогоне она заняла 11 минут 51 секунду.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p2-daemon-main-promotion-observation.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, `PIN`, все три группы и `HOST_FIELDS`. Для блокеров укажи фазу и обезличенную причину. Приватные файлы, JUnit и журналы остаются у исполнителя.

Для автоматической очереди требуется зарегистрировать на ThinkCentre рецептуру с полной матрицей `ROTATION_AND_SELECTION`, `DAEMON` и `RELEASE_LAYOUT`. Текущая `xgw-acceptance-v1` поддерживает общий `daemon-contracts`. Настоящее ТЗ запускается вручную, один Markdown допустим для отчёта.
