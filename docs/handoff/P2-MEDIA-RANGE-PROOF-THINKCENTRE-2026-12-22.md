# ThinkCentre · P2 · Подтверждение диапазонов перед проверкой YouTube

Flash, по [отчёту `20d7730b`](https://github.com/1521572-lang/xgw/blob/20d7730b632a6e5d6082ea7dd0e5aa02b17f1128/docs/reports/p2-youtube-tls-range-2026-12-22-99c9e6cf.md) в изоляции приняты все 432 участка файла и девять ожидаемых отказов XGW. При чтении кода обнаружена отдельная проблема в инструментах подготовки полевого замера. `probe-pair` пропускал ответы с неверным Content-Range при HTTP 206 и подходящем размере. Одиночный `probe` мог зачесть HTTP 200 и короткое тело. Сравнение CDN принимало отсутствующее подтверждение, а профиль VPN не проверял, что размер файла покрывает последний байт. Исторический результат из VM остаётся в силе, там применялось прямое чтение через `checks._read_response` и побайтовое сравнение.

Проверьте исправление в [трёх помощниках](https://github.com/1521572-lang/xgw/commit/5f6d47028136415a9bcd0da5ca39dbe8f82cac4a) на синтетических данных. Положительный результат требует успешного curl, HTTP 206, нужного количества байтов и подтверждённого Content-Range. Числовая длина файла должна быть больше последнего номера байта. Допустим неизвестный размер `*`. У повторной пробы тот же адрес. Страница без запроса диапазона сохраняет прежний контракт.

Только pytest с подменами. Не вызывать помощники на настоящем медиафайле, не загружать URL, не открывать внешние подключения. Не использовать рабочие настройки, подписки, токены, браузер, mpv, Xray, zapret2, архивы установки или стенд захвата. Настоящий curl в целевых примерах заменён синтетическими результатами. Тест профилирования в REGRESSION читает локальный вывод Python.

На хосте разрешены работа с тестовым клоном, дисками и VM, сверка контрольных сумм и публикация одного обезличенного отчёта. Без sudo, изменения приоритета или класса планирования QEMU. Не обращаться к рабочему XGW, панели, настройкам, трафику, журналам и systemd хоста. Все тесты запускает Flash от обычного пользователя в одноразовой Ubuntu 24.04 VM без сети. Сборку, переустановку, перезапуск, слияние и выпуск не выполнять. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Успешная регрессия не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-media-range-proof-2026-12-22-5f6d4702` |
| Предыдущий отчёт и ТЗ | `20d7730b632a6e5d6082ea7dd0e5aa02b17f1128` и `b0d3e01e4d730535246175e495f092fa7d3e6030` |
| Кандидат и родитель | `5f6d47028136415a9bcd0da5ca39dbe8f82cac4a` и `99c9e6cf5e527dd0732dce912b7f38f8642b1482` |
| Ветка бандла | `refs/heads/codex/media-range-proof-20261222` |
| Бандл | `docs/handoff/artifacts/xgw-p2-media-range-proof.bundle` |
| SHA-256 бандла | `2cae64c865859942b74207074c7bc44e7c79c267c244973ea85b83f4d7ee3909` |
| SHA-256 candidate.tar | `b4775ee1a542b54126de41649b5353ffe202cf52a635192ef0890b12053cdb8e` |
| SHA-256 parent.tar | `5d9f6cb92e49a57a109995126c7093c2e7d0f025aed307804bfa7edde5f2bc68` |
| Источник обновления и отчёт репетиции | `2c511d828a6972327407b59480b124e3420a3794` и [`3d82b624c58a83b994be010b698f3876e45f0f11`](https://github.com/1521572-lang/xgw/blob/3d82b624c58a83b994be010b698f3876e45f0f11/docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md) |
| main и integration/proton-ui-20261211 | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| SHA-256 qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 кеша Qt | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` |
| SHA-256 записи кеша и инвентаря | `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` и `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |

## A. Закрепление на хосте

До регистрации рецептуры и подписанной карточки запуск ручной. В полном тестовом клоне задайте `TASK_SHA` коммита публикации ТЗ и бандла из NEXT_STEP, абсолютные `XGW_NOBLE_IMAGE` и `XGW_QT_CACHE`. Сохраните первый отказ при несовпадении сумм и остановите зависимые фазы.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "${XGW_NOBLE_IMAGE:?}" = /* ]]
test "$(git rev-parse --is-shallow-repository)" = false
code=5f6d47028136415a9bcd0da5ca39dbe8f82cac4a
parent=99c9e6cf5e527dd0732dce912b7f38f8642b1482
accepted=2c511d828a6972327407b59480b124e3420a3794
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=20d7730b632a6e5d6082ea7dd0e5aa02b17f1128
ref=refs/heads/codex/media-range-proof-20261222
card=docs/handoff/P2-MEDIA-RANGE-PROOF-THINKCENTRE-2026-12-22.md
bundle=docs/handoff/artifacts/xgw-p2-media-range-proof.bundle
pin=$(mktemp -d /var/tmp/xgw-range-proof.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^")" = e188e1e3a8107450fc16d12a7ce8f1c9cf1e3750
test "$(git rev-parse "$report^^")" = b0d3e01e4d730535246175e495f092fa7d3e6030
pair=docs/reports/p2-youtube-tls-range-2026-12-22-99c9e6cf
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" | sha256sum | grep -Fx '40d6914fe3885f9aa4fc99fa12864cbb5dbb8415895094bd7b90dd742664d75f  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '71a4c70699376c382974dc488ef9e3c30a762451b0bbe66fd7b847bf9661ab6f  -'
git show b0d3e01e4d730535246175e495f092fa7d3e6030:docs/handoff/P2-YOUTUBE-TLS-RANGE-THINKCENTRE-2026-12-22.md | sha256sum | grep -Fx 'f197f874801d6b1d265231ea8fed151538385e34b7a58df8f14aea2c7b4b1fe1  -'
git show b0d3e01e4d730535246175e495f092fa7d3e6030:docs/handoff/artifacts/xgw-p2-youtube-tls-range.bundle | sha256sum | grep -Fx 'eb609770c123430d375fb43cbabb54d40fc4a5a7ae2c918b8ca3730cf4132889  -'
git merge-base --is-ancestor 3d82b624c58a83b994be010b698f3876e45f0f11 "$report"
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md | sha256sum | grep -Fx '0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c  -'
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.json | sha256sum | grep -Fx '0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 2cae64c865859942b74207074c7bc44e7c79c267c244973ea85b83f4d7ee3909 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
diff - "$pin/changed" <<'CHANGED'
docs/helpers/headless_playback.py
docs/helpers/selective_vpn_range.py
docs/helpers/standalone_cdn_compare.py
tests/test_media_range_proof.py
tests/test_selective_admission.py
tests/test_standalone_cdn_compare.py
CHANGED
git diff --exit-code "$accepted" "$code" -- src
git show "$code:tests/test_media_range_proof.py" | sha256sum | grep -Fx '45bac7196193fd58aa9cc170d029f18299386bc6bf8000bdecd000037f0155eb  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/input/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' b4775ee1a542b54126de41649b5353ffe202cf52a635192ef0890b12053cdb8e candidate.tar >"$pin/input/sources.sha256"
printf '%s  %s\n' 5d9f6cb92e49a57a109995126c7093c2e7d0f025aed307804bfa7edde5f2bc68 parent.tar >>"$pin/input/sources.sha256"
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

По `TREE.json` ожидаются `ok=true`, 710/710 входов и пустые added/removed/changed относительно `2c511d82`. История 0/9 от принятого архива и 0/34 от `30bff0ad`. При изменении голов отметьте `TARGET_HEADS=CHANGED` и продолжите на закреплённых SHA. До создания диска сверьте `sources.sha256`, наличие `shutdown.py` и контрольные суммы из каталога кеша. Сохраните первый результат каждого этапа.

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
printf '%s  %s\n' b4775ee1a542b54126de41649b5353ffe202cf52a635192ef0890b12053cdb8e "$XGW_INPUT_DIR/candidate.tar" \
    5d9f6cb92e49a57a109995126c7093c2e7d0f025aed307804bfa7edde5f2bc68 "$XGW_INPUT_DIR/parent.tar" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-range-proof.XXXXXXXX)
mkdir -m 700 -- "$work/parent"
tar -xf "$XGW_INPUT_DIR/parent.tar" -C "$work/parent"
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
sha256sum --strict -c - <<'FILES'
02f72dd2266de75d83e3911dc41e2918accf124228051a88efb57414c5f48f1f  docs/helpers/headless_playback.py
949f3d7decbe77b9316071a13e699035cf16e914cbc7c7f6dc8ff236ce6dfe3b  docs/helpers/selective_vpn_range.py
8d93294a66ad52efc809529f7864b612e997a2a4312056dbee091c73d330a5c7  docs/helpers/standalone_cdn_compare.py
45bac7196193fd58aa9cc170d029f18299386bc6bf8000bdecd000037f0155eb  tests/test_media_range_proof.py
43aefa38ec4787c4a492d91bf3731d5771c8672786717bc21e55a2f51d398d60  tests/test_selective_admission.py
88019a8564dc4515a571853565446e2063ce735f97b622d5ca427e4f1baa0c60  tests/test_standalone_cdn_compare.py
FILES
(cd "$work/parent" && sha256sum --strict -c - <<'FILES'
5781bcf233a0bfa63bac8242d0adcceb1982cdbfd12de72ccea1fae59a76797d  docs/helpers/headless_playback.py
12f66a2a1f10d73a96e6058fb0367d80debe62cff7f64d4d63f3e93ebdf2ff90  docs/helpers/selective_vpn_range.py
47a1c2c7191b0dd20476164df2b890324e0b47d5ed62cc90763c85afa986f07b  docs/helpers/standalone_cdn_compare.py
FILES
)
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
target=tests/test_media_range_proof.py
test ! -e "$work/parent/$target"
install -m 0400 -- "$target" "$work/parent/$target"
cmp -- "$target" "$work/parent/$target"
~~~

## C. Воспроизведение и регрессия в той же VM

В запуске PARENT скопируйте только новый файл тестов, оставляя прежних помощников без изменений. После первого результата продолжайте независимые группы. Не включайте автоматические повторы.

~~~bash
set -euo pipefail
run_range_checks() {
    local label=$1 tree=$2 rc=0
    shift 2
    (
        cd "$tree" || exit 1
        env -i HOME="$work/home" TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" \
            XGW_ROOT="$work/root-$label" PATH=/usr/bin:/bin LANG=C.UTF-8 \
            PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
            timeout -k 10s 10m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
            -v --tb=short --junitxml="$work/$label.xml" "$@"
    ) >"$work/$label.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$label" "$rc" | tee -a "$work/rc.log"
}
run_range_checks PARENT "$work/parent" "$target" -k rejects_unproven
run_range_checks TARGET "$work/src" "$target"
run_range_checks REGRESSION "$work/src" tests/test_selective_admission.py \
    tests/test_selective_vpn_range.py tests/test_standalone_cdn_compare.py \
    tests/test_youtube_telemetry.py tests/test_desync_route_evidence.py
audit_rc=0
/usr/bin/python3 -I -B - "$work" <<'PY' >"$work/AUDIT.log" 2>&1 || audit_rc=$?
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

root = Path(sys.argv[1])
assert (root / "rc.log").read_text().splitlines() == [
    "PARENT RC=1", "TARGET RC=0", "REGRESSION RC=0",
]
def read(label):
    nodes = ET.parse(root / f"{label}.xml").findall(".//testcase")
    assert nodes and all(t.find("error") is None and t.find("skipped") is None for t in nodes), label
    names = {(t.attrib["classname"], t.attrib["name"]) for t in nodes}
    assert len(names) == len(nodes), label
    for t in nodes:
        failure = t.find("failure")
        if label == "PARENT":
            assert failure is not None and "assert" in failure.get("message", "").lower(), t.attrib
        else:
            assert failure is None, t.attrib
    return names

parent = read("PARENT")
target = read("TARGET")
regression = read("REGRESSION")
groups = Counter(name.split("[", 1)[0] for _, name in parent)
assert groups == {f"test_{key}_rejects_unproven": count for key, count in (
    ("probe", 5), ("pair", 8), ("cdn", 4), ("saved_sample", 3), ("seek", 2), ("profile", 1),
)}, groups
assert len(parent) == 23 and parent < target and len(target) == 33
assert Counter(name.split("[", 1)[0] for _, name in target - parent) == {
    "test_pair_checks_both_curl_outputs": 3, "test_seek_header_bounds": 7,
}
assert {cls.split(".")[-1] for cls, _ in regression} == {
    "test_selective_admission", "test_selective_vpn_range", "test_standalone_cdn_compare",
    "test_youtube_telemetry", "test_desync_route_evidence",
}
print(f"AUDIT=PASS REPRODUCED={len(parent)} TARGET={len(target)} REGRESSION={len(regression)}")
PY
printf 'AUDIT RC=%s\n' "$audit_rc" | tee -a "$work/rc.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
[[ "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)" ]]
printf 'BOOT_ID_SAME=1\n'
~~~

| Фаза | Условие приёмки |
| --- | --- |
| PARENT | RC=1, ровно 23 ожидаемых отказа утверждений, 10 исключено по `-k`. Проверьте текст первого отказа в каждой группе. Сбой импорта, обвязки или окружения не засчитывать. |
| TARGET | RC=0, 33/33. Все 23 примера из PARENT проходят. Дополнительно три проверки парного CLI и семь проверок границ участка при ненулевом смещении. |
| REGRESSION | RC=0, все пять модулей без отказов, ошибок и пропусков. Приведите фактическое количество по каждому. |
| AUDIT | RC=0, все имена и группы сверены по JUnit. Проверить, что не было сетевых обращений, запуска реального проигрывателя или рабочего XGW. |

При неверной первой пробе повтор не запрашивается. Неверный второй ответ оставляет первую пробу и даёт `pinned_range_unconfirmed`. Проверьте сохранение обычного HTTP 200 для страницы без Range, диагностики перенаправления, поддержки `*`, профиля с RC=28 для допустимого диапазона и отсутствия подписанной ссылки в выводе. Противоречивый размер файла даёт `partial` даже при RC=28. Проверяются данные curl и их обработка, без утверждения о реальном CDN или качестве воспроизведения.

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

При любом исходе опубликуйте в `docs/thinkcentre-updates` одну обезличенную пару `docs/reports/p2-media-range-proof-2026-12-22-5f6d4702.json` и `docs/reports/p2-media-range-proof-2026-12-22-5f6d4702.md` одним коммитом. Сохраните [структуру JSON](https://github.com/1521572-lang/xgw/blob/20d7730b632a6e5d6082ea7dd0e5aa02b17f1128/docs/reports/p2-youtube-tls-range-2026-12-22-99c9e6cf.json) с `schema=1`. Для общего PASS нужны PIN, TREE, успешная изоляция, воспроизведение на родителе, TARGET, REGRESSION, AUDIT, CLEANUP и SHUTDOWN. Недоступные входы при отсутствии ошибок дают BLOCKED.

Укажите `job_id=p2-media-range-proof-2026-12-22-5f6d4702`, `candidate`, `parent`, `task_sha` коммита этой карточки и бандла, `bundle_sha256`, `candidate_tar_sha256`, `parent_tar_sha256`, `prior_report_sha=20d7730b632a6e5d6082ea7dd0e5aa02b17f1128`, `prior_task_sha=b0d3e01e4d730535246175e495f092fa7d3e6030`, `archive_report_sha=3d82b624c58a83b994be010b698f3876e45f0f11`, `status`, `overall`, модель и версию обвязки. В `outcomes` и `phases` отразите фактические коды и длительности PIN, TREE, TARGET_HEADS, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, PARENT, TARGET, REGRESSION, AUDIT, CLEANUP, SHUTDOWN. Для трёх групп pytest укажите `total`, `passed`, `failed`, `errors` и `skipped`. У PARENT при ожидаемом воспроизведении `status=PASS`, `rc=1` и `failed=23`. Недоступные данные обозначьте null. Для HOST_SUDO, PRIORITY_CHANGE, UNIT_QT_RERUN, HOST_READY, HOST_RELOAD, LIVE_MEDIA и APPLY ожидается SKIPPED.

В Markdown включите полные SHA задания, кандидата, родителя и отчётов, SHA-256 бандла, candidate.tar, parent.tar, образа, кеша, JUnit, журналов групп, AUDIT и последовательного журнала. Не публикуйте пути, URL с параметрами, IP, настройки, журналы или сырые XML. Уберите только временные материалы своего задания. План и следующее ТЗ обновит разработчик.

Для нового отчёта запишите `started_at_utc`, `qemu_exit_at_utc` и `finished_at_utc` с хоста в формате `YYYY-MM-DDTHH:MM:SSZ`. После выхода QEMU и завершения всех проверок, перед коммитом в корне клона проверьте новую пару. При отсутствии запуска VM значение `qemu_exit_at_utc` равно null. Исправляйте ошибки переноса, не меняйте фактические результаты.

~~~bash
/usr/bin/python3 -I -B - "$task" <<'PY'
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

path = Path("docs/reports/p2-media-range-proof-2026-12-22-5f6d4702.json")
row = json.loads(path.read_bytes())
md = path.with_suffix(".md").read_text(encoding="utf-8")
assert row["task_sha"] == sys.argv[1] and row["candidate"] == "5f6d47028136415a9bcd0da5ca39dbe8f82cac4a"
assert row["parent"] == "99c9e6cf5e527dd0732dce912b7f38f8642b1482" and row["prior_report_sha"] == "20d7730b632a6e5d6082ea7dd0e5aa02b17f1128"
assert row["bundle_sha256"] == "2cae64c865859942b74207074c7bc44e7c79c267c244973ea85b83f4d7ee3909"
assert row["prior_task_sha"] == "b0d3e01e4d730535246175e495f092fa7d3e6030" and row["archive_report_sha"] == "3d82b624c58a83b994be010b698f3876e45f0f11"
assert row["job_id"] == path.stem and row["schema"] == 1
assert all(row[k] in md for k in ("candidate", "task_sha", "parent", "bundle_sha256", "prior_report_sha"))
if row["overall"] == "PASS":
    assert row["candidate_tar_sha256"] == "b4775ee1a542b54126de41649b5353ffe202cf52a635192ef0890b12053cdb8e"
    assert row["parent_tar_sha256"] == "5d9f6cb92e49a57a109995126c7093c2e7d0f025aed307804bfa7edde5f2bc68"
    for label in ("PARENT", "TARGET", "REGRESSION"):
        phase = row["phases"][label]
        assert phase["errors"] == phase["skipped"] == 0
        if label == "PARENT":
            assert phase["rc"] == 1 and phase["total"] == phase["failed"] == 23 and phase["passed"] == 0
        else:
            assert phase["rc"] == phase["failed"] == 0 and phase["total"] == phase["passed"] > 0
    assert row["phases"]["TARGET"]["passed"] == 33 and row["phases"]["AUDIT"]["rc"] == 0
def utc(key):
    return datetime.strptime(row[key], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
start, end = utc("started_at_utc"), utc("finished_at_utc")
assert start <= end <= datetime.now(timezone.utc)
if row["qemu_exit_at_utc"] is not None or row["overall"] == "PASS":
    assert start <= utc("qemu_exit_at_utc") <= end
print("PUBLIC_FIELDS=PASS")
PY
~~~
