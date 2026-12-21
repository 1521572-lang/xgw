# ThinkCentre · P2 · Веб-фильтр FreePool в Firefox и Chromium · R2

R2 подтвердил исправление контроля: в **обоих** браузерах все **7/7** контролей
на старых ресурсах прошли, включая `POOL_REPLIES_BASELINE=REPRODUCED
OLD_VISIBLE=YES` и побайтовую сверку трёх baseline-ответов (`index.html`,
`app.js`, `app.css`) на каждом контроле. В **Chromium 160.0.8195.19** прошли все
**9/9** сценариев кандидата (`RC=0`, `MARKERS=PASS CONTROLS=7 CANDIDATE_CASES=9`,
`CLEANUP` 0 процессов). В **Firefox 162.0** контроли 7/7 и 8/9 сценариев
кандидата прошли, но `check_pool_replies ROLE=CANDIDATE` завершился
`AssertionError`: после закрытия первой подсказки по `Escape` и переноса фокуса
на кнопку «Все» подсказка `#pool-all-tip` осталась `hidden` (ожидалась
видимой). Маркер `POOL_REPLIES=PASS ORDER=PASS AGE=PASS PIN=PASS CATALOG=PASS
MOBILE_TIPS=PASS POOL_READS=1 NO_WRITES=PASS` в Firefox не напечатан; проверка
`MARKERS` вернула RC=1; общий RC Firefox — 1. **Итог проверки — FAIL**:
обязательный кандидатский сценарий не прошёл в Firefox, хотя контроль в обоих
браузерах исправен. `CLEANUP` и `SHUTDOWN` обоих гостей — PASS; `HOST_SUDO`,
`PRIORITY_CHANGE`, `HOST_RELOAD`, `APPLY` — `SKIPPED`; сборка, установка,
слияние и выпуск не выполнялись; `SYSTEMD_RELOAD_PENDING` остаётся открытым.
`NODE` 65/65 и `PANEL` 274/274 зачтены по отчёту `03d1627d` и в R2 не
повторялись; их результаты отделены от новых браузерных.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-freepool-web-replies-r2-2026-12-21-634390bc` |
| SHA ТЗ (коммит карточки и бандла) | `a1c8b8bfa5b13f92da6ed52b87945d58b6a0df5c` |
| Предыдущий отчёт и ТЗ | отчёт `03d1627de9d6ee957a8f97c2929f0008efae956e` (`2026-12-21T1530Z_p2-freepool-web-replies.md`, SHA-256 `543eac8d0b8f9978cdc420131bed44b9bc1926758628916476cd166c4e5a2c8d`); его ТЗ `780eeb9ff14df0dc20d46e07718294308aa4838e` |
| Кандидат | `634390bc9552427ebcef983cc6840b268911a6c0` |
| Родитель и предок бандла | `e38d11f82640ad83fb2d6f87cffa2d4055ff6721` — совпал (`candidate^`) |
| Контроль | `7c0037513ac079218b4b2eaabdfe1fe391e83b83`; baseline-ответы: `index.html` `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2`, `app.js` `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657`, `app.css` `9b31d20a438157a118dbd459feff852801afe3b893b38d12a4e9d8d3335c8bf8` |
| Ветка и SHA-256 бандла | `refs/heads/codex/freepool-web-replies-r2-20261221`; `0133677646eeaef3fdf13d6311948e1ce102e0515d0e04118bc1ecc5e8e6e884` — `sha256sum --strict -c` OK, `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `22832e7336dfabcb05db0e5d24fb88838c6188e269fd1c213abd84711cc9b0bb`; изменён ровно 1 файл `tests/panel_server_tabs_browser.py` (`c55bd26c939cf1187fdcb5ac417b5a502690d3583491d09587b48aa6d3200c29`; SHA-256 списка `55dda15e3178fb876aac870a2f5374ae0363ca99487bd56c95e5c15266b56124`); `app.css`, `app.js`, `index.html`, Node-тест и поставка не менялись |
| SHA-256 baseline-архивов | `replies-baseline.tar` `67edef559f8e793209a5de11b61626d75643899b3d0235de1bf595f738674ec9`; `device-baseline.tar` `4a365abb8d4e89ec0805b1f1574152330634262efad1cb3a9343c1535d13b8fa`; `keyboard-baseline.tar` `8552ec7b8fc3d744913f8cd8e52047f581546286e6d39399b0fe3110c50955fd`; `list-baseline.tar` `796ac8a0c905e86101985ddbd95057c143915c49c2f588dc00946210e6619b26`; `dialog-baseline.tar` `2606103dec899ed0f60f8ef22934eb05f77090010e4cfc4c9070f74da2dde34c` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до/после |
| Кеш браузеров | `browser-base.qcow2` `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8`; `browser-base.json` `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad`; Playwright `1.66.0` — сверены до/после |
| SHA-256 журналов | Firefox: `BROWSER-firefox.log` `60c07d416575c69ba2eb8ecd9e52b99434fb7c36b1fa10eeddbcf34df38ce72a`; `CLEANUP-firefox.log` `4141325f1e5252dacba7264a36df81b5be8dc6b47dd5fb5abae93d899b51d9c1`; `MARKERS-firefox.log` `b1ab4917635772b9843236f9d23094a0ba18587f50072deb19fafc819e8e7123`. Chromium: `BROWSER-chromium.log` `7da5fe9340e960d322b205d4a9aa46c10e9f51d3af2698b3abd365733fd7b263`; `CLEANUP-chromium.log` `9b6febf6cca89a8aa7d1919c71205c822634015084ac66935047b8a588d057dc`; `MARKERS-chromium.log` `7f98fb07b331cec76e47d638d81ef222e68fa0f3bdce4dd877155a285fbf32f1` |
| SHA-256 последовательных журналов | Firefox `26b16712ae0b504db539d8776c627db273b72e92e374821ed5164872c9dbd60e`; Chromium `3d816b80551dfb6b3b68ca620b275c5c7653ff1499b408c14fd697a5df9099f7` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гости: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3; Firefox `162.0`, Chromium `160.0.8195.19`, Playwright `1.66.0`; `boot_id` в каждом госте до/после совпал, значения не публикуются |
| Окна VM | Firefox 15:46:56–15:51:49Z (4 мин 53 с; старт гостя 15:47:49Z); Chromium 15:54:46–15:58:39Z (3 мин 53 с; старт гостя 15:55:49Z) |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; отчёт `03d1627d` — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `e38d11f8…`; изменён ровно один тестовый файл; SHA-256 файлов совпали; `candidate.tar`, пять baseline-архивов, `sources.sha256`, принятый qcow2 и кеш браузеров сверены; оба оверлея созданы из кеша |
| `CACHE` | **PASS** | `browser-base.qcow2` и `browser-base.json` сверены до/после обоих гостей; Playwright `1.66.0`; кеш и принятый образ не изменились |
| `FIREFOX` | **FAIL** | `BROWSER=firefox VERSION=162.0`; `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0`; **7/7 контролей PASS** и **8/9 сценариев кандидата PASS**; единственный отказ — `CASE=check_pool_replies ROLE=CANDIDATE RESULT=FAIL ERROR=AssertionError` в `tests/panel_server_tabs_browser.py:295`: `expect(tip).to_be_visible()` для `#pool-all-tip` получил `hidden`; общий `BROWSER_firefox RC=1`, `MARKERS RC=1`; `CLEANUP RC=0`; длительность браузерного сценария ≈193 с |
| `CHROMIUM` | **PASS** | `BROWSER=chromium VERSION=160.0.8195.19`; `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0`; **7/7 контролей** и **9/9 сценариев кандидата** PASS; `POOL_REPLIES=PASS ORDER=PASS AGE=PASS PIN=PASS CATALOG=PASS MOBILE_TIPS=PASS POOL_READS=1 NO_WRITES=PASS`; `BROWSER_chromium RC=0`, `MARKERS RC=0`, `CLEANUP RC=0`; длительность браузерного сценария ≈122 с |
| `OFFLINE_GUEST` | **PASS** | в обоих гостях `noble_vm_baseline.sh --prepare-offline-guest`: `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`, `OFFLINE_GUEST=PASS`; `OFFLINE_RC=0`; сетевого адаптера нет |
| `ENVIRONMENT` | **PASS** | `noble_browser_env` в обоих гостях подтвердил `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0` (venv, кеш браузеров, только `lo`); `OFFLINE_GUEST=PASS`; входы сверены до/после (`INPUTS_AFTER_RC=0`); `boot_id` до/после совпал |
| `BASELINE_ASSETS` | **PASS** | на каждом из 7 контролей в каждом браузере — `BASELINE_ASSETS=PASS FILES=3` и точные SHA-256 трёх ответов (`index.html`, `app.js`, `app.css`); для `check_pool_replies` совпали закреплённые `cd03f142…`, `57bc6868…`, `9b31d20a…`; `BASELINE_ASSETS=7/7` в обоих браузерах |
| `MARKERS` | **FAIL (Firefox) / PASS (Chromium)** | Chromium: `CASES=16 BASELINE_ASSETS=7`, `MARKERS=PASS CONTROLS=7 CANDIDATE_CASES=9`, RC=0. Firefox: `CASES=16 BASELINE_ASSETS=7`, но `actual != expected` из-за одного `RESULT=FAIL`; `MARKERS_firefox RC=1`, `MARKERS=PASS CONTROLS=7 CANDIDATE_CASES=9` не напечатан |
| `CLEANUP` | **PASS** | Firefox: `CLEANUP_FIRST=0 CLEANUP_FINAL=0 WAIT_S=0.03`, RC=0; Chromium: `CLEANUP_FIRST=0 CLEANUP_FINAL=0 WAIT_S=0.07`, RC=0; процессов браузеров/Playwright не осталось, рабочие каталоги удалены, временных каталогов 0; признаков установки XGW нет |
| `SHUTDOWN` | **PASS** | в каждом госте один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок (Firefox 0,85 % allocated / 17,17 % fragmented / end offset 183 173 120; Chromium 0,48 % / 17,23 % / 103 874 560); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; журналы/образ/кеш/входы сверены |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостей (штатная подготовка офлайн-окружения и однократный `systemctl poweroff`) |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `HOST_RELOAD` | **SKIPPED** | команды systemd, обращения к рабочему шлюзу, панели, секретам, журналам, трафику и резервной копии отката на хосте не выполнялись |
| `APPLY` | **SKIPPED** | сборка, установка, слияние, тег, выпуск и изменение настроек/рабочего шлюза не выполнялись |

