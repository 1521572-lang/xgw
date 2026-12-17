# ThinkCentre · P1 · Linux-архив с принятым статусом списка FreePool

Сборка двух Linux-архивов из закреплённого кандидата `096cc5a1` и проверка веб-панели из
установленного временного префикса. В поставляемых файлах относительно принятого архива
`23c5b49d` изменились только `src/xgw/ui/app.js` и `src/xgw/ui/index.html`; код этих файлов
совпадает с принятой правкой FreePool `37ba586d`. Обе сборки на ThinkCentre дали побайтно
одинаковый архив (SHA-256 `5cb441ab…`), во временной установке подтверждены манифест (636
файлов), 10 веб-ресурсов на диске и побайтная выдача 8 HTTP-ресурсов; Firefox `162.0` и
Chromium `160.0.8195.19` прошли прежние проверки вкладок/подсказок и новый статус чтения
FreePool (`POOL_STATUS=PASS UNAVAILABLE=PASS EMPTY=PASS FOCUS=PASS`). `PIN`, `IMAGE`,
`BROWSER_SETUP`, `BUILD_NATIVE`, `REPRODUCIBLE`, `PACKAGES`, `FIREFOX`, `CHROMIUM`,
`SHUTDOWN` — **PASS**; рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-panel-freepool-read-release-2026-12-17-096cc5a1` |
| SHA ТЗ (коммит публикации карточки) | `cb936cfe218791b6fa411529d5e90d99ebecbb91` |
| Предыдущий отчёт очереди | `4f3deb8cdd5e37f8eaeafd0672ee1cc204e94f50` — `2026-12-17T1640Z_p2-panel-freepool-read-status.md`, входит в ТЗ |
| Кандидат | `096cc5a133efba0de550b5d00a6b434d8e923d52` |
| Родитель и предок бандла | `28a50d60337a358a1c85a57c1072a7902ab18075` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/panel-freepool-read-release-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `711dfd70358decffd13d7d9a198f0ca24c47393a36801245974bc53fe07bbbf6` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `57a1fe61a1abe46c59ba9a5e2b61ac15ab3060738f1db82ff3cf77b1bdd73872` — сверен на хосте, при сборке и в госте |
| SHA-256 baseline.tar | `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf` — два ресурса панели из `3813c835d623d01432e82e911d01905f2371776f`; сверен на хосте и в госте |
| SHA-256 списка изменённых путей | `3850bf433807faeb41b34cb19d79789e9d36c7405b2791fe985ea673d1f806eb` — 2 файла: `docs/helpers/release_archive_web.py`, `tests/panel_server_tabs_browser.py` |
| Прежний принятый архив | `23c5b49d3fc776ce72a826dabeb0e0a1fb8dc733` — отличий поставляемых файлов от него только 2 UI-файла (`app.js`, `index.html`); `git diff` по `README.md`, `pyproject.toml`, `config.example.toml`, `src`, `packaging`, `vpn_ui`, `third_party` — ровно эти два файла |
| Принятая правка FreePool | `37ba586dd9404269470a6a67161d11b6f1c13bd5` — `git diff --exit-code` по `src/xgw/ui` подтвердил совпадение UI-файлов кандидата с принятой правкой |
| Новая сборка (обе одинаковы) | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 208 593 байт, SHA-256 `5cb441ab89a507d2667ecf7596a43060e9a573dc40c2f47c13a2dc495cd408d0`; `.sha256` сверен, `cmp` сборок `a` и `b` — совпал |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255, cc/make/pkg-config; сборка: lua5.4 `5.4.6`, libnetfilter_queue `1.0.5`, libnfnetlink `1.0.2`, libmnl `1.0.5`, libcap `2.66`, zlib `1.3`; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, Playwright `1.66.0` (wheel `1c761e39d5b665e38d99abf939781ea41d4d23a18c161683816c353d9726a143`), Firefox `162.0`, Chromium `160.0.8195.19`; `qemu-img` 8.2.2; `boot_id` измерительного гостя `5ae63ff2-62fd-49dc-b78a-075742aadef6` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `baseline` (`3813c835`), `previous_release` (`23c5b49d`), `accepted_ui` (`37ba586d`) существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 файла; SHA-256 `candidate.tar`, `baseline.tar` и `sources.sha256` совпали; состав поставки от прежнего архива — только два UI-файла; UI кандидата побайтно равен принятой правке `37ba586d` |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` после подготовки браузеров и после измерительного прогона — 0 ошибок (итог 13,17 % allocated) |
| `BROWSER_SETUP` | **PASS** | `apt-get update` и `apt-get install -y python3-venv` — RC=0 с первой попытки; venv создан; колесо Playwright `1.66.0` скачано, SHA-256 `1c761e39…` сверен, установлено; `install-deps` и `install` для `firefox` и `chromium` — все четыре вызова RC=0 с первой попытки; `BROWSER_SETUP=PASS`, дерево браузеров `firefox-1586`, `chromium-1259`, `chromium_headless_shell-1259`, `ffmpeg-1013` (~1,3 ГБ); подготовительный QEMU завершился с кодом 0 |
| `BUILD_NATIVE` | **PASS** | две сборки на ThinkCentre из `candidate.tar` (`umask 077` и `umask 022`) с `cc`, `make`, `pkg-config`, `lua5.4 5.4.6`, `libnetfilter_queue 1.0.5`, `libnfnetlink 1.0.2`, `libmnl 1.0.5`, `libcap 2.66`, `zlib 1.3`; каждая собрала ровно один `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, `.sha256` каждой сверен; `BUILD_NATIVE=PASS` |
| `REPRODUCIBLE` | **PASS** | архивы сборок `a` и `b` совпали `cmp`; SHA-256 обеих сборок — `5cb441ab…`, размер 2 208 593 байта; `REPRODUCIBLE=PASS`; в госте дополнительно сверены `.sha256` файла и сам архив по `XGW_RELEASE_SHA256` (`ARCHIVE=PASS`) |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; измерительный гость без сетевого адаптера (единственный интерфейс — `lo`) |
| `FIREFOX` | **PASS** | Firefox `162.0`, `BROWSER_firefox RC=0`: `ARCHIVE=PASS SHA256=5cb441ab…`; `MANIFEST=MATCH FILES=636`; `INSTALLED_ASSETS=PASS FILES=10`; `IMPORTS=INSTALLED_PREFIX`; `BASELINE=REPRODUCED ARROW_OPENS_POOL=YES`; `SERVED_ASSETS=PASS FILES=8`; `CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`; `TOOLTIPS=PASS FOCUS=PASS HOVER=PASS ESCAPE=PASS MOBILE_WIDTH=PASS`; **`POOL_STATUS=PASS UNAVAILABLE=PASS EMPTY=PASS FOCUS=PASS`** |
| `CHROMIUM` | **PASS** | Chromium `160.0.8195.19`, `BROWSER_chromium RC=0`: те же метки, включая `IMPORTS=INSTALLED_PREFIX`, `MANIFEST=MATCH FILES=636`, `INSTALLED_ASSETS=PASS FILES=10`, `SERVED_ASSETS=PASS FILES=8`, `BASELINE=REPRODUCED`, `CANDIDATE=PASS`, `TOOLTIPS=PASS`, **`POOL_STATUS=PASS UNAVAILABLE=PASS EMPTY=PASS FOCUS=PASS`** |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU измерительного прогона завершился с кодом 0; `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` (17:13:47Z) до `reboot: Power down` около 9,1 с; от запуска QEMU до выхода около 4 мин 06 с |
| `APPLY` | **`SKIPPED`** | установка на рабочий шлюз не выполнялась; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Сборка и проверка панели из временного префикса

- **Поставка:** относительно прежнего принятого архива `23c5b49d` изменились только
  `src/xgw/ui/app.js` и `src/xgw/ui/index.html`; их содержимое побайтно равно принятой
  правке FreePool `37ba586d`. Остальные поставляемые файлы не менялись.
- **Сборка:** две независимые сборки из `candidate.tar` на ThinkCentre с разными `umask`
  дали побайтно одинаковый Linux-архив `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` (2 208 593
  байта, SHA-256 `5cb441ab…`); контрольная сумма каждой сборки сверена.
- **Временная установка:** помощник `release_archive_web` сверил SHA-256 архива, распаковал
  его, установил в отдельный временный префикс (`MANIFEST=MATCH FILES=636`,
  `IMPORTS=INSTALLED_PREFIX`) и проверил на диске все 10 ресурсов `PANEL_UI_FILES`
  (`INSTALLED_ASSETS=PASS FILES=10`), включая лицензии/служебные файлы.
- **HTTP-ресурсы:** подтверждена побайтная выдача 8 ресурсов из установленного префикса:
  `index.html` (`/`), `zapret2.html` (`/zapret2`), `app.css`, `app.js`, `icon.svg`,
  `zapret2.css`, `zapret2.js`, а для неавторизованного клиента — `login.html` (`/`):
  `SERVED_ASSETS=PASS FILES=8` в обоих браузерах.
- **Браузеры:** для каждого движка подтверждены прежний контроль клавиатурных вкладок по
  `baseline.tar` из `3813c835` (`BASELINE=REPRODUCED`), клавиатурная навигация и отсутствие
  запроса при фокусе (`CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`),
  подсказки действий (`TOOLTIPS=PASS FOCUS=PASS HOVER=PASS ESCAPE=PASS MOBILE_WIDTH=PASS`) и
  статус FreePool (`POOL_STATUS=PASS UNAVAILABLE=PASS EMPTY=PASS FOCUS=PASS`): первый
  `/api/pool` — 503 с сообщением о повторе, второй — успешный пустой список с отдельным
  состоянием, без POST и потери фокуса.

## Подготовка браузеров и завершение гостя

Подготовка браузеров выполнена в одноразовой копии принятого qcow2 с временным сетевым
адаптером (`e1000`, user-mode NAT; затем сеть отключена). Все шаги подготовки прошли с
первой попытки: `apt-get update`/`install python3-venv` — RC=0, колесо Playwright `1.66.0`
сверено по SHA-256 `1c761e39…` и установлено, `playwright install-deps` и
`playwright install` для `firefox`/`chromium` — RC=0. Подготовительный QEMU завершился
штатно (код 0) примерно за 7 мин 18 с; `qemu-img check` — 0 ошибок.

Измерительный гость запущен на той же копии без сетевого адаптера (только `lo`); входы
(`candidate.tar`, `baseline.tar`, `sources.sha256`), новая сборка и её `.sha256` переданы
на диске только для чтения. SHA-256 входов и архива сверены до и после прогона
(`FINAL_INPUT_SHA_RC=0`, `FINAL_ARCHIVE_DIGEST_RC=0`); `XGW_RELEASE_SHA256` взят из лога
сборки. После проверок отправлен один `sudo -n systemctl poweroff` (код 0):
`POWEROFF_REQUEST` в 17:13:47Z, `reboot: Power down` примерно через 9,1 с; QEMU завершился с
кодом 0, `qemu-img check` — без ошибок (0 ошибок, 13,17 % allocated), помощник —
`state=PASS`, `guest_power_down=true`, ошибок диска до и после маркера 0/0. Логи браузеров,
маркеры, `PACKAGES.log`, журналы сборки и подготовки сохранены локально.

Рабочий шлюз в проверке не менялся: контрольные суммы его конфигурационных файлов и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали до и после; таймеры, очереди, unit-файлы и файлы шлюза не
изменялись. Одноразовая копия, seed/обменные диски, распакованные кандидат/базовая версия,
временные каталоги и venv с браузерами удалены; установка на шлюз не выполнялась. Для
рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `096cc5a1` отличается от прежнего принятого архива `23c5b49d` только
`src/xgw/ui/app.js` и `src/xgw/ui/index.html` (побайтно равны принятой правке FreePool
`37ba586d`); остальные поставляемые файлы не менялись. Две сборки дали побайтно одинаковый
архив (SHA-256 `5cb441ab…`, 2 208 593 байта), временная установка подтвердила
`MANIFEST=MATCH FILES=636`, 10 веб-файлов на диске, побайтную выдачу 8 HTTP-ресурсов и
`IMPORTS=INSTALLED_PREFIX`; Firefox `162.0` и Chromium `160.0.8195.19` прошли прежние
проверки вкладок/подсказок и `POOL_STATUS=PASS UNAVAILABLE=PASS EMPTY=PASS FOCUS=PASS`.
Гость выключен штатно, рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
