# ThinkCentre · P1 · Linux-архив с исправлениями фокуса серверных списков

Сборка двух Linux-архивов из закреплённого кандидата `9607f12a` и проверка веб-панели из
временного установленного префикса. Относительно прежнего принятого архива `096cc5a1` в
поставке изменился только `src/xgw/ui/app.js`; JavaScript побайтно равен принятой правке
фокуса `2e945035`. Временная установка подтвердила манифест (636 файлов), 10 веб-ресурсов
на диске, побайтную выдачу 8 HTTP-ресурсов, прежние вкладки/подсказки/статус чтения
FreePool, а также удержание фокуса в списках подписок и FreePool: в качестве контроля
использован UI прежнего архива `096cc5a1` — на нём воспроизведена потеря фокуса в обоих
списках (`POOL_FOCUS_BASELINE=REPRODUCED`, `SUBS_FOCUS_BASELINE=REPRODUCED`), на кандидате
оба сценария прошли (`POOL_FOCUS=PASS`, `SUBS_FOCUS=PASS`). `PIN`, `IMAGE`, `BROWSER_SETUP`,
`BUILD_NATIVE`, `REPRODUCIBLE`, `PACKAGES`, `FIREFOX`, `CHROMIUM`, `SHUTDOWN` — **PASS**;
рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-panel-server-focus-release-2026-12-17-9607f12a` |
| SHA ТЗ (коммит публикации карточки) | `ef885629cb2b79b9b9c2b76f243e2bb77ee076ce` |
| Предыдущий отчёт очереди | `82a36bca33fc20b0e48042322a4447ccfc7be701` — `2026-12-17T1832Z_p2-panel-subscription-refresh-focus.md`, входит в ТЗ |
| Кандидат | `9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2` |
| Родитель и предок бандла | `3a0c5c07b684aab7de3426491edbdec3f7f62aa8` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/panel-server-focus-release-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `ddc224b3fe531f99eda43c4720e5d632906f9349f576ad341df9ca94ec5d5036` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `ebd39309917c35121df4ea113e567f6ae5a9a3740d96883f6b6e4b9379f7b50a` — сверен на хосте, при сборке и в госте |
| SHA-256 списка изменённых путей | `efab89ff5f1d31abb965417470dd03649de5ec240500da3340564367a9adc502` — 1 файл: `docs/helpers/release_archive_web.py` |
| Прежний принятый архив и контроль фокуса | `096cc5a133efba0de550b5d00a6b434d8e923d52` — отличий поставляемых файлов от него только `src/xgw/ui/app.js`; SHA-256 `focus-baseline.tar` `bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1` (два UI-файла прежнего архива); сверен на хосте и в госте |
| Принятая правка фокуса | `2e945035091d318b6206da5da97a7527827a8ad1` — `git diff --exit-code` по `src/xgw/ui` подтвердил совпадение UI-файлов кандидата с принятой правкой |
| Контрольная версия клавиатурных вкладок | `3813c835d623d01432e82e911d01905f2371776f` — SHA-256 `baseline.tar` `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf`; сверен на хосте и в госте |
| Новая сборка (обе одинаковы) | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 209 135 байт, SHA-256 `9ab6db2195fc7c35e0b759ae2bc6be323fe69e4aa09f90bef51f4fe6551d8299`; `.sha256` сверен, `cmp` сборок `a` и `b` — совпал |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255, cc/make/pkg-config; сборка: lua5.4 `5.4.6`, libnetfilter_queue `1.0.5`, libnfnetlink `1.0.2`, libmnl `1.0.5`, libcap `2.66`, zlib `1.3`; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, Playwright `1.66.0` (wheel `1c761e39d5b665e38d99abf939781ea41d4d23a18c161683816c353d9726a143`), Firefox `162.0`, Chromium `160.0.8195.19`; `qemu-img` 8.2.2; `boot_id` измерительного гостя `bb868180-f71f-4bba-a699-4a7885150e86` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `baseline` (`3813c835`), `previous_release` (`096cc5a1`), `accepted_ui` (`2e945035`) существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 1 файл; SHA-256 `candidate.tar`, `baseline.tar`, `focus-baseline.tar` и `sources.sha256` совпали; состав поставки от прежнего архива — только `src/xgw/ui/app.js`; UI кандидата побайтно равен принятой правке `2e945035` |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` после подготовки браузеров и после измерительного прогона — 0 ошибок (итог 13,81 % allocated) |
| `BROWSER_SETUP` | **PASS** | `apt-get update` и `apt-get install -y python3-venv` — RC=0; venv создан; колесо Playwright `1.66.0` скачано, SHA-256 `1c761e39…` сверен, установлено; `install-deps` и `install` для `firefox` и `chromium` — все четыре вызова RC=0 с первой попытки; `BROWSER_SETUP=PASS`, дерево браузеров `firefox-1586`, `chromium-1259`, `chromium_headless_shell-1259`, `ffmpeg-1013` (~1,3 ГБ); подготовительный QEMU завершился с кодом 0 |
| `BUILD_NATIVE` | **PASS** | две сборки на ThinkCentre из `candidate.tar` (`umask 077` и `umask 022`) с `cc`, `make`, `pkg-config`, `lua5.4 5.4.6`, `libnetfilter_queue 1.0.5`, `libnfnetlink 1.0.2`, `libmnl 1.0.5`, `libcap 2.66`, `zlib 1.3`; каждая собрала ровно один `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, `.sha256` каждой сверен; `BUILD_NATIVE=PASS` |
| `REPRODUCIBLE` | **PASS** | архивы сборок `a` и `b` совпали `cmp`; SHA-256 обеих сборок — `9ab6db21…`, размер 2 209 135 байт; `REPRODUCIBLE=PASS`; в госте дополнительно сверены `.sha256` файла и сам архив по `XGW_RELEASE_SHA256` (`ARCHIVE=PASS`) |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; измерительный гость без сетевого адаптера (единственный интерфейс — `lo`) |
| `FIREFOX` | **PASS** | Firefox `162.0`, `BROWSER_firefox RC=0`: `ARCHIVE=PASS`; `MANIFEST=MATCH FILES=636`; `INSTALLED_ASSETS=PASS FILES=10`; `IMPORTS=INSTALLED_PREFIX`; `BASELINE=REPRODUCED ARROW_OPENS_POOL=YES`; `SERVED_ASSETS=PASS FILES=8`; `CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`; `TOOLTIPS=PASS FOCUS=PASS HOVER=PASS ESCAPE=PASS MOBILE_WIDTH=PASS`; `POOL_STATUS=PASS UNAVAILABLE=PASS EMPTY=PASS FOCUS=PASS`; **`POOL_FOCUS_BASELINE=REPRODUCED`**; **`SUBS_FOCUS_BASELINE=REPRODUCED`**; **`POOL_FOCUS=PASS SAME_ACTION=PASS FALLBACK=PASS OUTSIDE_FOCUS=PASS NO_WRITES=PASS`**; **`SUBS_FOCUS=PASS SAME_CONTROL=PASS FALLBACK=PASS NO_WRITES=PASS`** |
| `CHROMIUM` | **PASS** | Chromium `160.0.8195.19`, `BROWSER_chromium RC=0`: те же метки, включая `POOL_FOCUS_BASELINE=REPRODUCED`, `SUBS_FOCUS_BASELINE=REPRODUCED`, `POOL_FOCUS=PASS` и `SUBS_FOCUS=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU измерительного прогона завершился с кодом 0; `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` (19:16:54Z) до `reboot: Power down` около 5,5 с; от запуска QEMU до выхода около 4 мин 16 с |
| `APPLY` | **`SKIPPED`** | установка на рабочий шлюз не выполнялась; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Сборка и проверка панели из временного префикса

