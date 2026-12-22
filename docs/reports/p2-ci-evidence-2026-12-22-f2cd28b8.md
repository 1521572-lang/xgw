# ThinkCentre · P2 · Сверка сохранённых XML и времени завершения CI

**Итог — FAIL** по критерию `XML_AUDIT`/`MANIFEST`: новый помощник и три
набора тестов прошли (`TARGET` 23/23, `GATE` 15/15, `SUMMARY` 43/43), четыре
вызова помощника дали ожидаемые коды (`XML` 0, `ORIGINAL` 2, `VM_INTERVAL` 0,
`MANIFEST` 0), полная сумма `coverage.xml` получена, прежние ошибки
подтверждены, но **исходный `JUNIT.sha256` содержит 20 записей, а не
ожидаемые 22**, поэтому проверка карточки `assert row["manifest_entries"] == 22`
упала и `XML_AUDIT` завершился RC=1. Новый манифест не создавался (карточка
это запрещает); первый результат сохранён, повторов не было. `PRIOR_FINISH` —
`UNKNOWN`: прежний JSON заявлял окончание `01:23:00Z`, что позже коммита
`01:21:14Z` на 106 с; подтверждённый выход QEMU — `01:18:19Z`; точной отметки
завершения всего прежнего задания нет, `prior_finished_at_utc=null`. Остальные
фазы — PASS; `HOST_SUDO`, `PRIORITY_CHANGE`, `UNIT_QT_RERUN`, `HOST_READY`,
`HOST_RELOAD`, `APPLY` — `SKIPPED`. Старые отчёты, XML, часы и артефакты не
правились.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-ci-evidence-2026-12-22-f2cd28b8` |
| SHA ТЗ | `6a4b64ed50c756d11f0386ab6fb5164739e4ae56` |
| Кандидат | `f2cd28b8d1b6860f40aec74de02465c0ec106502` |
| Родитель | `28b7e78f0f19597d709069451b0e5ec9fd47562b` |
| Предыдущий отчёт и ТЗ | `472bd52cb3e2abd886a2c586e5838f4af1b1f5e2` (MD `6851039a984cae1c679726e63be6a37324ae7472095d604a0de7ea7d7095841f`, JSON `5fdfe17812dfd32380aba54ef3dc7e1301ab15d369571f855208431e287a0a3c`) и `c24d0ac56a900366bc3345185988d04767100e1e` |
| Ветка и SHA-256 бандла | `refs/heads/codex/ci-evidence-20261222`; `83f1297733d39f89db9a51c451f777fc3047331db0f832d4aa5aa8fafa9b3d1a` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `555847eb412f18ad401c317d3e0e4d6809afe5785e664003226c4beb6f5bd8c4`; изменены ровно 3 файла: `docs/helpers/acceptance_test_gate.py` `d1d42efb…`, `docs/helpers/release_ci_evidence.py` `4e2932a3…`, `tests/test_release_ci_evidence.py` `64ad0023…` |
| SHA-256 `sources.sha256` | `c6d2169effb51470b7bd83525eebf93e7ad10ead14afd6634ef296f3d15e12fa` |
| Исходный `unit-qt/junit.xml` | `1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b` |
| Исходный `unit-qt/coverage.xml` | **`cbc374c79f3d04ab54ca6d757abee935a10bfc38bd19ea65acd7badd7a32ac31`** (полные 64 знака; в прежнем отчёте — 63 знака `…c0acd7add…`, без `b`) |
| Исходный `JUNIT.sha256` | `6af80771d11a8fc9ee7bcec66c8327befae5e67eacdf505dac514786f8f4caa7`, **20 записей** (в карточке и прежнем отчёте ошибочно указано 22) |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| Новые JUnit | `TARGET.xml` `4fe87b34af050dfaec4bbab40341da7ddf71d5fc5d641afd50943b57777b1e3b`; `GATE.xml` `b7566699d46e2f3092ffca929b9a330795bf045e88a663d2d4a0139f8a81bc07`; `SUMMARY.xml` `1ebd1e10d96f018b598dff0f7ba13515b853a68ded4b79f28564e11b55e564b0` |
| Новый последовательный журнал | `serial.log` `7af3e7e12ffc7fd591441acf40d331cc19a26b5c8b8e1d23a9df9cddf2b27c04` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно текущей VM | 01:34:55–01:36:13Z (1 мин 18 с; старт гостя 01:35:41Z); `POWEROFF_REQUEST` 01:36:06Z, QEMU вышел 01:36:13Z |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | SHA ТЗ, `task^` = `472bd52c…`, `report^` = `20a41921…`, `report^^` = `c24d0ac5…`, `parent^` = `2c511d82…`; время коммита отчёта — `01:21:14Z`; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат; изменены 3 файла; `prior.md`/`prior.json` сверены; `candidate.tar`, `prior.json`, `unit-qt/{junit,coverage}.xml`, `JUNIT.sha256`, `unit-qt-environment.txt`, `sources.sha256`, образ и кеш сверены; оверлей создан из Qt-кеша |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`; `release_inputs` 710/710, `added/removed/changed=[]`; от `2c511d82` — `candidate_only=2`, `target_only=0`; от `30bff0ad` — `candidate_only=27`, `target_only=0` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` — обе `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш сверены до/после; гость с `-nic none` (только `lo`), вход `readonly=on` и `ro,noatime`; `qemu-img check` — 0 ошибок (0,44 % allocated, 14,55 % fragmented, end offset 96 075 776) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевого адаптера в госте нет |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt` (сравнение в блоке B прошло) |
| `TARGET` | **PASS** | **23/23 passed** (1,92 с), 0 failed/errors/skipped, RC=0: `tests/test_release_ci_evidence.py` |
| `GATE` | **PASS** | **15/15 passed** (2,43 с), 0 failed/errors/skipped, RC=0: `tests/test_acceptance_gate.py` |
| `SUMMARY` | **PASS** | **43/43 passed** (3,59 с), 0 failed/errors/skipped, RC=0: `tests/test_release_ci_summary.py` |
| `XML` | **PASS** | RC=0, `ok=true`, `issues=[]`; полная сумма `coverage.xml` `cbc374c7…ac31`, `junit_sha256` `1d7ad319…`; `total={passed:5748, skipped:96, failure:0, error:0}`, покрытие `{lines:[44787,50455], branches:[14373,17278]}`; `XML.json`=`VM_INTERVAL.json` (`c5ca35ee…`) |
| `ORIGINAL` | **PASS (ожидаемый отказ)** | RC=2, `ok=false`, `issues=["coverage_sha256", "finish_after_cutoff"]`; суммы и итоги те же; показывают ровно две прежние ошибки: усечённую сумму `coverage.xml` и `finished_at_utc=01:23:00Z` позже отсечки `01:21:14Z`; `ORIGINAL.json` `7920cc5e…` |
| `VM_INTERVAL` | **PASS** | RC=0, `ok=true`, `issues=[]`; интервал жизни прежней VM `00:05:06–01:18:19Z`; не выдаётся за время всего задания; `VM_INTERVAL.json` `c5ca35ee…` |
| `MANIFEST` | **FAIL** | вызов помощника: RC=0, `ok=true`, `issues=[]`, обе суммы (`unit-qt/junit.xml`, `unit-qt/coverage.xml`) совпали; **но `manifest_entries=20`, а карточка требует 22**; `MANIFEST.json` `9c6234c4…`; сумма закреплённого манифеста `6af80771…` совпала с карточкой; другой манифест не создавался |
| `XML_AUDIT` | **FAIL** | RC=1; первые три вызова и `MANIFEST` дали RC 0/2/0/0, но проверка `assert row["manifest_entries"] == 22` упала (`AssertionError`, 20 ≠ 22); `XML_AUDIT=PASS` не напечатан |
| `PRIOR_FINISH` | **UNKNOWN** | прежний JSON заявлял `finished_at_utc=01:23:00Z`; коммит `472bd52c` — `01:21:14Z` (позже на 106 с); подтверждённый выход QEMU — `01:18:19Z`; точной отметки завершения всего прежнего задания нет; `prior_finished_at_utc=null`; подтверждённые границы: VM `00:05:06–01:18:19Z`, отсечка коммита `01:21:14Z`, заявленное `01:23:00Z` отклонено |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; процессы `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `test_release_ci_evidence`, `test_acceptance_gate`, `test_release_ci_summary`, `release_ci_evidence` — 0; `INPUTS_AFTER_RC=0`, `BOOT_ID_SAME=1`, `XGW_ABSENT=1`; `GUEST_CHECK_RC=1` из-за `XML_AUDIT` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0 |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `UNIT_QT_RERUN` | **SKIPPED** | Unit и Qt, маршруты, сборка, установка и откат не повторялись; новых XML не создавалось |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, настройкам, трафику и журналам на хосте не выполнялись |
| `APPLY` | **SKIPPED** | сборка, переустановка, перезапуск, слияние, тег и выпуск не выполнялись; успешная проверка не даёт разрешения менять рабочий шлюз |

