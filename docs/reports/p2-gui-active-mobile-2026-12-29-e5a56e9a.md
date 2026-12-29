# ThinkCentre · P2 · Qt · Недоступный сервер в карточке и на карте (итог: PASS)

**Итог: PASS.** В одноразовой офлайн-VM Qt кандидат `e5a56e9a…` прошёл все назначенные
проверки: **TARGET 7/7, DASHBOARD 104/104, SIDEBAR 44/44, WINDOW 9/9, MAP 1/1, X11 9/9**,
**158 уникальных идентификаторов**, пропусков нет. На родителе воспроизведены ровно **6
ожидаемых расхождений** (`legacy_name`, `legacy_alias`, `legacy_selected`, `retired`,
`mobile_pin`, `mobile_main`), `mobile_selected` прошёл как прежде. При выключенной
мобильной группе устаревший тег больше не отображается как активный в карточке/истории и
не показывает страну на карте; после возврата разрешения и подтверждения шлюза сведения
восстанавливаются, после повторного запрета снова исчезают. Окружение совпало с принятым
стендом (хеш окружения и версии пакетов — без расхождений), образ не изменён, гость штатно
выключен: `QEMU_RC=0`, `SHUTDOWN=PASS`. Рабочий шлюз не затрагивался: `OBSERVATION=NOT_RUN`,
`READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
`update_started=false`, `install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`,
`LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`.

| Поле | Значение |
| --- | --- |
| job_id | `p2-gui-active-mobile-2026-12-29-e5a56e9a` |
| task_sha / task_sha256 | `bfd334d089398a68d064379daf9aa70e665f77e9` / `526045a895d444950179c6142c75dab7bd139b6f14858e5782cb7083353d22fc` |
| candidate / parent | `e5a56e9aca6ca595c17d51b4396129e364d6dfed` / `f4d6a3dda5549be704c64db3da53b427311c915d` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/gui-active-mobile-20261229` / `06b4140f3a4ffbb4c79c793af044299fd95a427c713d3a6f3a678e310d5b2f30` |
| candidate_tar / parent_tar | `d7191e6a2c4efd4ea0aed0c39fbf06563326c147af7d27ccabfd1ee19872a78b` / `6df6302a3b3caa449c9171f126c3f32b197145b97b9367ee4192eee99f5f4ceb` |
| files / gui / delta / names | `3759e641…` (3 файла) / `ead5bc8e…` (2 файла Qt) / `6d44019b…` (3 файла) / `5c363e68…` (39) |
| prior_report_sha / MD / JSON | `dcc46d212877a8f4f10a386ec87778dd8218080a` / `cc8c53189facf1ddc6d2fdc5b1d00af71c4959f7a1e721665717ef88853185b7` / `f44139903ae3b064445f119d30cc518486818635222298a700bf78c37caa5956` |
| Время | `started_at_utc=2026-12-29T18:23:00Z`, VM `18:26:27–18:36:13Z`, `finished_at_utc=2026-12-29T18:39:38Z` |

## Привязка, входы, образ

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `e5a56e9a…`; от цели
  `0←102`, от R2-основы `cf36f302…` — `0←42`. Кандидат меняет
  `tests/test_vpn_ui_dashboard.py`, `vpn_ui/xgw/backend.py`, `vpn_ui/xgw/overview.py`;
  поставка относительно R2 меняет `src/xgw/watch/status.py` и два файла Qt (`delta`);
  бандл, `candidate.tar`, `parent.tar`, гуи-диф, карточка и прежние отчёты (`dcc46d21…`,
  `85ccc535…`) сверены.
- **INPUTS=PASS:** 7 входов — `candidate.tar` `d7191e6a…`, `parent.tar` `6df6302a…`,
  `gui` `ead5bc8e…`, `delta` `6d44019b…`, `names` `5c363e68…`, `prior.xml` `1df762c5…`
  (протокол 91/91), `sources.sha256` `174cf1fc…`.
- **IMAGE=PASS:** принятый образ Qt `56c6af44…` сверен; создан новый qcow2-оверлей и новый
  instance-id; после прогона `qemu-img check` — без ошибок; исходный образ не изменён
  (`sha256sum -c` — OK).

## PACKAGES = PASS

- Гость: `--prepare-offline-guest` — `OFFLINE_GUEST=PASS`, `PACKAGES=PASS`; ядро
  6.8.0-155.155, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2.
