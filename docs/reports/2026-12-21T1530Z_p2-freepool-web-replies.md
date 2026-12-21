# ThinkCentre · P2 · Отвечающие серверы FreePool в веб-панели

Проверка кандидата `e38d11f8` (новые `app.css`, `app.js`, `index.html`, браузерный
сценарий и Node-тест) дала **FAIL**: Node-набор прошёл **65/65** (включая четыре
новых случая `FreePool replies`), панельная регрессия — **274/274** (`test_panel`
264 + `test_panel_read_http` 1 + `test_release_archive_web` 9), `AUDIT` панели —
`BASELINE_CI=PASS MATCH=274/274`, но **в обоих браузерах** (Firefox 162.0 и
Chromium 160.0.8195.19) не воспроизведён обязательный контроль на старых
ресурсах `7c003751`: в `check_pool_replies` при `replies-baseline` ожидалось 0
элементов `#pool-replies`, фактически найден 1, хотя 6 строк и «Устаревший»
видны. Наблюдаемая картина — загружен старый `app.js` (`57bc6868…`), но новый
`index.html` (`c1828d0d…`): в старом `replies-baseline` `index.html`
(`cd03f142…`) элемента `#pool-replies` нет, в новом есть. Контроль
`POOL_REPLIES_BASELINE=REPRODUCED OLD_VISIBLE=YES` не напечатан; новые проверки
`POOL_REPLIES=PASS` (состав списка, порядок задержек, `POOL_READS=1`,
`NO_WRITES=PASS`, фокусные контроли) **не выполнялись**. Оба браузера
завершились RC=1; дополнительно первый `CLEANUP`-контроль браузеров увидел 2
ещё не завершившихся процесса (`firefox`/`chromium` и `playwright`), которые к
`guest-root`-проверке и выключению исчезли. **Итог — FAIL.** Установка, сборка,
слияние, выпуск и изменение рабочего шлюза не выполнялись; `HOST_SUDO=SKIPPED`,
`PRIORITY_CHANGE=SKIPPED`, `HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`;
`SYSTEMD_RELOAD_PENDING` остаётся открытым.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-freepool-web-replies-2026-12-21-e38d11f8` |
| SHA ТЗ (коммит карточки и бандла) | `780eeb9ff14df0dc20d46e07718294308aa4838e` |
| Предыдущий отчёт и ТЗ | отчёт `47e40f3a6e2dd78615611d1a912442aceb138e2e` (`2026-12-21T1415Z_p2-management-lock-spawn.md`, SHA-256 `eec4d7862235f1b0cb0d6b13956ee36ed132344ae2b2007d0d913007f08beb1c`); его ТЗ `65c0dd79c71d6bb94258d1d52266f736438629b9` |
| Кандидат | `e38d11f82640ad83fb2d6f87cffa2d4055ff6721` |
| Родитель и предок бандла | `7c0037513ac079218b4b2eaabdfe1fe391e83b83` — совпал (`candidate^`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/freepool-web-replies-20261221`; `b3ccb4215b4754f4d129dd7476c35571874f3c3ddb7521d6f3773f10f32c86b8` — `sha256sum --strict -c` OK, `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `eb4a91bddb461bd5e175a2cf8245edb5fb14fce8eba2325fe15c61f8aa8fe001`; изменены ровно 5 файлов: `src/xgw/ui/app.css`, `src/xgw/ui/app.js`, `src/xgw/ui/index.html`, `tests/panel_server_tabs_browser.py`, `tests/test_panel_reads_web.cjs` |
| SHA-256 baseline-архивов | `replies-baseline.tar` `35a003368d1e6df31a351c8a39234b7bb638157e6a3cd339c3f26e5da92fa02a`; `device-baseline.tar` `c1e28f1dfd3bbd793f905f98e2fa8aed4736c0b8ea5bec48f9a9bfbcce669753`; `keyboard-baseline.tar` `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf`; `list-baseline.tar` `bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1`; `dialog-baseline.tar` `0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до/после |
| Кеш браузеров | `browser-base.qcow2` `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8`; `browser-base.json` `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad`; Playwright `1.66.0` — сверены до/после |
| Кеш Qt | `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `unit-qt-base.json` `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — сверены до/после |
| Ревизия и отчёт архива | `a25e235f6ffe66ff9d935928684194a5c3382c75` и `43812c80063433bc578274d2d8ac5ba72b51b222`; SHA-256 архива обновления `7925cdf1ce22796cc6e115e1fbd2c2875eb07c2e38ed7840ad4fa961d555d1b6` |
| JUnit общей регрессии | `ci.xml` `a037c418f2a87fb2e91db88773b2e4461d594aec21cde2d1e386969f8145e3b8`, 5 746 случаев (5 650 passed, 96 skipped); передан read-only и сверен |
| SHA-256 JUnit/логов | `PANEL.xml` `b32be788277d18de6ecd3e8d2e0fd5d1dc4fd43db7286a691c5c6c4c45eadbc3`; `PANEL.log` `a5b91c762de2b7017953305fe06120b50e32ce843db418aecb4c0f3b1125d37d`; `audit.log` `5dd6b6ec9bd6cc9ff121273742c7cd7f3300b202afc44d05112d980974eace81`; `NODE.log` `fe0489799aec4a6d359a122c80cee69b52f0e75b3c586d9b74361b1fdf42f34d`; `BROWSER-firefox.log` `542734c11c9f2a424e461a18512f4c55a6eaaf7e06cbf14cdd4188afa671102b`; `BROWSER-chromium.log` `92aab51130db24df67d10a87f3060f3be319fbfd8265a30a7eed21d5d45956ee` |
| SHA-256 последовательных журналов | Firefox `573d2b80ee9bb1a25d98325e9c1f81137ea33bdbfd08bac88091d9c425afead3`; Chromium `e7c96a4278ae7d60f93584072b466c3c43e31d5ea46801f90456f3553015f052`; панель `975d2d07e145f0c5f9abf19ad27d3b991208f4b519af10a606aecaf637f85b42` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3, Node.js `v24.22.3`; гости: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3; Firefox `162.0`, Chromium `160.0.8195.19`, Playwright `1.66.0`, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` в каждом госте до/после совпал, значения не публикуются |
| Окна VM | Firefox 15:01:16–15:04:14Z (2 мин 58 с; старт гостя 15:02:26Z); Chromium 15:07:58–15:10:21Z (2 мин 22 с; старт 15:09:04Z); панель 15:13:18–15:19:30Z (6 мин 12 с; старт 15:14:27Z) |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; отчёт репетиции и его родитель в истории; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `7c003751…`; изменены ровно 5 файлов; SHA-256 всех файлов совпали; пять baseline-архивов, `candidate.tar`, `sources.sha256`, `unit-qt-environment.txt`, `ci.xml`, принятый qcow2 и оба кеша сверены; оверлеи созданы из кешей |
| `NODE` | **PASS** | `node --test` по `test_panel_reads_web.cjs` и `test_zapret2_web_refresh.cjs`: **65 tests, 65 pass, 0 fail, 0 cancelled, 0 skipped, 0 todo** (1148,48 мс), Node `v24.22.3`, RC=0; четыре новых случая `FreePool replies` (№ 26–29) прошли: сортировка между источниками без допуска и выдуманной скорости; отбрасывание failed/unmeasured/malformed/old/future; истечение между опросами без новой сводки/минуты; неотображение неизмеренных записей в основном DOM |
| `CACHE` | **PASS** | `browser-base.qcow2` и `browser-base.json` сверены до/после обоих браузерных гостей; `unit-qt-base*` — до/после панельного; Playwright `1.66.0`; принятый qcow2 и оба кеша не изменились |
| `FIREFOX` | **FAIL** | RC=1 (≈77 с от `BROWSER_CACHE` до RC); `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0`, `BROWSER=firefox VERSION=162.0`; прошли `BASELINE=REPRODUCED ARROW_OPENS_POOL=YES`, `SERVED_ASSETS=PASS FILES=8`, `CANDIDATE=PASS KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`, `TOOLTIPS=PASS FOCUS=PASS HOVER=PASS ESCAPE=PASS MOBILE_WIDTH=PASS`, `POOL_STATUS=PASS UNAVAILABLE=PASS EMPTY=PASS FOCUS=PASS`; первый отказ — контроль `POOL_REPLIES_BASELINE` в `check_pool_replies`: `expect(#pool-replies).to_have_count(0)` получил **1** (`AssertionError`); `POOL_REPLIES_BASELINE=REPRODUCED` не напечатан; `CONTROL_REPRODUCED=0`, `CANDIDATE_PASS=0` |
| `CHROMIUM` | **FAIL** | RC=1 (≈45 с); `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0`, `BROWSER=chromium VERSION=160.0.8195.19`; те же прошедшие проверки и тот же первый отказ в `check_pool_replies`: `#pool-replies` ожидался 0, получен **1**; контроль `POOL_REPLIES_BASELINE` не воспроизведён; `CONTROL_REPRODUCED=0`, `CANDIDATE_PASS=0` |
| `PANEL` | **PASS** | 274 passed за 252,57 с (0:04:12), RC=0, JUnit 274/0/0/0: `test_panel` 264, `test_panel_read_http` 1, `test_release_archive_web` 9; `OFFLINE_RC=0`, `ENV_BEFORE_CMP=0`, `ENV_AFTER_CMP=0`, `INPUTS_AFTER_RC=0`, `BOOT_ID_SAME=1` |
| `BASELINE_CI` | **PASS (панель)** | на сохранённом общем JUnit `a037c418…` (5 746 случаев, 5 650 passed, 96 skipped) аудит панели дал `PANEL_COUNTS {'test_panel': 264, 'test_panel_read_http': 1, 'test_release_archive_web': 9}` и `BASELINE_CI=PASS MATCH=274/274`; для браузеров сравнение кандидата не состоялось — ветка новых проверок не выполнялась; общий baseline для браузеров не подтверждает их результат |
| `AUDIT` | **PASS (панель)** | RC=0; `PANEL_COUNTS` и `BASELINE_CI=PASS MATCH=274/274`; в браузерах отдельного JUnit/аудита нет; контрольная ветка завершилась исключением до новых проверок |
| `OFFLINE_GUEST` | **PASS** | во всех трёх гостях `noble_vm_baseline.sh --prepare-offline-guest`: `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`, `OFFLINE_GUEST=PASS`; `OFFLINE_RC=0`; сетевого адаптера нет |
| `ENVIRONMENT` | **PASS (панель/кеш)** | панель: `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt`, diff пусты, RC=0; браузеры: `noble_browser_env` подтвердил кеш (`BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0`, venv/PyQt и только `lo`), `OFFLINE_GUEST=PASS`; сравнение `unit-qt-environment` до/после в браузерном блоке карточкой не предусмотрено |
| `CLEANUP` | **FAIL (браузеры) / PASS (панель)** | Firefox и Chromium: первый `CLEANUP`-контроль увидел по 2 незавершённых процесса (`firefox` + `playwright`; `chromium` + `playwright`), `CLEANUP=FAIL`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`; к `guest-root`-проверке и выключению все перечисленные процессы — 0. Панель: `CLEANUP=PASS`, рабочих процессов/каталогов 0. Признаков установки XGW в гостях нет |
| `SHUTDOWN` | **PASS** | все три гостя выключены одним `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок (Firefox 0,65 % allocated / 21,61 % fragmented / end offset 140 378 112; Chromium 0,46 % / 15,66 % / 99 090 432; панель 0,93 % / 25,35 % / 200 605 696); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; журналы/образы/кеши/входы после выключения сверены |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостей (штатная подготовка офлайн-окружения и однократный `systemctl poweroff`) |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (штатный `nice=0`); `renice`/`chrt` не применялись |
| `HOST_RELOAD` | **SKIPPED** | команды systemd, обращения к рабочему шлюзу, панели, секретам, БД, журналам, трафику и резервной копии отката на хосте не выполнялись |
| `APPLY` | **SKIPPED** | сборка, установка, переустановка, перезапуск, слияние, тег, выпуск и изменение настроек/рабочего шлюза не выполнялись |

## Первый отказ в браузерах и его причина

Оба браузера дошли до одного и того же места: **`tests/panel_server_tabs_browser.py:244`**
(`check_pool_replies`, ветка `baseline is not None`):

```text
AssertionError: Locator expected to have count '0'
Actual value: 1
Call log:
  - Expect "to_have_count" locator("#pool-replies") with timeout 5000ms
  - waiting for locator("#pool-replies")
    13 × locator resolved to 1 element
       - unexpected value "1"
```

Перед отказом в обоих браузерах прошли: `BASELINE=REPRODUCED
ARROW_OPENS_POOL=YES`, `SERVED_ASSETS=PASS FILES=8`, `CANDIDATE=PASS
KEYBOARD=PASS NO_REQUEST_ON_FOCUS=PASS CLICK=PASS`, `TOOLTIPS=PASS FOCUS=PASS
HOVER=PASS ESCAPE=PASS MOBILE_WIDTH=PASS`, `POOL_STATUS=PASS UNAVAILABLE=PASS
EMPTY=PASS FOCUS=PASS`. В самой контрольной ветке `check_pool_replies` до
падения успели пройти `expect(rows).to_have_count(6)` и
`expect("Устаревший").to_be_visible()` — то есть работал старый `app.js`
(`57bc6868…`) и отображались 6 строк. Но `#pool-replies` присутствовал (1
элемент): в старом `replies-baseline/index.html` (`cd03f142…`) его нет (0
вхождений), в новом `candidate/index.html` (`c1828d0d…`) — 3 вхождения.
Следовательно, документ `/` после одноразового входа получил новый
`index.html`, тогда как `/app.js` был подменён старым baseline. Контроль
`POOL_REPLIES_BASELINE=REPRODUCED OLD_VISIBLE=YES` не воспроизведён; ветка
кандидата и все последующие контроли (`POOL_REPLIES=PASS`/порядок задержек,
`ORDER`, `AGE`, `PIN`, `CATALOG`, `MOBILE_TIPS`, `POOL_READS=1`, `NO_WRITES`,
`POOL_FOCUS`, `SUBS_FOCUS`, `SOURCE_EDIT_FOCUS`, `SOURCE_LINK_FOCUS`,
`DEVICE_FOCUS`) **не выполнялись**. Поэтому нельзя подтвердить состав списка,
порядок задержек 12/23/40 мс, один GET `/api/pool` и отсутствие POST в новом
сценарии — эти маркеры в журналах отсутствуют.

Это не отказ продукта в ветке кандидата (она не запускалась), а отказ
обязательного контрольного шага нового браузерного теста на старых ресурсах:
документ `/` не был подменён `replies-baseline`. Первые результаты обоих
браузеров сохранены; повторный запуск не выполнялся.

## Сработавшие проверки, `PANEL` и `NODE`

В браузерах до первого отказа подтверждены: кеш браузеров и Playwright
`1.66.0`; доступность 8 ресурсов из установленного/исходного комплекта
(`SERVED_ASSETS=PASS FILES=8`); прежний контроль `BASELINE` (клавиатура
открывает вкладку пула); клавиатурный фокус и клик без лишнего запроса
(`CANDIDATE=PASS …`); подсказки, `Escape`, мобильная ширина 390 px; статус пула,
недоступность/пустота/фокус. Эти проверки не закрывают отказ контроля
`POOL_REPLIES_BASELINE`.

`PANEL` (отдельный Qt-гость) прошёл полностью: **274 passed** за 252,57 с,
0 failed/errors/skipped; `PANEL_COUNTS {'test_panel': 264,
'test_panel_read_http': 1, 'test_release_archive_web': 9}`; аудит на сохранённом
общем JUnit подтвердил `BASELINE_CI=PASS MATCH=274/274`. `NODE` прошёл **65/65**
(0 failed/skipped/cancelled/todo) за 1148,48 мс; четыре новых случая
`FreePool replies` — № 26–29 — подтвердили сортировку по задержке, отказ в
допуске без замера, отбрасывание неверных/старых/будущих значений, отсутствие
выдуманной скорости и кнопки выбора без допуска, истечение между опросами и
отсутствие неизмеренных записей в основном DOM. Однако карточка требует
подтверждения также в реальных браузерах; эта часть не пройдена.

## Изоляция, завершение и сохранность

Все три гостя запущены с `-nic none` (только `lo`), входной диск — `readonly=on`
и `ro,noatime`; `OFFLINE_GUEST=PASS`, `PACKAGES=PASS`; входы сверены после
каждого гостя (`INPUTS_AFTER_RC=0`); принятый qcow2, кеши и JUnit общей
регрессии не изменились. `boot_id` в каждом госте до/после совпал (значения не
публикуются). Браузерные гости после отказа теста оставили на 2 с по два
процесса (`firefox`/`chromium` и `playwright`); к проверке `guest-root` и
выключению все процессы — 0, рабочие каталоги удалены, временных каталогов 0.
Панельный гость завершился чисто. `qemu-img check` по всем трём оверлеям — 0
ошибок; `SHUTDOWN=PASS` для каждого гостя. Временные диски, seed-ISO, оверлеи,
pin-каталог и распакованные каталоги удалены; журналы, JUnit, `NODE.log`,
`AUDIT.log`, `evidence.sha256` и исходный JUnit общей регрессии сохранены
локально. На хосте `sudo`, `renice`/`chrt`, команды systemd и обращения к
рабочему шлюзу не выполнялись; нарушений границы нет.

## FINAL_DIGESTS

- Принятый qcow2: `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`.
- Кеш браузеров: `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8`
  (`browser-base.qcow2`) и
  `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad`
  (`browser-base.json`).
- Кеш Qt: `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`,
  `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253`,
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`.
- Архивы: `candidate.tar` `eb4a91bddb461bd5e175a2cf8245edb5fb14fce8eba2325fe15c61f8aa8fe001`;
  `replies-baseline.tar` `35a003368d1e6df31a351c8a39234b7bb638157e6a3cd339c3f26e5da92fa02a`;
  `device-baseline.tar` `c1e28f1dfd3bbd793f905f98e2fa8aed4736c0b8ea5bec48f9a9bfbcce669753`;
  `keyboard-baseline.tar` `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf`;
  `list-baseline.tar` `bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1`;
  `dialog-baseline.tar` `0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915`.
- JUnit/логи: `ci.xml` `a037c418f2a87fb2e91db88773b2e4461d594aec21cde2d1e386969f8145e3b8`;
  `PANEL.xml` `b32be788277d18de6ecd3e8d2e0fd5d1dc4fd43db7286a691c5c6c4c45eadbc3`;
  `PANEL.log` `a5b91c762de2b7017953305fe06120b50e32ce843db418aecb4c0f3b1125d37d`;
  `audit.log` `5dd6b6ec9bd6cc9ff121273742c7cd7f3300b202afc44d05112d980974eace81`;
  `NODE.log` `fe0489799aec4a6d359a122c80cee69b52f0e75b3c586d9b74361b1fdf42f34d`.
- Браузеры: `BROWSER-firefox.log` `542734c11c9f2a424e461a18512f4c55a6eaaf7e06cbf14cdd4188afa671102b`;
  `BROWSER-chromium.log` `92aab51130db24df67d10a87f3060f3be319fbfd8265a30a7eed21d5d45956ee`;
  маркеры Firefox `431a2c6e650506c706a0c59c47f68b4b57f6b911ca09acd3b4ee68d702c425f3`;
  маркеры Chromium `057c359917fcf3522761d5caa7f3652ca5e5b6c0d5228ac16f1f98f329201499`.
- Журналы VM: Firefox `573d2b80ee9bb1a25d98325e9c1f81137ea33bdbfd08bac88091d9c425afead3`;
  Chromium `e7c96a4278ae7d60f93584072b466c3c43e31d5ea46801f90456f3553015f052`;
  панель `975d2d07e145f0c5f9abf19ad27d3b991208f4b519af10a606aecaf637f85b42`.
- `IMAGE-CHECK`/`SHUTDOWN`: Firefox `f55a6f3b98f992aca923a6d3d8e69bf147db8b3e80e9462791a5f5038b8f8fea`;
  Chromium `2552cb27743fd13c9499dc0deb441aefce49f14e671178ce81b34b685bb4c193`;
  панель `437e9b50857b31c77e31a9face0c68d6b8a670ac3cda377f5191d9993a117539`;
  `SHUTDOWN-*.json` все `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305`.

## Вывод

**Итог проверки — FAIL.** Node-тесты (`65/65`, включая 4 новых `FreePool
replies`) и панельная регрессия (`274/274`, `BASELINE_CI=PASS MATCH=274/274`,
`AUDIT` RC=0) прошли; `PIN` и `SHUTDOWN` — PASS. Но обязательный контроль
`POOL_REPLIES_BASELINE=REPRODUCED OLD_VISIBLE=YES` на старых ресурсах
`7c003751` не воспроизведён ни в Firefox, ни в Chromium: `#pool-replies`
ожидался 0, получен 1 — документ `/` остался новым `index.html`, тогда как
`app.js` был старым; новые проверки кандидата не выполнялись. Первый
несовпавший шаг — `tests/panel_server_tabs_browser.py:244`, обезличенная ошибка —
`AssertionError: Locator expected to have count '0' / Actual value: 1`.
Дополнительно первый `CLEANUP`-контроль браузеров увидел по 2 незавершённых
процесса (к выключению — 0). `APPLY=SKIPPED`, установка/слияние/выпуск не
выполнялись; рабочая панель и шлюз не затрагивались, `SYSTEMD_RELOAD_PENDING`
остаётся открытым.
