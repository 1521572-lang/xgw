# P1 · Отложенное dns.hosts на границе окна перезапуска Xray

**Flash · задание `p1-a31-deferred-hosts-window-2027-01-02-d5bf2906` · 2 января 2027 года.** Проверить A31-P1.1. В родительском коде проверка времени предшествует валидации конфига и ожиданию блокировки. Если окно закроется за это время, Xray может перезапуститься уже за пределами окна. Новая проверка выполняется под блокировкой непосредственно перед перезапуском. Воспроизведите три случая на родителе с тестом кандидата и проверьте исправление в отдельном дереве. [Предыдущая приёмка](https://github.com/1521572-lang/xgw/blob/27a009df8d340a3974ae68baf11c1ee141a4fc5f/docs/reports/p1-a31-subscription-window-2027-01-02-461de23f.md).

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в одноразовую VM и обратно, управление VM. Используйте Ubuntu 24.04 amd64 Qt, обычную учётную запись, `-nic none` с подготовки, отдельные HOME, TMPDIR, XDG_RUNTIME_DIR, XGW_ROOT. Только синтетические данные, подмены служб и локальные тесты. Исключите sudo, установку пакетов, доступ к рабочему шлюзу, его настройкам и устройствам, сетевые испытания, запуск настоящих служб, сборки, CI и слияние. Остановитесь при нарушении целостности или изоляции. При недоступном входе отметьте зависимую фазу BLOCKED и завершите независимые проверки. Сохраните первый отказ и опубликуйте один отчёт.

| Привязка | Значение |
|---|---|
| Кандидат | `d5bf2906cf01cdb519f75007cd86995753f76988` |
| Родитель | `461de23fae1d13eeed2f3d6b6ce8a81a2aa6a852` |
| Ветка | `refs/heads/codex/a31-deferred-hosts-window-20270102` |
| SHA-256 бандла | `c31aec5191a576496aa521451bfbd55dce6931a68d4c1b25e84e981eb302b7ad` |
| Предыдущее ТЗ · SHA-256 | `e126937eb70016dea658fe450e453abeddb3e49c` / `d069d80a7f9f7a997cf3f88fcaa4b7dc029f2ef4b42464e86c137bab1b2047c7` |
| Отчёт · SHA-256 MD / JSON | `27a009df8d340a3974ae68baf11c1ee141a4fc5f` / `ce8c631f363000ddb09f08ed6cec3e4350a95c53351ea435bdd2773d4e833178` / `76b64baf7dcdb41c05eaa1fa5b16ad2b062b29f7f7155ad693d0f4bcc65eafd5` |
| Источники · 27 строк | `f8fe115eb6cec4d8afb4fb5514c18be51baf4d18e3d9bf009eecbdfdabc9c5bc` |
| Входы · 4 строки | `8b409846ec8b3ab81564d273be8705ea05b3ae501719603426b8c37481e6ce52` |
| Состав поставки · 710 исходных файлов | `143026fc0bc4c39664a9cb89a20aa21105d412f4cc972e4cf98bb3a3e64f37cd` |
| ancestry.txt | `acc8b685d3a4c6751d4252373cbb28b90ea7010aaab1428f6751af0e60f0d9f1` |
| Окружение Qt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |

## A. Привязка в Git

Задайте TASK_SHA и TASK_SHA256 из NEXT_STEP и запишите UTC начала. Используйте полную копию Git и одну сессию Bash. В новом коммите два пути от родителя. От подписок R6 меняются 192 пути. Проверяйте число строк через `wc -l`. После сверки передайте только содержимое input в гостя на носителе только для чтения. Оставьте бандлы и журнал Git на хосте. Для результатов используйте отдельный носитель.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${TASK_SHA:?} =~ ^[a-f0-9]{40}$ && ${TASK_SHA256:?} =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=d5bf2906cf01cdb519f75007cd86995753f76988
parent=461de23fae1d13eeed2f3d6b6ce8a81a2aa6a852
merge=07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26
orig=6cd6d8fac0125ae696a16a660d57695b785c3c57
subscription=58b3281389036fa42a25a8b5f7aa589df1578e8a
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
base=8bc9b21a6b4089cb8712f4e84e3675d34babbe4c
ref=refs/heads/codex/a31-deferred-hosts-window-20270102
subref=refs/heads/codex/subscription-visibility-no-links-20261231
previous=27a009df8d340a3974ae68baf11c1ee141a4fc5f
prior_task=e126937eb70016dea658fe450e453abeddb3e49c
card=docs/handoff/P1-A31-DEFERRED-HOSTS-WINDOW-THINKCENTRE-2027-01-02.md
bundle=docs/handoff/artifacts/xgw-p1-a31-deferred-hosts-window.bundle
pin=$(mktemp -d /var/tmp/xgw-a31-hosts.XXXXXXXX)
input="$pin/input"
mkdir -m 700 "$input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$merge" "$orig" \
    "$subscription" "$source_r2" "$target" "$base" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-a31-deferred-hosts-window-2027-01-02-d5bf2906' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
git show "$task:$bundle" | sha256sum | grep -Fx 'c31aec5191a576496aa521451bfbd55dce6931a68d4c1b25e84e981eb302b7ad  -'
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
test "$(git rev-parse "$task^")" = "$previous"
test "$(git rev-parse "$previous^")" = "a9c0d89567fe55956aa0503824ec5a71507dffcd"
test "$(git rev-parse "$previous^^")" = "$prior_task"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$parent^")" = "56da379129dd8dde4d06e4d45dde92e804486a1e"
test "$(git rev-parse "$parent^^")" = "657fc1d52e8decbe7e95b926881d4511ddb39444"
test "$(git rev-parse "$parent^^^")" = "$merge"
test "$(git rev-parse "$merge^")" = "$orig"
test "$(git rev-parse "$merge^2")" = "$subscription"
test "$(git merge-base "$orig" "$subscription")" = "$target"
test "$(git rev-parse "$base^")" = "$target"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" "$subref" \
    refs/heads/main refs/heads/integration/proton-ui-20261211 refs/heads/docs/thinkcentre-updates >"$pin/refs"
printf '%s\t%s\n' "$code" "$ref" "$subscription" "$subref" "$base" refs/heads/main \
    "$target" refs/heads/integration/proton-ui-20261211 "$docs" refs/heads/docs/thinkcentre-updates >"$pin/expected"
LC_ALL=C sort "$pin/refs" >"$pin/remote.sorted"
LC_ALL=C sort "$pin/expected" | cmp - "$pin/remote.sorted"
for row in "parent $parent 1" "merge $merge 4" "orig $orig 145" "base $base 156" \
    "target $target 157" "subscription $subscription 17" "source_r2 $source_r2 97"; do
    read -r label tip count <<<"$row"
    actual=$(git rev-list --left-right --count "$tip...$code")
    test "$actual" = "$(printf '0\t%s' "$count")"
    printf '%s %s %s\n' "$label" "$tip" "$actual"
done | tee "$pin/ancestry.txt"
printf '%s  %s\n' acc8b685d3a4c6751d4252373cbb28b90ea7010aaab1428f6751af0e60f0d9f1 "$pin/ancestry.txt" | sha256sum --strict -c -
test "$(git rev-list --left-right --count "$source_r2...$subscription")" = "$(printf '0\t80')"
git show "$code:docs/helpers/release_handoff_bundle.py" >"$pin/export.py"
printf '%s  %s\n' 644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613 "$pin/export.py" | sha256sum --strict -c -
/usr/bin/python3 -I -B "$pin/export.py" --task "$task" --card "$card" --card-sha256 "$TASK_SHA256" \
    --bundle "$bundle" --bundle-sha256 c31aec5191a576496aa521451bfbd55dce6931a68d4c1b25e84e981eb302b7ad \
    --candidate "$code" --ref "$ref" --output "$pin/code.bundle" | tee "$pin/handoff.log"
git show "$prior_task:docs/handoff/artifacts/xgw-p1-a31-subscription-window.bundle" >"$pin/parent.bundle"
git bundle verify "$pin/parent.bundle"
test "$(git bundle list-heads "$pin/parent.bundle")" = "$parent refs/heads/codex/a31-subscription-window-20270102"
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
git diff --name-only "$parent" "$code" >"$input/files"
test "$(wc -l <"$input/files")" -eq 2
git diff --name-only "$subscription" "$code" >"$input/subscription-files"
test "$(wc -l <"$input/subscription-files")" -eq 192
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" -- "${ship[@]}" | grep -Fx src/xgw/apply/applier.py
test "$(git diff --name-only "$parent" "$code" -- "${ship[@]}")" = src/xgw/apply/applier.py
git -c tar.umask=0002 archive --format=tar -o "$input/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$input/parent.tar" "$parent"
cat >"$input/sources.sha256" <<'SOURCES'
886675a234835a7020f66916ff23f122a83a0c65e2e5c10a51f024ded88549fe  candidate/docs/helpers/acceptance_test_gate.py
4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  candidate/docs/helpers/noble_qt_environment.sh
644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613  candidate/docs/helpers/release_handoff_bundle.py
ae8c11948f48e669772b24c9411318cacfaea36d401b90a8a39013466076c1e0  candidate/src/xgw/apply/applier.py
1e945e6d88574c0a3e58f3cf5302c2619c6e891c0783b8ff9fa1ff7ae538ea65  candidate/src/xgw/apply/singbox_generation.py
5ec771fbe56b574f19deda2c03bac4f207247ea762605620e691108b48516c0b  candidate/src/xgw/daemon.py
fe860ea859c7c9ed29ba605fb3fa914e7ee383455690ba22e575c2b7a6589ba2  candidate/src/xgw/generator/diff.py
2555f1a8a5f16ff42c2a4197c8f71b13a3e8c7f572f66907abc002b281d2cb95  candidate/src/xgw/paths.py
47957a6803b65795e0b0c1ca65844b51a6b369b1a696e5fdf828e01c55100eb6  candidate/src/xgw/watch/status.py
47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  candidate/tests/conftest.py
a0ca603bb3b82164af29ebcc76dce533088209b5d776f1166a3de86622489104  candidate/tests/fakenet.py
f9cc62ce4ca5f07241ab93213b9575949c60d6b4b6ccd66fcfce842a6f4722f0  candidate/tests/fixtures/golden/full_config.json
57d5fd064c99696ea11281a973c26b5ef11adb9b3b1bcb8d3a2dcf53576b84b1  candidate/tests/links.py
9e0590e97c4bbf9db241565596c7367341127257221ffcbca0b6018c0d8e6324  candidate/tests/test_applier.py
1c2ef1e17e1ad5ae8802dcbc3b4f9292d538ffa039d44128bff19d95eaeb4355  candidate/tests/test_daemon.py
dd1b2458b604d2e0927c8360ab46ded32d92cc4390c77cc9e6c967103816012e  candidate/tests/test_daemon_main.py
e7e99e30dad400d1988135454438da810d2994bd28d7b85f03cd845939314108  candidate/tests/test_diff.py
74562dfa10d2a41ba23134e448a100406d26f19086a64126d05d29d0fda327fe  candidate/tests/test_engine.py
5655f157e71e5a0337f447952dd15aeb6e7f8ecbc2c7142a343abc3057aa8d5f  candidate/tests/test_generator.py
a559c446a93d76f570d655ac0c9aacd1864061fb2c01f5ca8ae83a02decdf800  candidate/tests/test_nfqws2.py
51930291ff0fc438315329b22d657aa3ef1284fd7f6acee29eddeabb52dfdc68  candidate/tests/test_singbox_generations.py
e4fa31c94202e5dbd759e549324a3fd8dbddc19a9ea830ad8f1dda5939ea5b35  parent/src/xgw/apply/applier.py
ba0c990d159ae0fc4aabf06e1b6eb87bb9933eee16aa567835409a3ea821926c  parent/tests/test_applier.py
ce8c631f363000ddb09f08ed6cec3e4350a95c53351ea435bdd2773d4e833178  evidence/p1-a31-subscription-window-2027-01-02-461de23f.md
76b64baf7dcdb41c05eaa1fa5b16ad2b062b29f7f7155ad693d0f4bcc65eafd5  evidence/p1-a31-subscription-window-2027-01-02-461de23f.json
d069d80a7f9f7a997cf3f88fcaa4b7dc029f2ef4b42464e86c137bab1b2047c7  evidence/P1-A31-SUBSCRIPTION-WINDOW-THINKCENTRE-2027-01-02.md
e4af81769ac4d2a168534029fbc5a0ccdbbec09d3a9fd2f81f363d52cbb407d7  evidence/xgw-p1-a31-subscription-window.bundle
SOURCES
printf '%s  %s\n' f8fe115eb6cec4d8afb4fb5514c18be51baf4d18e3d9bf009eecbdfdabc9c5bc "$input/sources.sha256" | sha256sum --strict -c -
while read -r digest path; do
    case "$path" in
        candidate/*) item="$code:${path#candidate/}" ;;
        parent/*) item="$parent:${path#parent/}" ;;
        evidence/p1-a31-subscription-window-2027-01-02-461de23f.*) item="$previous:docs/reports/${path#evidence/}" ;;
        evidence/P1-A31-SUBSCRIPTION-WINDOW-THINKCENTRE-2027-01-02.md) item="$prior_task:docs/handoff/P1-A31-SUBSCRIPTION-WINDOW-THINKCENTRE-2027-01-02.md" ;;
        evidence/xgw-p1-a31-subscription-window.bundle) item="$prior_task:docs/handoff/artifacts/xgw-p1-a31-subscription-window.bundle" ;;
        *) exit 2 ;;
    esac
    git show "$item" | sha256sum | grep -Fx "$digest  -" > /dev/null
done <"$input/sources.sha256"
test "$(wc -l <"$input/sources.sha256")" -eq 27
cat >"$input/inputs.sha256" <<'INPUTS'
f9178e1d76d0155338e0a411f4b9cb4f9819e556eb995043104d2e6f559ee33f  candidate.tar
3026d5758582a9f122ac8be66397d47f922d1c9b78c987326d604e2808250ce3  parent.tar
6c0304994c8e7f4ecafd0567880f7a4f7e1767539ed531b46965f202629da583  files
f8f7f652e10fa8a2573d94d64df24bc3761a95f48c1f5cbb2c9ddf5a2a2f4a55  subscription-files
INPUTS
printf '%s  %s\n' 8b409846ec8b3ab81564d273be8705ea05b3ae501719603426b8c37481e6ce52 "$input/inputs.sha256" | sha256sum --strict -c -
(cd "$input" && sha256sum --strict -c inputs.sha256)
test "$(find "$input" -maxdepth 1 -type f | wc -l)" -eq 6
printf '%s\n' PIN=PASS SOURCES=PASS INPUTS=PASS
~~~

## B. Входы и окружение в VM

Передайте шесть файлов из input. Задайте XGW_INPUT_DIR и XGW_RESULT_DIR абсолютными путями внутри VM. Оставьте исходный архив родителя отдельно. Для REPRO используйте его вторую распаковку и замените в ней только тест. Для каждого запуска используйте отдельное временное дерево. Лимит VM 2 часа.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo && "$(uname -m)" = x86_64 ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw && ! -e /etc/xgw && ! -e /var/lib/xgw ]]
pin=$(mktemp -d /var/tmp/xgw-a31-hosts.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-a31-deferred-hosts-window-2027-01-02-d5bf2906"
mkdir -m 700 "$out" "$pin"/{candidate,parent,repro}
input="$XGW_INPUT_DIR"
printf '%s  %s\n' 8b409846ec8b3ab81564d273be8705ea05b3ae501719603426b8c37481e6ce52 "$input/inputs.sha256" | sha256sum --strict -c -
printf '%s  %s\n' f8fe115eb6cec4d8afb4fb5514c18be51baf4d18e3d9bf009eecbdfdabc9c5bc "$input/sources.sha256" | sha256sum --strict -c -
(cd "$input" && sha256sum --strict -c inputs.sha256)
tar -xf "$input/candidate.tar" -C "$pin/candidate"
tar -xf "$input/parent.tar" -C "$pin/parent"
tar -xf "$input/parent.tar" -C "$pin/repro"
(cd "$pin" && awk '$2 ~ /^(parent|candidate)\// {print}' "$input/sources.sha256" | sha256sum --strict -c -)
cp -- "$pin/candidate/tests/test_applier.py" "$pin/repro/tests/test_applier.py"
cmp "$pin/repro/tests/test_applier.py" "$pin/candidate/tests/test_applier.py"
cmp "$pin/repro/src/xgw/apply/applier.py" "$pin/parent/src/xgw/apply/applier.py"
cd "$pin/candidate"
test_py="$HOME/dns-env/bin/python"
[[ "$test_py" = /* && -x "$test_py" ]]
bash docs/helpers/noble_qt_environment.sh "$test_py" >"$pin/environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$pin/environment.txt" | sha256sum --strict -c -
"$test_py" -I -B - >"$pin/payload.sha256" <<'PY'
import hashlib
import json
from pathlib import Path

core = Path("packaging/release-files.txt").read_text().splitlines()
gui = Path("src/xgw/gui/proton-files.txt").read_text().splitlines()
upstream = json.loads(Path("third_party/zapret2/UPSTREAM.json").read_text())["files"]
assert (len(core), len(gui), len(upstream)) == (209, 431, 70)
paths = core + ["vpn_ui/" + p for p in gui] + ["third_party/zapret2/" + p for p in upstream]
assert len(paths) == len(set(paths)) == 710
for path in sorted(paths):
    file = Path(path)
    assert file.is_file() and file.resolve() == Path.cwd() / file
    print(hashlib.sha256(file.read_bytes()).hexdigest(), path, sep="  ")
PY
printf '%s  %s\n' 143026fc0bc4c39664a9cb89a20aa21105d412f4cc972e4cf98bb3a3e64f37cd "$pin/payload.sha256" | sha256sum --strict -c -
sha256sum --strict -c "$pin/payload.sha256" >"$pin/source-check.log"
printf '%s\n' ENVIRONMENT=PASS PAYLOAD=PASS
~~~

## C. Воспроизведение и регрессия

В REPRO ожидаются три отказа только на сравнении режима `restart` с `unchanged`. В FOCUS эти же три случая должны пройти. Начало проверки попадает в окно. После валидации либо после захвата блокировки время выходит за границу. Один сценарий пересекает полночь. При следующем открытии окна требуется ровно один перезапуск, очистка метки и сохранение последнего рабочего конфига. Проверьте прежние правила для временных обработчиков `nfqws2-*`, ожидания обновления ядра, срочного перезапуска, отложенных изменений и отказа при смене конфига во время проверки.

~~~bash
run_suite() {
    local phase=$1 tree=$2 limit=$3 rc=0
    shift 3
    mkdir -m 700 "$pin/$phase" "$pin/$phase"/{home,tmp,xdg,root}
    (
        cd "$pin/$tree"
        env -i HOME="$pin/$phase/home" TMPDIR="$pin/$phase/tmp" XDG_RUNTIME_DIR="$pin/$phase/xdg" \
            XGW_ROOT="$pin/$phase/root" PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=.:src:tests \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 10s "$limit" "$test_py" -B -P -m pytest \
            -o addopts= -p no:cacheprovider -ra --tb=short --junitxml="$pin/$phase.xml" "$@"
    ) >"$pin/$phase.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc" | tee -a "$pin/steps.log"
}
target_test=tests/test_applier.py::test_deferred_hosts_rechecks_window_before_restart
run_suite REPRO repro 3m "$target_test"
run_suite FOCUS candidate 3m "$target_test"
run_suite REGRESSION candidate 25m tests/test_applier.py tests/test_diff.py tests/test_daemon.py \
    tests/test_daemon_main.py tests/test_engine.py tests/test_generator.py tests/test_singbox_generations.py

check_rc=0
PYTHONPATH=. "$test_py" -B -P - "$pin" <<'PY' >"$pin/summary.log" 2>&1 || check_rc=$?
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from docs.helpers.acceptance_test_gate import read

pin = Path(sys.argv[1])
steps = (pin / "steps.log").read_text().splitlines()
assert steps == ["REPRO RC=1", "FOCUS RC=0", "REGRESSION RC=0"]
repro = read(pin / "REPRO.xml", pin / "repro")
focus = read(pin / "FOCUS.xml", pin / "candidate")
full = read(pin / "REGRESSION.xml", pin / "candidate")
assert len(repro) == len(focus) == 3 and repro.keys() == focus.keys()
assert all("::test_deferred_hosts_rechecks_window_before_restart[" in name for name in repro)
assert all(row["outcome"] == "failure" for row in repro.values())
failures = ET.parse(pin / "REPRO.xml").findall(".//testcase/failure")
assert len(failures) == 3
for failure in failures:
    message = failure.get("message", "") + (failure.text or "")
    assert "restart" in message and "unchanged" in message
assert all(row["outcome"] == "passed" for row in focus.values())
assert focus.keys() <= full.keys()
assert all(row["outcome"] == "passed" for row in full.values())
groups = Counter(name.split("::")[0].split(".")[-1] for name in full)
assert groups["test_diff"] == 13 and groups["test_applier"] == 43
assert set(groups) == {"test_diff", "test_applier", "test_daemon", "test_daemon_main",
                       "test_engine", "test_generator", "test_singbox_generations"}
for required in (
    "test_shared_dialers_are_added_before_clients_and_removed_last",
    "test_nfqws2_dialer_is_applied_and_removed_via_api",
    "test_deferred_hosts_use_latest_config_once_at_restart_window",
    "test_deferred_hosts_never_overwrite_another_apply",
    "test_deferred_dns_waits_for_window_and_core_update",
    "test_pending_restart_is_urgent_when_all_dead",
    "test_same_config_recovery_preserves_last_good_when_restart_fails",
):
    assert sum(name.endswith("::" + required) for name in full) == 1
print("REPRO=PASS EXPECTED_FAILURES=3 FOCUS=PASS CASES=3")
print("REGRESSION=PASS CASES=" + str(len(full)), sorted(groups.items()))
PY
printf 'SUMMARY RC=%s\n' "$check_rc" | tee -a "$pin/steps.log"
~~~

## D. Результаты и выключение

Сохраните доступные результаты даже при отказе. Сверьте входы после прогона, выключите VM и проверьте хеши на хосте. Сохраните логи и XML в закрытом каталоге. В отчёт включите только обезличенные данные.

~~~bash
[[ "$(ls /sys/class/net)" = lo ]]
(cd "$input" && sha256sum --strict -c inputs.sha256)
(cd "$pin" && awk '$2 ~ /^(parent|candidate)\// {print}' "$input/sources.sha256" | sha256sum --strict -c -)
for name in environment.txt steps.log summary.log payload.sha256 source-check.log \
    REPRO.xml REPRO.log FOCUS.xml FOCUS.log REGRESSION.xml REGRESSION.log; do
    if [[ -f "$pin/$name" ]]; then install -m 0400 "$pin/$name" "$out/$name"; fi
done
for name in files subscription-files sources.sha256 inputs.sha256; do
    install -m 0400 "$input/$name" "$out/$name"
done
(cd "$out" && LC_ALL=C sha256sum -- * > SHA256SUMS && sha256sum --strict -c SHA256SUMS)
(cd "$out" && sha256sum SHA256SUMS > SHA256SUMS.sha256 && sha256sum --strict -c SHA256SUMS.sha256)
~~~

**Критерии.** Для PASS нужны все пять.

1. Привязка Git, бандл, 27 источников, 4 входа, окружение и 710 файлов поставки совпали. Единственное изменение в поставке относительно родителя — `src/xgw/apply/applier.py`.
2. REPRO дал три ожидаемых отказа на родительском коде с тестом кандидата. Укажите точное условие каждого отказа.
3. FOCUS 3/3. За пределами окна нет перезапуска, метка и last-good сохранены, dirty отсутствует. В следующем окне один перезапуск очищает метку, сохраняет конфиг и не повторяется.
4. REGRESSION прошёл без пропусков и отказов, в том числе 43 случая Applier и 13 Diff. SUMMARY подтвердил все ключи.
5. Результаты перенесены и проверены. SHUTDOWN=PASS, образ не изменился, сеть отключена.

**Один отчёт.** Опубликуйте `docs/reports/p1-a31-deferred-hosts-window-2027-01-02-d5bf2906.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, docs_head, candidate_sha, parent, merge, orig, subscription, source_r2, target, base, bundle_ref, bundle_sha256, previous_report и previous_task со всеми SHA-256, ancestry, changed_files и subscription_files. Приведите хеши и размеры входов, списки путей, хеши sources.sha256, inputs.sha256, payload.sha256, окружения, каждого выхода, содержимое SHA256SUMS с точными именами и SHA-256 обоих файлов контрольных сумм. Укажите версии, UTC, коды возврата, длительность, первый отказ, число случаев по модулям, отказы и пропуски. В JSON используйте поля status, outcomes, phases, criteria, inputs, artifact_hashes, repro, focus, regression, summary, shutdown. Для ancestry укажите content и sha256. Для inputs запишите files, sources_sha256, sources_lines, inputs_sha256, inputs_lines и payload_sha256.

Укажите `CI=NOT_RUN`, `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `LIVE_SYSTEMD=NOT_RUN`, `LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`. Рабочий шлюз остаётся на R2.
