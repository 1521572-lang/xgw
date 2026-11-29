# ThinkCentre · P1 · закреплённые исходники zapret2 и архивы Xray

Проверить `34dd3826a1fb1f9f52f05c62d224fd9e0f1fe6e3` на ThinkCentre с Ubuntu 24.04 LTS amd64. Один проход охватывает контракты сборки и загрузки, точное соответствие исходников zapret2 объектам Git издателя, отказ при изменении файла вместе с манифестом и загрузку официальных Xray 26.11.9 для двух архитектур. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/b0fe19ad257f2ce3cb8810c4d074100f40019516/docs/handoff/artifacts/xgw-p1-upstream-pins.bundle) · [Последний отчёт по цепочке поставки](https://github.com/1521572-lang/xgw/blob/bdc71b0f23d945d4e420d6baf86cf09c4528c044/docs/reports/2026-11-29T205743Z_p1-singbox-provenance-retry.md)

Flash выполняет доступные фазы и публикует один обезличенный отчёт при любом исходе. При необходимости запросить доступ к терминалу. Работать обычной учётной записью в приватном каталоге. Использовать Git, Python и pytest. Режим проверки исходников работает без компиляции. Xray скачивается и распаковывается во временные каталоги. Штатный шлюз используется только для контрольного снимка.

## Подготовка и контракты

Выполнять в Bash из полного клона XGW, обычной учётной записью. Если pytest имеется в другой среде, задать XGW_TEST_PYTHON абсолютным путём к её Python.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-upstream-pins.XXXXXXXX)
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=34dd3826a1fb1f9f52f05c62d224fd9e0f1fe6e3
ART=b0fe19ad257f2ce3cb8810c4d074100f40019516
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
PY=/usr/bin/python3
TEST_PY=${XGW_TEST_PYTHON:-$PY}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-upstream-pins.bundle" >"$D/code.bundle"
printf '%s  %s\n' '496bff58bd80e0cc88c2a31001b7c27759739881a6b8ffbff8784e618ff95977' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
mkdir -p "$D"/{tree,home,downloads,tampered}
git -C "$REPO" archive "$CODE" | tar -xf - -C "$D/tree"
cd "$D/tree"

host_fields() {
    local unit info
    for unit in xgw.service xgw-xray.service xgw-singbox.service xgw-singbox-blue.service xgw-singbox-green.service; do
        info=$(timeout 5 systemctl show "$unit" -p LoadState -p ActiveState -p MainPID) ||
            [[ $info == *LoadState=not-found* ]] || return 1
        [[ $info == *LoadState=* && $info == *ActiveState=* && $info == *MainPID=* ]] || return 1
        printf '%s\n%s\n' "$unit" "$info"
    done
}
before=0
host_fields >"$D/before" && before=1

contracts=0
env HOME="$D/home" XGW_ROOT="$D/test-root" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 12m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    -q -rfEs --tb=short --junitxml="$D/contracts.xml" \
    tests/test_singbox_attestation.py tests/test_binary.py tests/test_cores.py tests/test_singbox.py tests/test_paths.py tests/test_build_release.py \
    >"$D/contracts.log" 2>&1 || contracts=$?
printf 'CONTRACTS_RC=%s\n' "$contracts"
tail -n 14 "$D/contracts.log"
~~~

## Сверка с Git-объектами издателя

Команда из workflow читает тег и время коммита, затем сверяет все заявленные файлы. Контроль меняет один файл и пересчитывает его SHA-256 в копии манифеста внутри стенда. Сверка должна остановиться на отличии от Git-объекта издателя.

~~~bash
ref=refs/tags/v1.0.7
upstream="$D/upstream.git"
git init --quiet --bare "$upstream"
source_rc=0
GIT_TERMINAL_PROMPT=0 timeout -k 5s 3m git -c fetch.fsckObjects=true --git-dir "$upstream" fetch \
    --depth=1 --no-tags https://github.com/bol-van/zapret2.git "$ref:$ref" \
    >"$D/upstream-fetch.log" 2>&1 || source_rc=$?
printf 'UPSTREAM_FETCH_RC=%s\n' "$source_rc"
if (( source_rc == 0 )); then
    printf 'TAG_OBJECT=%s\n' "$(git --git-dir "$upstream" cat-file -t "$ref")"
    compare=0
    "$PY" -I -B packaging/build_release.py --check-upstream "$upstream" \
        >"$D/upstream.log" 2>&1 || compare=$?
    printf 'UPSTREAM_COMPARE_RC=%s\n' "$compare"
    cat "$D/upstream.log"
    if (( compare == 0 )); then
        cp -a packaging src third_party "$D/tampered/"
        "$PY" -I -B - "$D/tampered" <<'PYTHON'
import hashlib
import json
import sys
from pathlib import Path

