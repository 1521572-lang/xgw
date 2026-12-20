# ThinkCentre · P1 · Повторная проверка поставки перед интеграцией (R2)

Повторная приёмочная проверка кандидата `2ecf02f5`, который относительно родителя `89a11751`
меняет только `tests/test_daemon.py`: тест
`test_home_exit_member_is_replaced_after_leak_clears` теперь ждёт применения фоновой сборки
(`daemon.refresh_wait = None` и проверка состава после `tick`). Сверка исходников и деревьев
подтвердила неизменность 710 входных файлов Linux-поставки и отсутствие собственных коммитов у
`main` и `integration/proton-ui-20261211`; `TARGET` — 5/5.

Полный `UNIT_QT` в одноразовой Ubuntu 24.04 VM на закреплённом кеше Qt прошёл **без отказов**:
**5 504 passed, 0 failed, 0 errors, 96 skipped**; все семь групп CI завершились RC=0;
`UNIT_SUMMARY` — `ok=true`, `missing_tests=[]`, `new_skips=[]`. Десять повторов
`ROTATION_FOCUS` (seed 0–9) — 10/10, полный `tests/test_daemon.py` — 236/236. Две сборки на
принятом тулчейне (cc `13.3.0-6ubuntu2~24.04.2`, libc6 `2.39-0ubuntu8.13`) побайтно совпали между
собой и с принятым Linux-архивом `ae5c6b30…` (2 210 773 байта).

Итог R2 — **`PASS`**: `PIN`, `TARGET_HEADS`, `TREE`, `IMAGE`, `PACKAGES`, `OFFLINE_GUEST`,
`TARGET`, `ROTATION_FOCUS`, `DAEMON`, `UNIT_QT`, `UNIT_SUMMARY`, `BUILD`, `REPRODUCIBLE`,
`ACCEPTED_ARCHIVE`, `SHUTDOWN`; **`APPLY=SKIPPED`**. Первый прогон и его результаты сохранены в
отчёте отдельно; кандидат готов к отдельному решению владельца об интеграции, слияние и обновление
шлюза не выполнялись.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-integration-preflight-r2-2026-12-20` |
| Отчёт первого прогона | `f183cf8deadc73a6c3f37ba4c1b0d1fce400568e` |
| SHA ТЗ R2 (коммит публикации карточки) | `e5c1ff61a6e9f631104a7d9a42502f9f61377511` |
| Исходное ТЗ первой приёмки | `dbb3b68bcf2f274c35b073653441c6dc1f384866` |
| Кандидат R2 | `2ecf02f594cc5dfc3e2a24b377324ab8badc6869` |
| Родитель и предок бандла R2 | `89a1175148f4e53b955100e8fab9892165613932` — совпал (`candidate^`); изменён только `tests/test_daemon.py` |
| Предыдущие кандидат/родитель | `7db4d121930caf6df886e8250e2705625165b810` / `1a2f0b754d1598bb4f4e324005eff4b81ee8992b` (первый прогон) |
| Ветка бандла | `refs/heads/codex/release-integration-preflight-r2-20261220` — `list-heads` = кандидат |
| SHA-256 бандла | `42c0418e9e2e2eb0496fbe730c18c6d7aa31ea0d4d4a57b9ccb3e9af15f234c4` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `bcc5e39a3338ff06476a6d43112feeb92df01a82b448071033e3268462992327` — 51 118 080 байт; сверен на хосте, в среде сборки и в госте |
| Отчёт рабочего обновления | `733b907877a131396ee1d0bf1579486278e7dc65` |
| Принятый код Linux-поставки | `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1` |
| Принятый Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 210 773 байта, SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| `main` / `integration/proton-ui-20261211` | `71ba93b15a430460f275817ac41dc9cf373cbfef` / `032eecd6473dcaf3a8c9f004ced4ea00d466d574` — фактические головы совпали |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до и после |
| Кеш Qt / запись / инвентарь | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` / `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` / `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` — сверены до и после |
| Принятый JUnit | `47164420039d74f321742f3aeb66ed4c42b0036168d30b2a0ed3ba72a6c9ec9d`, 5 539 случаев (5 451 passed, 88 skipped), ревизия `dfa17b974bcf5385ef2be07eaf055e5df27599fb` |
| Тулчейн принятой сборки | cc `13.3.0-6ubuntu2~24.04.2`, gcc-13 `13.3.0-6ubuntu2~24.04.2`, libc6 `2.39-0ubuntu8.13`, make 4.3, pkg-config 1.8.1, lua5.4 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3 |
| Версии гостя | Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2 |
| UTC | 2026-12-20 05:22:00Z–08:35:00Z (3 ч 13 мин); VM 05:26:25Z–08:30:33Z (3 ч 04 мин 08 с) |
| Помощь / повторы | 0 / 0 — один прогон VM R2; первый прогон учтён отдельно |

