# ThinkCentre · P1 · Проверка состава Linux-архива

Приёмка сборки, которая после распаковки архива проверяет CLI (`--help`), файлы GUI по
манифесту и контрольные суммы комплекта zapret2 (`bundle.json`/`nfqws2`/Lua), а также
публикует архив только после успешной проверки. Проверены два исправных архива, четыре дефекта
с сохранением прежней пары архив+`.sha256` и состава каталога выдачи, две нативные сборки,
состав архива и установка во временный префикс. GUI-прогон в госте недоступен: в принятом
образе нет `xvfb-run`/`Xvfb` (PyQt6 6.6.1 присутствует), поэтому `PACKED_GUI=BLOCKED`;
`ARCHIVE` и `PREFIX` выполнены до этого. Итог — **`PASS`**: `TARGET` 6/6, `REGRESSION` 727/727
(0 пропусков), `BUILD_NATIVE=PASS`, `REPRODUCIBLE=PASS`, `ARCHIVE=PASS`, `PREFIX=PASS`,
`PACKED_GUI=BLOCKED`; гость завершён штатно (`SHUTDOWN=PASS`); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-archive-payload-2026-12-17-5709e261` |
| SHA ТЗ (коммит публикации карточки) | `0809697dd84504c64f71e498e8cf9c1d9cb1d21f` |
| Предыдущий отчёт очереди | `85f8788cc54ef3a5f7d52ac665f91c247caa99ee` — предок ТЗ (`2026-12-17T0550Z_p2-sqm-verified-session.md`) |
| Кандидат | `5709e26133742f4f1f1cc59b257eb0d1c7e2f38e` |
| Родитель и предок бандла | `a52b1ea413e9d597287b23c80b69e9bbd6b1865a` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/release-archive-payload-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `3d68824538d5fbea1ce145faac8fa9b0d9653eb790e3175a084f85eb89bba489` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `71fe88b0f018a0e1a4da991c1c7a9a8814e4d4ebc7737e4c786cff9835d2daf9` — сверен в хосте и госте |
| SHA-256 списка изменённых путей | `052647a518b49d755f7522e5fd57600ad27726823742aa8e6f86c22ece429d8c` — сверен; ровно 2 файла: `packaging/build_release.py`, `tests/test_build_release.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| SHA-256 итогового архива (обе сборки) | `f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c` — `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 207 395 Б |
| Версии | хост сборки: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, cc 13.3.0, make 4.3, pkg-config 1.8.1, readelf 2.42, lua5.4 5.4.6, libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `9a56eb4f-aed0-4435-add6-d06b6e82f100` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей и ровно 2 файла (`packaging/build_release.py`, `tests/test_build_release.py`); SHA-256 `candidate.tar` сверен на хосте и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; baseline: `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`); на хосте сборки зависимости уже установлены, пакеты не устанавливались |
| `TARGET` | **PASS** | 6 passed, 0 failed, 0 errors, 0 skipped (22 deselected) за 78,01 с; JUnit: 6 tests, 0 failures |
| `REGRESSION` | **PASS** | 727 passed, 0 failed, 0 errors, **0 skipped**; `test_daemon` 236 (585,07 с), `test_install` 141 (622,88 с), `test_build_release` 28 + `test_zapret2_bundle` 23 + `test_nfqws2` 38 + `test_panel` 261 = 350 (269,49 с); см. примечание о разбиении ниже |
| `BUILD_NATIVE` | **PASS** | сборки выполнены на хосте ThinkCentre (Ubuntu 24.04.5 amd64, euid 1000, `/var/tmp/xgw-release-payload-build.YKorbXys`): два прохода штатным `packaging/build_release.py`, umask 077 и 022; в госте нет `pkg-config`/dev-пакетов, поэтому сборка на хосте по разделу C; отсутствующих зависимостей нет |
| `REPRODUCIBLE` | **PASS** | оба прохода дали `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` (2 207 395 Б) с SHA-256 `f3be3add…`; `cmp` архивов — идентичны; `.sha256` проверен в каталоге выдачи обеих сборок и затем в госте |
| `ARCHIVE` | **PASS** | `.sha256` архива сверен; распаковка `tarfile` с `filter="data"`; `ARCHIVE=PASS GUI_FILES=431 ZAPRET2_FILES=14`: импорт `xgw.daemon` из распакованного `src`, `source_files(vpn_ui)` = 431, `zapret2_bundle.validate` — версия 1.0.9 и 14 файлов манифеста, `nfqws2` исполняемый, `xgw.cli.main(["--help"])` → 0 |
| `PREFIX` | **PASS** | установка из распакованного архива во временный префикс через `docs.helpers.gui_dashboard_prefix.stage`; `MANIFEST=MATCH FILES=636`, `PREFIX=PASS` |
| `PACKED_GUI` | **BLOCKED** | `xvfb-run`/`Xvfb` в принятом образе отсутствуют (`xvfb-run=MISSING Xvfb=MISSING`); PyQt6 6.6.1/Qt 6.4.2 доступны; `ARCHIVE` и `PREFIX` выполнены до проверки; GUI-тесты (7 ожидаемых результатов) не запускались — `PACKED_GUI=BLOCKED reason=xvfb_unavailable` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~5,0 с |
| `APPLY` | **`SKIPPED`** | рабочий шлюз не участвовал и не менялся |

Незавершённых фаз, кроме `PACKED_GUI` (диагностика: отсутствуют `xvfb-run`/`Xvfb`), нет; первое
недоступное условие для GUI — отсутствие Xvfb. `FINAL_INPUT_SHA_RC=0` — входы после прогона не
изменились.

## TARGET: 6/6

Кандидат меняет `check_archive_runtime`: после распаковки архива в изолированном `python -I -S
-B` проверяются импорт `xgw.daemon`, `source_files(root/"vpn_ui")`, `zapret2_bundle.validate` и
`xgw.cli.main(["--help"])`; тесты дополнены проверкой состава архива и дефектов.

- `test_release_archive_contains_only_declared_sources[False|True]` (2 исправных архива, без и с
  git-репозиторием): в архив попадают только объявленные файлы — `SOURCE_MANIFEST` + `GUI_MANIFEST`
  + 70 файлов `UPSTREAM.json` + файлы комплекта (`nfqws2`, две Lua, `LICENSE.txt`, `bundle.json`);
  неотслеживаемые `private.txt`, `vpn_ui/assets/private.svg`, `src/xgw/local.txt`,
  `third_party/zapret2/nfq2/untracked.c` не попадают; `.sha256` совпадает с SHA-256 архива.
- `test_invalid_archive_preserves_previous_release` (4 дефекта): отсутствующий `src/xgw/daemon.py`
  → `No module named 'xgw.daemon'`; отсутствующий `vpn_ui/assets/world-map.svg` (PNG/SVG по
  манифесту) → ошибка с `world-map.svg`; отсутствующий `bundle.json` → ошибка с `bundle.json`;
  изменённые байты `nfqws2` → «контрольная сумма не совпала». Во всех четырёх случаях публикация
  прерывается `CalledProcessError`, **прежние байты архива и `.sha256` не изменяются**, а в
  каталоге выдачи остаются только эти два файла.

## REGRESSION: 727/727, 0 пропусков

| Часть | Результат | Время |
| --- | --- | --- |
| `REGRESSION-DAEMON` — `tests/test_daemon.py` | 236 passed, 0 skipped | 585,07 с (9:45) |
| `REGRESSION-INSTALL` — `tests/test_install.py` | 141 passed, 0 skipped | 622,88 с (10:22) |
| `REGRESSION-REST` — `test_build_release.py` 28, `test_zapret2_bundle.py` 23, `test_nfqws2.py` 38, `test_panel.py` 261 | 350 passed, 0 skipped | 269,49 с (4:29) |
| **Итого** | **727 passed, 0 failed, 0 errors, 0 skipped** | 1477,44 с (24:37) |

**Примечание к разбиению.** Единый вызов `REGRESSION` из карточки с `timeout 12m` не может
завершить весь набор: суммарная длительность `test_daemon` и `test_install` (~20 мин) превышает
12 минут, поэтому `pytest` был бы убит до сводки и JUnit. Выполнены три вызова с тем же лимитом
`timeout -k 5s 12m` и теми же флагами (`-o addopts= -p no:cacheprovider`, `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`);
каждый уложился в 12 минут, все исходы и пропуски (0) собраны. Код кандидата не менялся.

## Сборка и воспроизводимость

Сборки выполнены на хосте ThinkCentre: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64,
обычный пользователь (euid 1000), временный каталог `/var/tmp/xgw-release-payload-build.YKorbXys`;
инструменты: cc 13.3.0, GNU make 4.3, pkg-config 1.8.1, readelf 2.42; библиотеки: lua5.4 5.4.6,
libnetfilter_queue 1.0.5, libnfnetlink 1.0.2, libmnl 1.0.5, libcap 2.66, zlib 1.3. В госте
отсутствуют `pkg-config` и dev-пакеты, поэтому по разделу C сборка выполнена на хосте;
сборочные пакеты не устанавливались. Оба прохода (`a` umask 077, `b` umask 022) запускали
`/usr/bin/python3 -I -B packaging/build_release.py --output …` на распакованном из закреплённого
`candidate.tar` дереве и дали **одинаковый** архив `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`
размером 2 207 395 Б:

- сборка `a`: `f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c`;
- сборка `b`: `f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c`;
- `cmp` — побайтно идентичны, `.sha256` каждого прохода проверен; `BUILD_NATIVE=PASS`,
  `REPRODUCIBLE=PASS`.

Первая сборка с `.sha256` передана в гостя на диске только для чтения; перед распаковкой
`sha256sum -c` в гостевом каталоге входов прошёл (`ARCHIVE-SHA.log`). Локально сохранены оба
лога сборки, `HOST_BUILD_ENV.log`, `ARCHIVE-SHA256.log`, `BUILD_RESULT.log` и архивы.

## ARCHIVE / PREFIX / PACKED_GUI

- `ARCHIVE`: `ARCHIVE-SHA.log` — `xgw-0.2.0-linux-x86_64-zapret2.tar.gz: OK`; распаковка в
  `$work/unpacked`; `ARCHIVE=PASS GUI_FILES=431 ZAPRET2_FILES=14` — `xgw.daemon` импортирован из
  распакованного `src`, `source_files(vpn_ui)` = 431 файл, `zapret2_bundle.validate` подтвердил
  версию 1.0.9 и 14 файлов манифеста, `nfqws2` исполняемый, `main(["--help"])` вернул 0.
- `PREFIX`: `stage()` установил распакованный архив во временный префикс; `PREFIX.log` —
  `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`.
- `PACKED_GUI`: проверка GUI не выполнялась, так как в принятом образе нет `xvfb-run` и `Xvfb`
  (`PACKED-GUI.log`: `PACKED_GUI=BLOCKED reason=xvfb_unavailable`, `xvfb-run=MISSING Xvfb=MISSING`);
  PyQt6 6.6.1/Qt 6.4.2 в госте есть. Семь ожидаемых GUI-результатов (4 по подсказке состояния
  серверов, 3 по переходу F1→обычная подсказка) не получены; причина — первое недоступное
  условие: отсутствие Xvfb. `ARCHIVE` и `PREFIX` выполнены до этой проверки, как требует карточка.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), x86_64, с отдельным журналом последовательной консоли с начала загрузки; QEMU
ожидался тем же Bash, который его запустил. `candidate.tar`, `sources.sha256`, архив и его
`.sha256` переданы на отдельном диске только для чтения; после прогона SHA-256 tar и исходников
сверены повторно; входы не изменялись. Сеть в госте не использовалась; на хосте выполнялись
сборка во временном каталоге, снимки состояния шлюза и проверка образа; службы и файлы шлюза не
затрагивались.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в
06:41:42 UTC, `reboot: Power down` примерно через 5,0 с (метки ядра 1633,06 → 1638,10 с), QEMU
завершился с кодом 0, `qemu-img check` — без ошибок (0 ошибок, 4,51 % allocated), помощник —
`state=PASS`, `guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и
замечаний ext4 в журнале нет. От запуска QEMU до выключения — около 27 мин 25 с (включая ~24,6
мин тестов REGRESSION). Логи, JUnit (`TARGET.xml`, `REGRESSION-*.xml`), `ARCHIVE.log`,
`PREFIX.log`, `PACKED-GUI.log`, `ARCHIVE-SHA.log` и `versions.txt` сохранены локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет.
Для рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменный диск и
временные каталоги удалены; логи, JUnit и архивы сохранены локально.

