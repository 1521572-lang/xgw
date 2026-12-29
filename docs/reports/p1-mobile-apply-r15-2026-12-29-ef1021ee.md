# ThinkCentre · P1 · Установка XGW с группой «Мобильный интернет», R15 (итог: PASS — R2 установлен)

**Итог: PASS — согласованный R2 установлен на рабочий ThinkCentre; установка началась один раз
в согласованном окне и завершилась `INSTALL RC=0`.** Привязка, копия, консоль, финальный
строгий преддопуск (325 с, `CHECKS_PASSED`), свежая резервная копия после него (18 с,
границы копирования PASS, `payload.tar` сверен с живой системой и распакованной копией,
SQLite — через Online Backup API), затем установка (03:58:59–04:01:17 UTC; итог установщика:
OK 37, WARN 7, FAIL 0) и приёмка: `POST upgrade RC=0`, `FILES=636`, `UNITS=10`,
`BUNDLE=1.0.9`, `HEALTH=PASS`, `CORES=MATCH`, `SETTINGS=MATCH`, `DB=OK`, маршрут после
установки — `xray` (HTTP 200), `GUI_STAMP=PASS` (`0ca812dfc4852181`).**
`PIN=PASS`; `CONTRACTS=PASS` 413/413; `HOST_READY=PASS`; `CONSOLE=PASS`; `BACKUP=PASS`;
`DB_BACKUP=PASS`; `FINAL_HOST_READY=PASS`; `APPLY=PASS`; `POST_FILES=PASS`; `SERVICES=PASS`;
`VPN=PASS`; `LAN_WAN=PASS`; `DATABASE=PASS`; `GUI=PASS`; `WEB=PASS`; `MOBILE_GROUP=PASS`;
`UPDATE=PASS`; `ROLLBACK=AVAILABLE` (не требовался, не выполнялся); `OVERALL=PASS`.
`apply_started=true`; `update_started=true`; `rollback_required=false`;
`rollback_complete=null`; `rollback_full=null`; `confirmed_version=R2` (пакет 1.0.9);
`qt_fingerprint_after=0ca812dfc4852181`; `archive_sha256=2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e`.
Рабочая версия — **R2**; резервная копия и путь возврата к `b5cbbdeb` сохранены приватно.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-apply-r15-2026-12-29-ef1021ee` |
| SHA ТЗ / SHA-256 карточки | `46941787a6e40eac1b5b39e6c545de0e0b947021` / `b422b706a27ae9d966780ce13d896ee1784d234bb7b2b4dd28bba89ef01c01f5` |
| Кандидат / родитель | `ef1021ee30ed00043e88d4d327949dbb5a099212` / `49eb6c9a7615a1780ad7bc1f06eed017b3ae4a9d` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-r2-backup-window-20261229`; `226598ff41487fdec96c5b9a48da22a4e98ef3dfc2560ca1043d0af6b3318e98` |
| `candidate.tar` / `parent.tar` | `efc576840f0c533e69774a7f51d3828c72bddb10afd455ac0bdc0300656498bc` / `c8a93fe4ff026d8cb9529278feef11588e2418884db76eeededf9ee9c5cf2037` |
| Архив R2 / база v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692 B) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773 B) |
| Отчёт преддопуска (R2-BACKUP-WINDOW) / его ТЗ | `88ce3a55572c92d27548352baf4ac9191e796dcf` / `6ae180d775bc12a781b2e054f657c325ceb8b1e4`; MD `1f69d477…`, JSON `d14601b2…` |
| Карточка преддопуска | `2a73c71de49d3dd587aea21ab122743f43cd412eb81e8958c508083b51feeb55` (`6ae180d7`) |
| Отчёт R1 (R2-SWAP-EVIDENCE) / его ТЗ | `c589a367d7b559da82360bb25f6f6815fcb429a1` / `a9cf4bef95a227b491141f48887e0d06f330eacc` |
| Отчёт R2 (apply-R14) / его ТЗ | `79551afd074db3d40d95dcfeafbc93bffbd75c40` / `92e6727f20aa39bd9627e78e54daf4c09457a0bb` |
| Время отчёта | `started_at_utc=2026-12-29T03:52:29Z`, `finished_at_utc=2026-12-29T04:21:44Z` |

