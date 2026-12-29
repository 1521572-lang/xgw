# ThinkCentre · P1 · Обновление R2 до R3 и возврат к R2 в изолированной VM

**Flash · задание `p1-mobile-status-rollback-2026-12-29-b327a271` · 29 декабря 2026 года.**

[Отчёт R3](https://github.com/1521572-lang/xgw/blob/ee31e83f1ff3c7cde5dc15840bcc623476500e86/docs/reports/p1-mobile-live-archive-2026-12-29-e5eff151.md) подтвердил две одинаковые сборки, 5/5 проверок временной установки, 6829 успешных тестов, 100 прежних пропусков и 14/14 при повторе с qemu-img. В R3 меняется только watch/status.py. Проверьте обновление и возврат в одноразовом стенде с теми же двумя архивами. На каждом этапе сопоставьте ответ панели с составом балансировщика и установленные файлы с соответствующим архивом. Пакет остаётся версии 0.2.0. Для идентификации используйте полный SHA-256.

**Границы.** На ThinkCentre разрешены Git, сверка сохранённых входов и результатов, временные файлы и управление одноразовой VM. Запуски тестов только в изолированной Ubuntu 24.04 amd64, без внешнего сетевого адаптера. Установка и возврат только внутри дочерней машины systemd-nspawn штатного стенда. Для команд с повышенными правами внутри гостя сначала используйте sudo -n. Не обращаться к рабочему шлюзу, его конфигурации, БД, журналам или службам. Не запускать внешний CI, не пересобирать архивы, не менять код, не выполнять слияние или выпуск. Установка на рабочий шлюз требует отдельного согласования.

| Привязка | Значение |
|---|---|
| Кандидат стенда | `b327a27104b40ab50faac62314daa622adbece75` |
| Родитель и основа бандла | `e5eff1514539483285310849b5f8f01f40e1cbde` |
| Ref | `refs/heads/codex/mobile-status-rollback-20261229` |
| SHA-256 бандла | `9bd01fab822d095fd832dee68dd88362cdf816dd497b5a905439ca1a785ff86d` |
| candidate.tar | `2d566299582f35f29f48bc4dc1bafc9ca0050e9b8974e678aeb75ff49428ac56` |
| parent.tar | `f413da0dfcb17426ed41dcca1a9427d5ee7f1c40e0ac5c279e476fbf4a977ff7` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R3 · 2 231 833 байта | `9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b` |
| status.py · R2 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` |
| status.py · R3 | `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` |
| SHA-256 sidecar R3 | `b3f87f62bf65abe263a8d8a96d3df1f5272dec9e9524d3b031094cba741ff741` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=b327a27104b40ab50faac62314daa622adbece75
parent=e5eff1514539483285310849b5f8f01f40e1cbde
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/mobile-status-rollback-20261229
card=docs/handoff/P1-MOBILE-STATUS-ROLLBACK-THINKCENTRE-2026-12-29.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-status-rollback.bundle
pin=$(mktemp -d /var/tmp/xgw-status-rollback.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-mobile-status-rollback-2026-12-29-b327a271' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-mobile-status-rollback-2026-12-29-b327a271.{md,json})"
test "$(git rev-parse "$task^")" = ee31e83f1ff3c7cde5dc15840bcc623476500e86
test "$(git rev-parse "$task^^")" = 8c39c63efe6e46d30202a9a1a50c3d04d7870c00
test "$(git rev-parse "$task^^^")" = aceb54f995540ef37c1caf81a525fc5a5656a9f8
test "$(git rev-parse "$task^^^^")" = 4bb197f5b2227e7b4c3d1167cdc37a521429edb5
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "aceb54f995540ef37c1caf81a525fc5a5656a9f8:docs/handoff/P1-MOBILE-LIVE-ARCHIVE-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'ef4ca4cd16eb15650984a32ff8d202eb519e921291921485aa60e0b4cf7aee3c  -'
git show "aceb54f995540ef37c1caf81a525fc5a5656a9f8:docs/handoff/artifacts/xgw-p1-mobile-live-archive.bundle" | sha256sum | grep -Fx 'c926dca11e9cc74f561f60668dd21ba5265cc15015f4392142cad8926e39e46d  -'
git show "ee31e83f1ff3c7cde5dc15840bcc623476500e86:docs/reports/p1-mobile-live-archive-2026-12-29-e5eff151.md" | sha256sum | grep -Fx 'ef0800b2817db6f635fa4c1891d435a848bf36558dbc92f1c8f6f042d2a45a1c  -'
git show "ee31e83f1ff3c7cde5dc15840bcc623476500e86:docs/reports/p1-mobile-live-archive-2026-12-29-e5eff151.json" | sha256sum | grep -Fx 'f50a7974683f89e2600bc59af8ba8cc1d4311fb8dbe791b416283ddb5983e4f6  -'
git show "4bb197f5b2227e7b4c3d1167cdc37a521429edb5:docs/reports/p1-mobile-live-counts-2026-12-29-9290d891.json" | sha256sum | grep -Fx 'aa2631c895ccf37110222f55a58fa26039949d935a87d7c007917cac44510bed  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx '6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t85')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t25')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/release_web_rollback.py\ntests/stand/test_machine.py\ntests/test_release_status_rollback.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = src/xgw/watch/status.py
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 38
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
9bd01fab822d095fd832dee68dd88362cdf816dd497b5a905439ca1a785ff86d  code.bundle
2d566299582f35f29f48bc4dc1bafc9ca0050e9b8974e678aeb75ff49428ac56  candidate.tar
f413da0dfcb17426ed41dcca1a9427d5ee7f1c40e0ac5c279e476fbf4a977ff7  parent.tar
abbbab9d04571f86b35ed6d9a3d17357c6c67998ec4ed0abc35ec8ae998c62b8  files
b5961d74ca1255ae4a2eff7b1c381f497447b35f0d9765f0bac3ecfcd00acd2e  delta
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
~~~

Сверьте отчёт R3 и его предыдущие привязки. Кандидат меняет только стенд, проверяющий помощник и шесть тестов аудита. Относительно R2 единственное отличие поставки — src/xgw/watch/status.py.

## B. Уточнение контрольных сумм и входы

В JSON отчёта R3 поля artifacts.r2_delta_log и artifacts.r2_replay_log содержат одинаковое значение `1e4a7581…`. По ТЗ aceb54f9 оба этапа писали в r2.log. Сверьте сохранённые материалы VM1 по отдельности. Если журнал дельты был перезаписан, укажите, какой файл сохранился. Зафиксируйте SHA-256 доступного файла, исходный JUnit и контрольную сумму нового журнала дельты из C. Не приписывайте новому файлу дату или хеш прежнего. Сохраните и проверьте исходные JUnit, не изменяя отчёт R3.

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input
install -m 0400 candidate.tar delta names input/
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
copy_input "${XGW_R2_ARCHIVE:-}" baseline.tar.gz 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
copy_input "${XGW_R3_ARCHIVE:-}" upgrade.tar.gz 9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b
copy_input "${XGW_R3_SIDECAR:-}" upgrade.sha256 b3f87f62bf65abe263a8d8a96d3df1f5272dec9e9524d3b031094cba741ff741
copy_input "${XGW_R3_JUNIT:-}" unit-qt.xml aafb94d50f8214c7429da689639136abd4da66d12dccadff81e3220cbaa33144
copy_input "${XGW_R3_RETRY_XML:-}" retry.xml 67c175a15592fa00324111b1347b93bc40b80277d3ebf3ac9dafec1840a1c3ee
copy_input "${XGW_R2_REPLAY_XML:-}" r2-replay.xml 8ef509571dd7d6066d16d029f1726a54c92ac21ae165940c73c319ffff7453c9
copy_input "${XGW_R3_REPLAY_XML:-}" r3-replay.xml 5bf7a80e4a227ecc67c5407fea9d67c56129f818d4f1b9dfb6e0d34e4e7c96df
copy_input "${XGW_QT_CACHE:+$XGW_QT_CACHE/unit-qt-environment.txt}" unit-qt-environment.txt cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89
copy_input "${XGW_XRAY_BIN:-}" xray e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d
copy_input "${XGW_SINGBOX_BIN:-}" sing-box 82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f
copy_input "${XGW_XRAY_BIN:+${XGW_XRAY_BIN%/*}/geoip.dat}" geoip.dat 283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4
copy_input "${XGW_XRAY_BIN:+${XGW_XRAY_BIN%/*}/geosite.dat}" geosite.dat daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7
(cd input && sha256sum * >sources.sha256)
~~~

Не подменяйте недостающие архивы. Если часть входов недоступна, выполните доступные фазы и пометьте зависимые проверки BLOCKED. Проверьте сохранённый R3 по sidecar, отметьте отсутствие или несовпадение. Для стенда используйте закреплённые Xray 26.11.9, sing-box 1.14.10 и обе базы геоданных из принятого прогона R2. Укажите версии и хеши. На гостя передайте input только для чтения. Отдельно укажите SHA-256 источников, образа и окружения.

## C. Изолированная VM

Используйте одноразовый оверлей подготовленного образа Qt из R3, SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b`, запись `db7ddd3ea7621ec81230405f88ba978b2344ae64507b63c5379684fa87e9be8c`, основание `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`. Создайте новый instance-id. Используйте KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов. Задайте XGW_INPUT_DIR и XGW_RESULT_DIR. Предусмотрите время для запуска стенда и штатного выключения. Все блоки C–D выполняйте в одной сессии гостя.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo && "$(uname -m)" = x86_64 ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw && ! -e /etc/xgw && ! -e /var/lib/xgw ]]
TEST_PY="$HOME/dns-env/bin/python"
test -x "$TEST_PY"
boot_id=$(cat /proc/sys/kernel/random/boot_id)
work=$(mktemp -d /var/tmp/xgw-r3-rollback.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-mobile-status-rollback-2026-12-29-b327a271"
mkdir -m 700 "$out" "$work"/{candidate,baseline,xray,sing-box}
ip netns list >"$work/ns-before"
test ! -s "$work/ns-before"
cat /proc/sys/kernel/random/boot_id >"$out/boot-id"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' 2d566299582f35f29f48bc4dc1bafc9ca0050e9b8974e678aeb75ff49428ac56 "$XGW_INPUT_DIR/candidate.tar" | sha256sum --strict -c -
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest >"$work/PACKAGES.log" 2>&1
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment.txt"
cmp "$work/environment.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
test_rc=0
PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 15m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    --junitxml="$work/TARGET.xml" tests/test_noble_stand_cleanup.py tests/test_noble_vm_shutdown.py \
    tests/test_release_panel_snapshot.py tests/test_release_web_rollback.py \
    tests/test_release_selective_probe.py tests/test_release_pool_replies_probe.py \
    tests/test_release_mobile_probe.py tests/test_release_status_rollback.py \
    2>&1 | tee "$work/TARGET.log" || test_rc=$?
printf 'TARGET RC=%s\n' "$test_rc"
~~~

TARGET должен дать 97/97, включая 6 новых случаев, 20 прежних проверок журнала, 23 проверки состояния панели, 10 выборочной маршрутизации, 18 FreePool, 10 мобильной группы и 10 проверок очистки и выключения. Проверьте, что в новом режиме аудит отклоняет лишний файл, отсутствие изменения, устаревшие счётчики R3, неправильный возврат и пропущенную фазу.

~~~bash
set -euo pipefail
RELEASE_SHA256=9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b
test "$(stat -c %s "$XGW_INPUT_DIR/baseline.tar.gz")" = 2231692
test "$(stat -c %s "$XGW_INPUT_DIR/upgrade.tar.gz")" = 2231833
printf '%s  %s\n' 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e "$XGW_INPUT_DIR/baseline.tar.gz" | sha256sum --strict -c -
printf '%s  %s\n' "$RELEASE_SHA256" "$XGW_INPUT_DIR/upgrade.tar.gz" | sha256sum --strict -c -
printf '%s  xgw-0.2.0-linux-x86_64-zapret2.tar.gz\n' "$RELEASE_SHA256" | cmp - "$XGW_INPUT_DIR/upgrade.sha256"
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$XGW_INPUT_DIR/baseline.tar.gz" --previous-sha256 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e \
    --archive "$XGW_INPUT_DIR/upgrade.tar.gz" --sha256 "$RELEASE_SHA256" \
    --source "$work/candidate" src/xgw/watch/status.py | tee "$work/DELTA-R2-R3.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1' "$work/DELTA-R2-R3.log"
tar -xzf "$XGW_INPUT_DIR/baseline.tar.gz" -C "$work/baseline"
install -m 0700 "$XGW_INPUT_DIR/xray" "$work/xray/xray"
install -m 0700 "$XGW_INPUT_DIR/sing-box" "$work/sing-box/sing-box"
for geo in geoip.dat geosite.dat; do
    install -m 0600 "$XGW_INPUT_DIR/$geo" "$work/xray/$geo"
    cmp "$XGW_INPUT_DIR/$geo" "$work/xray/$geo"
done
qt_rc=0
mkdir -m 700 -- "$work/payload" "$work/replay" "$work/replay/tests" "$work/home" "$work/runtime"
tar -xzf "$XGW_INPUT_DIR/upgrade.tar.gz" -C "$work/payload"
stamp_rc=0
PYTHONPATH=. "$TEST_PY" -B -P - "$work" <<'PY' | tee "$work/STAMPS.log" || stamp_rc=$?
import os, subprocess, sys
from pathlib import Path
from docs.helpers.gui_dashboard_prefix import stage
root = Path(sys.argv[1]).resolve()
stamps = {}
for name in ("baseline", "payload"):
    prefix = root / ("prefix-" + name)
    prefix.mkdir(mode=0o700)
    env = dict(PATH=os.defpath, LANG="C.UTF-8", HOME=str(root / "home"), XGW_ROOT=str(prefix))
    stage(root / name / "xgw", prefix, env)
    lib = prefix / "opt/xgw/lib"
    stamp = subprocess.check_output([sys.executable, "-I", "-B", "-c",
        "import sys; sys.path[:0] = sys.argv[1:]; from vpn_ui import main_xgw; "
        "print(main_xgw._instance_stamp(False))", str(lib), str(lib / "xgw/_desktop")],
        cwd=root, env=env, text=True, timeout=30).strip()
    assert len(stamp) == 16 and all(c in "0123456789abcdef" for c in stamp)
    print(f"{name}={stamp}")
    stamps[name] = stamp
assert stamps["baseline"] == "0ca812dfc4852181" and stamps["payload"] != stamps["baseline"]
PY
upgrade_stamp=$(sed -n 's/^payload=//p' "$work/STAMPS.log")
[[ "$upgrade_stamp" =~ ^[0-9a-f]{16}$ ]] || stamp_rc=1
printf 'STAMPS RC=%s\n' "$stamp_rc"
for item in conftest.py test_gui_pool_replies.py; do
    install -m 0400 -- "tests/$item" "$work/replay/tests/$item"
    cmp -- "tests/$item" "$work/replay/tests/$item"
done
(
    cd "$work/replay" || exit 1
    env -i HOME="$work/home" XDG_RUNTIME_DIR="$work/runtime" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        PYTHONPATH="$work/payload/xgw:$work/payload/xgw/src" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 XGW_ROOT="$work/qt-root" \
        timeout -k 10s 5m "$TEST_PY" -B -P - "$work/payload/xgw" "$work/ARCHIVE_QT.xml" <<'PY'
import sys
from pathlib import Path
import pytest
from xgw.gui import listing, pages
from vpn_ui.xgw import catalog

root = Path(sys.argv[1]).resolve()
for mod, rel in ((listing, "src/xgw/gui/listing.py"), (pages, "src/xgw/gui/pages.py"),
                 (catalog, "vpn_ui/xgw/catalog.py")):
    assert Path(mod.__file__).resolve() == root / rel
assert catalog.listing is pages.listing is listing
print("ARCHIVE_IMPORTS=PASS", flush=True)
raise SystemExit(pytest.main([
    "-o", "addopts=", "-p", "no:cacheprovider", "-v", "--tb=short",
    "--junitxml=" + sys.argv[2], "tests/test_gui_pool_replies.py",
]))
PY
) 2>&1 | tee "$work/ARCHIVE_QT.log" || qt_rc=$?
printf 'ARCHIVE_QT RC=%s\n' "$qt_rc"
~~~

STAMPS должен показать `0ca812dfc4852181` у R2 и другой 16-значный отпечаток у R3. ARCHIVE_QT должен дать все 53 проверки из архива, без пропусков. Зафиксируйте точное значение отпечатка R3 для дальнейшей проверки.

## D. Обновление и возврат в systemd-nspawn

Используйте только штатный тест установки. Убедитесь, что исходная машина чистая, а каталог стенда отсутствует. При сбое сохраните журнал и выполните проверку очистки. В конце проверьте, что загрузка гостя не сменилась. В режиме проверки R2 и R3 поддерживают мобильную группу, выборочную маршрутизацию и фильтр свежих ответов. Для всех 16 фаз проверяются содержимое 636 файлов, активный комплект 1.0.9, метаданные панели, ответ HTTP, хеш status.py и состояние счётчиков.

~~~bash
set -euo pipefail
system_rc=BLOCKED
cleanup_rc=BLOCKED
audit_rc=BLOCKED
if [[ -x "$work/xray/xray" && -x "$work/sing-box/sing-box" ]] && command -v systemd-nspawn; then
for package in systemd-container network-manager iproute2 nftables ufw dnsmasq-base \
    sstp-client curl dnsutils openssl liblua5.4-0 libnetfilter-queue1 libnfnetlink0 libmnl0 zlib1g; do
    test "$(dpkg-query -W -f='${db:Status-Status}' "$package")" = installed
done
for tool in systemd-nspawn machinectl nsenter ip nft nmcli ufw dnsmasq sstpc curl rg; do
    command -v "$tool"
done
machine_root="/var/lib/xgw-r3-rollback.${work##*.}"
observer="$work/candidate/docs/helpers/noble_stand_cleanup.py"
sudo -n /usr/bin/machinectl --version >/dev/null
/usr/bin/python3 -I -B "$observer" --root "$machine_root" | tee "$work/CLEANUP-BEFORE.json"
[[ ! -e "$machine_root" ]]
system_rc=0
sudo -n /usr/bin/timeout -k 30s 45m /usr/bin/env \
    "PYTHONPATH=$work/candidate/src:$work/candidate" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    "XGW_XRAY_BIN=$work/xray/xray" "XGW_SINGBOX_BIN=$work/sing-box/sing-box" \
    "XGW_MACHINE_DIR=$machine_root" "XGW_TEST_PREVIOUS_SOURCE=$work/baseline/xgw" \
    "XGW_TEST_RELEASE_ARCHIVE=$XGW_INPUT_DIR/upgrade.tar.gz" XGW_TEST_RELEASE_PANEL_GATE=1 \
    XGW_TEST_ALLOW_NEWER_CORES=1 XGW_TEST_RELEASE_GUI_CATALOG=1 XGW_TEST_RELEASE_YOUTUBE_SELECTIVE=1 \
    XGW_TEST_RELEASE_PANEL_SNAPSHOT=1 XGW_TEST_RELEASE_PANEL_HTTP=1 XGW_TEST_RELEASE_UNIT_TRANSITION=1 \
    XGW_TEST_RELEASE_FREEPOOL_WEB=1 XGW_TEST_RELEASE_SELECTIVE_ROUTES=1 \
    XGW_TEST_RELEASE_POOL_REPLIES=1 XGW_TEST_RELEASE_MOBILE_GROUP=1 XGW_TEST_RELEASE_STATUS_ONLY=1 \
    XGW_TEST_RELEASE_LOCAL_UNIT_ROLLBACK=1 XGW_TEST_RELEASE_GUI_SIDEBAR=1 \
    XGW_TEST_RELEASE_GUI_ASSETS=1 XGW_TEST_RELEASE_GUI_WINDOW=1 XGW_TEST_RELEASE_GUI_LOCATIONS=1 \
    "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider -ra -s --tb=short \
    --basetemp="$work/pytest" --junitxml="$work/SYSTEM-raw.xml" \
    tests/stand/test_machine.py::test_release_archive_install_upgrade_and_restore \
    2>&1 | tee "$work/SYSTEM.log" || system_rc=$?
printf 'SYSTEM RC=%s\n' "$system_rc"
cleanup_rc=0
timeout -k 5s 180s /usr/bin/python3 -I -B "$observer" --root "$machine_root" --wait-seconds 150 \
    | tee "$work/CLEANUP-AFTER.json" || cleanup_rc=$?
printf 'CLEANUP RC=%s\n' "$cleanup_rc"
if [[ "$cleanup_rc" = 0 && -d "$machine_root" && ! -L "$machine_root" ]]; then
    sudo -n /usr/bin/rmdir -- "$machine_root" || cleanup_rc=$?
fi
[[ ! -e "$machine_root" && ! -L "$machine_root" ]] || cleanup_rc=1
printf 'CLEANUP_FINAL RC=%s\n' "$cleanup_rc"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' "$RELEASE_SHA256" "$XGW_INPUT_DIR/upgrade.tar.gz" | sha256sum --strict -c -
set -euo pipefail
cd "$work/candidate"
[[ "$(cat /proc/sys/kernel/random/boot_id)" = "$boot_id" ]]
if [[ -f "$work/SYSTEM-raw.xml" && ! -L "$work/SYSTEM-raw.xml" ]]; then
    if [[ -r "$work/SYSTEM-raw.xml" ]]; then
        cat -- "$work/SYSTEM-raw.xml" >"$work/SYSTEM.xml"
    else
        sudo -n /usr/bin/cat -- "$work/SYSTEM-raw.xml" >"$work/SYSTEM.xml"
    fi
fi
if [[ "$stamp_rc" = 0 ]]; then
audit_rc=0
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_web_rollback \
    --status-only \
    --log "$work/SYSTEM.log" --inputs "$XGW_INPUT_DIR" \
    --baseline-sha256 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e \
    --upgrade-sha256 "$RELEASE_SHA256" \
    --baseline-stamp 0ca812dfc4852181 --upgrade-stamp "$upgrade_stamp" \
    2>&1 | tee "$work/AUDIT.log" || audit_rc=$?
fi
printf 'AUDIT RC=%s\n' "$audit_rc"
fi
test "$(cat /proc/sys/kernel/random/boot_id)" = "$boot_id"
ip netns list >"$work/ns-after"
cmp "$work/ns-before" "$work/ns-after"
printf 'TARGET=%s STAMPS=%s ARCHIVE_QT=%s SYSTEM=%s CLEANUP=%s AUDIT=%s\n' \
    "$test_rc" "$stamp_rc" "$qt_rc" "$system_rc" "$cleanup_rc" "$audit_rc" | tee "$work/rc.log"
for file in TARGET.xml TARGET.log ARCHIVE_QT.xml ARCHIVE_QT.log STAMPS.log DELTA-R2-R3.log \
    SYSTEM.xml SYSTEM.log AUDIT.log CLEANUP-BEFORE.json CLEANUP-AFTER.json rc.log; do
    if [[ -s "$work/$file" ]]; then
        install -m 0400 "$work/$file" "$out/$file"
    fi
done
(cd "$out" && sha256sum * >SHA256SUMS)
~~~

Требуются SYSTEM 1/1, 11 отклонённых неполных обновлений с сохранением R2, FRESH и UPGRADE с R3, PREVIOUS, RESTORE и LOCAL_RESTORE с R2. Укажите оба отпечатка, совпадение 10 юнитов, возврат локальных фрагментов после перезагрузки, целостность настроек, quick_check, состояние служб, проход через тестовый LAN и sing-box, удаление и восстановление состояния стенда. Для каждого этапа укажите SHA-256 status.py и RELEASE_STATUS_COUNTS. FRESH и UPGRADE должны дать MATCH. Для R2 фиксируйте фактическое наблюдение MATCH или STALE. Проверяйте 3/58 только в синтетическом сценарии предыдущего отчёта. У стенда свой состав. AUDIT должен дать PHASES=16, REJECTED=11, HTTP=96, FILE_HASHES=288, PANEL_STATE=16, ROUTE_POLICY=16, POOL_REPLIES=16, ARCHIVE_QT=53, MOBILE_GROUP=16, STATUS_COUNTS=16. Границу UTC учитывайте по фактическому счётчику NEXT_DAY.

После любого исхода проверьте завершение стенда, отсутствие пространств имён, процессов, временных монтирований и каталогов. Выключите гостя штатно. Сохраните код возврата QEMU, признак выключения, отсутствие ошибок ввода-вывода и результат qemu-img check. Извлеките свидетельства из носителя результатов после остановки VM. Временный оверлей и приватные данные не публикуйте.

## E. Один отчёт Flash

Опубликуйте `docs/reports/p1-mobile-status-rollback-2026-12-29-b327a271.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256, UTC, версии, входные хеши, результаты и SHA-256 доступных артефактов. Включите PIN, TARGET_HEADS, INPUTS, LOG_RECONCILIATION, TARGET, DELTA_R2, STAMPS, ARCHIVE_QT, SYSTEM, STATUS_COUNTS, AUDIT, CLEANUP, SHUTDOWN, OVERALL. Разделите исход сверки предыдущих журналов и исход нового прогона. Сохраните первый сбой и RC каждой фазы. Отсутствие исходного журнала отметьте явно. Не публикуйте сырые конфигурации, логи, XML, пути, токены и ссылки подписок. Укажите APPLY=SKIPPED, update_started=false, install_possible=false для рабочего шлюза. Завершите работу после отчёта.