## Первый отказ: `XML_AUDIT` и число записей манифеста

Первый и единственный отказ — не в коде кандидата и не в исходных XML, а в
сверке числа записей старого манифеста:

- `MANIFEST.json`: `{"manifest_entries": 20, "ok": true, "issues": []}`;
  `junit_sha256` и `coverage_sha256` совпали, `manifest_sha256` совпал с
  закреплённым `6af80771…`, помощник вернул RC=0.
- Карточка требует `row["manifest_entries"] == 22`; в сохранённом
  `JUNIT.sha256` 20 строк: 11 целевых JUnit, 7 JUnit unit-qt-групп,
  `unit-qt/junit-unit.xml`, `unit-qt/junit.xml` и `unit-qt/coverage.xml`.
  Сумма файла `6af80771…` при этом совпадает с закреплённой в карточке, то
  есть закреплён именно 20-строчный файл.
- В прежнем отчёте `472bd52c` в таблице также ошибочно указано «22 файла»;
  фактических записей — 20. Исправлять прежний отчёт и подгонять манифест
  карточка запрещает; новый манифест не создавался.
- Итог: независимые проверки `TARGET`, `GATE`, `SUMMARY`, `XML`, `ORIGINAL`,
  `VM_INTERVAL` и сам вызов `MANIFEST` прошли, но `XML_AUDIT RC=1`, поэтому
  общий вердикт — **FAIL** до устранения расхождения в ожидании (22 против
  20) владельцем задания.

