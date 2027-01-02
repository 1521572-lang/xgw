# P1 · ThinkCentre · Кэш и временные файлы XGW на Data

**Flash · задание `p1-thinkcentre-data-storage-2027-01-02-476af1e2`.** Проверьте привязки и маршрутизацию файлов в готовой автономной VM. Решением владельца работы Android отложены, в том числе `p1-a31-android-reload-2027-01-02-772dcd5a`. Для отложенного кандидата приёмка сейчас не требуется.

На хосте только Git, чтение метаданных места хранения, сверка SHA, временные файлы для переноса в одноразовую VM и обратно, управление VM и публикация пары отчётов. Проверку поведения скрипта проводите только в госте. Без sudo, установок, скачиваний, реальных конфигураций, системного шлюза, служб, подписок, устройств, CI и сборок. Не меняйте подключения дисков и хостовые настройки. При ошибке целостности остановитесь. Отчёт при любом результате.

| Привязка | Значение |
|---|---|
| Кандидат | `476af1e2b927544ec6ec71856aecf67a229aa23f` |
| Родитель · последняя ветка до допуска APK и гонки Android | `4ebbdae97d16b3d9e2f821bc0bce4b20deb42f3f` |
| Ref | `refs/heads/codex/thinkcentre-data-storage-20270102` |
| Бандл SHA-256 | `5d4975707b108cb3a5803b6028043112e553196b67ac18b2a4c05931bc4be57f` |
| AGENTS.md | `7ed2ee5dc92a1313775385c96d80f0b863e808fed9a68fc38af03a32688a792c` |
| docs/helpers/thinkcentre_data.sh | `dd33dde1fa2577be1be5c0dc09b3c50a9a45986d22a70bdac1631b5f92668cd1` |
| files · 2 пути | `966b7828072e1f8d3efd22f4e2ccb03c59505620e1d8bca1c6e3d36f1c9b6eeb` |
| Полученный отчёт JVM / прежний план | `83c0bc3cc2afc5e129504a0e5b443962b75b297b` / `a86f93ecea36d9cdd88f8530f1ba634f384365a6` |
| Предыдущий учтённый отчёт | `590a48395bae7b56d7e6230b606977ff931cef3c` |
| Отложенный кандидат / ТЗ | `772dcd5a70cedabc48affd464cf2992e0dbec0e1` / `4e2b51032e36ddf4eb1c075b4026f7640bd3c90b` |

## A. Привязка и подготовка

Запишите UTC и задайте TASK_SHA и TASK_SHA256 из NEXT_STEP. Для всех команд A используйте одну сессию Bash в полной рабочей копии. Остановитесь при отсутствии подключённого тома с заданным UUID или при совпадении с системным устройством. Если свободного места на Data недостаточно, зафиксируйте BLOCKED. Системные каталоги репозитория и адреса в отчёт не включайте.

```bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${TASK_SHA:?} =~ ^[0-9a-f]{40}$ && ${TASK_SHA256:?} =~ ^[0-9a-f]{64}$ ]]
mapfile -t volume <"$HOME/.config/xgw/project-volume"
[[ ${#volume[@]} == 2 && ${volume[0]} =~ ^[[:xdigit:]-]+$ && ${volume[1]} == /* ]]
root=${volume[1]}
test "$(realpath -e -- "$root")" = "$root"
test -O "$root"
test "$(findmnt -rn -o UUID -T "$root")" = "${volume[0]}"
device=$(stat -c %d "$root")
test "$device" != "$(stat -c %d /)"
test "$(stat -c %a "$root")" = 700
for p in "$root"/{work,cache/xgw,tmp/xgw,input-cache} "$HOME/.cache/xgw" "$HOME/zcod"/{work,tmp,work-input-cache}; do
    test -d "$p"
    test "$(stat -Lc %d "$p")" = "$device"
done
test "$HOME/.cache/xgw" -ef "$root/cache/xgw"
test "$HOME/zcod/work" -ef "$root/work"
test "$HOME/zcod/tmp" -ef "$root/tmp/xgw"
test "$HOME/zcod/work-input-cache" -ef "$root/input-cache"
export TMPDIR="$root/tmp/xgw" TMP="$root/tmp/xgw" TEMP="$root/tmp/xgw"
work=$(mktemp -d "$root/work/thinkcentre-data.XXXXXXXX")
test "$(stat -c %d "$work")" = "$device"
input="$work/input"
mkdir -m 700 "$input"
code=476af1e2b927544ec6ec71856aecf67a229aa23f
ref=refs/heads/codex/thinkcentre-data-storage-20270102
parent=4ebbdae97d16b3d9e2f821bc0bce4b20deb42f3f
card=docs/handoff/P1-THINKCENTRE-DATA-STORAGE-2027-01-02.md
bundle=docs/handoff/artifacts/xgw-p1-thinkcentre-data-storage.bundle
git -c http.version=HTTP/1.1 fetch --no-tags --no-auto-maintenance origin "$ref" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$TASK_SHA" "$docs"
test "$(git rev-parse "$TASK_SHA^")" = 83c0bc3cc2afc5e129504a0e5b443962b75b297b
test "$(git rev-parse "$TASK_SHA^^")" = a86f93ecea36d9cdd88f8530f1ba634f384365a6
test "$(git rev-parse "$TASK_SHA^^^")" = 4e2b51032e36ddf4eb1c075b4026f7640bd3c90b
test "$(git rev-parse "$TASK_SHA^^^^")" = 590a48395bae7b56d7e6230b606977ff931cef3c
git show "$docs:docs/handoff/NEXT_STEP.md" >"$work/current"
head -n 8 "$work/current" | grep -Fq 'p1-thinkcentre-data-storage-2027-01-02-476af1e2'
grep -Fq "$TASK_SHA" "$work/current"
grep -Fq "$TASK_SHA256" "$work/current"
git show "$TASK_SHA:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$TASK_SHA:$bundle" >"$work/code.bundle"
printf '%s  %s\n' 5d4975707b108cb3a5803b6028043112e553196b67ac18b2a4c05931bc4be57f "$work/code.bundle" | sha256sum --strict -c -
git bundle verify "$work/code.bundle"
test "$(git bundle list-heads "$work/code.bundle")" = "$code $ref"
git fetch --no-auto-maintenance --no-tags "$work/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/codex/a31-singbox-go-scope-20270102 refs/heads/docs/thinkcentre-updates >"$work/refs"
printf '%s\t%s\n' "$code" "$ref" "$parent" refs/heads/codex/a31-singbox-go-scope-20270102 \
    "$docs" refs/heads/docs/thinkcentre-updates >"$work/expected"
while read -r line; do grep -Fx "$line" "$work/refs"; done <"$work/expected"
git diff --name-only "$parent" "$code" >"$input/files"
git diff --exit-code "$parent" "$code" -- src android vpn_ui third_party packaging
git show "$code:AGENTS.md" >"$input/AGENTS.md"
git show "$code:docs/helpers/thinkcentre_data.sh" >"$input/thinkcentre_data.sh"
cat >"$input/SHA256SUMS" <<'INPUT'
7ed2ee5dc92a1313775385c96d80f0b863e808fed9a68fc38af03a32688a792c  AGENTS.md
dd33dde1fa2577be1be5c0dc09b3c50a9a45986d22a70bdac1631b5f92668cd1  thinkcentre_data.sh
966b7828072e1f8d3efd22f4e2ccb03c59505620e1d8bca1c6e3d36f1c9b6eeb  files
INPUT
(cd "$input" && sha256sum --strict -c SHA256SUMS)
cmp -- "$HOME/.local/bin/xgw-project" "$input/thinkcentre_data.sh"
printf '%s\n' PIN=PASS HOST_LAYOUT=PASS
```

Сохраните SHA-256 входной ведомости до копирования и сравните с SHA-256 внутри VM сразу после переноса. При несовпадении остановитесь до исполнения. Фаза HOST_LAYOUT относится к устройствам и хешам. Для файлов VM, QEMU, временной подготовки и результатов на хосте используйте физический каталог в `$work`. Не меняйте и не перемещайте существующие образы. В VM смонтируйте входы только для чтения, результаты на отдельный носитель. Зафиксируйте SHA-256 подготовленного образа до и после. Сеть выключена с подготовки. При недоступной VM укажите BLOCKED и результат PIN/HOST_LAYOUT. Не переносите в гостя настройки хоста и служебные файлы шлюза.

