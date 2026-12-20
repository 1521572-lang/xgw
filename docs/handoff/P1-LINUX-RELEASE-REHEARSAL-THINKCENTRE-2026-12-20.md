# ThinkCentre · P1 · Репетиция выпуска Linux и аттестация

Flash, после слияния проверенного `2ecf02f5` выполните репетицию существующего процесса публикации в отдельной тестовой ветке GitHub. Кандидат меняет только workflow сборки. Он фиксирует версии инструментов, сверяет две независимые сборки перед передачей архива на аттестацию и записывает SHA-256 в сводку. Итогом нужен проверенный комплект из архива, контрольной суммы и бандла SLSA. Тестовый ref относится только к репетиции. Тег, выпуск и рабочая установка проходят отдельными этапами.

| Поле | Закреплённое значение |
| --- | --- |
| ID | p1-linux-release-rehearsal-2026-12-20 |
| Отчёт принятой поставки | 76861ca9fc518835eb75722021301736e230f6f5 |
| Зафиксированное слияние в плане | 8817f3e07d02404dfb36750eeab2c9d1e75d1dc1 |
| main и integration/proton-ui-20261211 | 2ecf02f594cc5dfc3e2a24b377324ab8badc6869 |
| Код уже принятого Linux-архива | b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1 |
| SHA-256 принятого архива | ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236, 2 210 773 байта |
| Кандидат репетиции | 01eedbbf28056f2e6c3bdc7e493a6dd7680e3f6f |
| Родитель и предок бандла | 82d9d88cce875be0eb6984ca442314d9b8c58e61 |
| Ref внутри бандла | refs/heads/codex/linux-release-rehearsal-20261220 |
| Бандл | docs/handoff/artifacts/xgw-p1-linux-release-rehearsal.bundle |
| SHA-256 бандла | c35291e283f462fce31ea0a9169a61e92c5d593121a13cd54dac94a00c974b06 |
| SHA-256 candidate.tar | c3125ac930905ace72daf7d4cf8dcb4ead10f6612209126400cf18a9b7956a2a |
| Тестовый ref GitHub Actions | refs/heads/test/xgw-release-provenance-20261220 |
| Workflow | .github/workflows/linux-release-provenance.yml |
| Будущий тег, только для сверки | refs/tags/v0.2.0 |

## A. Закрепление исходников

В полном клоне с origin на `1521572-lang/xgw` задайте `TASK_SHA` коммита публикации карточки. Используйте обычного пользователя и временный каталог.