## Что подтверждено о прежнем отчёте

1. **Сумма `coverage.xml`**: полная SHA-256 —
   `cbc374c79f3d04ab54ca6d757abee935a10bfc38bd19ea65acd7badd7a32ac31`
   (64 знака). В прежнем Markdown и JSON было 63 знака
   `cbc374c79f3d04ab54ca6d757abee935a10bfc38bd19ea65acd7add7a32ac31`
   (пропущена `b` после `…c0acd7`). Новый помощник вычислил полную сумму из
   исходного файла; `ORIGINAL` пометил `coverage_sha256` как расхождение.
2. **Время завершения**: прежний JSON содержал `finished_at_utc=01:23:00Z`
   при коммите `01:21:14Z`; `ORIGINAL` с отсечкой `01:21:14Z` вернул
   `finish_after_cutoff`. Подтверждённый выход QEMU — `01:18:19Z`, окно VM —
   `00:05:06–01:18:19Z`. Точная отметка завершения всего прежнего задания не
   сохранилась, поэтому `PRIOR_FINISH=UNKNOWN`, `prior_finished_at_utc=null`;
   текущий отчёт использует собственные отметки хоста.
3. **Исходные XML**: `junit.xml` `1d7ad319…` (5 844 случая: 5 748 passed,
   96 skipped, 0 failed/errors), `coverage.xml` — 88,77 % строк
   (44 787/50 455), 83,19 % ветвей (14 373/17 278); XML не пересоздавались.

