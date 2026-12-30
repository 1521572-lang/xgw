# ThinkCentre · P1 · Преддопуск R4 на установленном R2 (итог: BLOCKED — строгое окно остановлено участником)

**Итог: BLOCKED.** Контракты **480/480** (`PRIOR_XML` 462/462, 18 новых), архивы R2/R4 и
дельта **766/7**, раскладка пары **636/629/7**, снимок R2 — **3/58** по спискам при
**5/243** в `nodes`, `HEALTHY`. **Пассивное наблюдение PASS:** `OBSERVATION RC=0`, 1 082 с,
109 чтений (45 complete, 13 checkpoint, 51 repeat), два эпизода недоступности (80,0 с и
320,01 с) с восстановлением, 0 смен состава/замен, максимум покоя профиля **306,605 с**
(≥300), последний complete — `HEALTHY` 3/0/0, idle, запасные 58 (41 OK/SLOW). Но **строгое
окно с нуля остановлено на 40,033 с из 300**: `READINESS RC=3` за 67 с,
`blocked_by=[XGW_GATEWAY_NOT_HEALTHY, XGW_MEMBERS_UNAVAILABLE, XGW_WATCHDOG_INCOMPLETE]`,
`reload_pending_only=false`; в строгом окне снова недоступен один участник (2/1/0,
`DEGRADED`), follow-up подтвердил тот же `dead=1`. Установленное дерево при этом совпало с
R2: **636/636**, с R4 — **629/636**, изменено 7, `code_only=false`, 10/10 юнитов,
`systemd` 5/5 дважды `STABLE`. **`HOST_READY=BLOCKED`, `OVERALL=BLOCKED`**; ожидание не
повторялось. Рабочий шлюз не изменялся: `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
`update_started=false`, `install_possible=false`, `DIRECTORY=NOT_RECHECKED`,
`prior_directory=TWO_CONFIGURED`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-gui-subscription-readiness-2026-12-30-aae69cd1` |
| task_sha / task_sha256 | `eb13e8133cd4f8a14d5a2f23d065edca2afb03c1` / `0c8c3b811d940ec11cf041451e3891ca1633e96bdf857f83c2fe49fdaf817304` |
| candidate / parent | `aae69cd148c6dd0e71151812dfbb5b9e71209e9d` / `bd7db5096bd5e89d73625d618e2bc06cd36da648` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/gui-subscription-readiness-20261230` / `777a48545ed24c791b8ea3400983d8e122396e7ef38ec46d20b378e789fcf819` |
| candidate_tar / parent_tar | `d1fc6c9f69221ea4c77bc493f2a135de03cff25b343692727d5a99d0eef872d4` / `54bc7f71b33dcc5d1afce94c2ff0f91b6f2f92eaeca35a5033b37cb77fa35dd3` |
| prior_report_sha / MD / JSON | `a82f35739424fd4d6124d263b64513a6af682696` / `5a49036d43e45b85d267d190e41568908c51972518c356842e796ddf88acd6ef` / `f166a1f45ecbb721fe2ebb6a256fd3603e01bee30f43eae9aa2681dba7057382` |
| R2 / R4 архив | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` / `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |
| Время | `started_at_utc=2026-12-30T01:23:00Z`, наблюдение `01:24:45–01:42:47Z`, строгое окно `01:42:48–01:43:55Z`, `finished_at_utc=2026-12-30T01:47:08Z` |

## Привязка, входы, контракты, архивы

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `aae69cd1…`; от цели
  `0←107`, от R2-основы `cf36f302…` — `0←47`. Кандидат добавляет только помощник проверки и
  контракты; бандл, архивы, карточка и прежние отчёты (`a82f3573…`, `99d9505f…`) сверены.
- **INPUTS=PASS:** 6 входов — `baseline.tar.gz` (R2) `2adffdd9…`, `candidate.tar.gz` (R4)
  `d26f2038…`, `candidate.tar` `d1fc6c9f…`, `delta`, `names`, `prior.xml` `e3c9967a…`;
  `sources.sha256` `ddb6b578…`.
- **CONTRACTS=PASS 480/480** за 13,11 с: группы health_watch 167, stable_health 92,
  measured_health 38, systemd_recheck 18, archive_window_readiness 53, rotation_journal 43,
  window_archives 51, backup_window 18; **PRIOR_XML=PASS** 462/462 (18 новых — все
  `test_subscription_picker_requires_exact_r2_to_r4_transition[...]`, старые 462 сохранены).
  `contracts.xml` `aba0c79c…`, `contracts.log` `bbfcb201…`, `contract-check.log` `743d5b20…`.
- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=7` (`DELTA-R2-R4.log`
  `c596dc4f…`); 7 изменённых файлов — `src/xgw/gui/listing.py`, `src/xgw/gui/pages.py`,
  `src/xgw/watch/status.py`, `vpn_ui/xgw/backend.py`, `vpn_ui/xgw/catalog.py`,
  `vpn_ui/xgw/overview.py`, `vpn_ui/xgw/sidebar.py`.
