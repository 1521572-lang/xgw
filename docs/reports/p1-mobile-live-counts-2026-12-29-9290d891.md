# ThinkCentre · P1 · Число активных узлов после переноса серверов в «Мобильный интернет» (итог: PASS)

**Итог: PASS — дефект воспроизведён в изолированном дереве и исправлен кандидатом
`9290d891`; регрессия чистая; установленный R2 на чтение сверен с обоими архивами.**
В родителе `ef1021ee` оба новых теста падают ровно на старых числах: сохранённая сводка
показывает **5/2 вместо 3/1** и **5/58 вместо 0/0**; в кандидате оба проходят (`AFTER=0`),
регрессия **185/185**. Исправление — 5 строк в `status.py`: при наличии сводки
`summary.update(members=len(members), spares=len(spares))`, то есть состав берётся из того же
снимка, что и списки, а статистика разбора (`dropped`, `duplicates`, `excluded`) остаётся из
БД; исходная сводка в БД не перезаписывается. Установленное дерево R2 совпадает с R2-архивом
(636/636, 599 с базой, 37 изменений, 0 дрейфа, 10/10 юнитов, комплект 1.0.9). Уточнён
`confirmed_bundle_sha256` отчёта R15: это SHA-256 **базового архива v0.2.0**
(`ae5c6b30…`), а не R2; R2 — `2adffdd9…` (`archive_sha256`/`apply_archive_sha256`, 636/636
файлов). Живой снимок установленного R2 (без кандидата) по-прежнему показывает старую
сводку: фактические **3 участника / 58 запасных**, в `nodes` — **5 / 243**, `match=false`;
это ожидаемое состояние установленного R2 до выкладки исправления, оценка кандидата — по B.
`APPLY=SKIPPED`, `update_started=false`; на шлюзе ничего не изменялось.

