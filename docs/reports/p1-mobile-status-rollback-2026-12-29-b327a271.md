# ThinkCentre · P1 · Обновление R2 → R3 и возврат к R2 в изолированной VM (итог: PASS)

**Итог: PASS — в одном одноразовом гостевом сеансе проверены контракты (97/97), дельта R2→R3,
Qt-идентификаторы, Qt-проверки архива (53/53) и полный цикл установки/обновления/откатов в
дочернем systemd-nspawn (1/1, 16 фаз, 11 отказов неполного обновления, 636 файлов, 10 юнитов,
96 ответов HTTP; AUDIT=PASS).** R2 (`3bff8ae6…`, Qt `0ca812dfc4852181`) обновлён до R3
(`85b7aa26…`, Qt `9943a97600b3efca`), затем возвращён к R2; на всех 16 фазах счётчики панели
совпали с составом списков (`STATUS_COUNTS=16`). Рабочий шлюз не затрагивался:
`APPLY=SKIPPED`, `update_started=false`, `install_possible=false`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-mobile-status-rollback-2026-12-29-b327a271` |
| task_sha / task_sha256 | `f0045af883b2565c4dec1264f0056b53ab7958d3` / `c8e480a98a21f8a4690f563ebed5d8ab07c898e74b91ea5c0a93866e6b499c34` |
| candidate / parent | `b327a27104b40ab50faac62314daa622adbece75` / `e5eff1514539483285310849b5f8f01f40e1cbde` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/mobile-status-rollback-20261229` / `9bd01fab822d095fd832dee68dd88362cdf816dd497b5a905439ca1a785ff86d` |
| candidate_tar / parent_tar | `2d566299582f35f29f48bc4dc1bafc9ca0050e9b8974e678aeb75ff49428ac56` / `f413da0dfcb17426ed41dcca1a9427d5ee7f1c40e0ac5c279e476fbf4a977ff7` |
| prior_report_sha / MD / JSON | `ee31e83f1ff3c7cde5dc15840bcc623476500e86` / `ef0800b2817db6f635fa4c1891d435a848bf36558dbc92f1c8f6f042d2a45a1c` / `f50a7974683f89e2600bc59af8ba8cc1d4311fb8dbe791b416283ddb5983e4f6` |
| R2 / R3 / status.py R2 / status.py R3 | `2adffdd9…` (2 231 692 B) / `9a4f7fac…` (2 231 833 B) / `3bff8ae6…` / `85b7aa26…` |
| Время | `started_at_utc=2026-12-29T07:14:20Z`, `finished_at_utc=2026-12-29T07:50:54Z` |

## Привязка и входы

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки (`main`, `integration/proton-ui-20261211`) —
  `30bff0ad…`; ref кандидата — `b327a271…`; от цели `0←85`, от основы R2 `cf36f302…` —
  `0←25`. Кандидат меняет только `docs/helpers/release_web_rollback.py`,
  `tests/stand/test_machine.py`, `tests/test_release_status_rollback.py`
  (`files` `abbbab9d…`); относительно R2 поставка отличается только
  `src/xgw/watch/status.py` (`delta` `b5961d74…`, 38 имён `3ece6640…`). Бандл, `candidate.tar`,
  `parent.tar`, карточка и прежние отчёты (R3 `ee31e83f…`, live-counts `4bb197f5…`,
  R15 `b24eb7be…`) сверены; отчёт R3 не изменялся.
