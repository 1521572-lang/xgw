# ThinkCentre · HTTPS через FreePool и возврат к подписке

Ubuntu 24.04 LTS amd64. Кандидат `dd7ca4ba0c2bc5ef1790f274d3a3cdb0218bcb58`. На предыдущем этапе прошли 33 контракта, преддопуск положительный, два кандидата в кеше. Смена маршрута осталась `NOT_RUN`. Теперь `xgw.desync.lan_control` автоматически сверяет клиентский HTTPS с журналом Xray и применёнными тегами. `--require-path pool` и `--require-path subscription` дают разные критерии успеха. [Отчёт преддопуска](https://github.com/1521572-lang/xgw/blob/fc35958ffd77f08f329c718ca28fb4aafd25b0f6/docs/reports/2026-11-28T200555Z_freepool-m3-device-pilot.md) · [Бандл](https://github.com/1521572-lang/xgw/blob/0388a15cf05a4cc4e3f6b494d380909d0b3ab80e/docs/handoff/artifacts/xgw-freepool-m3-lan-proof.bundle)

Flash сама выполняет команды и публикует один обезличенный отчёт при любом исходе. Подготовку и контракты можно выполнить без живого окна. Для пробы запросить доступ к терминалам ThinkCentre и клиента, sudo и панели XGW. Код запускается из временного дерева. Правки утилиты и установка кандидата в это ТЗ не входят.

## A. Импорт и контракты

Запустить из полного клона XGW обычным пользователем. Для отдельного окружения задать абсолютный `XGW_TEST_PYTHON`.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 && $(dpkg --print-architecture) == amd64 ]]
REPO=$(git rev-parse --show-toplevel)
CODE=dd7ca4ba0c2bc5ef1790f274d3a3cdb0218bcb58
HANDOFF=0388a15cf05a4cc4e3f6b494d380909d0b3ab80e
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
BUNDLE=docs/handoff/artifacts/xgw-freepool-m3-lan-proof.bundle
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
D=$(mktemp -d "${TMPDIR:-/tmp}/xgw-handoff.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\nCANDIDATE %s\nOS %s\n' "$D" "$CODE" "$PRETTY_NAME"

git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:$BUNDLE" >"$D/code.bundle"
if ! git -C "$REPO" cat-file -e "$BASE^{commit}"; then
    git -C "$REPO" fetch --no-tags origin "$BASE"
fi
printf '%s  %s\n' '0d0f9aa71fcf87d46121bb8c69e29df26b2e46f533eb0c6909b435d4432df742' "$D/code.bundle" | sha256sum --check --status -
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

timeout -k 4 180 "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    --color=no -q -rs -rfE --tb=short \
    tests/test_desync_lan_control.py tests/test_desync_route_evidence.py \
    tests/test_desync_vpn_control.py tests/test_freepool_candidates.py \
    tests/test_freepool_stats.py >"$D/CONTRACTS.log" 2>&1 || {
        tail -n 15 "$D/CONTRACTS.log"
        exit 1
    }
tail -n 10 "$D/CONTRACTS.log"
printf 'CONTRACTS=PASS\nPRIVATE_ARTIFACTS %s\n' "$D"
BASH
~~~

## B. Согласованная проба одного клиента

Условия запуска B. Владелец подтвердил конкретное физическое устройство, короткое окно и возможный перезапуск Xray при смене и возврате. Перезапуск может сбросить соединения остальных устройств. Есть доступ к панели, авторизованному LAN-терминалу и sudo. Если чего-либо нет, указать `B=NOT_RUN` и причину. До первого переключения согласовать возврат «Авто» в той же панели. Использовать только устройство с действующей IPv4-арендой, исходным маршрутом «Авто» и без обхода VPN.

В терминале ThinkCentre задать абсолютный путь `D` из `PRIVATE_ARTIFACTS`. Задать приватный `XGW_LAN_GATEWAY` равным LAN-адресу ThinkCentre, полученному с интерфейса захвата. Проверить оригинальные пути панели и состояние служб. Сохранить значения приватно. Для авторизованного SSH-клиента задать `XGW_LAN_SSH` доверенным алиасом, который указывает только на согласованное устройство. При работе через отдельный терминал клиента оставить этот параметр пустым. Перенести в этот терминал закреплённый `$D/tree/docs/helpers/lan_https_sample.py` и подготовить команду.

~~~bash
umask 077
client_result=$(mktemp)
python3 -B ./lan_https_sample.py >"$client_result"
printf 'Private sample: %s\n' "$client_result"
~~~

Команду запускает Flash только после `WINDOW_READY`. В отдельном терминале перенести результат обратно по приватному каналу после сообщения `COPY_RESULT`. Файл должен иметь права 0600.

На шлюзе подготовить функции в той же интерактивной оболочке, где заданы `D`, `XGW_LAN_GATEWAY` и по необходимости `XGW_LAN_SSH`.

