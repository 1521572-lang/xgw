# ThinkCentre · R-20 · Unix-сокет метрик в установленном XGW

Интеграционная проверка кандидата, который переводит управляемый XGW на Unix-сокет метрик
`/run/xgw-xray/metrics.sock`: клиент выбирает транспорт из применённого конфига и при
перезапуске ждёт ответа сокета до подтверждения применения. Прогон в одноразовой VM:
**`PIN=PASS`**, **`R20_SYSTEMD=PASS`** (все шесть узлов, включая новый
`test_installed_xray_metrics_are_group_only`), **`CLEANUP=PASS`**, но
**`R20_CONTRACTS=FAIL`**: из 708 локальных тестов 707 прошли, а
`tests/test_daemon.py::test_zapret2_tick_uses_api_and_restores_vpn_after_worker_death`
падает на `assert zapret2.active(...)` (маршрут zapret2 не восстанавливается после пересборки).
Сбой воспроизведён 3/3 в изоляции, тогда как на родителе `646eb205` тот же тест проходит 2/2 в
той же VM — это регрессия кандидата. Первой ошибки нет.

| Поле | Значение |
| --- | --- |
| ID | `p2-r20-metrics-integrated-2026-12-07-b2a442e2` |
| SHA ТЗ (коммит публикации) | `d85219224cc42ccbf115e1c4d190831beffbdf3b` |
| Кандидат | `b2a442e2db7b5b7ba063e03ae615332d9795d667` |
| Родитель и предок бандла | `646eb205e6bab6d1e67693954feb6095cbc42f05` |
| Ветка бандла | `refs/heads/test/r20-metrics-integrated-20261207` |
| SHA-256 бандла | `89b0ea865e57f92ba0057ffe4a5755bc0ea78bf1a7ea99f27a5b737ad68498a9` — **совпал** |
| Хост | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро `7.0.0-44-generic`, QEMU 8.2.2 с KVM; load average на хосте в период прогона ≈ 5–6 на 4 ядрах |
| VM | Ubuntu 24.04.5 LTS (cloud image), ядро **`6.8.0-147-generic`**, systemd 255 (255.4-1ubuntu8.19), 4 vCPU, 6 ГиБ RAM, virtio 20 ГиБ, user-mode NAT; «машина» стенда — `systemd-nspawn` с оверлеем поверх корня VM |
| Предпосылки в VM | `systemd-container`, NetworkManager, nftables, ufw, iproute2, `sstp-client`, `dnsmasq-base`, кэш `.deb` (dnsmasq 2.91); Xray **26.11.9** (`676eaf6`, go 1.27.3) с `geoip.dat`/`geosite.dat`; Python 3.12.3, pytest 9.2.0 |
| Время UTC | 2026-12-07T16:18Z — 16:52Z (фаза A — 16:23:40, стенд — 16:43:39…16:48:17) |
| Режим | на хосте без привилегий; фазы A и стенда — в одноразовой VM; хост и шлюз не менялись |

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | `TASK_SHA` = коммит карточки; sha256 бандла, `bundle verify` (предок `646eb205…`); кандидат и родитель совпали |
| `R20_CONTRACTS` | **FAIL** | 708 тестов: **707 passed / 1 failed / 0 skipped**, `RC=1`, 1167,4 с; сбой в `test_zapret2_tick_uses_api_and_restores_vpn_after_worker_death` |
| `R20_SYSTEMD` | **PASS** | 6 из 6 узлов, 275,9 с, 0 failed; новый узел `test_installed_xray_metrics_are_group_only` — PASS |
| `CLEANUP` | **PASS** | нет машины `xgwm`, пространств имён `xgwm-inet`/`xgwm-lan`, ссылок и монтирований стенда; временный каталог контрактов и стенда остаётся в закрытом каталоге VM |

## Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `fetch` по `TASK_SHA`, `log -1 --format=%H -- <карточка>` | **PASS** |
| SHA-256 бандла, `bundle verify` (предок `646eb205…`) | **PASS** (`89b0ea86…`) |
| `fetch` из бандла, кандидат и родитель | `b2a442e2…` / `646eb205…` — **совпали** (`rev-parse <candidate>^`) |
| `archive` кандидата | 20 файлов, в том числе `src/xgw/xraycore/metrics.py` (+83), `generator/builder.py` (+22), `apply/applier.py` (+19), `diag.py` (+25), `tests/stand/test_machine.py` (+53) |

## Локальные контракты (`R20_CONTRACTS`)

`pytest` от обычного пользователя VM по 11 файлам тестов, отдельный `--basetemp`, JUnit сохранён:

| Показатель | Значение |
| --- | --- |
| Всего тестов | **708** |
| passed / failed / errors / skipped | **707 / 1 / 0 / 0** |
| Длительность | 1167,4 с (0:19:27) |
| `R20_CONTRACTS RC` | **1** |

Отдельные проверки, которые карточка просит разобрать по JUnit, — все **PASS**:

| Проверка | Тест | Итог |
| --- | --- | --- |
| Оба ответа через сокет | `test_fetch_metrics_over_unix_socket[200]`, `[302]` | **PASS / PASS** |
| Выбор старого loopback-порта из применённого конфига | `test_applied_metrics_uses_legacy_port_only_when_declared` | **PASS** |
| Оба исхода миграции | `test_metrics_transport_migration_waits_for_the_socket[True]`, `[False]` | **PASS / PASS** |
| Чтение метрик через настроенный endpoint | `test_fetch_reads_metrics_from_the_configured_endpoint` | **PASS** |
| Сокет API только для группы xray | `test_xray_api_socket_is_open_only_to_the_xray_group` | **PASS** |