## Контроли и сценарии по ролям

Роли: **7 контролей** (`check_baseline` — `keyboard-baseline`; `check_pool_replies`
— `replies-baseline`; `check_pool_focus_refresh` и
`check_subscription_focus_refresh` — `list-baseline`;
`check_subscription_dialog_focus` и `check_link_dialog_focus` — `dialog-baseline`;
`check_device_focus_refresh` — `device-baseline`) и **9 сценариев кандидата**
(`check_candidate`, `check_action_tooltips`, `check_pool_status`,
`check_pool_replies`, `check_pool_focus_refresh`,
`check_subscription_focus_refresh`, `check_subscription_dialog_focus`,
`check_link_dialog_focus`, `check_device_focus_refresh`). Всего 16 `CASE`-строк и
7 `BASELINE_ASSETS`-строк.

**Контроли — 7/7 в обоих браузерах.** Исправление R2 сработало: вход через
`page.request` с `max_redirects=0` сохраняет cookie, а `/` открывается отдельным
запросом; на старых ресурсах `7c003751` подтверждены
`POOL_REPLIES_BASELINE=REPRODUCED OLD_VISIBLE=YES`, `BASELINE=REPRODUCED
ARROW_OPENS_POOL=YES`, `POOL_FOCUS_BASELINE=REPRODUCED`,
`SUBS_FOCUS_BASELINE=REPRODUCED`, `SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED`,
`SOURCE_LINK_FOCUS_BASELINE=REPRODUCED`, `DEVICE_FOCUS_BASELINE=REPRODUCED
DEVICE_CONTROL=LOST RECORD_LINK=LOST`. Побайтовая сверка baseline-ответов
(`index.html`, `app.js`, `app.css`) прошла на каждом контроле; для
`check_pool_replies` SHA-256 совпали с закреплёнными.

