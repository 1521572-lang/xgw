# ThinkCentre · P2 · результат и событие проверки сети

Проверка действия «Проверить сеть» и полей `netcheck`/`events` в `/api/state`: итог и его
событие записываются вместе, отказ вставки события возвращает прежний результат, панель читает
обе части из одного снимка SQLite. Итоги: **`PIN=PASS`**, **`NETCHECK=PASS`** (39/39),
**`PANEL=PASS`** (94/94), **`QT=PASS`** (1/1). Первой ошибки нет.

| Поле | Значение |
| --- | --- |
| ID | `p2-netcheck-event-snapshot-2026-12-08-404c053f` |
| SHA ТЗ (коммит публикации) | `5be59f0ceaf1961f5873fa7159ec0ff12016bc02` |
| Кандидат | `404c053fb7bfd4370f706618cb921a687681c1eb` |
| Родитель и предок бандла | `3d05beafc44db9a16ec925995a17a85f1f4924fe` |
| Ветка бандла | `refs/heads/test/p2-netcheck-event-snapshot-20261208` |
| SHA-256 бандла | `0a286b25791dc578304d55bd4e571d91293c8f7b11623eac765e41a2d4148235` — **совпал** |
| Хост | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро `7.0.0-44-generic`, QEMU 8.2.2 с KVM; load average в период прогона ≈ 10,3–11,8 на 4 ядрах |
| VM | Ubuntu 24.04.5 LTS (cloud image), ядро **`6.8.0-147-generic`**, 4 vCPU, 6 ГиБ RAM; Python 3.12.3, SQLite 3.45.1, **PyQt 6.6.1 / Qt 6.4.2** (`QT_QPA_PLATFORM=offscreen`), pytest 9.2.0 |
| Время UTC | 2026-12-08T07:37Z — 07:43Z (фаза A — 07:39:13, NETCHECK — 07:39…07:40, PANEL — 07:40…07:42, QT — 07:42) |
| Режим | всё в одноразовой VM от обычного пользователя; синтетическая база и панель на loopback, установленный шлюз не участвует; хост и шлюз не менялись |

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | `TASK_SHA` = коммит карточки; sha256 бандла, `bundle verify` (предок `3d05beaf…`); кандидат и родитель совпали |
| `NETCHECK` | **PASS** | 39 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 45,5 с |
| `PANEL` | **PASS** | 94 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 102,5 с |
| `QT` | **PASS** | 1 passed / 0 failed / 0 skipped, `RC=0`, 16,7 с |

## Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `fetch` по `TASK_SHA`, `log -1 --format=%H -- <карточка>` | **PASS** |
| SHA-256 бандла, `bundle verify` (предок `3d05beaf…`) | **PASS** (`0a286b25…`) |
| `fetch` из бандла, кандидат и родитель | `404c053f…` / `3d05beaf…` — **совпали** |
| `archive` кандидата | `src/xgw/store.py` (+24/−…), `src/xgw/watch/panel.py` (+37/−…), `tests/test_netcheck.py` (+77) |

## Диагностика (`NETCHECK`)

`pytest tests/test_netcheck.py tests/test_store.py`, отдельный `--basetemp` и JUnit:

| Показатель | Значение |
| --- | --- |
| Тестов | **39** |
| passed / failed / skipped | **39 / 0 / 0** |
| Длительность | 45,5 с |
| `NETCHECK RC` | **0** |

Ключевые проверки: `test_panel_keeps_the_previous_check_and_event_when_recording_fails` (отказ
записи события сохраняет прежние результат и событие; успешный повтор публикует оба),
`test_panel_reads_the_netcheck_and_events_from_one_snapshot` (панель читает обе части из одного
снимка SQLite; при чтении из WAL обновление из другого соединения видно только в следующем
опросе), `test_panel_keeps_the_available_half_of_the_diagnostics_snapshot[events]` и `[meta]`
(при потере одной таблицы доступная часть ответа сохраняется),
`test_diag_netcheck_adds_the_network_group` (контракт `xgw diag --netcheck`). Кнопка запускает
один фоновый проход — это покрыто тем же набором.

## Панель (`PANEL`)

`pytest tests/test_panel.py tests/test_panel_read_http.py tests/test_usage.py
tests/test_appapi.py::test_paired_phone_reads_the_state_without_secrets`:

| Показатель | Значение |
| --- | --- |
| Тестов | **94** |
| passed / failed / skipped | **94 / 0 / 0** |
| Длительность | 102,5 с |
| `PANEL RC` | **0** |

Подтверждены прежний HTTP-контракт панели, вход и чтение после ошибки базы, а также показ
состояния через синтетическую подписанную сессию мобильного клиента
(`test_paired_phone_reads_the_state_without_secrets`); в наборе есть проверка
`test_devices_and_events_are_listed` (события и устройства видны в состоянии).

## Qt (`QT`)

`pytest tests/test_gui_qt.py::test_diagnostics_and_extra_use_panel_actions_and_confirm_changes`,
`QT_QPA_PLATFORM=offscreen`:

| Показатель | Значение |
| --- | --- |
| Тестов | **1** |
| passed / failed / skipped | **1 / 0 / 0** |
| Длительность | 16,7 с |
| `QT RC` | **0** |

Диагностический раздел получает результат и пишет команды через установленный API панели в
демонстрационной сцене.

## Очистка

Журналы, JUnit и синтетические базы остались в закрытом каталоге одноразовой VM; на хосте —
только обезличенные JUnit-копии и текстовые логи. VM после прогона удалена. Хост и шлюз не
затрагивались (конфигурация XGW на хосте не менялась).

## Первая ошибка

Первой ошибки нет: закрепление и все три фазы завершились штатно, пропусков нет.

## Границы

Проверка выполнена в одноразовой VM (KVM, 4 vCPU, 6 ГиБ) под нагрузкой хоста ≈ 10–12 на
4 ядрах; синтетическая база и панель на loopback, Qt — offscreen с демонстрационной сценой.
Реальный шлюз, физический WAN и телефон не задействованы.

## Итог

`PIN=PASS`, `NETCHECK=PASS` (39/39), `PANEL=PASS` (94/94), `QT=PASS` (1/1). Итог проверки сети и
его событие записываются вместе; при отказе записи события прежние данные сохраняются, успешный
повтор публикует оба; панель читает `netcheck` и `events` из одного снимка SQLite, при потере
одной таблицы сохраняет доступную часть, а мобильная сессия и Qt-сцена получают результат через
установленный API. Пропусков нет, первой ошибки нет.
