# ThinkCentre · P1 · Linux-архив с отвечающими серверами FreePool

Flash, [приёмка интерфейса](../reports/2026-12-20T1850Z_p2-freepool-reply-latency.md) на `870080b6` завершена. Соберите два Linux-архива из закреплённого кандидата и подтвердите, что временная установка использует обе обновлённые части интерфейса. Этот этап выполняется на принятом тулчейне и в одноразовой Ubuntu 24.04 VM. Для рабочего шлюза `APPLY=SKIPPED`.

| Поле | Закреплённое значение |
| --- | --- |
| ID | p1-freepool-reply-latency-release-2026-12-20-0a0d892f |
| Отчёт приёмки Qt | `2ddee460f66cc02f27880071f546414ab8189253` |
| ТЗ приёмки Qt | `802ff0600791eb9d7e83eeb85d9876b4d3a0907e` |
| Кандидат проверки архива | `0a0d892f9feab1a628d5982aa1677cfb23a038fb` |
| Принятый код Qt, родитель и предок бандла | `870080b652dd508b7a074f07496a5fb94d5dea8b` |
| Ref бандла | `refs/heads/codex/freepool-reply-latency-release-20261220` |
| Бандл | `docs/handoff/artifacts/xgw-p1-freepool-reply-latency-release.bundle` |
| SHA-256 бандла | `e5ee8edfd94f343121c8c410e11824b9a4621463869b31d6bac3dc42dd0902fb` |
| SHA-256 candidate.tar | `199923c932149225f9c659b01a48edd21fe12f16542885bad7c4361e35a9ca00` |
| Ревизия [архива v0.2.0](https://github.com/1521572-lang/xgw/releases/tag/v0.2.0) | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| SHA-256 архива v0.2.0 | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| SHA-256 catalog.py / sidebar.py | `21c6f3f9849363cd0d6bfbb5d0c42f5b942077d509024a50fcac98d13aa7f818` / `09eab1c29cb64512dec4b1da98f006f9d37f6fb055a8f8e41da12fbd416c3cec` |
| cc и glibc | GCC `13.3.0-6ubuntu2~24.04.2`, libc6/libc6-dev/libc-bin `2.39-0ubuntu8.13` |

## A. Закрепление

В тестовом клоне задайте `TASK_SHA` по новому коммиту ТЗ. Для гостя используйте [принятый образ и кеш Qt](https://github.com/1521572-lang/xgw/blob/e6354572/docs/handoff/P1-GUI-SEARCH-RETURN-FOCUS-RELEASE-THINKCENTRE-2026-12-19.md#a-закрепление-исходников). Перенесите закреплённый `unit-qt-environment.txt` вместе с входами.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
code=0a0d892f9feab1a628d5982aa1677cfb23a038fb
parent=870080b652dd508b7a074f07496a5fb94d5dea8b
release=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=2ddee460f66cc02f27880071f546414ab8189253
ref=refs/heads/codex/freepool-reply-latency-release-20261220
card=docs/handoff/P1-FREEPOOL-REPLY-LATENCY-RELEASE-THINKCENTRE-2026-12-20.md
bundle=docs/handoff/artifacts/xgw-p1-freepool-reply-latency-release.bundle
pin=$(mktemp -d /var/tmp/xgw-freepool-release.XXXXXXXX)
mkdir -- "$pin/input"
git fetch --no-tags origin "$task" "$parent" "$release"
git merge-base --is-ancestor "$report" "$task"
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' e5ee8edfd94f343121c8c410e11824b9a4621463869b31d6bac3dc42dd0902fb \
    "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
printf '%s\n' docs/helpers/release_archive_gui.py tests/test_release_archive_gui.py |
    diff - <(git diff --name-only "$parent" "$code")
printf '%s\n' vpn_ui/xgw/catalog.py vpn_ui/xgw/sidebar.py |
    diff - <(git diff --name-only "$release" "$code" -- README.md pyproject.toml \
        config.example.toml src packaging vpn_ui third_party)
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s\n' \
    '199923c932149225f9c659b01a48edd21fe12f16542885bad7c4361e35a9ca00  candidate.tar' \
    >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
printf 'PIN=PASS INPUT_DIR=%s\n' "$pin/input"
~~~

## B. Воспроизводимость и состав

Используйте [раздел B принятой проверки архива](https://github.com/1521572-lang/xgw/blob/e6354572/docs/handoff/P1-GUI-SEARCH-RETURN-FOCUS-RELEASE-THINKCENTRE-2026-12-19.md#b-две-нативные-сборки). Укажите `XGW_ACCEPTED_ARCHIVE` для локальной копии опубликованного v0.2.0 с хешем из таблицы. Для проверок байтов модулей распакуйте исходный `candidate.tar` в `$pin/candidate` и передайте обе пары «файл и SHA-256» из таблицы. В сравнении tar ожидайте ровно два изменённых члена в порядке `xgw/vpn_ui/xgw/catalog.py`, `xgw/vpn_ui/xgw/sidebar.py`, с одинаковыми метаданными. Ожидается совпадение полного набора остальных членов архива, в том числе `nfqws2` и `bundle.json`. Проверьте тулчейн до сборок. При его расхождении укажите фактические версии и доступность принятой среды.

Сохраните обе совпавшие сборки и контрольные суммы для следующей системной проверки. Передайте первую копию и её контрольную сумму в гостя на диске только для чтения вместе с исходниками.

## C. Проверка временной установки

Используйте [раздел C принятой проверки архива](https://github.com/1521572-lang/xgw/blob/e6354572/docs/handoff/P1-GUI-SEARCH-RETURN-FOCUS-RELEASE-THINKCENTRE-2026-12-19.md#c-контракты-и-qt-из-временной-установки) в одноразовой VM с `-nic none`. К существующим флагам помощника добавьте `--freepool-reply-latency`. Ожидаются TARGET 63/63, REGRESSION 16/16, BUILD_CONTRACT 33/33. Ожидаются 127 проверок из временной установки, включая `PACKED_FREEPOOL_REPLY` и `PACKED_FREEPOOL_REPLY_X11` по 1/1. В общем логе проверьте `PACKED_CATALOG_BYTES=MATCH` и `PACKED_SIDEBAR_BYTES=MATCH`, а в логах обеих новых групп — `IMPORTS=INSTALLED_PREFIX`. Сверьте инвентарь окружения и SHA-256 входов до и после. Завершите VM по разделу D принятого ТЗ.

При любом исходе опубликуйте один обезличенный `docs/reports/<UTC>_p1-freepool-reply-latency-release.md` с полными SHA ТЗ, отчёта Qt, кандидата, бандла и candidate.tar. Укажите версии, SHA-256 и размер обеих сборок, PIN, TOOLCHAIN, BUILD, ARCHIVE_DELTA, TARGET, REGRESSION, BUILD_CONTRACT, PACKED_GUI, ENVIRONMENT, SHUTDOWN и APPLY. При блокировке укажите конкретную зависимость или недоступную фазу. Следующее действие после принятия архива — системная репетиция установки и отката.
