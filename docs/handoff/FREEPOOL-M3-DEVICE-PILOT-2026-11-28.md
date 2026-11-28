# ThinkCentre · допуск одного устройства к FreePool M3

Ubuntu 24.04 LTS amd64. Кандидат `84e0068cc1ec6a691a63dc8acb6dad00153f4e12`. Предыдущее ТЗ подтвердило разнесение секунд дневника между местными сутками и обнаружило штатный режим `observe` без назначенных устройств. `live_exits=0` относится к действующему маршруту. Новая команда `xgw pool candidates --json --pilot` показывает отдельно число пригодных по кешу выходов и причину допуска или блокировки пробы. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/534e8683f648fccbb8f3753b7d6b5e332f587bbe/docs/reports/2026-11-28T195248Z_freepool-m3-diary-readiness.md) · [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/f7217041e8521694f93b9c9da4baf23d1ea248f5/docs/handoff/artifacts/xgw-freepool-m3-device-pilot.bundle)

Flash сама запускает технические проверки и публикует обезличенный отчёт при любом исходе. При отсутствии терминала, доступа к панели или sudo запросить нужный доступ и продолжить доступные фазы. Кандидат запускается из временного дерева. Этап A работает в режиме чтения. Этап B доступен при положительном результате A и отдельном согласовании. Суточное наблюдение этим ТЗ не запускается.

## A. Контракты и преддопуск на рабочем кеше

Запустить из полного клона обычным пользователем. При отдельном окружении pytest указать абсолютный путь в `XGW_TEST_PYTHON`. `PRIVATE_ARTIFACTS` указывает на закрытые журналы.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 && $(dpkg --print-architecture) == amd64 ]]
REPO=$(git rev-parse --show-toplevel)
CODE=84e0068cc1ec6a691a63dc8acb6dad00153f4e12
HANDOFF=f7217041e8521694f93b9c9da4baf23d1ea248f5
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
BUNDLE=docs/handoff/artifacts/xgw-freepool-m3-device-pilot.bundle
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
D=$(mktemp -d "${TMPDIR:-/tmp}/xgw-handoff.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\nCANDIDATE %s\nOS %s\n' "$D" "$CODE" "$PRETTY_NAME"

git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:$BUNDLE" >"$D/code.bundle"
if ! git -C "$REPO" cat-file -e "$BASE^{commit}"; then
    git -C "$REPO" fetch --no-tags origin "$BASE"
fi
printf '%s  %s\n' '3bbf052e979894f43b2ea51bce5a752227c1a56500b018231c2cc029a5bfde07' "$D/code.bundle" | sha256sum --check --status -
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]

mkdir "$D/tree" "$D/tmp"
git -C "$REPO" archive "$CODE" src tests packaging docs/helpers pyproject.toml config.example.toml |
    tar -x -C "$D/tree"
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
        data=$(timeout -k 1 4 systemctl show "$unit" -p LoadState -p ActiveState -p MainPID) ||
            [[ "$data" == *'LoadState=not-found'* ]] || return 1
        [[ "$data" == *'LoadState='* && "$data" == *'ActiveState='* && "$data" == *'MainPID='* ]] ||
            return 1
        printf '%s\n%s\n' "$unit" "$data"
    done
}

