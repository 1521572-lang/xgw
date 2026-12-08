# ThinkCentre · P0 / R-05 · нативные контракты восстановления ядер

Проверка нативных контрактов восстановления ядер Xray и sing-box в условиях штатной песочницы
systemd: помощник переносит свойства штатного `xgw-core-recover@.service` во временную службу с
отдельным каталогом записи и прогоняет контракты в её окружении. Итоги: **`PIN=PASS`**,
**`CORES=PASS`** (76 passed, 5 скипов по среде), **`CORE_NATIVE=PASS`**
(`boot_sandbox=4`, `xray_precheck=1`), **`CLEANUP=PASS`**. Первой ошибки нет.

| Поле | Значение |
| --- | --- |
| ID | `p0-core-native-contracts-vm-2026-12-08-6714de28` |
| SHA ТЗ (коммит публикации) | `3ab277c77bc7c4ee1af92066988faca1901abd22` |
| Кандидат | `6714de2870982e963a2b9867134a2094cad3fd8b` |
| Родитель и предок бандла | `1dd73eaffda93b458cc393774a4205e56853f769` |
| Ветка бандла | `refs/heads/test/p0-core-native-contracts-vm-20261208` |
| SHA-256 бандла | `f1ea662bb1f70afce425813b6ade7ff1449fea9c3237fc689c22cd9488ed1f24` — **совпал** |
| Хост | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро `7.0.0-44-generic`, QEMU 8.2.2 с KVM; load average в период прогона ≈ 7,7–9,3 на 4 ядрах |
| VM | Ubuntu 24.04.5 LTS (cloud image), ядро **`6.8.0-147-generic`**, **systemd 255 (255.4-1ubuntu8.19)**, 4 vCPU, 6 ГиБ RAM; Xray **26.11.9** (`676eaf6`) и sing-box **1.14.7** — из проверенных архивов (sha256 `b651f7e1…` и `f75e976e…` совпали); pytest 9.2.0 |
| Время UTC | 2026-12-08T02:11Z — 02:30Z (фаза A — 02:25, нативные контракты — 02:27:52…02:28:36) |
| Режим | на хосте без привилегий; всё в одноразовой VM, нативные контракты — `sudo -n` и временная служба systemd с песочницей штатного unit; рабочий шлюз не использовался |

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | `TASK_SHA` = коммит карточки; sha256 бандла, `bundle verify` (предок `1dd73eaf…`); кандидат и родитель совпали |
| `CORES` | **PASS** | 81 случай: **76 passed / 0 failed / 5 skipped**, `RC=0`, 138,9 с |
| `CORE_NATIVE` | **PASS** | **5 passed / 0 failed / 0 skipped**, `RC=0`, 27,7 с; `CORE_NATIVE=PASS boot_sandbox=4 xray_precheck=1` |
| `CLEANUP` | **PASS** | временный каталог на `/opt` удалён, временная служба остановлена |

## Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `fetch` по `TASK_SHA`, `log -1 --format=%H -- <карточка>` | **PASS** |
| SHA-256 бандла, `bundle verify` (предок `1dd73eaf…`) | **PASS** (`f1ea662b…`) |
| `fetch` из бандла, кандидат и родитель | `6714de28…` / `1dd73eaf…` — **совпали** |
| `archive` кандидата | `docs/helpers/core_boot_native_vm.py` (+138) — нативные контракты в песочнице штатного unit |

## Локальные контракты (`CORES`)

`pytest` от обычного пользователя VM (`tests/test_cores.py`, 420 с), отдельный `--basetemp`:

| Показатель | Значение |
| --- | --- |
| Всего случаев | **81** |
| passed / failed / skipped | **76 / 0 / 5** |
| Пропуски | 4 — «requires the isolated systemd recovery acceptance»; 1 — «нет `XGW_XRAY_BIN` — проверка живым Xray пропущена» |
| Длительность | 138,9 с |
| `CORES RC` | **0** |

Все пять пропущенных случаев закрыты нативной фазой ниже.

## Нативные контракты (`CORE_NATIVE`)

