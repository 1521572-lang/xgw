# ThinkCentre · окно watchdog для плановых проверок

В изолированном прогоне ThinkCentre на `7422b7085271f4f49cf6f0605ddd0d012f4ec7d3` прошли 262 теста, включая пополнение очереди. В новом кандидате модуль сканирования определяет, хватает ли времени до следующего тика watchdog. Демон по-прежнему управляет очередью, одноразовой отсрочкой и выполнением проб. [Отчёт о пополнении очереди](https://github.com/1521572-lang/xgw/blob/1e69d76dd82fd2b12f94b259b8e615c9c09d06f8/docs/reports/2026-12-01T035725Z_p2-daemon-scan-queue.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `4de477d3ed3ee9f3593b87795ff790f2ec7f9d87` |
| Родитель | `7422b7085271f4f49cf6f0605ddd0d012f4ec7d3` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/daemon-scan-slot-20261201` |
| SHA-256 бандла | `054edef3a6eaeff99295dd379433309cb5d4c79c882c350fe8942c4edde6bb42` |

[Бандл кандидата](artifacts/xgw-daemon-scan-slot.bundle)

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

`ORDER_AND_PACING=PASS` требует четыре параметра `test_watchdog_slot_requires_less_than_the_minimum_window` и оба существующих контракта `test_busy_watchdog_*`. При запасе ровно 5 секунд правило позволяет начать плановую проверку. При меньшем запасе она откладывается один раз, а при повторном дефиците выполняется одна проба. Исчезнувший тег пропускается. Без времени начала тика и при нулевом интервале отсрочки нет. Ручные и срочные пробы, проверка участника и деградировавшее состояние сохраняют приоритет. Проверь существующие контракты очереди, пауз, бюджета и отмены.

`DAEMON=PASS` покрывает обычный цикл, круг резерва, восстановление основного сервера и передачу фоновой работы при reload. `RELEASE_LAYOUT=PASS` подтверждает состав архива. Для каждой группы проверь JUnit и приведи число прошедших, пропусков и код выхода. Ожидаемые числа прошедших тестов — 27, 222 и 17, без пропусков.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p2-daemon-scan-slot.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, `PIN`, все три группы и `HOST_FIELDS`. Для блокеров укажи фазу и обезличенную причину. Приватные файлы, JUnit и журналы остаются у исполнителя.

Для автоматической очереди требуется зарегистрировать на ThinkCentre рецептуру с полной матрицей `ORDER_AND_PACING`, `DAEMON` и `RELEASE_LAYOUT`. Текущая `xgw-acceptance-v1` поддерживает общий `daemon-contracts`. Настоящее ТЗ запускается вручную, один Markdown допустим для отчёта.
