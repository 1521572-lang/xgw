# ThinkCentre · A2 · происхождение sing-box 1.14.9

Flash проверяет происхождение Linux-архивов для amd64 и arm64 перед проверкой совместимости. В кандидате добавлен явный режим для 1.14.9 с проверкой SHA-256 перед двумя аттестациями. Рабочая базовая версия XGW — 1.14.7. [Выпуск sing-box](https://github.com/SagerNet/sing-box/releases/tag/v1.14.9) · [Принятая проверка XGW P1](https://github.com/1521572-lang/xgw/blob/c364c950f03d4c646da7e4e958497b00e0bb31ac/docs/reports/2026-12-12T1250Z_p1-noble-release-r2.md)

В открытом API издателя наблюдались аттестация выпуска и SLSA provenance для каждого хеша. В метаданных SLSA указан `refs/heads/stable` и `.github/workflows/build.yml`. Криптографическую проверку выполните по обоим оригинальным архивам. [Аттестация выпуска](https://cli.github.com/manual/gh_release_verify-asset) · [Аттестация сборки](https://cli.github.com/manual/gh_attestation_verify)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `a2-singbox-1-14-9-provenance-2026-12-12-8176b597` |
| Кандидат | `8176b597e847087b10291503575ef1614989fd27` |
| Родитель и предок бандла | `b7c52879d0c3b9bc05dfa18000d78bbc8d14daed` |
| Ссылка внутри бандла | `refs/heads/test/a2-singbox-1-14-9-provenance-20261212` |
| SHA-256 бандла | `f38cfbdedf0211f57ed519031b530fb5afcd27f3a2542c691846b4b7338e995d` |
| Тег издателя | `v1.14.9` → `45705f2fd5aaece9b64ee55802b5ec04e658c6a0` |
| SHA-256 Linux amd64 | `24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33` |
| SHA-256 Linux arm64 | `4b5430e10694163a03abe0781213a4e1d9120394c21b65edcd6337d1b3a0d505` |

## A. Закрепление на ThinkCentre

Из клона с доступом к GitHub укажите `TASK_SHA` коммита публикации карточки. Подготовьте архив проверяемого дерева для VM. Обычной учётной записи нужны Git, Python 3 и доступ к публичному релизу.

~~~bash
set -euo pipefail
umask 077
(( EUID != 0 ))
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
code=8176b597e847087b10291503575ef1614989fd27
parent=b7c52879d0c3b9bc05dfa18000d78bbc8d14daed
ref=refs/heads/test/a2-singbox-1-14-9-provenance-20261212
card=docs/handoff/A2-SINGBOX-1-14-9-PROVENANCE-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-a2-singbox-1-14-9-provenance.bundle
repo=$(git rev-parse --show-toplevel)
proof_dir=$(mktemp -d /var/tmp/xgw-sb-provenance.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$proof_dir/code.bundle"
printf '%s  %s\n' f38cfbdedf0211f57ed519031b530fb5afcd27f3a2542c691846b4b7338e995d \
    "$proof_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$proof_dir/code.bundle"
test "$(git bundle list-heads "$proof_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$proof_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor cf73ad6bd87a7b6ef0933c9792ee903c39aa337e "$code"
git -C "$repo" diff --quiet "$parent" "$code" -- src/ packaging/ .github/
git -C "$repo" archive -o "$proof_dir/source.tar" "$code"
mkdir "$proof_dir/source" "$proof_dir/downloads" "$proof_dir/verified"
tar -xf "$proof_dir/source.tar" -C "$proof_dir/source"
(cd "$proof_dir" && sha256sum source.tar >source.tar.sha256)
printf 'PIN=PASS\n'
~~~

## B. Публичные архивы и две аттестации

Используйте доверенный `gh` с командами `release verify-asset` и `attestation verify`. Используйте существующий доступ на чтение к GitHub. Запишите версию `gh` и сохраните журналы в `proof_dir`. Оба архива проверяются независимо.

~~~bash
gh --version
proof_helper="$proof_dir/source/docs/helpers/verify_singbox_attestation.py"
for arch in amd64 arm64; do
    filename="sing-box-1.14.9-linux-$arch.tar.gz"
    candidate_archive="$proof_dir/downloads/$filename"
    if ! curl -q --fail --silent --show-error --location \
        --proto '=https' --proto-redir '=https' --max-time 180 --retry 1 \
        --retry-max-time 365 --max-filesize 83886080 -o "$candidate_archive" \
        "https://github.com/SagerNet/sing-box/releases/download/v1.14.9/$filename"; then
        printf 'DOWNLOAD_%s=FAIL\n' "$arch"
        continue
    fi
    if /usr/bin/python3 -I -B "$proof_helper" 1.14.9 "$candidate_archive" \
        >"$proof_dir/proof-$arch.log" 2>&1; then
        mv -- "$candidate_archive" "$proof_dir/verified/$filename"
        printf 'ORIGIN_%s=PASS\n' "$arch"
    else
        printf 'ORIGIN_%s=FAIL\n' "$arch"
    fi
done
~~~

Для `ORIGIN=PASS` обе архитектуры должны дать `ARCHIVE_SHA256=PASS`, `RELEASE_TAG=PASS` и `BUILD_PROVENANCE=PASS`. Проверьте два отрицательных случая на подтверждённом архиве amd64. В первой копии измените один байт при прежнем имени. Во второй команде сохраните оригинальный архив и подайте исходный коммит ранее принятой версии 1.14.7. Для второго отказа проверьте причину в журнале. Сетевой или авторизационный отказ означает `BLOCKED`.

~~~bash
good="$proof_dir/verified/sing-box-1.14.9-linux-amd64.tar.gz"
if [[ -f "$good" ]]; then
    mkdir "$proof_dir/tampered"
    broken="$proof_dir/tampered/$(basename -- "$good")"
    cp -- "$good" "$broken"
    /usr/bin/python3 -I -B - "$broken" <<'PY'
import sys

with open(sys.argv[1], "r+b") as archive:
    byte = archive.read(1)
    if not byte:
        raise SystemExit("empty archive")
    archive.seek(0)
    archive.write(bytes([byte[0] ^ 1]))
PY
    rc=0
    /usr/bin/python3 -I -B "$proof_helper" 1.14.9 "$broken" \
        >"$proof_dir/tampered.log" 2>&1 || rc=$?
    test "$rc" -eq 1
    grep -q '^ARCHIVE_SHA256=FAIL ' "$proof_dir/tampered.log"
    printf 'TAMPER_REJECTED=PASS\n'

    wrong_rc=0
    env -u GH_DEBUG GH_HOST=github.com GH_PROMPT_DISABLED=1 GH_NO_UPDATE_NOTIFIER=1 \
        timeout -k 5s 90s gh attestation verify "$good" --repo SagerNet/sing-box \
        --signer-workflow SagerNet/sing-box/.github/workflows/build.yml \
        --source-ref refs/heads/stable --source-digest 36c518d82febfc36a2ce65ab5557ab14948e9afa \
        --deny-self-hosted-runners --predicate-type https://slsa.dev/provenance/v1 \
        >"$proof_dir/wrong-source.log" 2>&1 || wrong_rc=$?
    printf 'WRONG_SOURCE RC=%s\n' "$wrong_rc"
    test "$wrong_rc" -ne 0
    /usr/bin/python3 -I -B "$proof_helper" 1.14.9 "$good" >"$proof_dir/origin-repeat.log" 2>&1
    printf 'ORIGIN_REPEAT=PASS\n'
fi
~~~

## C. Контракты и сведения о Go в VM

Перенесите `source.tar` и `source.tar.sha256`, а также каталог `verified` в `XGW_A2_INPUT` на производном диске принятой Ubuntu 24.04 amd64. Запустите VM без сетевого адаптера. `TEST_PY` указывает на тестовое окружение. Запустите доступные контракты даже при отсутствии одного архива.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ "$ID" == ubuntu && "$VERSION_ID" == 24.04 && "$(uname -m)" == x86_64 && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
[[ "${XGW_A2_INPUT:?Укажите каталог переданных файлов}" = /* ]]
work=$(mktemp -d /var/tmp/xgw-sb-check.XXXXXXXX)
mkdir "$work/source" "$work/home"
(cd "$XGW_A2_INPUT" && sha256sum --strict -c -- source.tar.sha256)
tar -xf "$XGW_A2_INPUT/source.tar" -C "$work/source"
cd "$work/source"
[[ "${TEST_PY:?Укажите абсолютный путь к Python с pytest}" = /* && -x "$TEST_PY" ]]
rc=0
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" XGW_ROOT="$work/root" \
    PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 15m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
    -v --tb=short --junitxml="$work/contracts.xml" tests/test_singbox_attestation.py \
    tests/test_singbox.py tests/test_cores.py tests/test_diag.py \
    >"$work/contracts.log" 2>&1 || rc=$?
printf 'CONTRACTS RC=%s\n' "$rc"
~~~

В той же VM прочитайте версию Go из обоих подтверждённых бинарников с помощью `go version -m`. Задайте `XGW_GO_BIN` с абсолютным путём к доверенному Go, подготовленному на стенде. Сверьте хеш после переноса, затем запишите только первую строку вывода из локального журнала без пути. Если Go недоступен, выполните остальные проверки и укажите причину `GO_METADATA=BLOCKED`.

~~~bash
[[ "${XGW_GO_BIN:?Укажите абсолютный путь к Go}" = /* && -x "$XGW_GO_BIN" ]]
for pair in \
    amd64:24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33 \
    arm64:4b5430e10694163a03abe0781213a4e1d9120394c21b65edcd6337d1b3a0d505; do
    arch=${pair%%:*}
    digest=${pair#*:}
    name="sing-box-1.14.9-linux-$arch"
    archive="$XGW_A2_INPUT/verified/$name.tar.gz"
    if [[ ! -f "$archive" ]]; then
        printf 'GO_METADATA_%s=BLOCKED\n' "$arch"
        continue
    fi
    printf '%s  %s\n' "$digest" "$archive" | sha256sum --strict -c -
    tar -xOf "$archive" -- "$name/sing-box" >"$work/sing-box-$arch"
    env -i PATH=/usr/bin:/bin HOME="$work/home" GOENV=off GOTELEMETRY=off GOTOOLCHAIN=local \
        timeout -k 5s 30s "$XGW_GO_BIN" version -m "$work/sing-box-$arch" \
        >"$work/go-$arch.log"
    go_version=$(sed -n '1s/^.*: //p' "$work/go-$arch.log")
    [[ "$go_version" =~ ^go[0-9]+\.[0-9]+(\.[0-9]+)?$ ]]
    printf 'GO_METADATA_%s=PASS %s\n' "$arch" "$go_version"
done
~~~

Сопоставьте фактическую версию Go в каждом ELF с исправлениями от 8 декабря. При версии 1.26.x ниже 1.26.12 укажите открытый разбор применимости бюллетеня к конфигурации XGW. Аттестация подтверждает происхождение сборки. [Изменения Go 1.26.12](https://go.dev/doc/devel/release#go1.26.12)

## D. Отчёт

Опубликуйте один обезличенный `<UTC>_a2-singbox-1-14-9-provenance.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Включите ID, SHA ТЗ, кандидата, родителя и бандла, две суммы и результаты трёх проверок каждой архитектуры. Запишите результат отрицательных проверок, контрактов и версию Go из каждого ELF. Оставьте полные журналы, архивы и токены локально. При неуспехе укажите первый обезличенный сбой и выполненные фазы.

Для PASS происхождения нужны обе подтверждённые архитектуры, оба ожидаемых отказа и успешные контракты. Отдельно укажите доступность чтения метаданных Go и открытые вопросы по бюллетеню. Приёмка моста, смены поколения и отката входит в следующий этап A2.
