# ThinkCentre · P2 · Сбор парных замеров исходящего трафика

Проверка `docs/helpers/m4a_wan_trial.py` и обновлённого `m4a_cake_bench.py`: один ограниченный
исходящий TCP-поток (`iperf3 -P 1`, 12 с, 20 Мбит/с) до числового IPv4-узла, ICMP-пинг 20 пакетов
во время нагрузки, сверка маршрута и корневой очереди до/после, ожидание отдельного потока
данных через `ss` и отказ, если загрузка закончилась во время ICMP; строки пригодны для
парного анализа (`m4a_cake_compare`). В изолированной VM без сетевого адаптера выполнены
TARGET/REGRESSION, затем синтетический прогон на veth в двух netns (L2-трафик только внутри
гостя): калибровка, шесть замеров, отказ при неверной очереди, `COMPARE`. Полевой замер на WAN
не выполнялся. Итог — **`PASS`**: `TARGET` 12/12, `REGRESSION` 31/31, `NATIVE=PASS
CLEANUP=PASS`, `COMPARE` — `compared` (`max_fq_codel_drift_percent` 0,0168 %); гость завершён
штатно (`SHUTDOWN=PASS`); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-sqm-upload-trial-2026-12-17-22a701a2` |
| SHA ТЗ (коммит публикации карточки) | `07c971914e2cc2dd06ed8d60423a7d59a272259d` |
| Предыдущий отчёт очереди | `b88f5b6bd34db0d6596ee6d4290155b425ae3eac` — предок ТЗ (`2026-12-17T0440Z_p2-fq-codel-rollback-guard.md`) |
| Кандидат | `22a701a21281f9cc5a81d6f291b3810d78044ffe` |
| Родитель и предок бандла | `a1cf4e11c584fd8302d91e9f751fd2a32cb26b2a` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/sqm-upload-trial-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `4156ea8e4df2e7fa728c082c5943787b1755e197f4aeabf8d1e89a52f20008ec` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `636df324cfc6df83ec51ec2b5164eb21c6ef3f4e71a3266fce3ef611dd162da0` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно 3: `docs/helpers/m4a_cake_bench.py` (`summarize_ping`), `docs/helpers/m4a_wan_trial.py`, `tests/test_m4a_wan_trial.py` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, iproute2 6.1.0, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, iproute2 6.1.0-1ubuntu6.4, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; iperf3 3.16-1build2 (`iperf 3.16`, cJSON 1.7.15), libiperf0 3.16-1build2, libsctp1 1.0.19+dfsg-2build1; `qemu-img` 2.12.0; `boot_id` `04940033-4c2b-41fb-a0b9-e7e3ec246098` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно три файла; SHA-256 `candidate.tar` сверен на хосте и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; baseline: `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; в базовом госте один интерфейс `lo`, `iperf3`/`libiperf0`/`libsctp1` отсутствуют; официальные пакеты Ubuntu Noble и зависимости переданы на диске только для чтения и установлены **только в одноразовой VM** (см. ниже) |
| `TARGET` | **PASS** | 12 passed, 0 failed, 0 errors, 0 skipped за 2,00 с (`tests/test_m4a_wan_trial.py`); JUnit: 12 tests, 0 failures |
| `REGRESSION` | **PASS** | 31 passed, 0 failed, 0 errors, 0 skipped за 3,18 с: `test_m4a_cake_bench` 2, `test_m4a_cake_compare` 11, `test_wan_sqm_snapshot` 8, `test_fq_codel_guarded_rollback` 10 |
| `NATIVE` | **PASS** | `NATIVE=PASS CLEANUP=PASS`, RC=0: одна калибровка и шесть полных замеров, отказ при неверной очереди, оба netns удалены; `FINAL_INPUT_SHA_RC=0`, `FINAL_PKGS_SHA_RC=0` |
| `COMPARE` | **PASS (compared)** | `status=compared`, `pair_count=3`, `scope=synthetic`, `max_fq_codel_drift_percent=0,01679 %` (ниже порога 15 %); медианы CAKE−fq_codel: пропускная способность **−14,444 %**, p95 RTT **+5,53 мс**, потери **0,0 п.п.**; RC=0 |
| `CLEANUP` | **PASS** | оба пространства имён (`client`/`server`) и veth удалены, `/run/netns/...` отсутствуют; серверный `iperf3` остановлен через `ip netns pids`/`TERM` перед удалением |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~6,5 с |

