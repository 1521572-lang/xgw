# ThinkCentre · P0 · A2/A10 · версии пакетов тестовой VM

Flash сверяет исходный образ, из которого создаются гости для приёмки XGW. В [отчёте сборщика](https://github.com/1521572-lang/xgw/blob/a588004113fd4e5cc141f5e3673d8ccb4c98a8e9/docs/reports/2026-12-12T0558Z_p2-diary-collection-schedule.md) указаны разные ядра у хоста и гостя. [Проверка хоста](https://github.com/1521572-lang/xgw/blob/9fabc3fb85c6c0e105459698827fffe9e76c7472/docs/reports/2026-12-05T210600Z_a2-a10-kernel-provenance.md) относится к HWE. Цель нового отчёта — определить, какие пакеты требуют обновления в образе гостя.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p0-a2-a10-vm-baseline-2026-12-12-5b71d98d` |
| Кандидат XGW для сопоставления | `5b71d98d8e0ed208439b7941db8ddd397063feb7` |
| Родитель и предок бандла | `6785ec084ae90d1b286f2c3f20afac69e0a01d0f` |
| Коммит ранее опубликованного бандла | `050140189115ffd387b8cd155490a43a0dd75e07` |
| Ссылка внутри бандла | `refs/heads/test/p2-diary-collection-schedule-20261212` |
| SHA-256 бандла | `ea0faa9db22b845dcf2e3a46d3a4da4d5e730be322e8eedaa3b967bbb950436c` |

## A. Закрепление на машине с клоном

`TASK_SHA` — полный SHA публикации **этой** карточки из NEXT_STEP. База и бандл используются повторно. Коммит карточки и коммит бандла различаются. Работайте в обновлённом клоне с обеими ветками. До старта VM прочитайте карточку через `git show`. В гостя передайте только команды раздела B.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
card=docs/handoff/P0-A2-A10-VM-BASELINE-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p2-diary-collection-schedule.bundle
source_sha=050140189115ffd387b8cd155490a43a0dd75e07
code=5b71d98d8e0ed208439b7941db8ddd397063feb7
parent=6785ec084ae90d1b286f2c3f20afac69e0a01d0f
ref=refs/heads/test/p2-diary-collection-schedule-20261212
test "$(git log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git log -1 --format=%H "$source_sha" -- "$artifact")" = "$source_sha"
git merge-base --is-ancestor "$source_sha" "$task"
test "$(git rev-parse "$code^")" = "$parent"
(
    bundle=$(mktemp)
    trap 'rm -f -- "$bundle"' EXIT
    git show "$source_sha:$artifact" >"$bundle"
    printf '%s  %s\n' ea0faa9db22b845dcf2e3a46d3a4da4d5e730be322e8eedaa3b967bbb950436c \
        "$bundle" | sha256sum --strict -c -
    git bundle verify "$bundle"
    test "$(git bundle list-heads "$bundle")" = "$code $ref"
)
printf 'PIN=PASS\n'
~~~

Если закрепление невозможно, укажите `PIN=BLOCKED` и причину. При несовпадении реквизитов укажите `PIN=FAIL`. В обоих случаях остановитесь и оформите отчёт.

## B. Только чтение в одноразовой VM Ubuntu 24.04 amd64

Запустите чистый экземпляр из того же шаблона без внешней сети. Зафиксируйте локальный идентификатор версии образа или SHA-256 базового файла, если он доступен. Выполните в госте от обычного пользователя. Установка, обновление индексов APT, перезагрузка, запуск XGW и тестов, доступ к рабочей БД и изменение шлюза в задание не входят.

~~~bash
set -euo pipefail
export LC_ALL=C
systemd-detect-virt --vm --quiet
. /etc/os-release
[[ "$EUID" != 0 && "$ID" == ubuntu && "$VERSION_ID" == 24.04 ]]
[[ "$(dpkg --print-architecture)" == amd64 ]]
running=$(uname -r)
printf 'GUEST=%s KERNEL=%s\n' "$VERSION_ID" "$running"
if [[ -r /proc/version_signature ]]; then cat /proc/version_signature; fi
dpkg-query -S "/boot/vmlinuz-$running" || printf 'KERNEL_OWNER=UNKNOWN\n'
for pkg in "linux-image-$running" python3.12-minimal libpython3.12-stdlib libsqlite3-0; do
    dpkg-query -W -f='${binary:Package} ${Architecture} ${Status} ${Version} ${source:Package} ${source:Version}\n' "$pkg" \
        || printf 'PACKAGE_UNKNOWN=%s\n' "$pkg"
done
dpkg-query -W -f='${binary:Package} ${Status} ${Version}\n' 'linux-image-*-generic' || true
/usr/bin/python3 -I -B -c 'import sqlite3,sys; print(sys.version.split()[0], sqlite3.sqlite_version)' \
    || printf 'RUNTIME=UNKNOWN\n'
~~~

Сопоставьте активное ядро с владельцем файла, версией сборки Ubuntu и пакетом со статусом `install ok installed`. Наличие нового образа только на диске запишите отдельно. По каждому применимому пакету используйте `dpkg --compare-versions "$version" ge "$floor"` с полной версией и соответствующим порогом. Код 0 означает `MEETS`, 1 — `BELOW`, ошибка или непроверяемый источник — `UNKNOWN`. Не сравнивайте версии как строки. Если серия другая, укажите её и `NOT_APPLICABLE` для чужого порога.

| Фаза | Область | Порог на 12 декабря 2026 года |
| --- | --- | --- |
| `KERNEL_CVE` | Noble GA 6.8 generic, исходный пакет linux или его подписанная сборка linux-signed | `6.8.0-149.149` по [CVE-2026-98432](https://ubuntu.com/security/CVE-2026-98432) |
| `KERNEL_USN` | Та же серия, независимо от предыдущего сравнения | `6.8.0-155.155` по [USN-9768-1](https://ubuntu.com/security/notices/USN-9768-1) |
| `PYTHON` | Отдельный результат для python3.12-minimal и libpython3.12-stdlib | `3.12.3-1ubuntu0.18` по [USN-9293-1](https://ubuntu.com/security/notices/USN-9293-1) |
| `SQLITE` | libsqlite3-0 | `3.45.1-1ubuntu2.12` по [USN-9259-2](https://ubuntu.com/security/notices/USN-9259-2) |

## C. Один обезличенный отчёт

Опубликуйте в `docs/reports/` ветки `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя, коммита бандла и SHA-256, UTC, образ, версии и результаты по фазам. Укажите расхождение установленного и загруженного ядра, если оно есть. Имена машин, пользователей, адреса, пути к образам, полные журналы и APT-источники оставьте локально.

Итог `PASS` требует подтверждённого образа, `PIN=PASS` и `MEETS` по всем пяти сравнениям. При любом `BELOW` укажите `REFRESH_REQUIRED` и перечень пакетов. При неполной сверке без `BELOW` укажите `BLOCKED`. Отдельно укажите, если недоступен именно шаблон предыдущего прогона. Это проверка версий пакетов. Вывод об эксплуатации уязвимости или о состоянии рабочего шлюза по ней делать нельзя.
