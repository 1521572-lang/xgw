# ThinkCentre · P1 · Непрерывное окно измеренных участников для архива R2 (итог: FAIL)

**Итог: FAIL — контракты не пройдены: 281/282, один новый случай падает с дефектом кода
`TypeError: Object of type PosixPath is not JSON serializable` в
`docs/helpers/release_archive_window_readiness.py:727` (`main`, `json.dumps(result, sort_keys=True)`).
Строгий преддопуск с ожиданием окна измеренных участников не запускался; установка запрещена.**
`PIN=PASS`; `TREE=PASS` (нулевая дельта поставки, 38 изменений от v0.2.0); `TARGET_HEADS=MATCH`;
`INPUTS=PASS`; `PRIOR_XML=PASS` (272/272 сохранены); `CONTRACTS=FAIL` (281/282; группы 48/83/38/18/53/20/22);
`READINESS=SKIPPED`; `HOST_READY=BLOCKED`; `APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`;
`PRIORITY_CHANGE=SKIPPED`; `HOST_RELOAD=SKIPPED`; `LIVE_RUSTDESK=NOT_RUN`;
`LIVE_YOUTUBE=NOT_RUN`; `DAY_SELECTIVE=NOT_RUN`; `install_possible=false`; `OVERALL=FAIL`.
Рабочее состояние ThinkCentre не изменялось; исходный архив R2 и база v0.2.0 не применялись.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-measured-window-2026-12-27-2f2a9783` |
| SHA ТЗ / SHA-256 карточки | `03603eca1c0f5c62a9a38bd7c6ba791550b79bde` / `ab16c65c2c3c69427a767ad244d7982bf700f8b7c4dc21c6898630c7eb2f268f` |
| Кандидат | `2f2a97839624a667d8425146b3239665b474e0a9` |
| Родитель / основа бандла | `b87a8081d8f857e65bad7670f72db63302d22d58` / `b87a8081d8f857e65bad7670f72db63302d22d58` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-measured-window-20261227`; `c34ef1d06f597cb90ff6ebac9e1c3cc31a00dea09cbcdaeda2c94d3287edda16` |
| `candidate.tar` / `parent.tar` | `2f0bb23fc66aa3d23dd936328661aa04582f27d8ceef5e1838fa9415017a43b1` / `70debb240f33c1462dfc7c351b0ffd23107a9cd5aa4c0a62c59241738aa6b3cd` |
| Отчёт R1 (apply-R2) / его ТЗ | `acdc0a179fb90698c467a248a3001e17b106399c` / `e6145092a4c73d1cbb92601edd4ca4b54611a574`; MD `61daeadc9ff7c956974300093ee55f02e58c5e8ee3d063c98517bb6aa0487d86`, JSON `bf8856cfc72a96c571e2474e3d964ef26c5084d5ac32fc09f53652cdc49fe37f` |
| Архив R2 / v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773) |
| TREE / identity | `tree.json` `4f9afece3fd3d998626ff0f282bb33575e9f1631da5c9497b6ec36f264d13b0d`, `identity.json` `1232d57496d0fa10d75b9f966300f1137abfd7e0a7a2e5cef1e35d53207490d2`; `TREE=PASS`: `ok=true`, дельта поставки 0, 2 изменённых файла (`files` `348ad0a6172963b06d5d601665aeb47267700d186a3ea4f780df3f53e9499325`: `release_archive_window_readiness.py`, `tests/test_release_stable_health.py`), `names` 38 (`3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`), цель `30bff0ad…`, история `1/1/65` |
| Ref-строки | `2f2a9783… refs/heads/codex/mobile-measured-window-20261227`; `30bff0ad… refs/heads/main`; `30bff0ad… refs/heads/integration/proton-ui-20261111`; `heads` `0b532d43…` |
| Входы (7) | `candidate.tar` `2f0bb23f…`, `names` `3ece6640…`, `previous.json` `bf8856cf…`, `health.json` `fa725814…`, `baseline.tar.gz` `ae5c6b30…`, `candidate.tar.gz` `2adffdd9…`, `prior.xml` `279d9c0d…`; `sources.sha256` `23a8f685…` |
| Время отчёта | `started_at_utc=2026-12-27T23:53:30Z`, `finished_at_utc=2026-12-27T23:54:35Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `23:53:30–23:53:39Z`; `task^=acdc0a17`, `prev^=24e70698`, `prev^^=ac5df262`, `prev^^^=e6145092`; карточка, бандл, apply-R2-отчёт, idle-window-отчёт (`24e70698`), `health.json` (`fa725814…`), `previous.json`, `candidate.tar`, `parent.tar`, `files`, `names`, `tree` сверены; refs кандидата и обеих целевых веток совпали |
| `TREE` | **PASS** | `TREE_RC=0`; `ok=true`; `accepted=parent=b87a8081`; дельта поставки 0; 2 изменённых файла; `names` 38; цель `candidate_only=65`; `files` `348ad0a6…` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261111` = `30bff0ad…`; ref кандидата = `2f2a9783…` |
| `INPUTS` | **PASS** | 7 входов; `sources.sha256` `23a8f685…`; размеры архивов 2 210 773 / 2 231 692; `prior.xml` — `contracts.xml` отчёта `24e70698` (`279d9c0d…`), не изменялся |
| `CONTRACTS` | **FAIL** | `23:53:45–23:53:56Z`, `RC=1`: **281 passed, 1 failed** из 282. Группы: `test_release_health_watch` 48, `test_release_stable_health` 83 (82 passed + 1 failed), `test_release_measured_health` 38, `test_release_systemd_recheck` 18, `test_release_archive_window_readiness` 53, `test_rotation_journal` 20, `test_release_window_archives` 22; 10 mobile прошли. Падение: `tests/test_release_stable_health.py::test_cli_passes_wait_for_members` — `assert check.main() == 3`; внутри `main` (`docs/helpers/release_archive_window_readiness.py:727`) `print(json.dumps(result, sort_keys=True))` падает с `TypeError: Object of type PosixPath is not JSON serializable`: в результат CLI попал объект `Path` |
| `PRIOR_XML` | **PASS** | Прежние **272/272** сохранены и проходят; добавлено 10 случаев в `test_release_stable_health`; 9 новых прошли, 1 новый (`test_cli_passes_wait_for_members`) упал; 0 потерянных |
| `READINESS` | **SKIPPED** | не запускался: условие C (`282/282`, `contract_rc=0`, `CONTRACTS=PASS`) не выполнено; 0 запусков; `READINESS=SKIPPED` |
| `HOST_READY` | **BLOCKED** | готовность не подтверждена из-за дефекта кода; действия с systemd/гшлюзом не выполнялись; повтор ради PASS не запускался |
| `APPLY` / `HOST_SUDO` / `PRIORITY_CHANGE` / `HOST_RELOAD` | **SKIPPED** | установка, `sudo`, приоритеты, перечитывание и перезапуск не выполнялись |
| `LIVE_RUSTDESK` / `LIVE_YOUTUBE` / `DAY_SELECTIVE` | **NOT_RUN** | живые и сетевые проверки не входили в ТЗ |