**Замечание к карточке:** в блоке A переменная `pair` указывала на отчёт R2-SWAP-EVIDENCE
(`c589a367`), тогда как все последующие проверки A (ожидание отчёта R2-BACKUP-WINDOW как
`HEAD`, `job_id` преддопуска, `prior_report_sha`/`health_report_sha`) соответствуют отчёту
R2-BACKUP-WINDOW (`88ce3a55`). Привязка выполнена по фактическому отчёту преддопуска
`88ce3a55`; все SHA, родитель, ветка, бандл и `NEXT_STEP` совпали.

## Хронология (UTC)

| Событие | Время |
| --- | --- |
| Старт задания, привязка и проверка копии (`A`) | 03:52:29–03:52:50 |
| Консоль, маршрут до установки (`VPN=PASS xray`), подготовка закрытого каталога (`B`) | 03:52:50–03:53:04 |
| Финальный строгий преддопуск с нуля (`FINAL_READINESS RC=0`, 325 с) | 03:53:29–03:58:34 |
| Свежая резервная копия и границы копирования (`BACKUP.start`→`BACKUP.end`) | 03:58:34–03:58:52 |
| `FINAL_HOST_READY=PASS`; создан `APPLY.started` | 03:58:59 |
| Установка R2 (`INSTALL RC=0`) | 03:58:59–04:01:17 |
| Приёмка `verify_installed upgrade` (`POST upgrade RC=0`) | 04:08:03–04:08:37 |
| Маршрут после установки (`VPN=PASS xray`), `GUI_STAMP=PASS` | 04:08:37–04:08:56 |
| Проверки Qt (два интерфейса) и веб-панели, hard-reload браузера | 04:10–04:18 |
| Возврат штатного окна по умолчанию; финальная проверка состояния | 04:19–04:22 |

## Фазы

