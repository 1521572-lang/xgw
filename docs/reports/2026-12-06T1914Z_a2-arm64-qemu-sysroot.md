# ThinkCentre · A2 · AArch64 sysroot для QEMU

Один проход по заданию A2 на ThinkCentre amd64: проверен явный аргумент `--sysroot` — helper
передаёт QEMU параметр `-L`. Использованы те же закреплённые артефакты, что и в предыдущем
прогоне: Xray 26.11.9 и sing-box 1.14.7 для Linux arm64, а также `libc6 2.39-0ubuntu8` arm64.
Установка пакетов и изменения шлюза не выполнялись. `PIN=PASS`: SHA-256 бандла совпал,
`bundle verify` прошёл, `TASK_SHA` — последний коммит карточки; кандидат `46b55e5f` и родитель
`0fd1fbe4` подтверждены. **`XRAY_ARM64=PASS`** — Xray стартует напрямую через QEMU, версия
26.11.9, корректный и ошибочный конфиги распознаны. **`BAD_SYSROOT=PASS`** — несуществующая
директория отклоняется до запуска ядра с диагностикой `--sysroot must identify an existing
directory`. **`SINGBOX_ARM64=PASS`** — хеш sysroot (пакета `libc6`) совпал, sing-box с
`--sysroot` в очищенном окружении выдаёт `QEMU_SYSROOT=EXPLICIT` и проходит проверки версии и
обоих конфигов; хеш ядра совпадает с ранее аттестованным. Первой ошибки нет.

