# ThinkCentre · M3 · FinalMask и XHTTP XMUX

Один непривилегированный проход по заданию M3 на Ubuntu 24.04 amd64: проверены опциональный
профиль `xray:finalmask` (после обычного дробления и нарезки, отдельный TCP-выход
`fragment-finalmask`) и опциональная таблица `xray.xhttp_xmux` из четырёх диапазонов XMUX для
XHTTP, а также принятие двух конфигураций Xray 26.11.9. `PIN=PASS`: SHA-256 бандла совпал,
`bundle verify` прошёл, кандидат `6fd45c4f`, родитель `823c8c10` (принятый M2) и известный
предок `ef0ef9da` подтверждены. **`PROFILE=PASS`** — при умолчаниях профиля нет, при включении
он идёт после обычных ступеней Xray, восстанавливается из применённого конфига и исчезает в
режиме `off`. **`FINALMASK=PASS`** — TCP-выход содержит `streamSettings.finalmask.tcp` и метку
шлюза, импортированные маски и цепочки сохраняются, UDP-каналы и локальные мосты
пропускаются, обработчик NFQUEUE не назначается. **`XMUX=PASS`** — валидные диапазоны доходят
до верхнего или вложенного XHTTP, поля подписки и приоритет `maxConnections` сохраняются,
заголовки и канал загрузки остаются на месте. **`APPLY=PASS`** — добавление и снятие
вспомогательного выхода планируется через API: при добавлении он предшествует клиентам, при
удалении снимается после них. **`REGRESSION=PASS`** — 237 passed, 0 skipped, 0 failed (два
теста с реальным Xray вынесены в C). **`CORE_CONFIG=PASS`** — оба конфигурации приняты Xray
26.11.9. **`BENCH_WAN=BLOCKED`** — выделенного стенда нет. Первой ошибки нет.

| Поле | Значение |
| --- | --- |
| ID | `p1-wave-m3-xray-transport-2026-12-06-6fd45c4f` |
| SHA ТЗ (коммит публикации карточки) | `50bc252b220dfd8ea0ccf4902847305e3e4ec3a7` |
| Кандидат | `6fd45c4f59f0f58a1626d565fb05b749f9f2a57d` |
| Родитель · принятый M2 | `823c8c1094d97478d99701cb0c28ecf03b939c96` |
| Отчёт M2 | `452809104d8678d68e70ed0f54ddc00a1beff588` |
| Известный предок бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ветка бандла | `refs/heads/test/wave-m3-xray-transport-20261206` |
| SHA-256 бандла | `7914265d8d3b1b901359d95793bce07dd2852497a9bf51c1ae580437a3be75a3` — **совпал** |
| ОС / архитектура | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро `7.0.0-44-generic`, Python 3.12.3 |
| Xray | 26.11.9 (`676eaf6`, go1.27.3 linux/amd64) |
| Время UTC | 2026-12-06T08:05Z — 08:12Z |
| Режим | непривилегированный; синтетические конфигурации, `xray run -test`, службы шлюза не задействованы |
| Тестовый Python | venv-интерпретатор с pytest 9.1.1 |

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | бандл/кандидат/родитель/предок, `bundle verify` |
| `PROFILE` | **PASS** | умолчание/включение/восстановление/`off` |
| `FINALMASK` | **PASS** | TCP-выход, finalmask.tcp, метка, маски и цепочки |
| `XMUX` | **PASS** | верхний и вложенный XHTTP, приоритет подписки, заголовки |
| `APPLY` | **PASS** | план API и порядок добавления/снятия |
| `REGRESSION` | **PASS** | 237 passed, 0 skipped |
| `CORE_CONFIG` | **PASS** | 2 из 2 конфигурации приняты Xray 26.11.9 |
| `BENCH_WAN` | **BLOCKED** | нет выделенного стенда |