| Фаза | Итог | RC / длительность | Факт |
| --- | --- | --- | --- |
| `PIN` | **PASS** | `RC=0` | отчёт преддопуска `88ce3a55`, `NEXT_STEP`, бандл, `parent.tar`, обе контрольные суммы, `STRICT_WINDOW=PASS`, `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=38` |
| `CONTRACTS` | **PASS** | 413/413 | по отчёту преддопуска и `contracts.xml` (`63c742e7…`); 14 новых `test_backup_window_`; `PRIOR_XML=NOT_AVAILABLE` (JUnit `c589a367` локально отсутствовал; 399 прежних имён прошли) |
| `HOST_READY` | **PASS** | — | преддопуск `88ce3a55` с `HOST_READY=PASS`; `install_possible=true` |
| `CONSOLE` | **PASS** | — | локальная консоль и сессия владельца доступны; маршрут до установки: HTTP 200, `xray`, прямого выхода нет; `INSTALL_PREREQUISITES=PASS` |
| `BACKUP` | **PASS** | 18 с | закрытый каталог; архивы, `names`, `sources.sha256`, `payload.tar`, `network.tar`, юниты, настройки, `runtime-opening.json`, `backup-boundary.json`; сверка `payload.tar` с живой системой и `saved` — PASS; `BACKUP_END=PASS` (границы копирования: настройки, счётчик сборок, состав, процесс, поколение — без изменений) |
| `DB_BACKUP` | **PASS** | — | SQLite Online Backup API: `quick_check=ok`, совпадение `user_version` и метаданных |
| `FINAL_HOST_READY` | **PASS** | — | проверки перед запуском: снимок HEALTHY 5/0/0, idle, свежий; дерево `BASELINE` 636/636; `PENDING` пуст; ядра/настройки/юниты/комплект/ярлыки совпали; границы копирования закрыты |
| `APPLY` | **PASS** | `RC=0`; 03:58:59–04:01:17 | однократный запуск установщика; `OK 37 / WARN 7 / FAIL 0`; R2 установлен |
| `POST_FILES` | **PASS** | `RC=0` | 636/636 файлов = кандидат (37 изменений от базы), 10/10 units, бандл VALID/MATCH 1.0.9, `PENDING` пуст |
| `SERVICES` | **PASS** | — | `xgw` active (без перезапусков, старт 04:01:15Z), `xgw-xray` active (не перезапускался), `xgw-singbox-blue` active, `xgw-dhcp` active, `xgw-net` active/exited, `xgw-singbox` inactive (штатно); failed units нет; трей запущен; два разных завершённых HEALTHY-измерения нового процесса подтверждены (`HEALTH=PASS`) |
| `VPN` | **PASS** | — | до и после: HTTP 200, принятый маршрут `xray`, состояние `observed`; перехват включён, `fail_mode=closed`; перехода на прямой выход нет |
| `LAN_WAN` | **PASS** | — | сетевые настройки (`NetworkManager`/`ufw`) не изменились (сверка с `network.tar` — PASS); LAN-профиль и DHCP активны; правила `xgw-net` загружены; WAN/политика маршрутизации сохранены |
| `DATABASE` | **PASS** | — | `PRAGMA quick_check=ok`, `user_version` совпал с метаданными копии; рост статистики допустим |
| `GUI` | **PASS** | — | `GUI_STAMP=PASS`: установленный Qt из нового кода, метка `0ca812dfc4852181`; окно по умолчанию и встроенное окно открыты от владельца; серверы/метрики/трей обновлены; группа «Мобильный интернет» показана отдельно, выбор заблокирован, переключатель «Разрешить для VPN» не активирован |
| `WEB` | **PASS** | — | `/`, `/zapret2`, `app.js`, `app.css`, `zapret2.js`, `zapret2.css` совпали с установленными файлами; `/api/state` — 200, `mobile_lists=false`, `mobile_servers` — 222; веб-панель обновлена без кеша; группа «Мобильный интернет · 222 · отключены для VPN» отдельная; строки «белые списки» неактивны, кнопок выбора/действий 0; в обычном списке мобильных строк и меток 0; после клика по мобильной строке выбор не изменился |
| `MOBILE_GROUP` | **PASS** | — | 222 мобильных сервера (все с пометкой «белые списки»/«белых списков», `mobile=true`, `skip=label`, `status=skipped`), 222 уникальных идентификатора; пересечение с обычными списками (действующие, запасные, убранные, участники) по идентификатору/тегу — 0; до установки в балансировщике было 5 участников, после — 3 обычных, а 2 бывших участника теперь только в мобильной группе (объясняет `ALIVE 3` при 5 активных узлах); настройки не менялись, разрешение не включалось |
| `UPDATE` | **PASS** | — | `update_started=true`; установка завершена, новая версия работает |
| `ROLLBACK` | **AVAILABLE** | — | не требовался и не выполнялся (`rollback_required=false`, `rollback_complete=null`, `rollback_full=null`); резервная копия, распакованная база, исходный установщик и `payload.tar` сохранены приватно; возврат возможен в том же окне |
| `OVERALL` | **PASS** | — | R2 установлен и принят; рабочая версия — R2 |

## `pre_apply_final_readiness`

- `rc=0`; `seconds=325`; причина остановки — `null`; `member_followup` отсутствует —
  преддопуск пройден с первой попытки, исходный снимок не заменялся.
- Оба интервала: `observed_s=320,391`; `measurement_span_s=320,511`;
  `longest_idle_s=320,391`; `busy_reads=0`; `idle_resets=0`; `unmeasured_reads=0`;
  `measurement_resets=0`; `completed=15`; `checkpoints=9`; `repeated=9`; `stable=true`.
