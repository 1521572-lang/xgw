# ThinkCentre · перевод запасного сервера в работу

На кандидате `b48a1da194164e19e92fdc9de9be7dc0bcda0d05` ThinkCentre принял правило плановой замены основного сервера. Следующий кандидат выделяет выбор участника для замены запасным в модуль ротации. Демон применяет план и подтверждает перевод по наблюдению ядра. [Отчёт о плановой замене](https://github.com/1521572-lang/xgw/blob/14c4cb1eca96e5d1ca20e077624529345eb273c9/docs/reports/2026-12-01T075326Z_p2-daemon-main-replacement.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `f457e0902156fd357e420f9c3423bd12e97a08b2` |
| Родитель | `b48a1da194164e19e92fdc9de9be7dc0bcda0d05` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/daemon-main-promotion-20261201` |
| SHA-256 бандла | `2f35ec77273ecd3d0faff2387bc3e5e30adab18e06f1e19c959752697a9eba55` |

[Бандл кандидата](artifacts/xgw-daemon-main-promotion.bundle)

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

run_phase ROTATION_AND_SELECTION \
    tests/test_rotation.py \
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

`ROTATION_AND_SELECTION=PASS` требует три параметра `test_plan_promotion_keeps_the_main_and_prefers_the_weakest` и три параметра `test_plan_promotion_requires_a_known_spare_and_a_replaceable_member`. Проверь сохранение основного, приоритет участника без подтверждения работоспособности, сортировку по рейтингу и по тегу при равном рейтинге. Сверь отказ от плана при неизвестном отпечатке и при отсутствии участника для замены. Остальные тесты подтверждают ротацию, выбор основного и пороги его плановой замены.

`DAEMON=PASS` покрывает обычный цикл, перевод запасного после пересборки, подтверждение новым наблюдением ядра, замену после отказа, ручное закрепление, восстановление после перезапуска, передачу состояния при reload и watchdog. `RELEASE_LAYOUT=PASS` подтверждает состав архива. Для каждой группы проверь JUnit и приведи число прошедших, число пропусков и код выхода. Ожидаемые числа прошедших тестов — 24, 222 и 17, без пропусков.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p2-daemon-main-promotion.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, `PIN`, все три группы и `HOST_FIELDS`. Для блокеров укажи фазу и обезличенную причину. Приватные файлы, JUnit и журналы остаются у исполнителя.

Для автоматической очереди требуется зарегистрировать на ThinkCentre рецептуру с полной матрицей `ROTATION_AND_SELECTION`, `DAEMON` и `RELEASE_LAYOUT`. Текущая `xgw-acceptance-v1` поддерживает общий `daemon-contracts`. Настоящее ТЗ запускается вручную, один Markdown допустим для отчёта.
