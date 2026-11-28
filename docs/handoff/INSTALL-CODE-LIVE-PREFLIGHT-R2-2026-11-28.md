# ThinkCentre · повтор допуска к обновлению рабочего кода XGW

Ubuntu 24.04 LTS amd64. Рабочий кандидат `08f21e2e09d0c9dbd6bde2369289e33fdaff0fc4`, ревизия проверки `f3ff4c30c54a233a022902bfcda83b970d3ef271`, исходный комплект `6113fc7d8cce8d5fa45aea033d02ec4b0b608425`. На первом проходе совпали 624 файла, штатный launcher и поля служб. HTTPS не выполнялся из-за отсутствия временного файла поколений после перезагрузки. При загрузке возможен штатный `legacy`: его нужно подтвердить одновременно по свежему статусу XGW, состоянию systemd и отсутствию маркера managed. [Отчёт первого прохода](https://github.com/1521572-lang/xgw/blob/20c4bdf64c03336cd497bebd5da47ae1d6971e67/docs/reports/2026-11-28T182137Z_install-code-live-preflight.md)

Flash сама запускает команды и публикует один обезличенный отчёт при любом исходе. Если терминал или sudo недоступны, запросить доступ и выполнить остальные фазы. Проверка читает состояние, готовит два локальных эталона и выполняет один запрос через штатный прокси. Переход на blue/green, обновление кода и перезапуск служб в этом задании не требуются. Рабочее обновление требует отдельного согласованного окна.

## Команды

Запустить из полного клона XGW обычным пользователем. При отдельном окружении pytest задать абсолютный путь `XGW_TEST_PYTHON`. `PRIVATE_ARTIFACTS` указывает на закрытые журналы.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 && $(dpkg --print-architecture) == amd64 ]]
REPO=$(git rev-parse --show-toplevel)
CODE=f3ff4c30c54a233a022902bfcda83b970d3ef271
APP=08f21e2e09d0c9dbd6bde2369289e33fdaff0fc4
BASELINE=6113fc7d8cce8d5fa45aea033d02ec4b0b608425
HANDOFF=44803953c5c68b7eee48c819e610ec2363dd7971
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
BUNDLE=docs/handoff/artifacts/xgw-install-code-runtime-legacy.bundle
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
D=$(mktemp -d "${TMPDIR:-/tmp}/xgw-handoff.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\nCANDIDATE %s\nOS %s\n' "$D" "$CODE" "$PRETTY_NAME"

git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:$BUNDLE" >"$D/code.bundle"
if ! git -C "$REPO" cat-file -e "$BASE^{commit}"; then
    git -C "$REPO" fetch --no-tags origin "$BASE"
fi
printf '%s  %s\n' 'e919cd2b01bcf7656f013af4f06a14de50cf0db81eca198f42205466e3360e42' "$D/code.bundle" | sha256sum --check --status -
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]

mkdir "$D/tree" "$D/tmp" "$D/baseline"
git -C "$REPO" archive "$CODE" src tests packaging docs/helpers third_party vpn_ui README.md \
    pyproject.toml config.example.toml |
    tar -x -C "$D/tree"
git -C "$REPO" archive "$BASELINE" src packaging vpn_ui third_party README.md pyproject.toml config.example.toml |
    tar -x -C "$D/baseline"
git -C "$REPO" diff --exit-code "$APP" "$CODE" -- src packaging third_party vpn_ui config.example.toml
git -C "$REPO" diff --name-only "$BASELINE" "$APP" -- src packaging third_party vpn_ui config.example.toml \
    >"$D/payload.paths"
cd "$D/tree"
export PYTHONPATH="$PWD:$PWD/src:$PWD/tests" TMPDIR="$D/tmp" XGW_ROOT="$D/test-root"
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTEST_ADDOPTS=
unset XGW_XRAY_BIN XGW_SINGBOX_BIN XGW_TEST_FREEPOOL_XRAY PYTHONOPTIMIZE

run() {
    local label=$1 rc=0
    shift
    "$@" >"$D/$label.log" 2>&1 || rc=$?
    printf '%s=%s\n' "$label" "$rc" | tee -a "$D/status"
}

