# ThinkCentre · P1 · Восстановление файлов XGW с системным менеджером systemd

Закрытие фазы `NATIVE` для принятого исправления `a4fc89c2`: в одноразовой VM Ubuntu 24.04
без сетевого адаптера зарегистрирован временный системный юнит (`sleep` от `nobody`,
`Restart=always`), и помощник `install_code_recovery_systemd` проверил два сценария
восстановления прерванной замены файлов XGW. В обоих сценариях подтверждена остановка до
первого переименования (`MainPID=0`, `ActiveState=inactive`). В `RESUME` после успешного
восстановления и ошибки подготовки демон запускается с новым PID и побайтно прежними
файлами/режимами; в `DEFER` при отказе восстановления служба остаётся остановленной, а
журнал и резерв сохраняются. Временный юнит удалён, `CLEANUP=PASS`. Сборка архива и
установка на шлюз не выполнялись. `PIN`, `IMAGE`, `PACKAGES`, `NATIVE` (`RESUME`, `DEFER`,
`CLEANUP`), `SHUTDOWN` — **PASS**; рабочий шлюз не затрагивался — **`APPLY=SKIPPED`**.
Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-install-code-recovery-systemd-2026-12-17-bd1b8a89` |
| SHA ТЗ (коммит публикации карточки) | `7400dce5ab203d805f796a3a989652bacd29d411` |
| Предыдущий отчёт очереди | `9d8742dfd971399d669446b92b6c00b5bdc6942d` — `2026-12-17T1300Z_p1-install-code-recovery-pause.md`, входит в ТЗ |
| Исправление | `a4fc89c2c566f22049ecc80899aeadf0be95beca` — восстановление с паузой демона и отложенным запуском |
| Кандидат с помощником | `bd1b8a89211ca0568c840e43fd005a357dcae8a3` |
| Родитель и предок бандла | `217544274abdeab8f77feaaca11cd4391eb7258f` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/install-code-recovery-systemd-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `64479e037977cf7175a513c4938923c444d54b55db76d3583ba5efc2819d23f8` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `904134f9450f4108f7ecaa61216aebf445c4b6ba34b7a326e53d4ce48aafb610` — сверен на хосте и в госте |
| SHA-256 списка изменённых путей | `e52cfb92ba60073a59f32f4203938779d90676b58e596c28606401ac924c8b80` — 1 файл: `docs/helpers/install_code_recovery_systemd.py` |
| Сравнение с исправлением | `git diff --exit-code a4fc89c2 → bd1b8a89 -- src tests packaging vpn_ui third_party` — отличий нет: код исправления не менялся, добавлен только помощник |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2, systemd `255 (255.4-1ubuntu8.18)`; `qemu-img` 8.2.2; `boot_id` `c5712d34-de36-4f35-9596-68c6e230d7c8` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 1 файл; код исправления `a4fc89c2` в `src/tests/packaging/vpn_ui/third_party` не изменён; SHA-256 `candidate.tar` и `sources.sha256` сверены на хосте и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` одноразовой копии — 0 ошибок, 0,41 % allocated |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; гость без сетевого адаптера (единственный интерфейс — `lo`) |
| `RESUME` | **PASS** | `RESUME=PASS state_at_rename=inactive new_pid=yes files=MATCH`: при восстановлении после остановки служба неактивна (`MainPID=0`), затем после успешного восстановления и ошибки подготовки демон запущен с новым PID; файлы, режимы и удаление журнала/резерва совпали с исходными |
| `DEFER` | **PASS** | `DEFER=PASS state_at_rename=inactive journal=MATCH backup=MATCH`: при ошибке переименования служба остаётся остановленной (`MainPID=0`), журнал восстановления и резерв сохранены, настройки и launcher не изменены; запуск отложен с предупреждением |
| `CLEANUP` | **PASS** | временный юнит остановлен, удалён из `/run/systemd/system`, выполнен `daemon-reload`, служба неактивна и файл юнита отсутствует; итог — `CLEANUP=PASS` |
| `NATIVE` | **PASS** | `NATIVE=PASS`, `NATIVE RC=0`: оба сценария `RESUME` и `DEFER` пройдены с реальным системным менеджером systemd в гостевой VM; `MainPID=0` в момент переименования подтверждён в обоих |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU завершился с кодом 0; `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` (13:59:43Z) до `reboot: Power down` около 9,6 с; от запуска QEMU до выхода около 1 мин 49 с |
| `APPLY` | **`SKIPPED`** | сборка архива и установка на шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## Что проверено

