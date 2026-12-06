# ThinkCentre · R-26 · локаль и формат событий сетевых мониторов

Один непривилегированный проход по заданию R-26 на ThinkCentre с Ubuntu 24.04 LTS: проверены
читатели `ip`, `nft` и `busctl`. Первая фаза — на фикстурах, вторая — нативные команды в
отдельных пространствах имён. `PIN=PASS`: SHA-256 бандла совпал, `bundle verify` прошёл,
кандидат `69a32be1`, родитель `d7ad21e4` (принятый R-25) и известный предок `ef0ef9da`
подтверждены. **`CONTRACTS=PASS`** — все три монитора запускаются с `LC_ALL=C.UTF-8`,
`LANGUAGE=C` и чтением UTF-8, локаль родительского процесса сохраняется; проверка событий
сети, правил и сна проходит; сигнал с некорректным полем `payload` отвергается; **160 passed,
0 skipped**. **`NATIVE=BLOCKED`** — утилиты есть (`ip` 6.1.0/libbpf 1.3.0, `nft` 1.0.9,
`busctl` systemd 255), но непривилегированные user+net-пространства имён на хосте запрещены:
`unshare --user --map-root-user --net` → `write failed /proc/self/uid_map: Operation not
permitted`. Формат `busctl` проверен на фикстуре в `CONTRACTS`. Первой ошибки нет.

| Поле | Значение |
| --- | --- |
| ID | `p2-r26-monitor-locale-2026-12-06-69a32be1` |
| SHA ТЗ (коммит публикации карточки) | `3f388b673253496e9c30ab00ce1f65cbd6028558` |
| Кандидат | `69a32be1c740d70603d966fcb85cebf7ebebc275` |
| Родитель · принятый R-25 | `d7ad21e47a20dea9b8b02bb41d64b854105dd0fb` |
| Известный предок бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ветка бандла | `refs/heads/feat/r26-monitor-locale-20261206` |
| SHA-256 бандла | `728d12d498487349c747c97432a97cd587310f77f20d3f24339b81938da07421` — **совпал** |
| ОС / архитектура | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро `7.0.0-44-generic` |
| Python | 3.12.3 (venv, pytest 9.1.1) |
| Утилиты | `ip` iproute2-6.1.0 (libbpf 1.3.0), `nft` 1.0.9, `busctl` systemd 255 (255.4-1ubuntu8.19) |
| Время UTC | 2026-12-06T16:59Z — 17:08Z |
| Режим | непривилегированный; `umask 077`, изолированное `env -i`, фикстуры |

| Фаза | Итог | Код | Тесты | Длительность / бюджет |
| --- | --- | --- | --- | --- |
| `PIN` | **PASS** | — | — | — |
| `CONTRACTS` | **PASS** | **0** | **160 passed, 0 skipped** (1 deselected по карточке) | **39.3 с** / 240 с |
| `NATIVE` | **BLOCKED** | — | изолированные user+net-пространства запрещены на хосте | — |

## Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `TASK_SHA` = коммит публикации карточки | `3f388b67…` |
| `git merge-base --is-ancestor <task> FETCH_HEAD` | **PASS** |
| SHA-256 бандла (`sha256sum --strict -c`) | **совпал** (`728d12d4…`) |
| `bundle verify` и `fetch` из бандла | **PASS** (содержит `refs/heads/feat/r26-monitor-locale-20261206`) |
| Кандидат / родитель | `69a32be1…` / `d7ad21e4…` — **совпали** |
| Извлечение дерева (`git archive`) | **PASS** |

Кандидат — `fix: stabilize event monitor locale and decoding [skip ci]` (2 файла, +43/−9):
`src/xgw/watch/events.py` (дочерние мониторы получают `env` с `LC_ALL=C.UTF-8`,
`LANGUAGE=C`, `encoding="utf-8"`, `errors="replace"`; `parse_sleep` не падает на не-объектном
`payload`), `tests/test_events.py` (+45/−9).

## `CONTRACTS`

| Проверка | Результат |
| --- | --- |
| Локаль дочерних мониторов | `env["LC_ALL"] == "C.UTF-8"`, `env["LANGUAGE"] == "C"` для всех трёх источников (`ip`, `busctl`, `nft`) |
| Чтение | `encoding="utf-8"`, `errors="replace"` |
| Локаль родительского процесса | сохранена: при `LC_ALL=ru_RU.UTF-8`/`LANGUAGE=ru` в тесте `os.environ` не меняется |
| События сети | `Deleted default via … dev wan0` будит `net`; `lo … state DOWN` — не повод |
| События правил | `add table ip xgw`, `delete chain ip xgw output` → `rules` |
| События сна | `busctl` `PrepareForSleep` (true) → `sleep`, засыпание (false) — не повод |
| Итог пробуждений | ровно `["net", "rules", "sleep"]`, повторов нет |
| Некорректный `payload` | `payload:[false]` (не объект) → `parse_sleep` возвращает `None`, не падает |
| Счётчики фазы | **160 passed, 0 skipped** (event 46, net 114), 39.3 с |

## `NATIVE`

| Проверка | Результат |
| --- | --- |
| `ip -Version` | `ip utility, iproute2-6.1.0, libbpf 1.3.0` |
| `nft --version` | `nftables v1.0.9 (Old Doc Yak #3)` |
| `busctl --version` | `systemd 255 (255.4-1ubuntu8.19)` |
| Наличие `unshare`, `nsenter`, `ip`, `nft` | все есть |
| Изолированное user+net-пространство | **BLOCKED**: `unshare --user --map-root-user --net -- true` → `write failed /proc/self/uid_map: Operation not permitted` |
| Формат `busctl` | проверен на фикстуре в `CONTRACTS` |

`NATIVE=BLOCKED` с указанной причиной — как допускает карточка («если создание изолированных
пространств запрещено или нужная утилита отсутствует, укажите `BLOCKED` с причиной»).
Непривилегированные user namespaces на этом хосте закрыты (подтверждено и в предыдущих
заданиях).

## Первая ошибка и границы

| Поле | Значение |
| --- | --- |
| Первая ошибка | **нет** — контракты завершились с кодом 0 |
| Пропуски | **0** в `CONTRACTS` (1 тест снят `--deselect` по карточке — нативная проверка) |
| `NATIVE` | **BLOCKED** — запрет непривилегированных user+net-пространств (`/proc/self/uid_map: Operation not permitted`); утилиты и версии зафиксированы |
| Состояние шлюза | HEALTHY, перехват включён; прогон ничего не менял — хэши `/etc/xgw/config.toml` и `/etc/xgw/panel.json` до и после совпали |
| Границы | фикстуры и временные файлы; MAC-адреса и числовые ID в примерах не публикуются; JUnit — в закрытом каталоге ThinkCentre; временное дерево удалено |

## Итог

Карточка `3f388b67…`, кандидат `69a32be1…` (родитель `d7ad21e4…`, отчёт R-25 `fbbac980…`,
предок `ef0ef9da…`, бандл `728d12d4…`) закреплены, **`PIN=PASS`**. **`CONTRACTS=PASS`** — все
три монитора запускаются с `LC_ALL=C.UTF-8`, `LANGUAGE=C` и UTF-8-чтением, локаль родителя
сохраняется; события сети, правил и сна разбираются верно, некорректный `payload` отвергается;
160 passed, 0 skipped. **`NATIVE=BLOCKED`** — утилиты есть, но непривилегированные
user+net-пространства на хосте запрещены (`/proc/self/uid_map: Operation not permitted`);
формат `busctl` проверен на фикстуре. Первой ошибки нет; настройки и службы шлюза не изменялись.
