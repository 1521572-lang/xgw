# ThinkCentre · P1 · Нативный архив мобильной группы и сверка полного прогона

**Flash · одно задание `p1-mobile-native-2026-12-27-4a2b6445` · 27 декабря 2026 года.**

[Отчёт по VM](https://github.com/1521572-lang/xgw/blob/475faa044ada2cda8995bdf90293ab11a609ba2b/docs/reports/p1-mobile-archive-2026-12-27-48d4a69f.md) подтвердил установку, обновление и два варианта возврата. В полной регрессии из 180 новых случаев прошли 179. Проверка восстановления браузерного кеша пропущена при отсутствии qemu-img. Скрипт COMPARE завершился с RC=1. Закройте расхождение отдельным прогоном этого случая на прежнем коде, с оригинальными XML. Независимо от него проверьте нативное воспроизведение архива R2.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/4a2b644533651a0f0c4e22b2bdc34f15b43c5f96) | `4a2b644533651a0f0c4e22b2bdc34f15b43c5f96` |
| Родитель и основа бандла | `48d4a69f7a47e5c84da0aff166d28004309f56e2` |
| Ref | `refs/heads/codex/mobile-native-20261227` |
| SHA-256 бандла | `c41a2dc102a5211f6643c5d049c4fe2584d836c53750f29a102849f8ba57f748` |
| candidate.tar | `990807fc5e9333a9a4283266a91865d1c9c3b51161196f91e82256b61d5be3df` |
| parent.tar | `8fa8d3cf51e3cbecda006db3b69e553a3415d5b6ace5e3c3be70e34ead4e7645` |
| Отчёт и ТЗ | `475faa044ada2cda8995bdf90293ab11a609ba2b` / `c89633866965ca3c416fd6e250bc701d082c3757` |
| Архив R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Нативный кеш | `9e2d43bcd8d7648729752fa2e624312f5fbc984e918f64df62f88b3a372087e6` / `90413a232ef846f762700cb37c219416b306df8fce62ce27b1c60a629d495e19` |
| Контрольный и полный JUnit | `b38ec7bdd484098f742727bb6274ab06f1b38358150a0f7c89adfc7fa0158448` / `3fb1295de7e1360b25d9c4b10b3a10d734c05fe4b28d4628dacbfa2e4312f791` |

**Границы.** На хосте только Git, сверка файлов и управление одноразовыми VM. Все запуски тестов и сборок внутри гостей Ubuntu 24.04 amd64, с одним loopback и без общих каталогов. Не читать рабочие конфигурацию, подписки, БД, журналы и службы. Без установки XGW, изменения маршрутов, хостового sudo, проб публичных серверов, слияния, публикации двоичных файлов, релиза или удалённого CI. Сначала точная команда с sudo -n только в госте, при необходимости запросите пароль в его окне. Не повторять весь Unit and Qt, системный откат, браузеры или сетевые тесты. Сохраните первое свидетельство и выполните независимые этапы при отказе.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=4a2b644533651a0f0c4e22b2bdc34f15b43c5f96
parent=48d4a69f7a47e5c84da0aff166d28004309f56e2
base=48d4a69f7a47e5c84da0aff166d28004309f56e2
ref=refs/heads/codex/mobile-native-20261227
prev=475faa044ada2cda8995bdf90293ab11a609ba2b
prior=c89633866965ca3c416fd6e250bc701d082c3757
pair=docs/reports/p1-mobile-archive-2026-12-27-48d4a69f
card=docs/handoff/P1-MOBILE-NATIVE-THINKCENTRE-2026-12-27.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-native.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-choices.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = 487e6a02474ccfa3b5ebcd40bc948ad823c7b1a3
test "$(git rev-parse "$prev^^")" = "$prior"
test "$(git rev-parse "$prev^^^")" = 359730283e1b5ed9e78252677b28d2207998e72b
for f in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$f")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-MOBILE-ARCHIVE-THINKCENTRE-2026-12-27.md" | sha256sum | grep -Fx '3a6dd0a5506bcf9241f2eadf125ac3108ad4548e5abe19553674a814231907c0  -'
git show "$prior:docs/handoff/artifacts/xgw-p1-mobile-archive.bundle" | sha256sum | grep -Fx 'f075dfc876d10b086ae086f8c9e1ebe4736798ad4a6e3239f7f631eb42787397  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx 'dc651dfdc10f85a938ef5673e4c77992586fff1375e9f76c4b8f219ae8532d0a  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
c41a2dc102a5211f6643c5d049c4fe2584d836c53750f29a102849f8ba57f748  code.bundle
2d566da40095bdabf67210199b88d57f97e054a29fb8e583ec9bd1e0363db4b4  previous.json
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
test "$(git log -1 --format=%H "$prev" -- docs/reports/p1-subscription-native-archive-2026-12-27-81a2ef1a.json)" = 179b380c2f2f1840126dfe81fc2de2caa7b8622f
git show "$prev:docs/reports/p1-subscription-native-archive-2026-12-27-81a2ef1a.json" >"$pin/native.json"
printf '%s  %s\n' 8d527d097fa1854b6bca065b8a2698b31bbd54dd8a35040b81a714dbf42b4eb6 "$pin/native.json" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin/control.tar" "$target"
printf '%s  %s\n' e664a2eafec9d50f5c882b43b022ee7794de881835997f8252117470da2b76a8 "$pin/control.tar" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
printf '%s  %s\n' 8fa8d3cf51e3cbecda006db3b69e553a3415d5b6ace5e3c3be70e34ead4e7645 "$pin/parent.tar" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
git diff --name-only "$base" "$code" >"$pin/files"
git diff --exit-code "$base" "$code" -- "${ship[@]}"
test "$(wc -l <"$pin/files")" -eq 4
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
(cd "$pin" && sha256sum --strict -c - <<'PINS'
990807fc5e9333a9a4283266a91865d1c9c3b51161196f91e82256b61d5be3df  candidate.tar
92107279dd8ebd0a7fdcc7c50788216c77c8ccfc2e15cffcc59b214798020145  files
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
assert old["job_id"] == "p1-mobile-archive-2026-12-27-48d4a69f" and old["candidate"] == parent == base
assert old["task_sha"] == "c89633866965ca3c416fd6e250bc701d082c3757" and old["card_sha256"] == "3a6dd0a5506bcf9241f2eadf125ac3108ad4548e5abe19553674a814231907c0"
assert old["bundle_sha256"] == "f075dfc876d10b086ae086f8c9e1ebe4736798ad4a6e3239f7f631eb42787397" and old["candidate_tar_sha256"] == "8fa8d3cf51e3cbecda006db3b69e553a3415d5b6ace5e3c3be70e34ead4e7645"
assert old["archive_sha256"] == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e" and old["names_sha256"] == "3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8"
assert old["status"] == "PASS" and old["unit_qt"]["tests"] == 6751
assert old["unit_qt"]["passed"] == 6651 and old["unit_qt"]["skipped"] == 100
assert old["unit_summary"]["focus"]["cases"] == 378 and old["unit_summary"]["focus"]["ok"]
assert old["compare"]["harness_rc"] == 1 and old["compare"]["added_passed"] == 179
assert old["compare"]["new_skips"] == [
    "tests.test_subscription_browser_recovery::test_rebuild_uses_accepted_base_in_new_directory"]
assert old["inputs"]["c"]["baseline.xml"] == "b38ec7bdd484098f742727bb6274ab06f1b38358150a0f7c89adfc7fa0158448"
assert old["artifacts"]["ci_junit"] == "3fb1295de7e1360b25d9c4b10b3a10d734c05fe4b28d4628dacbfa2e4312f791"
assert old["archive_delta"]["members"] == 766 and old["archive_delta"]["changed"] == 38
assert old["mobile_group"]["markers"] == 16 and old["system"]["local_restore"]
assert old["system"]["restore"] and old["system"]["rejected_states"] == 11
assert old["stamps"]["upgrade_stamp"] == "0ca812dfc4852181"
assert old["outcomes"]["HOST_READY"] == "BLOCKED" and old["outcomes"]["APPLY"] == "SKIPPED"
for phase in ("TARGET", "ARCHIVE_DNS", "ARCHIVE_RUSTDESK", "ARCHIVE_QT",
              "SYSTEM", "MOBILE_GROUP", "AUDIT", "CLEANUP", "SHUTDOWN_CI", "SHUTDOWN_ARCHIVE"):
    assert old["outcomes"][phase] == "PASS"
tree = json.loads(read("tree.json"))
assert tree["candidate"] == code and tree["accepted"] == parent and tree["ok"] is True
assert tree["accepted_history"] == dict(target=base, target_only=0, candidate_only=1)
assert tree["targets"] == [dict(target="30bff0adb238e87b833bdc267fc7cb5741235d5e", target_only=0, candidate_only=62)]
assert len(read("names").splitlines()) == 38
assert tree["release_inputs"] == dict(accepted_count=710, candidate_count=710,
    added=[], removed=[], changed=[])
print(json.dumps(dict(schema=1, job_id="p1-mobile-native-2026-12-27-4a2b6445", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="8fa8d3cf51e3cbecda006db3b69e553a3415d5b6ace5e3c3be70e34ead4e7645", prior_report_sha="475faa044ada2cda8995bdf90293ab11a609ba2b", prior_task_sha="c89633866965ca3c416fd6e250bc701d082c3757",
    prior_report_md_sha256="dc651dfdc10f85a938ef5673e4c77992586fff1375e9f76c4b8f219ae8532d0a", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), archive_sha256="2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e", names_sha256=digest("names"),
    tree_sha256=digest("tree.json")), indent=2))
PY
cat "$pin/identity.json"
~~~

Ожидается TREE=PASS с нулевой дельтой поставки и 38 изменениями относительно v0.2.0. При расхождении SHA, родителя, цели или дерева прекратить проверку этого кандидата. Сохраните identity.json, tree.json, heads и names.

В отчёте 475faa04 в имени integration указан месяц 11. Список refs для refs/heads/codex/mobile-archive-20261227, main и integration/proton-ui-20261211 даёт SHA-256 `f135349a0796067d15ff0f9c55d5c502b14c25c2fafe8223b50d954bc2150e1e`, как в исходном отчёте. В текущем задании сверяйте refs/heads/integration/proton-ui-20261211 с main. Сохраните фактические строки из heads.

## B. Входы и проверенные образы

Задайте абсолютные XGW_CI_BASELINE_XML и XGW_CI_FULL_XML для исходной регрессии 7fafb84c и полного прогона 475faa04. Укажите XGW_BASELINE_ARCHIVE и XGW_R2_ARCHIVE для сохранённых архивов. Пара XGW_NATIVE_CACHE из [отчёта о нативной сборке](https://github.com/1521572-lang/xgw/blob/179b380c2f2f1840126dfe81fc2de2caa7b8622f/docs/reports/p1-subscription-native-archive-2026-12-27-81a2ef1a.md) содержит native-base.qcow2 и native-base.json. XGW_QT_CACHE указывает на принятый кеш Unit and Qt. Сохраните оба образа только для чтения. Если нет нужного входа, отметьте зависимую фазу BLOCKED, при неверном хеше FAIL. Запускайте только гостя с проверенным образом. Для обоих оверлеев используйте разные каталоги, instance-id, журналы и диски результатов.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 ]]
mkdir "$pin/qa-in" "$pin/native-in"
install -m 0400 "$pin/candidate.tar" "$pin/parent.tar" "$pin/qa-in/"
install -m 0400 "$pin/candidate.tar" "$pin/control.tar" "$pin/names" "$pin/native-in/"
pin_file() {
    local src=$1 dest=$2 sha=$3
    if [[ -z "$src" || ! -f "$src" ]]; then
        printf '%s=BLOCKED\n' "${dest##*/}"
    elif [[ "$src" = /* && ! -L "$src" ]] &&
        printf '%s  %s\n' "$sha" "$src" | sha256sum --strict --status -c -; then
        install -m 0400 "$src" "$dest"
        printf '%s=PASS\n' "${dest##*/}"
    else
        printf '%s=FAIL\n' "${dest##*/}"
    fi
}
pin_file "${XGW_CI_BASELINE_XML:-}" "$pin/qa-in/baseline.xml" b38ec7bdd484098f742727bb6274ab06f1b38358150a0f7c89adfc7fa0158448
pin_file "${XGW_CI_FULL_XML:-}" "$pin/qa-in/full.xml" 3fb1295de7e1360b25d9c4b10b3a10d734c05fe4b28d4628dacbfa2e4312f791
pin_file "${XGW_BASELINE_ARCHIVE:-}" "$pin/native-in/baseline.tar.gz" ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236
pin_file "${XGW_R2_ARCHIVE:-}" "$pin/native-in/rehearsal.tar.gz" 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
for folder in "$pin/qa-in" "$pin/native-in"; do
    (cd "$folder" && sha256sum -- * >sources.sha256 && sha256sum --strict -c sources.sha256)
done
sha256sum "$pin/qa-in/sources.sha256" "$pin/native-in/sources.sha256"
cd "$pin/src"
~~~

Выполните каждый из двух блоков независимо. Для QA подготовьте оверлей из проверенного кеша Qt.

~~~bash
[[ ${XGW_QT_CACHE:?} = /* ]]
printf '%s  %s\n' \
    56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b "$XGW_QT_CACHE/unit-qt-base.qcow2" \
    db7ddd3ea7621ec81230405f88ba978b2344ae64507b63c5379684fa87e9be8c "$XGW_QT_CACHE/unit-qt-base.json" \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_QT_CACHE/unit-qt-environment.txt" >"$pin/qa-cache.sha256"
sha256sum --strict -c "$pin/qa-cache.sha256"
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
    --cache "$XGW_QT_CACHE" --work "$pin/qa" \
    --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    --image-sha256 56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b \
    --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89
~~~

Для нативной сборки используйте тот же готовый кеш, что в 179b380c. Не ставьте компилятор на хост и не меняйте пакеты нативного гостя.

~~~bash
[[ ${XGW_NATIVE_CACHE:?} = /* ]]
printf '%s  %s\n' \
    9e2d43bcd8d7648729752fa2e624312f5fbc984e918f64df62f88b3a372087e6 "$XGW_NATIVE_CACHE/native-base.qcow2" \
    90413a232ef846f762700cb37c219416b306df8fce62ce27b1c60a629d495e19 "$XGW_NATIVE_CACHE/native-base.json" >"$pin/native-cache.sha256"
sha256sum --strict -c "$pin/native-cache.sha256"
PYTHONPATH=. /usr/bin/python3 -B -P - "$XGW_NATIVE_CACHE" "$pin/native" <<'PY'
import json, sys
from pathlib import Path
from docs.helpers.noble_image_cache import create_overlay
cache, work = map(Path, sys.argv[1:])
meta = json.loads((cache / "native-base.json").read_text())
assert meta["schema"] == 1 and meta["snapshot"] == "20261220T150000Z"
assert meta["accepted_sha256"] == "b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747"
assert meta["image_sha256"] == "9e2d43bcd8d7648729752fa2e624312f5fbc984e918f64df62f88b3a372087e6"
create_overlay(cache / "native-base.qcow2", meta["image_sha256"], work)
PY
~~~

Для каждой VM используйте KVM, 4 vCPU, 4096 МБ. Для измерений строго `-nic none`, без общих каталогов, входной диск readonly=on, ro,noatime. В каждой VM задайте абсолютные XGW_INPUT_DIR и XGW_RESULT_DIR. Сверьте SHA-256 sources.sha256 с B. Для QA используйте qa-in, для нативной сборки native-in. Если нативного кеша нет, отметьте NATIVE_BUILD=BLOCKED и выполните QA. При любом результате сохраните свидетельства по E.

## C. Пропущенный случай и контракты

Для проверки нужен qemu-img. В QA-оверлее без подключённых входов и результатов проверьте наличие qemu-img. При отсутствии установите пакет qemu-utils из штатных подписанных репозиториев Ubuntu в отдельном подготовительном сеансе этого оверлея. Только в нём допускается временный сетевой адаптер без проброса портов. Сначала убедитесь, что это одноразовая QA-VM, выполните `sudo -n apt-get update` и `sudo -n apt-get install --no-install-recommends qemu-utils`. Зафиксируйте версию пакета и штатное выключение. Перезапустите оверлей с отключённой сетью, новым instance-id и проверенными входами. Если qemu-img недоступен, выполните контракты и отметьте только RETRY и COMPARE как BLOCKED.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
inputs=$XGW_INPUT_DIR
(cd "$inputs" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' 990807fc5e9333a9a4283266a91865d1c9c3b51161196f91e82256b61d5be3df "$inputs/candidate.tar" \
    8fa8d3cf51e3cbecda006db3b69e553a3415d5b6ace5e3c3be70e34ead4e7645 "$inputs/parent.tar" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-qa.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-mobile-native-2026-12-27-4a2b6445-qa"
mkdir "$out" "$work/src" "$work/parent"
tar -xf "$inputs/candidate.tar" -C "$work/src"
tar -xf "$inputs/parent.tar" -C "$work/parent"
cd "$work/src"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest >"$out/OFFLINE.log" 2>&1
cat /proc/sys/kernel/random/boot_id >"$out/boot-id"
ip netns list >"$out/ns-before"
test ! -s "$out/ns-before"
dpkg-query -W -f='${binary:Package} ${Version}\n' | LC_ALL=C sort >"$out/before.txt"
test_py="$HOME/dns-env/bin/python"
test -x "$test_py"
: >"$out/rc.log"
run_tests() {
    local name=$1 source=$2 rc=0
    shift 2
    mkdir -m 700 "$work/$name" "$work/$name/tmp" "$work/$name/home"
    (
        cd "$source" || exit 1
        env -i HOME="$work/$name/home" TMPDIR="$work/$name/tmp" PATH=/usr/bin:/bin \
            LANG=C.UTF-8 PYTHONPATH=.:src:tests XGW_ROOT="$work/$name/root" \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 15s 10m "$test_py" -B -P -m pytest \
            -o addopts= -p no:cacheprovider -ra --tb=short --junitxml="$out/$name.xml" "$@"
    ) >"$out/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc" | tee -a "$out/rc.log"
}
run_tests CONTRACTS "$work/src" tests/test_release_native_audit.py \
    tests/test_release_archive_delta.py tests/test_release_mobile_regression.py
if [[ -x /usr/bin/qemu-img ]]; then
    /usr/bin/qemu-img --version >"$out/qemu-img.txt"
    run_tests RETRY "$work/parent" \
        tests/test_subscription_browser_recovery.py::test_rebuild_uses_accepted_base_in_new_directory
else
    echo RETRY=BLOCKED | tee -a "$out/rc.log"
fi
if [[ -f "$inputs/baseline.xml" && -f "$inputs/full.xml" && -f "$out/RETRY.xml" ]]; then
    rc=0
    PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_mobile_regression \
        --baseline "$inputs/baseline.xml" --full "$inputs/full.xml" --retry "$out/RETRY.xml" \
        >"$out/comparison.json" || rc=$?
    printf 'COMPARE RC=%s\n' "$rc" | tee -a "$out/rc.log"
    cat "$out/comparison.json"
else
    echo COMPARE=BLOCKED | tee -a "$out/rc.log"
fi
~~~

Ожидаются 42/42 контракта, из них 17 для нативного аудита, 17 для сравнения архивов и 8 для сверки JUnit. RETRY должен дать ровно один PASS с точным именем. Укажите причину исходного пропуска из full.xml и версию qemu-img. COMPARE должен подтвердить 6571 прежний случай, 6751 в полном прогоне, 100 пропусков, 179 новых успешных случаев и единственный новый пропуск с успешным повтором. Сохраните исходные XML без правки. Отдельно запишите RC=1 первоначальной сверки и результат новой.

## D. Нативная сборка в офлайн-госте

Внутри нативной VM, Bash от обычного пользователя. Архивы для сравнения лежат на носителе только для чтения. Каждая сборка получает свою распаковку исходников, HOME, TMPDIR и пустой выходной каталог. Все три используют неизменённый packaging/build_release.py, который компилирует нативный компонент, проверяет комплект и запуск CLI из архива. Не используйте release_repack для сборки и не копируйте готовые компоненты.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 ]]
[[ ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
inputs=$XGW_INPUT_DIR
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /var/lib/xgw && ! -e /usr/local/bin/xgw ]]
(cd "$inputs" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' 990807fc5e9333a9a4283266a91865d1c9c3b51161196f91e82256b61d5be3df "$inputs/candidate.tar" \
    e664a2eafec9d50f5c882b43b022ee7794de881835997f8252117470da2b76a8 "$inputs/control.tar" | sha256sum --strict -c -
printf '%s  %s\n' 3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8 "$inputs/names" | sha256sum --strict -c -
if [[ -f "$inputs/baseline.tar.gz" ]]; then
    printf '%s  %s\n' ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "$inputs/baseline.tar.gz" | sha256sum --strict -c -
    test "$(stat -c %s "$inputs/baseline.tar.gz")" = 2210773
fi
if [[ -f "$inputs/rehearsal.tar.gz" ]]; then
    printf '%s  %s\n' 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e "$inputs/rehearsal.tar.gz" | sha256sum --strict -c -
    test "$(stat -c %s "$inputs/rehearsal.tar.gz")" = 2231692
fi
work=$(mktemp -d /var/tmp/xgw-native.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-mobile-native-2026-12-27-4a2b6445"
mkdir "$out" "$work/src"
tar -xf "$inputs/candidate.tar" -C "$work/src"
cd "$work/src"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$out/OFFLINE.log"
cat /proc/sys/kernel/random/boot_id >"$out/boot-id"
ip netns list >"$out/ns-before"
test ! -s "$out/ns-before"
: >"$out/rc.log"
df -h "$work" "$out"
dpkg-query -W -f='${binary:Package} ${Version}\n' | LC_ALL=C sort >"$out/before.txt"
test "$(dpkg-query -W -f='${Version}' gcc-13)" = '13.3.0-6ubuntu2~24.04.2'
for package in libc6 libc6-dev libc-bin; do
    test "$(dpkg-query -W -f='${Version}' "$package")" = '2.39-0ubuntu8.13'
done
audit=(/usr/bin/python3 -B -P -m docs.helpers.release_native_audit)
if [[ -f $inputs/baseline.tar.gz ]]; then
    rc=0
    PYTHONPATH=. "${audit[@]}" environment --baseline "$inputs/baseline.tar.gz" \
        >"$out/toolchain.json" || rc=$?
    echo "TOOLCHAIN RC=$rc" >>"$out/rc.log"
    cat "$out/toolchain.json"
else
    echo TOOLCHAIN=BLOCKED >>"$out/rc.log"
fi
archive=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
native_build() {
    local label=$1 origin=$2 mask=$3 rc=0 start=$SECONDS
    local dir="$work/$label"
    mkdir -m 700 "$dir" "$dir/src" "$dir/tmp" "$dir/home"
    tar -xf "$inputs/$origin.tar" -C "$dir/src"
    (
        cd "$dir/src" || exit 1
        umask "$mask"
        env -i HOME="$dir/home" TMPDIR="$dir/tmp" LC_ALL=C.UTF-8 PATH=/usr/bin:/bin \
            timeout -k 15s 12m /usr/bin/python3 -I -B packaging/build_release.py \
            --output "$dir/dist"
    ) >"$out/$label.log" 2>&1 || rc=$?
    printf '%s RC=%s seconds=%s\n' "$label" "$rc" "$((SECONDS-start))" >>"$out/rc.log"
    if [[ $rc = 0 ]]; then
        rc=0
        (cd "$dir/dist" && sha256sum --strict -c "$archive.sha256" && \
            sha256sum "$archive" && stat -c '%s bytes' "$archive") \
            >"$out/$label-checksum.log" 2>&1 || rc=$?
        echo "$label-CHECKSUM RC=$rc" >>"$out/rc.log"
    fi
}
native_build control control 022
native_build first candidate 022
native_build second candidate 077
control="$work/control/dist/$archive"
first="$work/first/dist/$archive"
second="$work/second/dist/$archive"
compare_pair() {
    local rc=0
    if [[ -f $2 && -f $3 ]]; then
        cmp -s -- "$2" "$3" || rc=$?
        echo "$1 RC=$rc" >>"$out/rc.log"
    else
        echo "$1=BLOCKED" >>"$out/rc.log"
    fi
}
compare_pair CONTROL_REFERENCE "$control" "$inputs/baseline.tar.gz"
compare_pair REPRODUCIBLE "$first" "$second"
compare_pair FIRST_REFERENCE "$first" "$inputs/rehearsal.tar.gz"
compare_pair SECOND_REFERENCE "$second" "$inputs/rehearsal.tar.gz"
if [[ -f $inputs/baseline.tar.gz && -f $inputs/rehearsal.tar.gz && -f $control &&
      -f $first && -f $second ]]; then
    rc=0
    PYTHONPATH=. "${audit[@]}" compare --mobile-group --baseline "$inputs/baseline.tar.gz" \
        --rehearsal "$inputs/rehearsal.tar.gz" --source "$work/src" --changes "$inputs/names" \
        --control "$control" --first "$first" --second "$second" \
        >"$out/audit.json" || rc=$?
    echo "AUDIT RC=$rc" >>"$out/rc.log"
    cat "$out/audit.json"
else
    echo AUDIT=BLOCKED >>"$out/rc.log"
fi
for label in control first second; do
    for suffix in '' .sha256; do
        file="$work/$label/dist/$archive$suffix"
        if [[ -f $file ]]; then install -m 0400 "$file" "$out/$label.tar.gz$suffix"; fi
    done
done
cat "$out/rc.log"
~~~

**Критерии.** Проверьте фактический запуск компилятора по трём логам. TOOLCHAIN должен вернуть ok=true, список differences пустой. Для контроля требуется совпадение с v0.2.0. Сборки first и second должны побайтно совпасть друг с другом и с R2. Проверяйте исходные sidecar в каталогах dist до копирования. В результатах имена копий различаются, содержимое sidecar сохраняет каноническое имя.

В audit.json ожидаются ok=true, reproducible=true, 766 элементов в каждом архиве, ровно 38 изменений поставки от v0.2.0, соответствующих исходникам, и 0 отличий каждой сборки от своего эталона. В каждом архиве ожидается SHA-256 нативного файла `446674549919979c296f6cc6dbb513c810b93442399d4817820672bfb624ad1d` и манифеста `cdda1a17377cd2a5a4589bd59a84e603731bf50143dbc089a1c1aeb4c0e3bb30`. При расхождении укажите SHA-256 и размер, sidecar_ok, same_order, changed_members, changed_outside_bundle, изменения бинарного файла, манифеста, пакетов и компилятора. Не исправляйте манифест вручную. Сохраните все три архива приватно.

## E. Сохранение свидетельств и выключение

При любом исходе выполните доступные проверки, сохраните первую ошибку и штатно выключите гостя. Убедитесь в отсутствии оставшихся процессов сборки и тестов. После составления results.sha256 статус манифеста направляйте только в serial log. Даже при раннем отказе до появления out выполните sync и одно выключение.

~~~bash
set +e
(
    set -euo pipefail
    [[ "$(ls /sys/class/net)" = lo ]]
    [[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw && ! -e /var/lib/xgw ]]
    dpkg-query -W -f='${binary:Package} ${Version}\n' | LC_ALL=C sort >"$out/after.txt"
    cmp "$out/before.txt" "$out/after.txt"
    ip netns list >"$out/ns-after"
    diff -u "$out/ns-before" "$out/ns-after"
    test "$(cat "$out/boot-id")" = "$(cat /proc/sys/kernel/random/boot_id)"
    (cd "$inputs" && sha256sum --strict -c sources.sha256)
) >"$out/cleanup.log" 2>&1
echo "CLEANUP RC=$?" >>"$out/rc.log"
(
    set -euo pipefail
    cd "$out"
    test ! -e results.sha256
    find . -maxdepth 1 -type f ! -name results.sha256 -print0 | LC_ALL=C sort -z \
        | xargs -0 -r sha256sum >results.sha256
    sha256sum --strict -c results.sha256
    sha256sum results.sha256
)
echo "MANIFEST RC=$?"
sync
sudo -n systemctl poweroff
~~~

На хосте передайте QEMU_RC, XGW_SERIAL_LOG и абсолютный RESULT_COPY с извлечённой копией каталога результатов. Сверьте хеш манифеста с serial log и прочитайте все коды в rc.log. При сбое выключения сохраните ошибку и продолжите независимые сверки. Задайте PASS_ID=qa или native и проверьте каждый оверлей отдельно. Загрузки двух VM должны иметь разные boot-id.

~~~bash
[[ ${PASS_ID:?} =~ ^(qa|native)$ ]]
[[ $EUID != 0 && ${QEMU_RC:?} =~ ^[0-9]+$ ]]
[[ ${XGW_SERIAL_LOG:?} = /* && -f "$XGW_SERIAL_LOG" ]]
check_rc=0
qemu-img check -f qcow2 "$pin/$PASS_ID/trial.qcow2" || check_rc=$?
/usr/bin/python3 -I -B "$pin/src/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$check_rc" \
    | tee "$pin/$PASS_ID/SHUTDOWN.json"
sha256sum --strict -c "$pin/$PASS_ID-cache.sha256"
(cd "$pin/$PASS_ID-in" && sha256sum --strict -c sources.sha256)
[[ ${RESULT_COPY:?} = /* ]]
(cd "$RESULT_COPY" && sha256sum --strict -c results.sha256 && sha256sum results.sha256)
~~~

## F. Единый обезличенный отчёт

Одним коммитом в `docs/thinkcentre-updates` добавьте только `docs/reports/p1-mobile-native-2026-12-27-4a2b6445.{md,json}` при любом исходе. Начните JSON с полей identity.json. Укажите версии, UTC начала и окончания каждой фазы, SHA-256 входов, манифестов, XML и журналов. Храните исходные файлы локально. Не публикуйте параметры доступа, адреса, настройки, пути пользователя, имена подписок и содержимое БД.

В outcomes обязательны PIN, TREE, TARGET_HEADS, INPUTS, CONTRACTS, RETRY, COMPARE, TOOLCHAIN, CONTROL, FIRST, SECOND, CONTROL_REFERENCE, REPRODUCIBLE, FIRST_REFERENCE, SECOND_REFERENCE, AUDIT, CLEANUP_QA, CLEANUP_NATIVE, SHUTDOWN_QA, SHUTDOWN_NATIVE и OVERALL. Для каждого этапа укажите RC, число проверок и первую ошибку либо причину блокировки. Включите оригинальные числа полной регрессии, отдельный результат повтора, имена сверенных веток, SHA-256 и размер трёх архивов, фактические данные audit.json и оба завершения QEMU. Укажите результаты подготовки QA, если она потребовалась. Используйте null для неизвестных значений. Отдельно укажите HOST_READY=BLOCKED, APPLY=SKIPPED, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN, install_possible=false. PASS только после успешной сверки исходного пропуска и нативного совпадения. Сохраните архив R2 для преддопуска.