- **PAIR_LAYOUT=PASS:** `FILES=636 UNCHANGED=629 CHANGED=7` (R2→R4); `pair.log` `1c4bf9d1…`.
- **LIVE_COUNTS=OBSERVED:** один снимок — по спискам **3 участника / 58 запасных**, в
  `nodes` **5 / 243**, `match=false`, состояние `HEALTHY`. Сводные `nodes` на R2 остаются
  устаревшими; состав по спискам — 3/58.

## OBSERVATION = PASS (пассивное наблюдение, 1 082 с)

- `OBSERVATION RC=0`, `status=OBSERVED`, `start_fresh_check=true`; старт 01:24:45, финиш
  01:42:47; длительность последнего чтения 1 080,01 с; **109 чтений**: 45 complete,
  13 checkpoint, 51 repeat; сбоев checkpoint: `alive=1`, `dead=6`, `pending=0`;
  `completion_gaps=[]`; смен состава/замен **нет** (`roster_resets=0`, `swap_attempts=[]`,
  `last_roster_reset_s=null`); события: `alive_to_dead=2`, `dead_to_alive=2`.
- **Эпизоды недоступности (оба восстановлены, решения `no_plan`):**
  1. 80,0 с: первый `dead` на 300,0 с, последний 370,0 с, восстановление к 380,0 с,
     4 чтения с недоступным, `eligible_spares=40`, `eligible_paths=32`;
  2. 320,01 с: первый `dead` на 370,0 с, последний 640,0 с, восстановление к 690,01 с,
     13 чтений с недоступным, те же 40/32.
  Максимум одновременно недоступных — 2 (на 360–370 и 600–610 с), минимум живых — 1;
  неизмеренных — 0.
- **Профили/покой:** `profile_activity`: `current_s=306,605`, `longest_s=306,605`,
  `required_s=300`, `builds=2`, `resets=3`, `samples=109`, `changes={}`,
  `unavailable_complete_reads=16`, `unavailable_distinct=2`,
  `unavailable_with_profile_changes=0`, `distinct={members:0,spares:0}`; предел 5 400 с.
- **Чтения:** 45 complete (16 с недоступным, 29 без замечаний), 13 checkpoint (6 с
  недоступным, 5 без замечаний; `assembly_not_idle=2`, `assembly_only=2`,
  `healthy_with_issues=2`), 51 repeat (18 с недоступным, 33 без замечаний); HEALTY-записей
  29, DEGRADED — 16; решения: `state_not_eligible=29`, `no_plan=16`.
- **Последний complete = последнее чтение:** 1 080,01 с; `HEALTHY`; участники **3 живых /
  0 мёртвых / 0 неизмеренных**; idle, `decision=state_not_eligible`, `eligible_spares=40`,
  `eligible_paths=32`, `other_paths=31`, watchdog `complete`, замечаний нет; запасные 58
  (41 OK/SLOW).
- **Журнал окна:** 111 записей, span 1 070,3 с; 2 `build_started`, 2
  `generation_prepare_failed` (`xray_restart_required`, раздел `dns`), 1 предложение
  рейтинга, 0 замен/смен поколения/ротации; переходы `DEGRADED` 287,854 с → `HEALTHY`
  683,636 с (длительность 395,782 с); сбой подготовки на 225,192 с и 759,843 с.
