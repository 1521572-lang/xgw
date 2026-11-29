# ThinkCentre · P1 · аттестации выпусков sing-box

Проверить `800240bff6e056eb433ad2c4a9de4f496241cfe9` на ThinkCentre с Ubuntu 24.04 LTS. Помощник связывает байты официального архива с выбранным тегом неизменяемого выпуска SagerNet и проверяет SLSA provenance для закреплённого исходного коммита. Проверка применяется при приёмке нового выпуска. Установленные ядра, конфиги и службы в этом ТЗ используются только для сверки состояния до и после. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/ddafeb0e358a05a5c424aed600dc4d8365447318/docs/handoff/artifacts/xgw-p1-singbox-attestation.bundle) · [GitHub CLI · release verify-asset](https://cli.github.com/manual/gh_release_verify-asset) · [GitHub CLI · attestation verify](https://cli.github.com/manual/gh_attestation_verify)

Flash сама выполняет доступные фазы и автоматически публикует один обезличенный отчёт. Если терминал недоступен, запросить доступ. Для проверок нужен доверенный GitHub CLI с двумя указанными командами и настроенным чтением GitHub. При отсутствии CLI или авторизации запросить доступ к инструменту. Пока доступен только Python, выполнить контракты и подготовить архивы. Системные пакеты, сеть и установки на шлюзе для этого задания не менять.

## Подготовка и контракты

Выполнять в Bash из полного клона XGW, обычной учётной записью. Если pytest имеется в другой среде, задать XGW_TEST_PYTHON абсолютным путём к её Python.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-attest.XXXXXXXX)
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=800240bff6e056eb433ad2c4a9de4f496241cfe9
ART=ddafeb0e358a05a5c424aed600dc4d8365447318
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
PY=/usr/bin/python3
TEST_PY=${XGW_TEST_PYTHON:-$PY}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-singbox-attestation.bundle" >"$D/code.bundle"
printf '%s  %s\n' '9c1efc9c16efe8d8a633825478abcc910eacad163284ab1dcae84d47f9cc207e' "$D/code.bundle" | sha256sum -c -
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
    timeout -k 5s 6m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    -q -rfEs --tb=short --junitxml="$D/contracts.xml" \
    tests/test_singbox_attestation.py tests/test_binary.py tests/test_cores.py tests/test_singbox.py \
    >"$D/contracts.log" 2>&1 || contracts=$?
printf 'CONTRACTS_RC=%s\n' "$contracts"
tail -n 14 "$D/contracts.log"
~~~

## Проверка официальных архивов

Архивы скачиваются по HTTPS в приватный каталог и проверяются как файлы. Распаковка и запуск бинарников для этого ТЗ не требуются. Проверку arm64 проводить на той же машине. Для негативного контроля использовать копию принятого архива с дописанным байтом и тем же именем в отдельном каталоге.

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

all_pass=1
for version in 1.14.3 1.14.5; do
    for arch in amd64 arm64; do
        name="sing-box-$version-linux-$arch.tar.gz"
        path="$D/downloads/$name"
        url="https://github.com/SagerNet/sing-box/releases/download/v$version/$name"
        download_rc=0
        curl -q --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
            --max-time 160 --max-filesize 83886080 --output "$path" "$url" \
            >"$D/$name.download.log" 2>&1 || download_rc=$?
        printf '%s %s DOWNLOAD_RC=%s\n' "$version" "$arch" "$download_rc"
        if (( download_rc != 0 )); then
            all_pass=0
            continue
        fi
        if (( ! cli )); then continue; fi
        verify_rc=0
        "$PY" -I -B docs/helpers/verify_singbox_attestation.py "$version" "$path" \
            >"$D/$name.verify.log" 2>&1 || verify_rc=$?
        printf '%s %s VERIFY_RC=%s\n' "$version" "$arch" "$verify_rc"
        if (( verify_rc == 0 )) &&
            grep -Fx 'RELEASE_TAG=PASS' "$D/$name.verify.log" &&
            grep -Fx 'BUILD_PROVENANCE=PASS' "$D/$name.verify.log"; then
            touch "$D/$name.pass"
        else
            all_pass=0
        fi
    done
done

name=sing-box-1.14.3-linux-amd64.tar.gz
if [[ -f $D/$name.pass ]]; then
    cp -- "$D/downloads/$name" "$D/tampered/$name"
    printf 'X' >>"$D/tampered/$name"
    negative_rc=0
    "$PY" -I -B docs/helpers/verify_singbox_attestation.py 1.14.3 "$D/tampered/$name" \
        >"$D/tampered.log" 2>&1 || negative_rc=$?
    if (( negative_rc != 0 )) && grep -q '^RELEASE_TAG=FAIL' "$D/tampered.log" &&
        ! grep -q '=PASS$' "$D/tampered.log"; then
        echo TAMPER=REJECTED
    else
        echo TAMPER=UNEXPECTED_RESULT
    fi
else
    echo TAMPER=NOT_RUN
fi

if (( cli && all_pass )); then echo ATTESTATIONS=PASS; fi
if host_fields >"$D/after" && (( before )) && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

| Фаза | Что включить в отчёт |
|---|---|
| PREP | SHA задания, кандидата и бандла, Ubuntu, Python, pytest и GitHub CLI. Состояние доступа без данных учётной записи. |
| CONTRACTS | Число passed, failed, skipped и код выхода. Отдельно указать две обязательные проверки, поведение при отказе каждой, неподходящем имени и отсутствии CLI. |
| ATTESTATIONS | Для 1.14.3 и 1.14.5 по AMD64 и ARM64 указать результат скачивания, RELEASE_TAG и BUILD_PROVENANCE. При сбое записать первую конкретную ошибку, например отсутствие свидетельства, несовпадение workflow или недоступность сервиса. |
| TAMPER | Код и причина отказа на изменённой копии. Если причиной стала недоступность сети или учётной записи, записать исход как BLOCKED. |
| HOST_FIELDS | Совпадение состояний штатных служб. PID, пути, полные логи, токены и архивы оставить в приватном каталоге. |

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p1-singbox-attestation.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P1 sing-box attestations')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
