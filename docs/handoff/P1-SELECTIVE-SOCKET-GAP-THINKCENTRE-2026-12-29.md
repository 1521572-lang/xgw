# ThinkCentre · P1 · T04 · Разрыв между частыми замерами сокета

**Flash · задание `p1-selective-socket-gap-2026-12-29-4a28467b` · 29 декабря 2026 года.**

[Отчёт 6eddcf76](https://github.com/1521572-lang/xgw/blob/8da8064abf3a453c0214d8fd69ff0f0c31b468e7/docs/reports/p1-selective-socket-sampling-2026-12-29-6eddcf76.md) зафиксировал 299/301. Обе ошибки относятся к fast_gap. Между двумя дополнительными замерами получен пустой список сокетов. Прежняя версия потеряла подтверждение маршрута всего видео и вернула playback_or_route_unconfirmed. Исправление проверяет основные замеры и полную последовательность отдельно, учитывает каждый подходящий сокет один раз и требует непрерывные чтения внутри HTTPS для подтверждения совместной передачи.

**Границы.** Только Flash на ThinkCentre обычным пользователем. Все проверки по синтетическим данным в приватном временном дереве с отдельным XGW_ROOT. Без доступа к рабочему шлюзу, sudo, конфигураций, БД, запросов панели, подписок, сетевых проб, запуска проигрывателя, новых сеансов и изменений режима. Без перезапусков, установки, отката, сборки, CI и выпуска. Разрешение на R2 использовано. Изменены помощник проверки маршрута и два файла тестов. Приёмка реального трафика требует отдельного задания.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `4a28467b640f64101a1567d333adcd73d85c4418` |
| Родитель и основа | `6eddcf76a3ff61a7cf49caa956e48ce3b6ca42ab` |
| Ref | `refs/heads/codex/selective-socket-gap-20261229` |
| SHA-256 бандла | `21b1e9861fd59def3b06b01053f77cb2b2efc6967efb8bf566f1bc683669710c` |
| candidate.tar | `b75d48eb4a891eb981eb07a3258999d88f4dacf076edead8661b8e1bc6ae3059` |
| parent.tar | `9df7b42f78bfe7de1d5320380b155ec166e1d2e7d040a94c9e170fd1abda86a4` |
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
code=4a28467b640f64101a1567d333adcd73d85c4418
parent=6eddcf76a3ff61a7cf49caa956e48ce3b6ca42ab
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/selective-socket-gap-20261229
card=docs/handoff/P1-SELECTIVE-SOCKET-GAP-THINKCENTRE-2026-12-29.md
bundle=docs/handoff/artifacts/xgw-p1-selective-socket-gap.bundle
pin=$(mktemp -d /var/tmp/xgw-selective-gap.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-selective-socket-gap-2026-12-29-4a28467b' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-selective-socket-gap-2026-12-29-4a28467b.{md,json})"
test "$(git rev-parse "$task^")" = 8da8064abf3a453c0214d8fd69ff0f0c31b468e7
test "$(git rev-parse "$task^^")" = d7cb19acc4e17322c8ee1873fb17b4794cbe9dd3
test "$(git rev-parse "$task^^^")" = 8a222b5e1c784f7b1cf61f88b32ba6e77ebf509e
test "$(git rev-parse "$task^^^^")" = 79957d682acd41ca5344298a6d7d96760190f5af
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "8a222b5e1c784f7b1cf61f88b32ba6e77ebf509e:docs/handoff/P1-SELECTIVE-SOCKET-SAMPLING-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx '8ad0acb35bfada4074f0a51a2d577e8386271b7e6b2ce9dcbbe2f834a087f6c4  -'
git show "8a222b5e1c784f7b1cf61f88b32ba6e77ebf509e:docs/handoff/artifacts/xgw-p1-selective-socket-sampling.bundle" | sha256sum | grep -Fx 'ebef4db1da62016c6f60efa9c8b4025acc75eaaf6337fed3744676fe39143517  -'
git show "8da8064abf3a453c0214d8fd69ff0f0c31b468e7:docs/reports/p1-selective-socket-sampling-2026-12-29-6eddcf76.md" | sha256sum | grep -Fx '9e0721670e682a632bcd53cc9d0f0fc0e2c71c223fe3c20e3f75de06d9eb33d9  -'
git show "8da8064abf3a453c0214d8fd69ff0f0c31b468e7:docs/reports/p1-selective-socket-sampling-2026-12-29-6eddcf76.json" | sha256sum | grep -Fx '99f102be887ffa4e9dbec96d996c261ed3b68d788f7d861c1c7b7883628d752e  -'
git show "79957d682acd41ca5344298a6d7d96760190f5af:docs/reports/p1-selective-split-window-2026-12-29-d10bf711.json" | sha256sum | grep -Fx '80748d35866cd23b8cfc370d13c8e431d9fae1c41fafe89887e7c6546f304d27  -'
git show "46941787a6e40eac1b5b39e6c545de0e0b947021:docs/handoff/P1-MOBILE-APPLY-R15-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'b422b706a27ae9d966780ce13d896ee1784d234bb7b2b4dd28bba89ef01c01f5  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx '6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t100')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t40')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/selective_flow_evidence.py\ntests/test_playback_seek_flow.py\ntests/test_selective_fallback_evidence.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = src/xgw/watch/status.py
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 38
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
21b1e9861fd59def3b06b01053f77cb2b2efc6967efb8bf566f1bc683669710c  code.bundle
b75d48eb4a891eb981eb07a3258999d88f4dacf076edead8661b8e1bc6ae3059  candidate.tar
9df7b42f78bfe7de1d5320380b155ec166e1d2e7d040a94c9e170fd1abda86a4  parent.tar
e0c59ff76f182412bdcf94ba9199ab5af63e93e33e663e941455645fdd595c5f  files
b5961d74ca1255ae4a2eff7b1c381f497447b35f0d9765f0bac3ecfcd00acd2e  delta
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
~~~

## B. Входы и контракты

Задайте абсолютные XGW_R2_ARCHIVE и XGW_R3_ARCHIVE. При наличии сохранённого XML проверки 6eddcf76 задайте PRIOR_XML, иначе укажите NOT_AVAILABLE. Используйте готовый TEST_PY. При недоступности архива выполняйте только контракты и отмечайте зависимые стадии BLOCKED. Прежняя проекция DNS закрыта.

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input candidate contract-home contract-tmp fixture-root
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
    copy_input "$PRIOR_XML" prior.xml 810a49198615bdc2554abd90d11ede28c37ce9314805befefc891f3237948a08
fi
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
tar -xf input/candidate.tar -C candidate
cd "$pin/candidate"
test_py=$TEST_PY
[[ "$test_py" = /* && -x "$test_py" ]]
run_contracts() {
    env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 XGW_ROOT="$pin/fixture-root" \
        TMPDIR="$pin/contract-tmp" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 10s 5m "$test_py" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short "$@"
}
contract_rc=0
run_contracts --junitxml="$pin/contracts.xml" tests/test_playback_seek_{flow,replay}.py \
    tests/test_selective_{split,fallback}_evidence.py 2>&1 | tee "$pin/contracts.log" || contract_rc=$?
printf 'CONTRACTS RC=%s\n' "$contract_rc"
if [[ $contract_rc == 0 ]]; then
    if [[ ${PRIOR_XML:-NOT_AVAILABLE} != NOT_AVAILABLE ]]; then test -f "$pin/input/prior.xml"; fi
    PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/contract-check.log"
import json, sys
from collections import Counter
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
pin = Path(sys.argv[1])
cases = read(pin / "contracts.xml", Path.cwd())
assert len(cases) == 306 and all(row["outcome"] == "passed" for row in cases.values())
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {"test_playback_seek_flow": 69, "test_playback_seek_replay": 52,
                  "test_selective_split_evidence": 88, "test_selective_fallback_evidence": 97}
fast = {name for name in cases if "fast_peers" in name or name.endswith(("[fast_single]", "[fast_gap]"))}
assert len(fast) == 19
capture = {name for name in cases if "::test_capture_to_replay_without_player[" in name}
assert len(capture) == 4
gap = {name for name in cases if name.endswith("[fast_gap]")}
assert len(gap) == 3
fixed = {name for name in gap if "test_selective_split_evidence::" in name}
assert len(fixed) == 2
rates = {name for name in cases if "::test_route_counts_each_socket_once_across_sampling_rates[" in name}
assert len(rates) == 4
print("FAST_PEERS=PASS", sorted(fast))
print("CAPTURE_REPLAY=PASS", sorted(capture))
print("FAST_GAP=PASS", sorted(gap))
print("SAMPLING_RATES=PASS", sorted(rates))
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 301 and old.keys() <= cases.keys()
    assert {name for name, row in old.items() if row["outcome"] == "failure"} == fixed
    assert all(row["outcome"] == "passed" for name, row in old.items() if name not in fixed)
    assert cases.keys() - old.keys() == rates | (gap - fixed)
    print("PRIOR_XML=PASS PREVIOUS=301 UNCHANGED_PASS=299 FIXED=2 ADDITIONAL=5")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
if [[ -f "$pin/contract-check.log" ]]; then sha256sum "$pin/contract-check.log"; fi
~~~


Ожидаются 306/306 без пропусков. При наличии предыдущего XML проверьте все 301 прежний идентификатор. В прежнем протоколе должны быть 299 успешных сценариев и два отказа с меткой failure. Оба должны пройти в новом протоколе. При расхождении укажите первый отказ и сохраните протокол. Для сверки архивов нужны успешные контракты и оба архива.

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

Проверьте три случая `fast_gap`. Основные чтения на секундах 104 и 105 подтверждают 32 КиБ на одном сокете. При HTTPS с 104,2 до 104,9 с имеются дополнительные чтения 104,25–104,26 и 104,75–104,76 с. Между ними в 104,50–104,51 с список сокетов пуст. Воспроизведение и маршрут видео должны подтверждаться по основным чтениям. При совместной проверке ожидаются подтверждённый маршрут обычного HTTPS через подписку и `media_overlap_unconfirmed`. Для возврата после отказа проверьте `subscription_verified=true` и отсутствие `worker_fallback_verified`. Убедитесь, что один пропущенный дополнительный замер не засчитывается как передача внутри запроса.

Проверьте четыре сценария `test_route_counts_each_socket_once_across_sampling_rates`. В `fast_only` видимый только между основными отсчётами сокет подтверждает VPN. В `second_route` второй сокет с прямым выходом приводит к `UNEXPECTED_ROUTE`. В `below_threshold` два наблюдения одних и тех же 32 767 байтов не должны суммироваться. В `missing_tick` пропущенный основной замер прерывает последовательность. В обоих последних случаях ожидается `INCONCLUSIVE` без подходящих сокетов.

Для положительных сценариев `fast_peers` проверьте 32 КиБ на одном сокете в обоих режимах и 7,76 с до подтверждения возврата. Проверьте прежние ограничения по времени, фазам, адресатам и счётчикам. При имитации захвата с `--fast-peers` сохраняются 139 строк, 136 пригодных отсчётов, 120 с принятого воспроизведения и 180 дополнительных замеров.

## D. Отчёт и передача результата

Опубликуйте `docs/reports/p1-selective-socket-gap-2026-12-29-4a28467b.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, delta_sha256, names_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256, UTC, версии, RC, счётчики и SHA-256 доступных артефактов. Для PIN, TARGET_HEADS, INPUTS, CONTRACTS, FAST_PEERS, FAST_GAP, SAMPLING_RATES, CAPTURE_REPLAY, PRIOR_XML, DELTA_R2 и OVERALL укажите исход и первую причину отказа. Для FAST_PEERS укажите 19 сценариев, включая три FAST_GAP. Для SAMPLING_RATES и CAPTURE_REPLAY укажите по четыре сценария. Для PRIOR_XML укажите число прежних успешных, исправленных и новых проверок. Сохраните полные хеши sources.sha256, contracts.xml, contracts.log, contract-check.log и DELTA-R2-R3.log при наличии. Не публикуйте приватные материалы и их хеши, адреса, имена устройств, пути, журналы, XML, настройки, токены и идентификаторы. Укажите OBSERVATION=NOT_RUN, READINESS=NOT_RUN, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. Итог PASS относится к синтетическим проверкам T04. Живая приёмка остаётся открытой.