- `observe/result.json` `58a09aa1…`, `read.log` пуст (`e3b0c442…`), `rc.log` `1e7da178…`,
  `start` `84912cf1…`, `end` `c5cf7cb4…`, `observe.sha256` `28c5e1dc…`.

## READINESS = BLOCKED (RC=3, 67 с; строгое окно с нуля)

- Переход между проверками: **1 с** (наблюдение завершено 01:42:47, строгое окно начато
  01:42:48; `TRANSITION seconds=1`).
- **Первая причина:** в строгом окне снова недоступен участник — `DEGRADED` 2/1/0,
  `XGW_GATEWAY_NOT_HEALTHY`/`XGW_MEMBERS_UNAVAILABLE`; окно набрало лишь **40,033 с** из
  300 при `measurement_span_s=43,837`; `stable=false`, `reason=XGW_GATEWAY_NOT_HEALTHY`;
  `busy_reads=0`, `idle_resets=0`, `measurement_resets=0`, `unmeasured_reads=0`,
  `completed=2`, `checkpoints=1`, `repeated=2`.
- **`blocked_by`:** `["XGW_GATEWAY_NOT_HEALTHY", "XGW_MEMBERS_UNAVAILABLE",
  "XGW_WATCHDOG_INCOMPLETE"]`; `reload_pending_only=false`; `window_check.state=BLOCKED`,
  `missing_checks=[]`; `daemon_snapshot=current`.
- **`member_followup`:** `OBSERVED`, `measurement=same`, `reads=2`, `elapsed_s=10,0`,
  `checkpoint_failures={dead:1}`; ближайший complete — `DEGRADED` 2/1/0, `issues` те же,
  `dead` возраст 6,9 с, `decision=no_plan`, idle, запасные 58 (41 OK/SLOW),
  `eligible_spares=40`, `eligible_paths=32`; follow-up не меняет блокировку.
- **`health_window`:** `required_s=300`, `observed_s=40,033`, `measurement_span_s=43,837`,
  `longest_idle_s=40,033`, `stable=false`, `reason=XGW_GATEWAY_NOT_HEALTHY`,
  `completed=2`, `checkpoints=1`, `repeated=2`, `busy_reads=0`, `idle_resets=0`,
  `measurement_resets=0`, `unmeasured_reads=0`.
- **`window_check`:** `state=BLOCKED`, `missing_checks=[]`, `reload_pending_only=false`.
- **`systemd_recheck`:** `state=STABLE`, `changed_units=[]`, `pending_before=0`,
  `pending_after=0`; оба чтения `checked=5`, `confirmed=5`, drop-ins/fragment/reload/
  unconfirmed пусты.
- **Установленное дерево (`installed`):** `state=BASELINE`, `expected=636`,
  `matched_baseline=636`, `matched_candidate=629`, `changed=7`, `code_only=false`,
  `missing=0`, `extra=0`, `drift=0`; 7 изменений — те же из `delta`.
- **Юниты/ярлыки/комплект:** `registered_units`: `expected=10`, `matched=10`, различий
  нет; `desktop_entrypoints`: `desktop_file=MATCH`, `launcher=MATCH`;
  `session_desktop_entrypoint=MATCH`; `systemd.checked=5`, `confirmed=5`;
  `release_bundle`: `source=VALID`, `target=MATCH`, `version=1.0.9`.
- Снимок строгого окна: `DEGRADED`, 2/1/0, `ready=false`, причины те же, возраст 17,2 с
  (`fresh`), `dead` возраст 0,4 с, watchdog `checks`, idle, запасные 58 (41 OK/SLOW).
- `ready/result.json` `7b2a4466…`, `read.log` `c2924d61…`, `rc.log` `7f2ac9e0…`,
  `start` `bb40241c…`, `end` `b542ccb5…`, `ready.sha256` `8418b642…`; C-журнал `271c2975…`.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `CONTRACTS=PASS` 480/480,
