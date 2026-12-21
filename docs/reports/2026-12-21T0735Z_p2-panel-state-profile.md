# ThinkCentre · P2 · SQLite на полном запросе GET /api/state

Проверено время получения всего ответа панели `GET /api/state` — с входом по cookie,
событиями, сетевой диагностикой, каталогом, маскированием и JSON — для двух способов
чтения метаданных (`combined` и `reused`) в DELETE и WAL, с писателем и без него.
**`TARGET` 23/23**, **`REGRESSION` 377/377**, **`REUSE`** (16 строк, `REUSE_PROBE`
9/9, `LOCK_PROBE` 2/2) и **`LEGACY`** (24 строки, `LOCK_PROBE` 3/3) — PASS; оба
`STATE_RESTORE` (DELETE и WAL) дали 7/7 `true`. Однако **`STATE` — FAIL (RC=1)**:
в DELETE с писателем один из 128 полных HTTP-ответов (`combined`, batch 2) не совпал
с ожидаемым состоянием (`127 ok + 1 mismatch`), из-за чего `STATE_COMPARE` для
DELETE+писатель получился **`invalid`**; остальные сравнения —
`inconclusive` (DELETE без писателя, WAL без писателя) и `both_lower` (WAL с
писателем). Прогон при этом завершился штатно: `CLEANUP` и `SHUTDOWN` — PASS,
`HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`, `HOST_RELOAD=SKIPPED`,
`APPLY=SKIPPED`. **Итог — `FAIL`**: сравнение на характерной копии отсутствует
(`SNAPSHOT_PROFILE=NOT_AVAILABLE`), а на синтетике получен `invalid` в DELETE с
писателем; оснований для внедрения пула нет. `LINT=NOT_AVAILABLE` (Ruff в принятом
окружении отсутствует).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-state-profile-2026-12-21-08e21c88` |
| SHA текущего ТЗ (коммит карточки и бандла) | `77865fafe14e19a69fdbc0a9c7a904b8a5d9af08` |
| Предыдущий отчёт R2 | коммит `3e2a0b3bae78b1f4ecb41c5597c3100d98d074d7`; файл `2026-12-21T0650Z_p2-combined-ci-evidence-r2.md`, SHA-256 `0d518364dc3fddb70db2576ca8c86a702c91d30cc06ddb101f1058e4257eaec3` |
| Предыдущее ТЗ | `9a7fa59a7af54e75a5b2d351be2127886831cb35` |
| Кандидат | `08e21c887e5bfd5de702e55cd6c8f76fd6bd414f` |
| Родитель и предок бандла | `3b892a6d0e6e2cad7d7f4ddc02afac7bcb1f0a7f` — совпал (`candidate^`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/panel-state-profile-20261221`; `cb7be331a1cfc428d43faf6df77f7d9db21f4c34e12a62437064c37188351e57` — `sha256sum --strict -c` OK, `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `3600e3ed1f91781026c68dec78dc961131357ee09b9b02272298239bd7a81301`; изменены ровно `docs/helpers/panel_sqlite_profile.py`, `docs/helpers/panel_state_profile.py`, `tests/test_panel_state_profile.py` |
| Ревизия и отчёт принятого архива | `6911124241835b31c2b8ce22f156f4b217a1a977` и `3836f8903b8ca4da3cfe6215b46a39488f50fc0c`; SHA-256 архива `128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452` |
| Предыдущий профиль SQLite | `0089702237581fef4eb157ac681d05a9462824fd` — предок ТЗ |
| `main` и `integration/proton-ui-20261211` | обе фактические головы `30bff0adb238e87b833bdc267fc7cb5741235d5e`; совпали с закреплённой (`TARGET_HEADS=MATCH`) |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до/после |
| Кеш Qt | `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-base.json` `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` — сверены до/после |
| SHA-256 JUnit | `TARGET.xml` `918b5bc6dc5bf7041cc9e2db77070438b60e84e19c1e6d28a02fc451bce36cad`; `REGRESSION.xml` `d1dd704eb0c0ec4b06b3794a652a690bc49b9e3881cba7f518193cf78f4c8752` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` `bd5dd02c-2784-4018-b69b-849426ef4a1d` |
| Окно VM | запуск QEMU 07:15:38Z, старт гостя 07:16:41Z, `POWEROFF_REQUEST` 07:27:51Z, выход QEMU 07:28:00Z; всего 12 мин 22 с |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; предыдущий отчёт — предок ТЗ, бандл R2 сверен, профиль `00897022` — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `3b892a6d`; изменены три ожидаемых файла; `candidate.tar` и `sources.sha256` сверены; `qemu-img` создал оверлей из кеша Qt |
| `TARGET_HEADS` | **MATCH** | фактические головы `main` и `integration/proton-ui-20261211` обе `30bff0ad…`; `TARGET_HEADS=CHANGED` не требовался |
| `TREE` | **PASS** | `TREE.json`: `ok=true`; входы релиза 710/710, `added=[]`, `removed=[]`, `changed=[]`; история `accepted` 0/5, `target` 0/10 (`target_only=0`); `TREE_RC=0` |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2, кеша Qt, записи и инвентаря совпали до/после; оверлей из кеша Qt; гость без сети (`-nic none`, только `lo`), входы на отдельном диске `readonly=on`, `ro,noatime`; `qemu-img check` — 0 ошибок |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевой адаптер отсутствует, apt-обновления остановлены штатным помощником; пакеты и окружение не менялись; входы сверены до/после |
| `TARGET` | **PASS** | `tests/test_panel_state_profile.py`: **23 passed, 0 failed, 0 errors, 0 skipped** (26,19 с), RC=0; покрыты DELETE/WAL, combined/reused, вход без cookie, повторные чтения, неполный HTTP 200, ошибки SQLite, копия и защита входов, сравнение порядков и совместимость |
| `STATE` | **FAIL** | RC=1; 16 строк `STATE_PROFILE`, 2 `STATE_RESTORE`, 4 `STATE_COMPARE`; оба восстановления — 7/7 `true`; **одна строка не `ok`**: DELETE, писатель, `combined`, batch 2 — `127 ok + 1 mismatch`, `meta_reads=127`; `STATE_COMPARE` для DELETE+писатель — **`invalid`**; `CLEANUP=PASS` |
| `STATE_RESTORE` | **PASS** | DELETE: `denied, initial, fresh, closed, portable, restored, cleanup` — все `true`; WAL: те же 7/7 `true`; без cookie — 401 до чтения метаданных; после фиксации новые значения видны, соединения закрыты, журнал завершён SQLite, копия восстановлена и читается новым экземпляром панели |
| `STATE_PROFILE` | **FAIL** | 16/16 строк по 128 запросов; 15 строк `ok=true`; строка DELETE+писатель+`combined`+batch 2 — `ok=false`, `mismatch=1`; в остальных строках `warmup_failures=0`, ошибок SQLite и HTTP нет, busy=0, роста FD нет; у `reused` `opened+hits=132` (DELETE) и 132 (WAL), `hits≥4`, `idle_peak≤4`, `leased=idle=0`; с писателем коммитов больше одного, без писателя — 0 |
| `STATE_COMPARE` | **FAIL** | DELETE без писателя — `inconclusive` (разности: −11,3/−157,6 мс, затем +2,3/+180,2 мс); DELETE с писателем — **`invalid`** (одна из строк не `ok`); WAL без писателя — `inconclusive` (−42,6/+54,3 мс, затем +282,3/+396,4 мс); WAL с писателем — `both_lower` (−51,6/−116,8 мс и −72,4/−175,8 мс); `invalid` — отказ |
| `REUSE` | **PASS** | RC=0; 16 строк `SQLITE_PROFILE` (DELETE/WAL, writer да/нет, 2 порядка, `combined`/`reused`), старые ключи SQLite (`sqlite_pair_ok/busy`) сохранены; `REUSE_PROBE` 9/9 `true`; `LOCK_PROBE` 2/2 `PASS` (`combined`, `reused`); `CLEANUP=PASS`; в DELETE с писателем отмечены штатные `busy`: 1 и 3 ответа в batch 2 (без mismatch/SQLite/HTTP-ошибок) |
| `LEGACY` | **PASS** | RC=0; 24 строки (DELETE/WAL, writer да/нет, 2 порядка, `per_query`/`per_request`/`combined`), старые ключи сохранены, `reuse_stats` отсутствует; `LOCK_PROBE` 3/3 `PASS` (`per_query`, `per_request`, `combined`); `CLEANUP=PASS` |
| `REGRESSION` | **PASS** | 377 passed, 0 failed, 0 errors, 0 skipped (303,33 с), RC=0: `test_panel.py` 261, `test_zapret2_panel.py` 86, `test_store.py` 22, `test_hotpath_optimizations.py` 8; все шесть случаев доменов YouTube прошли, а также пять прочих YouTube-проверок (транспорт и отображение); расхождений нет |
| `SNAPSHOT_PROFILE` | **NOT_AVAILABLE** | переносимая частная копия `state.snapshot` в формате DELETE не предоставлена; сравнение на характерной копии не выполнялось и не подменялось синтетикой; по условию карточки не блокирует приёмку стенда, но лишает оснований для внедрения |
| `LINT` | **NOT_AVAILABLE** | Ruff в принятом окружении не установлен; ничего не скачивалось; три изменённых файла не проверялись линтером |
| `CLEANUP` | **PASS** | `CLEANUP=PASS` в STATE, REUSE и LEGACY; рабочий каталог удалён; временных каталогов `0`; `/opt/xgw`, `/etc/xgw`, `/usr/local/bin/xgw` отсутствуют; юнитов XGW `0`; процессов `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `panel_state_profile`, `panel_sqlite_profile`, `test_panel_state_profile` — по 0; входы сверены до/после; временные диски, seed, overlay и pin-каталог удалены |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`); QEMU RC=0; `qemu-img check` — 0 ошибок (allocated 1,02 %, fragmented 28,92 %, end offset 219 480 064); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ≈8,8 с; принятый qcow2, кеш Qt и входы после выключения сверены |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные операции — только `systemctl poweroff` внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (процесс работал с `nice=0`); `renice`/`chrt` не применялись |
| `HOST_RELOAD` | **SKIPPED** | команды systemd, обращения к рабочим файлам, панели, трафику, резервной копии отката и журналу рабочей БД на хосте не выполнялись; новая копия БД не снималась |
| `APPLY` | **SKIPPED** | установка, слияние, выпуск, пересборка архива и изменение панели не выполнялись; успех или неуспех проверки не разрешает внедрение пула |

