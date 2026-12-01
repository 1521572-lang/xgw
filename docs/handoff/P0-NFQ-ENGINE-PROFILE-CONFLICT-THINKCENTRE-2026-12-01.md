# ThinkCentre · конфликт профилей в общей очереди Engine

ThinkCentre принял первый критерий XGW-103 на кандидате `120f8b946fe6f757fb54c9c2743d490d582ddf16`. При пустом наборе профилей очередь отсутствует, при снятии последнего профиля восстанавливается offload. Прошли 353 теста, 16 штатно пропущены, `HOST_FIELDS=MATCH`. Новый кандидат проверяет остановку общей очереди при конфликте профилей и возврат после устранения конфликта. [Отчёт о пустом наборе профилей](https://github.com/1521572-lang/xgw/blob/ee641b17d7bd79b6cea51bf16184aa6377548d22/docs/reports/2026-12-01T124444Z_p0-nfq-engine-empty-selection.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `1c152100911c94d4252ec97b1f8110f9ed48cbaf` |
| Родитель | `120f8b946fe6f757fb54c9c2743d490d582ddf16` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/nfq-engine-profile-conflict-20261201` |
| SHA-256 бандла | `e6ce85761eebc0c76a2e6fd1d7ad3536c6c6d16b11f3cfc43aca3f1c3dcc7107` |

[Бандл кандидата](artifacts/xgw-nfq-engine-profile-conflict.bundle)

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

- `ENGINE` проверяет, что один профиль у двух серверов запускает один обработчик. Добавление другого профиля останавливает его, освобождает очередь и восстанавливает offload. Перестановка профилей даёт тот же исход. После возврата к одному профилю обработчик запускается. Прежние проверки пустого набора и отказа остановки входят в этот прогон.
- `CAPTURE` проверяет переходы между пустым набором, одним профилем, разными профилями и одним профилем у нескольких серверов на подставном ядре. В случае конфликта таблицы совпадают с исходными, включая барьер и TPROXY. В прогон входят переключение на Selective, повреждённый конфиг и порядок правил IPv4/IPv6. Для одновременной работы разных профилей потребуется отдельная изоляция пакетов по выходам.
- `STATUS_AND_RELEASE` проверяет пояснение в статусе при конфликте и при пустом наборе профилей, а также состав поставки.

Для каждой группы укажи код выхода, число пройденных тестов и пропусков. Сверь числа по JUnit и приведи причину каждого пропуска. Ожидаемые числа прошедших тестов — 58 для `ENGINE`, 202 или 203 для `CAPTURE` и 95 для `STATUS_AND_RELEASE`. В `CAPTURE` 15 проверок nft требуют root, ещё одна требует установленный dnsmasq. Для каждой группы используй свой журнал. Если отдельная фаза недоступна, опубликуй её исход и запусти доступные фазы.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p0-nfq-engine-profile-conflict.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, `PIN`, исходы всех трёх групп и `HOST_FIELDS`. Приватные файлы, JUnit и журналы остаются у исполнителя.

Для автоматической очереди требуется зарегистрировать на ThinkCentre рецептуру с группами `ENGINE`, `CAPTURE` и `STATUS_AND_RELEASE`. Настоящее ТЗ запускается вручную, один Markdown допустим для отчёта.
