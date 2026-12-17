# ThinkCentre · P2 · Всплывающие подсказки для действий веб-панели

Проверка подсказок действий на демо-панели в двух браузерах: Playwright 1.66.0 с Firefox
162.0 и Chromium 160.0.8195.19 подготовлены в одноразовой копии Ubuntu 24.04 с временной
сетью, затем та же копия запущена без сетевого адаптера. Для каждого браузера подтверждены
три маркера — `BASELINE=REPRODUCED`, `CANDIDATE=PASS` и
`TOOLTIPS=PASS FOCUS=PASS HOVER=PASS ESCAPE=PASS MOBILE_WIDTH=PASS`; повторно пройдены
принятые проверки вкладок. `NODE` — 53/53, `REGRESSION` — 341/341 без пропусков,
`PACKAGES` — PASS; обе загрузки выключены штатно. Рабочий шлюз не затрагивался —
**`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-action-tooltips-2026-12-17-b2974c1c` |
| SHA ТЗ (коммит публикации карточки) | `8cb9494c52ce97ee5ea476ca1ee4e45b3f32e18f` |
| Предыдущий отчёт очереди | `00c983d80ee7bd15a85484928354d17306dde342` — `2026-12-17T1035Z_p2-panel-server-tabs-browser.md`, входит в ТЗ |
| Кандидат | `b2974c1cbd52cba1036a34c55c032113a461274e` |
| Родитель и предок бандла | `8531e41c6d0ea1745b26f40375789fd1450d0155` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/panel-action-tooltips-20261217` — `list-heads` = кандидат |
| Базовая ревизия двух файлов панели | `3813c835d623d01432e82e911d01905f2371776f` — `src/xgw/ui/index.html`, `src/xgw/ui/app.js` |
| SHA-256 бандла | `e18c747fcc45b6308f153e4707b94330f1aa58e5305d04a00ff44226e489ebe2` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `c64050b623be484acde1c5af8a8c903f10001b5220705218161757820b7dd5cb` — сверен на хосте и в обоих запусках гостя |
| SHA-256 baseline.tar | `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf` — только `src/xgw/ui/index.html` и `src/xgw/ui/app.js` из ревизии `3813c835`; сверен на хосте и в госте |
| SHA-256 списка изменённых путей | `510ff79521f63cd5205dd2723aa6129e1bbf5f6e5ee077cb7292d4976b6dc673` — 4 файла: `src/xgw/ui/app.css`, `src/xgw/ui/app.js`, `src/xgw/ui/index.html`, `tests/panel_server_tabs_browser.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после обеих загрузок |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, Node.js `v18.19.1`, Playwright `1.66.0`, Firefox `162.0`, Chromium `160.0.8195.19`; `qemu-img` 8.2.2; `boot_id` измерительного гостя `4fd91e3f-d229-4423-b112-e6b580e9edc7` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}` и `baseline^{commit}` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей, ровно 4 ожидаемых файла; SHA-256 `candidate.tar`, `baseline.tar` и `sources.sha256` сверены на хосте и в обоих запусках гостя |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения; `qemu-img check` одноразовой копии после подготовки — 0 ошибок (12,49 % allocated), после измерительного прогона — 0 ошибок (12,80 % allocated); обе загрузки — на одной копии |
| `BROWSER_SETUP` | **PASS** | подготовка в копии с временным сетевым адаптером (`ens3`, DHCP): `apt-get update` и `install python3-venv` RC=0; колесо Playwright `1.66.0` скачано с PyPI, SHA-256 `1c761e39…` сверен (`playwright-1.66.0-py3-none-manylinux1_x86_64.whl: OK`); установлено в отдельный venv (`greenlet 3.5.6`, `playwright 1.66.0`, `playwright --version` = `1.66.0`); для `firefox` и `chromium` `install-deps` и `playwright install` — RC=0 с первой попытки (повторы не потребовались); установлены `firefox-1586`, `chromium-1259`, `chromium_headless_shell-1259`, `ffmpeg-1013`; итог — `BROWSER_SETUP=PASS` |
| `PACKAGES` | **PASS** | на измерительной загрузке без сети: `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; единственный интерфейс — `lo` |
| `FIREFOX` | **PASS** | `BROWSER=firefox VERSION=162.0`; `BASELINE=REPRODUCED ARROW_OPENS_POOL=YES`; `CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`; `TOOLTIPS=PASS FOCUS=PASS HOVER=PASS ESCAPE=PASS MOBILE_WIDTH=PASS`; `BROWSER_firefox RC=0` |
| `CHROMIUM` | **PASS** | `BROWSER=chromium VERSION=160.0.8195.19`; `BASELINE=REPRODUCED ARROW_OPENS_POOL=YES`; `CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`; `TOOLTIPS=PASS FOCUS=PASS HOVER=PASS ESCAPE=PASS MOBILE_WIDTH=PASS`; `BROWSER_chromium RC=0` |
| `NODE` | **PASS** | `node --test tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs`: **53 passed**, 0 failed, 0 skipped, 0 cancelled, `NODE RC=0`; Node.js `v18.19.1` в гостевой VM; длительность 3,8 с |
| `REGRESSION` | **PASS** | 341 passed, 0 failed, 0 errors, **0 skipped** за 146,33 с: `test_panel.py` 261, `test_zapret2_panel.py` 80; JUnit: 341 тест, 0 ошибок/пропусков; `REGRESSION RC=0` |
| `SHUTDOWN` | **PASS** | обе загрузки выключены одним `sudo -n systemctl poweroff` (код 0); подготовительный QEMU — код 0 (от запроса до `reboot: Power down` около 9,4 с), измерительный QEMU — код 0 (около 7,5 с); `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; журналы консоли сохранены |
| `APPLY` | **`SKIPPED`** | установочное окно не открывалось; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Подготовка браузеров (сеть только в подготовительной загрузке)

Копия принятого qcow2 запущена с временным сетевым адаптером (`e1000`, user-mode NAT) и
отдельным диском подготовки; гость получил адрес по DHCP, `apt` и PyPI были доступны.
`apt-get update` и установка `python3-venv` прошли с первой попытки. Колесо
`playwright-1.66.0-py3-none-manylinux1_x86_64.whl` скачано с PyPI и сверено по закреплённой
SHA-256 `1c761e39d5b665e38d99abf939781ea41d4d23a18c161683816c353d9726a143`; в отдельном
venv установлены `playwright 1.66.0` и `greenlet 3.5.6`. Для каждого движка выполнены
`playwright install-deps` и `playwright install`: все четыре операции завершились RC=0 с
первой попытки, повторов не потребовалось; итог — `BROWSER_SETUP=PASS`. В каталоге браузеров:
`firefox-1586`, `chromium-1259`, `chromium_headless_shell-1259`, `ffmpeg-1013`; общий размер
подготовки около 1,3 ГБ. Путь к каталогу передан измерительной загрузке; сам каталог
остаётся в удалённой одноразовой копии и в отчёт не выносится.

После подготовки копия выключена штатно, проверена `qemu-img check` (0 ошибок) и запущена
повторно на той же копии без сетевого адаптера (единственный интерфейс — `lo`) с новым
`instance-id`, чтобы облачная инициализация снова выполнила сценарий. Входы
`candidate.tar`, `baseline.tar` и `sources.sha256` переданы на отдельном диске только для
чтения; перед и после прогона их SHA-256 сверены (`FINAL_INPUT_SHA_RC=0`).

## Что проверено в браузерах

`tests/panel_server_tabs_browser.py` поднимает локальную демо-панель на loopback и
перехватывает маршруты: подменяет `/api/state` (добавляет `free_pool` в режиме `observe`),
отдаёт синтетический `/api/pool` со списком серверов и считает GET-запросы списка; не-GET
запросы и запросы вне loopback блокируются. В каждом браузере выполняются три независимых
контекста: базовые файлы из `baseline.tar`, кандидат и подсказки действий.

Кандидат добавляет в разметку пять подсказок (`role="tooltip"`) и обёртки `.action-help`:
для обновления подписок (`refresh-tip`), проверки запасных (`scan-tip`), замера скорости
(`speed-tip`), проверки сети (`netcheck-tip`) и скрытого действия «Автовыбор»
(`unpin-tip`); кнопки получают `aria-describedby`, объединяющий подсказку с прежними
областями статуса (`refresh-wait`, `scan-wait`, `speed-wait` и др.), сами области статуса
сохраняют `role="status"`. CSS показывает подсказку при `:hover`/`:focus-within` и скрывает
после `data-dismissed`; `app.js` снимает `data-dismissed` при уходе указателя/фокуса и
выставляет его по Escape, не забирая фокус.

Сценарий подсказок выполняется на ширине 390×800 и подтверждает в каждом браузере:

- **Фокус:** `#refresh.focus()` показывает `refresh-tip`, доступное описание кнопки —
  «Заново загрузить списки серверов из подписок.», `aria-describedby` —
  `refresh-tip refresh-wait`, у `#refresh-wait` сохранён `role="status"`;