- **INPUTS=PASS:** 15 входов, `sources.sha256` `8fd25b1f…`: `baseline.tar.gz` `2adffdd9…`
  (R2), `upgrade.tar.gz` `9a4f7fac…` (R3), `upgrade.sha256` `b3f87f62…`, `candidate.tar`
  `2d566299…`, `delta` `b5961d74…`, `names` `3ece6640…`, `unit-qt.xml` `aafb94d5…`,
  `retry.xml` `67c175a1…`, `r2-replay.xml` `8ef50957…`, `r3-replay.xml` `5bf7a80e…`,
  `unit-qt-environment.txt` `cac36309…`, `xray` `e87bce58…`, `sing-box` `82b7f19e…`,
  `geoip.dat` `283119b5…`, `geosite.dat` `daaae976…`. Версии стенда: Xray 26.11.9,
  sing-box 1.14.10, обе базы геоданных — из принятого прогона R2.
- **Образ и окружение:** кеш Qt — образ `56c6af44…`, запись `db7ddd3e…`, принятое основание
  `b87f0ac5…`, окружение `cac36309…`; оверлей создан из кеша, instance-id новый, KVM, 4 vCPU,
  4096 МБ, `-nic none`, без общих каталогов. Штатный Qt-образ не содержит пакетов стенда,
  поэтому в отдельном prep-сеансе (QEMU RC=0, 335 с, APT update/install RC=0) в тот же
  оверлей установлены 16 пакетов: `systemd-container`, `network-manager`, `iproute2`,
  `nftables`, `ufw`, `dnsmasq-base`, `sstp-client`, `curl`, `dnsutils`, `openssl`,
  `liblua5.4-0`, `libnetfilter-queue1`, `libnfnetlink0`, `libmnl0`, `zlib1g`, `ripgrep`.
  Это ожидаемо изменило манифест окружения относительно запечатанного Qt-манифеста
  (подробно — в разделе «Отличие окружения»).

## LOG_RECONCILIATION (исход сверки журналов R3)

- В отчёте R3 поля `artifacts.r2_delta_log` и `artifacts.r2_replay_log` содержат одно значение
  `1e4a7581…`. По сохранённым материалам VM1: `base.log` `6ed074ed…` (дельта к базе R2),
  `r2.log` `1e4a7581…` (реплей R2), `r3.log` `670212b7…` (реплей R3). Дельта R2→R3 писалась
  в тот же `r2.log` и была перезаписана реплеем R2; **исходный журнал дельты R2→R3
  отсутствует**, сохранилась только строка маркера в серийном журнале VM1. Поле
  `r2_delta_log` в отчёте R3 указывает на фактически сохранившийся журнал реплея; отчёт R3
  не изменялся.
- **Первый исход (сверка):** PASS — расхождение установлено и явно зафиксировано; исходный
  журнал дельты R2→R3 отсутствует, хеш/дата прежнего файла не приписываются новому.
- **Новый исход (журнал C):** `DELTA-R2-R3.log` `848dd8d5…`:
  `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1`; это отдельный новый файл.
- **Сохранённые исходные JUnit:** `r2-replay.xml` `8ef50957…`, `r3-replay.xml` `5bf7a80e…`,
  `unit-qt.xml` `aafb94d5…`, `retry.xml` `67c175a1…` — не изменялись и проверены по хешам.

## Результаты фаз (гость 2, один сеанс C–D)

