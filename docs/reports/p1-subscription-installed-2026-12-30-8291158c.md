# ThinkCentre · P1 · Выбор второй подписки из установленного архива R4 (итог: PASS)

**Итог: PASS.** В одноразовой офлайн-VM Qt архив R4 **воспроизведён из v0.2.0**:
`d26f2038…`, размер **2 232 428 Б**, sidecar `cc11330e…` (совпал с принятым R4).
**REPACK PASS; PARENT 73/73; HELPER 78/78; DASHBOARD 112/112; PRIOR_XML 112/112;
CONTROL 11/11; INSTALLED 25/25; CONTRACT=PASS.** В `INSTALLED` — **10 XML**: 13 событий
offscreen и 12 X11; обе подписки, счётчики `1/2` и `2/2`, выбор второй подписки мышью и
клавишей ↓ при свежем, устаревшем и отсутствующем замере, сохранение выбора после свежего
замера и перехода в «Подписки», 0 управляющих запросов; импорты только из каталога
установки (`IMPORTS=INSTALLED_PREFIX`). `HELPER` добавляет ровно 5 вариантов
`test_gui_rehearsals_check_installed_modules[subscription-input-…]` (включая код 77, отказ
и расхождения каждого из пяти файлов) — все прошли. Поставляемое дерево R4 и рабочий шлюз
не менялись. Гость штатно выключен (`QEMU_RC=0`, `SHUTDOWN=PASS`), образ не изменён.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-installed-2026-12-30-8291158c` |
| task_sha / task_sha256 | `bc322befc04c42f73f3d04411e5436cbdfaec3f9` / `d1c7ba057ca0e4d59cb85410de20cda122fcaf617147b0c491b1f83a24e55df4` |
| candidate / parent | `8291158c2c0127573a74254b724a433c3f3f93f4` / `8a352eee889b4424e62babbe6d7f9b185e602817` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-installed-20261230` / `35ec79b79441815332a364c965f8f8dfb1d180c1a0906d81253143997a8407ae` |
| candidate_tar / parent_tar | `3bd1fcf9749ede6ffe637beee7a042847875c5c7bc09b42df27dc139ccdb68c1` / `327e62d882660f0d562100db3889b249e46f9bc739edc6230fbc1258dbcbac83` |
| files / control.tar / dashboard.py | `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a` / `fc95fc4d324df1491d500e28c87dcfaba9b364328f4d38f7214b21ed7ad3298c` / `d26e7164bdb3bdc5a3765542d8069ad18894d8ed01ade15ebb514185ae950cc4` |
| gui / delta / names | `42f64410f676fa982d25b715b574fcb3d735a6525fed5821df87a8f6cfe4a4e2` / `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` / `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| prior_report_sha / MD / JSON | `113606bf87f664a3243b34549e3b94456ed551f3` / `ecc8c5808708c270f619e450f1c63479fba92d70502e98a353100ab35405a7e6` / `4b7a099ce784d9b760c3bb4ece1eb765711521f3e34acf9de45d207d828784be` |
| baseline v0.2.0 / R4 / sidecar | `ae5c6b30…` (2 210 773 Б) / `d26f2038…` (2 232 428 Б) / `cc11330e…` |
| Время | `started_at_utc=2026-12-30T08:52:30Z`, VM `08:54:30–09:10:15Z`, гость `08:56:53–09:10:01Z`, `finished_at_utc=2026-12-30T09:14:47Z` |

## Привязка, входы, образ, окружение

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `8291158c…`; изменены
  `docs/helpers/release_archive_gui.py` и `tests/test_release_archive_gui.py`; поставляемое
  дерево R4 не менялось (`delta` — 7 файлов R2→R4, `names` — 39, сверка с `bd7db509…` и
  `71c85e43…` — без отличий); бандл, архивы, прежние отчёты (`113606bf…`, `2089e0c7…`)
  сверены. Пины `gui` `42f64410…` и `dashboard.py` `d26e7164…` совпали.
- **INPUTS=PASS:** 9 входов — `baseline.tar.gz` `ae5c6b30…` (2 210 773 Б),
  `candidate.tar` `3bd1fcf9…`, `parent.tar` `327e62d8…`, `control.tar` `fc95fc4d…`,
  `dashboard.py` `d26e7164…`, `gui` `42f64410…`, `delta` `eee1e64b…`, `names` `5c363e68…`,
  `prior.xml` `424fa1df…`; `sources.sha256` `a448c96f…`.
- **IMAGE=PASS:** принятый образ `56c6af44…`; новый оверлей и instance-id; KVM, 4 vCPU,
  4096 МБ, `-nic none` (только `lo`), вход только для чтения, отдельный носитель
  результатов, без общих каталогов; `qemu-img check` без ошибок; образ не изменён.
- **PACKAGES=PASS:** `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`,
  `OFFLINE_GUEST=PASS`; окружение
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` (как в принятых
  проверках; расхождений нет); Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1.
- **REPACK=PASS:** `release_repack.py --baseline` из v0.2.0 собрал
  `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` размером **2 232 428 Б** с SHA-256
  **`d26f2038…`**; sidecar **`cc11330e…`** проверен; хеш совпал с принятым архивом R4.

