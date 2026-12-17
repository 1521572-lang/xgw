# ThinkCentre · P1 · Чтения перед рабочим окном для принятого архива

Проверка чтениями принятого Linux-архива `394c328c…` (ревизия `23c5b49d`) относительно
рабочей базы `1914cda3`, зарегистрированных unit-файлов, каталога zapret2 1.0.9 и свежего
снимка шлюза. Новый помощник `release_archive_window_readiness` только читает систему и
возвращает один JSON; в одноразовой VM подтверждены его три сценария (`TARGET` 3/3) и
прежние проверки чтения (`REGRESSION` 83/83). На рабочем ThinkCentre чтение выполнено
обычным пользователем: `blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]`, установленное дерево —
`BASELINE` (631 файл, 4 отличающихся unit-файла с прежней классификацией), цель 1.0.9 —
`ABSENT`, снимок свежий `DEGRADED` (`ready=false`). Установочное окно не открывалось и не
применялось. `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `REGRESSION`, `READINESS`, `SHUTDOWN` —
**PASS**; рабочий шлюз не менялся — **`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-accepted-window-readiness-2026-12-17-765744f1` |
| SHA ТЗ (коммит публикации карточки) | `fbd8e8136433339ce7710ae5b60f663414a383aa` |
| Предыдущий отчёт очереди | `b1bf3233df1b7af567fb1486e6ef80b318253464` — `2026-12-17T1545Z_p1-release-panel-system-r2.md`, входит в ТЗ |
| Поставляемая ревизия | `23c5b49d3fc776ce72a826dabeb0e0a1fb8dc733` |
| Кандидат с помощником | `765744f1123b97aec7d426576b3a14d8f5c827e5` |
| Родитель и предок бандла | `9c45bba79006d2867d78083201369022695d7fc6` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/release-accepted-window-readiness-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `0e8bbca0a3597c1ce93472bfe983deca7914a7c8e43431b4b6e29302f875910e` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `a9e42c4aead3eef2b36cacecef5dbc9d7d176e3412f22217c80526779f3fb33f` — сверен на хосте и в госте |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` — рабочая база `1914cda32d140b71616a1557dafd83abffc46d3e`; сверен на хосте и в госте |
| SHA-256 списка изменённых путей | `a98adf18768a5a883e69d1e7fa290f16fbad7152e052b8d47df47f196d519700` — 2 файла: `docs/helpers/release_archive_window_readiness.py`, `tests/test_release_archive_window_readiness.py` |
| SHA-256 Linux-архива | `394c328c0261c0c50a125754241e440de7291d7a36bb41017a6222522b315439` — `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`; сверен (`ARCHIVE=PASS`) на хосте |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; `qemu-img` 8.2.2; `boot_id` `7c88bc80-c089-40d2-88b4-da86dd83c7e0` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}` и `baseline^{commit}` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 файла; `git diff --exit-code 23c5b49d → 765744f1` по `packaging`, `src`, `vpn_ui`, `third_party`, `pyproject.toml`, `config.example.toml` — отличий нет; SHA-256 `candidate.tar`, `baseline.tar`, Linux-архива и `sources.sha256` сверены |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — 0 ошибок, 0,56 % allocated |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; гость без сетевого адаптера (единственный интерфейс — `lo`) |
| `TARGET` | **PASS** | 3 passed, 0 failed, 0 errors, 0 skipped за 5,02 с: `test_release_window_observations_are_read_only` для `HEALTHY`/`DEGRADED`/`MISSING` — `blocked_by` `[]`, `["XGW_GATEWAY_NOT_HEALTHY"]`, `["BASELINE_FILES_NOT_MATCHED","RELEASE_BUNDLE_BLOCKED","REGISTERED_UNITS_INCOMPLETE","XGW_SNAPSHOT_UNREADABLE"]`; приватное имя сервера не попало в JSON, файлы на диске не изменились |
| `REGRESSION` | **PASS** | 83 passed, 0 failed, 0 errors, **0 skipped** за 40,57 с: `test_install_code_readiness` 7, `test_install_code_runtime` 49, `test_zapret2_bundle` 27 |
| `READINESS` | **PASS (чтение, RC=0)** | один JSON помощника на рабочем ThinkCentre: `blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]`; установленное дерево `BASELINE`, `changed=88`, `expected=631`, `matched_baseline=631`, `matched_candidate=548`, `missing=0`, `extra=0`, `drift=0`; 4 отличающихся unit-файла; `release_bundle={"source":"VALID","target":"ABSENT","version":"1.0.9"}`; снимок свежий `DEGRADED` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU завершился с кодом 0; `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` (16:03:56Z) до `reboot: Power down` около 5,6 с; от запуска QEMU до выхода около 1 мин 32 с |
| `APPLY` | **`SKIPPED`** | установочное окно не открывалось; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## TARGET и REGRESSION

Кандидат `765744f1` добавляет `docs/helpers/release_archive_window_readiness.py` и
`tests/test_release_archive_window_readiness.py` (2 файла). Помощник проверяет SHA-256
принятого архива и распаковывает его во временный каталог, затем одним JSON возвращает:

- `installed` — состояние установленного кода относительно базы и архива;
- `registered_units` — 10 управляемых unit-файлов, отсутствующие, отличающиеся и их
  происхождение (`matches_baseline` / `differs_from_both` / `baseline_unavailable` /
  `installed_unreadable`);
- `release_bundle` — версию, источник и цель встроенного zapret2;
- `snapshot` — последний снимок готовности с агрегатами участников, запасов и ротации;
- `blocked_by` — причины блокировки: `BASELINE_FILES_NOT_MATCHED` (если состояние не
  `BASELINE`), `RELEASE_BUNDLE_BLOCKED` (источник не `VALID` или цель не `ABSENT`/`MATCH`),
  `REGISTERED_UNITS_INCOMPLETE` (пропуски или нечитаемые установленные unit-файлы) и причины
  снимка (например `XGW_GATEWAY_NOT_HEALTHY`).

`TARGET` 3/3: здоровый снимок при совпадающих файлах не блокирует; `DEGRADED` блокирует
только по `XGW_GATEWAY_NOT_HEALTHY`; отсутствующий снимок и расхождения дают все четыре
причины; JSON не содержит приватных имён, а файлы на диске до и после чтения совпадают.
`REGRESSION` 83/83 без пропусков подтверждает прежние контракты чтения готовности, runtime и
zapret2-комплекта.

## Чтения рабочего ThinkCentre (`READINESS`)

Чтение выполнено обычным пользователем из закрытого временного каталога; помощник не пишет
в рабочую систему и не применяет окно. `ARCHIVE=PASS SHA256=394c328c…` — принятый архив
сверен и распакован во временный каталог для сравнения.

- **`blocked_by`:** `["XGW_GATEWAY_NOT_HEALTHY"]`. Остальные технические проверки не
  заблокированы: установленное дерево `BASELINE`, архив `source=VALID`, цель
  `target=ABSENT` (допустимо), отсутствующих или нечитаемых unit-файлов нет.
- **Установленное дерево (`installed`):** `state=BASELINE`, `expected=631`, `changed=88`,
  `matched_baseline=631`, `matched_candidate=548`, `missing=0`, `extra=0`, `drift=0`,
  `code_only=false`. Рабочая система соответствует базе `1914cda3`; новый архив в неё не
  устанавливался.
- **Каталог zapret2 1.0.9 (`release_bundle`):** `{"version":"1.0.9","source":"VALID","target":"ABSENT"}`
  — установленного комплекта 1.0.9 в рабочей системе пока нет; архив содержит валидный
  комплект, установленная версия — прежняя.
- **`registered_units`:** `expected=10`, `matched=6`, `missing=[]`, `modified` — четыре файла:
  `xgw-core-recover@.service`, `xgw-core.service`, `xgw-net.service`, `xgw.service`.
  Происхождение: `matches_baseline=["xgw-core.service"]`,
  `differs_from_both=["xgw-core-recover@.service","xgw-net.service","xgw.service"]`,
  `baseline_unavailable=[]`, `installed_unreadable=[]`. Состав и классификация **совпали с
  предыдущим чтением**: те же четыре файла отличаются, `xgw-core.service` совпадает с прежним
  пакетом, три файла — более старые версии шаблонов; новых расхождений нет. Содержимое
  unit-файлов в отчёт не публикуется.
- **Последний снимок готовности (`snapshot`):** `state=DEGRADED`, `ready=false`, причина
  `XGW_GATEWAY_NOT_HEALTHY`, `snapshot_time_state=fresh` (возраст 15,7 с),
  `replacement_unavailable_reported=false`; участники 2 alive / 3 dead / 0 unmeasured;
  запасные 43/74 (`last_scan_ok_or_slow`); ротация: `assembly_state=ready`,
  `assembly_outcome=null`, `decision=null`, `eligible_paths=31`, `eligible_spares=41`,
  `other_eligible_paths=31`, `last_rotation_age_s=null`, возраст трёх мёртвых участников
  известен (56227,1 с), `watchdog_phase=checks` (промежуточная фаза на момент чтения).
  Снимок свежий, но `HEALTHY` не подтверждён, поэтому рабочее окно по-прежнему требует
  свежего `HEALTHY` и отдельного согласования владельцем.

Сопоставление с предыдущим чтением: `blocked_by` содержит только `XGW_GATEWAY_NOT_HEALTHY`
(раньше также не было технических блокировок, кроме состояния шлюза); отличие данных
`installed` (`changed=88`, `matched_candidate=548`) связано с новым принятым архивом и
доведёнными до него файлами, а не с изменениями рабочего шлюза — контрольные суммы его
конфигурационных файлов и состояние служб не менялись.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера
(единственный интерфейс — `lo`), x86_64, с последовательным журналом с начала загрузки;
QEMU ожидался тем же Bash, который его запустил. Входы (`candidate.tar`, `baseline.tar`,
`sources.sha256`) переданы на диске только для чтения; SHA-256 сверены до и после прогона
(`FINAL_INPUT_SHA_RC=0`). После проверок отправлен один `sudo -n systemctl poweroff` (код 0):
`POWEROFF_REQUEST` в 16:03:56Z, `reboot: Power down` примерно через 5,6 с; QEMU завершился с
кодом 0, `qemu-img check` — без ошибок (0 ошибок, 0,56 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0. Логи, JUnit (`TARGET.xml`,
`REGRESSION.xml`), `PACKAGES.log`, `READINESS.json`/`READINESS.log` и журнал консоли
сохранены локально.

Рабочий шлюз в проверке не менялся: контрольные суммы его конфигурационных файлов и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали до и после; таймеры, очереди, unit-файлы и файлы шлюза не
изменялись. Одноразовая копия, `seed.iso`, обменный диск, распакованный кандидат, архивные
входы и временные каталоги удалены; установочное окно не открывалось. Для рабочего шлюза —
**`APPLY=SKIPPED`**.

## Вывод

Помощник `release_archive_window_readiness` добавляет единое JSON-чтение перед рабочим
окном: сверяет принятый архив, установленное дерево с базой, зарегистрированные unit-файлы,
каталог zapret2 и свежий снимок шлюза; `TARGET` 3/3 и `REGRESSION` 83/83 без пропусков.
На рабочем ThinkCentre чтение прошло: `blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]`, дерево
`BASELINE` (631 файл, `changed=88`, `matched_candidate=548`), цель 1.0.9 `source=VALID` /
`target=ABSENT`, 4 отличающихся unit-файла с прежней классификацией (совпали с предыдущим
чтением), снимок свежий `DEGRADED` (`ready=false`, 2 alive / 3 dead, запасные 43/74,
`eligible_paths=31`, `eligible_spares=41`). Гость выключен штатно (`SHUTDOWN=PASS`), рабочий
шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
