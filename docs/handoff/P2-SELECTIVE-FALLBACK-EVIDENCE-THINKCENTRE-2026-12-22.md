# ThinkCentre · P2 · Проверка автоматического возврата YouTube на подписку VPN

Flash, по [отчёту `5edd19a4`](https://github.com/1521572-lang/xgw/blob/5edd19a4fbf02cceaf5f72e702dd034f3f67396b/docs/reports/p2-selective-vpn-return-2026-12-22-48500d49.md) приняты проверки восстановления обычного VPN после выключения и выхода по подписке. В T04 есть отдельная фаза отказа обработчика при включённом Selective. Проверьте [анализ перехода](https://github.com/1521572-lang/xgw/blob/914d1a65402b33434448bf882bbbb53b78ee0bd0/docs/helpers/selective_fallback_evidence.py) и [проверку двух потоков](https://github.com/1521572-lang/xgw/blob/914d1a65402b33434448bf882bbbb53b78ee0bd0/docs/helpers/selective_split_evidence.py) по [синтетическим данным](https://github.com/1521572-lang/xgw/blob/914d1a65402b33434448bf882bbbb53b78ee0bd0/tests/test_selective_fallback_evidence.py).

Вариант `fallback` читает полные приватные карточки панели `--active-status` и `--fallback-status`, снимок правил `--active-route` и обычные входы `verify`, снятые уже после отказа. До отказа требуется подтверждённый диапазон CDN и включённое клиентское правило. Затем при прежней ревизии Selective нужны `worker_down` или `queue_stalled`, успешная проверка страницы через VPN и снятие клиентского правила. От отметки исходного активного состояния до первого снимка после перехода допускается не более 90 с. При перезапуске Xray допустима смена процесса между фазами в пределах одной загрузки ОС.

После перехода требуется новое воспроизведение с перемоткой на 480 с и наблюдением 300 с. В раннем интервале регистрации сокетов проверяются выходы подписок для плеера и отдельного HTTPS, активность их счётчиков в обе стороны и пересечение интервалов. `vpn_control_to_media_overlap_s` измеряется от служебной проверки VPN до замера с приростом не менее 32 КиБ на одном сокете плеера в пересекающихся интервалах. Время включает запуск плеера и перемотку. Момент фактического сбоя и время доставки первого пакета по этим записям неизвестны.

**Только pytest в VM.** Сеть, службы, журналы и состояние панели заменены тестовыми данными. Не запускать настоящий `sample --live`, сценарий шлюза, плеер, Xray, zapret2, curl или чтение настоящих журналов. Не останавливать обработчик, не менять режимы, не использовать реальные данные. Успех в VM не закрывает полевые T04/T12.

На хосте разрешены работа с тестовым клоном, дисками и VM, сверка контрольных сумм и публикация одного обезличенного отчёта. Без sudo, изменения приоритета или класса планирования QEMU. Не обращаться к рабочему XGW, панели, настройкам, трафику, журналам и systemd хоста. Все тесты запускает Flash от обычного пользователя в одноразовой Ubuntu 24.04 VM без сети. Сборку, переустановку, перезапуск, слияние и выпуск не выполнять. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Успешная регрессия не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-selective-fallback-evidence-2026-12-22-914d1a65` |
| Предыдущий отчёт и ТЗ | `5edd19a4fbf02cceaf5f72e702dd034f3f67396b` и `4821d3b949d187c3aeb87454325e7c180381e1ad` |
| Кандидат и родитель | `914d1a65402b33434448bf882bbbb53b78ee0bd0` и `48500d490f8eb66588881950d0143e9ae6e5b966` |
| Ветка бандла | `refs/heads/codex/selective-fallback-evidence-20261222` |
| Бандл | `docs/handoff/artifacts/xgw-p2-selective-fallback-evidence.bundle` |
| SHA-256 бандла | `5b1b1b0e4f158e20c4713ec708a2fc36948544088da714e70ea0e20815a3f6b4` |
| SHA-256 candidate.tar | `4267e4e7b3b465507386f4724ee0312da142aedbffdf2b4da309a492a8479699` |
| SHA-256 parent.tar | `b3445c429776f20677aff9f9629f2a2db211c6e2a1368d381c5dc087c7e5246c` |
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
code=914d1a65402b33434448bf882bbbb53b78ee0bd0
parent=48500d490f8eb66588881950d0143e9ae6e5b966
accepted=2c511d828a6972327407b59480b124e3420a3794
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=5edd19a4fbf02cceaf5f72e702dd034f3f67396b
ref=refs/heads/codex/selective-fallback-evidence-20261222
card=docs/handoff/P2-SELECTIVE-FALLBACK-EVIDENCE-THINKCENTRE-2026-12-22.md
bundle=docs/handoff/artifacts/xgw-p2-selective-fallback-evidence.bundle
pin=$(mktemp -d /var/tmp/xgw-fallback.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^")" = 236523be4d8f927ccfcf70327910533c1b5a3adb
test "$(git rev-parse "$report^^")" = 4821d3b949d187c3aeb87454325e7c180381e1ad
pair=docs/reports/p2-selective-vpn-return-2026-12-22-48500d49
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" | sha256sum | grep -Fx 'dae4859eda012ec83ff67392b85ffdd794386ef3a92d8e4ded08683b3738d068  -'
git show "$report:$pair.json" | sha256sum | grep -Fx 'bb8ea0dcc4eccf039a86fa0a5f02022c50c49b60d5c188340f1c6408c67bdc13  -'
git show 4821d3b949d187c3aeb87454325e7c180381e1ad:docs/handoff/P2-SELECTIVE-VPN-RETURN-THINKCENTRE-2026-12-22.md | sha256sum | grep -Fx 'ec8732dcdb29a3712445b64984a69896d253b0b059b23b700b6d17ea00d30852  -'
git show 4821d3b949d187c3aeb87454325e7c180381e1ad:docs/handoff/artifacts/xgw-p2-selective-vpn-return.bundle | sha256sum | grep -Fx 'a0aeef736979b6651e72e021ec4b381aa1a6421c4c094ce15b74f602e20ae1c0  -'
git merge-base --is-ancestor 3d82b624c58a83b994be010b698f3876e45f0f11 "$report"
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md | sha256sum | grep -Fx '0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c  -'
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.json | sha256sum | grep -Fx '0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 5b1b1b0e4f158e20c4713ec708a2fc36948544088da714e70ea0e20815a3f6b4 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
diff - "$pin/changed" <<'CHANGED'
docs/helpers/selective_fallback_evidence.py
docs/helpers/selective_flow_evidence.py
docs/helpers/selective_split_evidence.py
tests/test_selective_fallback_evidence.py
CHANGED
git diff --exit-code "$accepted" "$code" -- src
git show "$code:tests/test_selective_fallback_evidence.py" | sha256sum | grep -Fx 'e892437556ee4eeeea441ef25bac6425e644ef13d8cdb5f00e5ef1a6b97187b3  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/input/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 4267e4e7b3b465507386f4724ee0312da142aedbffdf2b4da309a492a8479699 candidate.tar >"$pin/input/sources.sha256"
printf '%s  %s\n' b3445c429776f20677aff9f9629f2a2db211c6e2a1368d381c5dc087c7e5246c parent.tar >>"$pin/input/sources.sha256"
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

По `TREE.json` ожидаются `ok=true`, 710/710 входов и пустые added/removed/changed относительно `2c511d82`. История 0/15 от принятого архива и 0/40 от `30bff0ad`. При изменении голов отметьте `TARGET_HEADS=CHANGED` и продолжите на закреплённых SHA. До создания диска сверьте `sources.sha256`, наличие `shutdown.py` и контрольные суммы из каталога кеша. Сохраните первый результат каждого этапа.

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
printf '%s  %s\n' 4267e4e7b3b465507386f4724ee0312da142aedbffdf2b4da309a492a8479699 "$XGW_INPUT_DIR/candidate.tar" \
    b3445c429776f20677aff9f9629f2a2db211c6e2a1368d381c5dc087c7e5246c "$XGW_INPUT_DIR/parent.tar" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-fallback.XXXXXXXX)
mkdir -m 700 -- "$work/parent"
tar -xf "$XGW_INPUT_DIR/parent.tar" -C "$work/parent"
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
sha256sum --strict -c - <<'FILES'
d5598fe1704e7e4bba46cb121ed575643b377f224dc12b4c56077bd1ff018ff6  docs/helpers/selective_fallback_evidence.py
3623d72e0c5e86ad6ae0ccf5581482fbec4f5463d11f87f8b2dedb2bc65e197c  docs/helpers/selective_flow_evidence.py
769911e5ece7b31000e9fb29b0582dc7f6f7127f735ff9f400398f2c616b1592  docs/helpers/selective_split_evidence.py
e892437556ee4eeeea441ef25bac6425e644ef13d8cdb5f00e5ef1a6b97187b3  tests/test_selective_fallback_evidence.py
FILES
(cd "$work/parent" && sha256sum --strict -c - <<'FILES'
925792670deef4dd3ea54ffd86477fccaa70884973bd4131a3cc682a2f845b64  docs/helpers/selective_flow_evidence.py
e4ff748244a25a77945bc407c5b2dc26f2e57de0db006db511759165aa1b053c  docs/helpers/selective_split_evidence.py
FILES
)
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
target=tests/test_selective_fallback_evidence.py
test ! -e "$work/parent/$target"
install -m 0400 -- "$target" "$work/parent/$target"
cmp -- "$target" "$work/parent/$target"
~~~

## C. Граница прежней проверки и подтверждение перехода

В PARENT добавляется только новый файл тестов. В 28 примерах воспроизведение через подписку подтверждается само по себе. Для тех же данных кандидат должен исключить подтверждение автоматического возврата. Продолжайте независимые группы после первого результата. Без повторных запусков.

~~~bash
set -euo pipefail
run_seek_checks() {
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
run_seek_checks PARENT "$work/parent" "$target" \
    -k test_subscription_alone_confirms_only_playback
run_seek_checks TARGET "$work/src" "$target"
run_seek_checks REGRESSION "$work/src" tests/test_selective_admission.py \
    tests/test_selective_vpn_range.py tests/test_standalone_cdn_compare.py \
    tests/test_youtube_telemetry.py tests/test_desync_route_evidence.py \
    tests/test_media_range_proof.py tests/test_playback_seek_replay.py \
    tests/test_selective_probe_watch.py tests/test_playback_seek_flow.py \
    tests/test_selective_vpn_seek.py tests/test_desync_vpn_control.py tests/test_desync_lan_control.py \
    tests/test_selective_split_evidence.py tests/test_selective_off_release.py \
    tests/test_zapret2_panel.py::test_whole_gateway_standalone_is_revision_bound_and_return_is_pending \
    tests/test_selective_vpn_return.py \
    tests/test_zapret2_panel.py::test_selected_fallback_requires_gate_and_never_asserts_vpn_health \
    tests/test_zapret2_panel.py::test_fallback_evidence_is_policy_bound_and_keeps_the_original_probe_time \
    tests/test_zapret2_panel.py::test_selective_monitor_starts_from_panel_range_and_records_later_fallback
audit_rc=0
/usr/bin/python3 -I -B - "$work" <<'PY' >"$work/AUDIT.log" 2>&1 || audit_rc=$?
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

root = Path(sys.argv[1])
assert (root / "rc.log").read_text().splitlines() == [
    "PARENT RC=0", "TARGET RC=0", "REGRESSION RC=0",
]
def read(label):
    nodes = ET.parse(root / f"{label}.xml").findall(".//testcase")
    assert nodes and all(t.find("error") is None and t.find("skipped") is None for t in nodes), label
    names = {(t.attrib["classname"], t.attrib["name"]) for t in nodes}
    assert len(names) == len(nodes), label
    assert all(t.find("failure") is None for t in nodes), label
    return names

parent = read("PARENT")
target = read("TARGET")
regression = read("REGRESSION")
groups = Counter(name.split("[", 1)[0] for _, name in parent)
assert groups == {"test_subscription_alone_confirms_only_playback": 28}, groups
assert len(parent) == 28 and parent < target and len(target) == 91
assert Counter(name.split("[", 1)[0] for _, name in target - parent) == {
    "test_reject_unproven_transition": 28,
    "test_worker_return": 5,
    "test_bad_post_failure_evidence": 24,
    "test_private_transition_files": 6,
}
def cases(rows, prefix):
    return {name.split("[", 1)[1] for _, name in rows if name.startswith(prefix + "[")}
assert cases(parent, "test_subscription_alone_confirms_only_playback") == cases(
    target, "test_reject_unproven_transition")
modules = Counter(cls.split(".")[-1] for cls, _ in regression)
assert len(regression) == 552 and modules == {
    "test_selective_admission": 23, "test_selective_vpn_range": 9,
    "test_standalone_cdn_compare": 42, "test_youtube_telemetry": 43,
    "test_desync_route_evidence": 49, "test_media_range_proof": 33,
    "test_playback_seek_replay": 46, "test_selective_probe_watch": 56,
    "test_playback_seek_flow": 57,
    "test_selective_vpn_seek": 40, "test_desync_vpn_control": 15, "test_desync_lan_control": 21,
    "test_selective_split_evidence": 76, "test_selective_off_release": 7, "test_zapret2_panel": 4,
    "test_selective_vpn_return": 31,
}, modules
print(f"AUDIT=PASS PLAYBACK_ONLY={len(parent)} TARGET={len(target)} REGRESSION={len(regression)}")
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
| PARENT | RC=0, 28/28. Ещё 63 случая исключены по `-k`. Проверка подписки подтверждает только воспроизведение. |
| TARGET | RC=0, 91/91. 28 исходных примеров и 28 отказов подтверждения перехода, пять положительных сценариев, 24 проверки недостаточных данных и шесть проверок файлов. |
| REGRESSION | RC=0, 552/552 по 16 модулям. Укажите количества по каждому. В модуле панели выбраны четыре теста. |
| AUDIT | RC=0. В JUnit совпадают идентификаторы всех 28 пар. Ноль отказов pytest, ошибок и пропусков. |

Укажите исход для основной и запасной подписок, моста sing-box, отказа очереди и перезапуска Xray. Ожидается 8,1 с на синтетической шкале времени пяти положительных примеров. Отдельно укажите результаты при ручном выключении, изменении политики, смене загрузки ОС, изменении часов, незакрытом прямом пути, отсутствии новой пробы, старом соединении плеера, FreePool, отсутствии прироста байтов в коротком окне и отсутствии перекрытия. Подтвердите отсутствие исходных имён, адресов, тегов, путей и ключей настроек в выдаче.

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

При любом исходе опубликуйте в `docs/thinkcentre-updates` одну обезличенную пару `docs/reports/p2-selective-fallback-evidence-2026-12-22-914d1a65.json` и `docs/reports/p2-selective-fallback-evidence-2026-12-22-914d1a65.md` одним коммитом. Сохраните [структуру JSON](https://github.com/1521572-lang/xgw/blob/5edd19a4fbf02cceaf5f72e702dd034f3f67396b/docs/reports/p2-selective-vpn-return-2026-12-22-48500d49.json) с `schema=1`. Для общего PASS нужны PIN, TREE, успешная изоляция, подтверждение 28 примеров на родителе, TARGET, REGRESSION, AUDIT, CLEANUP и SHUTDOWN. Недоступные входы при отсутствии ошибок дают BLOCKED.

Укажите `job_id=p2-selective-fallback-evidence-2026-12-22-914d1a65`, `candidate`, `parent`, `task_sha` коммита этой карточки и бандла, `bundle_sha256`, `candidate_tar_sha256`, `parent_tar_sha256`, `prior_report_sha=5edd19a4fbf02cceaf5f72e702dd034f3f67396b`, `prior_task_sha=4821d3b949d187c3aeb87454325e7c180381e1ad`, `archive_report_sha=3d82b624c58a83b994be010b698f3876e45f0f11`, `status`, `overall`, модель и версию обвязки. В `outcomes` и `phases` отразите фактические коды и длительности PIN, TREE, TARGET_HEADS, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, PARENT, TARGET, REGRESSION, AUDIT, CLEANUP, SHUTDOWN. Для трёх групп pytest укажите `total`, `passed`, `failed`, `errors` и `skipped`. Для всех трёх групп ожидается `rc=0`. Недоступные данные обозначьте null. Для HOST_SUDO, PRIORITY_CHANGE, UNIT_QT_RERUN, HOST_READY, HOST_RELOAD, LIVE_MEDIA и APPLY ожидается SKIPPED.

В Markdown включите полные SHA задания, кандидата, родителя и отчётов, SHA-256 бандла, candidate.tar, parent.tar, образа, кеша, JUnit, журналов групп, AUDIT и последовательного журнала. Не публикуйте пути, URL с параметрами, IP, настройки, журналы или сырые XML. Уберите только временные материалы своего задания. План и следующее ТЗ обновит разработчик.

Для нового отчёта запишите `started_at_utc`, `qemu_exit_at_utc` и `finished_at_utc` с хоста в формате `YYYY-MM-DDTHH:MM:SSZ`. После выхода QEMU и завершения всех проверок, перед коммитом в корне клона проверьте новую пару. При отсутствии запуска VM значение `qemu_exit_at_utc` равно null. Исправляйте ошибки переноса, не меняйте фактические результаты.

~~~bash
/usr/bin/python3 -I -B - "$task" <<'PY'
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

path = Path("docs/reports/p2-selective-fallback-evidence-2026-12-22-914d1a65.json")
row = json.loads(path.read_bytes())
md = path.with_suffix(".md").read_text(encoding="utf-8")
assert row["task_sha"] == sys.argv[1] and row["candidate"] == "914d1a65402b33434448bf882bbbb53b78ee0bd0"
assert row["parent"] == "48500d490f8eb66588881950d0143e9ae6e5b966" and row["prior_report_sha"] == "5edd19a4fbf02cceaf5f72e702dd034f3f67396b"
assert row["bundle_sha256"] == "5b1b1b0e4f158e20c4713ec708a2fc36948544088da714e70ea0e20815a3f6b4"
assert row["prior_task_sha"] == "4821d3b949d187c3aeb87454325e7c180381e1ad" and row["archive_report_sha"] == "3d82b624c58a83b994be010b698f3876e45f0f11"
assert row["job_id"] == path.stem and row["schema"] == 1
assert all(row[k] in md for k in ("candidate", "task_sha", "parent", "bundle_sha256", "prior_report_sha"))
if row["overall"] == "PASS":
    assert row["candidate_tar_sha256"] == "4267e4e7b3b465507386f4724ee0312da142aedbffdf2b4da309a492a8479699"
    assert row["parent_tar_sha256"] == "b3445c429776f20677aff9f9629f2a2db211c6e2a1368d381c5dc087c7e5246c"
    for label, count in (("PARENT", 28), ("TARGET", 91), ("REGRESSION", 552)):
        phase = row["phases"][label]
        assert phase["rc"] == phase["failed"] == phase["errors"] == phase["skipped"] == 0
        assert phase["total"] == phase["passed"] == count
    assert row["phases"]["AUDIT"]["rc"] == 0
def utc(key):
    return datetime.strptime(row[key], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
start, end = utc("started_at_utc"), utc("finished_at_utc")
assert start <= end <= datetime.now(timezone.utc)
if row["qemu_exit_at_utc"] is not None or row["overall"] == "PASS":
    assert start <= utc("qemu_exit_at_utc") <= end
print("PUBLIC_FIELDS=PASS")
PY
~~~
