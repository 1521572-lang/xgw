# ThinkCentre · A2 · подготовка AArch64 sysroot и загрузчик QEMU

Один проход по заданию A2 на ThinkCentre amd64: проверено, что временный AArch64-sysroot
собирается из закреплённого пакета `libc6` и что загрузчик разрешается в обычный файл внутри
sysroot **до** запуска QEMU, после чего динамический sing-box 1.14.7 запускается через QEMU с
явным `-L <sysroot>`. Использованы те же закреплённые артефакты, что и в предыдущем проходе;
пакеты в систему не устанавливались, шлюз не менялся. `PIN=PASS`: SHA-256 бандла совпал,
`bundle verify` прошёл, `TASK_SHA` — последний коммит карточки, кандидат `46b55e5f` и родитель
`0fd1fbe4` подтверждены. **`SYSROOT_LAYOUT=PASS`** — `dpkg-deb -x` + правило
merged-/usr (`lib → usr/lib`) дают загрузчик
`…/usr/lib/aarch64-linux-gnu/ld-linux-aarch64.so.1` внутри свежего sysroot.
**`SINGBOX_ARM64=PASS`** — хеши `sing-box` и `libc6` совпали, `QEMU_SYSROOT=EXPLICIT`, версия
1.14.7, корректный и ошибочный конфиги распознаны, код 0. Первой ошибки в итоговом прогоне нет.

| Поле | Значение |
| --- | --- |
| ID | `p0-a2-arm64-qemu-sysroot-layout-2026-12-06-46b55e5f` |
| SHA ТЗ (коммит публикации карточки) | `64600c549888ebe715296a26b19f829b951070c3` |
| Кандидат | `46b55e5fee2686fcc66a6780d2b123787d8d6016` |
| Родитель | `0fd1fbe4da6cba20a7a861bceb10999e6ce4f997` |
| Коммит с бандлом | `87b6d1e3eaa40fb2c4d63c4c2d82bc706db3782a` |
| Ветка бандла | `refs/heads/test/a2-arm64-qemu-sysroot-20261206` |
| SHA-256 бандла | `eb175b4527979121e86fc851eb9e4af961085f5a570765a925e218f4f71728fa` — **совпал** |
| SHA-256 sing-box 1.14.7 Linux arm64 | `281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a` — **совпал** |
| SHA-256 libc6 2.39-0ubuntu8 arm64 | `04d7cb73e608b41713b63ef915577f7f5d75e95b1b33174e82e05687fdb6cfaf` — **совпал** |
| Архитектура хоста | amd64 (`x86_64`), Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic` |
| QEMU | `qemu-aarch64` **8.2.2** (Debian 1:8.2.2+ds-0ubuntu1.20), локальная распаковка из `qemu-user-static`, без установки в систему |
| Python / git | 3.12.3 / 2.43.0 |
| Время UTC | 2026-12-06T19:31Z — 19:35Z |
| Режим | непривилегированный; QEMU_USER, временное дерево `/tmp`, без установки пакетов |

| Фаза | Итог | Код | Основание |
| --- | --- | --- | --- |
| `PIN` | **PASS** | — | `TASK_SHA` = последний коммит карточки; бандл/кандидат/родитель; `bundle verify`; `sha256sum --strict -c` |
| `SYSROOT_LAYOUT` | **PASS** | — | `dpkg-deb -x` в свежий каталог, merged-/usr `lib → usr/lib`, `realpath -e` загрузчика внутри sysroot |
| `SINGBOX_ARM64` | **PASS** | **0** | digest `281d1ac1…` (равен ранее аттестованному), ELF64 AArch64, `QEMU_SYSROOT=EXPLICIT`, версия 1.14.7, valid/invalid конфиги, `RUNTIME=PASS` |

## Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `TASK_SHA` = последний коммит, затронувший карточку | `64600c54…` — **совпало** |
| `git merge-base --is-ancestor <TASK_SHA> FETCH_HEAD` | **PASS** |
| `git merge-base --is-ancestor <бандл> <TASK_SHA>` | **PASS** |
| SHA-256 бандла (`sha256sum --strict -c`) | **совпал** (`eb175b45…`, 514 865 байт) |
| `bundle verify` и `fetch` из бандла | **PASS**, ветка `refs/heads/test/a2-arm64-qemu-sysroot-20261206` |
| Кандидат / родитель | `46b55e5f…` / `0fd1fbe4…` — **совпали** |
| Извлечение дерева (`git archive`) | **PASS** |

Кандидат — `fix: pass arm64 QEMU sysroot explicitly to core smoke checks [skip ci]` (1 файл,
+7): `docs/helpers/arm64_core_smoke.py` — аргумент `--sysroot`, проверка существования каталога
и передача `-L <sysroot>` эмулятору; вывод `QEMU_SYSROOT=EXPLICIT`. Карточка `64600c54…`
добавляет само ТЗ и подготовку структуры sysroot (merged-/usr) до запуска QEMU.

### Оговорка по получению ветки документации

В этом окружении `git fetch` по имени `refs/heads/docs/thinkcenter-updates` стабильно
возвращает `couldn't find remote ref`, при этом `git ls-remote` этот ref видит (нестабильно);
`fetch` по SHA того же коммита работает. Поэтому вместо строки карточки
`git fetch … refs/heads/docs/thinkcenter-updates` использован эквивалентный по смыслу путь:
разрешён head ветки через `ls-remote` (с повторами), затем `git fetch … <SHA-head>`; полученный
`FETCH_HEAD` равен `64600c54…`. Все последующие проверки карточки (`merge-base --is-ancestor`,
`log -1 … -- <task>`) выполнены без изменений и прошли. Это свойство сетевого окружения/зеркала,
а не кандидата.

