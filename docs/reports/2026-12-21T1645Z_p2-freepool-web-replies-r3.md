# ThinkCentre · P2 · Подсказки FreePool после Escape и Tab · R3

R3 подтвердил исправление: в **обоих браузерах** прошли **8/8** контролей и
**10/10** сценариев кандидата. На старых ресурсах `634390bc` (до исправления
подсказок) воспроизведён прежний дефект: при неподвижной мыши над «Все» и
фокусе на «Отвечают» `Escape` закрывает подсказки, после `Tab` подсказка «Все»
остаётся скрытой — `POOL_TOOLTIP_BASELINE=REPRODUCED HOVERED_FOCUS=HIDDEN`.
На кандидате `09a60efb` подсказка открывается заново:
`POOL_TOOLTIP_FOCUS=PASS ESCAPE=PASS TAB_RETURN=PASS POOL_READS=1
NO_WRITES=PASS`. Исправление не сломало исходный сценарий фильтра:
`POOL_REPLIES=PASS ORDER=PASS AGE=PASS PIN=PASS CATALOG=PASS MOBILE_TIPS=PASS
POOL_READS=1 NO_WRITES=PASS` в Firefox и Chromium. Node-фикстуры — **66/66**
(четыре случая `FreePool replies` и новый `FreePool tips reopen`), RC=0.
`PIN`, `NODE`, `CACHE`, `FIREFOX`, `CHROMIUM`, `OFFLINE_GUEST`, `ENVIRONMENT`,
`BASELINE_ASSETS`, `MARKERS`, `CLEANUP`, `SHUTDOWN` — PASS. **Итог — PASS.**
`PANEL` 274/274 и `AUDIT` 274/274 зачтены по отчёту `03d1627d` и не
повторялись; их результаты отделены от новых. `HOST_SUDO=SKIPPED`,
`PRIORITY_CHANGE=SKIPPED`, `HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`; сборка,
установка, слияние и выпуск не выполнялись; `SYSTEMD_RELOAD_PENDING` остаётся
открытым, успех не даёт разрешения менять рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-freepool-web-replies-r3-2026-12-21-09a60efb` |
| SHA ТЗ (коммит карточки и бандла) | `0cd5f8ba3d94e19771016f96f03df783c262b952` |
| Предыдущий отчёт и ТЗ | отчёт `93c9f4e54cc77dde299a089aa4bbd9285d0af983` (`2026-12-21T1605Z_p2-freepool-web-replies-r2.md`, SHA-256 `38f84b946563d0f38ebd1fdfc1cfbbd2b1cd8296e0f28072f3726e479eb3f147`); его ТЗ `a1c8b8bfa5b13f92da6ed52b87945d58b6a0df5c` |
| Кандидат | `09a60efbe699b73be3785b60a2a52d975f04055b` |
| Родитель и предок бандла | `634390bc9552427ebcef983cc6840b268911a6c0` — совпал (`candidate^`) |
| Контроль без фильтра | `7c0037513ac079218b4b2eaabdfe1fe391e83b83`; baseline-ответы: `index.html` `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2`, `app.js` `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657`, `app.css` `9b31d20a438157a118dbd459feff852801afe3b893b38d12a4e9d8d3335c8bf8`; архив `67edef559f8e793209a5de11b61626d75643899b3d0235de1bf595f738674ec9` |
| Контроль до исправления подсказок | `634390bc9552427ebcef983cc6840b268911a6c0`; baseline-ответы: `index.html` `c1828d0dfb47b1c5c085585cf518c06cff976b222201e9f6e163357061b7ccd5`, `app.js` `a35b3bc1208d71e0a69ce0af2c487f80209f120938e7e7820a2686d69f73bdfd`, `app.css` `57af2e0da6f0a265dd145dc7cceaa50ae86906402944f76d83a921baa125a544`; архив `b89fb012b25f619e2deb305c76c3f58243ef67e7687183d95cbb966c0e4c75c6` |
| Ветка и SHA-256 бандла | `refs/heads/codex/freepool-web-replies-r3-20261221`; `925e1c80711f438a3342ae1cba3bebed6a7c7726d323abeaa49c9816c23a9866` — `sha256sum --strict -c` OK, `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `ef4b88563d4fb6ba98d1ad09f6d2346a461e6d1fce506ca3c69fce7a3cc75ed4`; изменены ровно 3 файла: `src/xgw/ui/app.js` (`b780e86687563ae92b5183cb6abe77503866a6dc2c08c94298655daaba23ca6a`), `tests/panel_server_tabs_browser.py` (`fc4b0d5babfb0a54794eaaf4a1d831124b8f132449e20ed607509ca572b355db`), `tests/test_panel_reads_web.cjs` (`6f6bb662b2d14de7d68dcd727c93bbf4fb9a5fa035b3b6386a407580375564cc`); `index.html`, `app.css` и поставка не менялись |
| SHA-256 остальных baseline-архивов | `device-baseline.tar` `4a365abb8d4e89ec0805b1f1574152330634262efad1cb3a9343c1535d13b8fa`; `keyboard-baseline.tar` `8552ec7b8fc3d744913f8cd8e52047f581546286e6d39399b0fe3110c50955fd`; `list-baseline.tar` `796ac8a0c905e86101985ddbd95057c143915c49c2f588dc00946210e6619b26`; `dialog-baseline.tar` `2606103dec899ed0f60f8ef22934eb05f77090010e4cfc4c9070f74da2dde34c` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до/после |
| Кеш браузеров | `browser-base.qcow2` `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8`; `browser-base.json` `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad`; Playwright `1.66.0` — сверены до/после |
| SHA-256 Node и журналов | `NODE.log` `438e11ba5b98bcdb778e5b627ced932f16c27b2fa55222d0e440106f224cb2e8`; Firefox: `BROWSER-firefox.log` `38ae8fa045e1fa9b25f2f4c4ac956620e27f7dd0a6f52be7c0c16730bab382ae`, `CLEANUP-firefox.log` `f17ddb97eab674ec2d528cd05eed6f58ca372a9d79f054f3bbc24d2631b748c0`, `MARKERS-firefox.log` `4b7ff25489db10263129d977cc9ff2a42c21a6a1a69be5e270fffa198c4759a2`; Chromium: `BROWSER-chromium.log` `d5111e2e0f4b9900d383da16275239682708a7c43c435ce3048e583dac911209`, `CLEANUP-chromium.log` `4141325f1e5252dacba7264a36df81b5be8dc6b47dd5fb5abae93d899b51d9c1`, `MARKERS-chromium.log` `4b7ff25489db10263129d977cc9ff2a42c21a6a1a69be5e270fffa198c4759a2` |
| SHA-256 последовательных журналов | Firefox `06c32977b5cc2a70eabf3b4b3276ea4576ce0c735b18af5ffb761966f5a6bb79`; Chromium `2d47b985092d907f9a590139ec27126ca9d8c2b204ebc5bd80e687b2b2b69155` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, Node.js `v24.22.3`; гости: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3; Firefox `162.0`, Chromium `160.0.8195.19`, Playwright `1.66.0`; `boot_id` в каждом госте до/после совпал, значения не публикуются |
| Окна VM | Firefox 16:27:29–16:33:07Z (5 мин 38 с; старт гостя 16:28:33Z); Chromium 16:33:18–16:37:34Z (4 мин 16 с; старт 16:34:37Z) |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; отчёт `93c9f4e5` — предок ТЗ, его родитель `a1c8b8bf…`; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `634390bc…`; `git archive` родителя `22832e73…`; изменены ровно 3 файла; SHA-256 файлов, `candidate.tar`, шести baseline-архивов, `sources.sha256`, принятого qcow2 и кеша браузеров совпали; оба оверлея созданы из кеша |
| `NODE` | **PASS** | `node --test` по `test_panel_reads_web.cjs` и `test_zapret2_web_refresh.cjs`: **66 tests, 66 pass, 0 fail, 0 cancelled, 0 skipped, 0 todo** (1239,46 мс), Node `v24.22.3`, RC=0. Новый случай № 30 `FreePool tips reopen on keyboard entry after Escape dismissed a hovered neighbour` прошёл; четыре случая `FreePool replies` (№ 26–29) прошли: сортировка между источниками без допуска и выдуманной скорости; отбрасывание failed/unmeasured/malformed/old/future; истечение между опросами без новой сводки/минуты; отсутствие неизмеренных записей в основном DOM |
| `CACHE` | **PASS** | `browser-base.qcow2`, `browser-base.json` и Playwright `1.66.0` сверены до/после обоих гостей; принятый qcow2 и кеш не изменились |
| `FIREFOX` | **PASS** | `BROWSER=firefox VERSION=162.0`; `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0`; **8/8 контролей** и **10/10 сценариев кандидата**; `POOL_REPLIES=PASS ORDER=PASS AGE=PASS PIN=PASS CATALOG=PASS MOBILE_TIPS=PASS POOL_READS=1 NO_WRITES=PASS`; `POOL_TOOLTIP_BASELINE=REPRODUCED HOVERED_FOCUS=HIDDEN`; `POOL_TOOLTIP_FOCUS=PASS ESCAPE=PASS TAB_RETURN=PASS POOL_READS=1 NO_WRITES=PASS`; `BROWSER_firefox RC=0`, `MARKERS RC=0`, `CLEANUP RC=0`; длительность браузерного сценария ≈206 с, `CLEANUP_FIRST=0 CLEANUP_FINAL=0 WAIT_S=0.02` |
| `CHROMIUM` | **PASS** | `BROWSER=chromium VERSION=160.0.8195.19`; `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0`; **8/8 контролей** и **10/10 сценариев кандидата**; те же маркеры `POOL_REPLIES…`, `POOL_TOOLTIP_BASELINE…`, `POOL_TOOLTIP_FOCUS…`; `BROWSER_chromium RC=0`, `MARKERS RC=0`, `CLEANUP RC=0`; длительность браузерного сценария ≈132 с, `CLEANUP_FIRST=0 CLEANUP_FINAL=0 WAIT_S=0.03` |
| `OFFLINE_GUEST` | **PASS** | в обоих гостях `noble_vm_baseline.sh --prepare-offline-guest`: `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`, `OFFLINE_GUEST=PASS`; `OFFLINE_RC=0`; сетевого адаптера нет |
| `ENVIRONMENT` | **PASS** | `noble_browser_env` подтвердил в обоих гостях `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0` (venv, кеш браузеров, только `lo`), `OFFLINE_GUEST=PASS`; входы сверены после (`INPUTS_AFTER_RC=0`); `boot_id` до/после совпал |
| `BASELINE_ASSETS` | **PASS** | `CASES=18 BASELINE_ASSETS=8` в каждом браузере; на каждом из 8 контролей — `BASELINE_ASSETS=PASS FILES=3` и точные SHA-256 `index.html`, `app.js`, `app.css`; для `check_pool_replies` совпали `cd03f142…`/`57bc6868…`/`9b31d20a…`, для `check_pool_tooltip_focus` — `c1828d0d…`/`a35b3bc1…`/`57af2e0d…`; остальные контроли — `416e1088…`, `cb21e640…`/`2df0364f…`/`b976f17a…`, `app.css` `9b31d20a…` |
| `MARKERS` | **PASS** | в обоих браузерах `CASES=18 BASELINE_ASSETS=8`, `MARKERS=PASS CONTROLS=8 CANDIDATE_CASES=10`, `MARKERS_* RC=0`; все пять обязательных маркеров встречаются ровно по одному разу; ожидаемый список из 18 `CASE` и 8 `BASELINE_ASSETS` совпал полностью |
| `CLEANUP` | **PASS** | Firefox: `CLEANUP_FIRST=0 CLEANUP_FINAL=0 WAIT_S=0.02`; Chromium: `CLEANUP_FIRST=0 CLEANUP_FINAL=0 WAIT_S=0.03`; браузерных/Playwright-процессов не осталось; рабочие каталоги удалены, временных каталогов 0; признаков установки XGW нет |
| `SHUTDOWN` | **PASS** | в каждом госте один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок (Firefox 0,81 % allocated / 16,08 % fragmented / end offset 176 029 696; Chromium 0,48 % / 16,90 % / 104 267 776); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; журналы/образ/кеш/входы сверены |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостей (штатная подготовка офлайн-окружения и однократный `systemctl poweroff`) |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `HOST_RELOAD` | **SKIPPED** | команды systemd, обращения к рабочему шлюзу, панели, секретам, журналам, трафику и резервной копии отката на хосте не выполнялись |
| `APPLY` | **SKIPPED** | сборка, установка, слияние, тег, выпуск и изменение настроек/рабочего шлюза не выполнялись |

