# ThinkCentre · P1 · Допуск веб-ресурсов к публикации Linux-архива

Проверка автоматического контроля веб-ресурсов сборщиком: отсутствие обязательного пути в
манифесте исходников останавливает подготовку, отсутствующий или пустой веб-файл в готовом
архиве останавливает публикацию и сохраняет прежнюю пару архива и `.sha256`; в собранном
архиве все десять веб-ресурсов совпадают с исходниками кандидата, а HTML/CSS/JS — с уже
принятой в браузерах сборкой `e3791c78`. Собраны два независимых архива на ThinkCentre —
они совпали побайтно. `PIN`, `IMAGE`, `PACKAGES`, `TARGET` 20/20, `REGRESSION` 374/374,
`BUILD_NATIVE`, `REPRODUCIBLE`, `ARCHIVE_UI` и `SHUTDOWN` — **PASS**; рабочий шлюз не
затрагивался — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-panel-assets-archive-2026-12-17-ad22f8a7` |
| SHA ТЗ (коммит публикации карточки) | `20fb6fb97fd2f6e629f6ed7dd5ea0ffbfaf4aef9` |
| Предыдущий отчёт очереди | `3773bc1334f61ebc675f0f92c9c80193297833ec` — `2026-12-17T1155Z_p1-panel-web-release.md`, входит в ТЗ |
| Кандидат | `ad22f8a7c1e90bfed01087fbdd95994fb3bb1b14` |
| Родитель и предок бандла | `c6271dbad273968a5b072dfee0eaa8e0a8f60b77` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/panel-assets-archive-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `977c92a3df366a3b3b4267c8182099b023cd71758548fdc8d4578981bf0ccf16` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `57c10147bbbf487e256993bf34486712b88bd05d9e37fb9894dcee29a637c20a` — сверен на хосте, при сборке и в госте |
| SHA-256 списка изменённых путей | `5f63961f949ff7e8dfc8015edfbedc115b50d47e2c01660c61520a4b3a2a1552` — 3 файла: `packaging/build_release.py`, `src/xgw/watch/panel.py`, `tests/test_build_release.py` |
| Сравнение с принятой сборкой | `git diff --exit-code e3791c78 → ad22f8a7 -- src/xgw/ui vpn_ui third_party` — отличий нет (HTML, CSS, JS и GUI-ресурсы не изменились) |
| Новая сборка (обе одинаковы) | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 208 213 байт, SHA-256 `6c4b375351a3ad56f053d9347ed88df3119d53b1eba84733f1274d092e8e359b`; `.sha256` сверен (`xgw-0.2.0-linux-x86_64-zapret2.tar.gz: OK`); две сборки `cmp` — совпали |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; сборка: cc, make, pkg-config, lua5.4 `5.4.6`, libnetfilter_queue `1.0.5`, libnfnetlink `1.0.2`, libmnl `1.0.5`, libcap `2.66`, zlib `1.3`; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; `qemu-img` 8.2.2; `boot_id` `7e132fa6-296a-42b4-863c-91299e5ba121` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent` и `previous_release` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 3 файла; `src/xgw/ui`, `vpn_ui`, `third_party` не изменены относительно `e3791c78`; SHA-256 `candidate.tar` и `sources.sha256` сверены на хосте, при сборке и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — 0 ошибок, 2,95 % allocated |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; гость без сетевого адаптера (единственный интерфейс — `lo`) |
| `TARGET` | **PASS** | 20 passed, 0 failed, 0 errors, 0 skipped (13 deselected) за 98,83 с; JUnit: 20 тестов, 0 ошибок — 12 проверок обязательных строк манифеста, 6 отказов проверки готового архива, 2 сценария исправной публикации |
| `REGRESSION` | **PASS** | 374 passed, 0 failed, 0 errors, **0 skipped** за 304,91 с: `test_build_release` 33, `test_panel` 261, `test_zapret2_panel` 80; JUnit: 374 теста, 0 ошибок/пропусков |
| `BUILD_NATIVE` | **PASS** | две сборки на ThinkCentre (Ubuntu 24.04 amd64, обычный пользователь, `cc`/`make`/`pkg-config`, `lua5.4 5.4.6`, `libnetfilter_queue 1.0.5`, `libnfnetlink 1.0.2`, `libmnl 1.0.5`, `libcap 2.66`, `zlib 1.3`) из `candidate.tar` с `umask 077` и `umask 022`; каждая собрала ровно один `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, `.sha256` каждой сверен |
| `REPRODUCIBLE` | **PASS** | архивы сборок `a` и `b` совпали `cmp`; SHA-256 обеих сборок — `6c4b3753…`; итог — `REPRODUCIBLE=PASS` |
| `ARCHIVE_UI` | **PASS** | `ARCHIVE_UI=PASS FILES=10`: все 10 ресурсов `PANEL_UI_FILES` присутствуют в архиве непустыми файлами и побайтно равны исходникам кандидата; фактические SHA-256: `index.html` — `af30f0cf3adaa479536fcde923708e829d989b9427e13d27eef3673a73eedd8c`, `app.js` — `1cd97e0679fb1455a7fd639b40e2e5e1af0abc5f40ff7a96bba5a13dbb9d304e`, `app.css` — `9b31d20a438157a118dbd459feff852801afe3b893b38d12a4e9d8d3335c8bf8`; `ARCHIVE_UI_RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU завершился с кодом 0; `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; запрос → `reboot: Power down` около 4,3 с; от запуска QEMU до выхода около 7 мин 57 с |
| `APPLY` | **`SKIPPED`** | установочное окно не открывалось; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## TARGET: 20/20

Кандидат `ad22f8a7` меняет `packaging/build_release.py`, `src/xgw/watch/panel.py` и
`tests/test_build_release.py`. В `panel.py` добавлен закрытый перечень
`PANEL_UI_FILES` из 10 ресурсов (`index.html`, `login.html`, `zapret2.html`, статические
CSS/JS и тексты лицензий/уведомлений zapret2). Сборщик:

- добавляет все `src/xgw/ui/<name>` в обязательные пути манифеста исходников
  (`stage_sources`): отсутствие обязательного пути останавливает подготовку;
- после распаковки готового архива проверяет, что каждый ресурс `PANEL_UI_FILES` — обычный
  непустой файл (`check_archive_runtime`), иначе публикация останавливается, а прежняя пара
  архива и `.sha256` сохраняется.

Все 20 выбранных проверок прошли:

- **12 проверок манифеста** (`test_release_manifest_requires_runtime_files`): исключение
  любой из 12 обязательных строк (включая `src/xgw/ui/index.html`, `src/xgw/ui/app.js` и
  `src/xgw/ui/zapret2.NOTICE.txt`) приводит к `ValueError` с именем отсутствующего пути, а
  каталог staging не создаётся;
- **6 отказов готового архива** (`test_invalid_archive_preserves_previous_release`):
  отсутствующий `src/xgw/daemon.py` (`No module named 'xgw.daemon'`), отсутствующий
  `vpn_ui/assets/world-map.svg` (`world-map.svg`), отсутствующий `src/xgw/ui/index.html`
  (`index.html`), пустой `src/xgw/ui/app.js` (`app.js`), отсутствующий `bundle.json`
  (`bundle.json`) и изменённый `nfqws2` (`контрольная сумма не совпала`). В каждом случае
  публикация падает через `CalledProcessError`, байты прежнего архива и его `.sha256`
  сохраняются, а в каталоге публикации остаются только архив и `.sha256`;
- **2 сценария исправной публикации** (`test_release_archive_contains_only_declared_sources`
  с `with_git=False` и `with_git=True`).

## REGRESSION: 374/374

| Файл | Результат |
| --- | --- |
| `tests/test_build_release.py` | 33 passed |
| `tests/test_panel.py` | 261 passed |
| `tests/test_zapret2_panel.py` | 80 passed |
| **Итого** | **374 passed, 0 failed, 0 errors, 0 skipped** за 304,91 с |

## Сборка архива и ARCHIVE_UI

Сборка выполнялась на ThinkCentre в обычной пользовательской среде Ubuntu 24.04 amd64 из
`candidate.tar`; сборочные зависимости доступны: `cc`, `make`, `pkg-config`,
`lua5.4 5.4.6`, `libnetfilter_queue 1.0.5`, `libnfnetlink 1.0.2`, `libmnl 1.0.5`,
`libcap 2.66`, `zlib 1.3`. Две независимые сборки с разными `umask` (`077` и `022`) дали
`xgw-0.2.0-linux-x86_64-zapret2.tar.gz` (2 208 213 байт) и `.sha256`; оба `.sha256` сверены,
файлы сборок совпали `cmp`, SHA-256 обеих — `6c4b375351a3ad56f053d9347ed88df3119d53b1eba84733f1274d092e8e359b`
(`BUILD_NATIVE=PASS`, `REPRODUCIBLE=PASS`).

В госте архив и его `.sha256` переданы на диске только для чтения, SHA-256 входов и архива
сверены до и после прогона (`FINAL_INPUT_SHA_RC=0`). Скрипт `ARCHIVE_UI` открыл собранный
архив, проверил `len(PANEL_UI_FILES) == 10`, наличие каждого ресурса как обычного непустого
файла в `xgw/src/xgw/ui/<name>` и побайтное равенство исходникам кандидата в распакованном
дереве. Итог — `ARCHIVE_UI=PASS FILES=10`; фактические SHA-256 трёх ключевых ресурсов:
`index.html` — `af30f0cf3adaa479536fcde923708e829d989b9427e13d27eef3673a73eedd8c`,
`app.js` — `1cd97e0679fb1455a7fd639b40e2e5e1af0abc5f40ff7a96bba5a13dbb9d304e`,
`app.css` — `9b31d20a438157a118dbd459feff852801afe3b893b38d12a4e9d8d3335c8bf8`. Эти же
HTML/CSS/JS совпадают с принятой в браузерах сборкой `e3791c78` (отличий в `src/xgw/ui`,
`vpn_ui`, `third_party` от неё нет).

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера
(единственный интерфейс — `lo`), x86_64, с последовательным журналом с начала загрузки;
QEMU ожидался тем же Bash, который его запустил. После проверок отправлен один
`sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 12:14:41Z, `reboot: Power down`
примерно через 4,3 с; QEMU завершился с кодом 0, `qemu-img check` — без ошибок (0 ошибок,
2,95 % allocated), помощник — `state=PASS`, `guest_power_down=true`, ошибок диска до и после
маркера 0/0. Логи, JUnit (`TARGET.xml`, `REGRESSION.xml`), `ARCHIVE-UI.log`, `PACKAGES.log`
и журнал консоли сохранены локально.

