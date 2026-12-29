# ThinkCentre · P1 · T04 · Совпадение интервалов видео и обычного HTTPS

**Flash · задание `p1-selective-split-window-2026-12-29-d10bf711` · 29 декабря 2026 года.**

[Отчёт ea2198df](https://github.com/1521572-lang/xgw/blob/684ee3554a032736c49344d11e89939af76a6d17/docs/reports/p1-rustdesk-session-evidence-2026-12-29-ea2198df.md) подтвердил 27/27 проверок RustDesk. Реальных записей сеансов нет. Задание закрыто, публичный сценарий остаётся открытым. В T04 прежний расчёт мог зачесть все байты между двумя чтениями счётчика даже при частичном пересечении с HTTPS. Проверьте границы интервалов при активном YouTube + VPN и при возврате на подписку после отказа.

**Границы.** Только Flash на ThinkCentre обычным пользователем. Все проверки по синтетическим данным в приватном временном дереве с отдельным XGW_ROOT. Без доступа к рабочему шлюзу, sudo, конфигураций, БД, запросов панели, подписок, сетевых проб, запуска проигрывателя, новых сеансов и изменений режима. Без перезапусков, установки, отката, сборки, CI и выпуска. Разрешение на R2 использовано. Изменены только помощник проверки и два файла тестов. Приёмка реального трафика требует отдельного задания.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `d10bf71179ccad6abd127c710e5d7790131684b7` |
| Родитель и основа | `ea2198df6bbeb535940746db28ffd9ac1755cfa0` |
| Ref | `refs/heads/codex/selective-split-window-20261229` |
| SHA-256 бандла | `9882f6a6d645f510abd8f57233ad870cc7ad1207889a07be543a2320ef7e460d` |
| candidate.tar | `e97575727ddfd940e239d532e38b1e515a32cb28413d75126587ce9a18eb19a8` |
| parent.tar | `5db5419a65bcb0fc1bcdddc5d88e83394324d1ebe6c4a2b87b9eeef6151ae74f` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R3 · 2 231 833 байта | `9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b` |
| status.py · R2 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` |
| status.py · R3 | `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=d10bf71179ccad6abd127c710e5d7790131684b7
parent=ea2198df6bbeb535940746db28ffd9ac1755cfa0
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/selective-split-window-20261229
card=docs/handoff/P1-SELECTIVE-SPLIT-WINDOW-THINKCENTRE-2026-12-29.md
bundle=docs/handoff/artifacts/xgw-p1-selective-split-window.bundle
pin=$(mktemp -d /var/tmp/xgw-selective-split.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-selective-split-window-2026-12-29-d10bf711' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-selective-split-window-2026-12-29-d10bf711.{md,json})"
test "$(git rev-parse "$task^")" = 684ee3554a032736c49344d11e89939af76a6d17
test "$(git rev-parse "$task^^")" = 71cd1ebd5ef794738da64a78dc51845c8b822484
test "$(git rev-parse "$task^^^")" = 76d4a3359c399cd4b9639fcb79fc91cb950bf636
test "$(git rev-parse "$task^^^^")" = b16fb224351d0bb04e033a90b16fd908cc7b3159
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "76d4a3359c399cd4b9639fcb79fc91cb950bf636:docs/handoff/P1-RUSTDESK-SESSION-EVIDENCE-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'dcc9b8edde5a295067795ba93acdb78429478a6c63ad77ef3b020f0fbb9bb9f5  -'
git show "76d4a3359c399cd4b9639fcb79fc91cb950bf636:docs/handoff/artifacts/xgw-p1-rustdesk-session-evidence.bundle" | sha256sum | grep -Fx '205d0d0b3b2b5c68ebacbd519f8be440ceb68a49567a1938a10b32cd97ae0919  -'
git show "684ee3554a032736c49344d11e89939af76a6d17:docs/reports/p1-rustdesk-session-evidence-2026-12-29-ea2198df.md" | sha256sum | grep -Fx '245c4ef8bd8e9e403a4d0b28736844b5aa90a0fcc2d5543ad56f2ca9f1b26cc1  -'
git show "684ee3554a032736c49344d11e89939af76a6d17:docs/reports/p1-rustdesk-session-evidence-2026-12-29-ea2198df.json" | sha256sum | grep -Fx 'cb4ef0181b330841d119666fe410d2723abe2ad0a5e4a4cc89abd42146a1c96f  -'
git show "b16fb224351d0bb04e033a90b16fd908cc7b3159:docs/reports/p1-mobile-r3-projection-inputs-2026-12-29-c4ce53cd.json" | sha256sum | grep -Fx 'bbfbaa0b8377ce6bb80990437f23c8a07edbeee8bf532128cf93422c73caccd8  -'
git show "46941787a6e40eac1b5b39e6c545de0e0b947021:docs/handoff/P1-MOBILE-APPLY-R15-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'b422b706a27ae9d966780ce13d896ee1784d234bb7b2b4dd28bba89ef01c01f5  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx '6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t98')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t38')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/selective_split_evidence.py\ntests/test_selective_fallback_evidence.py\ntests/test_selective_split_evidence.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = src/xgw/watch/status.py
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 38
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
9882f6a6d645f510abd8f57233ad870cc7ad1207889a07be543a2320ef7e460d  code.bundle
e97575727ddfd940e239d532e38b1e515a32cb28413d75126587ce9a18eb19a8  candidate.tar
5db5419a65bcb0fc1bcdddc5d88e83394324d1ebe6c4a2b87b9eeef6151ae74f  parent.tar
50c525c88c22a30c4ea0ef738c03832c91880cfcae5503309acb62ce448c9ef8  files
b5961d74ca1255ae4a2eff7b1c381f497447b35f0d9765f0bac3ecfcd00acd2e  delta
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
~~~

## B. Входы и контракты

Задайте абсолютные XGW_R2_ARCHIVE и XGW_R3_ARCHIVE. При наличии сохранённого XML проверки ea2198df задайте PRIOR_XML, иначе укажите NOT_AVAILABLE. Используйте готовый TEST_PY. При недоступности архива выполняйте только контракты и отмечайте зависимые стадии BLOCKED. Прежняя проекция DNS закрыта.

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input candidate parent contract-home contract-tmp fixture-root
install -m 0400 candidate.tar parent.tar delta names input/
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
copy_input "${XGW_R3_ARCHIVE:-}" candidate.tar.gz 9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b
if [[ ${PRIOR_XML:-NOT_AVAILABLE} != NOT_AVAILABLE ]]; then
    copy_input "$PRIOR_XML" prior.xml 339a9d21b8f6a951a141261edc75f70051ccbba6e51611d87bd2a0c9e276eeb8
fi
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
tar -xf input/candidate.tar -C candidate
tar -xf input/parent.tar -C parent
cd "$pin/candidate"
test_py=$TEST_PY
[[ "$test_py" = /* && -x "$test_py" ]]
run_contracts() {
    env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 XGW_ROOT="$pin/fixture-root" \
        TMPDIR="$pin/contract-tmp" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 10s 5m "$test_py" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short "$@"
}
# Only the two test files are copied into the private parent tree.
cp -- tests/test_selective_{split,fallback}_evidence.py "$pin/parent/tests/"
boundary=()
for label in short_control late_start early_end; do
    boundary+=("tests/test_selective_split_evidence.py::test_control_rejects_false_split[$label]")
    boundary+=("tests/test_selective_fallback_evidence.py::test_bad_post_failure_evidence[$label]")
done
cd "$pin/parent"
parent_rc=0
run_contracts --junitxml="$pin/parent.xml" "${boundary[@]}" 2>&1 | tee "$pin/parent.log" || parent_rc=$?
printf 'PARENT RC=%s\n' "$parent_rc"
cd "$pin/candidate"
contract_rc=0
run_contracts --junitxml="$pin/contracts.xml" tests/test_selective_{split,fallback}_evidence.py \
    2>&1 | tee "$pin/contracts.log" || contract_rc=$?
printf 'CONTRACTS RC=%s\n' "$contract_rc"
if [[ $contract_rc == 0 ]]; then
    test "$parent_rc" -eq 1
    if [[ ${PRIOR_XML:-NOT_AVAILABLE} != NOT_AVAILABLE ]]; then test -f "$pin/input/prior.xml"; fi
    PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/contract-check.log"
import json, sys
from collections import Counter
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
pin = Path(sys.argv[1])
cases = read(pin / "contracts.xml", Path.cwd())
assert len(cases) == 178 and all(row["outcome"] == "passed" for row in cases.values())
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {"test_selective_split_evidence": 83, "test_selective_fallback_evidence": 95}
labels = ("short_control", "late_start", "early_end")
boundary = {name for name in cases if name.endswith(tuple(f"[{label}]" for label in labels))
            and "::test_media_alone_" not in name}
assert len(boundary) == 6
parent = read(pin / "parent.xml", pin / "parent")
assert parent.keys() == boundary
assert all(row["outcome"] == "failed" for row in parent.values())
positive = {name for name in cases if name.endswith("[two_intervals]")}
assert len(positive) == 2
print("PARENT=EXPECTED_FAILURES", sorted(boundary))
print("BOUNDARY=PASS", sorted(boundary | positive))
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 27 and all(row["outcome"] == "passed" for row in old.values())
    assert not old.keys() & cases.keys()
    print("PRIOR_XML=PASS PREVIOUS=27/27")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/parent.xml" "$pin/parent.log" "$pin/contracts.xml" "$pin/contracts.log"
if [[ -f "$pin/contract-check.log" ]]; then sha256sum "$pin/contract-check.log"; fi
~~~


Ожидаются шесть отказов у родителя на новых проверках. По каждому проверьте, что причиной было ошибочное подтверждение пересечения, а не ошибка импорта или стенда. Для кандидата ожидаются 178/178 без пропусков. При расхождении укажите первый отказ и сохраните оба протокола. Для сверки архивов нужны успешные контракты и оба архива.

~~~bash
set -euo pipefail
cd "$pin/candidate"
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
test "$(stat -c %s "$pin/input/baseline.tar.gz")" = 2231692
test "$(stat -c %s "$pin/input/candidate.tar.gz")" = 2231833
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$pin/input/baseline.tar.gz" --previous-sha256 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e \
    --archive "$pin/input/candidate.tar.gz" --sha256 9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b \
    --source "$pin/candidate" src/xgw/watch/status.py | tee "$pin/DELTA-R2-R3.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1' "$pin/DELTA-R2-R3.log"
sha256sum "$pin/DELTA-R2-R3.log"
~~~

## C. Критерии проверки T04

Для двух режимов проверьте три граничных случая. В `short_control` HTTPS идёт с 104,2 до 104,9 с, а рост счётчика известен лишь за интервал 104,01–105,1 с. В `late_start` начало запроса на 1 мкс позже первого чтения. В `early_end` конец на 1 мкс раньше второго. Во всех шести случаях должны сохраняться подтверждение воспроизведения и маршрут обычного HTTPS через подписку, а совместная передача должна получить `media_overlap_unconfirmed`. Для возврата после отказа не должен появляться признак `worker_fallback_verified`.

На точных границах 104,01–105,1 с принимаются 32 КиБ на одном сокете. В `two_intervals` два полных интервала по 16 КиБ на том же сокете подтверждают передачу к 106,1 с. Для возврата после отказа проверьте `vpn_control_to_media_overlap_s` 8,1 и 9,1 с соответственно. Это время до подтверждения по счётчику. В `thin_overlap` одного байта внутри окна недостаточно. Зафиксируйте результаты отдельно для активного режима и возврата через VPN. При будущем полевом сборе нужны два чтения одного сокета целиком внутри обычного HTTPS-запроса. Короткое окно с недостаточным количеством чтений оставляет этот критерий открытым.

## D. Отчёт и передача результата

Опубликуйте `docs/reports/p1-selective-split-window-2026-12-29-d10bf711.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, delta_sha256, names_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256, UTC, версии, RC, счётчики и SHA-256 доступных артефактов. Для PIN, TARGET_HEADS, INPUTS, PARENT, CONTRACTS, BOUNDARY, PRIOR_XML, DELTA_R2 и OVERALL укажите исход и первую причину отказа. Для PARENT ожидается RC=1 и шесть ожидаемых отказов. Для CONTRACTS ожидается RC=0. Для BOUNDARY укажите исход шести отрицательных и двух положительных случаев. Сохраните полные хеши sources.sha256, parent.xml, parent.log, contracts.xml, contracts.log, contract-check.log и DELTA-R2-R3.log при наличии. Не публикуйте приватные материалы и их хеши, адреса, имена устройств, пути, журналы, XML, настройки, токены и идентификаторы. Укажите OBSERVATION=NOT_RUN, READINESS=NOT_RUN, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. Итог PASS относится к синтетическим проверкам T04. Живая приёмка остаётся открытой.
