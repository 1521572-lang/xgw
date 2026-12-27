# ThinkCentre · P1 · Полная регрессия и откат архива с группой «Мобильный интернет»

**Flash · одно задание `p1-mobile-archive-2026-12-27-48d4a69f` · 27 декабря 2026 года.**

[Отчёт R2](https://github.com/1521572-lang/xgw/blob/359730283e1b5ed9e78252677b28d2207998e72b/docs/reports/p0-mobile-subscription-group-r2-2026-12-27-cf36f302.md) подтвердил 992 проверки, обе оболочки Qt и оба браузера. Принять именно архив R2. Новый коммит добавляет только проверки. По умолчанию мобильные списки закрыты для VPN. При обновлении и возврате на v0.2.0 проверяйте действительный ответ панели и установленный код. Для проверки группы используйте только синтетические данные.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/48d4a69f7a47e5c84da0aff166d28004309f56e2) | `48d4a69f7a47e5c84da0aff166d28004309f56e2` |
| Родитель и основа бандла | `cf36f302f41e354e34f79e7bc19fec073bdd0abf` |
| Ref | `refs/heads/codex/mobile-archive-20261227` |
| SHA-256 бандла | `f075dfc876d10b086ae086f8c9e1ebe4736798ad4a6e3239f7f631eb42787397` |
| candidate.tar | `8fa8d3cf51e3cbecda006db3b69e553a3415d5b6ace5e3c3be70e34ead4e7645` |
| parent.tar | `0ae473edb268d088aef7346bd80927460b3019e769c1c1fc7aa766e6b225fe13` |
| Отчёт R2 и ТЗ | `359730283e1b5ed9e78252677b28d2207998e72b` / `3c00d54e973e301a7752b039b23c4f04e4d0c8f4` |
| Архив R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| [Контрольная регрессия](https://github.com/1521572-lang/xgw/blob/7fafb84c15f315d6b34a941437e2b37750c998c0/docs/reports/p1-subscription-access-r2-2026-12-27-69b53876.md) | `b38ec7bdd484098f742727bb6274ab06f1b38358150a0f7c89adfc7fa0158448` |

**Границы.** На хосте только Git, сверка входов, временные файлы и управление одноразовыми VM. Все запуски тестов и sudo только внутри изолированных гостей Ubuntu 24.04 amd64 с loopback. Установка только в дочернем стенде systemd-nspawn. Сначала точная команда с sudo -n, при необходимости запросите пароль только в окне гостя. Не трогать рабочий шлюз, его конфигурацию, подписки, БД, журналы и службы. Без публичных сетевых проб, рабочего RustDesk, хостовой установки, пересборки поставки, слияния, релиза или запуска удалённого CI. Каждую фазу отчётно отделить, сохранить первое свидетельство и выполнить доступные независимые фазы.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=48d4a69f7a47e5c84da0aff166d28004309f56e2
parent=cf36f302f41e354e34f79e7bc19fec073bdd0abf
base=cf36f302f41e354e34f79e7bc19fec073bdd0abf
ref=refs/heads/codex/mobile-archive-20261227
prev=359730283e1b5ed9e78252677b28d2207998e72b
prior=3c00d54e973e301a7752b039b23c4f04e4d0c8f4
pair=docs/reports/p0-mobile-subscription-group-r2-2026-12-27-cf36f302
card=docs/handoff/P1-MOBILE-ARCHIVE-THINKCENTRE-2026-12-27.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-archive.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-choices.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = 68e58a1e177c6212a0470963914312b98ae7f06d
test "$(git rev-parse "$prev^^")" = "$prior"
test "$(git rev-parse "$prev^^^")" = 3ecaf45df4d6dc792199b53c3b11a45e01353711
for f in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$f")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P0-MOBILE-SUBSCRIPTION-GROUP-R2-THINKCENTRE-2026-12-27.md" | sha256sum | grep -Fx '0661db9d8fbb76c33b6aaeb7e71e98b1d8d45ad0e6e727caaaa2048d83f43e67  -'
git show "$prior:docs/handoff/artifacts/xgw-p0-mobile-subscription-group-r2.bundle" | sha256sum | grep -Fx 'cb32d4c741e23d568f0be8add4abcdcf3e9c21d3f6eea050dd2e92a3b2f06e32  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx 'cd5b9d83912e26187ed987fb14f19eaead27406caef60a2c464adb741e2e3d59  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
f075dfc876d10b086ae086f8c9e1ebe4736798ad4a6e3239f7f631eb42787397  code.bundle
bcb41137ebaac8bbaae6d75faeb1bc9c0dff16f312bbf0b646448a5ace0242f1  previous.json
PINS
)
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$parent" = "$base"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 | tee "$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
test "$(git log -1 --format=%H "$prev" -- "$pair.md")" = "$prev"
test "$(git log -1 --format=%H "$prev" -- "$pair.json")" = "$prev"
test "$(git log -1 --format=%H "$prev" -- docs/reports/p1-subscription-access-r2-2026-12-27-69b53876.json)" = 7fafb84c15f315d6b34a941437e2b37750c998c0
git show "$prev:docs/reports/p1-subscription-access-r2-2026-12-27-69b53876.json" >"$pin/baseline.json"
printf '%s  %s\n' 9ed7c3ed322dd13158c30e7ba8ccedac5994080c38e174ece3378ed4c3620e64 "$pin/baseline.json" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '0ae473edb268d088aef7346bd80927460b3019e769c1c1fc7aa766e6b225fe13  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
git diff --name-only "$base" "$code" >"$pin/files"
git diff --exit-code "$base" "$code" -- "${ship[@]}"
test "$(wc -l <"$pin/files")" -eq 4
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
(cd "$pin" && sha256sum --strict -c - <<'PINS'
8fa8d3cf51e3cbecda006db3b69e553a3415d5b6ace5e3c3be70e34ead4e7645  candidate.tar
3758644615cb492677f3456b3801367a62724866ed96a7556debb70dff07adc0  files
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
)
mkdir "$pin/src"
tar -xf "$pin/candidate.tar" -C "$pin/src"
tree_rc=0
/usr/bin/python3 -I -B "$pin/src/docs/helpers/release_integration_preflight.py" \
    --repo "$(git rev-parse --show-toplevel)" --accepted "$base" --candidate "$code" \
    --target "$target" >"$pin/tree.json" || tree_rc=$?
test "$tree_rc" = 0
/usr/bin/python3 -I -B - "$pin" "$task" "$TASK_SHA256" "$code" "$parent" "$base" "$ref" <<'PY' >"$pin/identity.json"
import hashlib, json, sys
from pathlib import Path
root = Path(sys.argv[1])
task, cs, code, parent, base, ref = sys.argv[2:]
def read(name):
    return (root / name).read_bytes()
def digest(name):
    return hashlib.sha256(read(name)).hexdigest()
old = json.loads(read("previous.json"))
assert old["job_id"] == "p0-mobile-subscription-group-r2-2026-12-27-cf36f302" and old["candidate"] == parent == base
assert old["task_sha"] == "3c00d54e973e301a7752b039b23c4f04e4d0c8f4" and old["card_sha256"] == "0661db9d8fbb76c33b6aaeb7e71e98b1d8d45ad0e6e727caaaa2048d83f43e67"
assert old["bundle_sha256"] == "cb32d4c741e23d568f0be8add4abcdcf3e9c21d3f6eea050dd2e92a3b2f06e32" and old["candidate_tar_sha256"] == "0ae473edb268d088aef7346bd80927460b3019e769c1c1fc7aa766e6b225fe13"
assert old["status"] == "PASS" and old["full_pass"] is True
assert old["b_summary"]["unique"] == old["b_summary"]["total_sum"] == 992
assert old["daemon"]["mobile_only_relabeled"] == old["daemon"]["mobile_only_replaced"] == "PASS"
assert old["mobile_policy"]["status"] == old["d_qt"]["status"] == old["d_browser"]["status"] == "PASS"
for browser in ("firefox", "chromium"):
    assert old["d_browser"]["views"][browser]["viewports"] == {"1280": "PASS", "390": "PASS"}
assert old["repack"]["archive_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e"
assert old["repack"]["archive_bytes"] == 2231692 and old["repack"]["audit"]["changed"] == 38
assert old["outcomes"]["HOST_READY"] == "BLOCKED" and old["outcomes"]["APPLY"] == "SKIPPED"
tree = json.loads(read("tree.json"))
assert tree["candidate"] == code and tree["accepted"] == parent and tree["ok"] is True
assert tree["accepted_history"] == dict(target=base, target_only=0, candidate_only=1)
assert tree["targets"] == [dict(target="30bff0adb238e87b833bdc267fc7cb5741235d5e", target_only=0, candidate_only=61)]
assert len(read("names").splitlines()) == 38
assert tree["release_inputs"] == dict(accepted_count=710, candidate_count=710,
    added=[], removed=[], changed=[])
print(json.dumps(dict(schema=1, job_id="p1-mobile-archive-2026-12-27-48d4a69f", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="0ae473edb268d088aef7346bd80927460b3019e769c1c1fc7aa766e6b225fe13", prior_report_sha="359730283e1b5ed9e78252677b28d2207998e72b", prior_task_sha="3c00d54e973e301a7752b039b23c4f04e4d0c8f4",
    prior_report_md_sha256="cd5b9d83912e26187ed987fb14f19eaead27406caef60a2c464adb741e2e3d59", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), archive_sha256="2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e", names_sha256=digest("names"),
    tree_sha256=digest("tree.json")), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS с нулевой дельтой поставки и 38 изменениями относительно v0.2.0. При расхождении SHA, родителя, цели или дерева прекратить проверку этого кандидата. Сохраните identity.json, tree.json, heads и names.

## B. Входы и две VM

Задайте абсолютные XGW_NOBLE_IMAGE и XGW_QT_CACHE. Для сравнения возьмите XGW_CI_BASELINE_XML из полной регрессии 7fafb84c. В XGW_R2_XML_DIR укажите каталог частных XML из отчёта 35973028. XGW_BASELINE_ARCHIVE и XGW_R2_ARCHIVE указывают на сохранённые архивы. XGW_XRAY_BIN и XGW_SINGBOX_BIN берите из принятой репетиции. При отсутствии входа отмечайте соответствующую фазу BLOCKED, при неверном хеше FAIL. Не используйте файлы с другой суммой. Отдельно подготовьте диски для каждого запуска. Запускайте только гостя с проверенной базой.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${XGW_NOBLE_IMAGE:?} = /* && ${XGW_QT_CACHE:?} = /* ]]
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$pin/image.sha256"
printf '%s  %s\n' \
    56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b "$XGW_QT_CACHE/unit-qt-base.qcow2" \
    db7ddd3ea7621ec81230405f88ba978b2344ae64507b63c5379684fa87e9be8c "$XGW_QT_CACHE/unit-qt-base.json" \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_QT_CACHE/unit-qt-environment.txt" >"$pin/cache.sha256"
sha256sum --strict -c "$pin/image.sha256"
sha256sum --strict -c "$pin/cache.sha256"
mkdir "$pin/input" "$pin/release-input"
for folder in "$pin/input" "$pin/release-input"; do
    install -m 0400 "$pin/candidate.tar" "$pin/names" "$XGW_QT_CACHE/unit-qt-environment.txt" "$folder/"
done
copy_input() {
    local src=$1 dest=$2 digest=$3
    if [[ -z "$src" || ! -f "$src" ]]; then
        printf '%s BLOCKED\n' "${dest##*/}"
    elif [[ "$src" = /* && ! -L "$src" ]] &&
        printf '%s  %s\n' "$digest" "$src" | sha256sum --strict --status -c -; then
        install -m 0400 -- "$src" "$dest"
        printf '%s PASS\n' "${dest##*/}"
    else
        printf '%s FAIL\n' "${dest##*/}"
    fi
}
copy_input "${XGW_CI_BASELINE_XML:-}" "$pin/input/baseline.xml" b38ec7bdd484098f742727bb6274ab06f1b38358150a0f7c89adfc7fa0158448
while read -r digest file; do
    src=
    if [[ ${XGW_R2_XML_DIR:-} = /* ]]; then src="$XGW_R2_XML_DIR/$file"; fi
    copy_input "$src" "$pin/input/$file" "$digest"
done <<'FOCUS'
735b28c1c6be4d0a40d5908ffbd5b23ecca3dea9007d046b9f5ff3c8a64f77da  daemon.xml
9fb193e73bb7e2ab24cd33a04779e0e5e78117c5305fe3d7b84bc19c297aa774  dashboard.xml
0b7fad9f2f8c6e6c82cd6a3b746d4f3410cb649e57ad97a66bec87f255132d76  archive.xml
5a4b6f9b6e5b18c10e7d451a38830d6536f923e1066aea116c58a9c28cb87ac5  access.xml
dedc6b2c648d12a3991bfac119ddd93975b744be97700627894eb7d3b7e219d1  settings.xml
e8ecc59cce3fefbf630553216e17887a7489653d1252a4fd58ebb26886d4365c  applier.xml
ac27ca5f1092b41387561fc5ee88cdc724cb6204d9edbb7400f921df7818a99f  promotion.xml
FOCUS
copy_input "${XGW_BASELINE_ARCHIVE:-}" "$pin/release-input/baseline.tar.gz" ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236
copy_input "${XGW_R2_ARCHIVE:-}" "$pin/release-input/upgrade.tar.gz" 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
copy_input "${XGW_XRAY_BIN:-}" "$pin/release-input/xray" e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d
copy_input "${XGW_SINGBOX_BIN:-}" "$pin/release-input/sing-box" 82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f
if [[ -f "$pin/release-input/xray" ]]; then
    copy_input "${XGW_XRAY_BIN%/*}/geoip.dat" "$pin/release-input/geoip.dat" 283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4
    copy_input "${XGW_XRAY_BIN%/*}/geosite.dat" "$pin/release-input/geosite.dat" daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7
fi
for folder in "$pin/input" "$pin/release-input"; do
    (cd "$folder" && sha256sum -- * >sources.sha256 && sha256sum --strict -c sources.sha256)
done
sha256sum "$pin/input/sources.sha256" "$pin/release-input/sources.sha256"
create_guest() (
    cd "$pin/src"
    PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
        --cache "$XGW_QT_CACHE" --work "$pin/$1" \
        --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
        --image-sha256 56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b \
        --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89
)
create_guest ci
create_guest archive
~~~

Для каждого запуска используйте отдельный оверлей trial.qcow2, новый instance-id, KVM, 4 vCPU, 4096 МБ, `-nic none`, без общих каталогов. Диск входов только для чтения, диск результатов новый. Задайте в госте абсолютные XGW_INPUT_DIR и XGW_RESULT_DIR. Для C передайте input, для D передайте release-input. Не продолжайте D с непроверенными архивами. При недоступности одного из архивов выполните доступные тесты из candidate.tar и из проверенной поставки отдельно. Сверьте SHA-256 sources.sha256 с B до запуска. На каждом диске должен быть собственный манифест. Для D подготовьте пакеты заранее в отдельном сеансе оверлея без входов и без доступа к хосту. Все измерения проводите после отключения сети. Если нет доступа к systemd-nspawn или ядрам, выполните доступные части D. После каждого запуска выполните E.

## C. Unit and Qt

Лимит VM должен превышать 490 минут и учитывать сохранение свидетельств. Сравнение семи XML R2 охватывает 378 случаев. Полный прогон обязан включать также остальные группы R2. Укажите все новые и исчезнувшие случаи, изменения пропусков и причину каждого расхождения. При отсутствии входов сравнения сохраните результат полного прогона и отметьте только соответствующие сравнения BLOCKED.

~~~bash
set -euo pipefail
PASS_ID=ci
umask 077
[[ $EUID != 0 ]]
[[ ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
[[ ! -e /var/lib/xgw && ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
TEST_PY="$HOME/dns-env/bin/python"
test -x "$TEST_PY"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
work=$(mktemp -d /var/tmp/ci.XXXXXX)
out="$XGW_RESULT_DIR/p1-mobile-archive-2026-12-27-48d4a69f"
mkdir "$out" "$work/src"
archive=candidate.tar
mkdir "$work"/{home,tmp,runtime}
printf '%s  %s\n' 8fa8d3cf51e3cbecda006db3b69e553a3415d5b6ace5e3c3be70e34ead4e7645 "$XGW_INPUT_DIR/$archive" | sha256sum --strict -c -
tar -xf "$XGW_INPUT_DIR/$archive" -C "$work/src"
cd "$work/src"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest | tee "$out/OFFLINE.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/before.txt"
cmp "$out/before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
cat /proc/sys/kernel/random/boot_id >"$out/boot-id"
ip netns list >"$out/ns-before"
test ! -s "$out/ns-before"
df -h /tmp "$work" "$out"
focus() {
printf '%s  %s\n' 90f08c7de822cfcaf96e333935359524d2d2981ae74cf42d334117314f823f30 tests/run_unit_ci.sh | sha256sum --strict -c -
rc=0
start=$SECONDS
sudo -n /usr/bin/systemd-run --wait --pipe --collect --unit=xgw-mobile-archive \
    --uid="$(id -u)" --gid="$(id -g)" --working-directory="$work/src" \
    --property=KillMode=control-group --property=TimeoutStopSec=30s \
    --property=RuntimeMaxSec=490min --setenv=XGW_CI_QT_TIMEOUT=30m \
    /usr/bin/timeout -k 30s 480m /usr/bin/bash tests/run_unit_ci.sh "$TEST_PY" "$out/unit-qt" \
    >"$out/UNIT_QT.log" 2>&1 || rc=$?
printf 'UNIT_QT RC=%s seconds=%s\n' "$rc" "$((SECONDS-start))" | tee -a "$out/rc.log"
args=()
if [[ -f "$XGW_INPUT_DIR/baseline.xml" ]]; then
    args+=(--baseline "$XGW_INPUT_DIR/baseline.xml")
else
    echo BASELINE_JUNIT=BLOCKED | tee -a "$out/rc.log"
fi
for group in daemon dashboard archive access settings applier promotion; do
    if [[ -f "$XGW_INPUT_DIR/$group.xml" ]]; then
        args+=(--require-passed "$XGW_INPUT_DIR/$group.xml")
    else
        echo "R2_$group=BLOCKED" | tee -a "$out/rc.log"
    fi
done
summary_rc=0
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_ci_summary \
    "$out/unit-qt" "${args[@]}" >"$out/summary.json" || summary_rc=$?
printf 'UNIT_SUMMARY RC=%s\n' "$summary_rc" | tee -a "$out/rc.log"
compare_rc=0
PYTHONPATH=. /usr/bin/python3 -B -P - "$out" "$XGW_INPUT_DIR" <<'PY' >"$out/comparison.json" || compare_rc=$?
import json, sys
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
out, inputs = map(Path, sys.argv[1:])
summary = json.loads((out / "summary.json").read_text())
cases = read(out / "unit-qt/junit.xml", Path.cwd())
skips = {k for k, v in cases.items() if v["outcome"] == "skipped"}
groups = {
    "test_daemon_main": 74, "test_vpn_ui_dashboard": 97, "test_release_archive_gui": 73,
    "test_subscription_access": 55, "test_managed": 42, "test_applier": 37,
    "test_gui_qt": 61, "test_gui_pool_replies": 53, "test_vpn_ui_sidebar": 44,
    "test_gui_listing": 8, "test_gui_server_data": 10, "test_reality": 13,
    "test_engine": 34, "test_generator": 43, "test_panel": 267,
    "test_cli_commands": 73, "test_hotpath_optimizations": 8, "test_release_mobile_probe": 10,
}
counts = {module: sum(k.split("::")[0].split(".")[-1] == module and v["outcome"] == "passed"
                      for k, v in cases.items()) for module in groups}
delta = summary.get("baseline", {})
if delta:
    prior = read(inputs / "baseline.xml", Path.cwd())
    old_skips = {k for k, v in prior.items() if v["outcome"] == "skipped"}
    assert len(prior) == 6571 and len(old_skips) == 99
else:
    old_skips = set()
added = sorted(cases.keys() - prior.keys()) if delta else []
print(json.dumps(dict(counts=counts, total=len(cases), skips=len(skips), added=added,
    newly_skipped=sorted(skips - old_skips) if delta else None,
    restored=sorted(old_skips - skips) if delta else None), indent=2))
assert summary["ok"] and counts == groups
assert len(cases) == summary["total"]["passed"] + len(skips)
assert len(skips) <= 99
if delta:
    assert not skips - old_skips
    assert len(cases) == 6571 + len(added) and all(cases[k]["outcome"] == "passed" for k in added)
if summary.get("focus"):
    assert summary["focus"]["ok"]
PY
printf 'COMPARE RC=%s\n' "$compare_rc" | tee -a "$out/rc.log"
if [[ -d "$out/unit-qt" ]]; then
    (cd "$out" && sha256sum unit-qt/*.xml >JUNIT.sha256 && sha256sum --strict -c JUNIT.sha256)
fi
~~~

Требуются UNIT_QT, UNIT_SUMMARY и COMPARE с RC=0, 8 групп и сводный JUnit без дубликатов, coverage.xml, 6571 прежний случай, все добавленные случаи с PASS, отсутствие новых пропусков. Подтвердите 992 прежних случая и 10 новых проверок аудита. Для семи XML ожидаются 378 совпадений по полным именам с параметрами. В остальных группах сверьте поимённо сохранённые XML R2, если доступны. В случае расхождения приведите первую ошибку без приватных данных. При отсутствии хотя бы одного из семи XML или эталонного JUnit полная приёмка остаётся открытой.

## D. Поставка R2 и возврат на v0.2.0

Второй гость получает неизменённые архивы. Если они отсутствуют, выполните TARGET в отдельном изолированном госте по блоку с test_rc после проверки candidate.tar и окружения. Для DNS и RustDesk нужны Xray и обе базы. Для SYSTEM дополнительно нужны sing-box и systemd-nspawn. Сверьте версии пакетов до начала испытаний. Если отсутствует зависимость, отметьте зависимую фазу BLOCKED и сохраните остальные результаты. После любого отказа выполните E.

~~~bash
set -euo pipefail
PASS_ID=archive
umask 077
[[ "${XGW_RESULT_DIR:?}" = /* ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
TEST_PY="$HOME/dns-env/bin/python"
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
boot_id=$(cat /proc/sys/kernel/random/boot_id)
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw && ! -e /etc/xgw && ! -e /var/lib/xgw ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /var/tmp/xgw-qt-archive.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-mobile-archive-2026-12-27-48d4a69f-archive"
mkdir "$out"
ip netns list >"$work/ns-before"
test ! -s "$work/ns-before"
cat /proc/sys/kernel/random/boot_id >"$out/boot-id"
RELEASE_SHA256=2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
test "$(stat -c %s "$XGW_INPUT_DIR/upgrade.tar.gz")" = 2231692
printf '%s  %s\n' 8fa8d3cf51e3cbecda006db3b69e553a3415d5b6ace5e3c3be70e34ead4e7645 "$XGW_INPUT_DIR/candidate.tar" | sha256sum --strict -c -
printf '%s  %s\n' 3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8 "$XGW_INPUT_DIR/names" | sha256sum --strict -c -
printf '%s  %s\n' ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "$XGW_INPUT_DIR/baseline.tar.gz" | sha256sum --strict -c -
printf '%s  %s\n' "$RELEASE_SHA256" "$XGW_INPUT_DIR/upgrade.tar.gz" | sha256sum --strict -c -
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
test "$(stat -c %s "$XGW_INPUT_DIR/baseline.tar.gz")" = 2210773
mkdir -m 700 -- "$work/candidate" "$work/baseline" "$work/xray" "$work/sing-box"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
tar -xzf "$XGW_INPUT_DIR/baseline.tar.gz" -C "$work/baseline"
if [[ -f "$XGW_INPUT_DIR/xray" && -f "$XGW_INPUT_DIR/geoip.dat" && -f "$XGW_INPUT_DIR/geosite.dat" ]]; then
    install -m 0700 "$XGW_INPUT_DIR/xray" "$work/xray/xray"
    for geo in geoip.dat geosite.dat; do
        install -m 0600 "$XGW_INPUT_DIR/$geo" "$work/xray/$geo"
        cmp "$XGW_INPUT_DIR/$geo" "$work/xray/$geo"
    done
fi
if [[ -f "$XGW_INPUT_DIR/sing-box" ]]; then
    install -m 0700 "$XGW_INPUT_DIR/sing-box" "$work/sing-box/sing-box"
fi
cd "$work/candidate"
mapfile -t changes <"$XGW_INPUT_DIR/names"
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$XGW_INPUT_DIR/baseline.tar.gz" --previous-sha256 ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 \
    --archive "$XGW_INPUT_DIR/upgrade.tar.gz" --sha256 "$RELEASE_SHA256" \
    --source "$work/candidate" "${changes[@]}" | tee "$work/DELTA.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=38' "$work/DELTA.log"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/PACKAGES.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/before.txt"
cmp "$out/before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
test_rc=0
PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 15m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    --junitxml="$work/TARGET.xml" tests/test_noble_stand_cleanup.py tests/test_noble_vm_shutdown.py \
    tests/test_release_panel_snapshot.py tests/test_release_web_rollback.py \
    tests/test_release_selective_probe.py \
    tests/test_release_pool_replies_probe.py tests/test_release_mobile_probe.py \
    2>&1 | tee "$work/TARGET.log" || test_rc=$?
printf 'TARGET RC=%s\n' "$test_rc"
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
assert stamps["baseline"] == "567839ff1b755248" and stamps["payload"] != stamps["baseline"]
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
rd_rc=BLOCKED
dns_rc=BLOCKED
if [[ -x "$work/xray/xray" ]]; then
dns_rc=0
payload="$work/payload/xgw"
test ! -e "$payload/tests"
mkdir "$payload/tests"
cp -R tests/stand "$payload/tests/"
install -m 0400 tests/ports.py tests/conftest.py "$payload/tests/"
cmp tests/stand/test_stand_dns_protection.py "$payload/tests/stand/test_stand_dns_protection.py"
test -f "$payload/src/xgw/__main__.py"
(
    cd "$payload" || exit 1
    sudo -n /usr/bin/timeout -k 20s 12m /usr/bin/env \
        PATH=/usr/sbin:/usr/bin:/sbin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "PYTHONPATH=$payload:$payload/src:$payload/tests" "XGW_XRAY_BIN=$work/xray/xray" \
        "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -v -s -ra --tb=short \
        --basetemp="$work/dnstmp" --junitxml="$work/ARCHIVE_DNS-raw.xml" \
        tests/stand/test_stand_dns_protection.py
) >"$work/ARCHIVE_DNS.log" 2>&1 || dns_rc=$?
if [[ -f "$work/ARCHIVE_DNS-raw.xml" ]]; then
    sudo -n cat "$work/ARCHIVE_DNS-raw.xml" >"$work/ARCHIVE_DNS.xml"
fi
grep -oE 'DNS_STAGE=[[:alpha:]]+ PLAIN_53=[0-9]+' "$work/ARCHIVE_DNS.log" \
    >"$work/stages.txt" || :
diff - "$work/stages.txt" <<'MARKERS' || dns_rc=1
DNS_STAGE=online PLAIN_53=0
DNS_STAGE=offline PLAIN_53=0
DNS_STAGE=stopped PLAIN_53=0
DNS_STAGE=disabled PLAIN_53=0
MARKERS
if [[ -f "$work/ARCHIVE_DNS.xml" ]]; then
    PYTHONPATH=. /usr/bin/python3 -B -P - "$work/ARCHIVE_DNS.xml" <<'PY' || dns_rc=1
import sys
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
cases = read(Path(sys.argv[1]), Path.cwd())
assert len(cases) == 1
name, = cases
assert name.endswith("test_stand_dns_protection::test_strict_lan_dns_uses_doh_and_never_falls_back_to_port_53")
assert cases[name]["outcome"] == "passed"
PY
else
    dns_rc=1
fi
printf 'ARCHIVE_DNS RC=%s\n' "$dns_rc"
ip netns list >"$work/dns-netns-after"
diff -u "$work/ns-before" "$work/dns-netns-after"
rd_rc=0
cmp tests/stand/test_stand_rustdesk.py "$payload/tests/stand/test_stand_rustdesk.py"
(
    cd "$payload" || exit 1
    sudo -n /usr/bin/timeout -k 20s 12m /usr/bin/env \
        PATH=/usr/sbin:/usr/bin:/sbin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "PYTHONPATH=$payload:$payload/src:$payload/tests" "XGW_XRAY_BIN=$work/xray/xray" \
        "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -v -s -ra --tb=short \
        --basetemp="$work/rdtmp" --junitxml="$work/ARCHIVE_RUSTDESK-raw.xml" \
        tests/stand/test_stand_rustdesk.py
) >"$work/ARCHIVE_RUSTDESK.log" 2>&1 || rd_rc=$?
if [[ -f "$work/ARCHIVE_RUSTDESK-raw.xml" ]]; then
    sudo -n cat "$work/ARCHIVE_RUSTDESK-raw.xml" >"$work/ARCHIVE_RUSTDESK.xml"
    PYTHONPATH=. /usr/bin/python3 -B -P - "$work/ARCHIVE_RUSTDESK.xml" <<'PY' || rd_rc=1
import sys
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
cases = read(Path(sys.argv[1]), Path.cwd())
assert len(cases) == 2 and all(r["outcome"] == "passed" for r in cases.values())
assert {name.split("::")[-1] for name in cases} == {
    f"test_service_ports_and_neighbor_have_opposite_routes[{value}]" for value in (False, True)}
PY
else
    rd_rc=1
fi
fi
printf 'ARCHIVE_RUSTDESK RC=%s\n' "$rd_rc"
ip netns list >"$work/rd-netns-after"
diff -u "$work/ns-before" "$work/rd-netns-after"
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
machine_root="/var/lib/xgw-qt-archive.${work##*.}"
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
    XGW_TEST_RELEASE_POOL_REPLIES=1 XGW_TEST_RELEASE_MOBILE_GROUP=1 \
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
    --selective-routes --pool-replies --mobile-group \
    --log "$work/SYSTEM.log" --inputs "$XGW_INPUT_DIR" \
    --baseline-sha256 ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 \
    --upgrade-sha256 "$RELEASE_SHA256" \
    --baseline-stamp 567839ff1b755248 --upgrade-stamp "$upgrade_stamp" \
    2>&1 | tee "$work/AUDIT.log" || audit_rc=$?
fi
printf 'AUDIT RC=%s\n' "$audit_rc"
fi
for output in ARCHIVE_RUSTDESK.xml ARCHIVE_RUSTDESK.log ARCHIVE_DNS.xml ARCHIVE_DNS.log stages.txt TARGET.xml ARCHIVE_QT.xml ARCHIVE_QT.log SYSTEM.xml SYSTEM.log TARGET.log AUDIT.log CLEANUP-AFTER.json; do
    if [[ -s "$work/$output" ]]; then sha256sum -- "$work/$output"; fi
done
[[ "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)" ]]
printf 'BOOT_ID_SAME=1\n'
printf 'ARCHIVE_RUSTDESK RC=%s ARCHIVE_DNS RC=%s TARGET RC=%s ARCHIVE_QT RC=%s SYSTEM RC=%s CLEANUP RC=%s AUDIT RC=%s STAMPS RC=%s\n' \
    "$rd_rc" "$dns_rc" "$test_rc" "$qt_rc" "$system_rc" "$cleanup_rc" "$audit_rc" "$stamp_rc" | tee "$out/rc.log"
~~~

Требуются 766 элементов и 38 точных замен, TARGET 91/91, ARCHIVE_QT 53/53, ARCHIVE_DNS 1/1 с четырьмя PLAIN_53=0, ARCHIVE_RUSTDESK 2/2 и SYSTEM 1/1. Параметры маршрутизации проверяются в локальном стенде. Сверьте через AUDIT 636 установленных файлов по манифесту каждого этапа, 96 HTTP-ответов, 272 хеша файлов, 11 отказов, 16 снимков панели и сохранность БД. Проверить выход через подписку sing-box, политику YouTube, фильтр Qt, сохранность пользовательских данных, обычное восстановление и возврат локальных unit-файлов. Проверьте метку MOBILE_GROUP=16. Для FRESH и UPGRADE ожидается LOCKED и точный отпечаток Qt из временной установки. Для PREVIOUS, всех отказов, RESTORE и LOCAL_RESTORE ожидается V020 и `567839ff1b755248`. В каждом случае сверяются ключи ответа панели и поведение установленной модели с синтетическим псевдонимом из второй подписки.

## E. Сохранение и выключение

Выполните для каждой VM даже при отказе. Зафиксируйте целостность входов, отсутствие новых сетевых пространств имён, остающихся дочерних процессов, служб XGW и следов установки в самой VM. Сохраните локально первые ошибки и все результаты. Если наблюдатель очистки вернул ошибку, зафиксируйте её, завершите гостя штатно и проверьте выход QEMU. До выхода не изменяйте оверлей и не монтируйте диск результатов на хосте.

~~~bash
set +e
[[ ${PASS_ID:?} =~ ^(ci|archive)$ ]]
if [[ $PASS_ID = archive ]]; then
    for file in "$work"/*.log "$work"/*.json "$work"/*.xml "$work"/stages.txt; do
        if [[ -f "$file" && -r "$file" && ! -L "$file" ]]; then cp -- "$file" "$out/"; fi
    done
fi
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw && ! -e /etc/xgw && ! -e /var/lib/xgw ]]
printf 'GUEST_INSTALL_ABSENT RC=%s\n' "$?" | tee -a "$out/rc.log"
systemctl is-active xgw xgw-xray xgw-singbox >"$out/services.txt"
! grep -Eq '^(active|activating|deactivating|reloading)
ip netns list >"$out/ns-after"
test ! -s "$out/ns-after"
printf 'NETNS_EMPTY RC=%s\n' "$?" | tee -a "$out/rc.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/after.txt"
cmp "$out/before.txt" "$out/after.txt"
printf 'ENVIRONMENT RC=%s\n' "$?" | tee -a "$out/rc.log"
test "$(cat "$out/boot-id")" = "$(cat /proc/sys/kernel/random/boot_id)"
printf 'BOOT_ID_SAME RC=%s\n' "$?" | tee -a "$out/rc.log"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
printf 'INPUTS RC=%s\n' "$?" | tee -a "$out/rc.log"
(
    set -e
    cd "$out"
    shopt -s nullglob
    sha256sum ./*.xml ./*.log ./*.txt ./*.json ./unit-qt/*.xml ./stages.txt >results.sha256
    if [[ -f JUNIT.sha256 ]]; then sha256sum JUNIT.sha256 >>results.sha256; fi
    sha256sum --strict -c results.sha256
)
echo "RESULTS RC=$?"
sync
sudo -n systemctl poweroff
~~~

На хосте задайте PASS_ID, QEMU_RC и XGW_SERIAL_LOG для завершившейся VM. Повторите для каждой. Проверьте results.sha256 и JUNIT.sha256 на извлечённом диске результатов. Убедитесь, что boot-id запусков отличаются, и отметьте только результат сравнения.

~~~bash
set -euo pipefail
[[ $EUID != 0 && ${PASS_ID:?} =~ ^(ci|archive)$ && ${QEMU_RC:?} =~ ^[0-9]+$ ]]
[[ ${XGW_SERIAL_LOG:?} = /* && -f "$XGW_SERIAL_LOG" ]]
check_rc=0
qemu-img check -f qcow2 "$pin/$PASS_ID/trial.qcow2" || check_rc=$?
/usr/bin/python3 -I -B "$pin/src/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$check_rc" \
    | tee "$pin/$PASS_ID/SHUTDOWN.json"
sha256sum --strict -c "$pin/image.sha256" "$pin/cache.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
(cd "$pin/release-input" && sha256sum --strict -c sources.sha256)
~~~

## F. Отчёт

Одним коммитом в `docs/thinkcentre-updates` добавьте только `docs/reports/p1-mobile-archive-2026-12-27-48d4a69f.{md,json}` при любом исходе. Начните JSON с полей identity.json. Укажите версии, UTC начала и окончания каждой фазы, оба завершения QEMU, итог и полные SHA-256 входов, манифестов, XML и журналов. Храните исходные файлы локально. Не публикуйте параметры доступа, адреса, настройки, пути пользователя, имена подписок и содержимое БД.

В outcomes отразите PIN, TREE, TARGET_HEADS, INPUTS, UNIT_QT, UNIT_SUMMARY, COMPARE, ARCHIVE_DELTA, STAMPS, TARGET, ARCHIVE_QT, ARCHIVE_DNS, ARCHIVE_RUSTDESK, SYSTEM, MOBILE_GROUP, AUDIT, CLEANUP, SHUTDOWN_CI, SHUTDOWN_ARCHIVE и OVERALL. Для каждого этапа укажите RC, число проверок и первую ошибку либо причину блокировки. Включите число проверенных исходных и новых тестов, совпадение 378 имён, все изменения пропусков, 16 меток политики и оба отпечатка Qt. Отдельно укажите состояние ядра, БД и служб в стенде, контроль хешей на всех этапах, результаты отказов и восстановления. При отсутствии результата используйте null и объясните причину. Отдельно зафиксируйте NATIVE_BUILD=NOT_RUN, HOST_READY=BLOCKED, APPLY=SKIPPED, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN и install_possible=false. PASS только при прохождении всех обязательных фаз в обеих VM. Сохраните архив R2 для последующей нативной проверки.
 "$out/services.txt"
printf 'SERVICES_IDLE RC=%s\n' "$?" | tee -a "$out/rc.log"
ip netns list >"$out/ns-after"
test ! -s "$out/ns-after"
printf 'NETNS_EMPTY RC=%s\n' "$?" | tee -a "$out/rc.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/after.txt"
cmp "$out/before.txt" "$out/after.txt"
printf 'ENVIRONMENT RC=%s\n' "$?" | tee -a "$out/rc.log"
test "$(cat "$out/boot-id")" = "$(cat /proc/sys/kernel/random/boot_id)"
printf 'BOOT_ID_SAME RC=%s\n' "$?" | tee -a "$out/rc.log"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
printf 'INPUTS RC=%s\n' "$?" | tee -a "$out/rc.log"
(
    set -e
    cd "$out"
    shopt -s nullglob
    sha256sum ./*.xml ./*.log ./*.txt ./*.json ./unit-qt/*.xml ./stages.txt >results.sha256
    if [[ -f JUNIT.sha256 ]]; then sha256sum JUNIT.sha256 >>results.sha256; fi
    sha256sum --strict -c results.sha256
)
echo "RESULTS RC=$?"
sync
sudo -n systemctl poweroff
~~~

На хосте задайте PASS_ID, QEMU_RC и XGW_SERIAL_LOG для завершившейся VM. Повторите для каждой. Проверьте results.sha256 и JUNIT.sha256 на извлечённом диске результатов. Убедитесь, что boot-id запусков отличаются, и отметьте только результат сравнения.

~~~bash
set -euo pipefail
[[ $EUID != 0 && ${PASS_ID:?} =~ ^(ci|archive)$ && ${QEMU_RC:?} =~ ^[0-9]+$ ]]
[[ ${XGW_SERIAL_LOG:?} = /* && -f "$XGW_SERIAL_LOG" ]]
check_rc=0
qemu-img check -f qcow2 "$pin/$PASS_ID/trial.qcow2" || check_rc=$?
/usr/bin/python3 -I -B "$pin/src/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$check_rc" \
    | tee "$pin/$PASS_ID/SHUTDOWN.json"
sha256sum --strict -c "$pin/image.sha256" "$pin/cache.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
(cd "$pin/release-input" && sha256sum --strict -c sources.sha256)
~~~

## F. Отчёт

Одним коммитом в `docs/thinkcentre-updates` добавьте только `docs/reports/p1-mobile-archive-2026-12-27-48d4a69f.{md,json}` при любом исходе. Начните JSON с полей identity.json. Укажите версии, UTC начала и окончания каждой фазы, оба завершения QEMU, итог и полные SHA-256 входов, манифестов, XML и журналов. Храните исходные файлы локально. Не публикуйте параметры доступа, адреса, настройки, пути пользователя, имена подписок и содержимое БД.

В outcomes отразите PIN, TREE, TARGET_HEADS, INPUTS, UNIT_QT, UNIT_SUMMARY, COMPARE, ARCHIVE_DELTA, STAMPS, TARGET, ARCHIVE_QT, ARCHIVE_DNS, ARCHIVE_RUSTDESK, SYSTEM, MOBILE_GROUP, AUDIT, CLEANUP, SHUTDOWN_CI, SHUTDOWN_ARCHIVE и OVERALL. Для каждого этапа укажите RC, число проверок и первую ошибку либо причину блокировки. Включите число проверенных исходных и новых тестов, совпадение 378 имён, все изменения пропусков, 16 меток политики и оба отпечатка Qt. Отдельно укажите состояние ядра, БД и служб в стенде, контроль хешей на всех этапах, результаты отказов и восстановления. При отсутствии результата используйте null и объясните причину. Отдельно зафиксируйте NATIVE_BUILD=NOT_RUN, HOST_READY=BLOCKED, APPLY=SKIPPED, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN и install_possible=false. PASS только при прохождении всех обязательных фаз в обеих VM. Сохраните архив R2 для последующей нативной проверки.
