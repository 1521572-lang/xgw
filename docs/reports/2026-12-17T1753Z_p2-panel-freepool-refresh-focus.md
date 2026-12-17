# ThinkCentre · P2 · Фокус при обновлении списка FreePool

Проверка удержания клавиатурного фокуса на кнопке выбора участника FreePool при обновлении
данных. На родителе после обновления списка фокус с кнопки «Выбрать» теряется
(`POOL_FOCUS_BASELINE=REPRODUCED`), на кандидате `8f3f2203` фокус остаётся на той же кнопке
действия (`SAME_ACTION=PASS`), при исчезновении кнопки переходит на активную вкладку
(`FALLBACK=PASS`), а при уже перемещённом пользователем фокусе вне списка обновление его не
забирает (`OUTSIDE_FOCUS=PASS`); в сценарии кандидата подтверждены четыре GET `/api/pool` и
отсутствие POST (`NO_WRITES=PASS`). В обоих браузерах также прошли прежние проверки
клавиатурных вкладок, подсказок и статуса чтения `POOL_STATUS`, а также `NODE` 54/54 и
`REGRESSION` 341/341. `PIN`, `IMAGE`, `PACKAGES`, `NODE`, `REGRESSION`, `FIREFOX`,
`CHROMIUM`, `SHUTDOWN` — **PASS**; рабочий шлюз не менялся — **`APPLY=SKIPPED`**.
Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-freepool-refresh-focus-2026-12-17-8f3f2203` |
| SHA ТЗ (коммит публикации карточки) | `06a2027bba4b810f4f08ef4684f328d24f21b838` |
| Предыдущий отчёт очереди | `ecc3d574c52fc72ed0103e60bdb947a3b475d536` — `2026-12-17T1717Z_p1-panel-freepool-read-release.md`, входит в ТЗ |
| Кандидат | `8f3f22033e8e48cc0b64a9a625c856b8e82e7130` |
| Родитель и предок бандла | `c7748a508299e5069688e53252ecddb80ebf6afe` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/panel-freepool-refresh-focus-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `50c8740d9d61add771f83d0e521fd799fe7944ec5b2f8dd212a4ebee682ee443` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `880847192917a4dcf5106982114622ba5d9c07f599271b2201093b30cf39cf67` — сверен на хосте и в госте |
| SHA-256 parent.tar | `3bc2e3be8785acb61bca787339e62ba86da4085e0447691af7839d900ef884e8` — только `src/xgw/ui/index.html` и `src/xgw/ui/app.js`; сверен на хосте и в госте |
| SHA-256 списка изменённых путей | `1f712dfde9feeb0fa8ee0718a2c02497e7175d8248e75cd4a22af2f19bb456a5` — 2 файла: `src/xgw/ui/app.js`, `tests/panel_server_tabs_browser.py` |
| Контрольная версия клавиатурных вкладок | `3813c835d623d01432e82e911d01905f2371776f` — два ресурса панели; SHA-256 `keyboard-baseline.tar` `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf` сверен на хосте и в госте |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, Node.js, Playwright `1.66.0` (wheel `1c761e39d5b665e38d99abf939781ea41d4d23a18c161683816c353d9726a143`), Firefox `162.0`, Chromium `160.0.8195.19`; `qemu-img` 8.2.2; `boot_id` измерительного гостя `2398aa56-2ef9-40af-8d26-05853408b4f3` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}`, `3813c835^{commit}` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 файла; `candidate.tar`, `parent.tar` (только HTML/JS), `keyboard-baseline.tar` и `sources.sha256` сверены |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` после подготовки браузеров и после измерительного прогона — 0 ошибок (итог 12,92 % allocated) |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; измерительный гость без сетевого адаптера (единственный интерфейс — `lo`) |
| `NODE` | **PASS** | 54 tests, **54 pass**, 0 fail, 0 skipped за 8,10 с (`tests/test_panel_reads_web.cjs`, `tests/test_zapret2_web_refresh.cjs`); `NODE RC=0` |
| `REGRESSION` | **PASS** | 341 passed, 0 failed, 0 errors, **0 skipped** за 180,05 с (3:00): `tests/test_panel.py` 261, `tests/test_zapret2_panel.py` 80 |
| `FIREFOX` | **PASS** | Firefox `162.0`, `BROWSER_firefox RC=0`: `BASELINE=REPRODUCED ARROW_OPENS_POOL=YES`; `CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`; `TOOLTIPS=PASS FOCUS=PASS HOVER=PASS ESCAPE=PASS MOBILE_WIDTH=PASS`; `POOL_STATUS=PASS UNAVAILABLE=PASS EMPTY=PASS FOCUS=PASS`; **`POOL_FOCUS_BASELINE=REPRODUCED`**; **`POOL_FOCUS=PASS SAME_ACTION=PASS FALLBACK=PASS OUTSIDE_FOCUS=PASS NO_WRITES=PASS`** |
| `CHROMIUM` | **PASS** | Chromium `160.0.8195.19`, `BROWSER_chromium RC=0`: те же метки, включая `POOL_FOCUS_BASELINE=REPRODUCED` и `POOL_FOCUS=PASS SAME_ACTION=PASS FALLBACK=PASS OUTSIDE_FOCUS=PASS NO_WRITES=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU измерительного прогона завершился с кодом 0; `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` (17:50:43Z) до `reboot: Power down` около 6,4 с; от запуска QEMU до выхода около 6 мин 20 с |
| `APPLY` | **`SKIPPED`** | установка на рабочий шлюз не выполнялась; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Что изменено и что подтверждено

