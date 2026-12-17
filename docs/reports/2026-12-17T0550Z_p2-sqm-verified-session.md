# ThinkCentre · P2 · Парные замеры с подтверждённым откатом

Проверка `docs/helpers/m4a_sqm_session.py`: сеанс из одной калибровки `fq_codel` и трёх пар
(`fq_codel`/`cake` с чередованием порядка), где для каждого замера CAKE требуется отдельный
подтверждённый результат возврата `{"status": "restored"}`; пропущенный или неуспешный откат
блокирует сводку (`rollback_unverified`), неверная калибровка — `invalid_calibration`, а
`baseline_drift`/`missing_loaded_rtt` сохраняются без сводных метрик. В изолированной VM с двумя
адаптерами на одном внутреннем hub выполнен полный цикл: снимок неявной `fq_codel`, нагрузка
20 Мбит/с (один TCP-поток) + 20 ICMP-пакетов, возврат (таймер для пары 1, ручной для пар 2–3),
повторный снимок, сводка и контроль отсутствия одного из подтверждений. Полевой WAN не
использовался. Итог — **`PASS`**: `TARGET` 6/6, `REGRESSION` 54/54, `NATIVE=PASS
MISSING_RECEIPT=PASS CLEANUP=PASS`, `SESSION` — `compared` (`verified_rollbacks=3`); гость
завершён штатно (`SHUTDOWN=PASS`); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-sqm-verified-session-2026-12-17-9d87f7b0` |
| SHA ТЗ (коммит публикации карточки) | `5e3c22b3e320654905a015625aaf9a46c41b9736` |
| Предыдущий отчёт очереди | `22ff32f025e3e14dcf689b8b05831d357f8a91e6` — предок ТЗ (`2026-12-17T0510Z_p2-sqm-upload-trial.md`) |
| Кандидат | `9d87f7b07188c7437bf804b9515f39c5215cf591` |
| Родитель и предок бандла | `cb6f01ede2bb3af6f40ccd518769c6b2c305d92b` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/sqm-verified-session-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `0e903be4dba7ceebe900225ab1051c994f7e342d17f94d5d1de7ee00f98eb79b` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `4d8458545ab6544ebf471ba433d810b58138ab702cb64c921cbd002cad19bc6f` — сверен в хосте, госте и root-каталоге сеанса |
| Изменённые файлы кандидата | ровно 2: `docs/helpers/m4a_sqm_session.py`, `tests/test_m4a_sqm_session.py` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, iproute2 6.1.0, systemd 255 (255.4-1ubuntu8.19), QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, iproute2 6.1.0-1ubuntu6.4, systemd 255 (255.4-1ubuntu8.18), Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; iperf3 3.16-1build2 (`iperf 3.16`), libiperf0 3.16-1build2, libsctp1 1.0.19+dfsg-2build1; `qemu-img` 2.12.0; `boot_id` `88e48b96-86cc-4f4f-a4d7-b41f1c7e9df6` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно два файла; SHA-256 `candidate.tar` сверен на хосте, в госте и в root-каталоге сеанса |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; baseline: `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; в базовом образе `iperf3`/`libiperf0`/`libsctp1` отсутствуют, в госте с двумя изолированными e1000 три интерфейса (`lo` + два адаптера); официальные пакеты Ubuntu Noble переданы на диске только для чтения и установлены только в одноразовой VM (`IPERF_INSTALL_RC=0`) |
| `TARGET` | **PASS** | 6 passed, 0 failed, 0 errors, 0 skipped за 2,34 с (`tests/test_m4a_sqm_session.py`); JUnit: 6 tests, 0 failures |
| `REGRESSION` | **PASS** | 54 passed, 0 failed, 0 errors, 0 skipped за 2,68 с: `test_m4a_wan_trial` 12, `test_m4a_cake_bench` 2, `test_m4a_cake_compare` 11, `test_wan_sqm_snapshot` 8, `test_fq_codel_guarded_rollback` 10, `test_fq_codel_default_capture` 11 |
| `NATIVE` | **PASS** | `NATIVE=PASS MISSING_RECEIPT=PASS CLEANUP=PASS`, RC=0: одна калибровка, шесть полных замеров (20/20 ICMP), три подтверждённых отката, финальная сверка `fq_codel`; `FINAL_INPUT_SHA_RC=0`, `FINAL_PKGS_SHA_RC=0` |
| `SESSION` | **PASS (compared)** | `SESSION.json`: `status=compared`, `pair_count=3`, `verified_rollbacks=3`, `max_fq_codel_drift_percent=0,1400 %` (< 15 %); медианы CAKE−fq_codel: пропускная способность **−11,356 %**, p95 RTT **−0,120 мс**, потери **0,0 п.п.**; RC=0 |
| `MISSING_RECEIPT` | **PASS** | при удалении `RESTORED-1-1.json` из копии доказательств сводка вернула код 1 и `{"scope": "synthetic", "status": "blocked", "reason": "rollback_unverified"}`; на исходных данных — `verified_rollbacks=3` и `compared` |
| `CLEANUP` | **PASS** | серверный `iperf3` остановлен через `ip netns pids`/`TERM`, netns удалён; `/run/netns/...` отсутствует; root-каталог сеанса удалён; финальная сверка `capture --against baseline` → `restored` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~4,3 с |

