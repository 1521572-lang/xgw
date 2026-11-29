# ThinkCentre · P1 · автоматическая проверка происхождения sing-box

Проверить `cff0eb57c2a981a0f49adb78fe812f0fd3191a6e` на ThinkCentre с Ubuntu 24.04 LTS amd64. Один проход охватывает контракты, команду GitHub Actions на официальных архивах amd64 и arm64 и два отдельных отказа при неверном архиве и неверном исходном SHA. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/cd367b8b0d618873f00ee5b23d89555d3f720fb9/docs/handoff/artifacts/xgw-p1-singbox-provenance-ci.bundle) · [Принятый ручной сценарий](https://github.com/1521572-lang/xgw/blob/31495bc4ca43b1328e56dff4234f8d072bfbaca1/docs/reports/2026-11-29T134413Z_p1-singbox-attestation.md)

Flash сама выполняет доступные фазы, при необходимости запрашивает терминал или доступ к чтению GitHub и публикует один обезличенный отчёт при любом исходе. Использовать обычную учётную запись и приватный каталог. Системные пакеты, настройки и службы шлюза остаются вне стенда. Команда скачивает архивы для проверки подписей и удаляет временные копии. Секрет GitHub и подробности входа не выводить.

## Подготовка и контракты

Выполнять в Bash из полного клона XGW, обычной учётной записью. Если pytest имеется в другой среде, задать XGW_TEST_PYTHON абсолютным путём к её Python.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-prov-ci.XXXXXXXX)
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=cff0eb57c2a981a0f49adb78fe812f0fd3191a6e
ART=cd367b8b0d618873f00ee5b23d89555d3f720fb9
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
PY=/usr/bin/python3
TEST_PY=${XGW_TEST_PYTHON:-$PY}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-singbox-provenance-ci.bundle" >"$D/code.bundle"
printf '%s  %s\n' '6ad91f03ac06b89a609f4d604ed3bab4b1e72e3ee194f879d3aa413604c3e79d' "$D/code.bundle" | sha256sum -c -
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

## Проверка команды CI и два отрицательных сценария

Использовать доверенный gh с командами release verify-asset и attestation verify. На ThinkCentre ранее работал gh 2.106.0 из приватного каталога. Если он установлен отдельно, добавить каталог этого бинарника в PATH. Для доступа подходит уже настроенный CLI или выданный для чтения GH_TOKEN. При отсутствии доступа отметить BLOCKED и опубликовать результаты контрактов. Архивы arm64 проверяются на amd64 без запуска.

~~~bash
cli=0
if command -v gh >/dev/null &&
    GH_HOST=github.com gh release verify-asset --help >/dev/null 2>&1 &&
    GH_HOST=github.com gh attestation verify --help >/dev/null 2>&1 &&
    GH_HOST=github.com gh auth status --hostname github.com >"$D/gh-auth.log" 2>&1; then
    cli=1
    gh --version | sed -n '1p'
else
    echo ATTESTATIONS=BLOCKED_CLI_OR_AUTH
fi