Кандидат `8f3f2203` меняет `src/xgw/ui/app.js` и `tests/panel_server_tabs_browser.py`:

- кнопки выбора/снятия выбора участника FreePool получают `data-pool-action` (идентификатор
  участника и действие `pin`/`unpin`);
- `renderPoolGroups` запоминает активный элемент внутри списка перед перерисовкой и вызывает
  `restorePoolFocus`: если фокус всё ещё на прежнем элементе или на `body`, ищется кнопка с
  тем же `data-pool-action`; видимая и доступная кнопка получает фокус, иначе фокус переходит
  на активную вкладку `#tab-pool`; если пользователь уже переместил фокус вне списка,
  обновление его не забирает; та же логика работает при очистке списка (в том числе при
  выключении FreePool).

Сценарий `check_pool_focus_refresh` в браузере (для каждого движка отдельно):

- **Родительская панель (`pool-focus-baseline` = UI родителя):** кнопка «Выбрать Первый»
  получает фокус, после обновления сводки и задержки строки фокус с неё теряется —
  `POOL_FOCUS_BASELINE=REPRODUCED`; записей и JS-ошибок нет.
- **Кандидат, сохранение действия (`SAME_ACTION`):** после обновления списка (`computed_at`
  1→2, задержка 10→21 мс) кнопка с тем же `data-pool-action` остаётся в фокусе; повторный
  клик/действие не требуется.
- **Кандидат, исчезновение кнопки (`FALLBACK`):** после обновления с пустым списком кнопка
  исчезает, фокус переходит на активную вкладку `#tab-pool`; при возврате строк кнопка
  появляется снова.
- **Кандидат, фокус вне списка (`OUTSIDE_FOCUS`):** после переноса фокуса на `#pool-refresh`
  обновление списка (возврат строк) не забирает фокус у `#pool-refresh`.
- **Сеть и записи (`NO_WRITES`):** в сценарии кандидата ровно четыре GET `/api/pool`, записей
  (`writes`, в том числе POST) и JS-ошибок нет; `POOL_FOCUS=PASS SAME_ACTION=PASS
  FALLBACK=PASS OUTSIDE_FOCUS=PASS NO_WRITES=PASS` в Firefox и Chromium.
- Отдельный сценарий `POOL_STATUS` (2 GET `/api/pool`: первый 503, второй успешный пустой
  список, без POST и потери фокуса), прежние проверки клавиатурных вкладок по
  `keyboard-baseline` из `3813c835` и подсказок действий также прошли в обоих браузерах.

Сбоев расхождения списка и фокуса на кандидате не зафиксировано; на родителе
воспроизведён именно ожидаемый отказ удержания фокуса после первого обновления.

## Подготовка браузеров и завершение гостя

Подготовка браузеров выполнена в одноразовой копии принятого qcow2 с временным сетевым
адаптером (`e1000`, user-mode NAT; затем сеть отключена): `apt-get update` и
`apt-get install -y python3-venv` — RC=0 с первой попытки; колесо Playwright `1.66.0`
(`playwright-1.66.0-py3-none-manylinux1_x86_64.whl`, SHA-256 `1c761e39…`) сверено и
установлено; `playwright install-deps` и `playwright install` для `firefox` и `chromium` —
все четыре вызова RC=0 с первой попытки; `BROWSER_SETUP=PASS`, загружены `firefox-1586`,
`chromium-1259`, `chromium_headless_shell-1259`, `ffmpeg-1013` (~1,3 ГБ). Подготовительный
QEMU завершился штатно (код 0) примерно за 11 мин 05 с; `qemu-img check` — 0 ошибок.

Измерительный гость запущен на той же копии без сетевого адаптера (только `lo`); входы
(`candidate.tar`, `parent.tar`, `keyboard-baseline.tar`, `sources.sha256`) переданы на диске
только для чтения, SHA-256 сверены до и после (`FINAL_INPUT_SHA_RC=0`). После проверок
отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 17:50:43Z,
`reboot: Power down` примерно через 6,4 с; QEMU завершился с кодом 0, `qemu-img check` — без
ошибок (0 ошибок, 12,92 % allocated), помощник — `state=PASS`, `guest_power_down=true`,
ошибок диска до и после маркера 0/0. Логи Node, JUnit, браузерные журналы и маркеры,
`PACKAGES.log`, журналы подготовки сохранены локально.

Рабочий шлюз в проверке не менялся: контрольные суммы его конфигурационных файлов и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали до и после; таймеры, очереди, unit-файлы и файлы шлюза не
изменялись. Одноразовая копия, seed/обменные диски, распакованные кандидат/родитель/
клавиатурная база, временные каталоги и venv с браузерами удалены; установка на шлюз не
выполнялась. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `8f3f2203` добавляет удержание клавиатурного фокуса на кнопке действия FreePool при
обновлении списка: фокус остаётся на той же кнопке (`SAME_ACTION`), при её исчезновении
переходит на активную вкладку (`FALLBACK`), а при уже перемещённом пользователем фокусе вне
списка не забирается (`OUTSIDE_FOCUS`); в сценарии кандидата ровно четыре GET `/api/pool` и
нет записей (`NO_WRITES`). На родителе фокус после обновления теряется
(`POOL_FOCUS_BASELINE=REPRODUCED`). `NODE` 54/54, `REGRESSION` 341/341, Firefox `162.0` и
Chromium `160.0.8195.19` прошли прежние проверки вкладок, подсказок, статуса чтения и новый
сценарий фокуса; гость выключен штатно, рабочий шлюз не затронут — **`APPLY=SKIPPED`**.
Итог — **`PASS`**.
