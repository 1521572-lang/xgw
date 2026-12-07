# ThinkCentre · R-05 · штатный демон после установки и перезапуска

Проверка настоящего установленного юнита `xgw.service` в одноразовой Ubuntu VM: установщик,
запуск до сети, перезагрузка контейнера, перезапуск демона и удаление выполняет штатный стенд
`tests/stand/test_machine.py` на «машине» — контейнере `systemd-nspawn` с оверлеем поверх корня
VM. Закрепление и локальные контракты пройдены: **`PIN=PASS`**, **`R05_CONTRACTS=PASS`**
(4 из 4 случаев, 3 узла). Стенд выполнен трижды: локальные узлы установки, загрузки и удаления
стабильно зелёные (4 из 5), **новый узел `test_installed_daemon_sandbox_survives_restart`
не проходит**: после `systemctl restart xgw.service` состояние не становится свежим `HEALTHY`
за 90 с (`assert wait_for(healthy, 90)`), в журнале демона — повторяющиеся провалы сквозной
проверки `TLS: [SSL: UNEXPECTED_EOF_WHILE_READING]` и отказ чтения файла подписки
(`Errno 13`, `ProtectHome=read-only`). Итог фазы — **`R05_SYSTEMD=FAIL`** (4/5).
**`CLEANUP=PASS`** во всех прогонах. Первой ошибки нет: узлы прошли до проверяемого шага,
первый сбой — новый узел после перезапуска демона.

| Поле | Значение |
| --- | --- |
| ID | `p1-r05-installed-daemon-vm-2026-12-07-4d746e4d` |
| SHA ТЗ (коммит публикации) | `f4b4ba678e5c5bbbaa86051ed92c52853c206565` |
| Кандидат | `4d746e4d80fb2c5d993e1ac476fe6d27aa0adc3d` |
| Родитель и предок бандла | `49f5fc149d2614372d505b483fcf844d818f32a1` |
| Ветка бандла | `refs/heads/test/r05-installed-daemon-vm-20261207` |
| SHA-256 бандла | `1c630c87dd9921861e127a639ee580baba74f792447dc24a27f504750cdf7869` — **совпал** (1676 байт) |
| Хост | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро `7.0.0-44-generic`, QEMU 8.2.2 с KVM; load average на хосте в период прогонов ≈ 4,8–8,7 на 4 ядрах |
| VM | Ubuntu 24.04.5 LTS (cloud image), ядро **`6.8.0-147-generic`**, **systemd 255 (255.4-1ubuntu8.19)**, 4 vCPU, 6 ГиБ RAM, virtio 20 ГиБ, user-mode NAT; «машина» стенда — `systemd-nspawn` с оверлеем поверх корня VM |
| Предпосылки в VM | `systemd-nspawn`, `machinectl`, `nsenter` (systemd-container), NetworkManager 1.46, nftables, ufw, iproute2, `sstp-client`, `dnsmasq-base`; кэш `.deb` для контейнера: `dnsmasq` 2.91-0ubuntu0.24.04.2 + сетевые пакеты |
| Ядра и Python | Xray **26.11.9** (`676eaf6`, go 1.27.3) с `geoip.dat`/`geosite.dat`; Python 3.12.3, pytest 9.2.0 (venv `/home/ubuntu/xgw-venv`) |
| Время UTC | 2026-12-07T13:25Z — 13:56Z (прогон стенда 1: 13:36–13:42, 2: 13:44–13:48, 3: 13:50–13:56) |
| Режим | на хосте без привилегий; фазы A и стенда — в одноразовой VM (root в VM и в контейнере); хост и шлюз не менялись |

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | `TASK_SHA` = коммит карточки; sha256 бандла, `bundle verify` (предок `49f5fc14…`); кандидат и родитель совпали |
| `R05_CONTRACTS` | **PASS** | 4 из 4 случаев (3 узла) `tests/test_install.py`, `tests/test_cores.py`, `RC=0`, 15,09 с |
| `R05_SYSTEMD` | **FAIL** | 4 из 5 узлов; новый узел перезапуска демона не зелёный (3 прогона: 1 и 3 — нет `HEALTHY` за 90 с, 2 — снимок закалки нового `MainPID` показал `Umask=0000`, `NoNewPrivs=0`) |
| `CLEANUP` | **PASS** | нет машины `xgwm`, пространств имён `xgwm-inet`/`xgwm-lan`, ссылок и монтирований стенда во всех трёх прогонах |

## Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `fetch` по `TASK_SHA`, `log -1 --format=%H -- <карточка>` | **PASS** |
| SHA-256 бандла, `bundle verify` (предок `49f5fc14…`) | **PASS** (`1c630c87…`, 1676 байт) |
| `fetch` из бандла, кандидат и родитель | `4d746e4d…` / `49f5fc14…` — **совпали** (`rev-parse <candidate>^`) |
| `archive` кандидата | 54 новых строки в `tests/stand/test_machine.py` — новый узел стенда |

## Локальные контракты (`R05_CONTRACTS`)

`pytest` от обычного пользователя VM, отдельный `--basetemp`, JUnit сохранён:

| Узел | Случаев | Итог |
| --- | --- | --- |
| `tests/test_install.py::test_daemon_unit_is_sandboxed` | 1 | **PASS** |
| `tests/test_install.py::test_boot_recovery_unit_orders_each_core_and_is_not_enabled` | 1 | **PASS** |
| `tests/test_cores.py::test_boot_recovers_only_its_core_without_restarting_a_service` | 2 (параметризация) | **PASS** |
| Итого | **4** | **4 passed / 0 failed / 0 skipped, 15,09 с** |

## Штатный юнит (`R05_SYSTEMD`)

Команда — `sudo pytest` пяти узлов стенда, таймаут 1800 с. Установка, загрузка до сети и
удаление прошли во всех трёх прогонах; новый узел перезапуска демона — ни в одном.

| Узел стенда | Прогон 1, с | Прогон 2, с | Прогон 3, с | Итог |
| --- | --- | --- | --- | --- |
| `test_diag_before_install_has_no_failures` | 112,2 | PASS | 108,9 | **PASS** |
| `test_install` | 50,5 | PASS | 52,6 | **PASS** |
| `test_everything_comes_up_after_reboot_rules_before_network` | 23,1 | PASS | 23,5 | **PASS** |
| `test_installed_daemon_sandbox_survives_restart` | 91,9 | FAIL | 92,1 | **FAIL** |
| `test_uninstall_returns_the_system_to_its_original_state` | 38,7 | PASS | 42,0 | **PASS** |
| Итого | 1 failed, 4 passed (319,7 с) | 1 failed, 4 passed (247,1 с) | 1 failed, 4 passed (322,1 с) | — |

Что подтверждено до перезапуска демона (во всех прогонах, проверки узла до шага restart):

| Проверка | Наблюдение |
| --- | --- |
| Эффективные поля юнита | `ActiveState=active`, `SubState=running`, `UMask=0077`, `NoNewPrivileges=yes`, `PrivateTmp=yes`, `ProtectSystem=strict`, `ProtectHome=read-only`, `MemoryDenyWriteExecute=yes` — совпали |
| Ядро для `MainPID` | `Umask=0077`, `NoNewPrivs=1`, `Seccomp=2` — активный фильтр seccomp |
| Набор возможностей | `CapBnd` = `CAP_SETUID | CAP_SETGID | CAP_NET_ADMIN | CAP_NET_RAW` — ровно предусмотренный |
| Маршрут через VPN до перезапуска | `_exit_ip(gw) == VIA_VPN` — прошёл |
| `MainPID` Xray до перезапуска | получен и сохранён для сверки после перезапуска |

После `systemctl restart xgw.service`:

| Проверка | Прогон 1 | Прогон 2 | Прогон 3 |
| --- | --- | --- | --- |
| `MainPID` демона сменился (без самих PID) | **да** | **да** | **да** |
| Закалка нового `MainPID` | подтверждена | **нет**: `Umask=0000`, `NoNewPrivs=0` | подтверждена |
| Свежий `HEALTHY` за 90 с | **нет** | не проверялся (сбой раньше) | **нет** |
| PID Xray сохранился | не проверен (после `HEALTHY`) | не проверен | не проверен |
| Путь через VPN после перезапуска (машина и LAN) | не проверен (после `HEALTHY`) | не проверен | не проверен |

Причина незавершённой проверки — демон после перезапуска не выходит в `HEALTHY`. Журнал
`xgw.service` в прогонах 1 и 3 (одинаковая картина):

