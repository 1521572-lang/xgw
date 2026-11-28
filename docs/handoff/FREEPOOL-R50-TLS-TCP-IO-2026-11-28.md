# ThinkCentre · байты TCP во время таймаута TLS FreePool

Ubuntu 24.04 LTS amd64. Кандидат `6bfcd8a67834ae027a91bcf3d8deb304109da06f`. В двух повторных пробах Xray до TLS прошло 69 и 77 мс, ожидание заняло 15 016 мс из выделенных 15 000 мс. Новый замер считывает два счётчика сокета после CONNECT и при завершении ожидания. Нужно проверить, были ли отправлены данные с локального TLS-клиента и были ли получены данные от локального прокси, пока рукопожатие ожидало ответа. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/62803b8e95c0bdf51e8e899f79327216c7af5ac5/docs/reports/2026-11-28T122734Z_freepool-r50-tls-timing.md) · [Linux TCP_INFO](https://raw.githubusercontent.com/torvalds/linux/master/include/uapi/linux/tcp.h)

Flash сама выполняет команды и публикует обезличенный отчёт при любом исходе. При отсутствии терминала или sudo запросить доступ и выполнить доступные этапы. Пробы используют штатный адрес HTTPS-пробы и до трёх разных публичных IPv4 из существующего каталога с недавней фазой `tls`. Ядро и кеш проб — временные. Штатные юниты и настройки сверяются чтением. Считываются числа байтов одного сокета.

## Команды

Из полного клона XGW выполнить блок. Можно задать абсолютные пути `XGW_TEST_PYTHON`, `XGW_TEST_XRAY`, `XGW_TEST_SINGBOX`. Использовать установленные ядра. `PRIVATE_ARTIFACTS` указывает на закрытые журналы.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 && $(dpkg --print-architecture) == amd64 ]]
REPO=$(git rev-parse --show-toplevel)
CODE=6bfcd8a67834ae027a91bcf3d8deb304109da06f
BUNDLE=docs/handoff/artifacts/xgw-freepool-r50-tls-tcp-io.bundle
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
XRAY=${XGW_TEST_XRAY:-/opt/xgw/xray/xray}
SINGBOX=${XGW_TEST_SINGBOX:-/opt/xgw/sing-box/sing-box}
D=$(mktemp -d "${TMPDIR:-/tmp}/xgw-handoff.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\nCANDIDATE %s\nOS %s\n' "$D" "$CODE" "$PRETTY_NAME"
HANDOFF=d06507001cc80a12af3e1c084128db7bc4db4e4b
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:$BUNDLE" >"$D/code.bundle"
if ! git -C "$REPO" cat-file -e "$BASE^{commit}"; then
    git -C "$REPO" fetch --no-tags origin "$BASE"
fi
printf '%s  %s\n' '57e696c559fd551b251bc5d328415c3ef8050721ffb6d810b8d2452d0f498bc6' "$D/code.bundle" | sha256sum --check --status -
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
mkdir "$D/tree" "$D/tmp"
git -C "$REPO" archive "$CODE" src tests packaging docs/helpers pyproject.toml config.example.toml |
    tar -x -C "$D/tree"
cd "$D/tree"
export PYTHONPATH="$PWD:$PWD/src:$PWD/tests" XGW_ROOT="$D/test-root" TMPDIR="$D/tmp"
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTEST_ADDOPTS=
unset XGW_XRAY_BIN XGW_SINGBOX_BIN XGW_TEST_FREEPOOL_XRAY PYTHONOPTIMIZE

run() {
    local label=$1 rc=0
    shift
    "$@" >"$D/$label.log" 2>&1 || rc=$?
    printf '%s=%s\n' "$label" "$rc" | tee -a "$D/status"
}

host_fields() {
    local unit fields
    for unit in xgw.service xgw-xray.service xgw-singbox.service \
                xgw-singbox-blue.service xgw-singbox-green.service; do
        fields=$(timeout -k 1 4 systemctl show "$unit" -p LoadState -p ActiveState -p MainPID) ||
            [[ "$fields" == *'LoadState=not-found'* ]] || return 1
        [[ "$fields" == *'LoadState='* && "$fields" == *'ActiveState='* && "$fields" == *'MainPID='* ]] ||
            return 1
        printf '%s\n%s\n' "$unit" "$fields"
    done
}

host_settings() {
    sudo -n /usr/bin/timeout -k 2 8 /usr/bin/sha256sum /etc/xgw/config.toml /etc/xgw/panel.json
}

pool_digest() {
    sudo -n /usr/bin/timeout -k 2 20 /usr/bin/python3 -I -B - <<'PY'
from hashlib import file_digest
from pathlib import Path

root = Path("/var/lib/xgw/freepool")
for path in [root / "candidates.json", *sorted((root / "snapshots").glob("*.json"))]:
    try:
        with path.open("rb") as file:
            checksum = file_digest(file, "sha256").hexdigest()
    except FileNotFoundError:
        checksum = "ABSENT"
    print(path.name, checksum)
PY
}

classify() {
    local label=$1
    shift
    if "$@" >"$D/$label.before" 2>"$D/$label.before.err"; then
        return 0
    fi
    return 1
}

compare() {
    local label=$1 before=$2
    shift 2
    if "$@" >"$D/$label.after" 2>"$D/$label.after.err" && [[ $before == 0 ]]; then
        if cmp -s "$D/$label.before" "$D/$label.after"; then
            printf '%s=MATCH\n' "$label"
        else
            printf '%s=DRIFT\n' "$label"
        fi
    else
        printf '%s=UNKNOWN\n' "$label"
    fi
}

probe_helper() {
    local seconds=$1
    shift
    sudo -n /usr/bin/timeout -k 5 "$seconds" /usr/bin/env -i \
        PATH=/usr/sbin:/usr/bin:/sbin:/bin "PYTHONPATH=$PWD:$PWD/src" XGW_ROOT=/ \
        "XGW_XRAY_BIN=$XRAY" "XGW_SINGBOX_BIN=$SINGBOX" \
        /usr/bin/python3 -B -P -m docs.helpers.freepool_r50_phase_sample "$@"
}

installed() {
    local fields launched disk
    fields=$(timeout -k 2 8 systemctl show xgw.service -p ExecStart --value) || return 1
    if [[ $fields != *'path=/usr/local/bin/xgw ;'* ]] ||
       ! grep -Fq 'sys.path.insert(0, "/opt/xgw/lib")' /usr/local/bin/xgw; then
        echo 'STANDARD_LAUNCHER=UNKNOWN'
        return
    fi
    echo 'STANDARD_LAUNCHER=YES'
    launched=$(timeout -k 2 8 systemctl show xgw.service -p ExecMainStartTimestamp --value) ||
        return 1
    launched=$(date -d "$launched" +%s) || return 1
    disk=$(stat -c %Y /opt/xgw/lib/xgw/freepool/pool.py) || return 1
    if (( disk > launched )); then echo 'DISK_NEWER_THAN_DAEMON=YES'
    else echo 'DISK_NEWER_THAN_DAEMON=NO'; fi
}

run CONTRACTS timeout -k 4 180 "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    --color=no -q -rs -rfE --tb=short --show-capture=no \
    tests/test_freepool_candidates.py tests/test_freepool_targeted.py tests/test_checks.py \
    tests/test_freepool_cancel.py
tail -n 10 "$D/CONTRACTS.log"

fields_before=0
classify HOST_FIELDS host_fields || fields_before=$?
if sudo -n true 2>/dev/null; then
    settings_before=0 pool_before=0
    classify HOST_SETTINGS host_settings || settings_before=$?
    classify POOL_CACHE pool_digest || pool_before=$?
    run INSTALLED installed
    run RAW_METADATA probe_helper 30
    if grep -qx 'CONTRACTS=0' "$D/status" && grep -qx 'RAW_METADATA=0' "$D/status"; then
        mkdir -m 700 "$D/sample"
        run SAMPLE probe_helper 270 --tls-only --sample "$D/sample"
    else
        echo 'SAMPLE=NOT_RUN preflight failed' | tee -a "$D/status"
    fi
    compare HOST_SETTINGS "$settings_before" host_settings | tee -a "$D/status"
    compare POOL_CACHE "$pool_before" pool_digest | tee -a "$D/status"
else
    echo 'HOST=NOT_RUN sudo unavailable' | tee -a "$D/status"
fi
compare HOST_FIELDS "$fields_before" host_fields | tee -a "$D/status"
BASH
~~~

## Критерии

- `CONTRACTS` — число тестов, пропуски и первый сбой. Локальный контроль с молчащим прокси после CONNECT должен показать положительное число отправленных байтов и ноль полученных. Контроль с неполным TLS-ответом должен показать ровно шесть полученных байтов и `TIMEOUT`. Оба контроля используют loopback. Если платформа не отдала счётчики, указать пропуск или сбой явно.
- `SAMPLE` — сохранить для каждого TLS-таймаута ядро, `limit`, `pre_tls_ms`, `budget_ms`, `wait_ms`, `tcp_sent_bytes` и `tcp_received_bytes`. Успешный запрос, другую фазу или отсутствие подходящих вариантов отметить отдельно.
- `tcp_sent_bytes>0` и `tcp_received_bytes=0` означают, что в интервале после CONNECT локальный сокет передал данные и не получил TCP-данных от прокси. Положительное число полученных байтов означает, что данные дошли до локального сокета, а TLS за лимит не завершился. `null` означает отсутствие пригодной пары замеров. Счётчики относятся к соединению клиента с локальным прокси. Доставка на удалённый сервер и причина ожидания остаются отдельными вопросами.
- `RAW_METADATA`, `HOST_FIELDS`, `HOST_SETTINGS`, `POOL_CACHE` — указать агрегаты и исход сверки. Естественное обновление кеша отметить как дрейф. Все адреса, имена, порты, PID и полные журналы оставить на машине.

## Автоматическая публикация

Включить SHA карточки и кандидата, версии Ubuntu, Python, pytest и использованных ядер, UTC и исходы фаз. Приватные пути, адреса, порты, PID, данные сокетов, конфиги и полные журналы оставить на ThinkCentre. Задать абсолютный путь к обезличенному Markdown в `REPORT_SRC`. Выполнить из полного клона при любом исходе.

~~~bash
(
  set -euo pipefail
  umask 077
  [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
  ref=refs/heads/docs/thinkcentre-updates
  repo=$(git rev-parse --show-toplevel)
  pub=$(mktemp -d)
  file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_freepool-r50-tls-tcp-io.md
  export GIT_INDEX_FILE="$pub/index"
  blob=$(git -C "$repo" hash-object -w -- "$REPORT_SRC")
  local_ref=refs/xgw-report/$(basename "$pub")
  trap 'git -C "$repo" update-ref -d "$local_ref"' EXIT
  for i in 1 2 3; do
    if ! git -C "$repo" fetch --quiet --no-tags --no-write-fetch-head origin "$ref:$local_ref"; then
      printf 'PUBLISH_FETCH_FAILED %s; отчёт сохранён в %s\n' "$ref" "$REPORT_SRC" >&2
      exit 1
    fi
    tip=$(git -C "$repo" rev-parse "$local_ref")
    if prev=$(git -C "$repo" rev-parse --verify "$tip:$file" 2>/dev/null); then
      [[ $prev == "$blob" ]] || exit 1
      printf 'PUBLISHED %s %s\n' "$tip" "$file"
      exit 0
    fi
    git -C "$repo" read-tree "$tip"
    git -C "$repo" update-index --add --cacheinfo "100644,$blob,$file"
    tree=$(git -C "$repo" write-tree)
    commit=$(git -C "$repo" -c user.name='XGW acceptance' -c user.email='1521572-lang@users.noreply.github.com' commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre FreePool TLS socket evidence')
    if git -C "$repo" push origin "$commit:$ref"; then
      printf 'PUBLISHED %s %s\n' "$commit" "$file"
      exit 0
    fi
  done
  exit 1
)
~~~

При недостатке прав записи запросить доступ и повторить с тем же отчётом. Вернуть ссылку на опубликованный коммит.