## B. Автономная проверка в госте

Только Flash, обычный пользователь, готовая Ubuntu 24.04 x86_64 в одноразовой VM, сеть выключена. Используйте отдельную от корня файловую систему для положительного сценария. Для VM допустим существующий tmpfs /dev/shm с локальной заменой только чтения UUID через findmnt. Воспроизведите реальную проверку идентификатора устройства, прав и доступности. Каталог /dev/shm внутри гостя связан с временной памятью VM. Запрещены изменения mount и запись в системные каталоги приложений. Файлы сценария и скрипт запускаются через bash. Подмена findmnt действует только в госте.

```bash
set -euo pipefail
umask 077
test "$EUID" != 0
test "$(ls /sys/class/net)" = lo
systemd-detect-virt --vm --quiet
input=$(realpath -e "${XGW_INPUT_DIR:?}")
result=$(realpath -e "${XGW_RESULT_DIR:?}")
test "$(findmnt -no OPTIONS -T "$input" | tr , '\n' | grep -Fx ro)" = ro
test "$(findmnt -no SOURCE -T "$input")" != "$(findmnt -no SOURCE -T "$result")"
test "$(stat -c %d /dev/shm)" != "$(stat -c %d /)"
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1
(cd "$input" && sha256sum --strict -c SHA256SUMS)
pin=$(mktemp -d /var/tmp/xgw-data-guest.XXXXXXXX)
mkdir -m 700 "$pin"/{home,bin,settings,results,runtime,isolated} "$pin/settings/xgw"
export HOME="$pin/home" XDG_CONFIG_HOME="$pin/settings"
data=$(mktemp -d '/dev/shm/xgw Data.XXXXXXXX')
cfg="$XDG_CONFIG_HOME/xgw/project-volume"
handler="$input/thinkcentre_data.sh"
cat >"$pin/bin/findmnt" <<'SH'
#!/bin/sh
[ "$#" = 5 ] && [ "$1" = -rn ] && [ "$2" = -o ] && [ "$3" = UUID ] && [ "$4" = -T ] || exit 5
printf '%s\n' 'AAAA1111'
SH
chmod 700 "$pin/bin/findmnt"
export PATH="$pin/bin:/usr/bin:/bin"
unset BASH_ENV ENV PYTHONHOME PYTHONPATH
export XGW_ROOT="$pin/isolated" XDG_RUNTIME_DIR="$pin/runtime"
unset PYTEST_ADDOPTS
printf '%s\n' AAAA1111 "$data" >"$cfg"
bash -n "$handler"
bash "$handler" --paths >"$pin/paths"
grep -Fxq "TMPDIR=$data/tmp/xgw" "$pin/paths"
grep -Fxq "XDG_CACHE_HOME=$data/cache" "$pin/paths"
test "$(bash "$handler" --new-work 'case-001')" = "$data/work/case-001"
test "$(stat -c %a "$data/work/case-001")" = 700
bash "$handler" /usr/bin/python3 -B - "$data" <<'PY'
import os, shlex, sys, tempfile
from pathlib import Path
root = Path(sys.argv[1])
for k in ("TMPDIR","TEMP","TMP","XDG_CACHE_HOME","XGW_WORK_ROOT","XGW_INPUT_CACHE",
          "XGW_VM_ARCHIVE","XGW_LOGS_DIR","PYTHONPYCACHEPREFIX","PIP_CACHE_DIR",
          "UV_CACHE_DIR","RUFF_CACHE_DIR","MYPY_CACHE_DIR","GOCACHE","GOMODCACHE","npm_config_cache"):
    p = Path(os.environ[k])
    assert p.resolve().is_relative_to(root) and p != root, k
assert shlex.split(os.environ["PYTEST_ADDOPTS"]) == ["-o","cache_dir="+str(root/"cache/xgw/project/pytest")]
assert Path(tempfile.gettempdir()) == root/"tmp/xgw"
assert os.environ['XGW_ROOT'] == str(Path.home().parent/'isolated')
assert os.environ['XDG_RUNTIME_DIR'] == str(Path.home().parent/'runtime')
with tempfile.NamedTemporaryFile() as f:
    assert os.fstat(f.fileno()).st_dev == root.stat().st_dev != Path("/").stat().st_dev
    assert Path(f.name).parent == root/"tmp/xgw"
print("ENV=PASS")
PY
reject() {
    local rc=0
    bash "$handler" "$@" >"$pin/msg" 2>"$pin/error" || rc=$?
    [[ $rc == 78 && ! -s "$pin/msg" && -s "$pin/error" ]]
}
reject --new-work case-001
reject --new-work ..
reject --new-work a/b
reject --new-work
rm -- "$cfg"
reject /usr/bin/echo STARTED
printf '%s\n' AAAA1111 relative >"$cfg"
reject /usr/bin/echo STARTED
printf '%s\n' BBBB2222 "$data" >"$cfg"
reject /usr/bin/echo STARTED
printf '%s\n' AAAA1111 "$pin/home" >"$cfg"
test "$(stat -c %d "$pin/home")" = "$(stat -c %d /)"
reject /usr/bin/echo STARTED
test ! -e "$pin/home/cache"
printf '%s\n' AAAA1111 "$data" >"$cfg"
chmod 755 "$data"
reject /usr/bin/echo STARTED
chmod 700 "$data"
mv -- "$data/tmp" "$data/held"
ln -s -- "$pin/home" "$data/tmp"
reject /usr/bin/echo STARTED
test ! -e "$pin/home/xgw"
unlink "$data/tmp"
mv -- "$data/held" "$data/tmp"
bash "$handler" /usr/bin/true
printf '%s\n' 'SYNC=PASS' 'PATHS=PASS' 'ENV=PASS' 'WORK=PASS' 'REFUSALS=10/10' 'RECOVERY=PASS' >"$pin/results/status"
(cd "$pin/results" && sha256sum status >SHA256SUMS && sha256sum --strict -c SHA256SUMS)
mkdir -m 700 "$result/data-storage"
cp "$pin/results/status" "$pin/results/SHA256SUMS" "$result/data-storage/"
```

