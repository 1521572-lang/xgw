# ThinkCentre · P1 · Подсказки GUI из принятого Linux-архива

Закрытие оставшейся фазы `PACKED_GUI` для принятого архива `5709e261`
(SHA-256 `f3be3add…`): в одноразовой копии принятого qcow2 с временным сетевым адаптером
установлены X11-пакеты (`xvfb`, `xauth`, `dbus-x11`, `libxcb-cursor0`, `libxcb-xinerama0`) со
штатной проверкой подписей APT, затем та же копия запущена без сетевого адаптера. В ней
выполнены проверка отказа на неверной SHA-256 архива, распаковка принятого архива, установка во
временный префикс и семь GUI-сценариев: четыре offscreen по подсказке состояния серверов и три
X11 по переходу от F1 к обычной подсказке. Итог — **`PASS`**: `X11_SETUP=PASS`, `REJECT=PASS`,
`ARCHIVE=PASS`, `PREFIX=PASS`, `PACKED_DEGRADED=PASS CASES=4`,
`PACKED_MOUSE_HANDOFF=PASS CASES=3`, `PACKED_GUI=PASS` (код 0); гость завершён штатно
(`SHUTDOWN=PASS`); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-archive-gui-2026-12-17-294f2a28` |
| SHA ТЗ (коммит публикации карточки) | `2c2975f49e1ac8ccd60b1c65a4cf76eb451fb38a` |
| Предыдущий отчёт очереди | `d6197f2c602c987052d8c416a59956a65b05995b` — предок ТЗ (`2026-12-17T0650Z_p1-release-archive-payload.md`) |
| Кандидат с помощником | `294f2a28a32eded66e203fa427eac2a425200a1f` |
| Родитель и предок бандла | `236049233aaae85855ae458078d47b0af9b795ec` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/release-archive-gui-20261217` — `list-heads` = кандидат |
| Исходный коммит Linux-архива | `5709e26133742f4f1f1cc59b257eb0d1c7e2f38e` |
| SHA-256 бандла | `a4159ff73007ed20fa7f86c73d12fe98917bab8011654decf7b9c4e25c446660` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `2e2ad004990a1955263f9b3a8632dad5d64efb03a9115e5e6f4468728410020b` — сверен в хосте и госте |
| SHA-256 списка изменённых путей | `e80268efa9ba7f3fd46113758bd98556cbb8c8795318bb24798dac12dc310cfc` — сверен; ровно 1 файл: `docs/helpers/release_archive_gui.py`; `tests/conftest.py`, `tests/test_vpn_ui_dashboard.py`, `tests/fixtures/gui/state-work.json` идентичны `5709e261` |
| SHA-256 принятого Linux-архива | `f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c` — `accepted-archive.tar.gz` из предыдущей сборки; совпал с отчётом `d6197f2c` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до подготовки и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, iproute2 6.1.0, systemd 255 (`255.4-1ubuntu8.18`), Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; `qemu-img` 2.12.0; `boot_id` измеримого гостя `f39cef31-6d11-46b1-b3ec-9f5eb61e9a39` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей; изменён ровно `docs/helpers/release_archive_gui.py`, тестовые файлы и фикстура не изменены; SHA-256 `candidate.tar`; принятый Linux-архив совпал с `f3be3add…` и скопирован в `release.tar.gz`; `sources.sha256` (candidate.tar + release.tar.gz) сверен в хосте и госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до подготовки и после выключения; `qemu-img check` копии после подготовки (до X11) — без ошибок; после измеримого прогона — без ошибок (0 ошибок, 2,25 % allocated) |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; baseline: `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; измеримый гость без сетевого адаптера (единственный интерфейс `lo`) |
| `X11_SETUP` | **PASS** | временный user-mode адаптер в одноразовой копии; `systemd-detect-virt --vm` → `kvm`, Ubuntu 24.04.5 x86_64; `sudo -n apt-get update` → 0, `sudo -n apt-get install -y xvfb xauth dbus-x11 libxcb-cursor0 libxcb-xinerama0` → 0 (штатная проверка подписей APT, без `--allow-unauthenticated`); установлены `xvfb 2:21.1.12-1ubuntu1.9`, `xauth 1:1.1.2-1build1`, `dbus-x11 1.14.10-4ubuntu4.2`, `libxcb-cursor0 0.1.4-1build1`, `libxcb-xinerama0 1.15-1ubuntu2`; `xvfb-run`, `Xvfb`, `xauth`, `dbus-run-session` найдены; временный адаптер удалён вместе с оверлеем, измеримый гость запущен без сети |
| `REJECT` | **PASS** | неверная SHA-256 (нулевая) → код 1 и ровно `PACKED_GUI=FAIL archive SHA-256 differs from the accepted report`; каталог `rejected` пуст; `REJECT=PASS` |
| `ARCHIVE` | **PASS** | принятый архив SHA-256 `f3be3add…`; распаковка `filter="data"`; `ARCHIVE=PASS SHA256=f3be3add…` |
| `PREFIX` | **PASS** | установка распакованного архива во временный префикс через `stage`; `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`; оба GUI-лога содержат `IMPORTS=INSTALLED_PREFIX` |
| `PACKED_DEGRADED` | **PASS** | offscreen, `test_degraded_gateway_exposes_member_probe_counts`: 4/4 passed, 0 skipped — `known`, `pending`, `no-results`, `invalid-members`; JUnit 4 tests; `PACKED_DEGRADED=PASS CASES=4` |
| `PACKED_MOUSE_HANDOFF` | **PASS** | X11 (`xcb`, `xvfb-run` + `dbus-run-session`), `test_f1_tooltip_yields_to_mouse_help`: 3/3 passed, 0 skipped — `same`, `other`, `empty`; JUnit 3 tests; `PACKED_MOUSE_HANDOFF=PASS CASES=3` |
| `PACKED_GUI` | **PASS** | обе фазы успешны, `PACKED_GUI=PASS`, код 0; `ARCHIVE=PASS`, `PREFIX=PASS`, `IMPORTS=INSTALLED_PREFIX` в каждом логе; суммарно 7/7 сценариев без пропусков |
| `SHUTDOWN` | **PASS** | измеримый гость: один `sudo -n systemctl poweroff`, QEMU код 0, `qemu-img check` код 0, помощник `state=PASS`, `reasons=[]`, ошибок диска 0/0, `guest_power_down=true`, ~3,8 с; подготовительный гость также выключен штатно (QEMU код 0, ~4,2 с) |
| `APPLY` | **`SKIPPED`** | рабочий шлюз не участвовал и не менялся |

Незавершённых фаз нет; первая недоступная зависимость отсутствует (X11-пакеты установились,
все 7 сценариев прошли). `FINAL_INPUT_SHA_RC=0` — входы после прогона не изменились.

## Подготовка X11 и измеримый прогон

**Подготовка (раздел B).** Копия `noble-release-gui.qcow2` загружена с временным user-mode
адаптером (`-netdev user` + e1000) только для установки пакетов; в гостевой консоли
подтверждены `kvm` и Ubuntu 24.04.5 x86_64, получен адрес `10.0.2.15/24` и default-маршрут.
`apt-get update` завершился кодом 0, установка пяти минимальных пакетов X11/DBus — кодом 0
(логи `PREP-APT-UPDATE.log`, `PREP-APT-INSTALL.log`, `PREP-X11.log`, `PREP-ENV.log`). Гость
выключен, `qemu-img check` копии — без ошибок (1,74 % allocated). После этого та же копия
запущена **без сетевого адаптера** (единственный интерфейс `lo`).

**Измеримый прогон (раздел C).** `candidate.tar`, `release.tar.gz` и `sources.sha256` переданы
на диске только для чтения. `PACKAGES RC=0`. Отказ: неверная SHA-256 → код 1, точная строка
`PACKED_GUI=FAIL archive SHA-256 differs from the accepted report`, каталог `rejected` пуст
(`REJECT=PASS`). Затем штатный запуск помощника с закреплённым SHA-256:

- `ARCHIVE=PASS SHA256=f3be3add…` — хеш архива сверен до распаковки;
- `MANIFEST=MATCH FILES=636`, `PREFIX=PASS` — установка во временный префикс;
- `PACKED_DEGRADED=PASS CASES=4` — offscreen-сценарии `known`, `pending`, `no-results`,
  `invalid-members` (включая очистку подсказки при устаревании/восстановлении статуса и
  повреждённый список), 4 passed за 2,73 с, 0 skipped;
- `PACKED_MOUSE_HANDOFF=PASS CASES=3` — X11-сценарии `same`, `other`, `empty` (F1 при наведении
  на ту же кнопку, другую кнопку и элемент без подсказки), 3 passed за 2,75 с, 0 skipped;
- `PACKED_GUI=PASS`, код 0; оба лога содержат `IMPORTS=INSTALLED_PREFIX` (импорт `xgw.gui.client`
  и модулей `vpn_ui` из установленного префикса, не из дерева исходников).

## Завершение гостей и изоляция

Оба гостя (подготовительный и измеримый) запускались на одной одноразовой копии принятого
qcow2; подготовительный — с временным user-mode адаптером, измеримый — без сетевого адаптера
(`-nic none`, только `lo`). Принятый qcow2 не изменялся (SHA-256 сверен до и после); изменения
X11 остались только в удалённой копии. `candidate.tar`, `release.tar.gz`, `sources.sha256`
переданы на отдельном диске только для чтения; после прогона их SHA-256 сверены повторно. На
хосте выполнялись только запуск QEMU, снимки состояния шлюза и проверка образа; пакеты на хосте
не устанавливались, сеть хоста для гостя использовалась только через временный user-mode NAT
при подготовке X11.

Измеримый гость выключен одним `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в
07:07:49 UTC, `reboot: Power down` примерно через 3,8 с (метки ядра 89,44 → 93,22 с), QEMU
завершился с кодом 0, `qemu-img check` — без ошибок (0 ошибок, 2,25 % allocated), помощник —
`state=PASS`, `guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и
замечаний ext4 в журнале нет. Подготовительный гость выключен штатно (QEMU код 0, ~4,2 с,
`qemu-img check` без ошибок). Логи `GUI.log`, `REJECT.log`, `gui-results/PACKED_*.log` и JUnit
(`PACKED_DEGRADED.xml`, `PACKED_MOUSE_HANDOFF.xml`), `PREP-*.log`, `tool-versions.txt` и
`versions.txt` сохранены локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных
файлов совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`,
перезапусков нет. Для рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed`-образы,
обменный диск и временные каталоги удалены; логи, JUnit и JSON сохранены локально.

## Вывод

Кандидат `294f2a28` добавляет `docs/helpers/release_archive_gui.py`: проверяет SHA-256
принятого Linux-архива, распаковывает его, устанавливает во временный префикс и прогоняет
четыре offscreen-сценария подсказки состояния серверов и три X11-сценария перехода F1→обычная
подсказка из установленного префикса, требуя точный набор пройденных JUnit-кейсов и
`IMPORTS=INSTALLED_PREFIX`. С подготовленным в одноразовой копии X11 (`X11_SETUP=PASS`,
пакеты `xvfb 2:21.1.12`, `xauth`, `dbus-x11`, `libxcb-cursor0`, `libxcb-xinerama0`) получены
`REJECT=PASS`, `ARCHIVE=PASS`, `PREFIX=PASS`, `PACKED_DEGRADED=PASS CASES=4`,
`PACKED_MOUSE_HANDOFF=PASS CASES=3`, `PACKED_GUI=PASS` (код 0, 7/7 без пропусков). Гость
завершён штатно (`SHUTDOWN=PASS`); рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог
приёмки — **`PASS`**.
