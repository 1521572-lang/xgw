# ThinkCentre · P1 · Различия DNS при подготовке Xray перед R3 (итог: BLOCKED, проекция недоступна)

**Итог: BLOCKED — контракты 44/44 и девять новых случаев `dns_projection` пройдены,
но однократное сравнение применённой и расчётной секции DNS штатным помощником
`--dns-projection` завершилось `RC=2` с безопасным кодом **`XRAY_PROJECTION_UNAVAILABLE`**;
`HOST_PROJECTION=BLOCKED`, `OVERALL=BLOCKED`.** Источник различий текущей конфигурации
поэтому **не установлен**; сравнение с другими правами не повторялось. Контракты
подтвердили логику различий (поля, порядок/число серверов, отложенные `dns.hosts`,
отсутствие утечки значений, сохранность файлов, повреждённая секция, смена входов) и
отказ подготовки поколения при изменении DNS до старта кандидата. `OBSERVATION=NOT_RUN`,
`READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
`update_started=false`, `install_possible=false`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-mobile-r3-dns-projection-2026-12-29-12cdc514` |
| task_sha / task_sha256 | `a4c9ee434d789108227c8eb945483ec9c6fe7985` / `d181d31d6f5dca15c4279ebd9e5b4bb59e9be57d7a2cf57c31c072b1424a979c` |
| candidate / parent | `12cdc51423719a9c9632a669af03dd3b267cdbe2` / `353ab8c6a05b0c1e833fb213ef2e4c7ef32d1182` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/mobile-r3-dns-projection-20261229` / `c3eb1412f38b505df3f51c73c741642736ef95e290e277d9c16f4d57632b3fb0` |
| candidate_tar / parent_tar | `3fb0827fcafd0d6c8043903311fb129b7fba2e26a2f0ad04566fd5cdd0beea3c` / `e02b57c46b0bc55f2251e8906f0390c5812182f07322bff651c93e7402b044f3` |
| files / delta / names | `454c9641…` (3 файла) / `b5961d74…` (`src/xgw/watch/status.py`) / `3ece6640…` (38) |
| prior_report_sha / MD / JSON | `0ad335e318495d2b8776302b88cd7be9aed6336e` / `b7a82ba4389890fc18519bea08f25d685fb292c6d3bb01970b0c155b190ce312` / `1200fe68201caf6c5127a3f40676fe5a44233c5f53b4b15e978903c7ef39ae94` |
| Время | `started_at_utc=2026-12-29T14:23:00Z`, `finished_at_utc=2026-12-29T14:24:25Z` |

## Привязка, входы, контракты

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `12cdc514…`; от цели
  `0←95`, от R2-основы `cf36f302…` — `0←35`. Кандидат меняет
  `docs/helpers/xray_restart_sections.py`, `tests/test_singbox_generations.py`,
  `tests/test_xray_restart_sections.py`; поставка относительно R2 не менялась (`status.py`);
  бандл, `candidate.tar`, `parent.tar`, карточка и прежние отчёты (`0ad335e3…`,
  `6a5727bd…`) сверены. Первая попытка PIN остановилась на транзиентной сетевой ошибке
  (`GnuTLS recv error (-110)`), повтор прошёл успешно; этот сбой не связан с заданием.
- **INPUTS=PASS:** 7 входов — R2 `2adffdd9…`, R3 `9a4f7fac…`, `candidate.tar` `3fb0827f…`,
  `delta`, `names`, `prior.xml` (`e3c9967a…`, JUnit проверки 353ab8c6);
  `sources.sha256` `a459f7d2…`.
- **CONTRACTS=PASS:** **44/44** за 3,08 с (61 deselected), без пропусков; группы:
  `test_diff` 12, `test_xray_restart_sections` 26, `test_singbox_generations` 3,
  `test_generator` 3. **DNS_PROJECTION=PASS** — 9 новых случаев: классификация стратегии и
  неизвестных полей; различение порядка и дубликатов резолверов; число серверов; только
  разрешённые поля без записи; неизменная политика; отложенные `dns.hosts`; отбрасывание
  изменённых входов; отклонение некорректных форм; отказ подготовки при дрейфе резолверов
  до старта кандидата. **PRIOR_XML=PASS**: 462/462 прежних случаев. `contracts.xml`
  `c0f24ac0…`, журнал `0b94f93f…`, `contract-check.log` `69924a45…`.
- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1` (только `status.py`);
  `DELTA-R2-R3.log` `848dd8d5…`.
- **LIVE_COUNTS=OBSERVED:** один снимок — по спискам **3 участника / 58 запасных**, в
  `nodes` **5 / 243**, `match=false`; состояние снимка **`DEGRADED`** (в списках 3, из них
  один недоступен). Дополнительных проб и чтений не было.

## HOST_PROJECTION = BLOCKED (RC=2, `XRAY_PROJECTION_UNAVAILABLE`)

- Однократный вызов `docs.helpers.xray_restart_sections --root / --dns-projection` в пределах
  прав обычного пользователя вернул **RC=2**; `projection.json` пуст (0 байт), в
  `projection.log` — безопасный код **`XRAY_PROJECTION_UNAVAILABLE`**.
- Следовательно, сравнить применённую секцию DNS с расчётной на рабочем шлюзе **не
  удалось**; источник различий текущей конфигурации **не установлен**. Сравнение с другими
  правами не повторялось; конфигурации не экспортировались и не копировались.
- По контрактам подтверждено, что смена **только `dns.hosts`** откладывается и сама по себе
  не требует перезапуска Xray (`hosts_deferred`), а изменение `servers`/`queryStrategy`
  требует; на живом применённом конфигурации это проверить невозможно из-за недоступности
  проекции. Если бы `restart_required=false`, это означало бы, что текущее сравнение не
  воспроизводит прошлый отказ; здесь вывод о конкретном поле десяти прошлых сборок не
  делается — их исходных данных нет.
- `projection.log` `d2f9f421…`.

## Вывод

`PIN=PASS` (после транзиентного сетевого повтора), `TARGET_HEADS=MATCH`, `INPUTS=PASS`,
`CONTRACTS=PASS` 44/44, `DNS_PROJECTION=PASS` (9 новых), `PRIOR_XML=PASS` 462/462,
`DELTA_R2=PASS` 766/1, `LIVE_COUNTS=OBSERVED` (3/58 против 5/243, `DEGRADED`);
`HOST_PROJECTION=BLOCKED` (`RC=2`, `XRAY_PROJECTION_UNAVAILABLE`), `OVERALL=BLOCKED`.
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`. Для установки R3
нужны отдельное согласование владельца, доступ к сравнению DNS (или иной штатный способ
проверки), свежий строгий преддопуск, проверенная копия и возврат к R2 при отказе.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B1.log` / `B2.log` / `C.log` | `85aa48a6…` / `a6324871…` / `ddbc1452…` / `340c56e3…` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `c0f24ac0…` / `0b94f93f…` / `69924a45…` |
| `DELTA-R2-R3.log` / `live-counts.json` | `848dd8d5…` / `82221919…` |
| `projection.json` / `projection.log` | `e3b0c442…` (пуст) / `d2f9f421…` |
| `sources.sha256` | `a459f7d2…` |