Нужны PIN, HOST_LAYOUT, SYNC, PATHS, ENV, WORK, REFUSALS 10/10, RECOVERY, SHUTDOWN. Укажите коды, число отказов, фактическое устройство временного файла в виде SAME_AS_DATA и DIFFERENT_FROM_ROOT, отсутствие запуска дочерней команды при отказе. По исходникам проверьте, что команда и её параметры передаются без изменений, `XGW_ROOT` и `XDG_RUNTIME_DIR` остаются прежними, изменены только два пути в репозитории и состав поставки совпадает с родителем. Остановите гостя штатно, сверьте хеш диска и результаты при возврате. Сборка, CI, доступ к шлюзу, перезапуск, установка, изменение подписок, перемещение старых файлов и Android исключены. Для FAIL нужна первая обезличенная причина отказа и самостоятельные итоги. При потере целостности остановитесь. При BLOCKED запишите остаток и выполните независимые фазы.

**Один отчёт.** Опубликуйте `docs/reports/p1-thinkcentre-data-storage-2027-01-02-476af1e2.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates без force. JSON должен содержать job_id, task_sha, task_sha256, docs_head, candidate_sha, parent, bundle_ref, bundle_sha256, files, inputs, input_manifest_sha256, helper_sha256, host_layout, steps, checks, result, shutdown, artifact_hashes. Приведите SHA-256 трёх входов, status, обеих ведомостей и журналов в обеих частях. Сохраните сведения об образе до и после. Не публикуйте UUID, локальные пути, список каталогов, подписи, серийные номера, логи инструментов или пользовательские файлы. Укажите HOST_SUDO=SKIPPED, APPLY=SKIPPED, CI=NOT_RUN, LIVE_GATEWAY=NOT_RUN, PHONE=NOT_RUN и update_started=false. По окончании снимите только собственные временные каталоги после проверки путей и переноса отчёта. Рабочие данные и копии пользователя сохраняются.
