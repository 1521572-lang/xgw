# ThinkCentre · P1 · R2 · Наблюдение за участниками VPN перед обновлением

**Итог: BLOCKED — наблюдение выполнено полностью, но финальное состояние DEGRADED; строгий преддопуск не запускался.**
`PIN=PASS`, `TREE=PASS` (710/710, 0 изменений поставки), `TARGET_HEADS=MATCH`,
`CONTRACTS=PASS` — **221/221**, `PRIOR_XML=PASS` (прежние 220/220 сопоставлены,
24 прежних падения теперь проходят), новый сценарий виртуальных часов 10 с
пройден. Наблюдение C: `RC=0`, 1203 с, 121 чтение, `OBSERVATION=OBSERVED`,
30 завершённых измерений (28 HEALTHY, 2 DEGRADED), 81 промежуточная запись
(72 HEALTHY, 9 DEGRADED), 10 повторов. Финальное завершённое измерение и
последний снимок — `DEGRADED`: 4 живых / 1 недоступен / 0 неизмеренных,
коды `XGW_GATEWAY_NOT_HEALTHY`, `XGW_MEMBERS_UNAVAILABLE`; тот же участник
не восстановился (`dead_to_alive=0`), повторного отказа после восстановления
нет, состав менялся один раз (`alive_to_dead=1`, `roster_changes=1`,
`removed_while_dead=0`), разрывов `completion_gaps=0`. Поэтому
`start_fresh_check=false`: **READINESS=SKIPPED, HOST_READY=BLOCKED**, раздел D
не запускался; установка не разрешена. Помощник корректен, естественная
блокировка готовности; рабочее состояние не изменялось.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-subscription-health-watch-r2-2026-12-27-2f85e6b0` |
| SHA ТЗ / SHA-256 карточки | `8cd606f7a873818a6f13677023a439341a2d9da4` / `a22a08002bd85daeaae9e15f39aa58fac1506df28e0ac3998fa9a18b088d73e8` |
| Кандидат / родитель | `2f85e6b0f7d6a1383cc0d92ae4a9754a0030a2c4` / `4274b088a30001a53bb0b4ac60b566487f240b3c` |
| Ветка и SHA-256 бандла | `refs/heads/codex/subscription-health-watch-r2-20261227`; `838d3855968e8722ff43c24884b065df2201edd214c4d55af88e73c58e60935f` |
| `candidate.tar` SHA-256 | `907fb0f197e67bf148927357308bdbcd015d98bc53a0173dd67163cce81efff7` |
| `parent.tar` SHA-256 | `9c6f98cc739fb2327b12da2531a98ee3aae9924b3a5fd766f4714fb2062f87eb` |
| Предыдущий отчёт / ТЗ | `d1443b45dbe773721899d6eff8385cb937206b99` / `44820d9d6e6f6d6ec16b9f4c2c72dbc0133f402b`; MD `3e7bd910…`, JSON `736bfa02…`; пара этого ТЗ на GitHub до старта отсутствовала |
| Архивы | контроль `ae5c6b30…` (2 210 773 байта); кандидат `b555e481…` (2 223 007 байт); `SOURCE_PIN=PASS` |
| TREE / identity | `TREE.json` `7f3b49cf…`, `identity.json` `3a7a1b11…`; `TREE=PASS` 710/710, `changed=[]`; история `1/11/55`; изменён 1 тестовый файл (`49a715f1…`), `docs/helpers` не менялись; поставка/упаковка не менялись |
| Целевые ветки | `main` и `integration/proton-ui-20261211` = `30bff0adb238e87b833bdc267fc7cb5741235d5e` (`MATCH`); ref кандидата указывает на `2f85e6b0…` |
| Входы (5) | `sources.sha256` `129dc977…`; `candidate.tar` `907fb0f1…`, `previous.json` `736bfa02…`, `names` `d184065e…`, `baseline.tar.gz` `ae5c6b30…`, `candidate.tar.gz` `b555e481…` |
| Время отчёта | `started_at_utc=2026-12-27T08:52:51Z`, `finished_at_utc=2026-12-27T09:15:47Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `08:52:51–08:52:57Z` (5 с); SHA карточки/бандла, tar-суммы, `parent=4274b088`, 1 изменённый тест-файл, `docs/helpers` без изменений; `TREE=PASS FILES=710 CHANGED=0`; `TARGET_HEADS=MATCH`; `SOURCE_PIN=PASS`; `PIN=PASS` |
| `TREE` | **PASS** | `TREE.json` `7f3b49cf…`; 710/710, 0 изменений; история `1/11/55` |
| `TARGET_HEADS` | **MATCH** | обе ветки `30bff0ad…`; движения нет |
| `CONTRACTS` | **PASS** | `08:53:08–08:53:15Z` (6,95 с); **221 passed, 0 failed/skipped/errors**, `RC=0`. Группы: `test_release_health_watch` 35, `test_release_stable_health` 58, `test_release_measured_health` 38, `test_release_systemd_recheck` 18, `test_release_archive_window_readiness` 53, `test_rotation_journal` 19 — сумма 221. Новый сценарий `test_replay_advances_virtual_time_in_exact_ten_second_steps` пройден; в replay нет реального ожидания и обращений к службам |
| `PRIOR_XML` | **PASS** | сохранённый XML от `d1443b45` (`01be15a7…`) не создавался заново и не изменялся; прежние 220/220 тестов сопоставлены по именам, 24 прежних падения (`test_release_health_watch`) теперь проходят 24/24; `PRIOR_XML=PASS PREVIOUS=220/220 PREVIOUS_FAILURES_NOW_PASS=24/24` |
| `OBSERVATION` | **OBSERVED (PASS)** | один запуск, `08:53:28–09:13:31Z`, `RC=0`, 1203 с; 121 чтение, `elapsed` последнего 1200,01 с; `status=OBSERVED`, `reason=null`; `start_fresh_check=false`; без samples в публикации |
| `WD_CYCLES` | **PASS** | завершённых 30, промежуточных 81, повторов 10 (30+81+10=121); завершённые: 28 HEALTHY / 2 DEGRADED, фаза watchdog `complete`; промежуточные: 72 HEALTHY / 9 DEGRADED, фаза `checks`; решений в промежуточных `null` — 0 не-null (отсутствие решения в checks не считается отказом ротации) |
| `MEMBER_PATTERN` | **DEGRADED** | 30 завершённых: состав 5/0/0 — 26, 4/0/1 — 2, 4/1/0 — 2 (живые/недоступные/неизмеренные); последнее завершённое и последний снимок — 4/1/0; `alive_to_dead=1`, `dead_to_alive=0`, `failed_again_after_recovery=0`, `roster_changes=1`, `removed_while_dead=0`, `completion_gaps=0`; максимум известного возраста отказа: завершённые 35,9 с, промежуточные 47,0 с; наблюдений с неизвестным возрастом 0/0; детали ниже |
| `ROTATION_DELTA` | **TRUNCATED** | решения по завершённым: `state_not_eligible` 22, `changed_config` 7, `no_plan` 1; промежуточные `null`; сборка: `ready` 6, `idle` 23, `building` 1, `assembly_outcome=api` у всех 30; доступно запасных 60, путей 48 (прочих 48), последняя ротация 2847 с назад (завершённое 2836 с); журнал `status=TRUNCATED` (>2000 записей, лимит 2000), счётчики и число видимых записей не выданы — нулевые события не подтверждаются |
| `READINESS` | **SKIPPED** | раздел D не запускался: `start_fresh_check=false`; 0 запусков; `RC=null`; прежний результат не перезапускался |
| `HOST_READY` | **BLOCKED** | готовность не подтверждена: финальные измерения DEGRADED (`XGW_GATEWAY_NOT_HEALTHY`, `XGW_MEMBERS_UNAVAILABLE`), 4 живых / 1 недоступен; строгий преддопуск с нуля не выполнялся; установка не разрешена; действий с systemd/шлюзом нет |
| `ARCHIVE` / `NATIVE_BUILD` | **SKIPPED** | CI, сборки, VM и архивные проверки не требовались и не выполнялись |
| `HOST_SUDO` / `PRIORITY_CHANGE` | **SKIPPED** | `sudo` и изменение приоритетов не выполнялись |
| `HOST_RELOAD` / `APPLY` | **SKIPPED** | перечитывания, перезапуска, установки и применения не было |
| `LIVE_RUSTDESK` / `LIVE_YOUTUBE` / `DAY_SELECTIVE` | **NOT_RUN** | живые и сетевые проверки не входили в ТЗ |

