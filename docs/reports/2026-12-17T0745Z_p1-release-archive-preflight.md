# ThinkCentre · P1 · Допуск полного Linux-архива перед рабочим окном

Проверка готовности к установке полного Linux-архива `5709e261` (принятая сборка с GUI):
новый помощник `install_code_readiness.py --release-bundle` сравнивает базовую и
кандидатную раскладки с установленным префиксом, проверяет все управляемые unit-файлы и
статус цели встроенного комплекта zapret2 1.0.9 без записи. В одноразовой VM подтверждены
модульные проверки и временный префикс (старый CLI без флага, `ABSENT`→`MATCH`, сохранность
пути 1.0.8, два отличия unit-файлов); на рабочем шлюзе выполнены только чтения — манифест,
unit-файлы, цель 1.0.9 и свежий снимок готовности. Установочное окно не открывалось. Итог —
**`PASS`**: `TARGET` 4/4, `REGRESSION` 77/77 (0 пропусков), `PREFIX_BEFORE=PASS`,
`PREFIX_AFTER=PASS`, `HOST_FILES` RC=0 (`state=BASELINE`, `target=ABSENT`, 4 отличающихся
unit-файла), `HOST_SNAPSHOT` RC=1 (`state=DEGRADED`, `ready=false`,
`XGW_GATEWAY_NOT_HEALTHY`, как и в предыдущем чтении); гость завершён штатно
(`SHUTDOWN=PASS`); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-archive-preflight-2026-12-17-e621c5f0` |
| SHA ТЗ (коммит публикации карточки) | `ad5a5135baa3e86d332ef93eba390517477fb541` |
| Предыдущий отчёт очереди | `39df437d74adc7d7214484de1c7d6adc4677fbc4` — предок ТЗ (`2026-12-17T0715Z_p1-release-archive-gui.md`) |
| Кандидат с помощником | `e621c5f04f3636902bd4debdf04ac867a28911b5` |
| Родитель и предок бандла | `8c6e22609349252637efe87c3bf67430bf1858cc` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/release-archive-preflight-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `b9b50554be091fa9315a509f01d276d734db012348fe0e611b43c5ea7ff1c66e` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `cd5df9675b70dfd06eb15917ad6e633d165bd796dc75003ad85228204877d535` — сверен в хосте и госте |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` — рабочая базовая ревизия `1914cda32d140b71616a1557dafd83abffc46d3e`; сверен в хосте и госте |
| SHA-256 release.tar.gz | `f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c` — исходный коммит архива `5709e26133742f4f1f1cc59b257eb0d1c7e2f38e`; сверен в хосте и госте |
| SHA-256 списка изменённых путей | `534c841ab2ded232e44a324178f77fd8cc9838f5ae4159f0971e7a194bc2b2c4` — сверен; ровно 2 файла: `docs/helpers/install_code_readiness.py`, `tests/test_zapret2_bundle.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; `qemu-img` 2.12.0; `boot_id` `cce9adc2-e778-4723-beb6-edd271d79959` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` и `baseline^{commit}` существуют, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей, ровно 2 файла (`docs/helpers/install_code_readiness.py`, `tests/test_zapret2_bundle.py`); SHA-256 `candidate.tar`, `baseline.tar`, `release.tar.gz` и `sources.sha256` сверены на хосте и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; baseline: `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; измеримый гость без сетевого адаптера (только `lo`) |
| `TARGET` | **PASS** | 4 passed, 0 failed, 0 errors, 0 skipped (23 deselected) за 4,34 с: `release_bundle_status` для `ABSENT`, `MATCH`, `BLOCKED` без записи и `INVALID`/`NOT_CHECKED` без обращения к цели; JUnit: 4 tests, 0 failures |
| `REGRESSION` | **PASS** | 77 passed, 0 failed, 0 errors, **0 skipped** за 40,19 с: `test_zapret2_bundle` 27, `test_install_code_readiness` 6, `test_install_code_runtime` 44 |
| `PREFIX_BEFORE` | **PASS** | временный префикс: `MANIFEST=MATCH FILES=631`; `state=BASELINE`, `changed=86`, `expected=631`, `matched_baseline=631`, `matched_candidate=550`, `missing=0`, `extra=0`, `drift=0`; `registered_units`: expected 10, matched 8, `missing=[]`, `modified=["xgw-core-recover@.service","xgw-core.service"]`; `release_bundle={"version":"1.0.9","source":"VALID","target":"ABSENT"}`; цели 1.0.9 нет; старый CLI без флага не содержит `release_bundle`/`registered_units` |
| `PREFIX_AFTER` | **PASS** | после `stage(source)` и `zapret2_bundle.install(...)`: `MANIFEST=MATCH FILES=636`; `state=CANDIDATE`, `expected=636`, `matched_candidate=636`, `matched_baseline=550`, `missing=0`, `extra=0`, `drift=0`; `registered_units` совпал с `before` (те же 2 изменённых unit-файла); `release_bundle={"version":"1.0.9","source":"VALID","target":"MATCH"}`; путь `zapret2/1.0.8/nfqws2` сохранён побайтно |
| `HOST_FILES` | **PASS (чтение)** | RC=0 на рабочем шлюзе: `state=BASELINE`, `changed=86`, `expected=631`, `matched_baseline=631`, `matched_candidate=550`, `missing=0`, `extra=0`, `drift=0`, `code_only=false`; `registered_units`: expected 10, matched 6, `missing=[]`, **`modified=["xgw-core-recover@.service","xgw-core.service","xgw-net.service","xgw.service"]`**; `release_bundle={"version":"1.0.9","source":"VALID","target":"ABSENT"}` — каталог 1.0.9 свободен |
| `HOST_SNAPSHOT` | **DEGRADED (чтение выполнено)** | RC=1 (снимок не готов): `state=DEGRADED`, `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `snapshot_time_state=fresh`, `replacement_unavailable_reported=false`; совпадает с предыдущим чтением (`DEGRADED`, `ready=false`, `XGW_GATEWAY_NOT_HEALTHY`); снимок свежий, но готовность не подтверждена |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~4,2 с |
| `APPLY` | **`SKIPPED`** | установочное окно не открывалось; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая недоступная зависимость/первый отказ для чтений отсутствуют.
`HOST_SNAPSHOT` вернул код 1 не из-за ошибки чтения, а из-за `ready=false`/`DEGRADED`
(`XGW_GATEWAY_NOT_HEALTHY`) — это состояние шлюза, а не сбой помощника.
`FINAL_INPUT_SHA_RC=0` — входы после прогона не изменились.

