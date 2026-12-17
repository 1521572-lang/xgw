# ThinkCentre · P2 · Клавиатурная навигация вкладок серверов веб-панели

Проверка вкладок «Подписки» и «Бесплатные серверы»: стрелки влево/вправо, Home и End
перемещают фокус, Enter и пробел открывают выбранную вкладку как щелчок мышью; до
активации сохраняются прежняя панель, прежний выбор и прежние запросы; Tab переводит фокус
к содержимому открытой панели. Проверка выполнена в новой одноразовой VM Ubuntu 24.04 без
сетевого адаптера; установка на шлюз не выполнялась. `PIN`/`IMAGE`/`PACKAGES` — PASS;
`TARGET` 1/1 (Node-фильтр по имени теста, остальные 39 пропущены фильтром),
`NODE` 53/53, `REGRESSION` 341/341 без пропусков; `BROWSER=BLOCKED` — в госте отсутствуют
Firefox и Python-модуль `playwright` (на хосте Python с `playwright` также нет), поэтому
реальный браузерный сценарий Playwright не запускался. Гость выключен штатно; рабочий шлюз
не затрагивался. Итог — **`PASS`** (с `BROWSER=BLOCKED` по допустимой причине); для шлюза
**`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-server-tabs-2026-12-17-d60bcda8` |
| SHA ТЗ (коммит публикации карточки) | `3d002a7c2d75aa5359c94f716cfcf9ec4f8b7d19` |
| Предыдущий отчёт очереди | `c2446d47cd57dc88d1c65b947a60d385236e0f48` — `2026-12-17T0925Z_p1-release-archive-rollback-r2.md`, входит в ТЗ |
| Кандидат | `d60bcda8d342248fd879460c89db259d92fe3f3d` |
| Родитель и предок бандла | `3813c835d623d01432e82e911d01905f2371776f` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/panel-server-tabs-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `67129c842b6e21c3d447398ebe83d1ad99d967ab279dfc87095ce575eabfa5fd` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `c8fb7ff315351e969349fca5cb32f02f55287318a896e679d82cd6d8c541bb53` — сверен на хосте и в госте |
| SHA-256 списка изменённых путей | `4665c2d0ce89995342d83bfc9a4152a2d5c1462d1e0768c44323a32bab045e54` — ровно 3 файла: `src/xgw/ui/app.js`, `src/xgw/ui/index.html`, `tests/test_panel_reads_web.cjs` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2, Node.js `v18.19.1` (`/usr/bin/node`); `qemu-img` 8.2.2; `boot_id` `beee20ca-7522-4434-b0c0-b3a139f53b16` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей, ровно 3 ожидаемых файла; SHA-256 `candidate.tar` и `sources.sha256` сверены на хосте и в госте (до и после прогона) |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` одноразовой копии — 0 ошибок, 0,91 % allocated |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; гость без сетевого адаптера (единственный интерфейс — `lo`) |
| `TARGET` | **PASS** | Node-тест по фильтру `server tabs move focus`: `collected`/`tests` 40, **1 passed**, 0 failed, **39 skipped** (только по `--test-name-pattern`), `TARGET RC=0`; выбранный тест — `server tabs move focus separately from activation and restore the active tab stop` |
| `NODE` | **PASS** | `node --test tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs`: 53 passed, 0 failed, 0 skipped, `NODE RC=0`; Node.js `v18.19.1` в гостевой VM (`/usr/bin/node`), запуск в госте |
| `REGRESSION` | **PASS** | 341 passed, 0 failed, 0 errors, **0 skipped** за 274,44 с: `test_panel.py` 261, `test_zapret2_panel.py` 80; JUnit: 341 тест, 0 ошибок/пропусков; `REGRESSION RC=0` |
| `BROWSER` | **`BLOCKED`** | реальный сценарий Playwright/Firefox не запускался: в госте `FIREFOX_BIN=missing`, `PLAYWRIGHT[$TEST_PY]=False`, `PLAYWRIGHT[/usr/bin/python3]=False`; на хосте `python3 -c 'import playwright'` даёт `ModuleNotFoundError: No module named 'playwright'` (Python с Playwright отсутствует). Первая причина — нет Python с установленным Playwright и доступного Firefox в госте |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU завершился с кодом 0; `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от `POWEROFF_REQUEST` (09:50:27Z) до `reboot: Power down` около 6 с; от запуска QEMU до выхода около 6 мин 52 с |
| `APPLY` | **`SKIPPED`** | установочное окно не открывалось; рабочий шлюз только читался и не менялся |