- Последний снимок: `HEALTHY`, `ready=true`, 5 живых / 0 мёртвых / 0 неизмеренных,
  `reasons=[]`, `snapshot_age_s=8,5`, свежий; rotation idle, `state_not_eligible`;
  systemd STABLE 5/5 (обе проверки); установка `BASELINE` 636/636, 37 изменений, 599
  совпадений с кандидатом, 0 дрейфа/пропусков/лишних; 10/10 units; бандл VALID/MATCH 1.0.9;
  ярлыки и сессионный entrypoint MATCH; `daemon_snapshot=current`; `blocked_by=[]`;
  `CHECKS_PASSED`.

## Установка и приёмка

- **Установщик:** `INSTALL RC=0`; итог `OK — 37, WARN — 7, FAIL — 0`. Все обязательные
  проверки установщика пройдены. Одно замечание после установки: конфигурация sing-box
  отклонена, sing-box продолжает работать на прежнем поколении (смена поколения потребовала
  бы перезапуска Xray: секция DNS). Это ограничение применено установщиком осознанно;
  действующее поколение sing-box активно и здорово, Xray не перезапускался; новых
  незавершённых операций и `pending_restart` нет.
- **Два измерения:** `verify_installed upgrade` подтвердил свежий HEALTHY-снимок нового
  процесса, дождался второго завершённого измерения с более поздней меткой
  `health_observed`, совпадение слота/порта/настроек/ядер/БД/пакетов/юнитов/ярлыков;
  `HEALTH=PASS`, `POST_FILES=PASS FILES=636 UNITS=10 BUNDLE=1.0.9`,
  `POST_RUNTIME=PASS CORES=MATCH SETTINGS=MATCH DB=OK`.
- **Маршрут:** до установки — HTTP 200, `xray`; после установки — HTTP 200, `xray`,
  состояние `observed`, прямого выхода нет; перехват включён (`mode=on`, `fail_mode=closed`).
- **Состояние после:** `xgw` active (старт 04:01:15Z, `NRestarts=0`), `xgw-xray` active
  (`NRestarts=0`, не перезапускался), `xgw-singbox-blue` active, `xgw-dhcp` active,
  `xgw-net` active, `xgw-singbox` inactive (штатно), failed units нет; трей и окно XGW
  работают; `xgw status`: HEALTHY, Xray отвечает, sing-box работает (0 серверов через него),
  5 активных узлов, 3 участника балансировщика, 58 запасных, 222 мобильных в отдельной группе.
- **Qt:** `GUI_STAMP=PASS` (метка `0ca812dfc4852181`); проверены окно по умолчанию и
  встроенное окно. В обоих: группа «Мобильный интернет» доступна отдельным источником/вкладкой,
  показаны 222 сервера с пометками «белые списки», строки неактивны, кнопки выбора
  отсутствуют/заблокированы, переключатель «Разрешить для VPN» не нажимался; клик по строке
  не изменил выбранный сервер (остался прежний ручной выбор). В обычных списках «В работе»
  (3) и «Запасные» (58) мобильных строк нет.
- **Веб-панель:** `mobile_lists=false`, `mobile_servers=222`; группа «Мобильный интернет ·
  222 · отключены для VPN» отдельная, все 222 строки с пометкой «белые списки» и классом
  неактивных, кнопок выбора 0, кнопок действий 0; в обычном DOM мобильных идентификаторов 0,
  помеченных строк 0; выбор не изменился. Статические ресурсы и обе страницы совпали с
  установленными файлами; hard-reload браузера выполнен.
- **Разделение мобильной группы:** 222 строки, все `mobile=true`, `status=skipped`,
  `skip=label`; 222 уникальных идентификатора; пересечение с обычными разделами
  (`servers` 61, `spares` 58, `members` 3, `removed` 6) по идентификатору и тегу — 0.
  До установки в балансировщике было 5 участников; после установки 3 из них остались в
  обычном балансировщике, а 2 перешли только в мобильную группу (222 строки), что
  согласуется с новым разделением и объясняет `ALIVE 3` при 5 активных узлах. Разрешение
  мобильной группы не включалось, подписки не изменялись.
