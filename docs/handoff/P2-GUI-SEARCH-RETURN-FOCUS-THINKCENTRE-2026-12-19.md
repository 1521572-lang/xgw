# ThinkCentre · P2 · Возврат фокуса из результатов поиска Qt

Все 88 штатных пропусков исходной приёмки Unit and Qt закрыты на трёх отдельных наборах. Продолжаем независимую доработку GUI в принятом направлении клавиатурной навигации. Ранее стрелка вниз из поля поиска переводила фокус к первому результату. Теперь обычная стрелка вверх на первой строке всего списка результатов возвращает фокус в поле поиска с сохранением запроса; внутри раскрытой страны стрелка вверх по-прежнему перемещается от сервера к заголовку. При исчезновении всех результатов во время обновления дерево отдаёт фокус полю поиска, если пользователь работал в результатах. Другие элементы интерфейса сохраняют фокус, а пустой запрос сохраняет обычную навигацию дерева. Проверки не отправляют запросов на изменение шлюза.

[Принятая проверка перехода к результатам](https://github.com/1521572-lang/xgw/blob/e1aab501fcf1cc97cb3648211265c25c5885b47b/docs/reports/2026-12-19T0222Z_p2-gui-search-results-focus.md) · [Заключительная приёмка 88 пропусков](https://github.com/1521572-lang/xgw/blob/4370e054053d9a5be45253072e145b61529fc2fc/docs/reports/2026-12-19T1834Z_p1-noble-final-native-inventory.md) · [Принятый кеш Qt](https://github.com/1521572-lang/xgw/blob/947c8aedbb9bd4b4a5e633a7fabce649e7312451/docs/reports/2026-12-19T1641Z_p2-noble-qt-image-reuse.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | p2-gui-search-return-focus-2026-12-19-2530402b |
| Предыдущий отчёт очереди | 4370e054053d9a5be45253072e145b61529fc2fc |
| Кандидат | 2530402b9a1e35bfc3a978472a55ed730f4c058e |
| Родитель и предок бандла | 1b8e40cf0a01e2fac1779d6f5fd679c865b9e876 |
| Ветка бандла | refs/heads/codex/gui-search-return-focus-20261219 |
| SHA-256 бандла | 1345cf5b8e3a9843ecc08aa78489c43de072ee6a46ecc869410050e8f09c8389 |
| SHA-256 candidate.tar | 93402a6164ae113bf24c6f8dbef32154a16d0946ef439cb2312e40beef61de1a |
| SHA-256 parent.tar | bf6938471f54cd620f51a22c5b097363ed7e14f78869cb266571a8610c9ba96b |
| SHA-256 списка изменённых путей | 45cc8207fde05e2f0c9190867eef77de8955b6860289e777458c61d056fca192 |
| Предыдущий принятый Linux-архив, ревизия | a8046707e2c342f6b88f372a8ddee0c4e2516e44 |
| SHA-256 предыдущего Linux-архива | c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3 |
| SHA-256 принятого qcow2 | b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 |
| SHA-256 кеша Qt | 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb |
| SHA-256 инвентаря Qt | cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 |
| SHA-256 записи кеша | dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 |

## A. Закрепление исходников и кеша

На хосте задайте TASK_SHA и XGW_QT_CACHE_DIR. Подготовьте два архива исходников и дочернюю копию принятого кеша Qt. Дельта поставки относительно принятого архива — только vpn_ui/xgw/sidebar.py. Рабочий шлюз — APPLY=SKIPPED.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
cache_dir=${XGW_QT_CACHE_DIR:?Укажите принятый кеш Qt}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$cache_dir" = /* && -d "$cache_dir" ]]
code=2530402b9a1e35bfc3a978472a55ed730f4c058e
parent=1b8e40cf0a01e2fac1779d6f5fd679c865b9e876
report=4370e054053d9a5be45253072e145b61529fc2fc
prior=ac4ac69c38a87157d3c3bd41bbd0f53fbc560371
release=a8046707e2c342f6b88f372a8ddee0c4e2516e44
ref=refs/heads/codex/gui-search-return-focus-20261219
card=docs/handoff/P2-GUI-SEARCH-RETURN-FOCUS-THINKCENTRE-2026-12-19.md
artifact=docs/handoff/artifacts/xgw-p2-gui-search-return-focus.bundle
pin_dir=$(mktemp -d /var/tmp/xgw-gui-search-return.XXXXXXXX)
printf 'WORK=%s\n' "$pin_dir"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task"
for revision in "$parent" "$release" af0aa32cf9a04b5a60e4845e87f3a5548ea82f58; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git merge-base --is-ancestor "$report" "$task"
git merge-base --is-ancestor "$prior" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 1345cf5b8e3a9843ecc08aa78489c43de072ee6a46ecc869410050e8f09c8389 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s\n' tests/test_vpn_ui_dashboard.py tests/test_vpn_ui_sidebar.py vpn_ui/xgw/sidebar.py |
    diff - "$pin_dir/changed-files.txt"
printf '%s  %s\n' 45cc8207fde05e2f0c9190867eef77de8955b6860289e777458c61d056fca192 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
test "$(git diff --name-only "$release" "$code" -- README.md pyproject.toml config.example.toml src packaging vpn_ui third_party)" = vpn_ui/xgw/sidebar.py
git diff --exit-code af0aa32cf9a04b5a60e4845e87f3a5548ea82f58 "$code" -- \
    docs/helpers/noble_image_cache.py docs/helpers/noble_qt_image.py docs/helpers/noble_qt_environment.sh
mkdir -m 700 -- "$pin_dir/inputs" "$pin_dir/candidate"
inputs=$pin_dir/inputs
git -c tar.umask=0002 archive --format=tar -o "$inputs/candidate.tar" "$code"
printf '%s  %s\n' 93402a6164ae113bf24c6f8dbef32154a16d0946ef439cb2312e40beef61de1a candidate.tar >"$inputs/sources.sha256"
git -c tar.umask=0002 archive --format=tar -o "$inputs/parent.tar" "$parent"
printf '%s  %s\n' bf6938471f54cd620f51a22c5b097363ed7e14f78869cb266571a8610c9ba96b parent.tar >>"$inputs/sources.sha256"
tar -xf "$inputs/candidate.tar" -C "$pin_dir/candidate"
printf '%s  %s\n' 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb "$cache_dir/unit-qt-base.qcow2" \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$cache_dir/unit-qt-environment.txt" \
    dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 "$cache_dir/unit-qt-base.json" >"$pin_dir/cache.sha256"
sha256sum --strict -c "$pin_dir/cache.sha256"
install -m 0400 -- "$cache_dir/unit-qt-environment.txt" "$inputs/unit-qt-environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt >>"$inputs/sources.sha256"
(cd "$inputs" && sha256sum --strict -c -- sources.sha256)
cd "$pin_dir/candidate"
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
    --cache "$cache_dir" --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    --image-sha256 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 \
    --work "$pin_dir/trial" | tee "$pin_dir/TRIAL.json"
printf 'PIN=PASS\n'
~~~

## B. Воспроизведение и приёмка в одном госте

Передайте inputs отдельным диском readonly=on, смонтируйте ro. Запустите только trial/trial.qcow2 с -nic none. Задайте TEST_PY (Python подготовленного окружения) и XGW_INPUT_DIR. На родительском коде используйте два тестовых файла кандидата. Ожидаются 7 отказов: пять вариантов возврата стрелкой вверх (страны, компактная панель, свёрнутая страна, подписки, недавние) и два обновления с исчезновением результата при фокусе в дереве (страны и подписки). Четыре остальных случая должны пройти. На кандидате нужны TARGET 11/11, DASHBOARD 93/93, WINDOW 9/9, SIDEBAR 44/44 и X11 23/23, включая прежние проверки Ctrl+F, Escape и стрелки вниз. Сохраняйте отчёт при любой ошибке, независимые группы доведите до результата.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw ]]
work=$(mktemp -d /var/tmp/xgw-search-return.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/parent" "$work/candidate" "$work/reports"
tar -xf "$XGW_INPUT_DIR/parent.tar" -C "$work/parent"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
for file in tests/test_vpn_ui_dashboard.py tests/test_vpn_ui_sidebar.py; do
    cp -- "$work/candidate/$file" "$work/parent/$file"
done
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh"
bash "$work/candidate/docs/helpers/noble_qt_environment.sh" "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
targets=(
    tests/test_vpn_ui_dashboard.py::test_search_up_returns_focus_at_top_of_results
    tests/test_vpn_ui_dashboard.py::test_search_up_leaves_unfiltered_tree_navigation_unchanged
    tests/test_vpn_ui_sidebar.py::test_empty_search_result_focus_after_refresh
)
run_suite() (
    phase=$1 source=$2 platform=$3
    shift 3
    sandbox="$work/$phase"
    mkdir -m 700 -- "$sandbox" "$sandbox/home" "$sandbox/runtime" "$sandbox/tmp" "$sandbox/root"
    cd "$source"
    launcher=()
    if [[ "$platform" == xcb ]]; then
        launcher=(xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' dbus-run-session --)
    fi
    timeout -k 15s 30m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$sandbox/home" \
        XDG_RUNTIME_DIR="$sandbox/runtime" TMPDIR="$sandbox/tmp" XGW_ROOT="$sandbox/root" \
        PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM="$platform" \
        "${launcher[@]}" "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
        --basetemp="$sandbox/pytest" --junitxml="$work/reports/$phase.xml" \
        "$@" 2>&1 | tee "$work/reports/$phase.log"
)
baseline_rc=0
run_suite BASELINE "$work/parent" offscreen "${targets[@]}" || baseline_rc=$?
printf 'BASELINE RC=%s\n' "$baseline_rc"
failures=0
record() {
    phase=$1
    rc=0
    run_suite "$@" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
    if (( rc != 0 )); then failures=1; fi
}
record TARGET "$work/candidate" offscreen "${targets[@]}"
record DASHBOARD "$work/candidate" offscreen tests/test_vpn_ui_dashboard.py
record WINDOW "$work/candidate" offscreen tests/test_vpn_ui_window.py
record SIDEBAR "$work/candidate" offscreen tests/test_vpn_ui_sidebar.py
record X11 "$work/candidate" xcb "${targets[@]}" \
    tests/test_vpn_ui_dashboard.py::test_search_down_focuses_first_result \
    tests/test_vpn_ui_dashboard.py::test_search_escape_clears_only_focused_query \
    tests/test_vpn_ui_dashboard.py::test_search_shortcut_reselects_current_query
bash "$work/candidate/docs/helpers/noble_qt_environment.sh" "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf 'ENVIRONMENT=PASS\n'
[[ "$baseline_rc" -eq 1 && "$failures" -eq 0 ]]
~~~

В результатах проверьте отдельно, что при активном фильтре переход от первого сервера к заголовку раскрытой страны сохраняет обычную навигацию. Из заголовка стрелка вверх возвращает к полю поиска; у плоских списков возврат происходит из первой строки. Ctrl+Up и пустой запрос сохраняют штатное поведение. Сохраните запрос, активный сервер, закрытую карточку и состояние компактной панели; после временного исчезновения результатов возвращённый список не должен перехватывать фокус. Фикстуры проверяют отсутствие действий изменения шлюза. Перед выключением подтвердите отсутствие установленных файлов XGW и оставшихся процессов Qt/Xvfb тестовой сессии.

## C. Завершение гостя

Выключите измерительного гостя одним sudo-вызовом systemctl poweroff. Дождитесь окончания QEMU в той же оболочке на хосте. Задайте фактические QEMU_RC и XGW_SERIAL_LOG, подтвердите сохранность кеша и входов.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/trial/trial.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/candidate/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json"
sha256sum --strict -c "$pin_dir/cache.sha256"
(cd "$pin_dir/inputs" && sha256sum --strict -c -- sources.sha256)
~~~

Опубликуйте один обезличенный docs/reports/<UTC>_p2-gui-search-return-focus.md при любом исходе. Укажите SHA ТЗ, предыдущего отчёта, кандидата, родителя и хеши входов. Для PIN, BASELINE, TARGET, DASHBOARD, WINDOW, SIDEBAR, X11, ENVIRONMENT, CLEANUP, SHUTDOWN и APPLY=SKIPPED приведите фактические счётчики, RC и длительность. Зафиксируйте результат каждого нового сценария, положение фокуса, сохранение запроса, состояние карточки и активного сервера. Для BASELINE перечислите места семи ожидаемых отказов и четыре успешные проверки. Укажите первую незавершённую фазу и её причину.
