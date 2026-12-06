# ThinkCentre · R-25 · теги и порты проверок в генераторе

Один непривилегированный проход по заданию R-25 на ThinkCentre с Ubuntu 24.04 LTS: проверен
первый этап декомпозиции генератора Xray — сборка сведений о тегах, ролях и портах проб
вынесена в отдельную функцию `_describe_probe_nodes`. `PIN=PASS`: SHA-256 бандла совпал,
`bundle verify` прошёл, кандидат `d7ad21e4`, родитель `f277a2b7` (принятый R-24) и известный
предок `ef0ef9da` подтверждены. **`CONTRACTS=PASS`** — собранная конфигурация совпадает с
эталоном; при совпавших префиксах тегов участник, запасной и сервер пула получают отдельные
порты; дубликат из подписки исключён из пула; рабочие порты прежних тегов сохраняются,
зарезервированные порты пропускаются; **6 passed, 0 skipped**. **`REGRESSION=PASS`** —
**142 passed, 0 failed, 0 skipped**. Первой ошибки нет.

| Поле | Значение |
| --- | --- |
| ID | `p2-r25-probe-metadata-2026-12-06-d7ad21e4` |
| SHA ТЗ (коммит публикации карточки) | `ad6bf78b681959012abf331184da8f209f653042` |
| Кандидат | `d7ad21e47a20dea9b8b02bb41d64b854105dd0fb` |
| Родитель · принятый R-24 | `f277a2b7553662d49c70dbc8dc96996bcbe479a1` |
| Известный предок бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ветка бандла | `refs/heads/feat/r25-probe-metadata-20261206` |
| SHA-256 бандла | `63f1f4734d29f6adc5d4acdd6aafc14f549fb1a09e540e5661515e691917c44b` — **совпал** |
| ОС / архитектура | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро `7.0.0-44-generic` |
| Python | 3.12.3 (venv, pytest 9.1.1) |
| Время UTC | 2026-12-06T16:40Z — 16:48Z |
| Режим | непривилегированный; `umask 077`, изолированное `env -i` на фазу, фикстуры и временное дерево |

| Фаза | Итог | Код | Тесты | Длительность / бюджет |
| --- | --- | --- | --- | --- |
| `PIN` | **PASS** | — | — | — |
| `CONTRACTS` | **PASS** | **0** | **6 passed, 0 skipped** (37 deselected) | **3.3 с** / 90 с |
| `REGRESSION` | **PASS** | **0** | 142 passed, 0 failed, 0 skipped | **15.9 с** / 600 с |

## Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `TASK_SHA` = коммит публикации карточки | `ad6bf78b…` |
| `git merge-base --is-ancestor <task> FETCH_HEAD` | **PASS** |
| SHA-256 бандла (`sha256sum --strict -c`) | **совпал** (`63f1f473…`) |
| `bundle verify` и `fetch` из бандла | **PASS** (содержит `refs/heads/feat/r25-probe-metadata-20261206`) |
| Кандидат / родитель | `d7ad21e4…` / `f277a2b7…` — **совпали** |
| Извлечение дерева (`git archive`) | **PASS** |

Кандидат — `refactor: isolate generated probe node metadata [skip ci]` (2 файла, +43/−35):
`src/xgw/generator/builder.py` (новая `_describe_probe_nodes`: общее пространство тегов и
портов для участников, запасных и пула; `build()` использует её) и `tests/test_generator.py`
(контракт расширен на три роли).

## `CONTRACTS`

| Тест | Результат |
| --- | --- |
| `test_full_config_golden` (собранная конфигурация = эталон) | **PASS** |
| `test_tags_stable_when_input_shuffled` | **PASS** |
| `test_member_spare_and_pool_with_same_prefix_get_distinct_probe_tags` | **PASS** |
| `test_probe_ports_and_password_survive_new_server` | **PASS** |
| `test_probe_ports_skip_service_ports` | **PASS** |
| `test_probe_ports_skip_panel_core_and_sing_box_ports` | **PASS** |

| Проверка | Результат |
| --- | --- |
| Совпавшие префиксы трёх ролей | `proxy-nl-3fa2aa`, `spare-nl-3fa2bb`, `pool-nl-3fa2cc` — теги различны, роли `["proxy","spare","pool"]` |
| Порты проб | `probe_state` возвращает ровно по одному порту на тег; **все три порта различны** |
| Дубликат из подписки | исключён из пула (`node.fingerprint not in taken`) — **PASS** |
| Рабочие порты прежних тегов | сохраняются (`probe_ports_survive_new_server`) |
| Зарезервированные порты | пропускаются (`skip_service_ports`, `skip_panel_core_and_sing_box_ports`) |
| Уникальность тегов inbound/outbound | **PASS** (нет дублей) |
| Счётчики фазы | **6 passed, 0 skipped** |

## `REGRESSION`

| Набор | Тестов | Итог |
| --- | --- | --- |
| `tests/test_freepool_traffic.py` | 75 | **PASS** |
| `tests/test_generator.py` | 43 | **PASS** |
| `tests/test_engine.py` | 24 | **PASS** |
| **Итого** | **142** | **142 passed, 0 failed, 0 skipped, 15.9 с** |

Пропусков нет, причин пропусков нет.

## Первая ошибка и границы

| Поле | Значение |
| --- | --- |
| Первая ошибка | **нет** — обе фазы завершились с кодом 0 |
| Пропуски | **0** (6 + 142) |
| Состояние шлюза | HEALTHY, перехват включён; прогон ничего не менял — хэши `/etc/xgw/config.toml` и `/etc/xgw/panel.json` до и после совпали |
| Границы | фикстуры и временное дерево, подставные данные; JUnit — в закрытом каталоге ThinkCentre; временное дерево удалено |

## Итог

Карточка `ad6bf78b…`, кандидат `d7ad21e4…` (родитель `f277a2b7…`, отчёт R-24 `5531c7cb…`,
предок `ef0ef9da…`, бандл `63f1f473…`) закреплены, **`PIN=PASS`**. **`CONTRACTS=PASS`** —
конфигурация совпадает с эталоном, три роли с совпавшими префиксами получают разные теги и
разные порты проб, дубликат подписки исключён из пула, рабочие порты прежних тегов сохранены,
зарезервированные пропущены; 6 passed, 0 skipped. **`REGRESSION=PASS`** — 142 passed,
0 failed, 0 skipped, код 0. Первой ошибки нет; настройки и службы шлюза не изменялись.