Помощник читает свойства штатного `packaging/xgw-core-recover@.service` и запускает временную
службу `systemd-run --service-type=oneshot` с этими свойствами: `ProtectSystem=strict`,
`PrivateTmp=true`, `NoNewPrivileges=true`, `UMask=0077`, `CapabilityBoundingSet=CAP_NET_ADMIN`,
`PrivateNetwork=true`, `TimeoutStartSec=150s`, с отдельным `ReadWritePaths` для каталога записи.
Контракты выполняются внутри службы от root.

| Случай (JUnit) | Время, с | Итог |
| --- | --- | --- |
| `test_boot_recovery_with_restricted_systemd_unit[activating-xray]` | 1,62 | **PASS** |
| `test_boot_recovery_with_restricted_systemd_unit[activating-sing-box]` | 2,89 | **PASS** |
| `test_boot_recovery_with_restricted_systemd_unit[verified-xray]` | 2,94 | **PASS** |
| `test_boot_recovery_with_restricted_systemd_unit[verified-sing-box]` | 3,73 | **PASS** |
| `test_xray_precheck_with_the_real_binary` | 0,88 | **PASS** |
| Итого | **27,7** | **5 passed / 0 failed / 0 skipped** |

Что подтверждено в каждом случае песочницы: действующие `Umask=0077`, `NoNewPrivs=1`, набор
возможностей ровно `CAP_NET_ADMIN` (`CapEff=CapPrm=CapBnd`), отдельное сетевое пространство имён
(logical `netns` отличается от хостового), восстановление перед первым запуском ядра без
перезапуска службы ядра; для фаз `activating` и `verified` и обоих ядер проверены сохранность
байтов конфигураций, восстановление ожидаемых комплектов и удаление журналов операций.
Проверка с настоящим Xray: закреплённая версия 26.11.9 принимается, при расхождении версии
(26.10.30) `precheck` возвращает отказ. Итог: **`CORE_NATIVE=PASS boot_sandbox=4
xray_precheck=1`**, `CLEANUP=PASS`.

Отдельно для прозрачности: во временной службе root работает без `CAP_DAC_OVERRIDE`
(`CapabilityBoundingSet=CAP_NET_ADMIN`), поэтому venv в `/home/ubuntu` оказался недоступен и
первый запуск дал `No module named pytest`. Для чистого прогона тестовый venv перенесён в
`/opt/xgw-venv` (доступен root в песочнице), после чего все 5 случаев прошли.

## Очистка

Временный каталог на `/opt` удалён, временная служба остановлена (`CLEANUP=PASS`); конфигурации
и операции восстановления не остались. Журналы и JUnit (`contracts.xml`, `core-native.xml`)
остались в закрытом каталоге VM; на хосте — только обезличенные JUnit-копии. Хост и шлюз не
затрагивались (конфигурация XGW на хосте не менялась).

## Первая ошибка

Первой ошибки кандидата нет. Единственная сложность среды описана выше: недоступность venv в
`/home` для песочницы без `CAP_DAC_OVERRIDE` (`No module named pytest`); после переноса venv в
`/opt` прогон прошёл полностью.

## Границы

Проверка выполнена в одноразовой VM (KVM, 4 vCPU, 6 ГиБ) под нагрузкой хоста ≈ 8–9 на
4 ядрах; проверяется временная служба в госте с параметрами штатного unit. Физический WAN,
установленный шлюз и телефон не задействованы.

## Итог

`PIN=PASS`, `CORES=PASS` (76 passed, 5 скипов по среде), `CORE_NATIVE=PASS` (4 случая песочницы:
две фазы × два ядра, и проверка с настоящим Xray; `boot_sandbox=4 xray_precheck=1`),
`CLEANUP=PASS`. Песочница штатного unit (Umask 0077, NoNewPrivs, только CAP_NET_ADMIN,
отдельный netns) и восстановление комплектов ядер подтверждены; закреплённый Xray 26.11.9
принимается, расхождение версии отклоняется. Первой ошибки нет.
