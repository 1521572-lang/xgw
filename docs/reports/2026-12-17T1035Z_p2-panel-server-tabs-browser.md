# ThinkCentre · P2 · Браузерная приёмка клавиатурных вкладок серверов

Закрытие фазы `BROWSER` для принятого кандидата `d60bcda8`: в одноразовой копии Ubuntu
24.04 подготовлен Playwright 1.66.0 с Firefox и Chromium, затем копия запущена без сетевого
адаптера, и на локальной демо-панели проверено поведение вкладок серверов. В обоих
браузерах подтверждено прежнее поведение базовых файлов (стрелка вправо открывает
«Бесплатные серверы») и новое поведение кандидата (фокус отдельно от активации, Home/End,
Tab/Shift+Tab, Enter/пробел, клик, отсутствие GET списка до активации). `PIN`, `IMAGE`,
`BROWSER_SETUP`, `PACKAGES`, `FIREFOX`, `CHROMIUM`, `SHUTDOWN` — **PASS**; рабочий шлюз не
затрагивался — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-server-tabs-browser-2026-12-17-6820d9cd` |
| SHA ТЗ (коммит публикации карточки) | `ae35075f6f9a7ca07d068a2b0164afda2208a721` |
| Предыдущий отчёт очереди | `1141d3415e68be8ed6fba91e2e268601856fd5b0` — `2026-12-17T0955Z_p2-panel-server-tabs.md`, входит в ТЗ |
| Проверенный кандидат панели (исходное изменение) | `d60bcda8d342248fd879460c89db259d92fe3f3d` |
| Кандидат с браузерной проверкой | `6820d9cdd7591788692ef79b95d421b0fddb9303` |
| Родитель и предок бандла | `bc485628bc846b31c47abc61c8bf7863f97b4446` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/panel-server-tabs-browser-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `346853c00af5542df0cd24310422fb29d04582e81b2a58d9c09279929a61d434` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `3dd0f9878210e8c3dc9845de06eedda43aed30b33f4f9890659d200a2e05cd82` — сверен на хосте и в госте |
| SHA-256 baseline.tar | `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf` — два ресурса панели из ревизии `3813c835d623d01432e82e911d01905f2371776f`; базовые файлы `src/xgw/ui/index.html`, `src/xgw/ui/app.js`; сверен на хосте и в госте |
| SHA-256 списка изменённых путей | `55dda15e3178fb876aac870a2f5374ae0363ca99487bd56c95e5c15266b56124` — ровно 1 файл: `tests/panel_server_tabs_browser.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после обеих загрузок |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, Playwright `1.66.0`, Firefox `162.0`, Chromium `160.0.8195.19`; `qemu-img` 8.2.2; `boot_id` измерительного гостя `f3f6ea41-bf06-431f-82e5-9eb7fba6951f` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `app` и `baseline` — существующие коммиты; предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей, ровно 1 файл `tests/panel_server_tabs_browser.py`; `git diff --exit-code` подтвердил, что `index.html`, `app.js` и `test_panel_reads_web.cjs` в кандидате совпадают с принятым `d60bcda8`; SHA-256 `candidate.tar`, `baseline.tar` и `sources.sha256` сверены на хосте и в обоих запусках гостя |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения; `qemu-img check` одноразовой копии после подготовки — 0 ошибок (13,05 % allocated), после измерительного прогона — 0 ошибок (13,21 % allocated); обе загрузки — на одной и той же копии |
| `BROWSER_SETUP` | **PASS** | подготовка в копии с временным сетевым адаптером (`ens3`, DHCP 10.0.2.15): `apt-get update`/`install python3-venv` RC=0; колесо Playwright `1.66.0` скачано с PyPI, SHA-256 `1c761e39…` сверен (`playwright-1.66.0-py3-none-manylinux1_x86_64.whl: OK`); установлено в отдельный venv, `pip freeze` — `greenlet 3.5.6`, `playwright 1.66.0`, `playwright --version` — `1.66.0`; для `firefox` и `chromium` `install-deps` и `playwright install` вернули RC=0 с первой попытки (повторы не потребовались); браузеры установлены в отдельный `browsers`-каталог: `firefox-1586`, `chromium-1259`, `chromium_headless_shell-1259`, `ffmpeg-1013`; итог — `BROWSER_SETUP=PASS` |
| `PACKAGES` | **PASS** | на измерительной загрузке без сети: `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; единственный интерфейс — `lo` |
| `FIREFOX` | **PASS** | `BROWSER=firefox VERSION=162.0`; `BASELINE=REPRODUCED ARROW_OPENS_POOL=YES`; `CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`; `BROWSER_firefox RC=0` |
| `CHROMIUM` | **PASS** | `BROWSER=chromium VERSION=160.0.8195.19`; `BASELINE=REPRODUCED ARROW_OPENS_POOL=YES`; `CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`; `BROWSER_chromium RC=0` |
| `SHUTDOWN` | **PASS** | обе загрузки выключены одним `sudo -n systemctl poweroff` (код 0); подготовительный QEMU — код 0 (от запроса до `reboot: Power down` около 10,8 с), измерительный QEMU — код 0 (около 10,4 с); `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; журналы последовательной консоли сохранены |
| `APPLY` | **`SKIPPED`** | установочное окно не открывалось; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Подготовка браузеров (сеть только в подготовительной загрузке)

