# ThinkCentre · P2 · Состав манифеста Unit и Qt по именам и контрольным суммам

**Итог — PASS.** Кандидат `d2db74a3` прошёл `TARGET` **35/35**; на сохранённых
XML и закреплённом 20-строчном манифесте `6af80771…` помощник подтвердил
ожидаемый состав: `LEGACY` — RC=0, 20 записей без `inventory` (условие 22 из
старого ТЗ не выполнено, прежний FAIL остаётся в истории); `INVENTORY` — RC=0,
`groups=7`, `focus=11`, `expected=20`, `missing=0`, `unexpected=0`,
`changed=0`; `RENAMED` — ожидаемый RC=2, `issues=[manifest_inventory]`,
`missing=1`, `unexpected=1`, `changed=0`; `SWAPPED` — ожидаемый RC=2,
`changed=2`, `missing=0`, `unexpected=0`; `XML_AUDIT` — RC=0,
`XML_AUDIT=PASS GROUPS=7 FOCUS=11 TOTALS=2 ENTRIES=20`. `PIN`, `TREE`,
`TARGET_HEADS`, `IMAGE`, `PACKAGES`, `OFFLINE_GUEST`, `ENVIRONMENT`,
`CLEANUP`, `SHUTDOWN` — PASS. `HOST_SUDO`, `PRIORITY_CHANGE`,
`UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`, `APPLY` — `SKIPPED`; новый
манифест не создавался, старые XML, отчёты и часы не менялись; полный Unit и
Qt, маршруты, сборка и откат не повторялись. `SYSTEMD_RELOAD_PENDING` остаётся
за владельцем; успешная проверка не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-ci-xml-inventory-2026-12-22-d2db74a3` |
| SHA ТЗ | `23af35f793578f92329451ee2a5b6ed9a4f73747` |
| Кандидат | `d2db74a3632f36186e60ca1e5b628845efbd5bf8` |
| Родитель | `f2cd28b8d1b6860f40aec74de02465c0ec106502` |
| Предыдущий отчёт и ТЗ | `f31370efc9797c9193526810ddbb8c432b05de45` (MD `ca36f7027bbf4933dab78c2d2fb0f3dca4cbd5bd07ff4439261dcca7051dbb47`, JSON `8c82736e1a16f29954cdc8d0cb61c104f8be48ccedba0944ce205bc6e373ad3f`) и `6a4b64ed50c756d11f0386ab6fb5164739e4ae56` |
| Отчёт CI с 11 контрольными суммами | `472bd52cb3e2abd886a2c586e5838f4af1b1f5e2` (MD `6851039a984cae1c679726e63be6a37324ae7472095d604a0de7ea7d7095841f`), ТЗ `c24d0ac56a900366bc3345185988d04767100e1e` |
| Ветка и SHA-256 бандла | `refs/heads/codex/ci-xml-inventory-20261222`; `fdc2ecf99b91657d27da6b8baf39c71554e78611b71a7470a56df9f52e6e6b0f` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `623c908f90c22ef5a96bee6e8a9dea40c9fe4e4d72324511588873f7bfd0aef5`; изменены 2 файла: `docs/helpers/release_ci_evidence.py` `c216eb00…`, `tests/test_release_ci_evidence.py` `7f02e5db…`; `tests/run_unit_ci.sh` и `docs/helpers/release_ci_summary.py` не менялись |
| SHA-256 `sources.sha256` | `97ebca77860584721b4f5ea84cc4edec76c785b37770add436697f3fbade2114` |
| Исходный `unit-qt/junit.xml` | `1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b` |
| Исходный `unit-qt/coverage.xml` | `cbc374c79f3d04ab54ca6d757abee935a10bfc38bd19ea65acd7badd7a32ac31` |
| Исходный `JUNIT.sha256` | `6af80771d11a8fc9ee7bcec66c8327befae5e67eacdf505dac514786f8f4caa7`, 20 записей |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| TARGET JUnit / журнал | `TARGET.xml` `c0110fbe598272216b294a5f09bc1f9e0912d8f76ae2d8f208183d3fd8319cce`; `TARGET.log` `b460c74a314a8407a3f05722a5d8a7765f8ce887343f08238a3192c76f3a145a` |
| Новый последовательный журнал | `serial.log` `c1f4d5abe3f08a6aa0a8b5a610e68cfc4462199fd9861c55dedab5130adf9469` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM | 01:54:19–01:55:22Z (1 мин 03 с; старт гостя 01:54:47Z); `POWEROFF_REQUEST` 01:55:06Z, QEMU вышел 01:55:22Z |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | SHA ТЗ, `task^` = `f31370ef…`, `report^` = `2307bad5…`, `report^^` = `6a4b64ed…`, `report^^^` = `472bd52c…`, `parent^` = `28b7e78f…`; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат; изменены 2 файла; `run_unit_ci.sh` и `release_ci_summary.py` не менялись; `prior.md`/`prior.json`, `ci.md`, `candidate.tar`, `unit-qt/{junit,coverage}.xml`, `JUNIT.sha256`, `unit-qt-environment.txt`, `sources.sha256`, образ и кеш сверены; оверлей создан из Qt-кеша |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`; `release_inputs` 710/710, `added/removed/changed=[]`; от `2c511d82` — `candidate_only=3`, `target_only=0`; от `30bff0ad` — `candidate_only=28`, `target_only=0` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` — обе `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш сверены до/после; гость с `-nic none` (только `lo`), вход `readonly=on` и `ro,noatime`; `qemu-img check` — 0 ошибок (0,44 % allocated, 15,41 % fragmented, end offset 95 485 952) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевого адаптера в госте нет |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt` (сравнение в блоке B прошло) |
| `TARGET` | **PASS** | **35/35 passed** за 2,24 с, 0 failed/errors/skipped, RC=0; `tests/test_release_ci_evidence.py`, включая 12 новых проверок; JUnit 35/0/0/0 |
| `LEGACY` | **PASS** | RC=0, `ok=true`, `issues=[]`, `manifest_entries=20`, поля `inventory` нет; две суммы совпали, итоги 5 748/96/0/0; условие «22 записи» из старого ТЗ не выполнено — прежний FAIL сохранён в истории (`LEGACY.json` `9c6234c4…`) |
| `INVENTORY` | **PASS** | RC=0, `ok=true`, `issues=[]`, `manifest_entries=20`, `inventory={"groups":7,"focus":11,"expected":20,"missing":0,"unexpected":0,"changed":0}`; суммы Junit/coverage совпали (`INVENTORY.json` `4fa6ab23…`) |
| `RENAMED` | **PASS (ожидаемый отказ)** | RC=2, `ok=false`, `issues=["manifest_inventory"]`, `manifest_entries=20`, `inventory={"groups":7,"focus":11,"expected":20,"missing":1,"unexpected":1,"changed":0}`; вместо `PROBE` передан `OTHER` (`RENAMED.json` `9248445f…`) |
| `SWAPPED` | **PASS (ожидаемый отказ)** | RC=2, `ok=false`, `issues=["manifest_inventory"]`, `manifest_entries=20`, `inventory={"groups":7,"focus":11,"expected":20,"missing":0,"unexpected":0,"changed":2}`; суммы `PROBE` и `CARRIER` переставлены в аргументах (`SWAPPED.json` `6098570a…`) |
| `XML_AUDIT` | **PASS** | RC=0, `XML_AUDIT=PASS GROUPS=7 FOCUS=11 TOTALS=2 ENTRIES=20`; независимая сверка точного множества 20 имён и всех 11 пар SHA-256 из `ci.md` прошла; семь имён групп сверены со скриптом; `TARGET` 35/35; `INVENTORY_AUDIT=PASS`, `JUNIT_AUDIT=PASS` |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; процессы `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `test_release_ci_evidence`, `release_ci_evidence` — 0; `INPUTS_AFTER_RC=0`, `BOOT_ID_SAME=1`, `XGW_ABSENT=1`; `GUEST_CHECK_RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0 |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `UNIT_QT_RERUN` | **SKIPPED** | полный Unit и Qt, маршруты, сборка, установка и откат не повторялись; новые XML и манифест не создавались |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, настройкам, трафику и журналам на хосте не выполнялись |
| `APPLY` | **SKIPPED** | сборка, переустановка, перезапуск, слияние, тег и выпуск не выполнялись; успешная проверка не даёт разрешения менять рабочий шлюз |

## Состав манифеста и инвентарь

Манифест `JUNIT.sha256` (`6af80771…`) содержит ровно **20 уникальных имён**:
11 целевых JUnit (`SUMMARY`, `ROUTES`, `CARRIER`, `PROBE`, `ROLLBACK`, `TARGET`,
`WINDOW`, `SYSTEMD`, `POLL`, `GUI`, `DASHBOARD`), семь JUnit групп Unit и Qt
(`junit-unit.xml`, `junit-test_gui_poll.xml`, `junit-test_gui_qt.xml`,
`junit-test_vpn_ui_map_visibility.xml`, `junit-test_vpn_ui_sidebar.xml`,
`junit-test_vpn_ui_window.xml`, `junit-test_vpn_ui_dashboard.xml`), итоговый
`junit.xml` и `coverage.xml`. Итого 11 + 7 + 2 = 20; прежнее условие 22 было
ошибкой, теперь подтверждено независимо.

`INVENTORY` с 11 суммами из отчёта `472bd52c` дал `ok=true` и нулевые
`missing/unexpected/changed`; `RENAMED` (`PROBE` → `OTHER`) — ровно по одному
`missing` и `unexpected`; `SWAPPED` (`PROBE` ↔ `CARRIER`) — `changed=2` без
потерь и лишних имён; `LEGACY` — 20 записей и `ok=true` без поля `inventory`,
поэтому старый FAIL по условию 22 остаётся в истории, а не переписывается.
Все четыре вызова использовали один и тот же закреплённый манифест; суммы
двух XML (`junit.xml`, `coverage.xml`) во всех вызовах совпали с сохранёнными
файлами.

## Артефакты и SHA-256

| Артефакт | SHA-256 |
| --- | --- |
| `TARGET.xml` / `TARGET.log` | `c0110fbe598272216b294a5f09bc1f9e0912d8f76ae2d8f208183d3fd8319cce` / `b460c74a314a8407a3f05722a5d8a7765f8ce887343f08238a3192c76f3a145a` |
| `LEGACY.json` | `9c6234c44b59a2581cd386211f32989c27c03ce86a1845e268e886ba643c1fe6` |
| `INVENTORY.json` | `4fa6ab231fdc5163b17427a77aa14cddea271ee8e9cbcdcac4f41f8150b56fe8` |
| `RENAMED.json` / `SWAPPED.json` | `9248445f94c54c0f8b416cbdec953c56af169a622f4fe051eb5c74be96a8fc43` / `6098570aad8c6d351d6803406b388fb11478e0f2a4d6631227ecf0c013951de7` |
| `rc.log` / `JUNIT-AUDIT.log` | `777bbc7a7bc7e6426b18e9462e367a813850793559cda6b98b35a5bc71a19b57` / `ee62729102e8bb08a353cfa062b940cb99c91212d0e9b28acb42b26c88b67a7b` |
| `card-BC.log` / `cleanup.log` | `10dc5a6c3334f32b03a6504dc98a23866859c111b1593d1e31f4b8ed1c36c564` / `0487914ca3aa34f986a1fe72f3a6d9a91819546ffa9cc44f17cfae1f974b4a7a` |
| `serial.log` | `c1f4d5abe3f08a6aa0a8b5a610e68cfc4462199fd9861c55dedab5130adf9469` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `662f7eb5ee5a0cf47f0a411cdd9449aa3c4c62e0a259a9b142c29cff49d325f1` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `TREE.json` | `5e4db007d766bae19bcdd9f107f4436e5c2782f5cd8fc92e7fa68e0a3df68c29` |
| `candidate.tar` / `prior.json` / `ci.md` | `623c908f…` / `8c82736e…` / `6851039a…` |
| бандл / `JUNIT.sha256` | `fdc2ecf9…` / `6af80771…` |
| `unit-qt/junit.xml` / `unit-qt/coverage.xml` | `1d7ad319…` / `cbc374c7…badd7a32ac31` |

## Изоляция, сохранность и выключение

Гость запущен с `-nic none` (только `lo`), входной диск — `readonly=on` и
`ro,noatime`; внешних запросов не было. Входные суммы сверены после
(`INPUTS_AFTER_RC=0`); принятый qcow2, Qt-кеш, исходные XML, манифест,
`prior.json` и `ci.md` не изменились; `boot_id` до/после совпал (значение не
публикуется). Временный рабочий каталог, диски, seed, оверлей и pin-каталог
удалены; процессов и временных каталогов нет; XGW не установлен. JUnit, JSON
помощника, журналы и исходные материалы сохранены локально. На хосте `sudo`,
`renice`/`chrt`, команды systemd и обращения к рабочему шлюзу не выполнялись.
Журналы, XML, манифест и локальные пути в отчёт не включены; имена файлов
манифеста перечислены только как типы. Прежнее время завершения остаётся
неизвестным (`PRIOR_FINISH=UNKNOWN`), старые отчёты не правились.

## Вывод

**Итог — PASS.** `TARGET` 35/35; `LEGACY` RC=0 (20 записей, без `inventory`);
`INVENTORY` RC=0 (`groups=7`, `focus=11`, `expected=20`, нулевые
`missing/unexpected/changed`); `RENAMED` и `SWAPPED` — ожидаемые RC=2
(`missing=1/unexpected=1` и `changed=2`); `XML_AUDIT` RC=0 —
`XML_AUDIT=PASS GROUPS=7 FOCUS=11 TOTALS=2 ENTRIES=20`. Состав манифеста —
20 уникальных имён (11 целевых + 7 групп + итоговый JUnit + coverage),
условие 22 было ошибкой старого ТЗ и сохранено в истории как FAIL.
`PIN`, `TREE`, `IMAGE`, `CLEANUP`, `SHUTDOWN` — PASS; `HOST_SUDO`,
`PRIORITY_CHANGE`, `UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`, `APPLY` —
SKIPPED; `SYSTEMD_RELOAD_PENDING` остаётся за владельцем.
