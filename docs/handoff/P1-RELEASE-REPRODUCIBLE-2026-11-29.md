# ThinkCentre · P1 · повторная сборка Linux-пакета XGW

Проверить `518439d84a5ceab37e67322fc961aa1c0b4d5f27` на ThinkCentre с Ubuntu 24.04 LTS amd64. Сборщик использует время закреплённого коммита zapret2 для макросов даты и времени, нормализует путь сборки и задаёт окружение системных инструментов. Сравнить три независимых результата на одной версии OS, GCC и системных библиотек. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/da714cc51581e51635f77773f4f77ba47e13d68b/docs/handoff/artifacts/xgw-p1-release-reproducible.bundle) · [Коммит upstream](https://github.com/bol-van/zapret2/commit/038c97e5819df10f8e8c22a2f1fffe57f2f7379b) · [Документация GCC](https://gcc.gnu.org/onlinedocs/gcc/Environment-Variables.html)

Flash сама выполняет один проход и публикует только обезличенный отчёт при любом исходе. Запросить доступ к терминалу, если его нет. Работать обычной учётной записью. Системные пакеты, установленный XGW, сеть и службы не изменять. Временные архивы используются для сверки и пересборки. При отсутствии компилятора или библиотек выполнить контракты и отразить блокер. Готовый дистрибутив на GitHub не загружать.

## Подготовка и контракты

Выполнять из полного клона в Bash. Если pytest установлен отдельно, задать XGW_TEST_PYTHON абсолютным путём к Python среды. Если /var/tmp не допускает исполнение, задать XGW_LAB_PARENT абсолютным путём к доступному временному каталогу с исполнением. Обе переменные опциональны.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d "${XGW_LAB_PARENT:-/var/tmp}/xgw-rebuild.XXXXXXXX")
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=518439d84a5ceab37e67322fc961aa1c0b4d5f27
ART=da714cc51581e51635f77773f4f77ba47e13d68b
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
PY=/usr/bin/python3
TEST_PY=${XGW_TEST_PYTHON:-$PY}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-release-reproducible.bundle" >"$D/code.bundle"
printf '%s  %s\n' '0c84510e896fdf0325d914d056a9f933279901621623271216005c8c38d69591' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
A="$D/first"
B="$D/second checkout"
C="$D/unpacked"
mkdir -p "$A" "$B" "$C" "$D/home" "$D"/tmp-{a,b,c}
git -C "$REPO" archive "$CODE" | tar -xf - -C "$A"
git -C "$REPO" archive "$CODE" | tar -xf - -C "$B"

host_fields() {
    local unit info
    for unit in xgw.service xgw-panel-read.service xgw-xray.service xgw-singbox.service xgw-singbox-blue.service xgw-singbox-green.service; do
        info=$(timeout 5 systemctl show "$unit" -p LoadState -p ActiveState -p MainPID) ||
            [[ $info == *LoadState=not-found* ]] || return 1
        [[ $info == *LoadState=* && $info == *ActiveState=* && $info == *MainPID=* ]] || return 1
        printf '%s\n%s\n' "$unit" "$info"
    done
}
before=0
host_fields >"$D/before" && before=1
contracts=0
(
    cd "$A"
    env HOME="$D/home" XGW_ROOT="$D/test-root" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 5s 6m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
        -q -rfEs --tb=short --junitxml="$D/contracts.xml" \
        tests/test_build_release.py tests/test_zapret2_bundle.py
) >"$D/contracts.log" 2>&1 || contracts=$?
printf 'CONTRACTS_RC=%s\n' "$contracts"
tail -n 14 "$D/contracts.log"
~~~

## Сборка и сверка

Три сборки идут последовательно. Первая и вторая используют отдельные деревья, разные TMPDIR, TZ, CFLAGS, MAKEFLAGS и SOURCE_DATE_EPOCH. Третья собирается из распакованного архива первой без каталога .git. Код сборщика выполняет штатную проверку Lua без очереди.

~~~bash
deps=0
dpkg-query -W -f='${binary:Package} ${Version} ${db:Status-Status}\n' \
    make gcc binutils pkg-config liblua5.4-dev libnetfilter-queue-dev libnfnetlink-dev \
    libmnl-dev libcap-dev zlib1g-dev libc6 >"$D/toolchain.txt" 2>&1 || deps=1
command -v gcc >/dev/null && command -v make >/dev/null &&
    pkg-config --exists lua5.4 libnetfilter_queue libnfnetlink libmnl zlib || deps=1

