# ThinkCentre · P1 · Проверка принятой поставки перед интеграцией

Проверен кандидат `7db4d121`, добавляющий только `docs/helpers/release_integration_preflight.py`
и тест `tests/test_release_integration_preflight.py`. Сверка исходников и деревьев прошла:
710/710 входных файлов Linux-поставки совпали с принятой ревизией `b5cbbdeb`, `added/removed/changed`
пусты; `main` и `integration/proton-ui-20261211` не имеют собственных коммитов относительно
кандидата, а фактические головы веток совпали с закреплёнными. `TARGET` — 5/5.

Полный `UNIT_QT` в одноразовой Ubuntu 24.04 VM завершился с **одним отказом**:
`tests/test_daemon.py::test_home_exit_member_is_replaced_after_leak_clears` (1 failed, 5 503 passed,
96 skipped); `UNIT_SUMMARY` — `ok=false` (RC=2). Тест и код демона не менялись относительно принятой
базы `dfa17b97`; изолированные повторы на хосте (18/18 при pytest 7.4.4, 3/3 при pytest 8.4.2) и
полный `tests/test_daemon.py` на хосте прошли, поэтому отказ не воспроизведён и требует повторного
полного прогона. Гостевая сборка воспроизводима (две сборки побайтно совпали), но SHA-256 архива
отличается от принятого `ae5c6b30…` из-за дрейфа toolchain в образе; на хосте с принятым toolchain
та же поставка собралась ровно в `ae5c6b30…`.

Итог: **`PIN`**, **`TARGET_HEADS`**, **`TREE`**, **`IMAGE`**, **`PACKAGES`**, **`OFFLINE_GUEST`**,
**`TARGET`**, **`BUILD`**, **`REPRODUCIBLE`**, **`SHUTDOWN`** — **PASS**; **`UNIT_QT`** и
**`UNIT_SUMMARY`** — **FAIL** (1 отказ); **`ACCEPTED_ARCHIVE`** — **MISMATCH** (дрейф toolchain,
исходники совпали); **`APPLY=SKIPPED`**. Готовность кандидата к решению владельца **не подтверждена**
до повторного полного Unit and Qt и устранения/объяснения отказа.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-integration-preflight-2026-12-20` |
| SHA ТЗ (коммит публикации карточки) | `dbb3b68bcf2f274c35b073653441c6dc1f384866` |
| Предыдущий отчёт очереди | `a138f43869b7e864a2312d0be0ade03d0cb8f581` |
| Отчёт рабочего обновления | `733b907877a131396ee1d0bf1579486278e7dc65` |
| Принятый код Linux-поставки | `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1` |
| Принятый Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 210 773 байта, SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| `main` / `integration/proton-ui-20261211` | `71ba93b15a430460f275817ac41dc9cf373cbfef` / `032eecd6473dcaf3a8c9f004ced4ea00d466d574` — фактические головы совпали |
| Кандидат | `7db4d121930caf6df886e8250e2705625165b810` |
| Родитель и предок бандла | `1a2f0b754d1598bb4f4e324005eff4b81ee8992b` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/release-integration-preflight-20261220` — `list-heads` = кандидат |
| SHA-256 бандла | `2789fc6600ceef9b4be0c0a30f4a3c907fb8c64bdc38ef276ae8cd43e704a6f6` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `e52838986c138fe4834f9db74069e5aeeb4a3a7a7be505621978297725ae852c` — сверен на хосте и в госте |
| Изменённые файлы кандидата | ровно 2: `docs/helpers/release_integration_preflight.py`, `tests/test_release_integration_preflight.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Кеш Qt / запись / инвентарь | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` / `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` / `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` — сверены; оверлей создан от принятого кеша Qt (производного от принятого qcow2) для Toolchain Noble и Qt-окружения |
| Сохранённый принятый JUnit | `47164420039d74f321742f3aeb66ed4c42b0036168d30b2a0ed3ba72a6c9ec9d`, 5 539 случаев (5 451 passed, 88 skipped); источник — ревизия `dfa17b974bcf5385ef2be07eaf055e5df27599fb`, отчёт `ac4ac69c…`; передан read-only |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, Python 3.12.3, cc `13.3.0-6ubuntu2~24.04.2`, libc6 `2.39-0ubuntu8.13`, QEMU 8.2.2, `qemu-img` 2.12.0; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2, cc `13.3.0-6ubuntu2~24.04.1`, libc6 `2.39-0ubuntu8.9`, make 4.3, pkg-config 1.8.1, lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3 |
| UTC | 2026-12-20 02:00:00Z–05:12:00Z (3 ч 12 мин); VM 02:08:38Z–04:56:26Z (2 ч 47 мин 48 с) |
| Помощь / повторы | 0 / 0 — один прогон VM; диагностические повторы на хосте не входили в приёмку |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent`, `accepted`, `main`, `integration` доступны; отчёты `a138f438` и `733b9078` входят в историю; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `candidate^` = родитель; изменены ровно два файла; SHA-256 `candidate.tar` сверен на хосте и в госте |
| `TARGET_HEADS` | **PASS** | фактические `git ls-remote --heads` для `main` и `integration/proton-ui-20261211` совпали с закреплёнными `71ba93b1…` и `032eecd6…`; `TARGET_HEADS=MATCH` |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`: 710/710 входов, `added=[]`, `removed=[]`, `changed=[]`; расхождения истории: принятая ревизия `target_only=0`/`candidate_only=17`, `main` `0`/`2 182`, интеграционная ветка `0`/`553`; `SOURCE_MATCH=PASS` |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до и после; SHA-256 кеша Qt, записи и инвентаря совпали; `qemu-img check` оверлея — 0 ошибок (`6,36 %` allocated) |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`; зависимости сборки и Qt найдены |
| `OFFLINE_GUEST` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `OFFLINE_GUEST=PASS`; гость без сети (только `lo`), входной и базовый диски смонтированы `ro` |
| `TARGET` | **PASS (5/5)** | `tests/test_release_integration_preflight.py`: 5 passed in 7,23 с, 0 failed/errors/skipped; JUnit 5/5 |
| `UNIT_QT` | **FAIL** | `run_unit_ci.sh` RC=1; **1 failed, 5 503 passed, 96 skipped**, 0 errors; 9 779 с (2:42:59) от старта до RC; группа `unit` — **5 286 passed, 1 failed, 96 skipped** за 9 088,81 с (2:31:28); Qt-группы — все PASS |
| `UNIT_SUMMARY` | **FAIL** | RC=2, `ok=false`: `total={"passed":5503,"failure":1,"error":0,"skipped":96}`; `baseline_cases=5539`, `missing_tests=[]`, `new_skips=[]`, `added_tests` 61; все 9 обязательных регрессионных тестов прошли; покрытие: строки **44 651/50 322 = 88,73 %**, ветви **14 330/17 242 = 83,11 %** |
| `BUILD` | **PASS** | обе сборки `packaging/build_release.py` в госте завершились RC=0 (`umask 022` и `umask 077`), toolchain доступен: cc 13.3.0, make 4.3, pkg-config 1.8.1, lua 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3 |
| `REPRODUCIBLE` | **PASS** | две новые сборки побайтно совпали: 2 210 769 байт, SHA-256 `7ba7b2cf4af7a2ad6997a570585ff8305aa1b042672d525a56bd24b0a2b151f1` |
| `ACCEPTED_ARCHIVE` | **MISMATCH** | новый архив `7ba7b2cf…` (2 210 769 байт) не равен принятому `ae5c6b30…` (2 210 773 байта); отличаются только `xgw/zapret2/1.0.9/nfqws2` и `xgw/zapret2/1.0.9/bundle.json`; причина — дрейф toolchain гостевого кеша (cc `~24.04.1`, libc6 `8.9` против принятых `~24.04.2`, libc6 `8.13`). Пересборка на хосте с принятым toolchain дала ровно `ae5c6b30…` (2 210 773 байта) — `SOURCE_AND_ARCHIVE_MATCH_ON_ACCEPTED_TOOLCHAIN=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); `POWEROFF_REQUEST` в журнале 04:56:13.231Z, `reboot: Power down` 04:56:26.017Z — **~12,8 с**; QEMU RC=0; `qemu-img check` RC=0; помощник: `state=PASS`, `reason=[]`, `guest_power_down=true`, ошибок диска до/после 0/0 |
| `APPLY` | **`SKIPPED`** | рабочий шлюз не участвовал: контрольные суммы конфигурации совпали до и после, службы остались `active`, перезапусков нет; слияния и обновление шлюза не выполнялись |