Первая незавершённая фаза — `BROWSER`; причина указана выше (отсутствие Playwright/Firefox);
остальные фазы завершены.

## Что проверяет кандидат и итоги прогона

Кандидат меняет `src/xgw/ui/app.js`, `src/xgw/ui/index.html` и
`tests/test_panel_reads_web.cjs` (3 файла). В `app.js` введён закрытый список
`SERVER_TABS = ["subs", "pool"]`, функция `setTabStop()` поддерживает roving `tabindex`
(0 у активной вкладки, −1 у остальных); обработчик `keydown` на `tablist` обрабатывает
`ArrowLeft`, `ArrowRight`, `Home`, `End` без активации панели (стрелки зациклены, Home/End
переводят на первую/последнюю вкладку, модификаторы и `defaultPrevented` игнорируются),
`focusout` за пределы `tablist` возвращает `tabindex` активной вкладке. Активация остаётся
на штатных кнопках (`click`, Enter/пробел браузером), `aria-selected` и видимость панелей
меняет только `showTab()`. В `index.html` вкладкам заданы `tabindex` (0/−1), панелям —
`tabindex="0"`, `aria-labelledby` привязан к кнопкам вкладок.

Новый Node-тест `server tabs move focus separately from activation and restore the active
tab stop` подтверждает: `End`/`ArrowRight`/`ArrowLeft`/`Home` перемещают фокус и меняют
`tabindex`, но не `aria-selected`, не панели, не `localStorage` и не порождают запросов;
`ArrowDown` и `End` с `Ctrl` игнорируются; `focusout` возвращает `tabstop` активной вкладке;
клик по `tab-pool` активирует панель и вызывает `/api/pool`.

Итоги Node-проверок в госте (Node.js `v18.19.1`, `/usr/bin/node`): целевой фильтр — 1
passed / 0 failed / 39 skipped-by-pattern; полный `NODE` — 53 passed / 0 failed / 0 skipped.
Python-регрессия: `test_panel.py` 261 + `test_zapret2_panel.py` 80 = 341 passed, 0 failed,
0 skipped за 274,44 с.

Браузерная проверка `BROWSER=BLOCKED`: в госте `$TEST_PY` и `/usr/bin/python3` не содержат
модуль `playwright` (`PLAYWRIGHT=False`), `firefox` отсутствует (`FIREFOX_BIN=missing`);
на хосте также нет Python с `playwright` (`ModuleNotFoundError: No module named
'playwright'`), поэтому задать `BROWSER_PY` на имеющийся Python с Playwright и запустить
сценарий C невозможно. Фактический браузерный прогон в Firefox не выполнялся; вывод о
клавиатурной навигации основан на Node-тестах обработчиков и Python-регрессии.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера
(единственный интерфейс — `lo`), x86_64, с последовательным журналом с начала загрузки;
QEMU ожидался тем же Bash, который его запустил. `candidate.tar` и `sources.sha256`
переданы на отдельном диске только для чтения; после прогона их SHA-256 сверены повторно;
входы не изменялись. Сеть в госте не использовалась.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в
09:50:27Z, `reboot: Power down` примерно через 6 с; QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 0,91 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0. Логи, JUnit
(`REGRESSION.xml`), `TARGET.log`, `NODE.log`, `PACKAGES.log` и `versions.txt` сохранены
локально; журнал последовательной консоли сохранён полностью.

Рабочий шлюз в проверке не менялся: контрольные суммы его конфигурационных файлов и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали до и после; таймеры, очереди, unit-файлы и файлы шлюза не
изменялись. Одноразовая копия, `seed.iso`, обменный диск, распакованный кандидат и
временные каталоги удалены. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `d60bcda8` реализует клавиатурную навигацию вкладок серверов: стрелки/Home/End
перемещают фокус отдельно от активации, Enter/пробел активируют вкладку, Tab переходит к
содержимому панели, до активации запросы и выбор не меняются. `TARGET` 1/1 (39 skipped
фильтром), `NODE` 53/53, Python `REGRESSION` 341/341 без пропусков; `PIN`/`IMAGE`/
`PACKAGES` PASS. `BROWSER=BLOCKED` по фактической причине — в госте и на хосте отсутствует
Python с Playwright (в госте также нет Firefox), поэтому реальный браузерный прогон не
выполнялся. Гость выключен штатно (`SHUTDOWN=PASS`); рабочий шлюз не затронут —
**`APPLY=SKIPPED`**. Итог — **`PASS`** с оговоркой `BROWSER=BLOCKED`.
