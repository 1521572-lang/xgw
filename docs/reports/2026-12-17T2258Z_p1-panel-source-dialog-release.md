# ThinkCentre · P1 · Linux-архив с исправлениями фокуса диалогов

Сборка двух Linux-архивов из закреплённого кандидата `ec829c6a` и браузерная проверка
веб-панели из временной установки архива в двух изолированных гостях с подготовленным
кешем. Обе сборки на ThinkCentre дали побайтно одинаковый архив
`xgw-0.2.0-linux-x86_64-zapret2.tar.gz` (2 209 381 байт, SHA-256 `6aa7e828…`); в
полезной нагрузке относительно предыдущего архива `9607f12a` изменён только
`src/xgw/ui/app.js`, и он побайтно равен принятому исправлению `45e83582`. Временная
установка подтвердила `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`,
`INSTALLED_ASSETS=PASS FILES=10`, `IMPORTS=INSTALLED_PREFIX`, `SERVED_ASSETS=PASS FILES=8`
и все прежние проверки; Firefox `162.0` и Chromium `160.0.8195.19` прошли оба диалоговых
сценария (`SOURCE_EDIT_FOCUS=PASS`, `SOURCE_LINK_FOCUS=PASS`, черновик, возврат фокуса,
сохранение при следующем опросе) при воспроизведённых отказах на прежней панели
(`SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED`, `SOURCE_LINK_FOCUS_BASELINE=REPRODUCED`).
`PIN`, `TARGET`, `REGRESSION`, `BUILD_NATIVE`, `REPRODUCIBLE`, `CACHE`, `FIREFOX`,
`CHROMIUM`, `SHUTDOWN_FIREFOX`, `SHUTDOWN_CHROMIUM`, `FINAL_DIGESTS` — **PASS**; рабочий
шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-panel-source-dialog-release-2026-12-17-ec829c6a` |
| SHA ТЗ (коммит публикации карточки) | `e2b765ef240fbf7fcdd385f7c132964f003dd76f` |
| Предыдущий отчёт очереди (22:26 UTC) | `9a8b249ae6b9d8486a3e131c0274016ed5f33fac` — `2026-12-17T2226Z_p2-panel-source-dialog-focus-r3.md`, входит в ТЗ |
| Кандидат | `ec829c6ae5553d2dbee88afa20f347ae82e500c0` |
| Родитель и предок бандла | `10a5b9c97877e19c86a5592b86cb69945d58e146` — совпал (`candidate^`) |
| Принятый код исправлений | `45e835821df3c0a24a3b0539a5b5785aa8299bff` — `git diff --exit-code 45e83582 → ec829c6a` по `README.md`, `pyproject.toml`, `config.example.toml`, `src`, `packaging`, `vpn_ui`, `third_party` — отличий нет |
| Ветка бандла | `refs/heads/codex/panel-source-dialog-release-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `7ab40d4f97db1f1d932fc094fdfa0296e7f16aaaffa6dda401efa490d2cd538e` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `a9125ab9e96fc45f6ae4c081d5528944671a2e2254ca5d25836f427c508bb807` — сверен на хосте; изменены 2 файла: `docs/helpers/release_archive_web.py`, `tests/test_release_archive_web.py` (`b22601db21b7ec2e7f8bfbcaeed37ce4ab3d10bb1896c0dafa137d1ab0e67c97`) |
| Контроль диалогов | ревизия `9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2`; SHA-256 `dialog-baseline.tar` `0dc4d383195938d92afaf5736721113c8b0a50db26a3ee48447e5cab47703915`; поставляемая полезная нагрузка от `9607f12a` до кандидата изменена ровно в `src/xgw/ui/app.js`; сверен на хосте и в гостях |
| Контроль вкладок / списков | `3813c835…` / `096cc5a1…`; SHA-256 `keyboard-baseline.tar` `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf` / `list-baseline.tar` `bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1`; сверены |
| Новая сборка (обе одинаковы) | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, **2 209 381 байт**, SHA-256 `6aa7e828133676e20c182d67bc4844cb962a496bc858064d70ea88deb8d588e7`; сборки `a` (`umask 077`) и `b` (`umask 022`) совпали `cmp`, `.sha256` каждой сверен |
| SHA-256 исходного Noble qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после обоих выключений |
| SHA-256 browser-base.qcow2 / browser-base.json | `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8` / `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad` — сверены до запуска и после обоих выключений |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, pytest 7.4.4, cc/make/pkg-config; сборка: lua5.4 `5.4.6`, libnetfilter_queue `1.0.5`, libnfnetlink `1.0.2`, libmnl `1.0.5`, libcap `2.66`, zlib `1.3`; гости: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, Playwright `1.66.0`, Firefox `162.0`, Chromium `160.0.8195.19`; `boot_id`: Firefox `1d4df941-c0b2-41a3-86bc-34dec86c74b8`, Chromium `a305fca9-fd3e-4a0a-991b-1a4a47636066` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `accepted`, `dialog_baseline`, `keyboard_baseline`, `list_baseline` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 файла; `candidate.tar`, три baseline-tar и `sources.sha256` совпали; полезная нагрузка кандидата побайтно равна принятому коду `45e83582`, а относительно `9607f12a` изменён только `src/xgw/ui/app.js` |
| `TARGET` | **PASS** | 7 passed, 0 failed, 0 skipped за 2,36 с (`tests/test_release_archive_web.py`, хост, `/usr/bin/python3`): проверка окружения кеша и `boot_id`, передача `--focus-baseline`/`--source-focus-baseline`, отказы при отсутствии VM, лишнем интерфейсе, Python вне кеша, неверной версии Playwright и др. |
| `REGRESSION` | **PASS** | 9 passed, 0 failed, 0 skipped за 7,16 с (`tests/test_noble_browser_image.py` 5 + `tests/test_noble_vm_shutdown.py` 4) |
| `BUILD_NATIVE` | **PASS** | две сборки на ThinkCentre из `candidate.tar` (`umask 077` и `umask 022`) с `cc`, `make`, `pkg-config`, `lua5.4 5.4.6`, `libnetfilter_queue 1.0.5`, `libnfnetlink 1.0.2`, `libmnl 1.0.5`, `libcap 2.66`, `zlib 1.3`; каждая собрала ровно один `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` (2 209 381 байт), `.sha256` каждой сверен; `BUILD_NATIVE=PASS` |
| `REPRODUCIBLE` | **PASS** | архивы сборок `a` и `b` совпали `cmp`; SHA-256 обеих сборок — `6aa7e828…`; `REPRODUCIBLE=PASS`; `archive.sha256` положен во входы, `RELEASE_SHA256` из лога сверен и использован в обоих гостях |
| `CACHE` | **PASS** | `images.sha256` (принятый qcow2, `browser-base.qcow2`, `browser-base.json`) сверены до запуска; созданы отдельные `trial.qcow2` для Firefox (47 с) и Chromium (45 с) с backing на кеш; `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0` в обоих гостях; входы смонтированы `ro,relatime` |
| `FIREFOX` | **PASS** | Firefox `162.0`, `boot_id` `1d4df941-c0b2-41a3-86bc-34dec86c74b8`; `ARCHIVE=PASS SHA256=6aa7e828…`, `MANIFEST=MATCH FILES=636`, `INSTALLED_ASSETS=PASS FILES=10`, `IMPORTS=INSTALLED_PREFIX`, `SERVED_ASSETS=PASS FILES=8`; `BASELINE=REPRODUCED`, `CANDIDATE=PASS`, `TOOLTIPS=PASS`, `POOL_STATUS=PASS`; `POOL_FOCUS_BASELINE=REPRODUCED`, `POOL_FOCUS=PASS`, `SUBS_FOCUS_BASELINE=REPRODUCED`, `SUBS_FOCUS=PASS`; **`SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED`**, **`SOURCE_EDIT_FOCUS=PASS DRAFT=PASS REMOVED_SOURCE_FALLBACK=PASS NO_WRITES=PASS`**, **`SOURCE_LINK_FOCUS_BASELINE=REPRODUCED`**, **`SOURCE_LINK_FOCUS=PASS SAME_LINK=PASS POLL=PASS OUTSIDE_FOCUS=PASS NO_WRITES=PASS`**; `BROWSER_firefox RC=0`; от запуска QEMU до завершения браузерного прогона ~219,7 с, полный цикл ~3 мин 57 с, выключение ~7,0 с; QEMU RC=0 |
| `CHROMIUM` | **PASS** | Chromium `160.0.8195.19`, `boot_id` `a305fca9-fd3e-4a0a-991b-1a4a47636066`; все те же метки, включая `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `INSTALLED_ASSETS=PASS FILES=10`, `IMPORTS=INSTALLED_PREFIX`, `SERVED_ASSETS=PASS FILES=8`, `SOURCE_EDIT_FOCUS=PASS`, `SOURCE_LINK_FOCUS=PASS` и оба baseline-отказа; `BROWSER_chromium RC=0`; от запуска QEMU до завершения браузерного прогона ~199,6 с, полный цикл ~3 мин 42 с, выключение ~8,0 с; QEMU RC=0 |
| `SHUTDOWN_FIREFOX` | **PASS** | `qemu-img check` trial — 0 ошибок (0,89 % allocated); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; QEMU RC=0 |
| `SHUTDOWN_CHROMIUM` | **PASS** | `qemu-img check` trial — 0 ошибок (0,57 % allocated); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; QEMU RC=0 |
| `FINAL_DIGESTS` | **PASS** | после обоих выключений: исходный qcow2 OK, `browser-base.qcow2` OK, `browser-base.json` OK, `candidate.tar` OK, `dialog-baseline.tar` OK, `keyboard-baseline.tar` OK, `list-baseline.tar` OK, Linux-архив OK (и в каталоге сборки, и в гостях); `sources.sha256`/`archive.sha256` сверены до и после; кеш не изменился |
| `APPLY` | **`SKIPPED`** | установка на рабочий шлюз не выполнялась; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Полезная нагрузка архива и проверка в гостях

- **Изменение поставки:** относительно предыдущего Linux-архива `9607f12a` в полезной
  нагрузке изменён только `src/xgw/ui/app.js` (размер архива 2 209 381 байт против
  2 209 135 байт у `9607f12a`). Содержимое `app.js` побайтно равно принятому исправлению
  `45e83582`; остальные поставляемые файлы, включая `index.html`, `packaging`, `src`,
  `vpn_ui`, `third_party`, `README.md`, `pyproject.toml`, `config.example.toml`, не
  изменились.
- **Помощник проверки:** `release_archive_web` получил `--source-focus-baseline`
  (передаёт `--source-focus-baseline` браузерному сценарию и увеличивает таймаут до 240 с);
  `TARGET` 7/7 и `REGRESSION` 9/9 подтверждают это и прежние контракты.
- **Временная установка:** помощник сверил SHA-256 Linux-архива (`ARCHIVE=PASS`),
  распаковал его, установил во временный префикс (`MANIFEST=MATCH FILES=636`,
  `IMPORTS=INSTALLED_PREFIX`) и проверил на диске все 10 ресурсов панели
  (`INSTALLED_ASSETS=PASS FILES=10`), а по HTTP — 8 ресурсов (`SERVED_ASSETS=PASS
  FILES=8`).
- **Контроль и кандидат:** на UI `9607f12a` воспроизведены потери фокуса после диалогов
  (`SOURCE_EDIT_FOCUS_BASELINE=REPRODUCED`, `SOURCE_LINK_FOCUS_BASELINE=REPRODUCED`), а
  также прежние `POOL_FOCUS_BASELINE`/`SUBS_FOCUS_BASELINE`; на поставленном кандидате
  подтверждены черновик и возврат фокуса после Escape, сохранение фокуса кнопки
  редактирования при следующем опросе, переход в поле добавления после отмены удаления
  исчезнувшей подписки и сохранение там фокуса после повторного появления строки; для
  ссылок — возврат к той же ссылке после перестановки, сохранение при следующем опросе и
  сохранение внешнего фокуса. Запросов записи/POST и JS-ошибок в новых сценариях нет.
- **Изоляция:** гости запущены с `-nic none` (только `lo`), входы — на отдельном
  ext4-диске с `readonly=on` и смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`); браузеры
  взяты из принятого кеша, установка Playwright/браузеров не выполнялась. `boot_id`
  Firefox и Chromium различаются. Рабочий шлюз не менялся: контрольные суммы его
  конфигурационных файлов и состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`,
  прежние `MainPID`, `NRestarts=0`) совпали до и после; временные диски, seed,
  trial-образы, распакованные исходники и кандидат удалены; кеш и локальная сборка
  сохранены. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `ec829c6a` не меняет принятый код исправления `45e83582` и добавляет в
`release_archive_web` передачу контроля диалогового фокуса; `TARGET` 7/7 и `REGRESSION`
9/9 пройдены. Две независимые сборки дали побайтно одинаковый Linux-архив (2 209 381
байт, SHA-256 `6aa7e828…`); относительно `9607f12a` изменён только `src/xgw/ui/app.js`,
равный принятому исправлению. Firefox `162.0` и Chromium `160.0.8195.19` на временной
установке архива подтвердили `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`,
`INSTALLED_ASSETS=PASS FILES=10`, `SERVED_ASSETS=PASS FILES=8`, все прежние проверки и оба
диалоговых сценария с воспроизведением отказов на прежней панели и сохранением фокуса
при следующем опросе. Гости выключены штатно, кеш и входы не изменились; рабочий шлюз не
затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