## PARENT, HELPER, DASHBOARD, PRIOR_XML

| Фаза | Результат | Итог |
| --- | --- | --- |
| PARENT (73) | 73 passed (12,28 с) | PASS |
| HELPER (78) | 78 passed (10,60 с); ровно **+5** к родителю — `test_gui_rehearsals_check_installed_modules[subscription-input-…]`: `[False-0-0]`, `[True-0-0]`, `[True-0-None]`, `[True-1-1]`, `[True-77-77]` (включая код 77, отказ и расхождение каждого из пяти файлов) | PASS |
| DASHBOARD (112) | 112 passed (278,61 с) | PASS |
| PRIOR_XML (112) | `prior.xml` `424fa1df…` доступен; все 112 идентификаторов совпали, все `passed` | PASS |

## CONTROL и INSTALLED (установленные модули R4)

- **REPACK** выдал `archive/…tar.gz`; `CONTROL` запущен на `parent` с прежним ключом
  `--subscription-choices` (11/11), `INSTALLED` — на `candidate` с новым ключом
  `--subscription-input` (25/25); оба использовали один архив и одинаковый `dashboard.py`,
  у каждой фазы свой новый каталог; `IMPORTS=INSTALLED_PREFIX`, `PACKED_GUI=PASS`,
  `PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_CATALOG_BYTES=MATCH`,
  `PACKED_SUBSCRIPTION_BYTES=MATCH`; управляющих запросов 0.
- **CONTROL 11/11** (6 XML): `PACKED_DEGRADED` 4, `PACKED_MOUSE_HANDOFF` 3,
  `PACKED_SUBSCRIPTION_COUNT` 1, `PACKED_SUBSCRIPTION_COUNT_X11` 1,
  `PACKED_SUBSCRIPTION_MAP` 1, `PACKED_SUBSCRIPTION_MAP_X11` 1.
- **INSTALLED 25/25 (10 XML; 13 offscreen + 12 X11):**

| XML | Кейсов | Платформа |
| --- | --- | --- |
| `PACKED_DEGRADED` | 4 | offscreen |
| `PACKED_MOUSE_HANDOFF` | 3 | X11 |
| `PACKED_SUBSCRIPTION_COUNT` / `_X11` | 1 / 1 | offscreen / X11 |
| `PACKED_SUBSCRIPTION_MAP` / `_X11` | 1 / 1 | offscreen / X11 |
| `PACKED_SUBSCRIPTION_PICKER` / `_X11` | 1 / 1 | offscreen / X11 |
| `PACKED_SUBSCRIPTION_INPUT` / `_X11` | 6 / 6 | offscreen / X11 |
| **Итого** | **13 / 12 = 25** | **10 XML** |

- В установленном режиме подтверждены: 125 + 1 сервер; счётчики `1/2` и `2/2`; вторая
  подписка доступна даже при нуле ответов; после свежего ответа в ней ровно один сервер;
  выбор второй подписки мышью и клавишей ↓ при свежем, устаревшем и отсутствующем замере;
  сохранение выбора после свежего замера и при переходе в «Подписки»; отсутствие
  управляющих запросов. Общие фазы `CONTROL` и `INSTALLED` совпали по строкам; группы
  `INSTALLED` совпали с соответствующими тестами `DASHBOARD` (contract-check).
- **CONTRACT=PASS:** `steps.log` — `PARENT RC=0`, `HELPER RC=0`, `DASHBOARD RC=0`,
  `CONTROL RC=0`, `INSTALLED RC=0`; `PRIOR_XML=PASS 112/112`, `CONTROL 11 PASS`,
  `INSTALLED 25 PASS`, `CONTRACT=PASS`; `C_RC=0`.

## VM и SHUTDOWN

- Автономная Ubuntu 24.04 amd64 VM, образ `56c6af44…`, KVM, 4 vCPU, 4096 МБ, `-nic none`,
  вход только для чтения, отдельный носитель результатов (160 МБ), новый instance-id;
  `C_RC=0`, `GUEST_INNER_RC=0`.
- Гость штатно выключен: `QEMU_RC=0` (`ELAPSED_S=945`), `SHUTDOWN=PASS`
  (`guest_power_down=true`, `image_check_exit=0`, `qemu_exit=0`,
  `disk_io_errors_before/after=0`, `reasons=[]`); `qemu-img check` — без ошибок; принятый
  образ `56c6af44…` не изменён. Локально сохранены `DASHBOARD.xml` и XML установленных
  модулей; в отчёт не публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `IMAGE=PASS`, `PACKAGES=PASS`,
