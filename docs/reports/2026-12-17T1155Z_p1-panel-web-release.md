# ThinkCentre · P1 · Новый Linux-архив с принятой веб-панелью

Собран новый Linux-архив из закреплённого кандидата `e3791c78`: две независимые сборки на
ThinkCentre в обычной пользовательской среде Ubuntu 24.04 amd64 совпали побайтно
(`BUILD_NATIVE=PASS REPRODUCIBLE=PASS`), SHA-256 архива —
`981d02d16976728d79307f520e71070caff71ae6f45fd9ea742cfa5c885a0732`. В одноразовой копии
Ubuntu 24.04 с временной сетью подготовлены Playwright 1.66.0, Firefox и Chromium, затем та
же копия запущена без сетевого адаптера; `release_archive_web` установил новый архив во
временный префикс (636 файлов), подтвердил импорт панели из установленного префикса и
побайтное совпадение трёх файлов панели (`index.html`, `app.css`, `app.js`) по HTTP с
распакованным архивом. В обоих браузерах прошли контрольные сценарии вкладок и подсказок.
`PIN`, `IMAGE`, `BROWSER_SETUP`, `BUILD_NATIVE`, `REPRODUCIBLE`, `PACKAGES`, `FIREFOX`,
`CHROMIUM`, `SHUTDOWN` — **PASS**; рабочий шлюз не затрагивался — **`APPLY=SKIPPED`**.
Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-panel-web-release-2026-12-17-e3791c78` |
| SHA ТЗ (коммит публикации карточки) | `0b9134fe50f453aa4d538ac2004e3e93bc467b83` |
| Предыдущий отчёт очереди | `2d7a1d4ba55741766c8cc90de5164ecaa6569de8` — `2026-12-17T1115Z_p2-panel-action-tooltips.md`, входит в ТЗ |
| Кандидат и исходник новой сборки | `e3791c789a214f7f90eed5b59a7a20632356aca6` |
| Родитель и предок бандла | `a2df45dbc1ad57d78687259f3486415470bcf280` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/panel-web-release-20261217` — `list-heads` = кандидат |
| Исходник прежнего принятого Linux-архива | `5709e26133742f4f1f1cc59b257eb0d1c7e2f38e` — отличия полезной нагрузки ровно в трёх файлах панели |
| Базовая ревизия ранних вкладок | `3813c835d623d01432e82e911d01905f2371776f` |
| SHA-256 бандла | `1d8429453f4f3497bf85cfd680365d1f6cdada03aaee6970a989ab2012646289` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `a4517dfeb4a472e88e8b3c2a40e2fb0d1cbb90215ef3c2a2418b7ed74f633a83` — сверен на хосте, при сборке и в госте |
| SHA-256 baseline.tar | `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf` — только `src/xgw/ui/index.html` и `src/xgw/ui/app.js` из ревизии `3813c835`; сверен на хосте и в госте |
| SHA-256 списка изменённых путей | `3850bf433807faeb41b34cb19d79789e9d36c7405b2791fe985ea673d1f806eb` — 2 файла: `docs/helpers/release_archive_web.py`, `tests/panel_server_tabs_browser.py` |
| Новая сборка (обе одинаковы) | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 208 029 байт, SHA-256 `981d02d16976728d79307f520e71070caff71ae6f45fd9ea742cfa5c885a0732`; `.sha256` сверен (`xgw-0.2.0-linux-x86_64-zapret2.tar.gz: OK`); две сборки `cmp` — совпали |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после обеих загрузок |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; сборка: cc, make, pkg-config присутствуют, lua5.4 `5.4.6`, libnetfilter_queue `1.0.5`, libnfnetlink `1.0.2`, libmnl `1.0.5`, libcap `2.66`, zlib `1.3`; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, Playwright `1.66.0`, Firefox `162.0`, Chromium `160.0.8195.19`; `qemu-img` 8.2.2; `boot_id` измерительного гостя `46ded3cb-1e5a-41c5-a23c-10c3e280d64e` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `baseline` и `previous_release` — существующие коммиты; предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 файла; diff полезной нагрузки `5709e261 → e3791c78` (`README.md`, `pyproject.toml`, `config.example.toml`, `src`, `packaging`, `vpn_ui`, `third_party`) — ровно `src/xgw/ui/app.css`, `src/xgw/ui/app.js`, `src/xgw/ui/index.html`; SHA-256 `candidate.tar`, `baseline.tar`, `sources.sha256` сверены на хосте, при сборке и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после обеих загрузок; `qemu-img check` копии после подготовки — 0 ошибок (13,24 % allocated), после измерительного прогона — 0 ошибок (13,44 % allocated) |
| `BROWSER_SETUP` | **PASS** | подготовка в копии с временным сетевым адаптером (`ens3`, DHCP): `apt-get update`/`install python3-venv` RC=0; колесо Playwright `1.66.0` скачано с PyPI, SHA-256 `1c761e39…` сверен; установлено в отдельный venv (`greenlet 3.5.6`, `playwright 1.66.0`); `install-deps` и `playwright install` для `firefox` и `chromium` — RC=0 с первой попытки (повторы не потребовались); итог — `BROWSER_SETUP=PASS` |
| `BUILD_NATIVE` | **PASS** | сборка на ThinkCentre (Ubuntu 24.04 amd64, обычный пользователь, `cc`/`make`/`pkg-config`, `lua5.4 5.4.6`, `libnetfilter_queue 1.0.5`, `libnfnetlink 1.0.2`, `libmnl 1.0.5`, `libcap 2.66`, `zlib 1.3`); две сборки из `candidate.tar` с `umask 077` и `umask 022`; каждая собрала ровно один `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, `.sha256` каждой сверен; `BUILD_NATIVE=PASS` |
| `REPRODUCIBLE` | **PASS** | архивы сборок `a` и `b` совпали `cmp`; SHA-256 обеих сборок — `981d02d1…`; итог — `REPRODUCIBLE=PASS`; архив и `.sha256` переданы измерительному гостю на диске только для чтения |
| `PACKAGES` | **PASS** | на измерительной загрузке без сети: `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; единственный интерфейс — `lo` |
| `FIREFOX` | **PASS** | `ARCHIVE=PASS SHA256=981d02d1…`, `MANIFEST=MATCH FILES=636`, `IMPORTS=INSTALLED_PREFIX`, `BROWSER=firefox VERSION=162.0`, `BASELINE=REPRODUCED ARROW_OPENS_POOL=YES`, `SERVED_ASSETS=PASS FILES=3`, `CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`, `TOOLTIPS=PASS FOCUS=PASS HOVER=PASS ESCAPE=PASS MOBILE_WIDTH=PASS`; `BROWSER_firefox RC=0` |
| `CHROMIUM` | **PASS** | `ARCHIVE=PASS SHA256=981d02d1…`, `MANIFEST=MATCH FILES=636`, `IMPORTS=INSTALLED_PREFIX`, `BROWSER=chromium VERSION=160.0.8195.19`, `BASELINE=REPRODUCED ARROW_OPENS_POOL=YES`, `SERVED_ASSETS=PASS FILES=3`, `CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`, `TOOLTIPS=PASS FOCUS=PASS HOVER=PASS ESCAPE=PASS MOBILE_WIDTH=PASS`; `BROWSER_chromium RC=0` |
| `SHUTDOWN` | **PASS** | обе загрузки выключены одним `sudo -n systemctl poweroff` (код 0); подготовительный QEMU — код 0 (запрос → `reboot: Power down` около 11,9 с), измерительный QEMU — код 0 (около 7,7 с); `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; журналы консоли сохранены |
| `APPLY` | **`SKIPPED`** | установочное окно не открывалось; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Сборка архива

Сборка выполнялась на ThinkCentre в обычной пользовательской среде Ubuntu 24.04 amd64 (как в
принятом прогоне), из `candidate.tar`; сборочные зависимости доступны: `cc`, `make`,
`pkg-config`, `lua5.4 5.4.6`, `libnetfilter_queue 1.0.5`, `libnfnetlink 1.0.2`,
`libmnl 1.0.5`, `libcap 2.66`, `zlib 1.3`. Для проверки воспроизводимости выполнены две
независимые сборки с разными `umask` (`077` и `022`), каждая в своём временном каталоге:
получены `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` (2 208 029 байт) и файл `.sha256`, оба
`.sha256` сверены. Файлы двух сборок совпали побайтно (`cmp`), SHA-256 обеих —
`981d02d16976728d79307f520e71070caff71ae6f45fd9ea742cfa5c885a0732`; итог —
`BUILD_NATIVE=PASS`, `REPRODUCIBLE=PASS`. Новый архив отличается от прежнего принятого
(`f3be3add…`) составом трёх файлов веб-панели; `5709e261 → e3791c78` в полезной нагрузке не
меняет ничего, кроме `src/xgw/ui/index.html`, `src/xgw/ui/app.css`, `src/xgw/ui/app.js`.

## Проверка веб-панели из временной установки

Перед измерительным прогоном та же копия с подготовленными Playwright/Firefox/Chromium
выключена и запущена без сетевого адаптера (только `lo`, новый `instance-id`); входы
`candidate.tar`, `baseline.tar`, `sources.sha256`, новый архив и его `.sha256` переданы на
диске только для чтения. Перед проверками сверены SHA-256 всех входов и архива
(`DIGEST_SHA_RC=0`), после — повторно (`FINAL_INPUT_SHA_RC=0`).

Для каждого браузера `docs.helpers.release_archive_web`:

1. Проверил SHA-256 нового архива и распаковал его (`ARCHIVE=PASS SHA256=981d02d1…`);
2. Установил содержимое архива во временный префикс (`stage`, `MANIFEST=MATCH FILES=636`);
3. Скопировал фикстуры демо-панели и запустил `tests/panel_server_tabs_browser.py` из
   установленного префикса; драйвер проверил, что `UI_DIR` указывает на установленный
   `opt/xgw/lib/xgw/ui` (`IMPORTS=INSTALLED_PREFIX`), и что запросы идут к локальной
   демо-панели на loopback, а не к рабочему шлюзу;
4. По HTTP загрузил `/`, `/app.css`, `/app.js` и сравнил байты с распакованным архивом:
   `SERVED_ASSETS=PASS FILES=3`;
5. Прогнал контрольный сценарий на базовых файлах (`baseline.tar`) и сценарии кандидата:
   вкладки (`CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`) и подсказки
   действий (`TOOLTIPS=PASS FOCUS=PASS HOVER=PASS ESCAPE=PASS MOBILE_WIDTH=PASS`).

Итоги по браузерам: Firefox `162.0` — все маркеры PASS, `BROWSER_firefox RC=0`; Chromium
`160.0.8195.19` — все маркеры PASS, `BROWSER_chromium RC=0`. Временный префикс и фикстуры
каждого запуска находятся в удалённой одноразовой копии; рабочий шлюз не использовался.

## Завершение гостя и изоляция

Измеримый гость запущен на той же одноразовой копии без сетевого адаптера (только `lo`),
x86_64, с последовательным журналом с начала загрузки; QEMU ожидался тем же Bash, который
его запустил. После проверок отправлен один `sudo -n systemctl poweroff` (код 0):
`POWEROFF_REQUEST` в 11:51:41Z, `reboot: Power down` примерно через 7,7 с; QEMU завершился с
кодом 0, `qemu-img check` — без ошибок (0 ошибок, 13,44 % allocated), помощник —
`state=PASS`, `guest_power_down=true`, ошибок диска до и после маркера 0/0. Подготовительная
загрузка также завершилась штатно (код 0, `qemu-img check` без ошибок, 13,24 % allocated).
Логи сборки, `.sha256` архива, логи подготовки и браузеров (`BROWSER-firefox.log`,
`BROWSER-chromium.log`), `PACKAGES.log` и журналы консоли сохранены локально; временные
сборки, каталог браузеров, распакованный кандидат и обменные диски удалены.

Рабочий шлюз в проверке не менялся: контрольные суммы его конфигурационных файлов и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали до и после; таймеры, очереди, unit-файлы и файлы шлюза не
изменялись. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `e3791c78` включает принятые изменения веб-панели (три файла: `index.html`,
`app.css`, `app.js`) поверх прежнего Linux-архива `5709e261`. Две независимые сборки на
ThinkCentre дали побайтно одинаковый архив `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`
(2 208 029 байт, SHA-256 `981d02d1…`; `BUILD_NATIVE=PASS`, `REPRODUCIBLE=PASS`). В
одноразовой копии с Playwright 1.66.0, Firefox 162.0 и Chromium 160.0.8195.19
(`BROWSER_SETUP=PASS`) подтверждены импорт панели из установленного префикса, побайтное
совпадение трёх файлов по HTTP (`SERVED_ASSETS=PASS FILES=3`), прежнее поведение вкладок на
базовых файлах и сценарии вкладок и подсказок кандидата (`FIREFOX=PASS`, `CHROMIUM=PASS`);
`PACKAGES` — PASS. Обе загрузки выключены штатно (`SHUTDOWN=PASS`); рабочий шлюз не
затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