## A. Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| SHA карточки из ветки отчётов (`git log -1 -- <карточка>`) | `50bc252b…` |
| `git merge-base --is-ancestor <task> FETCH_HEAD` | **PASS** |
| SHA-256 бандла (`sha256sum --strict -c`) | **совпал** (`7914265d…`) |
| `bundle verify` и `fetch` из бандла | **PASS** (содержит `refs/heads/test/wave-m3-xray-transport-20261206`) |
| Кандидат / родитель | `6fd45c4f…` / `823c8c10…` — **совпали** |
| `switch --detach` кандидата | **PASS** |

Кандидат — `feat: add optional Xray FinalMask and XHTTP XMUX settings [skip ci]` (10 файлов,
+245/−20): `config.py`, `generator/{builder,fragment,diff,profiles}.py`, `gui/listing.py`,
`ui/app.js`, `config.example.toml` и два тестовых файла.

## B. Контракты генератора и применения

`CONTRACTS_EXIT=0`; JUnit: `tests=237`, `failures=0`, `errors=0`, `skipped=0`, **62.0 с**;
2 теста сняты `--deselect` по карточке и выполнены в C.

### `PROFILE`

| Проверка | Результат |
| --- | --- |
| Умолчания (`fragment.finalmask=false`) | профиля нет: `profiles.available` = `[default]`, узел остаётся `XRAY_DEFAULT` |
| Включение `fragment.finalmask=true` | доступны `default → fragment → split → xray:finalmask` (профиль последней ступенью) |
| Лестница `CONNECT_FAIL` без снижения | `fragment → split → finalmask` — **PASS** |
| Восстановление из применённого конфига | `applied_nodes` возвращает `xray:finalmask` — **PASS** |
| Режим `off` | конфигурация **идентична** конфигурации без профиля (`== plain.config`) |
| Выбор профиля при явном запросе | `resolve(…, current=profile) == profile`, без запроса — `XRAY_DEFAULT` |

### `FINALMASK`

| Проверка | Результат |
| --- | --- |
| TCP-выход `fragment-finalmask` | присутствует; `streamSettings.sockopt == {"mark": <метка шлюза>}` |
| Содержимое маски | `streamSettings.finalmask.tcp == [{type: fragment, settings: {packets: tlshello, length, delay}}]` — **PASS** |
| Метка готова к применению | `applied_nodes` отдаёт профиль `xray:finalmask` — **PASS** |
| Обработчик NFQUEUE не назначается | `engine_profile_assignments` пуст — **PASS** |
| Импортированные маски в основных и загрузочных потоках XHTTP | сохраняются для всех трёх тегов (`fragment`, `fragment-split`, `fragment-finalmask`) |
| UDP-каналы (mKCP, XHTTP h3) и локальные мосты | пропускаются (`fragmenting.eligible` = false) |
| Цепочки (`dialerProxy` на чужой chain) | не перетираются |

### `XMUX`

| Проверка | Результат |
| --- | --- |
| Включение без явной таблицы | `xray.xhttp_xmux == {}` (настройки не добавляются) |
| Поля подписки в `extra.xmux` | сохраняются, включая приоритет `maxConnections` — **PASS** |
| Валидные диапазоны (верхний/вложенный XHTTP) | доходят в `extra.xmux` или в `extra.downloadSettings.splithttpSettings.xmux` |
| Заголовки | `headers` верхнего и вложенного уровня остаются на месте |
| Канал загрузки XHTTP | сохраняется (`downloadSettings` не затронут) |
| Отсутствие `extra` | XMUX кладётся в верхний уровень, поля транспорта не теряются |
| Загрузка `xray.xhttp_xmux` из конфига | пробелы обрезаются; недопустимые диапазоны/поля → 3 предупреждения `xray.xhttp_xmux`, недопустимые значения отбрасываются |

### `APPLY`

| Проверка | Результат |
| --- | --- |
| План добавления | `[item["tag"] for item in forward.add_outbounds] == ["fragment-finalmask"]` |
| План снятия | `back.remove_outbound_tags == ["fragment-finalmask"]` |
| Порядок добавления | `diff_configs` ставит `fragment-finalmask` **первым** в `add_outbounds` (регистрация общего dialer до клиентов) |
| Порядок применения | `apply_plan`: `adi`/`ado` → замена обработчиков → `adrules` → `rmo`; вспомогательный выход снимается **последним** (проверено существующим тестом порядка API для `fragment`/`fragment-split`) |

