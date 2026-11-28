# ThinkCentre · допуск к обновлению рабочего кода XGW

Ubuntu 24.04 LTS amd64. Код кандидата `08f21e2e09d0c9dbd6bde2369289e33fdaff0fc4`. Ревизия проверки `63a196a7f7b6ad8630afdfbccc193d98cbc5fff2` содержит тот же устанавливаемый код и новый помощник сравнения. Последняя установленная подтверждённая ревизия — `6113fc7d8cce8d5fa45aea033d02ec4b0b608425`. В отдельном префиксе прошли обычные ошибки, обрыв процесса, повторный обрыв при восстановлении и чистая установка. Перед запросом рабочего окна сверяем весь управляемый комплект на диске, следы незавершённой замены и текущее обслуживание VPN. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/63b47946c01abba0ae22ebfd6bea005a25363dae/docs/reports/2026-11-28T175838Z_install-code-interruption.md)

Flash сама выполняет команды и публикует один обезличенный отчёт при любом исходе. При отсутствии терминала или sudo запросить доступ и выполнить доступные фазы. Этот проход читает состояние, составляет два эталона в приватном каталоге и выполняет один ограниченный HTTPS-запрос через локальный прокси Xray. Рабочее обновление и перезапуск демона требуют отдельного согласованного окна. Ядра, политика, системные юниты и пользовательский трафик в этом задании не перенастраиваются.

## Команды

Запустить из полного клона XGW обычным пользователем. При отдельном окружении pytest задать абсолютный путь `XGW_TEST_PYTHON`. `PRIVATE_ARTIFACTS` указывает на закрытые журналы.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 && $(dpkg --print-architecture) == amd64 ]]
REPO=$(git rev-parse --show-toplevel)
CODE=63a196a7f7b6ad8630afdfbccc193d98cbc5fff2
APP=08f21e2e09d0c9dbd6bde2369289e33fdaff0fc4
BASELINE=6113fc7d8cce8d5fa45aea033d02ec4b0b608425
HANDOFF=51018690bc27562db979228cfb1e1a41a832e9d7
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
BUNDLE=docs/handoff/artifacts/xgw-install-code-live-preflight.bundle
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
D=$(mktemp -d "${TMPDIR:-/tmp}/xgw-handoff.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\nCANDIDATE %s\nOS %s\n' "$D" "$CODE" "$PRETTY_NAME"

git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:$BUNDLE" >"$D/code.bundle"
if ! git -C "$REPO" cat-file -e "$BASE^{commit}"; then
    git -C "$REPO" fetch --no-tags origin "$BASE"
fi
printf '%s  %s\n' 'd1967e69b666fec618adffabd8205781495d3f1bf7b8bfb93e8d900fbb955f4b' "$D/code.bundle" | sha256sum --check --status -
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

settings() {
    sudo -n /usr/bin/timeout -k 2 8 /usr/bin/sha256sum /etc/xgw/config.toml /etc/xgw/panel.json \
        /etc/xgw/sing-box/config.json /run/xgw/singbox-generations.json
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
    endpoint=$(sudo -n /usr/bin/timeout -k 2 12 /usr/bin/python3 -I -B - <<'PY'
import json
import time
import tomllib
from pathlib import Path

status = json.loads(Path("/run/xgw/status.json").read_bytes())
assert status["daemon"] is True and 0 <= time.time() - status["updated"] <= 180
assert status["xray"]["ok"] is True
assert status["capture"]["mode"] == "on" and status["capture"]["lifecycle"] == "connected"
assert status["pending_restart"] is False
generations = json.loads(Path("/run/xgw/singbox-generations.json").read_bytes())
assert generations["active"] in {"blue", "green"}
assert generations.get("pending") is None and generations.get("draining") is None
cfg = tomllib.loads(Path("/etc/xgw/config.toml").read_text())
port = cfg.get("xray", {}).get("http_port", 10809)
assert type(port) is int and 1 <= port <= 65535
print(port, generations["active"])
PY
    ) || return 1
    read -r port slot <<< "$endpoint" || return 1
    timeout -k 1 5 systemctl is-active --quiet xgw.service || return 1
    timeout -k 1 5 systemctl is-active --quiet xgw-xray.service || return 1
    timeout -k 1 5 systemctl is-active --quiet "xgw-singbox-${slot}.service" || return 1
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
    tests/test_install_code_readiness.py tests/test_freepool_sources.py \
    -k 'readiness or retry_recovers_interrupted or complete_previous_package or last_good or lease_follows'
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
    grep -E '^HTTP [0-9]{3} BYTES [0-9]+$' "$D/RUNTIME.log" || true
else
    echo 'RUNTIME=NOT_RUN sudo unavailable' | tee -a "$D/status"
fi
compare HOST_SETTINGS settings | tee -a "$D/status"
compare HOST_FIELDS fields | tee -a "$D/status"
BASH
~~~

## Решение по допуску

- `READY` требует `COMPILE=0`, `CONTRACTS=0`, `PAYLOAD=0`, `INSTALLED=0`, `ENTRYPOINT=STANDARD`, `RUNTIME=0`, HTTP 200 с положительным размером тела и `MATCH` обоих снимков хоста. В агрегате установленного дерева нужны `state=BASELINE`, `code_only=true`, `changed=9` и нули в `missing`, `extra` и `drift`.
- `ALREADY_CANDIDATE` указать при `state=CANDIDATE`. Дисковая сверка в этом случае не доказывает, какой код загрузил работающий демон. Указать результаты остальных фаз.
- `BLOCKED` указать при `MIXED`, `DRIFT`, `INTERRUPTED`, при недоступном чтении или нарушении любого условия. При совпавшем файле статуса и неудаче единственного HTTPS указать HTTP-код и безопасный класс ошибки. Не запускать автоматический повтор и не подменять контроль другим URL.
- В отчёт включить только состояния и агрегаты, версии, UTC и SHA. Хэши настроек, данные служб, PID, порты и журналы остаются на машине. Любое дальнейшее рабочее обновление требует повторной исходной сверки в согласованном окне. Для этого окна подготовить закрытую копию действующего комплекта и вернуть её при отказе старта, VPN или проверок состояния.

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_install-code-live-preflight.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre live code preflight')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