## `SYSROOT_LAYOUT`

| Проверка | Результат |
| --- | --- |
| Распаковка `libc6_2.39-0ubuntu8_arm64.deb` в свежий `…/arm64 sysroot` | **PASS** (`dpkg-deb -x`, без установки пакета) |
| merged-/usr | каталога `lib` в пакете нет, поэтому скрипт создаёт `lib → usr/lib` (правило карточки; в предыдущем проходе это делалось вручную) |
| `realpath -e -- …/lib/ld-linux-aarch64.so.1` | `…/arm64 sysroot/usr/lib/aarch64-linux-gnu/ld-linux-aarch64.so.1` — обычный файл **внутри** sysroot |
| Проверка `[[ -f "$loader" ]]` | **PASS** |

## `SINGBOX_ARM64`

| Проверка | Результат |
| --- | --- |
| SHA-256 `sing-box-1.14.7-linux-arm64.tar.gz` | `281d1ac1…` — **совпал** (равен ранее аттестованному) |
| SHA-256 `libc6_2.39-0ubuntu8_arm64.deb` | `04d7cb73…` — **совпал** |
| ELF | `ELF=PASS (AArch64)` |
| Режим / sysroot | `RUNTIME_MODE=QEMU_USER`, `QEMU_SYSROOT=EXPLICIT` |
| Версия | `VERSION=PASS (sing-box version 1.14.7)` |
| Конфиги | `VALID_CONFIG=PASS`, `INVALID_CONFIG=PASS` |
| Итог | `RUNTIME=PASS`, код **0** |

Хелпер запускался с исходниками кандидата (`PYTHONPATH=<дерево кандидата>/src`), поэтому
закреплённый в коде кандидата хеш `sing-box` для Linux arm64 проверялся напрямую. Окружение
очищено (`env -i`, `HOME`/`TMPDIR` во временном дереве), сеть в проверке не участвовала.

## Первая ошибка и границы

| Поле | Значение |
| --- | --- |
| Первая ошибка | **нет** в итоговом прогоне; единственная аномалия — отказ `git fetch` по имени ветки документации (см. оговорку), обойдён получением того же коммита по SHA |
| Пропуски | нет |
| Состояние шлюза | HEALTHY, перехват включён; прогон ничего не менял — хэши `/etc/xgw/config.toml` и `/etc/xgw/panel.json` до и после совпали |
| Границы | только сборка sysroot, ELF/запуск/разбор конфигурации под QEMU; пакеты в систему не устанавливались; нативные ARM64-проверки сети/производительности — отдельно; логи — в закрытом каталоге ThinkCentre; временное дерево удалено |

## Итог

Карточка `64600c54…`, кандидат `46b55e5f…` (родитель `0fd1fbe4…`, бандл `87b6d1e3…`,
bundle sha256 `eb175b45…`) закреплены, **`PIN=PASS`**. **`SYSROOT_LAYOUT=PASS`** — чистый sysroot
из закреплённого `libc6` содержит работающий загрузчик, merged-/usr-ссылка создаётся самим
скриптом до запуска QEMU. **`SINGBOX_ARM64=PASS`** — хеши `sing-box` и `libc6` совпали,
`--sysroot` передаётся QEMU как `-L` (`QEMU_SYSROOT=EXPLICIT`), версия 1.14.7 и оба конфига
проходят; хеш ядра равен ранее аттестованному. Первой ошибки нет; система и шлюз не изменялись.
