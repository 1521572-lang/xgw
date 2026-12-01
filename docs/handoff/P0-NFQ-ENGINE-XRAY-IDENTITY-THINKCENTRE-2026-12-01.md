# ThinkCentre · допуск сокетов Xray в очередь Engine

ThinkCentre принял исключение штатного sing-box из очереди Engine на кандидате `f981adc485b3a3801c445867cbc8d17c4bed268e`. Прошли 355 тестов, 16 штатно пропущены, `HOST_FIELDS=MATCH`. Новый кандидат требует одновременного совпадения метки обхода и UID отдельной учётной записи Xray. [Отчёт об исключении sing-box](https://github.com/1521572-lang/xgw/blob/7fd17044f02d4bc231044e1b14ac3cb5b1091114/docs/reports/2026-12-01T130655Z_p0-nfq-engine-singbox-isolation.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `6cf0557a3e65438b30afddc0bdb7308db651e4dd` |
| Родитель | `f981adc485b3a3801c445867cbc8d17c4bed268e` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/nfq-engine-xray-identity-20261201` |
| SHA-256 бандла | `d263624b8f72ce8185ac23d63c50cfa64fc5ac235beb962b527b1bf85d3872ac` |

[Бандл кандидата](artifacts/xgw-nfq-engine-xray-identity.bundle)

DeepSeek Harness выполняет задание на ThinkCentre с Ubuntu 24.04 LTS от обычной учётной записи в приватном префиксе. Тесты используют синтетические данные и подставной системный слой. Рабочие службы используются только для контрольного чтения.

1. Закрепи коммит `docs/thinkcentre-updates`, из которого берёшь ТЗ и бандл. В приватном клоне проверь SHA-256, `git bundle verify`, указанный ref, полные SHA кандидата и родителя. Извлеки полное дерево кандидата через `git archive`. Укажи `PIN`.
2. Приватно прочитай `ActiveState`, `SubState`, `InvocationID`, `ExecMainStartTimestampMonotonic` и `NRestarts` для `xgw`, `xgw-xray`, sing-box в действующем слоте и для загруженных служб NFQUEUE до и после. Опубликуй `HOST_FIELDS=MATCH`, `DIFFER` или `UNAVAILABLE` и причину, если чтение неполное.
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
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 5s 8m "$test_python" -B -P -m pytest \
        -o addopts= -p no:cacheprovider -q -rs --tb=short \
        --basetemp "$phase/pytest" --junitxml="$phase/results.xml" "$@" \
        >"$phase/pytest.log" 2>&1 || rc=$?
    printf '%s_RC=%s\n' "$label" "$rc"
    if [ "$rc" -ne 0 ]; then failures=1; fi
}

run_phase ENGINE tests/test_nfqws2.py tests/test_desync_worker.py tests/test_desync_standalone.py
run_phase CAPTURE tests/test_net.py tests/test_nft.py
run_phase STATUS_AND_RELEASE tests/test_zapret2_panel.py tests/test_build_release.py
exit "$failures"
)
~~~

- `ENGINE` проверяет, что в сгенерированных правилах очереди для TCP и UDP одновременно требуются UID штатного Xray и mark_bypass. UID sing-box по-прежнему проверяется до этих правил. При отсутствии отдельной учётной записи Xray очередь не создаётся, обработчик не запускается и offload сохраняется. Повтори проверки защиты от повторного захвата, конфликта и пустого набора. Приведи исходы обоих целевых тестов `test_nfqueue_is_bounded_fail_open_and_loop_free` и `test_missing_dedicated_xray_identity_keeps_worker_and_queue_off`.
- `CAPTURE` проверяет независимый барьер, IPv4/IPv6, TPROXY/TUN и применение правил на подставном ядре. Проверки реальных счётчиков и разделение выходов внутри Xray остаются открытой частью XGW-103.
- `STATUS_AND_RELEASE` проверяет пояснение, если отдельная учётная запись Xray отсутствует, и контракты поставки.

Для каждой группы укажи код выхода, число пройденных тестов и пропусков. Сверь числа по JUnit и приведи причину каждого пропуска. Ожидаемые числа прошедших тестов — 59 для `ENGINE`, 202 или 203 для `CAPTURE` и 96 для `STATUS_AND_RELEASE`. В `CAPTURE` 15 проверок nft требуют root, ещё одна требует установленный dnsmasq. Для каждой группы используй свой журнал. Если отдельная фаза недоступна, опубликуй её исход и запусти доступные фазы.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p0-nfq-engine-xray-identity.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, `PIN`, исходы всех трёх групп и `HOST_FIELDS`. Приватные файлы, JUnit и журналы остаются у исполнителя.

Для автоматической очереди требуется зарегистрировать на ThinkCentre рецептуру с группами `ENGINE`, `CAPTURE` и `STATUS_AND_RELEASE`. Настоящее ТЗ запускается вручную, один Markdown допустим для отчёта.