fields() {
    local unit data
    for unit in xgw.service xgw-xray.service xgw-singbox.service \
                xgw-singbox-blue.service xgw-singbox-green.service; do
        data=$(timeout -k 1 4 systemctl show "$unit" -p LoadState -p ActiveState -p MainPID -p ExecMainStartTimestampMonotonic) ||
            [[ "$data" == *'LoadState=not-found'* ]] || return 1
        [[ "$data" == *'LoadState='* && "$data" == *'ActiveState='* && "$data" == *'MainPID='* ]] ||
            return 1
        printf '%s\n%s\n' "$unit" "$data"
    done
}

runtime_read() {
    sudo -n /usr/bin/timeout -k 2 35 /usr/bin/python3 -I -B \
        "$D/tree/docs/helpers/install_code_runtime.py" "$1"
}

settings() {
    runtime_read settings
}

compare() {
    local label=$1
    shift
    if [[ -f "$D/$label.before" ]] &&
       "$@" >"$D/$label.after" 2>"$D/$label.after.err"; then
        if cmp -s "$D/$label.before" "$D/$label.after"; then
            printf '%s=MATCH\n' "$label"
        else
            printf '%s=DRIFT\n' "$label"
        fi
    else
        printf '%s=UNKNOWN\n' "$label"
    fi
}

payload() {
    timeout -k 5 120 "$TEST_PY" -I -B - "$PWD" "$D" <<'PY'
import runpy
import sys
from pathlib import Path

source, work = map(Path, sys.argv[1:])
paths = (work / "payload.paths").read_text().splitlines()
assert len(paths) == 9 and all(p.startswith("src/xgw/") and p.endswith(".py") for p in paths)
build = runpy.run_path(str(source / "packaging/build_release.py"))
for tree, staged in ((source, work / "new-payload"), (work / "baseline", work / "old-payload")):
    build["stage_sources"](tree, staged)
print("PAYLOAD=CODE_ONLY CHANGED=9")
PY
}

attest() {
    /usr/bin/timeout -k 2 45 /usr/bin/python3 -I -B docs/helpers/install_code_readiness.py \
        "$D/old-payload" "$D/new-payload" --root /
}

entrypoint() {
    local configured
    configured=$(timeout -k 1 5 systemctl show xgw.service -p ExecStart --value) || return 1
    [[ "$configured" == *'path=/usr/local/bin/xgw ; argv[]=/usr/local/bin/xgw run ;'* ]] || return 1
    [[ -x /usr/local/bin/xgw && ! -L /usr/local/bin/xgw ]] || return 1
    grep -Fqx 'sys.path.insert(0, "/opt/xgw/lib")' /usr/local/bin/xgw || return 1
    timeout -k 1 8 /usr/local/bin/xgw --version || return 1
    echo 'ENTRYPOINT=STANDARD'
}

runtime() {
    local endpoint port slot
    endpoint=$(runtime_read runtime) || return 1
    read -r slot port <<< "$endpoint" || return 1
    printf 'SINGBOX_SLOT=%s\n' "$slot"
    timeout -k 2 16 curl -q -fsS --noproxy '' --proxy "http://127.0.0.1:$port" \
        --proto '=https' --max-time 12 --max-filesize 131072 --output /dev/null \
        --write-out 'HTTP %{http_code} BYTES %{size_download}\n' \
        'https://cdn.jsdelivr.net/npm/material-design-icons@3.0.1/iconfont/MaterialIcons-Regular.woff'
}

fields >"$D/HOST_FIELDS.before" 2>"$D/HOST_FIELDS.before.err" || rm -f -- "$D/HOST_FIELDS.before"
if sudo -n true 2>/dev/null; then
    settings >"$D/HOST_SETTINGS.before" 2>"$D/HOST_SETTINGS.before.err" ||
        rm -f -- "$D/HOST_SETTINGS.before"
fi
run COMPILE timeout -k 2 60 "$TEST_PY" -B -P -m compileall -q src/xgw
run CONTRACTS timeout -k 4 240 "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    --color=no -q -rs -rfE --tb=short --show-capture=no tests/test_install.py \
    tests/test_install_code_readiness.py tests/test_install_code_runtime.py tests/test_freepool_sources.py \
    -k 'readiness or runtime or retry_recovers_interrupted or complete_previous_package or last_good or lease_follows'
tail -n 10 "$D/CONTRACTS.log"
run PAYLOAD payload
if grep -qx 'PAYLOAD=0' "$D/status"; then
    run INSTALLED attest
    if grep -qx 'INSTALLED=0' "$D/status"; then cat "$D/INSTALLED.log"; fi
else
    echo 'INSTALLED=NOT_RUN payload failed' | tee -a "$D/status"
