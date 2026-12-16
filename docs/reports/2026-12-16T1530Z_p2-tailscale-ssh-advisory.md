# ThinkCentre · P2 · Предупреждение Tailscale SSH в xgw diag

Проверка `xgw diag` в отдельной Ubuntu 24.04 VM: для запущенного `tailscaled` ниже `1.104.4` с
подтверждённым `RunSSH: true` ожидается предупреждение `TS-2026-015`; версия берётся из `Version`
ответа `tailscale status --json`, поля `ClientVersion` и неизвестные значения `RunSSH` не влияют.
Итог — **`FAIL`**: `PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET` (13/13) и `SHUTDOWN` прошли, но
фаза **`REGRESSION`** завершилась кодом 1 — **6 failed, 149 passed**: шесть существующих тестов
диагностики в `tests/test_tailscale.py` падают с `AssertionError: неожиданная команда: tailscale
debug prefs` (`tests/fakesys.py:162`). Для рабочего шлюза — **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-tailscale-ssh-advisory-2026-12-16-f5b55b61` |
| SHA ТЗ (коммит публикации карточки) | `cecec65a0a4383bb120986babe3c8c51d866c26f` |
| Предыдущий отчёт очереди | `a84c2df1e05a1c1340d7499508ab007d135451a7` — предок ТЗ (`2026-12-16T1505Z_p1-hotpath-optimizations.md`) |
| Кандидат | `f5b55b61a5367c571cc78925774fd82df9e91386` |
| Родитель и предок бандла | `9e41ec8be047ea641c565deb4b50f75b78c85347` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/tailscale-ssh-advisory-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `82b73c875111e8cf2c5e4d460ee5dc058afbb635fe95873ce570dd11f173dc51` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `e74007bd4bf7a0b88df987322383d4091f325eaf76e8a7a052c147d5a8bdc90c` — сверен в хосте и госте |
| SHA-256 parent.tar | `8bef12b22cd2b1cfac6d8fde90c36a362b49b6f9e5ca59a650dd1c3b308c5e33` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно `src/xgw/diag.py`, `src/xgw/tailscale.py`, `tests/test_tailscale.py` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; OpenSSL 3.0.13, iproute2 6.1.0; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `2e4498b2-a17b-4a28-b07b-bc229050433f` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно три файла; SHA-256 `candidate.tar` и `parent.tar` сверены на хосте и в госте (`sources.sha256` OK) |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `BASELINE` | **PASS (воспроизведение)** | родитель `9e41ec8b` с тестовым файлом кандидата: 2 failed, 0 passed, код 1 за 5,38 с; в `old` и `old-stamped` предупреждение отсутствует (`assert 0 == 1`), как и ожидалось |
| `TARGET` | **PASS** | 13 passed, 0 failed, 0 errors, 0 skipped за 3,65 с — все 13 параметризованных случаев, включая границу `1.104.4`, `1.106.5`, выключенный/строковый/отсутствующий SSH, повреждённые и недоступные prefs, отсутствие/неизвестный формат версии и остановленный daemon |
| `REGRESSION` | **FAIL** | код 1: **6 failed, 149 passed**, 0 errors, 0 skipped за 58,68 с (JUnit 155 случаев, 6 падений); все шесть — существующие тесты `tests/test_tailscale.py`; ближайшее диагностическое сообщение: `tests/fakesys.py:162: AssertionError: неожиданная команда: tailscale debug prefs` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~7,3 с |

## Воспроизведение и поведение предупреждения

На родителе `9e41ec8b` (без `_tailscale_ssh`) оба сценария новой проверки падают по утверждениям, без
ошибок импорта и фикстур:

| Сценарий `BASELINE` | Первая причина отказа |
| --- | --- |
| `test_diag_tailscale_ssh_session_memory_warning[old]` (Version `1.104.3`, `RunSSH: true`) | `tests/test_tailscale.py:533`: `assert len(warnings) == int(expected is not None)` → `AssertionError: assert 0 == 1` (предупреждения `Tailscale: SSH` нет) |
| `test_diag_tailscale_ssh_session_memory_warning[old-stamped]` (`1.104.1-t1234abcd-g5678abcd`, `RunSSH: true`) | `tests/test_tailscale.py:533`: `AssertionError: assert 0 == 1` (предупреждения нет; ожидается версия `1.104.1`) |

Кандидат `f5b55b61` проходит все 13 случаев `TARGET`:

| Случай | Версия / backend / prefs | Наблюдение (по утверждениям теста) |
| --- | --- | --- |
| `old` | `1.104.3`, `Running`, `{"RunSSH": true}` | **WARN** `Tailscale: SSH`: «в tailscaled 1.104.3 включён Tailscale SSH с риском исчерпания памяти (TS-2026-015)», совет «обновите Tailscale до 1.104.4 или новее»; ровно один вызов `tailscale debug prefs` |
| `old-stamped` | `1.104.1-t1234abcd-g5678abcd`, `Running`, `{"RunSSH": true}` | **WARN** с версией `1.104.1`; ровно один вызов `debug prefs`; суффикс `-t…-g…` разобран |
| `fixed` | `1.104.4`, `Running` | предупреждения нет; `debug prefs` не вызывается |
| `fixed-stamped` | `v1.104.4-t1234abcd`, `Running` | предупреждения нет; вызова нет (граница исправленной версии) |
| `newer` | `1.106.5`, `Running` | предупреждения нет; вызова нет |
| `ssh-off` | `1.104.3`, `Running`, `{"RunSSH": false}` | предупреждения нет; один вызов `debug prefs` |
| `ssh-missing` | `1.104.3`, `Running`, `{}` | предупреждения нет; один вызов |
| `ssh-string` | `1.104.3`, `Running`, `{"RunSSH": "true"}` | предупреждения нет (строка не `True`); один вызов |
| `prefs-invalid` | `1.104.3`, `Running`, `not json` | предупреждения нет; один вызов |
| `prefs-denied` | `1.104.3`, `Running`, `CommandError("private detail")` | предупреждения нет; один вызов; текст `private detail` не попал ни в одну проверку |
| `version-missing` | `Version` отсутствует, `Running` | предупреждения нет; `debug prefs` не вызывается |
| `version-unknown` | `1.104.4-rc1`, `Running` | предупреждения нет; вызова нет (версия не распознана) |
| `stopped` | `1.104.3`, `Stopped` | предупреждения нет; вызова нет |

`ClientVersion.LatestVersion = "1.106.6"` во всех случаях не подавляет предупреждение: используется
локальная `Version` демона. `RunSSH` учитывается только как строгий `true`; при недоступных/битых prefs
остальная диагностика Tailscale продолжает работать, а ошибка чтения prefs в предупреждения не
попадает.

## Провал фазы REGRESSION: причина и ближайшая диагностика

`REGRESSION` (`tests/test_tailscale.py`, `tests/test_tailscale_t2.py`, `tests/test_diag.py`) завершился
кодом 1: **6 failed, 149 passed** за 58,68 с. По модулям: `test_tailscale` — 59 passed / 6 failed из 65,
`test_tailscale_t2` — 28/28, `test_diag` — 62/62.

| Упавший тест `tests/test_tailscale.py` | Ближайшее сообщение |
| --- | --- |
| `test_diag_service_state` | `tests/fakesys.py:162: AssertionError: неожиданная команда: tailscale debug prefs` |
| `test_tailscale_status_diag_separates_control_plane_from_backend` | то же |
| `test_diag_fails_when_tailscale_runs_without_the_exceptions` | то же |
| `test_diag_path_by_netcheck` | то же |
| `test_diag_cgnat_from_the_provider` | то же |
| `test_diag_override_local_dns` | то же |

Цепочка у всех шести: `src/xgw/diag.py:1243` (`_tailscale`) → `src/xgw/diag.py:1265`
(`_tailscale_ssh`) → `src/xgw/tailscale.py:338` (`prefs` → `runner(["tailscale", "debug", "prefs"],
timeout=10.0)`) → `tests/fakesys.py:162` (`FakeSystem._tailscale`). Причина: существующие тесты
диагностики используют `Box.tailscaled()` с версией по умолчанию `1.104.1` (ниже `1.104.4`) и штатный
`FakeSystem`, который умеет отвечать только на `tailscale status --json` и `tailscale netcheck`. Новый
код кандидата при `Running` и старой версии вызывает `tailscale debug prefs`, а `FakeSystem._tailscale`
на неизвестную команду поднимает `AssertionError`. Новый тест кандидата использует собственный runner с
обработкой `debug prefs`, но существующие тесты и `tests/fakesys.py` не обновлены; в результате штатный
смежный прогон диагностики и Tailscale не проходит. Ожидаемый карточкой `REGRESSION` код `0` не
достигнут; фаза **`REGRESSION` — FAIL**.

## Условия, завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), с отдельным журналом последовательной консоли с начала загрузки; QEMU ожидался тем
же Bash, который его запустил. Дополнительная подготовка зависимостей не потребовалась: в образе уже
есть Python 3.12, системные PyQt6/QtSvg, OpenSSL, iproute2 и venv с pytest 8.4.2; тесты выполнялись в
offscreen-режиме, X11/Xvfb не использовались. Входные `candidate.tar`, `parent.tar` и `sources.sha256`
переданы на отдельном диске; после прогона их SHA-256 на диске совпали с закреплёнными, `sources.sha256`
проверен повторно — входы не изменялись.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 15:25:20 UTC,
`reboot: Power down` примерно через 7,3 с (метки ядра 152,28 → 159,59 с), QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 0,82 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в
журнале прогона нет. Ограничение 120 с не сработало, общий сторож 1200 с не сработал; от запуска QEMU
до выключения — около 2 мин 47 с. Логи и JUnit всех трёх прогонов сохранены локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет. Для
рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменный диск и временные каталоги
удалены; логи и JUnit сохранены локально.

## Вывод

Кандидат `f5b55b61` реализует предупреждение `TS-2026-015` для `tailscaled` ниже `1.104.4` с
подтверждённым `RunSSH: true`: `TARGET` проходит 13/13, включая границы версий, суффиксы сборки,
`RunSSH` не-`bool`, повреждённые/недоступные prefs и остановленный daemon; родитель `9e41ec8b`
воспроизводит два ожидаемых отказа (`old`, `old-stamped`). Однако фаза **`REGRESSION` FAIL**: 6
существующих тестов `tests/test_tailscale.py` падают с `AssertionError: неожиданная команда: tailscale
debug prefs` (`tests/fakesys.py:162`), потому что новый вызов `tailscale debug prefs` не учтён в
существующих заглушках; `REGRESSION` завершился кодом 1 вместо ожидаемого 0. Итог приёмки — **`FAIL`**
по фазе `REGRESSION`; гость завершён штатно (`SHUTDOWN=PASS`); рабочий шлюз не затронут —
**`APPLY=SKIPPED`**.
