# ThinkCentre · P2 · Одновременная проверка Selective и HTTPS через подписку

Flash, по [отчёту `340c1d4f`](https://github.com/1521572-lang/xgw/blob/340c1d4f29f8b7e5b98e0579151ced643a381fdf/docs/reports/p2-vpn-seek-verdict-2026-12-22-ebdc637a.md) принята проверка воспроизведения через штатный VPN. В T04 отдельно требуется контрольный HTTPS-запрос вне YouTube во время просмотра с включённым Selective. Проверьте [анализатор](https://github.com/1521572-lang/xgw/blob/37651e0405d4ff6e8918dd35946546333bcdc64e/docs/helpers/selective_split_evidence.py) и [синтетические данные](https://github.com/1521572-lang/xgw/blob/37651e0405d4ff6e8918dd35946546333bcdc64e/tests/test_selective_split_evidence.py) в одной одноразовой VM.

Положительный результат требует подтверждённой перемотки и 300 с воспроизведения. В раннем интервале наблюдения за плеером все подходящие потоки должны быть сопоставлены с zapret2. Внутри этого интервала проверяется короткое окно счётчиков до и после отдельного запроса. Для одного сокета плеера нужны суммарно не менее 32 КиБ прироста в замерах, пересекающих время запроса. Контроль должен успешно завершить HTTPS и однозначно совпасть с записью http-in для example.org на выходе подписки. Нужен рост обоих счётчиков именно этого выхода и zapret2. FreePool, прямой выход и фоновый рост на другом сервере не подтверждают маршрут подписки.

**Только pytest в VM.** Запрос и сетевая обвязка заменены в тестах. Не запускать настоящий `sample --live`, сценарий шлюза, плеер, curl, Xray, zapret2 или чтение частных журналов. В регрессии проверяется управляющая часть сценария VPN с подменами служб и сети. Успех на синтетических данных не закрывает полевой T04/T12.

На хосте разрешены работа с тестовым клоном, дисками и VM, сверка контрольных сумм и публикация одного обезличенного отчёта. Без sudo, изменения приоритета или класса планирования QEMU. Не обращаться к рабочему XGW, панели, настройкам, трафику, журналам и systemd хоста. Все тесты запускает Flash от обычного пользователя в одноразовой Ubuntu 24.04 VM без сети. Сборку, переустановку, перезапуск, слияние и выпуск не выполнять. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Успешная регрессия не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-selective-split-control-2026-12-22-37651e04` |
| Предыдущий отчёт и ТЗ | `340c1d4f29f8b7e5b98e0579151ced643a381fdf` и `b4e98bf99054f5c84313641976b1ecf06025d8e1` |
| Кандидат и родитель | `37651e0405d4ff6e8918dd35946546333bcdc64e` и `ebdc637a075587db0bcf46478e24a21bc155e346` |
| Ветка бандла | `refs/heads/codex/selective-split-control-20261222` |
| Бандл | `docs/handoff/artifacts/xgw-p2-selective-split-control.bundle` |
| SHA-256 бандла | `40026874a679cfda3cf50a0433eebe4bb0afb3f2435a98d6a423f0dcec4001c6` |
| SHA-256 candidate.tar | `ce58f52a95a10987a757e68e1f30234f54f24ae6dd217b688b4ff992b0f7137b` |
| SHA-256 parent.tar | `af8c52112ba787f628299a099595327f75c8ca3f9e9984b0aad9183f77fdb39a` |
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
code=37651e0405d4ff6e8918dd35946546333bcdc64e
parent=ebdc637a075587db0bcf46478e24a21bc155e346
accepted=2c511d828a6972327407b59480b124e3420a3794
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=340c1d4f29f8b7e5b98e0579151ced643a381fdf
ref=refs/heads/codex/selective-split-control-20261222
card=docs/handoff/P2-SELECTIVE-SPLIT-CONTROL-THINKCENTRE-2026-12-22.md
bundle=docs/handoff/artifacts/xgw-p2-selective-split-control.bundle
pin=$(mktemp -d /var/tmp/xgw-split-control.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^")" = 343a750bf4d07c76213bf071b70f3e186e48bdeb
test "$(git rev-parse "$report^^")" = b4e98bf99054f5c84313641976b1ecf06025d8e1
pair=docs/reports/p2-vpn-seek-verdict-2026-12-22-ebdc637a
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" | sha256sum | grep -Fx 'a16663e6be68582924054e3033d2580dc623a5790a64ce1af198a8c9c15b5fe8  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '23a73c4a66b6f13dcfc86147ba2a35280d56cce35d0208b34cbd31f0efe8b39c  -'
git show b4e98bf99054f5c84313641976b1ecf06025d8e1:docs/handoff/P2-VPN-SEEK-VERDICT-THINKCENTRE-2026-12-22.md | sha256sum | grep -Fx 'ce06094ac13ec1060dd50e291381407edaedff6b26d241d6d4ef867e76385346  -'
git show b4e98bf99054f5c84313641976b1ecf06025d8e1:docs/handoff/artifacts/xgw-p2-vpn-seek-verdict.bundle | sha256sum | grep -Fx 'ddff324addf484368e75e9c07874fcdbf01e83ef27e5797e69d5d95bee1b3fd1  -'
git merge-base --is-ancestor 3d82b624c58a83b994be010b698f3876e45f0f11 "$report"
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md | sha256sum | grep -Fx '0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c  -'
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.json | sha256sum | grep -Fx '0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 40026874a679cfda3cf50a0433eebe4bb0afb3f2435a98d6a423f0dcec4001c6 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
diff - "$pin/changed" <<'CHANGED'
docs/helpers/selective_flow_evidence.py
docs/helpers/selective_split_evidence.py
tests/test_selective_split_evidence.py
CHANGED
git diff --exit-code "$accepted" "$code" -- src
git show "$code:tests/test_selective_split_evidence.py" | sha256sum | grep -Fx 'cda45cd6492433e2af2b36f7dff7fadb96bc881a8931d0d3b2aa4fbffd7ad11f  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/input/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' ce58f52a95a10987a757e68e1f30234f54f24ae6dd217b688b4ff992b0f7137b candidate.tar >"$pin/input/sources.sha256"
printf '%s  %s\n' af8c52112ba787f628299a099595327f75c8ca3f9e9984b0aad9183f77fdb39a parent.tar >>"$pin/input/sources.sha256"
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

По `TREE.json` ожидаются `ok=true`, 710/710 входов и пустые added/removed/changed относительно `2c511d82`. История 0/13 от принятого архива и 0/38 от `30bff0ad`. При изменении голов отметьте `TARGET_HEADS=CHANGED` и продолжите на закреплённых SHA. До создания диска сверьте `sources.sha256`, наличие `shutdown.py` и контрольные суммы из каталога кеша. Сохраните первый результат каждого этапа.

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
printf '%s  %s\n' ce58f52a95a10987a757e68e1f30234f54f24ae6dd217b688b4ff992b0f7137b "$XGW_INPUT_DIR/candidate.tar" \
    af8c52112ba787f628299a099595327f75c8ca3f9e9984b0aad9183f77fdb39a "$XGW_INPUT_DIR/parent.tar" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-split-control.XXXXXXXX)
mkdir -m 700 -- "$work/parent"
tar -xf "$XGW_INPUT_DIR/parent.tar" -C "$work/parent"
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
sha256sum --strict -c - <<'FILES'
98e2b92e67a7b48ac832b976be05231cec0917b733f80109d23d26ce09133f70  docs/helpers/selective_flow_evidence.py
e4ff748244a25a77945bc407c5b2dc26f2e57de0db006db511759165aa1b053c  docs/helpers/selective_split_evidence.py
cda45cd6492433e2af2b36f7dff7fadb96bc881a8931d0d3b2aa4fbffd7ad11f  tests/test_selective_split_evidence.py
FILES
(cd "$work/parent" && sha256sum --strict -c - <<'FILES'
e7beb287ba1377be39315eed1a3e7776ca0d61a964d34f1ffa64396eab4d7244  docs/helpers/selective_flow_evidence.py
FILES
)
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
target=tests/test_selective_split_evidence.py
test ! -e "$work/parent/$target"
install -m 0400 -- "$target" "$work/parent/$target"
cmp -- "$target" "$work/parent/$target"
~~~

## C. Прежняя проверка плеера и совместная проверка в той же VM

В PARENT используется только новый файл тестов поверх неизменённого родителя. Ожидается подтверждение видеопотока в 20 случаях. Это проверяет границу прежнего критерия. Для тех же данных совместная проверка кандидата должна отклонить общий результат. После первого результата продолжайте независимые группы. Без автоматических повторов.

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
run_seek_checks PARENT "$work/parent" "$target" -k test_media_alone_does_not_check_ordinary_https
run_seek_checks TARGET "$work/src" "$target"
run_seek_checks REGRESSION "$work/src" tests/test_selective_admission.py \
    tests/test_selective_vpn_range.py tests/test_standalone_cdn_compare.py \
    tests/test_youtube_telemetry.py tests/test_desync_route_evidence.py \
    tests/test_media_range_proof.py tests/test_playback_seek_replay.py \
    tests/test_selective_probe_watch.py tests/test_playback_seek_flow.py \
    tests/test_selective_vpn_seek.py tests/test_desync_vpn_control.py tests/test_desync_lan_control.py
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
assert groups == {"test_media_alone_does_not_check_ordinary_https": 20}, groups
assert len(parent) == 20 and parent < target and len(target) == 76
assert Counter(name.split("[", 1)[0] for _, name in target - parent) == {
    "test_control_rejects_false_split": 20,
    "test_split_requires_media_and_one_subscription": 4,
    "test_bad_windows_or_files_cannot_pass": 21,
    "test_sample_is_bounded_and_private": 7,
    "test_sample_guards_run_before_request": 4,
}
def cases(rows, prefix):
    return {name.split("[", 1)[1] for _, name in rows if name.startswith(prefix + "[")}
assert cases(parent, "test_media_alone_does_not_check_ordinary_https") == cases(
    target, "test_control_rejects_false_split")
modules = Counter(cls.split(".")[-1] for cls, _ in regression)
assert len(regression) == 434 and modules == {
    "test_selective_admission": 23, "test_selective_vpn_range": 9,
    "test_standalone_cdn_compare": 42, "test_youtube_telemetry": 43,
    "test_desync_route_evidence": 49, "test_media_range_proof": 33,
    "test_playback_seek_replay": 46, "test_selective_probe_watch": 56,
    "test_playback_seek_flow": 57,
    "test_selective_vpn_seek": 40, "test_desync_vpn_control": 15, "test_desync_lan_control": 21,
}, modules
print(f"AUDIT=PASS MEDIA_ONLY={len(parent)} TARGET={len(target)} REGRESSION={len(regression)}")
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
| PARENT | RC=0, 20/20, ещё 56 исключено по `-k`. Прежний анализатор подтверждает маршрут плеера отдельно. |
| TARGET | RC=0, 76/76. Сохранены 20 прежних проверок. Для каждого из этих примеров подтверждение разделения маршрутов отклонено. Ещё четыре положительных примера, 21 проверка непригодных окон или файлов, семь имитаций запроса и четыре проверки условий запуска. |
| REGRESSION | RC=0, 434/434 по двенадцати модулям. Ранее принятые 358 и 40 случаев плюс 15 VPN и 21 LAN на синтетических данных. Укажите количество по каждому. |
| AUDIT | RC=0, проверены имена и состав групп, попарное совпадение 20 исходных случаев и 20 отказов совместной проверки. Ноль отказов pytest, ошибок и пропусков. |

Укажите отдельно исходы для основной и запасной подписок, моста sing-box, FreePool, прямого выхода, неоднозначной записи, роста счётчиков только на другом выходе, разнесённых по времени запросов и пересечения только на один байт. Укажите результаты при достижении 512 строк в коротком журнале и 5000 строк в общем, при смене конфигурации и недостаточных правах приватности. Проверьте, что при подменённом запросе в отчёте нет адресов, локального порта, исходных тегов и тела ответа. Измеряется пересечение интервалов, точное время отдельных пакетов по этим данным неизвестно.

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

При любом исходе опубликуйте в `docs/thinkcentre-updates` одну обезличенную пару `docs/reports/p2-selective-split-control-2026-12-22-37651e04.json` и `docs/reports/p2-selective-split-control-2026-12-22-37651e04.md` одним коммитом. Сохраните [структуру JSON](https://github.com/1521572-lang/xgw/blob/340c1d4f29f8b7e5b98e0579151ced643a381fdf/docs/reports/p2-vpn-seek-verdict-2026-12-22-ebdc637a.json) с `schema=1`. Для общего PASS нужны PIN, TREE, успешная изоляция, подтверждение 20 случаев на родителе, TARGET, REGRESSION, AUDIT, CLEANUP и SHUTDOWN. Недоступные входы при отсутствии ошибок дают BLOCKED.

Укажите `job_id=p2-selective-split-control-2026-12-22-37651e04`, `candidate`, `parent`, `task_sha` коммита этой карточки и бандла, `bundle_sha256`, `candidate_tar_sha256`, `parent_tar_sha256`, `prior_report_sha=340c1d4f29f8b7e5b98e0579151ced643a381fdf`, `prior_task_sha=b4e98bf99054f5c84313641976b1ecf06025d8e1`, `archive_report_sha=3d82b624c58a83b994be010b698f3876e45f0f11`, `status`, `overall`, модель и версию обвязки. В `outcomes` и `phases` отразите фактические коды и длительности PIN, TREE, TARGET_HEADS, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, PARENT, TARGET, REGRESSION, AUDIT, CLEANUP, SHUTDOWN. Для трёх групп pytest укажите `total`, `passed`, `failed`, `errors` и `skipped`. Во всех трёх группах ожидается `rc=0`. Недоступные данные обозначьте null. Для HOST_SUDO, PRIORITY_CHANGE, UNIT_QT_RERUN, HOST_READY, HOST_RELOAD, LIVE_MEDIA и APPLY ожидается SKIPPED.

В Markdown включите полные SHA задания, кандидата, родителя и отчётов, SHA-256 бандла, candidate.tar, parent.tar, образа, кеша, JUnit, журналов групп, AUDIT и последовательного журнала. Не публикуйте пути, URL с параметрами, IP, настройки, журналы или сырые XML. Уберите только временные материалы своего задания. План и следующее ТЗ обновит разработчик.

Для нового отчёта запишите `started_at_utc`, `qemu_exit_at_utc` и `finished_at_utc` с хоста в формате `YYYY-MM-DDTHH:MM:SSZ`. После выхода QEMU и завершения всех проверок, перед коммитом в корне клона проверьте новую пару. При отсутствии запуска VM значение `qemu_exit_at_utc` равно null. Исправляйте ошибки переноса, не меняйте фактические результаты.

~~~bash
/usr/bin/python3 -I -B - "$task" <<'PY'
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

path = Path("docs/reports/p2-selective-split-control-2026-12-22-37651e04.json")
row = json.loads(path.read_bytes())
md = path.with_suffix(".md").read_text(encoding="utf-8")
assert row["task_sha"] == sys.argv[1] and row["candidate"] == "37651e0405d4ff6e8918dd35946546333bcdc64e"
assert row["parent"] == "ebdc637a075587db0bcf46478e24a21bc155e346" and row["prior_report_sha"] == "340c1d4f29f8b7e5b98e0579151ced643a381fdf"
assert row["bundle_sha256"] == "40026874a679cfda3cf50a0433eebe4bb0afb3f2435a98d6a423f0dcec4001c6"
assert row["prior_task_sha"] == "b4e98bf99054f5c84313641976b1ecf06025d8e1" and row["archive_report_sha"] == "3d82b624c58a83b994be010b698f3876e45f0f11"
assert row["job_id"] == path.stem and row["schema"] == 1
assert all(row[k] in md for k in ("candidate", "task_sha", "parent", "bundle_sha256", "prior_report_sha"))
if row["overall"] == "PASS":
    assert row["candidate_tar_sha256"] == "ce58f52a95a10987a757e68e1f30234f54f24ae6dd217b688b4ff992b0f7137b"
    assert row["parent_tar_sha256"] == "af8c52112ba787f628299a099595327f75c8ca3f9e9984b0aad9183f77fdb39a"
    for label, count in (("PARENT", 20), ("TARGET", 76), ("REGRESSION", 434)):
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
