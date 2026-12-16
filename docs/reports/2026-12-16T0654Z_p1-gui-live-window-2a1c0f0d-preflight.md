# ThinkCentre · P1 · Подготовка рабочего окна GUI 2a1c0f0d

Проверка готовности к рабочему окну для архива `2a1c0f0d` с переходом между подсказками: допуск архива и
три отказа до распаковки в одноразовой Ubuntu 24.04 VM, условия обновления из принятого помощника, затем
на ThinkCentre — установленный префикс, снимок готовности и копия для отката. Итог — **`PASS` по
выполненным чтениям**: `WINDOW_CONTRACTS` 78/78, `SNAPSHOT` 44/44, четыре сценария архива пройдены,
манифест — `BASELINE` и 631 файл, юнит и каталоги отката совпадают, приватная копия побайтно совпадает
с диском, `quick_check` БД — `ok`, прямой и проксированный HTTPS отвечают 200; гость завершён штатно
(`SHUTDOWN=PASS`). Снимок свежий, но не готов: `ready=false` из-за `XGW_GATEWAY_NOT_HEALTHY`
(`DEGRADED`, 2 из 5), шаг watchdog — `checks`. На этом проходе **`APPLY=SKIPPED`** при любом состоянии
шлюза.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-live-window-2a1c0f0d-preflight-2026-12-16-208258be` |
| SHA ТЗ (коммит публикации карточки) | `d890547f111053a3845942f533a428c49048c390` |
| Последний отчёт очереди | `d0f9a63408651b1e8fcb5d68cd90507a922da79c` — предок ТЗ |
| Исходник Linux-архива | `2a1c0f0d03d1d7c3959cc193214c6089155a9e7c`; SHA-256 `d07884d4fa78696cc5e8c4504bd0de05c04cd49ef13b1fd27b1a3c45c7292f19` — сверен на хосте и в госте |
| Помощник и исходник window.tar | `208258be5af15d5d34aa0dd1a91ca374e987042a`; SHA-256 window.tar `36433bdfa594344972f389d4d03d84e2510423df7ec9b1564ae9d5d061dea1c1` — сверен на хосте и в госте |
| Родитель и предок бандла | `b3f1ed9668b75644c3c9ecd8766a360ea96d9b5d` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-live-window-2a1c0f0d-20261216` — `list-heads` = помощник |
| SHA-256 бандла | `7407ea0584c61514480c1e0573918ed326b96f844d7a59f93b768ab96e10941d` — `sha256sum --strict -c` OK, `bundle verify` OK |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 исторического внешнего юнита `bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719` — совпал |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `5c8ee0cd-f12e-4a54-9aac-444e97f3d6aa` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = помощник, `candidate^` = родитель; изменены ровно `docs/helpers/proton_code_live.py`, `tests/test_proton_code_live.py`; `window.tar` (`36433bdf…`) и Linux-архив (`d07884d4…`) сверены; `sources.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `WINDOW_CONTRACTS` | **PASS** | 78 passed, 0 failed, 0 errors, 0 skipped за 9,01 с; включая `test_tooltip_mouse_handoff_candidate_pins_the_accepted_archive`, новый digest-сценарий `tooltip-mouse-handoff`, закрепление архива `2a1c0f0d`, общую проверку готовности и переход в `DEGRADED` до/после HTTPS, прежние сценарии обновления, отката, захвата копии и ручного запуска; `IMPORTS=INSTALLED_PREFIX` |
| `ARCHIVE` | **PASS** | принятый кандидат — `PAYLOAD=MATCH FILES=635`; родительский помощник отклоняет SHA нового кандидата; новый помощник отклоняет байты архива при выборе `722fa3f7`; повреждённая копия отклонена до извлечения |
| `SNAPSHOT` | **PASS** | 44 passed, 0 failed, 0 errors, 0 skipped за 3,11 с (`tests/test_install_code_runtime.py`) |
| `HOST` | **PASS (чтения выполнены; готовность не подтверждена)** | манифест, юнит, файловые системы, приватная копия, БД, службы и HTTPS — см. ниже; снимок свежий, но `ready=false`, шаг watchdog — `checks` |
| `APPLY` | **SKIPPED** | по условиям карточки; снимок не готов (`XGW_GATEWAY_NOT_HEALTHY`, `DEGRADED`, `watchdog_phase=checks`); явного согласования владельцем на окно нет |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~5,5 с |

## Архив: допуск и отказы

| Сценарий | Результат |
| --- | --- |
| Принятый кандидат `2a1c0f0d` | `ARCHIVE=PASS PAYLOAD=MATCH FILES=635` — 635 файлов совпадают с исходником пакета |
| Родительский помощник + новый кандидат | `parent-refusal=PASS BEFORE_EXTRACTION` — «release candidate has no accepted archive» |
| Новый помощник + байты архива при выборе `722fa3f7` | `wrong-revision=PASS BEFORE_EXTRACTION` — «release archive SHA-256 mismatch» |
| Повреждённая копия | `tampered=PASS BEFORE_EXTRACTION` — отказ до извлечения, каталог `xgw` не создан |

Условия обновления из принятого помощника (`proton_code_live`) подтверждены в `WINDOW_CONTRACTS` 78/78:
закреплён принятый архив `2a1c0f0d`; `healthy_status` использует общую проверку готовности (свежесть
от `not_before`, `HEALTHY`, Xray, включённый и подключённый перехват, явное булево состояние
перезапуска); переход `HEALTHY → DEGRADED` во время контрольной HTTPS-пробы отклоняется до установки
или приводит к точному откату после старта.

## Готовность ThinkCentre (только чтение)

| Чтение | Значение |
| --- | --- |
| Рабочий манифест | `state=BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=576`, `changed=59`, `drift=0`, `extra=0`, `missing=0` |
| Снимок (`rotation-snapshot`, код 1) | `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, `snapshot_time_state=fresh`, `snapshot_age_s=1,0`; для будущего окна требуется `ready=true`, `state=HEALTHY` |
| Участники / запасные | `alive=2`, `dead=3`, `unmeasured=0`; запасные `last_scan_ok_or_slow=40` из `74` |
| Ротация в снимке | `assembly_state=idle`, `assembly_outcome=null`, `last_rotation_age_s=null`, `watchdog_phase=checks` (шаг не завершён, поэтому `decision=null` — в дополнение к ожидаемому `null` для установленной `1914cda3`), `dead_member_ages_known=3`, `oldest_dead_s=420 022,7`, `newest_dead_s=420 022,7` (≈4 сут 20 ч 40 мин), `eligible_paths=28`, `other_eligible_paths=28`, `eligible_spares=37`, `replacement_unavailable_reported=false` |
| Внешний юнит | SHA-256 совпал с закреплённым `bdf57000…` |
| Каталоги отката | все четыре на одном устройстве (`st_dev=2050`) |
| Приватная копия | SHA-256 совпал с независимой записью; `tar --compare --numeric-owner --directory=/` — код 0 (диск идентичен архиву) |
| БД состояния (SQLite, только чтение) | `PRAGMA quick_check` → `ok` |
| Службы и трафик | службы `active`, перезапусков нет; `daemon=true`, `state=DEGRADED`, `pending_restart=false`, `xray.ok=true`, `capture.mode=on`, `capture.lifecycle=connected`; DHCP-аренды читаются (7 строк) |
| HTTPS напрямую / через Xray | `200`/577 байт и `200`/577 байт |

