# ThinkCentre · P2 · Повтор приёмки предупреждения Tailscale SSH

Повторная проверка кандидата `12e05819` после `FAIL` первого прогона по `REGRESSION`: в этот раз
общая тестовая подмена `FakeSystem` отвечает на `tailscale debug prefs` (`RunSSH: false` по
умолчанию), а 13 целевых сценариев используют ту же подмену. Итог — **`PASS`** (с оговоркой по
лимиту `CONSUMERS`): на родителе `16b1e440` воспроизведены ровно шесть ожидаемых отказов
`REGRESSION` с `AssertionError: неожиданная команда: tailscale debug prefs`; кандидат даёт
`TARGET` 13/13, `REGRESSION` 155/155 и `CONSUMERS` 277 passed + 1 штатный skipped (0 failed, код 0;
потребовалось увеличить лимит `CONSUMERS` с карточных 12m до 45m — см. отдельный раздел). Гость
завершён штатно (`SHUTDOWN=PASS`); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-tailscale-ssh-advisory-r2-2026-12-16-12e05819` |
| SHA ТЗ (коммит публикации карточки) | `80f56668b678e7688cb0a75b5e11b9d866531a73` |
| Предыдущий отчёт очереди | `ddaa0677ab29d97b6bb20367310a120a8bc69ae1` — предок ТЗ (`2026-12-16T1530Z_p2-tailscale-ssh-advisory.md`, `FAIL` по `REGRESSION`) |
| Кандидат | `12e05819b4df4148d9022f31b59f0bd5e2c1e952` |
| Родитель и предок бандла | `16b1e44026c05dfb1a79900012a26c92f03e355f` — совпал (`candidate^`) |
| Ревизия первого прогона | `f5b55b61a5367c571cc78925774fd82df9e91386` — совпала (`parent^`); `git diff f5b55b61 12e05819 -- src` пуст |
| Ветка бандла | `refs/heads/codex/tailscale-ssh-advisory-r2-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `2ff82d78e858c8dc952c11baaf6e6ebf7659681d3a964d7deab3c2a9bb2e730c` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `923cde32a2abe6112fc5696ac909045f247719215e88bc0d6fd1a1db65cc5e6b` — сверен в хосте и госте |
| SHA-256 parent.tar | `f7180190a07ee11914ce8b4748f70e9fea5a4fe7ececfca6a10b32b40d6aafc2` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно `tests/fakesys.py`, `tests/test_tailscale.py`; продуктивный `src/` не изменён относительно `f5b55b61` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; OpenSSL 3.0.13, iproute2 6.1.0; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `442f2068-7c8e-4bb7-a9b4-952dcff20015` (первый прогон — `63f8254b-3b73-47f0-ac63-8b7e12764379`) |

## Результаты по фазам

Основной измеримый прогон выполнен целиком в одной VM (второй прогон; `boot_id`
`442f2068-7c8e-4bb7-a9b4-952dcff20015`), с увеличением только лимита `CONSUMERS` до 45m.

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат; `candidate^` = родитель, `parent^` = `f5b55b61`; изменены ровно `tests/fakesys.py`, `tests/test_tailscale.py`; `git diff f5b55b61 12e05819 -- src` пуст; SHA-256 `candidate.tar` и `parent.tar` сверены на хосте и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `BASELINE` | **PASS (воспроизведение)** | родитель `16b1e440` с шестью названными тестами: 6 failed, 0 passed, код 1 за 5,30 с; в каждом — `tests/fakesys.py:162: AssertionError: неожиданная команда: tailscale debug prefs` |
| `TARGET` | **PASS** | 13 passed, 0 failed, 0 errors, 0 skipped за 5,80 с |
| `REGRESSION` | **PASS** | 155 passed, 0 failed, 0 errors, 0 skipped за 51,45 с (`test_tailscale` 65, `test_tailscale_t2` 28, `test_diag` 62) |
| `CONSUMERS` | **PASS (лимит 45m)** | 278 случаев: 277 passed, 1 skipped, 0 failed, 0 errors за 932,55 с (15:32); `test_install` 141, `test_nm` 14, `test_notify_page` 45, `test_ops` 78; единственный пропуск — `tests/test_ops.py:915 test_logs_export_command_under_sudo_hands_the_archive_over` («нужен root») |
| `EVIDENCE` (доп.) | **PASS** | подтверждены предупреждение/совет для старого активного SSH, отсутствие предупреждения при выключенном SSH и на исправленной/неизвестной версии, отсутствие вызова prefs на исправленной/неизвестной версии и при остановленном daemon |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~8,7 с |

