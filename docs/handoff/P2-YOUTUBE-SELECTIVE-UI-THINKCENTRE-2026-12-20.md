# ThinkCentre · P2 · YouTube через zapret2 при включённом VPN

Flash, проверьте основное действие в разделе zapret2 в Qt и веб-панели. Для списка YouTube после подтверждения отправляется только `selective`. Этот режим сохраняет основной выход через VPN подписок, прямые исключения и приоритет правил устройств и пула. Проверьте конфигурации на фикстурах. Не включайте перехват, не запускайте обработчики пакетов, не обращайтесь к реальным сайтам, подпискам и API шлюза. Рабочие настройки и установка вне задания. `APPLY=SKIPPED`.

Это отдельное задание после [репетиции FreePool по ТЗ ee1bc6e6](https://github.com/1521572-lang/xgw/blob/ee1bc6e67db67aa287582daadd30933551e19bcb/docs/handoff/P1-FREEPOOL-REPLY-LATENCY-SYSTEM-THINKCENTRE-2026-12-20.md). Сохраняйте принятый архив `eca15d15…` и его результаты отдельно. Передача этого задания не разрешает установку на шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | p2-youtube-selective-ui-2026-12-20-c4e8f76e |
| Принятый отчёт архива FreePool | `9625ed31d6a4b9a08c1908adb22d47ca716e9bcb` |
| Кандидат | `c4e8f76e3e536b2b32fd5c73147cced8ee62f3c3` |
| Родитель и предок бандла | `40531735ac6269e694b0eb2d57f9882828d269a2` |
| Ветка бандла | `refs/heads/codex/youtube-selective-ui-20261220` |
| Бандл | `docs/handoff/artifacts/xgw-p2-youtube-selective-ui.bundle` |
| SHA-256 бандла | `9754d5ca5d7a8c3f6f99c3dea35ba33c7d1a436d6b746774f7514a94304dfc52` |
| SHA-256 candidate.tar | `558f59e6047e280b021ae280266bced73868393d0bfb01de2c5180e5f71da10f` |
| SHA-256 parent.tar | `46ca1ef1f4529b544af2716cc7e23046248dcc43ea60f7e053363cddbf58eb08` |

## A. Закрепление исходников

Блок выполняется в тестовом клоне. Задайте `TASK_SHA` по опубликованному коммиту ТЗ. Передайте оба tar и `sources.sha256` в принятый кеш Qt Ubuntu 24.04 на отдельном диске только для чтения. Используйте [штатный способ подготовки Qt VM](https://github.com/1521572-lang/xgw/blob/70ece9488f13e0488f59a94a5c94d4730e2c84d2/docs/handoff/P2-GUI-SEARCH-RETURN-FOCUS-THINKCENTRE-2026-12-19.md#a-закрепление-исходников-и-кеша).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
code=c4e8f76e3e536b2b32fd5c73147cced8ee62f3c3
parent=40531735ac6269e694b0eb2d57f9882828d269a2
previous=9625ed31d6a4b9a08c1908adb22d47ca716e9bcb
ref=refs/heads/codex/youtube-selective-ui-20261220
card=docs/handoff/P2-YOUTUBE-SELECTIVE-UI-THINKCENTRE-2026-12-20.md
bundle=docs/handoff/artifacts/xgw-p2-youtube-selective-ui.bundle
pin_dir=$(mktemp -d /var/tmp/xgw-youtube-ui.XXXXXXXX)
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
git merge-base --is-ancestor ee1bc6e67db67aa287582daadd30933551e19bcb "$task"
git merge-base --is-ancestor "$previous" "$task"
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin_dir/code.bundle"
printf '%s  %s\n' 9754d5ca5d7a8c3f6f99c3dea35ba33c7d1a436d6b746774f7514a94304dfc52 \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
printf '%s\n' src/xgw/gui/{operations,zapret2}.py src/xgw/ui/zapret2.{css,html,js} \
    src/xgw/watch/zapret2_{control,management}.py tests/test_{gui_qt,vpn_ui_dashboard,zapret2,zapret2_panel}.py \
    tests/test_zapret2_web_refresh.cjs |
    diff - <(git diff --name-only "$parent" "$code")
mkdir -- "$pin_dir/inputs"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/inputs/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/inputs/parent.tar" "$parent"
printf '%s\n' \
    '558f59e6047e280b021ae280266bced73868393d0bfb01de2c5180e5f71da10f  candidate.tar' \
    '46ca1ef1f4529b544af2716cc7e23046248dcc43ea60f7e053363cddbf58eb08  parent.tar' \
    >"$pin_dir/inputs/sources.sha256"
(cd "$pin_dir/inputs" && sha256sum --strict -c sources.sha256)
printf 'PIN=PASS INPUT_DIR=%s\n' "$pin_dir/inputs"
~~~

## B. Веб-панель на фикстурах

На хосте из того же сеанса под обычным пользователем распакуйте кандидат во временный каталог. Node.js использует локальную имитацию панели. Зафиксируйте результат и продолжайте проверку Qt и браузеров независимо.

~~~bash
(
    set -euo pipefail
    mkdir "$pin_dir/candidate" "$pin_dir/home"
    tar -xf "$pin_dir/inputs/candidate.tar" -C "$pin_dir/candidate"
    cd "$pin_dir/candidate"
    export HOME="$pin_dir/home"
    node --version
    node_rc=0
    timeout -k 5s 5m node --test tests/test_panel_reads_web.cjs tests/test_zapret2_web_refresh.cjs \
        2>&1 | tee "$pin_dir/NODE.log" || node_rc=$?
    printf 'NODE RC=%s\n' "$node_rc"
)
~~~

## C. Воспроизведение и регрессия в VM

В госте задайте `TEST_PY` из принятого кеша Qt и `XGW_INPUT_DIR` с архивами. На родителе ожидается первая кнопка «zapret2 без VPN» вместо «YouTube через zapret2 + VPN». Сохраните логи и JUnit отдельно для каждой фазы. Ошибка подготовки окружения считается блокировкой воспроизведения.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw ]]
work=$(mktemp -d /var/tmp/xgw-youtube-ui-test.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
mkdir -- "$work/parent" "$work/candidate"
tar -xf "$XGW_INPUT_DIR/parent.tar" -C "$work/parent"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
cp -- "$work/candidate/tests/test_gui_qt.py" "$work/parent/tests/"
run_suite() (
    phase=$1 source=$2 platform=$3
    shift 3
    sandbox=$work/$phase
    mkdir -p -- "$sandbox/home" "$sandbox/runtime" "$sandbox/tmp" "$sandbox/root"
    cd "$work/$source"
    launcher=()
    if [[ "$platform" == xcb ]]; then
        launcher=(xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' dbus-run-session --)
    fi
    timeout -k 15s 30m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$sandbox/home" \
        XDG_RUNTIME_DIR="$sandbox/runtime" TMPDIR="$sandbox/tmp" XGW_ROOT="$sandbox/root" \
        PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM="$platform" \
        "${launcher[@]}" "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
        --tb=short --basetemp="$sandbox/pytest" --junitxml="$sandbox/results.xml" \
        "$@" 2>&1 | tee "$sandbox/pytest.log"
)
primary=tests/test_gui_qt.py::test_zapret2_primary_keeps_vpn_and_separates_gateway_actions
presets=tests/test_gui_qt.py::test_zapret2_youtube_presets_only_edit_the_draft
embedded=tests/test_vpn_ui_dashboard.py::test_preview_renders_zapret2_on_open_and_refresh
baseline_rc=0
run_suite BASELINE parent offscreen "$primary" || baseline_rc=$?
printf 'BASELINE_RC=%s WORK=%s\n' "$baseline_rc" "$work"
rc=0
run_suite TARGET candidate offscreen "$primary" "$presets" "$embedded" \
    tests/test_zapret2_panel.py::test_youtube_scope_names_only_the_configured_domain_set \
    tests/test_zapret2_panel.py::test_imported_alt9_is_retained_but_not_offered_as_an_ordinary_choice \
    tests/test_zapret2.py::test_selected_route_scope_and_priorities \
    tests/test_zapret2.py::test_vpn_control_runs_after_closing_gate_and_withdrawing_direct_route || rc=1
run_suite X11 candidate xcb "$primary" "$presets" "$embedded" || rc=1
run_suite ROUTES candidate offscreen tests/test_zapret2.py tests/test_zapret2_management.py \
    tests/test_zapret2_panel.py || rc=1
run_suite PANEL candidate offscreen tests/test_panel.py || rc=1
run_suite QT candidate offscreen tests/test_gui_qt.py tests/test_vpn_ui_dashboard.py \
    tests/test_vpn_ui_window.py tests/test_build_release.py || rc=1
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
printf 'REGRESSION_RC=%s\n' "$rc"
exit "$rc"
~~~

В TARGET и X11 обязательны оба варианта темы встроенной страницы. Первая кнопка отправляет один запрос `zapret2/mode` с `mode=selective` и текущим `expected`. Открытие страницы, раскрытие дополнительных режимов, отмена и смена ревизии в диалоге не отправляют запросов. Изменение полей проверки требует сохранения. Пустой и просроченный адреса, нехватка бюджета и несовместимый профиль не должны открывать прямой путь. При обычной конфигурации сайта и видео проверяются вместе `youtube.com` и `googlevideo.com`. В правилах клиента сохраняются общий балансировщик подписки и прежний приоритет исключений. Сверьте отдельно снятие выборочного правила при отказе. Не считайте это проверкой воспроизведения видео.

## D. Firefox и Chromium на локальной странице

Используйте [принятый кеш браузеров, блок B со строки accepted_sha](https://github.com/1521572-lang/xgw/blob/3f01303a88790deb19373f343a3ec5b73c900044/docs/handoff/P2-PANEL-DEVICE-REFRESH-FOCUS-THINKCENTRE-2026-12-18.md#b-контракты-и-кеш-браузеров). На хосте `pin=$pin_dir`, `image=$XGW_ACCEPTED_VM_IMAGE`, `cache=$BROWSER_CACHE_DIR`. Кандидат распакован разделом B этого ТЗ. Для каждого оверлея подключите `$pin_dir/inputs` только для чтения и используйте `-nic none`. В гостях задайте `XGW_INPUT_DIR`, `BROWSER_ROOT` из записи кеша и `BROWSER_ENGINE` соответственно. Все ответы панели, включая подтверждение, имитируются в браузере.

~~~bash
set -euo pipefail
umask 077
inputs=${XGW_INPUT_DIR:?}
engine=${BROWSER_ENGINE:?}
[[ "$engine" = firefox || "$engine" = chromium ]]
[[ "$EUID" != 0 && "$inputs" = /* && "${BROWSER_ROOT:?}" = /var/tmp/xgw-* ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$inputs")" =~ (^|,)ro(,|$) ]]
(cd "$inputs" && sha256sum --strict -c sources.sha256)
work=$(mktemp -d /var/tmp/xgw-youtube-web.XXXXXXXX)
tar -xf "$inputs/candidate.tar" -C "$work"
cd "$work"
PYTHONPATH=.:src:tests timeout -k 5s 4m "$BROWSER_ROOT/venv/bin/python" -B -P - \
    "$BROWSER_ROOT" "$engine" 2>&1 <<'PY' | tee "$work/BROWSER-$engine.log"
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit
from docs.helpers.release_archive_web import noble_browser_env
from playwright.sync_api import expect, sync_playwright

os.environ.update(noble_browser_env(Path(sys.argv[1])))
ui = Path("src/xgw/ui")
assets = {"zapret2": ("zapret2.html", "text/html; charset=utf-8"),
          "zapret2.js": ("zapret2.js", "text/javascript; charset=utf-8"),
          "app.css": ("app.css", "text/css"), "zapret2.css": ("zapret2.css", "text/css"),
          "icon.svg": ("icon.svg", "image/svg+xml")}
origin = "https://xgw.invalid"
card = dict(mode="off", state="off", title="Выключен", fresh=True, policy_matched=True,
            youtube_scope=True, domains=["domain:youtube.com", "domain:googlevideo.com"],
            config_key="fixture", can_off=True, blockers={"selective": [], "standalone": []})

def reply(route):
    req = route.request
    path = urlsplit(req.url).path
    if not req.url.startswith(origin + "/"):
        return route.abort()
    if req.method == "POST":
        sent.append((path, req.post_data_json))
        return route.fulfill(json={"ok": True, "text": "OK"})
    if path == "/api/zapret2/overview":
        return route.fulfill(json={"zapret2": card})
    if path[1:] in assets:
        name, mime = assets[path[1:]]
        return route.fulfill(body=(ui / name).read_bytes(), content_type=mime)
    return route.abort()

with sync_playwright() as pw:
    browser = getattr(pw, sys.argv[2]).launch()
    for theme, width in [("dark", 1280), ("light", 390)]:
        sent, errors, prompts = [], [], []
        page = browser.new_page(viewport={"width": width, "height": 800})
        page.route("**/*", reply)
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto(origin + "/zapret2")
        page.locator("#theme").select_option(theme)
        main = page.locator('[data-mode="selective"]')
        direct = page.locator('[data-mode="standalone"]')
        expect(main).to_have_text("YouTube через zapret2 + VPN")
        expect(main).to_be_enabled()
        expect(direct).to_be_hidden()
        page.locator("summary").click()
        expect(direct).to_be_visible()
        def cancel(dialog):
            prompts.append(dialog.message)
            dialog.dismiss()
        page.once("dialog", cancel)
        direct.click()
        assert "весь шлюз" in prompts[-1] and "без VPN" in prompts[-1]
        page.locator("summary").click()
        page.once("dialog", cancel)
        main.click()
        assert "VPN-серверы подписок" in prompts[-1] and not sent
        page.once("dialog", lambda dialog: dialog.accept())
        with page.expect_response(origin + "/api/zapret2/mode"):
            main.click()
        expect(main).to_be_enabled()
        assert sent == [("/api/zapret2/mode", {"mode": "selective", "expected": "fixture"})]
        assert not errors, errors
        print(sys.argv[2], theme, width, "PASS")
        page.close()
    browser.close()
PY
~~~

## E. Завершение и отчёт

Выключите каждого одноразового гостя штатно и сверьте журнал, код QEMU, целостность оверлея и сохранность исходного образа и кеша. При блокировке одной фазы выполните остальные доступные фазы с проверенными входами. При несовпадении исходников остановитесь до исполнения кода.

Опубликуйте один обезличенный отчёт `docs/reports/<UTC>_p2-youtube-selective-ui.md` в ветке `docs/thinkcentre-updates` при любом исходе. Укажите полный SHA ТЗ, кандидата, родителя и SHA-256 бандла и обоих tar. Раздельно приведите PIN, BASELINE, TARGET, X11, ROUTES, PANEL, QT, NODE, FIREFOX, CHROMIUM, SHUTDOWN и `APPLY=SKIPPED`. Укажите количество проверок и пропусков, состав отправленных команд на фикстуре и причину каждого отказа. Не публикуйте приватные адреса, настройки и данные реальных соединений.