## Первая ошибка и оценка

- **Первый отказ:** `tests/test_release_stable_health.py::test_cli_passes_wait_for_members`
  (`assert check.main() == 3`), `TypeError: Object of type PosixPath is not JSON serializable`
  в `docs/helpers/release_archive_window_readiness.py:727` (`main`, сериализация результата CLI).
  Это дефект кода кандидата в новом сценарии ожидания измеренных участников (`--wait-for-members`),
  а не сбой стенда и не естественная блокировка готовности.
- **Следствие:** контрактный гейт не пройден, строгий преддопуск и установка не запускались;
  рабочая версия `b5cbbdeb`/v0.2.0 и состояние ThinkCentre не изменялись. Требуется исправление
  кандидата (сериализация `Path` в результате CLI) и новый прогон; текущий PASS не подтверждён.
- **Чистота:** кроме Git, чтения входов и запуска контрактных тестов в изолированном
  окружении, действий не было; `sudo`, службы, сеть, правила, настройки и БД не затрагивались.
  Каталог `pin` сохранён до отчёта о блокировке установки.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `pin.log` / `identity.json` / `tree.json` / `heads` | `c43133ba670be785e3c14cffb402094bd7fb68fedd44b81315eaa88e4081d5bc` / `1232d57496d0fa10d75b9f966300f1137abfd7e0a7a2e5cef1e35d53207490d2` / `4f9afece3fd3d998626ff0f282bb33575e9f1631da5c9497b6ec36f264d13b0d` / `0b532d43e0fdbc74d70e1af33a1dbe91b5b52b7bdd5784601f71b6506e28285c` |
| `files` / `names` / `previous.json` / `health.json` | `348ad0a6172963b06d5d601665aeb47267700d186a3ea4f780df3f53e9499325` / `3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8` / `bf8856cfc72a96c571e2474e3d964ef26c5084d5ac32fc09f53652cdc49fe37f` / `fa7258148b29aa3b95ab2064e0c3dcb6219eb8db426949ff1bf0e0effc48020d` |
| `input/sources.sha256` / `prior.xml` | `23a8f685250cb9f520d2e0a1b22bfe2faee7c2aa4c3e0149da050ffa44aae87f` / `279d9c0dc28509e8c1a9ddfeda13a7c4180689d9400ece626c19fb2086b61fff` |
| `contracts.xml` / `contracts.log` | `d37d0374…` / `f2e0795d…` |
| `candidate.tar` / `candidate.tar.gz` / `baseline.tar.gz` | `2f0bb23f…` / `2adffdd9…` / `ae5c6b30…` |

Семь входов, `identity.json`, `tree.json`, `files`, `names`, `previous.json`, `health.json`,
`prior.xml`, `contracts.xml`/логи и `sources.sha256` сохранены локально; в публикацию не входят.
В отчёте нет адресов, имён, идентификаторов, путей, настроек, ключей, XML, логов и снимков.
Каталог `pin` удаляется после отчёта о блокировке следующего ТЗ; код, планы и старые отчёты
не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (дельта поставки 0, 38 изменений от v0.2.0, `names` 38,
`TARGET_HEADS=MATCH`), `INPUTS=PASS`, `PRIOR_XML=PASS` (272/272). `CONTRACTS=FAIL`: 281/282;
новый случай `test_cli_passes_wait_for_members` падает с `TypeError: Object of type PosixPath is
not JSON serializable` в `release_archive_window_readiness.py:727`. Поэтому `READINESS=SKIPPED`,
`HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `install_possible=false`; итог задания — **FAIL**.
Установка R2 не начиналась; рабочая версия и состояние ThinkCentre не изменены. Для продолжения
нужен исправленный кандидат и новый контрактный прогон.
