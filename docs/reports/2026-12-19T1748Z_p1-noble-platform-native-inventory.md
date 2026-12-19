# ThinkCentre · P1 · Сводная приёмка 24 пропусков Unit and Qt: nftables, worker и qcow2

В полной приёмке 15:43 UTC прошли 5 451 проверка, 88 были штатно пропущены; приёмка
17:15 UTC закрыла 43 из этих 88 сценариев. Настоящий блок закрывает ещё 24 пропуска:
15 проверок nftables, 4 проверки владельца и режима файла обработчика и 5 проверок кеша
qcow2. Кандидат `ca11853e` добавляет помощник `docs/helpers/noble_platform_inventory.py`
и обобщает `docs/helpers/noble_xray_inventory.py` на произвольные группы; контракты
`tests/test_noble_xray_inventory.py` расширены второй группой селекторов. Поставляемые
файлы равны принятой ревизии `a8046707` и Linux-архиву `c85d1aa9…`; помощники кеша равны
ревизии `af0aa32c`; `native_nft_preflight_vm.py`, `tests/test_nft.py`,
`tests/test_desync_worker.py` и `tests/test_noble_browser_image.py` не изменены
относительно родителя.

На хосте **QCOW 5/5** (3,62 с, RC=0). В изолированном госте без сети, загруженном из
дочерней копии кеша Qt, **TARGET 14/14** (3,55 с), **NFT_WORKER 19/19** (14,62 с:
nftables 15 — 9 + 5 + 1, владелец и режим обработчика 4), `RULESET=PASS`,
`NATIVE_CONTRACTS=PASS cases=19 nft=15 worker_preflight=4`, `CLEANUP=PASS`, и
**INVENTORY 24/24** (`ok=true`, `expected=24`, `passed=24`; группы `NFT_WORKER` 19 и
`QCOW` 5; `missing`, `unexpected`, `not_previously_skipped`, `not_passed`, `duplicates`
пусты). Прежний JUnit `47164420…` подтверждён: 5 539 случаев, 5 451 успешная проверка,
0 падений/ошибок, 88 штатных пропусков; все 24 выбранных случая ранее были пропущены и
теперь прошли. После этого блока из 88 штатных пропусков остаются 21.

Подготовка nftables не потребовалась: `nft` уже присутствует в кеше (`nftables
1.0.9-1ubuntu0.2`, `nftables v1.0.9 (Old Doc Yak #3)`). Контрольная подготовительная
загрузка с временной сетью подтвердила, что `apt-get install` ничего не устанавливает и не
обновляет (`0 newly installed, 0 to remove`), добавленных/изменённых пакетов нет,
инвентарь до и после совпал с принятым (`cac36309…`), Python-окружение неизменно
(Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2);
`CACHE_ENVIRONMENT=PASS`, `ENVIRONMENT=PASS`. Оба гостя выключены штатно; кеш Qt, принятый
образ, Linux-архив и входы не изменились; установленных файлов XGW и оставшихся процессов
или фикстур нет. `PIN`, `QCOW`, `TARGET`, `NFT_WORKER`, `RULESET`, `INVENTORY`,
`ENVIRONMENT`, `CLEANUP`, `SHUTDOWN` — **PASS**; рабочий шлюз не менялся —
**`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-noble-platform-native-inventory-2026-12-19-ca11853e` |
| SHA ТЗ (коммит публикации карточки) | `5a0a45ddcfe9fb47e270d204bc61c3d2c64ca225` |
| Предыдущий отчёт очереди | `eea2448ab81e9e8319078036644fc7197503a34f` — `2026-12-19T1715Z_p1-noble-xray-native-inventory.md`, входит в ТЗ |
| Кандидат | `ca11853eb621f70fa511243af2be15e08df8701c` |
| Родитель и предок бандла | `96b670515bd7ed004879da2b9532ba8194a10a50` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/noble-platform-native-inventory-20261219` — `list-heads` = кандидат |
| SHA-256 бандла | `a0bc290c3397abecf42f2eddc6ab157dd67ed5cf703fb1fcea5a4991d2e28f34` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `0138afc9c31a8f980109a33f059cdf242cd377ea43f9621a23437619c44dfc2c`; изменены 3 файла: `docs/helpers/noble_platform_inventory.py`, `docs/helpers/noble_xray_inventory.py`, `tests/test_noble_xray_inventory.py` (список — `aa67223b92bd59f4340618cbe0be72ad2ed84e3450c5c7ffb2e5fd4c8708dc38`) |
| Принятая ревизия Linux-архива | `a8046707e2c342f6b88f372a8ddee0c4e2516e44`; SHA-256 `c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3`, 2 210 722 байта; поставляемые файлы и помощники кеша равны (`git diff --exit-code`) |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен при закреплении и после выключения |
| SHA-256 кеша Qt | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253`; инвентарь `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` — сверены до и после |
| SHA-256 предыдущего полного JUnit | `47164420039d74f321742f3aeb66ed4c42b0036168d30b2a0ed3ba72a6c9ec9d` — 5 539 случаев: 5 451 успешная проверка, 0 падений, 0 ошибок, 88 штатных пропусков |
| SHA-256 `QCOW.xml` | `0897406d1f0c23baa52e29de7f4dae557fa0e3565b3aae252a09e7e0ceede924` — 5 тестов, 0 падений/ошибок/пропусков; передан в гость и сверен в `sources.sha256` |
| SHA-256 `INVENTORY.json` | `01e7a6a6082c97689c05fdc7b02a569ed82f3da9761d50e78532f41fa904d3bc` — `ok=true`, `expected=24`, `passed=24` |
| SHA-256 `sources.sha256` | `f226dd398bdff63aad41d25a74dce39ebbbaa43da8cc8d50dc27858fbc76df73` — охватывает `candidate.tar`, `unit-qt-environment.txt`, `full-unit-qt.xml`, `QCOW.xml`; сверен в госте до и после и на хосте после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, pytest 7.4.4, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2; `nftables 1.0.9-1ubuntu0.2` (`nftables v1.0.9`); `boot_id`: подготовительная загрузка `7db439da-c435-4039-88d8-8db1ef079c7a`, измерительная — `5ba42cfc-64fc-456a-a9fb-f1a5ebe30743` |