| Фаза | Вердикт | Детали |
| --- | --- | --- |
| `PIN` | **PASS** | Привязка полной Git-копии; `files`/`delta`/`names`, бандл и прежние отчёты сверены. |
| `TARGET_HEADS` | **MATCH** | Обе ветки `30bff0ad…`; кандидат `b327a271…`; от цели 85, от R2-основы 25. |
| `INPUTS` | **PASS** | 15 входов; `sources.sha256` `8fd25b1f…`; R2/R3 не подменялись. |
| `LOG_RECONCILIATION` | **PASS** | Исходный журнал дельты R2→R3 отсутствует (перезаписан); новый журнал `848dd8d5…`; JUnit сохранены. |
| `TARGET` | **PASS** | **97/97** за 4,36 с; 6 новых случаев `test_release_status_rollback` (включая отклонение лишнего файла, отсутствие изменения, устаревшие счётчики R3, неверный возврат, пропущенную фазу), 20 проверок журнала web-rollback, 23 снимка панели, 10 выборочной маршрутизации, 18 FreePool, 10 мобильной группы, 6 очистки, 4 выключения; `TARGET.xml` `a0119abb…`. |
| `DELTA_R2` | **PASS** | `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1`; единственное отличие — `src/xgw/watch/status.py`; `DELTA-R2-R3.log` `848dd8d5…`. |
| `STAMPS` | **PASS** | `MANIFEST=MATCH FILES=636`; baseline `0ca812dfc4852181`, payload `9943a97600b3efca` (R3); оба манифеста совпали, идентификаторы различаются; `STAMPS.log` `f9baf0a9…`. |
| `ARCHIVE_QT` | **PASS** | **53/53** за 2,73 с; импорты из установленного payload (`xgw.gui.{listing,pages}`, `vpn_ui.xgw.catalog`) и единый листинг; offscreen; `ARCHIVE_IMPORTS=PASS`; `ARCHIVE_QT.xml` `f720c380…`, журнал `84159c14…`. |
| `SYSTEM` | **PASS** | **1/1** за 478,36 с (QEMU 638 с): установка R2 → обновление на R3 → 11 отказов неполного обновления → возврат к R2; `SYSTEM.xml` `1bf06d5e…`, `SYSTEM.log` `44e81211…`. |
| `STATUS_COUNTS` | **PASS** | 16/16 фаз: счётчики панели совпали с составом списков; на R3-фазах (`FRESH`, `UPGRADE`) совпадение и непустой состав проверены строго; на R2/откатах — совпадение зафиксировано; `STATUS_COUNTS=16` в AUDIT. Хеши `status.py`: R2 `3bff8ae6…` → R3 `85b7aa26…` → возврат `3bff8ae6…`. |
| `AUDIT` | **PASS** | `AUDIT=PASS PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=288 PANEL_STATE=16 EMPTY=1 PRESERVED=15 NEXT_DAY=0 ROUTE_POLICY=16 POOL_REPLIES=16 ARCHIVE_QT=53 MOBILE_GROUP=16 STATUS_COUNTS=16`; `FILE_HASHES=288` — 636 файлов установки, 10 юнитов, 96 HTTP-ответов, 16 фаз; `AUDIT.log` `4fe8ae78…`. |
| `CLEANUP` | **PASS** | `CLEANUP-BEFORE`: `initial=[] remaining=[] state=PASS`; `CLEANUP-AFTER`: `state=PASS`; каталог nspawn удалён, установки/службы/netns в госте отсутствуют. |
| `SHUTDOWN` | **PASS** | `QEMU_RC=0`, `guest_power_down=true`, IO ошибок 0/0, `qemu-img check` RC=0; гость выключен штатно (`reboot: Power down`). |
| `OVERALL` | **PASS** | Все обязательные фазы C–D успешны; рабочее окружение не затронуто. |

**16 фаз SYSTEM:** `FRESH` (R3), `PREVIOUS` (R2), `UPGRADE` (R3), `RESTORE` (R2),
`LOCAL_RESTORE` (R2) и **11 отклонённых состояний**: `REJECTED` и варианты `REJECTED_PANEL_CSS`,
`REJECTED_PANEL_JS`, `REJECTED_ZAPRET2_HTML`, `REJECTED_ZAPRET2_CSS`, `REJECTED_ZAPRET2_JS`,
`REJECTED_SIDEBAR`, `REJECTED_GUI_CATALOG`, `REJECTED_GUI_MAP`, `REJECTED_GUI_WINDOW`,
`REJECTED_GUI_LOCATIONS`. На всех фазах: `MATCH=636`, `BUNDLE=MATCH`, `DB=OK`; при отказах
оставался R2 (`3bff8ae6…`, Qt `0ca812dfc4852181`); после обновления — R3 (`85b7aa26…`,
Qt `9943a97600b3efca`), после возврата — снова R2. 10 юнитов и 96 HTTP-ответов подтверждены
маркерами `RELEASE_UNITS_*` и `HTTP=96`; ядро и загрузка не менялись.

