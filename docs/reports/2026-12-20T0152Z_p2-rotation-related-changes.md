# ThinkCentre · P2 · Рейтинговые перестановки и применения профиля в журнале ротации

Проверен кандидат `5613e603`, добавляющий явный флаг `--include-related-changes` в
`docs/helpers/rotation_journal.py` и `docs/helpers/install_code_runtime.py`. Флаг включает в
результат `related_changes`: число предложений рейтинговой перестановки и раздельные исходы
`rating_rebalance_apply` и `profile_apply`; обычные `rotation_committed`/`rotation_apply` по-прежнему
считают только замену неработающего участника. Без флага JSON и прежние счётчики не меняются; вне
режима `rotation-evidence` флаг отклоняется. Итог — **`PASS`**: `PIN`, `IMAGE`, `PACKAGES`,
`OFFLINE_GUEST`, `TARGET` 6/6, `REGRESSION` 158/158 (0 failed, 0 skipped; 1 deselected явным
фильтром), `SHUTDOWN=PASS`; `HISTORICAL_REPLAY=NOT_AVAILABLE`; **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-rotation-related-changes-2026-12-20` |
| SHA ТЗ (коммит публикации карточки) | `5b2479926c1ff87b514e18c83e5b685227c54551` |
| Предыдущий отчёт очереди | `c6b8afbd94b421032978479e0f88ea84154aba69` — офлайн-подготовка гостя |
| Отчёт наблюдения ротации | `d1a32ca4bd2179ae5ae41afcf21d181616059a15` — наблюдение 22:55–23:04 UTC |
| Кандидат | `5613e6032eab1aba00f56450486f020f20cb65df` |
| Родитель и предок бандла | `eb76195bca9b3a6b1de165c54be095cea7cefcbd` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/rotation-related-changes-20261220` — `list-heads` = кандидат |
| SHA-256 бандла | `8624e6deba2a6b9c5853e6331a8d290a867306016eb90d603ee3bc1badcf4bba` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `f909fe406d673ca35579811e8433f0f26cde8ffca8faf123e19b1f8c478c66e0` — сверен на хосте и в госте |
| Изменённые файлы кандидата | ровно 4: `docs/helpers/install_code_runtime.py`, `docs/helpers/rotation_journal.py`, `tests/test_install_code_runtime.py`, `tests/test_rotation_journal.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | гость: Ubuntu 24.04.5 LTS, systemd `255.4-1ubuntu8.18`, ядро `6.8.0-155-generic`, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2; хост: Python 3.12.3, SQLite 3.45.1, QEMU 8.2.2, `qemu-img` 2.12.0 |
| UTC | 2026-12-20 01:41:00Z–01:52:00Z (11 мин); чистый прогон VM 01:44:54Z–01:47:51Z (2 мин 57 с) |
| Помощь / повторы | 0 / 0 |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует; предыдущий отчёт и отчёт наблюдения входят в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно четыре файла; SHA-256 `candidate.tar` сверен на хосте и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения; `qemu-img check` одноразовой копии — без ошибок (`0,45 %` allocated) |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS` |
| `OFFLINE_GUEST` | **PASS** | утверждённая подготовка `noble_vm_baseline.sh --prepare-offline-guest` в офлайн-госте (только `lo`, входной диск `ro`) дала `PACKAGES=PASS` и `OFFLINE_GUEST=PASS`; пять узлов временно замаскированы в `/run/systemd/system` |
| `TARGET` | **PASS (6/6)** | 6 passed, 0 failed, 0 errors, 0 skipped за 4,27 с; 74 deselected фильтром `-k related_changes`; JUnit: 6 test, 0 failures, 0 errors, 0 skipped |
| `REGRESSION` | **PASS** | 158 passed, 0 failed, 0 errors, 0 skipped за 6,72 с; 1 deselected явным фильтром `not test_xray_check_accepts`; JUnit: 158 test, 0 failures, 0 errors, 0 skipped |
| `HISTORICAL_REPLAY` | **NOT_AVAILABLE** | сохранённого приватного JSONL с сырыми строками журнала для InvocationID/интервала наблюдения нет: сохранены 15 агрегированных снимков наблюдения (JSONL) и текстовый фрагмент журнала; они не являются входом `rotation_journal`; текущий журнал рабочего шлюза не читался |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); от `POWEROFF_REQUEST` в журнале (01:47:40.751Z) до `reboot: Power down` (01:47:51.602Z) — **~10,9 с**; QEMU код 0; `qemu-img check` код 0; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0 |
| `APPLY` | **SKIPPED** | рабочий шлюз не участвовал: контрольные суммы конфигурации совпали до и после, службы остались `active`, перезапусков нет; текущий журнал шлюза не читался и не менялся |

