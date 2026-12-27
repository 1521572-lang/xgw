# ThinkCentre · P1 · Подписки из сохранённых архивов в обоих Qt и двух браузерах

**Flash · одно задание `p1-subscription-ui-archive-2026-12-27-9ebdf2b0` · 27 декабря 2026 года.**

[Повторный отчёт 7fafb84c](https://github.com/1521572-lang/xgw/blob/7fafb84c15f315d6b34a941437e2b37750c998c0/docs/reports/p1-subscription-access-r2-2026-12-27-69b53876.md) закрыл 12 прежних падений и полный CI. Для интерактивного осмотра не было графического сеанса. Проверьте реальную отрисовку и переключение фильтра на данных loopback-демо в изолированных VM. Отдельно запишите, был ли ручной осмотр. Код поставки прежний. Полный CI, сборку, системную установку и откаты не повторяйте.

| Вход | Значение |
|---|---|
| [Код проверки](https://github.com/1521572-lang/xgw/commit/9ebdf2b003c98b227acdc76823670cdae81b13c3) | `9ebdf2b003c98b227acdc76823670cdae81b13c3` |
| Родитель | `69b538766a8e59204973e2c0aa347c6ef12bc98e` |
| ТЗ и bundle | TASK_SHA и TASK_SHA256 из актуального NEXT_STEP. Оба файла должны появиться в одном коммите |
| Ref | `refs/heads/codex/subscription-ui-archive-20261227` |
| Bundle SHA-256 | `1fc8773c9b32cd90f1751b6a732cf0934100347d2700862701c2ee2ad2b6915c` |
| candidate.tar SHA-256 | `b2f9399f147a66358e50f4bdcf4bf246306e0931636c62d33000da9c0ddc84fc` |
| Контроль 8510bc16, Linux SHA-256 | `5e1b0a5889b7702b51078d724619774cc97334f4516ff6ba391446f83795daaa` |
| Кандидат aac0ed94, Linux SHA-256 | `b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e` |
| Предыдущий отчёт / ТЗ | `7fafb84c15f315d6b34a941437e2b37750c998c0` / `b63c9fe73824e8eae2b6bf30c619a08a9c0ac1d5` |

Без sudo на хосте. Не читать рабочие конфигурацию, БД и журналы. Не менять службы, сеть, маршруты, RustDesk, DNS и рабочий XGW. Прямой выход не включать. В VM разрешены только подготовка офлайн-гостя, тесты от обычного пользователя и штатное выключение. Не подключать внешние серверы или реальные подписки. Только временная установка кода в отдельный префикс через штатный stage. Реальный RustDesk с двух устройств, YouTube, проверка рабочего шлюза и разрешение установки остаются отдельными этапами.

## A. Источники и идентичность

На хосте используйте Bash из корня полной копии. Укажите TASK_SHA и TASK_SHA256 по NEXT_STEP, абсолютные пути XGW_CONTROL_ARCHIVE и XGW_UPGRADE_ARCHIVE к сохранённым tar.gz. Контроль — прежняя поставка FreePool. Кандидат — одна из двух совпавших переупаковок из отчёта 6ed5f481 с нативной частью v0.2.0. Нужен также XGW_NOBLE_IMAGE. Не заменяйте отсутствующие файлы свежими сборками. При ошибке основного PIN или TREE не запускайте VM, переходите к отчёту.

~~~bash
set -euo pipefail
umask 077
task=$TASK_SHA
code=9ebdf2b003c98b227acdc76823670cdae81b13c3
parent=69b538766a8e59204973e2c0aa347c6ef12bc98e
ref=refs/heads/codex/subscription-ui-archive-20261227
report=7fafb84c15f315d6b34a941437e2b37750c998c0
prior=b63c9fe73824e8eae2b6bf30c619a08a9c0ac1d5
pair=docs/reports/p1-subscription-access-r2-2026-12-27-69b53876
old=a433622221c81fa6270696ac14428bf54b99c929
card=docs/handoff/P1-SUBSCRIPTION-UI-ARCHIVE-THINKCENTRE-2026-12-27.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-ui-archive.bundle
[[ $EUID != 0 && $task =~ ^[0-9a-f]{40}$ ]]
test "$(git rev-parse --is-shallow-repository)" = false
pool=8510bc167cd52cbfecad5e4c7f388e01c0551397
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$pool" "$target" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^^")" = "$prior"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
for file in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
test "$(git rev-parse "$prior^")" = 6ed5f48112db126d3ad94b88e5cc734676cefe32
test "$(git rev-parse "$prior^^")" = 5ca76e90937f91130b24173830ef6dd1e1042eaf
test "$(git rev-parse "$prior^^^")" = d846a7b6cd602414276c100cb06313a9595e09ff
test "$(git rev-parse "$prior^^^^")" = da46c4e2866b042b46c5ee045f1099a78e4e8205
git show "$report:$pair.md" | sha256sum | grep -Fx 'cb5fff9a4ddc4608dc97f642ba356a526315a6db67afb0a36aa23207303b8417  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '9ed7c3ed322dd13158c30e7ba8ccedac5994080c38e174ece3378ed4c3620e64  -'
git show "$prior:docs/handoff/P1-SUBSCRIPTION-ACCESS-R2-THINKCENTRE-2026-12-27.md" | sha256sum | grep -Fx 'aa34ad692effd8b460e3d3242682fdd69cced43a9990ef80186c2185ca1abda8  -'
git show "$prior:docs/handoff/artifacts/xgw-p1-subscription-access-r2.bundle" | sha256sum | grep -Fx '5c851806c4b0ebbe93c08c7a7b0697bf4df5e5aec6a503c3cd2d459f79ce875d  -'
pin=$(mktemp -d /var/tmp/xgw-ui-archive.XXXXXXXX)
mkdir "$pin"/{input,tools,candidate}
git show "$task:$card" | sha256sum | tee "$pin/card.sha256"
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 1fc8773c9b32cd90f1751b6a732cf0934100347d2700862701c2ee2ad2b6915c "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git show -s --format=%P "$parent")" = aac0ed94be1d7a04e25b27b52ccc55bb3e1e7412
git diff --name-only "$parent" "$code" >"$pin/helpers"
diff -u - "$pin/helpers" <<'LIST'
docs/helpers/release_subscription_ui.py
docs/helpers/subscription_ui_session.py
LIST
git diff --exit-code "$pool" "$code" -- tests/{panel_demo,panel_server_tabs_browser,fake_tailscale}.py
git diff --exit-code "$target" "$code" -- packaging third_party
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'fb23e8b1f32b3bc12540910025ada33c9485cc7b4c67df4fe479d0eae063da71  -'
git -c tar.umask=0002 archive --format=tar "$parent^" | sha256sum | grep -Fx '8646e9fcda693a12a4d5437a627411035aa44a4f638e867ca8fee18e643fccd1  -'
git diff --name-only "$pool" "$parent^" >"$pin/full44"
git diff --name-only "$pool" "$parent" >"$pin/full47"
git diff --name-only "$pool" "$code" >"$pin/full49"
(cd "$pin" && sha256sum --strict -c - <<'FILES'
82eb23803a2a81350b56c459c52e85c5e9b61d51939fd7ec0b537abfc3e62540  full44
0449b60736662d80a03f2f369747ffc7e349f0f2fd56b2fd8974afc37fdd1f9c  full47
eb948cef4c4ebd20d3d20d9df6417a414ef413c88457a9712753b23158a6911d  full49
FILES
)
for count in 44 47 49; do test "$(wc -l <"$pin/full$count")" -eq "$count"; done
ship=(README.md pyproject.toml config.example.toml src packaging vpn_ui third_party)
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --exit-code "$parent^" "$code" -- "${ship[@]}"
git diff --name-only "$pool" "$code" -- "${ship[@]}" >"$pin/pool-names"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
git diff --name-only "$old" "$code" -- "${ship[@]}" >"$pin/changed"
(cd "$pin" && sha256sum --strict -c - <<'FILES'
a9d96e10d5f83bab479150f4a7a7f256b176cb4716848c4940b5db144a8f8e6e  changed
2e7028d6d9c4953e8fa54561b15b52b3e70df3b824f4e409b84fc4386ef39764  pool-names
d184065e6badba490184d067e9fdefed5a10f826e643caa01b45102216cc02dd  names
FILES
)
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' b2f9399f147a66358e50f4bdcf4bf246306e0931636c62d33000da9c0ddc84fc candidate.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
tar -xf "$pin/input/candidate.tar" -C "$pin/tools" docs/helpers
/usr/bin/python3 -I -B "$pin/candidate/docs/helpers/release_integration_preflight.py" \
    --repo "$(git rev-parse --show-toplevel)" --accepted "$parent" --candidate "$code" \
    --target "$pool" --target "$target" >"$pin/TREE.json"
/usr/bin/python3 -I -B - "$pin" "$code" "$parent" "$pool" "$target" <<'PY'
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
code, parent, pool, target = sys.argv[2:]
data = json.loads((root / "TREE.json").read_bytes())
assert data["ok"] is True and data["accepted"] == parent and data["candidate"] == code
assert data["release_inputs"] == dict(accepted_count=710, candidate_count=710,
    added=[], removed=[], changed=[])
for row, rev, ahead in zip([data["accepted_history"], *data["targets"]],
                           (parent, pool, target), (1, 6, 50), strict=True):
    assert row == dict(target=rev, target_only=0, candidate_only=ahead)
print("TREE=PASS FILES=710 CHANGED=0")
PY
git -c http.version=HTTP/1.1 ls-remote --heads origin \
    refs/heads/main refs/heads/integration/proton-ui-20261211 | tee "$pin/target-heads.txt"
git show "$report:$pair.json" >"$pin/input/previous.json"
printf '%s  %s\n' 9ed7c3ed322dd13158c30e7ba8ccedac5994080c38e174ece3378ed4c3620e64 previous.json >>"$pin/input/sources.sha256"
python3 -I -B - "$pin" "$task" "$code" "$parent" "$ref" "$report" "$prior" "$pair" <<'PY' >"$pin/identity.json"
import hashlib, json, subprocess, sys
from pathlib import Path
root = Path(sys.argv[1])
task, code, parent, ref, report, prior, pair = sys.argv[2:]
def sha(path):
    return hashlib.sha256((root / path).read_bytes()).hexdigest()
def git(*args):
    return subprocess.check_output(["git", *args])
prev = json.loads((root / "input/previous.json").read_bytes())
assert (prev["candidate"], prev["task_sha"]) == (parent, prior)
assert prev["candidate_tar_sha256"] == "fb23e8b1f32b3bc12540910025ada33c9485cc7b4c67df4fe479d0eae063da71"
assert prev["bundle_sha256"] == "5c851806c4b0ebbe93c08c7a7b0697bf4df5e5aec6a503c3cd2d459f79ce875d"
assert prev["card_sha256"] == "aa34ad692effd8b460e3d3242682fdd69cced43a9990ef80186c2185ca1abda8"
files = {"from_old_changed_list": "changed", "pool_names": "pool-names", "names": "names"}
changes = {}
for (key, name), count in zip(files.items(), (18, 24, 33), strict=True):
    assert len((root / name).read_bytes().splitlines()) == count
    changes[key + "_count"] = count
    changes[key + "_sha256"] = sha(name)
print(json.dumps(dict(
    job_id="p1-subscription-ui-archive-2026-12-27-9ebdf2b0", candidate=code, parent=parent, task_sha=task,
    task_sha256=(root / "card.sha256").read_text().split()[0],
    card_sha256=(root / "card.sha256").read_text().split()[0],
    bundle_ref=ref, bundle_sha256=sha("code.bundle"), candidate_tar_sha256=sha("input/candidate.tar"),
    parent_tar_sha256=prev["candidate_tar_sha256"], prior_report_sha=report, prior_task_sha=prior,
    prior_report_md_sha256=hashlib.sha256(git("show", report + ":" + pair + ".md")).hexdigest(),
    prior_report_json_sha256=sha("input/previous.json"), supply_changes=changes,
    control_archive_expected_sha256="5e1b0a5889b7702b51078d724619774cc97334f4516ff6ba391446f83795daaa",
    candidate_archive_expected_sha256="b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e",
    helper_files_sha256=sha("helpers"), tree_sha256=sha("TREE.json")
), indent=2))
PY
cat "$pin/identity.json"
install -m 0400 "$pin/pool-names" "$pin/input/"
printf '%s  %s\n' 2e7028d6d9c4953e8fa54561b15b52b3e70df3b824f4e409b84fc4386ef39764 pool-names >>"$pin/input/sources.sha256"
copy_input() {
    local src=$1 name=$2 digest=$3
    if [[ -z "$src" || ! -f "$src" ]]; then
        printf '%s=BLOCKED\n' "$name" | tee -a "$pin/inputs.log"
    elif [[ "$src" = /* ]] && printf '%s  %s\n' "$digest" "$src" | sha256sum --strict -c -; then
        install -m 0400 -- "$src" "$pin/input/$name"
        printf '%s  %s\n' "$digest" "$name" >>"$pin/input/sources.sha256"
    else
        printf '%s=FAIL\n' "$name" | tee -a "$pin/inputs.log"
    fi
}
copy_input "${XGW_CONTROL_ARCHIVE:-}" control.tar.gz 5e1b0a5889b7702b51078d724619774cc97334f4516ff6ba391446f83795daaa
copy_input "${XGW_UPGRADE_ARCHIVE:-}" candidate.tar.gz b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e
[[ ${XGW_NOBLE_IMAGE:?} = /* ]]
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$pin/image.sha256"
sha256sum --strict -c "$pin/image.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
echo PIN=PASS
~~~

Сохраните pin.log, identity.json, TREE.json и sources.sha256. Сверьте target-heads с 30bff0ad. Любое движение веток укажите отдельно. Для полного diff от 8510bc16 ожидаются 44, 47 и 49 путей соответственно. Поставляемых изменений от 8510bc16 во всех трёх случаях 24. Прямой родитель 6ed5f481 — 5ca76e90. Предшествующее ТЗ d846a7b6 имеет родителя da46c4e2.

Если один из двух архивов отсутствует, пометьте эту роль и сравнение архивов BLOCKED. Неверный хеш даёт FAIL для входа. Пропустите только зависимые проверки. Не монтируйте и не распаковывайте несовпавший архив. Если нет обеих ролей, оформите отчёт без VM.

## B. Три независимые VM

Задайте XGW_QT_CACHE и BROWSER_CACHE_DIR. Выполняйте два блока независимо в том же Bash после A. Не заменяйте отсутствующие кеши сетевой установкой. При недоступности одного кеша поставьте BLOCKED только его группе, при несовпадении суммы — FAIL. Используйте отдельную оболочку для каждого блока, чтобы сбой одного не пропустил другой. Завершите подготовку всех доступных дисков до создания общего носителя входов.

**Qt**

~~~bash
(
set -euo pipefail
[[ ${XGW_NOBLE_IMAGE:?} = /* && ${XGW_QT_CACHE:?} = /* ]]
df -h "$pin" "$XGW_QT_CACHE"
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$pin/image.sha256"
printf '%s  %s\n' \
    56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b "$XGW_QT_CACHE/unit-qt-base.qcow2" \
    db7ddd3ea7621ec81230405f88ba978b2344ae64507b63c5379684fa87e9be8c "$XGW_QT_CACHE/unit-qt-base.json" \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_QT_CACHE/unit-qt-environment.txt" >"$pin/qt.sha256"
sha256sum --strict -c "$pin/image.sha256"
sha256sum --strict -c "$pin/qt.sha256"
install -m 0400 "$XGW_QT_CACHE/unit-qt-environment.txt" "$pin/input/"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt >>"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
create_guest() (
    cd "$pin/tools"
    PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
        --cache "$XGW_QT_CACHE" --work "$pin/$1" \
        --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
        --image-sha256 56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b \
        --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89
)
create_guest qt | tee "$pin/OVERLAY-qt.json"
)
~~~

**Firefox и Chromium**

~~~bash
(
set -euo pipefail
accepted_sha=b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747
image=$XGW_NOBLE_IMAGE
cache=${BROWSER_CACHE_DIR:?Укажите каталог кеша браузеров}
[[ "$cache" = /* && -d "$cache" ]]
printf '%s  %s\n' "$accepted_sha" "$image" \
    41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8 "$cache/browser-base.qcow2" \
    f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad "$cache/browser-base.json" >"$pin/browser.sha256"
sha256sum --strict -c -- "$pin/browser.sha256"
(
    cd "$pin/candidate"
    for engine in firefox chromium; do
        PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_browser_image overlay \
            --accepted-sha256 "$accepted_sha" --cache "$cache" --work "$pin/$engine" \
            | tee "$pin/OVERLAY-$engine.json"
    done
)
/usr/bin/python3 -I -B - "$cache/browser-base.json" <<'PY'
import json
import sys
from pathlib import Path

record = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
print("BROWSER_ROOT=" + record["browser_root"])
PY
)
~~~

По очереди загрузите доступные `$pin/{qt,firefox,chromium}/trial.qcow2` в KVM, Ubuntu Noble x86_64, 4 vCPU, 4096 МБ. Для каждого свой instance-id, serial log с момента загрузки и новый пустой диск результатов. Виртуальная сеть отключена `-nic none`, общих каталогов нет. Подключите содержимое `$pin/input` через readonly=on, смонтируйте ro,noatime. Укажите гостю абсолютные XGW_INPUT_DIR и XGW_RESULT_DIR. PASS_ID равен qt, firefox или chromium. Браузерным гостям передайте BROWSER_ROOT из сверенной записи кеша. Сохраните сведения об образах до и после. При любом исходе выполните D для каждой поднятой VM.

## C. Изолированная проверка

Внутри соответствующего гостя, как обычный пользователь, запустите в Bash. При нарушении изоляции остановите проверки в этом госте. При ошибке одного сценария сохраните его исходный лог и продолжайте независимые. Лимит каждой сессии 8 минут с запасом на раскладку архива. Общий лимит VM учитывает все сессии и выключение.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 ]]
[[ ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
case "${PASS_ID:?}" in
    qt) TEST_PY="$HOME/dns-env/bin/python"; views=(builtin proton); extra=() ;;
    firefox|chromium)
        [[ ${BROWSER_ROOT:?} = /var/tmp/xgw-* ]]
        TEST_PY="$BROWSER_ROOT/venv/bin/python"
        views=("$PASS_ID")
        extra=(--browser-root "$BROWSER_ROOT")
        ;;
    *) exit 2 ;;
esac
test -x "$TEST_PY"
inputs=$XGW_INPUT_DIR
(cd "$inputs" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' b2f9399f147a66358e50f4bdcf4bf246306e0931636c62d33000da9c0ddc84fc "$inputs/candidate.tar" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-subscription-ui.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-subscription-ui-archive-2026-12-27-9ebdf2b0-$PASS_ID"
mkdir "$out" "$work/src" "$work"/{home,tmp,runtime}
tar -xf "$inputs/candidate.tar" -C "$work/src"
cd "$work/src"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$out/OFFLINE.log"
cat /proc/sys/kernel/random/boot_id >"$out/boot-id"
ip netns list >"$out/ns-before"
test ! -s "$out/ns-before"
if [[ $PASS_ID = qt ]]; then
    bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/before.txt"
    cmp "$out/before.txt" "$inputs/unit-qt-environment.txt"
fi
: >"$out/rc.log"
if [[ -f $inputs/control.tar.gz && -f $inputs/candidate.tar.gz ]]; then
    mapfile -t changed <"$inputs/pool-names"
    test "${#changed[@]}" -eq 24
    rc=0
    PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
        --previous "$inputs/control.tar.gz" --previous-sha256 5e1b0a5889b7702b51078d724619774cc97334f4516ff6ba391446f83795daaa \
        --archive "$inputs/candidate.tar.gz" --sha256 b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e \
        --source "$work/src" "${changed[@]}" >"$out/delta.log" 2>&1 || rc=$?
    printf 'DELTA RC=%s\n' "$rc" >>"$out/rc.log"
else
    echo DELTA=BLOCKED >>"$out/rc.log"
fi
for role in control candidate; do
    for view in "${views[@]}"; do
        if [[ ! -f $inputs/$role.tar.gz ]]; then
            echo "$role-$view=BLOCKED" >>"$out/rc.log"
            continue
        fi
        log="$out/$role-$view.log"
        rc=0
        start=$SECONDS
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
            XDG_RUNTIME_DIR="$work/runtime" PYTHONPATH=.:src \
            timeout -k 10s 8m "$TEST_PY" -B -P -m docs.helpers.release_subscription_ui \
            --role "$role" --view "$view" --archive "$inputs/$role.tar.gz" \
            "${extra[@]}" >"$log" 2>&1 || rc=$?
        printf '%s-%s RC=%s seconds=%s\n' "$role" "$view" "$rc" "$((SECONDS-start))" >>"$out/rc.log"
        cat "$log"
    done
done
cat "$out/rc.log"
~~~

**Приёмка автоматической части**

* При двух архивах в каждой VM ожидается `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=24`. Сверяются порядок, метаданные и содержимое каждого изменённого файла с исходниками.
* Нужны восемь независимых строк с RC=0. В каждом логе должны быть ровно один ARCHIVE=PASS с правильным SHA-256, MANIFEST=MATCH с числом файлов, IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS и финальный `SUBSCRIPTION_UI=PASS ROLE=<роль> VIEW=<вид>`. Любой отсутствующий маркер или аварийный выход исключает PASS. Все импорты XGW в дочерней сессии из временного префикса, состояние подписок от установленной панели. Набор входов синтетический.
* Контроль в каждом виде показывает все семь имён, включая «Белые списки». Это проверяет чувствительность стенда. У кандидата в данных панели и в «Все» шесть строк. В «Отвечают» остаются Active и Slow. Offline, Expired, Disabled и Waiting доступны только в полном списке. «Белые списки» исключены даже при положительном ответе. Отдельно проверить отсутствие дубликатов, пустой список и подсказку при недоступном ядре, восстановление двух ответов и сохранение фильтра после смены вкладки и обновления.
* В Qt используются реальные ServersPage и Sidebar под PyQt6 offscreen. Проверяются клавиатура, поиск Expired, независимость FreePool, отсутствие команд выбора и изменения. Встроенный Qt также проверяет видимость групповых действий.
* Для каждого браузерного лога нужны BROWSER_CACHE=PASS, версия движка, два `SERVED_ASSETS=PASS FILES=8` и по одному `VIEWPORT=1280 RESULT=PASS`, `VIEWPORT=390 RESULT=PASS`. В каждом размере отдельный контекст. У кандидата учитываются aria-pressed, фокус, подсказки, Escape, Tab, Space, групповые действия, обновление счётчиков с 2 до 0 и обратно по данным демо. Запросы записи и ошибки страницы недопустимы. Ответ FreePool имитируется. Проверки загрузки внешних серверов здесь нет.

**Ручной осмотр**

Если в изолированной VM уже доступен локальный графический сеанс, отдельно зафиксируйте фактически осмотренные экраны из временной установки на тех же демоданных. Проверьте читаемость, обрезание подписей и подсказок, видимость фокуса и доступность «Все». Если сеанса или такого стенда нет, укажите UI_MANUAL=BLOCKED с причиной. Автоматический прогон учитывается отдельно. Не подключайте к гостю графическую сессию хоста.

## D. Сохранение свидетельств и выключение

Сначала закройте демо, завершите процессы стенда и все записи в журналы. Проверьте отсутствие остатков в `$work/tmp`, работающих процессов XGW и браузеров. Выполняйте только доступные шаги при раннем отказе, отметив пропуски. Сбой проверки или сохранения не должен помешать штатному выключению гостя.

~~~bash
set +e
if [[ $PASS_ID = qt ]]; then
    bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/after.txt"
    cmp "$out/before.txt" "$out/after.txt"
    echo "ENVIRONMENT RC=$?" >>"$out/rc.log"
else
cleanup_rc=0
/usr/bin/python3 -I -B - "$BROWSER_ROOT" <<'PY' | tee "$out/browser-cleanup.log" || cleanup_rc=$?
import sys
import time
from pathlib import Path

root = Path(sys.argv[1]).resolve(strict=True)
names = {"firefox", "firefox-bin", "chromium", "chrome", "chrome-headless",
         "headless_shell", "playwright", "chrome_crashpad"}


def remaining():
    count = 0
    for task in Path("/proc").glob("[0-9]*"):
        try:
            if task.joinpath("comm").read_text().strip() in names:
                count += 1
            elif task.joinpath("exe").readlink().is_relative_to(root):
                count += 1
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            continue
    return count


start = time.monotonic()
first = left = remaining()
while left and time.monotonic() - start < 15:
    time.sleep(0.25)
    left = remaining()
elapsed = time.monotonic() - start
print(f"CLEANUP_FIRST={first} CLEANUP_FINAL={left} WAIT_S={elapsed:.2f}")
sys.exit(1 if left else 0)
PY
    echo "BROWSER_CLEANUP RC=$cleanup_rc" >>"$out/rc.log"
fi
(
    set -e
    [[ "$(ls /sys/class/net)" = lo ]]
    [[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
    [[ -z $(find "$work/tmp" -maxdepth 1 -name 'xgw-sub-ui-*' -print -quit) ]]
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

Статус MANIFEST пишите только в serial log. После формирования results.sha256 запрещена дозапись даже в rc.log. Сохраните исходные файлы и первую ошибку без правок. При проблеме выключения зафиксируйте фактический исход. На хосте после выхода QEMU задайте для каждой VM PASS_ID, QEMU_RC, XGW_SERIAL_LOG и абсолютный RESULT_COPY с копией каталога результатов, извлечённой без изменения содержимого.

~~~bash
[[ $PASS_ID = qt || $PASS_ID = firefox || $PASS_ID = chromium ]]
[[ $EUID != 0 && ${QEMU_RC:?} =~ ^[0-9]+$ ]]
[[ ${XGW_SERIAL_LOG:?} = /* && -f "$XGW_SERIAL_LOG" ]]
check_rc=0
qemu-img check -f qcow2 "$pin/$PASS_ID/trial.qcow2" || check_rc=$?
/usr/bin/python3 -I -B "$pin/tools/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$check_rc" \
    | tee "$pin/$PASS_ID/SHUTDOWN.json"
sha256sum --strict -c "$pin/image.sha256"
case "$PASS_ID" in
    qt) sha256sum --strict -c "$pin/qt.sha256" ;;
    *) sha256sum --strict -c "$pin/browser.sha256" ;;
esac
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
[[ ${RESULT_COPY:?} = /* ]]
(cd "$RESULT_COPY" && sha256sum --strict -c results.sha256 && sha256sum results.sha256)
~~~

Убедитесь, что у всех поднятых VM разные boot-id, остающиеся неизменными во время каждой проверки. Идентификаторы оставьте локально. Сверьте хеши манифестов с serial log и отдельно сохраните исходы CLEANUP и SHUTDOWN каждого гостя.

## E. Один обезличенный отчёт

При любом исходе опубликуйте одним коммитом в `docs/thinkcentre-updates` только `docs/reports/p1-subscription-ui-archive-2026-12-27-9ebdf2b0.{md,json}`. Используйте schema=1. Возьмите верхние поля из identity.json, неизвестные при неполном PIN оставьте null. Сохраните время UTC, реальные версии, фактические SHA-256 архивов и входов, отличия от ожидаемых значений, коды возврата, длительность и первую ошибку каждого сценария. Перечислите PIN, TREE, TARGET_HEADS, CACHE, OFFLINE_GUEST, ARCHIVE_DELTA, матрицу 2 × 4 с обеими ширинами браузеров, UI_MANUAL, CLEANUP, MANIFEST и SHUTDOWN отдельно. Автоматический PASS допустим только при обеих ролях, восьми успешных сессиях, правильных маркерах и сверенных результатах всех трёх VM. Проблемы осмотра, стенда, установки и самого продукта разделяйте. Пропущенные из-за отсутствия входа сценарии не считать успешными.

Не публикуйте адреса, URL демо с токенами, cookies, пути хоста, настройки, образы, скриншоты, полные журналы или архивы. Исходные материалы оставьте локально. Укажите `HOST_READY=HOST_RELOAD=APPLY=SKIPPED`, `LIVE_RUSTDESK=LIVE_YOUTUBE=DAY_SELECTIVE=NOT_RUN`, если соблюдены условия задания. SYSTEMD_RELOAD_PENDING остаётся открытым. До коммита сверьте MD и JSON, при наличии identity.json выполните из корня репозитория в том же Bash.

~~~bash
python3 -I -B - "$pin/identity.json" docs/reports/p1-subscription-ui-archive-2026-12-27-9ebdf2b0.json <<'PY'
import json, sys
from pathlib import Path
pins, report = (json.loads(Path(arg).read_bytes()) for arg in sys.argv[1:])
assert report["schema"] == 1
for key, value in pins.items():
    assert report[key] == value, key
print("REPORT_PINS=PASS")
PY
~~~