## Контроли и сценарии по ролям

**8 контролей** (`BASELINE`): `check_baseline` (`keyboard-baseline`),
`check_pool_replies` (`replies-baseline`), `check_pool_tooltip_focus`
(`tooltip-baseline`), `check_pool_focus_refresh` и
`check_subscription_focus_refresh` (`list-baseline`),
`check_subscription_dialog_focus` и `check_link_dialog_focus`
(`dialog-baseline`), `check_device_focus_refresh` (`device-baseline`).
**10 сценариев кандидата**: `check_candidate`, `check_action_tooltips`,
`check_pool_status`, `check_pool_replies`, `check_pool_tooltip_focus`,
`check_pool_focus_refresh`, `check_subscription_focus_refresh`,
`check_subscription_dialog_focus`, `check_link_dialog_focus`,
`check_device_focus_refresh`. В каждом браузере — 18 `CASE`-строк и 8
`BASELINE_ASSETS`-строк; прошли все 18/18.

**Контроли — 8/8 в обоих браузерах, включая оба контроля FreePool.** На
`7c003751` (без фильтра) подтверждены `POOL_REPLIES_BASELINE=REPRODUCED
OLD_VISIBLE=YES`, `BASELINE=REPRODUCED ARROW_OPENS_POOL=YES` и прежние контроли
фокуса/устройств/диалогов; на `634390bc` (до исправления подсказок)
воспроизведён дефект: `POOL_TOOLTIP_BASELINE=REPRODUCED HOVERED_FOCUS=HIDDEN`
при неподвижной мыши над «Все» и фокусе на «Отвечают». Три ответа каждого
контроля побайтно совпали с baseline-архивами.

