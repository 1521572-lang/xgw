# ThinkCentre · пополнение очереди проверок

На предыдущем кандидате ThinkCentre подтвердил порядок проверок запасных. Теперь правила пополнения очереди переиспользуются в планировании запасных и обычном круге проверок резерва. При ручном и аварийном планировании выбранные теги встают в новом порядке после остальных записей. Обычное пополнение добавляет только отсутствующие теги. [Отчёт планирования](https://github.com/1521572-lang/xgw/blob/ebcbb6d7591ac8393c3f7803f30065988cd01577/docs/reports/2026-12-01T034030Z_p2-daemon-planned-spares.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `7422b7085271f4f49cf6f0605ddd0d012f4ec7d3` |
| Родитель | `59fbe8f1ff1fd682b1262d936d8d6818d96374d4` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/daemon-scan-queue-20261201` |
| SHA-256 бандла | `190e383423222303a6238432e5b89989c3559191715ab5fbf558e524f6bfa198` |

[Бандл кандидата](artifacts/xgw-daemon-scan-queue.bundle)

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

`ORDER_AND_PACING=PASS` требует оба параметра `test_merge_queue_preserves_pending_order_and_avoids_existing_duplicates`. Сверь обычное дополнение и ручную перестановку без повторной вставки, сохранение участников и проб профилей, паузы, бюджет и отмену. `DAEMON=PASS` покрывает обычный цикл, круг резерва, восстановление основного сервера и передачу фоновой работы при reload. `RELEASE_LAYOUT=PASS` подтверждает состав архива. Для каждой группы проверь JUnit и приведи число прошедших, ожидаемых пропусков и код выхода.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p2-daemon-scan-queue.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, `PIN`, все три группы и `HOST_FIELDS`. Для блокеров укажи фазу и обезличенную причину. Приватные файлы и журналы остаются у исполнителя.

`xgw-acceptance-v1` поддерживает общий прогон `daemon-contracts`. Для автоматического запуска этой матрицы с `test_scan_pacing.py` и тестами сборки нужна регистрация отдельной фазы. Один Markdown допустим для текущего ручного прогона.
