# ThinkCentre · Proton · рабочая замена файлов XGW · R2

На `171246b4` прошли 28 контрактов и репетиция точного возврата. Новый тест остановился до установки: тестовый архив потерял подсекундные значения `mtime`, и `tar --compare` обнаружил расхождение. Рабочая фаза осталась `NOT_RUN`. [Отчёт R1](https://github.com/1521572-lang/xgw/blob/1e7d08bfcce70a5e704835a32b316b52be278792/docs/reports/2026-12-11T0207Z_proton-code-live.md)

Тестовый архив теперь создаётся GNU tar в формате PAX с проверяемой подсекундной меткой. Рабочий помощник проверяет типы и пути членов, извлекает копию GNU tar и выполняет строгую сверку извлечённого дерева до замены. После отката проверяются те же байты, права и временные метки. [Извлечение и метаданные GNU tar](https://www.gnu.org/software/tar/manual/html_node/extracting-files.html)

Рабочее окно ограничено кодом, файлами поставки, launcher и остановкой с запуском только `xgw.service`. A проверяет новый сценарий возврата в VM, B и C выполняются тестовой моделью в согласованное окно на локальной консоли. Рабочие юниты остаются эталоном для сверки, включая прежний `xgw.service`.

| Поле | Закреплённое значение |
|---|---|
| ID | `proton-code-live-r2-2026-12-11-01228af2` |
| Помощник и кандидат | `01228af2ac4f4fdc2bc14a090eff9dbbf3beb671` |
| Родитель и предок бандла | `0ce8f8013c1e730ddfe54c80f127e2e9ac32cf3b` |
| Ветка бандла | `refs/heads/test/proton-code-live-r2-20261211` |
| SHA-256 бандла | `635e9f7fd2a438d12d947a9442aa1369b340ab3c3d55caad314265c4cbf901ed` |
| Принятый исходник релиза | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 Linux-архива | `bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b` |

## A. Закрепление и испытание возврата

Выполните из полного клона в одноразовой Ubuntu 24.04 amd64 обычным пользователем. Укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest. Сохраняйте журналы локально.

~~~bash
#!/usr/bin/env bash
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
parent=0ce8f8013c1e730ddfe54c80f127e2e9ac32cf3b
candidate=01228af2ac4f4fdc2bc14a090eff9dbbf3beb671
ref=refs/heads/test/proton-code-live-r2-20261211
card=docs/handoff/PROTON-CODE-LIVE-R2-THINKCENTRE-2026-12-11.md
artifact=docs/handoff/artifacts/xgw-proton-code-live-r2.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-proton-code-live-r2.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 635e9f7fd2a438d12d947a9442aa1369b340ab3c3d55caad314265c4cbf901ed \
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

~~~bash
export PYTHONPATH="$PWD:$PWD/src" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTEST_ADDOPTS=
export XGW_ROOT="$work/root-tests"
timeout -k 5s 240 "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q -rs \
    --basetemp "$work/pytest" --junitxml="$work/window-contracts.xml" \
    tests/test_proton_code_live.py tests/test_install_code_live.py \
    tests/test_install_code_runtime.py tests/test_install_code_readiness.py \
    >"$work/window-contracts.log" 2>&1
printf 'WINDOW_CONTRACTS=PASS\n'
~~~

Проверьте полный возврат из фактической копии R2 через помощник из этой ревизии теми же командами, что в блоке B предыдущей карточки. Обе проверки должны завершиться успешно. Подготовьте из закреплённой ревизии отдельный tar с помощниками и их зависимостями, чтобы перенести его из гостя в локальную подготовку рабочего окна.

~~~bash
worker="$work/window.tar"
git -C "$work/git" archive --output="$worker" "$candidate" src \
    docs/helpers/proton_code_live.py docs/helpers/proton_code_rehearsal.py \
    docs/helpers/install_code_live.py docs/helpers/install_code_readiness.py \
    docs/helpers/install_code_runtime.py
sha256sum -- "$worker"
~~~

В отчёте A укажите исход теста отказа контрольного HTTPS после запуска кандидата, возврат файлов с исходной подсекундной меткой, запуск прежнего демона в модели и отсутствие команд к ядрам. [Предыдущая карточка](https://github.com/1521572-lang/xgw/blob/b6c28179d2a341668092d56ba58cf01b7070de7d/docs/handoff/PROTON-CODE-REHEARSAL-THINKCENTRE-2026-12-11.md#b-установка-в-префикс-и-возврат-из-реального-архива)

## B. Рабочее окно

Запускайте B после успешного A в согласованное окно с локальной консоли. Сохраните приватно исходные состояния DHCP и перехвата, краткий статус юнитов, контрольный HTTPS, копию SQLite через `.backup` и контрольные суммы настроек. Укажите абсолютные пути `RELEASE_ARCHIVE`, `CURRENT_PAYLOAD` и `WINDOW_ARCHIVE` к архиву R4, сверенной копии рабочего пакета и подготовленному `window.tar`. Передайте `WINDOW_SHA256`, записанный в A, и `CURRENT_PAYLOAD_SHA256` из записи R2. При расхождении источника, каталога установленного пакета, юнита или базы зафиксируйте отличие до запуска обновления.

~~~bash
set -euo pipefail
umask 077
[[ "${RELEASE_ARCHIVE:?}" = /* && "${CURRENT_PAYLOAD:?}" = /* && "${WINDOW_ARCHIVE:?}" = /* ]]
[[ "${WINDOW_SHA256:?}" =~ ^[0-9a-f]{64}$ && "${CURRENT_PAYLOAD_SHA256:?}" =~ ^[0-9a-f]{64}$ ]]
stage=$(sudo -n mktemp -d /var/backups/xgw-proton-window.XXXXXXXX)
sudo -n install -m 0600 -- "$WINDOW_ARCHIVE" "$stage/window.tar"
sudo -n install -m 0600 -- "$RELEASE_ARCHIVE" "$stage/release.tar.gz"
sudo -n install -m 0600 -- "$CURRENT_PAYLOAD" "$stage/current-payload.tar"
printf '%s  %s\n' "$WINDOW_SHA256" "$stage/window.tar" \
    "$CURRENT_PAYLOAD_SHA256" "$stage/current-payload.tar" \
    bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b "$stage/release.tar.gz" |
    sudo -n sha256sum --strict -c -
sudo -n tar --compare --numeric-owner --directory=/ --file="$stage/current-payload.tar"
sudo -n tar -xf "$stage/window.tar" -C "$stage"
unit="${stage##*/}.service"
printf 'PRIVATE_STAGE=%s\nPRIVATE_UNIT=%s\n' "$stage" "$unit"
sudo -n /usr/bin/systemd-run --unit="$unit" --wait --collect --property=Type=exec \
    --property=UMask=0077 /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$stage:$stage/src" /usr/bin/python3 -B -P -m docs.helpers.proton_code_live --work "$stage"
~~~

Если процесс завершился с ошибкой, сохраните точную фазу и строки `APPLY`/`ROLLBACK` из журнала временного юнита. При `ROLLBACK=PASS` проверьте работоспособность исходного шлюза. При `ROLLBACK=FAILED` или прерывании задачи оставьте приватный каталог с фактическим архивом и файлами восстановления. Продолжайте с локальной консоли по результатам проверки транзакции и состояния демона.

## C. Контроль и отчёт

1. После `APPLY=PASS` подтвердите свежий статус `xgw`, неизменные процессы ядер, предыдущий юнит на диске, совпадение настроек и целостность SQLite. Повторите исходный HTTPS-контроль и проверьте DHCP и перехват. Сохраните журналы и текущий идентификатор запуска приватно.
2. Запустите `xgw gui` обычным пользователем. Проверьте замену старого окна, обе темы, боковую панель и трей. Перезагрузите веб-панель без кэша, проверьте `/` и `/zapret2`. Если рабочий контур прошёл, а проблема только в GUI, переключитесь на `xgw gui --set-default builtin` и зафиксируйте остаток.
3. Опубликуйте `<UTC>_proton-code-live-r2.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, бандла, помощника, принятого кода и релизного архива, число контрактов A, допуск B, исход установки или возврата, состояние шлюза и интерфейса. Архивы фактических файлов, хэши настроек, журналы и файлы сеансов оставьте локально. Полный `PASS` открывает подготовку интеграции ветки.
