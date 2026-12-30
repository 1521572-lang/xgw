# ThinkCentre · P1 · Проверка пары R2 и R5 и сверка отчёта отката (итог: PASS)

**Итог: PASS.** В одноразовой офлайн-VM проверены **576/576** контрактов (552 прежних + 24
новых): **TARGET 576/576 за 62,77 с**, `CLI_REGRESSION=PASS`, 18 сценариев R4 и 24 сценария
R5, включая `r4_for_r5`, `r5_for_r4`, `both_pickers`, `wrong_base`, `r4_sidebar`,
`foreign_sidebar`, `wrong_units`, `prior_block` и др.; **`PRIOR_XML=PASS 552/552`** — все
прежние ключи совпали. `REPORT_REVIEW=PASS`: прежние проверки Git в отчёте отката
фактически выполнены и прошли (122/62 для родителя, 123/63 для кандидата); в прозе отчёта
ошибочно указаны 106/46 (скопированы из отчёта R4) — только текстовое расхождение, не
затрагивающее код, тесты или архивы. **27/27 файлов** прежнего `SHA256SUMS` подтверждены
(`SHA256SUMS` `b868562d…`), AUDIT/SYSTEM/TARGET и исходники совпали. В новой VM:
`DELTA_R2` 766/7, `DELTA_R4` 766/1, **`PAIR_LAYOUT=PASS FILES=636 UNCHANGED=629 CHANGED=7
R4_TO_R5=1`**, **`R4_AS_R5=REJECTED`**; `SHUTDOWN=PASS` (`QEMU_RC=0`), образ-основа
`56c6af44…` не изменён. Рабочий шлюз не затрагивался.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-r5-pair-2026-12-30-370418b0` |
| task_sha / task_sha256 | `b3761657d3733bd9652a1c010da9df23c52cf469` / `0830c9024d8e5c3d0041699d53d8a5f4ed8487104b27310ebfff5e84d0604dba` |
| candidate / candidate_sha | `370418b0ece3185c90b64be255482cd414a59511` / `370418b0ece3185c90b64be255482cd414a59511` |
| parent | `63330a0b4baa4cc22de64bd60e3319e4f3c220f6` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-r5-pair-20261230` / `bc9789fc647105340e151c28db189fcc6d0ae73e3e18cdebd7d569b8e7099579` |
| candidate_tar / parent_tar / files | `7cc000ce…` / `8cdc0d2f…` / `8457be56…` |
| helper / tests | `7353560a…` / `396ca080…` |
| delta / delta4 / names | `eee1e64b…` / `a7019aef…` / `5c363e68…` |
| prior rollback report (MD/JSON) | `10711fc7f9d4addd2753e51e2b592b9693cc06f0` / `46dcd7ee…` / `8e725405…` |
| prior chain report (MD/JSON) | `67477abbeb553bc166d58e08dad152ed45578ed8` / `c97c83f1…` / `06328cd0…` |
| prior contracts report / XML | `df7906be3035554028eb40f20d522dffa0cff06d` / `aca0d4ed…` (552) |
| R2 / R4 / R5 архивы | `2adffdd9…` (2 231 692 Б) / `d26f2038…` (2 232 428 Б) / `d2024c2c…` (2 233 002 Б) |
| R4 / R5 sidecar | `cc11330e…` / `6cb70bbf…` |
| sidebar R2 / R4 / R5 | `0fa5c5ca…` / `9714079c…` / `a835b2d5…` |
| Время | `started_at_utc=2026-12-30T22:13:00Z`, VM `22:33:27–22:37:47Z` (260 с), гость `22:35:41–22:37:35Z`, `finished_at_utc=2026-12-30T22:39:48Z` |

## Привязка и входы

- **PIN=PASS, TARGET_HEADS=MATCH:** цель — `30bff0ad…`; ветка кандидата — `370418b0…`,
  родительская ветка отката — `63330a0b…`; от цели `0←123`, от R2-основы `cf36f302…` — `0←63`
  (родитель: `0←122` / `0←62`). Бандл, архивы, прежние отчёты и 8 контрольных пар
  (`R3`/`R4`/`R5`, `packed-order`, `no-plan`, `mobile`) сверены; `PINS` сошлись.
