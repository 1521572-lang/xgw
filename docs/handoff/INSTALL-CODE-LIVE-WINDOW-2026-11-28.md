# ThinkCentre · рабочее окно обновления кода XGW

Ubuntu 24.04 LTS amd64. База `6113fc7d8cce8d5fa45aea033d02ec4b0b608425`, устанавливаемый код `08f21e2e09d0c9dbd6bde2369289e33fdaff0fc4`, ревизия помощника `f75e3c1c5583f9ab52b53e17b5419286ca6a003f`. Допуск R2 — `READY`. Совпали все 624 файла, штатный launcher и снимки хоста. VPN через штатный прокси дал HTTP 200 и 57 620 байт. На момент допуска работал sing-box legacy. [Отчёт R2](https://github.com/1521572-lang/xgw/blob/0e8dcfe6a3a635d950e61d79b0a5a8473cede107/docs/reports/2026-11-28T183221Z_install-code-live-preflight-r2.md)

Flash сама запускает команды и публикует один обезличенный отчёт при любом исходе. Если нет доступа к терминалу или sudo, запросить доступ. Этап A можно выполнить сразу. Для B нужно явное согласие владельца на текущее окно с остановкой и стартом только `xgw.service`. При отсутствии согласия записать `B=NOT_RUN` и опубликовать результаты A. Установка затрагивает пакет XGW, файлы поставки, пример TOML и launcher. Ядра, установленные systemd-юниты, настройки и сетевые правила не заменяются командами установки. Рабочий состав процессов и настройки сверяются до и после.

## A. Подготовка

Выполнить из полного клона обычным пользователем. При отдельном окружении pytest задать `XGW_TEST_PYTHON`. Сохранить путь `PRIVATE_ARTIFACTS` для B и закрытых журналов.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 && $(dpkg --print-architecture) == amd64 ]]
REPO=$(git rev-parse --show-toplevel)
CODE=f75e3c1c5583f9ab52b53e17b5419286ca6a003f
APP=08f21e2e09d0c9dbd6bde2369289e33fdaff0fc4
BASELINE=6113fc7d8cce8d5fa45aea033d02ec4b0b608425
HANDOFF=acbeb2b36492dc7311556ee3e98b140bf05d31af
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
BUNDLE=docs/handoff/artifacts/xgw-install-code-live-window.bundle
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
D=$(mktemp -d "${TMPDIR:-/tmp}/xgw-handoff.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\nCANDIDATE %s\nOS %s\n' "$D" "$CODE" "$PRETTY_NAME"

git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:$BUNDLE" >"$D/code.bundle"
if ! git -C "$REPO" cat-file -e "$BASE^{commit}"; then
    git -C "$REPO" fetch --no-tags origin "$BASE"
fi
printf '%s  %s\n' '2d9adae718bbf72887698f244080da8156e8f991257568474dd0b9f853bb7ee5' "$D/code.bundle" | sha256sum --check --status -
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
run CONTRACTS timeout -k 4 180 "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    --color=no -q -rs -rfE --tb=short --show-capture=no \
    tests/test_install_code_live.py tests/test_install_code_runtime.py \
    tests/test_install_code_readiness.py
tail -n 10 "$D/CONTRACTS.log"
run PAYLOAD payload
if grep -qx 'PAYLOAD=0' "$D/status"; then
    run ATTEST timeout -k 2 45 /usr/bin/python3 -I -B \
        docs/helpers/install_code_readiness.py "$D/old-payload" "$D/new-payload" --root /
    if grep -qx 'ATTEST=0' "$D/status"; then cat "$D/ATTEST.log"; fi
else
    echo 'ATTEST=NOT_RUN payload failed' | tee -a "$D/status"
fi
BASH
~~~

## B. Согласованное обновление

После явного согласия Flash сама задаёт `XGW_PRIVATE_ARTIFACTS` по выводу A, `XGW_LIVE_CODE_CONSENT` равным полному SHA устанавливаемого кода и запускает блок. При истечении или отзыве согласия B не запускать. Флаг обозначает полученное согласие. Проверка принимает только известную базу. Непосредственно перед остановкой выполняются исходная сверка и HTTPS-контроль. Временный юнит ведёт обновление отдельно от терминала.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
[[ ${XGW_LIVE_CODE_CONSENT:-} == 08f21e2e09d0c9dbd6bde2369289e33fdaff0fc4 ]]
D=${XGW_PRIVATE_ARTIFACTS:?stage A directory required}
[[ "$D" == /* && ${D##*/} == xgw-handoff.* && -d "$D/tree/docs/helpers" ]]
for step in CONTRACTS PAYLOAD ATTEST; do grep -qx "$step=0" "$D/status"; done
/usr/bin/python3 -I -B - "$D/ATTEST.log" <<'PY'
import json
import sys
from pathlib import Path