- **Поставка:** относительно прежнего принятого архива `096cc5a1` изменился только
  `src/xgw/ui/app.js`; его содержимое побайтно равно принятой правке фокуса `2e945035`.
  Остальные поставляемые файлы (`index.html`, `packaging`, `src`, `vpn_ui`, `third_party`,
  `README.md`, `pyproject.toml`, `config.example.toml`) не менялись.
- **Сборка:** две независимые сборки из `candidate.tar` на ThinkCentre с разными `umask`
  дали побайтно одинаковый Linux-архив `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` (2 209 135
  байт, SHA-256 `9ab6db21…`); контрольная сумма каждой сборки сверена.
- **Временная установка:** помощник `release_archive_web` сверил SHA-256 архива, распаковал
  его, установил в отдельный временный префикс (`MANIFEST=MATCH FILES=636`,
  `IMPORTS=INSTALLED_PREFIX`) и проверил на диске все 10 ресурсов `PANEL_UI_FILES`
  (`INSTALLED_ASSETS=PASS FILES=10`), включая лицензии/служебные файлы.
- **HTTP-ресурсы:** подтверждена побайтная выдача 8 ресурсов из установленного префикса:
  `index.html` (`/`), `zapret2.html` (`/zapret2`), `app.css`, `app.js`, `icon.svg`,
  `zapret2.css`, `zapret2.js`, а для неавторизованного клиента — `login.html` (`/`):
  `SERVED_ASSETS=PASS FILES=8` в обоих браузерах.