- **Escape:** скрывает подсказку, фокус остаётся на кнопке, повторный фокус снова показывает
  подсказку;
- **Наведение и переход на текст:** наведение на `#scan` показывает `scan-tip`; переход
  указателя на сам текст подсказки оставляет её видимой; Escape скрывает; повторное
  наведение снова показывает;
- **Мобильная ширина:** подсказка целиком укладывается в 390 px и остаётся видимой; скрытое
  действие «Автовыбор» (`#unpin`) не показывает подсказку, пока скрыто;
- **Запросы:** открытие/закрытие подсказок не порождает GET `/api/pool` и не-GET запросов,
  ошибок страницы нет.

Дополнительно каждый браузер повторно подтвердил принятые проверки вкладок:
`BASELINE=REPRODUCED ARROW_OPENS_POOL=YES` (стрелка вправо на базовых файлах открывает
«Бесплатные серверы»), `CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`.
Итоги по браузерам: Firefox 162.0 — `BROWSER_firefox RC=0`; Chromium 160.0.8195.19 —
`BROWSER_chromium RC=0`; в обоих — `TOOLTIPS=PASS FOCUS=PASS HOVER=PASS ESCAPE=PASS
MOBILE_WIDTH=PASS`.

## NODE и REGRESSION

- `NODE`: `node --test tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs` в
  гостевой VM (Node.js `v18.19.1`) — 53 passed, 0 failed, 0 skipped, `NODE RC=0`.
