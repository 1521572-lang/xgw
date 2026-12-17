# ThinkCentre · P1 · Пауза демона при восстановлении файлов XGW

Проверка повтора установки после прерванной замены файлов XGW: если в журнале сохранено
восстановление и демон активен, остановка должна произойти до первого изменения файлов; при
ошибке восстановления журнал и резерв остаются для повтора, а запуск демона откладывается;
после успешного восстановления и отдельной ошибки подготовки демон может снова запуститься
с прежними файлами. Новый сценарий прогнан на родителе (`BASELINE`: 3 failed, 1 passed) и на
кандидате (`TARGET`: 4/4); полный `INSTALL` — 145/145, `REGRESSION` — 103/103 без
пропусков. Нативная проверка с временной пользовательской службой systemd в гостевой
сессии недоступна: пользовательский менеджер/шина отсутствуют
(`NATIVE=BLOCKED user-manager`), поэтому остановка реальной службы осталась непроверенной;
результаты B сохранены. Сборка пакета и установка на шлюз не выполнялись. Итог — **`PASS`**
(с `NATIVE=BLOCKED` по допустимой причине); для рабочего шлюза **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-install-code-recovery-pause-2026-12-17-a4fc89c2` |
| SHA ТЗ (коммит публикации карточки) | `7bca2b434ed67e300908bf1726b23f0dd02d6a09` |
| Предыдущий отчёт очереди | `8aa0b9128d520ac970d3193f421b98a91c065594` — `2026-12-17T1220Z_p1-panel-assets-archive.md`, входит в ТЗ |
| Кандидат | `a4fc89c2c566f22049ecc80899aeadf0be95beca` |
| Родитель и предок бандла | `a59f7d4427055f5faac76a6b0c6ed3cd75b44d31` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/install-code-recovery-pause-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `ec2c68742ce7fc9499bd42eb90b7984529338383fc01a9e175d13f478edd9da7` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `81c5ad4dc97569c13e6e866bd749b4ad254c34983a78e3aaaadd47fe59bcbbc0` — сверен на хосте и в госте |
| SHA-256 parent.tar | `0a6fbde39a7063a879accd2655340118eec248cd0c3cea1cb97c52b05fb7604c` — сверен на хосте и в госте |
| SHA-256 списка изменённых путей | `376a9ba464a5a4e8729b49459bbb7c9907c93b62987734f95a0ce9bd2eda8338` — 2 файла: `src/xgw/install.py`, `tests/test_install.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; `qemu-img` 8.2.2; `boot_id` `8bdff1d9-6c30-4a6f-aa08-d01cdb2da2ad` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 файла; SHA-256 `candidate.tar`, `parent.tar` и `sources.sha256` сверены на хосте и в госте (до и после прогона) |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` одноразовой копии — 0 ошибок, 4,50 % allocated |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; гость без сетевого адаптера (единственный интерфейс — `lo`) |
| `BASELINE` | **3 failed, 1 passed (RC=1)** | новый `test_install.py` перенесён в дерево родителя; сценарий `test_reinstall_recovers_code_only_while_daemon_is_stopped`: `next_preparation` FAIL, `stop` FAIL, `restore` FAIL, `journal` PASS; JUnit: 4 теста, 3 failures, 0 errors, 0 skipped; 29,81 с |
| `TARGET` | **PASS** | 4 passed, 0 failed, 0 errors, 0 skipped за 26,37 с; JUnit: 4 теста, 0 failures; все четыре исхода сценария на кандидате |
| `INSTALL` | **PASS** | 145 passed, 0 failed, 0 errors, **0 skipped** за 596,02 с (9:56); JUnit: 145 тестов, 0 ошибок/пропусков |
| `REGRESSION` | **PASS** | 103 passed, 0 failed, 0 errors, **0 skipped** за 107,47 с: `test_install_code_live` 13, `test_install_code_readiness` 7, `test_install_code_runtime` 49, `test_release_archive_rollback` 1, `test_build_release` 33; JUnit: 103 теста, 0 ошибок/пропусков |
| `NATIVE` | **`BLOCKED`** | `NATIVE=BLOCKED user-manager`: в обычной гостевой сессии `XDG_RUNTIME_DIR` не задан, `/run/user/1000` отсутствует, `systemctl --user show-environment` завершается `Failed to connect to bus: No medium found`; временная пользовательская служба `sleep` и проверка порядка остановки не запускались; `NATIVE RC=0`, результаты B сохранены |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU завершился с кодом 0; `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` (12:55:48Z) до `reboot: Power down` около 4,4 с; от запуска QEMU до выхода около 13 мин 19 с |
| `APPLY` | **`SKIPPED`** | сборка пакета и установка на шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Первая незавершённая фаза — `NATIVE`; причина — недоступность пользовательского
менеджера/шины systemd в гостевой сессии (см. выше). Остальные фазы завершены.

## Четыре исхода сценария восстановления

Кандидат меняет `src/xgw/install.py` и `tests/test_install.py`. В `_code()` перед
восстановлением передаётся `before_restore = self._pause_daemon` (если есть `before_switch`),
а `_recover_code_files()` после проверки записи журнала и до первого переименования вызывает
`before_restore`; `_resume_paused_daemon()` не запускает `xgw.service`, пока существует
`.install-code-pending.json`, и выводит предупреждение о необходимости устранить ошибку и
повторить установку. Фикстура также проверяет сохранность настроек и запускаемого файла.

На кандидате (`TARGET` 4/4):

- **`next_preparation` — PASS:** восстановление выполняется при остановленном демоне
  (`activity_at_restore == [False]`), затем новая ошибка подготовки оставляет прежние файлы;
  `stop` идёт раньше `start`, после восстановления демон снова активен с прежними файлами;
- **`stop` — PASS:** отказ `systemctl stop` не приводит к изменению файлов: остаются текущие
  файлы, резерв и журнал; `start` не вызывается, демон остаётся активным;
- **`restore` — PASS:** при ошибке переименования во время восстановления остаются журнал и
  резерв, демон не запускается, выводится сообщение о незавершённом восстановлении; повтор
  установки восстанавливает работоспособность (файлы возвращены, журнал/резерв убраны,
  демон активен);
- **`journal` — PASS:** повреждённая запись `.install-code-pending.json` отклоняется до
  команд остановки и запуска; текущие файлы, резерв и журнал остаются, демон активен.

На родителе (`BASELINE` 3 failed, 1 passed):

- `next_preparation` — FAIL: восстановление шло при активном демоне
  (`activity_at_restore == [True]` вместо `[False]`);
- `stop` — FAIL: остановка перед восстановлением не выполнялась, сценарий дошёл до подготовки
  без `stop`;
- `restore` — FAIL: восстановление при отказе переименования также шло без предварительной
  остановки (`stop` отсутствует в вызовах);
- `journal` — PASS: повреждённая запись отклоняется до остановки/запуска.

## NATIVE

Проверка выполнялась в той же VM из пользовательской сессии `ubuntu`: `XDG_RUNTIME_DIR`
не задан, каталог `/run/user/1000` отсутствует, `systemctl --user show-environment`
возвращает `Failed to connect to bus: No medium found`. Поэтому временная служба
`systemd-run --user` с `/usr/bin/sleep` не создавалась, а `NATIVE` зафиксирован как
`BLOCKED user-manager` (`NATIVE RC=0`). Фактическая остановка реальной службы systemd в этом
прогоне осталась непроверенной; контракты восстановления и порядка вызовов подтверждены
фикстурами B (`BASELINE`/`TARGET`/`INSTALL`/`REGRESSION`).

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера
(единственный интерфейс — `lo`), x86_64, с последовательным журналом с начала загрузки;
QEMU ожидался тем же Bash, который его запустил. `candidate.tar`, `parent.tar` и
`sources.sha256` переданы на отдельном диске только для чтения; после прогона их SHA-256
сверены повторно (`FINAL_INPUT_SHA_RC=0`). После проверок отправлен один
`sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 12:55:48Z, `reboot: Power down`
примерно через 4,4 с; QEMU завершился с кодом 0, `qemu-img check` — без ошибок (0 ошибок,
4,50 % allocated), помощник — `state=PASS`, `guest_power_down=true`, ошибок диска до и после
маркера 0/0. Логи, JUnit (`BASELINE.xml`, `TARGET.xml`, `INSTALL.xml`, `REGRESSION.xml`),
`NATIVE.log`, `PACKAGES.log` и журнал консоли сохранены локально.

