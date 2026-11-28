# ThinkCentre · оценка короткой TCP-проверки FreePool

Ubuntu 24.04 LTS amd64. Кандидат `f385acb4d7e36e00cb8d534baa828fa32fc8fb30`. В прошлом проходе на обоих проблемных адресах короткий TCP устанавливался за 23–27 мс. Полные пробы завершились таймаутом при установленном внешнем соединении и нуле встречных данных. Контроль прошёл с результатом `SLOW`. Теперь нужно оценить, сколько полных проверок сэкономил бы ранний отказ по четырёхсекундному TCP-таймауту, и сколько успешных проверок он мог бы пропустить. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/d60380820b7fee9f3a6cbc8c3b698f6a69fd5a89/docs/reports/2026-11-28T134515Z_freepool-r50-paired-tcp.md)

Flash сама запускает команды и публикует один обезличенный отчёт при любом исходе. При отсутствии терминала или sudo запросить доступ и выполнить доступные этапы. Проверка берёт до восьми адресов и портов с недавним таймаутом TLS и до четырёх свежих контрольных с `OK` или `SLOW` из того же кеша. Внутри каждой группы протоколы чередуются по наличию подходящих записей. Проверяются только публичные IPv4 действующих записей FreePool. Для каждого варианта выполняется полный цикл из короткого TCP, HTTPS через временный Xray и второго короткого TCP. Ставится общий предел 1100 секунд. Анализ сохраняется в закрытом временном префиксе, штатные службы и настройки сверяются чтением.

## Команды

Из полного клона XGW выполнить блок. Можно задать абсолютные пути `XGW_TEST_PYTHON`, `XGW_TEST_XRAY`, `XGW_TEST_SINGBOX`. Использовать установленные ядра. `PRIVATE_ARTIFACTS` указывает на закрытые журналы.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 && $(dpkg --print-architecture) == amd64 ]]
REPO=$(git rev-parse --show-toplevel)
CODE=f385acb4d7e36e00cb8d534baa828fa32fc8fb30
BUNDLE=docs/handoff/artifacts/xgw-freepool-r50-tcp-matrix.bundle
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
XRAY=${XGW_TEST_XRAY:-/opt/xgw/xray/xray}
SINGBOX=${XGW_TEST_SINGBOX:-/opt/xgw/sing-box/sing-box}
D=$(mktemp -d "${TMPDIR:-/tmp}/xgw-handoff.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\nCANDIDATE %s\nOS %s\n' "$D" "$CODE" "$PRETTY_NAME"
HANDOFF=1287aa5e4d6a4c76d3286a6167d61e694cf4c489
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:$BUNDLE" >"$D/code.bundle"
if ! git -C "$REPO" cat-file -e "$BASE^{commit}"; then
    git -C "$REPO" fetch --no-tags origin "$BASE"
fi
printf '%s  %s\n' '9cc9d8ad93823370681cc5aa1abccd74254503b0d9f85ce15b633fe17d940a33' "$D/code.bundle" | sha256sum --check --status -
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

run CONTRACTS timeout -k 4 240 "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    --color=no -q -rs -rfE --tb=short --show-capture=no \
    tests/test_freepool_candidates.py tests/test_freepool_targeted.py tests/test_checks.py \
    tests/test_freepool_cancel.py tests/test_cdn_tcp_observation.py tests/test_selective_probe_watch.py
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
        run SAMPLE probe_helper 1100 --tls-only --egress-tcp --paired-tcp --tcp-matrix \
            --sample "$D/sample"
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

- `CONTRACTS` — число проверок, пропуски и первое расхождение. Подтвердить состав выборки, подсчёт потерь успешных проб и учёт затрат на короткий TCP.
- `SAMPLE` — числа реально выполненных пар в каждой группе и покрытие протоколов. Если свежих контрольных записей меньше четырёх, указать фактическое число. Для каждой пары дать результат первого и второго TCP, исход HTTPS и состояние внешнего сокета. Использовать номера строк или групповые итоги без адресов.
- **Результат моделирования.** В строках `matrix_group` привести `tcp_timeout_full_success`, `tcp_timeout_full_failure`, оба счётчика `no_tcp_timeout_*`, `inconclusive` и `direct_changed`. Оценивается правило, которое пропустило бы полную пробу только при таймауте первого TCP. Второй TCP проверяет изменение условий и в расчёт затрат правила не входит. Ошибки локального вызова, отменённые и невыполненные полные пробы исключаются из оценки.
- Сравнить `observed_full_ms` и `modeled_total_ms` для каждой группы. Положительный `modeled_saving_ms` означает модельный выигрыш по времени на измеренных парах. Если `tcp_timeout_full_success` больше нуля, правило потеряло бы живой вариант. Если `tcp_timeout_full_failure` равно нулю, подтверждённых сбережённых полных проверок в этой выборке нет. Зафиксировать абсолютные числа и состав групп, поскольку выборка обогащена прошлыми таймаутами. Результат нужен для решения о дальнейшем развитии, рабочий допуск и интервалы в этом прогоне остаются прежними.
- `RAW_METADATA`, `HOST_SETTINGS`, `POOL_CACHE`, `HOST_FIELDS` — агрегаты и исход сверки. При прерывании сохранить фактические строки и отметить неполный проход. Адреса, порты, идентификаторы процессов, cookie, хэши состояния и полные журналы оставить на ThinkCentre.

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
  file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_freepool-r50-tcp-matrix.md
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
    commit=$(git -C "$repo" -c user.name='XGW acceptance' -c user.email='1521572-lang@users.noreply.github.com' commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre FreePool TCP precheck matrix')
    if git -C "$repo" push origin "$commit:$ref"; then
      printf 'PUBLISHED %s %s\n' "$commit" "$file"
      exit 0
    fi
  done
  exit 1
)
~~~

При недостатке прав записи запросить доступ и повторить с тем же отчётом. Вернуть ссылку на опубликованный коммит.