**Chromium — 9/9 сценариев.** Наблюдаемые переходы: при открытии вкладки видны
три отвечающих сервера из шести; порядок задержек — `12 мс` (`VPN Gate`),
`23 мс` (`VPNBook`, участник), `40 мс` (`VPNBook`, «На границе»); Xray заменил
старое `99 мс` свежим `23 мс`; скорость `17 Мбит/с` показана только измеренному
участнику; у сервера без допуска нет кнопки «Выбрать». Обе подсказки при ширине
390 px открываются с клавиатуры и закрываются `Escape`; `Пробел` открывает
«Все» (6 строк, 2 источника), очередь скрыта до раскрытия, мышь возвращает
«Отвечают»; после сдвига времени на секунду остаётся один ответ, фокус с
исчезнувшего действия возвращается к вкладке; затем показано отсутствие свежих
проверок. В новом сценарии ровно один `GET /api/pool` и нет POST/записей/
браузерных ошибок: `POOL_REPLIES=PASS ORDER=PASS AGE=PASS PIN=PASS CATALOG=PASS
MOBILE_TIPS=PASS POOL_READS=1 NO_WRITES=PASS`. Прошли `SERVED_ASSETS=PASS
FILES=8`, `CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`,
`TOOLTIPS=PASS FOCUS=PASS HOVER=PASS ESCAPE=PASS MOBILE_WIDTH=PASS`,
`POOL_STATUS=PASS UNAVAILABLE=PASS EMPTY=PASS FOCUS=PASS`, а также
`POOL_FOCUS`, `SUBS_FOCUS`, `SOURCE_EDIT_FOCUS`, `SOURCE_LINK_FOCUS`,
`DEVICE_FOCUS` и их baseline-контроли.

