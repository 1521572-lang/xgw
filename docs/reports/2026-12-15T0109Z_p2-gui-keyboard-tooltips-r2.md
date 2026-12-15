# ThinkCentre · P2 · Немедленное закрытие подсказки F1

Повторная проверка подсказки F1 на главном экране, в настройках и во встроенном разделе после
исправления: подсказка F1 принадлежит окну XGW и исчезает сразу после Esc или ухода фокуса; второе Esc
закрывает активную панель; прежние подсказки при наведении и кнопка без подсказки проверены. Итог —
**`PASS`**: `BASELINE` воспроизводит прежний дефект (подсказка остаётся видимой после Esc), на
кандидате девять сценариев прошли **в трёх отдельных offscreen-прогонах (9/9 ×3) и в трёх отдельных
X11-сессиях (9/9 ×3)**, полный `DASHBOARD` 35/35, `WINDOW` 8/8, `SIDEBAR` 18/18. Пакет `362c25dd` и
рабочий шлюз в прогоне не участвовали.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-keyboard-tooltips-r2-2026-12-15-b8c00f55` |
| SHA ТЗ (коммит публикации карточки) | `bb1c943269de822b93689113f199437a8229731a` |
| Последний отчёт очереди | `f3f5b4931f97b57115165f7276c6d34f1d25f1f5` — предок ТЗ |
| Кандидат | `b8c00f55e90f5944ad0f2a63f5e3d90ece689fa3` |
| Родитель и предок бандла | `ca008edd8538dd5cca17accfd5e13b76cfd0db82` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/test/p2-gui-keyboard-tooltips-r2-20261215` — `list-heads` = кандидат |
| SHA-256 бандла | `cb866e95cdf10c72fc0a8c18783bef0df5e0d100b93a274a53572945efdf57ca` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до и после VM |
| Хост / гость | Ubuntu 24.04.5, amd64; гость на одноразовой копии принятого qcow2, ядро `6.8.0-155-generic`, тесты — без сетевого адаптера (только `lo`) |
| Версии | Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2 (QtSvg доступен); `xvfb 2:21.1.12-1ubuntu1.9`, `xauth`, D-Bus; `boot_id` `475db3ab-5b65-4ea0-a6ba-723d3eaca31e` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно `tests/test_vpn_ui_dashboard.py`, `vpn_ui/theme/qss_builder.py`, `vpn_ui/xgw/window.py`; `sources.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и повторно после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `BASELINE` | **PASS (дефект воспроизведён)** | код 1: `test_f1_shows_focused_control_help[home]` — подсказка показана, но после Esc падает `assert not tip.isVisible()` (`tests/test_vpn_ui_dashboard.py:493`) |
| `TOOLTIPS` | **PASS** | три отдельных offscreen-прогона: 9/9, 9/9, 9/9 (0 skipped) |
| `DASHBOARD` | **PASS** | 35 passed, 0 skipped — включает прежние шесть сценариев клавиатурного фокуса |
| `WINDOW` | **PASS** | 8 passed, 0 skipped |
| `SIDEBAR` | **PASS** | 18 passed, 0 skipped |
| `X11` | **PASS** | три отдельных Xvfb-сессии с Qt xcb (`xvfb-run` + `dbus-run-session`): 9/9, 9/9, 9/9 |

## Сценарии подсказки

| Сценарий | offscreen ×3 | X11 ×3 |
| --- | --- | --- |
| `test_f1_shows_focused_control_help[home]` | PASS | PASS |
| `test_f1_shows_focused_control_help[settings]` | PASS | PASS |
| `test_f1_shows_focused_control_help[section]` | PASS | PASS |
| `test_f1_leaves_a_control_without_help_alone` | PASS | PASS |
| `test_f1_tooltip_closes_when_focus_moves` | PASS | PASS |
| `test_section_help_is_in_tooltips_only[566-dark]` | PASS | PASS |
| `test_section_help_is_in_tooltips_only[620-light]` | PASS | PASS |
| `test_section_help_is_in_tooltips_only[720-dark]` | PASS | PASS |
| `test_section_help_is_in_tooltips_only[1002-light]` | PASS | PASS |

Подтверждено: F1 на всех трёх поверхностях показывает подсказку активной кнопки; подсказка исчезает
сразу после первого Esc; второе Esc выполняет прежний выход из панели; при переходе фокуса (Tab)
подсказка закрывается; фокус остаётся на кнопке; на кнопке без подсказки F1 ничего не открывает;
прежние подсказки при наведении сохранены в обеих темах и на обычной/узкой ширине. В предыдущем
проходе (`f3f5b493`) падение было нестабильным (`home`/`settings`/`section` в разных прогонах); в
нынешних шести повторах ни одного падения.

## Изоляция и отсутствие изменений

Принятый образ не содержал `xvfb`; она (и зависимости xcb — `libxcb-cursor0`, `libxcb-xinerama0`,
`x11-utils`; `xauth` и D-Bus уже были) установлена из подписанных репозиториев Ubuntu только внутри
одноразовой копии с сетью, после чего копия выключена и проверки проведены без сетевого адаптера.
Тесты выполнялись под обычным пользователем; пакет `362c25dd`, рабочие службы и конфигурация шлюза не
участвовали. Шлюз не менялся: SHA-256 `/etc/xgw/config.toml` и `/etc/xgw/panel.json` те же, что до
проверки; служба `active`, `MainPID=2154`, `NRestarts=0`, `InvocationID` тот же, процесс Xray рабочий
(`MainPID=1791`, `NRestarts=0`). VM выключена штатно, ошибок ввода-вывода нет; одноразовые копии и
временные каталоги удалены, логи и JUnit сохранены локально.

## Вывод

Исправление работает: подсказка F1 принадлежит окну XGW, показывается на главном экране, в настройках
и во встроенном разделе, немедленно закрывается по Esc и при уходе фокуса, второе Esc закрывает
панель, кнопка без подсказки остаётся без действий, а прежние подсказки по наведению сохранены. Все
девять сценариев стабильно проходят в трёх offscreen- и трёх X11-прогонах; полные Qt-группы зелёные.
Кандидат `b8c00f55` готов к дальнейшей приёмке.
