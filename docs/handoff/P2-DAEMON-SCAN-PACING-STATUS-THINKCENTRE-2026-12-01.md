# ThinkCentre · статистика темпа проверок

На кандидате `4de477d3ed3ee9f3593b87795ff790f2ec7f9d87` ThinkCentre подтвердил работу отсрочки при коротком окне watchdog и приоритет срочных проб. Новый кандидат собирает историю и счётчики темпа в модуле сканирования. Схема `scan_pacing` в публичном `status.json` сохраняется. [Отчёт об окне watchdog](https://github.com/1521572-lang/xgw/blob/4518894617c499dec656db5798054184f3d810ee/docs/reports/2026-12-01T041341Z_p2-daemon-scan-slot.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `12d52ee9a9602a3917ffd8d36407e229a15954b4` |
| Родитель | `4de477d3ed3ee9f3593b87795ff790f2ec7f9d87` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/daemon-scan-pacing-status-20261201` |
| SHA-256 бандла | `e20f1d5739f1280a07c1bbd6130bdbef26c0c15421f6e4b72d2e23a10ac3002f` |

[Бандл кандидата](artifacts/xgw-daemon-scan-pacing-status.bundle)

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

run_phase ORDER_AND_PACING tests/test_scan_pacing.py
run_phase DAEMON tests/test_daemon.py tests/test_daemon_main.py tests/test_watchdog_progress_gate.py
run_phase RELEASE_LAYOUT tests/test_build_release.py
exit "$failures"
)
~~~

`ORDER_AND_PACING=PASS` требует `test_scan_pacing_preserves_recent_and_lifetime_counts`. Проверь, что окно хранит 40 последних проб, в статусе видны последние 20 плановых пауз, а итоги с запуска продолжают учитывать пробы после вытеснения старых записей. Сверь исключение первой пробы шага из счётчиков пауз, округление, случаи вне диапазона, срочные пробы и независимость возвращаемого снимка. Существующие контракты должны подтвердить поля `scan_pacing` через `Daemon.status()`, а также очередь, паузы, бюджет, отмену и окно watchdog.

`DAEMON=PASS` покрывает обычный цикл, круг резерва, восстановление основного сервера и передачу фоновой работы при reload. `RELEASE_LAYOUT=PASS` подтверждает состав архива. Для каждой группы проверь JUnit и приведи число прошедших, пропусков и код выхода. Ожидаемые числа прошедших тестов — 28, 222 и 17, без пропусков.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p2-daemon-scan-pacing-status.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, `PIN`, все три группы и `HOST_FIELDS`. Для блокеров укажи фазу и обезличенную причину. Приватные файлы, JUnit и журналы остаются у исполнителя.

Для автоматической очереди требуется зарегистрировать на ThinkCentre рецептуру с полной матрицей `ORDER_AND_PACING`, `DAEMON` и `RELEASE_LAYOUT`. Текущая `xgw-acceptance-v1` поддерживает общий `daemon-contracts`. Настоящее ТЗ запускается вручную, один Markdown допустим для отчёта.
