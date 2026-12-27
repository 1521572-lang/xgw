# ThinkCentre · P1 · Подписки и RustDesk · Повтор 12 проверок и полного CI

**Flash, выполните одно задание на Ubuntu 24.04 amd64 и опубликуйте одну пару MD и JSON.** На хосте разрешены Git, сверка сохранённых файлов и управление QEMU от обычного пользователя. Тесты и команды с sudo только в одноразовой VM. Начинайте с точной команды с -n, при необходимости запросите пароль только в окне гостя. Не трогайте рабочий шлюз, RustDesk, хостовые сервисы, журналы, сеть, настройки и БД. Без внешнего трафика, установки, изменения приоритетов, слияния, тега или выпуска.

| Поле | Значение |
| --- | --- |
| ID | `p1-subscription-access-r2-2026-12-27-69b53876` |
| Кандидат | [`69b538766a8e59204973e2c0aa347c6ef12bc98e`](https://github.com/1521572-lang/xgw/commit/69b538766a8e59204973e2c0aa347c6ef12bc98e) |
| Родитель и основа бандла | `aac0ed94be1d7a04e25b27b52ccc55bb3e1e7412` |
| Ветка | `refs/heads/codex/subscription-access-r2-20261227` |
| Бандл | `docs/handoff/artifacts/xgw-p1-subscription-access-r2.bundle` |
| SHA-256 бандла | `5c851806c4b0ebbe93c08c7a7b0697bf4df5e5aec6a503c3cd2d459f79ce875d` |
| SHA-256 candidate.tar | `fb23e8b1f32b3bc12540910025ada33c9485cc7b4c67df4fe479d0eae063da71` |
| SHA-256 parent.tar | `8646e9fcda693a12a4d5437a627411035aa44a4f638e867ca8fee18e643fccd1` |
| SHA-256 контрольного JUnit | `894a622dd34a66cd2f790a1d7387a87d9d7b47804414eb602c2f362a875429ec` |
| Отчёт | [`6ed5f48112db126d3ad94b88e5cc734676cefe32`](https://github.com/1521572-lang/xgw/blob/6ed5f48112db126d3ad94b88e5cc734676cefe32/docs/reports/p1-subscription-access-2026-12-26-aac0ed94.md) · [JSON](https://github.com/1521572-lang/xgw/blob/6ed5f48112db126d3ad94b88e5cc734676cefe32/docs/reports/p1-subscription-access-2026-12-26-aac0ed94.json) |
| Предыдущее ТЗ | [`d846a7b6cd602414276c100cb06313a9595e09ff`](https://github.com/1521572-lang/xgw/blob/d846a7b6cd602414276c100cb06313a9595e09ff/docs/handoff/P1-SUBSCRIPTION-ACCESS-THINKCENTRE-2026-12-26.md) |

В отчёте 6ed5f481 на aac0ed94 при 6 571 случае зарегистрированы 12 падений, 6 460 успешных и 99 пропусков. ACCESS 30/31 и NFT 17/18 содержат одно и то же падение. Сводка и аудит не прошли. Цель R2 — подтвердить устранение каждого падения при неизменных именах, полном покрытии групп и сохранении всех результатов исходной базы. Если независимая часть доступна, выполните её при любом исходе предыдущей. Сохраните первые ошибки, все повторы и исходные XML отдельно.

1. В REGRESSION три варианта sing-box и два преддопуска ротации используют действующие выходы VLESS. Проверьте прежние числа участников, выбор по стране и отказы при неоднозначности. Заглушка blackhole с совпадающим префиксом не должна участвовать в выборе.
2. Во всех шести вариантах приоритета YouTube проверьте маршруты персонального устройства, пула или блокировки и общей подписки для TCP 21115–21119 и UDP 21116. При потере обработчика политика RustDesk сохраняется. Явное выключение убирает все шесть правил и сохраняет прочие настройки. Прямой выход по умолчанию выключен.
3. В ACCESS и NFT проверьте точные списки правил output, containers, prerouting и forward в режимах QUIC reject и proxy. Дополнительное разрешение UDP 443 относится к forward при reject. Сверьте имя цепочки по исходному журналу, если он сохранён. Прежний отчёт относит третью строку к output. При ином результате сохраните имя цепочки, режим и обезличенную разницу. Для обоих режимов требуется реальный nft -c в госте с правами root.
4. В ACCESS сохраните проверки «Отвечают» и запрета меток «белые списки», включая частичное обновление, закрепление и отложенный конфиг. Проверка реальных публичных серверов RustDesk, сеанса на обоих устройствах и YouTube остаётся отдельной задачей.

## A. Проверка происхождения в полной копии на хосте

В Bash задайте TASK_SHA и TASK_SHA256 из NEXT_STEP, XGW_NOBLE_IMAGE и XGW_QT_CACHE из предыдущего прогона. XGW_CI_BASELINE_XML — путь к исходному unit-qt/junit.xml из da46c4e2 (6 540 случаев). XGW_FAILED_XML — отдельный unit-qt/junit.xml из 6ed5f481 (6 571). Укажите XGW_PRIOR_PIN_LOG и XGW_PRIOR_TREE для сохранённых pin.log и TREE.json из 6ed5f481. Пути абсолютные. Отсутствие старых файлов фиксируйте отдельно. Основной PIN и совпадение дерева обязательны до старта VM. Если отсутствует контрольный JUnit, полный прогон и отдельные группы всё равно нужны, сравнение с исходной базой и итоговый аудит получат BLOCKED.

~~~bash
set -euo pipefail
umask 077
task=$TASK_SHA
code=69b538766a8e59204973e2c0aa347c6ef12bc98e
parent=aac0ed94be1d7a04e25b27b52ccc55bb3e1e7412
ref=refs/heads/codex/subscription-access-r2-20261227
report=6ed5f48112db126d3ad94b88e5cc734676cefe32
prior=d846a7b6cd602414276c100cb06313a9595e09ff
pair=docs/reports/p1-subscription-access-2026-12-26-aac0ed94
old=a433622221c81fa6270696ac14428bf54b99c929
card=docs/handoff/P1-SUBSCRIPTION-ACCESS-R2-THINKCENTRE-2026-12-27.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-access-r2.bundle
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
test "$(git rev-parse "$prior^")" = da46c4e2866b042b46c5ee045f1099a78e4e8205
test "$(git rev-parse "$prior^^^")" = fcb0871f745e6bda2f09f8a078638327d264f9a3
git show "$report:$pair.md" | sha256sum | grep -Fx '95f36265b62cc93ee923f839ab3ba525b90fcb962dec25c775fc2cc938fd6878  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '302fb5be1bd67c44ce52e1fbd8306d7fae63c509be24ac458ce7167922964172  -'
git show "$prior:docs/handoff/P1-SUBSCRIPTION-ACCESS-THINKCENTRE-2026-12-26.md" | sha256sum | grep -Fx '8580a251d7f5d29601d78dcda1a194811ca2f5c45a73318715b97eaaa96f36d9  -'
git show "$prior:docs/handoff/artifacts/xgw-p1-subscription-access.bundle" | sha256sum | grep -Fx 'a1360b1fce7fcb309d2cf218185e7a454c4693f55338011ac0f62f0c32a56b08  -'
dns_pair=docs/reports/p1-freepool-dns-ci-2026-12-26-a4336222
git show "$prior^:$dns_pair.md" | sha256sum | grep -Fx '1d5f12bb2039ad20c174681b076e559842cee8cc30a1b6db7581b06ba1a83343  -'
git show "$prior^:$dns_pair.json" | sha256sum | grep -Fx '2bed42f7b2a732a3ec26fa1b9e51d431ff5717752afb16dc66af2eff4975e826  -'
pin=$(mktemp -d /var/tmp/xgw-access.XXXXXXXX)
mkdir "$pin"/{input,tools,candidate}
git show "$task:$card" | sha256sum | tee "$pin/card.sha256"
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 5c851806c4b0ebbe93c08c7a7b0697bf4df5e5aec6a503c3cd2d459f79ce875d "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git show -s --format=%P "$parent")" = 7104cc243666e54a9277bb701c72a22bcf1b1d50
test "$(git show -s --format=%P "$parent^")" = "$old"
git diff --name-only "$parent" "$code" >"$pin/retry"
diff -u - "$pin/retry" <<'LIST'
tests/test_nft.py
tests/test_singbox_generations.py
tests/test_xray_restart_sections.py
tests/test_zapret2_management.py
LIST
git diff --exit-code "$target" "$code" -- packaging third_party
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '8646e9fcda693a12a4d5437a627411035aa44a4f638e867ca8fee18e643fccd1  -'
git -c tar.umask=0002 archive --format=tar "$parent^" | sha256sum | grep -Fx 'd924df6bd7bcf72129d307c84ae5807fd99697d44ed8f8cf2970c75c1b280b60  -'
git -c tar.umask=0002 archive --format=tar "$old" | sha256sum | grep -Fx '744b948c84257b163892eaa6184f00ea988f21888f1141cda2a4d631c75af2ea  -'
git -c tar.umask=0002 archive --format=tar "$pool" | sha256sum | grep -Fx '8cb0fc9de744022b4fc563eff23222fe122ded75b464cb2aa249f9f304aba597  -'
git -c tar.umask=0002 archive --format=tar "$target" | sha256sum | grep -Fx 'e664a2eafec9d50f5c882b43b022ee7794de881835997f8252117470da2b76a8  -'
git diff --name-only "$pool" "$parent" | sha256sum | grep -Fx '82eb23803a2a81350b56c459c52e85c5e9b61d51939fd7ec0b537abfc3e62540  -'
git diff --name-only "$pool" "$code" | sha256sum | grep -Fx '0449b60736662d80a03f2f369747ffc7e349f0f2fd56b2fd8974afc37fdd1f9c  -'
ship=(README.md pyproject.toml config.example.toml src packaging vpn_ui third_party)
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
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
printf '%s  %s\n' fb23e8b1f32b3bc12540910025ada33c9485cc7b4c67df4fe479d0eae063da71 candidate.tar >"$pin/input/sources.sha256"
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
                           (parent, pool, target), (1, 5, 49), strict=True):
    assert row == dict(target=rev, target_only=0, candidate_only=ahead)
print("TREE=PASS FILES=710 CHANGED=0")
PY
git -c http.version=HTTP/1.1 ls-remote --heads origin \
    refs/heads/main refs/heads/integration/proton-ui-20261211 | tee "$pin/target-heads.txt"
git show "$report:$pair.json" >"$pin/input/previous.json"
printf '%s  %s\n' 302fb5be1bd67c44ce52e1fbd8306d7fae63c509be24ac458ce7167922964172 previous.json >>"$pin/input/sources.sha256"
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
assert prev["candidate_tar_sha256"] == "8646e9fcda693a12a4d5437a627411035aa44a4f638e867ca8fee18e643fccd1"
assert prev["bundle_sha256"] == "a1360b1fce7fcb309d2cf218185e7a454c4693f55338011ac0f62f0c32a56b08"
assert prev["card_sha256"] == "8580a251d7f5d29601d78dcda1a194811ca2f5c45a73318715b97eaaa96f36d9"
files = {"from_old_changed_list": "changed", "pool_names": "pool-names", "names": "names"}
changes = {}
for (key, name), count in zip(files.items(), (18, 24, 33), strict=True):
    assert len((root / name).read_bytes().splitlines()) == count
    changes[key + "_count"] = count
    changes[key + "_sha256"] = sha(name)
print(json.dumps(dict(
    job_id="p1-subscription-access-r2-2026-12-27-69b53876", candidate=code, parent=parent, task_sha=task,
    task_sha256=(root / "card.sha256").read_text().split()[0],
    card_sha256=(root / "card.sha256").read_text().split()[0],
    bundle_ref=ref, bundle_sha256=sha("code.bundle"), candidate_tar_sha256=sha("input/candidate.tar"),
    parent_tar_sha256=prev["candidate_tar_sha256"], prior_report_sha=report, prior_task_sha=prior,
    prior_report_md_sha256=hashlib.sha256(git("show", report + ":" + pair + ".md")).hexdigest(),
    prior_report_json_sha256=sha("input/previous.json"), supply_changes=changes,
    corrected_predecessor=git("rev-parse", prior + "^").decode().strip(),
    retry_files_sha256=sha("retry"), tree_sha256=sha("TREE.json")
), indent=2))
PY
cat "$pin/identity.json"
prior_file() {
    local src=$1 name=$2 digest=$3
    if [[ -z "$src" || ! -f "$src" ]]; then
        echo "$name=BLOCKED"
    elif [[ "$src" = /* ]] && printf '%s  %s\n' "$digest" "$src" | sha256sum --strict --status -c -; then
        echo "$name=PASS"
    else
        echo "$name=FAIL"
    fi
}
prior_file "${XGW_PRIOR_PIN_LOG:-}" PIN_LOG ff9398668447d757f4215f2e48a5c65fb0e4682bbfac1444ca911cc527006154
prior_file "${XGW_PRIOR_TREE:-}" OLD_TREE d6e3f6c1f52aa46caad400532bc5408c469146fb6bbec0df5fa97c19b2f59a2a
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
copy_input "${XGW_CI_BASELINE_XML:-}" baseline.xml 894a622dd34a66cd2f790a1d7387a87d9d7b47804414eb602c2f362a875429ec
copy_input "${XGW_FAILED_XML:-}" failed.xml f1876d8704a5acbf25eb3b5b180f01ea2575f8c23837d128a7241826de4dcde7
[[ ${XGW_NOBLE_IMAGE:?} = /* && ${XGW_QT_CACHE:?} = /* ]]
df -h "$pin" "$XGW_QT_CACHE"
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$pin/image.sha256"
printf '%s  %s\n' \
    56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b "$XGW_QT_CACHE/unit-qt-base.qcow2" \
    db7ddd3ea7621ec81230405f88ba978b2344ae64507b63c5379684fa87e9be8c "$XGW_QT_CACHE/unit-qt-base.json" \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_QT_CACHE/unit-qt-environment.txt" >"$pin/cache.sha256"
sha256sum --strict -c "$pin/image.sha256"
sha256sum --strict -c "$pin/cache.sha256"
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
echo PIN=PASS
~~~

Отдельно зафиксируйте исправления к 6ed5f481. В нём перепутаны три суммы списков и ссылка на предыдущий отчёт. Цепочка по Git должна дать `d846a7b6^ = da46c4e2` и `da46c4e2^^ = fcb0871f`. Подтвердите локальные свидетельства по pin.log и TREE.json, если доступны. В identity.json поля from_old_changed_list, pool_names и names относятся к спискам путей поставки от a4336222, 8510bc16 и 30bff0ad соответственно. Полный список от 8510bc16 включает тесты и имеет отдельную сумму. Сверьте target-heads с 30bff0ad, сообщите о любом движении веток. Не меняйте старый отчёт и не подменяйте входы.

R2 меняет только четыре файла тестов. При TREE=PASS архивную VM, нативную сборку и упаковку не повторяйте. Репетиция с SHA-256 `b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e` относится к aac0ed94. Сохраните оба архива и протоколы для следующего этапа.

## B. Изолированная регрессия

Создайте оверлей командой `create_guest ci`. Загрузите `$pin/ci/trial.qcow2` с `-nic none`, без общих каталогов, с новым instance-id. Используйте KVM, 4 vCPU и 4096 МБ как в контрольном прогоне. В госте задайте абсолютные точки монтирования XGW_INPUT_DIR для входов только для чтения и XGW_RESULT_DIR для отдельного диска результатов. Внешний лимит VM должен учитывать время всех групп и выключения. В блоке B используется тот же пользователь и venv, что в da46c4e2. При любом исходе выполните C.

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
TEST_PY="$HOME/dns-env/bin/python"
test -x "$TEST_PY"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
work=$(mktemp -d /var/tmp/ci.XXXXXX)
out="$XGW_RESULT_DIR/p1-subscription-access-r2-2026-12-27-69b53876"
mkdir "$out" "$work/src"
archive=candidate.tar
mkdir "$work"/{home,tmp,runtime}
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
    local label=$1 rc=0
    shift
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
        XDG_RUNTIME_DIR="$work/runtime" PYTHONPATH=.:src:tests XGW_ROOT="$work/root-$label" \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 \
        timeout -k 10s 60m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
        -v --tb=short --junitxml="$out/$label.xml" "$@" >"$out/$label.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$label" "$rc" | tee -a "$out/rc.log"
}
focus REGRESSION \
    tests/test_singbox_generations.py::test_preview_and_direct_bridge_use_member_tag_country \
    tests/test_xray_restart_sections.py::test_automatic_preflight_with_only_spare_bridges \
    tests/test_xray_restart_sections.py::test_automatic_rotation_preflight_reports_unresolved_member_counts \
    tests/test_zapret2_management.py::test_selective_youtube_client_priority
focus ACCESS tests/test_subscription_access.py \
    tests/test_build_release.py::test_rehearsal_bundle_uses_only_pinned_inputs \
    tests/test_zapret2.py::test_rustdesk_policy_is_scoped_and_keeps_source_routes \
    tests/test_nft.py::test_rustdesk_kernel_offload_keeps_both_transports_in_capture \
    tests/test_daemon_main.py::test_rustdesk_zapret_change_preserves_only_current_vpn \
    tests/test_daemon_main.py::test_label_during_partial_refresh_retires_old_pin_and_pending_config \
    tests/test_panel.py::test_subscription_replies_require_fresh_health_and_exclude_old_labels
focus POOL tests/test_gui_pool_replies.py
focus CORE \
    tests/test_media_range_proof.py tests/test_playback_seek_flow.py tests/test_playback_seek_replay.py \
    tests/test_release_ci_evidence.py tests/test_release_measured_health.py \
    tests/test_release_pool_replies_probe.py tests/test_release_stable_health.py \
    tests/test_selective_day_evidence.py tests/test_selective_fallback_evidence.py \
    tests/test_selective_split_evidence.py tests/test_selective_vpn_return.py tests/test_selective_vpn_seek.py \
    tests/test_release_ci_summary.py tests/test_release_web_rollback.py \
    tests/test_selective_admission.py tests/test_standalone_cdn_compare.py
printf '%s  %s\n' 90f08c7de822cfcaf96e333935359524d2d2981ae74cf42d334117314f823f30 tests/run_unit_ci.sh | sha256sum --strict -c -
rc=0
start=$SECONDS
sudo -n /usr/bin/systemd-run --wait --pipe --collect --unit=xgw-subscription-access-r2 \
    --uid="$(id -u)" --gid="$(id -g)" --working-directory="$work/src" \
    --property=KillMode=control-group --property=TimeoutStopSec=30s \
    --property=RuntimeMaxSec=490min --setenv=XGW_CI_QT_TIMEOUT=30m \
    /usr/bin/timeout -k 30s 480m /usr/bin/bash tests/run_unit_ci.sh "$TEST_PY" "$out/unit-qt" \
    >"$out/UNIT_QT.log" 2>&1 || rc=$?
printf 'UNIT_QT RC=%s seconds=%s\n' "$rc" "$((SECONDS-start))" | tee -a "$out/rc.log"
args=(--require-passed "$out/ACCESS.xml" --require-passed "$out/POOL.xml" --require-passed "$out/CORE.xml")
args+=(--require-passed "$out/REGRESSION.xml")
if [[ -f "$XGW_INPUT_DIR/baseline.xml" ]]; then
    args+=(--require-added-in-focus 31 --baseline "$XGW_INPUT_DIR/baseline.xml")
else
    echo BASELINE_JUNIT=BLOCKED | tee -a "$out/rc.log"
fi
focus DNS tests/test_dns_protection.py \
    tests/test_net.py::test_strict_dns_waits_for_the_applied_generation_and_recovers
nft_rc=0
sudo -n /usr/bin/timeout -k 20s 12m /usr/bin/env \
    PATH=/usr/sbin:/usr/bin:/sbin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    "PYTHONPATH=$work/src:$work/src/src:$work/src/tests" "XGW_ROOT=$work/fake-root" \
    "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -v -ra --tb=short \
    -k 'real_nft or rustdesk' --junitxml="$work/NFT.xml" tests/test_nft.py \
    >"$out/NFT.log" 2>&1 || nft_rc=$?
if [[ -f "$work/NFT.xml" ]]; then sudo -n cat "$work/NFT.xml" >"$out/NFT.xml"; fi
printf 'NFT RC=%s\n' "$nft_rc" | tee -a "$out/rc.log"
if [[ -f "$out/DNS.xml" ]]; then args+=(--require-passed "$out/DNS.xml"); fi
summary_rc=0
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_ci_summary "$out/unit-qt" "${args[@]}" \
    >"$out/UNIT_SUMMARY.json" || summary_rc=$?
printf 'UNIT_SUMMARY RC=%s\n' "$summary_rc" | tee -a "$out/rc.log"
if [[ -f "$XGW_INPUT_DIR/baseline.xml" && -f "$out/DNS.xml" && -f "$out/NFT.xml" ]]; then
audit_rc=0
PYTHONPATH=. /usr/bin/python3 -B -P - "$out" "$XGW_INPUT_DIR" <<'PY' >"$out/AUDIT.log" 2>&1 || audit_rc=$?
import json
import sys
from collections import Counter
from pathlib import Path

from docs.helpers.acceptance_test_gate import read
from docs.helpers.release_ci_summary import SUITES
from docs.helpers.release_ci_evidence import main as evidence_main
from docs.helpers.noble_image_cache import digest

root = Path(sys.argv[1])
inputs = Path(sys.argv[2])
source = Path.cwd()
summary = json.loads((root / "UNIT_SUMMARY.json").read_bytes())
rc = (root / "rc.log").read_text().splitlines()
for label in ("ACCESS", "REGRESSION", "POOL", "CORE", "DNS", "NFT", "UNIT_QT", "UNIT_SUMMARY"):
    assert sum(line.startswith(f"{label} RC=0 ") or line == f"{label} RC=0" for line in rc) == 1, label
assert summary["ok"] and summary["focus"]["ok"]
assert summary["focus"]["cases"] == 863 and summary["focus"]["reports"] == 5
groups = {label: read(root / f"{label}.xml", source)
          for label in ("ACCESS", "REGRESSION", "POOL", "CORE", "DNS", "NFT")}
assert {k: len(v) for k,v in groups.items()} == dict(ACCESS=31, REGRESSION=11, POOL=53, CORE=715, DNS=53, NFT=18)
assert groups["POOL"] == read(root / "unit-qt/junit-test_gui_pool_replies.xml", source)
assert all(row["outcome"] == "passed" for group in groups.values() for row in group.values())
assert len(groups["ACCESS"].keys() & groups["NFT"].keys()) == 1
assert all("rustdesk" in key for key in groups["ACCESS"].keys() & groups["NFT"].keys())
baseline = summary["baseline"]
assert baseline["baseline_cases"] == 6540
assert not baseline["missing_tests"] and not baseline["new_skips"]
current = read(root / "unit-qt/junit.xml", source)
original = read(inputs / "baseline.xml", source)
assert len(original) == 6540 and len(current) == 6571
assert Counter(row["outcome"] for row in original.values()) == {"passed": 6441, "skipped": 99}
assert all(current[name] == row for name, row in original.items())
assert set(baseline["added_tests"]) == current.keys() - original.keys() == groups["ACCESS"].keys()
assert all(current[name]["outcome"] == "passed" for name in groups["ACCESS"])
assert summary["total"] == {"passed": 6472, "failure": 0, "error": 0, "skipped": 99}
assert summary["suites"]["test_gui_pool_replies"]["passed"] == 53
assert set(summary["suites"]) == set(SUITES) and len(SUITES) == 8
prior = json.loads((inputs / "previous.json").read_bytes())
failed = {case["test"] for case in prior["ci"]["failures"]}
retry = groups["REGRESSION"].keys() | (groups["ACCESS"].keys() & groups["NFT"].keys())
assert len(failed) == len(retry) == 12
assert {k.removeprefix("tests.") for k in retry} == {k.removeprefix("tests.") for k in failed}
assert all(current[k]["outcome"] == "passed" for k in retry)
print("RETRY=PASS CASES=12")
if (inputs / "failed.xml").is_file():
    last = read(inputs / "failed.xml", source)
    assert last.keys() == current.keys()
    assert {k for k, row in last.items() if row["outcome"] == "failure"} == retry
    assert {k for k, row in last.items() if row != current[k]} == retry
    print("PRIOR_XML=PASS CHANGED=12")
else:
    print("PRIOR_XML=BLOCKED")

names = [f"unit-qt/junit-{suite}.xml" for suite in SUITES] + [
    "unit-qt/junit.xml", "unit-qt/coverage.xml", "POOL.xml", "CORE.xml", "DNS.xml", "NFT.xml", "ACCESS.xml",
    "REGRESSION.xml",
]
manifest = root / "JUNIT.sha256"
hashes = {name: digest(root / name) for name in names}
manifest.write_text("".join(f"{sha}  {name}\n" for name, sha in hashes.items()))
print("MANIFEST_SHA256=" + digest(manifest))
assert evidence_main([
    str(root / "unit-qt"), "--manifest", str(manifest), "--manifest-sha256", digest(manifest),
    "--focus-sha256", "ACCESS=" + hashes["ACCESS.xml"],
    "--focus-sha256", "REGRESSION=" + hashes["REGRESSION.xml"],
    "--focus-sha256", "POOL=" + hashes["POOL.xml"],
    "--focus-sha256", "CORE=" + hashes["CORE.xml"],
    "--focus-sha256", "DNS=" + hashes["DNS.xml"],
    "--focus-sha256", "NFT=" + hashes["NFT.xml"],
]) == 0
print(f"AUDIT=PASS GROUPS={len(SUITES)} FOCUS=863 FILES={len(names)}")
PY
printf 'AUDIT RC=%s\n' "$audit_rc" | tee -a "$out/rc.log"
else
    echo AUDIT=BLOCKED | tee -a "$out/rc.log"
fi
~~~

Ожидаются REGRESSION 11/11, ACCESS 31/31, POOL 53/53, CORE 715/715 и DNS 53/53. Итого 863 уникальных случая в пяти группах. Отдельно NFT 18/18 в госте с правами root. В NFT и ACCESS пересекается только проверка разгрузки RustDesk. В полной группе нужны все 6 540 исходных имён с прежними исходами и 31 добавленный успешный случай из ACCESS. Итого 6 472 успешных и 99 прежних пропусков. Манифест JUNIT.sha256 содержит 16 записей. Сопоставьте 12 прежних отказов с целевыми и полными XML. Если сохранился failed.xml, проверьте, что изменились только эти 12 исходов. Не подменяйте контрольную базу неуспешным прогоном.

### Осмотр интерфейса в госте

При доступном графическом сеансе в изолированной VM откройте демонстрацию из `$work/src` командой `PYTHONPATH=.:src:tests XGW_ROOT="$work/demo-root" "$TEST_PY" -B tests/panel_demo.py --scene work --gui`. Локальную ссылку из терминала открывайте только в госте. Проверьте кнопки «Отвечают» и «Все», клавиатурный фокус и подсказки, отсутствие неподтверждённых записей в начальном списке и сохранение фильтра после опроса. Для пустого состояния повторите с `--scene empty`. Закройте окна и остановите каждый экземпляр перед следующим запуском. Для обоих Qt-интерфейсов проверьте также результаты их отдельных групп JUnit. Не публикуйте ссылку с кодом входа. Укажите, какие интерфейсы просмотрены вручную.

## C. Сохранение и выключение

В VM сохраните результаты и проверьте отсутствие остаточных процессов, новых netns и установки на уровне гостя. При сбое в B сохраните первую ошибку и выполните доступную часть C. Даже при неполном наборе файлов выполните sync и штатно выключите гостя, зафиксируйте время выхода QEMU.

~~~bash
ip netns list >"$out/ns-after"
diff -u "$out/ns-before" "$out/ns-after"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/after.txt"
cmp "$out/before.txt" "$out/after.txt"
test "$(cat "$out/boot-id")" = "$(cat /proc/sys/kernel/random/boot_id)"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
(
    cd "$out"
    shopt -s nullglob
    sha256sum ./*.xml ./*.log ./*.txt ./*.json ./unit-qt/*.xml >results.sha256
    if [[ -f JUNIT.sha256 ]]; then sha256sum JUNIT.sha256 >>results.sha256; fi
    sha256sum --strict -c results.sha256
)
sync
sudo -n systemctl poweroff
~~~

В хостовом Bash из A задайте QEMU_RC и XGW_SERIAL_LOG для этого запуска. После извлечения результатов проверьте results.sha256 и JUNIT.sha256 в каталоге результатов. Сохраните локально оба манифеста, все XML, исходные логи, identity.json и TREE.json.

~~~bash
PASS_ID=ci
[[ $EUID != 0 && ${QEMU_RC:?} =~ ^[0-9]+$ ]]
[[ ${XGW_SERIAL_LOG:?} = /* && -f "$XGW_SERIAL_LOG" ]]
check_rc=0
qemu-img check -f qcow2 "$pin/$PASS_ID/trial.qcow2" || check_rc=$?
/usr/bin/python3 -I -B "$pin/tools/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$check_rc" \
    | tee "$pin/$PASS_ID/SHUTDOWN.json"
sha256sum --strict -c "$pin/image.sha256"
sha256sum --strict -c "$pin/cache.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
~~~

## D. Публикация

При любом исходе одним коммитом в `docs/thinkcentre-updates` опубликуйте `docs/reports/p1-subscription-access-r2-2026-12-27-69b53876.{md,json}`. В JSON со schema=1 возьмите верхние поля из identity.json. Вставьте фактические версии, время UTC, хеши входов, контрольного и неуспешного JUnit, суммы нового JUnit, coverage, сводки и манифестов. При неполном PIN заполните только подтверждённые поля, неизвестные оставьте null. До публикации сверьте пары полей MD и JSON. Если identity.json получен, из корня репозитория в том же Bash проверьте совпадение полей перед коммитом.

~~~bash
python3 -I -B - "$pin/identity.json" docs/reports/p1-subscription-access-r2-2026-12-27-69b53876.json <<'PY'
import json, sys
from pathlib import Path
pins, report = (json.loads(Path(arg).read_bytes()) for arg in sys.argv[1:])
assert report["schema"] == 1
for key, value in pins.items():
    assert report[key] == value, key
print("REPORT_PINS=PASS")
PY
~~~

Раздельно укажите фактические коды, длительности и числа для PIN, PIN_LOG, OLD_TREE, TREE, TARGET_HEADS, CACHE, OFFLINE_GUEST, REGRESSION, ACCESS, POOL, CORE, DNS, NFT, RETRY, PRIOR_XML, UI_MANUAL, UNIT_QT, UNIT_SUMMARY, AUDIT, CI_CLEANUP, CI_SHUTDOWN. Включите восемь групп, покрытие, сверку каждого из 12 имён с прежними отказами даже при сбое общего аудита, сравнение исходов и обезличенную причину каждого сбоя. Не публикуйте исходные XML, логи, пути хоста, адреса, настройки, токены, boot-id, образы или архивы.

Для CI обязательны PIN, неизменная поставка, контрольная база, целевые и полный прогоны, RETRY, сводка, аудит, чистое завершение и выключение. Сбой означает FAIL, отсутствие обязательной фазы — BLOCKED. Недоступные дополнительные сверки старых локальных файлов и ручной осмотр отразите отдельно. Не переносите результаты репетиции как новый прогон. ARCHIVE, NATIVE_BUILD, HOST_SUDO, PRIORITY_CHANGE, HOST_READY, HOST_RELOAD и APPLY остаются SKIPPED. LIVE_RUSTDESK, LIVE_YOUTUBE и DAY_SELECTIVE остаются NOT_RUN.