## Результаты по фазам

| Фаза | Итог | Счётчик / основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ `5a0a45dd`; `parent`, `report`, `prior`, `release` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — ровно 3 ожидаемых файла; `git diff --exit-code` по поставляемым файлам, помощникам кеша и неизменённым `native_nft_preflight_vm.py`/`tests/test_nft.py`/`tests/test_desync_worker.py`/`tests/test_noble_browser_image.py` — отличий нет; SHA-256 `candidate.tar`, кеша Qt, `full-unit-qt.xml`, `QCOW.xml` и `sources.sha256` сверены; `trial.qcow2` создан помощником из кеша (`TRIAL.json`) |
| `QCOW` | **PASS** | **5 passed** (3,62 с; JUnit 3,629 с), RC=0 на хосте — `tests/test_noble_browser_image.py` (pytest 7.4.4, `QT_QPA_PLATFORM=offscreen`): запечатывание независимого образа, два разных trial, отказы при неверном дайджесте/backing/журнале и подменённом кеше; `QCOW.xml` передан в гость |
| `TARGET` | **PASS** | **14 passed** (3,55 с; JUnit 3,557 с), RC=0 — `tests/test_noble_xray_inventory.py`: 7 сценариев отказов для двух наборов групп (Xray 43 и платформа 24) |
| `NFT_WORKER` | **PASS** | **19 passed** (14,62 с; JUnit 14,618 с), RC=0 — нативные контракты в отдельных сетевом и файловом пространствах имён: `test_real_nft_accepts_rules` 9, `test_real_nft_accepts_blocked_rules_in_one_transaction` 5, `test_quic_rules_pass_nft_check` 1 (nftables 15) и `test_preflight_validates_real_file_ownership_and_mode` 4 (владелец/режим обработчика); `RULESET=PASS`, `NATIVE_CONTRACTS=PASS cases=19 nft=15 worker_preflight=4`, `CLEANUP=PASS` |
| `RULESET` | **PASS** | `RULESET=PASS`: в отдельном сетевом пространстве имён ruleset до проверки пуст, после проверки не изменён; `CLEANUP=PASS` — root-фикстура удалена; `NATIVE_CONTRACTS=PASS cases=19 nft=15 worker_preflight=4` |
| `INVENTORY` | **PASS** | `PREVIOUS_INVENTORY=PASS` (JUnit `47164420…`, 5 539 случаев, 5 451 успешная, 88 пропусков); `docs.helpers.noble_platform_inventory verify` — RC=0, `ok=true`, `expected=24`, `passed=24`: `NFT_WORKER` 19 (`previously_skipped=19`), `QCOW` 5 (`previously_skipped=5`); все списки расхождений пусты; после блока остаются 21 из 88 пропусков |
| `ENVIRONMENT` | **PASS** | `CACHE_ENVIRONMENT=PASS`: инвентарь до тестов совпал с принятым `unit-qt-environment.txt` (`cac36309…`); после тестов `cmp` также совпал (`ENVIRONMENT=PASS`); `noble_vm_baseline.sh` — `PACKAGES=PASS` (`KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`); пакеты и venv не менялись. Контрольная подготовительная загрузка: `nftables` уже установлен (`0 newly installed, 0 to remove`), добавленных/изменённых пакетов нет, Python-окружение неизменно, QEMU RC=0, выключение штатное (~10,1 с) |
| `CLEANUP` | **PASS** | `LEFTOVER_PROCESSES=0`; `LEFTOVER_RUN_FIXTURE=0`; установленных файлов XGW нет; `RULESET=PASS`; `NATIVE_CLEANUP=PASS`; `CLEANUP=PASS`; все JUnit (`TARGET`, `NFT_WORKER`, `QCOW`) и логи сохранены |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` `trial.qcow2` — 0 ошибок (1,02 % allocated, 7,15 % fragmented); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ~7,6 с; от запуска QEMU до выхода ~2 мин 04 с; проверка в госте `CHECK_SECONDS=55` |
| `APPLY` | **`SKIPPED`** | рабочий шлюз не затрагивался; установка/сборка/перезапуск на нём не выполнялись; изменений служб и файлов шлюза нет |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Группы и фактические счётчики

| Группа | Случаев | passed | failed | error | skipped | RC | Длительность (JUnit), с |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `TARGET` | 14 | 14 | 0 | 0 | 0 | 0 | 3,557 (pytest 3,55) |
| `NFT_WORKER` | 19 | 19 | 0 | 0 | 0 | 0 | 14,618 (pytest 14,62) |
| `QCOW` (хост) | 5 | 5 | 0 | 0 | 0 | 0 | 3,629 (pytest 3,62) |
| **Итого выполнено** | **38** | **38** | **0** | **0** | **0** | **0** | — |

Состав `NFT_WORKER` (19): nftables 15 (`test_real_nft_accepts_rules` — 9,
`test_real_nft_accepts_blocked_rules_in_one_transaction` — 5,
`test_quic_rules_pass_nft_check` — 1) и проверки владельца/режима файла обработчика 4
(`test_preflight_validates_real_file_ownership_and_mode`). Нативные проверки запускались
через `unshare --net --mount --propagation private` и root-фикстуру; `RULESET=PASS`
подтверждает пустой исходный и неизменный итоговый ruleset, `CLEANUP=PASS` — удаление
root-фикстуры.

Сверка с прежним JUnit (`47164420…`): ожидалось 24 ранее пропущенных случая
(`NFT_WORKER` 19 + `QCOW` 5), все 24 прошли; `previously_skipped` по группам 19 и 5;
`missing=[]`, `unexpected=[]`, `not_previously_skipped=[]`, `not_passed=[]`,
`duplicates=[]`. Идентификаторов несовпавших тестов и причин нет.

## Изоляция, сохранность и рабочий шлюз

Гость загружен из дочерней копии запечатанного кеша Qt без сетевого адаптера (`-nic none`,
только `lo`); входы (`candidate.tar`, `unit-qt-environment.txt`, `full-unit-qt.xml`,
`QCOW.xml`, `sources.sha256`) подключены отдельным диском с `readonly=on` и смонтированы
`ro` (`INPUTS_OPTIONS=ro,relatime`); SHA-256 входов сверены в госте до и после и на хосте
после выключения (`sources.sha256` — `f226dd39…`, OK). Кеш Qt (`unit-qt-base.qcow2`
`5a11364a…`, запись `dae37c41…`, инвентарь `cac36309…`) и принятый образ `b87f0ac5…`
не изменились; Linux-архив `c85d1aa9…` не менялся; `qemu-img check` `trial.qcow2` —
0 ошибок. Временные и исходные образы сохранены в ожидаемом состоянии; `trial.qcow2`,
обменные диски, seed и каталог закрепления удалены; кеш Qt оставлен локально.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `ca11853e` распространяет проверку ранее пропущенных сценариев на nftables,
владельца/режим файла обработчика и кеш qcow2: `TARGET` 14/14, `QCOW` 5/5 (хост, RC=0),
`NFT_WORKER` 19/19 на настоящем `nftables 1.0.9-1ubuntu0.2` (`RULESET=PASS`,
`NATIVE_CONTRACTS=PASS cases=19 nft=15 worker_preflight=4`, `CLEANUP=PASS`), `INVENTORY`
`ok=true` (`expected=24`, `passed=24`, все списки расхождений пусты). Прежний JUnit
`47164420…` (5 451 успешная проверка, 88 пропусков) подтверждает, что все 24 случая ранее
были пропущены и теперь прошли; после блока остаются 21 из 88 пропусков. Подготовка
nftables не потребовалась — пакет уже в кеше; инвентарь и Python-окружение не менялись
(`CACHE_ENVIRONMENT=PASS`, `ENVIRONMENT=PASS`). Оба гостя выключены штатно, кеш, принятый
образ, архив и входы не изменились, установленных файлов XGW и оставшихся процессов нет;
рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