| Поле | Значение |
| --- | --- |
| job_id | `p1-mobile-live-counts-2026-12-29-9290d891` |
| task_sha / task_sha256 | `da4ac30b740a381fc18ffa3e7e9de67b65cfb0c7` / `2023d948c283d90de591401b8bad98cf90ef92d7522ca7ccecf321f5d2bd19c2` |
| candidate / parent | `9290d8911fec2ec980c533c20ce78b14cbc8f17f` / `ef1021ee30ed00043e88d4d327949dbb5a099212` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/mobile-live-counts-20261229` / `ba72a304ee9477c769b05d825acfc7f74dd8bacb4a2e93b31a1a80bda6c92273` |
| candidate_tar / parent_tar | `8173e5c743b24ac7e07da4700534765b939352ff0d73ce443b143850b8d9ae48` / `efc576840f0c533e69774a7f51d3828c72bddb10afd455ac0bdc0300656498bc` |
| prior_report_sha / MD / JSON | `b24eb7be6c017abb104a6c5dc82431c687bab46b` / `aafe3467d0a198b70a6fec67a1a424baef673e91cb2c515ab7f83119b48bd7f7` / `6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2` |
| Привязка R15 (преддопуск) | ТЗ `6ae180d775bc12a781b2e054f657c325ceb8b1e4` → отчёт `88ce3a55572c92d27548352baf4ac9191e796dcf` (MD `1f69d477…`, JSON `d14601b2…`) |
| Привязка R15 (установка) | ТЗ `46941787a6e40eac1b5b39e6c545de0e0b947021` → отчёт `b24eb7be6c017abb104a6c5dc82431c687bab46b` (MD `aafe3467…`, JSON `6a8f58dd…`) |
| Время | `started_at_utc=2026-12-29T04:42:02Z`, `finished_at_utc=2026-12-29T04:46:06Z` |
| Архивы | база v0.2.0 `ae5c6b30…` (2 210 773 B); R2 `2adffdd9…` (2 231 692 B) |

## Исходы по фазам

| Фаза | Исход | RC | Первый сбой / факт | Счётчики, SHA-256 |
| --- | --- | --- | --- | --- |
| `PIN` | **PASS** | 0 | нет | отчёт R15 `b24eb7be` и его MD/JSON сверены; `NEXT_STEP`, бандл, `parent.tar`, 2 файла изменений (`status.py`, `test_runtime.py`), 38 имён; `files` `ebebc948…`; `code.bundle` `ba72a304…`; `parent.tar` `efc57684…`; `candidate.tar` `8173e5c7…` |
| `BEFORE` | **PASS** | 1 (ожидаемо) | `tests/test_runtime.py:720` (`members: 5 != 3`, `spares: 2 != 1`); `tests/test_runtime.py:734` (`members: 5 != 0`, `spares: 58 != 0`) | 2 падения из 2 (0 passed, 0 error, 0 skipped); `before.xml` `729bda1c…`; `before.log` `cfd76816…` |
| `AFTER` | **PASS** | 0 | нет | 2/2 passed; `after.xml` `c2edc708…`; `after.log` `977bba90…` |
| `REGRESSION` | **PASS** | 0 | нет | 185 passed, 0 failed/error/skipped; `regression.xml` `dabc21dc…`; `regression.log` `da399854…` |
| `ARCHIVE_DELTA` | **PASS** | 0 | нет | `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=38`; `delta.log` `6ed074ed…` |
| `INSTALLED` | **PASS** | 0 | нет | `CANDIDATE`: 636/636 с R2, 599 с базой, 37 изменённых, drift/missing/extra 0; 10/10 units; бандл `VALID`/`MATCH` 1.0.9; `files.json` `55afead6…` |
| `BUNDLE_FIELD` | **PASS** | 0 | источник установлен | `confirmed_bundle_sha256=ae5c6b30…` = SHA-256 базового архива v0.2.0, не R2; R2 = `2adffdd9…` (`archive_sha256`, `apply_archive_sha256`); установленное дерево 636/636 = R2 |
| `SNAPSHOT` | **OBSERVED** | 0 | `match=false` (установленный R2 без исправления) | `HEALTHY`; фактические `members=3, spares=58`; в `nodes` — `members=5, spares=243`; `snapshot-counts.json` `a37a4d23…` |
| `OVERALL` | **PASS** | 0 | нет | исправление подтверждено в изоляции; установка R2 сверена; на шлюзе ничего не менялось |

## B. Воспроизведение и регрессия (изолированное дерево, фикстуры)

- **Схема:** в копию родителя `ef1021ee` скопирован только новый `tests/test_runtime.py` из
  кандидата; оба прогона — в `env -i` с отдельными `fixture-root`, `home`, `tmp`; сеть,
  рабочий шлюз и БД не затрагивались.
- **BEFORE (родитель, 2 упали как ожидалось):**
  - `test_status_summary_uses_applied_roles_after_mobile_retirement`:
    сохранённая в БД сводка `members=5, spares=2, dropped=6, duplicates=4, excluded=222`;
    применённый состав — 3 участника и 1 запасной; родитель отдал `nodes` со старыми
    `members=5, spares=2` вместо `3, 1`.
  - `test_status_summary_handles_empty_view_and_missing_history`: пустой применённый
    состав (0/0) при сохранённой сводке `5/58`; родитель отдал `5/58` вместо `0/0`;
    при отсутствии истории ожидается `nodes == {}`.
- **AFTER (кандидат):** оба теста прошли. Проверено: `nodes` обновляет только
  `members`/`spares` из применённого состава; `dropped=6`, `duplicates=4`, `excluded=222`
  сохраняются; исходная сводка в БД остаётся прежней (`nodes_summary` не перезаписан);
  строка CLI «Узлов: 3 активных, 1 запасных» согласована со списками; пустой состав даёт
  0/0 с сохранённым `dropped=6`; отсутствие истории — `{}`.
- **REGRESSION (кандидат):** 185 тестов, все прошли: `tests/test_runtime.py`,
  `tests/test_subscription_access.py`, `test_status_one_shot_when_daemon_is_not_running`,
  `test_status_prefers_fresh_daemon_snapshot`, `test_status_json_and_quota`,
  `test_summary_counts_what_was_dropped_and_merged`,
  `test_mobile_groups_persist_after_refresh_and_revoke_stale_routes`,
  `test_mobile_only_feed_cannot_reuse_old_pin_or_create_direct_route`,
  `test_label_during_partial_refresh_retires_old_pin_and_pending_config`,
  `test_page_shows_the_probe_url_warning_the_node_summary_and_the_monthly_traffic`,
  `test_state_carries_the_probe_budget_the_node_summary_and_the_probe_url_warning`,
  `test_mobile_group_consent_and_aliases_across_subscriptions`.
- **Суть исправления:** в `src/xgw/watch/status.py` добавлено 5 строк: при наличии
  `summary` выполняется `summary.update(members=len(members), spares=len(spares))` — состав
  берётся из того же снимка, что и списки; статистика разбора подписок (`dropped`,
  `duplicates`, `excluded`) остаётся из БД. Новых файлов и изменений в других модулях нет.
- **Что проверялось на фикстурах:** оба новых теста, регрессия и статистика разбора
  (`dropped=6`, `duplicates=4`, `excluded=222`, сохранение исходной сводки, пустой снимок,
  отсутствие истории) — только на синтетических фикстурах в изолированном дереве.
- **Статистика разбора подписок (фикстуры):** `members=3`, `spares=1`, `dropped=6`,
  `duplicates=4`, `excluded=222`; до исправления сохранялись 5/2 и 5/58.

## C. Установленный R2 и снимок (только чтение)

- **Сверка с архивами (без пересоздания):** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=38`.
  Родитель `ef1021ee` сопоставлен с R2-архивом; установленное дерево — `CANDIDATE`:
  636/636 с R2, 599 с базой, 37 изменённых, drift=0, missing=0, extra=0; юниты 10/10;
  комплект `VALID`/`MATCH`, версия 1.0.9.