**Исходная проверка фильтра (`check_pool_replies`) — PASS в обоих браузерах.**
Наблюдаемые переходы: при открытии видны три отвечающих сервера из шести;
порядок задержек — `12 мс` (`VPN Gate`), `23 мс` (`VPNBook`, участник),
`40 мс` (`VPNBook`, «На границе»); Xray заменил старое `99 мс` свежим `23 мс`;
скорость `17 Мбит/с` показана только измеренному участнику; у сервера без
допуска нет кнопки «Выбрать»; обе подсказки при ширине 390 px открываются с
клавиатуры и закрываются `Escape`; `Пробел` открывает «Все» (6 строк, 2
источника), очередь скрыта до раскрытия, мышь возвращает «Отвечают»; после
сдвига времени на секунду остаётся один ответ, фокус с исчезнувшего действия
возвращается к вкладке; затем показано отсутствие свежих проверок. Во всём
сценарии ровно один `GET /api/pool`, без POST/записей/браузерных ошибок и
внешнего трафика.

**Переходы с неподвижной мышью (`check_pool_tooltip_focus`) — PASS в обоих
браузерах.** На `634390bc` подсказка «Все» после `Escape` на «Отвечают» и
`Tab` остаётся скрытой (`POOL_TOOLTIP_BASELINE=REPRODUCED
HOVERED_FOCUS=HIDDEN`). На кандидате `09a60efb`: `Escape` закрывает подсказки и
сохраняет фокус; после `Tab` кнопка «Все» остаётся под неподвижным указателем,
получает фокус и открывает подсказку; после второго `Escape`, `Shift+Tab` и
`Tab` подсказка открывается повторно; выбранным остаётся фильтр «Отвечают».
Итог — `POOL_TOOLTIP_FOCUS=PASS ESCAPE=PASS TAB_RETURN=PASS POOL_READS=1
NO_WRITES=PASS`; смена положения мыши не требовалась.

