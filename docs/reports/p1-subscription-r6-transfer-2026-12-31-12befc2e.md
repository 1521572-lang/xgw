# ThinkCentre · P1 · Передача R6 из VM и возврат первой подписки (итог: PASS)

**Итог: PASS.** В новой офлайн-VM R6 собран один раз и совпал с принятой парой:
**`4b76a9de…`**, **2 233 108 Б**, sidecar **`5d480635…`** (`REPACK=PASS`);
`host_repack=false` — на хосте сборка не запускалась. В каждом режиме (offscreen и X11)
выполнены **44** случая пайплайна: 38 прежних и **6 новых** возврата первой подписки;
`OFFSCREEN RC=0`, `X11 RC=0`, `CONTRACT=PASS UNIQUE=44 OLD=38 NEW=6 PANEL_SWITCH=18
HIDDEN=8 PAIRS=44`. Прежние XML совпали по ключам и свойствам: **PRIOR_PANEL_STATE 38/38**,
**PRIOR_X11 68/68** (38 pipeline-ключей и свойств). **EXPORT=PASS**: неверный digest
отклонён, повторная выгрузка отклонена; пара перенесена на диск результата, `SHA256SUMS`
(14 строк) проверен только для чтения; локальная копия побайтно совпала и повторно сверена.
`SHUTDOWN=PASS` (`QEMU_RC=0`), образ-основа не изменён; рабочий шлюз не затронут; 0 POST.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-r6-transfer-2026-12-31-12befc2e` |
| task_sha / task_sha256 | `fe1e1e72bee8b0c13628891ed0fefea42e396e24` / `f8de3ee2298c83f333f2e270f0d27c6d17a5331ed91628a0d4fc8803ca4f17c8` |
| candidate / candidate_sha | `12befc2e273f3b82f8948e229f126dfdbf68a2a8` / `12befc2e273f3b82f8948e229f126dfdbf68a2a8` |
| parent | `a403ef1c355bc9d479f0a18e4246342166754958` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-r6-transfer-20261231` / `76058e566dbdb57eae9bc3f92cc6933763eec4cdad9e1434c785a552c16c796b` |
| candidate_tar / parent_tar / files | `5bea04fc…` / `24dfca6a…` / `2a44a7fc…` |
| dashboard / panel_py / pipeline | `fbdf8067…` / `f9162652…` / `60ef2732…` (parent `4d493d43…`) |
| driver / parent_driver / exporter | `a82e82d6…` / `5f067c74…` / `644126c0…` |
| delta / delta4 / delta5 / names | `f1fcd3e3…` / `a7019aef…` / `5d86c257…` / `5c363e68…` |
| watch/panel.py R6 / R5 | `2c77c5a6…` / `2c77c5a6…` (в R5 уже был исправлен) |
| repack / build_release / baseline | `84121f59…` / `0b700c89…` / `ae5c6b30…` |
| R6 archive / sidecar / размер | **`4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48`** / **`5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849`** / **2 233 108 Б** |
| prior report (MD/JSON) | `1bcba30cb138dff07f58e70d55f0c236144e8f1a` / `cdd0b95e…` / `64a21263…` |
| prior XML PANEL_STATE / X11 | `579d3950…` / `da92b253…` |
| ancestry.txt SHA-256 | `5a238ceabf0a30387271ead4968a50713281b750d667c3710de7e564281e21c4` |
| Время | `started_at_utc=2026-12-31T15:02:30Z`, VM `15:20:35–15:33:48Z` (793 с), гость `15:22:40–15:33:36Z`, `finished_at_utc=2026-12-31T15:35:48Z` |

## Привязка, ancestry, входы

- **PIN=PASS, TARGET_HEADS=MATCH, HANDOFF=PASS:** цель — `30bff0ad…`; кандидат —
  `12befc2e…`; от цели `0←136`, от R2-основы — `0←76`; бандл `76058e56…` проверен, один
  head, родитель подтверждён. Изменены `docs/helpers/release_subscription_prefix.py`
  (`5f067c74…` → `a82e82d6…`; добавлен `export_archive` с проверкой digest/sidecar и
  запретом перезаписи) и `tests/test_subscription_pipeline.py` (`4d493d43…` →
  `60ef2732…`; добавлен `test_first_subscription_returns_without_stealing_selection` на 6
  случаев); поставка R5 и `watch/panel.py` не менялись.
