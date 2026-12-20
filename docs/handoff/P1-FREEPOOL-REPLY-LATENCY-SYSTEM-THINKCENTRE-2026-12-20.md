# ThinkCentre · P1 · Установка и откат архива FreePool в VM

Flash, [две сборки совпали, 127 проверок Qt прошли](../reports/2026-12-20T1935Z_p1-freepool-reply-latency-release.md). Проверьте переход с установленной поставки v0.2.0 на принятый архив и возврат в одноразовой Ubuntu 24.04 VM. Для базы используйте именно архив `ae5c6b30…` из [отчёта успешной установки](../reports/2026-12-19T2343Z_p1-working-gateway-b5cbbdeb-update.md). Упоминание `1914cda3` в последнем отчёте относится к базе до того обновления. Установка в рабочем окне требует отдельного решения. В этой задаче `APPLY=SKIPPED`.

| Поле | Закреплённое значение |
| --- | --- |
| ID | p1-freepool-reply-latency-system-2026-12-20-40531735 |
| Отчёт приёмки архива | `9625ed31d6a4b9a08c1908adb22d47ca716e9bcb` |
| ТЗ приёмки архива | `cf09508c3622690c1f66d08f5328f7fa1b3e7c02` |
| Кандидат со стендом | `40531735ac6269e694b0eb2d57f9882828d269a2` |
| Родитель, кандидат архива | `0a0d892f9feab1a628d5982aa1677cfb23a038fb` |
| Ref бандла | `refs/heads/codex/freepool-reply-latency-system-20261220` |
| Бандл | `docs/handoff/artifacts/xgw-p1-freepool-reply-latency-system.bundle` |
| SHA-256 бандла | `5af20519b4c4b7071edccf1b764e4338fabb5304f105103c723c3b54ca80f054` |
| SHA-256 candidate.tar | `46ca1ef1f4529b544af2716cc7e23046248dcc43ea60f7e053363cddbf58eb08` |
| SHA-256 архива обновления, размер | `eca15d155edeb2b6d3f072a1240dab827398b3cd4887f12e2ddd05209d1680cd`, 2 211 584 байта |
| [Базовый архив v0.2.0](https://github.com/1521572-lang/xgw/releases/tag/v0.2.0), SHA-256 и размер | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, 2 210 773 байта |
| База по последнему отчёту установки | `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1`, отпечаток Qt `567839ff1b755248` |
| Xray 26.11.9, SHA-256 исполняемого файла | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| sing-box 1.14.9, SHA-256 исполняемого файла | `82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f` |

## A. Закрепление

В тестовом клоне задайте `TASK_SHA` по опубликованному коммиту ТЗ. Передайте кандидат, оба архива и два ранее проверенных бинарника ядер на отдельном диске только для чтения. Назовите архивы на диске `baseline.tar.gz` и `upgrade.tar.gz`, бинарники — `xray` и `sing-box`. Храните эти файлы и контрольные суммы в каталоге входов стенда.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
code=40531735ac6269e694b0eb2d57f9882828d269a2
parent=0a0d892f9feab1a628d5982aa1677cfb23a038fb
report=9625ed31d6a4b9a08c1908adb22d47ca716e9bcb
ref=refs/heads/codex/freepool-reply-latency-system-20261220
card=docs/handoff/P1-FREEPOOL-REPLY-LATENCY-SYSTEM-THINKCENTRE-2026-12-20.md
bundle=docs/handoff/artifacts/xgw-p1-freepool-reply-latency-system.bundle
pin=$(mktemp -d /var/tmp/xgw-freepool-system.XXXXXXXX)
mkdir -- "$pin/input"
git fetch --no-tags origin "$task" "$parent"
git merge-base --is-ancestor "$report" "$task"
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 5af20519b4c4b7071edccf1b764e4338fabb5304f105103c723c3b54ca80f054 \
    "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git diff --name-only "$parent" "$code")" = tests/stand/test_machine.py
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
cat >"$pin/input/sources.sha256" <<'SUMS'
46ca1ef1f4529b544af2716cc7e23046248dcc43ea60f7e053363cddbf58eb08  candidate.tar
ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236  baseline.tar.gz
eca15d155edeb2b6d3f072a1240dab827398b3cd4887f12e2ddd05209d1680cd  upgrade.tar.gz
e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d  xray
82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f  sing-box
SUMS
printf 'INPUT_DIR=%s\n' "$pin/input"
~~~

После копирования четырёх файлов выполните в `$pin/input` команду `sha256sum --strict -c sources.sha256`. Только совпадение всех пяти контрольных сумм и успешное закрепление бандла дают `PIN=PASS`.

## B. Системная репетиция

Подготовьте принятую копию Noble VM по [разделу C прежней системной проверки](https://github.com/1521572-lang/xgw/blob/29d81ddf/docs/handoff/P1-GUI-SEARCH-RETURN-FOCUS-SYSTEM-THINKCENTRE-2026-12-19.md#c-прогон-стенда-внутри-одноразовой-vm). Используйте отдельный диск `ro`, `-nic none`, тот же набор пакетов и штатную очистку. Проверьте `sources.sha256` до и после. Распакуйте `candidate.tar` в `$work/candidate`, базовый архив в `$work/baseline`, бинарники скопируйте в гостевые каталоги `$work/xray/xray` и `$work/sing-box/sing-box`. Перед запуском стенда задайте `XGW_TEST_PREVIOUS_SOURCE=$work/baseline/xgw` и `XGW_TEST_RELEASE_ARCHIVE=$XGW_INPUT_DIR/upgrade.tar.gz` вместо старых значений. В аргументах `/usr/bin/env` добавьте `XGW_TEST_ALLOW_NEWER_CORES=1` и `XGW_TEST_RELEASE_GUI_CATALOG=1`. Остальные флаги стенда из раздела C сохраните.

Ожидается `SYSTEM=PASS` с фазами FRESH, PREVIOUS, UPGRADE, RESTORE и LOCAL_RESTORE. На каждой должны быть 636 совпавших файлов, валидный Zapret2 1.0.9, `DB=OK` и ожидаемые байты обоих Qt-модулей. Для PREVIOUS, RESTORE и LOCAL_RESTORE ожидается отпечаток `567839ff1b755248`; для FRESH и UPGRADE — одинаковый новый отпечаток. Проверьте шесть отказов неполного архива, включая `RELEASE_INCOMPLETE_GUI_CATALOG_REJECTED`, с прежним PID, файлами и юнитами при отказе. Сверьте HTTP, LAN через sing-box, конфиги, удаление и возврат локальных юнитов после перезагрузки. Предыдущий файловый помощник с фикстурой старого Zapret2 из раздела D заменяет здесь системная сверка архива и базы на всех фазах. Завершите гостя по разделу E и подтвердите очистку.

## C. Готовность рабочего шлюза и отчёт

Flash, после завершения VM выполните только свежую сверку готовности по [штатному помощнику](https://github.com/1521572-lang/xgw/blob/29d81ddf/docs/handoff/P1-GUI-SEARCH-RETURN-FOCUS-SYSTEM-THINKCENTRE-2026-12-19.md#f-свежая-сверка-готовности-рабочего-шлюза). Передайте распакованный архив v0.2.0 как базу и новый архив как кандидат. Ожидается `BASELINE` 636/636, десять совпадающих установленных юнитов, свежий `HEALTHY` и подтверждённая активная генерация. Если текущее дерево отличается от базы или снимок нездоров, опубликуйте точный блокировщик и отдельно укажите итог гостевой репетиции. Рабочий шлюз остаётся в режиме проверки только для чтения.

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-freepool-reply-latency-system.md` для любого исхода. Укажите полные SHA ТЗ, отчёта, кандидата, бандла, candidate.tar и двух архивов, фактическое окружение, PIN, SYSTEM, FILES, REJECTED, CLI, GUI, WEB, LAN, DB, ROLLBACK, CLEANUP, SHUTDOWN, HOST_READY и APPLY. В публичный отчёт включайте контрольные значения публичных архивов и агрегаты состояния. Файлы конфигурации, логи и приватные данные рабочего шлюза храните локально.
