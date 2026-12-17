# ThinkCentre · P2 · Возврат fq_codel по таймеру после остановки процесса

Проверка `docs/helpers/fq_codel_guarded_rollback.py` (и экспортированного
`read_identity` в `fq_codel_default_capture.py`): таймер systemd запускается в гостевой VM до
смены очереди, переживает `SIGKILL` управляющего процесса, сверяет закрытый root-owned снимок
той же загрузки и интерфейса, `default_qdisc=fq_codel`, пустые фильтры и корень `cake` с
handle `2a:`, удаляет только очередь с этим handle и типом и требует точного совпадения
исходной неявной `fq_codel` (`handle 0:`). Дополнительно проверены повторный вызов
(`already_restored`) и чужой корень `3a:` (`unexpected_root`, очередь не изменена). На рабочем
шлюзе таймер и очередь не затрагивались. Итог — **`PASS`**: `TARGET` 10/10, `REGRESSION` 53/53,
`TIMER=PASS`, повторный вызов PASS, `FOREIGN=PASS`, `NATIVE=PASS`; гость завершён штатно
(`SHUTDOWN=PASS`); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-fq-codel-rollback-guard-2026-12-17-e219cd2c` |
| SHA ТЗ (коммит публикации карточки) | `6d8e7d6be23b17b369af98c4e304991cd3265138` |
| Предыдущий отчёт очереди | `045b808fda601f6b9af4587ba248410570e4dce7` — предок ТЗ (`2026-12-17T0310Z_p2-fq-codel-kernel-default.md`) |
| Кандидат | `e219cd2c0c8e918711afc807788746ed8ba25795` |
| Родитель и предок бандла | `36094d8c7a58df53f9dee061e3973da21c4d1a9e` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/fq-codel-rollback-guard-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `a5de3d9ffd9f7bc6d4fc787dc927c6421e049a23e1b1935e881bc6891e213585` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `31fb16dbeee423d3650da3f6fa319436f98c1649f99c6cac098780917efbaca8` — сверен в хосте, госте и повторно в root-каталоге таймера |
| Изменённые файлы кандидата | ровно 3: `docs/helpers/fq_codel_default_capture.py` (экспорт `read_identity`), `docs/helpers/fq_codel_guarded_rollback.py`, `tests/test_fq_codel_guarded_rollback.py` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, iproute2 6.1.0, systemd 255 (255.4-1ubuntu8.19), QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, iproute2 6.1.0-1ubuntu6.4 (`ip`/`tc` 6.1.0), systemd 255 (255.4-1ubuntu8.18), Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; `qemu-img` 2.12.0; `boot_id` `9937878c-4efa-436b-9ddb-807682cfa4de` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно три файла; SHA-256 `candidate.tar` сверен на хосте, в госте и в root-каталоге таймера |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; baseline: `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; в госте ровно два интерфейса (`lo` и e1000 с закреплённым MAC), default-маршрутов нет |
| `TARGET` | **PASS** | 10 passed, 0 failed, 0 errors, 0 skipped за 3,09 с (`tests/test_fq_codel_guarded_rollback.py`); JUnit: 10 tests, 0 failures |
| `REGRESSION` | **PASS** | 53 passed, 0 failed, 0 errors, 0 skipped за 2,50 с: `test_fq_codel_default_capture` 11, `test_fq_codel_restore` 21, `test_m4a_cake_bench` 2, `test_m4a_cake_compare` 11, `test_wan_sqm_snapshot` 8 |
| `TIMER` | **PASS** | таймер systemd (15 с) пережил `SIGKILL` управляющего процесса; к моменту срабатывания корень — `cake` с handle `2a:`; юнит завершился `Result=success`, активен (`RemainAfterExit=yes`), в журнале ровно `{"status": "restored"}`; проверка после возврата — `{"status":"restored"}` и точное совпадение с исходным снимком; `TIMER=PASS` |
| Повторный вызов | **PASS** | после восстановления повторный запуск помощника вернул `{"status": "already_restored"}` (код 0), очередь не менялась |
| `FOREIGN` | **PASS** | при чужом корне `cake` с handle `3a:` помощник вернул код 1 и `{"status":"blocked","reason":"unexpected_root"}`; очередь `cake/3a:` осталась неизменной; после удаления чужого корня исходная `fq_codel` совпала со снимком; `FOREIGN=PASS` |
| `NATIVE` | **PASS** | `TIMER=PASS`, повторный вызов PASS, `FOREIGN=PASS`, `FOREIGN=PASS NATIVE=PASS`, RC=0; root-каталог таймера удалён |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~5,9 с |

