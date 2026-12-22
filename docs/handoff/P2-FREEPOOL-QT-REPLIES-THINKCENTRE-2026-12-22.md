# ThinkCentre · P2 · Ответившие серверы бесплатного пула в Qt

Flash, по [отчёту `e106900d`](https://github.com/1521572-lang/xgw/blob/e106900dec2a6ea6929e0809b4dd08400edd8060/docs/reports/p2-selective-day-coverage-2026-12-22-9bbed817.md) принят анализ полноты виртуального дня. Полевые этапы T04 и T12 остаются открытыми. Следующее независимое задание относится к каталогу бесплатных серверов. Проверьте [общую модель](https://github.com/1521572-lang/xgw/blob/1d414302dc31b44a379a5fec536748c02f7b9a9a/src/xgw/gui/listing.py), [раздел «Серверы»](https://github.com/1521572-lang/xgw/blob/1d414302dc31b44a379a5fec536748c02f7b9a9a/src/xgw/gui/pages.py), [каталог боковой панели](https://github.com/1521572-lang/xgw/blob/1d414302dc31b44a379a5fec536748c02f7b9a9a/vpn_ui/xgw/catalog.py) и [новые проверки](https://github.com/1521572-lang/xgw/blob/1d414302dc31b44a379a5fec536748c02f7b9a9a/tests/test_gui_pool_replies.py).

«Отвечают» показывает положительную конечную задержку от шлюза. Подходит ответ ядра с `alive=true` при возрасте сводки не более 90 с либо собственная проверка шлюза `OK` или `SLOW` за 3 часа. Если ядро явно сообщает об отказе, предыдущий успех не используется. Поиск по имени или коду страны и сортировка по задержке внутри источника сохраняют исходные правила допуска к трафику. «Все» открывает полный каталог с прежним ограничением в 300 видимых карточек на источник и поиском по всему списку.

**Проверка из исходников только в VM.** Использовать синтетические данные, Qt offscreen и демо-панель на loopback гостя для регрессии. Без внешнего трафика, загрузки списков, проб реальных серверов и изменения маршрутов. Сведения о числе живых узлов на рабочей машине из этих тестов вывести нельзя. Принятый ранее архив `efb08763…` собран до изменений Qt. Для будущей установки обновлённого интерфейса понадобится отдельная сборка и приёмка архива.

На хосте разрешены работа с тестовым клоном, дисками и VM, сверка контрольных сумм и публикация одного обезличенного отчёта. Без sudo, изменения приоритета или класса планирования QEMU. Не обращаться к рабочему XGW, панели, настройкам, трафику, журналам и systemd хоста. Все тесты запускает Flash от обычного пользователя в одноразовой Ubuntu 24.04 VM без сети. Сборку, переустановку, перезапуск, слияние и выпуск не выполнять. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Успешная регрессия не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-freepool-qt-replies-2026-12-22-1d414302` |
| Предыдущий отчёт и ТЗ | `e106900dec2a6ea6929e0809b4dd08400edd8060` и `0293c8b2cd9ac9f79e09f60f1d2f6ea7c39cbf2a` |
| Кандидат и родитель | `1d414302dc31b44a379a5fec536748c02f7b9a9a` и `9bbed8171543eea93450debc19a7aa0571e200e2` |
| Ветка бандла | `refs/heads/codex/freepool-qt-replies-20261222` |
| Бандл | `docs/handoff/artifacts/xgw-p2-freepool-qt-replies.bundle` |
| SHA-256 бандла | `2915b1705068013f6700cc36b880bcb23ce769714f412058df5f448b91aa6e1a` |
| SHA-256 candidate.tar | `3f34280d5fdf877e371e8f99a3d53440090bdfac0dcc9342f37f5b7438d06138` |
| SHA-256 parent.tar | `47921662da29ea98f9cbe64c05c2601b9347d550a500c26077f2281bd4bb4766` |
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
code=1d414302dc31b44a379a5fec536748c02f7b9a9a
parent=9bbed8171543eea93450debc19a7aa0571e200e2
accepted=2c511d828a6972327407b59480b124e3420a3794
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=e106900dec2a6ea6929e0809b4dd08400edd8060
ref=refs/heads/codex/freepool-qt-replies-20261222
card=docs/handoff/P2-FREEPOOL-QT-REPLIES-THINKCENTRE-2026-12-22.md
bundle=docs/handoff/artifacts/xgw-p2-freepool-qt-replies.bundle
pin=$(mktemp -d /var/tmp/xgw-qt-replies.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^")" = dcd7a13486f7c8a35b128bdbd272d3d10a28962a
test "$(git rev-parse "$report^^")" = 0293c8b2cd9ac9f79e09f60f1d2f6ea7c39cbf2a
pair=docs/reports/p2-selective-day-coverage-2026-12-22-9bbed817
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" | sha256sum | grep -Fx '643fc6556fa184ce47f89bd2a251654b19bfeebcbd800583a79700c5f8c22049  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '30ca93f06e532dcc45e97062ce0fb6b07b5e4211456d02760cf033a903fa5eaf  -'
git show 0293c8b2cd9ac9f79e09f60f1d2f6ea7c39cbf2a:docs/handoff/P2-SELECTIVE-DAY-COVERAGE-THINKCENTRE-2026-12-22.md | sha256sum | grep -Fx '435e24fe23c2ee35d73284fc0b548aa97eca0e4a3e78a10f2ee2a788417d9a3d  -'
git show 0293c8b2cd9ac9f79e09f60f1d2f6ea7c39cbf2a:docs/handoff/artifacts/xgw-p2-selective-day-coverage.bundle | sha256sum | grep -Fx '2b2a3f365adf8ebea14467d51c2a1332e9374bb92ebb160de83b7e873887b637  -'
git merge-base --is-ancestor 3d82b624c58a83b994be010b698f3876e45f0f11 "$report"
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md | sha256sum | grep -Fx '0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c  -'
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.json | sha256sum | grep -Fx '0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 2915b1705068013f6700cc36b880bcb23ce769714f412058df5f448b91aa6e1a "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
diff - "$pin/changed" <<'CHANGED'
src/xgw/gui/listing.py
src/xgw/gui/pages.py
tests/test_gui_pool_replies.py
vpn_ui/xgw/catalog.py
CHANGED
git diff --exit-code "$accepted" "$parent" -- src vpn_ui
test "$(git rev-list --left-right --count "$accepted...$code")" = $'0\t17'
test "$(git rev-list --left-right --count "$target...$code")" = $'0\t42'
printf 'DELTA=PASS GUI=3 TESTS=1\n'
git show "$code:tests/test_gui_pool_replies.py" | sha256sum | grep -Fx 'f76cf7c0cf6c45b667e0297b7d05198f9dc09f5f1591afed37e3fac23d030ccd  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/input/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 3f34280d5fdf877e371e8f99a3d53440090bdfac0dcc9342f37f5b7438d06138 candidate.tar >"$pin/input/sources.sha256"
printf '%s  %s\n' 47921662da29ea98f9cbe64c05c2601b9347d550a500c26077f2281bd4bb4766 parent.tar >>"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
git -c http.version=HTTP/1.1 ls-remote --heads origin refs/heads/main refs/heads/integration/proton-ui-20261211 \
    | tee "$pin/target-heads.txt"
tar -xOf "$pin/input/candidate.tar" docs/helpers/release_integration_preflight.py >"$pin/tree.py"
tree_rc=0
/usr/bin/python3 -I -B "$pin/tree.py" --repo "$(git rev-parse --show-toplevel)" \
    --accepted "$accepted" --candidate "$parent" --target "$target" \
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

Сравнение `TREE.json` относится к родителю `9bbed817`. Ожидаются `ok=true`, 710/710 входов и пустые added/removed/changed относительно `2c511d82`. История 0/16 от принятого архива и 0/41 от `30bff0ad`. При изменении голов отметьте `TARGET_HEADS=CHANGED` и продолжите на закреплённых SHA. До создания диска сверьте `sources.sha256`, наличие `shutdown.py` и контрольные суммы из каталога кеша. Сохраните первый результат каждого этапа. Для кандидата зафиксируйте `DELTA` отдельно. Допустимы только три изменённых файла Qt и один новый тестовый модуль, история 0/17 от `2c511d82` и 0/42 от `30bff0ad`.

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
printf '%s  %s\n' 3f34280d5fdf877e371e8f99a3d53440090bdfac0dcc9342f37f5b7438d06138 "$XGW_INPUT_DIR/candidate.tar" \
    47921662da29ea98f9cbe64c05c2601b9347d550a500c26077f2281bd4bb4766 "$XGW_INPUT_DIR/parent.tar" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-qt-replies.XXXXXXXX)
mkdir -m 700 -- "$work/parent"
tar -xf "$XGW_INPUT_DIR/parent.tar" -C "$work/parent"
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
sha256sum --strict -c - <<'FILES'
57437058bfec322ec6c9718d121110bdef2a033c827f5ec40df2fb722c0b77cb  src/xgw/gui/listing.py
35187522ef1eeb8b18438a57517902124f2e011d6b03ef6b49cc4406ebf85126  src/xgw/gui/pages.py
f76cf7c0cf6c45b667e0297b7d05198f9dc09f5f1591afed37e3fac23d030ccd  tests/test_gui_pool_replies.py
12335bd5ac3cdb1b18ae8e59944cad4762a0f6e96e537a341669b93cc6cb0ef3  vpn_ui/xgw/catalog.py
FILES
(cd "$work/parent" && sha256sum --strict -c - <<'FILES'
d4ebd997bdd1249a5b227220ad0a03ec2d8b91a26997a4884bafe301b3f7673f  src/xgw/gui/listing.py
b1e4ad8869728be11d19332c5eabda8a29587bc77fa09a9787cf7d63c23c588a  src/xgw/gui/pages.py
21c6f3f9849363cd0d6bfbb5d0c42f5b942077d509024a50fcac98d13aa7f818  vpn_ui/xgw/catalog.py
FILES
)
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
target=tests/test_gui_pool_replies.py
test ! -e "$work/parent/$target"
install -m 0400 -- "$target" "$work/parent/$target"
cmp -- "$target" "$work/parent/$target"
~~~

## C. Два представления Qt и сохранность полного каталога

Для PARENT в дерево добавляется только тестовый модуль. Восемь строк с рангом до 3 включительно попадали в исходную выдачу, хотя не содержат пригодного свежего замера. В кандидате эти строки должны оставаться в «Все» и исчезнуть из «Отвечают». После первого результата продолжайте независимые группы. Без автоматических повторов.

~~~bash
set -euo pipefail
run_pool_checks() {
    local label=$1 tree=$2 rc=0
    shift 2
    (
        cd "$tree" || exit 1
        env -i HOME="$work/home" TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" \
            XGW_ROOT="$work/root-$label" PATH=/usr/bin:/bin LANG=C.UTF-8 \
            QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 \
            PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
            timeout -k 10s 10m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
            -v --tb=short --junitxml="$work/$label.xml" "$@"
    ) >"$work/$label.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$label" "$rc" | tee -a "$work/rc.log"
}
run_pool_checks PARENT "$work/parent" "$target" \
    -k test_full_catalog_retains_ranked_rows
run_pool_checks TARGET "$work/src" "$target"
run_pool_checks REGRESSION "$work/src" \
    tests/test_gui_listing.py tests/test_gui_server_data.py \
    tests/test_gui_qt.py::test_pool_list_discards_the_old_region_and_keeps_the_search \
    tests/test_gui_qt.py::test_pool_list_keeps_read_warning_until_success \
    tests/test_vpn_ui_dashboard.py::test_pool_sidebar_discards_previous_selection \
    tests/test_vpn_ui_dashboard.py::test_pool_sidebar_keeps_read_warning_until_success \
    tests/test_vpn_ui_dashboard.py::test_pool_sidebar_defaults_to_fresh_replies \
    tests/test_vpn_ui_dashboard.py::test_section_help_is_in_tooltips_only \
    tests/test_vpn_ui_sidebar.py::test_pool_server_confirm_rechecks_scope_and_manual_pin \
    tests/test_vpn_ui_window.py::test_embedded_sections_open_inside_main_window_and_sync_theme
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
assert groups == {"test_full_catalog_retains_ranked_rows": 8}, groups
assert len(parent) == 8 and parent < target and len(target) == 53
assert Counter(name.split("[", 1)[0] for _, name in target - parent) == {
    "test_rejects_missing_or_unsuccessful_measurement": 16,
    "test_two_qt_lists_share_reply_and_expiry": 19,
    "test_requires_gateway_clock": 5,
    "test_filter_before_formatting_thousands_of_unchecked_rows": 1,
    "test_default_filter_order_counts_search_and_manual_choice": 1,
    "test_pinned_server_expires_without_summary_change": 1,
    "test_cached_warning_session_and_disabled_pool": 1,
    "test_limit_after_search_preserves_hidden_pin": 1,
}
modules = Counter(cls.split(".")[-1] for cls, _ in regression)
assert len(regression) == 37 and modules == {
    "test_gui_listing": 8, "test_gui_server_data": 10, "test_gui_qt": 3,
    "test_vpn_ui_dashboard": 9, "test_vpn_ui_sidebar": 6, "test_vpn_ui_window": 1,
}, modules
print(f"AUDIT=PASS PARENT={len(parent)} TARGET={len(target)} REGRESSION={len(regression)}")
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
| PARENT | RC=0, 8/8, ещё 45 исключено по `-k`. |
| TARGET | RC=0, 53/53. Восемь исходных примеров, 16 исключений, 19 вариантов ответа и давности, пять некорректных значений времени, большой список и четыре сценария страницы. |
| REGRESSION | RC=0, 37/37 по шести модулям. Перечислите количества по каждому. |
| AUDIT | RC=0. В JUnit сохранены все 8 исходных идентификаторов. Ноль отказов pytest, ошибок и пропусков. |

Отметьте границы 90/91 и 10 800/10 801 с, приоритет отрицательного ответа ядра, независимость свежей пробы от допуска и закрепления, сортировку, доступность «Автовыбора» при скрытой строке и отсутствие действий без явного нажатия. В наборе из 3 102 записей два ответа, после поиска `jp` создаётся одна модель строки. Это проверка объёма работы при фильтрации, без оценки скорости реальной сети. При отсутствии замеров требуется подсказка о кнопке «Все». Отдельно проверьте предупреждение о последнем списке при ошибке, сброс сеанса и выключенный пул.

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

При любом исходе опубликуйте в `docs/thinkcentre-updates` одну обезличенную пару `docs/reports/p2-freepool-qt-replies-2026-12-22-1d414302.json` и `docs/reports/p2-freepool-qt-replies-2026-12-22-1d414302.md` одним коммитом. Сохраните [структуру JSON](https://github.com/1521572-lang/xgw/blob/e106900dec2a6ea6929e0809b4dd08400edd8060/docs/reports/p2-selective-day-coverage-2026-12-22-9bbed817.json) с `schema=1`. Для общего PASS нужны PIN, TREE, успешная изоляция, DELTA, подтверждение 8 примеров на родителе, TARGET, REGRESSION, AUDIT, CLEANUP и SHUTDOWN. Недоступные входы при отсутствии ошибок дают BLOCKED.

Укажите `job_id=p2-freepool-qt-replies-2026-12-22-1d414302`, `candidate`, `parent`, `task_sha` коммита этой карточки и бандла, `bundle_sha256`, `candidate_tar_sha256`, `parent_tar_sha256`, `prior_report_sha=e106900dec2a6ea6929e0809b4dd08400edd8060`, `prior_task_sha=0293c8b2cd9ac9f79e09f60f1d2f6ea7c39cbf2a`, `archive_report_sha=3d82b624c58a83b994be010b698f3876e45f0f11`, `status`, `overall`, модель и версию обвязки. В `outcomes` и `phases` отразите фактические коды и длительности PIN, TREE, DELTA, TARGET_HEADS, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, PARENT, TARGET, REGRESSION, AUDIT, CLEANUP, SHUTDOWN. Для трёх групп pytest укажите `total`, `passed`, `failed`, `errors` и `skipped`. Для всех трёх групп ожидается `rc=0`. Недоступные данные обозначьте null. Для HOST_SUDO, PRIORITY_CHANGE, UNIT_QT_RERUN, HOST_READY, HOST_RELOAD, LIVE_MEDIA и APPLY ожидается SKIPPED. Отдельно укажите `DAY_SELECTIVE=NOT_RUN`.

В Markdown включите полные SHA задания, кандидата, родителя и отчётов, SHA-256 бандла, candidate.tar, parent.tar, образа, кеша, JUnit, журналов групп, AUDIT и последовательного журнала. Не публикуйте пути, URL с параметрами, IP, настройки, журналы или сырые XML. Уберите только временные материалы своего задания. План и следующее ТЗ обновит разработчик.

Для нового отчёта запишите `started_at_utc`, `qemu_exit_at_utc` и `finished_at_utc` с хоста в формате `YYYY-MM-DDTHH:MM:SSZ`. После выхода QEMU и завершения всех проверок, перед коммитом в корне клона проверьте новую пару. При отсутствии запуска VM значение `qemu_exit_at_utc` равно null. Исправляйте ошибки переноса, не меняйте фактические результаты.

~~~bash
/usr/bin/python3 -I -B - "$task" <<'PY'
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

path = Path("docs/reports/p2-freepool-qt-replies-2026-12-22-1d414302.json")
row = json.loads(path.read_bytes())
md = path.with_suffix(".md").read_text(encoding="utf-8")
assert row["task_sha"] == sys.argv[1] and row["candidate"] == "1d414302dc31b44a379a5fec536748c02f7b9a9a"
assert row["parent"] == "9bbed8171543eea93450debc19a7aa0571e200e2" and row["prior_report_sha"] == "e106900dec2a6ea6929e0809b4dd08400edd8060"
assert row["bundle_sha256"] == "2915b1705068013f6700cc36b880bcb23ce769714f412058df5f448b91aa6e1a"
assert row["prior_task_sha"] == "0293c8b2cd9ac9f79e09f60f1d2f6ea7c39cbf2a" and row["archive_report_sha"] == "3d82b624c58a83b994be010b698f3876e45f0f11"
assert row["job_id"] == path.stem and row["schema"] == 1
assert all(row[k] in md for k in ("candidate", "task_sha", "parent", "bundle_sha256", "prior_report_sha"))
if row["overall"] == "PASS":
    assert row["candidate_tar_sha256"] == "3f34280d5fdf877e371e8f99a3d53440090bdfac0dcc9342f37f5b7438d06138"
    assert row["parent_tar_sha256"] == "47921662da29ea98f9cbe64c05c2601b9347d550a500c26077f2281bd4bb4766"
    for label, count in (("PARENT", 8), ("TARGET", 53), ("REGRESSION", 37)):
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
