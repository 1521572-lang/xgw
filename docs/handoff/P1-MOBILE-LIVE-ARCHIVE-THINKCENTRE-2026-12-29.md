# ThinkCentre · P1 · Архив R3 и проверка счётчиков на установленном коде в VM

**Flash · задание `p1-mobile-live-archive-2026-12-29-e5eff151` · 29 декабря 2026 года.**

[Результат 9290d891](https://github.com/1521572-lang/xgw/blob/4bb197f5b2227e7b4c3d1167cdc37a521429edb5/docs/reports/p1-mobile-live-counts-2026-12-29-9290d891.md) подтвердил два исправленных случая и 185/185 проверок. В живом снимке R2 обнаружены 5/243 в сводке при 3/58 в списках. В кандидате e5eff151 добавлена проверка с этим числом маршрутов через авторизованный GET /api/state, вывод CLI и LAN-страницу. Все данные фикстуры синтетические. Повторите проверку на двух временных установках и подготовьте архив R3 для отдельной приёмки.

**Границы.** На ThinkCentre разрешены Git, сверка входов, передача файлов и управление одноразовыми VM. Все запуски кода, сборки и тесты только в изолированных гостях Ubuntu 24.04 amd64 с одним интерфейсом lo. Используйте подготовленное окружение, не загружайте зависимости. Временная установка только в приватный префикс гостя через штатный помощник stage. Без доступа к рабочему шлюзу, его конфигурации, подпискам, журналам и БД. Без проверок живой сети, слияния, публикации релиза и установки на шлюз. Разовое разрешение R2 использовано.

| Привязка | Значение |
|---|---|
| Кандидат | `e5eff1514539483285310849b5f8f01f40e1cbde` |
| Родитель и основа | `9290d8911fec2ec980c533c20ce78b14cbc8f17f` |
| Ref | `refs/heads/codex/mobile-live-archive-20261229` |
| SHA-256 бандла | `c926dca11e9cc74f561f60668dd21ba5265cc15015f4392142cad8926e39e46d` |
| candidate.tar | `f413da0dfcb17426ed41dcca1a9427d5ee7f1c40e0ac5c279e476fbf4a977ff7` |
| parent.tar | `8173e5c743b24ac7e07da4700534765b939352ff0d73ce443b143850b8d9ae48` |
| Архив R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| База v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| JUnit R2 · 6751 случай | `3fb1295de7e1360b25d9c4b10b3a10d734c05fe4b28d4628dacbfa2e4312f791` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=e5eff1514539483285310849b5f8f01f40e1cbde
parent=9290d8911fec2ec980c533c20ce78b14cbc8f17f
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/mobile-live-archive-20261229
card=docs/handoff/P1-MOBILE-LIVE-ARCHIVE-THINKCENTRE-2026-12-29.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-live-archive.bundle
pin=$(mktemp -d /var/tmp/xgw-mobile-archive.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-mobile-live-archive-2026-12-29-e5eff151' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-mobile-live-archive-2026-12-29-e5eff151.{md,json})"
test "$(git rev-parse "$task^")" = 4bb197f5b2227e7b4c3d1167cdc37a521429edb5
test "$(git rev-parse "$task^^")" = dbad7c1dea1d5d8ebeb4364414cea01c8dfbe0fa
test "$(git rev-parse "$task^^^")" = da4ac30b740a381fc18ffa3e7e9de67b65cfb0c7
test "$(git rev-parse "$task^^^^")" = b24eb7be6c017abb104a6c5dc82431c687bab46b
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "da4ac30b740a381fc18ffa3e7e9de67b65cfb0c7:docs/handoff/P1-MOBILE-LIVE-COUNTS-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx '2023d948c283d90de591401b8bad98cf90ef92d7522ca7ccecf321f5d2bd19c2  -'
git show "da4ac30b740a381fc18ffa3e7e9de67b65cfb0c7:docs/handoff/artifacts/xgw-p1-mobile-live-counts.bundle" | sha256sum | grep -Fx 'ba72a304ee9477c769b05d825acfc7f74dd8bacb4a2e93b31a1a80bda6c92273  -'
git show "4bb197f5b2227e7b4c3d1167cdc37a521429edb5:docs/reports/p1-mobile-live-counts-2026-12-29-9290d891.md" | sha256sum | grep -Fx '14d9a678aeb5451390086abfbaa21b8189b5ea67b7d28f587e2527b35cdc449e  -'
git show "4bb197f5b2227e7b4c3d1167cdc37a521429edb5:docs/reports/p1-mobile-live-counts-2026-12-29-9290d891.json" | sha256sum | grep -Fx 'aa2631c895ccf37110222f55a58fa26039949d935a87d7c007917cac44510bed  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx '6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2  -'
git show "475faa044ada2cda8995bdf90293ab11a609ba2b:docs/reports/p1-mobile-archive-2026-12-27-48d4a69f.json" | sha256sum | grep -Fx '2d566da40095bdabf67210199b88d57f97e054a29fb8e583ec9bd1e0363db4b4  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t84')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t24')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = tests/test_panel.py
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = src/xgw/watch/status.py
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 38
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
c926dca11e9cc74f561f60668dd21ba5265cc15015f4392142cad8926e39e46d  code.bundle
f413da0dfcb17426ed41dcca1a9427d5ee7f1c40e0ac5c279e476fbf4a977ff7  candidate.tar
8173e5c743b24ac7e07da4700534765b939352ff0d73ce443b143850b8d9ae48  parent.tar
40509c50784cd03d17231c5cac08a3ca82b423331757596a5ea27e1717da4234  files
b5961d74ca1255ae4a2eff7b1c381f497447b35f0d9765f0bac3ecfcd00acd2e  delta
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
~~~

Проверьте, что предыдущий отчёт содержит 185/185 и SNAPSHOT=OBSERVED с 3/58 против 5/243. В качестве эталона используйте проверенный архив R2. Не подменяйте его архивом кандидата. Сохраните данные для обоих гостевых прогонов.

## B. Входы и две независимые перепаковки

Входы передайте на носителе только для чтения. Задайте XGW_BASELINE_ARCHIVE, XGW_R2_ARCHIVE, XGW_CI_FULL_XML и XGW_QT_CACHE абсолютными путями к сохранённым данным. Используйте JUnit из [полной регрессии R2](https://github.com/1521572-lang/xgw/blob/475faa044ada2cda8995bdf90293ab11a609ba2b/docs/reports/p1-mobile-archive-2026-12-27-48d4a69f.md) и окружение Unit and Qt. Сохраните SHA-256 каждого входа. При отсутствии архивов отметьте зависимые фазы BLOCKED. При отсутствии JUnit или окружения выполняйте доступные проверки, укажите, какие сравнения заблокированы.

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input
install -m 0400 candidate.tar names delta input/
copy_input() {
    local src=$1 name=$2 digest=$3
    if [[ -z "$src" || ! -f "$src" ]]; then
        printf '%s=BLOCKED\n' "$name" | tee -a inputs.log
        return
    fi
    [[ "$src" = /* && ! -L "$src" ]]
    printf '%s  %s\n' "$digest" "$src" | sha256sum --strict -c -
    install -m 0400 -- "$src" "input/$name"
}
copy_input "${XGW_BASELINE_ARCHIVE:-}" baseline.tar.gz ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236
copy_input "${XGW_R2_ARCHIVE:-}" r2.tar.gz 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
copy_input "${XGW_CI_FULL_XML:-}" r2.xml 3fb1295de7e1360b25d9c4b10b3a10d734c05fe4b28d4628dacbfa2e4312f791
copy_input "${XGW_QT_CACHE:+$XGW_QT_CACHE/unit-qt-environment.txt}" unit-qt-environment.txt cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89
(cd input && sha256sum * >sources.sha256)
~~~

В госте задайте XGW_INPUT_DIR и XGW_RESULT_DIR. Для прогонов B и C используйте один гостевой сеанс. В D используйте отдельную VM с тем же проверенным входом. Скопируйте результаты в приватное хранилище. Сохраните выходы, коды возврата и свидетельства штатного завершения VM.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
[[ ! -e /var/lib/xgw && ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
IN=$XGW_INPUT_DIR
(cd "$IN" && sha256sum --strict -c sources.sha256)
work=$(mktemp -d /var/tmp/xgw-r3.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-mobile-live-archive-2026-12-29-e5eff151-archive"
mkdir -m 700 "$out" "$work"/{home,tmp,src}
cat /proc/sys/kernel/random/boot_id >"$out/boot-id"
sha256sum "$IN/candidate.tar" | grep -F 'f413da0dfcb17426ed41dcca1a9427d5ee7f1c40e0ac5c279e476fbf4a977ff7  '
tar -xf "$IN/candidate.tar" -C "$work/src"
cd "$work/src"
file=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
test "$(stat -c %s "$IN/baseline.tar.gz")" = 2210773
test "$(stat -c %s "$IN/r2.tar.gz")" = 2231692
for i in 1 2; do
    mkdir "$work/tree$i"
    tar -xf "$IN/candidate.tar" -C "$work/tree$i"
    env -i HOME="$work/home" TMPDIR="$work/tmp" LANG=C.UTF-8 PATH=/usr/bin:/bin \
        timeout -k 10s 5m /usr/bin/python3 -I -B "$work/tree$i/docs/helpers/release_repack.py" \
        --baseline "$IN/baseline.tar.gz" --output "$out/dist$i" >"$out/build$i.log" 2>&1
    (cd "$out/dist$i" && sha256sum --strict -c "$file.sha256")
done
cmp "$out/dist1/$file" "$out/dist2/$file"
cmp "$out/dist1/$file.sha256" "$out/dist2/$file.sha256"
r3="$out/dist1/$file"
r3_sha=$(sha256sum "$r3" | cut -d' ' -f1)
test "$r3_sha" != 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
stat -c %s "$r3" >"$out/size"
sha256sum "$r3" >"$out/r3.sha256"
mapfile -t changes <"$IN/names"
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$IN/baseline.tar.gz" --previous-sha256 ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 \
    --archive "$r3" --sha256 "$r3_sha" --source "$work/src" "${changes[@]}" | tee "$out/base.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=38' "$out/base.log"
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$IN/r2.tar.gz" --previous-sha256 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e \
    --archive "$r3" --sha256 "$r3_sha" --source "$work/src" src/xgw/watch/status.py | tee "$out/r2.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1' "$out/r2.log"
~~~

В отчёте укажите размер, SHA-256 обеих сборок и файлов контрольных сумм. Требуется единственное отличие от R2 в src/xgw/watch/status.py. В обоих архивах сохраните исходный нативный комплект. R3 — обозначение проверяемого архива, версия программы в нём остаётся 0.2.0.

## C. Два временных префикса в госте

Продолжайте в той же сессии из B. Укажите абсолютный TEST_PY с готовым pytest. Выполните проверку идентичным файлом тестов из кандидата. Сохраните два JUnit, первичные логи и SHA-256 установленного status.py до и после. Профиль гостя и фикстура каждого запуска отделены. В случае ошибки в одном прогоне сохраните его исход и завершите остальные доступные фазы.

~~~bash
set -euo pipefail
test "${TEST_PY:0:1}" = /
test -x "$TEST_PY"
cd "$work/src"
cat >"$work/replay.py" <<'PY'
import os
from pathlib import Path
import shutil
import subprocess
import sys

from docs.helpers import install_code_readiness as files
from docs.helpers.gui_dashboard_prefix import stage
from docs.helpers.release_archive_gui import prepare_archive
from docs.helpers.release_archive_panel import FIXTURES
from docs.helpers.acceptance_test_gate import read

checkout, work, out, archive = map(Path, sys.argv[1:5])
label, sha, python = sys.argv[5:8]
unpacked, prefix, checks = (work / name for name in ("unpacked", "prefix", "tests"))
for directory in (work, unpacked, prefix, checks):
    directory.mkdir(mode=0o700)
prepare_archive(archive, sha, unpacked)
source = unpacked / "xgw"
env = {"HOME": str(work), "TMPDIR": str(work), "LANG": "C.UTF-8", "PATH": os.defpath,
       "XGW_ROOT": str(prefix), "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}
stage(source, prefix, env)
package = prefix / files.PACKAGE
module = "watch/status.py"
installed = files.digest(package / module)
assert installed == files.digest(source / "src/xgw" / module)
assert (installed == files.digest(checkout / "src/xgw" / module)) == (label == "r3")
print("STATUS_SHA256", installed, flush=True)
for name in (*FIXTURES, "test_panel.py", "test_runtime.py"):
    shutil.copyfile(checkout / "tests" / name, checks / name)
targets = ["test_panel.py::test_state_counts_applied_servers_after_mobile_retirement"]
if label == "r3":
    targets.extend([
        "test_runtime.py::test_status_summary_uses_applied_roles_after_mobile_retirement",
        "test_runtime.py::test_status_summary_handles_empty_view_and_missing_history",
        "test_panel.py::test_state_carries_the_probe_budget_the_node_summary_and_the_probe_url_warning",
        "test_panel.py::test_mobile_group_consent_and_aliases_across_subscriptions",
    ])
driver = """
from pathlib import Path
import sys
import pytest
lib, checks, junit = map(Path, sys.argv[1:4])
sys.path[:0] = [str(lib), str(checks)]
from xgw.watch import panel, status, status_page
for module in (panel, status, status_page):
    assert Path(module.__file__).resolve().is_relative_to(lib)
print("IMPORTS=INSTALLED_PREFIX", flush=True)
raise SystemExit(pytest.main([
    "-c", "/dev/null", "--rootdir", str(checks), "--import-mode=importlib",
    "-p", "no:cacheprovider", "--junitxml", str(junit), "-q", "--tb=short", *sys.argv[4:],
]))
"""
junit = out / (label + ".xml")
result = subprocess.run(
    [python, "-I", "-B", "-c", driver, str(package.parent), str(checks), str(junit), *targets],
    cwd=checks, env=env, timeout=300,
)
print("PYTEST_RC", result.returncode, flush=True)
assert files.digest(package / module) == installed
assert files.installed_matches(files.manifest(source), prefix)
cases = read(junit, checks)
assert sorted(name.split("::")[-1] for name in cases) == sorted(t.split("::")[-1] for t in targets)
expected = "failure" if label == "r2" else "passed"
assert result.returncode == (1 if label == "r2" else 0)
assert all(row["outcome"] == expected for row in cases.values())
print("CASES", len(cases), "OUTCOME", expected, flush=True)
PY
replay() {
    local label=$1 archive=$2 sha=$3 result=0
    PYTHONPATH=. /usr/bin/python3 -B -P "$work/replay.py" \
        "$work/src" "$work/$label" "$out" "$archive" "$label" "$sha" "$TEST_PY" \
        >"$out/$label.log" 2>&1 || result=$?
    printf '%s REPLAY_RC=%s\n' "$label" "$result" | tee -a "$out/rc.log"
}
replay r2 "$IN/r2.tar.gz" 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
replay r3 "$r3" "$r3_sha"
sha256sum "$out"/{r2,r3}.{log,xml} "$work/replay.py"
~~~

В R2 нужен ровно один отказ при сравнении state["nodes"] в tests/test_panel.py. Проверьте в логе, что данные API показывают 5/243 при списках 3/58. При любой иной причине отметьте R2_REPLAY=FAIL. Для R3 нужны пять успешных проверок без пропусков. Подтвердите 3/58 в списках, сводке, CLI и LAN-странице, сохранение статистики разбора и запрет выбора мобильной группы. Это проверка синтетического снимка в VM. Отдельно запишите PYTEST_RC и REPLAY_RC по каждой версии.

## D. Полная регрессия в отдельной VM

Используйте штатный Unit and Qt. Сохраните все 8 групп, объединённый JUnit и coverage.xml. Сверьте полный набор имён с 6751 случаем R2. Укажите все новые имена, пропуски и восстановленные проверки. Отдельно проверьте три новых случая счётчиков. Прежний пропуск qemu-img в R2 был закрыт отдельным прогоном. Если он повторится, нужен свежий успешный повтор в подготовленной VM с qemu-img на том же candidate.tar. Сохраните первый результат.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
[[ ! -e /var/lib/xgw && ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
IN=$XGW_INPUT_DIR
(cd "$IN" && sha256sum --strict -c sources.sha256)
work=$(mktemp -d /var/tmp/xgw-r3-ci.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-mobile-live-archive-2026-12-29-e5eff151-ci"
mkdir -m 700 "$out" "$work/src"
cat /proc/sys/kernel/random/boot_id >"$out/boot-id"
sha256sum "$IN/candidate.tar" | grep -F 'f413da0dfcb17426ed41dcca1a9427d5ee7f1c40e0ac5c279e476fbf4a977ff7  '
tar -xf "$IN/candidate.tar" -C "$work/src"
cd "$work/src"
TEST_PY="$HOME/dns-env/bin/python"
test -x "$TEST_PY"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest >"$out/prepare.log" 2>&1
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/environment.txt"
if [[ -f "$IN/unit-qt-environment.txt" ]]; then
    cmp "$out/environment.txt" "$IN/unit-qt-environment.txt" || echo ENVIRONMENT=FAIL
else
    echo ENVIRONMENT=BLOCKED
fi
printf '%s  %s\n' 90f08c7de822cfcaf96e333935359524d2d2981ae74cf42d334117314f823f30 tests/run_unit_ci.sh | sha256sum --strict -c -
rc=0
start=$SECONDS
XGW_CI_QT_TIMEOUT=30m timeout -k 30s 480m /usr/bin/bash tests/run_unit_ci.sh \
    "$TEST_PY" "$out/unit-qt" >"$out/UNIT_QT.log" 2>&1 || rc=$?
printf 'UNIT_QT RC=%s seconds=%s\n' "$rc" "$((SECONDS-start))" | tee "$out/rc.log"
args=()
if [[ -f "$IN/r2.xml" ]]; then args+=(--baseline "$IN/r2.xml"); fi
summary_rc=0
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_ci_summary \
    "$out/unit-qt" "${args[@]}" >"$out/summary.json" || summary_rc=$?
printf 'UNIT_SUMMARY RC=%s\n' "$summary_rc" | tee -a "$out/rc.log"
if [[ -f "$IN/r2.xml" && -f "$out/unit-qt/junit.xml" ]]; then
    PYTHONPATH=. /usr/bin/python3 -B -P - "$IN/r2.xml" "$out/unit-qt/junit.xml" <<'PY' >"$out/compare.json"
import json
from pathlib import Path
import sys
from docs.helpers.acceptance_test_gate import read

before, after = (read(Path(path), Path.cwd()) for path in sys.argv[1:])
skips = lambda cases: {k for k, row in cases.items() if row["outcome"] == "skipped"}
added = sorted(after.keys() - before.keys())
missing = sorted(before.keys() - after.keys())
new_skips = sorted(skips(after) - skips(before))
print(json.dumps(dict(old=len(before), new=len(after), added=added, missing=missing,
                      new_skips=new_skips, restored=sorted(skips(before) - skips(after)),
                      skipped=len(skips(after))), indent=2))
assert len(before) == 6751 and len(skips(before)) == 100
assert not missing and not new_skips
assert all(row["outcome"] in ("passed", "skipped") for row in after.values())
assert all(after[key]["outcome"] == "passed" for key in added)
for test in (
    "test_status_summary_uses_applied_roles_after_mobile_retirement",
    "test_status_summary_handles_empty_view_and_missing_history",
    "test_state_counts_applied_servers_after_mobile_retirement",
):
    assert sum(key.endswith("::" + test) for key in added) == 1
PY
else
    echo COMPARE=BLOCKED
fi
~~~

Проверьте причины всех пропусков, включая отличие от R2 при одинаковом имени. Не списывайте новые ошибки на окружение. При отсутствии JUnit R2 сохраните полный прогон и отметьте COMPARE=BLOCKED. Сверьте итоговый SHA-256 каждого XML, сравнения и журнала. Убедитесь, что после завершения обоих гостей нет активных процессов и временных пространств имён. Сохраните отчёты выключения отдельно для каждой VM.

## E. Один отчёт Flash

Опубликуйте `docs/reports/p1-mobile-live-archive-2026-12-29-e5eff151.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256, UTC, все входы и выходы. Отдельно отразите PIN, TARGET_HEADS, INPUTS, REPACK_1, REPACK_2, REPRODUCIBLE, DELTA_BASE, DELTA_R2, R2_REPLAY, R3_REPLAY, UNIT_QT, UNIT_SUMMARY, COMPARE, RETRY при необходимости, CLEANUP, SHUTDOWN и OVERALL. Укажите RC, счётчики, первый сбой и SHA-256 для каждой фазы. Зафиксируйте размер R3 и его полный SHA-256. Сохраните оба архива и артефакты только в частном хранилище для следующего этапа. Без публикации путей, сырых данных, конфигураций и XML. Укажите APPLY=SKIPPED, update_started=false, install_possible=false. Завершите работу после отчёта.