Рабочий шлюз в проверке не менялся: контрольные суммы его конфигурационных файлов и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали до и после; таймеры, очереди, unit-файлы и файлы шлюза не
изменялись. Одноразовая копия, `seed.iso`, обменный диск, распакованный кандидат и
временные каталоги удалены; сборка пакета и установка на шлюз не выполнялись. Для рабочего
шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `a4fc89c2` переносит паузу демона внутрь восстановления файлов XGW до первого
переименования и откладывает запуск при оставшемся журнале восстановления. Новый сценарий
подтвердил четыре исхода: `BASELINE` на родителе — 3 failed / 1 passed (`next_preparation`,
`stop`, `restore` падают из-за восстановления при активном демоне; `journal` проходит),
`TARGET` на кандидате — 4/4. `INSTALL` 145/145, `REGRESSION` 103/103 без пропусков;
`PIN`/`IMAGE`/`PACKAGES` — PASS. `NATIVE=BLOCKED user-manager` — в гостевой сессии нет
пользовательского менеджера/шины systemd; эта проверка осталась непроверенной, результаты
B сохранены. Гость выключен штатно (`SHUTDOWN=PASS`); рабочий шлюз не затронут —
**`APPLY=SKIPPED`**. Итог — **`PASS`** с оговоркой `NATIVE=BLOCKED`.