Единственный сбой:

```
tests/test_daemon.py:4626: in test_zapret2_tick_uses_api_and_restores_vpn_after_worker_death
    assert zapret2.active(engine.read_json(daemon.paths.xray_config_file))
E   AssertionError: assert False
```

Смысл сбоя: после пересборки конфига с изменёнными `routing.direct_domains` демон проходит шаг
`route_reconcile`, первый тик честно снимает маршрут zapret2, но второй тик не возвращает его в
применённый `xray/config.json` — `zapret2.active()` видит конфиг без маршрута. Тест изолированно
падает **3 из 3** раз (около 11–13 с на прогон), а на родителе `646eb205` в той же VM и с тем же
Xray/venv проходит **2 из 2** раз. Причина — в изменениях кандидата в цепочке применения: `apply/applier.py::_restart_and_wait`
теперь ждёт ответа Unix-сокета метрик, а `generator/builder.py` добавляет вход `xgw-metrics-in`
и правило в начало `routing.rules`; вероятный механизм — пересборка в тестовой обвязке не
доходит до восстановления маршрута zapret2. Это не сетевая среда и не нагрузка: A/B на одном и
том же дереве и VM различается только кандидатом.

## Штатная служба в VM (`R20_SYSTEMD`)

`sudo pytest` шести узлов стенда, таймаут 1800 с. Все шесть зелёные:

| Узел стенда | Время, с | Итог |
| --- | --- | --- |
| `test_diag_before_install_has_no_failures` | 125,88 | **PASS** |
| `test_install` | 49,99 | **PASS** |
| `test_everything_comes_up_after_reboot_rules_before_network` | 27,39 | **PASS** |
| `test_installed_daemon_sandbox_survives_restart` | 20,09 | **PASS** |
| `test_installed_xray_metrics_are_group_only` | 8,51 | **PASS** |
| `test_uninstall_returns_the_system_to_its_original_state` | 42,33 | **PASS** |
| Итого | **275,9** | **6 passed / 0 failed / 0 skipped** |

Новый узел `test_installed_xray_metrics_are_group_only` (все проверки прошли):

| Пункт | Наблюдение |
| --- | --- |
| Применённый конфиг | `metrics` = только `{tag: metrics}`; первое правило маршрутизации — `inboundTag: ["xgw-metrics-in"] → outboundTag: "metrics"` |
| Права сокета | `/run/xgw-xray/metrics.sock` — владелец `xray:xray`, режим **`660`** |
| Отсутствие прежнего TCP-слушателя | на бывшем loopback-порту метрик (`ss -H -ltn sport = :<порт>`) слушателей нет |
| Чтение с группой | клиент `nobody` с дополнительной группой `xray` читает снимок: в ответе есть `stats` и `observatory` |
| Чтение без группы | тот же клиент без группы получает `PermissionError` (код 77) |
| Перезапуск службы | после `systemctl stop/start xgw-xray, xgw` сокет появляется снова (≤30 с), `MainPID` Xray меняется, права и доступ группы те же |
| Свежий статус и маршрут | свежий `HEALTHY` появился после перезапуска (≤90 с), маршрут через тестовый VPN восстановлен (≤60 с) |

## Очистка (`CLEANUP`)

После стенда: машины `xgwm` нет, пространств имён `xgwm-inet`/`xgwm-lan` нет, ссылок
`xgwm-wan`/`xgwm-lan` нет, оверлей и tmpfs стенда размонтированы — `CLEANUP=PASS`. Каталоги
контрактов и стенда, JUnit и журналы остались в закрытом каталоге одноразовой VM (тела
снимков метрик — там же); на хосте остались только обезличенные JUnit-копии. Хост и шлюз не
затрагивались (XGW на хосте — `HEALTHY`, конфигурация не менялась).

## Первая ошибка

```
tests/test_daemon.py:4626: assert zapret2.active(engine.read_json(daemon.paths.xray_config_file))
AssertionError: assert False
  where False = zapret2.active({'log': ..., 'api': {'tag': 'api', 'listen': '.../api.sock', ...},
                                'metrics': {'tag': 'metrics'}, 'stats': {}, ...})
```

Это единственный сбой контрактов; он воспроизводится 3/3 в изоляции и отсутствует на родителе
(2/2 PASS в той же VM). Остальные 707 тестов, включая все проверки сокета метрик, выбора
loopback-порта и обоих исходов миграции, прошли.

## Границы

Проверка выполнена в одноразовой VM (KVM, 4 vCPU, 6 ГиБ) при load average хоста ≈ 5–6 на
4 ядрах. Стенд синтетический (свой origin, DNS-заглушка, подписка из файла), контракты — на
непривилегированном пользователе с отдельным `--basetemp`. Вывод ограничен этой VM; реальный
WAN, шлюз ThinkCentre и его сеть не затрагивались. Интеграция транспорта с генератором и
клиентом XGW проверена только синтетическим стендом; итоговый критерий R-20 остаётся за
следующим этапом.

## Итог

`PIN=PASS`, `R20_CONTRACTS=FAIL` (707/708: регрессия в
`test_zapret2_tick_uses_api_and_restores_vpn_after_worker_death`, воспроизведена 3/3, на
родителе проходит), `R20_SYSTEMD=PASS` (6/6, включая новый узел сокета метрик с правами
`0660` только для группы `xray`), `CLEANUP=PASS`. Установленный XGW корректно работает через
Unix-сокет метрик, но кандидат ломает восстановление маршрута zapret2 при пересборке конфига —
это нужно исправить до приёмки R-20. Первой ошибки нет.