result = json.loads(Path(sys.argv[1]).read_bytes())
assert result["state"] == "BASELINE" and result["code_only"] and result["changed"] == 9
assert result["expected"] == 624
assert not any(result[key] for key in ("missing", "extra", "drift"))
PY
if ! sudo -n true 2>/dev/null; then
    echo 'B=NOT_RUN sudo unavailable'
    exit 1
fi
tag=$(basename "$D")
unit="xgw-accept-code-$tag.service"
printf 'PRIVATE_UNIT=%s\n' "$unit"
rc=0
sudo -n /usr/bin/systemd-run --unit="$unit" --wait --collect --property=Type=exec \
    --property=RuntimeMaxSec=15min /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin \
    LANG=C.UTF-8 /usr/bin/python3 -I -B -c \
    'import sys; sys.path.insert(0, sys.argv.pop(1)); from docs.helpers.install_code_live import main; raise SystemExit(main())' \
    "$D/tree" --baseline "$D/old-payload" --candidate "$D/new-payload" \
    >"$D/B.service.log" 2>&1 || rc=$?
sudo -n /usr/bin/timeout -k 2 12 /usr/bin/journalctl -u "$unit" -n 120 \
    --no-pager -o cat >"$D/B.journal.log" 2>"$D/B.journal.err" || true
grep -E '^(APPLY=(PASS|FAILED REASON=[A-Za-z_]+)|ROLLBACK=(PASS|FAILED)|INSTALLED_LEASES=PASS|HTTPS 200 BYTES [0-9]+|BEFORE_SLOT=(legacy|blue|green)|DAEMON_RESTART=PASS CORES=MATCH SETTINGS=MATCH SLOT=(legacy|blue|green))$' \
    "$D/B.journal.log" || true
printf 'B=%s\n' "$rc"
BASH
~~~

Помощник сохраняет закрытый архив установленного комплекта и две распакованные ревизии под `/var/backups`. После установки он ждёт новый статус демона до 90 секунд, сверяет байты с кандидатом, исходный слот, PID и время запуска ядер, хэши настроек и поколений, контрольный HTTPS и JSON `pool sources --leases`. При неподтверждённом результате запускается возврат к `6113fc7` с проверками базы, VPN и состояния. Если ошибка произошла до замены и прежний демон работает, повторная остановка не требуется. При `ROLLBACK=FAILED` сохранить закрытый архив и журналы, сообщить владельцу фактическое состояние и причину. Повтор B без нового разбора не запускать.

## Критерии и отчёт

- A — контракты, два эталона и `BASELINE` для 624 файлов. При `MIXED`, `CANDIDATE`, `DRIFT` или `INTERRUPTED` B не начинать. Указать исход без приватных путей.
- B — записать факт согласования окна, `APPLY`, `INSTALLED_LEASES`, HTTP-код и размер перед и после, итог проверки служб и настроек. Успех требует `B=0` и `APPLY=PASS`. Указать наблюдавшийся слот. Если выполнение прервано или журнал недоступен, явно отметить неподтверждённые этапы.
- При отказе указать класс и фактический результат возврата. `ROLLBACK=PASS` означает, что подтвердились прежние файлы и штатный VPN. Архив и файлы состояния остаются на ThinkCentre.
- Публиковать только исходы, агрегаты, версии, SHA и UTC. PID, хэши настроек, пути резервов, порты, конфиги и полный журнал оставить локально.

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_install-code-live-window.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre live code update window')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
