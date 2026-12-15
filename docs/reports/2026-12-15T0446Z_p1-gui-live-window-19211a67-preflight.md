# ThinkCentre · P1 · Подготовка рабочего окна GUI 19211a67

Проверка принятого архива `19211a67` (подсказки F1 и исправление графика WAN) и комплекта рабочего
окна: допуск архива по SHA и штатные отказы в отдельной Ubuntu 24.04 VM, затем только чтениями на
ThinkCentre — установленный префикс, снимок готовности и существующая копия для отката. Итог — **`PASS`
по всем выполненным чтениям**: `WINDOW_CONTRACTS` 29/29, `SNAPSHOT` 19/19, четыре сценария архива
пройдены, манифест — `BASELINE` и 631 файл, юнит совпал, каталоги отката на одном устройстве,
приватная копия побайтно совпадает с диском, `quick_check` БД — `ok`, HTTPS через Xray отвечает 200.
Снимок свежий (`snapshot_time_state=fresh`), но не готов из-за `XGW_GATEWAY_NOT_HEALTHY`
(`DEGRADED`, отвечают 2 из 5 участников). На этом проходе зафиксировано **`APPLY=SKIPPED`** независимо
от состояния шлюза.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-live-window-19211a67-preflight-2026-12-15-30eea103` |
| SHA ТЗ (коммит публикации карточки) | `faff7b0227ed71b7ed1715ef27b9ed49d8260ef7` |
| Последний отчёт очереди | `a224e52b72a1fdda6459c06d7e738fa151c7709d` — предок ТЗ |
| Исходник Linux-архива | `19211a6708d009d82f5e04c1e9a07440332f0c7a`; SHA-256 `d1fd2587c8e8f4b9db5499dd008a8b298df1d5ece217f63874f21f6e2d5039dc` — сверен |
| Помощник и исходник window.tar | `30eea103ceae380a8415fb97eebaa219c03ecf7a`; родитель `7013d984…` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-live-window-19211a67-20261215` — `list-heads` = помощник |
| SHA-256 бандла | `2fdfc227f18d87a9e6013e2193acac0cadaf145c473f817a3a1366f913cc10bb` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 window.tar | `35cc6578a9fc6086623d65259b825f7dc8aaffcd45faacf7ba0c3cd5142731f5` — сверен на хосте и в госте |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 внешнего юнита `bdf57000…` — совпал |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до и после VM |
| Версии | Python 3.12.3, pytest 8.4.2; гость — Ubuntu 24.04.5, ядро `6.8.0-155-generic`, без сетевого адаптера (`boot_id` `86ca081f-d38a-4511-a767-a96308e5d1b1`) |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = помощник, `candidate^` = родитель; изменены ровно `docs/helpers/proton_code_live.py`, `tests/test_proton_code_live.py`; `window.tar` (`35cc6578…`) и Linux-архив (`d1fd2587…`) сверены; `sources.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и повторно после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `WINDOW_CONTRACTS` | **PASS** | 29 passed, 0 skipped (`tests/test_proton_code_live.py`, `tests/test_proton_code_backup.py`) |
| `SNAPSHOT` | **PASS** | 19 passed, 0 skipped (`tests/test_install_code_runtime.py`) |
| `ARCHIVE` | **PASS** | принятый кандидат — `PAYLOAD=MATCH FILES=635`; родительский помощник отклоняет SHA нового кандидата; новый помощник отклоняет байты архива при выборе `362c25dd`; повреждённая копия отклонена до извлечения (три отказа PASS) |
| `HOST` | **PASS (с ограничением готовности)** | манифест, юнит, файловые системы, приватная копия, БД, службы и HTTPS — см. ниже |
| `APPLY` | **SKIPPED** | по условиям карточки; снимок не готов: `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED` |

## Архив: допуск и отказы

| Сценарий | Результат |
| --- | --- |
| Принятый кандидат `19211a67` | `ARCHIVE=PASS PAYLOAD=MATCH FILES=635` — 635 файлов совпадают с исходником пакета |
| Родительский помощник + новый кандидат | `parent-refusal=PASS BEFORE_EXTRACTION` — «release candidate has no accepted archive» |
| Новый помощник + байты архива при выборе `362c25dd` | `wrong-revision=PASS BEFORE_EXTRACTION` — «release archive SHA-256 mismatch» |
| Повреждённая копия | `tampered=PASS BEFORE_EXTRACTION` — отказ до извлечения, каталог `xgw` не создан |

## Готовность ThinkCentre (только чтение)

| Чтение | Значение |
| --- | --- |
| Рабочий манифест | `state=BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=580`, `changed=55`, `drift=0`, `extra=0`, `missing=0` |
| Снимок (`gui-snapshot`, код 1) | `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, `snapshot_time_state=fresh`, `snapshot_age_s=1.4` |
| Участники / запасные | `alive=2`, `dead=3`, `unmeasured=0`; запасные `last_scan_ok_or_slow=50` из `74` |
| Внешний юнит `/etc/systemd/system/xgw.service` | SHA-256 совпал с закреплённым `bdf57000…` |
| Каталоги отката `/var/backups`, `/opt/xgw/lib`, `/opt/xgw`, `/usr/local/bin` | одно устройство (`st_dev=2050` у всех четырёх) |
| Приватная копия | SHA-256 `f7162c3b…` совпал с независимой записью; `tar --compare --numeric-owner --directory=/` — код 0 (диск идентичен архиву) |
| SQLite `/var/lib/xgw/state.db` (только чтение) | `PRAGMA quick_check` → `ok` |
| Службы и трафик | `xgw`, `xgw-xray`, `xgw-singbox` — `active`; статус: `daemon=true`, `state=DEGRADED`, `pending_restart=false`, `xray.ok=true`, `capture.mode=on`, свежесть `~2,7 с`; перехват включён; DHCP-аренды читаются (6 строк) |
| HTTPS напрямую / через Xray (`127.0.0.1:10809`) | `200`/57620 байт и `200`/57620 байт |

