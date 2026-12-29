# ThinkCentre · P1 · Диагностика недоступного участника и отказов DNS перед R3 (итог: PASS по полноте диагностики)

**Итог: PASS (только полнота диагностики).** Восемь отказов подготовки поколения Xray
(`xray_restart_required`, раздел `dns`) произошли в первые 677 с окна 08:05:45–08:42:41 UTC
и после 676,490 с не повторялись. Переход в `DEGRADED` в строгом окне зафиксирован на
1 309,613 с (за 6,387 с до границы 1 316 с), восстановление — через **21,445 с**;
ближайшая предшествующая попытка подготовки была за 633,123 с до перехода, последующих
попыток и смен поколения нет. Новое 20-минутное наблюдение (09:02:04–09:22:06 UTC) показало
два кратких `DEGRADED` (18,428 с и 40,418 с), **без единой попытки сборки/подготовки, без
смены поколения, без замены участника и без изменения профиля**: один и тот же участник
дважды стал недоступен и дважды восстановился (второй отказ после восстановления —
`failed_again_after_recovery=1`). Причинная связь отказов DNS-подготовки с последующей
недоступностью участника не установлена; совпадение по времени её не доказывает.
`READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
`update_started=false`, `install_possible=false`; шлюз только читался.

| Поле | Значение |
| --- | --- |
| job_id | `p1-mobile-r3-dns-trace-2026-12-29-29b405d2` |
| task_sha / task_sha256 | `7bc043e7d948824e3da5323c563ed0638743e7be` / `ef096b0fab0d1cc128727396c5f7f55deec8c0b292d5e728f84aac34b706b66a` |
| candidate / parent | `29b405d27219d566e52e91b0a01519ff2f60d0ef` / `58dd987f128c10b22d4bed8d336724ab2349d412` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/mobile-r3-dns-trace-20261229` / `9916981891b8f7bbd2428cf5226ecdd53e6ef2d0ecc7326ad1a197e39a28bbaf` |
| candidate_tar / parent_tar | `b7af218b9e5bb7f703358d185b9bd23b17d6e0404661c8b6d15db04673ce234e` / `5bb7f7cf034dc32af2ef46348b093254f2ce86a2eafa8e9f629ab57e295f7afe` |
| files / delta / names | `cbeb6e10…` (3 файла) / `b5961d74…` (`src/xgw/watch/status.py`) / `3ece6640…` (38) |
| prior_report_sha / MD / JSON | `1eaccffc3ac13e3a36cd281ef46d6ffe2a1afcf9` / `e17e8dd93810f94eb4b2c07844673b1fb2a85fc78ddbcc2d432ba33cc36c4f94` / `2231aa63dbab64477b3ca4fe4d3382014e2e581cf7c04eaecc1050c3b4218ba5` |
| Время | `started_at_utc=2026-12-29T09:01:20Z`, `finished_at_utc=2026-12-29T09:23:24Z` |

## Привязка, входы, контракты

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `29b405d2…`;
  от цели `0←87`, от R2-основы `cf36f302…` — `0←27`. Кандидат меняет только
  `docs/helpers/rotation_journal.py`, `tests/test_release_health_watch.py`,
  `tests/test_rotation_journal.py`; поставка относительно R2 не менялась (только
  `status.py`). Бандл, `candidate.tar`, `parent.tar`, карточка и отчёт преддопуска
  `1eaccffc…` сверены; код диагностики оставлен во временном дереве и удалён после работы.
- **INPUTS=PASS:** `baseline.tar.gz` R2 `2adffdd9…`, `candidate.tar.gz` R3 `9a4f7fac…`,
  `candidate.tar` `b7af218b…`, `delta`, `names`, `prior.xml` `5ed4089e…` (JUnit преддопуска
  58dd987f); `sources.sha256` `566a13e3…`. Оба архива совпали с принятыми хешами.
- **CONTRACTS=PASS:** **431/431** за 8,80 с, без пропусков; группы: health_watch 142,
  stable_health 92, measured_health 38, systemd_recheck 18, archive_window_readiness 53,
  rotation_journal 37, window_archives 33, backup_window 18. Три новых случая
  `failure_timeline` (валидная связка переходов и секций без деталей; отбрасывание
  невалидных переходов и строк вне вызова; обязательность обоих параметров) и расширенный
  тест `--member-history` прошли; старый `timeline` сохраняет прежний формат.
  `contracts.xml` `05ecd69a…`, журнал `3b85372f…`.