| Время UTC (прогон 3) | Событие |
| --- | --- |
| 13:53:20 | старт демона после перезапуска; `nfqws2: off`; предупреждение о бюджете проверок (≈1135 МБ/сут > 1024 МБ) |
| 13:53:20 | подписка stand: прямое чтение файла в `/home` отклонено (`Errno 13`, `ProtectHome=read-only`), использован кэш (3 сервера) |
| 13:53:33–13:54:39 | сквозная проверка не проходит: `TLS: [SSL: UNEXPECTED_EOF_WHILE_READING]`, повторы каждые 9–11 с |
| 13:54:39 | `wait_for(healthy, 90)` исчерпан — состояние не `HEALTHY` |

Стендовая «машина» при этом исправна: установка возвращает систему к исходному состоянию,
удаление проходит, очистка после каждого прогона — `CLEANUP=PASS`. Сбой локализован в новом
узле: он ждёт `HEALTHY` не дольше 90 с и сверяет закалку сразу после перезапуска; в прогоне 2
снимок закалки нового процесса разошёлся (`Umask=0000`, `NoNewPrivs=0`), что говорит о
нестабильности/гонке в момент перезапуска, а не о стабильном дефекте юнита — в прогонах 1 и 3
закалка нового `MainPID` при этом подтверждена.

## Очистка (`CLEANUP`)

Во всех трёх прогонах после теста: машины `xgwm` нет (`machinectl show`), пространств имён
`xgwm-inet`/`xgwm-lan` нет, ссылок `xgwm-wan`/`xgwm-lan` нет, оверлей и tmpfs стенда
размонтированы — `CLEANUP=PASS`. Временные каталоги, JUnit, журналы стенда и консоль контейнера
остались в закрытом каталоге одноразовой VM; хост и шлюз не затрагивались (XGW на хосте —
`HEALTHY`, конфигурация не менялась).

## Первая ошибка

Первой ошибки нет: закрепление, контракты и четыре узла стенда прошли. Первый сбой — новый
узел `test_installed_daemon_sandbox_survives_restart`:

```
tests/stand/test_machine.py:977: assert wait_for(healthy, 90), box.journal(unit)
AssertionError: ... сквозная проверка не прошла:
  TLS: [SSL: UNEXPECTED_EOF_WHILE_READING] EOF occurred in violation of protocol
  ... assert None
```

В прогоне 2 тот же узел упал раньше и иначе:

```
tests/stand/test_machine.py:969: assert effective_daemon() != daemon
tests/stand/test_machine.py:956: {'NoNewPrivs': '0', 'Umask': '0000'} !=
                                 {'NoNewPrivs': '1', 'Umask': '0077'}
```

## Границы

Проверка выполнена в одноразовой VM (KVM, 4 vCPU, 6 ГиБ) под нагрузкой хоста ≈ 4,8–8,7 на
4 ядрах: стенд поднимает контейнер `systemd-nspawn` с оверлеем поверх корня VM, поэтому
абсолютные задержки загрузки и проб выше, чем на выделенной машине. Вывод ограничен тремя
прогонами на этой VM; новый узел мог бы пройти на менее загруженном хосте — для решения нужен
повтор на целевой машине. Сетевые пробы стенда синтетические (свой origin и DNS-заглушка,
подписка из файла); реальный WAN, шлюз ThinkCentre и его сеть не затрагивались.

## Итог

`PIN=PASS`, `R05_CONTRACTS=PASS` (4/4), `R05_SYSTEMD=FAIL` (4/5 узлов; новый узел перезапуска
демона не зелёный в трёх прогонах: два раза нет `HEALTHY` за 90 с из-за провалов сквозной
проверки TLS и отказа чтения файла подписки, один раз — расхождение снимка закалки нового
`MainPID`), `CLEANUP=PASS`. Установка, запуск до сети, перезагрузка контейнера и удаление
штатного юнита работают; до перезапуска подтверждены `UMask=0077`, активный seccomp,
`NoNewPrivileges`, предусмотренный набор возможностей и путь через VPN. После перезапуска
`MainPID` меняется, но свежий `HEALTHY` не наступает, поэтому сохранение PID Xray и рабочий путь
через VPN после перезапуска не подтверждены. Первой ошибки нет.