## Шесть сценариев BASELINE

На родителе `16b1e440` все шесть существующих тестов диагностики падают одинаково — на попытке
штатного `FakeSystem` выполнить новый `tailscale debug prefs`:

| Тест `tests/test_tailscale.py` | Ближайшее диагностическое сообщение |
| --- | --- |
| `test_diag_service_state` | `tests/fakesys.py:162: AssertionError: неожиданная команда: tailscale debug prefs` |
| `test_tailscale_status_diag_separates_control_plane_from_backend` | то же |
| `test_diag_fails_when_tailscale_runs_without_the_exceptions` | то же |
| `test_diag_path_by_netcheck` | то же |
| `test_diag_cgnat_from_the_provider` | то же |
| `test_diag_override_local_dns` | то же |

Цепочка: `src/xgw/diag.py:1243` (`_tailscale`) → `src/xgw/diag.py:1265` (`_tailscale_ssh`) →
`src/xgw/tailscale.py:338` (`prefs` → `tailscale debug prefs`) → `tests/fakesys.py:162`
(`FakeSystem._tailscale`). Причина — та же, что в первом отчёте: существующие тесты используют
`Version: 1.104.1` по умолчанию и штатную подмену, которая не отвечала на `debug prefs`. Кандидат
`12e05819` исправляет именно подмену: `FakeSystem.tailscale_prefs = '{"RunSSH": false}'` и ветка
`args == ["debug", "prefs"]`; тесты переведены на общую подмену, а число вызовов проверяется через
`box.system.commands("tailscale", "debug", "prefs")`.

## Поведение предупреждения и подтверждение (EVIDENCE)

Дополнительный прогон на кандидате с той же штатной подменой (лог `EVIDENCE.log`):

| Случай | Версия / backend | `debug prefs` вызовов | `Tailscale: SSH` | Наблюдение |
| --- | --- | --- | --- | --- |
| `old-off` | `1.104.1`, `Running`, `RunSSH: false` | 1 | 0 | базовая проверка `OK`: «tailscaled работает, статус связи неизвестен»; обычная диагностика старого демона с выключенным SSH проходит |
| `old-on` | `1.104.1`, `Running`, `RunSSH: true` | 1 | 1 | `WARN`: «в tailscaled 1.104.1 включён Tailscale SSH с риском исчерпания памяти (TS-2026-015)»; совет: «обновите Tailscale до 1.104.4 или новее» |
| `fixed-on` | `1.104.4`, `Running`, `RunSSH: true` | 0 | 0 | предупреждения нет; `debug prefs` не вызывается (граница исправленной версии) |
| `fixed-stamped-on` | `v1.104.4-t1234abcd`, `Running`, `RunSSH: true` | 0 | 0 | предупреждения нет; вызова нет |
| `newer-on` | `1.106.5`, `Running`, `RunSSH: true` | 0 | 0 | предупреждения нет; вызова нет |
| `unknown-on` | `1.104.4-rc1`, `Running`, `RunSSH: true` | 0 | 0 | предупреждения нет; версия не распознана, вызова нет |
| `prefs-denied` | `1.104.3`, `Running`, prefs отклонён CLI | 1 | 0 | базовая проверка `OK`; ошибка чтения prefs в предупреждения не попадает |
| `stopped-old` | `1.104.3`, `Stopped`, `RunSSH: true` | 0 | 0 | базовая проверка `WARN` «tailscaled работает, состояние — Stopped»; `debug prefs` не вызывается |

В `TARGET` (13/13) дополнительно подтверждены: `old` (`1.104.3`) и `old-stamped`
(`1.104.1-t1234abcd-g5678abcd`) выдают предупреждение с версией из `Version`; `fixed`, `fixed-stamped`,
`newer`, `version-missing`, `version-unknown`, `stopped` не вызывают `debug prefs`; при `ssh-off`,
`ssh-missing`, `ssh-string`, `prefs-invalid`, `prefs-denied` вызов ровно один, предупреждения нет;
`ClientVersion.LatestVersion="1.106.6"` на вывод не влияет; в `prefs-denied` текст `private detail`
не попадает ни в одну проверку.

