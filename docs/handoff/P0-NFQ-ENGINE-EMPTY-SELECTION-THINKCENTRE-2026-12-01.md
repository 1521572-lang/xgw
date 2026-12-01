# ThinkCentre · очередь Engine при пустом наборе профилей

ThinkCentre подтвердил перенос ожидающего перевода запасного сервера при reload для `9761e7567e08834b2bafd4e4312fafc39038c47b`. Прошли 269 изолированных тестов, `HOST_FIELDS=MATCH`. Этот кандидат проверяет первый критерий XGW-103. Явно включённый Engine ждёт профиль в применённой конфигурации сервера. После снятия последнего профиля контроллер освобождает очередь и восстанавливает исходное состояние offload. Правила ядра сверяются с применённым конфигом Xray. [Отчёт о переводе запасного сервера](https://github.com/1521572-lang/xgw/blob/f8ac5650ae67f71c0e6c1baa9a5d8306cb35a3a6/docs/reports/2026-12-01T094712Z_p2-daemon-main-promotion-observation.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `120f8b946fe6f757fb54c9c2743d490d582ddf16` |
| Родитель | `9761e7567e08834b2bafd4e4312fafc39038c47b` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/nfq-engine-empty-selection-20261201` |
| SHA-256 бандла | `787ad3ba209cc7dcb7df152eadd43270ea46ccec417f0d678fe07542b956324d` |

[Бандл кандидата](artifacts/xgw-nfq-engine-empty-selection.bundle)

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

- `ENGINE` подтверждает отсутствие попыток запуска и изменений offload при пустом наборе, запуск после применения первого профиля, освобождение очереди после снятия последнего, сохранение ошибки остановки и успешный повтор. Включает контракты владения очередью и переключения режимов.
- `CAPTURE` проверяет появление и удаление очереди по применённой конфигурации на подставном ядре. Повтори переходы без профиля, с профилем, с активным маршрутом Selective и с повреждёнными полями конфигурации. Сверь исходные таблицы и возврат TPROXY, сохранение независимого барьера и порядок правил IPv4/IPv6 в контрактах. Отчёт указывает тестовую среду. Изоляция нескольких активных профилей и маршруты реальных пакетов остаются отдельным этапом XGW-103.
- `STATUS_AND_RELEASE` проверяет пояснение в статусе при отсутствии выбранного профиля и состав поставки.

Для каждой группы укажи код выхода, число пройденных тестов и пропусков. Сверь числа по JUnit и приведи причину каждого пропуска. Ожидаемые числа прошедших тестов — 57 для `ENGINE`, 202 или 203 для `CAPTURE` и 94 для `STATUS_AND_RELEASE`. В `CAPTURE` 15 проверок nft требуют root, ещё одна требует установленный dnsmasq. Для каждой группы используй свой журнал. Если отдельная фаза недоступна, опубликуй её исход и запусти доступные фазы.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p0-nfq-engine-empty-selection.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, `PIN`, исходы всех трёх групп и `HOST_FIELDS`. Приватные файлы, JUnit и журналы остаются у исполнителя.

Для автоматической очереди требуется зарегистрировать на ThinkCentre рецептуру с группами `ENGINE`, `CAPTURE` и `STATUS_AND_RELEASE`. Настоящее ТЗ запускается вручную, один Markdown допустим для отчёта.