- **`BUNDLE_FIELD`:** в отчёте R15 `confirmed_bundle_sha256=ae5c6b30…`, и это SHA-256
  **базового архива v0.2.0** (2 210 773 B), совпадающий с `baseline_sha256`; тот же хеш
  лежит в сохранённом базовом архиве. R2-архив имеет SHA-256 `2adffdd9…` (2 231 692 B) и
  указан в `archive_sha256` и `apply_archive_sha256`; установленное дерево 636/636
  соответствует именно R2. Таким образом, поле `confirmed_bundle_sha256` содержит хеш
  базы (унаследованное/неудачное имя поля), а не хеш установленного R2; доказательств того,
  что `ae5c6b30…` когда-либо был R2, нет. Версия комплекта 1.0.9 — отдельный атрибут
  (zapret2/комплект), не SHA-256 архива XGW.
- **Снимок (read-only, `max_age=180`):** `OBSERVED`, `state=HEALTHY`; фактические
  `members=3`, `spares=58`; в `nodes` — `members=5`, `spares=243`; `match=false`. Это
  ровно та же старая сводка, что видна в CLI/панели («5 активных, 243 запасных»), и она
  ожидаема на установленном R2 **без** кандидата `9290d891`; исправление проверено в B и на
  шлюз не выкладывалось. Текущий состав не пересчитывался и не требовался к повторению
  3/58; ротация не ожидалась.
- **Границы:** на рабочей машине только чтение установленных файлов/юнитов/комплекта и
  свежего `status.json`; CLI шлюза, GUI, панель, БД, конфиги и подписки не открывались;
  sudo не использовался; сеть, службы и файлы шлюза не изменялись.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B.log` / `C.log` / `C2.log` | `02e0909e…` / `033c0fa9…` / `47730cc1…` / `457491e5…` |
| `before.xml` / `after.xml` / `regression.xml` | `729bda1c…` / `c2edc708…` / `dabc21dc…` |
| `before.log` / `after.log` / `regression.log` | `cfd76816…` / `977bba90…` / `da399854…` |
| `delta.log` / `files.json` / `snapshot-counts.json` | `6ed074ed…` / `55afead6…` / `a37a4d23…` |
| `files` / `names` / `installed.json` | `ebebc948…` / `3ece6640…` / `6a8f58dd…` |
| `code.bundle` / `parent.tar` / `candidate.tar` | `ba72a304…` / `efc57684…` / `8173e5c7…` |
| базовый архив / R2-архив | `ae5c6b30…` / `2adffdd9…` |

Входы, архивы, распакованные деревья, JUnit/логи, `files.json`, `snapshot-counts.json` и
`delta.log` сохранены приватно; в публикацию входят только счётчики, имена проверок,
относительные факты и контрольные суммы. В отчёте нет путей, имён узлов, адресов, настроек,
токенов, полных снимков, сырых журналов и XML. Каталог `pin` удаляется после публикации;
шлюз и его файлы не изменялись.

## Вывод

`PIN=PASS`, `BEFORE=PASS` (2 ожидаемых падения: 5/2 вместо 3/1 и 5/58 вместо 0/0),
`AFTER=PASS` (2/2), `REGRESSION=PASS` (185/185), `ARCHIVE_DELTA=PASS` (766/38),
`INSTALLED=PASS` (CANDIDATE 636/636 R2, 599 база, 37 изменений, 10/10 units, 1.0.9),
`BUNDLE_FIELD=PASS` (установлено: `confirmed_bundle_sha256` — хеш базового архива v0.2.0,
не R2; R2 — `2adffdd9…`), `SNAPSHOT=OBSERVED` (на установленном R2 без исправления:
фактические 3/58 против 5/243 в сводке; `match=false`), `OVERALL=PASS`.
Кандидат `9290d891` исправляет расхождение: состав для `nodes` берётся из применённого
снимка, статистика разбора (`dropped=6`, `duplicates=4`, `excluded=222`) сохраняется,
исходная сводка в БД не перезаписывается, пустой снимок и отсутствие истории обработаны.
На рабочем шлюзе установлен R2 `2adffdd9…`, но исправление `9290d891` не выкладывалось:
`APPLY=SKIPPED`, `update_started=false`; для его применения потребуется отдельная процедура.
