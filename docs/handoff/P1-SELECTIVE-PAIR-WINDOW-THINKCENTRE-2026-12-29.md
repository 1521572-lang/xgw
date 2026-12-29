# ThinkCentre · P1 · T04 · Проверка срока действия медиапары

**Flash · задание `p1-selective-pair-window-2026-12-29-f4d6a3dd` · 29 декабря 2026 года.**

[Отчёт 4a28467b](https://github.com/1521572-lang/xgw/blob/85ccc535fa7947b21164e81f097314b24c0c813a/docs/reports/p1-selective-socket-gap-2026-12-29-4a28467b.md) подтвердил 306/306 проверок, оба прежних отказа устранены. Задание закрыто. По ROADMAP перед полевым видео нужна пара запросов на один ресурс, один IPv4 и один диапазон. Проверьте соответствие сохранённому ресурсу и срок действия ссылки в момент каждого запроса, включая повторы.

**Границы.** Только Flash на ThinkCentre обычным пользователем. Контракты по синтетическим данным в приватном временном дереве с отдельным XGW_ROOT. Для поля проверьте наличие исполняемых файлов и при наличии явно предоставленной владельцем приватной записи выполните её разбор без сети. Без доступа к рабочему шлюзу, sudo, конфигураций, БД, запросов панели, подписок, сетевых проб, запуска проигрывателя, новых сеансов и изменений режима. Без перезапусков, установки, отката, сборки, CI и выпуска. Разрешение на R2 использовано. Скрипт standalone_return_live.sh проверяйте только через bash -n. Живая приёмка требует отдельного задания.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `f4d6a3dda5549be704c64db3da53b427311c915d` |
| Родитель и основа | `4a28467b640f64101a1567d333adcd73d85c4418` |
| Ref | `refs/heads/codex/selective-pair-window-20261229` |
| SHA-256 бандла | `4eb7e2ad6fdc1fba1dad00951fe0cb5fe9e108db59e96bff9b82e36ce665cb13` |
| candidate.tar | `6df6302a3b3caa449c9171f126c3f32b197145b97b9367ee4192eee99f5f4ceb` |
| parent.tar | `b75d48eb4a891eb981eb07a3258999d88f4dacf076edead8661b8e1bc6ae3059` |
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
code=f4d6a3dda5549be704c64db3da53b427311c915d
parent=4a28467b640f64101a1567d333adcd73d85c4418
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/selective-pair-window-20261229
card=docs/handoff/P1-SELECTIVE-PAIR-WINDOW-THINKCENTRE-2026-12-29.md
bundle=docs/handoff/artifacts/xgw-p1-selective-pair-window.bundle
pin=$(mktemp -d /var/tmp/xgw-selective-pair.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-selective-pair-window-2026-12-29-f4d6a3dd' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-selective-pair-window-2026-12-29-f4d6a3dd.{md,json})"
test "$(git rev-parse "$task^")" = 85ccc535fa7947b21164e81f097314b24c0c813a
test "$(git rev-parse "$task^^")" = e25aa22cd7a7544bf0c95ca647c430d89228f931
test "$(git rev-parse "$task^^^")" = a59f22775c35e1fca74c8f7bc763dc166590f506
test "$(git rev-parse "$task^^^^")" = 8da8064abf3a453c0214d8fd69ff0f0c31b468e7
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "a59f22775c35e1fca74c8f7bc763dc166590f506:docs/handoff/P1-SELECTIVE-SOCKET-GAP-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'fd84d5e88480d830ec233297f90fd7517aa4c9306da90ec6d515f80767d413be  -'
git show "a59f22775c35e1fca74c8f7bc763dc166590f506:docs/handoff/artifacts/xgw-p1-selective-socket-gap.bundle" | sha256sum | grep -Fx '21b1e9861fd59def3b06b01053f77cb2b2efc6967efb8bf566f1bc683669710c  -'
git show "85ccc535fa7947b21164e81f097314b24c0c813a:docs/reports/p1-selective-socket-gap-2026-12-29-4a28467b.md" | sha256sum | grep -Fx 'd2934380f812ec9487e33ba4e86f9475d21a1651a292609f24380dcf78d32122  -'
git show "85ccc535fa7947b21164e81f097314b24c0c813a:docs/reports/p1-selective-socket-gap-2026-12-29-4a28467b.json" | sha256sum | grep -Fx 'ce65c1833037e79244915b90fde539b74cefebce28ba827dda0daaf884b7355c  -'
git show "8da8064abf3a453c0214d8fd69ff0f0c31b468e7:docs/reports/p1-selective-socket-sampling-2026-12-29-6eddcf76.json" | sha256sum | grep -Fx '99f102be887ffa4e9dbec96d996c261ed3b68d788f7d861c1c7b7883628d752e  -'
git show "46941787a6e40eac1b5b39e6c545de0e0b947021:docs/handoff/P1-MOBILE-APPLY-R15-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'b422b706a27ae9d966780ce13d896ee1784d234bb7b2b4dd28bba89ef01c01f5  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx '6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t101')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t41')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/standalone_cdn_compare.py\ndocs/helpers/standalone_return_live.sh\ntests/test_standalone_cdn_compare.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = src/xgw/watch/status.py
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 38
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
4eb7e2ad6fdc1fba1dad00951fe0cb5fe9e108db59e96bff9b82e36ce665cb13  code.bundle
6df6302a3b3caa449c9171f126c3f32b197145b97b9367ee4192eee99f5f4ceb  candidate.tar
b75d48eb4a891eb981eb07a3258999d88f4dacf076edead8661b8e1bc6ae3059  parent.tar
8ea4b5e0f37b02a2e702ec7437e807d63a67cf46d684e95a93231fb8fd55e363  files
b5961d74ca1255ae4a2eff7b1c381f497447b35f0d9765f0bac3ecfcd00acd2e  delta
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
~~~

## B. Входы и контракты

Задайте абсолютные XGW_R2_ARCHIVE и XGW_R3_ARCHIVE. При наличии сохранённого XML проверки 4a28467b задайте PRIOR_XML, иначе укажите NOT_AVAILABLE. Используйте готовый TEST_PY. При недоступности архива выполняйте только контракты и отмечайте зависимые стадии BLOCKED. Прежняя проекция DNS закрыта.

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
    copy_input "$PRIOR_XML" prior.xml 7d7116b81b3ff3e84bb70b91814087b81c0e6bfa49fc07d266a62372e7f69cc8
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
bash -n docs/helpers/standalone_return_live.sh
run_contracts --junitxml="$pin/contracts.xml" tests/test_standalone_cdn_compare.py \
    tests/test_selective_admission.py \
    tests/test_desync_route_evidence.py::test_cdn_access_match_uses_socket_window_and_xray_epoch \
    2>&1 | tee "$pin/contracts.log" || contract_rc=$?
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
assert len(cases) == 91 and all(row["outcome"] == "passed" for row in cases.values())
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {"test_standalone_cdn_compare": 66, "test_selective_admission": 23,
                  "test_desync_route_evidence": 2}
window = {name for name in cases if "::test_pair_window_replays_private_target_without_network[" in name}
assert len(window) == 24
print("PAIR_WINDOW=PASS", sorted(window))
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 306 and all(row["outcome"] == "passed" for row in old.values())
    assert not old.keys() & cases.keys()
    print("PRIOR_XML=PASS PREVIOUS=306/306 DISJOINT=YES")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
if [[ -f "$pin/contract-check.log" ]]; then sha256sum "$pin/contract-check.log"; fi
~~~


Ожидаются 91/91 без пропусков. При наличии предыдущего XML сверьте 306 прежних успешных идентификаторов и отсутствие пересечения. При расхождении укажите первый отказ и сохраните протокол. Для сверки архивов нужны успешные контракты и оба архива.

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




## C. Инструменты и сохранённая медиапара

Для синтетических данных проверьте пять успешных случаев. Срок проверяется по времени записи, включая повторные запросы. После истечения ссылки можно повторно разобрать архив. Окончание ровно в момент истечения и более позднее окончание должны вернуть `expired_during_pair`. Сверьте отказ при отсутствии срока, неоднозначной дате, несовпадении ресурса или IPv4, пересечении интервалов, обратном порядке и открытом доступе к файлам. Успешный результат требует прежней проверки HTTP 206, ровно 65 536 байтов и правильного Content-Range на обоих маршрутах. При разборе не публикуйте исходные файлы или их хеши.

Проверьте наличие команд через PATH без запуска. Если владелец заранее передал приватную папку одного прогона, задайте её абсолютный путь в T04_DIR. Иначе оставьте переменную пустой и отметьте NOT_AVAILABLE. Проверяйте только явно предоставленный комплект. Не ищите другие файлы. При недоступности архивов R2/R3 выполните эту фазу после успешных контрактов.

~~~bash
set -euo pipefail
cd "$pin/candidate"
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
PYTHONPATH=.:src /usr/bin/python3 -B -P - <<'PY' | tee "$pin/tools.json"
import json, shutil
tools = ("mpv", "ss", "curl", "yt-dlp", "journalctl")
print(json.dumps({name: shutil.which(name) is not None for name in tools}, sort_keys=True))
PY
sha256sum "$pin/tools.json"
if [[ -z "${T04_DIR:-}" ]]; then
    printf '%s\n' RECORDED_PAIR=NOT_AVAILABLE
else
    [[ "$T04_DIR" = /* && ! -L "$T04_DIR" ]]
    PYTHONPATH=.:src /usr/bin/python3 -B -P -c 'from pathlib import Path
import sys
from xgw.desync.experiment import private_path
private_path(Path(sys.argv[1]), directory=True)' "$T04_DIR"
    files=(pair-format.json direct-cdn.out off-cdn.out direct-route.out off-route.out)
    for name in "${files[@]}"; do
        [[ -f "$T04_DIR/$name" && ! -L "$T04_DIR/$name" ]]
    done
    retry=()
    if [[ -e "$T04_DIR/direct-retry-cdn.out" || -e "$T04_DIR/direct-retry-route.out" ]]; then
        retry=(--direct-retry "$T04_DIR/direct-retry-cdn.out"
               --direct-retry-route "$T04_DIR/direct-retry-route.out")
    fi
    pair_rc=0
    PYTHONPATH=.:src /usr/bin/python3 -B -P -m docs.helpers.standalone_cdn_compare evaluate \
        "$T04_DIR/direct-cdn.out" "$T04_DIR/off-cdn.out" \
        "$T04_DIR/direct-route.out" "$T04_DIR/off-route.out" \
        --target "$T04_DIR/pair-format.json" "${retry[@]}" >"$pin/pair.json" || pair_rc=$?
    printf 'RECORDED_PAIR RC=%s\n' "$pair_rc"
fi
~~~

Для сохранённой пары укажите только итог, совпадение цели и адресата, подтверждение маршрутов, диапазонов и сроков. Если комплект неполный, отметьте BLOCKED. При таймауте прямого пути и успешном VPN завершите эту фазу с фактическим результатом. Даже успешный разбор архивной пары не открывает полевую приёмку без нового согласованного окна. Для неё дополнительно нужны условия ROADMAP, исходное состояние и проверенный возврат.

## D. Отчёт и передача результата

Опубликуйте `docs/reports/p1-selective-pair-window-2026-12-29-f4d6a3dd.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, delta_sha256, names_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256, UTC, версии, RC, счётчики и SHA-256 доступных артефактов. Для PIN, TARGET_HEADS, INPUTS, SHELL_SYNTAX, CONTRACTS, PAIR_WINDOW, PRIOR_XML, DELTA_R2, TOOLS, RECORDED_PAIR и OVERALL укажите исход и первую причину отказа. Для PAIR_WINDOW укажите 24 сценария. Для TOOLS укажите доступность каждой команды. Сохраните полные хеши sources.sha256, contracts.xml, contracts.log, contract-check.log, DELTA-R2-R3.log и tools.json при наличии. Не публикуйте приватные материалы и их хеши, адреса, имена устройств, пути, журналы, XML, настройки, токены и идентификаторы. Укажите OBSERVATION=NOT_RUN, READINESS=NOT_RUN, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. При отсутствии записей итог PASS относится только к инструменту и контрактам. Живая приёмка остаётся открытой.