fi
run ENTRYPOINT entrypoint
grep -x 'ENTRYPOINT=STANDARD' "$D/ENTRYPOINT.log" || true
if sudo -n true 2>/dev/null; then
    run RUNTIME runtime
    grep -E '^(SINGBOX_SLOT=(legacy|blue|green)|HTTP [0-9]{3} BYTES [0-9]+|SINGBOX_[A-Z_]+|XGW_[A-Z_]+|HOST_STATE_UNREADABLE|SYSTEMD_READ_FAILED)$' \
        "$D/RUNTIME.log" || true
else
    echo 'RUNTIME=NOT_RUN sudo unavailable' | tee -a "$D/status"
fi
compare HOST_SETTINGS settings | tee -a "$D/status"
compare HOST_FIELDS fields | tee -a "$D/status"
BASH
~~~

## Решение по допуску

- `READY` требует `COMPILE=0`, `CONTRACTS=0`, `PAYLOAD=0`, `INSTALLED=0`, `ENTRYPOINT=STANDARD`, `RUNTIME=0`, HTTP 200 с положительным размером тела и `MATCH` обоих снимков хоста. Установленный агрегат должен показать `state=BASELINE`, `code_only=true`, `changed=9` и нули `missing/extra/drift`.
- В legacy ожидаются свежий статус с `active=legacy`, один активный штатный `xgw-singbox.service`, остановленные либо отсутствующие blue/green, отсутствие managed-маркера и переходов. Временный файл поколений может отсутствовать. В снимке настроек отсутствие отмечается как `ABSENT`. Переход между присутствием и отсутствием будет `DRIFT`. В managed режиме нужны читаемый файл с нужным слотом, соответствующий статус, ровно один активный слот и согласованный маркер. Записать только имя подтверждённого слота.
- `ALREADY_CANDIDATE` при `state=CANDIDATE`. Хэши устанавливают ревизию на диске. Запущенный код требует отдельного подтверждения.
- `BLOCKED` при противоречии статуса, маркера, юнитов или отсутствии любого условия допуска. Указать безопасный класс причины. При неудаче контрольного HTTPS не повторять запрос и сохранить тот же URL. При блокере до запроса указать `HTTPS=NOT_RUN`.
- Опубликовать версии, UTC, SHA, агрегаты и исходы. Приватные хэши, поля служб, PID, порты, файлы и полный журнал остаются на ThinkCentre. Перед рабочим обновлением повторить исходную сверку в отдельном согласованном окне и подготовить закрытую копию действующего комплекта для возврата.

## Автоматическая публикация

Flash публикует один обезличенный отчёт при любом исходе. Включить SHA карточки и кандидата, UTC, версии Ubuntu, Python и pytest, исходы фаз и агрегаты. Задать абсолютный путь к подготовленному Markdown в `REPORT_SRC`. Выполнить из полного клона XGW. При недостатке прав записи запросить доступ и повторить с тем же отчётом.

~~~bash
(
    set -euo pipefail
    umask 077
    [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
    ref=refs/heads/docs/thinkcentre-updates
    repo=$(git rev-parse --show-toplevel)
    pub=$(mktemp -d)
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_install-code-live-preflight-r2.md
    export GIT_INDEX_FILE="$pub/index"
    local_ref=refs/xgw-report/$(basename "$pub")
    cleanup() {
        git -C "$repo" update-ref -d "$local_ref"
        rm -f -- "$GIT_INDEX_FILE"
        rmdir -- "$pub"
    }
    trap cleanup EXIT
    blob=$(git -C "$repo" hash-object -w -- "$REPORT_SRC")
    for i in 1 2 3; do
        git -C "$repo" fetch --quiet --no-tags --no-write-fetch-head origin "$ref:$local_ref"
        tip=$(git -C "$repo" rev-parse "$local_ref")
        if prev=$(git -C "$repo" rev-parse --verify "$tip:$file" 2>/dev/null); then
            [[ $prev == "$blob" ]] || exit 1
            printf 'PUBLISHED %s %s\n' "$tip" "$file"
            exit 0
        fi
        git -C "$repo" read-tree "$tip"
        git -C "$repo" update-index --add --cacheinfo "100644,$blob,$file"
        tree=$(git -C "$repo" write-tree)
        commit=$(git -C "$repo" -c user.name='XGW acceptance' \
            -c user.email='1521572-lang@users.noreply.github.com' \
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre live code preflight R2')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
