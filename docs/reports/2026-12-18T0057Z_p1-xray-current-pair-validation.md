# ThinkCentre · P1 · Нативная проверка текущей пары конфигураций Xray

Текущая пара конфигураций экспортирована на рабочем ThinkCentre из закреплённого
кандидата, сверена с рабочим файлом и повторно проверена помощником; затем обе
конфигурации прогнаны нативной командой Xray `26.11.9` в изолированной Noble VM без
сети. Экспорт и свежая проверка прошли (`HOST_EXPORT=PASS VERIFY_FRESH=PASS
BASELINE_BYTES=MATCH`; `state=staged`, затем `state=verified`, `reconcile.state=staged`).
Контракты: `TARGET` **5/5** (5,22 с, 72 deselected), `PROJECTION` **76/76** (4,91 с,
1 deselected). Нативная проверка обеих конфигураций: **`state=verified`**,
**`configs.baseline=accepted`**, **`configs.candidate=accepted`**; файловый возврат
`baseline → candidate → baseline` через `config.next`/`mv -T` с побайтными `cmp` и
повторной сверкой манифеста — **`FILE_ROLLBACK=PASS`**. Публичное ядро и ресурсы:
Xray `26.11.9` amd64 (`e87bce58…`), `geoip.dat` (`283119b5…`), `geosite.dat`
(`daaae976…`) — SHA-256 сверены в госте. Содержимое пары, её сумма и сырые конфигурации
на GitHub не публикуются и сохранены локально в закрытом каталоге. На рабочем шлюзе
только чтения и приватные временные каталоги — **`APPLY=SKIPPED`**. `PIN`, `IMAGE`,
`TARGET`, `PROJECTION`, `HOST_EXPORT`, `VERIFY_FRESH`, `PAIR_VALIDATION` (обе
конфигурации), `FILE_ROLLBACK`, `SHUTDOWN` — **PASS**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-current-pair-validation-2026-12-18-04f66acf` |
| SHA ТЗ (коммит публикации карточки) | `6b90afb1fa5c956d6680b4453035c6ad99665771` |
| Предыдущий отчёт очереди (SHA отчёта 00:37 UTC) | `ec07773056b018620e36d49f6fd186959a5d8b24` — `2026-12-18T0037Z_p1-rotation-current-projection.md` |
| Кандидат | `04f66acf2e980d9147de437a44f950f863a1fa2b` |
| Родитель и предок бандла | `ef7c8706e45fe9754238d22408ffbe1732c9d4d8` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/xray-current-pair-validation-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `8fc4698edbfcb7a1b7a1645b5d32c70931bdba51cc89013880a3d5c8f69938f9` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `de518a24f18f26411f8cebdd5c0f1633b99851df0a155c13190915b0184cace9` — изменены 2 файла: `docs/helpers/xray_restart_sections.py`, `tests/test_xray_restart_sections.py` (`307a531f851a63aa7cc38c05d7a5130cd294ee2e443e8e5afb84a04651feda5d`); сверен на хосте и в госте |
| Публичное ядро | Xray `26.11.9` amd64; SHA-256 бинарника `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d`; архив `Xray-linux-64.zip` SHA-256 `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` — сверен на хосте и в госте |
| Ресурсы Xray | `geoip.dat` SHA-256 `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4`; `geosite.dat` SHA-256 `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7` — сверены на хосте и в госте |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, systemd `255.4-1ubuntu8.19`; `boot_id` гостя `619ed836-8a58-4fd4-b496-7c2905d6e821` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}` существует, SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла `docs/helpers/xray_restart_sections.py` и `tests/test_xray_restart_sections.py`; SHA-256 `candidate.tar` и `candidate.tar.sha256` сверены на хосте и в госте; SHA-256 принятого qcow2 совпал; создан одноразовый оверлей |
| `IMAGE` | **PASS** | `qemu-img check` оверлея — 0 ошибок (0,43 % allocated); гость без сети (`-nic none`, только `lo`); диск исходников и диск пары подключены с `readonly=on` и смонтированы `ro`; SHA-256 принятого qcow2 совпал до и после |
| `TARGET` | **PASS** | **5 passed, 72 deselected in 5.22s**, RC=0: `tests/test_xray_restart_sections.py -k validate_rehearsal` |
| `PROJECTION` | **PASS** | **76 passed, 1 deselected in 4.91s**, RC=0: `tests/test_xray_restart_sections.py -k 'not test_xray_check_accepts'` (собрано 77, исключён 1 прежний нативный тест) |
| `HOST_EXPORT` | **PASS** | на рабочем ThinkCentre из `candidate.tar`: `--export-rehearsal` → `EXPORT.json` (`state=staged`), `--verify-rehearsal` → `VERIFY.json` (`state=verified`, `reconcile.state=staged`); `sudo -n cmp -s` рабочего Xray-конфига с `baseline.json` — байты совпали (`BASELINE_BYTES=MATCH`); манифест пары зафиксирован SHA-256 при экспорте и сохранён отдельно; `InvocationID`/`MainPID` служб `xgw.service` и `xgw-xray.service` до и после экспорта совпали; `HOST_EXPORT=PASS` |
| `VERIFY_FRESH` | **PASS** | повторная проверка пары против свежих входов: `state=verified`, `reconcile.state=staged`; `VERIFY_FRESH=PASS`; пара и манифест не изменились; `INPUTS_CHANGED`/повтор экспорта не потребовались |
| `PAIR_VALIDATION` | **PASS** | `state=verified`; `configs.baseline=accepted`; `configs.candidate=accepted`; обе конфигурации прогнаны `xray run -test -c` на проверенном Xray `26.11.9` с проверенными `geoip.dat`/`geosite.dat`; `PAIR_VALIDATION RC=0`, `PAIR_JSON_CHECK RC=0`; манифест пары до и после проверки совпал, манифест в госте сверен с отдельно сохранённой при экспорте суммой |
| `FILE_ROLLBACK` | **PASS** | в гостевом приватном каталоге `baseline.json → config.json`, `config.next → config.json` (`mv -T`); `cmp` с `candidate.json`; возврат `baseline.json → config.next → config.json`, `cmp` с `baseline.json`; повторная сверка `configs.sha256` по отдельной сумме и `sha256sum -c` — все прошли; `FILE_ROLLBACK=PASS` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~1 мин 42 с, от `POWEROFF_REQUEST` до `reboot: Power down` ~8,2 с |
| `APPLY` | **`SKIPPED`** | на рабочем шлюзе только чтения и приватные временные каталоги; установка, перезапуск, правки рабочих конфигураций и юнитов не выполнялись; пара, сумма и сырые конфигурации не публикуются |