Снимок свежий, но не готов: единственная причина — `XGW_GATEWAY_NOT_HEALTHY` при `state=DEGRADED`
(`alive=2`, `dead=3`). Приватные файлы, пути, параметры шлюза и запись согласования в отчёт не
передавались и остаются локально.

## Изоляция, выключение и ошибки ввода-вывода

VM запускалась без сетевого адаптера; архивы передавались локальным диском, гостевые результаты
снимались после остановки. Гость завершён штатно (`ROOT_SHUTDOWN`), после чего выполнено принудительное
`poweroff -f`; после строки `reboot: Power down` в журнал попали **20 ошибок ввода-вывода** на `vda`
(запись секторов в диапазоне ~2 772 424–2 773 024) — это артефакт принудительного выключения после
`sync`, а не работа тестов. Артефакты и JUnit извлечены корректно, хеш исходного qcow2 совпал. Все
команды на ThinkCentre — только чтение; установка, остановка демона и перезапуск Xray не выполнялись.
Шлюз не менялся: SHA-256 `/etc/xgw/config.toml` и `/etc/xgw/panel.json` те же, что до проверки; служба
`active`, `MainPID=2154`, `NRestarts=0`, `InvocationID` тот же, процесс Xray рабочий (`MainPID=1791`,
`NRestarts=0`). Одноразовые копии и временные каталоги удалены.

## Вывод

Пакет `19211a67` допускается как принятый и побайтно совпадает с исходником; родительский и новый
помощники корректно отклоняют чужие и повреждённые байты до извлечения; рабочая база остаётся
`BASELINE` на 631 файле, юнит и каталоги отката совпадают, приватная копия идентична диску, БД
проходит `quick_check`, прямой и проксированный HTTPS отвечают. Готовность к установке не подтверждена:
снимок свежий, но `ready=false` из-за `XGW_GATEWAY_NOT_HEALTHY` (`DEGRADED`); поэтому `APPLY=SKIPPED` —
для окна требуются свежий `HEALTHY`, явное согласование владельцем и повторная сверка непосредственно
перед ним.
