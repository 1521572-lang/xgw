# ThinkCentre · P1 · Допуск веб-ресурсов при установке XGW

Проверка веб-ресурсов на двух этапах установки: до подготовки машины и в подготовленном
дереве до остановки демона. Пропущенный, пустой файл или ссылка вместо обычного файла в
источниках останавливают установку (в том числе с `--force`); потеря файла при копировании
в подготовленное дерево останавливает повторную установку до паузы демона, сохраняя прежнюю
установку. Сборщик использует ту же проверку после распаковки архива. В одноразовой VM
родитель дал 4 отказа (`BASELINE` 4 failed), кандидат — `TARGET` 4/4, `INSTALL` 149/149,
`REGRESSION` 374/374 без пропусков. Две независимые сборки на ThinkCentre дали побайтно
одинаковый архив; `ARCHIVE_UI=PASS FILES=10`. Сборка пакета и установка на шлюз не
выполнялись. `PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET`, `INSTALL`, `REGRESSION`,
`BUILD_NATIVE`, `REPRODUCIBLE`, `ARCHIVE_UI`, `SHUTDOWN` — **PASS**; рабочий шлюз не
затрагивался — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-install-panel-assets-2026-12-17-23c5b49d` |
| SHA ТЗ (коммит публикации карточки) | `a6688e254f2d0dddf7e08855ed986897813aa4ef` |
| Предыдущий отчёт очереди | `24cbdf45226fed600830b4262d4631fbbfa7ced7` — `2026-12-17T1405Z_p1-install-code-recovery-systemd.md`, входит в ТЗ |
| Кандидат | `23c5b49d3fc776ce72a826dabeb0e0a1fb8dc733` |
| Родитель и предок бандла | `8a0a81da3ea1276932ed905589cd038a90954314` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/install-panel-assets-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `4ef5a732ed0f35f431521e27239825dfad663c0891cacbe11ccd3007b84d653c` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `fd8d73c321100397edba58e47567871a09d41c8ef4b4ebdb2ffcc48022054bf1` — сверен на хосте, при сборке и в госте |
| SHA-256 parent.tar | `84a590bcb69ba2a4ecfe6a38d36f1bc353a500460de5f22fdd47c7f1cc276fce` — сверен на хосте и в госте |
| SHA-256 списка изменённых путей | `0f7f0f5276c46a7964fa983a790b81bc6ff993b730be811665d3d11d71dbfc25` — 4 файла: `packaging/build_release.py`, `src/xgw/install.py`, `src/xgw/watch/panel.py`, `tests/test_install.py` |
| Новая сборка (обе одинаковы) | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 208 462 байт, SHA-256 `394c328c0261c0c50a125754241e440de7291d7a36bb41017a6222522b315439`; `.sha256` сверен (`xgw-0.2.0-linux-x86_64-zapret2.tar.gz: OK`); две сборки `cmp` — совпали |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; сборка: cc, make, pkg-config, lua5.4 `5.4.6`, libnetfilter_queue `1.0.5`, libnfnetlink `1.0.2`, libmnl `1.0.5`, libcap `2.66`, zlib `1.3`; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; `qemu-img` 8.2.2; `boot_id` `67175f16-704a-4f1b-9012-eee4a902b483` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 4 файла; SHA-256 `candidate.tar`, `parent.tar`, `sources.sha256` сверены на хосте, при сборке и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` одноразовой копии — 0 ошибок, 4,56 % allocated |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; гость без сетевого адаптера (единственный интерфейс — `lo`) |
| `BASELINE` | **4 failed (RC=1)** | новые тесты перенесены в дерево родителя; все четыре сценария падают на `assert box.install(...) == 1` (`assert 0 == 1`): родитель не отклоняет отсутствующий `index.html`, пустой `app.js`, ссылку вместо `app.css` и потерю `ui/index.html` в подготовленном дереве; 35,95 с |
| `TARGET` | **PASS** | 4 passed, 0 failed, 0 errors, 0 skipped за 12,93 с: все четыре сценария отклонения на кандидате |
| `INSTALL` | **PASS** | 149 passed, 0 failed, 0 errors, **0 skipped** за 715,38 с (11:55); JUnit: 149 тестов, 0 ошибок/пропусков |
| `REGRESSION` | **PASS** | 374 passed, 0 failed, 0 errors, **0 skipped** за 230,57 с: `test_build_release` 33, `test_panel` 261, `test_zapret2_panel` 80; JUnit: 374 теста, 0 ошибок/пропусков |
| `BUILD_NATIVE` | **PASS** | две сборки на ThinkCentre (Ubuntu 24.04 amd64, обычный пользователь, `cc`/`make`/`pkg-config`, `lua5.4 5.4.6`, `libnetfilter_queue 1.0.5`, `libnfnetlink 1.0.2`, `libmnl 1.0.5`, `libcap 2.66`, `zlib 1.3`) из `candidate.tar` с `umask 077` и `umask 022`; каждая собрала ровно один `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, `.sha256` каждой сверен |
| `REPRODUCIBLE` | **PASS** | архивы сборок `a` и `b` совпали `cmp`; SHA-256 обеих сборок — `394c328c…`; итог — `REPRODUCIBLE=PASS` |
| `ARCHIVE_UI` | **PASS** | `ARCHIVE_UI=PASS FILES=10`: все 10 ресурсов `PANEL_UI_FILES` присутствуют в архиве непустыми файлами и побайтно равны исходникам кандидата; фактические SHA-256: `index.html` — `af30f0cf3adaa479536fcde923708e829d989b9427e13d27eef3673a73eedd8c`, `app.js` — `1cd97e0679fb1455a7fd639b40e2e5e1af0abc5f40ff7a96bba5a13dbb9d304e`, `app.css` — `9b31d20a438157a118dbd459feff852801afe3b893b38d12a4e9d8d3335c8bf8`; `ARCHIVE_UI_RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU завершился с кодом 0; `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` (14:32:11Z) до `reboot: Power down` около 4,6 с; от запуска QEMU до выхода около 18 мин 27 с |
| `APPLY` | **`SKIPPED`** | сборка пакета и установка на шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## BASELINE и TARGET: четыре сценария

