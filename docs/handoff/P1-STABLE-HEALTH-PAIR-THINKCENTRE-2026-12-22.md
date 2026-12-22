# ThinkCentre · P1 · Повтор PAIR для устойчивости HEALTHY

Flash, по [отчёту `7f940298`](https://github.com/1521572-lang/xgw/blob/7f940298024c61b862b36653972c094196127095/docs/reports/p1-stable-health-2026-12-22-86f35609.md) 169/169 проверок пройдены. В [предыдущем ТЗ](https://github.com/1521572-lang/xgw/blob/0f53b9d8dc614d6a356a6802e7c5f9e5b2b36bb8/docs/handoff/P1-STABLE-HEALTH-THINKCENTRE-2026-12-22.md#L235) разработчик пропустил `pending_restart` в искусственном снимке. Первый вызов остановился до сравнения, шесть серий не состоялись. Сохраните тот FAIL и его журналы. Выполните только PAIR с исправленным шаблоном, обязательной сверкой версий, изоляцией, очисткой и выключением. Шесть ранее принятых групп не повторять.

В [общей проверке](https://github.com/1521572-lang/xgw/blob/86f356091e893f76cfcd255be22286f68cf5737d/docs/helpers/install_code_runtime.py#L183-L195) отсутствующее поле даёт `None`. Условие `pending_restart is not True` при этом выполняется. Две одновременные причины из текста первого отчёта пока не подтверждены. В этот раз запишите фактические ответы обеих версий для отсутствующего поля, `true` и `false`. Проверка перенесена в `tests/release_stable_health_pair.py`, который использует принятый шаблон `snapshot` из `tests/test_release_stable_health.py`. Тест вызывается явно только с закреплёнными архивами.

На хосте разрешены работа с тестовым клоном, дисками и VM, сверка контрольных сумм и публикация одного обезличенного отчёта. Без sudo, изменения приоритета или класса планирования QEMU. Не обращаться к рабочему XGW, панели, настройкам, трафику, журналам и systemd хоста. Все тесты запускает Flash от обычного пользователя в одноразовой Ubuntu 24.04 VM без сети. Сборку, переустановку, перезапуск, слияние и выпуск не выполнять. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Успешная регрессия не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-stable-health-pair-2026-12-22-d125812f` |
| Предыдущий отчёт и ТЗ | `7f940298024c61b862b36653972c094196127095` и `0f53b9d8dc614d6a356a6802e7c5f9e5b2b36bb8` |
| Кандидат и родитель | `d125812f5eb152d766bef93c77b419a6deaaf77f` и `86f356091e893f76cfcd255be22286f68cf5737d` |
| Ветка бандла | `refs/heads/codex/stable-health-pair-20261222` |
| Бандл | `docs/handoff/artifacts/xgw-p1-stable-health-pair.bundle` |
| SHA-256 бандла | `fa904f96cacbc94695f22dc9aed6f431fdb9ef1d80a8fcd29e0ee4955d2b5a0d` |
| SHA-256 candidate.tar | `5a35fe00476fde753bf097f814192c42c08c11853a41b2cfc22744210606c543` |
| SHA-256 parent.tar | `bd8fadb93a6436b59da8c1b6484ef3095fb7483a8644afe6f707673a360b5b7a` |
| Исходная версия одиночной проверки и SHA-256 reference.tar | `691459650408bd38a73d48d6402095c2e33a8aa9` и `dcaf5134ae824724560fb4cbc6b18a604f624d958622c18fd8e2aa5eccd939e5` |
| Источник обновления и отчёт репетиции | `2c511d828a6972327407b59480b124e3420a3794` и [`3d82b624c58a83b994be010b698f3876e45f0f11`](https://github.com/1521572-lang/xgw/blob/3d82b624c58a83b994be010b698f3876e45f0f11/docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md) |
| main и integration/proton-ui-20261211 | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| SHA-256 обновления, 2 214 124 байта | `efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03` |
| SHA-256 отката, 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| SHA-256 qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 кеша Qt | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` |
| SHA-256 записи кеша и инвентаря | `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` и `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |

## A. Закрепление на хосте

До регистрации рецептуры и подписанной карточки запуск ручной. В полном тестовом клоне задайте `TASK_SHA` коммита публикации ТЗ и бандла из NEXT_STEP, абсолютные `XGW_NOBLE_IMAGE`, `XGW_QT_CACHE`, `XGW_BASELINE_ARCHIVE` (v0.2.0) и `XGW_UPGRADE_ARCHIVE` (выборочная маршрутизация R2). Если архивов нет, завершите PIN и TREE по доступным материалам, отметьте PAIR=BLOCKED и не запускайте пустую VM. При несовпадении сумм сохраните первый отказ и остановите зависимые фазы. Не пересобирайте входы.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "${XGW_NOBLE_IMAGE:?}" = /* ]]
test "$(git rev-parse --is-shallow-repository)" = false
code=d125812f5eb152d766bef93c77b419a6deaaf77f
parent=86f356091e893f76cfcd255be22286f68cf5737d
accepted=2c511d828a6972327407b59480b124e3420a3794
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=7f940298024c61b862b36653972c094196127095
ref=refs/heads/codex/stable-health-pair-20261222
card=docs/handoff/P1-STABLE-HEALTH-PAIR-THINKCENTRE-2026-12-22.md
bundle=docs/handoff/artifacts/xgw-p1-stable-health-pair.bundle
pin=$(mktemp -d /var/tmp/xgw-stable-pair.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^")" = 91163dda0afdddc4db4610c23912d05e3226363f
test "$(git rev-parse "$report^^")" = 0f53b9d8dc614d6a356a6802e7c5f9e5b2b36bb8
pair=docs/reports/p1-stable-health-2026-12-22-86f35609
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" | sha256sum | grep -Fx 'cf917e477d0417961e787578b20f98fd49bc9fae54b12d32d5e93bcfcb93b863  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '4833cb4c5dc2fd9f12020a347a624633ce2e43635a28ab998601432e8c75dac5  -'
git show 0f53b9d8dc614d6a356a6802e7c5f9e5b2b36bb8:docs/handoff/P1-STABLE-HEALTH-THINKCENTRE-2026-12-22.md | sha256sum | grep -Fx '36eedcda2a37cb9dd88f9d446e0c1968cfbaf627eb0f2953ee2776691e417a6e  -'
git show 0f53b9d8dc614d6a356a6802e7c5f9e5b2b36bb8:docs/handoff/artifacts/xgw-p1-stable-health.bundle | sha256sum | grep -Fx 'b9723bb25178835852da5712de838fcee6ced9699ed00c282597536245c7a4a5  -'
git merge-base --is-ancestor 3d82b624c58a83b994be010b698f3876e45f0f11 "$report"
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md | sha256sum | grep -Fx '0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c  -'
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.json | sha256sum | grep -Fx '0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' fa904f96cacbc94695f22dc9aed6f431fdb9ef1d80a8fcd29e0ee4955d2b5a0d "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
printf '%s\n' tests/release_stable_health_pair.py | diff - "$pin/changed"
reference=691459650408bd38a73d48d6402095c2e33a8aa9
test "$(git rev-parse "$parent^")" = "$reference"
git diff --exit-code "$parent" "$code" -- docs/helpers tests/test_release_stable_health.py
git diff --exit-code "$reference" "$code" -- docs/helpers/install_code_runtime.py
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'bd8fadb93a6436b59da8c1b6484ef3095fb7483a8644afe6f707673a360b5b7a  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/input/reference.tar" "$reference"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 5a35fe00476fde753bf097f814192c42c08c11853a41b2cfc22744210606c543 candidate.tar >"$pin/input/sources.sha256"
printf '%s  %s\n' dcaf5134ae824724560fb4cbc6b18a604f624d958622c18fd8e2aa5eccd939e5 reference.tar >>"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
git -c http.version=HTTP/1.1 ls-remote --heads origin refs/heads/main refs/heads/integration/proton-ui-20261211 \
    | tee "$pin/target-heads.txt"
tar -xOf "$pin/input/candidate.tar" docs/helpers/release_integration_preflight.py >"$pin/tree.py"
tree_rc=0
/usr/bin/python3 -I -B "$pin/tree.py" --repo "$(git rev-parse --show-toplevel)" \
    --accepted "$accepted" --candidate "$code" --target "$target" \
    >"$pin/TREE.json" || tree_rc=$?
printf 'PIN=PASS TREE_RC=%s\n' "$tree_rc"
tar -xOf "$pin/input/candidate.tar" docs/helpers/noble_vm_shutdown.py >"$pin/shutdown.py"
printf '%s  %s\n' c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8 "$pin/shutdown.py" | sha256sum --strict -c -
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$pin/accepted-image.sha256"
sha256sum --strict -c "$pin/accepted-image.sha256"
[[ "${XGW_QT_CACHE:?}" = /* ]]
printf '%s  %s\n' \
    5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb unit-qt-base.qcow2 \
    dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 unit-qt-base.json \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt \
    >"$pin/cache.sha256"
(cd "$XGW_QT_CACHE" && sha256sum --strict -c "$pin/cache.sha256")
install -m 0400 -- "$XGW_QT_CACHE/unit-qt-environment.txt" "$pin/input/unit-qt-environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt >>"$pin/input/sources.sha256"
if [[ -n "${XGW_BASELINE_ARCHIVE:-}" && -n "${XGW_UPGRADE_ARCHIVE:-}" ]]; then
    [[ "$XGW_BASELINE_ARCHIVE" = /* && "$XGW_UPGRADE_ARCHIVE" = /* ]]
    install -m 0400 -- "$XGW_BASELINE_ARCHIVE" "$pin/input/baseline.tar.gz"
    install -m 0400 -- "$XGW_UPGRADE_ARCHIVE" "$pin/input/upgrade.tar.gz"
    printf '%s  %s\n' ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 baseline.tar.gz \
        efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03 upgrade.tar.gz >>"$pin/input/sources.sha256"
else
    printf 'PAIR=BLOCKED\n'
    exit 77
fi
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
mkdir "$pin/tools"
tar -xf "$pin/input/candidate.tar" -C "$pin/tools" \
    docs/helpers/noble_vm_shutdown.py docs/helpers/noble_image_cache.py docs/helpers/noble_qt_image.py
(cd "$pin/tools" && env -i PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=. \
    /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
    --cache "$XGW_QT_CACHE" --work "$pin/guest" \
    --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    --image-sha256 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb \
    --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89)
test -f "$pin/guest/trial.qcow2"
~~~

По `TREE.json` ожидаются `ok=true`, 710/710 входов и пустые added/removed/changed относительно `2c511d82`. История 0/6 от принятого архива и 0/31 от `30bff0ad`. При изменении голов отметьте `TARGET_HEADS=CHANGED` и продолжите на закреплённых SHA. До создания диска сверьте `sources.sha256`, наличие `shutdown.py` и контрольные суммы из каталога кеша. Сохраните первый результат каждого этапа.

## B. Изолированная VM и проверки на фикстурах

Запустите `$pin/guest/trial.qcow2` с `-nic none` и последовательным журналом с загрузки. Диск входов `$pin/input` подключите с `readonly=on` и смонтируйте `ro,noatime`. Задайте внутри VM `XGW_INPUT_DIR` на этом диске и `TEST_PY` из принятого окружения Python 3.12. Используйте один Bash для команд гостя. Не прерывайте активный прогон по интервалу опроса отчётов. Для извлечения команд из карточки сохраняйте блоки целиком, включая импорты и маркеры heredoc.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" = 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
boot_id=$(cat /proc/sys/kernel/random/boot_id)
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf '%s  %s\n' 5a35fe00476fde753bf097f814192c42c08c11853a41b2cfc22744210606c543 "$XGW_INPUT_DIR/candidate.tar" \
    dcaf5134ae824724560fb4cbc6b18a604f624d958622c18fd8e2aa5eccd939e5 "$XGW_INPUT_DIR/reference.tar" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-health-pair.XXXXXXXX)
mkdir -m 700 -- "$work/reference"
tar -xf "$XGW_INPUT_DIR/reference.tar" -C "$work/reference"
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
sha256sum --strict -c - <<'FILES'
f186246210df01fba79c6c12b30d54cb03553faab1be8f1697710d84552ad1c0  tests/release_stable_health_pair.py
60dfca9047499c56580711e3ea9c6c6815497c553a1d53f21cb5eea901f6919f  docs/helpers/release_archive_window_readiness.py
6827a9f0f35e91d9030286de88fc0cf3682f597684bd5b8ad284d37a1b6a49aa  tests/test_release_stable_health.py
c0f7b455a647ddaf3cbc3c7fe9d8f2552ef92764ee94a898d35dbbe41fd9bef2  docs/helpers/install_code_runtime.py
FILES
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
~~~

## C. PAIR на временной копии установки

Родитель `86f35609` содержит принятую реализацию одиночной проверки и новую опцию устойчивости. В кандидате изменена только тестовая обвязка. Сравнение одиночного режима сохраняет исходную точку отсчёта `69145965`. Данные и часы серий искусственные, обращения к systemd подменены. Используйте тот же Bash в госте. При ошибке одного сценария сохраните его первый результат и дайте завершиться остальным. Запускать по очереди, без `-x` и повторов.

~~~bash
set -euo pipefail
pair_rc=0
env -i HOME="$work/home" TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" \
    XGW_ROOT="$work/root-PAIR" XGW_REFERENCE="$work/reference" XGW_INPUT_DIR="$XGW_INPUT_DIR" \
    PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 10s 10m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    -v -s --tb=short --junitxml="$work/PAIR.xml" tests/release_stable_health_pair.py \
    >"$work/PAIR.log" 2>&1 || pair_rc=$?
printf 'PAIR RC=%s\n' "$pair_rc" | tee "$work/rc.log"
if [[ -f "$work/PAIR.xml" ]]; then
    sha256sum -- "$work/PAIR.xml" "$work/PAIR.log"
fi
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
[[ "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)" ]]
printf 'BOOT_ID_SAME=1\n'
~~~

В `PAIR.xml` ожидаются девять успешных случаев, ноль ошибок, отказов и пропусков, RC=0. В `PAIR.log` должны присутствовать шесть записей ONE_SHOT и шесть SERIES. Сверяйте значения из JSON в этих записях. При расхождении укажите фактические поля и RC, сохраните диагностику локально. Одиночные вызовы сравниваются попарно после удаления только `snapshot_age_s`.

| Снимок | Ожидаемые `blocked_by` и `snapshot.reasons` у обеих версий | `snapshot.ready` |
| --- | --- | --- |
| MISSING, поле отсутствует | `["XGW_RESTART_STATE_UNKNOWN"]` | false |
| REQUESTED, `true` | `["XGW_RESTART_PENDING"]` | false |
| CLEAR, `false` | `[]` | true |

| Серия | Время модели, с | Завершено / повторено | `stable` | `blocked_by` |
| --- | ---: | --- | --- | --- |
| STABLE | 300 | 16 / 15 | true | `[]` |
| PENDING | 300 | 16 / 15 | true | `["SYSTEMD_RELOAD_PENDING"]` |
| FROZEN | 190 | 1 / 18 | false | `["XGW_HEALTH_OBSERVATION_NOT_FRESH"]` |
| FLAP | 120 | 6 / 6 | false | `["XGW_HEALTH_STATE_CHANGED"]` |
| REPLACED | 120 | 6 / 6 | false | `["XGW_MEMBERS_CHANGED"]` |
| RESTART | 300 | 16 / 15 | false | `["SYSTEMD_DAEMON_CHANGED_DURING_READ"]` |

Для STABLE ожидается `window_check.state=INCOMPLETE`, так как проверки директив и ярлыков в PAIR пропущены. Для остальных ожидается BLOCKED. Последний одиночный снимок готов во всех сериях кроме FROZEN. Сверьте `health_window.reason`, `observed_s`, `measurement_span_s`, `checkpoints`, сохранность дерева и снимков. Нужны совпадение 636 файлов базовой версии, 16 изменений между архивами и 10 unit-файлов. Время модели отделите от длительности выполнения VM.

## D. Выключение и один отчёт

Сохраните JUnit, JSON, логи и коды отдельно. Проверьте отсутствие остатков процессов, временных файлов и установки XGW в госте. Сохраните сведения об очистке и совпадении boot_id без самого значения. Выключите гостя при любом исходе. Из гостя один раз выполните `sudo -n systemctl poweroff`, дождитесь завершения QEMU до 480 секунд. На хосте подставьте фактические `QEMU_RC` и `XGW_SERIAL_LOG` после остановки VM.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
sha256sum -- "$XGW_SERIAL_LOG" >"$pin/serial.sha256"
image_rc=0
qemu-img check -f qcow2 "$pin/guest/trial.qcow2" 2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
shutdown_rc=0
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json" || shutdown_rc=$?
sha256sum --strict -c "$pin/accepted-image.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
(cd "$XGW_QT_CACHE" && sha256sum --strict -c "$pin/cache.sha256")
sha256sum --strict -c "$pin/serial.sha256"
printf 'SHUTDOWN RC=%s\n' "$shutdown_rc"
[[ "$QEMU_RC" = 0 && "$image_rc" = 0 && "$shutdown_rc" = 0 ]]
~~~

При любом исходе опубликуйте в `docs/thinkcentre-updates` одну обезличенную пару `docs/reports/p1-stable-health-pair-2026-12-22-d125812f.json` и `docs/reports/p1-stable-health-pair-2026-12-22-d125812f.md` одним коммитом. Сохраните [структуру JSON](https://github.com/1521572-lang/xgw/blob/7f940298024c61b862b36653972c094196127095/docs/reports/p1-stable-health-2026-12-22-86f35609.json) с `schema=1`. Для общего PASS нужны PIN, TREE, PAIR 9/9, успешная изоляция, очистка и выключение. Недоступные входы при отсутствии ошибок дают BLOCKED.

Укажите `job_id=p1-stable-health-pair-2026-12-22-d125812f`, `candidate`, `parent`, `reference=691459650408bd38a73d48d6402095c2e33a8aa9`, `task_sha` (коммит этой карточки и бандла), `bundle_sha256`, `prior_report_sha=7f940298024c61b862b36653972c094196127095`, `prior_task_sha=0f53b9d8dc614d6a356a6802e7c5f9e5b2b36bb8`, `archive_report_sha=3d82b624c58a83b994be010b698f3876e45f0f11`, `baseline_sha256`, `upgrade_sha256`, `status`, `overall`, модель, версию обвязки, `outcomes` и `phases` с фактическими RC и длительностями. При недоступности материалов укажите null для отсутствующих данных.

В Markdown нужны SHA задания, кандидата, родителя и отчётов, полные SHA-256 бандла, candidate.tar, parent.tar, reference.tar, обоих архивов, образа, кеша, PAIR.xml, PAIR.log и последовательного журнала. Укажите PIN, TREE, TARGET_HEADS, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, PAIR, CLEANUP, SHUTDOWN. Приведите фактические результаты трёх сравнений по две версии и всех шести серий. В JSON укажите `phases.PAIR` с полями `total`, `passed`, `failed`, `errors`, `skipped`, `one_shot_calls` и `series_executed`. Прежние 169 результатов относятся к первому запуску. Перечислите фактические HOST_SUDO, PRIORITY_CHANGE, UNIT_QT_RERUN, HOST_READY, HOST_RELOAD и APPLY, ожидается SKIPPED. Журналы, снимки, XML, локальные пути, идентификаторы участников и конфигурации остаются локально. Удалите только временные материалы этого задания. План и следующее ТЗ обновит разработчик.

Для нового отчёта запишите `started_at_utc`, `qemu_exit_at_utc` и `finished_at_utc` с хоста в формате `YYYY-MM-DDTHH:MM:SSZ`. После выхода QEMU и завершения всех проверок, перед коммитом в корне клона проверьте новую пару. При отсутствии запуска VM значение `qemu_exit_at_utc` равно null. Исправляйте ошибки переноса, не меняйте фактические результаты.

~~~bash
/usr/bin/python3 -I -B - "$task" <<'PY'
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

path = Path("docs/reports/p1-stable-health-pair-2026-12-22-d125812f.json")
row = json.loads(path.read_bytes())
md = path.with_suffix(".md").read_text(encoding="utf-8")
assert row["task_sha"] == sys.argv[1] and row["candidate"] == "d125812f5eb152d766bef93c77b419a6deaaf77f"
assert row["parent"] == "86f356091e893f76cfcd255be22286f68cf5737d" and row["prior_report_sha"] == "7f940298024c61b862b36653972c094196127095"
assert row["bundle_sha256"] == "fa904f96cacbc94695f22dc9aed6f431fdb9ef1d80a8fcd29e0ee4955d2b5a0d"
assert row["prior_task_sha"] == "0f53b9d8dc614d6a356a6802e7c5f9e5b2b36bb8" and row["archive_report_sha"] == "3d82b624c58a83b994be010b698f3876e45f0f11"
assert row["reference"] == "691459650408bd38a73d48d6402095c2e33a8aa9"
if row["overall"] == "PASS":
    pair = row["phases"]["PAIR"]
    assert pair["rc"] == 0 and pair["total"] == pair["passed"] == 9
    assert pair["failed"] == pair["errors"] == pair["skipped"] == 0
    assert pair["one_shot_calls"] == pair["series_executed"] == 6
for key, expected in (("baseline_sha256", "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"),
                      ("upgrade_sha256", "efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03")):
    if row[key] is not None or row["overall"] == "PASS":
        assert row[key] == expected and row[key] in md
def utc(key):
    return datetime.strptime(row[key], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
start, end = utc("started_at_utc"), utc("finished_at_utc")
assert start <= end <= datetime.now(timezone.utc)
if row["qemu_exit_at_utc"] is not None or row["overall"] == "PASS":
    assert start <= utc("qemu_exit_at_utc") <= end
print("PUBLIC_FIELDS=PASS")
PY
~~~
