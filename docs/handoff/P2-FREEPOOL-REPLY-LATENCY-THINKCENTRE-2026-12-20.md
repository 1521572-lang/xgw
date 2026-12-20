# ThinkCentre · P2 · Отвечающие серверы FreePool в Qt

Flash, проверьте FreePool в основном окне Qt на одноразовой Ubuntu 24.04 VM. При входе в источник «Бесплатный пул» открывается фильтр «Отвечают» с сортировкой по задержке. Для него используются текущая проба ядра или успешная проба шлюза за последние три часа, в пределах срока свежести FreePool. Отдельная вкладка «Допущенные» сохраняет критерии допуска к трафику. Диагностика полного каталога доступна во вкладке «Все». Рабочая установка и сетевые проверки шлюза вне этого задания. Итоговое поле `APPLY=SKIPPED`.

| Поле | Закреплённое значение |
| --- | --- |
| ID | p2-freepool-reply-latency-2026-12-20-870080b6 |
| Предыдущий отчёт очереди | `2a9dc3ea07cb40886dbd11c0bc67b4faf56927be` |
| Кандидат | `870080b652dd508b7a074f07496a5fb94d5dea8b` |
| Родитель и предок бандла | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Ветка бандла | `refs/heads/codex/freepool-reply-latency-20261220` |
| Бандл | `docs/handoff/artifacts/xgw-p2-freepool-reply-latency.bundle` |
| SHA-256 бандла | `03c367b68c85c7b32712d376592e203b20e0a7b641f59f6aa1c8453fed291c41` |
| SHA-256 candidate.tar | `de90994d490c56551257a90b7a5f1f0b6e3122b39300f048cc9996aae54826bb` |
| SHA-256 parent.tar | `e664a2eafec9d50f5c882b43b022ee7794de881835997f8252117470da2b76a8` |

## A. Закрепление исходников