## TARGET: 6/6

| Проверка | Что подтверждено |
| --- | --- |
| `test_related_changes_separate_proposals_outcomes_and_failure_driven_rotation` | синтетический журнал: 12 `profile_apply.api`, отдельные `rejected` и `unknown`, два предложения рейтинговой перестановки, один итог `rating_rebalance_apply.api` и один `unchanged`; обычная замена участника учитывается только в прежних счётчиках; вывод не содержит исходных приватных строк и InvocationID |
| `test_journal_cli_related_changes_opt_in[False]` / `[True]` | без флага `related_changes` в JSON отсутствует; с флагом появляется и считает `unchanged`; прежние поля и счётчики не меняются |
| `test_rotation_evidence_cli_related_changes_follow_snapshot_gate[2000]` / `[1800]` | при свежем снимке `related_changes` отражает `rating_rebalance_apply.api=1` и не меняет `rotation_committed`/`rotation_apply`; при устаревшем статусе `journal` равен `null` |
| `test_rotation_related_changes_flag_requires_evidence_mode` | вне режима `rotation-evidence` флаг отклоняется кодом 2 с сообщением, что опция применима только к `rotation-evidence` |

Дополнительно проверены точные префиксы событий, другое имя службы и другой `InvocationID` (не
учитываются), границы полуоткрытого окна и отсутствие необезличенного текста в выходе — всё входит
в прошедшие `TARGET`-тесты. Прежний JSON без флага сохраняет прежние имена полей; меняются только
новые ключи `related_changes` при включённом флаге.

`REGRESSION` прошла по трём модулям (`test_rotation_journal.py`, `test_install_code_runtime.py`,
`test_xray_restart_sections.py`): 158 passed, 0 failed, 0 errors, 0 skipped. Единственный
исключённый тест — `test_xray_check_accepts`; он исключён явно фильтром `not
test_xray_check_accepts`, поскольку изменения относятся к чтению готового журнала, а нативная
проверка генератора Xray в эту карточку не входит. Необъяснённых отказов и пропусков нет.

## HISTORICAL_REPLAY

Повтор на сохранённом входе не выполнялся: для наблюдения `d1a32ca4` сохранены 15 агрегированных
снимков состояния (JSONL) и текстовый фрагмент журнала; сырого JSONL с записями журнала (`_SYSTEMD_INVOCATION_ID`, `MESSAGE`,
`__REALTIME_TIMESTAMP`) для того же InvocationID и интервала нет. `rotation_journal` принимает
именно JSONL-строки журнала, поэтому преобразовывать агрегированные снимки или текст в
искусственный вход было бы недопустимо. Текущий журнал рабочего шлюза не читался. Итог:
`HISTORICAL_REPLAY=NOT_AVAILABLE`.

## Выключение гостя и изоляция

Гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный интерфейс —
`lo`), входной диск смонтирован только для чтения, контрольные суммы `sources.sha256` совпали до и
после. После тестов отправлен один `sudo -n systemctl poweroff`; `POWEROFF_REQUEST` в
01:47:40.751Z, `reboot: Power down` в 01:47:51.602Z, QEMU завершился с кодом 0, `qemu-img check` —
без ошибок, помощник выключения — `state=PASS` (`guest_power_down=true`, ошибок диска до/после
0/0). Логи `OFFLINE-GUEST.log`, `TARGET.log`, `TARGET.xml`, `REGRESSION.log`, `REGRESSION.xml` и
`versions.txt` сохранены локально; временные носители VM и `pin`-каталог удалены после проверки.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы остались `active`, перезапусков нет; текущий журнал ротации не читался.
Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `5613e603` добавляет явный флаг `--include-related-changes` и отдельную сводку
`related_changes`: предложения рейтинговой перестановки, применения рейтинговой перестановки по
API и применения профиля обхода считаются отдельно и не подменяют прежние счётчики замены
неработающего участника. `TARGET` 6/6, `REGRESSION` 158/158 без отказов и пропусков, офлайн-гость
подготовлен штатно, выключение заняло ~10,9 с; `HISTORICAL_REPLAY=NOT_AVAILABLE`; рабочий шлюз не
затронут — **`APPLY=SKIPPED`**. Итог приёмки — **`PASS`**.
