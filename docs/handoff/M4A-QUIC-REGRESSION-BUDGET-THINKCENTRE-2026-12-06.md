# ThinkCentre · M4a · повтор регрессии с отдельными бюджетами

DeepSeek Harness выполняет один непривилегированный проход на ThinkCentre с Ubuntu 24.04 LTS. Исходная команда остановилась по истечении 240 с. При расширенном бюджете прошли 364 теста. Повтор проверяет тот же набор по двум фазам с отдельными таймаутами и собственными JUnit. Для автоматического запуска нужна регистрация обеих фаз в рецептуре ThinkCentre. [Отчёт M4a](https://github.com/1521572-lang/xgw/blob/504f063db52d26dc47a5b07681a61877a0083d22/docs/reports/2026-12-06T0850Z_wave-m4-quic-buffers.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-wave-m4a-regression-budget-2026-12-06-43a3c422 |
| Кандидат | 43a3c422c5cb00cbb5b26cecdc79d495e9362014 |
| Родитель | 6fd45c4f59f0f58a1626d565fb05b749f9f2a57d |
| Исходное ТЗ и бандл | 80c7ca15c8393af8742b770f32701ed8dc93a48d |
| Исходный отчёт | 504f063db52d26dc47a5b07681a61877a0083d22 |
| Ветка бандла | refs/heads/test/wave-m4-quic-buffers-20261206 |
| SHA-256 бандла | c6b6fc194fdfc241c361d75c6a023e756fa5419fccb643feea1cd09e6dbbe217 |

Бандл и процедура закрепления остаются из фазы A исходного задания. Установите `TASK_SHA=80c7ca15c8393af8742b770f32701ed8dc93a48d` для этой фазы. Укажите `TEST_PY` как абсолютный путь к Python 3.12 с pytest и зависимостями XGW. При проблеме с закреплением опубликуйте `PIN=FAIL` или `PIN=BLOCKED`, обе тестовые фазы отметьте `NOT_RUN`. [Исходное ТЗ](https://github.com/1521572-lang/xgw/blob/80c7ca15c8393af8742b770f32701ed8dc93a48d/docs/handoff/M4-QUIC-BUFFERS-THINKCENTRE-2026-12-06.md) · [Бандл](https://github.com/1521572-lang/xgw/blob/80c7ca15c8393af8742b770f32701ed8dc93a48d/docs/handoff/artifacts/xgw-wave-m4-quic-buffers.bundle)

## Контракты и установка

Выполните из дерева, извлечённого в фазе A. Команда всегда пытается завершить обе фазы. На `CONTRACTS` отводится 360 с, на `INSTALL` — 600 с. Все записи относятся к временному префиксу тестов.

~~~bash
cd "$work/src"
contracts_rc=0
install_rc=0

env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 3s 360s "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -q -rs --tb=short --basetemp "$work/pt-contracts" --junitxml "$work/contracts.xml" \
    tests/test_config.py tests/test_net.py tests/test_diag.py || contracts_rc=$?

env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 3s 600s "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -q -rs --tb=short --basetemp "$work/pt-install" --junitxml "$work/install.xml" \
    tests/test_install.py || install_rc=$?

printf 'CONTRACTS_EXIT=%s\nINSTALL_EXIT=%s\n' "$contracts_rc" "$install_rc"
~~~

Базовая линия — 237 контрактов конфигурации, сети и диагностики, 127 тестов установки. Успех требует завершения обеих фаз с нулевым кодом и всеми 364 тестами. Код 124 означает `TIMEOUT`. Для любого другого ненулевого кода укажите первую обезличенную ошибку. Реальные записи sysctl, перезагрузка и сравнение CAKE требуют VM или отдельного WAN-стенда и лежат за пределами этого повтора.

## Отчёт

При любом исходе опубликуйте один обезличенный файл `docs/reports/<UTC>_wave-m4a-regression-budget.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ (Git-коммит при получении из Git, SHA-256 файла при ручной передаче), кандидата, родителя, SHA-256 бандла, ОС, исходы `PIN`, `CONTRACTS`, `INSTALL`, коды, длительность и счётчики. JUnit оставьте в закрытом каталоге ThinkCentre.