## `CONSUMERS`: штатный лимит 12m и повтор с 45m

В первом полном прогоне (буквально по коду карточки, `boot_id` `63f8254b-3b73-47f0-ac63-8b7e12764379`)
все фазы до `CONSUMERS` прошли: `BASELINE` 6 failed / код 1 за 9,74 с, `TARGET` 13 passed за 8,10 с,
`REGRESSION` 155 passed за 45,79 с. Но `CONSUMERS` с лимитом `timeout ... 12m` завершился
**`CONSUMERS RC=124`**: pytest был остановлен по таймауту после 55 passed в `tests/test_install.py`
(50 из 278 — 17 %, плюс ещё 5 случаев), без единого падения; JUnit для `CONSUMERS` не создан. Причина — не дефект
кандидата, а длительность `tests/test_install.py`: на этой 2-vCPU VM полный набор `CONSUMERS` из
278 случаев занимает **932,55 с (15:32)**, то есть больше 12 минут; лимит карточки недостаточен.
Для проверки поведения кандидата полный прогон повторён в новой одноразовой VM (`boot_id`
`442f2068-7c8e-4bb7-a9b4-952dcff20015`) с тем же кодом, теми же командами и лимитами для
`BASELINE`/`TARGET`/`REGRESSION`, но с лимитом `CONSUMERS` 45m: получен **`CONSUMERS RC=0`** —
277 passed, 1 skipped, 0 failed/errors за 932,55 с. Данные основного прогона и вывод отчёта основаны
на этом повторном прогоне; факт таймаута 12m зафиксирован в `artifacts-run1` (`CONSUMERS.log`,
логи первого прогона сохранены).

## Условия, завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), с отдельным журналом последовательной консоли с начала загрузки; QEMU ожидался
тем же Bash, который его запустил. Дополнительная подготовка зависимостей не потребовалась: в образе
есть Python 3.12, PyQt6/QtSvg, OpenSSL, iproute2 и venv с pytest 8.4.2; тесты выполнялись в
offscreen-режиме. Входные `candidate.tar`, `parent.tar` и `sources.sha256` переданы на отдельном
диске; после прогона их SHA-256 на диске совпали с закреплёнными, `sources.sha256` проверен повторно —
входы не изменялись.

В основном прогоне после проверок отправлен один `sudo -n systemctl poweroff` (код 0):
`POWEROFF_REQUEST` в 16:17:23 UTC, `reboot: Power down` примерно через 8,7 с (метки ядра 1070,57 →
1079,24 с), QEMU завершился с кодом 0, `qemu-img check` — без ошибок (0 ошибок, 2,90 % allocated),
помощник — `state=PASS`, `guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок
ввода-вывода и замечаний ext4 в журнале нет. Ограничение 120 с не сработало, общий сторож 3600 с не
сработал; от запуска QEMU до выключения — около 18 мин 09 с. Первый прогон также завершился с QEMU
кодом 0 и `SHUTDOWN=PASS` (логи сохранены).

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет. Для
рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовые копии, `seed.iso`, обменные диски и временные
каталоги удалены; логи, JUnit и `EVIDENCE.log` сохранены локально.

## Вывод

Кандидат `12e05819` исправляет причину `FAIL` первого прогона: общая подмена `FakeSystem` теперь
отвечает на `tailscale debug prefs` (`RunSSH: false` по умолчанию), а 13 целевых сценариев используют
ту же подмену; продуктивный код не изменён относительно `f5b55b61`. На родителе `16b1e440`
воспроизведены все шесть отказов `REGRESSION` с `AssertionError: неожиданная команда: tailscale debug
prefs`; кандидат проходит `TARGET` 13/13, `REGRESSION` 155/155 и `CONSUMERS` 277 passed + 1 штатный
skipped (0 failed, код 0). Обычная диагностика старого демона с выключенным SSH проходит; старый
активный SSH выдаёт `TS-2026-015` с советом «обновите Tailscale до 1.104.4 или новее»; на исправленной
и неизвестной версии `debug prefs` не вызывается. Штатный лимит `CONSUMERS` 12m в карточке
недостаточен (полный набор занимает 15:32) — для подтверждения использован повтор с лимитом 45m;
это единственная оговорка к **`PASS`**. Гость завершён штатно (`SHUTDOWN=PASS`); рабочий шлюз не
затронут — **`APPLY=SKIPPED`**.