Незавершённых фаз нет; первое недоступное условие отсутствует (адаптер, права, CAKE и systemd
доступны). `FINAL_INPUT_SHA_RC=0` — входы после прогона не изменились.

## TARGET: 10/10

- `test_restores_only_reserved_cake_then_checks_default[False|True]`: при корне `cake/2a:`
  помощник удаляет ровно `tc qdisc del dev … root handle 2a: cake` (timeout 5), затем сверяет
  исходную `fq_codel`; при гонке (`CommandError`, очередь уже вернулась) возвращает
  `already_restored`; повторный вызов — `already_restored`; мутация ровно одна.
- `test_refuses_to_delete_when_guard_conditions_are_stale` (7 параметров): смена `boot_id`
  (другая загрузка/машина) → `device_changed`; чужой handle (`3a:`) → `unexpected_root`;
  чужой тип (`pfifo`) → `unexpected_root`; непустые фильтры → `expected_empty_root_filters`;
  смена `default_qdisc` на `cake` → `kernel_default_is_not_fq_codel`; смена идентичности
  устройства → `device_changed`; `ingress_block` → `unsupported_queue_attachment`. Ни в одном
  случае `tc qdisc del` не вызывается.
- `test_saved_snapshot_refuses_public_files_and_symlinks`: файл снимка с правами `0644` →
  `expected_private_root_snapshot`; символьная ссылка отклоняется через `O_NOFOLLOW`.

Дополнительно код требует root (`requires_root`), открывает снимок с `O_NOFOLLOW|O_NONBLOCK`,
проверяет регулярный файл, uid 0, отсутствие прав группы/других (`0600`) и размер; сверяет
`status=captured`/`schema=1`, `queue.handle=0:` и корректность опций через `parse_queue`,
идентичность (`интерфейс`, `link`, путь устройства, `boot_id`, netns), `default_qdisc=fq_codel`,
пустые фильтры и отсутствие attachment-флагов до и после удаления; после удаления — точное
совпадение `fq_codel` с исходным снимком.

## TIMER: остановка управляющего процесса и срабатывание таймера

В изолированном госте на e1000 (отдельный hubport, без второго порта и внешнего backend;
два интерфейса, default-маршрутов нет) установлен `net.core.default_qdisc=fq_codel`, интерфейс
поднят, временная корневая очередь удалена; ядро назначило неявную `fq_codel` `handle 0:`.
Снимок `NATIVE-BEFORE.json` снят до запуска таймера и установлен в root-каталог
`/run/xgw-sqm-rollback.*` с правами `0600` (root); туда же скопирован и сверен по SHA-256
`candidate.tar` и распакован кандидат. Идентификаторы интерфейса/устройства и параметры очереди
остаются локально и в отчёт не переносятся.

1. `systemd-run --unit=… --on-active=15s --timer-property=AccuracySec=1s
   --service-type=oneshot --property=RemainAfterExit=yes --property=TimeoutStartSec=30s` с
   `PATH=/usr/sbin:/usr/bin:/sbin:/bin`, `PYTHONPATH` на root-каталог и `src`, запуском
   `/usr/bin/python3 -B -P -m docs.helpers.fq_codel_guarded_rollback --interface=… baseline.json`
   от root. Таймер активен.
2. Корень переключён на `cake` с handle `2a:` (`SWITCHED.json` подтверждает `root=true`,
   `kind=cake`, `handle=2a:`), записан маркер `ARMED`.
