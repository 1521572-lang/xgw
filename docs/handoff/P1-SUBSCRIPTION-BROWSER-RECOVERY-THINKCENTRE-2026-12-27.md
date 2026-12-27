# ThinkCentre · P1 · Подписки из архивов в Firefox и Chromium · восстановление окружения

**Flash · одно задание `p1-subscription-browser-recovery-2026-12-27-9d1ceeea` · 27 декабря 2026 года.**

[Отчёт 0b408c79](https://github.com/1521572-lang/xgw/blob/0b408c79523af6bd3ba282f834e9f8a529844059/docs/reports/p1-subscription-ui-archive-2026-12-27-9ebdf2b0.md) подтвердил обе роли в обоих Qt, 4/4. Firefox и Chromium не стартовали из-за отсутствия кеша. Закройте только четыре оставшиеся сессии, по два размера окна в каждой. Не повторяйте Qt, полный CI, упаковку, установку и откаты. Предыдущий сценарий браузера и код поставки не изменены.

| Вход | Значение |
|---|---|
| [Код](https://github.com/1521572-lang/xgw/commit/9d1ceeeac464ddfdf30c44f74f78cca138a9866b) | `9d1ceeeac464ddfdf30c44f74f78cca138a9866b` |
| Родитель и предпосылка бандла | `9ebdf2b003c98b227acdc76823670cdae81b13c3` |
| ТЗ и bundle | TASK_SHA и TASK_SHA256 из NEXT_STEP, оба файла в одном коммите |
| Ref | `refs/heads/codex/subscription-browser-recovery-20261227` |
| Bundle SHA-256 | `6c3c7b911e5d5802a63975f5fd5772fd27391b4600d36d2d1adb043ce934867b` |
| candidate.tar SHA-256 | `03ed7b9ede67da12d583dca5271c61d3425e854e09e3e0dcf613fb9071163139` |
| Отчёт и прежнее ТЗ | `0b408c79523af6bd3ba282f834e9f8a529844059` / `43f82ccf897630ea99bd2559c4e25bcaaa3b48dc` |
| Архив FreePool 8510bc16 | `5e1b0a5889b7702b51078d724619774cc97334f4516ff6ba391446f83795daaa` |
| Архив подписок aac0ed94 | `b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e` |
| Принятый базовый Noble | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

**Границы.** На хосте без sudo, установки пакетов, изменения служб, прав старых кешей и сетевых настроек. Не читать рабочие конфигурацию, БД и журналы. Не трогать шлюз, RustDesk, DNS и маршруты. Не включать прямой выход. Сеть для скачивания зависимостей разрешена только в отдельной подготовительной VM из раздела C без XGW и пользовательских данных. Сами проверки интерфейсов проходят в двух других VM без сетевого адаптера. На хосте нужны только проверка Git и образов, запуск KVM, тесты помощников на временных файлах и сверка результатов.

## A. Привязка входов

Из корня полной копии на хосте в Bash задайте TASK_SHA и TASK_SHA256 из NEXT_STEP. Задайте абсолютные XGW_NOBLE_IMAGE, XGW_CONTROL_ARCHIVE и XGW_UPGRADE_ARCHIVE, используя контроль и кандидат из предыдущего прогона. Для контроля нужен FreePool `5e1b0a58…`. Оба архива остались у Flash по отчёту 0b408c79. Сохраните локальный журнал PIN. При отказе основного PIN или TREE не запускайте гостей.

~~~bash
set -euo pipefail
umask 077
task=$TASK_SHA
code=9d1ceeeac464ddfdf30c44f74f78cca138a9866b
parent=9ebdf2b003c98b227acdc76823670cdae81b13c3
ref=refs/heads/codex/subscription-browser-recovery-20261227
report=0b408c79523af6bd3ba282f834e9f8a529844059
prior=43f82ccf897630ea99bd2559c4e25bcaaa3b48dc
pair=docs/reports/p1-subscription-ui-archive-2026-12-27-9ebdf2b0
old=a433622221c81fa6270696ac14428bf54b99c929
card=docs/handoff/P1-SUBSCRIPTION-BROWSER-RECOVERY-THINKCENTRE-2026-12-27.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-browser-recovery.bundle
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
test "$(git rev-parse "$prior^")" = 7fafb84c15f315d6b34a941437e2b37750c998c0
git show "$report:$pair.md" | sha256sum | grep -Fx '706b6da8a9bd9808a948a709f6afc6ea4b39b138c2c3da728b6245aae9fcdbdd  -'
git show "$report:$pair.json" | sha256sum | grep -Fx 'fb0a4c6b14f5f01b8bde07344ed534c95d3faefc10ca90f79d548f42ea671b39  -'
git show "$prior:docs/handoff/P1-SUBSCRIPTION-UI-ARCHIVE-THINKCENTRE-2026-12-27.md" | sha256sum | grep -Fx '26073f890722f62309a29d87acd8144097c8d53b1bbf1f0b15ed9767da7c3045  -'
git show "$prior:docs/handoff/artifacts/xgw-p1-subscription-ui-archive.bundle" | sha256sum | grep -Fx '1fc8773c9b32cd90f1751b6a732cf0934100347d2700862701c2ee2ad2b6915c  -'
git show 2822ebaf2b4dc1c7a5865eff3dcaa627f055f71c:docs/handoff/P2-NOBLE-BROWSER-IMAGE-REUSE-THINKCENTRE-2026-12-17.md | sha256sum | grep -Fx 'dd965084cee9d3944be3c7920968f06a210a1e6e4104d8a037c5f62d6e9edb05  -'
git show b484ceb1c22bb25e79186ff43c94bea95eb87bfc:docs/reports/2026-12-17T2007Z_p2-noble-browser-image-reuse.md | sha256sum | grep -Fx '5c302e5dab984808d1dbb007c3ab3b909642760c6aa9a575796bad77427df18c  -'
pin=$(mktemp -d /var/tmp/xgw-browser-retry.XXXXXXXX)
mkdir "$pin"/{input,tools,candidate}
git show "$task:$card" | sha256sum | tee "$pin/card.sha256"
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 6c3c7b911e5d5802a63975f5fd5772fd27391b4600d36d2d1adb043ce934867b "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git show -s --format=%P "$parent")" = 69b538766a8e59204973e2c0aa347c6ef12bc98e
git diff --name-only "$parent" "$code" >"$pin/helpers"
diff -u - "$pin/helpers" <<'LIST'
docs/helpers/noble_browser_recovery.py
docs/helpers/subscription_browser_results.py
tests/test_subscription_browser_recovery.py
LIST
git diff --exit-code "$pool" "$code" -- tests/{panel_demo,panel_server_tabs_browser,fake_tailscale}.py
git diff --exit-code "$target" "$code" -- packaging third_party
sha256sum "$pin/helpers" | grep -Fx "860ca2200fc16adbd31d310a7d7c2a2c4d2a154964a758936db885f5979882a8  $pin/helpers"
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'b2f9399f147a66358e50f4bdcf4bf246306e0931636c62d33000da9c0ddc84fc  -'
git diff --name-only "$pool" "$code" >"$pin/full52"
test "$(wc -l <"$pin/full52")" -eq 52
sha256sum "$pin/full52" | grep -Fx "bf690298ddf7cb5a41cd326f6c40976a2f1dc89bbe094d77195c4478b9906272  $pin/full52"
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
printf '%s  %s\n' 03ed7b9ede67da12d583dca5271c61d3425e854e09e3e0dcf613fb9071163139 candidate.tar >"$pin/input/sources.sha256"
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
                           (parent, pool, target), (1, 7, 51), strict=True):
    assert row == dict(target=rev, target_only=0, candidate_only=ahead)
print("TREE=PASS FILES=710 CHANGED=0")
PY
git -c http.version=HTTP/1.1 ls-remote --heads origin \
    refs/heads/main refs/heads/integration/proton-ui-20261211 | tee "$pin/target-heads.txt"
git show "$report:$pair.json" >"$pin/input/previous.json"
printf '%s  %s\n' fb0a4c6b14f5f01b8bde07344ed534c95d3faefc10ca90f79d548f42ea671b39 previous.json >>"$pin/input/sources.sha256"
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
assert prev["candidate_tar_sha256"] == "b2f9399f147a66358e50f4bdcf4bf246306e0931636c62d33000da9c0ddc84fc"
assert prev["bundle_sha256"] == "1fc8773c9b32cd90f1751b6a732cf0934100347d2700862701c2ee2ad2b6915c"
assert prev["card_sha256"] == "26073f890722f62309a29d87acd8144097c8d53b1bbf1f0b15ed9767da7c3045"
assert prev["automatic_acceptance"] == prev["browser_status"] == "BLOCKED"
qt = prev["qt"]
assert qt["status"] == qt["cleanup"]["status"] == qt["shutdown"]["status"] == "PASS"
assert qt["manifest"]["sha256"] == "86a190b36ef924718bd71488f149a3809d4f89675c3f8c77de55cf46c7e6a9d4"
assert qt["manifest"]["status"] == "PASS" and qt["manifest"]["host_verified"]
roles = {"control": "5e1b0a5889b7702b51078d724619774cc97334f4516ff6ba391446f83795daaa",
         "candidate": "b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e"}
assert len(qt["sessions"]) == 4
assert {(x["role"], x["view"]) for x in qt["sessions"]} == {
    (role, view) for role in roles for view in ("builtin", "proton")}
for session in qt["sessions"]:
    assert session["status"] == "PASS" and session["rc"] == 0
    assert session["archive_sha256"] == roles[session["role"]] and session["manifest_files"] == 636
files = {"from_old_changed_list": "changed", "pool_names": "pool-names", "names": "names"}
changes = {}
for (key, name), count in zip(files.items(), (18, 24, 33), strict=True):
    assert len((root / name).read_bytes().splitlines()) == count
    changes[key + "_count"] = count
    changes[key + "_sha256"] = sha(name)
print(json.dumps(dict(
    job_id="p1-subscription-browser-recovery-2026-12-27-9d1ceeea", candidate=code, parent=parent, task_sha=task,
    task_sha256=(root / "card.sha256").read_text().split()[0],
    card_sha256=(root / "card.sha256").read_text().split()[0],
    bundle_ref=ref, bundle_sha256=sha("code.bundle"), candidate_tar_sha256=sha("input/candidate.tar"),
    parent_tar_sha256=prev["candidate_tar_sha256"], prior_report_sha=report, prior_task_sha=prior,
    prior_report_md_sha256=hashlib.sha256(git("show", report + ":" + pair + ".md")).hexdigest(),
    prior_report_json_sha256=sha("input/previous.json"), supply_changes=changes,
    control_archive_expected_sha256="5e1b0a5889b7702b51078d724619774cc97334f4516ff6ba391446f83795daaa",
    candidate_archive_expected_sha256="b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e",
    previous_qt_manifest_sha256=qt["manifest"]["sha256"],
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

Сохраните identity.json, TREE.json, sources.sha256. Проверьте target-heads с 30bff0ad. Любое движение укажите отдельно. Если одна роль отсутствует или не прошла сверку, пропустите её и зависимое сравнение, сохраните BLOCKED или FAIL для входа. Пройдите доступные сессии, не засчитывая полную пару. Если нет обеих ролей, выполните только доступную часть B и оформите отчёт.

## B. Контракты и поиск принятого кеша

В прежнем [ТЗ 2822ebaf](https://github.com/1521572-lang/xgw/blob/2822ebaf2b4dc1c7a5865eff3dcaa627f055f71c/docs/handoff/P2-NOBLE-BROWSER-IMAGE-REUSE-THINKCENTRE-2026-12-17.md) каталог создавался как `/var/tmp/xgw-noble-browser-image.XXXXXXXX/cache`. [Отчёт b484ceb1](https://github.com/1521572-lang/xgw/blob/b484ceb1c22bb25e79186ff43c94bea95eb87bfc/docs/reports/2026-12-17T2007Z_p2-noble-browser-image-reuse.md) закрепил SHA-256 образа `41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8` и записи `f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad`. При известном другом пути к этому же кешу задайте абсолютный BROWSER_CACHE_DIR. При отсутствии переменной будет проверен только прежний шаблон. Не сканируйте весь диск. Не считайте отсутствие переменной доказательством утраты образа.

~~~bash
cd "$pin/candidate"
test_py=${TEST_PY:-/usr/bin/python3}
[[ "$test_py" = /* && -x "$test_py" && $EUID != 0 ]]
mkdir -m 700 "$pin/contract-home" "$pin/contract-tmp"
command -v qemu-img
df -h "$pin" "$HOME"
contract_rc=0
env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 \
    TMPDIR="$pin/contract-tmp" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 10s 5m "$test_py" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --junitxml="$pin/contracts.xml" tests/test_subscription_browser_recovery.py \
    tests/test_noble_browser_image.py tests/test_noble_vm_shutdown.py \
    2>&1 | tee "$pin/contracts.log" || contract_rc=$?
printf 'CONTRACTS RC=%s\n' "$contract_rc"
helper=(/usr/bin/python3 -B -P -m docs.helpers.noble_browser_recovery)
where=()
if [[ -n ${BROWSER_CACHE_DIR:-} ]]; then where=(--cache "$BROWSER_CACHE_DIR"); fi
locate_rc=0
PYTHONPATH=. "${helper[@]}" locate "${where[@]}" >"$pin/locate.json" || locate_rc=$?
printf 'LOCATE RC=%s\n' "$locate_rc"
if [[ $locate_rc = 0 ]]; then
    install -m 0400 "$pin/locate.json" "$pin/source.json"
fi
~~~

Ожидается 20 новых проверок, 5 проверок образов и 4 проверки выключения без пропусков. При сбое зафиксируйте первую ошибку и не используйте помощник, если нарушен контракт его безопасности. Для LOCATE код 0 и origin=ACCEPTED ведут сразу в D. Код 77 и MISSING ведут в C. Если явно заданный путь отсутствует, сначала повторите locate без --cache, сохранив оба исхода. Код 1 означает отклонённый вход. Сохраните ошибку, не загружайте этот образ, не снимайте защиту и не правьте его. При отсутствии доверенного источника можно отдельно выполнить C на чистой базе. Не засчитывайте испорченный кеш как принятый.

## C. Только при отсутствии проверенной пары

Выполните один раз на отдельной копии принятого Noble. Это самостоятельная подготовка окружения по прежней процедуре. Новая пара получит собственные суммы и статус REBUILT. Не подгоняйте её под старые хеши. Пропустите C, если уже есть ACCEPTED.

**Хост, тот же Bash**

~~~bash
[[ $EUID != 0 && ! -e "$pin/source.json" ]]
sha256sum --strict -c "$pin/image.sha256"
df -h "$pin" "$HOME"
prepared="$pin/browser-prepared.qcow2"
test ! -e "$prepared"
qemu-img create -f qcow2 -F qcow2 -b "$(realpath "$XGW_NOBLE_IMAGE")" "$prepared"
~~~

Запустите только подготовленный дочерний диск. Разрешена временная пользовательская сеть QEMU для получения зависимостей без проброса портов и доступа к ресурсам хоста. Используйте отдельный instance-id и последовательную консоль. Не подключайте диски с исходниками, архивами XGW, результатами или личными файлами. Не переносите в образ ключи, пароли и токены. Все команды установки ниже выполняются только внутри гостя. Не используйте другие версии при недоступности требуемой.

**Подготовительная VM, Ubuntu 24.04 amd64**

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "$(uname -m)" = x86_64 ]]
systemd-detect-virt --vm --quiet
. /etc/os-release
[[ "$ID" = ubuntu && "$VERSION_ID" = 24.04 ]]
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
sudo -n apt-get update
sudo -n apt-get install -y python3-venv
browser_root=$(mktemp -d /var/tmp/xgw-panel-release-playwright.XXXXXXXX)
printf 'BROWSER_ROOT=%s\n' "$browser_root"
python3 -m venv "$browser_root/venv"
py=$browser_root/venv/bin/python
"$py" -m pip download --index-url https://pypi.org/simple --no-deps --only-binary=:all: \
    --dest "$browser_root" 'playwright==1.66.0'
wheel=playwright-1.66.0-py3-none-manylinux1_x86_64.whl
(cd "$browser_root" && printf '%s  %s\n' \
    1c761e39d5b665e38d99abf939781ea41d4d23a18c161683816c353d9726a143 "$wheel" | sha256sum --strict -c -)
"$py" -m pip install --index-url https://pypi.org/simple --only-binary=:all: "$browser_root/$wheel"
"$py" -m pip freeze
setup_rc=0
for engine in firefox chromium; do
    dep_rc=0
    sudo -n "$py" -m playwright install-deps "$engine" || dep_rc=$?
    printf 'DEPENDENCIES_%s RC=%s\n' "$engine" "$dep_rc"
    browser_rc=0
    PLAYWRIGHT_BROWSERS_PATH="$browser_root/browsers" "$py" -m playwright install "$engine" \
        || browser_rc=$?
    printf 'DOWNLOAD_%s RC=%s\n' "$engine" "$browser_rc"
    if (( dep_rc || browser_rc )); then setup_rc=1; fi
done
test "$setup_rc" = 0
for item in firefox-1586 chromium-1259 chromium_headless_shell-1259; do
    test -d "$browser_root/browsers/$item"
done
printf 'BROWSER_SETUP=PASS\n'
~~~

Сохраните BROWSER_ROOT и лог подготовки локально. При любом исходе выполните в этом госте `sync` и один `sudo -n systemctl poweroff`, дождитесь завершения QEMU. При сбое подготовки не создавайте кеш. Укажите доступность входов, первую ошибку и исход выключения. Не устанавливайте пакеты на хост. В случае успешной подготовки передайте на хосте PREP_SERIAL_LOG, PREP_QEMU_RC и BROWSER_ROOT из этого запуска.

**Хост, сохранение нового образа**

~~~bash
[[ $EUID != 0 && ${PREP_SERIAL_LOG:?} = /* && -f "$PREP_SERIAL_LOG" ]]
[[ ${PREP_QEMU_RC:?} =~ ^[0-9]+$ && ${BROWSER_ROOT:?} = /var/tmp/xgw-* ]]
check_rc=0
qemu-img check -f qcow2 "$prepared" || check_rc=$?
/usr/bin/python3 -I -B docs/helpers/noble_vm_shutdown.py --serial-log "$PREP_SERIAL_LOG" \
    --qemu-exit "$PREP_QEMU_RC" --image-check-exit "$check_rc" | tee "$pin/PREP-SHUTDOWN.json"
sha256sum "$prepared" >"$pin/prepared.sha256"
sha256sum --strict -c "$pin/image.sha256"
mkdir -p -m 700 "$HOME/.cache/xgw"
keep=$(mktemp -d "$HOME/.cache/xgw/noble-browser.XXXXXXXX")
PYTHONPATH=. "${helper[@]}" seal --accepted "$XGW_NOBLE_IMAGE" --prepared "$prepared" \
    --cache "$keep/cache" --serial-log "$PREP_SERIAL_LOG" --qemu-exit "$PREP_QEMU_RC" \
    --browser-root "$BROWSER_ROOT" >"$keep/source.json"
chmod 0400 "$keep/source.json"
install -m 0400 "$keep/source.json" "$pin/source.json"
sha256sum --strict -c "$pin/prepared.sha256" "$pin/image.sha256"
~~~

Принятая база и подготовленная копия должны остаться неизменными. После успешного SEAL сохраните самостоятельный образ, запись и source.json в закрытом каталоге пользователя для дальнейшего использования. В отчёт войдут только суммы и публичные версии. Не публикуйте локальный путь. Для нового образа основание доверия — происхождение от принятого диска, успешная проверка подготовки и две независимые офлайн-сессии браузеров.

## D. Две отдельные VM без сети

Вернитесь в `$pin/candidate`. До создания оверлеев закрепите source.json и обе суммы. Для старого образа обязательно совпадение с исходными суммами. Для нового обязателен успешный C. Не меняйте source.json между проверками. Этот файл и локальные журналы содержат пути.

~~~bash
cd "$pin/candidate"
sha256sum "$pin/source.json" >"$pin/source.sha256"
/usr/bin/python3 -I -B - "$pin" <<'PY'
import json, re, sys
from pathlib import Path
pin = Path(sys.argv[1])
source = json.loads((pin / "source.json").read_bytes())
assert source["schema"] == 1 and source["playwright"] == "1.66.0"
assert source["accepted_sha256"] == "b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747"
image, record = source["image_sha256"], source["record_sha256"]
assert all(re.fullmatch("[0-9a-f]{64}", value) for value in (image, record))
if source["origin"] == "ACCEPTED":
    assert image == "41128ebe163c90dcd0ae02a8cc19c70a04c889e9a4a7b54970188375c87874b8"
    assert record == "f3e284fff4854a8da9755b31e50c26fcb13ca0d534fb47f22ef3a9a93cffc3ad"
else:
    assert source["origin"] == "REBUILT"
    assert json.loads((pin / "PREP-SHUTDOWN.json").read_bytes())["state"] == "PASS"
cache = Path(source["cache"])
assert cache.is_absolute() and cache.resolve(strict=True) == cache
assert not any(c in str(cache) for c in ("\n", "\r", "\\"))
assert re.fullmatch(r"/var/tmp/xgw-[A-Za-z0-9._-]+", source["browser_root"])
expected = {key: source[key] for key in
            ("schema", "playwright", "browser_root", "image_sha256", "accepted_sha256")}
assert json.loads((cache / "browser-base.json").read_bytes()) == expected
(pin / "cache.path").write_text(str(cache) + "\n")
(pin / "browser.sha256").write_text(
    f"{image}  {cache}/browser-base.qcow2\n{record}  {cache}/browser-base.json\n")
print("CACHE_SOURCE=" + source["origin"], "IMAGE=" + image, "RECORD=" + record)
print("BROWSER_ROOT=" + source["browser_root"])
PY
read -r cache <"$pin/cache.path"
sha256sum --strict -c "$pin/image.sha256" "$pin/browser.sha256" "$pin/source.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
for engine in firefox chromium; do
    rc=0
    PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_browser_image overlay \
        --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
        --cache "$cache" --work "$pin/$engine" >"$pin/OVERLAY-$engine.json" || rc=$?
    printf 'OVERLAY_%s RC=%s\n' "$engine" "$rc"
done
~~~

Проверьте разные пути trial.qcow2 и их backing на одну проверенную пару. Запускайте только успешные `$pin/firefox/trial.qcow2` и `$pin/chromium/trial.qcow2` по очереди в KVM, 4 vCPU, 4096 МБ. Для каждого свой instance-id, отдельный serial log со старта и пустой диск результатов. Оба строго с `-nic none`, без общих каталогов. Подключите содержимое `$pin/input` через readonly=on, смонтируйте ro,noatime. Не подключайте другие диски с хоста. В каждом госте передайте абсолютные XGW_INPUT_DIR и XGW_RESULT_DIR, PASS_ID равный firefox или chromium, BROWSER_ROOT из сверенной записи. Запускайте проверки XGW в браузере только в этих гостях. При ошибке одного движка продолжите второй в независимой VM, если источники целы.

## E. Две роли в каждом браузере

Внутри каждого гостя как обычный пользователь, Bash. При нарушении изоляции остановите проверки в этом госте. При ошибке сессии сохраните исходный лог и продолжайте вторую роль. Отдельный аудит читает оба лога и коды возврата до добавления статусов очистки.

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
[[ ${PASS_ID:?} = firefox || $PASS_ID = chromium ]]
[[ ${BROWSER_ROOT:?} = /var/tmp/xgw-* ]]
TEST_PY="$BROWSER_ROOT/venv/bin/python"
test -x "$TEST_PY"
inputs=$XGW_INPUT_DIR
(cd "$inputs" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' 03ed7b9ede67da12d583dca5271c61d3425e854e09e3e0dcf613fb9071163139 "$inputs/candidate.tar" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-subscription-ui.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-subscription-browser-recovery-2026-12-27-9d1ceeea-$PASS_ID"
mkdir "$out" "$work/src" "$work"/{home,tmp,runtime}
tar -xf "$inputs/candidate.tar" -C "$work/src"
cd "$work/src"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$out/OFFLINE.log"
cat /proc/sys/kernel/random/boot_id >"$out/boot-id"
ip netns list >"$out/ns-before"
test ! -s "$out/ns-before"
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
view=$PASS_ID
for role in control candidate; do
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
        --browser-root "$BROWSER_ROOT" >"$log" 2>&1 || rc=$?
    printf '%s-%s RC=%s seconds=%s\n' "$role" "$view" "$rc" "$((SECONDS-start))" >>"$out/rc.log"
    cat "$log"
done
cat "$out/rc.log"
audit_rc=0
env -i HOME="$work/home" TMPDIR="$work/tmp" LANG=C.UTF-8 PATH=/usr/bin:/bin \
    PYTHONPATH=.:src "$TEST_PY" -B -P -m docs.helpers.subscription_browser_results \
    --engine "$view" --results "$out" >"$out/audit.log" 2>&1 || audit_rc=$?
cat "$out/audit.log"
printf 'AUDIT RC=%s\n' "$audit_rc" >>"$out/rc.log"
~~~

**Критерии**

- Оба архива должны дать `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=24` в каждой VM. Обе роли требуют RC=0, правильный ARCHIVE, MANIFEST=MATCH FILES=636, IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS и SUBSCRIPTION_UI=PASS с правильной ролью и движком.
- Playwright 1.66.0, Firefox 162.0 и Chromium 160.0.8195.19. В каждой роли две отдельные выдачи SERVED_ASSETS=PASS FILES=8 для ширин 1280 и 390. В каждом госте нужен `BROWSER_AUDIT=PASS ENGINE=<движок> SESSIONS=2 VIEWPORTS=4`. Проверки на синтетических журналах в B не входят в эти числа.
- Контроль должен показать все семь имён. У кандидата шесть строк во вкладке «Все», два свежих ответа Active и Slow по умолчанию. «Белые списки» исключены. Проверяются клавиатура, смена фокуса, aria-pressed, подсказки, Escape, Tab, Space, групповые действия, переключение FreePool, смена числа свежих ответов 2 → 0 → 2 при отказе и восстановлении демо. Запросы записи и ошибки страницы недопустимы. Внешние серверы не используются.
- Если одна роль недоступна, аудит пары не пройдёт. Разделите в отчёте отсутствие входов, ошибки окружения, ошибки теста и дефекты интерфейса. Не редактируйте исходники, критерии, журналы и манифесты ради получения PASS.

## F. Проверка очистки и выключения

При любом исходе выполните доступные шаги в обоих гостях. Убедитесь в отсутствии работающей панели, процессов браузеров, новых сетевых пространств и временной установки вне приватного префикса. При раннем отказе штатно выключите VM даже при невозможности сформировать манифест. Весь вывод после формирования results.sha256 направляйте только в serial log.

~~~bash
set +e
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

В хостовом Bash из A после каждого QEMU укажите PASS_ID, QEMU_RC, XGW_SERIAL_LOG и абсолютный RESULT_COPY с извлечённой копией каталога результатов. При сбое одной проверки сохраните его и выполните остальные доступные сверки отдельно.

~~~bash
[[ $PASS_ID = firefox || $PASS_ID = chromium ]]
[[ $EUID != 0 && ${QEMU_RC:?} =~ ^[0-9]+$ ]]
[[ ${XGW_SERIAL_LOG:?} = /* && -f "$XGW_SERIAL_LOG" ]]
check_rc=0
qemu-img check -f qcow2 "$pin/$PASS_ID/trial.qcow2" || check_rc=$?
/usr/bin/python3 -I -B "$pin/tools/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$check_rc" \
    | tee "$pin/$PASS_ID/SHUTDOWN.json"
sha256sum --strict -c "$pin/image.sha256"
sha256sum --strict -c "$pin/source.sha256" "$pin/browser.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
[[ ${RESULT_COPY:?} = /* ]]
(cd "$RESULT_COPY" && sha256sum --strict -c results.sha256 && sha256sum results.sha256)
~~~

Сравните суммы манифестов с serial log и перечитайте коды из rc.log. После выключения каждого гостя проверьте `CLEANUP_FINAL=0`, успешное завершение обеих проверок очистки, неизменность образов и входов. У Firefox и Chromium должны быть разные boot-id. Публикуйте только факт различия. Подготовительная VM не входит в число офлайн-прогонов.

## G. Единый отчёт

При любом исходе одним коммитом в `docs/thinkcentre-updates` опубликуйте ровно пару `docs/reports/p1-subscription-browser-recovery-2026-12-27-9d1ceeea.{md,json}`. Используйте schema=1. В JSON перенесите верхние поля identity.json. При неполном PIN заполните подтверждённое, остальное null. До коммита сверьте MD и JSON. Укажите время UTC, коды возврата, длительность и фактические версии, SHA-256 входов, нового исходного tar, обоих архивов, образа браузеров и его JSON, журналов и манифестов. При REBUILT добавьте SHA-256 подготовительного образа и колеса, имена сборок браузеров, исход установки зависимостей, выключения и SEAL. Сохраните локально кеш и обе роли для следующего этапа.

Раздельно укажите PIN, TREE, TARGET_HEADS, CONTRACTS, LOCATE, PREPARE, PREP_SHUTDOWN, SEAL, CACHE_SOURCE, OVERLAY, OFFLINE_GUEST, ARCHIVE_DELTA, четыре пары «роль и движок» с восемью исходами по ширине, AUDIT, CLEANUP, MANIFEST, SHUTDOWN. Запишите первую ошибку даже при последующем восстановлении. При использовании исторической пары подготовка и SEAL получают SKIPPED. При свежей паре отметьте новое происхождение и фактические хеши. Не приписывайте ей хеш исторического кеша.

Четыре Qt-сессии перенесите из 0b408c79 как QT_PREVIOUS=PASS с явной ссылкой на предыдущий прогон. Браузерная часть требует 4/4 новых сессий, 8/8 размеров, обеих независимых VM, сверки результатов и штатного выключения. Полный автоматический результат 8/8 допустим только при совпадении поставки и пар архивов, принятых контрактах и выполнении этих критериев. Ручной осмотр остаётся UI_MANUAL=BLOCKED. HOST_READY, HOST_RELOAD и APPLY остаются SKIPPED. LIVE_RUSTDESK, LIVE_YOUTUBE и DAY_SELECTIVE остаются NOT_RUN. SYSTEMD_RELOAD_PENDING требует решения владельца.

В публикацию не включайте адреса, URL демо, cookies, секреты, пути хоста и гостя, boot-id, source.json, образы, скриншоты, исходные логи, XML и архивы. Исходные свидетельства сохраните локально. При наличии identity.json перед коммитом выполните сверку из корня ветки отчётов в том же Bash.

~~~bash
python3 -I -B - "$pin/identity.json" docs/reports/p1-subscription-browser-recovery-2026-12-27-9d1ceeea.json <<'PY'
import json, sys
from pathlib import Path
pins, report = (json.loads(Path(arg).read_bytes()) for arg in sys.argv[1:])
assert report["schema"] == 1
for key, value in pins.items():
    assert report[key] == value, key
print("REPORT_PINS=PASS")
PY
~~~