## TARGET: 4/4

Кандидат добавляет `release_bundle_status(candidate, root)` и флаг `--release-bundle`: при нём
дополнительно проверяется цель `opt/xgw/zapret2/1.0.9`, а `--unit` по умолчанию заменяется на
полный список `xgw.install.UNIT_FILES`. Проверка только читает (`check_install_target`,
`validate`) и ничего не устанавливает.

- `test_release_bundle_status_matches_installer_without_writing[ABSENT|MATCH|BLOCKED]`:
  - `ABSENT`: цели 1.0.9 нет; прежний `zapret2/1.0.8/nfqws2` в том же префиксе конфликтом не
    считается; возвращается `{"version":"1.0.9","source":"VALID","target":"ABSENT"}`;
  - `MATCH`: установленная копия 1.0.9 совпадает с манифестом → `target=MATCH`;
  - `BLOCKED`: изменённый `nfqws2` в цели → `target=BLOCKED`;
  - во всех случаях байты файлов префикса до и после совпадают, `target` не создаётся при
    `ABSENT` и остаётся при `MATCH`/`BLOCKED`.
- `test_release_bundle_status_skips_target_for_invalid_source`: повреждённый
  `bundle.json` → `{"version":"1.0.9","source":"INVALID","target":"NOT_CHECKED"}`, при этом
  `check_install_target` не вызывается.

## REGRESSION: 77/77

| Файл | Результат |
| --- | --- |
| `tests/test_zapret2_bundle.py` | 27 passed |
| `tests/test_install_code_readiness.py` | 6 passed |
| `tests/test_install_code_runtime.py` | 44 passed |
| **Итого** | **77 passed, 0 failed, 0 errors, 0 skipped** за 40,19 с |

## Временный префикс в готе

В госте без сетевого адаптера (`lo`) в `$work` распакованы `candidate.tar` и `baseline.tar`,
`prefix` создан как временный; в `prefix/etc/systemd/system` скопированы unit-файлы из
базовой ревизии (`packaging/UNIT_FILES`), в `prefix/opt/xgw/zapret2/1.0.8/nfqws2` положен
маркер прежнего пути. `stage(baseline, prefix)` установил базовую раскладку; старый CLI без
`--release-bundle` вернул `state=BASELINE` без ключей `release_bundle`/`registered_units`.
Новый флаг на базовом префиксе показал ровно два отличия unit-файлов от candidate
(`xgw-core-recover@.service`, `xgw-core.service`), `missing=[]`, цель 1.0.9 — `ABSENT`
(`PREFIX_BEFORE=PASS`). После `stage(source)` и штатного `zapret2_bundle.install(...)` в
`prefix/opt/xgw`: `state=CANDIDATE`, цель 1.0.9 — `MATCH`, `registered_units` не изменился
(те же два отличия), а `zapret2/1.0.8/nfqws2` сохранил исходные байты (`PREFIX_AFTER=PASS`).
`MANIFEST=MATCH FILES=631` до и `636` после.

