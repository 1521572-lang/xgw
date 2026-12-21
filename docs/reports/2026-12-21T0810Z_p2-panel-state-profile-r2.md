# ThinkCentre · P2 · Причина неполного ответа GET /api/state · R2

R2 подтвердил причину отказа R1: неполный HTTP 200 в DELETE с писателем был вызван
**SQLite `busy` (первичный код 5)** при чтении метаданных, а не расхождением
содержимого. В R2 каждый ответ привязан к своей попытке чтения: в строке DELETE,
писатель, `combined`, batch 2 — `127 ok + 1 busy`, `meta_reads=127`, `meta_busy=1`,
`incomplete_200=1`, `sqlite_codes={"5": 1}`; проблемный запрос — № 72, `outcome=busy`,
`meta=busy`, `attempts=1`, `sqlite_code=5`, поля `pin`/`budget`, `meta_us=2 079 822`.
Строгий критерий R2 — даже один `busy` оставляет строку неуспешной — не выполнен,
поэтому **`STATE` — FAIL (RC=1)**, `STATE_COMPARE` для DELETE+писатель — **`invalid`**,
итог проверки — **`FAIL`**. Остальные фазы прошли: **`TARGET` 33/33**, **`CONTRACT`
7/7**, **`R1` RC=0 (R1=VERIFIED)**, оба **`STATE_LOCK`** — PASS, оба
**`STATE_RESTORE`** — 7/7 `true`; `STATE_COMPARE` для DELETE без писателя —
`both_lower`, для WAL без писателя и с писателем — `inconclusive`.
`SNAPSHOT_PROFILE=NOT_AVAILABLE`, `LINT=NOT_AVAILABLE`; `HOST_SUDO=SKIPPED`,
`PRIORITY_CHANGE=SKIPPED`, `HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`. Оснований для
внедрения пула нет.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-state-profile-r2-2026-12-21-f1673499` |
| SHA текущего ТЗ (коммит карточки и бандла) | `2b3f82394a54f1a107b3792274403e3633602944` |
| Предыдущий отчёт R1 | коммит `f348c36f8c26de28df8d9d4d79aa147f0b22f0e7`; файл `2026-12-21T0735Z_p2-panel-state-profile.md`, SHA-256 `cb059c662baa0283bd668a507de902413555a8700a863c7e886eb8186f9f1451` |
| Предыдущее ТЗ | `77865fafe14e19a69fdbc0a9c7a904b8a5d9af08` |
| Кандидат | `f167349983651270dae132b32a0fbebcca9b1038` |
| Родитель и предок бандла | `08e21c887e5bfd5de702e55cd6c8f76fd6bd414f` — совпал (`candidate^`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/panel-state-read-evidence-20261221`; `7e38b3ea9a46d65066cb5e7cb8fc95584124cde5126e6d51c34e88b4521ac9c9` — `sha256sum --strict -c` OK, `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `7201fa61816483785a1ab5e81385e3cd9af4e0afc0124f2ddda3300e12d31be6`; изменены ровно `docs/helpers/panel_state_profile.py` и `tests/test_panel_state_profile.py` |
| Ревизия и отчёт принятого архива | `6911124241835b31c2b8ce22f156f4b217a1a977` и `3836f8903b8ca4da3cfe6215b46a39488f50fc0c`; SHA-256 архива `128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452` |
| Предыдущий профиль SQLite | `0089702237581fef4eb157ac681d05a9462824fd` — предок ТЗ |
| `main` и `integration/proton-ui-20261211` | обе фактические головы `30bff0adb238e87b833bdc267fc7cb5741235d5e`; `TARGET_HEADS=MATCH` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до/после |
| Кеш Qt | `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-base.json` `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` — сверены до/после |
| SHA-256 JUnit | `TARGET.xml` `dc4eb4b681f7f751c4ff35492f916568d33c15e3475b1503f952a78826a39a76`; `CONTRACT.xml` `5c4f2989b6e0a6e3e8f6b253e35943e83625448eb4ed75045cbec49232c2c942` |
| SHA-256 нового журнала STATE | `4b4b5b20c2387dba228cc0de92561f46579b1ab2ae4458bbeff32cf8ebf42bfb` (32 строки; сохранён локально) |
| SHA-256 R1-журнала | `12f95c812e1b6f7fedd8e0dbae13f71869fd1aadab6f5964b455f6403ae27f9f` — передан read-only, сверен до/после; `R1.json` `3e7d3f502e982b6f5810346b5d6b16029d425c423a2bd1565d3bce9441ae3013` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` `bd5dd02c-2784-4018-b69b-849426ef4a1d` |
| Окно VM | запуск QEMU 07:56:21Z, старт гостя 07:57:55Z, `POWEROFF_REQUEST` 08:02:36Z, выход QEMU 08:02:44Z; всего 6 мин 23 с |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; отчёт R1 — предок ТЗ, бандл R1 сверен; профиль `00897022` — предок; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `08e21c88`; изменены два ожидаемых файла; `candidate.tar`, `sources.sha256`, R1-журнал и кеш Qt сверены; оверлей из кеша Qt |
| `TARGET_HEADS` | **MATCH** | фактические головы `main` и `integration/proton-ui-20261211` обе `30bff0ad…`; `TARGET_HEADS=CHANGED` не требовался |
| `TREE` | **PASS** | `TREE.json`: `ok=true`; входы релиза 710/710, `added=[]`, `removed=[]`, `changed=[]`; история `accepted` 0/6, `target` 0/11; `TREE_RC=0` |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2, кеша Qt, записи и инвентаря совпали до/после; оверлей из кеша Qt; гость без сети (`-nic none`, только `lo`), входы на отдельном диске `readonly=on`, `ro,noatime`; `qemu-img check` — 0 ошибок |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевой адаптер отсутствует, apt-обновления остановлены штатным помощником; пакеты и окружение не менялись; входы сверены до/после |
| `R1` | **VERIFIED** | R1-журнал сверен по SHA-256; разобрана строка DELETE+писатель+`combined`+batch 2: `requests=128`, `workers=6`, `ok=false`, `outcomes.ok=127`, `mismatch=1`, `busy=0`, `sqlite_error=0`, `http_error=0`, `meta_reads=127`, **`meta_busy=1`**, `meta_errors=0`, `warmup_failures=0`, `writer_commits=83`; R1 RC=0. Старый `mismatch=1` при `meta_busy=1` подтверждает, что неполный ответ R1 был связан с занятостью SQLite; прежняя классификация не относила это к `busy` |
| `TARGET` | **PASS** | `tests/test_panel_state_profile.py`: **33 passed, 0 failed, 0 errors, 0 skipped** (47,91 с), RC=0; включая раздельные исходы занятой и неисправной БД, прогрев с неудачной попыткой, ошибку конкретного параллельного запроса, пропуск/дублирование чтения, расхождения диагностики, событий и pin |
| `STATE` | **FAIL** | RC=1; 16 строк `STATE_PROFILE`, 2 строки `STATE_LOCK`, 2 `STATE_RESTORE`, 4 `STATE_COMPARE`; 15 строк `ok=true`; строка DELETE+писатель+`combined`+batch 2 — `ok=false`, `127 ok + 1 busy`; `incomplete_200=1`; `STATE_COMPARE` DELETE+писатель — `invalid`; `CLEANUP=PASS`; причина — SQLite `busy` (код 5) |
| `STATE_LOCK` | **PASS** | две строки, DELETE, `combined` и `reused`: ответы по порядку `ok, busy, ok`; `meta`: 2 `ok`, 1 `busy`, `sqlite_codes={"5":1}`, `incomplete_200=1`, поля только `pin` и `budget`; у отказа `attempts=1`, `sqlite_code=5`; `meta_us`: 2 174 853 (`combined`) и 2 047 992 (`reused`); `reused`: `opened=2`, `hits=1`, `idle=0`, `leased=0`, `idle_peak=1`; обе строки `ok=true`; в сравнение не входят |
| `STATE_RESTORE` | **PASS** | DELETE и WAL — по 7/7 `true` (`denied`, `initial`, `fresh`, `closed`, `portable`, `restored`, `cleanup`); без cookie — 401 до чтения метаданных; новые значения видны после фиксации, соединения закрыты, журнал завершён SQLite, копия восстановлена и читается новым экземпляром |
| `STATE_COMPARE` | **FAIL** | DELETE без писателя — `both_lower` (−317,2/−336,5 мс; −124,6/−456,1 мс); DELETE с писателем — **`invalid`** (строка не `ok`); WAL без писателя — `inconclusive` (+15,9/+204,1 мс; +19,4/+17,0 мс); WAL с писателем — `inconclusive` (−24,7/−66,5 мс; +39,3/+240,8 мс); `invalid` — отказ |
| `CONTRACT` | **PASS** | 7/7, 0 failed/skipped (12,53 с), RC=0: чтение pin и бюджета один раз за запрос, отличие отсутствующих метаданных от SQLite-сбоя, независимая проверка pin и `zapret2_probe_budget`, бюджет в обоих видах, сохранение событий БД при повреждённых событиях снимка, откат `set_meta` при заблокированном коммите |
| `SNAPSHOT_PROFILE` | **NOT_AVAILABLE** | переносимая частная копия `state.snapshot` не предоставлена; сравнение на характерной копии не выполнялось и не подменялось синтетикой; по условию не блокирует приёмку стенда, но не даёт оснований для внедрения |
| `LINT` | **NOT_AVAILABLE** | Ruff в принятом окружении отсутствует; два изменённых файла не проверялись линтером |
| `CLEANUP` | **PASS** | `CLEANUP=PASS` в STATE; рабочий каталог удалён (`WORKDIR_REMOVED=1`); временных каталогов `0`; `/opt/xgw`, `/etc/xgw`, `/usr/local/bin/xgw` отсутствуют; юнитов XGW `0`; процессов `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `panel_state_profile`, `panel_sqlite_profile`, `test_panel_state_profile` — по 0; входы и R1-журнал сверены до/после; временные диски, seed, overlay и pin-каталог удалены |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`); QEMU RC=0; `qemu-img check` — 0 ошибок (allocated 0,71 %, fragmented 25,52 %, end offset 153 419 776); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ≈9,9 с; принятый qcow2, кеш Qt, R1-журнал и входы после выключения сверены |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированная операция — только `systemctl poweroff` внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (процесс работал с `nice=0`); `renice`/`chrt` не применялись |
| `HOST_RELOAD` | **SKIPPED** | команды systemd, обращения к рабочим файлам, панели, трафику, резервной копии отката и журналу рабочей БД на хосте не выполнялись; новая копия БД не снималась |
| `APPLY` | **SKIPPED** | установка, слияние, выпуск, пересборка архива и изменение панели не выполнялись |

