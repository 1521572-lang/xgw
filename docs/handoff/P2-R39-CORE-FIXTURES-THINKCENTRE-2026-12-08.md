# ThinkCentre · P2 · фикстуры замены файлов ядер R39

Проверка срока актуальности снимка принята на `3da21268`. Все целевые сценарии прошли. Первый прогон `STATUS` выявил плавающий сбой проверки загруженного образа ядра. При десяти отдельных прогонах проверка падала четыре раза на кандидате и три на его родителе. Повтор полного `STATUS` дал 77/77. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/c01f0f836068fb96d109a64607678a4ea32310b7/docs/reports/2026-12-08T2004Z_p2-status-timestamp-window.md)

Кандидат моделирует обновление файлов Xray и sing-box атомарной заменой в трёх тестовых модулях. Проверки по-прежнему отличают разные байты при одинаковом размере, принимают замену на идентичное содержимое и отбрасывают замер при смене контекста. Образ из `/proc/<pid>/exe`, установленный бинарник и смена процесса моделируются отдельными шагами.

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-r39-core-fixtures-2026-12-08-d92e5c56` |
| Кандидат | `d92e5c565d3186fc0a86157c1a079aecf6c3d94e` |
| Родитель и предок бандла | `777174fb40f64ccea611d3a714fe4b70383de0a1` |
| Ветка бандла | `refs/heads/test/p2-r39-core-fixtures-20261208` |
| SHA-256 бандла | `4a74e683afadd15506c8f6d644e4b0af155b798d59ec8d7238d776ecd23aa77f` |

## A. Стенд и закрепление

Используйте одноразовую VM Ubuntu 24.04 amd64 без входа по SSH, консоль или cloud-init и обычного пользователя. Укажите полный `TASK_SHA` карточки и абсолютный `TEST_PY` с pytest. Сценарии используют временный префикс, тестовые файлы, отдельные процессы и loopback гостя.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
test "$ID" = ubuntu
test "$VERSION_ID" = 24.04
test "$(uname -m)" = x86_64
systemd-detect-virt --vm --quiet
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
parent=777174fb40f64ccea611d3a714fe4b70383de0a1
candidate=d92e5c565d3186fc0a86157c1a079aecf6c3d94e
ref=refs/heads/test/p2-r39-core-fixtures-20261208
card=docs/handoff/P2-R39-CORE-FIXTURES-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p2-r39-core-fixtures.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p2-r39-core-fixtures.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 4a74e683afadd15506c8f6d644e4b0af155b798d59ec8d7238d776ecd23aa77f \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -c http.version=HTTP/1.1 -C "$work/git" fetch --depth=1 --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
~~~

## B. Приёмка фикстур и смежных контрактов

Выполните десять независимых запусков одних и тех же проверок и затем три полных набора. Сохраните все исходы, включая первую ошибку.

~~~bash
export PYTHONPATH="$PWD/src"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN XGW_ROOT="$work/root-$label" \
        timeout -k 5s "$limit" "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
        -q -rs --tb=short --basetemp "$work/$label" --junitxml="$work/$label.xml" "$@" \
        >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
for run in {01..10}; do
    phase "REPEAT_$run" 120s \
        tests/test_runtime.py::test_measurement_generation_uses_binary_content_and_invocation \
        tests/test_runtime.py::test_systemd_measurement_distinguishes_loaded_bytes_and_rejects_a_race \
        tests/test_singbox.py::test_bridge_measurement_context_requires_active_slot_and_matching_configs \
        tests/test_freepool_traffic.py::test_pool_servers_are_measured_one_per_step
done
phase STATUS 420s tests/test_runtime.py
phase SINGBOX 480s tests/test_singbox.py
phase POOL 480s tests/test_freepool_traffic.py
~~~

- `REPEAT_01`–`REPEAT_10`. Приведите каждый исход и суммарный результат. Ожидается десять успешных запусков без пропусков. Подтвердите неизменность ключа при идентичной замене, смену ключей при других байтах того же размера, отказ при изменении процесса и сохранение последнего принятого замера при замене бинарника во время пробы.
- `STATUS`, `SINGBOX` и `POOL`. Приведите исходы полных наборов и числа успешных, упавших и пропущенных проверок. Используйте фикстуры и временные файлы гостя.

Опубликуйте один обезличенный отчёт `<UTC>_p2-r39-core-fixtures.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и SHA-256 бандла, исходы всех фаз, число тестов, первую ошибку и версии среды.