vendor = Path(sys.argv[1]) / "third_party" / "zapret2"
name = "docs/LICENSE.txt"
file = vendor / name
file.write_bytes(file.read_bytes() + b"\nprivate fixture\n")
manifest = vendor / "UPSTREAM.json"
data = json.loads(manifest.read_text())
data["files"][name] = hashlib.sha256(file.read_bytes()).hexdigest()
manifest.write_text(json.dumps(data), encoding="utf-8")
PYTHON
        mismatch=0
        "$PY" -I -B "$D/tampered/packaging/build_release.py" --check-upstream "$upstream" \
            >"$D/tampered.log" 2>&1 || mismatch=$?
        printf 'UPSTREAM_MISMATCH_RC=%s\n' "$mismatch"
        if (( mismatch == 1 )) &&
            grep -F 'SHA-256 Git-объекта не совпадает с манифестом: docs/LICENSE.txt' "$D/tampered.log"; then
            echo UPSTREAM_CHANGED_FILE_AND_HASH=REFUSED
        else
            echo UPSTREAM_CHANGED_FILE_AND_HASH=UNEXPECTED
        fi
    fi
fi
~~~

## Загрузка архивов Xray

Загрузить два официальных архива 26.11.9 через штатный загрузчик. Последовательность фаз проверяет SHA-256 по закреплённому значению, метаданным GitHub API и файлу .dgst. Дополнительно проверить архитектуру файла ELF, а для amd64 — версию. При отказе одной загрузки продолжить вторую.

~~~bash
for arch in x86_64 aarch64; do
    rc=0
    env HOME="$D/home" timeout -k 8s 11m "$PY" -I -B - "$D" "$arch" \
        >"$D/xray-$arch.log" 2>&1 <<'PYTHON' || rc=$?
import hashlib
import sys
from pathlib import Path

workspace, arch = Path(sys.argv[1]), sys.argv[2]
sys.path.insert(0, str(workspace / "tree" / "src"))
from xgw.xraycore import binary

version = "26.11.9"
platform_pair = ("linux", arch)
pin = binary.REVIEWED_SHA256[version][platform_pair]
binary.platform_pair = lambda: platform_pair
release = binary.get_release(version)
name = binary.pick_asset(release, *platform_pair)
assert name is not None
assert release.digests[name] == "sha256:" + pin
captured = []
fetch = binary.fetch.fetch_url

def record(url, **kwargs):
    response = fetch(url, **kwargs)
    if url == release.assets[name]:
        captured.append(hashlib.sha256(response.body).hexdigest())
    return response

binary.fetch.fetch_url = record
tag, path = binary.download_release(workspace / f"xray-{arch}", version, release=release)
assert tag == f"v{version}" and captured == [pin]
with path.open("rb") as handle:
    elf = handle.read(20)
assert elf.startswith(b"\x7fELF") and elf[4:6] == b"\x02\x01"
assert int.from_bytes(elf[18:20], "little") == {"x86_64": 62, "aarch64": 183}[arch]
if arch == "x86_64":
    assert binary.installed_version(path) == (26, 11, 9)
print(f"XRAY_PIN=PASS {tag} {arch}", flush=True)
PYTHON
    printf '%s_XRAY_RC=%s\n' "$arch" "$rc"
    if (( rc == 0 )); then grep -Fx "XRAY_PIN=PASS v26.11.9 $arch" "$D/xray-$arch.log"; fi
done
if host_fields >"$D/after" && (( before )) && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

| Фаза | Что включить в отчёт |
|---|---|
| PREP | SHA кандидата, коммита с бандлом и SHA-256 бандла, Ubuntu, Python, Git и pytest. |
| CONTRACTS | Код выхода, время, passed/failed/skipped. Подтвердить сценарии изменённого тега, времени коммита, файла и файла вместе с хешем, а также проверку пина Xray при наличии и отсутствии значения API. |
| UPSTREAM | Код загрузки и сверки, тег, тип объекта тега, число проверенных файлов и код отказа в сценарии изменения файла и манифеста. Тип Git-объекта зафиксировать отдельно. |
| XRAY | По каждой архитектуре указать тег, согласие API, архива и пина, наличие проверки .dgst в штатном загрузчике и результат ELF. Версию подтвердить запуском version только для amd64. |
| HOST_FIELDS | Совпадение контрольных полей и первая обезличенная причина расхождения, если оно есть. |

Фиксировать первую конкретную ошибку, продолжая независимые фазы. Сырые логи, пути конфигов и идентификаторы процессов оставить в приватном каталоге. Криптографические подписи издателя и первый GitHub-hosted запуск учитываются отдельно.

## Публикация

Flash публикует один обезличенный отчёт при любом исходе. Включить SHA карточки и кандидата, UTC, версии Ubuntu, Python, pytest и GitHub CLI, исходы фаз и агрегаты. Задать абсолютный путь к подготовленному Markdown в `REPORT_SRC`. Выполнить из полного клона XGW. При недостатке прав записи запросить доступ и повторить с тем же отчётом.

~~~bash
(
    set -euo pipefail
    umask 077
    [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
    ref=refs/heads/docs/thinkcentre-updates
    repo=$(git rev-parse --show-toplevel)
    pub=$(mktemp -d)
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p1-upstream-pins.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P1 upstream source and archive pins')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
