# P1 · Android · Допуск обновления APK перед выпуском

**Flash · задание `p1-a31-android-release-2027-01-02-d0773996` · 2 января 2027 года.** A31-P1.3, ветка Android. Сборка APK по [прошлой проверке Android](https://github.com/1521572-lang/xgw/commit/bb22d34bbd1373f50c051156ef571c07a3725c5d) ждёт три ZIP и инструменты. Сейчас проверьте автономный этап до выпуска. Прежняя команда проверяла совместимость, но принимала совпавший отпечаток отладочной версии 8 и не учитывала флаги сборки. Проверьте строгий режим `--release` и прежний режим на синтетических ответах SDK.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в одноразовую VM и обратно, управление VM. Готовая Ubuntu 24.04 amd64, обычный пользователь, без сети с подготовки, `-nic none`. Используйте Python с pytest и синтетические данные. Без sudo, установок, скачиваний, сборки, SDK, Gradle, подписания, реальных сертификатов и ключей, APK, телефона, adb, CI, доступа к шлюзу и запуска сервисов. Исторический APK из Git остаётся в дереве без открытия. При нарушении изоляции или целостности остановитесь. При отсутствии инструмента укажите BLOCKED и выполните независимые фазы. Один отчёт при любом исходе.

| Привязка | Значение |
|---|---|
| Кандидат | `d07739968b72668c21426b65332ef863d25ed1c2` |
| Родитель · диапазоны Go | `4ebbdae97d16b3d9e2f821bc0bce4b20deb42f3f` |
| Исходники Android | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| Объединение A31 и R6 | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| A31 / R6 | `6cd6d8fac0125ae696a16a660d57695b785c3c57` / `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| main / общая база / R2 | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` / `30bff0adb238e87b833bdc267fc7cb5741235d5e` / `cf36f302f41e354e34f79e7bc19fec073bdd0abf` |
| Ref | `refs/heads/codex/a31-android-release-20270102` |
| Бандл SHA-256 | `f85a14f9e19ebefb08a93bf7e2550e63541a2e949bb9780b2dd6dbf93979a88b` |
| candidate.tar | `ad75574c1b040a6d125f856b8a7f789f18b66405ff10976329d8d6256efae955` |
| files · 3 пути | `9ceadbd9fcb929feb80115cbe4867e4a2d611b667ecffc26dabb01e5a3316ad6` |
| sources.sha256 · 16 файлов кандидата и 4 свидетельства | `e4920f5d42d3044d189ab1fa16d1aea96bb428026fbf17c57e9599442d1c3ffa` |
| inputs.sha256 · 2 строки | `a198f83feaf020af68ea1048a671e1f3aea5ad75a6883914f20f37519a25c159` |
| ancestry.txt · 8 строк | `bb1263f780fc023ad2228397e7ed1b52be2fa855e8c71ece6c809a264b1891bd` |
| Поставка · 710 файлов | `9704921034ea9a28fad8a88c66bfdf931887c84c4ad446b2b7a2c2b764b9179e` |
| Предыдущий отчёт / ТЗ | `fcba79f2df96e5faad3b0d3969ba02467b41541b` / `60660a66898f97fc4849d753ed3cb2742ecb5eea` |

## A. Привязка и входы

Запишите UTC начала. Задайте TASK_SHA и TASK_SHA256 из NEXT_STEP. В полной копии Git выполните команды в одной сессии Bash. Сверьте предыдущий отчёт MD/JSON, ТЗ и бандл предыдущего кандидата. Используйте только новое временное дерево.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${TASK_SHA:?} =~ ^[a-f0-9]{40}$ && ${TASK_SHA256:?} =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=d07739968b72668c21426b65332ef863d25ed1c2
ref=refs/heads/codex/a31-android-release-20270102
card=docs/handoff/P1-A31-ANDROID-RELEASE-THINKCENTRE-2027-01-02.md
bundle=docs/handoff/artifacts/xgw-p1-a31-android-release.bundle
parent=4ebbdae97d16b3d9e2f821bc0bce4b20deb42f3f
android=7e48111c6db91672cbf7bc45e98efbfb5cf418af
merge=07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26
orig=6cd6d8fac0125ae696a16a660d57695b785c3c57
base=8bc9b21a6b4089cb8712f4e84e3675d34babbe4c
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
sub=58b3281389036fa42a25a8b5f7aa589df1578e8a
old=cf36f302f41e354e34f79e7bc19fec073bdd0abf
prev=fcba79f2df96e5faad3b0d3969ba02467b41541b
prevTask=60660a66898f97fc4849d753ed3cb2742ecb5eea
pin=$(mktemp -d /var/tmp/xgw-android.XXXXXXXX)
input="$pin/input"
mkdir -m 700 "$input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$ref" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
head -n 10 "$pin/next" | grep -Fq "$task"
grep -Fq 'p1-a31-android-release-2027-01-02-d0773996' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = "316c52310828b536e8a1c71dd9f7c5365e212892"
test "$(git rev-parse "$prev^^")" = "$prevTask"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$merge^")" = "$orig"
test "$(git rev-parse "$merge^2")" = "$sub"
test "$(git rev-parse "$base^")" = "$target"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/a31-singbox-go-scope-20270102' \
    'refs/heads/codex/a31-android-20261231' 'refs/heads/codex/subscription-visibility-no-links-20261231' refs/heads/main refs/heads/integration/proton-ui-20261211 \
    refs/heads/docs/thinkcentre-updates >"$pin/refs"
printf '%s\t%s\n' "$code" "$ref" "$parent" 'refs/heads/codex/a31-singbox-go-scope-20270102' \
    "$android" 'refs/heads/codex/a31-android-20261231' "$sub" 'refs/heads/codex/subscription-visibility-no-links-20261231' \
    "$base" refs/heads/main "$target" refs/heads/integration/proton-ui-20261211 \
    "$docs" refs/heads/docs/thinkcentre-updates >"$pin/expected"
while IFS= read -r line; do grep -Fx "$line" "$pin/refs"; done <"$pin/expected"
git show "$task:$bundle" >"$pin/candidate.bundle"
printf '%s  %s\n' f85a14f9e19ebefb08a93bf7e2550e63541a2e949bb9780b2dd6dbf93979a88b "$pin/candidate.bundle" | sha256sum --strict -c -
git bundle verify "$pin/candidate.bundle"
test "$(git bundle list-heads "$pin/candidate.bundle")" = "$code $ref"
git fetch --no-tags "$pin/candidate.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
git diff --name-only "$parent" "$code" >"$input/files"
test "$(wc -l <"$input/files")" -eq 3
git diff --exit-code "$parent" "$code" -- android/app android/gradle README.md config.example.toml pyproject.toml src packaging vpn_ui third_party
git -c tar.umask=0002 archive --format=tar -o "$input/candidate.tar" "$code"
for key in parent android merge orig base target sub old; do
    printf '%s %s %s\n' "$key" "${!key}" "$(git rev-list --left-right --count "${!key}...$code")"
done >"$pin/ancestry.txt"
printf '%s  %s\n' bb1263f780fc023ad2228397e7ed1b52be2fa855e8c71ece6c809a264b1891bd "$pin/ancestry.txt" | sha256sum --strict -c -
cat >"$input/sources.sha256" <<'SOURCES'
88ceae87157b966d2085ac26f803d5b6e2f9b2681d757663b6099db54243f144  candidate/android/RELEASE-SIGNING.md
bbdf6430188af5f75aecca5be53683afb1e543694c73dc43cc62ba56ca4fdb5c  candidate/android/app/build.gradle.kts
b8f94e199d3416bd72ef1e0a8561b8736453a20d91d836dc4363a9d493144b49  candidate/android/app/src/main/AndroidManifest.xml
e884e7ef9c522a2e95e04a3ce0d49dfbe666a4a3c1a8ac4e559730e4736a6e08  candidate/android/app/src/main/assets/app.js
5158aee84e80d448cd8f798af1461e401ace1a5205e0fb17ad52d2937fa3a3dc  candidate/android/app/src/main/assets/index.html
497c8c2a7e5031f6aa847f88104aa80a93532ec32ee17bdb8d1d2f67a194a9c7  candidate/android/gradle/wrapper/gradle-wrapper.jar
89b54da75e87d66cb11575d073592378ed01658c340ad0b8621b7fcc22b9d37c  candidate/android/gradle/wrapper/gradle-wrapper.properties
1d7de3e53a0503c0ae92fb1ea0a438a793726f6ea625f7239d972f199ca7aec4  candidate/android/verify_apk_update.py
70533600adfc5715e74cd42d4d9ce06940699d7db0271fc2aedb085d56b4a55e  candidate/docs/helpers/android_offline_inputs.py
c4c2334a4efa21759b1d796bb9dad91e7691ac527f1a8a61e6b471e2049c3043  candidate/packaging/release-files.txt
bea981f365c5b51911f92afe82b1e67c0d083f28c2c2dfad738634811b3ca462  candidate/pyproject.toml
ddbaa85795431f7df83e83630b055ef0af0695b9a3a8185505990669386a6369  candidate/src/xgw/gui/proton-files.txt
47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  candidate/tests/conftest.py
1867a0707c3da0d6a108208506f8b8efc0d25481eac13f8f1a1180d20c1e9ebd  candidate/tests/test_android_offline_inputs.py
5fac9702f61469abad3bcc7fa76e7cabd708dd5152b2f302621f915aee68d780  candidate/tests/test_verify_apk_update.py
6653e0a6212c8da2b5be04b89df13016d24a3e708881364dc7a7df2d0de88ddf  candidate/third_party/zapret2/UPSTREAM.json
fd852b17464eedd6adeb9ae426a4487f7a7487b6a678366427ea67ee7d11bc5f  evidence/prev/docs/reports/p1-a31-singbox-go-scope-2027-01-02-4ebbdae9.md
414c39561e1bcf533923e3d60abbacaf630ca9f27008ad4d35b4215f71528598  evidence/prev/docs/reports/p1-a31-singbox-go-scope-2027-01-02-4ebbdae9.json
8dea963fd3b8deb90546d2d2c11c114ac40a163dcfa954a540a3ef0a79ab4eec  evidence/prev/docs/handoff/P1-A31-SINGBOX-GO-SCOPE-THINKCENTRE-2027-01-02.md
51ae9c41a3e47e6afdc4f6ae97675dd041199221c3c0bc25d49b39975c41267f  evidence/prev/docs/handoff/artifacts/xgw-p1-a31-singbox-go-scope.bundle
SOURCES
cat >"$input/inputs.sha256" <<'INPUTS'
ad75574c1b040a6d125f856b8a7f789f18b66405ff10976329d8d6256efae955  candidate.tar
9ceadbd9fcb929feb80115cbe4867e4a2d611b667ecffc26dabb01e5a3316ad6  files
INPUTS
printf '%s  %s\n' e4920f5d42d3044d189ab1fa16d1aea96bb428026fbf17c57e9599442d1c3ffa "$input/sources.sha256" \
    a198f83feaf020af68ea1048a671e1f3aea5ad75a6883914f20f37519a25c159 "$input/inputs.sha256" | sha256sum --strict -c -
test "$(wc -l <"$input/sources.sha256")" -eq 20
test "$(wc -l <"$input/inputs.sha256")" -eq 2
while read -r hash file; do
    case "$file" in
        candidate/*) item="$code:${file#candidate/}" ;;
        evidence/prev/docs/reports/p1-a31-singbox-go-scope-2027-01-02-4ebbdae9.md) item="$prev:docs/reports/p1-a31-singbox-go-scope-2027-01-02-4ebbdae9.md" ;;
        evidence/prev/docs/reports/p1-a31-singbox-go-scope-2027-01-02-4ebbdae9.json) item="$prev:docs/reports/p1-a31-singbox-go-scope-2027-01-02-4ebbdae9.json" ;;
        evidence/prev/docs/handoff/P1-A31-SINGBOX-GO-SCOPE-THINKCENTRE-2027-01-02.md) item="$prevTask:docs/handoff/P1-A31-SINGBOX-GO-SCOPE-THINKCENTRE-2027-01-02.md" ;;
        evidence/prev/docs/handoff/artifacts/xgw-p1-a31-singbox-go-scope.bundle) item="$prevTask:docs/handoff/artifacts/xgw-p1-a31-singbox-go-scope.bundle" ;;
        *) exit 2 ;;
    esac
    git show "$item" | sha256sum | grep -Fx "$hash  -" >/dev/null
done <"$input/sources.sha256"
(cd "$input" && head -n 2 inputs.sha256 | sha256sum --strict -c -)
~~~

Передайте в VM только `candidate.tar`, `files`, `sources.sha256`, `inputs.sha256`. Сохраните локально хеши этих файлов, ancestry.txt и список привязок. Входы VM только для чтения.

## B. Образ и контроль поставки

Задайте XGW_INPUT_DIR и XGW_RESULT_DIR на отдельные носители. Используйте одну сессию Bash внутри гостя. Путь XGW_TEST_PY указывает на готовый Python с pytest. Сохраняйте его как путь к исполняемому файлу в окружении. Для сравнения поставки вычислите SHA по спискам файлов из дерева кандидата. Запишите версии, SHA образа до запуска и режимы монтирования.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 ]]
input=$(realpath -e "${XGW_INPUT_DIR:?}")
result=$(realpath -e "${XGW_RESULT_DIR:?}")
test "$(findmnt -no OPTIONS -T "$input" | tr , '\n' | grep -Fx ro)" = ro
test "$(findmnt -no SOURCE -T "$input")" != "$(findmnt -no SOURCE -T "$result")"
test "$(ls /sys/class/net)" = lo
test "$(find "$result" -mindepth 1 -maxdepth 1 ! -name lost+found -print -quit)" = ""
pin=$(mktemp -d /var/tmp/xgw-release-gate.XXXXXXXX)
out="$pin/out"
mkdir -m 700 "$out" "$pin"/{home,tmp,runtime,root,candidate}
test_py=${XGW_TEST_PY:-"$HOME/dns-env/bin/python"}
[[ "$test_py" = /* && -x "$test_py" ]]
export HOME="$pin/home" TMPDIR="$pin/tmp" XDG_RUNTIME_DIR="$pin/runtime" XGW_ROOT="$pin/root"
export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen
export PIP_NO_INDEX=1 PIP_DISABLE_PIP_VERSION_CHECK=1
unset XGW_XRAY_BIN XGW_SINGBOX_BIN XGW_REGEN_GOLDEN XRAY_LOCATION_ASSET
unset XGW_R05_HOST_NETNS XGW_R05_TRANSITION_ROOT XGW_R05_XRAY_BIN XGW_R05_SINGBOX_BIN
unset XGW_R05_FLAT_XRAY_BIN
printf '%s  %s\n' e4920f5d42d3044d189ab1fa16d1aea96bb428026fbf17c57e9599442d1c3ffa "$input/sources.sha256" \
    a198f83feaf020af68ea1048a671e1f3aea5ad75a6883914f20f37519a25c159 "$input/inputs.sha256" | sha256sum --strict -c -
(cd "$input" && sha256sum --strict -c inputs.sha256) >"$out/inputs.log"
test -f "$input/candidate.tar" && test -f "$input/files"
tar -xf "$input/candidate.tar" -C "$pin/candidate"
(cd "$pin" && head -n 16 "$input/sources.sha256" | sha256sum --strict -c -) >"$out/source-check.log"
test "$(wc -l <"$out/source-check.log")" -eq 16
cd "$pin/candidate"
"$test_py" -I -B - >"$out/payload.sha256" <<'PY'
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
printf '%s  %s\n' 9704921034ea9a28fad8a88c66bfdf931887c84c4ad446b2b7a2c2b764b9179e "$out/payload.sha256" | sha256sum --strict -c -
export PYTHONPATH=.:src:tests
phase() {
    local name=$1 rc=0
    shift
    "$@" >"$out/$name.log" 2>&1 || rc=$?
    printf '%s\t%d\n' "$name" "$rc" >>"$out/phases"
    return "$rc"
}
~~~

В поставке ожидаются 209 файлов ядра, 431 файл интерфейса и 70 исходников zapret2. Хеш ведомости совпадает с родителем. Убедитесь, что никаких изменений в поставке нет.

## C. Выпуск и совместимость

Проверяйте на локальных подменах `apksigner` и `apkanalyzer`. В этом блоке нужны только два указанных файла тестов. Обязательны все 55 случаев. Сверьте с диапазоном Gradle и историческим отпечатком из android/RELEASE-SIGNING.md.

~~~bash
run_tests() {
    local name=$1
    shift
    phase "$name" "$test_py" -B -P -m pytest -o addopts= -p no:cacheprovider \
        --tb=short -q --basetemp="$pin/pytest-$name" --junitxml="$out/$name.xml" "$@"
}
run_tests UPDATE tests/test_verify_apk_update.py || :
run_tests INPUTS tests/test_android_offline_inputs.py || :
if command -v ruff >/dev/null; then
    phase LINT ruff check --no-cache tests/test_verify_apk_update.py || :
fi
~~~

- UPDATE 35/35. Из них 18 прежних, 17 новых. В матрице манифеста у прежней сборки отладочный флаг. В режиме выпуска ограничения сборки действуют на кандидата. Сверьте обе границы 9 и 2 100 000 000, versionCodeMajor, неизвестный атрибут-ресурс, отсутствие и дублирование application, три флага, смену сертификата, прежний сертификат версии 8. Без отпечатка отказ до обращения к SDK.
- INPUTS 20/20. Независимая инвентаризация всех входов Android на фиктивных файлах. Оставьте полную сборку заблокированной.
- Для CLI используйте отдельные процессы Python и два подставных исполняемых файла вне дерева кандидата. Запускайте только в VM. Покажите по каждому случаю код и метку. Без путей, содержимого манифеста, журналов и отпечатков.

~~~bash
cat >"$pin/release_cli.py" <<'PY'
import os
import subprocess
import sys
from pathlib import Path

root = Path(__file__).parent
tool = root / "synthetic-sdk"
tool.write_text("""#!/usr/bin/env python3
import os, sys
from pathlib import Path
new = Path(sys.argv[-1]).name == "next.apk"
if sys.argv[1] == "verify":
    assert sys.argv[2] == "--print-certs"
    print("Signer #1 certificate SHA-256 digest: " + os.environ["TEST_CERT"])
else:
    assert sys.argv[1:3] == ["manifest", "print"]
    version = os.environ["TEST_VERSION"] if new else "8"
    flags = os.environ["TEST_FLAGS"] if new else ""
    print('<manifest xmlns:android="http://schemas.android.com/apk/res/android" '
          f'package="net.xgw.android" android:versionCode="{version}">'
          f'<application {flags}/></manifest>')
""")
tool.chmod(0o700)
previous, candidate = root / "prior.apk", root / "next.apk"
previous.touch()
candidate.touch()
command = [sys.executable, "-I", "-B", "android/verify_apk_update.py", str(previous), str(candidate),
           "--apksigner", str(tool), "--apkanalyzer", str(tool)]
owner = "a" * 64
legacy = "85ad9431d3b1aba3893c8b00a714332c0ecb2a300b5ef43ed8e8dcf62603fa75"
assert legacy in Path("android/RELEASE-SIGNING.md").read_text()
assert "code in 9..2_100_000_000" in Path("android/app/build.gradle.kts").read_text()
debug = 'android:debuggable="true"'
for name, release, pin, digest, version, flags, rc, marker in [
    ("comparison", False, None, owner, 9, debug, 0, "PASS"),
    ("owner", True, owner.upper(), owner, 9, "", 0, "PASS"),
    ("missing", True, None, owner, 9, "", 2, "ERROR"),
    ("bad_pin", True, "b" * 64, owner, 9, "", 1, "REFUSED EXPECTED_CERTIFICATE"),
    ("historical", True, legacy, legacy, 9, "", 1, "REFUSED DEBUG_CERTIFICATE"),
    ("debug", True, owner, owner, 9, debug, 1, "REFUSED RELEASE_FLAGS"),
    ("test", True, owner, owner, 9, 'android:testOnly="1"', 1, "REFUSED RELEASE_FLAGS"),
    ("max", True, owner, owner, 2100000000, "", 0, "PASS"),
    ("over", True, owner, owner, 2100000001, "", 1, "REFUSED RELEASE_VERSION_CODE"),
    ("same", True, owner, owner, 8, "", 1, "REFUSED VERSION_CODE"),
]:
    args = command.copy()
    if release:
        args.append("--release")
    if pin:
        args.extend(["--expected-cert-sha256", pin])
    env = dict(os.environ, TEST_CERT=digest, TEST_VERSION=str(version), TEST_FLAGS=flags)
    proc = subprocess.run(args, env=env, text=True, capture_output=True, timeout=15)
    message = proc.stdout + proc.stderr
    assert proc.returncode == rc and message.startswith("APK_UPDATE=" + marker), name
    assert bool(proc.stdout) == (rc == 0) and bool(proc.stderr) == (rc != 0), name
    assert ("release=checked" in message) == (release and rc == 0), name
    assert ("expected_cert=matched" in message) == (release and rc == 0), name
    assert str(root) not in message and digest not in message.lower(), name
    assert not pin or pin.lower() not in message.lower(), name
    print(name, rc, marker)
PY
phase CLI "$test_py" -I -B "$pin/release_cli.py" || :
~~~

CLI 10/10 отдельно от pytest. Сверьте, что режим сравнения оставляет прежний формат, а перед выпуском успешный ответ содержит оба подтверждения. Эти примеры проверяют договорённость с SDK на подменах. Реальная подпись, пригодность к установке и сохранение состояния телефона остаются отдельными этапами.

## D. Завершение

Сохраните только обезличенные данные. Для каждой фазы запишите статус, фактический код возврата, счётчик и причину. Добавьте в `$out/summary` фактическое число случаев по модулям, итоги матрицы CLI. Логи и JUnit храните локально.

~~~bash
deliver="$result/android-release"
mkdir -m 700 "$deliver"
cp "$out/summary" "$out/phases" "$out/payload.sha256" "$deliver/"
(cd "$out" && find . -maxdepth 1 -type f \( -name '*.log' -o -name '*.xml' \) -print0 | \
    LC_ALL=C sort -z | xargs -0 -r sha256sum) >"$deliver/logs.sha256"
(cd "$deliver" && LC_ALL=C sha256sum -- * > SHA256SUMS && sha256sum --strict -c SHA256SUMS)
(cd "$deliver" && sha256sum SHA256SUMS > SHA256SUMS.sha256 && sha256sum --strict -c SHA256SUMS.sha256)
~~~

Выключите VM, сверьте хеш образа, состояние диска и ведомости после переноса. Укажите UTC и причину любого отказа. PASS для этого блока требует совпадения привязок, 16/16 файлов, 710 файлов поставки, 55/55 тестов pytest, CLI 10/10 и штатного завершения. FAIL для воспроизводимого дефекта. BLOCKED для недоступного обязательного входа. Укажите отдельно статус LINT. При нарушении целостности остановитесь. Если какого-либо выхода нет, укажите null, сохраните доступные результаты и сформируйте ведомость только для имеющихся файлов.

**Один отчёт.** Опубликуйте `docs/reports/p1-a31-android-release-2027-01-02-d0773996.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates без force. Укажите job_id, task_sha, task_sha256, docs_head, candidate_sha, parent, android, merge, orig, sub, base, target, old, bundle_ref, bundle_sha256, previous_report, previous_task и SHA-256 пары, предыдущего ТЗ и бандла. Приведите три пути, ancestry.content из восьми строк и ancestry.sha256, inputs.files, inputs.sources_sha256, inputs.inputs_sha256, payload, tests, cli, phases, outcomes, criteria, artifact_hashes, shutdown. Приведите число и SHA-256 строк ведомостей, все выходы, содержимое SHA256SUMS, logs.sha256 и SHA256SUMS.sha256. Отдельно укажите PIN, SOURCES, PAYLOAD, UPDATE, INPUTS, CLI, LINT, SHUTDOWN и OVERALL. Перед публикацией сверьте обе строки входов с фактическими размерами в MD и JSON. Укажите, что подтверждены только синтетические сценарии. CI=NOT_RUN, APK_BUILD=NOT_RUN, REAL_SIGNING=NOT_RUN, PHONE=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false. При первом сбое сохраните обезличенный класс ошибки. Перед повтором нужен исправленный кандидат или новый обязательный вход.