Снимок свежий, но не готов: `ready=false`, причина — `XGW_GATEWAY_NOT_HEALTHY` при `state=DEGRADED`
(`alive=2`, `dead=3`); сборка `idle`, шаг watchdog `checks` не завершён, `decision=null`. Приватные
файлы, их пути, параметры шлюза и запись согласования в отчёт не передавались и остаются локально.
Готовность к установке фиксируется отдельно от результатов чтений: для окна нужны свежий
`ready=true`/`HEALTHY`, явное согласование владельцем и повторная сверка непосредственно перед ним.

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После проверок в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
06:52:27 UTC, `reboot: Power down` примерно через 5,5 с (метки ядра 52,92 → 58,41 с), QEMU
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

Архив `2a1c0f0d` допускается как принятый и побайтно совпадает с исходником; родительский и новый
помощники корректно отклоняют чужие и повреждённые байты до извлечения; условия обновления из
принятого помощника (включая закрепление архива, новый digest-сценарий и общую проверку готовности
до/после HTTPS) подтверждены 78/78. Рабочая база остаётся `BASELINE` на 631 файле, юнит и каталоги
отката совпадают, приватная копия идентична диску, БД проходит `quick_check`, прямой и проксированный
HTTPS отвечают; гость завершён штатно и чисто (`SHUTDOWN=PASS`). Готовность к установке не
подтверждена: снимок свежий, но `ready=false` из-за `XGW_GATEWAY_NOT_HEALTHY` (`DEGRADED`, 2 из 5),
шаг watchdog — `checks`; поэтому `APPLY=SKIPPED` — для окна требуются свежий `ready=true`/`HEALTHY`,
явное согласование владельцем и повторная сверка непосредственно перед ним.