Незавершённых фаз нет; первое недоступное условие отсутствует. Исходные данные и `pkgs.sha256`
после прогона не изменились.

## TARGET: 6/6

- `test_compares_session_with_three_verified_rollbacks`: калибровка `fq_codel` + три пары с
  чередованием (`fq_codel→cake`, `cake→fq_codel`, `fq_codel→cake`) + по одному
  `RESTORED-{pair}-{offset}.json` для каждого CAKE-замера; результат `compared`,
  `pair_count=3`, `verified_rollbacks=3`, медиана `cake_minus_fq_codel.throughput_percent`
  совпадает с ожидаемой.
- `test_one_missing_or_failed_rollback_blocks_session` (3): отсутствующий файл подтверждения,
  `{"status": "blocked"}` и `{"status": "already_restored"}` одинаково дают
  `rollback_unverified` — подтверждением считается только ровно `{"status": "restored"}`.
- `test_requires_calibration_with_fq_codel`: калибровка с `discipline=cake` →
  `invalid_calibration`.
- `test_preserves_baseline_drift_result`: контрольный `fq_codel` 25 Мбит/с при калибровке 20
  (дрейф >15 %) → `status=baseline_drift`, сводных `cake_minus_fq_codel` нет.

Дополнительно `summarize` требует `received != 0` у калибровки, полный набор `RUN-1-0`…
`RUN-3-1` с корректными pair/discipline (через `compare.parse_trial`), для каждого CAKE-замера
— отдельный receipt, и передаёт шесть строк в `m4a_cake_compare` с `calibration_mbps` из
калибровки; `verified_rollbacks` фиксируется как 3.

## NATIVE: сеанс на двух изолированных e1000

Гость запущен с двумя эмулируемыми e1000 на одном внутреннем hub без второго сегмента и без
`user`/`tap`/`bridge`/внешнего backend (QEMU предупредил, что hub не подключён к сети хоста —
ожидаемо). В госте три интерфейса (`lo` + два e1000 с закреплёнными MAC); default-маршрутов нет.
Серверный адаптер перенесён в отдельный netns `server` с адресом `192.0.2.20/24`; клиентский
остался в основной сети гостя с `192.0.2.10/24`. `iperf3 -s -D -B 192.0.2.20 -p 5201` слушает
только адрес сервера; доступность проверена через `ss`. `default_qdisc=fq_codel`; временная
`pfifo` удалена, ядро назначило неявную `fq_codel`; снимок `BASELINE.json` снят до нагрузки,
root-копия `0600` и сверенный `candidate.tar` — в `/run/xgw-sqm-session.*`.

| Пара | Порядок | CAKE-замер | Возврат | Подтверждение |
| --- | --- | --- | --- | --- |
| 1 | `fq_codel` → `cake` | `RUN-1-1` | таймер systemd `--on-active=45s` (запущен до установки CAKE), управляющий процесс не убивался | `TIMER.log`: `{"status": "restored"}`, `Result=success`; `RESTORED-1-1.json` = `{"status":"restored"}` |
| 2 | `cake` → `fq_codel` | `RUN-2-0` | ручной `fq_codel_guarded_rollback` до срабатывания таймера (`MANUAL-ROLLBACK-2.json`) | `RESTORED-2-0.json` = `{"status":"restored"}` |
| 3 | `fq_codel` → `cake` | `RUN-3-1` | ручной `fq_codel_guarded_rollback` до срабатывания таймера (`MANUAL-ROLLBACK-3.json`) | `RESTORED-3-1.json` = `{"status":"restored"}` |

Перед каждым замером и после каждого возврата `fq_codel_default_capture --against BASELINE`
подтверждал точное совпадение неявной `fq_codel` (`BEFORE-*.json`, `RESTORED-*.json`,
`FINAL-RESTORED.json` — `{"status":"restored"}`). Все 7 нагрузок (калибровка + 6) дали
`20/20` ICMP, потери 0; калибровка `fq_codel` — 19,9804 Мбит/с. Сессия: `status=compared`,
`verified_rollbacks=3`, `pair_count=3`, `max_fq_codel_drift_percent=0,1400 %` (< 15 %):

| Пара | Δ пропускной способности (CAKE−fq_codel) | Δ p95 RTT | Δ потерь |
| --- | --- | --- | --- |
| 1 | −11,799 % | −2,170 мс | 0,0 п.п. |
| 2 | −9,542 % | −0,120 мс | 0,0 п.п. |
| 3 | −11,356 % | +10,400 мс | 0,0 п.п. |
| **Медиана** | **−11,356 %** | **−0,120 мс** | **0,0 п.п.** |

