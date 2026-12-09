# ThinkCentre · P2 / R-05 · сохранение очереди при загрузочном восстановлении ядер

Кандидат `e27a218` меняет только тесты `tests/test_cores.py`: в проверке загрузочного
восстановления (`test_boot_recovers_only_its_core_without_restarting_a_service`) в очередь кладётся
запрос **другого** ядра, и после восстановления сверяются `pending_updates`, побайтовое сохранение
этого запроса и отсутствие перезапусков; в проверке штатного юнита
(`test_boot_recovery_with_restricted_systemd_unit`) для фазы `verified` оставляется запрос другого
ядра и сверяются его байты после восстановления, для `activating` — пустая очередь; во всех
четырёх случаях проверяются права `0600` файла общей блокировки `cores-state.lock` и исходы
восстановления. Приёмка выполнена в одноразовой VM с systemd: фазы `PIN`, `CORES`, `BINARY`,
`INSTALL` и изолированная служба `CORE_NATIVE`. Итог: **`PIN=PASS`**, `CORES` 112/112,
`BINARY` 25/25, `INSTALL` 138/138, `CORE_NATIVE=PASS boot_sandbox=4 xray_precheck=1`,
`CLEANUP=PASS` — первой ошибки нет; итоговый прогон **PASS**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-core-native-queue-2026-12-09-e27a2186` |
| SHA ТЗ (коммит публикации) | `727b4ef364e05da43369eeea9245984b8e8282da` |
| Кандидат | `e27a2186f149d44ccd0484392d15ed57ece5d1e4` |
| Родитель и предок бандла | `3f4c4501bcb5e218c03bab9a75e51f1f9363f975` |
| Ветка бандла | `refs/heads/test/p2-core-native-queue-20261209` |
| SHA-256 бандла | `9a1716847260e98a9dfeb23f543ae6e13ecc7a528622b9241639560bfc18fcb1` — **совпал** |
| Архивы для фазы C | Xray **26.11.9** `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82`, sing-box **1.14.7** `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` — **совпали внутри гостя** |
| Хост | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро **`7.0.0-44-generic`**, QEMU 8.2.2 с KVM |
| VM | Ubuntu 24.04.5 LTS (cloud image), ядро **`6.8.0-147-generic`**, systemd **255 (255.4-1ubuntu8.18)**, 4 vCPU, 6 ГиБ RAM; Python **3.12.3**, pytest **8.4.2**, Node **18.19.1**; `NATIVE_PY=/opt/xgw-venv/bin/python` (доступен службе без `CAP_DAC_OVERRIDE`) |
| Время UTC | 15:58Z — 16:18Z (итоговый прогон; первый — 15:34Z–15:49Z, см. отклонения) |
| Режим | одноразовая VM (cloud-init, последовательная консоль, результаты через отдельный диск); временный префикс, фикстуры; изолированная служба `systemd-run` со штатными ограничениями `packaging/xgw-core-recover@.service` |

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | `TASK_SHA` = коммит карточки; sha256 бандла, `bundle verify` (предок `3f4c4501…`); кандидат и родитель совпали |
| `CORES` | **PASS** | 112 passed / 0 failed / 4 skipped (средовые) / 1 deselected, `RC=0`, 155,5 с |
| `BINARY` | **PASS** | 25 passed / 0 failed / 0 skipped, `RC=0`, 5,1 с |
| `INSTALL` | **PASS** | 138 passed / 0 failed / 0 skipped, `RC=0`, 857,2 с |
| `CORE_NATIVE` | **PASS** | `CORE_NATIVE=PASS boot_sandbox=4 xray_precheck=1`, `CLEANUP=PASS`, 5/5 тестов, 33,7 с |

Итого по фазам: **280** тестов (275 обычных + 5 нативной приёмки), 280 passed / 0 failed /
0 errors / 4 skipped (средовые `XGW_R05_HOST_NETNS`), 1 deselected.

## Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `fetch` по `TASK_SHA` (HTTP/1.1), `log -1 --format=%H -- <карточка>` | **PASS** |
| SHA-256 бандла, `bundle verify` (предок `3f4c4501…`) | **PASS** (`9a171684…`) |
| `fetch` из бандла, кандидат и родитель | `e27a218…` / `3f4c4501…` — **совпали** |
| `candidate^` | равен родителю `3f4c4501bcb5e218c03bab9a75e51f1f9363f975` |
| Состав кандидата (1 файл, +18/−2) | только `tests/test_cores.py`: проверки сохранения очереди и прав блокировки при загрузочном восстановлении и в штатном systemd-юните |

## CORE_NATIVE (изолированная служба systemd)

| Показатель | Значение |
| --- | --- |
| Тестов | **5** |
| passed / failed / errors / skipped | **5 / 0 / 0 / 0** |
| Длительность | 33,7 с |
| Итог | **`CORE_NATIVE=PASS boot_sandbox=4 xray_precheck=1`**, **`CLEANUP=PASS`** |

Тесты: `test_boot_recovery_with_restricted_systemd_unit[activating-xray]`,
`[activating-sing-box]`, `[verified-xray]`, `[verified-sing-box]` и
`test_xray_precheck_with_the_real_binary` — все пройдены внутри службы `systemd-run` с параметрами
штатного юнита (CapabilityBoundingSet, PrivateNetwork, PrivateTmp, NoNewPrivileges, UMask,
ProtectSystem, TimeoutStartSec; `ReadWritePaths` только на каталог состояния). Для фазы `verified`
подтверждено побайтовое сохранение заранее поставленного запроса другого ядра после восстановления,
для `activating` — отсутствие запроса; в каждом случае файл общей блокировки имеет права `0600`.
Архивы предварительно сверены по SHA-256 и распакованы в госте; версии `26.11.9` и `1.14.7`
подтверждены запуском бинарников. `CLEANUP=PASS` — временный каталог приёмки удалён.

## CORES (`pytest tests/test_cores.py`, 1 тест исключён по карточке)

| Показатель | Значение |
| --- | --- |
| Тестов | **116** (112 passed + 4 skipped) |
| passed / failed / errors / skipped | **112 / 0 / 0 / 4** |
| Длительность | 155,5 с |
| `CORES RC` | **0** |

Новые проверки пройдены: независимое восстановление одного ядра не трогает очередь другого
(`pending_updates == (other_core,)`, байты запроса сохранены, перезапусков нет). Прежние сценарии
CLI, очереди, возврата версии и восстановления — без замечаний. Пропуски: 4 средовых
(`test_boot_recovery_with_restricted_systemd_unit`, `XGW_R05_HOST_NETNS`); нативный прогон Xray
исключён командой и выполнен в фазе C.

## BINARY (`pytest tests/test_binary.py`)

| Показатель | Значение |
| --- | --- |
| Тестов | **25** |
| passed / failed / errors / skipped | **25 / 0 / 0 / 0** |
| Длительность | 5,1 с |
| `BINARY RC` | **0** |

Разбор выпусков, выбор файла, сверка закреплённого SHA-256 и сохранность комплекта — без
пропусков.

## INSTALL (`pytest tests/test_install.py`)

| Показатель | Значение |
| --- | --- |
| Тестов | **138** |
| passed / failed / errors / skipped | **138 / 0 / 0 / 0** |
| Длительность | 857,2 с |
| `INSTALL RC` | **0** |

Штатная поставка и восстановление — без пропусков (см. отклонения о лимите времени).

## Отклонения и замечания

- **Первый прогон** (15:34Z–15:49Z) завершил `PIN`, `CORES` (112 passed, 4 skipped, `RC=0`),
  `BINARY` (25 passed, `RC=0`) и `CORE_NATIVE` (`PASS`), но фаза `INSTALL` упёрлась в лимит
  карточки 600 с (`RC=124`): в этом госте `tests/test_install.py` идёт **857 с** (на хосте —
  391 с, 138 passed). Это средовая медлительность, а не регресс: файл тестов кандидатом не
  менялся. Итоговый прогон в новом чистом госте выполнен с увеличенным лимитом `INSTALL`
  (1800 с) — все фазы прошли, `RC=0`, первой ошибки нет.
- Архивы Xray/sing-box для фазы C переданы в гостя отдельным диском (без скачивания из GitHub
  внутри гостя) и проверены по SHA-256 **внутри гостя**.
- `NATIVE_PY` — виртуальное окружение `/opt/xgw-venv` (создано в госте), чтобы интерпретатор с
  pytest был доступен службе без `CAP_DAC_OVERRIDE`.
- Гость развёрнут из подготовленного базового образа Ubuntu 24.04.5; фазы выполнялись в
  одноразовом overlay-диске с чистым репозиторием.

## Границы

- Установленный шлюз в прогоне не участвовал.
- Коды входа, cookies и сырые сетевые журналы остались внутри гостя.

## Итог

**PASS.** `PIN` — PASS; `CORES`, `BINARY`, `INSTALL` и `CORE_NATIVE` — **PASS**:
`CORE_NATIVE=PASS boot_sandbox=4 xray_precheck=1`, `CLEANUP=PASS`, 280 passed / 0 failed /
0 errors, 4 средовых пропуска. Первой ошибки нет; кандидат
`e27a2186f149d44ccd0484392d15ed57ece5d1e4` на родителе
`3f4c4501bcb5e218c03bab9a75e51f1f9363f975` прошёл все доступные проверки.