Незавершённых фаз нет; первое недоступное условие отсутствует. Исходные данные (входы, `candidate.tar`, `pkgs.sha256`) после прогона не изменились.

## TARGET: 12/12

- `test_accepts_only_numeric_unicast_peer` (4): `localhost`, `127.0.0.1`, `224.1.1.1`, `0.0.0.0`
  отклоняются; принимается только числовой unicast IPv4 (также отвергаются link-local и
  зарезервированные диапазоны).
- `test_preflight_observes_route_and_queue` (3): `ip -j -4 route get <peer>` — ровно один
  маршрут с `dev`, совпадающим с интерфейсом, и корректным `prefsrc`; `tc -j -d qdisc show`
  — ровно один корень с `root=true` и `kind`, равным дисциплине; чужой маршрут →
  `wrong_route`, чужой корень → `unexpected_root`; вызовы `ip`/`tc` ровно два.
- `test_measurement_emits_analyzer_data_only_for_unchanged_route` (2): при неизменных
  маршруте/очереди возвращается строка `pair`, `discipline`, `receive_mbps`, `loaded_rtt`,
  `qdisc=[{"kind": …, "root": true}]`; при изменившемся маршруте/очереди после нагрузки —
  `interface_or_queue_changed`, данные не выдаются.
- `test_control_socket_alone_does_not_start_ping`: `wait_for_stream` ждёт **второй** установленный
  TCP-сокет того же `iperf3` PID (управляющий + поток данных) и только затем запускает ping;
  одного управляющего сокета недостаточно.
- `test_single_bounded_tcp_stream_and_loaded_ping` (2): запускается ровно один поток
  (`-P 1`, без `-R`/`-u`, `-b 20M`, `-t 12`), 20 ICMP-ответов; при завершении `iperf3` во время
  ICMP — `upload_ended_during_ping` и остановка процесса; иначе — Мбит/с и p95 RTT; `ping`
  проверяет соответствие числа ответов и RTT-выборок (`check_counts=True`).
- `m4a_cake_bench.summarize_ping` вынесен отдельно и используется как в bench, так и в trial.

## NATIVE: синтетический прогон на veth

В госте без сетевого адаптера (только `lo`; сеть хоста не используется) созданы два отдельных
пространства имён: `client` с veth `wan0` (`192.0.2.10/24`) и `server` с `peer0`
(`192.0.2.20/24`). Сервер: `iperf3 -s -D -B 192.0.2.20 -p 5201`; готовность проверена через
`ss -Hltn sport = :5201`. Замеры запускались от `ubuntu` в `client` через
`ip netns exec … runuser -u ubuntu` (помощник отказывает root как `unprivileged_trial_required`).
Каждый замер — один TCP-поток 12 с на 20 Мбит/с + 20 ICMP-пакетов; `loaded_rtt.sent=20`.

1. При корне `fq_codel` замер с `--discipline cake` вернул код 1 и
   `{"status":"blocked","reason":"unexpected_root"}` — неверная очередь отклонена до нагрузки.
2. Калибровка `fq_codel` (20,0054 Мбит/с, 20/20 ICMP) и шесть замеров с чередованием порядка:
   пары 1 и 3 — `fq_codel`→`cake`, пара 2 — `cake`→`fq_codel`; все 6 строк полные, `sent=20`,
   `received=20`, потери 0; `TRIALS.json` не содержит `192.0.2.10`, `192.0.2.20` и `wan0`.
3. `m4a_cake_compare --scope synthetic` → `COMPARE.json`, RC=0, `status=compared`.

| Пара | Δ пропускной способности (CAKE−fq_codel) | Δ p95 RTT | Δ потерь |
| --- | --- | --- | --- |
| 1 (fq_codel→cake) | −14,444 % | +0,562 мс | 0,0 п.п. |
| 2 (cake→fq_codel) | −11,366 % | +9,098 мс | 0,0 п.п. |
| 3 (fq_codel→cake) | −17,037 % | +5,530 мс | 0,0 п.п. |
| **Медиана** | **−14,444 %** | **+5,530 мс** | **0,0 п.п.** |

