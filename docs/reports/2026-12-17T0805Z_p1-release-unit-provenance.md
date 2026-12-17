# ThinkCentre · P1 · Происхождение отличий unit-файлов перед обновлением

Проверка происхождения четырёх отличающихся unit-файлов шлюза до установочного окна:
новый помощник `install_code_readiness.py --release-bundle` дополнительно сравнивает
установленные unit-файлы с прежним пакетом (`matches_baseline`) и с новым архивом
(`differs_from_both`). В одноразовой VM подтверждены `TARGET` (1/1) и `REGRESSION` (78/78),
выполнен временный префикс с синтетическими локальными настройками (`PREFIX=PASS`); на
рабочем шлюзе — только чтения: манифест с происхождением unit-файлов, проверка systemd-
фрагментов/drop-in и свежий снимок готовности. Установочное окно не открывалось. Итог —
**`PASS`**: `PIN=PASS`, `IMAGE=PASS`, `PACKAGES=PASS`, `TARGET` 1/1, `REGRESSION` 78/78
(0 пропусков), `PREFIX=PASS`, `HOST_FILES` RC=0 (`state=BASELINE`, `target=ABSENT`,
1 совпадение с базой и 3 отличия от обоих шаблонов), `HOST_SYSTEMD` RC=0
(5/5, drop-in отсутствуют), `HOST_SNAPSHOT` RC=1 (`state=DEGRADED`, `ready=false`,
`XGW_GATEWAY_NOT_HEALTHY`, как и в предыдущем чтении); гость завершён штатно
(`SHUTDOWN=PASS`); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-unit-provenance-2026-12-17-ed1a014c` |
| SHA ТЗ (коммит публикации карточки) | `94e6b20fdc683e08fde8a874470f062d9ca603c7` |
| Предыдущий отчёт очереди | `e383a2a04a0391b8646ebd1495e389d9772dab05` — `2026-12-17T0745Z_p1-release-archive-preflight.md`, входит в ТЗ |
| Кандидат с помощником | `ed1a014c106931b16b66228db00d30bdb2795de0` |
| Родитель и предок бандла | `ffcabd7cc8c78a1f28c117168ef913a58ae22d7f` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/release-unit-provenance-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `a881e6c683a22c978ddbd00283ab68a9eae423a8c2a2fc7e007a2e68d326f237` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `d9e373b2495b953de69428e7f6cc26314a87e48a1ae8d8309a77d7f3e047fd33` — сверен на хосте и в госте |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` — базовая ревизия `1914cda32d140b71616a1557dafd83abffc46d3e`; сверен на хосте и в госте |
| SHA-256 release.tar.gz | `f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c` — исходный коммит архива `5709e26133742f4f1f1cc59b257eb0d1c7e2f38e`; сверен на хосте и в госте |
| SHA-256 списка изменённых путей | `8db04cf46151cadc1c48cb70b2e1617f3f0e2e04fcdd3b54ea7c88b026557eb3` — ровно 2 файла: `docs/helpers/install_code_readiness.py`, `tests/test_install_code_readiness.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; `qemu-img` 8.2.2; `boot_id` `4e101ac2-ef44-46fb-bb64-883eb59b79fe` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}` и `baseline^{commit}` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей, ровно 2 ожидаемых файла; SHA-256 `candidate.tar`, `baseline.tar`, `release.tar.gz` и `sources.sha256` сверены на хосте и в госте (до и после прогона) |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` одноразовой копии — 0 ошибок, 0,97 % allocated |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; гость без сетевого адаптера (единственный интерфейс — `lo`) |
| `TARGET` | **PASS** | 1 passed, 0 failed, 0 errors, 0 skipped (6 deselected) за 2,75 с: `test_registered_unit_differences_compare_both_package_versions`; JUnit: 1 тест, 0 ошибок |
| `REGRESSION` | **PASS** | 78 passed, 0 failed, 0 errors, 0 skipped за 41,97 с: `test_zapret2_bundle` 27, `test_install_code_readiness` 7, `test_install_code_runtime` 44 |
| `PREFIX` | **PASS** | временный префикс с синтетическими локальными настройками в двух unit-файлах: `MANIFEST=MATCH FILES=631`; `state=BASELINE`, `changed=86`, `expected=631`, `matched_baseline=631`, `matched_candidate=550`, `missing=0`, `extra=0`, `drift=0`; `registered_units`: expected 10, matched 6, `missing=[]`, `modified` = 4 unit-файла; `differences.matches_baseline=["xgw-core-recover@.service","xgw-core.service"]`, `differences.differs_from_both=["xgw-net.service","xgw.service"]`, `baseline_unavailable=[]`, `installed_unreadable=[]`; `release_bundle={"version":"1.0.9","source":"VALID","target":"ABSENT"}`; байты всех unit-файлов после проверки не изменились |
| `HOST_FILES` | **PASS (чтение)** | RC=0 на рабочем шлюзе: `state=BASELINE`, `changed=86`, `expected=631`, `matched_baseline=631`, `matched_candidate=550`, `missing=0`, `extra=0`, `drift=0`, `code_only=false`; `registered_units`: expected 10, matched 6, `missing=[]`, **`modified=["xgw-core-recover@.service","xgw-core.service","xgw-net.service","xgw.service"]`**; происхождение: **`matches_baseline=["xgw-core.service"]`**, **`differs_from_both=["xgw-core-recover@.service","xgw-net.service","xgw.service"]`**, `baseline_unavailable=[]`, `installed_unreadable=[]`; `release_bundle={"version":"1.0.9","source":"VALID","target":"ABSENT"}` |
| `HOST_SYSTEMD` | **PASS (чтение)** | 5/5 запросов `systemctl show` вернули RC=0: `xgw-core-recover@xray.service`, `xgw-core-recover@sing-box.service`, `xgw-core.service`, `xgw-net.service`, `xgw.service`; у всех зарегистрирован штатный фрагмент, **`DropInPaths` пуст**, `NeedDaemonReload=no` |
| `HOST_SNAPSHOT` | **DEGRADED (чтение выполнено)** | RC=1 (снимок не готов): `state=DEGRADED`, `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `snapshot_time_state=fresh` (возраст 7,2 с), `replacement_unavailable_reported=false`; агрегаты: участники 2 alive / 3 dead / 0 unmeasured, сканирование запасных 47/74, ротация `assembly_state=idle`, `decision=null`, `eligible_paths=33`, `eligible_spares=41`, `watchdog_phase=complete`; совпадает с предыдущим чтением |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU завершился с кодом 0; `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от `POWEROFF_REQUEST` (07:57:40Z) до `reboot: Power down` — около 6,7 с; от запуска QEMU до выхода — около 2 мин 51 с |
| `APPLY` | **`SKIPPED`** | установочное окно не открывалось; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая недоступная зависимость или отказ для чтений отсутствуют.
`HOST_SNAPSHOT` вернул код 1 не из-за ошибки чтения, а из-за `ready=false`/`DEGRADED`
(`XGW_GATEWAY_NOT_HEALTHY`) — это состояние шлюза, а не сбой помощника.
`FINAL_INPUT_SHA_RC=0` — входы после прогона не изменились.

## TARGET и REGRESSION

Кандидат меняет только `docs/helpers/install_code_readiness.py` и
`tests/test_install_code_readiness.py` (2 файла). `registered_units()` получил параметр
`baseline`; при включённом `--release-bundle` для каждого отличающегося unit-файла
вычисляется происхождение: совпадение с прежним пакетом (`matches_baseline`), отличие от
обоих шаблонов (`differs_from_both`), недоступность старого шаблона
(`baseline_unavailable`) или нечитаемость установленного файла (`installed_unreadable`).
Без `--release-bundle` и при `baseline=None` прежнее поведение сохраняется.

- `TARGET`: `test_registered_unit_differences_compare_both_package_versions` — 1 passed,
  6 deselected за 2,75 с; покрыты `matches_baseline`, `differs_from_both`,
  `baseline_unavailable` и `installed_unreadable`.
- `REGRESSION`: 78 passed за 41,97 с, пропусков нет.
  `test_zapret2_bundle.py` 27, `test_install_code_readiness.py` 7,
  `test_install_code_runtime.py` 44 (`collected 78 items`).

## Временный префикс с локальными настройками

В госте без сетевого адаптера (только `lo`) создан временный префикс: в
`etc/systemd/system` скопированы unit-файлы из базовой ревизии, поверх двух из них
(`xgw-net.service` и `xgw.service`) добавлена синтетическая локальная секция `[Service]`;
`stage(baseline, prefix)` установил базовую раскладку (`MANIFEST=MATCH FILES=631`).
Проверка с `--release-bundle` дала `state=BASELINE`, `release_bundle` 1.0.9 `VALID`/`ABSENT`,
10 ожидаемых unit-файлов, 6 совпавших и 4 отличающихся. Происхождение: два файла совпали с
прежним пакетом (`xgw-core-recover@.service`, `xgw-core.service` — их изменил релиз), два
отличаются и от прежнего, и от нового шаблона (`xgw-net.service`, `xgw.service` — из-за
синтетических локальных настроек). Байты всех unit-файлов до и после вызова помощника
совпали. `PREFIX RC=0`, повторная сверка входов — `FINAL_INPUT_SHA_RC=0`.

## Чтения рабочего шлюза

Выполнены только чтения из закрытого временного каталога обычным пользователем; полные
unit-файлы, значения директив и локальные пути в отчёт не выносятся.

- **Манифест и происхождение (`HOST_FILES`, RC=0):** раскладка соответствует базовой
  ревизии: `state=BASELINE`, `changed=86`, `expected=631`, `matched_baseline=631`,
  `matched_candidate=550`, `missing=0`, `extra=0`, `drift=0`. Цель встроенного zapret2
  1.0.9 — `ABSENT` (`source=VALID`). Из 10 управляемых unit-файлов 6 совпали, отсутствующих
  нет, отличаются 4: `xgw-core-recover@.service`, `xgw-core.service`, `xgw-net.service`,
  `xgw.service`.
- **Происхождение отличий и что сохранять:** `xgw-core.service` совпадает с прежним
  пакетом (кандидат меняет в нём только значение `ReadWritePaths`); `xgw-core-recover@.service`,
  `xgw-net.service` и `xgw.service` отличаются от обоих шаблонов. Локальное сравнение
  директив показало, что **директив, отсутствующих в шаблонах, в установленных файлах нет** —
  это более старые версии unit-файлов, а не локальные правки. Отличия затрагивают только
  секцию `[Service]`:
  - `xgw-core.service`: кандидат расширяет `ReadWritePaths`; локальных настроек для
    сохранения нет;
  - `xgw-core-recover@.service`: в установленном файле отсутствуют директивы `UMask`,
    `CapabilityBoundingSet`, `PrivateNetwork`, присутствующие в обоих шаблонах; значение
    `ReadWritePaths` отличается от кандидата; локальных уникальных директив нет;
  - `xgw-net.service`: директивы совпадают с шаблонами, отличаются только комментарии;
    сохранять нечего;
  - `xgw.service`: в установленном файле отсутствуют директивы `UMask`, `SystemCallFilter`,
    `SystemCallErrorNumber`, `MemoryDenyWriteExecute`, присутствующие в обоих шаблонах;
    локальных уникальных директив нет.
  Вывод: **локальных настроек, которые нужно сохранить при подготовке рабочего окна, не
  обнаружено**; три устаревших unit-файла в окне следует заменить кандидатными, чтобы
  получить актуальные ограничения и расширенный `ReadWritePaths`.
- **Systemd-фрагменты и drop-in (`HOST_SYSTEMD`, RC=0):** для четырёх отличающихся файлов
  (пять юнитов, включая оба экземпляра `xgw-core-recover@`) все запросы вернули RC=0:
  фрагменты зарегистрированы штатно, `DropInPaths` пуст, `NeedDaemonReload=no`. Drop-in
  файлов нет ни у одного из проверенных юнитов.
- **Снимок готовности (`HOST_SNAPSHOT`, RC=1):** `state=DEGRADED`, `ready=false`, причина
  `XGW_GATEWAY_NOT_HEALTHY`, снимок свежий (`fresh`, 7,2 с), `replacement_unavailable_reported=false`;
  агрегаты: участники 2 alive / 3 dead / 0 unmeasured, запасные 47/74, ротация `idle`
  (`eligible_paths=33`, `eligible_spares=41`, `watchdog_phase=complete`). Состояние
  совпадает с предыдущим чтением (`DEGRADED`, `ready=false`, `XGW_GATEWAY_NOT_HEALTHY`);
  для установочного окна требуется `ready=true` (`HEALTHY`), окно остаётся отдельной
  задачей после согласования владельцем.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера
(единственный интерфейс — `lo`), x86_64, с последовательным журналом с начала загрузки;
QEMU ожидался тем же Bash, который его запустил. `candidate.tar`, `baseline.tar`,
`release.tar.gz` и `sources.sha256` переданы на отдельном диске только для чтения; после
прогона их SHA-256 сверены повторно; входы не изменялись. Сеть в госте не использовалась.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в
07:57:40Z, `reboot: Power down` примерно через 6,7 с, QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 0,97 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0. Логи, JUnit
(`TARGET.xml`, `REGRESSION.xml`), `PREFIX.log`, `PACKAGES.log`, `versions.txt`, а также
`HOST-FILES.json`, `HOST-SNAPSHOT.json` (агрегаты) сохранены локально; полные сравнения
unit-файлов оставлены в закрытых локальных артефактах.

Рабочий шлюз в проверке не менялся: контрольные суммы его конфигурационных файлов и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, `MainPID` прежние,
`NRestarts=0`) совпали до и после; таймеры, очереди, unit-файлы и файлы шлюза не
изменялись. Одноразовая копия, `seed.iso`, обменный диск, распакованные кандидат/база и
временные каталоги удалены. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `ed1a014c` добавляет в проверку готовности сравнение отличающихся unit-файлов с
прежним пакетом и классификацию происхождения; `TARGET` 1/1 и `REGRESSION` 78/78 без
пропусков. В временном префиксе подтверждено различение `matches_baseline` и
`differs_from_both` при неизменных байтах unit-файлов (`PREFIX=PASS`). На рабочем шлюзе
чтения показали: `xgw-core.service` совпадает с прежним пакетом, а
`xgw-core-recover@.service`, `xgw-net.service`, `xgw.service` — более старые версии
шаблонов; локальных уникальных директив и drop-in нет, сохранять при подготовке окна
нечего. Цель 1.0.9 — `ABSENT`; свежий снимок — `DEGRADED` (`ready=false`,
`XGW_GATEWAY_NOT_HEALTHY`), готовность для установочного окна не подтверждена. Гость
завершён штатно (`SHUTDOWN=PASS`); рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог
проверки — **`PASS`**.