## Результаты по фазам R2

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; исходное ТЗ, первый отчёт и отчёт рабочего обновления входят в историю; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `candidate^` = родитель; изменён ровно один файл; SHA-256 `candidate.tar` сверен на хосте, в сборке и в госте |
| `TARGET_HEADS` | **PASS** | фактические головы `main` и `integration/proton-ui-20261211` совпали с закреплёнными; `TARGET_HEADS=MATCH` |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`: 710/710 входов, `added=[]`, `removed=[]`, `changed=[]`; история: принятая ревизия `0/19`, `main` `0/2184`, интеграционная ветка `0/555` |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2, кеша Qt, записи и инвентаря совпали до и после; оверлей от закреплённого кеша Qt; `qemu-img check` — 0 ошибок (`6,67 %` allocated) |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS` |
| `OFFLINE_GUEST` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `OFFLINE_GUEST=PASS`; гость без сети (только `lo`), входной и базовый диски смонтированы `ro` |
| `TARGET` | **PASS (5/5)** | `tests/test_release_integration_preflight.py`: 5 passed in 7,34 с; JUnit 5/5 |
| `ROTATION_FOCUS` | **PASS (10/10)** | `ROTATION-FOCUS-0..9` (PYTHONHASHSEED 0–9), каждый 1 passed за 21,92–34,55 с, RC=0; JUnit по 1 тесту |
| `DAEMON` | **PASS (236/236)** | `tests/test_daemon.py`: 236 passed in 1 067,03 с (17:47), 0 failed/errors/skipped, RC=0 |
| `UNIT_QT` | **PASS** | `run_unit_ci.sh` RC=0; все семь групп RC=0; **5 504 passed, 0 failed, 0 errors, 96 skipped**; внешняя длительность 3:01:13 (10 873 с) от TARGET до UNIT_QT RC; группа `unit` — 5 287 passed, 96 skipped за 8 929,16 с (2:28:49) |
| `UNIT_SUMMARY` | **PASS** | RC=0, `ok=true`; `total={"passed":5504,"failure":0,"error":0,"skipped":96}`; `baseline_cases=5539`, `missing_tests=[]`, `new_skips=[]`, `added_tests=61`; все 9 обязательных регрессий прошли; покрытие: строки **44 648/50 322 = 88,72 %**, ветви **14 327/17 242 = 83,09 %** |
| `BUILD` | **PASS** | две сборки на хосте в пользовательском временном каталоге на принятом тулчейне (cc `~24.04.2`, libc6 `2.39-0ubuntu8.13`), `umask 022` и `077`, обе RC=0; версии toolchain зафиксированы в логе |
| `REPRODUCIBLE` | **PASS** | две сборки побайтно совпали: 2 210 773 байта, SHA-256 `ae5c6b30…` |
| `ACCEPTED_ARCHIVE` | **MATCH** | обе сборки совпали с принятым архивом `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`; `ACCEPTED_ARCHIVE=MATCH` |
| `SHUTDOWN` | **PASS** | одно `sudo -n systemctl poweroff` (код 0); `POWEROFF_REQUEST` 08:30:21.029Z → `reboot: Power down` 08:30:33.567Z — **~12,5 с**; QEMU RC=0; `qemu-img check` RC=0; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0 |
| `APPLY` | **`SKIPPED`** | рабочий шлюз не участвовал: контрольные суммы конфигурации до/после совпали, службы остались `active`, перезапусков нет; слияние и обновление шлюза не выполнялись |

## `UNIT_QT`: семь групп R2

| Группа | tests | passed | failed | error | skipped | Время JUnit, с |
| --- | --- | --- | --- | --- | --- | --- |
| `test_gui_poll` | 12 | 12 | 0 | 0 | 0 | 11,57 |
| `test_gui_qt` | 58 | 58 | 0 | 0 | 0 | 144,09 |
| `test_vpn_ui_dashboard` | 93 | 93 | 0 | 0 | 0 | 216,62 |
| `test_vpn_ui_map_visibility` | 1 | 1 | 0 | 0 | 0 | 3,94 |
| `test_vpn_ui_sidebar` | 44 | 44 | 0 | 0 | 0 | 18,00 |
| `test_vpn_ui_window` | 9 | 9 | 0 | 0 | 0 | 35,90 |
| `unit` | 5 383 | 5 287 | 0 | 0 | 96 | 8 927,29 |
| **Итого** | **5 600** | **5 504** | **0** | **0** | **96** | **9 357,41** |