- **Расхождений с принятым окружением нет:** хеш `environment.txt` —
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`, совпадает с
  принятым стендом; сравнение файла окружения — идентично.
- `environment.txt` `cac36309…`, `PACKAGES.log` `4079db5b…`.

## BASELINE = PASS (родитель: 6 ожидаемых отказов, 1 успех)

Родительское дерево с единственным добавленным тестом кандидата, offscreen, тот же
изолированный гость. `7` сценариев: **6 failed, 1 passed**; `RC=1`; отказы — только
ожидаемые, без ошибок импорта или стенда.

| Сценарий | Первое несовпадение на родителе | Причина |
| --- | --- | --- |
| `legacy_name` | активным остаётся скрытый тег (не пусто/не авто) | устаревшее закрепление по имени не сброшено при скрытии сервера |
| `legacy_alias` | активным остаётся скрытый тег | устаревший псевдоним продолжает считаться текущим |
| `legacy_selected` | на карте непустой код страны вместо пустого | выбранный скрытый сервер всё ещё задаёт страну карты |
| `retired` | активным остаётся скрытый тег | выведенный сервер не исключён из активного выбора |
| `mobile_pin` | активным остаётся скрытый тег | запрещённая мобильная группа не исключена при `pin` |
| `mobile_main` | активным остаётся скрытый тег | запрещённая мобильная группа не исключена при `main` |
| `mobile_selected` | — (passed) | прежнее поведение сохранено |

Итого на родителе: **6 отклонённых сценариев** (все — расхождение «скрытый сервер
остаётся текущим/на карте») и **1 успешный** (`mobile_selected`).

## TARGET / DASHBOARD / SIDEBAR / WINDOW / MAP / X11

- **TARGET=7/7** (`RC=0`, 22,24 с): все семь сценариев `test_hidden_server_cannot_be_current`
  на кандидате прошли — при скрытой метке, псевдониме, выбранном, выведенном сервере,
  мобильных `pin`/`main` скрытый сервер не становится текущим; `mobile_selected` сохраняет
  поведение.
- **DASHBOARD=104/104** (`RC=0`, 220,43 с): карточка, текущий тег, история; при выключенной
  мобильной группе скрытый сервер не отображается как активный, после возврата разрешения и
  подтверждения шлюза сведения восстанавливаются, после повторного запрета исчезают;
  одиночный `selected` без `pin`/`main` использует только доступный маршрут; обычная
  подписка отображается после возврата.
- **SIDEBAR=44/44** (`RC=0`, 20,82 с); **WINDOW=9/9** (`RC=0`, 39,28 с), включая
  `test_map_tracks_a_pin_change_and_restoration_from_gateway_state`; **MAP=1/1**
  (`RC=0`, 7,93 с) — карта следует за подтверждённой страной и не показывает страну
  скрытого сервера.
- **X11=9/9** (`RC=0`, 28,66 с) под Xvfb + `dbus-run-session`: 7 сценариев TARGET и два
  дополнительных — `test_mobile_group_stays_separate_and_restores_subscription_filter`,
  `test_map_tracks_a_pin_change_and_restoration_from_gateway_state`; повторы X11 успешны.
- **Уникальные идентификаторы:** 158; TARGET ⊂ DASHBOARD и TARGET ⊂ X11; пропусков нет;
  `steps.log` — `BASELINE RC=1`, `TARGET RC=0`, `DASHBOARD RC=0`, `SIDEBAR RC=0`,
  `WINDOW RC=0`, `MAP RC=0`, `X11 RC=0`.
- **PRIOR_XML=PASS:** 91/91 прежних проверок, пересечения с новыми идентификаторами нет.
- `steps.log` `31b5e337…`, `contract-check.log` `6df6cfbe…`; XML: BASELINE `cf3168b2…`,
  TARGET `383599d9…`, DASHBOARD `db350070…`, SIDEBAR `6fddec32…`, WINDOW `fbc91279…`,
  MAP `d91c5a4f…`, X11 `02d6645c…`.

## Изоляция, SHUTDOWN и сохранность

- VM: KVM, 4 vCPU, 4096 МБ, `-nic none` (сети нет), входной диск только для чтения
  (`ro,relatime`), отдельный диск результатов, без общих каталогов; единственный сетевой
  интерфейс гостя — `lo`; новый instance-id. Тесты — в одном сеансе обычного пользователя;
  `noble_vm_baseline.sh --prepare-offline-guest` применялся только внутри одноразового
  офлайн-гостя. Шлюз не читался и не изменялся.
- Гость штатно выключен; `QEMU_RC=0`; `SHUTDOWN=PASS` (`guest_power_down=true`,
  `image_check_exit=0`, `qemu_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`);
  `qemu-img check` — без ошибок (оверлей 0,74 % занято). Принятый образ не изменён.
  Серийный журнал гостя сохранён приватно; путь не публикуется.
- `IMAGE-CHECK.log` `aa546e78…`, `SHUTDOWN.json` `b766c513…`, серийный журнал
  `bb4f14b4…`, журнал запуска хоста `7618c3ff…`.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `IMAGE=PASS`, `PACKAGES=PASS`,
`BASELINE=PASS` (6 ожидаемых отказов, 1 успех), `TARGET=PASS` 7/7, `DASHBOARD=PASS`
104/104, `SIDEBAR=PASS` 44/44, `WINDOW=PASS` 9/9, `MAP=PASS` 1/1, `X11=PASS` 9/9,
`PRIOR_XML=PASS` 91/91, `SHUTDOWN=PASS`, `OVERALL=PASS`. Недоступный сервер при скрытой
метке, псевдониме, выбранном, выведенном или запрещённой мобильной группе не остаётся
текущим и не показывает страну на карте; при возврате разрешения и подтверждении шлюза
сведения восстанавливаются, при повторном запрете исчезают. Рабочий шлюз не затрагивался:
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Для установки R3
нужны отдельное согласование владельца, свежий строгий преддопуск, проверенная копия и
возврат к R2 при отказе.
