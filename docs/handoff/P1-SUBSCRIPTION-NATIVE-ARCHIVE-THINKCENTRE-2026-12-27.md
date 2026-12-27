# ThinkCentre · P1 · Подписки и RustDesk · нативная сборка в изолированной Ubuntu 24.04

**Flash · одно задание `p1-subscription-native-archive-2026-12-27-81a2ef1a` · 27 декабря 2026 года.**

[Автоматическая приёмка интерфейсов](https://github.com/1521572-lang/xgw/blob/b8a2beadb5326f18dd89c02ab60a5f018ce02f00/docs/reports/p1-subscription-browser-recovery-2026-12-27-9d1ceeea.md) завершена. Закройте отдельный пробел из [репетиции поставки 6ed5f481](https://github.com/1521572-lang/xgw/blob/6ed5f48112db126d3ad94b88e5cc734676cefe32/docs/reports/p1-subscription-access-2026-12-26-aac0ed94.md). При подготовке архива b555e481 использовали нативный компонент v0.2.0. Требуется подтвердить, что штатная компиляция из исходников даёт те же байты. Выполните контрольную сборку v0.2.0 и две независимые сборки кандидата в одноразовой VM. Одинаковый результат двух сборок при расхождении с принятым архивом означает FAIL.

| Вход | Значение |
|---|---|
| [Код](https://github.com/1521572-lang/xgw/commit/81a2ef1a7190e353cc3f2bb217151b85a967645b) | `81a2ef1a7190e353cc3f2bb217151b85a967645b` |
| Родитель бандла | `9d1ceeeac464ddfdf30c44f74f78cca138a9866b` |
| Ref | `refs/heads/codex/subscription-native-archive-20261227` |
| Bundle SHA-256 | `0dd8473c75b8616ee976611beb62e0d987845a30abeb0c36ced80dd9d4bd19ab` |
| candidate.tar SHA-256 | `20c4c1d4c57c82f18949f4bf73aba2a6951f040a861fffaab079ed64714f3c4a` |
| Отчёт и прежнее ТЗ | `b8a2beadb5326f18dd89c02ab60a5f018ce02f00` / `83c149f07ec62c607a0e8e08f70adc9ea2800ee2` |
| Контроль v0.2.0 | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Контрольный Linux-архив v0.2.0, 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Архив подписок из репетиции, 2 223 007 байт | `b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e` |
| Принятый базовый Noble | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

**Границы.** Без sudo, установки пакетов, изменения приоритетов и служб на хосте. Не читать рабочие конфигурацию, БД или журналы. Не менять маршруты, DNS, правила, ядра, RustDesk, действующие копии и архивы. Не выполнять установку XGW, перезагрузку systemd, выпуск, подпись, публикацию двоичных файлов, push тега или слияние. Не запускать повторный полный CI, Qt и браузеры. Для установки зависимостей используйте только отдельный гостевой диск без исходников и архивов. Компиляция и встроенные проверки сборщика выполняются обычным пользователем в другой VM без сети. Не понижайте версии пакетов и не отключайте проверку подписей.

## A. Источники и предыдущий результат

Bash в корне полной копии на хосте. Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP и абсолютные XGW_NOBLE_IMAGE, XGW_BASELINE_ARCHIVE, XGW_UPGRADE_ARCHIVE. Для сравнения нужны сохранённые архивы `ae5c6b30…` и `b555e481…`. Прежний контроль FreePool `5e1b0a58…` используется только при восстановлении манифеста браузерного задания из метаданных. Его архив не требуется.

~~~bash
set -euo pipefail
umask 077
task=$TASK_SHA
code=81a2ef1a7190e353cc3f2bb217151b85a967645b
parent=9d1ceeeac464ddfdf30c44f74f78cca138a9866b
ref=refs/heads/codex/subscription-native-archive-20261227
report=b8a2beadb5326f18dd89c02ab60a5f018ce02f00
prior=83c149f07ec62c607a0e8e08f70adc9ea2800ee2
pair=docs/reports/p1-subscription-browser-recovery-2026-12-27-9d1ceeea
old=a433622221c81fa6270696ac14428bf54b99c929
card=docs/handoff/P1-SUBSCRIPTION-NATIVE-ARCHIVE-THINKCENTRE-2026-12-27.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-native-archive.bundle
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
test "$(git rev-parse "$prior^")" = 0b408c79523af6bd3ba282f834e9f8a529844059
git show "$report:$pair.md" | sha256sum | grep -Fx '92956382f00368f9524114522019b52acbd01d38d713ba1ce8f262df697f92ed  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '318a0ea7097f334323d9d8764a07bbd9a4658755785b71a72e99e2410f8aa470  -'
git show "$prior:docs/handoff/P1-SUBSCRIPTION-BROWSER-RECOVERY-THINKCENTRE-2026-12-27.md" | sha256sum | grep -Fx '159c05ff58041809ada6be53cd2bb3fde19ebe7d63568d13cb8ed6f7483d6773  -'
git show "$prior:docs/handoff/artifacts/xgw-p1-subscription-browser-recovery.bundle" | sha256sum | grep -Fx '6c3c7b911e5d5802a63975f5fd5772fd27391b4600d36d2d1adb043ce934867b  -'
git show 25acd208aca76c4ed104f6b8615819c2d55ac18d:docs/reports/2026-12-20T1504Z_p1-linux-release-toolchain.md | sha256sum | grep -Fx '266171c249ff6abbae3cd42c98978c73dc78db84bbdc792c20b431c6d027149e  -'
pin=$(mktemp -d /var/tmp/xgw-native-archive.XXXXXXXX)
mkdir "$pin"/{input,tools,candidate}
git show "$task:$card" | sha256sum | tee "$pin/card.sha256"
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 0dd8473c75b8616ee976611beb62e0d987845a30abeb0c36ced80dd9d4bd19ab "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git show -s --format=%P "$parent")" = 9ebdf2b003c98b227acdc76823670cdae81b13c3
git diff --name-only "$parent" "$code" >"$pin/helpers"
diff -u - "$pin/helpers" <<'LIST'
docs/helpers/release_native_audit.py
tests/test_release_native_audit.py
LIST
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
sha256sum "$pin/helpers" | grep -Fx "772bb0134262c06937d395baf0cb90cb4ce2327631c85842681f7741d49cc545  $pin/helpers"
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '03ed7b9ede67da12d583dca5271c61d3425e854e09e3e0dcf613fb9071163139  -'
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
printf '%s  %s\n' 20c4c1d4c57c82f18949f4bf73aba2a6951f040a861fffaab079ed64714f3c4a candidate.tar >"$pin/input/sources.sha256"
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
                           (parent, pool, target), (1, 8, 52), strict=True):
    assert row == dict(target=rev, target_only=0, candidate_only=ahead)
print("TREE=PASS FILES=710 CHANGED=0")
PY
git -c http.version=HTTP/1.1 ls-remote --heads origin \
    refs/heads/main refs/heads/integration/proton-ui-20261211 | tee "$pin/target-heads.txt"
git show "$report:$pair.json" >"$pin/input/previous.json"
printf '%s  %s\n' 318a0ea7097f334323d9d8764a07bbd9a4658755785b71a72e99e2410f8aa470 previous.json >>"$pin/input/sources.sha256"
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
assert prev["candidate_tar_sha256"] == "03ed7b9ede67da12d583dca5271c61d3425e854e09e3e0dcf613fb9071163139"
assert prev["bundle_sha256"] == "6c3c7b911e5d5802a63975f5fd5772fd27391b4600d36d2d1adb043ce934867b"
assert prev["card_sha256"] == "159c05ff58041809ada6be53cd2bb3fde19ebe7d63568d13cb8ed6f7483d6773"
assert prev["automatic_acceptance"] == prev["audit"]["status"] == "PASS"
assert prev["matrix"]["total_sessions_passed"] == prev["matrix"]["browser_viewports_passed"] == 8
assert prev["seal"]["cache_image_sha256"] == "7ae7f78f1ab5926b2e26a8e84c2c8c51ccc49ee8156f747ef5b45b4e11849489"
assert prev["seal"]["cache_record_sha256"] == "009d95badd1603fa85a6fad24e89129861c3c762192d40118391a2b65719c5b2"
assert prev["inputs"]["files"]["candidate.tar"] == "03ed7b9ede67da12d583d5271c61d3425e854e09e3e0dcf613fb9071163139"
archive_sha = prev["candidate_tar_sha256"]
old_inputs = dict(prev["inputs"]["files"])
old_inputs["candidate.tar"] = archive_sha
order = ("candidate.tar", "previous.json", "pool-names", "control.tar.gz", "candidate.tar.gz")
manifest = "".join(old_inputs[name] + "  " + name + "\n" for name in order).encode()
expected = "d6ad5cebb1c84a20b43d70cbe942ad1c4a21665893f5044fea464418b1769333"
assert hashlib.sha256(manifest).hexdigest() == prev["inputs"]["sources_sha256"] == expected
assert old_inputs["candidate.tar.gz"] == "b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e"
(root / "previous-sources.sha256").write_bytes(manifest)
files = {"from_old_changed_list": "changed", "pool_names": "pool-names", "names": "names"}
changes = {}
for (key, name), count in zip(files.items(), (18, 24, 33), strict=True):
    assert len((root / name).read_bytes().splitlines()) == count
    changes[key + "_count"] = count
    changes[key + "_sha256"] = sha(name)
print(json.dumps(dict(
    job_id="p1-subscription-native-archive-2026-12-27-81a2ef1a", candidate=code, parent=parent, task_sha=task,
    task_sha256=(root / "card.sha256").read_text().split()[0],
    card_sha256=(root / "card.sha256").read_text().split()[0],
    bundle_ref=ref, bundle_sha256=sha("code.bundle"), candidate_tar_sha256=sha("input/candidate.tar"),
    parent_tar_sha256=prev["candidate_tar_sha256"], prior_report_sha=report, prior_task_sha=prior,
    prior_report_md_sha256=hashlib.sha256(git("show", report + ":" + pair + ".md")).hexdigest(),
    prior_report_json_sha256=sha("input/previous.json"), supply_changes=changes,
    previous_sources_sha256=expected, control_source="30bff0adb238e87b833bdc267fc7cb5741235d5e",
    control_archive_expected_sha256="ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236",
    candidate_archive_expected_sha256="b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e",
    helper_files_sha256=sha("helpers"), tree_sha256=sha("TREE.json")
), indent=2))
PY
cat "$pin/identity.json"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/control.tar" "$target"
printf '%s  %s\n' e664a2eafec9d50f5c882b43b022ee7794de881835997f8252117470da2b76a8 control.tar >>"$pin/input/sources.sha256"
install -m 0400 "$pin/names" "$pin/input/"
printf '%s  %s\n' d184065e6badba490184d067e9fdefed5a10f826e643caa01b45102216cc02dd names >>"$pin/input/sources.sha256"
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
copy_input "${XGW_BASELINE_ARCHIVE:-}" baseline.tar.gz ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236
copy_input "${XGW_UPGRADE_ARCHIVE:-}" rehearsal.tar.gz b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e
[[ ${XGW_NOBLE_IMAGE:?} = /* ]]
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$pin/image.sha256"
sha256sum --strict -c "$pin/image.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
echo PIN=PASS
~~~

По Git восстановите полную сумму parent.tar. В таблице MD и `inputs.files["candidate.tar"]` отчёта b8a2bead пропущены два символа `ca`. Верхнее поле candidate_tar_sha256 и контрольная сумма sources.sha256 подтверждают полное значение. Если есть XGW_BROWSER_SOURCES, укажите путь к сохранённому исходному sources.sha256 и выполните `cmp "$pin/previous-sources.sha256" "$XGW_BROWSER_SOURCES"`. Иначе укажите PRIOR_LOCAL=NOT_AVAILABLE. Старый отчёт и свидетельства не правьте. Сверьте обе целевые ветки с 30bff0ad. Любое движение укажите отдельно.

При ошибке PIN или TREE остановитесь до VM. Отсутствие архивов запишите отдельно, подмена и перезапись входов запрещены. Если архивы отсутствуют, продолжите доступные контракты и сборки на закреплённых исходниках. Для общего PASS нужны обе исходные копии.

## B. Контракты помощника и подготовительный диск

Временные тесты на маленьких искусственных архивах на хосте через уже установленный Python с pytest. Цель — проверить различение повторяемости, совпадения с эталоном и изменений в манифесте. Если pytest недоступен, отметьте BLOCKED для контрактов и продолжайте независимые проверки. Не подключайте к тестам рабочие файлы XGW.

~~~bash
cd "$pin/candidate"
test_py=${TEST_PY:-/usr/bin/python3}
[[ "$test_py" = /* && $EUID != 0 ]]
mkdir -m 700 "$pin/contract-home" "$pin/contract-tmp"
contract_rc=0
env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 \
    TMPDIR="$pin/contract-tmp" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 10s 5m "$test_py" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --junitxml="$pin/contracts.xml" tests/test_release_native_audit.py \
    tests/test_release_archive_delta.py 2>&1 | tee "$pin/contracts.log" || contract_rc=$?
printf 'CONTRACTS RC=%s\n' "$contract_rc"
df -h "$pin" "$HOME"
sha256sum --strict -c "$pin/image.sha256"
base=$(realpath "$XGW_NOBLE_IMAGE")
prepared="$pin/native-prepared.qcow2"
test ! -e "$prepared"
qemu-img create -f qcow2 -F qcow2 -b "$base" "$prepared"
~~~

Ожидается 16 новых проверок и 17 проверок сравнения архивов. Зафиксируйте фактические числа. Подготовка продолжается только при проверенном базовом образе. При нехватке диска сообщите о ней без удаления чужих данных или прежних свидетельств.

## C. Воспроизведение среды сборки

Основание — [отчёт о принятой нативной сборке](https://github.com/1521572-lang/xgw/blob/25acd208aca76c4ed104f6b8615819c2d55ac18d/docs/reports/2026-12-20T1504Z_p1-linux-release-toolchain.md) и [штатный процесс выпуска](https://github.com/1521572-lang/xgw/blob/30bff0adb238e87b833bdc267fc7cb5741235d5e/.github/workflows/linux-release-provenance.yml). На ThinkCentre libc уже обновлена до 8.14 по отчёту 6ed5f481. Для гостя выбран снимок пакетов около времени принятой сборки 20 декабря, 15:00 UTC. [Ubuntu Snapshot Service](https://snapshot.ubuntu.com/) поддерживает выбор времени в APT для Noble. Доступность конкретного снимка и версий определите по подписанным индексам и симуляции установки. Не считать их доступными заранее.

Загрузите только дочерний native-prepared.qcow2 с временным сетевым адаптером QEMU для получения пакетов Ubuntu, без общих каталогов, проброса портов, исходников, входных и выходных дисков XGW. Используйте отдельный instance-id и последовательную консоль от запуска до выхода QEMU. Убедитесь, что вошли именно в нового гостя. В этом госте можно дождаться завершения фонового APT. Не снимайте блокировки вручную. Источники и ключи остаются штатными. Выполните в госте как обычный пользователь.

~~~bash
set -euo pipefail
umask 077
export LC_ALL=C
[[ $EUID != 0 && "$(uname -m)" = x86_64 ]]
systemd-detect-virt --vm --quiet
. /etc/os-release
[[ $ID = ubuntu && $VERSION_ID = 24.04 && $(dpkg --print-architecture) = amd64 ]]
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
df -h / /var/tmp
cat /proc/sys/kernel/random/boot_id
gcc_pin='13.3.0-6ubuntu2~24.04.2'
glibc_pin='2.39-0ubuntu8.13'
stamp=20261220T150000Z
printf 'SNAPSHOT=%s\n' "$stamp"
for package in libc6 libc6-dev libc-bin gcc-13; do
    version=$(dpkg-query -W -f='${Version}' "$package" 2>/dev/null || true)
    printf 'BEFORE %s %s\n' "$package" "${version:-not-installed}"
    desired=$glibc_pin
    if [[ $package = gcc-13 ]]; then desired=$gcc_pin; fi
    if [[ -n $version ]] && dpkg --compare-versions "$version" gt "$desired"; then
        echo 'PREPARE=BLOCKED NEWER_PACKAGE=1'
        exit 77
    fi
done
deps=(make gcc "gcc-13=$gcc_pin" "libc6=$glibc_pin" "libc6-dev=$glibc_pin"
      "libc-bin=$glibc_pin" pkg-config liblua5.4-dev libnetfilter-queue-dev
      libnfnetlink-dev libmnl-dev libcap-dev zlib1g-dev)
sudo -n apt-get update -o APT::Update::Error-Mode=any --snapshot "$stamp"
apt policy -S "$stamp" gcc-13 libc6 libc6-dev libc-bin
simulation=$(mktemp)
sudo -n apt-get install --snapshot "$stamp" --simulate --no-install-recommends --no-remove \
    "${deps[@]}" | tee "$simulation"
if grep -Eq '^Remv |will be DOWNGRADED' "$simulation"; then
    echo 'PREPARE=BLOCKED PACKAGE_REPLACEMENT=1'
    exit 77
fi
sudo -n apt-get install --snapshot "$stamp" --no-install-recommends --no-remove -y "${deps[@]}"
test "$(dpkg-query -W -f='${Version}' gcc-13)" = "$gcc_pin"
for package in libc6 libc6-dev libc-bin; do
    test "$(dpkg-query -W -f='${Version}' "$package")" = "$glibc_pin"
done
/usr/bin/cc --version
/usr/bin/ld --version
/usr/bin/python3 --version
dpkg-query -W -f='${binary:Package} ${Version}\n' "${deps[@]%%=*}" base-files
echo PREPARE=PASS
~~~

Сохраните вывод policy, симуляцию и фактические версии локально. При ошибке получения индексов, отсутствии версий или несовместимости пакетов укажите точную фазу BLOCKED и первую причину. Не подменяйте снимок, не используйте --allow-downgrades или неподписанные пакеты. Не переходите к SEAL после отказа подготовки. При любом исходе выполните в этом госте `sync` и один `sudo -n systemctl poweroff`. Дождитесь выхода QEMU. Проверьте штатное выключение даже при отказе подготовки.

## D. Хост после выхода подготовительной VM

Передайте PREP_SERIAL_LOG и PREP_QEMU_RC. После проверки выключения переходите к сохранению образа только при PREPARE=PASS. Для подготовленного образа используйте тот же код проверки происхождения и выключения, что у принятого браузерного кеша. Сохраните путь к закрытому каталогу и суммы локально. Запускайте только новый trial.qcow2.

~~~bash
cd "$pin/candidate"
[[ $EUID != 0 && ${PREP_SERIAL_LOG:?} = /* && -f "$PREP_SERIAL_LOG" ]]
[[ ${PREP_QEMU_RC:?} =~ ^[0-9]+$ ]]
check_rc=0
qemu-img check -f qcow2 "$prepared" || check_rc=$?
/usr/bin/python3 -I -B docs/helpers/noble_vm_shutdown.py --serial-log "$PREP_SERIAL_LOG" \
    --qemu-exit "$PREP_QEMU_RC" --image-check-exit "$check_rc" | tee "$pin/PREP-SHUTDOWN.json"
sha256sum "$prepared" >"$pin/prepared.sha256"
sha256sum --strict -c "$pin/image.sha256"
~~~

**Только после успешной подготовки и выключения**

~~~bash
mkdir -p -m 700 "$HOME/.cache/xgw"
keep=$(mktemp -d "$HOME/.cache/xgw/noble-native.XXXXXXXX")
PYTHONPATH=. /usr/bin/python3 -B -P - "$base" "$prepared" "$keep" "$PREP_SERIAL_LOG" \
        "$PREP_QEMU_RC" "$pin" <<'PY'
import json, os, sys
from pathlib import Path
from docs.helpers.noble_image_cache import create_overlay, digest, seal_image
assert os.geteuid() != 0
base, prepared, keep, serial, rc, pin = sys.argv[1:]
image = Path(keep) / "cache/native-base.qcow2"
accepted = "b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747"
sealed = seal_image(Path(base), accepted, Path(prepared), image, Path(serial), int(rc))
record = image.with_suffix(".json")
meta = dict(schema=1, snapshot="20261220T150000Z", accepted_sha256=accepted,
            prepared_sha256=digest(Path(prepared)), image_sha256=sealed)
record.write_text(json.dumps(meta, sort_keys=True) + "\n")
record.chmod(0o400)
print(json.dumps(meta, sort_keys=True))
create_overlay(image, sealed, Path(pin) / "native")
PY
sha256sum "$keep/cache/native-base."{qcow2,json} >"$pin/cache.sha256"
sha256sum --strict -c "$pin/image.sha256" "$pin/prepared.sha256" "$pin/cache.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
~~~

Загрузите `$pin/native/trial.qcow2` в отдельной KVM с 4 vCPU, 4096 МБ, новым instance-id и отдельным журналом загрузки. Строго `-nic none`, без общих каталогов. Подключите содержимое `$pin/input` через readonly=on, смонтируйте ro,noatime. Укажите гостю абсолютные XGW_INPUT_DIR и XGW_RESULT_DIR для отдельного пустого диска результатов.

## E. Нативная сборка в офлайн-госте

Внутри второй VM, Bash от обычного пользователя. Архивы для сравнения лежат на носителе только для чтения. Каждая сборка получает свою распаковку исходников, HOME, TMPDIR и пустой выходной каталог. Все три используют неизменённый packaging/build_release.py, который компилирует нативный компонент, проверяет комплект и запуск CLI из архива. Не используйте release_repack для сборки и не копируйте готовые компоненты.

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
(cd "$inputs" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' 20c4c1d4c57c82f18949f4bf73aba2a6951f040a861fffaab079ed64714f3c4a "$inputs/candidate.tar" \
    e664a2eafec9d50f5c882b43b022ee7794de881835997f8252117470da2b76a8 "$inputs/control.tar" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-native.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-subscription-native-archive-2026-12-27-81a2ef1a"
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
    PYTHONPATH=. "${audit[@]}" compare --baseline "$inputs/baseline.tar.gz" \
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

**Критерии.** Проверьте фактический запуск компилятора по всем трём логам. TOOLCHAIN должен вернуть ok=true, список differences пустой. При расхождении дополнительных версий пакетов сохраните независимое сравнение собранных архивов для диагностики, не засчитывайте полное совпадение окружения. Проверка control должна воспроизвести v0.2.0 (`ae5c6b30…`). Сборки first и second должны совпасть побайтно друг с другом и с `b555e481…`. Проверяйте исходные sidecar в каталогах dist до копирования. В результатах имена копий различаются, содержимое sidecar сохраняет каноническое имя.

В audit.json ожидаются ok=true, reproducible=true, 766 элементов в каждом архиве, ровно 33 изменения поставки от v0.2.0, соответствующие исходникам, и 0 отличий каждой сборки от своего эталона. Изменения gzip при равных членах тоже означают расхождение. При отказе отдельно укажите SHA-256 и размер, sidecar_ok, same_order, changed_members, changed_outside_bundle, изменения бинарного файла, манифеста, пакетов и компилятора. Не исправляйте манифест вручную. Не публикуйте и не устанавливайте результат.

## F. Сохранение свидетельств и выключение

При любом исходе выполните доступные проверки, сохраните первую ошибку и штатно выключите гостя. Убедитесь в отсутствии оставшихся процессов сборки. После составления results.sha256 статус манифеста направляйте только в serial log. Даже при раннем отказе до появления out выполните sync и одно выключение.

~~~bash
set +e
(
    set -euo pipefail
    [[ "$(ls /sys/class/net)" = lo ]]
    [[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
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

На хосте передайте QEMU_RC, XGW_SERIAL_LOG и абсолютный RESULT_COPY с извлечённой копией каталога результатов. Сверьте хеш манифеста с serial log и прочитайте все коды в rc.log. При сбое выключения сохраните ошибку и продолжите независимые сверки. Загрузки двух VM должны иметь разные boot-id.

~~~bash
PASS_ID=native
[[ $EUID != 0 && ${QEMU_RC:?} =~ ^[0-9]+$ ]]
[[ ${XGW_SERIAL_LOG:?} = /* && -f "$XGW_SERIAL_LOG" ]]
check_rc=0
qemu-img check -f qcow2 "$pin/$PASS_ID/trial.qcow2" || check_rc=$?
/usr/bin/python3 -I -B "$pin/tools/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$check_rc" \
    | tee "$pin/$PASS_ID/SHUTDOWN.json"
sha256sum --strict -c "$pin/prepared.sha256" "$pin/cache.sha256" "$pin/image.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
[[ ${RESULT_COPY:?} = /* ]]
(cd "$RESULT_COPY" && sha256sum --strict -c results.sha256 && sha256sum results.sha256)
~~~

## G. Единый обезличенный отчёт

При любом исходе опубликуйте одним коммитом в `docs/thinkcentre-updates` только пару `docs/reports/p1-subscription-native-archive-2026-12-27-81a2ef1a.{md,json}`. Используйте schema=1. Перенесите верхние поля из identity.json. При неполном PIN заполните подтверждённое, остальное null. Укажите UTC, фактические версии и суммы, коды и время фаз, первую ошибку, доступность пакетов, PREPARE, PREP_SHUTDOWN, SEAL, OFFLINE_GUEST, TOOLCHAIN, CONTRACTS, три сборки, три проверки сумм, четыре сравнения, AUDIT, CLEANUP, MANIFEST и SHUTDOWN. Для предыдущего отчёта укажите PRIOR_SOURCES и PRIOR_LOCAL. Неверный хеш даёт FAIL для входа. Недоступные внешние зависимости дают BLOCKED с причиной. Одинаковые сборки с неверным содержимым не заменяют принятые архивы.

Для JSON сформируйте inputs.files из фактического sources.sha256, не перепечатывайте хеши. Включите полный SHA-256 манифеста и число записей. Сверьте те же поля в MD. Не публикуйте сырой вывод, локальные пути, boot-id, адреса, настройки, токены, архивы или образы. Сохраните локально исходные контрольные архивы и свидетельства, при успешной подготовке также пару native-base.qcow2 / native-base.json. UI_MANUAL остаётся BLOCKED. HOST_READY, HOST_RELOAD и APPLY остаются SKIPPED. LIVE_RUSTDESK, LIVE_YOUTUBE и DAY_SELECTIVE остаются NOT_RUN. При наличии identity.json перед коммитом из корня ветки отчётов проверьте поля и длины сумм.

~~~bash
python3 -I -B - "$pin" docs/reports/p1-subscription-native-archive-2026-12-27-81a2ef1a <<'PY'
import hashlib, json, re, sys
from pathlib import Path
pin, pair = map(Path, sys.argv[1:])
pins = json.loads((pin / "identity.json").read_bytes())
data = json.loads(pair.with_suffix(".json").read_bytes())
md = pair.with_suffix(".md").read_text()
assert data["schema"] == 1
for key, value in pins.items():
    assert data[key] == value, key
raw = (pin / "input/sources.sha256").read_bytes()
files = {}
for line in raw.decode().splitlines():
    sha, name = line.split("  ", 1)
    assert re.fullmatch("[0-9a-f]{64}", sha) and name not in files
    files[name] = sha
assert data["inputs"]["files"] == files
assert data["inputs"]["sources_sha256"] == hashlib.sha256(raw).hexdigest()
assert data["inputs"]["count"] == len(files)
assert files["candidate.tar"] == data["candidate_tar_sha256"]
for field in ("candidate", "task_sha", "card_sha256", "bundle_sha256",
              "candidate_tar_sha256", "parent_tar_sha256"):
    assert data[field] in md, field
print("REPORT_PINS=PASS")
PY
~~~
