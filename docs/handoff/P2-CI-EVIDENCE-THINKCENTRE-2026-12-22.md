# ThinkCentre · P2 · Сверка сохранённых XML и времени завершения CI

Flash, по [ТЗ `c24d0ac5`](https://github.com/1521572-lang/xgw/blob/c24d0ac56a900366bc3345185988d04767100e1e/docs/handoff/P2-SELECTIVE-YOUTUBE-CI-THINKCENTRE-2026-12-21.md) [отчёт `472bd52c`](https://github.com/1521572-lang/xgw/blob/472bd52cb3e2abd886a2c586e5838f4af1b1f5e2/docs/reports/p2-selective-youtube-ci-2026-12-21-28b7e78f.md) подтвердил 390 целевых проверок и 5 748 успешных случаев Unit и Qt при 96 штатных пропусках. В обоих упоминаниях SHA-256 `coverage.xml` только 63 знака. В [JSON](https://github.com/1521572-lang/xgw/blob/472bd52cb3e2abd886a2c586e5838f4af1b1f5e2/docs/reports/p2-selective-youtube-ci-2026-12-21-28b7e78f.json) время окончания 01:23:00Z позже коммита 01:21:14Z на 106 секунд. В Markdown выход QEMU указан в 01:18:19Z.

Проверьте новый помощник на фикстурах и на двух исходных XML. Уточните только спорные поля отдельным отчётом. Нужны полная сумма исходного файла и подтверждённое время. Не дописывайте символ по догадке, не заменяйте время завершения временем коммита. Старые отчёты, артефакты и часы не правьте. Не повторяйте Unit and Qt, проверку маршрутов, сборку, установку и откат.

На хосте разрешены работа с тестовым клоном, дисками и VM, сверка контрольных сумм и публикация одного обезличенного отчёта. Без sudo, изменения приоритета или класса планирования QEMU. Не обращаться к рабочему XGW, панели, настройкам, трафику, журналам и systemd хоста. Все тесты запускает Flash от обычного пользователя в одноразовой Ubuntu 24.04 VM без сети. Сборку, переустановку, перезапуск, слияние и выпуск не выполнять. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Успешная регрессия не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-ci-evidence-2026-12-22-f2cd28b8` |
| Кандидат и родитель | `f2cd28b8d1b6860f40aec74de02465c0ec106502` и `28b7e78f0f19597d709069451b0e5ec9fd47562b` |
| Предыдущий отчёт и ТЗ | `472bd52cb3e2abd886a2c586e5838f4af1b1f5e2` и `c24d0ac56a900366bc3345185988d04767100e1e` |
| Ветка бандла | `refs/heads/codex/ci-evidence-20261222` |
| Бандл | `docs/handoff/artifacts/xgw-p2-ci-evidence.bundle` |
| SHA-256 бандла | `83f1297733d39f89db9a51c451f777fc3047331db0f832d4aa5aa8fafa9b3d1a` |
| SHA-256 candidate.tar | `555847eb412f18ad401c317d3e0e4d6809afe5785e664003226c4beb6f5bd8c4` |
| SHA-256 исходного unit-qt/junit.xml | `1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b` |
| SHA-256 исправленного JUNIT.sha256 из отчёта, 22 записи | `6af80771d11a8fc9ee7bcec66c8327befae5e67eacdf505dac514786f8f4caa7` |
| Некорректная запись coverage.xml для отрицательного контроля | `cbc374c79f3d04ab54ca6d757abee935a10bfc38bd19ea65acd7add7a32ac31` |
| SHA-256 qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 кеша Qt | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` |
| SHA-256 записи кеша и инвентаря | `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` и `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |

## A. Закрепление на хосте

До регистрации рецептуры и подписанной карточки запуск ручной. В полном тестовом клоне задайте `TASK_SHA` коммита публикации ТЗ и бандла из NEXT_STEP, абсолютные `XGW_NOBLE_IMAGE` и `XGW_QT_CACHE`. Задайте `XGW_PRIOR_XML` на сохранённый каталог `unit-qt` из `472bd52c` и `XGW_PRIOR_MANIFEST` на исходный файл `JUNIT.sha256` с исправленными путями, если они доступны. Новую версию манифеста создавать нельзя. Скопируйте только указанные файлы. Отсутствие входа блокирует зависимую фазу, несовпадение закреплённой суммы означает FAIL. Не используйте спорный файл для зависимых проверок. Выполните независимые фазы, сохранив первый результат.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "${XGW_NOBLE_IMAGE:?}" = /* ]]
test "$(git rev-parse --is-shallow-repository)" = false
code=f2cd28b8d1b6860f40aec74de02465c0ec106502
parent=28b7e78f0f19597d709069451b0e5ec9fd47562b
accepted=2c511d828a6972327407b59480b124e3420a3794
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=472bd52cb3e2abd886a2c586e5838f4af1b1f5e2
ref=refs/heads/codex/ci-evidence-20261222
card=docs/handoff/P2-CI-EVIDENCE-THINKCENTRE-2026-12-22.md
bundle=docs/handoff/artifacts/xgw-p2-ci-evidence.bundle
pin=$(mktemp -d /var/tmp/xgw-ci-evidence.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^")" = 20a41921725fbfff865d92e2bc5487af30fc68e1
test "$(git rev-parse "$report^^")" = c24d0ac56a900366bc3345185988d04767100e1e
test "$(git rev-parse "$parent^")" = "$accepted"
test "$(date -u -d "@$(git show -s --format=%ct "$report")" +%FT%TZ)" = 2026-12-22T01:21:14Z
pair=docs/reports/p2-selective-youtube-ci-2026-12-21-28b7e78f
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" >"$pin/prior.md"
git show "$report:$pair.json" >"$pin/input/prior.json"
printf '%s  %s\n' 6851039a984cae1c679726e63be6a37324ae7472095d604a0de7ea7d7095841f "$pin/prior.md" \
    5fdfe17812dfd32380aba54ef3dc7e1301ab15d369571f855208431e287a0a3c "$pin/input/prior.json" | sha256sum --strict -c -
test "$(grep -Fc 'cbc374c79f3d04ab54ca6d757abee935a10bfc38bd19ea65acd7add7a32ac31' "$pin/prior.md")" = 2
grep -Fq '1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b' "$pin/prior.md"
grep -Fq '6af80771d11a8fc9ee7bcec66c8327befae5e67eacdf505dac514786f8f4caa7' "$pin/prior.md"
git show c24d0ac56a900366bc3345185988d04767100e1e:docs/handoff/P2-SELECTIVE-YOUTUBE-CI-THINKCENTRE-2026-12-21.md | sha256sum | grep -Fx '33e211fef96269c95b239a0fe6d837d81effa352db13da3caafa9a0012da4ede  -'
git show c24d0ac56a900366bc3345185988d04767100e1e:docs/handoff/artifacts/xgw-p2-selective-youtube-ci.bundle | sha256sum | grep -Fx '561f9005d5b1cf2dae11ee479b2fce0916d7fb78ec6247f7d0f6b763b49dbb57  -'
git show c24d0ac56a900366bc3345185988d04767100e1e:docs/handoff/artifacts/xgw-p2-selective-youtube-ci-added.txt | sha256sum | grep -Fx '24a2d4bc6d4fa14fdfbb40f4da6a05ee8ff5e5e01aab54597fa9eb6cc10dda9b  -'
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '356ea53b1dd0b399a9b1968e59c7d0a0614c180c06fa15f847d68372caf1563f  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 83f1297733d39f89db9a51c451f777fc3047331db0f832d4aa5aa8fafa9b3d1a "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
printf '%s\n' docs/helpers/acceptance_test_gate.py docs/helpers/release_ci_evidence.py \
    tests/test_release_ci_evidence.py | diff - "$pin/changed"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 555847eb412f18ad401c317d3e0e4d6809afe5785e664003226c4beb6f5bd8c4 candidate.tar >"$pin/input/sources.sha256"
printf '%s  %s\n' 5fdfe17812dfd32380aba54ef3dc7e1301ab15d369571f855208431e287a0a3c prior.json >>"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
git -c http.version=HTTP/1.1 ls-remote --heads origin refs/heads/main refs/heads/integration/proton-ui-20261211 \
    | tee "$pin/target-heads.txt"
tar -xOf "$pin/input/candidate.tar" docs/helpers/release_integration_preflight.py >"$pin/tree.py"
tree_rc=0
/usr/bin/python3 -I -B "$pin/tree.py" --repo "$(git rev-parse --show-toplevel)" \
    --accepted "$accepted" --candidate "$code" --target "$target" \
    >"$pin/TREE.json" || tree_rc=$?
printf 'PIN=PASS TREE_RC=%s\n' "$tree_rc"
tar -xOf "$pin/input/candidate.tar" docs/helpers/noble_vm_shutdown.py >"$pin/shutdown.py"
printf '%s  %s\n' c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8 "$pin/shutdown.py" | sha256sum --strict -c -
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$pin/accepted-image.sha256"
sha256sum --strict -c "$pin/accepted-image.sha256"
[[ "${XGW_QT_CACHE:?}" = /* ]]
printf '%s  %s\n' \
    5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb unit-qt-base.qcow2 \
    dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 unit-qt-base.json \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt \
    >"$pin/cache.sha256"
(cd "$XGW_QT_CACHE" && sha256sum --strict -c "$pin/cache.sha256")
install -m 0400 -- "$XGW_QT_CACHE/unit-qt-environment.txt" "$pin/input/unit-qt-environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt >>"$pin/input/sources.sha256"
if [[ -n "${XGW_PRIOR_XML:-}" && "$XGW_PRIOR_XML" = /* && -f "$XGW_PRIOR_XML/junit.xml" && -f "$XGW_PRIOR_XML/coverage.xml" ]]; then
    if printf '%s  %s\n' 1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b "$XGW_PRIOR_XML/junit.xml" | sha256sum --strict -c -; then
        mkdir "$pin/input/unit-qt"
        install -m 0400 -- "$XGW_PRIOR_XML/"{junit,coverage}.xml "$pin/input/unit-qt/"
        printf '%s  %s\n' 1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b unit-qt/junit.xml >>"$pin/input/sources.sha256"
        (cd "$pin/input" && sha256sum unit-qt/coverage.xml >>sources.sha256)
        cmp "$XGW_PRIOR_XML/coverage.xml" "$pin/input/unit-qt/coverage.xml"
    else
        printf 'XML_PIN=FAIL\n'
    fi
else
    printf 'XML_PIN=BLOCKED\n'
fi
if [[ -n "${XGW_PRIOR_MANIFEST:-}" && "$XGW_PRIOR_MANIFEST" = /* && -f "$XGW_PRIOR_MANIFEST" ]]; then
    if printf '%s  %s\n' 6af80771d11a8fc9ee7bcec66c8327befae5e67eacdf505dac514786f8f4caa7 "$XGW_PRIOR_MANIFEST" | sha256sum --strict -c -; then
        install -m 0400 -- "$XGW_PRIOR_MANIFEST" "$pin/input/JUNIT.sha256"
        printf '%s  %s\n' 6af80771d11a8fc9ee7bcec66c8327befae5e67eacdf505dac514786f8f4caa7 JUNIT.sha256 >>"$pin/input/sources.sha256"
    else
        printf 'MANIFEST_PIN=FAIL\n'
    fi
else
    printf 'MANIFEST_PIN=BLOCKED\n'
fi
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
mkdir "$pin/tools"
tar -xf "$pin/input/candidate.tar" -C "$pin/tools" \
    docs/helpers/noble_vm_shutdown.py docs/helpers/noble_image_cache.py docs/helpers/noble_qt_image.py
(cd "$pin/tools" && env -i PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=. \
    /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
    --cache "$XGW_QT_CACHE" --work "$pin/guest" \
    --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    --image-sha256 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb \
    --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89)
test -f "$pin/guest/trial.qcow2"
~~~

Ожидается TREE 710/710 без добавлений, удалений и изменений от `2c511d82`. История 0/2 от `2c511d82` и 0/27 от `30bff0ad`. При смещении веток отметьте TARGET_HEADS=CHANGED и продолжайте на закреплённых SHA. Сумма coverage.xml в sources.sha256 контролирует копирование. Подтверждение связи с прошлым прогоном требует независимой сверки с исходным манифестом.

## B. Одна изолированная VM

Запустите `$pin/guest/trial.qcow2` с `-nic none` и последовательным журналом с загрузки. Диск входов `$pin/input` подключите с `readonly=on` и смонтируйте `ro,noatime`. Задайте внутри VM `XGW_INPUT_DIR` на этом диске и `TEST_PY` из принятого окружения Python 3.12. Используйте один Bash для команд гостя. Не прерывайте активный прогон по интервалу опроса отчётов. Для извлечения команд из карточки сохраняйте блоки целиком, включая импорты и маркеры heredoc.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" = 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
boot_id=$(cat /proc/sys/kernel/random/boot_id)
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf '%s  %s\n' 555847eb412f18ad401c317d3e0e4d6809afe5785e664003226c4beb6f5bd8c4 "$XGW_INPUT_DIR/candidate.tar" \
    5fdfe17812dfd32380aba54ef3dc7e1301ab15d369571f855208431e287a0a3c "$XGW_INPUT_DIR/prior.json" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-evidence.XXXXXXXX)
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
sha256sum --strict -c - <<'FILES'
d1d42efb4758c2aa1f2531bc99a958d79495860d466595f80a0397f7b139a26f  docs/helpers/acceptance_test_gate.py
4e2932a341d7cde7360ad9c25d45ba0c03efec8632449adc287a10e2bea16897  docs/helpers/release_ci_evidence.py
64ad0023da368d76e6c9245f122c1cd9855c83470da9a80220f67c9cc492bd83  tests/test_release_ci_evidence.py
FILES
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
run_focus_group() {
    local label=$1 rc=0
    shift
    env -i HOME="$work/home" TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" \
        XGW_ROOT="$work/root-$label" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        timeout -k 10s 20m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
        -q --tb=short --junitxml="$work/$label.xml" "$@" >"$work/$label.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$label" "$rc" | tee -a "$work/rc.log"
}
run_focus_group TARGET tests/test_release_ci_evidence.py
run_focus_group GATE tests/test_acceptance_gate.py
run_focus_group SUMMARY tests/test_release_ci_summary.py
~~~

TARGET 23/23, GATE 15/15, SUMMARY 43/43, без ошибок и пропусков. Сверьте каждый JUnit с RC. При отказе зафиксируйте первый сбой с именем случая, продолжите независимые проверки.

## C. Исходные XML в том же госте

`ORIGINAL` использует интервал старого JSON и две записи из старого Markdown. `VM_INTERVAL` проверяет только известный интервал жизни прошлой VM от 00:05:06Z до 01:18:19Z. Его нельзя выдавать за время выполнения всего задания. `MANIFEST` дополнительно связывает файлы с опубликованным SHA-256 списка. Проверяются только две записи из списка. Имена остальных файлов не открывать.

~~~bash
set -euo pipefail
xml="$XGW_INPUT_DIR/unit-qt"
if [[ -d "$xml" ]]; then
    result_rc=0
    env -i HOME="$work/home" TMPDIR="$work/tmp" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        PYTHONPATH=.:src:tests XGW_ROOT="$work/root-xml" \
        timeout -k 5s 3m "$TEST_PY" -B -P - "$work" "$XGW_INPUT_DIR" <<'PY' || result_rc=$?
import hashlib
import json
import subprocess
import sys
from pathlib import Path

work, inputs = map(Path, sys.argv[1:])
xml = inputs / "unit-qt"
old = json.loads((inputs / "prior.json").read_bytes())
assert old["candidate"] == "28b7e78f0f19597d709069451b0e5ec9fd47562b"
assert old["task_sha"] == "c24d0ac56a900366bc3345185988d04767100e1e"
assert old["bundle_sha256"] == "561f9005d5b1cf2dae11ee479b2fce0916d7fb78ec6247f7d0f6b763b49dbb57"
assert old["started_at_utc"] == "2026-12-22T00:02:00Z"
assert old["finished_at_utc"] == "2026-12-22T01:23:00Z"
junit = "1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b"
assert hashlib.sha256((xml / "junit.xml").read_bytes()).hexdigest() == junit
coverage = hashlib.sha256((xml / "coverage.xml").read_bytes()).hexdigest()
prior = dict(old, junit_sha256=junit, coverage_sha256="cbc374c79f3d04ab54ca6d757abee935a10bfc38bd19ea65acd7add7a32ac31")
interval = dict(junit_sha256=junit, coverage_sha256=coverage,
                started_at_utc="2026-12-22T00:05:06Z", finished_at_utc="2026-12-22T01:18:19Z")
bounds = ["--qemu-exit-utc", "2026-12-22T01:18:19Z", "--cutoff-utc", "2026-12-22T01:21:14Z"]
for name, data in (("original", prior), ("interval", interval)):
    (work / f"{name}-input.json").write_text(json.dumps(data), encoding="utf-8")
calls = {
    "XML": [],
    "ORIGINAL": ["--check-report", work / "original-input.json", *bounds],
    "VM_INTERVAL": ["--check-report", work / "interval-input.json", *bounds],
}
manifest = inputs / "JUNIT.sha256"
if manifest.is_file():
    calls["MANIFEST"] = ["--manifest", manifest, "--manifest-sha256", "6af80771d11a8fc9ee7bcec66c8327befae5e67eacdf505dac514786f8f4caa7"]
else:
    print("MANIFEST=BLOCKED")
runs = {}
for name, args in calls.items():
    with (work / f"{name}.json").open("wb") as out, (work / f"{name}.err").open("wb") as err:
        proc = subprocess.run(
            [sys.executable, "-B", "-P", "-m", "docs.helpers.release_ci_evidence", xml, *args],
            stdout=out, stderr=err, timeout=30, check=False,
        )
    runs[name] = proc.returncode
    print(name, "RC", proc.returncode)
for name, rc in runs.items():
    row = json.loads((work / f"{name}.json").read_bytes())
    negative = name == "ORIGINAL"
    assert rc == (2 if negative else 0), name
    assert row["ok"] is (not negative)
    assert row["issues"] == (["coverage_sha256", "finish_after_cutoff"] if negative else [])
    assert row["junit_sha256"] == junit and row["coverage_sha256"] == coverage
    assert row["total"] == {"passed": 5748, "skipped": 96, "error": 0, "failure": 0}
    assert row["coverage"] == {"lines": [44787, 50455], "branches": [14373, 17278]}
    if name == "MANIFEST":
        assert row["manifest_entries"] == 22
print("XML_AUDIT=PASS")
PY
    printf 'XML_AUDIT RC=%s\n' "$result_rc" | tee -a "$work/rc.log"
else
    printf 'XML_AUDIT=BLOCKED\n'
fi
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
[[ "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)" ]]
printf 'BOOT_ID_SAME=1\n'
~~~

- XML и VM_INTERVAL должны дать RC=0. В ORIGINAL ожидается RC=2 ровно по двум причинам `coverage_sha256` и `finish_after_cutoff`. Сравнить числители и знаменатели, не использовать прежние проценты в качестве порогов.
- MANIFEST должен дать RC=0 с 22 записями и совпадением двух сумм. Если список недоступен, отметьте MANIFEST=BLOCKED, укажите сумму сохранённого XML с оговоркой об отсутствии независимого подтверждения. Если структура исходного списка отличается, сообщите только тип расхождения и наличие двух ожидаемых имён без локальных путей. Не заменяйте список.
- Проверьте прежнее время по сохранившимся отметкам обвязки. В прежнем отчёте указаны выход QEMU `2026-12-22T01:18:19Z` и коммит `2026-12-22T01:21:14Z`. При отсутствии точной отметки завершения всего задания поставьте `PRIOR_FINISH=UNKNOWN`, `prior_finished_at_utc=null` и укажите подтверждённые границы отдельно. Для текущей проверки используйте её собственные отметки времени. Неизвестное прежнее время допустимо, если обе ошибки выявлены, а границы подтверждены.

## D. Выключение и один отчёт

Сохраните JUnit, JSON, coverage.xml, логи и коды отдельно. Проверьте отсутствие остатков процессов, временных файлов и установки XGW в госте. Сохраните сведения об очистке и совпадении boot_id без самого значения. Выключите гостя при любом исходе. Из гостя один раз выполните `sudo -n systemctl poweroff`, дождитесь завершения QEMU до 480 секунд. На хосте подставьте фактические `QEMU_RC` и `XGW_SERIAL_LOG` после остановки VM.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
sha256sum -- "$XGW_SERIAL_LOG" >"$pin/serial.sha256"
image_rc=0
qemu-img check -f qcow2 "$pin/guest/trial.qcow2" 2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
shutdown_rc=0
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json" || shutdown_rc=$?
sha256sum --strict -c "$pin/accepted-image.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
(cd "$XGW_QT_CACHE" && sha256sum --strict -c "$pin/cache.sha256")
sha256sum --strict -c "$pin/serial.sha256"
printf 'SHUTDOWN RC=%s\n' "$shutdown_rc"
[[ "$QEMU_RC" = 0 && "$image_rc" = 0 && "$shutdown_rc" = 0 ]]
~~~

Опубликуйте при любом исходе в `docs/thinkcentre-updates` одну обезличенную пару `docs/reports/p2-ci-evidence-2026-12-22-f2cd28b8.json` и `docs/reports/p2-ci-evidence-2026-12-22-f2cd28b8.md` одним коммитом. Отдельно укажите результаты кода и сверки архива отчётов. Для общего PASS нужны успешные независимые проверки, XML_AUDIT и MANIFEST. Недостающие материалы при отсутствии отказов дают BLOCKED. Новый прогон предыдущих тестов или пересоздание XML недопустимы.

Сохраните [структуру JSON](https://github.com/1521572-lang/xgw/blob/472bd52cb3e2abd886a2c586e5838f4af1b1f5e2/docs/reports/p2-selective-youtube-ci-2026-12-21-28b7e78f.json) с `schema=1`. Укажите `job_id=p2-ci-evidence-2026-12-22-f2cd28b8`, `candidate`, `parent`, `task_sha` (коммит этой карточки и бандла), `bundle_sha256`, `prior_report_sha=472bd52cb3e2abd886a2c586e5838f4af1b1f5e2`, `prior_task_sha`, `prior_finished_at_utc`, `junit_sha256` и `coverage_sha256` из сохранённых XML, `manifest_sha256`, `status`, `overall`, модель, версию обвязки, `outcomes` и `phases` с фактическими RC и длительностями. Для недоступных полей ставьте null. Суммы из итогового JSON помощника переносите машинно, сверив с `sha256sum`.

В Markdown нужны SHA задания, кандидата, родителя и предыдущего отчёта, полные SHA-256 бандла, tar, образа, кеша, двух старых XML, старого манифеста, трёх новых JUnit и нового последовательного журнала. Укажите PIN, TREE, TARGET_HEADS, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, TARGET, GATE, SUMMARY, XML, ORIGINAL, VM_INTERVAL, MANIFEST, XML_AUDIT, PRIOR_FINISH, CLEANUP, SHUTDOWN. Перечислите фактические HOST_SUDO, PRIORITY_CHANGE, UNIT_QT_RERUN, HOST_READY, HOST_RELOAD и APPLY, ожидается SKIPPED. Журналы, XML, имена каталогов и конфигурации остаются локально. Удалите только временные материалы этого задания. План и следующее ТЗ обновит разработчик.

Для нового отчёта запишите `started_at_utc`, `qemu_exit_at_utc` и `finished_at_utc` с хоста в формате `YYYY-MM-DDTHH:MM:SSZ`. После выхода QEMU и завершения всех проверок, перед коммитом в корне клона проверьте новую пару. При отсутствии запуска VM значение `qemu_exit_at_utc` равно null. Исправляйте ошибки переноса, не меняйте фактические результаты.

~~~bash
/usr/bin/python3 -I -B - "$task" <<'PY'
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

path = Path("docs/reports/p2-ci-evidence-2026-12-22-f2cd28b8.json")
row = json.loads(path.read_bytes())
md = path.with_suffix(".md").read_text(encoding="utf-8")
assert row["task_sha"] == sys.argv[1] and row["candidate"] == "f2cd28b8d1b6860f40aec74de02465c0ec106502"
assert row["parent"] == "28b7e78f0f19597d709069451b0e5ec9fd47562b" and row["prior_report_sha"] == "472bd52cb3e2abd886a2c586e5838f4af1b1f5e2"
assert row["bundle_sha256"] == "83f1297733d39f89db9a51c451f777fc3047331db0f832d4aa5aa8fafa9b3d1a"
for key in ("junit_sha256", "coverage_sha256", "manifest_sha256"):
    value = row[key]
    if value is not None or row["overall"] == "PASS":
        assert re.fullmatch("[a-f0-9]{64}", value) and value in md
def utc(key):
    return datetime.strptime(row[key], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
start, end = utc("started_at_utc"), utc("finished_at_utc")
assert start <= end <= datetime.now(timezone.utc)
if row["qemu_exit_at_utc"] is not None or row["overall"] == "PASS":
    assert start <= utc("qemu_exit_at_utc") <= end
print("PUBLIC_FIELDS=PASS")
PY
~~~