**`PANEL` и `NODE`.** `NODE` выполнен в R3: 66/66. `PANEL` 274/274
(`test_panel` 264 + `test_panel_read_http` 1 + `test_release_archive_web` 9,
252,57 с) и `AUDIT` `BASELINE_CI=PASS MATCH=274/274` зачтены по отчёту
`03d1627d` и не повторялись; серверная часть не менялась.

## Завершение, очистка и сохранность

Оба гостя запущены по очереди с `-nic none` (только `lo`), входной диск —
`readonly=on`, `ro,noatime`; `OFFLINE_GUEST=PASS`; входы после каждого гостя
совпали; принятый qcow2, кеш браузеров, JUnit общей регрессии и панельные
артефакты не менялись. `boot_id` в каждом госте до/после совпал (значения не
публикуются). После возврата сценариев `CLEANUP_FIRST=0`, `CLEANUP_FINAL=0`;
процессов браузеров/Playwright не осталось, рабочие каталоги удалены, временных
каталогов 0, признаков установки XGW нет. `SHUTDOWN` обоих гостей — PASS,
`qemu-img check` — 0 ошибок; журналы, `MARKERS`, `CLEANUP`, образы и кеш
сверены. Временные диски, seed-ISO, оверлеи, pin-каталог и распакованные
каталоги удалены; логи, `NODE.log`, JSON и исходники сохранены локально. На
хосте `sudo`, `renice`/`chrt`, команды systemd и обращения к рабочему шлюзу не
выполнялись; нарушений границы нет.

## FINAL_DIGESTS

- Принятый qcow2: `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`.
- Кеш браузеров: `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8`
  (`browser-base.qcow2`), `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad`
  (`browser-base.json`).