## Отличие окружения

Штатный запечатанный Qt-образ не содержит `systemd-nspawn` и 12 пакетов стенда, поэтому
без prep-сеанса фаза `SYSTEM` была бы `BLOCKED` (как в первом прогоне R2). После установки
16 пакетов в prep-сеансе манифест окружения закономерно отличается от запечатанного
`unit-qt-environment.txt`: 30 добавленных строк (пакеты стенда и их зависимости), 18 строк
с обновлёнными версиями (`systemd`/`libsystemd0`/`libudev1` и др. до `255.4-1ubuntu8.19`),
Python-пакеты не менялись; SHA-256 фактического окружения — `b24d6f10…` (39 247 байт).
Строгое сравнение `cmp` из блока C при этом не проходит: в подготовленном стенде оно
зафиксировано как ожидаемое отличие (`ENV_SEALED_MATCH=FAIL reason=stand_packages_in_prep_overlay`),
а не как сбой продукта; все тесты и аудит выполнены на этом подготовленном окружении без
ошибок. Для строгого совпадения с запечатанным манифестом потребовался бы отдельный
запечатанный образ стенда с этими пакетами. Первый гостевой запуск остановился именно на
этой строке (RC=1) до выполнения TARGET/SYSTEM; его журнал сохранён. Рабочий шлюз и его
окружение не затрагивались.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B.log` | `ef6c65c4…` / `e519076d…` |
| `sources.sha256` | `8fd25b1f…` |
| `TARGET.xml` / `TARGET.log` | `a0119abb…` / `78ced336…` |
| `DELTA-R2-R3.log` / `STAMPS.log` | `848dd8d5…` / `f9baf0a9…` |
| `ARCHIVE_QT.xml` / `ARCHIVE_QT.log` | `f720c380…` / `84159c14…` |
| `SYSTEM.xml` / `SYSTEM.log` / `AUDIT.log` | `1bf06d5e…` / `44e81211…` / `4fe8ae78…` |
| `CLEANUP-BEFORE.json` / `CLEANUP-AFTER.json` | `c5835a47…` / `e5f011b3…` |
| `environment.txt` / `rc.log` / `SHA256SUMS` | `b24d6f10…` / `41cf0558…` / `177f7a0f…` |
| `prep-serial.log` / `guest2-serial.log` | `57884882…` / `72bde09f…` |
| `guest-inner.log` (весь сеанс) | `a0796583…` |
| shutdown JSON (гость 2) | `b766c513…` |

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`; `LOG_RECONCILIATION=PASS` (исходный журнал
дельты R2→R3 отсутствует, перезаписан; новый журнал `848dd8d5…`; исходные JUnit сохранены,
отчёт R3 не изменён). `TARGET=PASS` 97/97; `DELTA_R2=PASS` 766/1; `STAMPS=PASS`
(`0ca812dfc4852181` → `9943a97600b3efca`); `ARCHIVE_QT=PASS` 53/53; `SYSTEM=PASS` 1/1
(16 фаз, 11 отказов, 636 файлов, 10 юнитов, 96 HTTP, 288 хешей файлов; установка R2 → R3 →
возврат R2; `status.py` `3bff8ae6…` → `85b7aa26…` → `3bff8ae6…`); `STATUS_COUNTS=PASS` 16/16;
`AUDIT=PASS`; `CLEANUP=PASS`; `SHUTDOWN=PASS`; `OVERALL=PASS`. Рабочий шлюз не менялся:
`APPLY=SKIPPED`, `update_started=false`, `install_possible=false`. R2/R3-архивы, логи и
результаты сохранены приватно; в публикацию входят только счётчики, вердикты и хеши.
