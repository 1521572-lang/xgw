# ThinkCentre · P2 · приоритет YouTube через zapret2 при включённом VPN

Flash, [полная регрессия `b49bec2b`](https://github.com/1521572-lang/xgw/blob/b49bec2b31d535ef7eed50a63c262e0e3aefed30/docs/reports/p2-freepool-web-ci-2026-12-21-16c0e437.md) принята. При включённом Selective и успешных проверках страницы и видеосети общее правило `routing.cloudflare_tcp_ports` может раньше выбрать VPN для TCP/443. Проверьте одиночный порт, диапазоны и приоритет прямых исключений, правил устройств и FreePool. Отдельно подтвердите возврат на исходную маршрутизацию подписок при остановке обработчика. В этом задании проверяются создаваемые правила и переходы состояний на фикстурах. Реальных обращений к YouTube, VPN, оператору или внешним сервисам нет.

Выполните одно ручное задание до регистрации рецептуры и подписанной карточки. На хосте только тестовый клон, проверка входов, подготовка дисков, запуск и проверка VM, один отчёт. Без sudo на хосте, изменения приоритета QEMU и обращения к рабочему XGW, панели, процессам, systemd, журналам и настройкам шлюза. Все прогоны только в одноразовой Ubuntu 24.04 VM без сети. Не включайте перехват, не запускайте реальные обработчики, Xray и VPN, не устанавливайте XGW. Архив `8d80e276…` не содержит это исправление. Сборка, выпуск, слияние и рабочее обновление не назначены.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-selective-youtube-priority-2026-12-21-0d8bea79` |
| Кандидат | `0d8bea79fe6a044c37eacc58cd86f59d5e640398` |
| Родитель | `16c0e437e02f275a1e04410e9df90b36e2a19cf6` |
| Отчёт и ТЗ для родителя | `b49bec2b31d535ef7eed50a63c262e0e3aefed30` и `8ff4a20c982add0743b91988db7b7f408465bb63` |
| Ветка бандла | `refs/heads/codex/selective-youtube-priority-20261221` |
| Бандл | `docs/handoff/artifacts/xgw-p2-selective-youtube-priority.bundle` |
| SHA-256 бандла | `e043dd9d1c61b7d3dd0654f5490739039fb911feb61b9e2784b0bfe80aa34e0c` |
| SHA-256 candidate.tar | `74cd56f487d144372e66c88f229ba03a42e476f95e70a06ccea6c8a866e7cbb5` |
| SHA-256 parent.tar | `e354cb610a94ac2685da48c05c5286f8c4bfb3cff0d5582266a16f8f89355425` |
| SHA-256 итогового JUnit родителя | `4cc3882117d1a18f69ebd4d7a868d1b4b961c657645860bb91310d4a9803ff5d`. Сохраните для следующей полной проверки. |

## A. Закрепление входов и одноразовый диск

На хосте в полном тестовом клоне задайте `TASK_SHA` коммита публикации ТЗ и бандла из NEXT_STEP, абсолютные `XGW_NOBLE_IMAGE` и `XGW_QT_CACHE` из предыдущего прогона. При несовпадении сумм, SHA, состава правок или нарушении изоляции остановите зависимые шаги. Не меняйте исходный образ, кеш и сохранённые результаты.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "${XGW_NOBLE_IMAGE:?}" = /* ]]
test "$(git rev-parse --is-shallow-repository)" = false
code=0d8bea79fe6a044c37eacc58cd86f59d5e640398
parent=16c0e437e02f275a1e04410e9df90b36e2a19cf6
report=b49bec2b31d535ef7eed50a63c262e0e3aefed30
ref=refs/heads/codex/selective-youtube-priority-20261221
card=docs/handoff/P2-SELECTIVE-YOUTUBE-PRIORITY-THINKCENTRE-2026-12-21.md
bundle=docs/handoff/artifacts/xgw-p2-selective-youtube-priority.bundle
pin=$(mktemp -d /var/tmp/xgw-selective-priority.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$report^")" = cb852d2f8c96e8b0143fb60d0b8769106fb29306
test "$(git rev-parse "$report^^")" = 8ff4a20c982add0743b91988db7b7f408465bb63
test "$(git rev-parse "$parent^")" = fd0bcdb4c342b5a33bdc51d48b91e52d881379d3
git merge-base --is-ancestor "$report" "$task"
pair=docs/reports/p2-freepool-web-ci-2026-12-21-16c0e437
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" | sha256sum | grep -Fx 'd198b3117b88c55ab486b75f1ed9de06b799080b29b6cdafa1fff806b014feda  -'
git show "$report:$pair.json" | sha256sum | grep -Fx 'e62ec8a8ba62f297e3506c93574614588c1ec434b11bcb9c8e8d647b31e3180f  -'
git show 8ff4a20c982add0743b91988db7b7f408465bb63:docs/handoff/artifacts/xgw-p2-freepool-web-ci.bundle | sha256sum | grep -Fx '04cb4d1701346d78fa6a2d3f8bc519a2abfc0ab79ebb68d517f99510c24451d7  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' e043dd9d1c61b7d3dd0654f5490739039fb911feb61b9e2784b0bfe80aa34e0c "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
printf '%s\n' src/xgw/zapret2.py tests/test_zapret2.py tests/test_zapret2_management.py | diff - "$pin/changed"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/parent.tar" "$parent"
printf '%s  %s\n' 74cd56f487d144372e66c88f229ba03a42e476f95e70a06ccea6c8a866e7cbb5 candidate.tar \
    e354cb610a94ac2685da48c05c5286f8c4bfb3cff0d5582266a16f8f89355425 parent.tar >"$pin/input/sources.sha256"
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
printf 'PIN=PASS DISK=READY\n'
~~~

## B. Воспроизведение в госте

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
printf '%s  %s\n' 74cd56f487d144372e66c88f229ba03a42e476f95e70a06ccea6c8a866e7cbb5 "$XGW_INPUT_DIR/candidate.tar" \
    e354cb610a94ac2685da48c05c5286f8c4bfb3cff0d5582266a16f8f89355425 "$XGW_INPUT_DIR/parent.tar" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-priority.XXXXXXXX)
mkdir -m 700 -- "$work/parent" "$work/candidate"
for tree in parent candidate; do
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
cd "$work/candidate"
sha256sum --strict -c - <<'FILES'
c9661d270ec9d4831b7131424715a9a3d8b043fabf4420a18f75ea749cfd31f5  src/xgw/zapret2.py
204cd912a8be3ffe289b02d19c0e5678f1e8a9ab9a549f2ffbe79b8f8f3ee739  tests/test_zapret2.py
40efa2e063eebfd6494b17d128be913f2259704f7d476532fc97d6460fabbf07  tests/test_zapret2_management.py
ad30182951661a54cd5eda8eda968b5d501d4ec13135f4cedb42f1e8c4c0c25f  ../parent/src/xgw/zapret2.py
FILES
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
install -m 0600 -- tests/test_zapret2_management.py "$work/parent/tests/test_zapret2_management.py"
printf '%s  %s\n' ad30182951661a54cd5eda8eda968b5d501d4ec13135f4cedb42f1e8c4c0c25f "$work/parent/src/xgw/zapret2.py" | sha256sum --strict -c -
cmp -- tests/test_zapret2_management.py "$work/parent/tests/test_zapret2_management.py"

run_route_suite() {
    local label=$1 tree=$2 rc=0
    shift 2
    local out="$work/$label"
    mkdir -m 700 -- "$out" "$out/home" "$out/tmp" "$out/runtime"
    (
        cd "$work/$tree" || exit 99
        env -i HOME="$out/home" TMPDIR="$out/tmp" XDG_RUNTIME_DIR="$out/runtime" \
            XGW_ROOT="$out/root" PATH=/usr/bin:/bin LANG=C.UTF-8 \
            PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
            timeout -k 10s 20m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
            -q --tb=short --junitxml="$out/junit.xml" "$@"
    ) >"$out/run.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$label" "$rc" | tee -a "$work/rc.log"
}
primary=tests/test_zapret2_management.py::test_selective_youtube_client_priority
run_route_suite BASELINE parent "$primary"
run_route_suite TARGET candidate "$primary" \
    tests/test_zapret2.py::test_selective_priority_preserves_scoped_tcp_rules \
    tests/test_zapret2.py::test_selective_priority_keeps_whole_house_on_the_pool_or_blocked \
    tests/test_zapret2.py::test_selective_priority_requires_a_subscription_default
~~~

На родителе заменён только один тестовый модуль во временном дереве. Ожидается BASELINE RC=1, четыре отказа `subscription ports shadow selected HTTPS` на single, inside, lower и upper. Контроли other-ports и no-ports должны пройти. Ошибка импорта, отсутствие файла, сбой фикстуры или другой отказ не подтверждают дефект. На кандидате ожидается TARGET 13/13. Фиксируйте первый результат, затем продолжайте независимые проверки без изменения кода.

## C. Регрессия и сверка JUnit

~~~bash
run_route_suite ROUTES candidate tests/test_zapret2.py tests/test_zapret2_management.py \
    tests/test_zapret2_panel.py
run_route_suite PRIORITIES candidate \
    tests/test_generator.py::test_device_with_its_own_server_falls_back_to_the_main_balancer \
    tests/test_generator.py::test_media_rule_stands_after_direct_and_devices_before_the_rest \
    tests/test_generator.py::test_with_media_matches_a_full_build_with_the_same_plan \
    tests/test_generator.py::test_media_plan_ignores_servers_outside_this_build_and_whole_house \
    tests/test_freepool_traffic.py::test_pool_devices_go_through_the_pool_balancer_after_direct_domains \
    tests/test_freepool_traffic.py::test_pool_device_is_closed_without_pool_servers_and_xray_is_not_restarted \
    tests/test_freepool_traffic.py::test_whole_house_goes_through_the_pool_and_the_subscription_carries_the_daemon
run_route_suite DAEMON candidate \
    tests/test_daemon.py::test_zapret2_tick_uses_api_and_restores_vpn_after_worker_death \
    tests/test_daemon.py::test_zapret2_status_waits_for_confirmed_fallback_after_gate_expires \
    tests/test_daemon.py::test_selective_reload_withdraws_client_rule_before_stopping_worker
run_route_suite API candidate \
    tests/test_panel.py::test_zapret2_budget_matches_in_both_authenticated_views \
    tests/test_panel.py::test_zapret2_low_budget_rejected_by_real_api_without_rewriting_policy \
    tests/test_panel.py::test_zapret2_commands_require_session_origin_and_revision
run_route_suite QT candidate \
    tests/test_gui_qt.py::test_zapret2_primary_keeps_vpn_and_separates_gateway_actions \
    tests/test_gui_qt.py::test_zapret2_youtube_presets_only_edit_the_draft \
    tests/test_vpn_ui_dashboard.py::test_preview_renders_zapret2_on_open_and_refresh
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
[[ "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)" ]]
printf 'BOOT_ID_SAME=1\n'
audit_rc=0
"$TEST_PY" -I -B - "$work" >"$work/audit.log" 2>&1 <<'PY' || audit_rc=$?
import hashlib
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

root = Path(sys.argv[1])
counts = dict(BASELINE=6, TARGET=13, ROUTES=215, PRIORITIES=7, DAEMON=4, API=3, QT=4)
rc = (root / "rc.log").read_text().splitlines()
assert rc == [f"{name} RC={int(name == 'BASELINE')}" for name in counts], rc
groups = {}
for name, count in counts.items():
    data = (root / name / "junit.xml").read_bytes()
    print(name, hashlib.sha256(data).hexdigest())
    cases = ET.fromstring(data).findall(".//testcase")
    keys = {(c.attrib["classname"], c.attrib["name"]) for c in cases}
    assert len(keys) == len(cases) == count, name
    groups[name] = keys
    for case in cases:
        node = case.attrib["name"]
        assert case.find("error") is None and case.find("skipped") is None, node
        failure = case.find("failure")
        expected = name == "BASELINE" and node in {
            f"test_selective_youtube_client_priority[{item}]"
            for item in ("single", "inside", "lower", "upper")
        }
        assert (failure is not None) == expected, node
        if expected:
            assert "subscription ports shadow selected HTTPS" in failure.get("message", ""), node
expected_names = {f"test_selective_youtube_client_priority[{p}]" for p in
                  ("single", "inside", "lower", "upper", "other-ports", "no-ports")}
assert {node for _, node in groups["BASELINE"]} == expected_names
assert groups["BASELINE"] <= groups["TARGET"] <= groups["ROUTES"]
print("AUDIT=PASS REPRODUCED=4 CONTROLS=2 TARGET=13 ROUTES=215")
PY
printf 'AUDIT RC=%s\n' "$audit_rc"
~~~

| Фаза | Критерий |
| --- | --- |
| TARGET | 13/13. Запись настроек через обработчик команды панели, две синтетические HTTPS-пробы, открытие выбранных доменов только после их успеха, сохранение прямых исключений, личного сервера и FreePool. При отказе обработчика восстанавливается прежняя конфигурация. При выключении пропадает и служебный вход. |
| ROUTES | 215/215, включая все 13 целевых. Политика «весь дом через пул» сохраняет пул или блокировку. При отсутствии общего выхода через VPN выборочное правило не добавляется. |
| PRIORITIES | 7/7. Правила устройств, выбор медиасервера, режим всего пула и отсутствие подходящего сервера. |
| DAEMON | 4/4. Потеря обработчика, истечение допуска, две реакции на перезагрузку конфигурации. |
| API, QT | 3/3 и 4/4. Только локальные фикстуры. Проверить бюджет, ревизию, основное действие `selective` и обе темы. |
| AUDIT | RC=0, 4 ожидаемых отказа на родителе, 2 положительных контроля. Результаты TARGET входят в ROUTES, не суммировать их как независимые тесты. |

## D. Завершение и один отчёт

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

При любом исходе опубликуйте одну пару `docs/reports/p2-selective-youtube-priority-2026-12-21-0d8bea79.json` и `docs/reports/p2-selective-youtube-priority-2026-12-21-0d8bea79.md` в одном коммите ветки `docs/thinkcentre-updates`. Используйте [формат родительского отчёта](https://github.com/1521572-lang/xgw/blob/b49bec2b31d535ef7eed50a63c262e0e3aefed30/docs/reports/p2-freepool-web-ci-2026-12-21-16c0e437.json) с `schema=1`. Укажите `job_id=p2-selective-youtube-priority-2026-12-21-0d8bea79`, `task_sha` из NEXT_STEP, `candidate`, `parent`, `bundle_sha256`, `status`, `overall`, модель, версию обвязки и фактическое время UTC начала и завершения. В `outcomes` и `phases` отразите фактические коды и длительности, включая ожидаемый отказ на родителе.

В Markdown нужны SHA отчёта `b49bec2b`, кандидата, родителя и ТЗ, SHA-256 бандла, обоих tar, sources.sha256, образа, кеша, семи JUnit и последовательного журнала. Укажите PIN, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, BASELINE с именами и причинами всех отказов, фазы таблицы, CLEANUP, SHUTDOWN и фактические HOST_SUDO, PRIORITY_CHANGE, HOST_READY, HOST_RELOAD, APPLY (ожидается SKIPPED). Не публикуйте конфигурации, URL проб, журналы, XML и локальные пути. Проверка не подтверждает воспроизведение видео или состояние рабочего шлюза. Удалите только временные материалы задания. Обновление плана остаётся за разработчиком.
