# ThinkCentre · P2 · Состав манифеста Unit и Qt по именам и контрольным суммам

Flash, в [отчёте `f31370ef`](https://github.com/1521572-lang/xgw/blob/f31370efc9797c9193526810ddbb8c432b05de45/docs/reports/p2-ci-evidence-2026-12-22-f2cd28b8.md) по [ТЗ `6a4b64ed`](https://github.com/1521572-lang/xgw/blob/6a4b64ed50c756d11f0386ab6fb5164739e4ae56/docs/handoff/P2-CI-EVIDENCE-THINKCENTRE-2026-12-22.md) прошли 81/81 и обе суммы XML совпали. Общий FAIL вызвало условие `manifest_entries == 22` в ТЗ. Оно повторяло ошибку таблицы [исходного отчёта `472bd52c`](https://github.com/1521572-lang/xgw/blob/472bd52cb3e2abd886a2c586e5838f4af1b1f5e2/docs/reports/p2-selective-youtube-ci-2026-12-21-28b7e78f.md).

Состав определяют [11 целевых групп](https://github.com/1521572-lang/xgw/blob/c24d0ac56a900366bc3345185988d04767100e1e/docs/handoff/P2-SELECTIVE-YOUTUBE-CI-THINKCENTRE-2026-12-21.md#L313), [список SUITES](https://github.com/1521572-lang/xgw/blob/28b7e78f0f19597d709069451b0e5ec9fd47562b/docs/helpers/release_ci_summary.py#L13-L21) и [сценарий CI](https://github.com/1521572-lang/xgw/blob/28b7e78f0f19597d709069451b0e5ec9fd47562b/tests/run_unit_ci.sh#L81-L130). В семи JUnit для групп уже учтён `junit-unit.xml`. Итоговый JUnit и coverage.xml добавляют ещё две записи. Ожидается 20 уникальных имён. Проверьте точное множество, суммы 11 целевых записей из публикации и два сохранённых файла. Семь отдельных XML групп повторно не читаются. Не создавайте манифест заново, не меняйте старые файлы и отчёты. Предыдущее время завершения остаётся неизвестным. Никаких повторов полного Unit и Qt, маршрутизации, сборки и отката.

На хосте разрешены работа с тестовым клоном, дисками и VM, сверка контрольных сумм и публикация одного обезличенного отчёта. Без sudo, изменения приоритета или класса планирования QEMU. Не обращаться к рабочему XGW, панели, настройкам, трафику, журналам и systemd хоста. Все тесты запускает Flash от обычного пользователя в одноразовой Ubuntu 24.04 VM без сети. Сборку, переустановку, перезапуск, слияние и выпуск не выполнять. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Успешная регрессия не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-ci-xml-inventory-2026-12-22-d2db74a3` |
| Кандидат и родитель | `d2db74a3632f36186e60ca1e5b628845efbd5bf8` и `f2cd28b8d1b6860f40aec74de02465c0ec106502` |
| Предыдущий отчёт и ТЗ | `f31370efc9797c9193526810ddbb8c432b05de45` и `6a4b64ed50c756d11f0386ab6fb5164739e4ae56` |
| Ветка бандла | `refs/heads/codex/ci-xml-inventory-20261222` |
| Бандл | `docs/handoff/artifacts/xgw-p2-ci-xml-inventory.bundle` |
| SHA-256 бандла | `fdc2ecf99b91657d27da6b8baf39c71554e78611b71a7470a56df9f52e6e6b0f` |
| SHA-256 candidate.tar | `623c908f90c22ef5a96bee6e8a9dea40c9fe4e4d72324511588873f7bfd0aef5` |
| SHA-256 исходного unit-qt/junit.xml | `1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b` |
| SHA-256 исходного unit-qt/coverage.xml | `cbc374c79f3d04ab54ca6d757abee935a10bfc38bd19ea65acd7badd7a32ac31` |
| SHA-256 сохранённого JUNIT.sha256 | `6af80771d11a8fc9ee7bcec66c8327befae5e67eacdf505dac514786f8f4caa7` |
| Источник 11 контрольных сумм | `472bd52cb3e2abd886a2c586e5838f4af1b1f5e2` по ТЗ `c24d0ac56a900366bc3345185988d04767100e1e` |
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
code=d2db74a3632f36186e60ca1e5b628845efbd5bf8
parent=f2cd28b8d1b6860f40aec74de02465c0ec106502
accepted=2c511d828a6972327407b59480b124e3420a3794
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=f31370efc9797c9193526810ddbb8c432b05de45
ref=refs/heads/codex/ci-xml-inventory-20261222
card=docs/handoff/P2-CI-XML-INVENTORY-THINKCENTRE-2026-12-22.md
bundle=docs/handoff/artifacts/xgw-p2-ci-xml-inventory.bundle
pin=$(mktemp -d /var/tmp/xgw-xml-inventory.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^")" = 2307bad5667d09030b1663d42a092c710bf95f1c
test "$(git rev-parse "$report^^")" = 6a4b64ed50c756d11f0386ab6fb5164739e4ae56
test "$(git rev-parse "$report^^^")" = 472bd52cb3e2abd886a2c586e5838f4af1b1f5e2
test "$(git rev-parse "$parent^")" = 28b7e78f0f19597d709069451b0e5ec9fd47562b
git diff --exit-code 28b7e78f0f19597d709069451b0e5ec9fd47562b "$parent" -- tests/run_unit_ci.sh docs/helpers/release_ci_summary.py
pair=docs/reports/p2-ci-evidence-2026-12-22-f2cd28b8
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" >"$pin/prior.md"
git show "$report:$pair.json" >"$pin/input/prior.json"
printf '%s  %s\n' ca36f7027bbf4933dab78c2d2fb0f3dca4cbd5bd07ff4439261dcca7051dbb47 "$pin/prior.md" \
    8c82736e1a16f29954cdc8d0cb61c104f8be48ccedba0944ce205bc6e373ad3f "$pin/input/prior.json" | sha256sum --strict -c -
grep -Fq '1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b' "$pin/prior.md"
grep -Fq '6af80771d11a8fc9ee7bcec66c8327befae5e67eacdf505dac514786f8f4caa7' "$pin/prior.md"
grep -Fq 'cbc374c79f3d04ab54ca6d757abee935a10bfc38bd19ea65acd7badd7a32ac31' "$pin/prior.md"
git show 6a4b64ed50c756d11f0386ab6fb5164739e4ae56:docs/handoff/P2-CI-EVIDENCE-THINKCENTRE-2026-12-22.md | sha256sum | grep -Fx 'cdff2791619eaf0716be93416b1369047d2cd36fb40a92c01bf2e13848365907  -'
git show 6a4b64ed50c756d11f0386ab6fb5164739e4ae56:docs/handoff/artifacts/xgw-p2-ci-evidence.bundle | sha256sum | grep -Fx '83f1297733d39f89db9a51c451f777fc3047331db0f832d4aa5aa8fafa9b3d1a  -'
git show 472bd52cb3e2abd886a2c586e5838f4af1b1f5e2:docs/reports/p2-selective-youtube-ci-2026-12-21-28b7e78f.md >"$pin/input/ci.md"
printf '%s  %s\n' 6851039a984cae1c679726e63be6a37324ae7472095d604a0de7ea7d7095841f "$pin/input/ci.md" | sha256sum --strict -c -
git show c24d0ac56a900366bc3345185988d04767100e1e:docs/handoff/P2-SELECTIVE-YOUTUBE-CI-THINKCENTRE-2026-12-21.md | sha256sum | grep -Fx '33e211fef96269c95b239a0fe6d837d81effa352db13da3caafa9a0012da4ede  -'
git show c24d0ac56a900366bc3345185988d04767100e1e:docs/handoff/artifacts/xgw-p2-selective-youtube-ci.bundle | sha256sum | grep -Fx '561f9005d5b1cf2dae11ee479b2fce0916d7fb78ec6247f7d0f6b763b49dbb57  -'
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '555847eb412f18ad401c317d3e0e4d6809afe5785e664003226c4beb6f5bd8c4  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' fdc2ecf99b91657d27da6b8baf39c71554e78611b71a7470a56df9f52e6e6b0f "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
printf '%s\n' docs/helpers/release_ci_evidence.py tests/test_release_ci_evidence.py | diff - "$pin/changed"
git diff --exit-code "$parent" "$code" -- tests/run_unit_ci.sh docs/helpers/release_ci_summary.py
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 623c908f90c22ef5a96bee6e8a9dea40c9fe4e4d72324511588873f7bfd0aef5 candidate.tar >"$pin/input/sources.sha256"
printf '%s  %s\n' 8c82736e1a16f29954cdc8d0cb61c104f8be48ccedba0944ce205bc6e373ad3f prior.json >>"$pin/input/sources.sha256"
printf '%s  %s\n' 6851039a984cae1c679726e63be6a37324ae7472095d604a0de7ea7d7095841f ci.md >>"$pin/input/sources.sha256"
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
    if printf '%s  %s\n' 1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b "$XGW_PRIOR_XML/junit.xml" \
        cbc374c79f3d04ab54ca6d757abee935a10bfc38bd19ea65acd7badd7a32ac31 "$XGW_PRIOR_XML/coverage.xml" | sha256sum --strict -c -; then
        mkdir "$pin/input/unit-qt"
        install -m 0400 -- "$XGW_PRIOR_XML/"{junit,coverage}.xml "$pin/input/unit-qt/"
        printf '%s  %s\n' 1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b unit-qt/junit.xml >>"$pin/input/sources.sha256"
        printf '%s  %s\n' cbc374c79f3d04ab54ca6d757abee935a10bfc38bd19ea65acd7badd7a32ac31 unit-qt/coverage.xml >>"$pin/input/sources.sha256"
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

Ожидается TREE 710/710 без добавлений, удалений и изменений от `2c511d82`. История 0/3 от `2c511d82` и 0/28 от `30bff0ad`. При смещении веток отметьте TARGET_HEADS=CHANGED и продолжайте на закреплённых SHA.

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
printf '%s  %s\n' 623c908f90c22ef5a96bee6e8a9dea40c9fe4e4d72324511588873f7bfd0aef5 "$XGW_INPUT_DIR/candidate.tar" \
    8c82736e1a16f29954cdc8d0cb61c104f8be48ccedba0944ce205bc6e373ad3f "$XGW_INPUT_DIR/prior.json" | sha256sum --strict -c -
printf '%s  %s\n' 6851039a984cae1c679726e63be6a37324ae7472095d604a0de7ea7d7095841f "$XGW_INPUT_DIR/ci.md" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-evidence.XXXXXXXX)
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
sha256sum --strict -c - <<'FILES'
c216eb008dd7008fba49259000a1c885b1ca5f710022c788be8f7596ae55857a  docs/helpers/release_ci_evidence.py
7f02e5db47def16407d8cd89932320c21bebf4b765e2eca94978481930a92220  tests/test_release_ci_evidence.py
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
~~~

Ожидается TARGET 35/35, включая 12 новых проверок, без ошибок и пропусков. Сверьте JUnit и RC, сохраните первый отказ с именем случая. Прежние GATE и SUMMARY приняты по `f31370ef`, их код и входы не менялись. Перейдите к независимым проверкам.

## C. Сверка на сохранённых результатах

Проверки меняют только аргументы сверки. Все используют один закреплённый манифест из исходного опыта. Ветвь LEGACY фиксирует прежнее расхождение. Исходный FAIL остаётся в истории. Список имён для независимой проверки взят из исходной карточки и скрипта Unit и Qt. Контрольные суммы целевых файлов берутся из `ci.md`, привязанного к SHA `472bd52c`.

~~~bash
set -euo pipefail
if [[ -d "$XGW_INPUT_DIR/unit-qt" && -f "$XGW_INPUT_DIR/JUNIT.sha256" ]]; then
    audit_rc=0
    env -i HOME="$work/home" TMPDIR="$work/tmp" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        PYTHONPATH=.:src:tests XGW_ROOT="$work/root-xml" \
        timeout -k 5s 3m "$TEST_PY" -B -P - "$work" "$XGW_INPUT_DIR" <<'PY' || audit_rc=$?
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

work, inputs = map(Path, sys.argv[1:])
xml, manifest = inputs / "unit-qt", inputs / "JUNIT.sha256"
prior = json.loads((inputs / "prior.json").read_bytes())
assert prior["candidate"] == "f2cd28b8d1b6860f40aec74de02465c0ec106502"
assert prior["task_sha"] == "6a4b64ed50c756d11f0386ab6fb5164739e4ae56"
assert prior["prior_report_sha"] == "472bd52cb3e2abd886a2c586e5838f4af1b1f5e2"
assert prior["bundle_sha256"] == "83f1297733d39f89db9a51c451f777fc3047331db0f832d4aa5aa8fafa9b3d1a"
assert prior["overall"] == "FAIL" and prior["phases"]["XML_AUDIT"]["rc"] == 1
assert prior["prior_finished_at_utc"] is None
assert prior["phases"]["MANIFEST"]["expected_entries"] == 22
assert prior["phases"]["MANIFEST"]["manifest_entries"] == 20
for key, path, sha in (
    ("manifest_sha256", manifest, "6af80771d11a8fc9ee7bcec66c8327befae5e67eacdf505dac514786f8f4caa7"),
    ("junit_sha256", xml / "junit.xml", "1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b"),
    ("coverage_sha256", xml / "coverage.xml", "cbc374c79f3d04ab54ca6d757abee935a10bfc38bd19ea65acd7badd7a32ac31"),
):
    assert prior[key] == hashlib.sha256(path.read_bytes()).hexdigest() == sha
labels = "SUMMARY ROUTES CARRIER PROBE ROLLBACK TARGET WINDOW SYSTEMD POLL GUI DASHBOARD".split()
groups = ("unit test_gui_poll test_gui_qt test_vpn_ui_map_visibility test_vpn_ui_sidebar "
          "test_vpn_ui_window test_vpn_ui_dashboard").split()
expected = ({name + ".xml" for name in labels}
            | {f"unit-qt/junit-{name}.xml" for name in groups}
            | {"unit-qt/junit.xml", "unit-qt/coverage.xml"})
assert len(expected) == 20
focus = {}
for line in (inputs / "ci.md").read_text(encoding="utf-8").splitlines():
    cells = [x.strip().strip(chr(96)) for x in line.split("|")]
    if len(cells) != 5 or cells[1] not in {label + ".xml" for label in labels}:
        continue
    label = cells[1][:-4]
    assert label not in focus and re.fullmatch("[0-9a-f]{64}", cells[3])
    focus[label] = cells[3]
assert set(focus) == set(labels)
replaced = focus.copy()
replaced["OTHER"] = replaced.pop("PROBE")
swapped = focus.copy()
swapped["PROBE"], swapped["CARRIER"] = focus["CARRIER"], focus["PROBE"]
assert swapped != focus
base = [sys.executable, "-B", "-P", "-m", "docs.helpers.release_ci_evidence", xml,
        "--manifest", manifest, "--manifest-sha256", prior["manifest_sha256"]]
runs = {}
for name, pins in (("LEGACY", {}), ("INVENTORY", focus),
                   ("RENAMED", replaced), ("SWAPPED", swapped)):
    argv = base.copy()
    for label, digest in pins.items():
        argv.extend(["--focus-sha256", f"{label}={digest}"])
    with (work / f"{name}.json").open("wb") as out, (work / f"{name}.err").open("wb") as err:
        rc = subprocess.run(argv, stdout=out, stderr=err, timeout=30, check=False).returncode
    runs[name] = rc
    print(name, "RC", rc)
for name, rc in runs.items():
    row = json.loads((work / f"{name}.json").read_bytes())
    positive = name in ("LEGACY", "INVENTORY")
    assert rc == (0 if positive else 2), name
    assert row["ok"] is positive
    assert row["manifest_entries"] == len(expected)
    assert row["junit_sha256"] == prior["junit_sha256"]
    assert row["coverage_sha256"] == prior["coverage_sha256"]
    if positive:
        assert row["issues"] == []
        assert row["total"] == {"passed": 5748, "skipped": 96, "error": 0, "failure": 0}
        assert row["coverage"] == {"lines": [44787, 50455], "branches": [14373, 17278]}
    else:
        assert row["issues"] == ["manifest_inventory"]
    if name == "LEGACY":
        assert "inventory" not in row
        assert row["manifest_entries"] != prior["phases"]["MANIFEST"]["expected_entries"]
        continue
    assert row["inventory"] == {
        "groups": len(groups), "focus": len(focus), "expected": len(expected),
        "missing": int(name == "RENAMED"), "unexpected": int(name == "RENAMED"),
        "changed": 2 if name == "SWAPPED" else 0,
    }
# Independent comparison of labels only. Never open a path from the list.
actual = {}
for line in manifest.read_text(encoding="utf-8").splitlines():
    assert line[64:66] in ("  ", " *")
    label = line[66:].removeprefix("./")
    assert label not in actual
    actual[label] = line[:64]
assert actual.keys() == expected
assert all(actual[label + ".xml"] == digest for label, digest in focus.items())
print("XML_AUDIT=PASS GROUPS=7 FOCUS=11 TOTALS=2 ENTRIES=20")
PY
    printf 'XML_AUDIT RC=%s\n' "$audit_rc" | tee -a "$work/rc.log"
else
    printf 'XML_AUDIT=BLOCKED\n'
fi
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
[[ "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)" ]]
printf 'BOOT_ID_SAME=1\n'
~~~

| Фаза | Критерий |
| --- | --- |
| LEGACY | RC=0, две суммы совпали, 20 записей без поля inventory. Условие 22 из старого ТЗ не выполнено. |
| INVENTORY | RC=0, семь групп, 11 целевых имён с соответствующими SHA-256, два итоговых XML. Нулевые missing, unexpected и changed. |
| RENAMED | RC=2, вместо PROBE передан OTHER. Ровно по одному missing и unexpected при том же размере. |
| SWAPPED | RC=2, суммы PROBE и CARRIER поменяны местами в аргументах. Только changed=2. |
| XML_AUDIT | RC=0, независимая сверка точного множества имён и всех 11 пар с исходным отчётом прошла. |

Сверяются две суммы по байтам XML, 11 сумм по публикации и семь имён групп по скрипту. При несовпадении зафиксируйте вид отклонения и счётчики, не публикуйте неизвестные пути. При недоступности материалов не подменяйте их новой выгрузкой.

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

Опубликуйте при любом исходе в `docs/thinkcentre-updates` одну обезличенную пару `docs/reports/p2-ci-xml-inventory-2026-12-22-d2db74a3.json` и `docs/reports/p2-ci-xml-inventory-2026-12-22-d2db74a3.md` одним коммитом. Сохраните [структуру JSON](https://github.com/1521572-lang/xgw/blob/f31370efc9797c9193526810ddbb8c432b05de45/docs/reports/p2-ci-evidence-2026-12-22-f2cd28b8.json) с `schema=1`. Для общего PASS нужны TARGET, INVENTORY, обе отрицательные проверки, LEGACY, XML_AUDIT, этапы изоляции и выключение. Недоступные входы при отсутствии ошибок дают BLOCKED.

Укажите `job_id=p2-ci-xml-inventory-2026-12-22-d2db74a3`, `candidate`, `parent`, `task_sha` (коммит этой карточки и бандла), `bundle_sha256`, `prior_report_sha=f31370efc9797c9193526810ddbb8c432b05de45`, `prior_task_sha=6a4b64ed50c756d11f0386ab6fb5164739e4ae56`, `ci_report_sha=472bd52cb3e2abd886a2c586e5838f4af1b1f5e2`, `junit_sha256`, `coverage_sha256`, `manifest_sha256`, `status`, `overall`, модель, версию обвязки, `outcomes` и `phases` с фактическими RC и длительностями. Укажите число записей и объект `inventory` для каждого вызова со строгой сверкой. Переносите значения из JSON помощника машинно. Для отсутствующих полей используйте null.

В Markdown нужны SHA задания, кандидата, родителя и обоих отчётов, полные SHA-256 бандла, tar, образа, кеша, двух старых XML, старого манифеста, TARGET.xml и нового последовательного журнала. Укажите PIN, TREE, TARGET_HEADS, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, TARGET, LEGACY, INVENTORY, RENAMED, SWAPPED, XML_AUDIT, CLEANUP, SHUTDOWN. Перечислите фактические HOST_SUDO, PRIORITY_CHANGE, UNIT_QT_RERUN, HOST_READY, HOST_RELOAD и APPLY, ожидается SKIPPED. Журналы, XML, манифест, локальные пути и конфигурации не публикуйте. Удалите только временные материалы этого задания. План и следующее ТЗ обновит разработчик.

Для нового отчёта запишите `started_at_utc`, `qemu_exit_at_utc` и `finished_at_utc` с хоста в формате `YYYY-MM-DDTHH:MM:SSZ`. После выхода QEMU и завершения всех проверок, перед коммитом в корне клона проверьте новую пару. При отсутствии запуска VM значение `qemu_exit_at_utc` равно null. Исправляйте ошибки переноса, не меняйте фактические результаты.

~~~bash
/usr/bin/python3 -I -B - "$task" <<'PY'
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

path = Path("docs/reports/p2-ci-xml-inventory-2026-12-22-d2db74a3.json")
row = json.loads(path.read_bytes())
md = path.with_suffix(".md").read_text(encoding="utf-8")
assert row["task_sha"] == sys.argv[1] and row["candidate"] == "d2db74a3632f36186e60ca1e5b628845efbd5bf8"
assert row["parent"] == "f2cd28b8d1b6860f40aec74de02465c0ec106502" and row["prior_report_sha"] == "f31370efc9797c9193526810ddbb8c432b05de45"
assert row["bundle_sha256"] == "fdc2ecf99b91657d27da6b8baf39c71554e78611b71a7470a56df9f52e6e6b0f"
assert row["prior_task_sha"] == "6a4b64ed50c756d11f0386ab6fb5164739e4ae56" and row["ci_report_sha"] == "472bd52cb3e2abd886a2c586e5838f4af1b1f5e2"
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