build_one() (
    umask "$7"
    cd "$1"
    env PATH=/usr/bin:/bin LC_ALL=C TZ="$3" HOME="$D/home" TMPDIR="$2" \
        SOURCE_DATE_EPOCH="$4" MAKEFLAGS="$5" CFLAGS="$6" \
        timeout -k 10s 8m "$PY" -I -B packaging/build_release.py --output "$8"
)
results="$D/build-results"
if (( deps == 0 )); then
    rc_a=0
    rc_b=0
    start=$SECONDS
    build_one "$A" "$D/tmp-a" UTC 0 '' '' 077 "$D/out-a" >"$D/build-a.log" 2>&1 || rc_a=$?
    elapsed_a=$((SECONDS - start))
    start=$SECONDS
    build_one "$B" "$D/tmp-b" Pacific/Honolulu 1 '-n' '-fsyntax-only' 022 "$D/out-b" >"$D/build-b.log" 2>&1 || rc_b=$?
    printf 'BUILD_A_RC=%s SECONDS=%s\nBUILD_B_RC=%s SECONDS=%s\n' \
        "$rc_a" "$elapsed_a" "$rc_b" "$((SECONDS - start))" | tee "$results"

    arch=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
    if (( rc_a == 0 )) &&
        (cd "$D/out-a" && sha256sum -c "$arch.sha256") &&
        tar -xzf "$D/out-a/$arch" -C "$C"; then
        rc_c=0
        start=$SECONDS
        build_one "$C/xgw" "$D/tmp-c" Asia/Tokyo 2 '-n' '-fsyntax-only' 027 "$D/out-c" \
            >"$D/build-c.log" 2>&1 || rc_c=$?
        printf 'BUILD_C_RC=%s SECONDS=%s\n' "$rc_c" "$((SECONDS - start))" | tee -a "$results"
    else
        echo BUILD_C=NOT_RUN | tee -a "$results"
    fi
    verify_rc=0
    "$PY" -I -B - "$D" "$arch" <<'PYTHON' | tee -a "$results" || verify_rc=$?
import hashlib
import json
import sys
import tarfile
from pathlib import Path

root, name = Path(sys.argv[1]), sys.argv[2]
members = ("nfqws2", "bundle.json")
values = {}
for case in ("a", "b", "c"):
    archive = root / f"out-{case}" / name
    if not archive.is_file():
        print(case.upper(), "NO_ARCHIVE")
        continue
    archive_sha = hashlib.sha256(archive.read_bytes()).hexdigest()
    sidecar = Path(str(archive) + ".sha256").read_text(encoding="ascii")
    assert sidecar == f"{archive_sha}  {name}\n", "SIDECAR_MISMATCH"
    with tarfile.open(archive) as tar:
        directory = "xgw/zapret2/1.0.7"
        data = {item: tar.extractfile(f"{directory}/{item}").read() for item in members}
    record = json.loads(data["bundle.json"])
    digests = {item: hashlib.sha256(raw).hexdigest() for item, raw in data.items()}
    assert record["source_date_epoch"] == 1793864438, "EPOCH_MISMATCH"
    assert record["files"]["nfqws2"] == digests["nfqws2"], "ELF_MANIFEST_MISMATCH"
    values[case] = {"archive": archive_sha, **digests}
    print(case.upper(), json.dumps(values[case], sort_keys=True), flush=True)
assert len(values) == 3, "INCOMPLETE_COMPARISON"
for item in (*members, "archive"):
    print(item, "MATCH" if len({row[item] for row in values.values()}) == 1 else "DIFFER")
assert all(row == values["a"] for row in values.values()), "BYTES_DIFFER"
PYTHON
    printf 'COMPARE_RC=%s\n' "$verify_rc" | tee -a "$results"
else
    echo BUILD=BLOCKED_DEPS | tee "$results"
fi

if host_fields >"$D/after" && (( before )) && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

| Фаза | Результат для отчёта |
|---|---|
| PREP | SHA карточки, кандидата и бандла, Ubuntu, Python, GCC и версии основных библиотек. |
| CONTRACTS | Количество passed, failed, skipped и код выхода. Сюда входят состав, режимы прав, игнорирование лишних файлов, отказ при подмене комплекта и фиксированное окружение компиляции. |
| BUILD_A / B / C | Код и длительность каждой сборки. C стартует с архивом A после проверки sidecar. При сбое привести первую ошибку, этап и какие результаты успели получить. |
| COMPARE | SHA-256 временных релизных архивов и результаты сравнения ELF, bundle.json и tar.gz. При расхождении показать первый отличающийся компонент и поля метаданных. |
| HOST_FIELDS | Совпадение наблюдаемых свойств штатных служб. PID, пути, журналы и сами архивы оставить в приватном каталоге. |

## Публикация

Flash публикует один обезличенный отчёт при любом исходе. Включить SHA карточки и кандидата, UTC, версии Ubuntu, Python, pytest и GCC, исходы фаз и агрегаты. Задать абсолютный путь к подготовленному Markdown в `REPORT_SRC`. Выполнить из полного клона XGW. При недостатке прав записи запросить доступ и повторить с тем же отчётом.

~~~bash
(
    set -euo pipefail
    umask 077
    [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
    ref=refs/heads/docs/thinkcentre-updates
    repo=$(git rev-parse --show-toplevel)
    pub=$(mktemp -d)
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p1-release-reproducible.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P1 reproducible release')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