Кандидат меняет `src/xgw/watch/panel.py`, `src/xgw/install.py`,
`packaging/build_release.py` и `tests/test_install.py`. В `panel.py` добавлена общая проверка
`require_ui_files(directory)`: каталог должен быть обычным (не ссылкой), а каждый из 10
ресурсов `PANEL_UI_FILES` — обычным непустым файлом (не симлинком). `Installer` вызывает её
в начале установки (до подготовки машины) и повторно для `stage / "ui"` сразу после
копирования кода в подготовленное дерево и до паузы/остановки демона; сборщик
`packaging/build_release.py` использует ту же функцию после распаковки архива.

На родителе (`BASELINE` 4 failed) все четыре случая установка не отклоняла — `install()`
возвращал 0 вместо 1:

- **отсутствующий `index.html`** — `test_install_rejects_incomplete_panel_before_preparing_machine[missing-index.html]` FAIL;
- **пустой `app.js`** — `[empty-app.js]` FAIL;
- **ссылка вместо `app.css`** — `[symlink-app.css]` FAIL;
- **потеря `ui/index.html` при копировании в подготовленное дерево** — `test_reinstall_rejects_missing_staged_panel_before_pausing_daemon` FAIL.

На кандидате (`TARGET` 4/4):

- для отсутствующего `index.html`, пустого `app.js` и симлинка `app.css` установка с
  `--force` возвращает 1, сообщение содержит «файл веб-панели» и имя файла; вызовов
  `systemctl` нет, launcher и журнал установки не создаются, конфигурация не изменяется;
- при потере `ui/index.html` в подготовленном дереве повторная установка возвращает 1,
  сообщение содержит «файл веб-панели» и имя файла; **остановки и запуска `xgw.service` нет**
  (`systemctl stop/start` отсутствуют), прежние файлы установки остаются на месте,
  подготовленное дерево и журнал `.install-code-pending.json` не сохраняются, служба
  остаётся активной, шлюз продолжает работать (`_gateway_works`).

