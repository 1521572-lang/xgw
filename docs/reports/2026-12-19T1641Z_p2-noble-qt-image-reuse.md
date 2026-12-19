# ThinkCentre · P2 · Повторное использование подготовленной VM для Unit and Qt

Подготовка Ubuntu 24.04 с зависимостями Unit and Qt выполнена один раз в закрытом образе,
запечатана в локальный кеш и переиспользована двумя независимыми одноразовыми запусками
без сетевого адаптера. Кандидат `af0aa32c` добавляет общий помощник запечатывания и
дочерних копий `docs/helpers/noble_image_cache.py`, детерминированный инвентарь окружения
`docs/helpers/noble_qt_environment.sh`, помощник `docs/helpers/noble_qt_image.py` и
контракты `tests/test_noble_qt_image.py`, сохраняя прежний интерфейс помощника браузеров
(`docs/helpers/noble_browser_image.py`). Поставляемые файлы (README, `pyproject.toml`,
`config.example.toml`, `src`, `packaging`, `vpn_ui`, `third_party`) побайтно совпадают с
принятой ревизией `a8046707` и Linux-архивом `c85d1aa9…`.

На хосте контракты прошли: **TARGET 8/8** (9,10 с) и **REGRESSION 9/9** (5,89 с:
5 контрактов прежнего кеша браузеров и 4 контракта завершения VM). Подготовительный гость
установил 24 системных пакета, а в закреплённое виртуальное окружение — `coverage==7.10.7`
из локальных колёс (`pytest==8.4.2` уже присутствовал), и записал детерминированный
инвентарь `unit-qt-environment.txt` (38 805 байт, SHA-256 `cac36309…`): Python 3.12.3,
SQLite 3.45.1, pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2; `PREPARE=PASS`.
Запечатывание заняло **175 с** и создало самостоятельный кеш `unit-qt-base.qcow2`
(**6 211 436 544 байта**, SHA-256 `5a11364a…`, backing отсутствует) с записью
`unit-qt-base.json` (`dae37c41…`); подготовленная копия до и после запусков —
`59a46dbf…`, принятый образ — `b87f0ac5…`. Дочерние копии `a` и `b` созданы за **42 с** и
**44 с**.