- **INPUTS=PASS (11):** `baseline.tar.gz` (R2) `2adffdd9…`, `candidate.tar.gz` (R5)
  `d2024c2c…`, `candidate.sha256` `6cb70bbf…`, `reference.tar.gz` (R4) `d26f2038…`,
  `reference.sha256` `cc11330e…`, `candidate.tar` `7cc000ce…`, `delta`, `delta4`, `names`,
  `prior.xml` `aca0d4ed…` (552 случая); `sources.sha256`
  `2897a8f050575f440c44550af8f3c3738fb0170944c523f72e826a239fa39629`.
- **ENVIRONMENT=PASS:** использован подготовленный образ Qt `56c6af44…` без установки
  дополнительных пакетов стенда; манифест окружения
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; тестовая VM —
  `-nic none` (только `lo`), вход только для чтения, новый instance-id.

## Сверка отчёта R5 (REPORT_REVIEW=PASS, одно текстовое расхождение)

- **Исходные проверки Git выполнены.** Сохранённый `A1-card.sh` побайтно совпадает с блоком A
  карточки (`ac932d4a…`), `A.log` (`7aa457a0…`) завершился успешно, включая `code.bundle is
  okay` и `PINS`; в нём нет эха `rev-list`, но проверки в скрипте — `test "$(git rev-list
  --left-right --count "$target...$code")" = "0 122"` и `... "$source_r2...$code" ... "0 62"`.
  Повторная сверка сейчас: **родитель 122/62, кандидат 123/63** — требования карточки
  выполнены.
- **Расхождение:** в прозе отчёта `10711fc7…` указано «`0←106` / `0←46`» — это значения из
  предыдущего отчёта R4 (`work-p1rollback2`), ошибочно перенесённые в текст; фактические
  проверки и артефакты — 122/62. Код, тесты, архивы и выводы не затронуты; прежний отчёт не
  редактировался.
- **Хеши исходников:** `release_web_rollback.py` `83f3b320…`, `release_subscription_prefix.py`
  `abe6c420…`, `AUDIT.log` `5f52edbe…`, `SYSTEM.log` `4f49d45a…` — совпали; `AUDIT`/`SYSTEM`/
  `TARGET`/`SYSTEM.xml` совпали с прежним отчётом.
- **Прежний `SHA256SUMS`:** файл сохранён, 27 строк, 27 файлов; все 27 проверены
  `sha256sum --strict -c` (`SHA256SUMS` `b868562d…`); все 27 хешей присутствуют в прежнем
  отчёте (MD и JSON). Хеш самого `SHA256SUMS` в прежнем отчёте не публиковался — отмечено
  отдельно; доступен приватно.
- **Три хеша до проверки отката:** `67477abb…` / `c97c83f1…` / `06328cd0…`
  (packed-order); сам отчёт отката — `10711fc7…` / `46dcd7ee…` / `8e725405…`.
- **Прочее:** `sources.sha256` `2249d71c…` (исходный файл packed-order после очистки pin
  недоступен; хеш подтверждён по архивному отчёту и составу 29 входов);
  `packed.sha256` `e1b15479…` и `results.sha256` `f8b06f19…` перепроверены по сохранённым
  файлам — совпали.
- **Происхождение окружения:** подготовительная VM отката ставила 16 пакетов через `apt` из
  репозиториев Ubuntu (`prep-inner.sh`; `APT_UPDATE_RC=0`, `APT_RC=0`; 613 с), тестовая VM
  работала без сети (`-nic none`). Карточка отката требовала локальный снимок/кеш — это
  процессное отклонение, зафиксировано; в текущей задаче сетевая подготовка **не
  повторялась**, использован чистый образ Qt.

## CONTRACTS (576/576) и PRIOR_XML (552/552)