**Firefox — 8/9 сценариев, первый отказ.** До падения в
`check_pool_replies` (кандидат) успели пройти: `SERVED_ASSETS=PASS FILES=8`,
`CANDIDATE=PASS…`, `TOOLTIPS=…`, `POOL_STATUS=…`, а внутри
`check_pool_replies` — проверки `Отвечают (3)`, `Все (6)`, трёх строк с
задержками `12/23/40 мс`, `VPN Gate`, отсутствия кнопки у сервера без допуска,
`17 Мбит/с`, кнопки «Автовыбор» и **первой** подсказки (`#pool-replies-tip`) с
закрытием по `Escape`. На второй итерации после `focus()` на «Все»:

```text
CASE=check_pool_replies ROLE=CANDIDATE RESULT=FAIL ERROR=AssertionError
tests/panel_server_tabs_browser.py:295: expect(tip).to_be_visible()
AssertionError: Locator expected to be visible
Actual value: hidden
Expect "to_be_visible" locator("#pool-all-tip") with timeout 5000ms
```

То есть в Firefox подсказка «Все» (`#pool-all-tip`) не открылась после закрытия
первой подсказки и переноса фокуса; требование «обе подсказки доступны с
клавиатуры и закрываются по Escape» не выполнено. Остальные сценарии
(`check_pool_focus_refresh`, `check_subscription_focus_refresh`,
`check_subscription_dialog_focus`, `check_link_dialog_focus`,
`check_device_focus_refresh`) в Firefox прошли, но `POOL_REPLIES=PASS …`,
`POOL_FOCUS=PASS…` и последующие переходы списка/`POOL_READS=1`/`NO_WRITES`
для `check_pool_replies` не подтверждены; `MARKERS` вернул RC=1, общий
`BROWSER_firefox RC=1`. Повторный запуск Firefox не выполнялся.

**`NODE` и `PANEL`.** Зачтены по отчёту `03d1627d`: `NODE` 65/65 (включая четыре
новых `FreePool replies`), `PANEL` 274/274 (`test_panel` 264 +
`test_panel_read_http` 1 + `test_release_archive_web` 9, 252,57 с),
`BASELINE_CI=PASS MATCH=274/274`. В R2 они не перезапускались и в новые
результаты не входят.

## Завершение, очистка и сохранность

Оба гостя запущены по очереди с `-nic none` (только `lo`), входной диск —
`readonly=on`, `ro,noatime`; `OFFLINE_GUEST=PASS`, входы после каждого гостя
совпали; принятый qcow2, кеш браузеров и JUnit общей регрессии не изменились.
`boot_id` в каждом госте до/после совпал (значения не публикуются). После
возврата браузерных сценариев `CLEANUP_FIRST=0`, `CLEANUP_FINAL=0`
(0,03 с / 0,07 с), рабочих процессов браузеров/Playwright не осталось; рабочие
каталоги удалены, временных каталогов 0; признаков установки XGW нет.
`SHUTDOWN` обоих гостей — PASS, `qemu-img check` — 0 ошибок; журналы, `MARKERS`,
`CLEANUP`, образы и кеш сверены. Временные диски, seed-ISO, оверлеи, pin-каталог
и распакованные каталоги удалены; JUnit, логи, JSON и исходники сохранены
локально. На хосте `sudo`, `renice`/`chrt`, команды systemd и обращения к
рабочему шлюзу не выполнялись; нарушений границы нет.