- `REGRESSION`: `tests/test_panel.py` 261 + `tests/test_zapret2_panel.py` 80 = 341 passed,
  0 failed, 0 errors, 0 skipped за 146,33 с; JUnit 341 тест, 0 ошибок/пропусков.

## Завершение гостя и изоляция

Измеримый гость запущен на той же одноразовой копии без сетевого адаптера (только `lo`),
x86_64, с последовательным журналом с начала загрузки; QEMU ожидался тем же Bash, который
его запустил. После проверок отправлен один `sudo -n systemctl poweroff` (код 0):
`POWEROFF_REQUEST` в 11:09:59Z, `reboot: Power down` примерно через 7,5 с; QEMU завершился с
кодом 0, `qemu-img check` — без ошибок (0 ошибок, 12,80 % allocated), помощник —
`state=PASS`, `guest_power_down=true`, ошибок диска до и после маркера 0/0. Подготовительная
загрузка также завершилась штатно (код 0, `qemu-img check` без ошибок). Логи подготовки,
`BROWSER-firefox.log`, `BROWSER-chromium.log`, `NODE.log`, `REGRESSION.xml`, `PACKAGES.log`
и журналы консоли сохранены локально; временный каталог браузеров и распакованный кандидат
находятся только в удалённой одноразовой копии.

Рабочий шлюз в проверке не менялся: контрольные суммы его конфигурационных файлов и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали до и после; таймеры, очереди, unit-файлы и файлы шлюза не
изменялись. Одноразовая копия, оба `seed.iso`, оба обменных диска, распакованный кандидат
и временные каталоги удалены. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `b2974c1c` добавляет пять подсказок действий с `role="tooltip"`, доступными
описаниями кнопок и сохранением прежних областей статуса; подсказки показываются при
фокусе и наведении, остаются видимыми при переходе указателя на текст, закрываются по
Escape без потери фокуса и укладываются в мобильную ширину. Подготовка Playwright 1.66.0 с
Firefox 162.0 и Chromium 160.0.8195.19 прошла с первой попытки (`BROWSER_SETUP=PASS`);
в обоих браузерах подтверждены `BASELINE=REPRODUCED`, `CANDIDATE=PASS` и `TOOLTIPS=PASS`
(`FIREFOX=PASS`, `CHROMIUM=PASS`). `NODE` 53/53, `REGRESSION` 341/341 без пропусков,
`PACKAGES` PASS; обе загрузки выключены штатно (`SHUTDOWN=PASS`), рабочий шлюз не затронут
— **`APPLY=SKIPPED`**. Итог — **`PASS`**.