## `STATE`: полные ответы, сравнение и причина отказа

Замер: 128 полных HTTP-запросов `GET /api/state` при 6 клиентах; `http_ok` включает
получение тела, разбор JSON — после отметки времени; `meta_latency` — только запрос
двух полей; четыре прогрева вне замера; у каждого замера своя рабочая копия; writer
пишет pin и budget, коммиты фиксируются. Таблица всех 16 строк (мкс; `—` — писателя
не было):

| Журнал | Писатель | Читатель | Batch | `http_ok` медиана / p95 | `meta_latency` медиана / p95 | Коммиты | p95 писателя | Итог |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delete | нет | combined | 1 | 466 544 / 918 850 | 15 922 / 128 537 | 0 | — | ok |
| delete | нет | reused | 1 | 455 231 / 761 223 | 100 / 62 677 | 0 | — | ok |
| delete | нет | reused | 2 | 493 700 / 963 274 | 94 / 40 082 | 0 | — | ok |
| delete | нет | combined | 2 | 491 423 / 783 106 | 16 502 / 107 120 | 0 | — | ok |
| delete | да | combined | 1 | 577 065 / 1 071 258 | 110 683 / 457 037 | 61 | 302 170 | ok |
| delete | да | reused | 1 | 487 796 / 1 028 546 | 1 142 / 237 089 | 64 | 230 189 | ok |
| delete | да | reused | 2 | 482 269 / 1 012 896 | 229 / 243 307 | 62 | 245 934 | ok |
| delete | да | combined | 2 | 554 894 / 1 669 941 | 66 646 / 511 087 | 83 | 269 984 | **mismatch=1** |
| wal | нет | combined | 1 | 698 083 / 1 081 383 | 26 453 / 192 335 | 0 | — | ok |
| wal | нет | reused | 1 | 655 500 / 1 135 647 | 70 / 48 744 | 0 | — | ok |
| wal | нет | reused | 2 | 753 370 / 1 319 324 | 74 / 96 940 | 0 | — | ok |
| wal | нет | combined | 2 | 471 036 / 922 972 | 25 838 / 153 483 | 0 | — | ok |
| wal | да | combined | 1 | 451 608 / 783 500 | 11 931 / 110 160 | 82 | 202 388 | ok |
| wal | да | reused | 1 | 400 023 / 666 718 | 99 / 51 279 | 73 | 165 962 | ok |
| wal | да | reused | 2 | 459 245 / 774 437 | 81 / 23 155 | 77 | 248 894 | ok |
| wal | да | combined | 2 | 531 668 / 950 280 | 19 255 / 129 815 | 82 | 226 738 | ok |