Копия принятого qcow2 запущена с временным сетевым адаптером (`e1000`, user-mode NAT) и
отдельным диском подготовки; гость получил адрес по DHCP, `apt` и PyPI были доступны.
`apt-get update` и установка `python3-venv` прошли с первой попытки. Колесо
`playwright-1.66.0-py3-none-manylinux1_x86_64.whl` скачано с PyPI и сверено по
закреплённой SHA-256 `1c761e39d5b665e38d99abf939781ea41d4d23a18c161683816c353d9726a143`;
в отдельном venv установлены `playwright 1.66.0` и `greenlet 3.5.6`. Для каждого движка
выполнены `playwright install-deps` и `playwright install`: все четыре операции завершились
RC=0 с первой попытки, итог — `BROWSER_SETUP=PASS`. В каталоге браузеров: `firefox-1586`,
`chromium-1259`, `chromium_headless_shell-1259`, `ffmpeg-1013`; общий размер подготовки
около 1,3 ГБ. Путь к каталогу сохранён в артефакте подготовки и передан измерительной
загрузке; сам каталог остаётся в одноразовой копии и в отчёт не выносится.

После подготовки копия выключена штатно, проверена `qemu-img check` (0 ошибок) и запущена
повторно на той же копии без сетевого адаптера (единственный интерфейс — `lo`) с новым
`instance-id`, чтобы облачная инициализация снова выполнила сценарий. Входы
`candidate.tar`, `baseline.tar`, `sources.sha256` переданы на отдельном диске только для
чтения; перед и после прогона их SHA-256 сверены (`FINAL_INPUT_SHA_RC=0`).

## Браузерные проверки

`tests/panel_server_tabs_browser.py` поднимает локальную демо-панель на loopback и
перехватывает маршруты: подменяет `/api/state` (добавляет `free_pool` в режиме `observe`),
отдаёт синтетический `/api/pool` со списком серверов и считает GET-запросы списка;
не-GET запросы и запросы вне loopback блокируются. Запуск — из распакованного кандидата, с
`PYTHONPATH=.:src:tests` и `PLAYWRIGHT_BROWSERS_PATH` на подготовленный каталог; для
каждого движка — отдельные контексты браузера для базовых файлов и кандидата.

- **Firefox 162.0:** для базовых `index.html`/`app.js` из `baseline.tar` подтверждено
  прежнее поведение — `ArrowRight` с вкладки «Подписки» открывает «Бесплатные серверы» и
  порождает GET `/api/pool` (`BASELINE=REPRODUCED ARROW_OPENS_POOL=YES`). Для кандидата:
  `ArrowLeft`/`ArrowRight`/`End`/`Home` перемещают фокус без активации и без запросов,
  `aria-selected` и видимость панелей сохраняются до активации; `Tab` переводит фокус в
  содержимое открытой панели (доступное имя «Подписки»), `Shift+Tab` возвращает на вкладку;
  `Enter` на «Бесплатных серверах» активирует панель (доступное имя «Бесплатные серверы») и
  ровно один раз запрашивает `/api/pool`; `Space` возвращает «Подписки»; клик мышью по
  вкладке открывает панель; не-GET запросов и ошибок страницы нет. Итог:
  `CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`, `BROWSER_firefox RC=0`.
- **Chromium 160.0.8195.19:** те же проверки пройдены независимо: `BASELINE=REPRODUCED
  ARROW_OPENS_POOL=YES`, `CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`,
  `BROWSER_chromium RC=0`.

Оба браузера подтвердили, что новое поведение не ломает прежнее открытие вкладки стрелкой
вправо и что до активации не происходит запросов списка; реальный рабочий шлюз не
использовался (демо-панель на loopback с тестовыми данными).

## Завершение гостя и изоляция

Измеримый гость запущен на той же одноразовой копии без сетевого адаптера (только `lo`),
x86_64, с последовательным журналом с начала загрузки; QEMU ожидался тем же Bash, который
его запустил. После проверок отправлен один `sudo -n systemctl poweroff` (код 0):
`POWEROFF_REQUEST` в 10:31:22Z, `reboot: Power down` примерно через 10,4 с; QEMU завершился
с кодом 0, `qemu-img check` — без ошибок (0 ошибок, 13,21 % allocated), помощник —
`state=PASS`, `guest_power_down=true`, ошибок диска до и после маркера 0/0. Подготовительная
загрузка также завершилась штатно (код 0, `qemu-img check` без ошибок). Логи подготовки,
`BROWSER-firefox.log`, `BROWSER-chromium.log`, `PACKAGES.log` и журналы консоли сохранены
локально; временный каталог подготовки браузеров и распакованный кандидат находятся только
в удалённой одноразовой копии.

Рабочий шлюз в проверке не менялся: контрольные суммы его конфигурационных файлов и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали до и после; таймеры, очереди, unit-файлы и файлы шлюза не
изменялись. Одноразовая копия, оба `seed.iso`, оба обменных диска, распакованный кандидат
и временные каталоги удалены. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Подготовка браузеров прошла полностью: Playwright 1.66.0 (колесо сверено по SHA-256) с
`python3-venv`, Firefox 162.0 и Chromium 160.0.8195.19, все `install-deps` и `install` —
RC=0 с первой попытки (`BROWSER_SETUP=PASS`). На измерительной загрузке без сети
`PACKAGES` — PASS; в Firefox и Chromium базовые файлы воспроизводят прежнее открытие
вкладки стрелкой вправо, а кандидат проходит клавиатурную навигацию, активацию Enter/пробел,
клик и отсутствие запросов до активации (`FIREFOX=PASS`, `CHROMIUM=PASS`). Обе загрузки
выключены штатно (`SHUTDOWN=PASS`), рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог —
**`PASS`**.
