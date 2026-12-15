# ThinkCentre · P1 · Подготовка рабочего окна GUI fdc9174d

Проверка готовности к рабочему окну для архива `fdc9174d` с секциями Xray в журнале ротации: допуск
архива и три отказа до распаковки в одноразовой Ubuntu 24.04 VM, условия обновления из принятого
помощника, затем на ThinkCentre — установленный префикс, снимок готовности и существующая копия для
отката. Итог — **`PASS` по выполненным чтениям**: `WINDOW_CONTRACTS` 57/57, `SNAPSHOT` 44/44, четыре
сценария архива пройдены, манифест — `BASELINE` и 631 файл, юнит и каталоги отката совпадают, приватная
копия побайтно совпадает с диском, `quick_check` БД — `ok`, прямой и проксированный HTTPS отвечают 200;
гость завершён штатно (`SHUTDOWN=PASS`). Снимок свежий (`snapshot_time_state=fresh`), но не готов:
`ready=false`, `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, отвечают 2 из 5. На этом проходе
**`APPLY=SKIPPED`** при любом состоянии шлюза.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-live-window-fdc9174d-preflight-2026-12-15-92acbee0` |
| SHA ТЗ (коммит публикации карточки) | `c1c32feb227d546cf9cc5983340f701d749ffc27` |
| Последний отчёт очереди | `c3e92ccd7924766f1918fd017dc2f129a9b18890` — предок ТЗ |
| Исходник Linux-архива | `fdc9174d2483a80666155da627ce7e69f665f896`; SHA-256 `b44315ab06cc4504fb51fa2b1537f2de24f7836c111c99a9d26c79700de59045` — сверен на хосте и в госте |
| Помощник и исходник window.tar | `92acbee074fa8fb5b8c04c42f2de5107cf8bdf9f`; SHA-256 window.tar `abefba68389c7064802a0319f2a026ae3c9750a39ae71834bc8eda6b082a9935` — сверен на хосте и в госте |
| Родитель и предок бандла | `0f0582c007e73eba480021bc0cacc0f8cc5572c1` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-live-window-fdc9174d-20261215` — `list-heads` = помощник |
| SHA-256 бандла | `d0a3fa48dcfacd721ba5250608641ddeb30ffb4955b456560033ae6d27918906` — `sha256sum --strict -c` OK, `bundle verify` OK |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 исторического внешнего юнита `bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719` — совпал |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `b189e6f1-5376-4765-9866-10c23fbea9c0` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = помощник, `candidate^` = родитель; изменены ровно `docs/helpers/proton_code_live.py`, `tests/test_proton_code_live.py`; `window.tar` (`abefba68…`) и Linux-архив (`b44315ab…`) сверены; `sources.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `WINDOW_CONTRACTS` | **PASS** | 57 passed, 0 failed, 0 errors, 0 skipped за 17,37 с; включая закрепление принятого архива `fdc9174d`, общую проверку готовности (перехват и состояние перезапуска, свежесть от `not_before`, переход в `DEGRADED` до/после HTTPS), а также прежние сценарии обновления, отката, захвата копии и ручного запуска; `IMPORTS=INSTALLED_PREFIX` |
| `ARCHIVE` | **PASS** | принятый кандидат — `PAYLOAD=MATCH FILES=635`; родительский помощник отклоняет SHA нового кандидата; новый помощник отклоняет байты архива при выборе `0389d54f`; повреждённая копия отклонена до извлечения |
| `SNAPSHOT` | **PASS** | 44 passed, 0 failed, 0 errors, 0 skipped за 2,93 с (`tests/test_install_code_runtime.py`) |
| `HOST` | **PASS (чтения выполнены; готовность не подтверждена)** | манифест, юнит, файловые системы, приватная копия, БД, службы и HTTPS — см. ниже; снимок свежий, но `ready=false` |
| `APPLY` | **SKIPPED** | по условиям карточки; снимок не готов (`XGW_GATEWAY_NOT_HEALTHY`, `DEGRADED`); явного согласования владельцем на окно нет |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~8,5 с |

## Архив: допуск и отказы