- Архивы: `candidate.tar` `ef4b88563d4fb6ba98d1ad09f6d2346a461e6d1fce506ca3c69fce7a3cc75ed4`;
  `tooltip-baseline.tar` `b89fb012b25f619e2deb305c76c3f58243ef67e7687183d95cbb966c0e4c75c6`;
  `replies-baseline.tar` `67edef559f8e793209a5de11b61626d75643899b3d0235de1bf595f738674ec9`;
  `device-baseline.tar` `4a365abb8d4e89ec0805b1f1574152330634262efad1cb3a9343c1535d13b8fa`;
  `keyboard-baseline.tar` `8552ec7b8fc3d744913f8cd8e52047f581546286e6d39399b0fe3110c50955fd`;
  `list-baseline.tar` `796ac8a0c905e86101985ddbd95057c143915c49c2f588dc00946210e6619b26`;
  `dialog-baseline.tar` `2606103dec899ed0f60f8ef22934eb05f77090010e4cfc4c9070f74da2dde34c`.
- Baseline-ответы: без фильтра `7c003751` — `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2`,
  `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657`,
  `9b31d20a438157a118dbd459feff852801afe3b893b38d12a4e9d8d3335c8bf8`;
  до исправления подсказок `634390bc` — `c1828d0dfb47b1c5c085585cf518c06cff976b222201e9f6e163357061b7ccd5`,
  `a35b3bc1208d71e0a69ce0af2c487f80209f120938e7e7820a2686d69f73bdfd`,
  `57af2e0da6f0a265dd145dc7cceaa50ae86906402944f76d83a921baa125a544`.
- Node: `NODE.log` `438e11ba5b98bcdb778e5b627ced932f16c27b2fa55222d0e440106f224cb2e8`.
- Логи Firefox: `BROWSER-firefox.log` `38ae8fa045e1fa9b25f2f4c4ac956620e27f7dd0a6f52be7c0c16730bab382ae`;
  `CLEANUP-firefox.log` `f17ddb97eab674ec2d528cd05eed6f58ca372a9d79f054f3bbc24d2631b748c0`;
  `MARKERS-firefox.log` `4b7ff25489db10263129d977cc9ff2a42c21a6a1a69be5e270fffa198c4759a2`;
  журнал VM `06c32977b5cc2a70eabf3b4b3276ea4576ce0c735b18af5ffb761966f5a6bb79`.
- Логи Chromium: `BROWSER-chromium.log` `d5111e2e0f4b9900d383da16275239682708a7c43c435ce3048e583dac911209`;
  `CLEANUP-chromium.log` `4141325f1e5252dacba7264a36df81b5be8dc6b47dd5fb5abae93d899b51d9c1`;
  `MARKERS-chromium.log` `4b7ff25489db10263129d977cc9ff2a42c21a6a1a69be5e270fffa198c4759a2`;
  журнал VM `2d47b985092d907f9a590139ec27126ca9d8c2b204ebc5bd80e687b2b2b69155`.
- `OFFLINE-GUEST.log` оба `4079db5bd5e71afcbc799ebd108765bd0cef5fcefb31c15610dcd608057ca7a4`;
  `IMAGE-CHECK` Firefox `0384bd9336bda465e1f0b96034ecd9a0f438cae5cb2a453e15d86c07524a4770`,
  Chromium `f5706bfccba2da7bddce9104eb06ad089b3f5daac84b4ece40d1e74a30c50afb`;
  `SHUTDOWN-*.json` оба `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305`.

## Вывод

**Итог проверки — PASS.** Исправление `09a60efb` в `app.js` подтверждено в
Firefox и Chromium: на родителе `634390bc` дефект подсказок воспроизведён
(`POOL_TOOLTIP_BASELINE=REPRODUCED HOVERED_FOCUS=HIDDEN`), на кандидате
подсказка после `Escape`/`Tab` открывается заново с неподвижной мышью
(`POOL_TOOLTIP_FOCUS=PASS ESCAPE=PASS TAB_RETURN=PASS`), при этом исходный
фильтр (`POOL_REPLIES=PASS…`, порядок 12/23/40 мс, ровно один GET, без POST)
и все 8 контролей/10 сценариев проходят в обоих браузерах; `MARKERS=PASS
CONTROLS=8 CANDIDATE_CASES=10`. Node — 66/66. `PIN`, `CACHE`, `OFFLINE_GUEST`,
`ENVIRONMENT`, `BASELINE_ASSETS`, `CLEANUP`, `SHUTDOWN` — PASS; временные
ресурсы удалены. `APPLY=SKIPPED`, установка/слияние/выпуск не выполнялись,
рабочий шлюз не затрагивался; `SYSTEMD_RELOAD_PENDING` остаётся открытым.