~~~bash
set -euo pipefail
umask 077
repo=1521572-lang/xgw
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
code=01eedbbf28056f2e6c3bdc7e493a6dd7680e3f6f
parent=82d9d88cce875be0eb6984ca442314d9b8c58e61
main=2ecf02f594cc5dfc3e2a24b377324ab8badc6869
accepted=b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1
ref=refs/heads/codex/linux-release-rehearsal-20261220
test_ref=refs/heads/test/xgw-release-provenance-20261220
branch=${test_ref#refs/heads/}
previous=76861ca9fc518835eb75722021301736e230f6f5
card=docs/handoff/P1-LINUX-RELEASE-REHEARSAL-THINKCENTRE-2026-12-20.md
artifact=docs/handoff/artifacts/xgw-p1-linux-release-rehearsal.bundle
work=$(mktemp -d /var/tmp/xgw-release-rehearsal.XXXXXXXX)
git fetch --no-tags origin "$task"
for revision in "$parent" "$main" "$accepted"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git merge-base --is-ancestor "$previous" "$task"
git merge-base --is-ancestor "8817f3e07d02404dfb36750eeab2c9d1e75d1dc1" "$task"
for entry in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$entry")" = "$task"
done
git show "$task:$artifact" >"$work/candidate.bundle"
printf '%s  %s\n' c35291e283f462fce31ea0a9169a61e92c5d593121a13cd54dac94a00c974b06 "$work/candidate.bundle" | sha256sum --strict -c -
git bundle verify "$work/candidate.bundle"
test "$(git bundle list-heads "$work/candidate.bundle")" = "$code $ref"
git fetch --no-tags "$work/candidate.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git diff --name-only "$parent" "$code")" = ".github/workflows/linux-release-provenance.yml"
git -c tar.umask=0002 archive --format=tar -o "$work/candidate.tar" "$code"
printf '%s  %s\n' c3125ac930905ace72daf7d4cf8dcb4ead10f6612209126400cf18a9b7956a2a "$work/candidate.tar" | sha256sum --strict -c -
git worktree add --detach "$work/src" "$code"
python3 -I -B "$work/src/docs/helpers/release_integration_preflight.py" \
    --repo "$work/src" --accepted "$accepted" --candidate "$code" --target "$main" >"$work/TREE.json"
git ls-remote --heads origin refs/heads/main refs/heads/integration/proton-ui-20261211 >"$work/refs.txt"
printf '%s\t%s\n' "$main" refs/heads/main | grep -Fx -f - "$work/refs.txt"
printf '%s\t%s\n' "$main" refs/heads/integration/proton-ui-20261211 | grep -Fx -f - "$work/refs.txt"
git ls-remote --tags origin refs/tags/v0.2.0
~~~

TREE ожидает 710/710 входов и пустые added/removed/changed, а у закреплённого main нет собственных коммитов. Запишите фактическое состояние тега и отсутствие либо наличие релиза по `gh release list --repo 1521572-lang/xgw`. Если головы целевых веток сдвинулись, отметьте TARGET_HEADS=CHANGED и завершите допуск с указанием фактических SHA.

## B. Сборка и аттестация в тестовой ветке

Сверьте origin и права перед публикацией. Если тестовый ref отсутствует, создайте его из проверенного SHA командой `git push --force-with-lease="$test_ref:" origin "$code:$test_ref"`. Пустое ожидаемое значение сохраняет ref, если он появился между сверкой и push. Если ref уже указывает на этот SHA, используйте его существующий прогон. Если он занят другой ревизией, укажите конфликт в отчёте. Запишите run ID, attempt, workflow, event=push и `headSha=$code`. Найдите прогон по `gh run list --repo "$repo" --workflow linux-release-provenance.yml --branch "$branch" --commit "$code"`. Дождитесь результата `build` и `attest` через `gh run watch`. В build нужны обе успешные сборки, две сверки .sha256, сравнение `cmp` и итог SHA-256 в сводке. Запишите версии `cc`, `ld`, Python и пакетов из сводки. При сбое перед сравнением укажите первый завершившийся ошибкой шаг. Отдельно запишите результат Unit and Qt на этом SHA, если GitHub запустит его на push.

Через `gh run download RUN_ID --repo "$repo" --name "xgw-linux-attested-ATTEMPT" --dir "$work/attested"` получите три файла успешной попытки. Сверьте точный список, контрольную сумму архива, размер и SHA-256. Сравните с закреплённым `ae5c6b30…`. При расхождении укажите `ACCEPTED_ARCHIVE=MISMATCH`, версии тулчейна и имена изменённых членов при наличии принятого архива для частного сравнения. Продолжите проверку происхождения полученного архива. Результат с расхождением означает, что требуется решение о тулчейне или отдельная приёмка архива для выпуска.

## C. Проверка происхождения

Проверьте архив через `"$work/src/packaging/verify_release.py"` с `--commit "$code" --ref "$test_ref"` онлайн. Получите `trusted_root.jsonl` независимо от архива через `gh attestation trusted-root --hostname github.com`. Передайте в одноразовую Ubuntu 24.04 VM без сетевого адаптера read-only копию верификатора, три файла, доверенные корни и проверенную версию GitHub CLI с `attestation verify`. Сверьте хеши входов до прогона и после него. В госте используйте `--bundle xgw-release-provenance.jsonl --trusted-root trusted_root.jsonl`. Ожидается принятие исходного архива с закреплённым тестовым ref.

Тем же CLI убедитесь, что верификатор отклоняет копию архива с добавленным байтом, родительский SHA вместо кандидата и тег `refs/tags/v0.2.0` вместо тестового ref. Для каждого ожидаемого отказа укажите причину и код. Завершите повтором положительной проверки с исходными входами. При недоступной VM укажите `OFFLINE_NETNS=BLOCKED` и проверьте бандл с локальными корнями отдельно. После работы штатно выключите гостя, проверьте целостность оверлея и сохранённого образа.

## Отчёт

Опубликуйте один `docs/reports/<UTC>_p1-linux-release-rehearsal.md`. Укажите SHA ТЗ, кандидата, родителя и предыдущего отчёта, хеши бандла и candidate.tar, тестовый ref, run ID и attempt. Отдельно отметьте PIN, TARGET_HEADS, TREE, BUILD, REPRODUCIBLE, ATTEST, CHECKSUM, ACCEPTED_ARCHIVE, ONLINE, OFFLINE, OFFLINE_NETNS, CHANGED_ARCHIVE, WRONG_COMMIT, WRONG_REF, SHUTDOWN и APPLY=SKIPPED. Результатом репетиции может быть готовность процесса аттестации при несовпадении архива. Для выпуска нужен совпадающий архив с аттестацией именно на ref тега и отдельное решение владельца.