helper=docs/helpers/verify_singbox_attestation.py
if (( cli )); then
    grep -F 'run: python3 -I -B docs/helpers/verify_singbox_attestation.py --reviewed' \
        .github/workflows/singbox-provenance.yml
    mkdir "$D/verify-tmp"
    reviewed=0
    TMPDIR="$D/verify-tmp" timeout -k 5s 22m "$PY" -I -B "$helper" --reviewed \
        >"$D/reviewed.log" 2>&1 || reviewed=$?
    printf 'REVIEWED_RC=%s\n' "$reviewed"
    grep -E '^(ARCHIVE(_PASS|_FAIL)? |RELEASE_TAG=PASS|BUILD_PROVENANCE=PASS|ATTESTATIONS=)' \
        "$D/reviewed.log" || true
    if (( reviewed == 0 )) &&
        [[ $(grep -c '^ARCHIVE_PASS ' "$D/reviewed.log") == 4 ]] &&
        [[ $(grep -c '^RELEASE_TAG=PASS$' "$D/reviewed.log") == 4 ]] &&
        [[ $(grep -c '^BUILD_PROVENANCE=PASS$' "$D/reviewed.log") == 4 ]] &&
        grep -Fx 'ATTESTATIONS=PASS' "$D/reviewed.log" >/dev/null; then
        echo REVIEWED_MATRIX=PASS
    else
        echo REVIEWED_MATRIX=FAIL
    fi
    if [[ -z $(ls -A "$D/verify-tmp") ]]; then
        echo TEMP_CLEANUP=PASS
    else
        echo TEMP_CLEANUP=FAIL
    fi

    name=sing-box-1.14.3-linux-amd64.tar.gz
    fetch_rc=0
    curl -q --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
        --max-time 160 --max-filesize 83886080 --output "$D/downloads/$name" \
        "https://github.com/SagerNet/sing-box/releases/download/v1.14.3/$name" \
        >"$D/negative-download.log" 2>&1 || fetch_rc=$?
    if (( fetch_rc == 0 )); then
        cp -- "$D/downloads/$name" "$D/tampered/$name"
        printf 'X' >>"$D/tampered/$name"
        tamper=0
        "$PY" -I -B "$helper" 1.14.3 "$D/tampered/$name" >"$D/tampered.log" 2>&1 || tamper=$?
        printf 'TAMPER_RC=%s\n' "$tamper"
        if (( tamper == 1 )) && grep -q '^RELEASE_TAG=FAIL' "$D/tampered.log" &&
            ! grep -q '=PASS$' "$D/tampered.log"; then
            echo TAMPER=REFUSED
        else
            echo TAMPER=UNEXPECTED
        fi

        pin=0
        "$PY" -I -B - "$helper" "$D/downloads/$name" >"$D/source-pin.log" 2>&1 <<'PYTHON' || pin=$?
import runpy
import sys
from pathlib import Path

helper, archive = sys.argv[1:]
code = runpy.run_path(helper)
code["SOURCE_COMMITS"]["1.14.3"] = "0" * 40
try:
    code["verify"]("1.14.3", Path(archive))
except RuntimeError as error:
    print(error, file=sys.stderr)
    raise SystemExit(1) from None
PYTHON
        printf 'SOURCE_PIN_RC=%s\n' "$pin"
        if (( pin == 1 )) && grep -q '^RELEASE_TAG=PASS$' "$D/source-pin.log" &&
            grep -q '^BUILD_PROVENANCE=FAIL' "$D/source-pin.log" &&
            ! grep -q '^BUILD_PROVENANCE=PASS$' "$D/source-pin.log"; then
            echo SOURCE_PIN=REFUSED
        else
            echo SOURCE_PIN=UNEXPECTED
        fi
    else
        printf 'NEGATIVE_DOWNLOAD_RC=%s\n' "$fetch_rc"
    fi
fi

if host_fields >"$D/after" && (( before )) && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

| Фаза | Что включить в отчёт |
|---|---|
| PREP | SHA коммита с бандлом, кандидата и SHA-256 бандла, Ubuntu, Python, pytest и gh. |
| CONTRACTS | Код выхода, время, passed/failed/skipped. Сверить сценарии отказа сети и проверки подписи, продолжение по остальным архивам, очистку каталога и наличие базовой версии в списке. |
| REVIEWED | Код команды, результат для каждого архива и отдельно обе отметки подписи. Подтвердить очистку временного каталога. |
| TAMPER | Отказ на первом этапе. Проверить приватный stderr: причиной должен быть изменённый digest или subject. |
| SOURCE_PIN | Отказ на втором этапе при подтверждённой подписи выпуска. Сверить по приватному stderr причину, связанную с исходным digest. |
| HOST_FIELDS | Совпали ли статусы служб, какие поля не удалось прочитать. |

Если отрицательный сценарий завершился из-за сети, авторизации или таймаута, отметить BLOCKED. Принятый результат команды на ThinkCentre и первый GitHub-hosted запуск учитывать отдельно. Не открывать PR и не отправлять workflow на GitHub из этого задания.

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p1-singbox-provenance-ci.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P1 automated sing-box provenance')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