### `REGRESSION`

| Набор | Тестов | Итог |
| --- | --- | --- |
| `tests/test_config.py` | 64 | **PASS** |
| `tests/test_convert.py` | 57 | **PASS** |
| `tests/test_generator.py` | 43 | **PASS** |
| `tests/test_applier.py` | 30 | **PASS** |
| `tests/test_fragment.py` | 24 | **PASS** |
| `tests/test_engine.py` | 19 | **PASS** |
| **Итого B** | **237** | **237 passed, 0 skipped, 0 failed, 62.0 с** |

## C. Проверка конфигураций Xray 26.11.9 (`CORE_CONFIG`)

| Тест | Конфигурация | Итог |
| --- | --- | --- |
| `test_xray_accepts_the_config_with_fragmenting` | классический профиль (дробление на REALITY/TCP и TLS/WS) | **PASS** |
| `test_xray_accepts_managed_finalmask_and_xhttp_xmux` | `xray:finalmask` + XMUX с четырьмя диапазонами в `extra.xmux` | **PASS** |

`XRAY_EXIT=0`, **2 passed за 5.67 с**; обе конфигурации приняты `xray run -test`.

## D. Нагрузка на выделенном стенде (`BENCH_WAN`)

Выделенного стендового выхода нет; на живом шлюзе с пользовательским трафиком замеры и смена
GRO/GSO/TSO не выполняются. Состояние флагов на момент прогона (для будущего стенда, только
чтение; прогон их не менял): WAN — `rx-udp-gro-forwarding=off`, `rx-gro-list=off`,
`generic-receive-offload=on`. **`BENCH_WAN=BLOCKED`** (нет стенда; измерение относится к
стендовому интерфейсу и синтетическому трафику). Для будущей серии нужны три чередующихся
прогона классического профиля и FinalMask с одинаковыми MTU, объёмом, параллелизмом и
временем, CPU Xray, скорость и ошибки соединения, а также `ethtool -k` до и после.

## Первая ошибка и границы

| Поле | Значение |
| --- | --- |
| Первая ошибка | **нет** — все контракты и обе конфигурации Xray успешны |
| Пропуски | **0** в B; `CORE_CONFIG` не `BLOCKED` (Xray 26.11.9 доступен) |
| `BENCH_WAN` | **BLOCKED** — нет выделенного стенда, живой шлюз не задействуется |
| Состояние шлюза | HEALTHY, перехват включён (как до прогона); прогон ничего не менял — контрольные суммы `/etc/xgw/config.toml` и `/etc/xgw/panel.json` до и после совпали |
| Границы | только синтетические конфигурации и `xray run -test`; JUnit, образцы конфигурации и сырые данные — в закрытом каталоге ThinkCentre; временное дерево удалено |

## Итог

Карточка `50bc252b…`, кандидат `6fd45c4f…` (родитель `823c8c10…`, отчёт M2 `45280910…`,
предок `ef0ef9da…`, бандл `7914265d…`) закреплены, **`PIN=PASS`**. **`PROFILE=PASS`**
(умолчание без профиля, ступень после fragment/split, восстановление из применённого конфига,
`off` даёт идентичную конфигурацию), **`FINALMASK=PASS`** (TCP-выход `fragment-finalmask`,
`finalmask.tcp`, метка шлюза, сохранение импортированных масок и цепочек, без NFQUEUE),
**`XMUX=PASS`** (верхний/вложенный XHTTP, приоритет подписки, заголовки и канал загрузки целы),
**`APPLY=PASS`** (план API: вспомогательный выход добавляется первым и снимается последним),
**`REGRESSION=PASS`** (237 тестов, пропусков нет), **`CORE_CONFIG=PASS`** (2 из 2 конфигурации
приняты Xray 26.11.9). **`BENCH_WAN=BLOCKED`** — выделенного стенда нет. Первой ошибки нет;
рабочие интерфейсы, правила и службы не изменялись.