Оба запуска прошли без сети (единственный интерфейс `lo`) и без установки зависимостей:
инвентарь до и после каждого запуска побайтно равен входному (`ENVIRONMENT_A=PASS`,
`ENVIRONMENT_B=PASS`). **QT_A — 135/135**: `DASHBOARD` 86/86 (201,45 с), `WINDOW` 9/9
(36,88 с), `SIDEBAR` 40/40 (13,63 с); **QT_B — 18/18** в X11 (80,53 с): переход к
результатам 6/6, Escape 3/3, Ctrl+F 3/3 и фокус компактной панели 6/6. `boot_id` различны:
A `6310ad35-27ab-419b-b5e4-14fbc76df7ee`, B `e40178b7-e90f-42a9-abd2-09e57622be2d`.
Оба гостя выключены штатно; `qemu-img check` копий `trial.qcow2` — 0 ошибок; исходный
образ, подготовленная копия и кеш после запусков не изменились. Кеш с инвентарём
оставлен локально для повторной приёмки. `PIN`, `TARGET`, `REGRESSION`, `PREPARE`, `SEAL`,
`OVERLAY_A`, `OVERLAY_B`, `ENVIRONMENT_A`, `ENVIRONMENT_B`, `QT_A`, `QT_B`, `SHUTDOWN_A`,
`SHUTDOWN_B` — **PASS**; рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-noble-qt-image-reuse-2026-12-19-af0aa32c` |
| SHA ТЗ (коммит публикации карточки) | `08589834948d3f643a57dc334233d1c3f6186b85` |
| Предыдущий отчёт очереди | `ac4ac69c38a87157d3c3bd41bbd0f53fbc560371` — `2026-12-19T1543Z_p1-noble-unit-qt-baseline.md`, входит в ТЗ |
| Кандидат | `af0aa32cf9a04b5a60e4845e87f3a5548ea82f58` |
| Родитель и предок бандла | `5c95948bab73a094a4f14274bc0f318435340a52` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/noble-qt-image-reuse-20261219` — `list-heads` = кандидат |
| SHA-256 бандла | `201a068a39a8af68c5e4e42e8c8b175969da9702fa83a93cbaf84c01d471617a` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `36eaf1be7b2ba0ba7a4385249cef521b7a0eba732b83603a4e3b698740e50fb9`; изменены 5 файлов: `docs/helpers/noble_browser_image.py`, `docs/helpers/noble_image_cache.py`, `docs/helpers/noble_qt_environment.sh`, `docs/helpers/noble_qt_image.py`, `tests/test_noble_qt_image.py` (список — `b12749f59c4b7bdc5ba04b2e7af313ad2ec16477b3bfbb34704815d6f0941139`) |
| SHA-256 `sources.sha256` (входы испытаний) | `bfcd60fd5639e5ed9cd051fb07acbdb02091d736d142cdadcdcc0f3da3cffcab` — охватывает `candidate.tar` и `unit-qt-environment.txt`; сверен на хосте и в обоих гостях до и после |
| Принятая ревизия Linux-архива | `a8046707e2c342f6b88f372a8ddee0c4e2516e44`; SHA-256 архива `c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3`, размер 2 210 722 байта; поставляемые файлы равны (`git diff --exit-code`) |
| SHA-256 принятого исходного qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до подготовки, при запечатывании и после обоих запусков |
| SHA-256 подготовленной копии (`qt-prepared.qcow2`) | `59a46dbf2d636abdc243cc0f567e6babdecda9f127f413e1680939fcc5a0525a` — дочерний образ принятого qcow2 после подготовки; зафиксирован до запечатывания и совпал после запусков |
| SHA-256 запечатанного кеша `unit-qt-base.qcow2` | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` — самостоятельный образ 6 211 436 544 байта, backing отсутствует, права `0400` |
| SHA-256 записи `unit-qt-base.json` | `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — `schema=1`, `profile=noble-unit-qt`, `accepted_sha256=b87f0ac5…`, `image_sha256=5a11364a…`, `environment_sha256=cac36309…` |
| SHA-256 инвентаря `unit-qt-environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` — 38 805 байт; одинаков в кеше и в обоих запусках до и после |
| SHA-256 `prep-sources.sha256` | `noble_vm_baseline.sh` — `df81b2472db4d3a32fec97bdc28aa557039cee3a92e10f2f5e4ce1e1a615e5c8`; `noble_qt_environment.sh` — `4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, pytest 7.4.4, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2; `boot_id`: подготовка `d6f91f16-25c9-4f44-8c91-c81f8d5d2e53`, A `6310ad35-27ab-419b-b5e4-14fbc76df7ee`, B `e40178b7-e90f-42a9-abd2-09e57622be2d` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ `08589834`; `parent`, `release`, `report` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — ровно 5 ожидаемых файлов; `git diff --exit-code a8046707 → af0aa32c` по поставляемым файлам — отличий нет; SHA-256 `candidate.tar`, `sources.sha256`, `prep-input/prep-sources.sha256` и Linux-архива сверены; `candidate` распакован, `qt-prepared.qcow2` создан как дочерний образ принятого qcow2 |
| `TARGET` | **PASS** | **8 passed** (9,10 с), RC=0 — `tests/test_noble_qt_image.py` на хосте (pytest 7.4.4): запечатывание и независимый инвентарь, два разных trial, отказ при несовпадении инвентаря до создания кеша, отказ при подмене принятого/кеша/записи/манифеста; фикстуры проверяют права `0400`, отсутствие backing у кеша и неизменность входов |
| `REGRESSION` | **PASS** | **9 passed** (5,89 с), RC=0: `tests/test_noble_browser_image.py` (5) — прежний интерфейс кеша браузеров и отказы; `tests/test_noble_vm_shutdown.py` (4) — доказательства штатного выключения и ошибок диска |
| `PREPARE` | **PASS** | подготовительная VM на `qt-prepared.qcow2` с временным сетевым адаптером: `apt-get update`/`install` — 24 пакета (`make`, `gcc`, `pkg-config`, `liblua5.4-dev`, `libnetfilter-queue-dev`, `libnfnetlink-dev`, `libmnl-dev`, `libcap-dev`, `zlib1g-dev`, `xvfb`, `xauth`, `dbus-x11`, `libxcb-cursor0`, `libxcb-xinerama0`, `x11-utils`, `libxkbcommon-x11-0`, `libgl1`, `libegl1`, `trayer`, `xdotool`, `iproute2`, `openssl`, `python3-pyqt6`, `python3-pyqt6.qtsvg`), `RC=0`; в виртуальное окружение из локальных колёс установлен `coverage==7.10.7` (`pytest==8.4.2` уже был), `RC=0`; `noble_vm_baseline.sh` — `KERNEL_CVE/MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL=MEETS`, `PYTHON_STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; `noble_qt_environment.sh` записал инвентарь 38 805 байт (`cac36309…`); `PREPARE=PASS`, `PREP_B_RC=0`; длительность от запуска QEMU до выхода **6 мин 48 с**, штатное выключение ~9,7 с; `unattended-upgrades`/`apt-daily*` замаскированы |
| `SEAL` | **PASS** | помощник проверил SHA-256 принятого образа, отсутствие у него backing, прямое происхождение подготовленной копии от принятого qcow2, `qemu-img check` подготовленной копии, совпадение инвентаря с закреплённым SHA-256 и журнал штатного выключения (`state=PASS`, QEMU RC=0); `qemu-img convert` создал самостоятельный `unit-qt-base.qcow2` (6 211 436 544 байта, backing отсутствует), `qemu-img check` — 0 ошибок; созданы `unit-qt-base.json` и `unit-qt-environment.txt`, права `0400`; длительность **175 с**; `cache.sha256` сверен |
| `OVERLAY_A` | **PASS** | `overlay` проверил запись кеша, SHA-256 кеша, инвентаря и отсутствие backing у кеша, создал отдельный `a/trial.qcow2` с backing `unit-qt-base.qcow2`; длительность **42 с**; `TRIAL-a.json` совпал с записью кеша; кеш и подготовленная копия не изменились |
| `OVERLAY_B` | **PASS** | создан отдельный `b/trial.qcow2` с backing `unit-qt-base.qcow2`, отличный от `a`; длительность **44 с**; `TRIAL-b.json` совпал с записью кеша; повторное создание в занятый каталог отвергается |
| `ENVIRONMENT_A` | **PASS** | в запуске A инвентарь до тестов и после тестов побайтно равен входному `unit-qt-environment.txt` (`cac36309…`, 38 805 байт); `noble_vm_baseline.sh` — `PACKAGES=PASS`; пакеты и venv не обновлялись |
| `ENVIRONMENT_B` | **PASS** | в запуске B инвентарь до тестов и после тестов побайтно равен входному `unit-qt-environment.txt` (`cac36309…`); `noble_vm_baseline.sh` — `PACKAGES=PASS`; пакеты и venv не обновлялись |
| `QT_A` | **PASS** | запуск A без сети: `DASHBOARD` **86/86** (201,45 с), `WINDOW` **9/9** (36,88 с), `SIDEBAR` **40/40** (13,63 с), итого **135/135**, 0 отказов/ошибок/пропусков; JUnit: 86 + 9 + 40 = 135 тестов; `ENVIRONMENT=PASS TRIAL_a_RC=0`, QEMU RC=0; `boot_id` `6310ad35-27ab-419b-b5e4-14fbc76df7ee`; от запуска QEMU до выхода ~6 мин 32 с |
| `QT_B` | **PASS** | запуск B без сети, X11 (`xvfb-run` + `dbus-run-session`): **18/18** (80,53 с), 0 отказов/ошибок/пропусков — переход к результатам 6/6, Escape 3/3, Ctrl+F 3/3, фокус компактной панели 6/6; JUnit: 18 тестов; `ENVIRONMENT=PASS TRIAL_b_RC=0`, QEMU RC=0; `boot_id` `e40178b7-e90f-42a9-abd2-09e57622be2d`; от запуска QEMU до выхода ~3 мин 57 с |
| `SHUTDOWN_A` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` `a/trial.qcow2` — 0 ошибок (0,39 % allocated, 14,71 % fragmented); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ~10,2 с |
| `SHUTDOWN_B` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` `b/trial.qcow2` — 0 ошибок (0,39 % allocated, 15,12 % fragmented); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ~12,3 с |
| `APPLY` | **`SKIPPED`** | сборка/установка на рабочий шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Кеш, длительности и сохранность образов