`GUI_PASS`: 12 / 58 / 93 / 1 / 44 / 9. Покрытие: строки 44 648/50 322 = 88,72 %, ветви
14 327/17 242 = 83,09 % (к первому прогону −3 строки и −3 ветви; состав тестов тот же, различие
в пределах трассировки покрытия). `missing_tests=[]`, `new_skips=[]`; 61 добавленная проверка
относительно принятого JUnit, 9/9 обязательных регрессий прошли.

## Первый прогон и что изменилось

Первый прогон (`f183cf8d`, кандидат `7db4d121`, `tests/test_daemon.py` без изменений) завершился
**`UNIT_QT=FAIL`**: 5 503 passed, **1 failed**, 96 skipped; `UNIT_SUMMARY=FAIL` (`ok=false`, RC=2).
Единственный отказ — `test_home_exit_member_is_replaced_after_leak_clears`: после снятия ручного
выбора участник с домашним выходом остался в списке. Первый прогон также показал расхождение
гостевого архива с принятым (`7ba7b2cf…` против `ae5c6b30…`; отличались только `nfqws2` и
`bundle.json`) из-за дрейфа toolchain в кеше Qt (cc `~24.04.1`, libc6 `8.9`); на хосте с принятым
тулчейном та же поставка дала точный принятый архив.

В R2 изменён только тест: перед последним шагом ожидается применение фоновой сборки
(`daemon.refresh_wait = None`, проверка состава после `tick`). Результат: `ROTATION_FOCUS` 10/10
(включая seed, близкие к первому прогону), `DAEMON` 236/236, полный `UNIT_QT` без отказов.
Критерии LEAK, ручного выбора, удаления участника и события ротации сохранены. Оба результата
входят в отчёт; первый отказ и его причина сохранены выше.

## Сборка R2 на принятом тулчейне

Хост: cc `13.3.0-6ubuntu2~24.04.2`, gcc-13 `13.3.0-6ubuntu2~24.04.2`, libc6 `2.39-0ubuntu8.13`,
make 4.3, pkg-config 1.8.1, lua5.4 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2,
libmnl 1.0.5, libcap 2.66, zlib 1.3; `candidate.tar` sha `bcc5e39a…`, 51 118 080 байт. Обе
сборки (`umask 022` и `077`) дали **2 210 773 байта**, SHA-256
`ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`; `REPRODUCIBLE=PASS`,
`ACCEPTED_ARCHIVE=MATCH`. Пакеты хоста и кеш Qt не менялись.

## Выключение и изоляция

Гость запущен на одноразовой копии закреплённого кеша Qt без сетевого адаптера (только `lo`);
входной и базовый диски — только для чтения; сеть не использовалась. После проверок отправлен
один `sudo -n systemctl poweroff`; `POWEROFF_REQUEST` в 08:30:21.029Z, `reboot: Power down` в
08:30:33.567Z; QEMU RC=0, `qemu-img check` — без ошибок, помощник — `state=PASS`, ошибок диска
до/после 0/0. Логи, JUnit, `coverage.xml`, `UNIT-SUMMARY.json` и логи сборок сохранены локально;
временные носители VM и `pin`-каталог удалены. Рабочий шлюз не затронут — **`APPLY=SKIPPED`**.

## Вывод

R2 подтверждает готовность кандидата `2ecf02f5`: входные 710 файлов поставки совпадают с принятой
ревизией `b5cbbdeb`, `main` и интеграционная ветка не имеют собственных коммитов, `TARGET` 5/5,
`ROTATION_FOCUS` 10/10, `DAEMON` 236/236, полный `UNIT_QT` — 5 504 passed, 0 failed, 0 errors,
96 skipped, `UNIT_SUMMARY` — `ok=true` с пустыми `missing_tests`/`new_skips`; две сборки на
принятом тулчейне побайтно совпали с принятым архивом `ae5c6b30…`; выключение штатное (~12,5 с).
Первый прогон с одним отказом и дрейфом toolchain сохранён в отчёте. Итог R2 — **`PASS`**; кандидат
готов к отдельному решению владельца об интеграции. Рабочий шлюз не менялся — **`APPLY=SKIPPED`**.