~~~bash
umask 077
xgw_read() {
    sudo -n /usr/bin/timeout -k 2 20 /usr/bin/env -i \
        PATH=/usr/sbin:/usr/bin:/sbin:/bin "PYTHONPATH=$D/tree/src" XGW_ROOT=/ \
        /usr/bin/python3 -B -P -m "$@"
}

settings() {
    sudo -n /usr/bin/timeout -k 2 8 /usr/bin/sha256sum \
        /etc/xgw/config.toml /etc/xgw/panel.json
}

attest() (
    set -euo pipefail
    local phase=$1 expected=$2 sample="$D/$1" start end
    mkdir -- "$sample"
    if [[ -z "${XGW_LAN_SSH:-}" ]]; then
        printf 'Prepare the authorized LAN terminal and press Enter.\n'
        read -r -t 30 < /dev/tty
    fi
    start=$(date +%s)
    xgw_read xgw.desync.route_evidence snapshot >"$sample/before.json"
    if [[ -n "${XGW_LAN_SSH:-}" ]]; then
        [[ $XGW_LAN_SSH != -* && $XGW_LAN_SSH != *[[:space:]]* ]]
        /usr/bin/timeout -k 2 15 ssh -T -o BatchMode=yes \
            -o StrictHostKeyChecking=yes -o ConnectTimeout=4 -- "$XGW_LAN_SSH" \
            'python3 -B -' <"$D/tree/docs/helpers/lan_https_sample.py" >"$sample/client.json"
    else
        printf 'WINDOW_READY %s · 20 seconds\n' "$phase"
        sleep 20
    fi
    xgw_read xgw.desync.route_evidence snapshot >"$sample/after.json"
    end=$(date +%s)
    sudo -n /usr/bin/timeout -k 2 8 /usr/bin/journalctl -q --no-pager -b -u xgw-xray.service \
        --since "@$start" --until "@$((end + 1))" -n 512 -o json \
        --output-fields=MESSAGE,_PID,_BOOT_ID,_SYSTEMD_UNIT >"$sample/journal.jsonl"
    if [[ -z "${XGW_LAN_SSH:-}" ]]; then
        printf 'COPY_RESULT %s/client.json; chmod 600 and press Enter.\n' "$sample"
        read -r -t 30 < /dev/tty
    fi
    PYTHONPATH="$D/tree/src" /usr/bin/timeout -k 2 6 /usr/bin/python3 -B -P \
        -m xgw.desync.lan_control --gateway "$XGW_LAN_GATEWAY" --require-path "$expected" \
        "$sample/client.json" "$sample/before.json" "$sample/after.json" "$sample/journal.jsonl"
)
~~~

1. Сохранить `settings >"$D/settings.before"`. Выполнить `attest baseline subscription`. Продолжать только при коде 0, `https_complete=true` и `outbound_role=subscription`. Снять свежий преддопуск `xgw_read xgw pool candidates --json --pilot >"$D/pilot.private.json"`. Продолжать только при `ready_for_device=true` и `cached_eligible>0`. Ограничить пробу одним устройством, оставить режим `observe`.
2. В штатной панели назначить выбранному устройству «Через бесплатные серверы». Отдельно сохранить время изменения и исход панели. Если назначение не подтверждено в течение 60 секунд, перейти к возврату. После применения выполнить `xgw_read xgw pool stats --json --readiness --days 1 >"$D/assigned.private.json"`. Требуются `mode=observe`, `scope=devices`, `assigned_devices=1`, `live_exits>=1`, `ready=true`.
3. Выполнить один `attest trial pool`. Из вывода перенести HTTP-код, байты, признак полного HTTPS, группу и роль выхода. `POOL_PATH=OBSERVED` только при коде 0 и `outbound_role=pool`. При отсутствии подходящей записи, неоднозначности, смене поколения в окне либо ошибке транспорта указать точный технический исход. Повтор того же окна и изменение настроек журналирования в это задание не входят.
4. Сразу вернуть «Авто» той же панелью, в том числе если команды после назначения дали ошибку или потеряно подтверждение. Считать возврат подтверждённым после успешного применения в панели, `mode=observe`, `scope=none`, `assigned_devices=0`, `attest restored subscription` с кодом 0 и совпадения хэшей через `settings >"$D/settings.after" && cmp -s "$D/settings.before" "$D/settings.after"`. Состояние рабочих служб должно совпасть с исходным, PID Xray может измениться в согласованном окне. Если назначение уже снято, но контроль HTTPS или сверка состояния не прошли, указать, какой критерий возврата остался непроверенным. При невозможности вернуть маршрут сразу уведомить владельца и зафиксировать `B=RESTORE_FAILED`.

`B=PASS` требует подтверждения всех трёх HTTPS и возврата. Суточное наблюдение M3 требует отдельного согласования и пользовательского трафика. В отчёт переносить статусы фаз, обезличенные причины, HTTP-код, байты, группу и роль. Адреса, порты, идентификатор устройства, PID, хэши настроек, теги и приватные журналы остаются на машине.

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_freepool-m3-lan-proof.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre FreePool M3 LAN path proof')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
