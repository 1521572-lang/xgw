# ThinkCentre · порядок проверок запасных серверов

Первый шаг P2 выделяет выбор кандидатов для проверок запасных из `Daemon._queue_scan()` в `watch.scan.planned_spares()`. Функция выдаёт теги в порядке рейтинга, приоритета альтернативного пути и случайного выбора внутри равного приоритета. В ручной проверке допускаются запасные с нулевым рейтингом или без известной стоимости. На предыдущей ревизии принято восстановление состояния демона. [Отчёт по восстановлению](https://github.com/1521572-lang/xgw/blob/814b9780d4b5177b6b0591dddf1cf26352c23968/docs/reports/2026-12-01T031829Z_p2-daemon-state-boundaries.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `59fbe8f1ff1fd682b1262d936d8d6818d96374d4` |
| Родитель | `b508a1b8e255a9af0d0515879bf337a3f8db9f2d` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/daemon-planned-spares-20261201` |
| SHA-256 бандла | `6be107ed3731bb2bada11818c34211e1f519bd37c52b2a216f1e86b989e0bc2b` |

[Бандл кандидата](artifacts/xgw-daemon-planned-spares.bundle)

DeepSeek Harness самостоятельно выполняет проверку на ThinkCentre с Ubuntu 24.04 LTS от обычной учётной записи в приватном префиксе. Тесты используют синтетические данные и подставной системный слой. Рабочие службы используются только для контрольного чтения.

1. Из приватного клона сверь SHA-256 бандла и `git bundle verify`. Импортируй закреплённый ref, сравни полный SHA и извлеки полное дерево через `git archive`. Укажи `PIN`.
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

run_phase ORDER_AND_PACING tests/test_scan_pacing.py
run_phase DAEMON tests/test_daemon.py tests/test_daemon_main.py tests/test_watchdog_progress_gate.py
run_phase RELEASE_LAYOUT tests/test_build_release.py
exit "$failures"
)
~~~

`ORDER_AND_PACING=PASS` требует оба параметра `test_planned_spares_ranks_and_filters_candidates`, а также проверки пауз, бюджета, отмены и аварийной очереди. `DAEMON=PASS` покрывает обычный цикл, восстановление основного сервера и передачу фоновой работы при reload. `RELEASE_LAYOUT=PASS` подтверждает состав архива. Для каждой группы проверь JUnit и приведи число прошедших, ожидаемых пропусков и код выхода.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p2-daemon-planned-spares.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, `PIN`, все три группы и `HOST_FIELDS`. Для блокеров укажи фазу и обезличенную причину. Приватные файлы и журналы остаются у исполнителя.

`xgw-acceptance-v1` поддерживает общий прогон `daemon-contracts`. Для автоматического запуска этой матрицы с `test_scan_pacing.py` и тестами сборки нужна регистрация отдельной фазы. Один Markdown допустим для текущего ручного прогона.