`REPACK=PASS` (R4 `d26f2038…`, 2 232 428 Б, sidecar `cc11330e…`), `PARENT=PASS` 73/73,
`HELPER=PASS` 78/78 (+5 `subscription-input`), `DASHBOARD=PASS` 112/112,
`PRIOR_XML=PASS` 112/112, `CONTROL=PASS` 11/11, `INSTALLED=PASS` 25/25 (10 XML: 13
offscreen + 12 X11), `CONTRACT=PASS`, `SHUTDOWN=PASS`, **`OVERALL=PASS`**.
Выбор второй подписки из установленного архива R4 подтверждён событиями мыши и
клавиатуры, включая сохранение выбора после замера и перехода в «Подписки»; импорты — из
каталога установки, управляющих запросов 0. Поставляемое дерево R4 и рабочий шлюз не
изменялись. `HOST_READY=BLOCKED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`,
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`,
`DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `LIVE_RUSTDESK=NOT_RUN`,
`LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Изменение рабочего шлюза требует
отдельного согласования владельца, новой проверки, проверенной копии и возврата к R2.

## Свидетельства и SHA-256 (полные)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` | `a448c96fa7626f4925e612005f44829e30eb03480b4ee9bcd2c6e0465d0899ff` |
| R4-архив / sidecar | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` / `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| `PARENT.xml` / `HELPER.xml` / `DASHBOARD.xml` | `214a7ca0481f0afbfae956ac21d2e887ef6a757dfe8d73c5d2a4204d1e0bbf86` / `d9941d37cbaef9245910a963272de424c4dca5dad32e91e6506b334a43e5c922` / `18aab4bad750d56e122133894b9a8da0b5e6db3e4a61b62b32d138c3c079686b` |
| `PARENT.log` / `HELPER.log` / `DASHBOARD.log` | `c9c08971207f3b52dcdada7938f164c1b2533c701ee1039b8fe585ec2114067d` / `91606aa10abd7d3450b844737f273707b85dd4370ec5b0ee678d3be061379cd4` / `ca5df2edf4658e695dd1dde5995a3580fcd8eca497714ddab2afede519ac65b2` |
| `CONTROL.xml`: DEGRADED / MOUSE_HANDOFF / COUNT / COUNT_X11 / MAP / MAP_X11 | `ca316aab93f08debd203d549532f995d284ddebd1bc4f17e0dddce6c072833c3` / `0d4896ff975a60ed637c534e5775049d204dbdc61f8fff5ea0f16f52eeda2720` / `d3c8efd17a9543b774da0102964434b01613399c82018a0c9416f9b51ffa03dc` / `4e8a1f9fc4e1641b14d3abf86e88680cb5e47a9ef00a1aee9e530353df65005e` / `92a342735d5933683b4513753653c0d54fb30536cb6931637616f5bfccf86668` / `0fcfe42af50194bf81baeee5e356306afeab561d8cf9ec115e1705ef21b74f54` |
| `INSTALLED.xml`: DEGRADED / MOUSE_HANDOFF / COUNT / COUNT_X11 / MAP / MAP_X11 | `5eb275ab045ef2c2f769c7cf852d6f94565d064ecba8cb40042764e7b4dbd082` / `f5261c9625dff471ad744a1bb302597e4f6057a3ddec8604f16c270ca9b4c152` / `f345923382b193bf737f30c119d8355768bce72a17005d5fee4c90fc8b463736` / `93ab12028b9d715f276941d3531fcb8faa4cbbd0b9b196a951a8c33ff64f7776` / `a178916c7fde5af1303b1e601ceaf67ebd5907c84b5f8d0eebb2798eb0f1ccdd` / `b9232994f531e79fff685de266b2a8a023ee7585c1f445fe0b693ad756d08022` |
| `INSTALLED.xml`: PICKER / PICKER_X11 / INPUT / INPUT_X11 | `930a54c116c6cdc70943ff607eecd47075eb67acd44968c2c410945f617d9814` / `f42cc6b6d2a4f390a35eeb3b42696873a7f562a60ed3d7de43deb146d76851eb` / `a3b55bb25a2e21ae6a0abe1eab16eb50b2c8daf201cbd6ba10a1a7f802180270` / `c9bdf3eafa2f20f963d93b086ac65573645066c796365541dd059280d9d90aec` |
| `CONTROL.log` / `INSTALLED.log` | `e4646848b5d1fb55ab5d248ccd0d649542fcd3bc1ceb2342d027206aca2bb3d5` / `b20142e38ba293388cd443eabbef19ecba80f7493eb80efa357de971bf460c82` |
| `REPACK.log` / `CONTRACT` (`contract-check.log`) | `8917b94bbc25b1254da6536c123344df0e25c0f92c4cabf925d5f34ac855141b` / `5dd3575b27289e6626e89e33118c62c1ca1b29ebdda7f4391c7b9676197c6a77` |
| `steps.log` / `environment.txt` / `PACKAGES.log` | `1ea2ca4b6076c2a673a8fa29b4e5b390c9ed0fb53590e5ddde70bdb8c93992dc` / `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` / `4079db5bd5e71afcbc799ebd108765bd0cef5fcefb31c15610dcd608057ca7a4` |
| `A.log` / `vm-serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | `90260155b384a9bd5559d428cce89565f714d65a8098954528863e3b5f1cfb2f` / `3545d32ec04f0472c8b5f0b2037349733c42517d4ca729b1afc593408651b093` / `2b0462fb62db1afc6f2f75b7d21e73f6da53ebde3b9938271672823517a4fb99` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