| Группа | Случаев |
| --- | --- |
| `test_release_health_watch` | 214 |
| `test_release_stable_health` | 92 |
| `test_release_measured_health` | 38 |
| `test_release_systemd_recheck` | 18 |
| `test_release_archive_window_readiness` | 53 |
| `test_rotation_journal` | 43 |
| `test_release_window_archives` | 75 |
| `test_release_backup_window` | 18 |
| `test_rotation` | 21 |
| `test_daemon` | 4 |
| **Всего** | **576** |

- **TARGET 576/576** за 62,77 с, `CONTRACTS RC=0`; `CLI_REGRESSION=PASS`
  (`test_release_stable_health::test_cli_passes_wait_for_members`).
- **18 прежних R4-сценариев** (`test_subscription_picker_requires_exact_r2_to_r4_transition`),
  **21 мобильный**, **24 новых R5** (`..._r2_to_r5_transition[...]`): `none`, `wrong_base`,
  `wrong_candidate`, `non_strict`, `mixed_modes`, `wrong_path`, `status_only`,
  `extra_change`, `wrong_layout`, `renamed`, `incomplete_install`, `wrong_units`, `bundle`,
  `mixed_install`, `code_only`, `incorrect_overlap`, `wrong_delta`, `prior_block`, `r4_for_r5`,
  `r5_for_r4`, `both_pickers`, `base_sidebar`, `r4_sidebar`, `foreign_sidebar`.
- **PRIOR_XML=PASS 552/552:** прежний XML `aca0d4ed…` (552 случая, все passed), ключи равны
  новому набору без 24 R5-случаев; 10 групп совпали; `CLI_REGRESSION` входит в прежние 552.
- Новый режим подтверждает отказы при обеих перекрёстных подменах R4↔R5, двух флагах,
  неверных исходном/новом sidebar (включая R4 как R5), неполной установке, неверном числе
  юнитов, несоответствии комплекта и прежнем блокирующем признаке; установочные проверки
  используют подменённые данные.

## DELTA и PAIR_LAYOUT

- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=7`.
- **DELTA_R4=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1`.
- **PAIR_LAYOUT=PASS:** `FILES=636 UNCHANGED=629 CHANGED=7 R4_TO_R5=1`; sidebar R4
  `9714079c…`, sidebar R5 `a835b2d5…`; **R4_AS_R5=REJECTED** (`unexpected subscription
  sidebar` при подстановке R4-пары с ожиданием R5).
- **R4/R5 sidebar:** R2 `0fa5c5ca…`, R4 `9714079c…`, R5 `a835b2d5…`.

## SHUTDOWN и границы

- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=260`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `R5PAIR_INNER_RC=0`,
  `R5PAIR_END_UTC=22:37:35Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не
  изменён.
- **Границы:** только офлайн-VM; без сети (`-nic none`), без `sudo`, без запуска служб,
  nspawn, установки, отката на рабочем шлюзе. Рабочий шлюз остаётся на R2:
  `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`,
  `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
  `update_started=false`, `install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`,
  `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Приватные XML, журналы и пути не
  публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `REPORT_REVIEW=PASS` (расхождение только в
тексте: 106/46 → фактические 122/62; проверки Git выполнены), `ENVIRONMENT=PASS`,
`CONTRACTS=PASS` 576/576, `PRIOR_XML=PASS` 552/552, `DELTA_R2=PASS` (766/7),
`DELTA_R4=PASS` (766/1), `PAIR_LAYOUT=PASS` (636/629/7/1), `R4_AS_R5=REJECTED`,
`SHUTDOWN=PASS`, **`OVERALL=PASS`**. Прежние свидетельства отката подтверждены по
сохранённым артефактам; новый режим точной пары R2↔R5 и отрицательный контроль R4
работают; установка R5 на рабочий шлюз по-прежнему требует отдельного решения владельца.

