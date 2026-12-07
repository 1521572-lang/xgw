# ThinkCentre · R-30/R-31 · первый вход и возврат к VPN после установки

Проверка установленного XGW в одноразовой VM: сначала локальный вход после перезагрузки до
первой подписки и восстановление тестового VPN из панели, затем запрос Standalone с заведомо
отсутствующим обработчиком и возврат к VPN после восстановления настройки. Итоги:
**`PIN=PASS`**, **`R30_R31_CONTRACTS=PASS`** (13 из 13), **`R30_FIRST_RUN=PASS`**
(первые шесть узлов стенда), **`R31_VPN_RETURN=PASS`** (седьмой узел), **`UNINSTALL=PASS`**
(восьмой узел), **`CLEANUP=PASS`**. Пропущенных (`NOT_RUN`) и заблокированных (`BLOCKED`) фаз
нет. Первой ошибки нет.

| Поле | Значение |
| --- | --- |
| ID | `p1-r30-r31-installed-first-run-2026-12-07-1ce4794e` |
| SHA ТЗ (коммит публикации) | `e9351a662839f5ab45fda6392e43ae08d4f72ecc` |
| Кандидат | `1ce4794e14a230d321bee4182e55d337816289ad` |
| Родитель и предок бандла | `17314a1095dab3738523bc98162103b800bd26bf` |
| Ветка бандла | `refs/heads/test/r30-r31-installed-first-run-20261207` |
| SHA-256 бандла | `3766f23f9424ab1187d793520cb4bf8930be1a14d3216f535a67abe3d5e8d611` — **совпал** |
| Хост | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро `7.0.0-44-generic`, QEMU 8.2.2 с KVM; load average на хосте в период прогона ≈ 8,4–9,7 на 4 ядрах |
| VM | Ubuntu 24.04.5 LTS (cloud image), ядро **`6.8.0-147-generic`**, systemd 255 (255.4-1ubuntu8.19), 4 vCPU, 6 ГиБ RAM, virtio 20 ГиБ, user-mode NAT; «машина» стенда — `systemd-nspawn` с оверлеем поверх корня VM |
| Предпосылки в VM | `systemd-container`, NetworkManager, nftables, ufw, iproute2, `sstp-client`, `dnsmasq-base`, кэш `.deb` (dnsmasq 2.91); Xray **26.11.9** (`676eaf6`, go 1.27.3) с `geoip.dat`/`geosite.dat`; Python 3.12.3, pytest 9.2.0 |
| Время UTC | 2026-12-07T18:31Z — 18:41Z (фаза A — 18:31:37, стенд — 18:32:53…18:40:57) |
| Режим | на хосте без привилегий; фазы A и стенда — в одноразовой VM; хост и шлюз не менялись |

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | `TASK_SHA` = коммит карточки; sha256 бандла, `bundle verify` (предок `17314a10…`); кандидат и родитель совпали |
| `R30_R31_CONTRACTS` | **PASS** | 13 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 32,1 с |
| `R30_FIRST_RUN` | **PASS** | первые шесть узлов стенда — все PASS |
| `R31_VPN_RETURN` | **PASS** | узел `test_unavailable_standalone_worker_is_unconfirmed_and_vpn_can_return` — PASS |
| `UNINSTALL` | **PASS** | узел `test_uninstall_after_the_panel_keeps_only_the_users_settings` — PASS |
| `CLEANUP` | **PASS** | нет машины `xgwm`, пространств имён `xgwm-inet`/`xgwm-lan`, ссылок и монтирований стенда |

## Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `fetch` по `TASK_SHA`, `log -1 --format=%H -- <карточка>` | **PASS** |
| SHA-256 бандла, `bundle verify` (предок `17314a10…`) | **PASS** (`3766f23f…`) |
| `fetch` из бандла, кандидат и родитель | `1ce4794e…` / `17314a10…` — **совпали** (`rev-parse <candidate>^`) |
| `archive` кандидата | `tests/stand/test_machine.py` (+67 строк) — новый узел возврата к VPN |

## Локальные контракты (`R30_R31_CONTRACTS`)

`pytest` от обычного пользователя VM по шести целевым наборам, отдельный `--basetemp`, JUnit
сохранён:

| Тест | Время, с | Итог |
| --- | --- | --- |
| `test_first_run_panel_login_works_without_subscriptions_or_running_xray` | 2,19 | **PASS** |
| `test_whole_gateway_standalone_is_revision_bound_and_return_is_pending` | 0,13 | **PASS** |
| `test_lan_page_distinguishes_confirmed_standalone_and_return_to_vpn` | 0,01 | **PASS** |
| `test_standalone_tick_closes_direct_route_until_xray_and_worker_recover[running / stopped / restart_pending]` | 4,40 / 4,20 / 3,40 | **PASS ×3** |
| `test_standalone_exit_publishes_pending_route_until_the_next_normal_snapshot` | 4,62 | **PASS** |
| `test_build_without_servers_is_closed_until_queue_is_ready` | 0,06 | **PASS** |
| `test_standalone_cannot_silently_fall_through_to_engine` | 0,06 | **PASS** |
| `test_standalone_config_loads_with_no_probe_urls` | 0,09 | **PASS** |
| `test_fresh_assembly_skips_subscriptions` | 0,05 | **PASS** |
| `test_standalone_waits_before_open_and_closes_after_worker_failure` | 0,05 | **PASS** |
| `test_standalone_reports_waiting_for_vpn_without_opening_the_direct_route` | 0,01 | **PASS** |
| Итого | **32,1** | **13 passed / 0 failed / 0 skipped** |

## Установленная система (`R30_FIRST_RUN`, `R31_VPN_RETURN`, `UNINSTALL`)