- **Подготовка:** выполнена один раз в фазе B; заняла **6 мин 48 с** от запуска QEMU до
  выхода (внутренний интервал подготовки — 5 мин 07 с) с временным сетевым адаптером.
  Установка пакетов происходила только в фазе B; в запусках `a`/`b` сеть отсутствовала.
- **Запечатывание:** **175 с**; создан самостоятельный `unit-qt-base.qcow2`
  (**6 211 436 544 байта**, SHA-256 `5a11364a…`, backing отсутствует, права `0400`),
  запись `unit-qt-base.json` (`dae37c41…`) и инвентарь `unit-qt-environment.txt`
  (`cac36309…`). `qemu-img check` кеша — 0 ошибок; `cache.sha256` сверен до и после
  запусков.
- **Дочерние копии:** `OVERLAY_A` — **42 с**, `OVERLAY_B` — **44 с**; каждая создана
  помощником как отдельный `trial.qcow2` с backing `unit-qt-base.qcow2`; `a` и `b`
  различны. Запускались только дочерние копии; кеш и подготовленная копия не менялись.
- **Проверки:** `QT_A` — 135/135 за ~4 мин 12 с тестов (6 мин 32 с от запуска QEMU до
  выхода); `QT_B` — 18/18 за 80,53 с (3 мин 57 с от запуска до выхода); `ENVIRONMENT`
  до/после совпал в обоих запусках; `sources.sha256` сверен до и после; boot_id различны.