- **Контроль фокуса:** помощник передал `--focus-baseline` (UI прежнего архива `096cc5a1`)
  как контроль для обоих сценариев. В каждом браузере подтверждено:
  - на прежнем UI фокус теряется после обновления и в подписках, и в FreePool —
    `SUBS_FOCUS_BASELINE=REPRODUCED`, `POOL_FOCUS_BASELINE=REPRODUCED`;
  - на кандидате в подписках фокус остаётся на том же комбобоксе приоритета
    (`SAME_CONTROL`), при исчезновении строки переходит на `#tab-subs` (`FALLBACK`), запросов
    `/api/pool` и записей/POST нет (`NO_WRITES`);
  - на кандидате в FreePool фокус остаётся на той же кнопке действия (`SAME_ACTION`), при
    исчезновении кнопки переходит на `#tab-pool` (`FALLBACK`), внешний фокус на
    `#pool-refresh` сохраняется (`OUTSIDE_FOCUS`), 4 GET `/api/pool` без POST (`NO_WRITES`);
  - `POOL_STATUS=PASS UNAVAILABLE=PASS EMPTY=PASS FOCUS=PASS`, прежние проверки
    клавиатурных вкладок (`baseline.tar` из `3813c835`) и подсказок (`TOOLTIPS=PASS`)
    прошли без изменений.

## Подготовка браузеров и завершение гостя

Подготовка браузеров выполнена в одноразовой копии принятого qcow2 с временным сетевым
адаптером (`e1000`, user-mode NAT; затем сеть отключена): `apt-get update` и
`apt-get install -y python3-venv` — RC=0; колесо Playwright `1.66.0`
(`playwright-1.66.0-py3-none-manylinux1_x86_64.whl`, SHA-256 `1c761e39…`) сверено и
установлено; `playwright install-deps` и `playwright install` для `firefox` и `chromium` —
все четыре вызова RC=0 с первой попытки; `BROWSER_SETUP=PASS`, загружены `firefox-1586`,
`chromium-1259`, `chromium_headless_shell-1259`, `ffmpeg-1013` (~1,3 ГБ). Подготовительный
QEMU завершился штатно (код 0) примерно за 10 мин 19 с; `qemu-img check` — 0 ошибок.

Измерительный гость запущен на той же копии без сетевого адаптера (только `lo`); входы
(`candidate.tar`, `baseline.tar`, `focus-baseline.tar`, `sources.sha256`), новая сборка и её
`.sha256` переданы на диске только для чтения. SHA-256 входов и архива сверены до и после
прогона (`FINAL_INPUT_SHA_RC=0`, `FINAL_ARCHIVE_DIGEST_RC=0`); `XGW_RELEASE_SHA256` взят из
лога сборки. После проверок отправлен один `sudo -n systemctl poweroff` (код 0):
`POWEROFF_REQUEST` в 19:16:54Z, `reboot: Power down` примерно через 5,5 с; QEMU завершился с
кодом 0, `qemu-img check` — без ошибок (0 ошибок, 13,81 % allocated), помощник —
`state=PASS`, `guest_power_down=true`, ошибок диска до и после маркера 0/0. Логи браузеров,
маркеры, `PACKAGES.log`, журналы сборки и подготовки сохранены локально.

Рабочий шлюз в проверке не менялся: контрольные суммы его конфигурационных файлов и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали до и после; таймеры, очереди, unit-файлы и файлы шлюза не
изменялись. Одноразовая копия, seed/обменные диски, распакованные кандидат/базовые версии,
временные каталоги и venv с браузерами удалены; установка на шлюз не выполнялась. Для
рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `9607f12a` отличается от прежнего принятого архива `096cc5a1` только
`src/xgw/ui/app.js` (побайтно равен принятой правке фокуса `2e945035`); остальные
поставляемые файлы не менялись. Две сборки дали побайтно одинаковый архив (SHA-256
`9ab6db21…`, 2 209 135 байт), временная установка подтвердила `MANIFEST=MATCH FILES=636`,
10 веб-ресурсов на диске, побайтную выдачу 8 HTTP-ресурсов и `IMPORTS=INSTALLED_PREFIX`.
На прежнем UI воспроизведена потеря фокуса в обоих списках (`POOL_FOCUS_BASELINE`,
`SUBS_FOCUS_BASELINE` = `REPRODUCED`); кандидат сохраняет фокус в подписках и FreePool,
возвращает его на активную вкладку при исчезновении элемента, не забирает внешний фокус и
не делает запросов записи. Firefox `162.0` и Chromium `160.0.8195.19` подтвердили все метки;
гость выключен штатно, рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
