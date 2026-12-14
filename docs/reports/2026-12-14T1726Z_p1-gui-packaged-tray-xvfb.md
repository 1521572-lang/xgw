# ThinkCentre · P1 · Проверка трея из принятого GUI-пакета в Xvfb

Проверка принятого Linux-архива GUI `06fbbf65`: регистрация временного значка в трее, открытие панели
быстрых действий средним щелчком и закрытие клавишей Esc. Стенд поднимает собственные Xvfb и шину
D-Bus, запускает trayer и передаёт ввод только в созданную сессию; вводятся реальные события X11.
Итог — **`PASS`**: HELPER 12/12, TRAY_CONTRACTS 29/29, PACKED — код 0 со всеми ожидаемыми маркерами
(`MANIFEST=MATCH FILES=635`, `TRAY_ICON=DOCKED`, `ACTIVATION=MiddleClick`, `QUICK=VISIBLE`,
`QUICK=CLOSED`, `TRAY_AUTO=PASS RC=0`, `RESTORE=PASS`); рабочие службы, конфигурации и desktop-сессия
в стенде не участвовали.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-packaged-tray-xvfb-2026-12-14-83242d2f` |
| SHA ТЗ (коммит публикации карточки) | `8723d4a9d9ae8cea9eaf40b772a49e40bb2344ca` |
| Кандидат, помощник стенда | `83242d2fccf28303aaf040f28d8c1b22f04a0759` |
| Родитель и предок бандла | `1a3a25d8d116a96d3ad3a4f3bcda8a62252b3b45` — совпал (`candidate^`) |
| Последний отчёт очереди | `8eaca22f7424d9b1dd5dfe4ae418b0ea4595c80a` — предок ТЗ (`merge-base --is-ancestor` OK) |
| Ветка бандла | `refs/heads/test/p1-gui-packaged-tray-xvfb-20261214` — `list-heads` = кандидат |
| SHA-256 бандла | `fe4976ad0a66cdfc6951b8e249ed12d5964eb31d665343a688af5d9b52577be3` — `sha256sum --strict -c` OK, `bundle verify` OK |
| Принимаемый архив GUI | `06fbbf65bd517adbe1fdcd47b5690b60ae564a6b`, SHA-256 `2748227c5d9ce79badbf09f087acea9a733b376edc94727444b59d991217f273` — сверен |
| Исходная установка для возврата | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до и после VM |
| Хост / гость | Ubuntu 24.04.5, amd64; гость на одноразовой копии принятого qcow2, ядро `6.8.0-155-generic`; тесты — без сетевого адаптера (только `lo`), `boot_id` `786e76c2-9ff7-4a03-b32a-cfe3006fffa4` |
| Версии | Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, QtSvg 6.6.1, libqt6svg6 6.4.2 |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл найдены в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель, предыдущий отчёт — предок ТЗ; изменены ровно `docs/helpers/gui_dashboard_prefix.py`, `docs/helpers/gui_dashboard_session.py`, `tests/test_gui_dashboard_prefix.py`; архивы `candidate.tar`, `installed-base.tar`, `accepted-gui.tar.gz` сверены по `sources.sha256` в госте; SHA-256 GUI-архива совпал |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и повторно после штатного выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS` |
| `HELPER` | **PASS** | 12 passed, 4,85 с |
| `TRAY_CONTRACTS` | **PASS** | 29 passed, 3:07 (26 тестовых функций с параметризациями) |
| `PACKED` | **PASS (код 0)** | сборка и возврат префикса, WAN и переходы состояния на фикстуре, реальные события X11 и точный возврат временного префикса |

## Стенд Xvfb и trayer

Принятый образ не содержал `xvfb`, `trayer`, `xdotool`; в одноразовой копии они установлены из
подписанных репозиториев Ubuntu (`APT_RC=0`), после чего VM выключена и запущена без сетевого
адаптера. Дополнительно для работы Qt-плагина xcb поставлены `libxcb-cursor0`, `libxcb-xinerama0` и
`x11-utils`; `xauth` и `dbus` уже присутствовали. Версии:

| Пакет | Версия |
| --- | --- |
| `xvfb` | `2:21.1.12-1ubuntu1.9` |
| `trayer` | `1.1.8-4build2` |
| `xdotool` | `1:3.20160805.1-5build1` |
| `libxcb-cursor0` | `0.1.4-1build1` |
| `libxcb-xinerama0` | `1.15-1ubuntu2` |
| `x11-utils` | `7.7+6build2` |
| `xauth` | `1:1.1.2-1build1` |
| `dbus` | `1.14.10-4ubuntu4.1` |

## PACKED: регистрация, события, возврат

| Признак | Значение |
| --- | --- |
| Сверка установленного префикса | `MANIFEST=MATCH FILES=635`, `PREFIX=PASS`; исходная установка — `FILES=631` |
| WAN на фикстуре | `COUNTERS=4 INTERVALS=3 ACTIVITY=YES`, `WAN_FIXTURE=PASS RC=0` |
| Переходы состояния | `GATEWAY_STATUS_TRANSITIONS=3 ROUTE_DETAILS=MATCH`, `STATUS_FIXTURE=PASS RC=0` |
| Регистрация значка | `TRAY_TEST_READY`, `TRAY_ICON=DOCKED` |
| Средний щелчок | `ACTIVATION=MiddleClick` |
| Панель быстрых действий | `QUICK=VISIBLE`, затем `QUICK=CLOSED` (клавиша Esc) |
| Автоматический трей-сеанс | `TRAY_AUTO=PASS RC=0` |
| Возврат временного префикса | `MANIFEST=MATCH FILES=631`, `RESTORE=PASS` |

Временный значок регистрируется в трее (trayer) в собственных Xvfb/D-Bus; средний щелчок открывает
панель быстрых действий, Esc закрывает её; после прогона исходная установка восстановлена точно
(631 файл). Домашний каталог, X11 и шина принадлежали стенду.

## Изоляция и отсутствие изменений

Установка X11-инструментов выполнялась только внутри одноразовой копии VM с сетью, после чего копия
выключена и тесты проведены без сетевого адаптера. Рабочие службы, конфигурации и desktop-сессия в
стенде не участвовали. На хосте выполнялась только закрепительная сверка исходников. Шлюз не
менялся: SHA-256 `/etc/xgw/config.toml` и `/etc/xgw/panel.json` те же, что до проверки; служба
`active`, `MainPID=2154`, `NRestarts=0`, `InvocationID` тот же, процесс Xray рабочий
(`MainPID=1791`, `NRestarts=0`). VM выключена штатно, ошибок ввода-вывода нет; одноразовые копии и
временные каталоги удалены, логи трёх фаз и JUnit сохранены локально.

## Вывод

Трей из принятого GUI-пакета `06fbbf65` работает в изолированном Xvfb-стенде: значок
регистрируется, средний щелчок открывает панель быстрых действий, Esc закрывает её, а временный
префикс возвращается к исходной установке побайтно по манифесту. Для рабочего стола и установки
действует отдельное окно; рабочий запуск Xray остаётся в согласованном окне.