- **PRIOR_XML=PASS:** 428/428 прежних случаев; ключи совпали с новыми 431 минус 3 новых
  `failure_timeline`; CLI-регрессия в обоих наборах.
- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1`; только `status.py`;
  `DELTA-R2-R3.log` `848dd8d5…`.
- **LIVE_COUNTS=OBSERVED:** фактические **3/58**, в `nodes` — **5/243**, `match=false`,
  `HEALTHY`; `live-counts.json` `c76fe426…`.

## HISTORY = PASS (RC=0; 08:05:45–08:42:41 UTC, 2216 с)

История доступна и покрывает всё окно: 295 записей, `outside_records=0`,
`records_without_timestamp=0`, 215 записей с временем; окно 2216 с; `invalid_json=0`.
- **Первые 1 060 000 000 мкс:** прежние 215 записей и 8 отказов согласуются с историей —
  все 8 отказов `generation_prepare_failed` лежат на 213,132 / 425,817 / 453,253 / 520,921 /
  585,749 / 614,968 / 654,230 / 676,490 с; все 19 событий `timeline` (8 `build_started`,
  8 отказов, 3 `build_discarded`) укладываются в первые 677 с. После 676,490 с новых
  отказов подготовки и новых событий сборки нет.
- **Границы:** строгое окно начинается на 1 062 000 000 мкс и заканчивается на
  1 316 000 000 мкс. Переход `HEALTHY → DEGRADED` — на **1 309 612 664 мкс** (внутри
  строгого окна, за 6,387 с до его границы); обратный переход `DEGRADED → HEALTHY` — на
  **1 331 057 855 мкс** (через 15,058 с после границы окна). Интервал до восстановления —
  **21,445 с**.
- **Сопоставление с подготовкой:** ближайшая предшествующая попытка — `build_started`
  671,404 с и `generation_prepare_failed` 676,490 с (`xray_restart_required`,
  `sections=["dns"]`, `unclassified_section=false`), то есть за **633,123 с** до перехода;
  последующих попыток подготовки до конца истории нет. `generation_changed=0`,
  `rotation_committed=0`, замен участников нет. Смена поколения отсутствовала.
- Агрегаты: `build_started=8`, `generation_prepare_failed=8`, `build_discarded=3`,
  `build_finished=0`, `generation_changed=0`, `rotation_committed=0`,
  `rotation_build_error=0`; все 8 отказов — `xray_restart_required`, раздел `dns`;
  `unclassified_records=0`; `related_changes` и `rotation_apply` — нули.
- `failure_timeline` (разрешённые поля): 8 записей
  `{event, offset_us, reason, sections, unclassified_section}` и 2 записи
  `{event, offset_us, previous, current}`; исходные тексты, идентификаторы и детали не
  публикуются. `history/result.json` `ac6af79a…`, `evidence.sha256` `637140fc…`.

## TRACE = PASS (RC=0; 09:02:04–09:22:06 UTC, 1202 с)

Новое 20-минутное наблюдение, только полные измерения для вывода о восстановлении.
- **Чтения:** 56 complete, 25 checkpoint, 40 repeat (всего 121 запись); последний complete
  и последнее чтение — `HEALTHY`, **3 живых / 0 мёртвых / 0 неизмеренных**, 58 запасных
  (`last_scan_ok_or_slow=50/total=58`), `elapsed_s=1200`. `completed_states`: HEALTHY 53,
  DEGRADED 3; `completed_decisions`: `state_not_eligible` 53, `no_plan` 3;
  `checkpoint_failures={"pending":0}`.
- **Состав и профиль:** `roster_transitions=[]` — **смены состава и замены участника не
  было**; профиль не менялся (`changes={}`, `distinct=0/0`), сборок 0, смен поколения 0,
  попыток подготовки 0, применений 0. Недоступных complete-чтений 3, различных
  недоступных участников 1; `unavailable_with_profile_changes=0`. Период покоя: максимум
  **549,999 с**, текущий 79,999 с, 2 сброса.
- **Восстановление и повторы:** события `alive_to_dead=2`, `dead_to_alive=2`,
  `failed_again_after_recovery=1` — один и тот же участник дважды выпадал и дважды
  восстанавливался; замены участника не было. Переходы: `DEGRADED` на 474,347 с →
  `HEALTHY` на 492,775 с (**18,428 с**); `DEGRADED` на 1 070,369 с → `HEALTHY` на
  1 110,787 с (**40,418 с**). По полным чтениям: DEGRADED на 480 с и 1080 с
  (2 живых / 1 мёртвый / 0 неизмеренных), HEALTHY на 500 с и 1120 с (3/0/0).
- **Сопоставление с подготовкой:** во всём trace-окне `build_started=0`,
  `generation_prepare_failed=0`, `generation_changed=0`, `rotation_committed=0`,
  `build_discarded=0`; ближайших предшествующих и последующих попыток подготовки нет,
  смены поколения нет. Оба `DEGRADED` — без связи с подготовкой Xray/DNS.
- Журнал: 121 запись, окно 1200 с; `outside_records=0`, `records_without_timestamp=0`;
  `related_changes` и `rotation_apply` — нули. `trace/result.json` `83e46a37…`,
  `evidence.sha256` `908e3b0c…`.

## Выводы диагностики

1. **Отказы DNS-подготовки** (8 из 8 — `xray_restart_required`, раздел `dns`) имели место
   только в первые 677 с исторического окна (08:05:45–08:17:02 UTC), в период наблюдения
   до строгого окна; поколение не менялось, сборки отбрасывались, применений не было.
2. **Переход в DEGRADED в строгом окне** (1 309,613 с) произошёл значительно позже
   последнего отказа подготовки (676,490 с) и без последующих попыток подготовки; через
   21,445 с состояние вернулось в HEALTHY. Связь с DNS-подготовкой по журналу не
   подтверждается; совпадение времени причинной связи не доказывает.
3. **Новое наблюдение** показало повторяемость именно недоступности участника: два
   `DEGRADED` без каких-либо сборок/подготовок/смен поколения/замен/изменений профиля;
   один и тот же участник восстановился оба раза, второй отказ произошёл после
   восстановления. Это указывает на сетевую/узловую доступность участника, а не на
   подготовку Xray; точная причина недоступности без дополнительных проб и идентификаторов
   не устанавливается (и не запрашивалась).
4. **Ограничения доказательств:** журнал покрывает границы истории (295 записей, oldest
   2203,47 с / newest 15,84 с на момент чтения, `outside_records=0`); в trace — 121 запись
   на 1200 с. Идентификаторы и тексты событий не публикуются, поэтому конкретный участник
   обезличен; причинно-следственная связь «DNS-подготовка → недоступность» не доказана.
   `READINESS=NOT_RUN`; преддопуск 58dd987f не повторялся.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B1.log` / `B2.log` / `C.log` | `5428045e…` / `4afa8ed7…` / `5624448d…` / `27d79f98…` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `05ecd69a…` / `3b85372f…` / `41997bb7…` |
| `DELTA-R2-R3.log` / `live-counts.json` / `sources.sha256` | `848dd8d5…` / `c76fe426…` / `566a13e3…` |
| `history/result.json` / `history/evidence.sha256` | `ac6af79a…` / `637140fc…` |
| `trace/result.json` / `trace/evidence.sha256` | `83e46a37…` / `908e3b0c…` |

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `CONTRACTS=PASS` 431/431,
`PRIOR_XML=PASS` 428/428, `DELTA_R2=PASS` 766/1, `LIVE_COUNTS=OBSERVED` (3/58 против
5/243), `HISTORY=PASS` (295 записей; 8 DNS-отказов только до 676,490 с; DEGRADED на
1 309,613 с, восстановление через 21,445 с), `TRACE=PASS` (56 complete; два DEGRADED по
18,428 с и 40,418 с; 0 сборок/подготовок/смен поколения/замен; тот же участник
восстановился дважды). `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`. Результат передан
для решения по следующему шагу; для установки R3 нужны отдельное согласование владельца,
новое строгое окно и свежая проверенная копия.
