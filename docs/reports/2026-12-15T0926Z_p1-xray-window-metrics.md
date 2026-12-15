# ThinkCentre · P1 · Подтверждение метрик после рабочего окна Xray

Проверка расширения `--verify-window-result` с `--expect-window-state baseline|candidate` и
`--verify-window-metrics`: команда сверяет файл с ожидаемой стороной пары и подтверждает ответ метрик
на локальном транспорте из этого файла. На синтетической паре и на реальном Xray в одноразовой
Ubuntu 24.04 VM. Итог — **`PASS`**: `METRICS` 11/11, `PROJECTION` 58/58, `XRAY_ASSETS` PASS,
`RUNTIME` 6/6, Xray `26.11.9`; гость завершён штатно (`SHUTDOWN=PASS`).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-window-metrics-2026-12-15-cd729de3` |
| SHA ТЗ (коммит публикации карточки) | `d5faa36c76d7ceae218eee53e78563048b1344e0` |
| Последний отчёт очереди | `61988eba6ebd3f450940473862eb9c57227f6f08` — предок ТЗ |
| Кандидат диагностики | `cd729de3988aaa949a7fe635115f1ab28e413530` |
| Родитель и предок бандла | `ef3fc9b919003242f8e2e85bf27a710f0402f34b` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/test/p1-xray-window-metrics-20261215` — `list-heads` = кандидат |
| SHA-256 бандла | `172567697d3df41656cc3b7da23d283596e86a98601dde32c2a3c7fbc3d75899` — `sha256sum --strict -c` OK, `bundle verify` OK |
| Принятый комплект Xray | `xray` `e87bce58…a66d`, `geoip.dat` `283119b5…36f4`, `geosite.dat` `daaae976…b4d7` — все три сверены; версия `Xray 26.11.9 (Xray, Penetrates Everything.) 676eaf6 (go1.27.3 linux/amd64)` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `66911908-feeb-47b6-b513-3060d07b6cbd` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно `docs/helpers/xray_restart_sections.py`, `tests/test_api_integration.py`, `tests/test_xray_restart_sections.py`; `candidate.tar.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `METRICS` | **PASS** | 11 passed, 0 failed, 0 errors, 0 skipped за 3,98 с; 48 deselected (`-k verify_window_metrics`) |
| `PROJECTION` | **PASS** | 58 passed, 0 failed, 0 errors, 0 skipped за 4,92 с; 1 deselected (`test_xray_check_accepts`) |
| `XRAY_ASSETS` | **PASS** | SHA-256 принятого `xray`, `geoip.dat`, `geosite.dat` совпали; `xray version` выполнен |
| `RUNTIME` | **PASS** | 6 passed, 0 failed, 0 errors, 0 skipped за 31,52 с: пять сценариев применения/отката и локальный HTTPS |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~7,7 с |

## Синтетическая модель

`METRICS` (11 проверок) подтвердил:

| Ситуация | Наблюдение |
| --- | --- |
| Текущий файл — `baseline.json`, метрики по TCP | код 0, ответ `{"state":"baseline","metrics_transport":"tcp","metrics":"confirmed"}`; запрос ровно к настроенному endpoint с таймаутом 5,0 с |
| Текущий файл — `candidate.json`, метрики по Unix | код 0, ответ `{"state":"candidate","metrics_transport":"unix","metrics":"confirmed"}`; запрос ровно к настроенному endpoint |
| Ожидаемая сторона не совпала с файлом | код 2, `WINDOW_RESULT_UNEXPECTED_STATE`; запрос метрик не выполняется |
| Пустой ответ, неверный `stats`, `OSError` или `FetchError` | код 2, `WINDOW_METRICS_UNCONFIRMED` |
| Файл сменился во время запроса метрик (успешный ответ и ошибка) | отказ `INPUTS_CHANGED` |
| Флаги `--verify-window-metrics` или `--expect-window-state` без `--verify-window-result` | код 2, требование `--verify-window-result` |

`PROJECTION` (58 проверок) подтвердил прежний режим побайтовой сверки без запроса метрик, свежие
входы, отсутствие записи, приватные режимы пары, отказы при дрейфе и незавершённой подготовке.
Синтетические пары конфигураций сохранены локально.

## Реальный процесс в одноразовой VM

Принятый комплект Xray передан локальным диском; хеши `xray`, `geoip.dat`, `geosite.dat` сверены в
госте, `XRAY_ASSETS=PASS`. `RUNTIME` (6 проверок) выполнен на реальном Xray:

| Сценарий | Результат |
| --- | --- |
| Исходный файл без запущенного процесса, запрос метрик | `WINDOW_METRICS_UNCONFIRMED` — подтверждения нет |
| Успешное применение | `{"state":"candidate","metrics_transport":"unix","metrics":"confirmed"}` |
| Точный возврат | `{"state":"baseline","metrics_transport":"tcp","metrics":"confirmed"}` |
| Потеря кандидата (`candidate_lost`) | откат с `CANDIDATE_TRAFFIC_UNCONFIRMED`, endpoint `tcp → unix → tcp` |
| Потеря отката (`rollback_lost`) | отказ `failed` с `ROLLBACK_TRAFFIC_UNCONFIRMED` |
| Потеря исходного трафика (`baseline_lost`) | отказ `rejected` с `BASELINE_TRAFFIC_UNCONFIRMED`, файл не изменён |
| Изменение входа во время окна (`input_changed`) | `ProjectionError BASELINE_CHANGED` до записи; процесс Xray не менялся, `last-good` не создан |
| Локальный HTTPS через применённый Xray ingress | `200`; без сертификата — штатный отказ |

Таким образом, для Unix после применения и TCP после отката ответ содержит не только состояние и
транспорт, но и `metrics=confirmed`; недоступные метрики, чужой файл, незавершённая операция и дрейф
конфигурации дают отказ, а не ложное подтверждение. Настроенный транспорт проверяется отдельно от
ответа метрик; ответ метрик подтверждён существующими проверками реального процесса.

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После проверок в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
09:24:07 UTC, `reboot: Power down` примерно через 7,7 с (метки ядра 122,89 → 130,55 с), QEMU
завершился с кодом 0, `qemu-img check` — без ошибок, помощник — `state=PASS`, `guest_power_down=true`,
ошибок диска до и после маркера — 0; ошибок ввода-вывода в журнале нет. Ограничение 120 с не
сработало, общий сторож 1800 с не сработал.

## Изоляция и отсутствие изменений

Гость работал без сетевого адаптера; кандидат и принятый комплект Xray передавались локальным диском.
Применение и откат выполнялись только внутри одноразовой VM на её временном префиксе; на ThinkCentre
установка, остановка демона и перезапуск Xray не выполнялись. Рабочий шлюз в проверке не участвовал и
не менялся: контрольные суммы его конфигурационных файлов те же, что до проверки, службы `active`,
перезапусков нет. Одноразовые диски, `seed.iso`, временные каталоги и NBD-подключение удалены; логи,
JUnit и пары конфигураций сохранены локально.

## Вывод

Расширение `--expect-window-state` / `--verify-window-metrics` корректно сверяет ожидаемую сторону
пары и подтверждает метрики на локальном транспорте, сохраняя прежний режим без запроса метрик.
На реальном Xray подтверждены Unix-метрики после применения и TCP-метрики после точного возврата,
штатные откаты при потере трафика, отказ при отсутствии подтверждения метрик и при изменении входа;
локальный HTTPS работает. Все проверки выполнены в одноразовой VM; кандидат `cd729de3` готов к
дальнейшей приёмке.
