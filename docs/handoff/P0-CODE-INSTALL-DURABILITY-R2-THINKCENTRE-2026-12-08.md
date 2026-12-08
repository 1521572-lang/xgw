# ThinkCentre · P0 R2 · восстановление установки после сброса VM

На `ede277df` три целевых теста прошли. Полный набор из 219 тестов остановился по лимиту. Прежний комплект восстановился после сброса, перед которым в госте был вызван общий `sync`. Повторите сброс без общей синхронизации гостя в точке прерывания, сохранив метку на хосте. Раздельно выполните установочные, ядерные и дисковые проверки на `7214f842`. [Отчёт первого прогона](https://github.com/1521572-lang/xgw/blob/3b85d4d2504f7244298f587e652b309cc359a32c/docs/reports/2026-12-08T0100Z_p0-code-install-durability.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p0-code-install-durability-r2-2026-12-08-7214f842` |
| Кандидат | `7214f8420dc7384c2a053229141b614d40b80e08` |
| Родитель и предок бандла | `bfebe2eaa5f067cfa35130a85bbaeb1d5e223089` |
| Ветка бандла | `refs/heads/test/p0-code-install-durability-r2-20261208` |
| SHA-256 бандла | `7570e9cf90dfb69ff88b2ceaa353b57b6775ba40ad1ce9883b7a3aaa6ded366e` |

## A. Закрепление и контракты

Выполните первый блок в свежей одноразовой VM Ubuntu 24.04 amd64 с KVM, созданной на отдельном дисковом overlay. Для фазы B нужен доступ к сбросу именно этой VM через её консоль QEMU. Укажите полный `TASK_SHA` из ссылки на карточку и абсолютный `TEST_PY` с pytest и зависимостями XGW. Рабочий шлюз для карточки не используется.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
test "$ID" = ubuntu
test "$VERSION_ID" = 24.04
test "$(uname -m)" = x86_64
systemd-detect-virt --vm --quiet
test "$(id -u)" -ne 0
test ! -e /opt/xgw
test ! -e /usr/local/bin/xgw
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
parent=bfebe2eaa5f067cfa35130a85bbaeb1d5e223089
candidate=7214f8420dc7384c2a053229141b614d40b80e08
card=docs/handoff/P0-CODE-INSTALL-DURABILITY-R2-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p0-code-install-durability-r2.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p0-code.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 7570e9cf90dfb69ff88b2ceaa353b57b6775ba40ad1ce9883b7a3aaa6ded366e \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/p0-code-install-durability-r2-20261208
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'

durability_nodes=(
    tests/test_install.py::test_code_asset_sync_failure_stops_before_pausing_daemon
    tests/test_install.py::test_code_requires_durable_journal_before_replacing_files
    tests/test_install.py::test_code_keeps_rollback_files_until_journal_removal_is_durable
)
deselect=()
for node in "${durability_nodes[@]}"; do
    deselect+=("--deselect=$node")
done
phase() {
    local label=$1 budget=$2 rc=0
    shift 2
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        PYTHONPATH="$PWD/src" timeout -k 5s "$budget" "$TEST_PY" -B -m pytest -o addopts= \
        -p no:cacheprovider -q -rs --tb=short --basetemp "$work/$label" \
        --junitxml "$work/$label.xml" "$@" >"$work/$label.log" 2>&1 || rc=$?
    cat "$work/$label.log"
    printf '%s RC=%s\n' "$label" "$rc"
}
phase INSTALL 900s tests/test_install.py "${deselect[@]}"
phase CORES 420s tests/test_cores.py
phase DURABILITY 900s "${durability_nodes[@]}"
printf 'WORK=%s\n' "$work"
~~~

В `INSTALL` на подставной системе проверяется логика установки, штатные операции с журналом и отказ записи. Рекурсивный `fsync` по всему дереву исключён только из фикстуры подставной системы. Все три случая `DURABILITY` используют реальную синхронизацию, как и сброс VM. Если остановился один набор, сохраните его журнал и выполните остальные.

## B. Аварийный сброс с меткой на хосте

Выполните следующий блок **с хоста ThinkCentre**. Укажите `XGW_RESET_GUEST` как SSH-имя свежей одноразовой VM, `XGW_RESET_WORK` как сохранённый путь `WORK` из A и `TEST_PY` как тот же абсолютный путь к Python внутри гостя. Лог создаётся локально на хосте. Команда внутри гостя выводит метку в SSH, а не в файл гостевой ФС.

~~~bash
set -euo pipefail
umask 077
guest=${XGW_RESET_GUEST:?Укажите SSH-имя одноразовой VM}
vm_work=${XGW_RESET_WORK:?Укажите WORK из фазы A}
vm_python=${TEST_PY:?Укажите тот же абсолютный путь к Python в VM}
[[ "$vm_work" = /* && "$vm_python" = /* ]]
host_log=$(mktemp "$HOME/xgw-p0-reset-host.XXXXXXXX")
printf 'HOST_LOG=%s\n' "$host_log"
{
    printf 'work=%q\npython=%q\n' "$vm_work" "$vm_python"
    cat <<'GUEST'
set -euo pipefail
cd "$work/source"
exec env PYTHONPATH="$PWD/src" timeout -k 5s 240s "$python" -P -B \
    docs/helpers/install_code_reset_vm.py arm --work "$work"
GUEST
} | ssh -T -- "$guest" 'bash -s' 2>&1 | tee "$host_log"
~~~

Дождитесь в логе хоста строки `CUT_READY launcher_published <идентификатор>`. Проверьте имя и overlay одноразовой VM в её мониторе и выполните `system_reset` сразу после метки, без `sync`, штатной остановки или размонтирования внутри гостя. Разрыв SSH после сброса ожидаем. При остановке помощника до сброса начните фазу B в новом приватном каталоге. [Команда сброса QEMU](https://www.qemu.org/docs/master/system/monitor.html)

Из сохранённого лога хоста извлеките идентификатор метки, передайте его в гостевую фазу как `XGW_RESET_WITNESS`. Выполните блок в перезагруженной VM с прежним `XGW_RESET_WORK` и `TEST_PY`.

~~~bash
set -euo pipefail
systemd-detect-virt --vm --quiet
test "$(id -u)" -ne 0
work=${XGW_RESET_WORK:?Укажите рабочий каталог фазы arm в VM}
witness=${XGW_RESET_WITNESS:?Укажите идентификатор из метки в логе хоста}
[[ "$work" = /* && "$witness" =~ ^[0-9a-f]{32}$ ]]
test -x "${TEST_PY:?Укажите тот же абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
cd "$work/source"
PYTHONPATH="$PWD/src" timeout -k 5s 240s "$TEST_PY" -P -B \
    docs/helpers/install_code_reset_vm.py recover --work "$work" --witness "$witness" \
    | tee "$work/recover.log"
~~~

Для `RESET_VM=PASS` нужны полученная на хосте метка, новый идентификатор загрузки, сохранённый журнал незавершённой установки, `RECOVERY=PASS` и `RETRY=PASS`. Сверка включает исходные байты, режимы, launcher, тестовую настройку и успешный повтор с удалением резервов. Результат относится к сбросу гостевой ОС с диском QEMU.

Опубликуйте один обезличенный `<UTC>_p0-code-install-durability-r2.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Включите SHA ТЗ, кандидата, родителя и бандла, ОС, ядро, тип ФС и режим диска гостя, результаты `PIN`, `INSTALL`, `CORES`, `DURABILITY`, `RESET_VM` и первую ошибку. Для каждого набора приведите число тестов, пропуски и время. При недоступной консоли сброса укажите блокер и выполните A. Сырые журналы, JUnit, идентификаторы загрузки и хеши файлов оставьте в закрытых каталогах.