Блок выполняется в тестовом клоне. Задайте `TASK_SHA` по опубликованному коммиту ТЗ. Передайте оба tar и `sources.sha256` в принятый кеш Qt Ubuntu 24.04 на отдельном диске только для чтения. Используйте [штатный способ подготовки Qt VM](https://github.com/1521572-lang/xgw/blob/70ece948/docs/handoff/P2-GUI-SEARCH-RETURN-FOCUS-THINKCENTRE-2026-12-19.md#a-закрепление-исходников-и-кеша).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
code=870080b652dd508b7a074f07496a5fb94d5dea8b
parent=30bff0adb238e87b833bdc267fc7cb5741235d5e
previous=2a9dc3ea07cb40886dbd11c0bc67b4faf56927be
ref=refs/heads/codex/freepool-reply-latency-20261220
card=docs/handoff/P2-FREEPOOL-REPLY-LATENCY-THINKCENTRE-2026-12-20.md
bundle=docs/handoff/artifacts/xgw-p2-freepool-reply-latency.bundle
pin_dir=$(mktemp -d /var/tmp/xgw-freepool-reply.XXXXXXXX)
git fetch --no-tags origin "$task" "$parent"
git merge-base --is-ancestor "$previous" "$task"
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin_dir/code.bundle"
printf '%s  %s\n' 03c367b68c85c7b32712d376592e203b20e0a7b641f59f6aa1c8453fed291c41 \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
printf '%s\n' tests/test_vpn_ui_dashboard.py vpn_ui/xgw/catalog.py vpn_ui/xgw/sidebar.py |
    diff - <(git diff --name-only "$parent" "$code")
mkdir -- "$pin_dir/inputs"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/inputs/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/inputs/parent.tar" "$parent"
printf '%s\n' \
    'de90994d490c56551257a90b7a5f1f0b6e3122b39300f048cc9996aae54826bb  candidate.tar' \
    'e664a2eafec9d50f5c882b43b022ee7794de881835997f8252117470da2b76a8  parent.tar' \
    >"$pin_dir/inputs/sources.sha256"
(cd "$pin_dir/inputs" && sha256sum --strict -c sources.sha256)
printf 'PIN=PASS INPUT_DIR=%s\n' "$pin_dir/inputs"
~~~

## B. Воспроизведение и регрессия в VM

В госте задайте `TEST_PY` из принятого кеша Qt и `XGW_INPUT_DIR` с архивами. Родитель должен упасть на проверке фильтра по умолчанию. Сохраните логи и JUnit отдельно для каждой фазы. Ошибка подготовки окружения считается блокировкой воспроизведения.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw ]]
work=$(mktemp -d /var/tmp/xgw-freepool-reply-test.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
mkdir -- "$work/parent" "$work/candidate"
tar -xf "$XGW_INPUT_DIR/parent.tar" -C "$work/parent"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
cp -- "$work/candidate/tests/test_vpn_ui_dashboard.py" "$work/parent/tests/"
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
target=tests/test_vpn_ui_dashboard.py::test_pool_sidebar_defaults_to_fresh_replies
baseline_rc=0
run_suite BASELINE parent offscreen "$target" || baseline_rc=$?
printf 'BASELINE_RC=%s WORK=%s\n' "$baseline_rc" "$work"
rc=0
run_suite TARGET candidate offscreen "$target" || rc=1
run_suite REGRESSION candidate offscreen tests/test_vpn_ui_dashboard.py tests/test_vpn_ui_sidebar.py \
    tests/test_vpn_ui_window.py tests/test_gui_listing.py tests/test_build_release.py || rc=1
run_suite X11 candidate xcb "$target" \
    tests/test_vpn_ui_window.py::test_sidebar_source_note_reserves_wrapped_height || rc=1
exit "$rc"
~~~

## C. Критерии приёмки

1. В Qt при открытии FreePool на виду свежие отвечающие серверы. В таблице и карточке есть задержка в мс. По умолчанию быстрее отвечающие идут выше. Значение для записей каталога соответствует времени последней успешной полной пробы шлюза. Для действующего сервера с положительным замером приоритет имеет задержка текущей пробы ядра. Показатель скорости берётся из существующего замера.
2. Используйте локальные фикстуры, чтобы дополнить регрессию. Среди 3 200 строк оставьте три свежих успешных пробы, одну просроченную, одну из будущего, один текущий сервер с `alive=false` и одну запись `REACHABLE` с открытым портом. В «Отвечают» остаются только три свежих результата. При `alive=true` и положительной задержке актуальная цифра ядра имеет приоритет над прежним замером. Ровно на границе трёх часов результат ещё виден, сразу после границы скрывается. Проверьте ноль, пустое значение и отсутствующую скорость.
3. Сервер со свежей задержкой и отказом допуска виден в «Отвечают». Выбор такого сервера недоступен. Полный каталог, «Допущенные», закреплённый сервер, сортировка в обе стороны, поиск по стране и восстановление прежнего фильтра подписок работают. В боковой панели шириной 200–280 px все четыре вкладки доступны с клавиатуры или прокруткой вкладок. Проверьте тёмную и светлую темы.
4. При смене режима и региона поздний ответ старой выборки отбрасывается. При ошибке чтения виден статус чтения. При пустой успешной выборке отображается подсказка о свежих замерах и переходе во «Все». Запишите число POST-запросов от открытия, сортировки и просмотра. Ожидается ноль.
5. Завершите одноразовую VM и подтвердите чистое выключение. Опубликуйте один обезличенный отчёт `docs/reports/<UTC>_p2-freepool-reply-latency.md` в `docs/thinkcentre-updates` при любом исходе. Укажите полный SHA ТЗ, кандидата, бандла и candidate.tar, результаты PIN, BASELINE, TARGET, REGRESSION, X11, FIXTURE, SHUTDOWN и APPLY. При блокировке укажите недостающий ресурс или условие.