## Входы (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `baseline.tar.gz` | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| `candidate.sha256` | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `candidate.tar` | `7cc000ce4aecf08ec71c7faee2c1619adeb339e9c2c76f3348a89e70ec8b2a76` |
| `candidate.tar.gz` | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| `delta` | `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` |
| `delta4` | `a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1` |
| `names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `prior.xml` | `aca0d4edc016cb6bd4d9506444968478e1dc82dde3e6fe90733d1e05436dbaa2` |
| `reference.sha256` | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| `reference.tar.gz` | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |

## Выходы VM (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `DELTA-R2-R5.log` | `c596dc4f95710a34741890f009c4d1800c18bd9aaffab7331678536176076c9d` |
| `DELTA-R4-R5.log` | `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `SHA256SUMS` | `afdbc715f77f7a19ea6a626ad56fa16233e75a9e7d84e893178c9d9e51f3f597` |
| `contract-check.log` | `17a4cea64dd55bcc2f7b57eea37027bdbc9db58421f0e346df103d829f4a1b00` |
| `contracts.log` | `e54e78e63c5e66b36607ba96a1680e855af6e7838fa1953117ab59e7ccad6db0` |
| `contracts.xml` | `02cd085e07fa7bfdaa874045749adc925d8577ff152a2b85153e925e2d3b8852` |
| `environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `pair.log` | `b67cf208f29e112db9ca7ebbebdb57f06cea0fb4e5c0f75284f6a2b53059f35d` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` / `prior.xml` | `2897a8f050575f440c44550af8f3c3738fb0170944c523f72e826a239fa39629` / `aca0d4edc016cb6bd4d9506444968478e1dc82dde3e6fe90733d1e05436dbaa2` |
| `contract-check.log` / `pair.log` | `17a4cea64dd55bcc2f7b57eea37027bdbc9db58421f0e346df103d829f4a1b00` / `b67cf208f29e112db9ca7ebbebdb57f06cea0fb4e5c0f75284f6a2b53059f35d` |
| `A.log` / `B.log` / `vm-serial.log` | `260960c3cb00bf5accb84f5165e0a5849d8327f8ceeadc1deb3800026fcb3aea` / `5bfefee93309684c1b6bcdf53537bbdd5482ed67804b396744df3a2a255d6559` / `53b04ac482b84a47632ed5b2e888d38b0c43364ab117985f2f1931ef3b66a2c5` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `de992a6c0f9d1323273d3beba11754527d2a28faca929a76218394bbe8e9dd5b` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| Прежний `A1-card.sh` / `A.log` | `ac932d4a211afb0099651682e4214d527caa75b73c7b698ed2ca2243623ce200` / `7aa457a0875df335ae50b5886d89a17b1982e55927f45dfe5faad4d892c8d21c` |
| Прежний `SHA256SUMS` (27 строк) | `b868562dea5c86efb1db279ee320e522dc2053b1a457a78ad56fe64901d27477` |
| Прежние `AUDIT.log` / `SYSTEM.log` | `5f52edbe1a45e31e58b60cb95c6a098166c56a8e5b908170b999aafba44b51c5` / `4f49d45aea21fd2a5987378e093478fc28812cbca048af12d54cd93b8d4b3243` |
| `release_web_rollback.py` / `release_subscription_prefix.py` | `83f3b320c7648601ae2fe4572ac8d857701bb859ff9f85fd870fee5248936687` / `abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab` |
| `release_archive_window_readiness.py` / `tests/test_release_window_archives.py` | `7353560ae3aaad8beae2b14306110a53a7b44ff0574c341569ece737208bfc6a` / `396ca08077524e9fdbac2fdb46f6449fa1c3572db02b98dceb2f926019bc53e6` |
| `packed.sha256` / `results.sha256` (packed-order) | `e1b15479398211fd064326243de1ffabd09b8a0fcd91fcbf6be24dfbadb39b56` / `f8b06f19246ea67439a00c062d98be0bfa25407978f4d582e6a603136d30dfe7` |
| `sources.sha256` (packed-order, файл удалён) | `2249d71cc73733eaed6d359216d85f2dd259c54d9683dde2e662b606379bb7e9` |
| R2 / R4 / R5 архивы и sidecar | `2adffdd9…` / `cc11330e…`; `d26f2038…` / `cc11330e…`; `d2024c2c…` / `6cb70bbf…` |
