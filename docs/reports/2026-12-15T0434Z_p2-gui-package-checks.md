# ThinkCentre · P2 · Воспроизводимая проверка установленного GUI

Повторная проверка принятого архива `19211a67` с уточнённой процедурой: точные идентификаторы
тестов вместо `-k`, каталог с «f1» в имени, и проверка поведения стенда трея при пропуске первого
среднего щелчка и при пропуске всех щелчков. Итог — **`PASS`**: `PACKED_DASHBOARD` 16/16 и
`PACKED_POLL` 6/6 из установленного префикса, префикс точно восстановлен; `BASELINE` (родительский
стенд) корректно падает при пропуске первого щелчка, новый стенд восстанавливается вторым щелчком,
при пропуске всех щелчков отказывает после трёх попыток без открытия панели, три обычных прохода
проходят штатно. Раскрыты две технические детали: `xvfb-run` вернул код 5 при очистке временного
каталога в сеансе ALL-DROPPED (обёртка стенда при этом дала ожидаемый код 1), и после принудительного
выключения VM в журнал попала одна ошибка записи на `vda`.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-package-checks-2026-12-15-eed9659b` |
| SHA ТЗ (коммит публикации карточки) | `f28af97fa80b618e6134682e3cfa64301b3d90ed` |
| Последний отчёт очереди | `0c8b7955c7d698991de7fb079992bb93d5df3dfc` — предок ТЗ |
| Кандидат стенда | `eed9659bdb4696fcdf3129c544b067d8dd6eaa14` — изменён ровно `docs/helpers/gui_dashboard_session.py` |
| Родитель и предок бандла | `868b9d7d77cf841dc81c436876c4dc8a68011e01` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/test/p2-gui-package-checks-20261215` — `list-heads` = кандидат |
| SHA-256 бандла | `cac373034ce1d236a678677659e64401c3818aa2fb68a4d662e5c639b246dcb7` — `sha256sum --strict -c` OK, `bundle verify` OK |
| Принятый GUI | `19211a6708d009d82f5e04c1e9a07440332f0c7a`; SHA-256 архива `d1fd2587c8e8f4b9db5499dd008a8b298df1d5ece217f63874f21f6e2d5039dc` — сверен в госте |
| База временного префикса | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до и после VM |
| Версии | Python 3.12.3 (venv), pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `xvfb 2:21.1.12-1ubuntu1.9`, `trayer 1.1.8-4build2`, `xdotool 1:3.20160805.1-5build1`, `libxcb-cursor0 0.1.4-1build1`, `libxcb-xinerama0 1.15-1ubuntu2`, `x11-utils 7.7+6build2`, `xauth`, D-Bus `1.14.10-4ubuntu4.2`; `boot_id` `534081e3-c9ee-445d-89d4-26ab409f728e` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменён ровно `docs/helpers/gui_dashboard_session.py`; принятый архив `d1fd2587…` сверен; `inputs.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и повторно после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `PACKED_DASHBOARD` | **PASS** | `PACKED_DASHBOARD=PASS TESTS=16` — девять имён (F1 на трёх поверхностях, кнопка без подсказки, закрытие при уходе фокуса, наведение в 4 сочетаниях, фокус разделов/настроек и возврат, график после сворачивания) по точным node id; каталог `/tmp/xgw-package-f1-checks.vxUb6WAc` содержит «f1»; `IMPORTS=INSTALLED_PREFIX`; 16 passed, 0 skipped |
| `PACKED_POLL` | **PASS** | `PACKED_POLL=PASS TESTS=6` — 6 passed, 0 skipped |
| `CHECKS_RESTORE` | **PASS** | префикс возвращён к исходным байтам и режимам (`CHECKS_RESTORE=PASS`) |
| `BASELINE` | **PASS** | родительский стенд + drop-first: код 1, попыток 1, `TRAY_ICON=DOCKED`, `TRAY_AUTO=FAIL RC=1`, `RESTORE=PASS` |
| `RECOVERY` | **PASS** | кандидат + drop-first: попыток 2 (`TRAY_CLICK_ATTEMPT=1,2`), `ACTIVATION=MiddleClick`, `QUICK=VISIBLE`, `QUICK=CLOSED`, `TRAY_AUTO=PASS RC=0`, `RESTORE=PASS` |
| `ALL-DROPPED` | **PASS** | кандидат + drop-all: код 1, попыток 3, `TRAY_TIMEOUT=ACTIVATION ATTEMPTS=3`, `RESTORE=PASS`; `ACTIVATION`/`QUICK=VISIBLE` отсутствуют |
| `NORMAL-1..3` | **PASS** | три отдельных сеанса: код 0, попыток 1, `ACTIVATION=MiddleClick`, `QUICK=VISIBLE`, `QUICK=CLOSED`, `TRAY_AUTO=PASS RC=0`, `RESTORE=PASS` |

## Проверка установленного префикса

Каталог проверки намеренно содержал «f1» (`/tmp/xgw-package-f1-checks.vxUb6WAc`), а выбор тестов шёл
по точным node id — 9 имён для `PACKED_DASHBOARD` (16 параметризованных случаев) и файл
`tests/test_gui_poll.py` (6 случаев). Манифест временного префикса: 631 файл (база `1914cda3`) → 635
файлов (принятый архив) → 631 после возврата; импорты `xgw.gui.client`, `vpn_ui.theme.qss_builder` и
`vpn_ui.xgw.window` подтверждены из `opt/xgw/lib` префикса.

## Стенд трея и пропущенные щелчки

Обёртка `xdotool` в `PATH` считала попытки среднего щелчка и в режиме `drop-first` возвращала 0 без
события на первой попытке, в `drop-all` — на всех; остальные команды (включая Esc) шли в настоящий
`xdotool`.

| Проход | Стенд | Попыток | Сигнал Qt | Быстрые действия | Итог |
| --- | --- | --- | --- | --- | --- |
| `BASELINE` | родитель, drop-first | 1 | нет | не открылись | `TRAY_AUTO=FAIL RC=1`, `RESTORE=PASS` |
| `RECOVERY` | кандидат, drop-first | 2 | `MiddleClick` | `QUICK=VISIBLE` → `QUICK=CLOSED` | `TRAY_AUTO=PASS RC=0`, `RESTORE=PASS` |
| `ALL-DROPPED` | кандидат, drop-all | 3 | нет | не открылись | `TRAY_TIMEOUT=ACTIVATION ATTEMPTS=3`, обёртка — код 1, `RESTORE=PASS` |
| `NORMAL-1` | кандидат, pass | 1 | `MiddleClick` | `QUICK=VISIBLE` → `QUICK=CLOSED` | `TRAY_AUTO=PASS RC=0`, `RESTORE=PASS` |
| `NORMAL-2` | кандидат, pass | 1 | `MiddleClick` | `QUICK=VISIBLE` → `QUICK=CLOSED` | `TRAY_AUTO=PASS RC=0`, `RESTORE=PASS` |
| `NORMAL-3` | кандидат, pass | 1 | `MiddleClick` | `QUICK=VISIBLE` → `QUICK=CLOSED` | `TRAY_AUTO=PASS RC=0`, `RESTORE=PASS` |

Первый проход с обычным щелчком в новом стенде также отработал штатно; попытка засчитывается только
при сигнале `MiddleClick`, панель закрывается по Esc, после каждого прохода префикс возвращается к
исходным 631 файлу (`RESTORE=PASS`).

## Технические детали

- В сеансе `ALL-DROPPED` после `TRAY_TIMEOUT=ACTIVATION ATTEMPTS=3` `xvfb-run` сообщил
  `error: problem while cleaning up temporary directory` и вернул код 5; обёртка `gui_dashboard_prefix`
  напечатала `TRAY_AUTO=FAIL RC=5` и завершилась с кодом 1, как и ожидает карточка. На поведение
  (три попытки, отсутствие `ACTIVATION`/`QUICK=VISIBLE`, восстановление префикса) это не влияет.
- VM остановлена принудительно (`poweroff -f`) после `sync`; после строки `reboot: Power down` в
  журнал попала одна ошибка записи на `vda` (сектор 3334128). Артефакты извлечены корректно, хеш
  исходного qcow2 совпал; на результаты проверок это не влияет.

## Изоляция и отсутствие изменений

Принятый образ не содержал `xvfb`; она (и зависимости `trayer`, `xdotool`, `libxcb-cursor0`,
`libxcb-xinerama0`, `x11-utils`, `dbus-x11`; `xauth` и D-Bus были) установлена из подписанных
репозиториев Ubuntu только внутри одноразовой копии с сетью, после чего копия выключена и все проверки
проведены без сетевого адаптера. Тесты выполнялись под обычным пользователем в изолированном
временном префиксе; рабочий шлюз, службы и `/opt/xgw` хоста не участвовали. Шлюз не менялся: SHA-256
`/etc/xgw/config.toml` и `/etc/xgw/panel.json` те же, что до проверки; служба `active`, `MainPID=2154`,
`NRestarts=0`, `InvocationID` тот же, процесс Xray рабочий (`MainPID=1791`, `NRestarts=0`). Одноразовые
копии и временные каталоги удалены, логи и JUnit сохранены локально.

## Вывод

Уточнённая процедура работает: точные node id дают 16/16 в `PACKED_DASHBOARD` и 6/6 в `PACKED_POLL`
даже при каталоге с «f1»; временный префикс точно восстанавливается. Новый стенд трея корректно
обрабатывает пропуск первого щелчка (повтор через 1 с, `ACTIVATION=MiddleClick`, панель открывается и
закрывается по Esc), при пропуске всех трёх попыток отказывает без открытия панели, а три обычных
прохода в отдельных сеансах проходят штатно; родительский стенд при пропуске первого щелчка падает.
Кандидат `eed9659b` готов к дальнейшей приёмке.