- **Возврат:** `ROLLBACK=AVAILABLE`; установка не откатывалась. Резервная копия (payload,
  БД, сеть, юниты, настройки), исходный архив и установщик базы сохранены; полный возврат
  доступен.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B.log` / `C.log` / `D.log` / `D2.log` | `af869364…` / `d2e224ca…` / `a9f7976b…` / `aa95a9c7…` / `feabca3f…` |
| `identity.json` | `6bb1b651…` |
| `FINAL-READINESS.json` / `.rc` / `.log` | `900fbbd7…` / `4f06d93b…` / `632328bf…` |
| `BACKUP.start` / `BACKUP.end` / `APPLY.started` / `apply.rc` | `1dc4bd04…` / `d7810799…` / `c356b159…` / `674025f3…` |
| `INSTALL.log` / `upgrade.log` | `fa9cdabb…` / `47b0b47c…` |
| `vpn-before.json` / `vpn-after.json` | `d5ca88d7…` / `656c5b16…` |
| `check-ready.py` / `check-ready.sha256` | `3c6f7588…` / `d3a00b1d…` |
| `payload.tar` / `state.db.backup` / `backup.sha256` | `d941e99d…` / `8caa22e4…` / `0dc36fd3…` |
| `network.tar` / `runtime-before.json` / `backup-boundary.json` | `f0984201…` / `e8f4dd2b…` / `deb8cef3…` |
| `opening.sha256` / `runtime-opening.json` | `7a5edfe2…` / `e8f4dd2b…` |
| `api-state.private.json` / `web-mobile.png` | `25eaec17…` / `af0e5732…` |
| Снимки Qt и браузера (приватные) | `49eb3883…`, `03356c36…`, `4e2a6e50…`, `6c40ce1e…`, `a0f1b2d9…`, `2ae6263f…`, `5d27e0ba…`, `ce6976dc…`, `3fd4e13b…` |

Входы, распакованные `baseline`/`unpacked`, `saved`, `payload.tar`, `state.db.backup`,
`network.tar`, логи, JUnit, результаты и приватные снимки сохранены локально; резервная копия
остаётся в закрытом каталоге. В отчёте нет адресов, имён, идентификаторов, путей, настроек,
ключей, содержимого БД, конфигов, логов, XML и снимков. Каталог `pin` удаляется после
публикации; карточки, планы и предыдущие отчёты не менялись.

## Вывод

Согласованный R2 (`2adffdd9…`, 2 231 692 B) установлен на рабочий ThinkCentre однократно:
`PIN=PASS`, `CONTRACTS=PASS` 413/413, `HOST_READY=PASS`, `CONSOLE=PASS`, `BACKUP=PASS`,
`DB_BACKUP=PASS`, финальный строгий преддопуск `RC=0` (325 с, `CHECKS_PASSED`),
`FINAL_HOST_READY=PASS`, **`APPLY=PASS`** (`INSTALL RC=0`), `POST_FILES=PASS` (636/636, 10/10
юнитов, бандл 1.0.9), `SERVICES=PASS`, `VPN=PASS` (HTTP 200, `xray`, без прямого выхода),
`LAN_WAN=PASS`, `DATABASE=PASS`, `GUI=PASS` (`0ca812dfc4852181`), `WEB=PASS`,
`MOBILE_GROUP=PASS` (222 мобильных сервера в отдельной группе, выбор заблокирован, в обычных
списках их нет; 2 из 5 прежних участников перешли в мобильную группу), `UPDATE=PASS`,
`ROLLBACK=AVAILABLE`, `OVERALL=PASS`. `apply_started=true`, `update_started=true`,
`rollback_required=false`, `rollback_complete=null`. Ограничение: установщик сохранил
предыдущее поколение sing-box из-за секции DNS, требующей перезапуска Xray; действующее
поколение активно, Xray отвечает, перехват и маршрут через VPN работают. Новая версия
оставлена работающей; резервная копия и путь возврата к `b5cbbdeb` сохранены.