settings() {
    sudo -n /usr/bin/timeout -k 2 8 /usr/bin/sha256sum /etc/xgw/config.toml /etc/xgw/panel.json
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

candidates() {
    sudo -n /usr/bin/timeout -k 2 20 /usr/bin/env -i \
        PATH=/usr/sbin:/usr/bin:/sbin:/bin "PYTHONPATH=$PWD/src" XGW_ROOT=/ \
        /usr/bin/python3 -B -P -m xgw pool candidates --json "$@"
}

evaluate() {
    timeout -k 2 10 "$TEST_PY" -I -B - "$D" <<'PY'
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
plain = json.loads((root / "CANDIDATES.log").read_bytes())
expanded = json.loads((root / "PILOT.log").read_bytes())
pilot = expanded.pop("pilot")
assert plain.keys() == expanded.keys()
assert set(pilot) == {"ready_for_device", "cached_eligible", "reason", "route"}
assert type(pilot["cached_eligible"]) is int and pilot["cached_eligible"] >= 0
assert pilot["cached_eligible"] == expanded["eligible"]
assert type(pilot["ready_for_device"]) is bool
assert pilot["ready_for_device"] == (pilot["reason"] == "ready_for_device")
assert pilot["reason"] in {
    "ready_for_device", "no_cached_candidate", "status_unavailable", "status_stale",
    "pool_status_unavailable", "observe_required", "pool_route_present",
    "lan_unconfigured", "standalone_active", "capture_unready", "xray_unready",
}
route = pilot["route"]
assert set(route) == {"ready", "reason", "mode", "scope", "assigned_devices", "live_exits"}
assert route["mode"] in ("unknown", "off", "observe", "on")
assert route["scope"] in ("none", "house", "devices")
assert route["reason"] in {
    "ready", "traffic_unassigned", "status_unavailable", "status_stale", "pool_status_unavailable",
    "pool_off", "capture_unready", "xray_unready", "no_live_exit",
}
assert type(route["ready"]) is bool
assert all(type(route[key]) is int and route[key] >= 0
           for key in ("assigned_devices", "live_exits"))
if pilot["ready_for_device"]:
    assert route["mode"] == "observe" and route["scope"] == "none"
    assert route["assigned_devices"] == 0
    assert pilot["cached_eligible"] > 0
print("CANDIDATES_SCHEMA=MATCH")
print(json.dumps(pilot, sort_keys=True))
print("M3_PILOT=" + ("READY_FOR_DEVICE" if pilot["ready_for_device"] else "BLOCKED"))
if pilot["reason"] == "no_cached_candidate":
    for reason, count in sorted(expanded["by_reason"].items()):
        assert set(reason) <= set("abcdefghijklmnopqrstuvwxyz_")
        assert type(count) is int and count >= 0
        print(f"ADMISSION {reason} {count}")
PY
}

fields >"$D/HOST_FIELDS.before" 2>"$D/HOST_FIELDS.before.err" || rm -f -- "$D/HOST_FIELDS.before"
run CONTRACTS timeout -k 4 180 "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    --color=no -q -rs -rfE --tb=short --show-capture=no \
    tests/test_freepool_candidates.py tests/test_freepool_stats.py
tail -n 10 "$D/CONTRACTS.log"
if sudo -n true 2>/dev/null; then
    settings >"$D/HOST_SETTINGS.before" 2>"$D/HOST_SETTINGS.before.err" ||
        rm -f -- "$D/HOST_SETTINGS.before"
    run CANDIDATES candidates
    run PILOT candidates --pilot
    if grep -qx 'CANDIDATES=0' "$D/status" && grep -qx 'PILOT=0' "$D/status"; then
        run EVALUATE evaluate
        if grep -qx 'EVALUATE=0' "$D/status"; then cat "$D/EVALUATE.log"; fi
    else
        echo 'EVALUATE=NOT_RUN candidate read failed' | tee -a "$D/status"
    fi
    compare HOST_SETTINGS settings | tee -a "$D/status"
else
    echo 'M3_PILOT=NOT_RUN sudo unavailable' | tee -a "$D/status"
fi
compare HOST_FIELDS fields | tee -a "$D/status"
BASH
~~~

Критерий A. `CONTRACTS=0`, `CANDIDATES=0`, `PILOT=0`, `EVALUATE=0`, `CANDIDATES_SCHEMA=MATCH`, `HOST_SETTINGS=MATCH` и `HOST_FIELDS=MATCH`. `M3_PILOT=BLOCKED` с установленной причиной является допустимым результатом A. При `no_cached_candidate` приложить только агрегаты `ADMISSION`. Показания обычной и расширенной команд снимаются последовательно, поэтому каталог между чтениями может обновиться.

## B. Короткая проба согласованного устройства

Выполнить при `READY_FOR_DEVICE`, пройденном A, доступе к физическому LAN-клиенту и явном согласии владельца на конкретное устройство, короткое окно и возможный перезапуск Xray при смене и возврате маршрута. Перезапуск может сбросить действующие соединения других устройств. Если условие не выполнено, указать `B=NOT_RUN` и причину. Оставить весь дом в `observe`.

1. Выбрать согласованное устройство с маршрутом «Авто» через подписку, действующей арендой DHCP и без обхода VPN. В панели сохранить его исходный выбор в закрытом журнале. Снять хэши `config.toml` и `panel.json` как в A. Повторить преддопуск непосредственно перед изменением. Клиентский замер выполняет Flash из авторизованного терминала устройства с [существующим помощником HTTPS](../helpers/lan_https_sample.py). До изменения проверить один HTTPS с устройства. Записать HTTP-код, размер и совпадение следующего перехода с LAN-адресом ThinkCentre. Если HTTP 200 с ненулевым телом и совпадением шлюза отсутствуют, завершить B до смены.
2. В штатной панели XGW назначить только этому устройству «Через бесплатные серверы». Отметить время изменения. При ошибке панели, блокировке маршрута или отсутствии подтверждения в течение 60 секунд сразу перейти к возврату. В дереве кандидата вызвать тот же процесс чтения, что в A, заменив аргументы команды на `pool stats --json --readiness --days 1`. Ожидаются `mode=observe`, `scope=devices`, `assigned_devices=1`, `live_exits>=1` и `ready=true`.
3. Повторить один клиентский HTTPS. Для доказательства пути взять штатный журнал Xray за узкое окно запроса с ограничением 512 строк и временем выполнения до 8 секунд, как в [T12](T12-LAN-HTTPS-R2-2026-11-26.md#запуск-на-шлюзе). Сопоставить запись `accepted` с клиентскими `local_ip:local_port`, адресом назначения или `www.cloudflare.com:443`, временем и текущим PID Xray. Выход записи должен иметь тег `pool-*` из действующего конфига Xray. При отсутствии подходящей записи указать `POOL_PATH=UNCONFIRMED`. Успех B требует и HTTP 200 с ненулевым телом и совпадением шлюза, и `POOL_PATH=OBSERVED`. Для подтверждения пути использовать штатный журнал в его текущем режиме.
4. Сразу после замера или при любом отказе вернуть «Авто» той же панелью. Проверить успешное применение, `mode=observe`, `scope=none`, отсутствие назначения пулу и повторный успешный HTTPS с клиента. Сравнить хэши настроек с исходными. PID Xray может отличаться по итогам согласованного окна, состояние нужных штатных служб должно восстановиться. При ошибке возврата сохранить точную причину, сообщить владельцу и отметить `B=RESTORE_FAILED`. Итог `B=PASS` возможен только после подтверждённых пути и возврата.

Для следующих суток M3 нужны отдельное согласование назначения и подтверждённая обычная активность пользователя. В отчёт B переносить только HTTP-коды, байты, факт совпадения шлюза, статус доказательства пути и возврата. Исходные IP, порты, PID, теги выходов, хэши настроек, содержимое кеша и журналы остаются на ThinkCentre.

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_freepool-m3-device-pilot.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre FreePool M3 single-device pilot')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