- **ANCESTRY=PASS:** `hidden 392c53c7… 134 74`; `archive a403ef1c… 135 75`;
  `transfer 12befc2e… 136 76` (SHA-256 `5a238cea…`).
- **INPUTS=PASS:** `sources.sha256` — **9 строк**, всего файлов с ним **10**; SHA-256
  `3fa7b2e0393a07c7b86af60f134e00ee5bf5dc1fe306c98c139f4eeadffa0de9`. Входы:
  `baseline.tar.gz` `ae5c6b30…`, `candidate.tar` `5bea04fc…`, `parent.tar` `24dfca6a…`,
  `delta`, `delta4`, `delta5`, `names`, `prior-PANEL_STATE.xml` `579d3950…`,
  `prior-X11.xml` `da92b253…`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…`, манифест
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `-nic none`, только
  `lo`, вход только для чтения, новый instance-id.

## REPACK, префикс и импорт панели

- **REPACK=PASS:** единственная сборка R6 в VM (`pin/build`) — `4b76a9de…`, 2 233 108 Б,
  sidecar `5d480635…` (`sha256sum -c` sidecar и точная строка sidecar); **host_repack=false**
  — на хосте сборка не выполнялась, только сверка SHA и перенос файлов.
- **PREFIX=PASS:** R6 из архива установлен в отдельный префикс: `ARCHIVE=PASS SHA256=
  4b76a9de…`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`; девять модулей до/после совпали
  (`8defa884…`), `watch/panel.py` совпал с исходным и установленным (`2c77c5a6…`).
- **PANEL_IMPORT=PASS:** в OFFSCREEN и X11 — по две проверки пути и SHA-256 импортированного
  `xgw.watch.panel` (до и после pytest), всего 4; везде `2c77c5a6…`.
- **Суффиксы/объёмы:** изменены только `release_subscription_prefix.py` (добавлен
  `export_archive`) и `test_subscription_pipeline.py`; `src/xgw/watch/panel.py` R5=R6.

## Фазы и first_return (6 новых случаев в каждом режиме)

| Фаза | Результат | RC |
| --- | --- | --- |
| OFFSCREEN (44 = 38 старых + 6 новых) | **44 passed** (259,43 с) | 0 |
| X11 (44 = 38 старых + 6 новых) | **44 passed** (276,86 с) | 0 |

| Ключ | backup_rows | main_rows | mobile [скрыто, возвращено] | sources [скрыто, возвращено] | chosen |
| --- | --- | --- | --- | --- | --- |
| `live-0` | 1 | 15 | `[0, 0]` | `[1, 2]` | `sub:main` |
| `live-110` | 1 | 15 | `[0, 110]` | `[1, 2]` | `sub:main` |
| `live-125` | 1 | 0 | `[0, 125]` | `[1, 2]` | `sub:main` |
| `mobile-0` | 0 | 15 | `[1, 1]` | `[1, 2]` | `sub:main` |
| `mobile-110` | 0 | 15 | `[1, 111]` | `[1, 2]` | `sub:main` |
| `mobile-125` | 0 | 0 | `[1, 126]` | `[1, 2]` | `sub:main` |

- **Сценарий:** при `live` вторая подписка показывает 1 строку (запасной сервер), при
  `mobile` — 0 строк и одну мобильную; первая имеет `125/15/0` обычных строк при
  0/110/125 мобильных.
- **Поведение:** при скрытии первой подписки Qt автоматически выбирает вторую
  (`subscriptions=[backup]`, `sources=[backup,manual]`, строк main и мобильных ссылок нет).
  При восстановлении первой **вторая остаётся выбранной** (`2/2 · backup`, switch
  `1/2 · main`; строки не меняются, мобильные остаются заблокированными) — до явного
  нажатия кнопки. После нажатия выбирается первая (`sub:main`, index 0), видимых строк
  `15/15/0`; фильтр `responding` сохраняется; 0 POST.