`calibration_mbps=20,0054`; `max_fq_codel_drift_percent=0,01679 %` (порог 15 % не превышен);
`pair_count=3`, `scope=synthetic`. Заявленные числа относятся **только к этой синтетической
нагрузке** (один TCP-поток 20 Мбит/с на veth внутри гостя, 20 ICMP-пакетов) и не являются
полевым сравнением на физическом WAN; при дрейфе контрольной полосы >15 % или отсутствии
ответов ICMP вывод откладывался бы (`baseline_drift`/`missing_loaded_rtt`), чего не произошло.
Полевой замер ждёт согласованного окна и контрольного сервера и в это ТЗ не входил.

## iperf3 и зависимости (только одноразовая VM)

В базовом госте `iperf3`, `libiperf0` и `libsctp1` отсутствовали; `libc6 2.39`, `libssl3t64
3.0.13`, `debconf`, `adduser`, `init-system-helpers` уже установлены. На хосте получены
официальные пакеты Ubuntu Noble amd64: `iperf3_3.16-1build2_amd64.deb`,
`libiperf0_3.16-1build2_amd64.deb`, `libsctp1_1.0.19+dfsg-2build1_amd64.deb`; SHA-256
зафиксированы локально (`pkgs.sha256`), переданы на диске только для чтения, в госте SHA-256
сверены до и после; установка `dpkg -i` (DEBIAN_FRONTEND=noninteractive) прошла с кодом 0 только
в одноразовой VM; `iperf3 --version` → `iperf 3.16 (cJSON 1.7.15)`; на хосте пакеты не
устанавливались. Триггеры `ufw`, `man-db`, `libc-bin` отработали только в госте.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера
(единственный интерфейс — `lo`), x86_64, с отдельным журналом последовательной консоли с начала
загрузки; QEMU ожидался тем же Bash, который его запустил. `candidate.tar`, `sources.sha256`,
`pkgs.sha256` и три `.deb` переданы на отдельном диске только для чтения; после прогона их
SHA-256 сверены повторно; входы не изменялись. Сеть в госте не использовалась; L2-трафик шёл
только между двумя внутренними netns гостя; на хосте выполнялись только снимки состояния шлюза
и проверка образа.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в
05:05:50 UTC, `reboot: Power down` примерно через 6,5 с (метки ядра 151,91 → 158,39 с), QEMU
завершился с кодом 0, `qemu-img check` — без ошибок (0 ошибок, 0,49 % allocated), помощник —
`state=PASS`, `guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и
замечаний ext4 в журнале нет. От запуска QEMU до выключения — около 2 мин 44 с. Логи, JUnit,
`IPERF.log`, `WRONG-QUEUE.json`, `CALIBRATION.json`, `RUN-*.json`, `TRIALS.json`, `COMPARE.json`
и `tool-versions.txt` сохранены локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных
файлов совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`,
перезапусков нет; полевой WAN не опрашивался, очереди и сетевые правила хоста не менялись.
Для рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменный диск и
временные каталоги удалены; логи, JSON и JUnit сохранены локально.

## Вывод

Кандидат `22a701a2` добавляет ограниченный замер исходящего трафика: числовой unicast-пир,
сверка маршрута и корневой очереди до/после, один TCP-поток с ожиданием именно потока данных
через `ss`, ICMP-пинг 20 пакетов под нагрузкой с проверкой бюджета и отказом при преждевременном
окончании загрузки; результат пригоден для парного анализа. `TARGET` 12/12, `REGRESSION` 31/31;
в изолированной VM без адаптера синтетический прогон дал одну калибровку, шесть полных замеров,
отказ `unexpected_root` для неверной очереди, удаление обоих netns (`NATIVE=PASS
CLEANUP=PASS`), а `COMPARE` — `compared` с дрейфом 0,0168 % и медианами CAKE−fq_codel:
−14,444 % пропускной способности, +5,53 мс p95 RTT, 0,0 п.п. потерь (только для этой
синтетической нагрузки). Гость завершён штатно (`SHUTDOWN=PASS`); рабочий шлюз не затронут —
**`APPLY=SKIPPED`**. Итог приёмки — **`PASS`**.