Рабочий шлюз в проверке не менялся: контрольные суммы его конфигурационных файлов и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали до и после; таймеры, очереди, unit-файлы и файлы шлюза не
изменялись. Одноразовая копия, `seed.iso`, обменный диск, распакованный кандидат, сборки и
временные каталоги удалены. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `ad22f8a7` добавляет обязательные веб-ресурсы панели в манифест сборки и проверку
их наличия/непустоты в готовом архиве. `TARGET` 20/20: отсутствие обязательной строки
манифеста (включая `index.html`, `app.js`, `zapret2.NOTICE.txt`) останавливает подготовку,
отсутствующий или пустой веб-файл в архиве (включая отсутствующий `index.html` и пустой
`app.js`) останавливает публикацию и сохраняет прежнюю пару архива и `.sha256`.
`REGRESSION` 374/374 без пропусков. Две независимые сборки дали побайтно одинаковый архив
`xgw-0.2.0-linux-x86_64-zapret2.tar.gz` (SHA-256 `6c4b3753…`; `BUILD_NATIVE=PASS`,
`REPRODUCIBLE=PASS`), а `ARCHIVE_UI=PASS FILES=10` подтвердил все десять веб-ресурсов и
совпадение HTML/CSS/JS с принятой сборкой `e3791c78`. Гость выключен штатно
(`SHUTDOWN=PASS`); рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