- **Сохранность исходников и кеша:** принятый qcow2 до/после — `b87f0ac5…` (OK);
  подготовленная копия до запечатывания и после обоих запусков — `59a46dbf…` (OK);
  кеш `unit-qt-base.qcow2` — `5a11364a…`, запись `dae37c41…`, инвентарь `cac36309…`
  (OK после обоих запусков); `sources.sha256` — `bfcd60fd…` (OK).
- **Локальный кеш:** каталог кеша с `unit-qt-base.qcow2`, `unit-qt-base.json` и
  `unit-qt-environment.txt` оставлен локально для повторной приёмки; на GitHub образы,
  инвентарь и пути локального пользователя не публикуются. Временный каталог
  закрепления, `candidate`, подготовленная копия, `trial.qcow2`, обменные диски, seed и
  ISO после проверок удалены.

## Изоляция и отсутствие изменений

Подготовительная VM использовала временный сетевой адаптер только для `apt` и колёс
`pytest`/`coverage`; исходники XGW, Linux-архив и данные рабочей системы в
подготовительный образ не копировались (передавались только `noble_vm_baseline.sh`,
`noble_qt_environment.sh`, `prep-sources.sha256` и локальные колёса). Испытательные VM
`a` и `b` запускались без сетевого адаптера (`-nic none`, единственный интерфейс `lo`),
входы (`candidate.tar`, `sources.sha256`, `unit-qt-environment.txt`) — на отдельном
диске с `readonly=on` и смонтированы `ro`. Оба гостя выключены штатно; `qemu-img check`
копий — 0 ошибок; принятый образ, подготовленная копия, кеш и входы не изменились.

Рабочий шлюз не менялся: контрольные суммы его конфигурационных файлов и состояние служб
`xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и
после. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `af0aa32c` добавляет переиспользуемый кеш подготовленной Noble VM для Unit and
Qt и сохраняет прежний интерфейс помощника браузеров: `TARGET` 8/8 и `REGRESSION` 9/9 на
хосте. Подготовка выполнена один раз (6 мин 48 с), `PREPARE=PASS`; запечатывание — 175 с;
кеш `unit-qt-base.qcow2` (6 211 436 544 байта, SHA-256 `5a11364a…`) и инвентарь
(`cac36309…`) сохранены локально. Дочерние копии созданы за 42 с и 44 с; запуски `a`/`b`
без сети дали **135/135** (Dashboard 86, Window 9, Sidebar 40) и **18/18** в X11 при
неизменном инвентаре и разных `boot_id`; оба гостя выключены штатно, принятый образ,
подготовленная копия и кеш не изменились. Рабочий шлюз не затронут — **`APPLY=SKIPPED`**.
Итог — **`PASS`**.