## C. Сводка наблюдения (без samples)

| Показатель | Значение |
| --- | --- |
| Статус / причина | `OBSERVED` / `null`; `start_fresh_check=false` |
| Чтения | 121 строка (30 complete + 81 checkpoint + 10 repeat), последняя на 1200,01 с; окно `08:53:28–09:13:31Z` |
| Завершённые состояния | `HEALTHY=28`, `DEGRADED=2` |
| Промежуточные состояния | `HEALTHY=72`, `DEGRADED=9`; промежуточных DEGRADED 9 против завершённых DEGRADED 2 |
| Решения ротации (завершённые) | `state_not_eligible=22`, `changed_config=7`, `no_plan=1`; `unknown=0` |
| Решения в промежуточных | все `null` (0 не-null) |
| События соседних завершённых | `alive_to_dead=1`, `dead_to_alive=0`, `failed_again_after_recovery=0`, `roster_changes=1`, `removed_while_dead=0`, `completion_gaps=0` (отсутствующие ключи — 0) |
| Возраст отказа | завершённые: максимум 35,9 с, неизвестный возраст 0 из 2 строк с отказами; промежуточные: максимум 47,0 с, неизвестный возраст 0 из 9 строк; `dead_member_ages_known=1` в обеих DEGRADED-строках |
| Последнее завершённое (1170,01 с) | `DEGRADED`; issues `XGW_GATEWAY_NOT_HEALTHY`, `XGW_MEMBERS_UNAVAILABLE`; 4/1/0; возраст снимка 9,3 с, измерения 20,68 с; запасные 62 OK/SLOW из 296; `replacement_unavailable=false`; доступно запасных 60, путей 48 (прочих 48); `last_rotation_age_s=2836`; сборка `idle`/`api`; watchdog `complete`; решение `changed_config`; возраст отказа 35,9 с |
| Последний снимок (1200,01 с) | `DEGRADED`; те же issues; 4/1/0; возраст снимка 28,3 с, измерения 30,38 с; запасные 62/296; доступно 60/48/48; `last_rotation_age_s=2847`; сборка `idle`/`api`; watchdog `checks`; решение `null` (не отказ); возраст отказа 47,0 с |
| Сборка за серию | `ready=6`, `idle=23`, `building=1`; `assembly_outcome=api` у всех 30 завершённых |
| Журнал | доступен, но `TRUNCATED`: `journalctl` вернул больше 2000 записей за интервал; помощник ограничивает анализ 2000 и не выдаёт счётчики; `visible_records=null`, счётчики применения/рейтинга/профиля/поколения/подготовки/watchdog недоступны — нулевые значения не подтверждаются и не предполагаются. Журнал не является условием D |
| Вывод | Сбой участника произошёл один раз; восстановления того же участника за серию не зафиксировано; повторного отказа после восстановления нет; состав менялся один раз, исчезновения мёртвого участника нет; разрывов нет. Финальное состояние DEGRADED, поэтому установка не разрешается; наблюдение не повторялось |