## Чтения рабочего шлюза

Выполнены только чтения из временного каталога `/var/tmp/xgw-release-preflight-host.*`
обычным пользователем; `sources.sha256` сверен; `HOST_FILES RC=0`, `HOST_SNAPSHOT RC=1`.

- **Манифест и unit-файлы (`HOST_FILES`, RC=0):** раскладка шлюза соответствует базовой
  ревизии (`state=BASELINE`, `changed=86`, `expected=631`, `matched_baseline=631`,
  `matched_candidate=550`, `missing=0`, `extra=0`, `drift=0`). Из 10 управляемых unit-файлов
  совпали 6, отсутствующих нет, отличаются 4: **`xgw-core-recover@.service`**,
  **`xgw-core.service`**, **`xgw-net.service`**, **`xgw.service`**. Цель встроенного
  zapret2 1.0.9 — **`ABSENT`** (каталог версии 1.0.9 свободен; `source=VALID`).
- **Снимок готовности (`HOST_SNAPSHOT`, RC=1):** `state=DEGRADED`, `ready=false`, причина
  `XGW_GATEWAY_NOT_HEALTHY`, `snapshot_time_state=fresh`, `replacement_unavailable_reported=false`.
  Свежий снимок **не подтверждает готовность**; агрегированное состояние осталось `DEGRADED`,
  как и в предыдущем чтении (`DEGRADED`, `ready=false`, `XGW_GATEWAY_NOT_HEALTHY`); для
  будущего окна требуется `ready=true` (`HEALTHY`). Установочное окно остаётся отдельной
  задачей после согласования владельцем.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера
(единственный интерфейс — `lo`), x86_64, с отдельным журналом последовательной консоли с
начала загрузки; QEMU ожидался тем же Bash, который его запустил. `candidate.tar`,
`baseline.tar`, `release.tar.gz` и `sources.sha256` переданы на отдельном диске только для
чтения; после прогона их SHA-256 сверены повторно; входы не изменялись. Сеть в госте не
использовалась; на хосте выполнялись только чтения (манифест/unit/цель/снимок) и снимки
состояния шлюза.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в
07:36:53 UTC, `reboot: Power down` примерно через 4,2 с (метки ядра 203,75 → 207,92 с), QEMU
завершился с кодом 0, `qemu-img check` — без ошибок (0 ошибок, 1,10 % allocated), помощник —
`state=PASS`, `guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и
замечаний ext4 в журнале нет. От запуска QEMU до выключения — около 3 мин 38 с. Логи, JUnit
(`TARGET.xml`, `REGRESSION.xml`), `PREFIX.log`, `PACKAGES.log`, `versions.txt`, а также
`HOST-FILES.json`/`HOST-SNAPSHOT.json` (агрегаты) сохранены локально.

Рабочий шлюз в проверке не участвовал в изменениях и не менялся: контрольные суммы его
конфигурационных файлов совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались
`active`, перезапусков нет; таймеры, очереди, unit-файлы и файлы шлюза не изменялись.
Для рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменный диск и
временные каталоги удалены; логи, JUnit и агрегаты чтений сохранены локально.

## Вывод

Кандидат `e621c5f0` добавляет в проверку готовности `--release-bundle`: без записи сверяет
цель встроенного zapret2 (`VALID`/`INVALID`, `ABSENT`/`MATCH`/`BLOCKED`) и все 10 управляемых
unit-файлов; `TARGET` 4/4 (цель `ABSENT`/`MATCH`/`BLOCKED` без изменения байтов, `INVALID` без
обращения к цели), `REGRESSION` 77/77 без пропусков. В временном префиксе подтверждены
`PREFIX_BEFORE=PASS` (два отличия unit-файлов, цель 1.0.9 `ABSENT`) и `PREFIX_AFTER=PASS`
(после установки — `CANDIDATE`, цель `MATCH`, путь 1.0.8 сохранён). На рабочем шлюзе чтения
показали `state=BASELINE`, 4 отличающихся unit-файла (`xgw-core-recover@.service`,
`xgw-core.service`, `xgw-net.service`, `xgw.service`), цель 1.0.9 `ABSENT` и свежий снимок
`DEGRADED` (`ready=false`, `XGW_GATEWAY_NOT_HEALTHY`) — без изменений относительно предыдущего
чтения; готовность для установочного окна не подтверждена. Гость завершён штатно
(`SHUTDOWN=PASS`); рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог приёмки — **`PASS`**.
