# ThinkCentre · P1 · Повторная сверка systemd перед рабочим обновлением

Проверен новый режим помощника `release_archive_window_readiness`: два чтения
systemd-регистрации вокруг снимка (`--systemd-recheck`) и итог `window_check`,
отделяющий здоровье снимка от результата всех запрошенных проверок. Кандидат
`01ff4be9` меняет только помощник и его тесты; сборка и принятая системная
репетиция архива `12868960…` не повторялись. В одноразовой Noble VM без сети:
**`TARGET` 18/18**, **`LEGACY` 53/53**, **`REGRESSION` 95/95** (без пропусков);
на фикстуре из четырёх временных unit-файлов и пяти экземпляров `/usr/bin/sleep`
получено **`INITIAL` 0/0 → `CHECKS_PASSED`**, **`PENDING` 5/5 → `BLOCKED`**
(`SYSTEMD_RELOAD_PENDING`), **`RELOADED` 0/0 → `CHECKS_PASSED`** при неизменных
байтах файлов и неизменной идентичности процессов; после очистки файлов и
экземпляров не осталось. **`HOST_RELOAD=SKIPPED`**, **`APPLY=SKIPPED`**: на хосте не
выполнялись команды systemd и `sudo`, рабочие службы, панель, настройки и трафик не
затрагивались. Итог — **`PASS`**. Модель не устанавливает причину флага на
ThinkCentre; она подтверждает поведение помощника и то, что изменение mtime unit-файла
при неизменных байтах действительно даёт `NeedDaemonReload` в этой VM.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-systemd-readiness-recheck-2026-12-21-01ff4be9` |
| SHA ТЗ (коммит публикации карточки и бандла) | `1caf101f5e2f176431e7c8a00bf237cab31faf4d` |
| Предыдущий отчёт | `cda4a0ff4c31610159e2e59b9af8fa7d2a0e1725` — `2026-12-21T0005Z_p1-youtube-selective-system.md` |
| Предыдущее ТЗ | `f1c32be538c12f43ce6621a605b8839b7428cde8` |
| Кандидат | `01ff4be903de2e0a05e79898e46d8bd4ffba8fdc` |
| Родитель и предок бандла | `1b08c49c77ef3680c0c64b9ef42a7ba181878669` — совпал (`candidate^`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/systemd-readiness-recheck-20261221`; `cae245687af727e4666e0a66bf56a03d58eaca559167421103ff97c864d849cc` — `sha256sum --strict -c` OK, `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `f7013d24d0a9d1b75be7bda94406d6c01784bf5b596ba927b3292ef38f7ac25c`; изменены ровно `docs/helpers/release_archive_window_readiness.py` и `tests/test_release_systemd_recheck.py` |
| SHA-256 parent.tar | `4d2124e5c841f8c3da91cb593d32751f6ab2b196aeb15a2ba373ecafc050e4ed` |
| Принятый qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` (`docs/helpers/noble_vm_shutdown.py`, SHA-256 `c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8`) |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, systemd `255.4-1ubuntu8.18`, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1; `boot_id` `38b5202f-f2fd-4a71-9708-e22ff113a07d` |
| Окно VM | запуск QEMU 00:14:46Z, старт гостя 00:16:14Z, `POWEROFF_REQUEST` 00:19:28Z, выход QEMU 00:19:38Z; всего 4 мин 52 с |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; предыдущий отчёт — предок ТЗ, `f1c32be5` — предок отчёта, бандл предыдущего ТЗ сверен; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `1b08c49c`; изменены 2 ожидаемых файла; `candidate.tar` и `parent.tar` сверены; `qemu-img create` создал одноразовый overlay от принятого qcow2 |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до/после; гость без сети (`-nic none`, только `lo`), входы на отдельном диске `readonly=on`, смонтированы `ro,noatime`; `qemu-img check` — 0 ошибок |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; apt-обновления в гостевом образе остановлены штатным помощником |
| `BASELINE` | **PASS** | без нового флага JSON и поведение прежние: `release_archive_window_readiness --help` родителя не содержит `--systemd-recheck`, кандидата — содержит; legacy-набор `LEGACY` 53/53 прошёл, случай `legacy` в `TARGET` возвращает `None` для нового поля; `--systemd-recheck` без `--systemd` отвергается |
| `TARGET` | **PASS** | `tests/test_release_systemd_recheck.py`: **18 passed, 0 failed, 0 skipped** (8,45 с), RC=0; 14 сценариев `window_check` (clear → `CHECKS_PASSED`; all/one/override/timeout/unknown/restarted/degraded → `BLOCKED`; appeared/disappeared внутри одного чтения → `BLOCKED`; same-count с разными именами → `CHANGED`; partial → `INCOMPLETE`; partial-pending → `BLOCKED`; legacy → без поля) и 4 проверки CLI-ограничений |
| `LEGACY` | **PASS** | `tests/test_release_archive_window_readiness.py`: **53 passed, 0 failed, 0 skipped** (9,92 с), RC=0 |
| `REGRESSION` | **PASS** | `tests/test_install_code_readiness.py`, `tests/test_install_code_runtime.py`, `tests/test_zapret2_bundle.py`: **95 passed, 0 failed, 0 skipped** (61,15 с), RC=0 |
| `INITIAL` | **PASS** | фикстура: 4 unit-файла и 5 экземпляров запущены; `INITIAL 0 0 STABLE CHECKS_PASSED []`; `window_check.reload_pending_only=false`; `blocked_by=[]` |
| `PENDING` | **PASS** | после `sleep 2` и `touch` четырёх unit-файлов при неизменных байтах: `PENDING 5 5 STABLE BLOCKED ['SYSTEMD_RELOAD_PENDING']`; `window_check.reload_pending_only=true`; снимок остаётся `HEALTHY`, но итог `BLOCKED` |
| `RELOADED` | **PASS** | после `systemctl daemon-reload`: `RELOADED 0 0 STABLE CHECKS_PASSED []`; `blocked_by=[]`; `reload_pending_only=false` |
| `IDENTITY` | **PASS** | `sha256sum -c` подтвердил неизменность четырёх unit-файлов на всех фазах; `MainPID`, `InvocationID`, `NRestarts` пяти экземпляров совпали между `INITIAL`, `PENDING` и `RELOADED` (`cmp` без различий); обе пары чтения в каждом сценарии показали одинаковое состояние (`STABLE`) |
| `CLEANUP` | **PASS** | после фикстуры: 4 тестовых unit-файла отсутствуют (`FIXTURE_FILES_PRESENT=0`), экземпляров `/usr/bin/sleep infinity` — 0, активных тестовых юнитов — 0; `/opt/xgw`, `/etc/xgw`, `/usr/local/bin/xgw` отсутствуют; процессов XGW нет; рабочий каталог удалён (`WORKDIR_REMOVED=1`), временных каталогов 0; после проверки удалены overlay, seed, диски и pin-каталог |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`); QEMU RC=0; `qemu-img check` — 0 ошибок (allocated 0,84 %, fragmented 16,26 %, end offset 182 714 368); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ≈11,0 с; входы и принятый образ после выключения сверены |
| `HOST_RELOAD` | **SKIPPED** | на хосте не выполнялись команды systemd и `sudo`; рабочие службы, панель, настройки, журналы и трафик не читались и не менялись; все действия — только в гостях и тестовом клоне |
| `APPLY` | **SKIPPED** | установка, изменение systemd и рабочего шлюза не выполнялись; успешный тест не даёт разрешения на изменение ThinkCentre |

## Что проверено в помощнике

- **Неизменный JSON без нового флага.** Поведение и состав результата без
  `--systemd-recheck` сохранены: `LEGACY` 53/53 и legacy-случай в `TARGET`; новый
  ключ не появляется, пока флаг не задан.
- **Два чтения вокруг снимка.** С `--systemd` и `--systemd-recheck` помощник снимает
  регистрацию systemd до и после чтения снимка/состояния демона; в `TARGET`
  проверены оба чтения по пять юнитов и неизменность `daemon_snapshot=current`.
- **Классификация изменений.** Одинаковое число проблем при разных именах даёт
  `CHANGED`; появление или исчезновение признака внутри одного чтения сохраняет
  блокировку; недоступные свойства дают `UNCONFIRMED`; пропуск проверки сеанса без
  других причин — `INCOMPLETE`; любая причина блокировки даёт `window_check=BLOCKED`.
- **Разделение здоровья и допуска.** `snapshot.ready=true` и `state=HEALTHY` сами по
  себе больше не означают `CHECKS_PASSED`: при `SYSTEMD_RELOAD_PENDING` итог
  `BLOCKED` и `reload_pending_only=true`. Это ровно то различие, которое требовалось
  для ThinkCentre: снимок может быть здоров, а все запрошенные проверки — нет.
- **Фактический systemd в VM.** На фикстуре проверено, что `touch` unit-файлов без
  изменения байтов переводит пять проверяемых юнитов в `NeedDaemonReload=yes`
  (5/5, `PENDING`), а `daemon-reload` возвращает 0/0 (`RELOADED`); идентичность
  процессов и содержимое файлов при этом не менялись. Это подтверждает механизм
  флага в systemd `255.4-1ubuntu8.18`, но не доказывает причину его появления на
  рабочем ThinkCentre.

## Изоляция и сохранность

Гость запущен из дочернего overlay принятого qcow2 с `-nic none` (только `lo`);
входной диск с `candidate.tar`, `parent.tar` и `sources.sha256` смонтирован
`ro,noatime` и сверялся до и после. Фикстура создавала только четыре временных
unit-файла и пять экземпляров `/usr/bin/sleep`; после сценария они остановлены и
удалены, `daemon-reload` выполнен, отсутствие файлов и процессов проверено. Принятый
qcow2 до и после совпал; `qemu-img check` — 0 ошибок; после выключения временные
диски, seed, overlay и pin-каталог удалены, журналы и JUnit сохранены. На хосте не
выполнялись `systemctl`, `sudo` и обращения к рабочим службам — **`HOST_RELOAD=SKIPPED`**,
**`APPLY=SKIPPED`**.

## Вывод

Новый режим `--systemd-recheck` и итог `window_check` работают: `TARGET` 18/18,
`LEGACY` 53/53, `REGRESSION` 95/95; на реальном systemd в одноразовой VM фикстура
дала `INITIAL 0/0 CHECKS_PASSED`, `PENDING 5/5 BLOCKED`, `RELOADED 0/0
CHECKS_PASSED` при неизменных файлах и процессах; очистка и выключение — PASS.
Рабочая машина не проверялась и не менялась: `HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`.
Итог — **`PASS`**. Решение о снятии `SYSTEMD_RELOAD_PENDING` на ThinkCentre остаётся
за владельцем и требует отдельного окна.