| Поле | Значение |
| --- | --- |
| ID | `p0-a2-arm64-qemu-sysroot-2026-12-06-46b55e5f` |
| SHA ТЗ (коммит публикации карточки) | `87b6d1e3eaa40fb2c4d63c4c2d82bc706db3782a` |
| Кандидат | `46b55e5fee2686fcc66a6780d2b123787d8d6016` |
| Родитель | `0fd1fbe4da6cba20a7a861bceb10999e6ce4f997` |
| Известный предок бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ветка бандла | `refs/heads/test/a2-arm64-qemu-sysroot-20261206` |
| SHA-256 бандла | `eb175b4527979121e86fc851eb9e4af961085f5a570765a925e218f4f71728fa` — **совпал** |
| Архитектура хоста | amd64 (`x86_64`), Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic` |
| QEMU | `qemu-aarch64` **8.2.2** (Debian 1:8.2.2+ds-0ubuntu1.20), локально распакован из `qemu-user-static` (deb sha256 `e94a0792…`), без установки в систему |
| Python | 3.12.3 |
| Время UTC | 2026-12-06T19:06Z — 19:14Z |
| Режим | непривилегированный; QEMU_USER, временное дерево, без установки пакетов |

| Фаза | Итог | Код | Основание |
| --- | --- | --- | --- |
| `PIN` | **PASS** | — | бандл/кандидат/родитель, `bundle verify` |
| `XRAY_ARM64` | **PASS** | **0** | digest, ELF64 AArch64, QEMU_USER, версия 26.11.9, valid/invalid конфиги, `RUNTIME=PASS` |
| `BAD_SYSROOT` | **PASS** | 1 (ожидаемо) | отказ до запуска: `--sysroot must identify an existing directory` |
| `SINGBOX_ARM64` | **PASS** | **0** | digest `281d1ac1…` (совпал и ранее аттестован), `QEMU_SYSROOT=EXPLICIT`, версия 1.14.7, valid/invalid конфиги, `RUNTIME=PASS` |

## Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `TASK_SHA` = последний коммит, затронувший карточку | `87b6d1e3…` — **совпало** |
| `git merge-base --is-ancestor <task> FETCH_HEAD` | **PASS** |
| SHA-256 бандла (`sha256sum --strict -c`) | **совпал** (`eb175b45…`) |
| `bundle verify` и `fetch` из бандла | **PASS** (`refs/heads/test/a2-arm64-qemu-sysroot-20261206`) |
| Кандидат / родитель | `46b55e5f…` / `0fd1fbe4…` — **совпали** |
| Извлечение дерева (`git archive`) | **PASS** |

Кандидат — `fix: pass arm64 QEMU sysroot explicitly to core smoke checks [skip ci]` (1 файл,
+7): `docs/helpers/arm64_core_smoke.py` — аргумент `--sysroot`, проверка существования каталога
и передача `-L <sysroot>` эмулятору; вывод `QEMU_SYSROOT=EXPLICIT`.

## `XRAY_ARM64`

| Проверка | Результат |
| --- | --- |
| SHA-256 `Xray-linux-arm64-v8a.zip` | `64ed6858982a7f5eb85d88b811089063bd4f17561f4c8f44e0f1dc8e6f6430be` — **совпал** |
| ELF | `ELF=PASS (AArch64)` |
| Режим / версия | `RUNTIME_MODE=QEMU_USER`, `VERSION=PASS (Xray 26.11.9 … go1.27.3 linux/arm64)` |
| Конфиги | `VALID_CONFIG=PASS`, `INVALID_CONFIG=PASS`, `RUNTIME=PASS` |
| Код | `XRAY_ARM64_EXIT=0` |

## `BAD_SYSROOT`

| Проверка | Результат |
| --- | --- |
| Несуществующий каталог (`--sysroot .../nonexistent`) | отклонён **до запуска ядра**: `SMOKE=FAIL: --sysroot must identify an existing directory`, код 1 |
| Итог | **`BAD_SYSROOT=PASS`** |

## `SINGBOX_ARM64`

| Проверка | Результат |
| --- | --- |
| SHA-256 `sing-box-1.14.7-linux-arm64.tar.gz` | `281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a` — **совпал** (равен ранее аттестованному) |
| SHA-256 `libc6_2.39-0ubuntu8_arm64.deb` | `04d7cb73e608b41713b63ef915577f7f5d75e95b1b33174e82e05687fdb6cfaf` — **совпал** |
| ELF | `ELF=PASS (AArch64)` |
| Явный sysroot | `QEMU_SYSROOT=EXPLICIT`, `RUNTIME_MODE=QEMU_USER` |
| Версия / конфиги | `VERSION=PASS (sing-box version 1.14.7)`, `VALID_CONFIG=PASS`, `INVALID_CONFIG=PASS` |
| Итог | `RUNTIME=PASS`, `SINGBOX_ARM64_EXIT=0` |

### Отклонение в подготовке sysroot

`dpkg-deb -x libc6_..._arm64.deb` не создаёт merged-/usr симлинк `/lib → usr/lib` (на реальной
arm64-системе его даёт `base-files`), поэтому первый запуск дал
`qemu-aarch64-static: Could not open '/lib/ld-linux-aarch64.so.1'`. Каталог sysroot
предварительно создан с этим симлинком — после чего QEMU штатно находит загрузчик и все
проверки проходят. Это единственная подготовительная правка; пакет `libc6` распакован из
закреплённого deb, система не менялась.

## Первая ошибка и границы

| Поле | Значение |
| --- | --- |
| Первая ошибка | **нет** в итоговом прогоне; первичный запуск sing-box без merged-/usr симлинка отклонён (`/lib/ld-linux-aarch64.so.1` не найден) и повторён с симлинком (см. выше) |
| Пропуски | нет |
| Состояние шлюза | HEALTHY, перехват включён; прогон ничего не менял — хэши `/etc/xgw/config.toml` и `/etc/xgw/panel.json` до и после совпали |
| Границы | только ELF/запуск/разбор конфигурации под QEMU; пакеты в систему не устанавливались; нативные ARM64-проверки сети/производительности — отдельно; логи — в закрытом каталоге ThinkCentre; временное дерево удалено |

## Итог

Карточка `87b6d1e3…`, кандидат `46b55e5f…` (родитель `0fd1fbe4…`, предок `ef0ef9da…`, бандл
`eb175b45…`) закреплены, **`PIN=PASS`**. **`XRAY_ARM64=PASS`** — Xray 26.11.9 запускается
напрямую через QEMU, версия и оба конфига проверены. **`BAD_SYSROOT=PASS`** — несуществующий
каталог отклоняется до запуска с понятной диагностикой. **`SINGBOX_ARM64=PASS`** — хеши
`sing-box` и `libc6` совпали, `--sysroot` передаётся QEMU как `-L`
(`QEMU_SYSROOT=EXPLICIT`), версия 1.14.7 и оба конфига проходят; хеш ядра совпадает с ранее
аттестованным. Первой ошибки нет; система и шлюз не изменялись.