| Сценарий | Результат |
| --- | --- |
| Принятый кандидат `fdc9174d` | `ARCHIVE=PASS PAYLOAD=MATCH FILES=635` — 635 файлов совпадают с исходником пакета |
| Родительский помощник + новый кандидат | `parent-refusal=PASS BEFORE_EXTRACTION` — «release candidate has no accepted archive» |
| Новый помощник + байты архива при выборе `0389d54f` | `wrong-revision=PASS BEFORE_EXTRACTION` — «release archive SHA-256 mismatch» |
| Повреждённая копия | `tampered=PASS BEFORE_EXTRACTION` — отказ до извлечения, каталог `xgw` не создан |

Условия обновления из принятого помощника (`proton_code_live`) подтверждены в `WINDOW_CONTRACTS` 57/57:
закреплён принятый архив `fdc9174d`; `healthy_status` использует общую проверку готовности
(свежесть от `not_before`, `HEALTHY`, Xray, включённый и подключённый перехват, явное булево состояние
перезапуска); переход `HEALTHY → DEGRADED` во время контрольной HTTPS-пробы отклоняется до установки
или приводит к точному откату после старта.

## Готовность ThinkCentre (только чтение)

| Чтение | Значение |
| --- | --- |
| Рабочий манифест | `state=BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=576`, `changed=59`, `drift=0`, `extra=0`, `missing=0` |
| Снимок (`rotation-snapshot`, код 1) | `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, `snapshot_time_state=fresh`, `snapshot_age_s=2,4`; для будущего окна требуется `ready=true`, `state=HEALTHY` |
| Участники / запасные | `alive=2`, `dead=3`, `unmeasured=0`; запасные `last_scan_ok_or_slow=45` из `74` |
| Ротация в снимке | `decision=null` (ожидаемо для установленной `1914cda3`), `assembly_state=idle`, `assembly_outcome=null`, `last_rotation_age_s=null`, `dead_member_ages_known=3`, `oldest_dead_s=384 037,9`, `newest_dead_s=384 037,9` (≈4 сут 10 ч 40 мин), `eligible_paths=33`, `other_eligible_paths=33`, `eligible_spares=42`, `watchdog_phase=complete`, `replacement_unavailable_reported=false` |
| Внешний юнит | SHA-256 совпал с закреплённым `bdf57000…` |
| Каталоги отката | все четыре на одном устройстве (`st_dev=2050`) |
| Приватная копия | SHA-256 совпал с независимой записью; `tar --compare --numeric-owner --directory=/` — код 0 (диск идентичен архиву) |
| БД состояния (SQLite, только чтение) | `PRAGMA quick_check` → `ok` |
| Службы и трафик | службы `active`, перезапусков нет; `daemon=true`, `state=DEGRADED`, `pending_restart=false`, `xray.ok=true`, `capture.mode=on`, `capture.lifecycle=connected`; DHCP-аренды читаются (6 строк) |
| HTTPS напрямую / через Xray | `200`/577 байт и `200`/577 байт |

Снимок свежий, но не готов: `ready=false`, единственная причина — `XGW_GATEWAY_NOT_HEALTHY` при
`state=DEGRADED` (`alive=2`, `dead=3`); `rotation.decision=null` для действующей ревизии `1914cda3`
ожидаемо. Приватные файлы, их пути, параметры шлюза и запись согласования в отчёт не передавались и
остаются локально.

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После проверок в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
20:54:14 UTC, `reboot: Power down` примерно через 8,5 с (метки ядра 126,87 → 135,37 с), QEMU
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

Архив `fdc9174d` допускается как принятый и побайтно совпадает с исходником; родительский и новый
помощники корректно отклоняют чужие и повреждённые байты до извлечения; условия обновления из
принятого помощника (включая общую проверку готовности до/после HTTPS) подтверждены 57/57. Рабочая
база остаётся `BASELINE` на 631 файле, юнит и каталоги отката совпадают, приватная копия идентична
диску, БД проходит `quick_check`, прямой и проксированный HTTPS отвечают; гость завершён штатно и
чисто (`SHUTDOWN=PASS`). Готовность к установке не подтверждена: снимок свежий, но `ready=false` из-за
`XGW_GATEWAY_NOT_HEALTHY` (`DEGRADED`, 2 из 5); поэтому `APPLY=SKIPPED` — для окна требуются свежий
`ready=true`/`HEALTHY`, явное согласование владельцем и повторная сверка непосредственно перед ним.
