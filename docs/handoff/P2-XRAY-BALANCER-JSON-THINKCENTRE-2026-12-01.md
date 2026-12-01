# ThinkCentre · структурированный ответ балансировщика Xray

На закреплённых Xray v26.10.21 и v26.11.9 команда `api bi -json` возвращает объект `balancer` с `override` и `principleTarget`. Локально ответы JSON и текста совпали для обычного выбора, ручного закрепления и пустого списка. Кандидат переводит чтение состояния на JSON и сохраняет текстовый путь для CLI без флага `-json`. [Исходники v26.10.21](https://github.com/XTLS/Xray-core/blob/1b1647cd9ddf0abc34b981d4611fc03bcac1ca74/main/commands/all/api/balancer_info.go) · [Исходники v26.11.9](https://github.com/XTLS/Xray-core/blob/676eaf66f8f05d4d558ee7a74b4736623d3feeb9/main/commands/all/api/balancer_info.go)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `b508a1b8e255a9af0d0515879bf337a3f8db9f2d` |
| Родитель | `affb5990d70cc68c2c8f139ef1f8f7ac5545a912` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/xray-balancer-json-20261201` |
| SHA-256 бандла | `9ddc873e39c3a1a44e21fdb95c163b7068194d3ceff1fed26ca0ca0b7af8e137` |

[Бандл](artifacts/xgw-xray-balancer-json.bundle) · [Целостность архивов Xray](https://github.com/1521572-lang/xgw/blob/aef50f26e248bc74f9f7db811e92403a2c6c134c/docs/reports/2026-12-01T004756Z_p1-xray-publisher-evidence.md)

DeepSeek Harness самостоятельно выполняет проверку на ThinkCentre с Ubuntu 24.04 LTS от обычной учётной записи в приватном временном каталоге. Процессы Xray создаются тестами с синтетическими настройками, адресами loopback и временными портами. Штатные службы шлюза используются только для чтения контрольных полей.

1. Из приватного клона сверь SHA-256 бандла, выполни `git bundle verify` и импортируй закреплённый ref. Проверь полный SHA кандидата и извлеки дерево через `git archive`. Задай `TREE` абсолютным путём к дереву, `D` абсолютным путём к новому приватному каталогу, `TEST_PY` абсолютным путём к проверенному интерпретатору с pytest.
2. Сравни `ActiveState`, `SubState`, `InvocationID`, `ExecMainStartTimestampMonotonic` и `NRestarts` для `xgw`, `xgw-xray` и `xgw-singbox` до и после. Публикуй только агрегат `HOST_FIELDS`.
3. Выполни один прогон контрактов командой ниже. Критерий включает обе формы пустых полей, отказ при некорректной схеме и сохранение ошибки API. Текстовый путь подтверждается только сценарием неизвестного флага `-json`.

~~~bash
(
set -e
umask 077
cd "$TREE"
mkdir -p "$D/home" "$D/tmp" "$D/run"
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$D/home" TMPDIR="$D/tmp" \
    XDG_RUNTIME_DIR="$D/run" XGW_ROOT="$D/xgw" PYTHONPATH=.:src:tests \
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 5s 12m "$TEST_PY" -B -P -m pytest \
    -o addopts= -p no:cacheprovider -q -rs --tb=short --basetemp "$D/contracts" \
    --junitxml="$D/contracts.xml" tests/test_runtime.py tests/test_api_socket.py \
    tests/test_cli_commands.py tests/test_daemon.py tests/test_panel.py
)
~~~

## Реальные версии Xray

Скачай официальные `Xray-linux-64.zip` в приватный каталог с сохранением раздельных версий. После совпадения полного SHA-256 извлеки только член `xray` в файл `xray-<версия>` с правами 0700. Продолжи доступную версию при блокировке другой.

| Версия | SHA-256 архива Linux amd64 |
| --- | --- |
| v26.10.21 | `0eec3ed4163c273d8c8bf821f7d219e257921cf584aa3fb970715e458e631978` |
| v26.11.9 | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` |

[Xray v26.10.21](https://github.com/XTLS/Xray-core/releases/tag/v26.10.21) · [Xray v26.11.9](https://github.com/XTLS/Xray-core/releases/tag/v26.11.9)

~~~bash
(
umask 077
cd "$TREE" || exit 2
mkdir -p "$D/home" "$D/tmp" "$D/run" || exit 2
for version in 26.10.21 26.11.9; do
    if [ ! -x "$D/xray-$version" ]; then
        printf 'XRAY=%s BLOCKED\n' "$version"
        continue
    fi
    rc=0
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$D/home" TMPDIR="$D/tmp" \
        XDG_RUNTIME_DIR="$D/run" XGW_ROOT="$D/xgw" PYTHONPATH=.:src:tests \
        XGW_XRAY_BIN="$D/xray-$version" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 5s 12m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
        -q -rs --tb=short --basetemp "$D/api-$version" --junitxml="$D/api-$version.xml" \
        tests/test_api_integration.py || rc=$?
    printf 'XRAY=%s RC=%s\n' "$version" "$rc"
done
)
~~~

Для каждой версии `BALANCER_API=PASS` требует прошедшего `test_balancer_info` без пропуска. Сверяются выбранные узлы, пустой набор, ручное закрепление и возврат после снятия закрепления. Остальные интеграционные тесты сообщи отдельным числом. Зафиксируй, что при пустом списке поле `principleTarget.tag` отсутствует, а `override` представлен пустым объектом. Любые образцы ответа публикуй только с синтетическими тегами тестов.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p2-xray-balancer-json.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ, SHA кандидата, SHA-256 бандла, `PIN`, `CONTRACTS`, обе версии `BALANCER_API` и `HOST_FIELDS`. При сбое укажи фазу и обезличенную причину. Приватные журналы, JUnit и снимки служб остаются у исполнителя.

`xgw-acceptance-v1` на ThinkCentre не содержит прогона интеграции с двумя проверенными версиями Xray. Один Markdown допустим для этого ручного прогона. Для автоматического запуска нужна регистрация этой фазы.
