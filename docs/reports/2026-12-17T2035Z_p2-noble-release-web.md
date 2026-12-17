# ThinkCentre · P2 · Веб-панель из Linux-архива в подготовленных VM

Проверка принятого Linux-архива `9ab6db21…` (ревизия `9607f12a`) в двух отдельных гостях
без сетевого адаптера, загруженных из сохранённого браузерного кеша `browser-base.qcow2`:
Firefox и Chromium запускаются из кеша, каждый в своей дочерней копии `trial.qcow2`; входы
подключены отдельным диском только для чтения и смонтированы с `ro`. Новый код проверки
сверяет виртуализацию, интерфейсы, версию ОС, окружение Playwright и печатает `boot_id`.
Оба прогона прошли все проверки веб-панели из временного установленного префикса
(`ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `INSTALLED_ASSETS=PASS FILES=10`,
`IMPORTS=INSTALLED_PREFIX`, `SERVED_ASSETS=PASS FILES=8`, `BASELINE=REPRODUCED`,
`CANDIDATE=PASS`, `TOOLTIPS=PASS`, `POOL_STATUS=PASS`, `POOL_FOCUS_BASELINE=REPRODUCED`,
`POOL_FOCUS=PASS`, `SUBS_FOCUS_BASELINE=REPRODUCED`, `SUBS_FOCUS=PASS`) с разными `boot_id`,
Firefox `162.0` и Chromium `160.0.8195.19`. `PIN`, `TARGET`, `REGRESSION`, `CACHE`,
`OVERLAY_FIREFOX`, `OVERLAY_CHROMIUM`, `FIREFOX`, `CHROMIUM`, `SHUTDOWN_FIREFOX`,
`SHUTDOWN_CHROMIUM`, `FINAL_DIGESTS` — **PASS**; рабочий шлюз не менялся —
**`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-noble-release-web-2026-12-17-d54a978d` |
| SHA ТЗ (коммит публикации карточки) | `763109acab6a1c75703c8838206e58b21f09925c` |
| Предыдущий отчёт очереди (20:07 UTC) | `b484ceb1c22bb25e79186ff43c94bea95eb87bfc` — `2026-12-17T2007Z_p2-noble-browser-image-reuse.md`, входит в ТЗ |
| Кандидат | `d54a978d4c79667a8a2c73d931fa7db6adcf4a92` |
| Родитель и предок бандла | `c6f70f6858144c9c6bdf45ae018b102000ab1593` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/noble-release-web-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `9c2d8a5f05785454d1165cbd4e66988f7334ca16d11bd73324ad0fc7ff5f25b1` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `d0dd1fa114abe5b7e59fd1daec4d756d6967befb330c44c0360e0406e736ea27` — сверен на хосте и в гостях; изменены 2 файла: `docs/helpers/release_archive_web.py`, `tests/test_release_archive_web.py` (`b22601db21b7ec2e7f8bfbcaeed37ce4ab3d10bb1896c0dafa137d1ab0e67c97`) |
| Принятый Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 209 135 байт, SHA-256 `9ab6db2195fc7c35e0b759ae2bc6be323fe69e4aa09f90bef51f4fe6551d8299` — ревизия `9607f12a8f25c480be8cc4ef7c45f23eeb36b3b2`; исходники архива — `ebd39309917c35121df4ea113e567f6ae5a9a3740d96883f6b6e4b9379f7b50a`; сверен на хосте и в обоих гостях |
| SHA-256 baseline.tar / focus-baseline.tar | `0545e77f64862cd711042736f10c57a3f97a30e773164409abc5de76b6c0cccf` (ревизия `3813c835…`) / `bdce1ff4dce44407e2e441209446a6b6a322b926ff07812426b1b003c6e005f1` (ревизия `096cc5a1…`); сверены на хосте и в гостях |
| SHA-256 исходного Noble qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после обоих выключений |
| SHA-256 browser-base.qcow2 | `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8` — сверен до запуска и после обоих выключений |
| SHA-256 browser-base.json | `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad` — сверен до запуска и после обоих выключений; `playwright=1.66.0`, `accepted_sha256=b87f0ac5…`, `image_sha256=41128ebe…` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, pytest 7.4.4; гости: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, Playwright `1.66.0`, Firefox `162.0`, Chromium `160.0.8195.19`; `boot_id`: Firefox `69abe02e-542b-4816-99c6-2c89ee483b22`, Chromium `42bebb0f-568f-4f44-ac6e-971bb2e0e9a6` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `release`, `baseline`, `focus_baseline` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 файла; `candidate.tar`, `baseline.tar`, `focus-baseline.tar`, `sources.sha256` сверены; `git diff --exit-code` по поставляемым файлам от ревизии `9607f12a` — отличий нет; TARGET/REGRESSION-логи сохранены |
| `TARGET` | **PASS** | 5 passed, 0 failed, 0 skipped за 1,81 с (`tests/test_release_archive_web.py`, хост, `/usr/bin/python3`): проверка VM/интерфейсов/venv/Playwright и `boot_id`, отказы при отсутствии VM, лишнем интерфейсе, Python вне кеша, неверной версии Playwright |
| `REGRESSION` | **PASS** | 9 passed, 0 failed, 0 skipped за 5,03 с (`tests/test_noble_browser_image.py` 5 + `tests/test_noble_vm_shutdown.py` 4) |
| `CACHE` | **PASS** | `images.sha256` (принятый qcow2, `browser-base.qcow2`, `browser-base.json`) и `archive.sha256` сверены до запуска; кеш прочитан помощником, `browser_root` взят из `browser-base.json`; в каждом госте `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0`, `sys.prefix` = venv кеша, `PLAYWRIGHT_BROWSERS_PATH` = браузеры кеша, установка браузеров не выполнялась |
| `OVERLAY_FIREFOX` | **PASS** | `overlay` проверил запись и SHA-256 кеша и создал отдельный `firefox/trial.qcow2` с backing `browser-base.qcow2`; длительность **47 с** |
| `OVERLAY_CHROMIUM` | **PASS** | создан отдельный `chromium/trial.qcow2` с backing `browser-base.qcow2`, отличный от Firefox; длительность **39 с** |
| `FIREFOX` | **PASS** | гость `firefox` без сети (только `lo`), входы смонтированы `ro,relatime`; `boot_id` `69abe02e-542b-4816-99c6-2c89ee483b22`; `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0`; `BROWSER=firefox VERSION=162.0`; все 14 меток веб-панели PASS; `TRIAL_RC=0`; QEMU RC=0; от запуска QEMU до завершения браузерного прогона **174,0 с** (2 мин 54 с), полный цикл QEMU ~3 мин 09 с, штатное выключение ~5,2 с; `qemu-img check` trial — 0 ошибок (0,85 % allocated) |
| `CHROMIUM` | **PASS** | гость `chromium` без сети (только `lo`), входы смонтированы `ro,relatime`; `boot_id` `42bebb0f-568f-4f44-ac6e-971bb2e0e9a6` (отличается от Firefox); `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0`; `BROWSER=chromium VERSION=160.0.8195.19`; все 14 меток веб-панели PASS; `TRIAL_RC=0`; QEMU RC=0; от запуска QEMU до завершения браузерного прогона **134,3 с** (2 мин 14 с), полный цикл QEMU ~2 мин 31 с, штатное выключение ~7,2 с; `qemu-img check` trial — 0 ошибок (0,57 % allocated) |
| `SHUTDOWN_FIREFOX` | **PASS** | `qemu-img check` trial — код 0; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; QEMU RC=0 |
| `SHUTDOWN_CHROMIUM` | **PASS** | `qemu-img check` trial — код 0; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; QEMU RC=0 |
| `FINAL_DIGESTS` | **PASS** | после обоих выключений: исходный qcow2 OK, `browser-base.qcow2` OK, `browser-base.json` OK, `candidate.tar` OK, `baseline.tar` OK, `focus-baseline.tar` OK, Linux-архив OK; `sources.sha256` и `archive.sha256` в гостях сверены до и после прогонов; кеш не изменился |
| `APPLY` | **`SKIPPED`** | установка на рабочий шлюз не выполнялась; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Что проверено в каждом госте

Новый код `release_archive_web.py` с `--noble-browser-root` перед запуском панели проверил:
Ubuntu `24.04` и `x86_64`; работу внутри VM (`systemd-detect-virt --vm`); единственный
сетевой интерфейс `lo`; что интерпретатор — из venv кеша; Playwright `1.66.0`; наличие
каталога браузеров кеша; вывел `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0 BOOT_ID=…` и передал
`PLAYWRIGHT_BROWSERS_PATH` дочернему браузерному процессу. Затем помощник сверил SHA-256
Linux-архива, распаковал его, установил во временный префикс и проверил:

- `ARCHIVE=PASS SHA256=9ab6db21…`;
- `MANIFEST=MATCH FILES=636`, `INSTALLED_ASSETS=PASS FILES=10`, `IMPORTS=INSTALLED_PREFIX`;
- `SERVED_ASSETS=PASS FILES=8` (побайтная выдача HTTP-ресурсов из установленного префикса);
- `BASELINE=REPRODUCED`, `CANDIDATE=PASS`, `TOOLTIPS=PASS`, `POOL_STATUS=PASS`;
- контроль фокуса: `POOL_FOCUS_BASELINE=REPRODUCED`, `SUBS_FOCUS_BASELINE=REPRODUCED` на
  UI прежнего архива `096cc5a1`; на кандидате `POOL_FOCUS=PASS` (включая `OUTSIDE_FOCUS`)
  и `SUBS_FOCUS=PASS` (без запросов `/api/pool` и POST в сценарии подписок);
- в обоих логах — `TRIAL_RC=0` и `BROWSER_firefox=PASS`/`BROWSER_chromium=PASS`.

Входы обоих гостей (`candidate.tar`, `baseline.tar`, `focus-baseline.tar`,
`sources.sha256`, Linux-архив и `archive.sha256`) лежали на отдельном ext4-диске, переданном
QEMU с `readonly=on`; в гостях он смонтирован с `ro` (`INPUTS_OPTIONS=ro,relatime`).
Загрузочные диски кеша и исходный Noble оставались на хосте; каждый гость использовал
только свой `trial.qcow2` с backing на `browser-base.qcow2`.

## Длительности, образы и изоляция

- **Создание копий:** `OVERLAY_FIREFOX` **47 с**, `OVERLAY_CHROMIUM` **39 с**. Время
  запуска QEMU до завершения браузерного прогона: Firefox **174,0 с**, Chromium **134,3 с**.
  Полный цикл QEMU (включая штатное выключение): Firefox ~3 мин 09 с, Chromium ~2 мин 31 с.
- **Разные `boot_id`:** Firefox `69abe02e-542b-4816-99c6-2c89ee483b22`, Chromium
  `42bebb0f-568f-4f44-ac6e-971bb2e0e9a6`.
- **Сохранность:** до запуска и после обоих выключений совпали SHA-256 принятого qcow2
  (`b87f0ac5…`), `browser-base.qcow2` (`41128ebe…`), `browser-base.json` (`f3e284ff…`),
  а также `sources.sha256`, `archive.sha256` и все входные tar/архив. `trial.qcow2` после
  выключений: Firefox `c8fea426…`, Chromium `7e5202e2…`; оба `qemu-img check` — 0 ошибок.
- **Кеш:** `browser-base.qcow2` (8 449 490 944 байта) и `browser-base.json` остаются
  локально в каталоге кеша для следующей приёмки; на GitHub образ не публикуется.
- **Изоляция:** оба измерительных гостя запущены с `-nic none` (в каждом только `lo`);
  установочные архивы, данные рабочей системы и исходники XGW в кеш не передавались; кеш
  готовился в предыдущем принятом прогоне. Рабочий шлюз не менялся: контрольные суммы его
  конфигурационных файлов и состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`,
  прежние `MainPID`, `NRestarts=0`) совпали до и после; временные каталоги, кандидат,
  входной диск, trial-образы, seed и обменные диски удалены. Для рабочего шлюза —
  **`APPLY=SKIPPED`**.

## Вывод

Кандидат `d54a978d` добавляет в `release_archive_web` проверку окружения
подготовленного кеша (VM, Ubuntu 24.04 x86_64, только `lo`, venv и Playwright `1.66.0` кеша)
и вывод `BROWSER_CACHE=PASS … BOOT_ID=…`; `TARGET` 5/5 и `REGRESSION` 9/9 пройдены на
хосте. Оба гостя без сети загружены из сохранённого кеша через отдельные дочерние
`trial.qcow2` (47 с и 39 с), входы смонтированы только для чтения; Firefox `162.0` и
Chromium `160.0.8195.19` прошли все проверки веб-панели из принятого Linux-архива
`9ab6db21…` с разными `boot_id`, а исходный qcow2, кеш и входы после обоих выключений не
изменились. Гости выключены штатно (`SHUTDOWN_FIREFOX/CHROMIUM=PASS`), рабочий шлюз не
затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