## `STATE`: доказательная привязка и причина отказа

Каждый ответ привязан к попытке чтения по номеру локального запроса; для каждой
строки есть `warmup_evidence` (4 запроса) и `evidence` (128 запросов), сумма пяти
`meta`-исходов равна `requests`. В проблемной строке DELETE, писатель, `combined`,
batch 2: `warmup_evidence` — 4/4 `ok`; `evidence.meta` — 127 `ok`, 1 `busy`,
`sqlite_error=0`, `missing=0`, `multiple=0`; `sqlite_codes={"5":1}`;
`incomplete_200=1`; `outcomes` — 127 `ok`, 1 `busy`, 0 `mismatch`, 0 `sqlite_error`,
0 `http_error`; `meta_reads=127`, `meta_busy=1`, `meta_errors=0`; `writer_commits=73`.
Единственный сбой: `request=72`, `outcome=busy`, `meta=busy`, `attempts=1`,
`sqlite_code=5`, `fields=["pin","budget"]`, `meta_us=2 079 821,964`.

| Журнал | Писатель | Читатель | Batch | `http_ok` медиана / p95 | `meta_latency` медиана / p95 | Коммиты | p95 писателя | Итог |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delete | нет | combined | 1 | 697 324 / 1 204 016 | 20 184 / 160 054 | 0 | — | ok |
| delete | нет | reused | 1 | 380 164 / 867 497 | 96 / 27 767 | 0 | — | ok |
| delete | нет | reused | 2 | 314 660 / 559 882 | 117 / 55 262 | 0 | — | ok |
| delete | нет | combined | 2 | 439 299 / 1 015 983 | 21 490 / 119 389 | 0 | — | ok |
| delete | да | combined | 1 | 708 712 / 1 449 772 | 115 616 / 497 738 | 74 | 327 841 | ok |
| delete | да | reused | 1 | 728 499 / 1 315 131 | 147 / 378 216 | 74 | 397 717 | ok |
| delete | да | reused | 2 | 536 994 / 1 209 291 | 107 / 243 169 | 86 | 291 637 | ok |
| delete | да | combined | 2 | 365 275 / 1 242 794 | 67 835 / 441 079 | 73 | 226 995 | **busy=1** |
| wal | нет | combined | 1 | 255 513 / 415 055 | 14 168 / 91 547 | 0 | — | ok |
| wal | нет | reused | 1 | 271 442 / 619 150 | 89 / 50 145 | 0 | — | ok |
| wal | нет | reused | 2 | 297 625 / 632 062 | 67 / 56 289 | 0 | — | ok |
| wal | нет | combined | 2 | 278 192 / 615 080 | 12 513 / 76 691 | 0 | — | ok |
| wal | да | combined | 1 | 270 429 / 499 292 | 10 671 / 75 826 | 60 | 128 782 | ok |
| wal | да | reused | 1 | 245 766 / 432 824 | 99 / 35 078 | 56 | 146 760 | ok |
| wal | да | reused | 2 | 382 880 / 834 722 | 82 / 53 390 | 75 | 205 734 | ok |
| wal | да | combined | 2 | 343 567 / 593 872 | 16 788 / 96 883 | 70 | 183 942 | ok |

