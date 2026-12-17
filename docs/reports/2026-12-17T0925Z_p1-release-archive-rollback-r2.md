# ThinkCentre · P1 · Повтор репетиции замены и возврата файлов Linux-архива

Повторная проверка совместной замены кода, десяти unit-файлов и комплекта zapret2 1.0.9 с
последующим возвратом сохранённых байтов выполнена в новой одноразовой VM Ubuntu 24.04 без
сетевого адаптера, во временном префиксе, с моделированием systemd. Кандидат исправил
причину прошлого отказа: фикстура `runner` теперь принимает вызов
`python -I -m compileall`, реально компилирует подготовленное дерево и только затем
проверяет пять смоделированных команд `systemctl`. Репетиция прошла полностью: `ARCHIVE=PASS`,
`CODE_COMPILE=PASS`, `SYSTEMD_SEQUENCE=PASS (simulated)`, `UPDATE=PASS` (636 файлов,
10 unit-файлов, комплект 1.0.9), `ROLLBACK=PASS` (`OLD_BUNDLE=MATCH`, `NEW_BUNDLE=ABSENT`,
`SETTINGS=MATCH`, `DB=OK`). `TARGET` 1/1, `REGRESSION` 113/113 без пропусков; гость выключен
штатно; рабочий шлюз не затрагивался. Итог — **`PASS`**; для рабочего шлюза
**`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-archive-rollback-r2-2026-12-17-60d504c5` |
| SHA ТЗ (коммит публикации карточки) | `c660c4df3af9dead571ad23101cfeebe76ee8b28` |
| Предыдущий отчёт очереди | `4c044f9b54aa530cf9e9712c83d6b4231766ecab` — `2026-12-17T0905Z_p1-release-archive-rollback.md`, входит в ТЗ |
| Кандидат с помощником | `60d504c51d1faa6a2cf9eeb8408f7da85b4268ed` |
| Родитель и предок бандла | `2d41c898b8da0f747d5c603e37a80aa89c679292` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/release-archive-rollback-r2-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `8925e5f43d049f96f1832f0802e1b6970da2d930ca1a08652aeb6269b9a9899d` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `65f7613e1b194c7ea2f989510fcec137161c8506797fdbb05729f2c06f249abb` — сверен на хосте и в госте |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` — рабочая базовая ревизия `1914cda32d140b71616a1557dafd83abffc46d3e`; сверен на хосте и в госте |
| SHA-256 release.tar.gz | `f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c` — исходный коммит архива `5709e26133742f4f1f1cc59b257eb0d1c7e2f38e`; сверен на хосте и в госте |
| SHA-256 списка изменённых путей | `2662c89f519669ebb6e1a2905d1283d0601dc282d75fb5f8c7b39df9ed0f0869` — ровно 2 файла: `docs/helpers/release_archive_rollback.py`, `tests/test_release_archive_rollback.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; `qemu-img` 8.2.2; `boot_id` `f70e0aac-3830-4cca-9291-94e0a8cb370d` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}` и `baseline^{commit}` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей, ровно 2 ожидаемых файла; SHA-256 `candidate.tar`, `baseline.tar`, `release.tar.gz` и `sources.sha256` сверены на хосте и в госте (до и после прогона) |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` одноразовой копии — 0 ошибок, 1,23 % allocated |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; гость без сетевого адаптера (единственный интерфейс — `lo`) |
| `TARGET` | **PASS** | 1 passed, 0 failed, 0 errors, 0 skipped за 52,94 с; JUnit: 1 тест, 0 ошибок; `collected 1 item` |
| `ARCHIVE` | **PASS** | `ARCHIVE=PASS SHA256=f3be3add…` — принятый архив сверен и распакован; базовая раскладка во временном префиксе установлена: `MANIFEST=MATCH FILES=631` |
| `CODE_COMPILE` | **PASS** | `CODE_COMPILE=PASS` — реальный `compileall` подготовленного дерева выполнен через `xgw.net.cmd.run` до смоделированных команд; тест подтвердил появление `*.pyc` в `__pycache__` |
| `SYSTEMD_SEQUENCE` | **PASS (simulated)** | `SYSTEMD_SEQUENCE=PASS (simulated)` — после компиляции в ожидаемом порядке выполнены пять смоделированных команд (`is-active`, `stop`, `is-active`, `daemon-reload`, `enable`); реальный systemd не вызывался. Фактически изменённые unit-файлы: **`xgw-core-recover@.service`, `xgw-core.service`, `xgw-net.service`, `xgw.service`** |
| `UPDATE` | **PASS** | `UPDATE=PASS FILES=636 UNITS=10 BUNDLE=1.0.9 CLI=xgw 0.2.0` — после обновления 636 файлов, все 10 unit-файлов совпали, комплект 1.0.9 валиден, сохранённые настройки/SQLite/комплект 1.0.8 не изменены |
| `ROLLBACK` | **PASS** | `ROLLBACK=PASS UNITS=10 OLD_BUNDLE=MATCH NEW_BUNDLE=ABSENT SETTINGS=MATCH DB=OK` — байты и режимы кода, десяти unit-файлов и журнала установки возвращены; прежний комплект 1.0.8 совпал, новый каталог 1.0.9 убран из префикса во временную копию; настройки совпали; SQLite `PRAGMA quick_check` вернул `ok` |
| `REGRESSION` | **PASS** | 113 passed, 0 failed, 0 errors, **0 skipped** за 84,49 с: `test_proton_code_backup` 6, `test_proton_code_live` 72, `test_install_code_readiness` 7, `test_zapret2_bundle` 27, `test_release_archive_rollback` 1; JUnit: 113 тестов, 0 ошибок/пропусков |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU завершился с кодом 0; `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от `POWEROFF_REQUEST` (09:18:24Z) до `reboot: Power down` (09:20:52Z) около 2 мин 28 с, в пределах 180 с; штатная остановка `unattended-upgrades.service` заняла около 1 мин 54 с, журнал сохранён |
| `APPLY` | **`SKIPPED`** | установочное окно не открывалось; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая недоступная зависимость или отказ отсутствуют.

## Что изменилось в кандидате и как прошла репетиция

Кандидат меняет только `docs/helpers/release_archive_rollback.py` и
`tests/test_release_archive_rollback.py` (2 файла). В REPLACE-скрипте фикстура `runner`
теперь первым ожидает вызов
`[<python>, "-I", "-m", "compileall", "-q", "-s", <prefix>/opt/xgw/lib/xgw.new, "-p",
<prefix>/opt/xgw/lib/xgw, <prefix>/opt/xgw/lib/xgw.new]`, реально исполняет его через
`xgw.net.cmd.run`, печатает `CODE_COMPILE=PASS` и только затем сверяет пять команд
`systemctl`. Новый тест проверяет, что `CODE_COMPILE=PASS` выводится раньше
`SYSTEMD_SEQUENCE=PASS (simulated)`, что в дереве появились `*.pyc` и что записаны все
`UNIT_FILES`.

В `ROLLBACK.log` подтверждены все требуемые маркеры:

- `ARCHIVE=PASS SHA256=f3be3add…`, `MANIFEST=MATCH FILES=631`;
- `CODE_COMPILE=PASS`;
- `SYSTEMD_SEQUENCE=PASS (simulated)`; `UNITS_CHANGED=xgw-core-recover@.service,xgw-core.service,xgw-net.service,xgw.service`;
- `UPDATE=PASS FILES=636 UNITS=10 BUNDLE=1.0.9 CLI=xgw 0.2.0`;
- `ROLLBACK=PASS UNITS=10 OLD_BUNDLE=MATCH NEW_BUNDLE=ABSENT SETTINGS=MATCH DB=OK`;
- `REHEARSAL RC=0`.

Наблюдаемое состояние префикса: после обновления — состояние `CANDIDATE`, 10/10 unit-файлов
совпали, комплект 1.0.9 установлен и валиден (каталог прежней версии 1.0.8 сохранён); после
возврата — байты и режимы кода, десяти unit-файлов и журнала установки совпали с исходными,
комплект 1.0.8 на месте, новый каталог 1.0.9 отсутствует в префиксе (перемещён в
временную копию), настройки и SQLite не изменились, `PRAGMA quick_check` — `ok`.

## REGRESSION: 113/113

| Файл | Результат |
| --- | --- |
| `tests/test_proton_code_backup.py` | 6 passed |
| `tests/test_proton_code_live.py` | 72 passed |
| `tests/test_install_code_readiness.py` | 7 passed |
| `tests/test_zapret2_bundle.py` | 27 passed |
| `tests/test_release_archive_rollback.py` | 1 passed |
| **Итого** | **113 passed, 0 failed, 0 errors, 0 skipped** за 84,49 с |

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера
(единственный интерфейс — `lo`), x86_64, с последовательным журналом с начала загрузки;
QEMU ожидался тем же Bash, который его запустил. `candidate.tar`, `baseline.tar`,
`release.tar.gz` и `sources.sha256` переданы на отдельном диске только для чтения; после
прогона их SHA-256 сверены повторно; входы не изменялись. Сеть в госте не использовалась;
`GUEST_RUN_RC=0`, `FINAL_INPUT_SHA_RC=0`.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в
09:18:24Z, `reboot: Power down` в 09:20:52Z (около 2 мин 28 с, в пределах отведённых 180 с);
штатная остановка `unattended-upgrades.service` заняла около 1 мин 54 с, после чего
выключение завершилось штатно. QEMU завершился с кодом 0, `qemu-img check` — без ошибок
(0 ошибок, 1,23 % allocated), помощник — `state=PASS`, `guest_power_down=true`, ошибок диска
до и после маркера 0/0. Журнал последовательной консоли сохранён полностью; логи, JUnit
(`TARGET.xml`, `REGRESSION.xml`), `ROLLBACK.log`, `PACKAGES.log` и `versions.txt` сохранены
локально.

Рабочий шлюз в проверке не менялся: контрольные суммы его конфигурационных файлов и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали до и после; таймеры, очереди, unit-файлы и файлы шлюза не
изменялись. Одноразовая копия, `seed.iso`, обменный диск, распакованный кандидат и
временные каталоги удалены. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `60d504c5` исправил причину прошлого отказа: вызов `compileall` теперь
обрабатывается фикстурой, реально компилирует подготовленное дерево и подтверждается
маркером `CODE_COMPILE=PASS` до смоделированной последовательности systemd. Репетиция
прошла целиком: `ARCHIVE=PASS`, `CODE_COMPILE=PASS`, `SYSTEMD_SEQUENCE=PASS (simulated)`,
`UPDATE=PASS` (636 файлов, 10 unit-файлов, 1.0.9), `ROLLBACK=PASS` (`DB=OK`, прежний
комплект 1.0.8 сохранён, новый 1.0.9 убран); изменённые unit-файлы —
`xgw-core-recover@.service`, `xgw-core.service`, `xgw-net.service`, `xgw.service`.
`TARGET` 1/1, `REGRESSION` 113/113 без пропусков; гость выключен штатно за 2 мин 28 с;
рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