Разности `reused − combined` по медиане/p95 `http_ok`:

| Журнал и писатель | Порядок 1 (combined → reused) | Порядок 2 (reused → combined) | Результат |
| --- | --- | --- | --- |
| delete, без писателя | −11,3 / −157,6 мс | +2,3 / +180,2 мс | `inconclusive` (смена знака) |
| delete, с писателем | — | — | **`invalid`**: одна строка не `ok` |
| wal, без писателя | −42,6 / +54,3 мс | +282,3 / +396,4 мс | `inconclusive` |
| wal, с писателем | −51,6 / −116,8 мс | −72,4 / −175,8 мс | `both_lower` (только синтетика) |

**Причина отказа.** В единственном проблемном замере (DELETE, писатель, `combined`,
batch 2) из 128 полных ответов 127 совпали с ожидаемым состоянием, а один дал
`mismatch`: HTTP 200 и JSON получены, но проверка `pin.tag`, `spent_bytes`, событий,
`netcheck`, состава серверов и участников, `state=HEALTHY` не прошла. Это не ошибка
SQLite/HTTP и не `busy`: `sqlite_error=0`, `http_error=0`, `busy=0`,
`warmup_failures=0`, `fd_delta=0`; `meta_reads=127` — чтение метаданных в этом
запросе не было засчитано. Поскольку `compare_orders` требует `ok` у всех строк,
сравнение для DELETE+писатель стало `invalid`, а `STATE` вернул RC=1. В REUSE на том
же сочетании (DELETE+писатель, batch 2) отмечены разрешённые `busy` (1 и 3 ответа),
но без `mismatch`, поэтому REUSE прошёл; в WAL с писателем ошибок и `mismatch` нет.
Прогон не повторялся; первый результат сохранён.