## `UNIT_QT`: семь групп

| Группа | tests | passed | failed | error | skipped | Время JUnit, с |
| --- | --- | --- | --- | --- | --- | --- |
| `test_gui_poll` | 12 | 12 | 0 | 0 | 0 | 8,62 |
| `test_gui_qt` | 58 | 58 | 0 | 0 | 0 | 202,74 |
| `test_vpn_ui_dashboard` | 93 | 93 | 0 | 0 | 0 | 256,67 |
| `test_vpn_ui_map_visibility` | 1 | 1 | 0 | 0 | 0 | 6,47 |
| `test_vpn_ui_sidebar` | 44 | 44 | 0 | 0 | 0 | 18,53 |
| `test_vpn_ui_window` | 9 | 9 | 0 | 0 | 0 | 42,90 |
| `unit` | 5 383 | 5 286 | **1** | 0 | 96 | 9 086,75 |
| **Итого** | **5 600** | **5 503** | **1** | **0** | **96** | **9 622,68** |

Все шесть Qt-групп завершились RC=0; `GUI_PASS`: `test_gui_poll` 12, `test_gui_qt` 58,
`test_vpn_ui_dashboard` 93, `test_vpn_ui_map_visibility` 1, `test_vpn_ui_sidebar` 44,
`test_vpn_ui_window` 9. Покрытие: строки 44 651/50 322 = 88,73 %; ветви 14 330/17 242 = 83,11 %
(к прежнему принятому прогону: +7/+9 строк и +9/+8 ветвей).