## Примечания и причина блокировки

- **Помощник корректен:** все 221 контракт проходят, прежние 220/220
  сопоставлены, 24 прежних падения исправлены новым сценарием виртуальных
  часов; полная 20-минутная серия собрана без ошибок (`RC=0`, 121 чтение).
- **Естественная блокировка готовности:** `start_fresh_check=false`, так как
  последнее завершённое измерение и последний снимок — `DEGRADED`
  (`XGW_GATEWAY_NOT_HEALTHY`, `XGW_MEMBERS_UNAVAILABLE`, 4 живых / 1
  недоступен). Поэтому D не запускался: `READINESS=SKIPPED`,
  `HOST_READY=BLOCKED`. Установка невозможна до восстановления состояния;
  для следующего шага требуется отдельное решение владельца и резервная
  местная консоль.
- **Первая ошибка:** нет (`first_error=null`); сбоев кода, тайм-аутов и
  противоречий не было. `reason=null`; `OBSERVATION RC=0`.
- **Журнал:** `TRUNCATED` не подтверждает нулевое число событий и не
  связывается причинно с Xray, подпиской, сетевым режимом или RustDesk.
- Старые отчёты, прежний XML (`01be15a7…`) и прежние свидетельства не
  изменялись; рабочее состояние ThinkCentre не изменялось.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `pin.log` / `identity.json` / `TREE.json` / `target-heads.txt` | `4fe41c08…` / `3a7a1b11…` / `7f3b49cf…` / `80eafaf3…` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `79bde8f3…` / `b1d5cc0d…` / `d54e9eb2…` |
| прежний XML от `d1443b45` | `01be15a7…` |
| `sources.sha256` (5 входов) | `129dc977…` |
| наблюдение: `result.json` / `rc.log` / `start` / `end` / `read.log` | `606ba457…` / `524fd4b1…` / `48f8ead5…` / `256201f8…` / пустой `e3b0c442…` |
| производная сводка (локально) | `f54f5669…` |

Входы, `identity.json`, `TREE.json`, контракты, прежний XML, сырой
обезличенный результат наблюдения (с samples) и производная сводка
сохранены локально; сырые данные и samples в публикацию не входят.
Временный каталог PIN удалён после публикации. В отчёте нет сырых XML,
логов, снимков статуса, отдельных замеров, путей, имён, идентификаторов,
адресов, настроек и ключей.

## Вывод

`PIN/TREE/TARGET_HEADS/CONTRACTS/PRIOR_XML` — PASS; полная серия наблюдения
выполнена (121 чтение, 30 завершённых, 28 HEALTHY / 2 DEGRADED; 81
промежуточная, 72 HEALTHY / 9 DEGRADED; 10 повторов; события 1/0/0/1/0/0).
Финальное состояние DEGRADED (4/1/0; gateway not healthy, members
unavailable), `start_fresh_check=false`; `READINESS=SKIPPED`,
`HOST_READY=BLOCKED`, итог задания — **BLOCKED** (естественная блокировка
готовности, не дефект кода). Установка не разрешена; для продолжения нужно
отдельное решение владельца. `HOST_SUDO`, `PRIORITY_CHANGE`, `HOST_RELOAD`,
`APPLY` — `SKIPPED`; живые проверки — `NOT_RUN`.
