# ThinkCentre · P2 · Проверка автоматического возврата YouTube на подписку VPN

**Итог — PASS.** `PARENT` — **28/28 passed** (63 исключено `-k test_subscription_alone_confirms_only_playback`, 3,62 с): проверка подписки подтверждает только воспроизведение и не содержит `worker_fallback_verified`. `TARGET` — **91/91 passed** (6,67 с): те же 28 примеров отвергнуты как неподтверждённый переход, пять положительных сценариев, 24 проверки недостаточных данных и шесть проверок файлов. `REGRESSION` — **552/552 passed** (163,39 с) по 16 модулям; `AUDIT=PASS PLAYBACK_ONLY=28 TARGET=91 REGRESSION=552`. `PIN`, `TREE` (710/710, история 15/0 и 40/0), `TARGET_HEADS`, `IMAGE`, `PACKAGES`, `OFFLINE_GUEST`, `ENVIRONMENT`, `CLEANUP`, `SHUTDOWN` — PASS. `HOST_SUDO`, `PRIORITY_CHANGE`, `UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`, `LIVE_MEDIA`, `APPLY` — `SKIPPED`; реальные sample/шлюз/плеер/Xray/zapret2/curl, сеть, переключение обработчика и приватные журналы не использовались; `SYSTEMD_RELOAD_PENDING` остаётся за владельцем. Успех в VM не закрывает полевые T04/T12.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-selective-fallback-evidence-2026-12-22-914d1a65` |
| SHA ТЗ | `0fcb6b807b691557931ad272b5ff1fedf0b5b5a0` |
| Кандидат | `914d1a65402b33434448bf882bbbb53b78ee0bd0` |
| Родитель | `48500d490f8eb66588881950d0143e9ae6e5b966` |
| Предыдущий отчёт и ТЗ | `5edd19a4fbf02cceaf5f72e702dd034f3f67396b` (MD `dae4859eda012ec83ff67392b85ffdd794386ef3a92d8e4ded08683b3738d068`, JSON `bb8ea0dcc4eccf039a86fa0a5f02022c50c49b60d5c188340f1c6408c67bdc13`) и `4821d3b949d187c3aeb87454325e7c180381e1ad` |
| Отчёт репетиции архивов | `3d82b624c58a83b994be010b698f3876e45f0f11` (MD `0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c`, JSON `0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/selective-fallback-evidence-20261222`; `5b1b1b0e4f158e20c4713ec708a2fc36948544088da714e70ea0e20815a3f6b4` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `4267e4e7b3b465507386f4724ee0312da142aedbffdf2b4da309a492a8479699`; изменены 4 файла: новый `docs/helpers/selective_fallback_evidence.py` `d5598fe1…`, `docs/helpers/selective_flow_evidence.py` `3623d72e…`, `docs/helpers/selective_split_evidence.py` `769911e5…`, `tests/test_selective_fallback_evidence.py` `e8924375…`; `src/` не менялся относительно принятого `2c511d82` |
| SHA-256 parent.tar | `b3445c429776f20677aff9f9629f2a2db211c6e2a1368d381c5dc087c7e5246c` |
| SHA-256 `sources.sha256` | `d9d8340a51bc0d94902f2e4dff0783cd14d2ad7e445d5288a58e5e7daba1bddd` |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| Три JUnit | `PARENT.xml` `4f6bcc5542c94a2e8bd9a6fd4118d71af08ad330a1c90bf60d543477bb77a706`; `TARGET.xml` `ec9d46e5187f4dc9fcbb398b8c4e04a6274f677e91796a2898457bfb6e36a485`; `REGRESSION.xml` `68f82ea9ec3eefe52a180a2a15e26e206d069da9c2652846725f841d9d7ce8f0` |
| Новый последовательный журнал | `serial.log` `53d401c3e7c7288cccf4f8d944c266d3f8d81a57e294d85523e5281ae0d45c6b` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM | 11:24:19–11:29:05Z (4 мин 46 с; старт гостя 11:25:38Z); `POWEROFF_REQUEST` 11:29:00Z, QEMU вышел 11:29:05Z |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | SHA ТЗ, `task^` = `5edd19a4…`, `report^` = `236523be…`, `report^^` = `4821d3b9…`; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат; изменены 4 файла; `src` не менялся относительно принятого `2c511d82`; `tests/test_selective_fallback_evidence.py` `e8924375…`; отчёт `3d82b624…` в истории; `candidate.tar`, `parent.tar`, `unit-qt-environment.txt`, `sources.sha256`, образ и кеш сверены; `shutdown.py` сверен; оверлей создан из Qt-кеша |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`; `release_inputs` 710/710, `added/removed/changed=[]`; от `2c511d82` — `candidate_only=15`, `target_only=0`; от `30bff0ad` — `candidate_only=40`, `target_only=0` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` — обе `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш сверены до/после; гость с `-nic none` (только `lo`), вход `readonly=on` и `ro,noatime`; `qemu-img check` — 0 ошибок (0,89 % allocated, 15,98 % fragmented, end offset 193 003 520) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевого адаптера в госте нет |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt` |
| `PARENT` | **PASS (граница прежней проверки)** | RC=0, **28/28 passed**, 63 deselected, 0 failed/errors/skipped за 3,62 с; только новый тест скопирован в дерево родителя; все 28 случаев дают `ok=true` и `subscription_verified=true` без `worker_fallback_verified` |
| `TARGET` | **PASS** | RC=0, **91/91 passed**, 0 failed/errors/skipped за 6,67 с; 28 исходных примеров отвергнуты с `worker_return_unconfirmed`, 5 положительных, 24 проверки недостаточных данных, 6 проверок файлов |
| `REGRESSION` | **PASS** | RC=0, **552/552 passed**, 0 failed/errors/skipped за 163,39 с: `test_selective_admission` 23, `test_selective_vpn_range` 9, `test_standalone_cdn_compare` 42, `test_youtube_telemetry` 43, `test_desync_route_evidence` 49, `test_media_range_proof` 33, `test_playback_seek_replay` 46, `test_selective_probe_watch` 56, `test_playback_seek_flow` 57, `test_selective_vpn_seek` 40, `test_desync_vpn_control` 15, `test_desync_lan_control` 21, `test_selective_split_evidence` 76, `test_selective_off_release` 7, `test_zapret2_panel` 4, `test_selective_vpn_return` 31 |
| `AUDIT` | **PASS** | `AUDIT RC=0`, `AUDIT=PASS PLAYBACK_ONLY=28 TARGET=91 REGRESSION=552`; RC-строки ровно 0/0/0; 28 идентификаторов PARENT совпали с 28 отказами `test_reject_unproven_transition`, родительское множество входит в TARGET; 0 ошибок/пропусков; внешних соединений и реального плеера не было |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; процессы `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `test_selective_fallback_evidence`, `selective_fallback_evidence`, `selective_vpn_seek`, `mpv`, `curl` — 0; `INPUTS_AFTER_RC=0`, `BOOT_ID_SAME=1`, `XGW_ABSENT=1`; `GUEST_CHECK_RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0 |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `UNIT_QT_RERUN` | **SKIPPED** | полный Unit и Qt, прежние маршруты, сборка, установка и откат не повторялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, настройкам, трафику, снимкам и журналам на хосте не выполнялись |
| `LIVE_MEDIA` | **SKIPPED** | настоящие sample, сценарий шлюза, плеер, Xray, zapret2, curl, переключение обработчика и приватные журналы не использовались; проверены только синтетические записи и локальный вывод Python |
| `APPLY` | **SKIPPED** | сборка, переустановка, перезапуск, слияние, тег и выпуск не выполнялись; успешная проверка не даёт разрешения менять рабочий шлюз |

## Граница прежней проверки и 28 отказов перехода

`PARENT` подтверждает: во всех 28 случаях воспроизведение через подписку
состоятельно (`ok=true`, `subscription_verified=true`, `player` подтверждён),
но признака `worker_fallback_verified` нет. Для тех же 28 данных `TARGET`
возвращает ровно `{"ok": false, "reason": "worker_return_unconfirmed"}`;
идентификаторы случаев совпадают с PARENT. Перечень 28 изменений:

| Группа | Случаи |
| --- | --- |
| Ручное выключение / не тот режим | `manual_off`, `manual_standalone`, `blocked` |
| Другая причина или политика | `other_failure`, `different_policy`, `stale_policy` |
| Несвежие/неверные статусы | `stale_status`, `old_engine`, `restoring` |
| Маршрут и область | `without_vpn`, `custom_scope`, `missing_rule`, `ambiguous_rule` |
| Исходные данные до отказа | `no_range`, `old_active`, `late_probe` |
| Проверка VPN-контроля | `failed_control`, `old_control`, `wrong_attempt`, `retry`, `wrong_target`, `late_fallback` |
| Снимок правил | `same_config`, `same_routing`, `new_boot`, `clock_step`, `wrong_order`, `wrong_source` |

Таким образом, ручное выключение, смена политики, смена загрузки ОС,
изменение часов, незакрытый прямой путь, отсутствие новой пробы, старое
соединение плеера, FreePool, отсутствие прироста байтов в коротком окне и
отсутствие перекрытия не дают подтверждения автоматического возврата.

Требования к переходу: до отказа — подтверждённый диапазон CDN и включённое
клиентское правило; затем при прежней ревизии — `worker_down` или
`queue_stalled`, успешная проверка страницы через VPN и снятие клиентского
правила; от отметки активного состояния до первого снимка после перехода — не
более 90 с; перезапуск Xray допустим между фазами в пределах одной загрузки
ОС. После перехода требуется новое воспроизведение с перемоткой 480 с и
наблюдением 300 с; сокеты подтверждаются только в раннем окне, для плеера и
отдельного HTTPS нужны выходы подписок, рост счётчиков в обе стороны и
пересечение интервалов.

## Пять положительных сценариев

| Случай | Подписка / группа | Итог |
| --- | --- | --- |
| `native` | основная, Xray | `ok=true`, `worker_fallback_verified=true`, `media_overlap=true` |
| `bridge` | мост sing-box | то же; `playback.groups={"sing-box":1}`, `control_route.group=sing-box` |
| `spare` | запасная, Xray | то же; группа Xray |
| `queue` | отказ очереди (`queue_stalled`), Xray | то же |
| `restarted` | перезапуск Xray (смена эпохи в той же загрузке) | то же |

Во всех пяти: `vpn_control_to_media_overlap_s == 8.1` (синтетическая шкала),
`playback.subscription_verified=true`, `playback.playback_verified=true`,
`control_route.outbound_role=subscription`, группа маршрута совпадает с
группой плеера. Время измеряется от служебной проверки VPN до замера с
приростом не менее 32 КиБ на одном сокете плеера в пересекающихся интервалах
и включает запуск плеера и перемотку; момент фактического сбоя и время
доставки первого пакета по этим записям неизвестны.

## Недостаточные данные после отказа (24) и файлы (6)

Все 24 случая `test_bad_post_failure_evidence` дают `ok=false` и не содержат
`worker_fallback_verified`: `gate_open` (незакрытый прямой путь;
`reason=worker_return_unconfirmed`), `same_semantics`, `media_pool` (FreePool),
`media_direct`, `still_selective`, `media_quiet` (нет прироста байтов в
коротком окне; при этом `playback.subscription_verified=true`,
`reason=media_counters_unconfirmed`), `early_media` (старое соединение
плеера), `late_control` (нет перекрытия), `rule_returns`, `pool`
(`reason=subscription_unconfirmed`), `failed`, `idle_tag`, `outside`,
`thin_overlap`, `duplicate`, `limit`, `clock`, `epoch`, `revision`, `order`,
`reset`, `journal_limit`, `no_seek`, `stopped`.

Шесть случаев `test_private_transition_files` — `public-active-status`,
`public-active-route`, `public-fallback-status`, `symlink`, `large` (лишний
1 МиБ в файле статуса) и `broken` (нечитаемый статус) — дают `ok=false` с
причиной `snapshots_incomparable` или `invalid_or_missing_evidence`.

**Приватность:** вывод не содержит локальных адресов и порта, имени хоста,
тегов пула/запасной/прокси, идентификатора загрузки, временного пути,
приватных маркеров, имени видеосервиса, ключа конфигурации и секретного
хеша. `http_get_via_proxy` заменён запрещающей заглушкой; сеть, реальные
службы, плеер и приватные журналы не затрагивались.

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `PARENT.xml` | 28/28 passed, 63 deselected | `4f6bcc5542c94a2e8bd9a6fd4118d71af08ad330a1c90bf60d543477bb77a706` |
| `TARGET.xml` | 91/91 passed | `ec9d46e5187f4dc9fcbb398b8c4e04a6274f677e91796a2898457bfb6e36a485` |
| `REGRESSION.xml` | 552/552 passed | `68f82ea9ec3eefe52a180a2a15e26e206d069da9c2652846725f841d9d7ce8f0` |
| `PARENT.log` / `TARGET.log` / `REGRESSION.log` | — | `76b3d1ae59706f71836ed4293d499e8a78a691177d7153d56953039290121b48` / `a005f1ab292f84bc4c71af00ccdc501e21293febaa3c423619e805391a3e0bb1` / `13902ee12c63fd5941e642071a56d54e12fa41352e712d9a21f48c1383a1e9d0` |
| `AUDIT.log` | `AUDIT=PASS PLAYBACK_ONLY=28 TARGET=91 REGRESSION=552` | `2c990f9aab318aeaba65ee0abe357f0e9bc9cf2e79f7c4350ab5009d41f5f19f` |
| `rc.log` / `JUNIT-AUDIT.log` | оба PASS | `33e0c472096fc61759aa55bb4deafa0eb6343ed64c07641936c078c7a304efed` / `d7a068a429de4df4c019df8faa112792e84fffcf568200d08eed0b980e87a43b` |
| `card-BC.log` / `cleanup.log` | — | `8d6b31887788e2821567e9d338a655f0c020ba00cdbf71b4f76168c90f019835` / `2ba5de4c8e8a30bba6164180a2b867dbcdb7edebc2fd94e1d29709171c269ce0` |
| `serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | — | `53d401c3e7c7288cccf4f8d944c266d3f8d81a57e294d85523e5281ae0d45c6b` / `7323169c344f2fe2cc8cbca72f34c29c072acec14ee5f678b6bbf153fe0706e7` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `TREE.json` | — | `02119e5b117951df320fe73af395ca2bc94413e49f816fc2f87caa7c4488bbeb` |
| `candidate.tar` / `parent.tar` | — | `4267e4e7…` / `b3445c42…` |

