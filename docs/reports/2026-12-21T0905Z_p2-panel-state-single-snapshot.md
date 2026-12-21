# ThinkCentre · P2 · Единый снимок SQLite для GET /api/state

Кандидат `75e1cafc` проверен на изолированной офлайн-VM: чтение метаданных
перенесено в ту же транзакцию, что события и диагностика; при прежней нагрузке
DELETE с писателем новых ошибок и неполных ответов нет. **`TARGET` 40/40**,
**`REGRESSION` 410/410**, **`STATE` RC=0: 16/16 строк `ok=true`**, оба
**`STATE_LOCK`** — PASS, оба **`STATE_RESTORE`** — 7/7 `true`;
`SNAPSHOT_PROFILE=NOT_AVAILABLE`, `LINT=NOT_AVAILABLE`; `BOOT_HISTORY=CORRECTED`;
`HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`, `HOST_RELOAD=SKIPPED`,
`APPLY=SKIPPED`. Итог проверки — **PASS**. Успех синтетики не даёт разрешения
менять рабочий шлюз; установка, слияние, выпуск и пересборка архива не
выполнялись. Сравнение порядка чтения в этой задаче не строится, характерная
копия не предоставлена, поэтому оснований для внедрения пула нет.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-state-single-snapshot-2026-12-21-75e1cafc` |
| SHA текущего ТЗ (коммит карточки и бандла) | `287d69da01f5ead785e78e77f3c0bc05c09d073d` |
| Предыдущий отчёт R2 | коммит `e4b3c7d62a8ef7a41c2ab744e21c9e706688015a`; файл `2026-12-21T0810Z_p2-panel-state-profile-r2.md`, SHA-256 `baeced650493221565720f2d6bca8ead57004dff3b2d112641e7201976e4f6c9` |
| Предыдущее ТЗ | `2b3f82394a54f1a107b3792274403e3633602944` |
| Кандидат | `75e1cafc06902033b6fc6adad28c3c82676d4881` |
| Родитель и предок бандла | `f167349983651270dae132b32a0fbebcca9b1038` — совпал (`candidate^`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/panel-state-single-snapshot-20261221`; `a7ebd3179f67974317a269f6aace3a8222c907ff17ad049d08337e8e35e4b74f` — `sha256sum --strict -c` OK, `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `0bd64dc03d14c9199a8539d87a2125e688cfa7db2fb7fbf8abc5a95217e623e0`; изменены ровно пять файлов: `docs/helpers/panel_state_profile.py`, `src/xgw/watch/panel.py`, `src/xgw/watch/panel_netcheck.py`, `tests/test_panel.py`, `tests/test_panel_state_profile.py` |
| Ревизия и отчёт принятого архива | `6911124241835b31c2b8ce22f156f4b217a1a977` и `3836f8903b8ca4da3cfe6215b46a39488f50fc0c`; SHA-256 архива обновления `128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452`; принятый архив не подменялся |
| Предыдущий профиль SQLite | `0089702237581fef4eb157ac681d05a9462824fd` — предок ТЗ |
| `main` и `integration/proton-ui-20261211` | обе фактические головы `30bff0adb238e87b833bdc267fc7cb5741235d5e`; `TARGET_HEADS=MATCH` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до/после |
| Кеш Qt | `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-base.json` `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` — сверены до/после |
| SHA-256 JUnit | `TARGET.xml` `0856c8956e3a7152a82f6896ef7442caa3c77af28b1725590893c77edc701da0`; `REGRESSION.xml` `872e35a9a875d7bf43cadc92e06ac06c691a2bb4bc4e55dbfc3b4ef8516a3506` |
| SHA-256 нового журнала STATE | `158bbf90b3e51a8d4d4c1b7f20079abb4ecfa37cad40156ddfa42ab138061197` (16 строк `STATE_PROFILE`, 2 `STATE_LOCK`, 2 `STATE_RESTORE`, `CLEANUP=PASS`; сохранён локально) |
| SHA-256 нового последовательного журнала VM | `f108b6bf2a70a98a8dc7bffcdf25517d5ae77f956d5209fdd6b578829baca6d2` |
| SHA-256 первичных журналов R1/R2 | R1 `db14b515da0833eeabb09495618568089b488813dffec33f97f7e5b897272b46`; R2 `e9cfc925c2f58f4d654456dcd1a5a0d6a612300eaca1dbac130b21985de3d000` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` этой VM `e1176838-876e-45a8-88aa-269d181e561b` |
| Окно VM | запуск QEMU 08:40:51Z, старт гостя 08:42:44Z, `GUEST_CHECK_DONE` 08:57:52Z, `POWEROFF_REQUEST` 08:57:53Z, выход QEMU 08:58:06Z; всего 17 мин 15 с |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; отчёт R2 — предок ТЗ; бандл R1 (`7e38b3ea…`) и отчёт R2 (`baeced65…`) сверены; профиль `00897022…` — предок; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `f1673499…`; изменены ровно пять ожидаемых файлов; `candidate.tar` и `sources.sha256` сверены; оверлей создан из кеша Qt |
| `TARGET_HEADS` | **MATCH** | фактические головы `main` и `integration/proton-ui-20261211` обе `30bff0ad…`; `TARGET_HEADS=CHANGED` не требовался |
| `TREE` | **PASS** (`EXPECTED_DELTA`) | `TREE_RC=2`, `ok=false` — ожидаемо относительно `69111242…`; входы релиза 710/710, `added=[]`, `removed=[]`, `changed=["src/xgw/watch/panel.py","src/xgw/watch/panel_netcheck.py"]`; история `accepted`: `candidate_only=7`, `target_only=0`; цель: `candidate_only=12`, `target_only=0`; `TREE=EXPECTED_DELTA` |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2, кеша Qt, записи и инвентаря совпали до/после; оверлей из кеша Qt; гость без сети (`-nic none`, только `lo`), входной диск `readonly=on` и смонтирован `ro,noatime`; `qemu-img check` — 0 ошибок (allocated 1,11 %, fragmented 29,57 %, end offset 239 992 832) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL=MEETS`, `PYTHON_STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевой адаптер отсутствует, apt-таймеры и `unattended-upgrades` остановлены/замаскированы штатным помощником; пакеты не менялись; входы и кеш сверены до/после |
| `BOOT_HISTORY` | **CORRECTED** | в обоих прежних отчётах указан один и тот же `boot_id` `bd5dd02c-2784-4018-b69b-849426ef4a1d`, но первичный журнал R2 содержит `14e71fb1-4713-4d9e-aa2b-dd68c61fa28b`; R1 подтверждён: `bd5dd02c-2784-4018-b69b-849426ef4a1d`. Исправлено: R2 = `14e71fb1…`; совпадение в отчётах было ошибкой копирования и не доказывает повторное использование гостя. Старые прогоны не повторялись; эта VM — `e1176838-876e-45a8-88aa-269d181e561b`, он же при старте и перед выключением |
| `TARGET` | **PASS** | `tests/test_panel_state_profile.py`: **40 passed, 0 failed, 0 errors, 0 skipped** (116,45 с), RC=0; оба восстановления, HTTP-проверки и ошибки чтения нового пути, отказ при единственной плохой строке |
| `REGRESSION` | **PASS** | 410 passed, 0 failed, 0 errors, 0 skipped (428,38 с), RC=0; порядок запуска и JUnit: `test_panel.py` 264 + `test_zapret2_panel.py` 86 + `test_store.py` 22 + `test_hotpath_optimizations.py` 8 + `test_netcheck.py` 30 = 410 |
| `CONCURRENT` | **PASS** | `test_state_keeps_one_snapshot_while_writer_commits[delete]` и `[wal]` пройдены; DELETE — первая попытка коммита писателя ожидаемо получает `SQLITE_BUSY`, затем тот же commit успешен; WAL — commit завершается до конца чтения; в обоих случаях первый ответ содержит согласованные старые событие, сервер и бюджет, следующий — новые |
| `STATE` | **PASS** | RC=0, длительность ≈306,4 с по меткам последовательного журнала; 16/16 строк `STATE_PROFILE` с `ok=true`, 2 `STATE_LOCK`, 2 `STATE_RESTORE`, `CLEANUP=PASS`; `STATE_COMPARE` не строится для одного читателя (0 строк); 2 048 измеренных запросов, в том числе 512 в DELETE с писателем |
| `STATE_LOCK` | **PASS** | две строки, `combined` и `reused`, DELETE: ответы по порядку `ok, busy, ok`; `meta` 2 `ok`, 1 `busy`; `sqlite_codes={"5":1}`; `incomplete_200=1`; поля только `pin` и `budget`; отказ — запрос 2, `attempts=1`, `sqlite_code=5`, `meta_us` 2 107 161,107 (`combined`) и 2 054 990,778 (`reused`); у `reused`: `opened=2`, `hits=1`, `idle=0`, `leased=0`, `idle_peak=1`; оба `ok=true`; в нагрузку и сравнение не входят |
| `STATE_RESTORE` | **PASS** | DELETE и WAL, читатель `snapshot`: по 7/7 `true` (`denied`, `initial`, `fresh`, `closed`, `portable`, `restored`, `cleanup`); без cookie — 401 до чтения метаданных; новые значения видны после фиксации; соединения закрыты, копия переносима и читается новым экземпляром |
| `SNAPSHOT_PROFILE` | **NOT_AVAILABLE** | переносимая частная копия `state.snapshot` не предоставлена; новая копия БД не снималась, рабочий журнал и БД не затрагивались; сравнение на характерной копии не выполнялось и не подменялось синтетикой; по условию не блокирует приёмку стенда, но не даёт оснований для внедрения |
| `LINT` | **NOT_AVAILABLE** | Ruff в принятом окружении отсутствует (проверены системная команда и модуль принятого Python); пять изменённых файлов не проверялись линтером, ничего не скачивалось |
| `CLEANUP` | **PASS** | `CLEANUP=PASS` в STATE; `GUEST_CHECK_RC=0`; рабочий каталог гостя удалён (`WORKDIR_REMOVED=1`), временных каталогов `0`; `/opt/xgw`, `/etc/xgw`, `/usr/local/bin/xgw` отсутствуют; юнитов XGW `0`; процессов `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `panel_state_profile`, `panel_sqlite_profile`, `test_panel_state_profile` — по `0`; входы после фаз сверены (`INPUTS_AFTER_RC=0`); временные диски, seed, overlay и pin-каталог удалены |
| `SHUTDOWN` | **PASS** | из гостя один раз выполнен `sudo -n systemctl poweroff` (`POWEROFF_RC=0`); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ≈12,9 с (по меткам ядра); QEMU вышел через ≈13 с после запроса; принятый qcow2, кеш Qt и входы после выключения сверены |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные операции — только внутри гостя (штатная подготовка офлайн-окружения и однократный `systemctl poweroff`) |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (процесс работал с `nice=0`); `renice`/`chrt` не применялись |
| `HOST_RELOAD` | **SKIPPED** | команды systemd, обращения к рабочим файлам, панели, трафику, резервной копии отката и журналу рабочей БД на хосте не выполнялись; новая копия БД не снималась |
| `APPLY` | **SKIPPED** | установка, слияние, выпуск, пересборка архива и изменение панели не выполнялись; принятый архив `12868960…` не подменялся |

## Проверка поставки, окружение и граница

`PIN=PASS`: карточка и бандл лежат в коммите ТЗ `287d69da…`; отчёт R2
`e4b3c7d6…` — предок ТЗ; бандл R1 сверен по SHA-256 `7e38b3ea…`, отчёт R2 —
`baeced65…`; профиль `00897022…` — предок. Бандл `a7ebd317…` прошёл
`git bundle verify` и `list-heads`; `FETCH_HEAD` и `candidate^` совпали с
кандидатом и родителем `f1673499…`. `candidate.tar` (`0bd64dc0…`) содержит
ровно пять заявленных изменённых файлов. `TREE.json` дал ожидаемые `ok=false` и
`TREE_RC=2`: по входам релиза 710/710, изменены только `panel.py` и
`panel_netcheck.py`; история принятого архива — `candidate_only=7`, цель —
`candidate_only=12`; `TREE=EXPECTED_DELTA`.

Образ `b87f0ac5…`, кеш Qt (`5a11364a…`, `dae37c41…`, `cac36309…`) и вход
сверялись до и после; оверлей создан из кеша Qt. Гость загружен с `-nic none`
(единственный интерфейс `lo`), входной диск — `readonly=on` и `ro,noatime`,
`XGW_INPUT_DIR` и `TEST_PY` заданы из принятого окружения. Подготовка
`--prepare-offline-guest` дала `KERNEL_CVE/USN=MEETS`, `PYTHON_*=MEETS`,
`SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`, `OFFLINE_GUEST=PASS`; сетевых
адаптеров нет, обновления остановлены. Принятый архив и рабочие файлы хоста не
затрагивались; новая копия БД не снималась.

**`BOOT_HISTORY=CORRECTED`.** В опубликованных R1 и R2 указан один и тот же
`boot_id` `bd5dd02c-2784-4018-b69b-849426ef4a1d`. По сохранённым первичным
журналам: R1 (`db14b515…`) действительно стартовал с `bd5dd02c…`, а R2
(`e9cfc925…`) — с `14e71fb1-4713-4d9e-aa2b-dd68c61fa28b`; в отчёт R2 значение
R1 было перенесено ошибочно. Исправленные данные: R1 — `bd5dd02c…`, R2 —
`14e71fb1…`. Сходство в прежних отчётах не доказывает повторное использование
гостя; старые прогоны не повторялись. Текущая VM стартовала с
`e1176838-876e-45a8-88aa-269d181e561b` (подтверждено при старте и перед
выключением, `BOOT_ID_SAME=1`); SHA-256 нового последовательного журнала
`f108b6bf…`.

## `TARGET`, `REGRESSION` и `CONCURRENT`

`TARGET` — **40 passed** за 116,45 с, RC=0, JUnit 40/0/0/0:
`test_warm_backup_fresh_read_and_stopped_restore` (DELETE/WAL × `reused`/`snapshot`,
4 случая), `test_full_http_excludes_warmup_and_keeps_reader_accounting` (3),
`test_http_200_does_not_hide_unavailable_metadata` (`busy`/не-BUSY × `combined`/`snapshot`,
4), `test_exclusive_lock_affects_only_metadata_then_recovers` (2),
`test_failed_read_does_not_shift_warmup_boundary` (2),
`test_concurrent_reads_attribute_failure_to_its_own_request` (1),
`test_content_and_statement_failures_are_distinct_from_sqlite_errors` (5),
`test_incomplete_dashboard_fails_even_with_valid_json` (5),
`test_snapshot_must_be_standalone_on_read_only_disk` (3),
`test_snapshot_changes_only_the_copy_and_does_not_serve_prior_values` (1),
`test_pair_profile_retains_sql_counts_and_timings` (1),
`test_snapshot_profile_keeps_all_batches_and_rejects_one_failure` (2),
`test_comparison_requires_both_metrics_in_both_orders` (7). Покрыты оба
восстановления, HTTP-путь и ошибки чтения нового пути, а также отказ профиля
при единственной плохой строке.

`REGRESSION` — **410 passed** за 428,38 с, RC=0, JUnit 410/0/0/0; по файлам
ровно 264 + 86 + 22 + 8 + 30, без пропусков и ошибок. `CONCURRENT`:
`test_state_keeps_one_snapshot_while_writer_commits[delete]` и `[wal]` пройдены.
В DELETE писатель держит незавершённый коммит, первая попытка коммита
завершается ожидаемым `SQLITE_BUSY`, затем тот же commit после освобождения
снимка успешен; в WAL запись завершается до конца чтения. В обоих случаях
первый ответ содержит согласованные старые событие, сервер и бюджет, следующий
— новые; поля `events_read_failed`/`read_failed` отсутствуют. Отказ при
открытии БД проверен `test_state_does_not_reopen_or_replay_metadata_when_snapshot_fails`:
при `busy` на открытии общего снимка `pin` и `probe_budget` отсутствуют,
выставлены `events_read_failed` и `netcheck.read_failed`, второго соединения и
повтора метаданных нет; следующий запрос восстанавливается. В этом сценарии
фиксируются только поля событий и диагностики; код SQLite без доказательств не
приписывается. Кроме того,
`test_state_reads_pin_and_probe_budget_once_per_request` подтверждает один
`SELECT` пары в транзакции и отсутствие второго соединения,
`test_state_keeps_missing_meta_distinct_from_a_sqlite_failure` различает
отсутствие метаданных и сбой SQLite, а
`test_state_validates_both_meta_fields_independently[pin]` и
`[zapret2_probe_budget]` — независимую проверку полей.

## `STATE`: нагрузка и доказательная привязка

`STATE` — RC=0, `CLEANUP=PASS`; 16 строк `STATE_PROFILE` (DELETE/WAL × писатель
да/нет × batch 1–4) с читателем `snapshot`, 2 `STATE_LOCK` (только прежние
`combined` и `reused`) и 2 `STATE_RESTORE`. `STATE_COMPARE` не строится: для
одного читателя сравнение порядка не определено. В каждом замере 6 клиентов,
4 прогрева и 128 измеренных запросов; всего **2 048** измеренных запросов, в том
числе **512** в DELETE с писателем.

Во всех 16 строках: `ok=true`, `outcomes.ok=128`, остальные исходы
(`busy`, `sqlite_error`, `mismatch`, `http_error`) — `0`, `warmup_failures=0`,
`meta_reads=128`, `meta_busy=meta_errors=0`, `fd_delta_after_stop=0`,
`writer_busy=0`, `reuse_stats` отсутствует. В каждом `warmup_evidence` (4
запроса) и `evidence` (128 запросов) сумма пяти `meta` равна `requests`,
`meta.ok=requests`, `failures=[]`, `fields={}`, `sqlite_codes={}`,
`incomplete_200=0`. У писателя число коммитов больше одного (56–110 в DELETE/WAL
с писателем), без писателя — `0`. В таблице — значения в микросекундах
(`http_ok` включает получение и разбор полного тела; для `snapshot`
`meta_latency` включает только запрос, без открытия общего соединения).

| Журнал | Писатель | Batch | `http_ok` медиана / p95 | `meta_latency` медиана / p95 | Коммиты | p95 писателя | Итог |
| --- | --- | --- | --- | --- | --- | --- | --- |
| delete | нет | 1 | 909 115,037 / 1 262 548,276 | 61,565 / 81 930,446 | 0 | — | ok |
| delete | нет | 2 | 869 285,686 / 1 363 707,259 | 62,416 / 34 847,498 | 0 | — | ok |
| delete | нет | 3 | 832 151,068 / 1 251 258,487 | 65,710 / 63 310,731 | 0 | — | ok |
| delete | нет | 4 | 518 474,346 / 981 168,861 | 70,734 / 31 646,923 | 0 | — | ok |
| delete | да | 1 | 650 195,358 / 1 149 101,555 | 61,097 / 40 908,664 | 59 | 431 201,956 | ok |
| delete | да | 2 | 570 250,720 / 944 758,782 | 59,681 / 54 829,621 | 56 | 360 914,883 | ok |
| delete | да | 3 | 646 706,245 / 1 086 503,761 | 61,712 / 21 301,121 | 64 | 410 280,187 | ok |
| delete | да | 4 | 727 215,334 / 1 224 721,550 | 61,208 / 30 693,320 | 70 | 362 307,974 | ok |
| wal | нет | 1 | 793 951,519 / 1 198 884,551 | 59,853 / 16 640,901 | 0 | — | ok |
| wal | нет | 2 | 773 915,281 / 1 122 416,541 | 60,785 / 35 227,326 | 0 | — | ok |
| wal | нет | 3 | 554 964,843 / 971 690,144 | 61,531 / 57 386,431 | 0 | — | ok |
| wal | нет | 4 | 725 943,725 / 1 156 575,704 | 62,944 / 80 332,865 | 0 | — | ok |
| wal | да | 1 | 701 229,701 / 1 055 788,358 | 60,000 / 55 241,982 | 107 | 207 822,780 | ok |
| wal | да | 2 | 826 999,348 / 1 199 502,736 | 64,388 / 64 301,399 | 105 | 231 046,821 | ok |
| wal | да | 3 | 731 621,034 / 1 169 636,699 | 59,566 / 37 206,472 | 99 | 304 164,288 | ok |
| wal | да | 4 | 885 765,712 / 1 214 441,483 | 68,189 / 46 550,942 | 110 | 306 500,481 | ok |

**DELETE с писателем отдельно.** Все четыре серии `ok=true`: `http_ok` медианы
570 250,720–727 215,334 мкс, p95 944 758,782–1 224 721,550 мкс; `meta_latency`
медианы 59,681–61,712 мкс, p95 21 301,121–54 829,621 мкс; коммиты 56–70,
p95 писателя 360 914,883–431 201,956 мкс; `busy=0`, `incomplete_200=0`,
`meta_reads=128`. В R2 в этой же комбинации был один `busy` (код 5) и
`127 ok + 1 busy`; в новом коде при прежней нагрузке таких исходов нет.
Значение `meta_latency` здесь измеряет только запрос внутри общего снимка и
напрямую несравнимо с `combined` R2, где метаданные читались отдельным
соединением; оценка DELETE с писателем приведена отдельно.

**`STATE_LOCK`.** Две строки для DELETE, читатели `combined` и `reused` (новый
`snapshot`-читатель в этих контролях не блокируется; сценарий с
ожидающим писателем для него проверяется в `REGRESSION`). Ответы по порядку
`ok, busy, ok`; `requests=3`, `meta` — 2 `ok`, 1 `busy`, `sqlite_error=0`;
`sqlite_codes={"5":1}`; `incomplete_200=1`; `fields={"pin":1,"budget":1}`.
Единственный отказ: запрос 2, `outcome=busy`, `meta=busy`, `attempts=1`,
`sqlite_code=5`, поля `pin`/`budget`, `meta_us` 2 107 161,107 (`combined`) и
2 054 990,778 (`reused`). У `reused` после ошибки `opened=2`, `hits=1`,
`idle=0`, `leased=0`, `idle_peak=1`; у `combined` `reuse_stats` отсутствует.
Обе строки `ok=true`; в нагрузку и сравнение они не входят.

**`STATE_RESTORE`.** DELETE и WAL, читатель `snapshot`: по 7/7 `true` —
`denied`, `initial`, `fresh`, `closed`, `portable`, `restored`, `cleanup`.
Без cookie — 401 до чтения метаданных; после фиксации новые значения видны;
дескрипторы закрыты; копия переносима (DELETE), восстановлена и читается новым
экземпляром; утечек нет.

**`SNAPSHOT_PROFILE`.** Переносимая частная копия `state.snapshot` не
предоставлена, поэтому `SNAPSHOT_PROFILE=NOT_AVAILABLE`; копия не снималась,
рабочий журнал не менялся, синтетика её не подменяет. По условию это не
блокирует приёмку стенда, но характерная копия не проверялась, и оснований для
внедрения пула нет.

## Завершение, очистка и публикация

`SHUTDOWN=PASS`: из гостя один раз выполнен `sudo -n systemctl poweroff`
(`POWEROFF_RC=0`), QEMU завершился с RC=0; `qemu-img check` — 0 ошибок,
помощник вернул `state=PASS`, `reasons=[]`, `guest_power_down=true`,
`qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0. `POWEROFF_REQUEST`
в 08:57:53Z, `reboot: Power down` через ≈12,9 с, QEMU вышел в 08:58:06Z.
Принятый qcow2, кеш Qt и вход сверены после выключения; журнал VM сохранён
(`f108b6bf…`).