## Артефакты и SHA-256

| Артефакт | SHA-256 |
| --- | --- |
| `TARGET.xml` / `TARGET.log` | `4fe87b34…` / `cb29cce4…` |
| `GATE.xml` / `GATE.log` | `b7566699…` / `428cdc5c…` |
| `SUMMARY.xml` / `SUMMARY.log` | `1ebd1e10…` / `465cd87f…` |
| `XML.json` / `VM_INTERVAL.json` | `c5ca35ee146e7422228b24079f8f1bd539600440ff8506836d98393c2f378a69` |
| `ORIGINAL.json` / `MANIFEST.json` | `7920cc5edd24adcc72993d3ee857e3c84e08203445d74c3da6cde89588524259` / `9c6234c44b59a2581cd386211f32989c27c03ce86a1845e268e886ba643c1fe6` |
| `rc.log` / `JUNIT-AUDIT.log` | `fb2018b6bb4f3d4910b7b9497a6c83689f4a36da01e742e561d96f9a781ea4ae` / `7179c0d209c5793f8f4c187dcdcd4f83f8d59c69e93978b36a92b0a61c273772` |
| `card-BC.log` | `e75fe27dc01b9a39343bfbbd9add937fd768c9e9141307585ad4ff7d988bf6a4` |
| `serial.log` | `7af3e7e12ffc7fd591441acf40d331cc19a26b5c8b8e1d23a9df9cddf2b27c04` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `aff9e295b9de64a06ebc3ac129f74e183be0253c63b361bfe74b994585d94683` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `TREE.json` | `e4227b050db38ccea399ef84a7383f9ab50e5faf677cbf1fc2da7b4ee4c70f62` |
| `candidate.tar` / `prior.json` / `prior.md` | `555847eb…` / `5fdfe178…` / `6851039a…` |
| бандл / `JUNIT.sha256` | `83f12977…` / `6af80771…` |
| `unit-qt/junit.xml` / `unit-qt/coverage.xml` | `1d7ad319…` / `cbc374c7…badd7a32ac31` |

## Изоляция, сохранность и выключение

Гость запущен с `-nic none` (только `lo`), входной диск — `readonly=on` и
`ro,noatime`; внешних запросов не было, Unit и Qt не перезапускались. Входные
суммы сверены после (`INPUTS_AFTER_RC=0`); принятый qcow2, Qt-кеш, исходные
XML, манифест и `prior.json` не изменились; `boot_id` до/после совпал
(значение не публикуется). Временный рабочий каталог, диски, seed, оверлей и
pin-каталог удалены; процессов и временных каталогов нет; XGW не установлен.
JUnit, JSON помощника, журналы и исходные материалы сохранены локально. На
хосте `sudo`, `renice`/`chrt`, команды systemd и обращения к рабочему шлюзу не
выполнялись. Конфигурации, URL, сырые журналы, XML и локальные пути в отчёт
не включены; имена файлов манифеста перечислены только как типы.

## Вывод

**Итог — FAIL.** Код кандидата проверен: `TARGET` 23/23, `GATE` 15/15,
`SUMMARY` 43/43; `XML` RC=0, `ORIGINAL` RC=2 ровно по `coverage_sha256` и
`finish_after_cutoff`, `VM_INTERVAL` RC=0; полная сумма `coverage.xml` —
`cbc374c7…badd7a32ac31`; `PRIOR_FINISH=UNKNOWN`. Но `MANIFEST` вернул 20
записей при закреплённом 20-строчном файле `6af80771…`, тогда как проверка
карточки требует 22; `XML_AUDIT RC=1`, поэтому общий PASS невозможен до
решения владельца о числе записей. `HOST_SUDO`, `PRIORITY_CHANGE`,
`UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`, `APPLY` — SKIPPED;
`SYSTEMD_RELOAD_PENDING` остаётся за владельцем.