Числа относятся только к этой синтетической нагрузке (один TCP-поток 20 Мбит/с между двумя
адаптерами одного внутреннего сегмента, 20 ICMP-пакетов); полевой замер требует контрольного
узла и согласованного окна и не выполнялся.

`MISSING_RECEIPT`: копия доказательств без `RESTORED-1-1.json` → `m4a_sqm_session` вернул код 1
и `{"scope": "synthetic", "status": "blocked", "reason": "rollback_unverified"}`; на полном
наборе — `compared` с тремя подтверждениями. После проверки сервер остановлен, netns и
root-каталог удалены, финальный снимок совпал с исходным; `CLEANUP=PASS`.

**Примечание к обвязке карточки.** В буквальном блоке раздела C после ручного возврата в парах
2 и 3 вызывается `systemctl stop "$unit.timer" "$unit.service"`; поскольку таймер ещё не
сработал, сервисный юнит не загружен, и `systemctl stop` возвращает код 5
(`Unit …service not loaded`), из-за чего первый прогон завершился `NATIVE RC=5` ещё до сводки
(данные пар 1–2 при этом были корректны). В харнессе остановка разделена: сначала
`systemctl stop "$unit.timer"`, затем остановка сервиса допускает его отсутствие
(`2>/dev/null || true`); код кандидата не менялся. Повторный прогон с чистой копии образа прошёл
полностью: `NATIVE=PASS MISSING_RECEIPT=PASS CLEANUP=PASS`, RC=0.

## iperf3, пакеты и приватность

Как и в предыдущем ТЗ, в базовом госте `iperf3`, `libiperf0`, `libsctp1` отсутствуют;
официальные пакеты Ubuntu Noble amd64 (`iperf3_3.16-1build2`, `libiperf0_3.16-1build2`,
`libsctp1_1.0.19+dfsg-2build1`) с локально зафиксированными SHA-256 (`pkgs.sha256`) переданы на
диске только для чтения, SHA-256 сверены в госте до/после, установка `dpkg -i` прошла только в
одноразовой VM (`IPERF_INSTALL_RC=0`); на хосте пакеты не устанавливались. Идентификаторы
гостевых интерфейсов/устройств, параметры очередей и полные JSON остаются локально; в отчёт
вынесены только синтетические результаты и статусы. `SESSION.json`, `MISSING.json`,
`TIMER.log`, `MANUAL-ROLLBACK-*.json`, `session/`, `no-receipt/`, `BASELINE.json`,
`BEFORE-*.json`, `FINAL-RESTORED.json`, JUnit и логи сохранены локально.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 с двумя изолированными e1000,
x86_64, с отдельным журналом последовательной консоли с начала загрузки; QEMU ожидался тем же
Bash, который его запустил. `candidate.tar`, `sources.sha256`, `pkgs.sha256` и `.deb` переданы
на отдельном диске только для чтения; после прогона их SHA-256 сверены повторно; входы не
изменялись. Сеть в госте не использовалась; трафик шёл только между двумя адаптерами одного
внутреннего hub, сервер — в отдельном netns гостя; на хосте выполнялись только снимки
состояния шлюза и проверка образа.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в
05:44:57 UTC, `reboot: Power down` примерно через 4,3 с (метки ядра 323,63 → 327,98 с), QEMU
завершился с кодом 0, `qemu-img check` — без ошибок (0 ошибок, 0,52 % allocated), помощник —
`state=PASS`, `guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и
замечаний ext4 в журнале нет. От запуска QEMU до выключения — около 5 мин 33 с (включая ~150 с
`networkd-wait-online` на изолированных адаптерах без носителя). Логи, JUnit, JSON и
доказательства сеанса сохранены локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных
файлов совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`,
перезапусков нет; полевой WAN не опрашивался, очереди и сетевые правила хоста не менялись.
Для рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменный диск и
временные каталоги удалены; логи, JSON и JUnit сохранены локально.

## Вывод

Кандидат `9d87f7b0` добавляет сводку сеанса с обязательными подтверждениями откатов: сеанс
принимается только при калибровке `fq_codel` и наличии для каждого CAKE-замера отдельного
`{"status": "restored"}`; отсутствие или неуспех любого отката → `rollback_unverified`, неверная
калибровка → `invalid_calibration`, а `baseline_drift`/`missing_loaded_rtt` сохраняются без
сводных метрик. `TARGET` 6/6, `REGRESSION` 54/54; в изолированной VM полный цикл дал одну
калибровку, шесть замеров 20/20 ICMP, три подтверждённых отката (таймер для пары 1, ручные для
пар 2–3), `SESSION` — `compared` (`verified_rollbacks=3`, дрейф 0,1400 %), медианы CAKE−fq_codel:
−11,356 % пропускной способности, −0,120 мс p95 RTT, 0,0 п.п. потерь (только синтетическая
нагрузка); удаление одного подтверждения дало `rollback_unverified` (`MISSING_RECEIPT=PASS`);
очистка и финальная сверка прошли (`CLEANUP=PASS`). Гость завершён штатно (`SHUTDOWN=PASS`);
рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог приёмки — **`PASS`**.