3. Управляющий процесс убит `SIGKILL` до срабатывания таймера (таймер — независимый юнит
   systemd). Через ~15 с сервис отработал: `Result=success`, `systemctl is-active` — активен
   (`RemainAfterExit=yes`), в журнале ровно строка `{"status": "restored"}`.
4. `fq_codel_default_capture --against NATIVE-BEFORE` вернул `{"status":"restored"}` — неявная
   `fq_codel` с handle `0:` и все поля снимка совпали. Таймер и сервис остановлены;
   `TIMER=PASS`.
5. Повторный вызов помощника от root: `{"status": "already_restored"}` (код 0).
6. Чужой корень `cake` `3a:`: помощник вернул код 1 и
   `{"status":"blocked","reason":"unexpected_root"}`; `FOREIGN-QDISC.json` подтвердил, что
   очередь `cake/3a:` не изменена. После `tc qdisc del … root handle 3a: cake` проверка снова
   дала `{"status":"restored"}`; root-каталог удалён. `FOREIGN=PASS NATIVE=PASS`, RC=0.

Замечание: из-за `systemd-networkd-wait-online` на изолированном e1000 без носителя загрузка до
`cloud-init` заняла ~140 с; тесты, таймер 15 с и проверки прошли за ~32 с.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 с изолированным e1000, x86_64, с
отдельным журналом последовательной консоли с начала загрузки; QEMU ожидался тем же Bash,
который его запустил. `candidate.tar` и `sources.sha256` переданы на отдельном диске только для
чтения; после прогона SHA-256 tar и исходников сверены повторно; входы не изменялись. Сеть в
госте не использовалась; QEMU предупредил, что hub не подключён к сети хоста (ожидаемо);
таймер, очередь и root-каталог существовали только в одноразовой VM. На хосте выполнялись
только снимки состояния шлюза и проверка образа.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в
04:35:41 UTC, `reboot: Power down` примерно через 5,9 с (метки ядра 173,52 → 179,36 с), QEMU
завершился с кодом 0, `qemu-img check` — без ошибок (0 ошибок, 0,42 % allocated), помощник —
`state=PASS`, `guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и
замечаний ext4 в журнале нет. От запуска QEMU до выключения — около 3 мин 04 с (включая ~140 с
ожидания `networkd-wait-online`). Логи, JUnit, `TIMER.log`, `IDEMPOTENT.json`, `FOREIGN.json`,
`FOREIGN-QDISC.json`, `SWITCHED.json`, `TIMER-RESTORED.json`, `FINAL-RESTORED.json` и
`NATIVE-BEFORE.json` сохранены локально; идентификаторы интерфейса и параметры очереди в отчёт
не переносились.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных
файлов совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`,
перезапусков нет; таймеры и очереди на хосте не создавались и не менялись. Для рабочего
шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменный диск и временные каталоги
удалены; логи, JUnit и артефакты сохранены локально.

## Вывод

Кандидат `e219cd2c` добавляет защищённый возврат пробной очереди: снимок читается только как
приватный root-owned обычный файл (`O_NOFOLLOW`, `0600`, uid 0), сверяются та же загрузка,
устройство, netns, `default_qdisc=fq_codel`, пустые фильтры и корень именно `cake/2a:`; удаляется
только очередь с этим handle и типом, после чего требуется точное совпадение неявной
`fq_codel` (`handle 0:`) с исходным снимком. `TARGET` 10/10 (гонка/повтор → `already_restored`,
семь отказов без удаления, отказ по публичному файлу и симлинку), `REGRESSION` 53/53; в
изолированной VM таймер пережил `SIGKILL` управляющего процесса, юнит завершился `success` с
`{"status": "restored"}`, снимок после возврата совпал, повторный вызов дал `already_restored`,
чужой корень `3a:` получил `unexpected_root` и остался неизменным; `NATIVE=PASS` (RC=0).
Гость завершён штатно (`SHUTDOWN=PASS`); рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог
приёмки — **`PASS`**.
