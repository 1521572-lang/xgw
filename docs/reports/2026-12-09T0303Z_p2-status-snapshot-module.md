# ThinkCentre · P2 · модуль чтения и записи снимка демона

Кандидат `4a711df2` — чистый рефакторинг без изменения поведения: чтение, проверка и атомарная
запись снимка демона вынесены из `src/xgw/watch/status.py` в новый модуль
`src/xgw/watch/status_snapshot.py` (295 строк перенесены, `status.py` сокращён на 295 строк).
Входы `status.read_status`, `status.write_status` и `status.set_watchdog_failure` сохранены
(реэкспорт из нового модуля), поэтому демон и клиенты не меняются; новый файл внесён в манифест
Linux-архива `packaging/release-files.txt`. Итог: **`PIN=PASS`**, `WEB` 27/27, `PANEL` 99/99,
`STATUS` 116/116, `RELEASE` 21/21, `WATCHDOG` 2/2, `NET` 114/114, `LAN` 45/45, `CLI` 75/75,
`SCAN` 4/4, `MODEL` 18/18, `QT` 30/30 — **551/551**, все фазы с первого прогона без пропусков.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-status-snapshot-module-2026-12-09-4a711df2` |
| SHA ТЗ (коммит публикации) | `bfcad31484621972af9019a5257a7d884a9830c4` |
| Кандидат | `4a711df2d53b92f83789f1abac245b32013f0b31` |
| Родитель и предок бандла | `38369b3789ec9ab83a8ef3e1abef14ce7f4e77e9` |
| Ветка бандла | `refs/heads/test/p2-status-snapshot-module-20261209` |
| SHA-256 бандла | `aafe0fa515e38d5769aacb17ae20bcc66a4f1eab8755cc606528050bbf8c1c27` — **совпал** |
| Хост | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро **`7.0.0-44-generic`**, QEMU с KVM; load average в период прогона ≈ 6,1–8,5 на 4 ядрах |
| VM | Ubuntu 24.04.5 LTS (cloud image без SSH-входа), ядро **`6.8.0-147-generic`**, 4 vCPU, 6 ГиБ RAM; Python **3.12.3**, pytest **8.4.2**, Node **18.19.1**, Qt **6.4.2** (PyQt6 6.6.1), dnsmasq **2.91** |
| Время UTC | 02:51Z — 03:03Z (один чистый гость) |
| Режим | одноразовая VM **без входа по SSH** (cloud-init, последовательная консоль, результаты через отдельный диск); временный префикс, фикстуры и демонстрационные HTTP-интерфейсы на loopback; установленный шлюз не участвует |

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | `TASK_SHA` = коммит карточки; sha256 бандла, `bundle verify` (предок `38369b37…`); кандидат и родитель совпали |
| `WEB` | **PASS** | 27 passed / 0 failed, `RC=0`, 5,5 с |
| `PANEL` | **PASS** | 99 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 109,8 с |
| `STATUS` | **PASS** | 116 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 31,4 с |
| `RELEASE` | **PASS** | 21 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 66,2 с |
| `WATCHDOG` | **PASS** | 2 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 12,9 с |
| `NET` | **PASS** | 114 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 89,9 с |
| `LAN` | **PASS** | 45 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 14,6 с |
| `CLI` | **PASS** | 75 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 148,1 с |
| `SCAN` | **PASS** | 4 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 29,7 с |
| `MODEL` | **PASS** | 18 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 5,0 с |
| `QT` | **PASS** | 30 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 63,3 с (`offscreen`) |

Итого по фазам: **551** тест, **551 passed / 0 failed / 0 errors / 0 skipped**.

## Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `fetch` по `TASK_SHA` (HTTP/1.1), `log -1 --format=%H -- <карточка>` | **PASS** |
| SHA-256 бандла, `bundle verify` (предок `38369b37…`) | **PASS** (`aafe0fa5…`) |
| `fetch` из бандла, кандидат и родитель | `4a711df2…` / `38369b37…` — **совпали** |
| `candidate^` | равен родителю `38369b3789ec9ab83a8ef3e1abef14ce7f4e77e9` |
| Состав кандидата (3 файла, +303/−288) | `src/xgw/watch/status_snapshot.py` (+295: `load_json_object`, `write_status`, `set_watchdog_failure`, `read_status` со всеми проверками), `src/xgw/watch/status.py` (+4/−288: реэкспорт `read_status`/`write_status`/`set_watchdog_failure` и констант), `packaging/release-files.txt` (+1: `src/xgw/watch/status_snapshot.py`) |

## Снимок демона (`STATUS`)

`pytest tests/test_runtime.py`:

| Показатель | Значение |
| --- | --- |
| Тестов | **116** |
| passed / failed / errors / skipped | **116 / 0 / 0 / 0** |
| Длительность | 31,4 с |
| `STATUS RC` | **0** |

Весь набор прежних проверок снимка через штатные входы `status.read_status`/`write_status` прошёл
без изменений: временные окна, квоты, подписки, события, бюджет и журнал, участники и запасные,
сводки `pin`/`main`/`reserve`, повреждённые снимки и неизменность байтов файла. Поведение не
менялось — тестовые файлы кандидатом не правились.

## RELEASE (`tests/test_build_release.py`)

| Показатель | Значение |
| --- | --- |
| Тестов | **21** |
| passed / failed / errors / skipped | **21 / 0 / 0 / 0** |
| Длительность | 66,2 с |
| `RELEASE RC` | **0** |

Проверена упаковка объявленных файлов: архив содержит только объявленные источники в обеих сборках —
**с Git** и **без Git** (`test_release_archive_contains_only_declared_sources[True]` / `[False]`);
исходы проверки vendor-исходников по закреплённым объектам (5 вариантов); обязательные runtime-файлы
манифеста (5 параметров, включая `src/xgw/freepool/selection.py` и `src/xgw/desync/schema.py`);
`test_new_python_source_must_be_declared_in_release` — новый Python-файл без записи в манифесте
останавливает сборку, поэтому `src/xgw/watch/status_snapshot.py` обязан быть объявлен (он объявлен,
проверено по `packaging/release-files.txt`: ровно одна запись); проверки подменённой компиляции
C-кода, независимости байтов/режимов архива от staging, отклонения симлинков, сохранения прежней
пары archive+checksum при сбоях и сериализации публикации. Запуск CLI из распакованного архива в
изолированном интерпретаторе — внутри сборки (`publish_archive(check_runtime=True)`), сборки
прошли.

## WATCHDOG (`tests/test_daemon.py::test_watchdog_failure_preserves_last_snapshot_until_tick_recovers`)

| Показатель | Значение |
| --- | --- |
| Тестов | **2** (параметризация с ранее записанным снимком и без него) |
| passed / failed / errors / skipped | **2 / 0 / 0 / 0** |
| Длительность | 12,9 с |
| `WATCHDOG RC` | **0** |

Подтверждено: признак сбоя такта записывается, не теряя последний снимок, и после восстановления
такта чтение снова отдаёт прежний снимок — как при наличии ранее записанного снимка, так и без него.

## NET (`tests/test_net.py`)

| Показатель | Значение |
| --- | --- |
| Тестов | **114** |
| passed / failed / errors / skipped | **114 / 0 / 0 / 0** |
| Длительность | 89,9 с |
| `NET RC` | **0** |

Полный файл сетевых фикстур и проверок перехвата; `test_real_dnsmasq_accepts_config` выполнен
(пакет `dnsmasq 2.91` установлен; юнит `dnsmasq.service` в госте не стартовал из-за занятого
порта — на тест это не влияет, проверяется `dnsmasq --test`), пропусков нет.

## LAN / CLI / PANEL

| Фаза | Тестов | Итог | Длительность | Комментарий |
| --- | --- | --- | --- | --- |
| `LAN` | 45 | **PASS** | 14,6 с | HTML и `/status.json`, авторизация, GET/HEAD, метки маршрутов, повреждённые данные — без пропусков |
| `CLI` | 75 | **PASS** | 148,1 с | текст и `--json` через прежние входы, старые форматы, повреждённые данные, файл без записи |
| `PANEL` | 99 | **PASS** | 109,8 с | авторизация, форма снимка, отсутствие ложных признаков, чтение файла без записи |

## Смежные фазы (`WEB`, `SCAN`, `MODEL`, `QT`)

| Фаза | Тестов | Итог | Длительность | Основание |
| --- | --- | --- | --- | --- |
| `WEB` | 27 | **PASS** | 5,5 с | `node --test tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs`, `RC=0` |
| `SCAN` | 4 | **PASS** | 29,7 с | ожидание WAN и скан на восстановлении, мёртвый `probe.url`, очередь запроса сервера — `RC=0` |
| `MODEL` | 18 | **PASS** | 5,0 с | `tests/test_gui_model.py`, `RC=0` |
| `QT` | 30 | **PASS** | 63,3 с | `tests/test_gui_qt.py`, `QT_QPA_PLATFORM=offscreen`, `RC=0` |

## Отклонения

- Один прогон в одном чистом госте; все фазы прошли с первого раза, повторов не потребовалось.
- Пакеты в гостя — по карточке (Python, Node.js, PyQt6/QtSvg и зависимости Qt для `offscreen`,
  `dnsmasq` для `NET`). Юнит `dnsmasq.service` поднимался при установке и не стартовал (порт 53
  занят `systemd-resolved`) — для теста нужен только бинарник `dnsmasq`, все 114 тестов `NET`
  прошли без пропусков.
- Посторонних прогонов нет: у гостя нет SSH-доступа и сервисов; git-операции по HTTP/1.1, повторы
  fetch не понадобились.

## Очистка

Журналы, JUnit и текстовые логи остались на хосте в `artifacts/` (обезличенные копии; коды входа,
cookies и сырые сетевые журналы в них не попадали). VM, её диск, seed-ISO и диск результатов
удалены. Конфигурация XGW на хосте не менялась: `config.toml` — `89bf2a67…`, `panel.json` —
`b42cd972…`, все юниты (`xgw`, `xgw-xray`, `xgw-singbox-blue` — активный слот, `xgw-dhcp`) активны,
состояние шлюза после прогона — **HEALTHY** (с 09.12 02:46), `xgw 0.2.0`.

## Первая ошибка

Первой ошибки нет: PIN и все одиннадцать фаз завершились штатно, падений и пропусков нет.

## Границы

Проверка выполнена в одноразовой VM (KVM, 4 vCPU, 6 ГиБ) при нагрузке хоста ≈ 6,1–8,5 на 4 ядрах.
Сборка release проверялась штатным тестом с подменённой компиляцией C-кода: реальная сборка
zapret2/nfq2 и системные библиотеки (liblua/netfilter) не задействованы; панель и LAN-страница —
демонстрационные HTTP-интерфейсы на loopback. Реальный шлюз, физический WAN и рабочий стол
пользователя не участвуют.

## Итог

`PIN=PASS`, `WEB=PASS` (27/27), `PANEL=PASS` (99/99), `STATUS=PASS` (116/116), `RELEASE=PASS`
(21/21), `WATCHDOG=PASS` (2/2), `NET=PASS` (114/114), `LAN=PASS` (45/45), `CLI=PASS` (75/75),
`SCAN=PASS` (4/4), `MODEL=PASS` (18/18), `QT=PASS` (30/30); суммарно **551/551** тестов, пропусков и
первой ошибки нет. Поведение снимка не изменилось: входы `read_status`/`write_status`/
`set_watchdog_failure` сохранены и проходят прежние наборы, новый модуль объявлен в манифесте
архива, обе сборки (с Git и без Git) и запуск CLI из распакованного архива в изолированном
интерпретаторе проходят, сохранение последнего снимка при сбое такта подтверждено. Регрессий
кандидата нет.