Разности `reused − combined` по медиане/p95 `http_ok`:

| Журнал и писатель | Порядок 1 (combined → reused) | Порядок 2 (reused → combined) | Результат |
| --- | --- | --- | --- |
| delete, без писателя | −317,2 / −336,5 мс | −124,6 / −456,1 мс | `both_lower` |
| delete, с писателем | — | — | **`invalid`**: одна строка не `ok` |
| wal, без писателя | +15,9 / +204,1 мс | +19,4 / +17,0 мс | `inconclusive` |
| wal, с писателем | −24,7 / −66,5 мс | +39,3 / +240,8 мс | `inconclusive` (смена знака) |

**Что дал R2.** Привязка к попытке чтения показала, что в R1 неполный ответ был
вызван `busy` SQLite (код 5) при запросе метаданных: в R1-журнале у той же строки
`meta_busy=1` и `meta_reads=127`, но `outcomes.busy=0` и `outcomes.mismatch=1` —
прежний `sample` не относил занятость SQLite к классификации ответа. В R2 тот же
исход классифицирован как `outcomes.busy=1` (`mismatch=0`), с `evidence` по запросу
№ 72; `meta_errors=0`, `warmup_failures=0`, роста FD нет. Контрольная блокировка
`STATE_LOCK` воспроизводит ровно один `busy` (код 5) и один неполный HTTP 200 в
отдельной DELETE-базе и не объясняет задним числом R1; в сравнение она не входит.
По строгому критерию R2 («даже один busy… оставляют строку неуспешной») строка
DELETE+писатель остаётся неуспешной, сравнение `invalid`, `STATE` RC=1.