## Изоляция, сохранность и выключение

Гость запущен с `-nic none` (только `lo`), входной диск — `readonly=on` и
`ro,noatime`; внешних обращений не было. Проверены только синтетические
записи, подмены служб/сети и локальный вывод Python; настоящие sample, шлюз,
плеер, Xray, zapret2, curl, переключение обработчика и приватные журналы не
использовались. Входные суммы сверены после (`INPUTS_AFTER_RC=0`); принятый
qcow2, Qt-кеш, архивы и сохранённые XML не изменились; `boot_id` до/после
совпал (значение не публикуется). Временный рабочий каталог, диски, seed,
оверлей и pin-каталог удалены; процессов и временных каталогов нет; XGW не
установлен. JUnit, логи групп, `AUDIT.log`, JSON, журналы и исходные
материалы сохранены локально. На хосте `sudo`, `renice`/`chrt`, команды
systemd и обращения к рабочему шлюзу не выполнялись. Пути, URL, IP,
настройки, приватные строки и сырые XML в отчёт не включены.

## Вывод

**Итог — PASS.** `PARENT` 28/28 (только воспроизведение через подписку),
`TARGET` 91/91 (28 отказов перехода с теми же идентификаторами, 5
положительных, 24 недостаточных данных, 6 файлов), `REGRESSION` 552/552 по 16
модулям; `AUDIT=PASS PLAYBACK_ONLY=28 TARGET=91 REGRESSION=552`. Подтверждены:
автоматический возврат для основной и запасной подписок, моста sing-box,
отказа очереди и перезапуска Xray с `vpn_control_to_media_overlap_s=8.1`;
отказы при ручном выключении, смене политики, смене загрузки ОС, изменении
часов, незакрытом прямом пути, отсутствии новой пробы, старом соединении
плеера, FreePool, отсутствии прироста байтов в коротком окне и отсутствии
перекрытия; причины `worker_return_unconfirmed`, `subscription_unconfirmed` и
`media_counters_unconfirmed` без утечки исходных
имён, адресов, тегов, путей и ключей настроек. `PIN`, `TREE` (710/710,
история 15/0 и 40/0), `IMAGE`, `CLEANUP`, `SHUTDOWN` — PASS. `HOST_SUDO`,
`PRIORITY_CHANGE`, `UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`,
`LIVE_MEDIA`, `APPLY` — SKIPPED; `SYSTEMD_RELOAD_PENDING` остаётся за
владельцем. Успех в VM не закрывает полевые T04/T12.