## INSTALL, REGRESSION и сборка

- `INSTALL`: полный `tests/test_install.py` — 149 passed, 0 failed, 0 skipped за 715,38 с
  (11:55, на пределе 12-минутного таймаута при высокой нагрузке хоста).
- `REGRESSION`: `tests/test_build_release.py` 33 + `tests/test_panel.py` 261 +
  `tests/test_zapret2_panel.py` 80 = 374 passed, 0 failed, 0 skipped за 230,57 с. В составе
  `test_build_release.py` прошли все 6 случаев `test_invalid_archive_preserves_previous_release`
  (включая отсутствующий `index.html` и пустой `app.js`): при отказе проверки архива
  предыдущая пара архива и `.sha256` сохраняется, публикуются только архив и контрольная
  сумма.
- `BUILD_NATIVE`/`REPRODUCIBLE`: две независимые сборки на ThinkCentre из `candidate.tar` с
  `umask 077` и `022` дали побайтно одинаковый архив
  `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` (2 208 462 байт, SHA-256
  `394c328c0261c0c50a125754241e440de7291d7a36bb41017a6222522b315439`); `.sha256` сверен.
- `ARCHIVE_UI`: `ARCHIVE_UI=PASS FILES=10`; все десять ресурсов панели в архиве непусты и
  побайтно равны исходникам кандидата; SHA-256 `index.html`, `app.js`, `app.css` совпали с
  принятой ранее сборкой (`af30f0cf…`, `1cd97e06…`, `9b31d20a…`) — сами HTML/CSS/JS не
  менялись.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера
(единственный интерфейс — `lo`), x86_64, с последовательным журналом с начала загрузки;
QEMU ожидался тем же Bash, который его запустил. Входы `candidate.tar`, `parent.tar`,
`sources.sha256`, новый архив и `.sha256` переданы на диске только для чтения; после
прогона их SHA-256 сверены повторно (`FINAL_INPUT_SHA_RC=0`). После проверок отправлен один
`sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 14:32:11Z, `reboot: Power down`
примерно через 4,6 с; QEMU завершился с кодом 0, `qemu-img check` — без ошибок (0 ошибок,
4,56 % allocated), помощник — `state=PASS`, `guest_power_down=true`, ошибок диска до и после
маркера 0/0. Логи, JUnit (`BASELINE.xml`, `TARGET.xml`, `INSTALL.xml`, `REGRESSION.xml`),
`ARCHIVE-UI.log`, `PACKAGES.log` и журнал консоли сохранены локально.

Рабочий шлюз в проверке не менялся: контрольные суммы его конфигурационных файлов и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали до и после; таймеры, очереди, unit-файлы и файлы шлюза не
изменялись. Одноразовая копия, `seed.iso`, обменный диск, распакованный кандидат, сборки и
временные каталоги удалены; сборка пакета и установка на шлюз не выполнялись. Для рабочего
шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `23c5b49d` вводит общую проверку веб-ресурсов панели `require_ui_files` и вызывает
её до подготовки машины и повторно для подготовленного дерева до паузы демона; сборщик
использует ту же проверку после распаковки архива. На родителе все четыре новых сценария
не отклонялись (`BASELINE` 4 failed); на кандидате `TARGET` 4/4: отсутствующий
`index.html`, пустой `app.js` и симлинк `app.css` отклоняются до подготовки машины и без
вызовов `systemctl`, потеря `ui/index.html` в подготовленном дереве отклоняется до
остановки/запуска службы с сохранением прежней установки. `INSTALL` 149/149, `REGRESSION`
374/374 без пропусков; две сборки дали побайтно одинаковый архив (SHA-256 `394c328c…`),
`ARCHIVE_UI=PASS FILES=10`, SHA-256 HTML/CSS/JS совпали с принятой сборкой. Гость выключен
штатно (`SHUTDOWN=PASS`); рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