## FINAL_DIGESTS

- Принятый qcow2: `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`.
- Кеш браузеров: `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8`
  (`browser-base.qcow2`), `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad`
  (`browser-base.json`).
- Архивы: `candidate.tar` `22832e7336dfabcb05db0e5d24fb88838c6188e269fd1c213abd84711cc9b0bb`;
  `replies-baseline.tar` `67edef559f8e793209a5de11b61626d75643899b3d0235de1bf595f738674ec9`;
  `device-baseline.tar` `4a365abb8d4e89ec0805b1f1574152330634262efad1cb3a9343c1535d13b8fa`;
  `keyboard-baseline.tar` `8552ec7b8fc3d744913f8cd8e52047f581546286e6d39399b0fe3110c50955fd`;
  `list-baseline.tar` `796ac8a0c905e86101985ddbd95057c143915c49c2f588dc00946210e6619b26`;
  `dialog-baseline.tar` `2606103dec899ed0f60f8ef22934eb05f77090010e4cfc4c9070f74da2dde34c`.
- Baseline-ответы `7c003751`: `index.html`
  `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2`; `app.js`
  `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657`; `app.css`
  `9b31d20a438157a118dbd459feff852801afe3b893b38d12a4e9d8d3335c8bf8`.
- Логи Firefox: `BROWSER-firefox.log` `60c07d416575c69ba2eb8ecd9e52b99434fb7c36b1fa10eeddbcf34df38ce72a`;
  `CLEANUP-firefox.log` `4141325f1e5252dacba7264a36df81b5be8dc6b47dd5fb5abae93d899b51d9c1`;
  `MARKERS-firefox.log` `b1ab4917635772b9843236f9d23094a0ba18587f50072deb19fafc819e8e7123`;
  журнал VM `26b16712ae0b504db539d8776c627db273b72e92e374821ed5164872c9dbd60e`.
- Логи Chromium: `BROWSER-chromium.log` `7da5fe9340e960d322b205d4a9aa46c10e9f51d3af2698b3abd365733fd7b263`;
  `CLEANUP-chromium.log` `9b6febf6cca89a8aa7d1919c71205c822634015084ac66935047b8a588d057dc`;
  `MARKERS-chromium.log` `7f98fb07b331cec76e47d638d81ef222e68fa0f3bdce4dd877155a285fbf32f1`;
  журнал VM `3d816b80551dfb6b3b68ca620b275c5c7653ff1499b408c14fd697a5df9099f7`.
- `IMAGE-CHECK`/`SHUTDOWN`: Firefox `fd6b19521d1b511e6720bb21ae1f93c3897e076d9946d19e88cf184e5bda53fb`;
  Chromium `7bfaacc5a4090140c8c33d578c6764a1abe9c01e8c4d213bb1ef1398f1bb3d0c`;
  `SHUTDOWN-*.json` оба `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305`.

## Вывод

**Итог проверки — FAIL.** R2 устранил прежний дефект контроля: в Firefox и
Chromium все 7/7 контролей на старых ресурсах прошли, три baseline-ответа на
каждом сверены побайтно, `POOL_REPLIES_BASELINE=REPRODUCED OLD_VISIBLE=YES`
подтверждён. Chromium прошёл все 9/9 сценариев кандидата, `MARKERS=PASS`,
`CLEANUP=PASS`, `SHUTDOWN=PASS`. Однако в Firefox сценарий
`check_pool_replies ROLE=CANDIDATE` упал на второй подсказке: `#pool-all-tip`
осталась `hidden` после `Escape` и переноса фокуса; `POOL_REPLIES=PASS` не
подтверждён, `BROWSER_firefox RC=1`, `MARKERS_firefox RC=1`. Первый несовпавший
шаг — `tests/panel_server_tabs_browser.py:295`, обезличенная ошибка —
`AssertionError: Locator expected to be visible / Actual value: hidden`.
Успех Chromium и исправность контролей не компенсируют отказ Firefox;
`HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`, `HOST_RELOAD=SKIPPED`,
`APPLY=SKIPPED`; сборка, установка, слияние и выпуск не выполнялись, рабочий
шлюз не затрагивался, `SYSTEMD_RELOAD_PENDING` остаётся открытым.