Карточка закрывает оставшуюся с первого прогона фазу `NATIVE`. Ранее принятые контракты
исправления `a4fc89c2` подтверждены в первом отчёте
([2026-12-17T1300Z_p1-install-code-recovery-pause.md](https://github.com/1521572-lang/xgw/blob/9d8742dfd971399d669446b92b6c00b5bdc6942d/docs/reports/2026-12-17T1300Z_p1-install-code-recovery-pause.md)):
`TARGET` 4/4, `INSTALL` 145/145, `REGRESSION` 103/103 без пропусков; там же
`NATIVE=BLOCKED user-manager` из-за отсутствия пользовательской шины systemd. В этом
прогоне использован системный менеджер: временный юнит
`xgw-code-recovery-<8 символов>.service` установлен в `/run/systemd/system` (root:root,
0644), выполняет `/usr/bin/sleep 300` от `nobody` с `Restart=always` и
`NoNewPrivileges=yes`. Помощник `docs.helpers.install_code_recovery_systemd` создаёт
приватный временный каталог прогона (0700), подготавливает файлы XGW и журнал
прерванной замены, затем дважды вызывает `Installer._code(before_switch=...)` с
подменёнными `systemctl is-active/start/stop xgw.service` и `os.replace`:

- **RESUME:** восстановление проходит с остановкой службы до переименования; `os.replace`
  резерва наблюдает `ActiveState=inactive`, `MainPID=0`; после успешного восстановления
  подготовка кода намеренно падает; `_resume_paused_daemon()` запускает службу заново.
  Подтверждены новый PID (отличается от начального), `active`, отсутствие журнала и
  резерва, побайтное совпадение и совпадение режимов всех файлов с исходным снимком.
  Маркер: `RESUME=PASS state_at_rename=inactive new_pid=yes files=MATCH`.
- **DEFER:** остановка также происходит до переименования; `os.replace` резерва намеренно
  завершается ошибкой; `_resume_paused_daemon()` не запускает службу, пока существует
  `.install-code-pending.json`, и выводит предупреждение «запуск демона отложен:
  восстановление файлов XGW не завершено…». Служба остаётся `inactive`/`MainPID=0`, журнал
  побайтно совпадает с записью, резерв `xgw.old` с прежним `daemon.py` сохранён, настройки и
  launcher не изменены. Маркер: `DEFER=PASS state_at_rename=inactive journal=MATCH
  backup=MATCH`.

После помощника сработал `cleanup`: служба остановлена, временный юнит удалён,
`daemon-reload` выполнен, отсутствие юнита и неактивность проверены — `CLEANUP=PASS`.
Входной `candidate.tar` и `sources.sha256` переданы на диске только для чтения; SHA-256
сверены до и после прогона (`FINAL_INPUT_SHA_RC=0`).

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера
(единственный интерфейс — `lo`), x86_64, с последовательным журналом с начала загрузки;
QEMU ожидался тем же Bash, который его запустил. После проверок отправлен один
`sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 13:59:43Z, `reboot: Power down`
примерно через 9,6 с; QEMU завершился с кодом 0, `qemu-img check` — без ошибок (0 ошибок,
0,41 % allocated), помощник — `state=PASS`, `guest_power_down=true`, ошибок диска до и после
маркера 0/0. Логи (`NATIVE.log`, `PACKAGES.log`) и журнал консоли сохранены локально.

Рабочий шлюз в проверке не менялся: контрольные суммы его конфигурационных файлов и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали до и после; таймеры, очереди, unit-файлы и файлы шлюза не
изменялись. Одноразовая копия, `seed.iso`, обменный диск, распакованный кандидат и
временные каталоги удалены; сборка архива и установка на шлюз не выполнялись. Для рабочего
шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `bd1b8a89` добавляет помощника `install_code_recovery_systemd`, который проверяет
исправление `a4fc89c2` с реальным системным systemd-менеджером. В обоих сценариях
остановка службы выполняется до первого изменения файлов (`MainPID=0`,
`state_at_rename=inactive`): `RESUME=PASS` подтверждает новый PID и побайтный возврат
прежних файлов и режимов после успешного восстановления, `DEFER=PASS` — сохранение
остановленной службы, журнала и резерва при ошибке восстановления. Временный юнит удалён
(`CLEANUP=PASS`); `PIN`/`IMAGE`/`PACKAGES`/`NATIVE`/`SHUTDOWN` — PASS, гость выключен
штатно, рабочий шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
