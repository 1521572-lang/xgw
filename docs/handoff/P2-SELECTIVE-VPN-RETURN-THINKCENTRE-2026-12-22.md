# ThinkCentre · P2 · Проверка возврата на подписку VPN

Flash, по [отчёту `b9c6b72f`](https://github.com/1521572-lang/xgw/blob/b9c6b72f1027eaba4220bce215090e1e68b690a2/docs/reports/p2-selective-split-control-2026-12-22-37651e04.md) принята синтетическая проверка одновременного просмотра через Selective и HTTPS через подписку. Теперь проверьте вторую часть T04 в одной одноразовой VM. [Сценарий VPN](https://github.com/1521572-lang/xgw/blob/48500d490f8eb66588881950d0143e9ae6e5b966/docs/helpers/selective_vpn_seek.sh) должен исключить преждевременный успех в момент восстановления маршрута и отличать подписку от бесплатного пула на том же ядре.

При `mode=state=off` панель ещё может показывать `gateway_route=vpn_restoring`. [Проверка состояния](https://github.com/1521572-lang/xgw/blob/48500d490f8eb66588881950d0143e9ae6e5b966/docs/helpers/selective_admission.py) должна дождаться завершения перехода без повторной команды выключения. Для допуска и начала воспроизведения требуется согласованное исходное состояние. Для [подтверждения маршрута](https://github.com/1521572-lang/xgw/blob/48500d490f8eb66588881950d0143e9ae6e5b966/docs/helpers/selective_flow_evidence.py) каждого сопоставленного медиапотока нужны выход подписки и рост его счётчиков в обе стороны. Сохраняются условия отсутствия клиентского правила, перемотки на 480 с и воспроизведения 300 с. Сокеты подтверждаются только в раннем окне наблюдения.

**В VM только синтетические данные.** Используйте [тесты](https://github.com/1521572-lang/xgw/blob/48500d490f8eb66588881950d0143e9ae6e5b966/tests/test_selective_vpn_return.py) со встроенными подменами служб и сети. Не запускайте сценарий шлюза напрямую, `sample --live`, плеер, curl, Xray, zapret2, команды переключения или чтение настоящих журналов. Это проверка условий приёмки. Автоматический fallback и воспроизведение на рабочем шлюзе остаются открытыми.

На хосте разрешены работа с тестовым клоном, дисками и VM, сверка контрольных сумм и публикация одного обезличенного отчёта. Без sudo, изменения приоритета или класса планирования QEMU. Не обращаться к рабочему XGW, панели, настройкам, трафику, журналам и systemd хоста. Все тесты запускает Flash от обычного пользователя в одноразовой Ubuntu 24.04 VM без сети. Сборку, переустановку, перезапуск, слияние и выпуск не выполнять. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Успешная регрессия не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-selective-vpn-return-2026-12-22-48500d49` |
| Предыдущий отчёт и ТЗ | `b9c6b72f1027eaba4220bce215090e1e68b690a2` и `35add20e9934339744b0765e5b476b5e6334e3c9` |
| Кандидат и родитель | `48500d490f8eb66588881950d0143e9ae6e5b966` и `37651e0405d4ff6e8918dd35946546333bcdc64e` |
| Ветка бандла | `refs/heads/codex/selective-vpn-return-20261222` |
| Бандл | `docs/handoff/artifacts/xgw-p2-selective-vpn-return.bundle` |
| SHA-256 бандла | `a0aeef736979b6651e72e021ec4b381aa1a6421c4c094ce15b74f602e20ae1c0` |
| SHA-256 candidate.tar | `b3445c429776f20677aff9f9629f2a2db211c6e2a1368d381c5dc087c7e5246c` |
| SHA-256 parent.tar | `ce58f52a95a10987a757e68e1f30234f54f24ae6dd217b688b4ff992b0f7137b` |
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
code=48500d490f8eb66588881950d0143e9ae6e5b966
parent=37651e0405d4ff6e8918dd35946546333bcdc64e
accepted=2c511d828a6972327407b59480b124e3420a3794
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=b9c6b72f1027eaba4220bce215090e1e68b690a2
ref=refs/heads/codex/selective-vpn-return-20261222
card=docs/handoff/P2-SELECTIVE-VPN-RETURN-THINKCENTRE-2026-12-22.md
bundle=docs/handoff/artifacts/xgw-p2-selective-vpn-return.bundle
pin=$(mktemp -d /var/tmp/xgw-vpn-return.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^")" = 92beaf6abc647277eff1587d8b118c4cfe3f736d
test "$(git rev-parse "$report^^")" = 35add20e9934339744b0765e5b476b5e6334e3c9
pair=docs/reports/p2-selective-split-control-2026-12-22-37651e04
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" | sha256sum | grep -Fx 'e901dadadbb8066cb9ab5fb407937ce12093da4c46c1bd14cfe040ca0922db0d  -'
git show "$report:$pair.json" | sha256sum | grep -Fx 'ed0c399cccf95670aa210e614f797e8308d1f252a821795eb0a7dc3a94b8ca39  -'
git show 35add20e9934339744b0765e5b476b5e6334e3c9:docs/handoff/P2-SELECTIVE-SPLIT-CONTROL-THINKCENTRE-2026-12-22.md | sha256sum | grep -Fx '2708971fdef5bcaa6726c3297fc3f12a95e30073f5ff88a5698ab975b6ab4814  -'
git show 35add20e9934339744b0765e5b476b5e6334e3c9:docs/handoff/artifacts/xgw-p2-selective-split-control.bundle | sha256sum | grep -Fx '40026874a679cfda3cf50a0433eebe4bb0afb3f2435a98d6a423f0dcec4001c6  -'
git merge-base --is-ancestor 3d82b624c58a83b994be010b698f3876e45f0f11 "$report"
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md | sha256sum | grep -Fx '0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c  -'
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.json | sha256sum | grep -Fx '0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' a0aeef736979b6651e72e021ec4b381aa1a6421c4c094ce15b74f602e20ae1c0 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
diff - "$pin/changed" <<'CHANGED'
docs/helpers/selective_admission.py
docs/helpers/selective_flow_evidence.py
docs/helpers/selective_vpn_seek.sh
tests/test_selective_admission.py
tests/test_selective_vpn_return.py
CHANGED
git diff --exit-code "$accepted" "$code" -- src
git show "$code:tests/test_selective_vpn_return.py" | sha256sum | grep -Fx 'c35f11bcef45f306ff0245367ab38129ac2fe8aafb8ac4e64c6c0fa1a8f59b5d  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/input/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' b3445c429776f20677aff9f9629f2a2db211c6e2a1368d381c5dc087c7e5246c candidate.tar >"$pin/input/sources.sha256"
printf '%s  %s\n' ce58f52a95a10987a757e68e1f30234f54f24ae6dd217b688b4ff992b0f7137b parent.tar >>"$pin/input/sources.sha256"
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

По `TREE.json` ожидаются `ok=true`, 710/710 входов и пустые added/removed/changed относительно `2c511d82`. История 0/14 от принятого архива и 0/39 от `30bff0ad`. При изменении голов отметьте `TARGET_HEADS=CHANGED` и продолжите на закреплённых SHA. До создания диска сверьте `sources.sha256`, наличие `shutdown.py` и контрольные суммы из каталога кеша. Сохраните первый результат каждого этапа.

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
printf '%s  %s\n' b3445c429776f20677aff9f9629f2a2db211c6e2a1368d381c5dc087c7e5246c "$XGW_INPUT_DIR/candidate.tar" \
    ce58f52a95a10987a757e68e1f30234f54f24ae6dd217b688b4ff992b0f7137b "$XGW_INPUT_DIR/parent.tar" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-vpn-return.XXXXXXXX)
mkdir -m 700 -- "$work/parent"
tar -xf "$XGW_INPUT_DIR/parent.tar" -C "$work/parent"
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
sha256sum --strict -c - <<'FILES'
94922126828b9224f4a0b75d547c9cbb541b60ff42effdf439b5ddc632cab89c  docs/helpers/selective_admission.py
925792670deef4dd3ea54ffd86477fccaa70884973bd4131a3cc682a2f845b64  docs/helpers/selective_flow_evidence.py
c94e863b941bc93d488ac61470df4970f240209d21ac7de3fcfe45e73f92be84  docs/helpers/selective_vpn_seek.sh
df19f2676e6811102a6048966b18ed4f5f5036e1043dbf90c382bdb80bedf069  tests/test_selective_admission.py
c35f11bcef45f306ff0245367ab38129ac2fe8aafb8ac4e64c6c0fa1a8f59b5d  tests/test_selective_vpn_return.py
FILES
(cd "$work/parent" && sha256sum --strict -c - <<'FILES'
5676ffed97c6b06e1507f0456fd2091011a3ede974f49ad6d8e1d08147a6df2a  docs/helpers/selective_admission.py
98e2b92e67a7b48ac832b976be05231cec0917b733f80109d23d26ce09133f70  docs/helpers/selective_flow_evidence.py
8d0c5dd251a7e093c0e295db7aaea39e68bd1cd1fb386534d1076ef2ea7adbcc  docs/helpers/selective_vpn_seek.sh
43aefa38ec4787c4a492d91bf3731d5771c8672786717bc21e55a2f51d398d60  tests/test_selective_admission.py
FILES
)
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
target=tests/test_selective_vpn_return.py
test ! -e "$work/parent/$target"
install -m 0400 -- "$target" "$work/parent/$target"
cmp -- "$target" "$work/parent/$target"
~~~

## C. Воспроизведение ошибки и проверка исправления

На родителе заменяется только состав тестов добавлением одного нового файла. В десяти случаях ожидается ложный успех сценария. Код процесса Bash равен 0 при ожидаемом 2, поэтому pytest должен вернуть 1. Для кандидата все эти проверки должны пройти. После первого результата продолжайте независимые группы. Без автоматических повторов.

~~~bash
set -euo pipefail
bash -n "$work/parent/docs/helpers/selective_vpn_seek.sh"
bash -n "$work/src/docs/helpers/selective_vpn_seek.sh"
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
    -k 'test_reject_premature_return or test_reject_unqualified_vpn'
run_seek_checks TARGET "$work/src" "$target"
run_seek_checks REGRESSION "$work/src" tests/test_selective_admission.py \
    tests/test_selective_vpn_range.py tests/test_standalone_cdn_compare.py \
    tests/test_youtube_telemetry.py tests/test_desync_route_evidence.py \
    tests/test_media_range_proof.py tests/test_playback_seek_replay.py \
    tests/test_selective_probe_watch.py tests/test_playback_seek_flow.py \
    tests/test_selective_vpn_seek.py tests/test_desync_vpn_control.py tests/test_desync_lan_control.py \
    tests/test_selective_split_evidence.py tests/test_selective_off_release.py \
    tests/test_zapret2_panel.py::test_whole_gateway_standalone_is_revision_bound_and_return_is_pending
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
            assert failure is not None and "assert 0 == 2" in failure.get("message", ""), t.attrib
        else:
            assert failure is None, t.attrib
    return names

parent = read("PARENT")
target = read("TARGET")
regression = read("REGRESSION")
groups = Counter(name.split("[", 1)[0] for _, name in parent)
assert groups == {"test_reject_premature_return": 6, "test_reject_unqualified_vpn": 4}, groups
assert len(parent) == 10 and parent < target and len(target) == 31
assert Counter(name.split("[", 1)[0] for _, name in target - parent) == {
    "test_generic_vpn_is_unchanged": 4,
    "test_subscription_evidence": 3,
    "test_no_admission_while_restoring": 2,
    "test_disable_waits_without_reposting": 6,
    "test_active_cdn_does_not_override_routing": 3,
    "test_standalone_requires_consistent_route": 3,
}
modules = Counter(cls.split(".")[-1] for cls, _ in regression)
assert len(regression) == 518 and modules == {
    "test_selective_admission": 23, "test_selective_vpn_range": 9,
    "test_standalone_cdn_compare": 42, "test_youtube_telemetry": 43,
    "test_desync_route_evidence": 49, "test_media_range_proof": 33,
    "test_playback_seek_replay": 46, "test_selective_probe_watch": 56,
    "test_playback_seek_flow": 57,
    "test_selective_vpn_seek": 40, "test_desync_vpn_control": 15, "test_desync_lan_control": 21,
    "test_selective_split_evidence": 76, "test_selective_off_release": 7, "test_zapret2_panel": 1,
}, modules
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
| PARENT | RC=1, 10 ожидаемых отказов `assert 0 == 2`, ещё 21 случай исключён через `-k`. Шесть противоречивых статусов и четыре ложных подтверждения подписки. |
| TARGET | RC=0, 31/31. Все десять сценариев исправлены. Ещё четыре проверки совместимости, три положительных выхода, два запрета начала, шесть проверок завершения, три проверки CDN и три проверки статуса standalone. |
| REGRESSION | RC=0, 518/518 по 15 модулям. Приведите количества по каждому. В модуле панели выбран один тест. |
| AUDIT | RC=0. Имена десяти воспроизведённых случаев совпадают с прошедшими в TARGET. Ноль неожиданных отказов, ошибок и пропусков. |

Укажите отдельно исходы для `vpn-before` и `vpn-after`, сохранение завершающих проверок, запрет запуска плеера при незавершённом возврате и реакцию на истечение 55 с и смену ревизии. Для обоих исходных режимов подтвердите ровно один имитированный POST на выключение. Укажите результаты для Xray, моста sing-box, запасной подписки, FreePool, неизвестного тега, отсутствующего или неподвижного счётчика при активном втором выходе. Общая диагностика `--expect-route vpn` сохраняет прежний смысл. Строгий вариант `subscription` должен отвергнуть эти четыре отрицательных случая с `SUBSCRIPTION_UNCONFIRMED` без вывода адресов и тегов.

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

При любом исходе опубликуйте в `docs/thinkcentre-updates` одну обезличенную пару `docs/reports/p2-selective-vpn-return-2026-12-22-48500d49.json` и `docs/reports/p2-selective-vpn-return-2026-12-22-48500d49.md` одним коммитом. Сохраните [структуру JSON](https://github.com/1521572-lang/xgw/blob/b9c6b72f1027eaba4220bce215090e1e68b690a2/docs/reports/p2-selective-split-control-2026-12-22-37651e04.json) с `schema=1`. Для общего PASS нужны PIN, TREE, успешная изоляция, воспроизведение десяти ложных успехов на родителе, TARGET, REGRESSION, AUDIT, CLEANUP и SHUTDOWN. Недоступные входы при отсутствии ошибок дают BLOCKED.

Укажите `job_id=p2-selective-vpn-return-2026-12-22-48500d49`, `candidate`, `parent`, `task_sha` коммита этой карточки и бандла, `bundle_sha256`, `candidate_tar_sha256`, `parent_tar_sha256`, `prior_report_sha=b9c6b72f1027eaba4220bce215090e1e68b690a2`, `prior_task_sha=35add20e9934339744b0765e5b476b5e6334e3c9`, `archive_report_sha=3d82b624c58a83b994be010b698f3876e45f0f11`, `status`, `overall`, модель и версию обвязки. В `outcomes` и `phases` отразите фактические коды и длительности PIN, TREE, TARGET_HEADS, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, PARENT, TARGET, REGRESSION, AUDIT, CLEANUP, SHUTDOWN. Для трёх групп pytest укажите `total`, `passed`, `failed`, `errors` и `skipped`. Для PARENT ожидается `rc=1` и десять отказов, для TARGET и REGRESSION ожидается `rc=0`. Недоступные данные обозначьте null. Для HOST_SUDO, PRIORITY_CHANGE, UNIT_QT_RERUN, HOST_READY, HOST_RELOAD, LIVE_MEDIA и APPLY ожидается SKIPPED.

В Markdown включите полные SHA задания, кандидата, родителя и отчётов, SHA-256 бандла, candidate.tar, parent.tar, образа, кеша, JUnit, журналов групп, AUDIT и последовательного журнала. Не публикуйте пути, URL с параметрами, IP, настройки, журналы или сырые XML. Уберите только временные материалы своего задания. План и следующее ТЗ обновит разработчик.

Для нового отчёта запишите `started_at_utc`, `qemu_exit_at_utc` и `finished_at_utc` с хоста в формате `YYYY-MM-DDTHH:MM:SSZ`. После выхода QEMU и завершения всех проверок, перед коммитом в корне клона проверьте новую пару. При отсутствии запуска VM значение `qemu_exit_at_utc` равно null. Исправляйте ошибки переноса, не меняйте фактические результаты.

~~~bash
/usr/bin/python3 -I -B - "$task" <<'PY'
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

path = Path("docs/reports/p2-selective-vpn-return-2026-12-22-48500d49.json")
row = json.loads(path.read_bytes())
md = path.with_suffix(".md").read_text(encoding="utf-8")
assert row["task_sha"] == sys.argv[1] and row["candidate"] == "48500d490f8eb66588881950d0143e9ae6e5b966"
assert row["parent"] == "37651e0405d4ff6e8918dd35946546333bcdc64e" and row["prior_report_sha"] == "b9c6b72f1027eaba4220bce215090e1e68b690a2"
assert row["bundle_sha256"] == "a0aeef736979b6651e72e021ec4b381aa1a6421c4c094ce15b74f602e20ae1c0"
assert row["prior_task_sha"] == "35add20e9934339744b0765e5b476b5e6334e3c9" and row["archive_report_sha"] == "3d82b624c58a83b994be010b698f3876e45f0f11"
assert row["job_id"] == path.stem and row["schema"] == 1
assert all(row[k] in md for k in ("candidate", "task_sha", "parent", "bundle_sha256", "prior_report_sha"))
if row["overall"] == "PASS":
    assert row["candidate_tar_sha256"] == "b3445c429776f20677aff9f9629f2a2db211c6e2a1368d381c5dc087c7e5246c"
    assert row["parent_tar_sha256"] == "ce58f52a95a10987a757e68e1f30234f54f24ae6dd217b688b4ff992b0f7137b"
    parent = row["phases"]["PARENT"]
    assert parent["rc"] == 1 and parent["total"] == parent["failed"] == 10
    assert parent["passed"] == parent["errors"] == parent["skipped"] == 0
    for label, count in (("TARGET", 31), ("REGRESSION", 518)):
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