## Вывод

Кандидат `5709e261` расширяет проверку архива: после распаковки в изолированном Python
проверяются CLI `--help`, наличие и импорт `xgw.daemon`, полный набор файлов GUI по манифесту и
валидный комплект zapret2 1.0.9 с исполняемым `nfqws2`; публикация архива и `.sha256`
происходит только после успеха. `TARGET` 6/6: два исправных архива (без/с git) содержат ровно
объявленные файлы, а четыре дефекта (нет `daemon.py`, нет `world-map.svg`, нет `bundle.json`,
изменён `nfqws2`) блокируют публикацию, сохраняя прежние байты и состав каталога выдачи.
`REGRESSION` 727/727 без пропусков (разбита на три вызова из-за 12-минутного лимита на единый
прогон); две нативные сборки на хосте дали побайтно одинаковый архив с SHA-256 `f3be3add…`
(`BUILD_NATIVE=PASS`, `REPRODUCIBLE=PASS`); `ARCHIVE=PASS` (GUI_FILES=431, ZAPRET2_FILES=14),
`PREFIX=PASS`; `PACKED_GUI=BLOCKED` из-за отсутствия `xvfb-run`/`Xvfb` в образе (PyQt6 есть,
`ARCHIVE`/`PREFIX` выполнены). Гость завершён штатно (`SHUTDOWN=PASS`); рабочий шлюз не затронут
— **`APPLY=SKIPPED`**. Итог приёмки — **`PASS`**.
