# ThinkCentre · P1 · Подтверждение маршрута сеанса RustDesk на шлюзе и в LAN (итог: PASS только для инструмента и контрактов; живые записи NOT_AVAILABLE)

**Итог: PASS — только для инструмента и контрактов.** Контракты **27/27** (13 новых
`SESSION_EVIDENCE`), снимок шлюза снят однократно и показывает `HEALTHY` 3/0/0,
capture включён локально и в LAN, `zapret2=off`, standalone не заявлен. Однако
подготовленных владельцем приватных записей реального сеанса RustDesk **нет**
(`SESSION_DIR` не задан, файлы `record.json`/`journal.jsonl`/`before.json`/`after.json`
не обнаружены), поэтому C не запускался: `RECORDED_SESSIONS=NOT_AVAILABLE`. Живой
RustDesk через VPN, переключение YouTube и восстановление **не подтверждены**:
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Публичный
сценарий остаётся открытым; `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`,
`HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-rustdesk-session-evidence-2026-12-29-ea2198df` |
| task_sha / task_sha256 | `76d4a3359c399cd4b9639fcb79fc91cb950bf636` / `dcc9b8edde5a295067795ba93acdb78429478a6c63ad77ef3b020f0fbb9bb9f5` |
| candidate / parent | `ea2198df6bbeb535940746db28ffd9ac1755cfa0` / `c4ce53cd0d967feda7626bb744f495c429bf9d0f` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/rustdesk-session-evidence-20261229` / `205d0d0b3b2b5c68ebacbd519f8be440ceb68a49567a1938a10b32cd97ae0919` |
| candidate_tar / parent_tar | `5db5419a65bcb0fc1bcdddc5d88e83394324d1ebe6c4a2b87b9eeef6151ae74f` / `4549add995e2d4d30f85dcdb602575f71a9ae1009d0dd7f2fd8a7da6f1c28fd9` |
| files / delta / names | `a6afee30…` (2 файла) / `b5961d74…` (`src/xgw/watch/status.py`) / `3ece6640…` (38) |
| prior_report_sha / MD / JSON | `b16fb224351d0bb04e033a90b16fd908cc7b3159` / `05382410067deae3166369f311e4e75a7dd309e0cbc063ba7927ea0e27020fc5` / `bbfbaa0b8377ce6bb80990437f23c8a07edbeee8bf532128cf93422c73caccd8` |
| Время | `started_at_utc=2026-12-29T15:21:30Z`, `finished_at_utc=2026-12-29T15:22:52Z` |

## Привязка, входы, контракты

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `ea2198df…`; от цели
  `0←97`, от R2-основы `cf36f302…` — `0←37`. Кандидат меняет
  `docs/helpers/rustdesk_session_evidence.py` и `tests/test_rustdesk_session_evidence.py`;
  поставка относительно R2 не менялась (`status.py`); бандл, `candidate.tar`, `parent.tar`,
  карточка и прежние отчёты (`b16fb224…`, `c2e94d16…`) сверены.
- **INPUTS=PASS:** 6 входов — R2 `2adffdd9…`, R3 `9a4f7fac…`, `candidate.tar` `5db5419a…`,
  `delta`, `names`, `prior.xml` (`9f0c17cc…`, JUnit проверки c4ce53cd);
  `sources.sha256` `006f19a6…`.
- **CONTRACTS=PASS:** **27/27** за 10,90 с, без пропусков; группы:
  `test_rustdesk_session_evidence` 13, `test_zapret2` 2, `test_zapret2_management` 6,
  `test_daemon_main` 3, `test_nft` 1, `test_desync_vpn_control` 2. **SESSION_EVIDENCE=PASS**
  — 13 новых случаев: два места (gateway/lan) и три этапа (before/selective/restored),
  TCP и UDP, обе группы Xray и sing-box; отказ при неоднозначной записи, несовместимых
  снимках, постороннем порте, недостаточных счётчиках и открытом доступе к файлу; правила
  маршрутизации, сохранение выбора VPN, приоритеты устройств, исключение разгрузки ядра и
  потеря zapret2. `PRIOR_XML=PASS`: 53/53 прежних случаев; пересечения имён с новыми нет.
  `contracts.xml` `339a9d21…`, журнал `5e24da3f…`, `contract-check.log` `c1b795d7…`.
- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1` (только `status.py`);
  `DELTA-R2-R3.log` `848dd8d5…`.

## LIVE_COUNTS = OBSERVED (один снимок, 15:22 UTC)

- **Счётчики:** по спискам **3 участника / 58 запасных**, в `nodes` **5 / 243**,
  `match=false`; состояние `HEALTHY`, снимок свежий (`age=10,2 с`), `ready=true`,
  `reasons=[]`; участники 3 живых / 0 мёртвых / 0 неизмеренных; запасные 58, из них 47 с
  последним результатом OK/SLOW; `eligible_spares=47`, `paths=36`, `other_paths=35`;
  `decision=state_not_eligible`; `assembly_state=idle`, `watchdog_phase=complete`;
  `replacement_unavailable=false`.
- **Захват и режимы:** `capture_local=true`, `capture_lan=true`; `zapret2_state=off`;
  `standalone_reported=false`. Активность zapret2 сама по себе не доказывает маршрут
  RustDesk; фактическое значение `routing.rustdesk_direct` по снимку не определялось.
  `live-counts.json` `06890eb5…`.

## RECORDED_SESSIONS = NOT_AVAILABLE; C не запускался

- `SESSION_DIR` не задан; поиск подготовленных владельцем приватных файлов
  `record.json`, `journal.jsonl`, `before.json`, `after.json` в доступных приватных
  каталогах совпадений не дал. Четырёх файлов одного испытания нет, поэтому инструмент
  `rustdesk_session_evidence` на реальных данных не запускался (C не выполнялся).
- Следствие: состояние клиента и подтверждённый маршрут не разделены по реальному сеансу;
  покрытие «до переключения / YouTube + VPN / после возврата» для обоих мест (gateway, LAN)
  и обоих транспортов (TCP, UDP) **не установлено**; успешный сеанс с
  `session=connected` и `route=subscription` не подтверждён. Синтетические материалы
  остаются только в разделе контрактов и публичный сеанс не подтверждают. Публичный
  сценарий RustDesk через VPN остаётся открытым.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B1.log` / `B2.log` | `272e4fe7…` / `4f0b8f34…` / `48c62657…` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `339a9d21…` / `5e24da3f…` / `c1b795d7…` |
| `DELTA-R2-R3.log` / `live-counts.json` / `sources.sha256` | `848dd8d5…` / `06890eb5…` / `006f19a6…` |

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `CONTRACTS=PASS` 27/27,
`SESSION_EVIDENCE=PASS` (13 новых), `PRIOR_XML=PASS` 53/53, `DELTA_R2=PASS` 766/1,
`LIVE_COUNTS=OBSERVED` (3/58 против 5/243, HEALTHY, capture local/lan, zapret2 off,
standalone не заявлен), `RECORDED_SESSIONS=NOT_AVAILABLE` (реальных записей владельца нет;
C не запускался), `OVERALL=PASS` — **только для инструмента и контрактов**.
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`,
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`. Для закрытия
публичного сценария нужны реальные сеансы RustDesk на шлюзе и в LAN с записями
`record/journal/before/after` и подтверждением владельца; для установки R3 — отдельное
согласование, свежий строгий преддопуск, проверенная копия и возврат к R2 при отказе.