Первый и единственный отказ: `tests/test_daemon.py::test_home_exit_member_is_replaced_after_leak_clears`,
строка 3215: после снятия ручного выбора ожидалась замена участника с домашним выходом, но
участник с домашним выходом остался в списке (`assert ... leaking not in daemon.tags("proxy")`).
В журнале теста подтверждены обнаружение LEAK и событие «сервер сам выходит в RU — меняю его на
запасной»; замена не произошла на последнем шаге. Тест и `src/xgw/daemon.py` не изменились
относительно принятой базы `dfa17b97` (`git diff` пуст). На хосте в изолированных условиях тест
прошёл 18/18 (pytest 7.4.4, разные `PYTHONHASHSEED`), 3/3 (pytest 8.4.2) и полный
`tests/test_daemon.py` прошёл; в госте отказ воспроизведён не был. Причина не подтверждена:
возможны редкая случайная последовательность пауз сканирования (`SCAN_GAP`) при высокой нагрузке
хоста или зависимость от порядка/окружения; до повторного полного `UNIT_QT` отказ остаётся
открытым.

## Сверка с прежним принятым JUnit

Сохранённый принятый JUnit (5 539 случаев: 5 451 passed, 0 failed/errors, 88 skipped) передан
read-only и сверен: `baseline_cases=5539`, `missing_tests=[]`, `new_skips=[]`, `added_tests=61`.
Текущий сводный JUnit: 5 600 случаев (5 503 passed, 1 failed, 96 skipped). Все 9 обязательных
регрессионных тестов прошли полностью (`cases == passed`). Ранее принятые успешные проверки
сохранены; 61 добавленная проверка относится к новым возможностям после `dfa17b97`, из них 8
штатно пропущены в офлайн-окружении. `UNIT_SUMMARY` вернул `ok=false` из-за единственного отказа
`unit`.

## Сборка и архив

Обе гостевые сборки из чистых каталогов (`umask 022` и `umask 077`) завершились RC=0 и дали
одинаковый архив: **2 210 769 байт**, SHA-256 `7ba7b2cf4af7a2ad6997a570585ff8305aa1b042672d525a56bd24b0a2b151f1`.
Принятый архив — **2 210 773 байта**, SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`.
Списки членов архивов совпали; различаются ровно два члена:

- `xgw/zapret2/1.0.9/nfqws2` — 242 200 байт в обоих, SHA-256 `44667454…` (принятый) против
  `5e05de8d…` (новый); отличаются встроенная строка GCC и build-id;
- `xgw/zapret2/1.0.9/bundle.json` — в новом указаны `libc6 2.39-0ubuntu8.9` и компилятор
  `cc (Ubuntu 13.3.0-6ubuntu2~24.04.1)` вместо `2.39-0ubuntu8.13` и `~24.04.2`, а также хеш
  нового `nfqws2`.

Остальные члены архива, включая все 710 входных файлов поставки, побайтно совпали. Причина
расхождения — версии toolchain в принятом кеше Qt, а не исходники: пересборка того же
`candidate.tar` на хосте с принятым toolchain (cc `~24.04.2`, libc6 `8.13`) дала ровно
`ae5c6b30…`. Статус: **`REPRODUCIBLE=PASS`**, **`SOURCE_MATCH=PASS`**,
**`ACCEPTED_ARCHIVE=MISMATCH`** (дрейф toolchain гостевого образа).

## Выключение гостя и изоляция

Гость запущен на одноразовой копии принятого кеша Qt без сетевого адаптера (только `lo`),
входной и базовый диски — только для чтения. Сеть не использовалась. После проверок отправлен
один `sudo -n systemctl poweroff`; `POWEROFF_REQUEST` в 04:56:13.231Z, `reboot: Power down` в
04:56:26.017Z; QEMU завершился с кодом 0, `qemu-img check` — без ошибок; помощник выключения —
`state=PASS`, ошибок диска до/после 0/0. Логи, JUnit, `coverage.xml`, `UNIT-SUMMARY.json`, логи
сборок и диагностические архивы сохранены локально; временные носители VM и `pin`-каталог
удалены после проверки. Рабочий шлюз не затронут — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `7db4d121` не меняет поставку: `PIN`, `TARGET_HEADS`, `TREE` (710/710, пустые
добавления/удаления/изменения), `IMAGE`, `PACKAGES`, `OFFLINE_GUEST` и `TARGET` 5/5 прошли;
исходники воспроизводимо собираются в два одинаковых архива, а на принятом toolchain — в точный
принятый архив `ae5c6b30…`. Однако полный `UNIT_QT` завершился с **одним отказом** неизменённого
теста демона (5 503 passed, 1 failed, 96 skipped), `UNIT_SUMMARY` — `ok=false`; отказ локально не
воспроизведён, но остаётся открытым. Гостевой архив отличается от принятого только `nfqws2` и
`bundle.json` из-за дрейфа toolchain. Поэтому готовность кандидата к решению владельца **не
подтверждена**: нужны повторный полный `UNIT_QT` (желательно с подтверждением отсутствия флака) и
сборка на принятом toolchain (либо явное решение владельца о допустимости дрейфа toolchain).
Рабочий шлюз не изменялся — **`APPLY=SKIPPED`**.
