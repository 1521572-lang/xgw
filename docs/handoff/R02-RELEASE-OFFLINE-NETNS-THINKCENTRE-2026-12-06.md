# ThinkCentre · R-02 · аттестация Linux-архива без сети

DeepSeek Harness закрывает фазу `OFFLINE_NETNS` на Ubuntu 24.04 LTS. В предыдущем проходе архив прошёл проверку по локальным файлам аттестации и доверенных корней. Непривилегированное создание сетевого пространства имён было запрещено. В этом проходе исходный архив проверяется в отдельном пространстве имён с одним loopback-интерфейсом. Рабочие службы, сетевые правила и системные настройки находятся вне задания. [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/b52b1c97029a0c5a9455981ceb76b87b09c0f70c/docs/reports/2026-12-06T012800Z_r02-release-provenance.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p1-r02-release-offline-netns-2026-12-06-ec814adc` |
| Кандидат | `ec814adc210d1522c7525e34cd01eddbe77842a6` |
| Родитель | `e9cf569b174446570ef8bb5c32978f49180da46c` |
| Ветка бандла | `refs/heads/test/xgw-release-provenance-20261206` |
| SHA-256 бандла | `670213e47c0f511aa1e47edf8f9c2563c1fb50f3a852589f481a4f2021e7d0d8` |
| SHA-256 архива | `e786015430fe1aaf1fd676c86d0a7d661c373a51d8679aebba59c1f617753d04` |
| GitHub Actions | запуск `47592908199`, попытка `1`, артефакт `xgw-linux-attested-1` |

[Закреплённый бандл R-02](https://github.com/1521572-lang/xgw/blob/6b365bd9d8e864279fc3a255ef56dafc02b84bc6/docs/handoff/artifacts/xgw-r02-release-provenance.bundle)

## Подготовка

Запустите из полного клона с предком `ef0ef9da5ce458479697fcce419c212f8d4854b0`. Укажите `TASK_SHA` из опубликованной ссылки на это ТЗ и `GH_BIN` как абсолютный путь к проверенному нативному Linux GitHub CLI с поддержкой команд аттестации. Этот же CLI должен иметь доступ на чтение к артефакту GitHub Actions при подготовке. Исходный запуск и архив используются повторно.

~~~bash
set -euo pipefail
umask 077
tester_uid=$(id -u)
tester_gid=$(id -g)
test "$tester_uid" -ne 0
test -x "${GH_BIN:?Укажите абсолютный путь к GitHub CLI}"
[[ "$GH_BIN" = /* ]]
task=${TASK_SHA:?Укажите коммит публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
repo=$(git rev-parse --show-toplevel)
slug=1521572-lang/xgw
candidate=ec814adc210d1522c7525e34cd01eddbe77842a6
parent=e9cf569b174446570ef8bb5c32978f49180da46c
ref=refs/heads/test/xgw-release-provenance-20261206
work=$(mktemp -d /tmp/xgw-r02-netns.XXXXXXXX)
git -C "$repo" fetch --no-tags origin "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r02-release-provenance.bundle" >"$work/code.bundle"
printf '%s  %s\n' 670213e47c0f511aa1e47edf8f9c2563c1fb50f3a852589f481a4f2021e7d0d8 \
    "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$work/code.bundle"
git clone -q --bare --no-local "$repo" "$work/git"
git -C "$work/git" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
git -C "$work/git" show "$candidate:packaging/verify_release.py" >"$work/verify_release.py"
meta=$("$GH_BIN" api "repos/$slug/actions/runs/47592908199/attempts/1")
jq -e --arg sha "$candidate" --arg branch "${ref#refs/heads/}" '
    .head_sha == $sha and .head_branch == $branch and .run_attempt == 1
    and .path == ".github/workflows/linux-release-provenance.yml"
    and .conclusion == "success"
' <<<"$meta" >/dev/null
"$GH_BIN" run download -R "$slug" 47592908199 -n xgw-linux-attested-1 -D "$work/download"
printf '%s  %s\n' e786015430fe1aaf1fd676c86d0a7d661c373a51d8679aebba59c1f617753d04 \
    "$work/download/xgw-0.2.0-linux-x86_64-zapret2.tar.gz" | sha256sum --strict -c -
test -s "$work/download/xgw-release-provenance.jsonl"
"$GH_BIN" attestation trusted-root --hostname github.com >"$work/trusted_root.jsonl"
test -s "$work/trusted_root.jsonl"
mkdir "$work/home" "$work/bin"
ln -s -- "$GH_BIN" "$work/bin/gh"
~~~

## Проверка без сети

~~~bash
cat >"$work/offline.sh" <<'BASH'
set -euo pipefail
work=$1
host_ns=$2
tester_uid=$3
candidate=$4
ref=$5
test "$tester_uid" -ne 0
test "$(id -u)" -eq "$tester_uid"
test "$(readlink /proc/self/ns/net)" != "$host_ns"
test "$(ip -o link show | awk -F ': ' '{print $2}')" = lo
test -z "$(ip -4 route show default)"
test -z "$(ip -6 route show default)"
archive=$work/download/xgw-0.2.0-linux-x86_64-zapret2.tar.gz
verify=(python3 -I -B "$work/verify_release.py" --commit "$candidate" --ref "$ref"
        --bundle "$work/download/xgw-release-provenance.jsonl" --trusted-root "$work/trusted_root.jsonl")
"${verify[@]}" "$archive"
cp -- "$archive" "$work/changed.tar.gz"
printf 'changed\n' >>"$work/changed.tar.gz"
if "${verify[@]}" "$work/changed.tar.gz"; then
    echo "CHANGED_ARCHIVE=FAIL"
    exit 1
fi
"${verify[@]}" "$archive"
BASH
host_ns=$(readlink /proc/self/ns/net)
isolated=(/usr/bin/env -i "HOME=$work/home"
          "PATH=$work/bin:/usr/sbin:/usr/bin:/sbin:/bin" /bin/bash "$work/offline.sh"
          "$work" "$host_ns" "$tester_uid" "$candidate" "$ref")
if unshare --user --map-current-user --net -- /usr/bin/true; then
    unshare --user --map-current-user --net -- "${isolated[@]}"
elif sudo -n /usr/bin/unshare --net -- /usr/bin/setpriv --reuid "$tester_uid" \
        --regid "$tester_gid" --clear-groups --no-new-privs -- /usr/bin/true; then
    sudo -n /usr/bin/unshare --net -- /usr/bin/setpriv --reuid "$tester_uid" \
        --regid "$tester_gid" --clear-groups --no-new-privs -- "${isolated[@]}"
else
    printf '%s\n' 'OFFLINE_NETNS=BLOCKED'
fi
~~~

Фаза `OFFLINE_NETNS` проходит при успешной проверке исходного архива в отдельном сетевом пространстве без маршрутов по умолчанию. Для `CHANGED_ARCHIVE` подтвердите отказ из-за несовпадения дайджеста между двумя успешными проверками исходного файла. Если подготовка или создание изоляции заблокированы, укажите ограничение в соответствующей фазе.

При любом исходе опубликуйте один обезличенный Markdown `<UTC>_r02-release-offline-netns.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, SHA кандидата, SHA-256 бандла и архива, версии ОС и CLI, способ создания изоляции, исходы `PIN`, `OFFLINE_NETNS` и `CHANGED_ARCHIVE`, пропуски и первую обезличенную ошибку. Полные логи и файлы проверки остаются на машине.

ТЗ выполняется вручную. Для автоматического запуска требуется зарегистрировать на ThinkCentre рецептуру проверки аттестации в отдельном сетевом пространстве имён.
