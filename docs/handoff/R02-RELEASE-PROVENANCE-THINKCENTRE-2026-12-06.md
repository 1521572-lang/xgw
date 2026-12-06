# ThinkCentre · R-02 · происхождение Linux-архива XGW

Приёмка на Ubuntu 24.04 amd64. GitHub Actions собирает готовый архив и
публикует SLSA provenance. ThinkCentre сверяет подлинность архива, в том числе
автономно, и проверяет отказ при подмене файла или ожидаемого издателя.
[Код кандидата](https://github.com/1521572-lang/xgw/commit/ec814adc210d1522c7525e34cd01eddbe77842a6) · [Проверка GitHub](https://cli.github.com/manual/gh_attestation_verify) · [Автономная проверка](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/verify-attestations-offline)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-r02-release-provenance-2026-12-06-ec814adc |
| Кандидат | ec814adc210d1522c7525e34cd01eddbe77842a6 |
| Родитель | e9cf569b174446570ef8bb5c32978f49180da46c |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла и GitHub Actions | refs/heads/test/xgw-release-provenance-20261206 |
| SHA-256 бандла | 670213e47c0f511aa1e47edf8f9c2563c1fb50f3a852589f481a4f2021e7d0d8 |

[Бандл](artifacts/xgw-r02-release-provenance.bundle)

## A. Закрепление

Работайте от обычного пользователя во временном каталоге. Укажите
`TASK_SHA` из постоянной ссылки на карточку, если она есть. Иначе возьмите
коммит публикации карточки из ветки отчётов. Для B нужен `TEST_PY` с pytest
и зависимостями XGW. Для C и D нужен актуальный `gh` с правами на push
ветки приёмки и чтение GitHub Actions. Установка XGW и изменение шлюза
для этих фаз не требуются.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
repo=$(git rev-parse --show-toplevel)
slug=1521572-lang/xgw
remote="https://github.com/$slug.git"
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
parent=e9cf569b174446570ef8bb5c32978f49180da46c
candidate=ec814adc210d1522c7525e34cd01eddbe77842a6
ref=refs/heads/test/xgw-release-provenance-20261206
branch=${ref#refs/heads/}
card=docs/handoff/R02-RELEASE-PROVENANCE-THINKCENTRE-2026-12-06.md
work=$(mktemp -d /tmp/xgw-r02.XXXXXXXX)
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
task=${TASK_SHA:-$(git -C "$repo" log -1 --format=%H FETCH_HEAD -- "$card")}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" show "$task:$card" >/dev/null
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r02-release-provenance.bundle" >"$work/code.bundle"
printf '%s  %s\n' 670213e47c0f511aa1e47edf8f9c2563c1fb50f3a852589f481a4f2021e7d0d8 \
    "$work/code.bundle" | sha256sum --strict -c -
if ! git -C "$repo" cat-file -e "$base^{commit}"; then
    git -C "$repo" fetch --no-tags "$remote" "$base"
fi
git clone --quiet --shared --no-checkout "$repo" "$work/src"
git -C "$work/src" bundle verify "$work/code.bundle"
git -C "$work/src" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/src" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/src" rev-parse "$candidate^")" = "$parent"
git -C "$work/src" switch --detach "$candidate"
printf 'TASK_SHA=%s\nCANDIDATE_SHA=%s\nWORK=%s\n' "$task" "$candidate" "$work"
~~~

## B. Контракты

~~~bash
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
cd "$work/src"
PYTHONPATH="$work/src/src" "$TEST_PY" -m pytest -q \
    tests/test_build_release.py tests/test_release_provenance.py
~~~

## C. Сборка и аттестация на GitHub

Публикуйте только закреплённый кандидат в указанную ветку приёмки. На новой
ветке сначала опубликуйте родителя для однозначного push кандидата. При
повторе с тем же SHA используйте существующий запуск. Выпуск и теги
не создавайте.

~~~bash
gh --version
gh attestation verify --help >/dev/null
gh attestation trusted-root --help >/dev/null
remote_sha=$(git ls-remote --refs "$remote" "$ref" | cut -f1)
if [[ -z "$remote_sha" ]]; then
    git -C "$work/src" push "$remote" "$parent:$ref"
    remote_sha=$parent
fi
if [[ "$remote_sha" == "$parent" ]]; then
    git -C "$work/src" push "$remote" "$candidate:$ref"
fi
test "$(git ls-remote --refs "$remote" "$ref" | cut -f1)" = "$candidate"
gh run list -R "$slug" --branch "$branch" --commit "$candidate" --event push \
    --json databaseId,headSha,workflowName,status,conclusion,url \
    --jq '.[] | select(.workflowName == "XGW Linux release provenance")'
~~~

Если запуск ещё не виден, повторите только запрос списка. Из его результата
укажите `RUN_ID` для workflow `XGW Linux release provenance`. В отчёте
отдельно укажите исход обоих заданий `build` и `attest`.

~~~bash
run=${RUN_ID:?Укажите ID запуска}
metadata=$(gh api "repos/$slug/actions/runs/$run")
test "$(jq -r '.head_sha' <<<"$metadata")" = "$candidate"
test "$(jq -r '.head_branch' <<<"$metadata")" = "$branch"
test "$(jq -r '.path' <<<"$metadata")" = .github/workflows/linux-release-provenance.yml
gh run watch -R "$slug" "$run" --exit-status
attempt=$(gh api "repos/$slug/actions/runs/$run" --jq .run_attempt)
gh run download -R "$slug" "$run" -n "xgw-linux-attested-$attempt" -D "$work/download"
cd "$work/download"
shopt -s nullglob
archives=(xgw-*-linux-x86_64-zapret2.tar.gz)
test "${#archives[@]}" -eq 1
archive=$PWD/${archives[0]}
signed_bundle=$PWD/xgw-release-provenance.jsonl
test -s "$signed_bundle"
sha256sum --strict -c "${archives[0]}.sha256"
sha256sum "$archive"
~~~

## D. Проверка provenance

~~~bash
verify=(python3 -I -B "$work/src/packaging/verify_release.py")
"${verify[@]}" "$archive" --commit "$candidate" --ref "$ref"
gh attestation trusted-root --hostname github.com >"$work/trusted_root.jsonl"
test -s "$work/trusted_root.jsonl"
offline=(--bundle "$signed_bundle" --trusted-root "$work/trusted_root.jsonl")
"${verify[@]}" "$archive" --commit "$candidate" --ref "$ref" "${offline[@]}"
~~~

Если на хосте доступен непривилегированный `unshare --user --map-current-user --net`,
подтвердите автономный результат в отдельном сетевом пространстве имён.
Если эта возможность закрыта, отдельно отметьте границу прогона и пропустите
только проверку изоляции сети.

~~~bash
unshare --user --map-current-user --net -- "${verify[@]}" "$archive" \
    --commit "$candidate" --ref "$ref" "${offline[@]}"
~~~

Все отрицательные проверки выполняются с локальной копией подписанного
бандла. Для чужого издателя используется заведомо другая допустимая
идентичность издателя в стандартном GitHub CLI. Сохраните краткую причину
каждого отказа.

~~~bash
reject() {
    local label=$1
    shift
    if "$@"; then
        printf '%s=FAIL (подозрительное подтверждение)\n' "$label"
        return 1
    else
        printf '%s=PASS (код отказа %s)\n' "$label" "$?"
    fi
}
cp -- "$archive" "$work/changed.tar.gz"
printf 'changed\n' >>"$work/changed.tar.gz"
reject CHANGED_ARCHIVE "${verify[@]}" "$work/changed.tar.gz" \
    --commit "$candidate" --ref "$ref" "${offline[@]}"
reject WRONG_COMMIT "${verify[@]}" "$archive" --commit "$parent" --ref "$ref" "${offline[@]}"
reject WRONG_REF "${verify[@]}" "$archive" --commit "$candidate" --ref refs/tags/v0.2.0 "${offline[@]}"
reject WRONG_PUBLISHER gh attestation verify "$archive" --hostname github.com --repo cli/cli \
    --bundle "$signed_bundle" --custom-trusted-root "$work/trusted_root.jsonl"
"${verify[@]}" "$archive" --commit "$candidate" --ref "$ref" "${offline[@]}"
~~~

## Отчёт

Один отчёт `docs/reports/<UTC>_r02-release-provenance.md` в
`docs/thinkcentre-updates`. Укажите SHA карточки, ветки отчётов, кандидата,
родителя, SHA-256 бандла и итогового архива, версию `gh`, ссылку и номер
попытки GitHub Actions. Разметьте `PIN`, `CONTRACTS`, `BUILD`, `ATTEST`,
`ONLINE`, `OFFLINE`, `OFFLINE_NETNS`, `CHANGED_ARCHIVE`, `WRONG_COMMIT`,
`WRONG_REF` и `WRONG_PUBLISHER` отдельно. Для каждого FAIL/BLOCKED/NOT_RUN
укажите точную команду и краткую причину. Отказ сети, доступа или
недоступная команда не подтверждают отрицательную проверку. Не публикуйте
токены и локальные журналы авторизации.
