# ThinkCentre · P1 · Сверка принятой пары Xray перед рабочим окном

Кандидат `89cece96` привязывает проверки окна и применения к независимой сумме
манифеста пары (`--pair-sha256`): сумма передаётся в `--verify-rehearsal`,
`--validate-rehearsal`, `--verify-window-result` и `--apply-window`. В одноразовой Noble VM
без сети проверены контракты и нативный сценарий: **`TARGET` 7/7** (10,86 с),
**`RUNTIME` 6/6** (30,29 с) — сценарий `pair_changed` отклонён до записи рабочих файлов
стенда, исходный процесс и исходный конфиг сохранены, метрики остались на TCP; в штатном
сценарии метрики перешли TCP → Unix после применения, а после отката вернулись на TCP с
подтверждением, исходный конфиг восстановлен. Однако **`PROJECTION` не пройден**:
**77 passed, 1 failed, 1 deselected** (4,55 с, RC=1) — `test_verify_window_result_detects_config_replaced_during_read`
падает с `TypeError`: его монки-патч `change_config(pair)` не принимает новый
keyword-аргумент `manifest_sha256`, который `verify_window_result` теперь передаёт в
`_read_rehearsal`. Первая незавершённая фаза — `PROJECTION`; ожидаемые 78/78 не
достигнуты. На рабочем шлюзе сохранённая пара от 00:57 UTC прошла проверку свежести:
`HOST_VERIFY RC=0`, `state=verified`, `reconcile.state=staged`, без
`BASELINE_CHANGED`/`CANDIDATE_CHANGED`/`INPUTS_CHANGED`; шлюз только читался —
**`APPLY=SKIPPED`**. `PIN`, `IMAGE`, `TARGET`, `RUNTIME`, `HOST_VERIFY`, `SHUTDOWN` —
**PASS**; `PROJECTION` — **FAIL**. Итог — **`FAIL`** (блокер: устаревший монки-патч в
`tests/test_xray_restart_sections.py`, ожидаемый контракт 78/78 не выполнен).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-window-pair-pin-2026-12-18-89cece96` |
| SHA ТЗ (коммит публикации карточки) | `5493dab377a0ebb0d884a45da13e59d39799c224` |
| Предыдущий отчёт очереди (SHA отчёта 00:57 UTC) | `a5257a3dc139b783a1966444ab16584bf64063d8` — `2026-12-18T0057Z_p1-xray-current-pair-validation.md` |
| Кандидат | `89cece96765b7b4f792133a36b4c420b18cfb932` |
| Родитель и предок бандла | `cbb49178f93f041ce4ec0c63d72e017fd6902e45` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/xray-window-pair-pin-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `c9ee47041809e550c2b2b086714c08ae5f8cea5aa291bbebd592cae29f1598c3` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `f79e8a5c8610f797d6d888f367e0d40b5ca8b604c43f955b380c318fe3537db0` — сверен на хосте и в госте; изменены 3 файла: `docs/helpers/xray_restart_sections.py`, `tests/test_api_integration.py`, `tests/test_xray_restart_sections.py` (`ffeef16a0d58c55a3d9627df2f48d6e626238dd6a6a41c1796e12bcdb1e64fbc`) |
| Сверка списка изменённых путей | закреплённый SHA-256 `ffeef16a…` совпал с фактическим списком из 3 файлов; во встроенном `expected=` карточки перечислены только 2 файла (без `tests/test_api_integration.py`); авторитетным принят закреплённый SHA-256, расхождение зафиксировано |
| Xray для VM | `26.11.9`, amd64; SHA-256 `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d`; `geoip.dat` `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4`; `geosite.dat` `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7` — сверены на хосте и в госте |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, systemd `255.4-1ubuntu8.19`; `boot_id` гостя `7f11aa88-8259-46e3-8a19-6d5a0674ba35` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей совпал с закреплённым `ffeef16a…` (3 файла; в `expected=` карточки пропущен `tests/test_api_integration.py` — расхождение зафиксировано в таблице); SHA-256 `candidate.tar` и `candidate.tar.sha256` сверены на хосте и в госте |
| `IMAGE` | **PASS** | `qemu-img check` оверлея — 0 ошибок (0,44 % allocated); гость без сети (`-nic none`, только `lo`), диск исходников с `readonly=on` и смонтирован `ro` (`INPUTS_OPTIONS=ro,relatime`); SHA-256 принятого qcow2 совпал до и после |
| `TARGET` | **PASS** | **7 passed, 72 deselected in 10.86s**, RC=0 (`tests/test_xray_restart_sections.py -k 'validate_rehearsal or window_verification_binds_to_pair'`): привязка `verify_rehearsal`/`verify_window_result` к `--pair-sha256`, отказ `PAIR_MANIFEST_PIN_MISMATCH` при подмене пары и манифеста, прежние проверки `validate_rehearsal` |
| `PROJECTION` | **FAIL** | **1 failed, 77 passed, 1 deselected in 4.55s**, `PROJECTION RC=1` (`tests/test_xray_restart_sections.py -k 'not test_xray_check_accepts'`): `test_verify_window_result_detects_config_replaced_during_read` (строка 812) вызывает `verify_window_result`, а помощник на строке 400 вызывает `_read_rehearsal(pair, manifest_sha256=manifest_sha256)`; монки-патч `change_config(pair)` (строка 805) не принимает keyword `manifest_sha256` → `TypeError`; ожидаемые 78/78 не достигнуты |
| `RUNTIME` | **PASS** | **6 passed in 30.29s**, RC=0 (`tests/test_api_integration.py::test_xray_metrics_migration_restart_and_rollback`, 6 параметризованных сценариев: `success`, `input_changed`, `pair_changed`, `rollback_lost`, `baseline_lost`, `candidate_lost`); нативный Xray `26.11.9` из проверенного бинарника и ресурсов; подробности ниже |
| `HOST_VERIFY` | **PASS** | `HOST_VERIFY RC=0`, `APPLY=SKIPPED`; `VERIFY.json`: `state=verified`, `reconcile.state=staged`; проверка свежести прошла: `BASELINE_CHANGED`, `CANDIDATE_CHANGED`, `INPUTS_CHANGED` не возникали, пара от 00:57 UTC остаётся актуальной на момент чтения; манифест пары сверен с отдельно сохранённой при экспорте суммой; `InvocationID`/`MainPID` служб `xgw.service` и `xgw-xray.service` до и после совпали |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~2 мин 19 с, от `POWEROFF_REQUEST` до `reboot: Power down` ~8,6 с |
| `APPLY` | **`SKIPPED`** | на рабочем шлюзе только чтения и приватные временные каталоги; установка, перезапуск, правки рабочих конфигураций/юнитов не выполнялись; окно требует отдельного согласования владельцем |

Первая незавершённая фаза — **`PROJECTION`**; первая причина — несовместимая сигнатура
монки-патча `change_config(pair)` в `tests/test_xray_restart_sections.py:805`, не
принимающего новый keyword-аргумент `manifest_sha256`, который
`verify_window_result` (`docs/helpers/xray_restart_sections.py:400`) передаёт в
`_read_rehearsal`. Это дефект теста, а не провал нативного сценария: `TARGET` 7/7 и
`RUNTIME` 6/6 прошли, `HOST_VERIFY` успешен.

## `RUNTIME`: нативные сценарии окна

- **`pair_changed`:** после проверки трафика пара и её манифест подменяются согласованно
  (переписан `candidate.json` и пересчитан `configs.sha256`), но отдельно закреплённая
  сумма манифеста перестаёт совпадать. `apply_rehearsal` завершается
  `ProjectionError("PAIR_MANIFEST_PIN_MISMATCH")` **до записи рабочих файлов стенда**:
  метрики фиксируются только на исходном TCP-эндпоинте, `service._proc` остаётся исходным
  процессом, рабочий файл Xray-конфига побайтно равен исходному (`original`), `last_good`
  не создаётся. Исходный процесс, файл и рабочие метрики сохранены; подмена отклонена.
- **Штатный сценарий (`success`):** `apply_rehearsal` возвращает режим `restart`; метрики
  переходят с TCP на Unix-сокет (`endpoints = [metrics_port, path.xray_metrics_socket]`);
  `verify_window_result` для кандидата даёт `state=candidate`, `metrics_transport=unix`,
  `metrics=confirmed`. Откат возвращает режим `rollback`, рабочий файл Xray-конфига
  побайтно восстанавливается в исходный (`original`), `verify_window_result` для базы
  даёт `state=baseline`, `metrics_transport=tcp`, `metrics=confirmed`; `assert_runtime`
  подтверждает активный процесс, отсутствие `api_dirty`, `stats`-словарь через метрики и
  прохождение трафика через прокси. Метрики после применения — Unix, после отката — снова
  TCP.
- **Остальные сценарии:** `input_changed` — отказ `BASELINE_CHANGED` до записи, процесс и
  конфиг сохранены; `baseline_lost` — `rejected` / `BASELINE_TRAFFIC_UNCONFIRMED`,
  исходный процесс и конфиг сохранены; `candidate_lost` — откат
  `CANDIDATE_TRAFFIC_UNCONFIRMED`, метрики TCP → Unix → TCP, конфиг восстановлен;
  `rollback_lost` — `failed` / `ROLLBACK_TRAFFIC_UNCONFIRMED`, метрики TCP → Unix → TCP.
  Все 6 сценариев прошли.

## `HOST_VERIFY`: проверка сохранённой пары

Сохранённая локально приватная пара от 00:57 UTC (каталог `0700`, файлы `0600`) и
отдельно записанная при экспорте сумма использованы без изменений; перед проверкой
целостность пары подтверждена по `configs.sha256` и отдельной сумме. Поскольку конфигурация
шлюза доступна только root, а помощник требует приватности каталога относительно
вызывающего, байт-в-байт копия сохранённой пары была помещена в корне-приватный временный
каталог (`0700`/`0600`); совпадение всех трёх файлов с сохранённой парой подтверждено
SHA-256, исходная локальная пара не изменялась. Затем та же команда карточки
`--verify-rehearsal` с `--pair-sha256` выполнена под `sudo -n`:

- `RC=0`; `VERIFY.json`: `{"state": "verified", "reconcile": {"state": "staged", ...}}`;
- проверка свежести: `BASELINE_CHANGED`, `CANDIDATE_CHANGED`, `INPUTS_CHANGED` не
  возникали; пара от 00:57 UTC актуальна на момент чтения, повторный экспорт не требуется;
- `InvocationID`/`MainPID` `xgw.service` и `xgw-xray.service` до и после совпали;
- корне-приватная копия удалена; сама пара, её сумма, пути и исходные конфигурации в
  отчёт не включены. Рабочее окно требует отдельного согласования владельцем.

## Изоляция, сохранность и рабочий шлюз

Гость запущен без сети (`-nic none`, только `lo`), входы — только для чтения; Xray и
ресурсы взяты из проверенных SHA-256 файлов; нативный сценарий использует только
loopback и локальный тестовый сервер. В госте `XGW_XRAY_BIN` и `XRAY_LOCATION_ASSET`
указывали на проверенные файлы; `TARGET` живой systemd не опрашивал, `PROJECTION` упал на
монки-патче теста, `RUNTIME` прошёл все 6 сценариев; `FINAL_INPUT_SHA_RC=0`. На рабочем
шлюзе выполнялись только чтения (копия сохранённой пары в корне-приватный temp,
`systemctl show`, `--verify-rehearsal`); установка, перезапуск и правки конфигурации не
выполнялись. Контрольные суммы конфигурационных файлов и состояние служб `xgw`,
`xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и после.
Временные каталоги, pin-каталог, распакованные исходники, диски, seed и оверлей удалены;
сохранённая локально пара от 00:57 UTC оставлена как локальный артефакт и не публикуется.
Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `89cece96` реализует привязку проверок и применения окна к независимой сумме
манифеста пары: `TARGET` 7/7, нативный `RUNTIME` 6/6 — подмена пары и манифеста
отклоняется `PAIR_MANIFEST_PIN_MISMATCH` до записи рабочих файлов, исходный процесс, файл
и метрики сохранены; штатный сценарий переводит метрики TCP → Unix, откат возвращает
TCP и исходный конфиг. Сохранённая пара от 00:57 UTC прошла проверку свежести
(`HOST_VERIFY RC=0`, `state=verified`, `reconcile.state=staged`). Однако контракт
`PROJECTION` не выполнен: 77 passed, 1 failed — устаревший монки-патч
`change_config(pair)` в `tests/test_xray_restart_sections.py` не принимает новый
`manifest_sha256`, из-за чего `verify_window_result` падает с `TypeError`; ожидаемые 78/78
не достигнуты. Первая незавершённая фаза — `PROJECTION`. Гость выключен штатно,
принятый образ не изменился, рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог —
**`FAIL`** (блокер: сигнатура монки-патча в тесте `PROJECTION`).
