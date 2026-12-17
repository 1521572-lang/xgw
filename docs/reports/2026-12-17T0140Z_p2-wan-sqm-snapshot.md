# ThinkCentre · P2 · Снимок очередей WAN и UDP GRO

Проверка `docs/helpers/wan_sqm_snapshot.py`: снимок рабочей дисциплины исходящей очереди,
дочерних очередей и ingress/clsact, а также флагов UDP GRO через `tc -j qdisc show` и
`ethtool -k`; смена WAN или его идентификатора во время чтения аннулирует результат; в отчёт
попадают только обобщённые поля без имени интерфейса и адресов. Итог — **`PASS`**:
`TARGET` 8/8, `REGRESSION` 102/102, `NO_WAN=PASS`, `NATIVE=PASS` (veth в отдельном netns),
`WAN` RC=0 (`observed`, `ipv4_default`); гость завершён штатно (`SHUTDOWN=PASS`);
**`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-wan-sqm-snapshot-2026-12-17-965dc79e` |
| SHA ТЗ (коммит публикации карточки) | `24e36b633c2f378a5a0e0f22a3ab05e6b48624de` |
| Предыдущий отчёт очереди | `5613f91dd51715dd2d86baf969e393e6fd056c79` — предок ТЗ (`2026-12-17T0110Z_p1-zapret2-1-0-9.md`) |
| Кандидат | `965dc79e9950691b2fa94f5e2800deeb2030079b` |
| Родитель и предок бандла | `a972fd02f9a0a82cf263a223fba980152dd8de53` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/wan-sqm-snapshot-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `a4ba0bb8a28df7afe6901681141c1332921f0f8bcfee3a471f165064b6842744` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `3befc5f4c7d91091f7844e9944a69c98cd35313f110d4012e19465a98e6f49c5` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно 2: `docs/helpers/wan_sqm_snapshot.py`, `tests/test_wan_sqm_snapshot.py` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, iproute2 6.1.0, ethtool 6.7, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, iproute2 6.1.0-1ubuntu6.4, ethtool 1:6.7-1build1, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `5cf61d5d-7072-4b81-b660-052ef5d84766` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно два файла; SHA-256 `candidate.tar` сверен на хосте и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; baseline: `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `TARGET` | **PASS** | 8 passed, 0 failed, 0 errors, 0 skipped за 1,80 с (`tests/test_wan_sqm_snapshot.py`); JUnit: 8 tests, 0 failures |
| `REGRESSION` | **PASS** | 102 passed, 0 failed, 0 errors, 0 skipped за 11,17 с, код 0: `test_diag` 62, `test_nfqws2` 38 (`GeneratorTests` 2, `EngineTests` 32, `OffloadJournalTests` 4), `test_m4a_cake_bench` 2 |
| `NO_WAN` | **PASS** | в госте без WAN и без default route (только `lo`): `wan_sqm_snapshot` завершился с кодом 1 и вывел `{"source": "ipv4_default", "status": "wan_unavailable"}` — проверка `NO_WAN=PASS` |
| `NATIVE` | **PASS** | в том же госте: отдельный netns, veth `wan0`/`peer0` без IP, `tc qdisc replace dev wan0 root fq_codel`; помощник `--interface wan0` → `status=observed`, `source=configured`, `operstate=up`, `has_device=false`, `lower_link=true`, `qdiscs={"root":["fq_codel"],"children":[],"hooks":[]}`; в JSON нет имён `wan0`/`peer0`; netns удалён, `/run/netns/…` отсутствует; `NATIVE=PASS`, RC=0 |
| `WAN` | **PASS** | read-only снимок на хосте ThinkCentre (обычный пользователь, `source=ipv4_default`): RC=0, `status=observed`, поля ниже; параметры профиля, имена интерфейсов, адреса, полные выводы `tc`/`ethtool` и журналы не публикуются |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~7,5 с |

Первая ошибка отсутствует; `FINAL_INPUT_SHA_RC=0` — входы после прогона не изменились.

## TARGET: 8/8

| Проверка | Что подтверждено |
| --- | --- |
| `test_reads_qdisc_layers_and_supported_gro_without_leaking_identity` | `tc -j qdisc show dev …` и `ethtool -k …` вызываются только на чтение; `mq` с `root=true` → `qdiscs.root=["mq"]`, два `fq_codel` с `parent` → `children=["fq_codel"]`, `clsact` → `hooks=["clsact"]`; `generic-receive-offload: on` → `{enabled:true, fixed:false}`, `rx-gro-list: off [fixed]` → `{enabled:false, fixed:true}`, отсутствующий `rx-udp-gro-forwarding` → `None`; `has_device=true`, `lower_link=true`; имя интерфейса и приватные опции `tc` в результат не попадают |
| `test_discards_reading_when_wan_changes[route]` | если IPv4 default route во время чтения указывает уже на другой интерфейс, результат отбрасывается: `{"status": "wan_changed", "source": "ipv4_default"}` |
| `test_discards_reading_when_wan_changes[link]` | если у интерфейса изменился `ifindex` во время чтения (идентификатор WAN), результат также отбрасывается: `{"status": "wan_changed", "source": "ipv4_default"}` |
| `test_unreadable_qdisc_does_not_invent_baseline[[]]`, `[{"kind":"cake"}]`, `[[{"kind":"private/path","root":true}]]` | при пустом/не-списочном/некорректном выводе `tc` и недоступном `ethtool` — `status=qdisc_unavailable`, `qdiscs=None`, все значения `gro` — `None`; базовая линия не выдумывается |
| `test_refuses_to_measure_configured_lan` | если сконфигурированный WAN совпадает с LAN (`wan_if == lan_if`), снимок не делается: `{"status": "wan_unavailable", "source": "configured"}` |
| `test_samples_default_wan_when_gro_is_unavailable` | без настроенного WAN выбирается интерфейс IPv4-маршрута по умолчанию (`source=ipv4_default`); при `iflink == ifindex` и отсутствии `device` — `has_device=false`, `lower_link=false`; `tc` даёт `noqueue`; при недоступном `ethtool` все `gro=None`; адрес шлюза в результат не попадает |

## WAN: снимок хоста (только обобщённые поля)

Выполнен read-only на хосте (Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, iproute2 6.1.0,
ethtool 6.7) от обычного пользователя; `source=ipv4_default`, RC=0:

- `status`: **`observed`**; `source`: **`ipv4_default`**; `operstate`: **`up`**;
- `has_device`: **`true`** (физический WAN с связанным устройством в sysfs);
  `lower_link`: **`false`** (`ifindex == iflink`);
- `qdiscs`: `root = ["fq_codel"]`, `children = []`, `hooks = []` (корневая дисциплина
  `fq_codel`, дочерних очередей и ingress/clsact нет);
- `gro`: `generic-receive-offload` — `enabled: true`, `fixed: false`;
  `rx-udp-gro-forwarding` — `enabled: false`, `fixed: false`;
  `rx-gro-list` — `enabled: false`, `fixed: false`.

Имя интерфейса, адреса, полные выводы `tc`/`ethtool` и журналы в отчёт не переносились.
Сравнение пропускной способности, задержки и потерь на физическом WAN не выполнялось — это
следующая фаза.

## Короткий вывод

`wan_sqm_snapshot` читает только `tc -j qdisc show` и `ethtool -k` (плюс sysfs и IPv4 default
route), различает корневые/дочерние очереди и ingress/clsact, различает `enabled`/`fixed` у GRO,
не выдумывает значения при ошибке `tc`/`ethtool`, отказывает при совпадении WAN с LAN и
отбрасывает результат при смене маршрута или идентификатора интерфейса; имя интерфейса и адреса
в JSON отсутствуют. На хосте зафиксирован `fq_codel` в корне WAN без дочерних очередей и
ingress/clsact, GRO generic включён, UDP GRO forwarding и rx-gro-list выключены. В госте
подтверждены отсутствие WAN (`wan_unavailable`), работа на veth с `fq_codel` в отдельном netns
(`has_device=false`, `lower_link=true`) и отсутствие утечки имён.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), x86_64, с отдельным журналом последовательной консоли с начала загрузки; QEMU
ожидался тем же Bash, который его запустил. `candidate.tar` и `sources.sha256` переданы на
отдельном диске только для чтения; после прогона SHA-256 tar и исходников сверены повторно;
входы не изменялись. Сеть в госте не использовалась; фикстура veth создавалась и удалялась в
госте через `sudo -n` в отдельном network namespace, рабочий шлюз не затрагивался. На хосте
выполнялись только операции чтения (`tc`, `ethtool`, sysfs, `ip route show default`).

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 01:33:22 UTC,
`reboot: Power down` примерно через 7,5 с (метки ядра 46,09 → 53,61 с), QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 0,47 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в
журнале нет. От запуска QEMU до выключения — около 59 с. Логи, JSON и JUnit (`TARGET.*`,
`REGRESSION.*`, `NO-WAN.json`, `NATIVE.json`, `tool-versions.txt`) сохранены локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет.
Для рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменный диск и временные
каталоги удалены; логи и JSON сохранены локально.

## Вывод

Кандидат `965dc79e` добавляет read-only снимок WAN SQM и GRO: `TARGET` 8/8 подтверждает
различение корневых/дочерних очередей и ingress/clsact, признаки `enabled`/`fixed` GRO,
незаполненные поля при ошибках, выбор IPv4-маршрута по умолчанию, отказ при WAN==LAN и
отбрасывание результата при смене маршрута или `ifindex`; `REGRESSION` 102/102 без пропусков;
`NO_WAN=PASS` (гость без WAN), `NATIVE=PASS` (veth + `fq_codel` в отдельном netns, без утечки
имён); на хосте снимок `WAN` — `observed`, `ipv4_default`, `up`, `has_device=true`,
`lower_link=false`, `root=["fq_codel"]`, `children=[]`, `hooks=[]`, GRO generic включён,
UDP GRO forwarding и rx-gro-list выключены. Гость завершён штатно (`SHUTDOWN=PASS`); рабочий
шлюз не затронут — **`APPLY=SKIPPED`**. Итог приёмки — **`PASS`**.
