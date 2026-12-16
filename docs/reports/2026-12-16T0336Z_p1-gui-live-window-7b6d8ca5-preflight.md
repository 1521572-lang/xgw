# ThinkCentre · P1 · Подготовка рабочего окна GUI 7b6d8ca5

Проверка готовности к рабочему окну для архива `7b6d8ca5` с навигацией по Enter: допуск архива и три
отказа до распаковки в одноразовой Ubuntu 24.04 VM, условия обновления из принятого помощника, затем
на ThinkCentre — установленный префикс, снимок готовности и копия для отката. Итог — **`PASS` по
выполненным чтениям**: `WINDOW_CONTRACTS` 69/69, `SNAPSHOT` 44/44, четыре сценария архива пройдены,
манифест — `BASELINE` и 631 файл, юнит и каталоги отката совпадают, приватная копия побайтно совпадает
с диском, `quick_check` БД — `ok`, прямой и проксированный HTTPS отвечают 200; гость завершён штатно
(`SHUTDOWN=PASS`). Снимок свежий, шаг watchdog завершён, но `ready=false` из-за
`XGW_GATEWAY_NOT_HEALTHY` (`DEGRADED`, 2 из 5). На этом проходе **`APPLY=SKIPPED`** при любом
состоянии шлюза.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-live-window-7b6d8ca5-preflight-2026-12-16-61a1b4ad` |
| SHA ТЗ (коммит публикации карточки) | `c8bd1d04dc7abaad1881068baec2a5fc3b2b8145` |
| Последний отчёт очереди | `b66cc09e21cd559be8d3e660fb09751f2815bb09` — предок ТЗ |
| Исходник Linux-архива | `7b6d8ca5ab09bceaed6fae47fbf0666431772f13`; SHA-256 `d70583072a151d76680d45015a4d4859339dbba99775b478c5a42e9c9ed37cef` — сверен на хосте и в госте |
| Помощник и исходник window.tar | `61a1b4adf059a36d1a23bb8ba9d610586d0f5df0`; SHA-256 window.tar `f49ab48e1698f375237297d47fcbb69ac106332125fd2129637778ad8f5488f8` — сверен на хосте и в госте |
| Родитель и предок бандла | `03851b23034d10dfbf61fee875edd9cf8c5b3b29` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-live-window-7b6d8ca5-20261216` — `list-heads` = помощник |
| SHA-256 бандла | `536aae35945f9ea0b2eba8bdc7fe822c6bc0e5bf3329b7bbcca536a24323181e` — `sha256sum --strict -c` OK, `bundle verify` OK |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 исторического внешнего юнита `bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719` — совпал |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `538db121-9629-496e-81b1-030ee53a0415` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = помощник, `candidate^` = родитель; изменены ровно `docs/helpers/proton_code_live.py`, `tests/test_proton_code_live.py`; `window.tar` (`f49ab48e…`) и Linux-архив (`d7058307…`) сверены; `sources.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `WINDOW_CONTRACTS` | **PASS** | 69 passed, 0 failed, 0 errors, 0 skipped за 12,57 с; включая `test_navigation_enter_candidate_pins_the_accepted_archive`, новый digest-сценарий `navigation-enter`, закрепление архива `7b6d8ca5`, общую проверку готовности и переход в `DEGRADED` до/после HTTPS, прежние сценарии обновления, отката, захвата копии и ручного запуска; `IMPORTS=INSTALLED_PREFIX` |
| `ARCHIVE` | **PASS** | принятый кандидат — `PAYLOAD=MATCH FILES=635`; родительский помощник отклоняет SHA нового кандидата; новый помощник отклоняет байты архива при выборе `9ed45471`; повреждённая копия отклонена до извлечения |
| `SNAPSHOT` | **PASS** | 44 passed, 0 failed, 0 errors, 0 skipped за 3,63 с (`tests/test_install_code_runtime.py`) |
| `HOST` | **PASS (чтения выполнены; готовность не подтверждена)** | манифест, юнит, файловые системы, приватная копия, БД, службы и HTTPS — см. ниже; снимок свежий, шаг watchdog завершён, но `ready=false` |
| `APPLY` | **SKIPPED** | по условиям карточки; снимок не готов (`XGW_GATEWAY_NOT_HEALTHY`, `DEGRADED`); явного согласования владельцем на окно нет |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~7,5 с |

## Архив: допуск и отказы

| Сценарий | Результат |
| --- | --- |
| Принятый кандидат `7b6d8ca5` | `ARCHIVE=PASS PAYLOAD=MATCH FILES=635` — 635 файлов совпадают с исходником пакета |
| Родительский помощник + новый кандидат | `parent-refusal=PASS BEFORE_EXTRACTION` — «release candidate has no accepted archive» |
| Новый помощник + байты архива при выборе `9ed45471` | `wrong-revision=PASS BEFORE_EXTRACTION` — «release archive SHA-256 mismatch» |
| Повреждённая копия | `tampered=PASS BEFORE_EXTRACTION` — отказ до извлечения, каталог `xgw` не создан |

Условия обновления из принятого помощника (`proton_code_live`) подтверждены в `WINDOW_CONTRACTS` 69/69:
закреплён принятый архив `7b6d8ca5`; `healthy_status` использует общую проверку готовности (свежесть
от `not_before`, `HEALTHY`, Xray, включённый и подключённый перехват, явное булево состояние
перезапуска); переход `HEALTHY → DEGRADED` во время контрольной HTTPS-пробы отклоняется до установки
или приводит к точному откату после старта.

## Готовность ThinkCentre (только чтение)

| Чтение | Значение |
| --- | --- |
| Рабочий манифест | `state=BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=576`, `changed=59`, `drift=0`, `extra=0`, `missing=0` |
| Снимок (`rotation-snapshot`, код 1) | `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, `snapshot_time_state=fresh`, `snapshot_age_s=14,9`; для будущего окна требуется `ready=true`, `state=HEALTHY` |
| Участники / запасные | `alive=2`, `dead=3`, `unmeasured=0`; запасные `last_scan_ok_or_slow=43` из `74` |
| Ротация в снимке | `decision=null` (ожидаемо для установленной `1914cda3`), `assembly_state=idle`, `assembly_outcome=null`, `last_rotation_age_s=null`, `watchdog_phase=complete`, `dead_member_ages_known=3`, `oldest_dead_s=408 023,3`, `newest_dead_s=408 023,3` (≈4 сут 17 ч 20 мин), `eligible_paths=30`, `other_eligible_paths=30`, `eligible_spares=40`, `replacement_unavailable_reported=false` |
| Внешний юнит | SHA-256 совпал с закреплённым `bdf57000…` |
| Каталоги отката | все четыре на одном устройстве (`st_dev=2050`) |
| Приватная копия | SHA-256 совпал с независимой записью; `tar --compare --numeric-owner --directory=/` — код 0 (диск идентичен архиву) |
| БД состояния (SQLite, только чтение) | `PRAGMA quick_check` → `ok` |
| Службы и трафик | службы `active`, перезапусков нет; `daemon=true`, `state=DEGRADED`, `pending_restart=false`, `xray.ok=true`, `capture.mode=on`, `capture.lifecycle=connected`; DHCP-аренды читаются (7 строк) |
| HTTPS напрямую / через Xray | `200`/577 байт и `200`/577 байт |