`CLEANUP=PASS`: рабочий каталог гостя удалён (`WORKDIR_REMOVED=1`), временных
каталогов `0`; `/opt/xgw`, `/etc/xgw`, `/usr/local/bin/xgw` отсутствуют; юнитов
XGW `0`; процессов `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`,
`panel_state_profile`, `panel_sqlite_profile`, `test_panel_state_profile` — по
`0`; вход проверен после фаз (`INPUTS_AFTER_RC=0`). Временные диски, seed,
overlay и каталог подготовки удалены; JUnit, журнал STATE, логи и код фаз
сохранены локально.

На хосте `sudo`, `renice`/`chrt`, команды systemd, обращения к рабочему шлюзу,
панели, трафику, резервной копии и журналу рабочей БД не выполнялись
(`HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`, `HOST_RELOAD=SKIPPED`,
`APPLY=SKIPPED`); QEMU работал со штатным приоритетом (`nice=0`). Отчёт
публикуется в `docs/thinkcentre-updates` и проверяется свежим клоном по
SHA-256.

## Вывод

Кандидат `75e1cafc` устраняет прежний неполный HTTP 200 в DELETE с писателем:
чтение метаданных выполняется в общем снимке, все 16 серий `STATE` успешны
(128/128 `ok`, включая 512 запросов DELETE с писателем), `TARGET` 40/40,
`REGRESSION` 410/410, `STATE_LOCK` 2/2, `STATE_RESTORE` 7/7 в DELETE и WAL;
`PIN`, `TARGET_HEADS`, `TREE` (`EXPECTED_DELTA`), `IMAGE`, `PACKAGES`,
`OFFLINE_GUEST`, `CLEANUP`, `SHUTDOWN` — PASS. `BOOT_HISTORY=CORRECTED` (R2
фактически `14e71fb1…`, а не `bd5dd02c…`). Итог проверки — **PASS**;
`SNAPSHOT_PROFILE=NOT_AVAILABLE`, `LINT=NOT_AVAILABLE`; установка, слияние,
выпуск, пересборка архива и изменение рабочего шлюза не выполнялись, оснований
для внедрения пула нет.