Незавершённых фаз нет. Приватная пара и её сумма в отчёт не включаются; ниже — только
результаты проверок и публичные хеши ядра/ресурсов.

## Приватная пара: что проверено

- **Экспорт на ThinkCentre:** из проверенного `candidate.tar` помощник
  `xray_restart_sections` записал во вновь созданный приватный каталог (права `0700`,
  файлы `0600`, под `sudo -n`) пару конфигураций и манифест `configs.sha256`; SHA-256
  манифеста записан отдельно и хранится локально. Рабочий Xray-конфиг побайтно совпал с
  `baseline.json`; `state` экспорта — `staged`, повторная проверка — `verified`.
  Идентификаторы запуска и `MainPID` `xgw.service`/`xgw-xray.service` до и после не
  менялись.
- **Передача в гостя:** три файла пары переданы на отдельном ext4-диске только для
  чтения; в госте скопированы под обычного пользователя в каталог `0700`, файлы `0600`.
  Отдельно сохранённая при экспорте сумма манифеста передана вне диска пары; в госте
  сверены сумма и `sha256sum -c` манифеста, а также SHA-256 Xray и ресурсов. После
  проверок приватные копии в госте удалены.
- **Нативная проверка:** `xray run -test -c` для обеих конфигураций (baseline и
  candidate) на Xray `26.11.9` amd64 с `XRAY_LOCATION_ASSET` на проверенных
  `geoip.dat`/`geosite.dat`; обе завершились кодом 0 → `accepted`; помощник вернул
  `{"state":"verified","configs":{"baseline":"accepted","candidate":"accepted"}}`,
  `RC=0`; манифест пары до и после не изменился. Вывод Xray с параметрами конфигурации в
  отчёт не включён.
- **Файловый возврат:** в отдельном приватном каталоге выполнена цепочка
  `baseline.json → config.json` (через `config.next` и `mv -T`), сверка `cmp` с
  `candidate.json`; затем `baseline.json → config.next → config.json`, сверка `cmp` с
  `baseline.json`; манифест повторно сверен с отдельной суммой и `sha256sum -c`.
  `FILE_ROLLBACK=PASS`.
- **Сохранность:** пара, манифест и отдельная сумма сохранены локально в закрытом
  каталоге (не публикуются); сырые рабочие конфигурации в отчёт не попали. На рабочем
  шлюзе контрольные суммы конфигурационных файлов и состояние служб `xgw`, `xgw-xray`,
  `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали до и после;
  временные каталоги и pin-каталог удалены; для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `04f66acf` добавляет нативную проверку пары (`--validate-rehearsal` с
`--pair-sha256`, `--xray-bin`, `--xray-assets`) и контракты к ней; `TARGET` 5/5,
`PROJECTION` 76/76 пройдены. На рабочем ThinkCentre текущая пара экспортирована,
сверена с рабочим Xray-конфигом и повторно проверена против свежих входов
(`state=staged` → `verified`, байты baseline совпали). В изолированной VM без сети обе
конфигурации пары прошли нативную проверку Xray `26.11.9` (`state=verified`,
`baseline=accepted`, `candidate=accepted`), манифест пары не изменился; файловый
возврат `candidate → baseline` прошёл `FILE_ROLLBACK=PASS`. Публичное ядро и ресурсы
сверены по SHA-256; приватная пара и её сумма не публикуются. Гость выключен штатно,
принятый образ не изменился, рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог —
**`PASS`**.