**Вывод для внедрения.** DELETE с писателем — `invalid` (SQLite busy при чтении
метаданных, один неполный HTTP 200 из 128); DELETE без писателя — `both_lower` на
синтетике; WAL без писателя и с писателем — `inconclusive`; характерная копия
отсутствует. Изменение знака, `invalid` в DELETE с писателем и отсутствие сравнения
на рабочей копии не дают оснований внедрять пул; `both_lower` в синтетике — не
согласование.

## `R1`, `STATE_LOCK`, `CONTRACT` и целостность

`R1` (старый журнал, только чтение): 16 строк; строка DELETE+писатель+`combined`+
batch 2 — `outcomes.ok=127`, `mismatch=1`, `busy=0`, `sqlite_error=0`,
`http_error=0`, `meta_reads=127`, `meta_busy=1`, `meta_errors=0`,
`warmup_failures=0`, `writer_commits=83`; `R1 RC=0`, `R1=VERIFIED`, повтор старого
профиля не запускался.

`STATE_LOCK`: обе строки (`combined`, `reused`) — `requests=3`, ответы `ok, busy,
ok`; `meta.ok=2`, `meta.busy=1`, `sqlite_codes={"5":1}`, `incomplete_200=1`,
`fields={"pin":1,"budget":1}`; отказ — запрос 2, `attempts=1`, `sqlite_code=5`,
`meta_us` 2 174 853 (`combined`) / 2 047 992 (`reused`); у `reused` —
`opened=2`, `hits=1`, `idle=0`, `leased=0`, `idle_peak=1`; обе строки `ok=true`,
в `STATE_COMPARE` не входят.

