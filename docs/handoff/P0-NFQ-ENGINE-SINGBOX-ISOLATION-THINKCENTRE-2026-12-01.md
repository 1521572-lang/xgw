# ThinkCentre · исключение sing-box из очереди Engine

ThinkCentre принял защиту от конфликта профилей в общей очереди на кандидате `1c152100911c94d4252ec97b1f8110f9ed48cbaf`. Прошли 355 тестов, 16 штатно пропущены, `HOST_FIELDS=MATCH`. Новый кандидат исключает сокеты штатной службы sing-box из очереди Engine. Профили Engine назначаются выходам Xray. [Отчёт о конфликте профилей](https://github.com/1521572-lang/xgw/blob/032319139bd07d20f00e332d5925d37ed7d2c0b3/docs/reports/2026-12-01T125353Z_p0-nfq-engine-profile-conflict.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `f981adc485b3a3801c445867cbc8d17c4bed268e` |
| Родитель | `1c152100911c94d4252ec97b1f8110f9ed48cbaf` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/nfq-engine-singbox-isolation-20261201` |
| SHA-256 бандла | `e33bc28b5ef4b611ec8ea16dce63d10cc8c42376724397f01e68c662f38861c7` |

[Бандл кандидата](artifacts/xgw-nfq-engine-singbox-isolation.bundle)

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

- `ENGINE` проверяет ранний выход из цепочки очереди для выделенного UID sing-box, в том числе перед правилами, которые сопоставляют mark_bypass. В сгенерированной цепочке остаются правила для исходящих TCP и UDP по mark_bypass. В барьере проверяются штатное разрешение egress для sing-box и блокировка его доступа к IPv4 и IPv6 loopback. Прежние сценарии конфликта и пустого набора профилей входят в этот прогон.
- `CAPTURE` подтверждает правила IPv4/IPv6, сохранность независимого барьера, TPROXY/TUN и переходы при изменении набора профилей на подставном ядре. Для счётчиков реальных пакетов и независимого применения разных профилей потребуется отдельный этап XGW-103.
- `STATUS_AND_RELEASE` повторяет контракты статуса Engine и состава поставки.

Для каждой группы укажи код выхода, число пройденных тестов и пропусков. Сверь числа по JUnit и приведи причину каждого пропуска. Ожидаемые числа прошедших тестов — 58 для `ENGINE`, 202 или 203 для `CAPTURE` и 95 для `STATUS_AND_RELEASE`. В `CAPTURE` 15 проверок nft требуют root, ещё одна требует установленный dnsmasq. Для каждой группы используй свой журнал. Если отдельная фаза недоступна, опубликуй её исход и запусти доступные фазы.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p0-nfq-engine-singbox-isolation.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, `PIN`, исходы всех трёх групп и `HOST_FIELDS`. Приватные файлы, JUnit и журналы остаются у исполнителя.

Для автоматической очереди требуется зарегистрировать на ThinkCentre рецептуру с группами `ENGINE`, `CAPTURE` и `STATUS_AND_RELEASE`. Настоящее ТЗ запускается вручную, один Markdown допустим для отчёта.