Один вызов pytest, восемь узлов в порядке карточки, `-x`, таймаут 1800 с; все восемь зелёные:

| Узел стенда | Время, с | Фаза карточки | Итог |
| --- | --- | --- | --- |
| `test_first_run_creates_the_config_and_changes_nothing_else` | 244,91 | `R30_FIRST_RUN` | **PASS** |
| `test_install_without_a_subscription_holds_traffic` | 74,40 | `R30_FIRST_RUN` | **PASS** |
| `test_panel_is_reachable_only_from_the_machine_itself_and_with_a_session` | 9,52 | `R30_FIRST_RUN` | **PASS** |
| `test_local_admin_access_survives_reboot_before_the_first_subscription` | 23,17 | `R30_FIRST_RUN` | **PASS** |
| `test_sign_in_again_opens_a_one_time_link_in_the_users_browser` | 11,21 | `R30_FIRST_RUN` | **PASS** |
| `test_subscription_added_in_the_panel_resumes_vpn_and_keeps_manual_control` | 28,36 | `R30_FIRST_RUN` | **PASS** |
| `test_unavailable_standalone_worker_is_unconfirmed_and_vpn_can_return` | 19,64 | `R31_VPN_RETURN` | **PASS** |
| `test_uninstall_after_the_panel_keeps_only_the_users_settings` | 62,83 | `UNINSTALL` | **PASS** |
| Итого | **478,7** | — | **8 passed / 0 failed / 0 skipped** |

### Первый вход до подписки (`R30_FIRST_RUN`)

| Проверка | Наблюдение |
| --- | --- |
| Первый запуск установщика | создаётся только `/etc/xgw/config.toml` из примера, остальная система не меняется |
| Установка без подписки | трафик LAN и самого шлюза удерживается, Xray ещё не запущен |
| Панель | доступна только с самой машины и только с сессией (локальный администратор) |
| Вход после перезагрузки | до первой подписки локальный администратор сохраняет доступ, API панели требует вход |
| Повторный вход | открывается одноразовая ссылка в браузере пользователя |
| Добавление подписки из панели | тестовый VPN поднимается, трафик обоих клиентов идёт через него, ручное управление сохраняется |

### Возврат к VPN после Standalone (`R31_VPN_RETURN`)

В стенде запрошен Standalone с заведомо отсутствующим обработчиком
(`/opt/xgw/stand-missing-worker`), затем настройка восстановлена:

| Проверка | Наблюдение |
| --- | --- |
| Панель при отсутствии обработчика | `zapret2.gateway_route = standalone_pending`, `reason = dependency_missing`, `policy_matched = true`; состояние `DEGRADED`, `without_vpn = false` |
| Применённый конфиг | присутствует standalone-маршрут, маршрут zapret2 не активен; правило блокировки для `full:standonly.test` на месте; секция `metrics` не нарушена |
| Маршрут при Standalone | LAN-клиент и сама машина выходят напрямую (`DIRECT`), обычный контрольный запрос к origin идёт напрямую |
| После восстановления настройки | свежий `HEALTHY` с участниками, `gateway_route` снят, standalone-маршрут убран |
| Маршрут после возврата | оба клиента снова через тестовый VPN (`VIA_VPN`) |

Успешный запуск обработчика Standalone и физический WAN остаются отдельными этапами (как и
указано в карточке).

### Удаление (`UNINSTALL`)

`xgw uninstall` проходит без ошибок; остаются только пользовательские настройки (конфиг и
`panel.json`), шлюза и его следов больше нет.

## Очистка (`CLEANUP`)

После стенда: машины `xgwm` нет, пространств имён `xgwm-inet`/`xgwm-lan` нет, ссылок
`xgwm-wan`/`xgwm-lan` нет, оверлей и tmpfs стенда размонтированы — `CLEANUP=PASS`. Токены,
ссылки входа, журналы и JUnit остались в закрытом каталоге одноразовой VM; на хосте — только
обезличенные JUnit-копии. Хост и шлюз не затрагивались: конфигурация XGW на хосте не менялась (хеш
`89bf2a67…` прежний), на момент прогона шлюз был `HEALTHY`; к моменту публикации отчёта он
перешёл в динамическое `DEGRADED` («часть серверов недоступна — замена на запасные») из-за
собственного состояния балансировщика, что к этому ТЗ отношения не имеет.

## Первая ошибка

Первой ошибки нет: закрепление, контракты и все восемь узлов стенда завершились штатно.
`NOT_RUN` и `BLOCKED` отсутствуют.

## Границы

Проверка выполнена в одноразовой VM (KVM, 4 vCPU, 6 ГиБ) при load average хоста ≈ 8,4–9,7 на
4 ядрах. Стенд синтетический (свой origin, DNS-заглушка, подписка из файла); реальный WAN,
шлюз ThinkCentre и его сеть не затрагивались. Первый заход на этот же стенд был прерван из-за
посторонней автоматизации, занявшей тот же локальный SSH-порт VM (внутри машины работали чужие
процессы и контейнер); прогон повторён в изолированной сессии на отдельном порту, результаты
выше — из чистого прогона.

## Итог

`PIN=PASS`, `R30_R31_CONTRACTS=PASS` (13/13), `R30_FIRST_RUN=PASS` (6/6),
`R31_VPN_RETURN=PASS`, `UNINSTALL=PASS`, `CLEANUP=PASS`. Установленный XGW до первой подписки
пускает локального администратора в панель после перезагрузки и удерживает трафик; Standalone
без обработчика даёт `standalone_pending` и `DEGRADED` с прямым маршрутом и блокировкой
выбранного домена, а после восстановления настройки возвращает свежий `HEALTHY` и маршрут
обоих клиентов через тестовый VPN. Первой ошибки нет.