`CONTRACT` 7/7: `test_state_reads_pin_and_probe_budget_once_per_request`,
`test_state_keeps_missing_meta_distinct_from_a_sqlite_failure`,
`test_state_validates_both_meta_fields_independently[pin|zapret2_probe_budget]`,
`test_zapret2_budget_matches_in_both_authenticated_views`,
`test_state_keeps_database_events_when_snapshot_events_are_damaged`,
`test_set_meta_rolls_back_after_blocked_commit`; 0 failed/skipped, 12,53 с.
`TARGET` 33/33, 47,91 с; `REUSE`, `LEGACY` и 377 регрессий не повторялись — изменён
только модуль парного STATE-профиля и его тесты.

## Изоляция, сохранность и публикация

Гость запущен из дочернего overlay кеша Qt с `-nic none` (только `lo`), входной диск
с `candidate.tar`, `sources.sha256` и R1-журналом — `readonly=on`, `ro,noatime`;
SHA-256 входа и принятого qcow2 сверялись до и после. Копия БД для snapshot-профиля
не передавалась и не снималась; рабочая БД, журнал, панель, трафик и резервная копия
отката не затрагивались. Принятый qcow2 и кеш Qt не изменились; `qemu-img check` —
0 ошибок; после выключения временные диски, seed, overlay и pin-каталог удалены,
JUnit, журнал STATE, `R1.json` и логи сохранены локально. На хосте `sudo` и
изменение приоритета не применялись (`HOST_SUDO=SKIPPED`,
`PRIORITY_CHANGE=SKIPPED`), команды systemd и обращения к рабочему шлюзу не
выполнялись (`HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`).

## Вывод

R2 установил причину отказа R1: SQLite `busy` (код 5) при чтении метаданных в
DELETE с писателем; новый замер с прежней нагрузкой дал тот же исход — 127 `ok` и
1 `busy` из 128, `incomplete_200=1`, `STATE_COMPARE=invalid`, **`STATE` FAIL
(RC=1)**. `TARGET` 33/33, `CONTRACT` 7/7, `R1=VERIFIED`, `STATE_LOCK` 2/2,
`STATE_RESTORE` 7/7 в DELETE и WAL, `PIN`, `TARGET_HEADS`, `TREE`, `IMAGE`,
`PACKAGES`, `OFFLINE_GUEST`, `CLEANUP`, `SHUTDOWN` — PASS;
`SNAPSHOT_PROFILE=NOT_AVAILABLE`, `LINT=NOT_AVAILABLE`. Итог проверки — **`FAIL`**;
оснований для внедрения пула нет. Рабочая панель и поставка не менялись; установка,
слияние, выпуск и пересборка архива не выполнялись.
