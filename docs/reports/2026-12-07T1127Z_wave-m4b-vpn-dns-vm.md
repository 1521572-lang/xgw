# ThinkCentre · M4b · сквозной запуск с DNS серверов VPN в VM

Сквозная проверка холодного и тёплого запуска с настоящими процессами Xray и XGW выполнена в
одноразовой VM Ubuntu 24.04 (KVM, 4 vCPU, 6 ГиБ): VPN-выход, TLS-резолвер, адрес назначения и
сертификат создавались локально на стенде. `PIN=PASS`: коммит ТЗ `ffc17cae…`, SHA-256 бандла
совпал, `bundle verify` прошёл, кандидат `613da517…`, родитель/предок бандла `fcd6f90f…`
подтверждены. **`DNS_CONTRACTS=PASS`** — 9/9 локальных контрактов за 14.06 с (227 отсеяно
фильтром `-k 'vpn_server_dns or server_dns'`). **`VM_BOOTSTRAP=PASS`** — 1/1 за 171.19 с:
кэш `dns.hosts` обновился по TLS-резолверу, новый IP сохранился после перезапуска Xray при
выключенном резолвере, в холодном префиксе подставленного IP нет, диагностика показала
`DNS_BLOCKED`. **`CLEANUP=PASS`** — после прогона пространств имён `xgw-*` не осталось.
Первой ошибки нет; отклонений от карточки нет.

| Поле | Значение |
| --- | --- |
| ID | `p1-wave-m4b-vpn-dns-vm-2026-12-07-613da517` |
| SHA ТЗ (коммит публикации) | `ffc17cae32ab54114de3186b901c8479f2be78d7` |
| Кандидат | `613da517efc3673337b464f5f61a9f7e4dc4ce7b` |
| Родитель и предок бандла | `fcd6f90ffd2ac4d1c6019cb214f316daf4381f0f` |
| Ветка бандла | `refs/heads/test/m4b-vpn-dns-vm-20261207` |
| SHA-256 бандла | `557c160b7be77ca26b6de6847c148eb275a8a82b4d24d1bb02fa2e555b849de1` — **совпал** |
| Хост | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро `7.0.0-44-generic`, QEMU 8.2.2 с KVM |
| VM | Ubuntu 24.04.5 LTS (cloud image), ядро `6.8.0-147-generic`, 4 vCPU, 6 ГиБ RAM, virtio 20 ГиБ, user-mode NAT |
| Внутри VM | `iproute2`, `nftables`, `ufw`, OpenSSL; Xray **26.11.9** (`676eaf6`, go1.27.3 linux/amd64) с `geoip.dat`/`geosite.dat` |
| Python / pytest в VM | 3.12.3 / 9.2.0 (venv) |
| Время UTC | 2026-12-07T11:22Z — 11:27Z |
| Режим | непривилегированный на хосте; всё внутри одноразовой VM, хост и шлюз не менялись |

| Фаза | Итог | Проверок | Длительность |
| --- | --- | --- | --- |
| `PIN` | **PASS** | бандл/кандидат/родитель/`bundle verify` | — |
| `DNS_CONTRACTS` | **PASS** | 9 passed / 0 skipped (227 deselected) | 14.06 с |
| `VM_BOOTSTRAP` | **PASS** | 1 passed / 0 skipped | 171.19 с |
| `CLEANUP` | **PASS** | netns после прогона нет | — |

## Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `fetch` по `TASK_SHA`, `log -1 --format=%H -- <карточка>` | **PASS** |
| SHA-256 бандла, `bundle verify` (предок `fcd6f90f…`) | **PASS** (`557c160b…`) |
| `fetch` из бандла, кандидат и родитель | `613da517…` / `fcd6f90f…` — **совпали** |
| Версия Xray | `Xray 26.11.9 … go1.27.3 linux/amd64` |

## Локальные DNS-контракты (`DNS_CONTRACTS`)

| Тест | Результат |
| --- | --- |
| `test_vpn_server_dns_warm_and_cold_start` | **PASS** (0.61 с) |
| `test_vpn_server_dns_cache_never_overrides_direct_answer_or_nxdomain` | **PASS** (0.33 с) |
| `test_server_dns_refreshes_through_tunnel_when_direct_dns_fails` | **PASS** (0.20 с) |
| `test_server_dns_uses_applied_public_address_after_restart` | **PASS** (0.23 с) |
| `test_vpn_server_dns_uses_only_applied_public_domains_and_pinned_probe` | **PASS** (0.23 с) |
| `test_vpn_server_dns_warms_in_background_in_rotation_and_keeps_good_cache` | **PASS** (0.46 с) |
| `test_vpn_server_dns_discards_pending_results_after_path_change[reload]` | **PASS** (0.25 с) |
| `test_vpn_server_dns_discards_pending_results_after_path_change[reset]` | **PASS** (0.36 с) |
| `test_vpn_server_dns_discards_pending_results_after_path_change[unhealthy]` | **PASS** (0.23 с) |
| Итог | **9 passed**, 0 skipped, 14.06 с |

## Сквозной запуск (`VM_BOOTSTRAP`)

Один узел `test_vpn_server_dns_refreshes_over_tls_and_survives_warm_restart`: настоящие Xray и
XGW в сетевых пространствах, локальный TLS-резолвер (self-signed сертификат через OpenSSL),
TLS-ключ и сертификат — во временном закрытом каталоге VM.

| Наблюдение | Результат |
| --- | --- |
| Обновление кэша | Первый `apply` записал в `dns.hosts` начальный адрес VPN-сервера; после переключения на TLS-резолвер (`https://…:8443/dns-query`) фоновая проверка обновила адрес на новый IP. Ожидание до 210 с, фактически уложилось в прогон 169.9 с |
| Тёплый старт | Новый IP остался в `dns.hosts` после остановки службы Xray и повторного `apply --now` при выключенном резолвере |
| Холодный старт | Отдельный стенд без кэша (`dns.hosts` нет): в сгенерированном конфиге домена сервера нет — подставленный IP в холодный префикс не попадает |
| Диагностический исход | `xgw diag` вернул `DNS_BLOCKED: прямой WAN отвечает` (WAN доступен, DNS закрыт) |
| Код / длительность | **0**, 171.19 с |
| Очистка | netns после прогона нет, `CLEANUP=PASS` |

## Первая ошибка и границы

| Поле | Значение |
| --- | --- |
| Первая ошибка | **нет** |
| Отклонения | нет: все фазы выполнены по карточке в подготовленной одноразовой VM |
| Хост | шлюз `HEALTHY`, хэши `/etc/xgw/config.toml` (`89bf2a67…`) и `/etc/xgw/panel.json` (`b42cd972…`) совпали |
| Границы | TLS-ключ, сертификат, журналы и JUnit — в закрытом каталоге VM; опубликован только обезличенный отчёт; VM выключена, overlay-диск удалён |

## Итог

Карточка `ffc17cae…`, кандидат `613da517…` (родитель `fcd6f90f…`, бандл `557c160b…`)
закреплены, **`PIN=PASS`**. **`DNS_CONTRACTS=PASS`** (9/9). **`VM_BOOTSTRAP=PASS`**: кэш
`dns.hosts` обновляется через TLS-резолвер, новый IP переживает перезапуск Xray при выключенном
резолвере, холодный старт не подставляет IP, диагностика показывает `DNS_BLOCKED`.
**`CLEANUP=PASS`**. Первой ошибки нет; хост и шлюз не изменялись.