**Вывод для внедрения.** На синтетике сравнение возможно только частично: DELETE с
писателем — `invalid`, DELETE без писателя и WAL без писателя — `inconclusive`,
WAL с писателем — `both_lower`; характерная копия отсутствует
(`SNAPSHOT_PROFILE=NOT_AVAILABLE`). Изменение знака, `invalid` в DELETE с писателем и
отсутствие сравнения на рабочей копии не дают оснований внедрять пул. Даже
`both_lower` в WAL на синтетике не означает согласования внедрения.

## `REUSE` и `LEGACY`

`REUSE`: 16 строк, все старые ключи `sqlite_pair_ok/busy` сохранены; `REUSE_PROBE`
9/9 (`initial`, `fresh`, `exclusive`, `bounded`, `read_only`, `discarded`, `closed`,
`restored`, `cleanup`), `LOCK_PROBE` 2/2 (`combined`, `reused`), `CLEANUP=PASS`.
У `reused` в DELETE без писателя `opened=2/3`, `hits=130/130`, в WAL — `opened=2`,
`hits=130`; с писателем — `opened=2–4`, `hits=128–130`; `leased=idle=0`,
`idle_peak≤4`. В DELETE с писателем в batch 2 зафиксированы `busy=1` (`reused`) и
`busy=3` (`combined`) — штатные для писателя исходы, не ошибки; `mismatch=0`,
`sqlite_error=0`, `http_error=0`.

`LEGACY`: 24 строки, `per_query`/`per_request`/`combined`, старые ключи сохранены,
`reuse_stats` отсутствует; `LOCK_PROBE` 3/3, `CLEANUP=PASS`, все исходы `ok=32`,
`busy=0`, ошибок нет.

## Изоляция, сохранность и публикация

Гость запущен из дочернего overlay кеша Qt с `-nic none` (только `lo`), входной диск
с `candidate.tar` и `sources.sha256` — `readonly=on`, `ro,noatime`; SHA-256 входа и
принятого qcow2 сверялись до и после. Копия БД для snapshot-профиля не передавалась
и не снималась; рабочая БД, журнал, панель, трафик и резервная копия отката не
затрагивались. Принятый qcow2 и кеш Qt не изменились; `qemu-img check` — 0 ошибок;
после выключения временные диски, seed, overlay и pin-каталог удалены, JUnit, логи и
JSON сохранены локально. На хосте `sudo` и изменение приоритета не применялись
(`HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`), команды systemd и обращения к
рабочему шлюзу не выполнялись (`HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`).

## Вывод

`TARGET` 23/23, `REGRESSION` 377/377, `REUSE` и `LEGACY`, оба `STATE_RESTORE`,
`PIN`, `TARGET_HEADS`, `TREE`, `IMAGE`, `PACKAGES`, `OFFLINE_GUEST`, `CLEANUP`,
`SHUTDOWN` — PASS. **`STATE` — FAIL (RC=1)**: в DELETE с писателем один из 128 полных
ответов `combined` дал `mismatch`, сравнение стало `invalid`; в WAL с писателем —
`both_lower`, в остальных парах — `inconclusive`; характерная копия отсутствует,
`LINT=NOT_AVAILABLE`. Итог проверки — **`FAIL`**; оснований для внедрения пула нет.
Рабочая панель и поставка не менялись; установка, слияние, выпуск и пересборка
архива не выполнялись.
