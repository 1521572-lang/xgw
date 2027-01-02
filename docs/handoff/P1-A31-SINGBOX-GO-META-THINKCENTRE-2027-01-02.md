# P1 · A31-P1.3 · Метаданные четырёх архивов sing-box

**Flash · `p1-a31-singbox-go-meta-2027-01-02-476af1e2` · 2 января 2027 года.** Закрыть только GO_TOOL и четыре META из [отчёта fcba79f2](https://github.com/1521572-lang/xgw/blob/fcba79f2df96e5faad3b0d3969ba02467b41541b/docs/reports/p1-a31-singbox-go-scope-2027-01-02-4ebbdae9.md). На ThinkCentre доступны все пять архивов со старыми закреплёнными хешами. С предыдущего прогона добавлены AGENTS.md и настройка Data. Содержимое исходников инвентаризации и XGW совпадает с `4ebbdae97d16b3d9e2f821bc0bce4b20deb42f3f`. Принятые INVENTORY 23, PROFILES 4, PINS 16, PROFILE_SHAPE и проверку поставки пропустите. LINT остаётся отдельной блокировкой. Android отложен.

Только Flash, обычный пользователь, одна готовая Ubuntu 24.04 amd64 в одноразовой VM с `-nic none`. На хосте допускаются привязка Git, чтение свойств Data и SHA, подготовка и передача входов, управление VM и публикация. Все временные файлы хоста, оверлей и журналы в рабочем каталоге на Data. Никаких загрузок, установки, sudo, CI, смены версий, шлюза, служб, подписок, устройств и рабочих конфигураций. В госте только чтение Go BuildInfo. Запускать можно только закреплённый инструмент Go и код приёмки. Не запускать sing-box, его подкоманды, эмуляцию arm64, сетевые запросы и проверки достижимости уязвимостей.

| Привязка | Значение |
|---|---|
| Кандидат, родитель | `476af1e2b927544ec6ec71856aecf67a229aa23f`, `4ebbdae97d16b3d9e2f821bc0bce4b20deb42f3f` |
| Ветка | `refs/heads/codex/thinkcentre-data-storage-20270102` |
| Бандл из ТЗ Data `39c9bc2bac44403d41f78bd288397078947bb9de` | `docs/handoff/artifacts/xgw-p1-thinkcentre-data-storage.bundle`, SHA-256 `5d4975707b108cb3a5803b6028043112e553196b67ac18b2a4c05931bc4be57f` |
| ТЗ Data, SHA-256 | `047074f8a7b02e79cb390fbe769de98c4d4f5f5171a641d4ac5b32ec572b54b1` |
| Отчёт Data, план | `329d8a4ff794356eb2f8265491b2370c55245e33`, `db0a910bcd5ec7211d183062f0a4965a03c3d70f` |
| SHA-256 отчёта Data, MD и JSON | `ae5b430a688383ef07cc14110f8089cdd2233696835ce3ec55924b840168a9a6`, `28cb4db484031b01a84ba81761f10c7f864f78ab54e91ca34ec6f6c179ed2a84` |
| Прежнее задание, его план | `60660a66898f97fc4849d753ed3cb2742ecb5eea`, `316c52310828b536e8a1c71dd9f7c5365e212892` |
| SHA-256 прежнего ТЗ и бандла | `8dea963fd3b8deb90546d2d2c11c114ac40a163dcfa954a540a3ef0a79ab4eec`, `51ae9c41a3e47e6afdc4f6ae97675dd041199221c3c0bc25d49b39975c41267f` |
| SHA-256 прежнего отчёта MD и JSON | `fd852b17464eedd6adeb9ae426a4487f7a7487b6a678366427ea67ee7d11bc5f`, `414c39561e1bcf533923e3d60abbacaf630ca9f27008ad4d35b4215f71528598` |
| Чтение метаданных | `docs/helpers/singbox_go_inventory.py`, SHA-256 `5457d96af18387ebb56e31433570cbdbd1880a9d76fe67dfc126f3bc66d76eb0` |
| Гостевой код проверки | `docs/handoff/artifacts/thinkcentre_go_meta.py`, SHA-256 `94d326654f1be99aa89adc63a25978364c0f31b29eb8e9b201cc8fced80d6b80` |
| Ведомость семи входов SHA-256 | `3e1896b29988411abacb69d5caf341f8637767f856da857f2758290526f8be1e` |

## A. Хост

Работайте в полной копии Git. Получите TASK_SHA и TASK_SHA256 из первых строк опубликованного NEXT_STEP. Предварительно проверьте доступность Data через `xgw-project --paths`. Если место не подключено или недостаточно места, остановитесь со статусом BLOCKED. Задайте время UTC. В Bash передайте следующий блок в одну сессию. При несовпадении привязки или SHA остановитесь до исполнения. Имя рабочего каталога должно быть свободным.

~~~bash
set -euo pipefail
umask 077
launcher="$HOME/.local/bin/xgw-project"
work=$("$launcher" --new-work "go-meta-$(date -u +%Y%m%dT%H%M%SZ)-$$")
"$launcher" bash -s -- "$work" "${TASK_SHA:?}" "${TASK_SHA256:?}" <<'HOST'
set -euo pipefail
umask 077
work=$1
task=$2
[[ $EUID != 0 && $task =~ ^[0-9a-f]{40}$ && $3 =~ ^[0-9a-f]{64}$ ]]
test "$work" -ef "$XGW_WORK_ROOT/${work##*/}"
for part in "$work" "$TMPDIR" "$XGW_INPUT_CACHE"; do
    test "$(stat -Lc %d "$part")" = "$(stat -c %d "$XGW_DATA_ROOT")"
done
export TMPDIR="$work" TMP="$work" TEMP="$work"
input="$work/input"
mkdir -m 700 "$input"
candidate=476af1e2b927544ec6ec71856aecf67a229aa23f
ref=refs/heads/codex/thinkcentre-data-storage-20270102
parent=4ebbdae97d16b3d9e2f821bc0bce4b20deb42f3f
docsref=refs/heads/docs/thinkcentre-updates
card=docs/handoff/P1-A31-SINGBOX-GO-META-THINKCENTRE-2027-01-02.md
bundle=docs/handoff/artifacts/xgw-p1-thinkcentre-data-storage.bundle
git -c http.version=HTTP/1.1 fetch --no-tags --no-auto-maintenance origin \
    "$ref" "$docsref:refs/remotes/origin/docs/thinkcentre-updates"
docs=$(git rev-parse origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
test "$(git rev-parse "$task^")" = 329d8a4ff794356eb2f8265491b2370c55245e33
test "$(git rev-parse "$task^^")" = db0a910bcd5ec7211d183062f0a4965a03c3d70f
test "$(git rev-parse "$task^^^")" = 39c9bc2bac44403d41f78bd288397078947bb9de
git show "$task:$card" | sha256sum | grep -Fx "$3  -"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$work/current"
head -n 8 "$work/current" | grep -Fq 'p1-a31-singbox-go-meta-2027-01-02-476af1e2'
grep -Fq "$task" "$work/current"
grep -Fq "$3" "$work/current"
pin() {
    git show "$1:$2" | sha256sum | grep -Fx "$3  -"
}
pin 329d8a4ff794356eb2f8265491b2370c55245e33 docs/reports/p1-thinkcentre-data-storage-2027-01-02-476af1e2.md ae5b430a688383ef07cc14110f8089cdd2233696835ce3ec55924b840168a9a6
pin 329d8a4ff794356eb2f8265491b2370c55245e33 docs/reports/p1-thinkcentre-data-storage-2027-01-02-476af1e2.json 28cb4db484031b01a84ba81761f10c7f864f78ab54e91ca34ec6f6c179ed2a84
pin 39c9bc2bac44403d41f78bd288397078947bb9de docs/handoff/P1-THINKCENTRE-DATA-STORAGE-2027-01-02.md 047074f8a7b02e79cb390fbe769de98c4d4f5f5171a641d4ac5b32ec572b54b1
pin fcba79f2df96e5faad3b0d3969ba02467b41541b docs/reports/p1-a31-singbox-go-scope-2027-01-02-4ebbdae9.md fd852b17464eedd6adeb9ae426a4487f7a7487b6a678366427ea67ee7d11bc5f
pin fcba79f2df96e5faad3b0d3969ba02467b41541b docs/reports/p1-a31-singbox-go-scope-2027-01-02-4ebbdae9.json 414c39561e1bcf533923e3d60abbacaf630ca9f27008ad4d35b4215f71528598
pin 60660a66898f97fc4849d753ed3cb2742ecb5eea docs/handoff/P1-A31-SINGBOX-GO-SCOPE-THINKCENTRE-2027-01-02.md 8dea963fd3b8deb90546d2d2c11c114ac40a163dcfa954a540a3ef0a79ab4eec
pin 60660a66898f97fc4849d753ed3cb2742ecb5eea docs/handoff/artifacts/xgw-p1-a31-singbox-go-scope.bundle 51ae9c41a3e47e6afdc4f6ae97675dd041199221c3c0bc25d49b39975c41267f
git show "$task:$bundle" >"$work/code.bundle"
printf '%s  %s\n' 5d4975707b108cb3a5803b6028043112e553196b67ac18b2a4c05931bc4be57f "$work/code.bundle" | sha256sum --strict -c -
git bundle verify "$work/code.bundle"
test "$(git bundle list-heads "$work/code.bundle")" = "$candidate $ref"
git fetch --no-tags --no-auto-maintenance "$work/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$candidate"
test "$(git rev-parse "$candidate^")" = "$parent"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/codex/a31-singbox-go-scope-20270102 "$docsref" >"$work/refs"
printf '%s\t%s\n' "$candidate" "$ref" "$parent" refs/heads/codex/a31-singbox-go-scope-20270102 "$docs" "$docsref" >"$work/expected"
while read -r line; do grep -Fx "$line" "$work/refs"; done <"$work/expected"
git diff --name-only "$parent" "$candidate" | sha256sum | grep -Fx '966b7828072e1f8d3efd22f4e2ccb03c59505620e1d8bca1c6e3d36f1c9b6eeb  -'
git diff --exit-code "$parent" "$candidate" -- src/xgw docs/helpers/singbox_go_inventory.py docs/helpers/verify_singbox_attestation.py
pin "$candidate" docs/helpers/singbox_go_inventory.py 5457d96af18387ebb56e31433570cbdbd1880a9d76fe67dfc126f3bc66d76eb0
git -c tar.umask=0002 archive --format=tar -o "$input/candidate.tar" "$candidate" src/xgw docs/helpers/singbox_go_inventory.py docs/helpers/verify_singbox_attestation.py
git show "$task:docs/handoff/artifacts/thinkcentre_go_meta.py" >"$input/thinkcentre_go_meta.py"
cat >"$input/SHA256SUMS" <<'INPUT'
9b916f6b1f116f720a5b50de73df5a2c5740498bbbc0d58a7dc4d0ce28b7dce9  candidate.tar
94d326654f1be99aa89adc63a25978364c0f31b29eb8e9b201cc8fced80d6b80  thinkcentre_go_meta.py
625e6b3f7170876645a980a9c5813c1bba8b3182ba2d06f002b8dcbb599b9f1f  go1.26.12.linux-amd64.tar.gz
f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a  sing-box-1.14.7-linux-amd64.tar.gz
281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a  sing-box-1.14.7-linux-arm64.tar.gz
24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33  sing-box-1.14.9-linux-amd64.tar.gz
4b5430e10694163a03abe0781213a4e1d9120394c21b65edcd6337d1b3a0d505  sing-box-1.14.9-linux-arm64.tar.gz
INPUT
cd "$input"
printf '%s  SHA256SUMS\n' 3e1896b29988411abacb69d5caf341f8637767f856da857f2758290526f8be1e | sha256sum --strict -c -
while read -r hash file; do
    case "$file" in
        *.tar.gz)
            src="$XGW_INPUT_CACHE/$file"
            [[ -f $src && ! -L $src ]] || { printf 'BLOCKED %s\n' "$file"; exit 78; }
            printf '%s  %s\n' "$hash" "$src" | sha256sum --strict -c -
            cp -- "$src" "$file"
            ;;
    esac
done < SHA256SUMS
sha256sum --strict -c SHA256SUMS
printf 'PIN=PASS INPUTS=7/7 DOCS=%s\n' "$docs"
HOST
~~~

Для управления VM в этой сессии используйте `"$launcher"` и `"$work"`. Подключите только подготовленный input для чтения и отдельный пустой диск результата. Зафиксируйте SHA базового образа до запуска. Подготовьте временный слой с исполнением в госте и достаточным свободным местом для Go. Не передавайте гостю настройки дисков хоста, домашний каталог или Git.

## B. Внутри VM

Задайте XGW_INPUT_DIR и XGW_RESULT_DIR. Используйте Bash и штатный Python ≥ 3.11. Сначала сверьте хеши, затем распакуйте в новый закрытый каталог. Кэш гостя и временные файлы создаются внутри его одноразового диска. Путь к Go и сеть не наследуются от хоста. Скрипт запускает только `go version` и существующий считыватель, который вызывает `go version -m -json` для копии без права исполнения.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $(uname -m) == x86_64 && $(ls /sys/class/net) == lo ]]
input=$(realpath -e "${XGW_INPUT_DIR:?}")
result=$(realpath -e "${XGW_RESULT_DIR:?}")
findmnt -no OPTIONS -T "$input" | tr , '\n' | grep -Fx ro
test "$(stat -c %d "$input")" != "$(stat -c %d "$result")"
test -z "$(find "$result" -mindepth 1 -maxdepth 1 ! -name lost+found -print -quit)"
cd "$input"
printf '%s  SHA256SUMS\n' 3e1896b29988411abacb69d5caf341f8637767f856da857f2758290526f8be1e | sha256sum --strict -c -
sha256sum --strict -c SHA256SUMS
pin=$(mktemp -d /var/tmp/xgw-meta.XXXXXXXX)
mkdir -m 700 "$pin"/{home,tmp,code}
tar -xf candidate.tar -C "$pin/code"
tar -xzf go1.26.12.linux-amd64.tar.gz -C "$pin"
cd "$pin/code"
printf '%s  docs/helpers/singbox_go_inventory.py\n' 5457d96af18387ebb56e31433570cbdbd1880a9d76fe67dfc126f3bc66d76eb0 | sha256sum --strict -c -
out="$result/meta"
mkdir -m 700 "$out"
rc=0
env -i HOME="$pin/home" PATH=/usr/bin:/bin LC_ALL=C TMPDIR="$pin/tmp" \
    PYTHONPATH="$pin/code:$pin/code/src" GOENV=off GOTOOLCHAIN=local GOWORK=off \
    GOPROXY=off GOSUMDB=off GOTELEMETRY=off GOFLAGS='' \
    /usr/bin/python3 -B -P "$input/thinkcentre_go_meta.py" "$pin/go/bin/go" "$input" \
    >"$out/metadata.json" 2>"$pin/reader.log" || rc=$?