`PRIOR_XML=PASS` 462/462, `DELTA_R2=PASS` 766/7, `PAIR_LAYOUT=PASS` 636/629/7,
`LIVE_COUNTS=OBSERVED` (3/58 против 5/243, HEALTHY), `OBSERVATION=PASS` (1 082 с, 109
чтений, 2 эпизода 80,0 и 320,01 с, покой 306,605 с, 3/0/0 HEALTHY idle),
**`READINESS=BLOCKED`** (RC=3; строгое окно 40,033/300 с, `blocked_by` включает
недоступного участника и нездоровый шлюз; follow-up подтвердил `dead=1`),
**`HOST_READY=BLOCKED`, `OVERALL=BLOCKED`**. Установленное дерево R2 цело (636/636, 10/10
юнитов, systemd 5/5 STABLE); причина блокировки — повторная недоступность участника в
строгом окне, а не файлы, юниты или ярлыки. Ожидание не повторялось. Рабочий шлюз не
менялся: `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`. Для установки R4 нужны отдельное согласование владельца, новая
проверка непосредственно перед применением, проверенная копия и возможность возврата к R2;
`DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`.

## Свидетельства и SHA-256 (полные)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` | `ddb6b57822284ee7ef34c52c5ad41855f989a59f53db6a43bf7d35a2c6987af7` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `aba0c79cc555a1526aa3d110c6a55bb968d57a9a0d56f5b4bb673af940da3c88` / `bbfcb20151c4ff14e0fc232866e195cdb8f026f034e6e8f768b82ddf1ba91039` / `743d5b2055fcb02f13459a5be410c8228e9705dc04ad9e5587ac9070bf6d7097` |
| `DELTA-R2-R4.log` / `pair.log` / `live-counts.json` | `c596dc4f95710a34741890f009c4d1800c18bd9aaffab7331678536176076c9d` / `1c4bf9d118bdb93b751f3c11430ace6e87155c63f41e59e4472268a88bbbc3b5` / `c76fe42605b5ce1ff99469ab9d47118c7f5648719599706802ceeaf1697fccd9` |
| `observe/result.json` / `read.log` / `rc.log` / `start` / `end` | `58a09aa1eba6f0492193193ec7e4a6d33308e907a8d86fcd9d73251484e3ff57` / `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` / `1e7da17883205d99a696ae62b9919aac436257fd6cdb27953134d89bd5257a14` / `84912cf1ebaf0d108580ed0d6a03ab3837ed191ca898e765cb6873da813049c0` / `c5cf7cb4964f5ef253f413fee72b007fd2a40a9b2fa917ddd8a36f34fb831f8d` |
| `ready/result.json` / `read.log` / `rc.log` / `start` / `end` | `7b2a44660308aba7085d54b4d8d862a618dcdca89628dddb32c7e3e97edb070e` / `c2924d6103db677b0a7b8540614698af52b6d8677a215921e711886388da7ff1` / `7f2ac9e085addef228974f4836a8b6a2ca85b36ea98f78dc5345a3043ede6442` / `bb40241c2e34c0eade092c4883591ab38fecb93471ab1b32e7155f7cc6fb4a5a` / `b542ccb5b0f31ab069fbabf45fd84638d8e408cc5bf51ec4c268c0a4ff27492d` |
| `observe.sha256` / `ready.sha256` / `transition.log` | `28c5e1dc86599edb93b2b2a5b1607b9b577e269d761b0fd2587cb6cbe19b7f86` / `8418b642a4b33490d30fec6af0d8c29a7704f4ff2f2aaf00b07702f14bec4da8` / `fc22732286780fcf0f51fc50c5257ea61674e504abb55a641dc8564c0e0347b1` |
| `A.log` / `B1.log` / `B2.log` / `C.log` | `7f313e96d74f914ced3293c585166e7733b683856c6ddde38c212b4d4b6ed131` / `791740bc931312e4463a0715787f0544ca1feafc0d3429cfbe8db6a3d1c700f4` / `41bb9dd148281e06c70d65bea3cedbca671c169a80d056d33852fd36af63943c` / `271c2975db3d518b73891fd1a26a73bca707dc2692f6e6d82659d091c8e25b23` |
