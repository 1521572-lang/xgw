# ThinkCentre · P0 · устойчивость установки к аварийному сбросу VM

Сверьте устойчивость замены кода в отдельном префиксе. Предыдущий стенд подтвердил восстановление после завершения установщика в четырёх точках. Новый кандидат закрепляет подготовленные файлы и запись операции до переименований, а удаление записи до очистки резервов. [Отчёт прерывания процесса](https://github.com/1521572-lang/xgw/blob/63b47946c01abba0ae22ebfd6bea005a25363dae/docs/reports/2026-11-28T175838Z_install-code-interruption.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p0-code-install-durability-2026-12-08-ede277df` |
| Кандидат | `ede277dfc96f7a975b56f0cee61b455d79af4974` |
| Родитель и предок бандла | `9b5cdf2ab468a88363f2774a096fb0d4a30ff565` |
| Ветка бандла | `refs/heads/test/p0-code-install-durability-20261208` |
| SHA-256 бандла | `e840b070e1acadb3dff5a4e8e48aa6083b45176f23b587367cb18dd081ea9ffd` |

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
parent=9b5cdf2ab468a88363f2774a096fb0d4a30ff565
candidate=ede277dfc96f7a975b56f0cee61b455d79af4974
card=docs/handoff/P0-CODE-INSTALL-DURABILITY-THINKCENTRE-2026-12-08.md
artifact=docs/handoff/artifacts/xgw-p0-code-install-durability.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-p0-code.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' e840b070e1acadb3dff5a4e8e48aa6083b45176f23b587367cb18dd081ea9ffd \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/p0-code-install-durability-20261208
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
contracts_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    PYTHONPATH="$PWD/src" timeout -k 5s 600s "$TEST_PY" -B -m pytest -o addopts= \
    -p no:cacheprovider -q -rs --tb=short --basetemp "$work/contracts" \
    --junitxml "$work/contracts.xml" tests/test_install.py tests/test_cores.py \
    || contracts_rc=$?
printf 'CONTRACTS RC=%s\n' "$contracts_rc"
~~~

В отчёте отдельно отметьте три новых теста. Проверка записи подготовленных файлов должна остановить замену до паузы демона. Ошибка синхронизации журнала должна оставить старый код на месте. Ошибка синхронизации удаления журнала должна сохранить резервы, а повтор должен убрать их.

## B. Аварийный сброс гостя в точке установки

Помощник создаёт обычным пользователем изолированный префикс внутри `work`, записывает исходные хеши и права, затем останавливается после записи нового launcher при существующем журнале операции. Откройте лог из второй сессии, дождитесь `CUT_READY launcher_published` и сохраните путь `work` в закрытом логе. [Команда сброса QEMU](https://www.qemu.org/docs/master/system/monitor.html)

~~~bash
printf 'WORK=%s\n' "$work"
PYTHONPATH="$PWD/src" timeout -k 5s 240s "$TEST_PY" -P -B \
    docs/helpers/install_code_reset_vm.py arm --work "$work" >"$work/arm.log" 2>&1
~~~

Проверьте через монитор QEMU имя одноразовой VM и выделенный overlay. Выполните `system_reset` через монитор этой VM после метки `CUT_READY`. Помощник ждёт сброса, поэтому остановка arm по таймауту до метки или до команды сброса означает, что фаза не состоялась. После загрузки укажите прежний `XGW_RESET_WORK` и тот же абсолютный `TEST_PY`.

~~~bash
set -euo pipefail
systemd-detect-virt --vm --quiet
test "$(id -u)" -ne 0
work=${XGW_RESET_WORK:?Укажите рабочий каталог фазы arm в VM}
[[ "$work" = /* ]]
test -x "${TEST_PY:?Укажите тот же абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
grep -Fx 'CUT_READY launcher_published' "$work/arm.log"
cd "$work/source"
PYTHONPATH="$PWD/src" timeout -k 5s 240s "$TEST_PY" -P -B \
    docs/helpers/install_code_reset_vm.py recover --work "$work" | tee "$work/recover.log"
~~~

Для `RESET_VM=PASS` нужен новый идентификатор загрузки, сохранённый журнал незавершённой установки в точке сброса, `RECOVERY=PASS` и `RETRY=PASS`. Сверка включает возврат байтов, режимов, исходного launcher и настройки, а затем повторную замену, запуск launcher и удаление резервов. Этот этап проверяет сброс гостевой ОС с диском QEMU. Физическое отключение питания и отказы носителя остаются отдельными этапами.

Опубликуйте один обезличенный `<UTC>_p0-code-install-durability.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Включите SHA ТЗ, кандидата, родителя и бандла, ОС, ядро, тип ФС и режим диска гостя, результаты `PIN`, `CONTRACTS`, `RESET_VM` и первую ошибку. При недоступной консоли сброса укажите блокер и выполните A. Сырые журналы, JUnit, идентификаторы загрузки и хеши файлов оставьте в закрытом каталоге VM.