printf 'READER_RC=%s\n' "$rc" >"$out/summary"
cd "$out"
sha256sum metadata.json summary >SHA256SUMS
sha256sum --strict -c SHA256SUMS
sha256sum SHA256SUMS >SHA256SUMS.sha256
sha256sum --strict -c SHA256SUMS.sha256
cat summary
~~~

## Критерии и публикация

- GO_TOOL принимает ровно `go version go1.26.12 linux/amd64`. Для каждой из четырёх пар требуется отдельная запись META с rc=0, совпадением SHA-256, Linux, архитектуры, версии, ревизии и шести классификаций. Эталон 1.14.7 — `36c518d82febfc36a2ce65ab5557ab14948e9afa`, 1.14.9 — `45705f2fd5aaece9b64ee55802b5ec04e658c6a0`. Для обоих выпусков и обеих архитектур ожидаются go1.26.11, below_bulletin_floor, пять in_range и outside_range для GO-2026-7038. Приведите реальные значения. Это сравнение сведений о сборке с предыдущей инвентаризацией. По одному номеру версии нельзя установить достижимость вызовов.
- При отказе одного чтения сохраните результаты других. При недостающем инструменте или недоступном входе укажите BLOCKED и точный остаток. При расхождении хешей остановитесь, зафиксируйте этап и ожидаемое/фактическое значение. При расхождении метаданных укажите FAIL, первую причину и независимые исходы. Любая правка кода требует нового SHA. LINT, INVENTORY, PROFILES, PROFILE_SHAPE, PINS и поставку в этом задании отметьте NOT_RUN. PASS относится к этим пяти фазам при совпадении привязок, целостности, изоляции и штатном выключении.
- Выключите гостя, сверьте SHA исходного образа и состояние диска, проверьте обе выходные ведомости после переноса. Сохраните локально журналы и их хеши. Удалите только собственные временные каталоги после проверки путей и сохранения результатов.
- Один коммит с `[skip ci]` и ровно два файла в docs/thinkcentre-updates, без force. Опубликуйте `docs/reports/p1-a31-singbox-go-meta-2027-01-02-476af1e2.md` и одноимённый JSON при любом исходе. Укажите job_id, status, task_sha, task_sha256, docs_head, candidate_sha, parent, bundle_ref, bundle_sha256, runner_sha256, previous_report и previous_task (Data), scope_report и scope_task (p1-a31-singbox-go-scope-2027-01-02-4ebbdae9), их контрольные суммы, UTC, семь входов с длиной и SHA-256, input_manifest_sha256, GO_TOOL, четыре META, фактические коды, metadata, artifact_hashes, logs.sha256, shutdown, первую причину и остаток. Включите обе строки SHA256SUMS, хеш ведомости и SHA256SUMS.sha256. Проверьте согласованность MD и JSON. HOST_SUDO=SKIPPED, APPLY=SKIPPED, LIVE_GATEWAY=NOT_RUN, CI=NOT_RUN, update_started=false. Не публикуйте приватные пути, UUID, настройки, сырые журналы и архивы.