- **Совпадение:** `OFFSCREEN` и `X11` дали идентичные `first_return` и все 44 пары;
  38 старых ключей и свойства совпали с прежними XML (`PRIOR_PANEL_STATE` 38/38,
  `PRIOR_X11` 68/68); 18 пар `panel_switch` и 8 пар `hidden_inventory`/`hidden_transition`
  совпали с прежними.

## EXPORT, TRANSFER и SHUTDOWN

- **EXPORT=PASS:** `WRONG_DIGEST=REJECTED` (неверный SHA-256 не создаёт файл),
  `EXPORT=PASS SHA256=4b76a9de…`, `REUSE=REJECTED` (повторная выгрузка в существующий
  каталог не перезаписывает). Пара перенесена в `out/release/`; `WC=14` строк в
  `SHA256SUMS`; проверка из каталога задания — все 14 OK.
- **TRANSFER=PASS (host_repack=false):** хеши и размеры совпали на трёх точках: сборка в
  VM → диск результата (`release/…tar.gz` 2 233 108 Б, `4b76a9de…`; sidecar
  `5d480635…`, точная строка `4b76a9de…  xgw-0.2.0-linux-x86_64-zapret2.tar.gz`) →
  локальная копия `artifacts/release-copy/` (та же пара, побайтно `cmp` = OK).
  Диск результата открывался только для чтения (`debugfs`), `SHA256SUMS` проверен.
- **Локальная поправка:** в D префикс `test_subscription_pipeline::` не совпадал с
  фактическими именами `tests.test_subscription_pipeline::`, из-за чего `len(current)=0`
  и контракт остановился после успешных тестов (EXPORT ещё не выполнялся); локально
  исправлен префикс, полный повтор дал `C_RC=0`, `EXPORT=PASS` и 14 выходов. Первый прогон
  сохранён (`vm-serial-run1.log`).
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=793`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `R6XFER_INNER_RC=0`,
  `R6XFER_END_UTC=15:33:36Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не
  изменён.
- **Границы:** только офлайн-VM и синтетические каталоги; рабочий шлюз остаётся на R2.
  `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`,
  `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
  `update_started=false`, `install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`,
  `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Приватные XML, журналы и пути не
  публикуются. R6, XML, журналы и образ сохранены локально.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `HANDOFF=PASS`, `ANCESTRY=PASS` (134/74, 135/75, 136/76),
`INPUTS=PASS` (9 строк, 10 файлов), `ENVIRONMENT=PASS`, `REPACK=PASS` (R6 `4b76a9de…`,
2 233 108 Б, sidecar `5d480635…`, `host_repack=false`), `PREFIX=PASS` (636 файлов,
9 модулей `8defa884…`), `PANEL_IMPORT=PASS` (4 проверки, `2c77c5a6…`), `OFFSCREEN=PASS`
44/44, `X11=PASS` 44/44, `FIRST_RETURN=PASS` (6 ключей, идентично в обоих режимах),
`PRIOR_PANEL_STATE=PASS` 38/38, `PRIOR_X11=PASS` 68/68, `CONTRACT=PASS` (`UNIQUE=44`,
`PAIRS=44`), `EXPORT=PASS`, `SHUTDOWN=PASS`, `TRANSFER=PASS` (три точки совпали),
**`OVERALL=PASS`**. R6 собран в VM, сверен с принятой парой, перенесён на диск результата
через `export_archive` и скопирован локально; шесть новых сценариев подтверждают, что при
скрытии первой подписки выбирается вторая, а при возврате первой вторая остаётся выбранной
до явного действия. Установка R6 на рабочий шлюз требует отдельного решения владельца,
новой строгой проверки и свежей сверенной копии.