Снимок свежий, шаг watchdog завершён, но не готов: `ready=false`, единственная причина —
`XGW_GATEWAY_NOT_HEALTHY` при `state=DEGRADED` (`alive=2`, `dead=3`); `rotation.decision=null` для
действующей ревизии `1914cda3` ожидаемо. Приватные файлы, их пути, параметры шлюза и запись
согласования в отчёт не передавались и остаются локально. Готовность к установке фиксируется отдельно
от результатов чтений: для окна нужны свежий `ready=true`/`HEALTHY`, явное согласование владельцем и
повторная сверка непосредственно перед ним.

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После проверок в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
03:33:50 UTC, `reboot: Power down` примерно через 7,5 с (метки ядра 113,84 → 121,36 с), QEMU
завершился с кодом 0, `qemu-img check` — без ошибок, помощник — `state=PASS`, `guest_power_down=true`,
ошибок диска до и после маркера — 0; ошибок ввода-вывода в журнале нет. Ограничение 120 с не
сработало, общий сторож 1200 с не сработал.

## Изоляция и отсутствие изменений

Гость работал без сетевого адаптера; архивы передавались локальным диском. Все команды на ThinkCentre —
только чтение; установка, остановка демона и перезапуск Xray не выполнялись. Шлюз не менялся:
контрольные суммы его конфигурационных файлов те же, что до проверки; службы `xgw`, `xgw-xray`,
`xgw-singbox` остались `active`, перезапусков нет. Одноразовые диски, `seed.iso` и временные каталоги
удалены; логи и JUnit сохранены локально.

## Вывод

Архив `7b6d8ca5` допускается как принятый и побайтно совпадает с исходником; родительский и новый
помощники корректно отклоняют чужие и повреждённые байты до извлечения; условия обновления из
принятого помощника (включая закрепление архива, новый digest-сценарий и общую проверку готовности
до/после HTTPS) подтверждены 69/69. Рабочая база остаётся `BASELINE` на 631 файле, юнит и каталоги
отката совпадают, приватная копия идентична диску, БД проходит `quick_check`, прямой и проксированный
HTTPS отвечают; гость завершён штатно и чисто (`SHUTDOWN=PASS`). Готовность к установке не
подтверждена: снимок свежий, шаг watchdog завершён, но `ready=false` из-за `XGW_GATEWAY_NOT_HEALTHY`
(`DEGRADED`, 2 из 5); поэтому `APPLY=SKIPPED` — для окна требуются свежий `ready=true`/`HEALTHY`,
явное согласование владельцем и повторная сверка непосредственно перед ним.
