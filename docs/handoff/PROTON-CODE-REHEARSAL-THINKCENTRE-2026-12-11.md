# ThinkCentre · Proton · репетиция обновления только файлов XGW

В рабочем окне на `1914cda3` прошла исходная сверка: настройки совпали, SQLite вернула `ok`, контрольный HTTPS — 200. Полная установка осталась `NOT_RUN`: на физической машине с ext4 отсутствует проверенный возврат системного тома. Содержимое исходного пакета и старый `xgw.service` уже сохранены и проверены. [Отчёт рабочего окна](https://github.com/1521572-lang/xgw/blob/759590de0a3b49ed77ae021691dd3aebce650d0c/docs/reports/2026-12-11T0127Z_proton-ui-live-install.md)

Задание проверяет меньший объём установки: файлы приложения заменяет штатная транзакция `Installer._code()` в отдельном префиксе VM. В качестве базы используется фактический архив программы R2. Проверяются точный возврат файлов и режимов, запуск CLI из префикса, сохранность настроек, базы и прежнего юнита. Исход задачи определит, можно ли готовить отдельное окно с перезапуском только `xgw.service`.

| Поле | Закреплённое значение |
|---|---|
| ID | `proton-code-rehearsal-2026-12-11-56cc6013` |
| Помощник и кандидат | `56cc60131660f1b95dd44d3df38b35c05590d89b` |
| Родитель и предок бандла | `072f198b8da799180892bc4557f4a74f74188cf7` |
| Ветка бандла | `refs/heads/test/proton-code-rehearsal-20261211` |
| SHA-256 бандла | `6645b0a6d9d2f5bcbc2bcf38504bc05310e211a405c5bcce531d29fcd2ba6b0f` |
| Принятый исходник релиза | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 Linux-архива | `bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b` |

## A. Стенд и привязка

Используйте обычного пользователя одноразовой VM Ubuntu 24.04 amd64, полный `TASK_SHA` коммита публикации карточки и абсолютный `TEST_PY` с pytest. Передайте в VM приватные копии принятого Linux-архива и архива `current-payload.tar` из R2. Второй архив содержит только сохранённый код, launcher и прежний юнит. Передачу обоих файлов проверьте по SHA-256. Путь к дополнительной копии `/etc/xgw` или рабочей SQLite здесь не используется.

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
parent=072f198b8da799180892bc4557f4a74f74188cf7
candidate=56cc60131660f1b95dd44d3df38b35c05590d89b
ref=refs/heads/test/proton-code-rehearsal-20261211
card=docs/handoff/PROTON-CODE-REHEARSAL-THINKCENTRE-2026-12-11.md
artifact=docs/handoff/artifacts/xgw-proton-code-rehearsal.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-proton-code-rehearsal.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 6645b0a6d9d2f5bcbc2bcf38504bc05310e211a405c5bcce531d29fcd2ba6b0f \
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

## B. Установка в префикс и возврат из реального архива

В том же сеансе задайте абсолютные пути `RELEASE_ARCHIVE` и `CURRENT_PAYLOAD` и полный `CURRENT_PAYLOAD_SHA256` из приватной записи сверки R2. Отдельно зафиксируйте оба кода возврата. Скрипт создаёт и удаляет собственный временный префикс внутри гостевой VM.

~~~bash
[[ "${RELEASE_ARCHIVE:?}" = /* && "${CURRENT_PAYLOAD:?}" = /* ]]
[[ "${CURRENT_PAYLOAD_SHA256:?}" =~ ^[0-9a-f]{64}$ ]]
printf '%s  %s\n' bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b \
    "$RELEASE_ARCHIVE" | sha256sum --strict -c -
printf '%s  %s\n' "$CURRENT_PAYLOAD_SHA256" "$CURRENT_PAYLOAD" | sha256sum --strict -c -
mkdir "$work/archive"
tar -xf "$RELEASE_ARCHIVE" -C "$work/archive"
export PYTHONPATH="$PWD:$PWD/src"
export PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1

contract_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN XGW_ROOT="$work/root-tests" \
    timeout -k 5s 240 "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q -rs \
    --basetemp "$work/pytest" --junitxml="$work/contracts.xml" \
    tests/test_install_code_readiness.py tests/test_install_code_runtime.py \
    >"$work/contracts.log" 2>&1 || contract_rc=$?
printf 'CONTRACTS_RC=%s\n' "$contract_rc"

rehearsal_rc=0
timeout -k 5s 360 "$TEST_PY" -B -P -m docs.helpers.proton_code_rehearsal \
    --backup "$CURRENT_PAYLOAD" --source "$work/archive/xgw" --output "$work" \
    >"$work/rehearsal.log" 2>&1 || rehearsal_rc=$?
grep -E '^(CODE_INSTALL=PASS|EXACT_ROLLBACK=PASS)' "$work/rehearsal.log" || true
printf 'REHEARSAL_RC=%s\n' "$rehearsal_rc"
~~~

Сопоставьте исполняемую команду и зависимости сохранённого юнита с уже зарегистрированными службами на ThinkCentre только чтением. Укажите, достаточно ли имеющегося `ExecStart` и установленных вспомогательных юнитов для запуска проверенного кода. Опишите отличия, которые помешали бы запуску, если они обнаружатся. Этот этап проверяет файлы и CLI; перезапуск демона и проверка перехода рабочего трафика относятся к отдельному рабочему окну.

## Отчёт

Опубликуйте `<UTC>_proton-code-rehearsal.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите SHA карточки, помощника, родителя и релизного архива, число контрактов, результаты установки и точного возврата, первую ошибку, сверку прежнего юнита и зависимости для следующего этапа. Архив исходной установки, хэш закрытой копии, её пути и журналы оставьте внутри стенда.