## Входы (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `baseline.tar.gz` | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| `candidate.tar` | `5bea04fcac6ac5eb9d2476dbfc73ebb2c6f2925dcf1daad4b7fb9622f46e02f0` |
| `delta` | `f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22` |
| `delta4` | `a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1` |
| `delta5` | `5d86c257c93a22be492db7a33aa10f77c56193d799d0318b73dd89b0d10c541f` |
| `names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `parent.tar` | `24dfca6a507e244428705d0134ed66e05cfa48d01d6bc4f925d6e8c801cd611b` |
| `prior-PANEL_STATE.xml` | `579d3950a5a92b2b6137d527885e31750da5e0b6e26557aa5692128cf6d29ec9` |
| `prior-X11.xml` | `da92b253d73011088240951108945903ad002221084418bbdefaef8d3cbd32b4` |

## 14 выходов и SHA256SUMS (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `OFFSCREEN.log` | `00d1bfd9546892243978dfc9def6892c3b5019bacbe2db864274f8462aea360a` |
| `OFFSCREEN.xml` | `739b78d805a195854c2e1a2c6f80c25d7bd15d1102cbd251873a8e7b4b51c8eb` |
| `X11.log` | `1233e4191666230c5769778b6500461c558d66fa8f0f9b448876c1146e8f0550` |
| `X11.xml` | `33acbb38bdc0507688f5f1d1a2b42e64027d9e6e296ffb9092533715625af44a` |
| `contract-check.log` | `4240ee539373a991c36b977fbc86d9fe818965f3b0eed8f5ed9de0f5e2af4fce` |
| `environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `export.log` | `4792a4581e036a83a0be46593b3b125ffa2d43e37d18653b1bcaee2da2773ace` |
| `r6-modules-after.sha256` | `8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56` |
| `r6-modules-before.sha256` | `8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56` |
| `repack.log` | `415f4a25039cbce552fde2de971e339da38fca4bbffb9db673c8ccf8d168739a` |
| `stage.log` | `d36b149fb16ff37797f23f100a65ea84ac2b7e755e17a1f6a4dca0de044005f3` |
| `steps.log` | `8d44f95b1d94c4f27821b08afce07e9da8c3ba4ed59dc76e574854af0e8be6a9` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` / `ancestry.txt` | `3fa7b2e0393a07c7b86af60f134e00ee5bf5dc1fe306c98c139f4eeadffa0de9` / `5a238ceabf0a30387271ead4968a50713281b750d667c3710de7e564281e21c4` |
| `A.log` / `B.log` / `vm-serial.log` | `5f7155cdd331e853bb26efc2fd36fea065fbe182225b5ae6be99e79ca2169bd9` / `1c8a444a824cd39a77f40b4b7ea824a4bcc3bda32853e4a2e3aee3385f7c19c6` / `40c7005b6412ddcfc6165ebf6e749bcba789692f27d2aa635b3041c6db28136f` |
| `vm-serial-run1.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `ed0f45e3ce1e22f91caef3650a90321d10200395a660215778402b966c068985` / `26e4e7e683c4cf55bb8c8360fc151018b516866516bc3417af545e06342a68b2` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `SHA256SUMS` | `f4800d22977d4bd5cc2f5785455d1d48a76ffda92e35877cba8b8c603314b686` |
| `release_archive` / `release_sidecar` | `4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48` / `5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849` |
| `release_subscription_prefix.py` кандидат / родитель | `a82e82d6fafc4073599519345b60843a559b09fbf9e4556b59232038fefce52d` / `5f067c743ba8a5c47cde7dbb9a538771ee90b3757ae2027d652e13b8a4e11a62` |
| `test_subscription_pipeline.py` кандидат / родитель | `60ef2732bb5823a50922954c72b241a1bec892f77f3ba1858243c3bf383ba751` / `4d493d439f04822da0973cae5b0b5b9f0b1fb63486af8babac096de7dd57f965` |
| `src/xgw/watch/panel.py` / `tests/test_vpn_ui_dashboard.py` / `tests/test_panel.py` | `2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d` / `fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b` / `f916265200adc9f0ca0c02c43687cf5ee4b777e81125962b55d4afddfc2c1ef3` |
| `release_repack.py` / `build_release.py` / baseline | `84121f598037861f26e15310d7288f70a7522312a42bd127fb32e7ee3b0dd508` / `0b700c892719e303d9bdef6a2eb2a430e7e5d9b23603ad6838171d7b9c0e4e26` / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Локальная копия пары | `artifacts/release-copy/` (архив + sidecar, `cmp` = OK) |
| Прежний отчёт MD / JSON | `cdd0b95e19a91062d5741134d9e682caa3c098881241792f6a3695b7da9cc749` / `64a2126346ed507682d93feb4be0225fcd31e773dfa2dbb1d8fb2cccba69f88b` |
