# ThinkCentre · P1 · Подтверждение маршрута сеанса RustDesk на шлюзе и в LAN

**Flash · задание `p1-rustdesk-session-evidence-2026-12-29-ea2198df` · 29 декабря 2026 года.**

[Отчёт c4ce53cd](https://github.com/1521572-lang/xgw/blob/b16fb224351d0bb04e033a90b16fd908cc7b3159/docs/reports/p1-mobile-r3-projection-inputs-2026-12-29-c4ce53cd.md) подтвердил 53/53 контракта, два восстановления шлюза и отсутствие доступа обычного пользователя к четырём входам проекции DNS. Эта проверка закрыта. Следующий пункт плана — публичный RustDesk через VPN на шлюзе и клиенте LAN при переключении YouTube. Сначала проверьте сопоставление записанного сеанса с маршрутом Xray. Прямой выход для RustDesk по выбору владельца выключен.

**Границы.** Только Flash на ThinkCentre обычным пользователем. Контракты в приватном временном дереве с отдельным XGW_ROOT. Для шлюза допустим один снимок статуса. Для разбора сеанса используйте только уже подготовленные владельцем приватные записи, если они доступны. Без sudo, экспорта и копирования конфигураций, чтения БД, запросов панели, подписок, сетевых проб, новых сеансов и изменений режима. Без перезапусков, установки, отката, сборки, CI и выпуска. Разрешение на R2 использовано. В архиве R3 относительно R2 меняется только watch/status.py. Диагностический кандидат в поставку не входит. При отсутствии реальных записей укажите NOT_AVAILABLE. Синтетические проверки не подтверждают публичный сеанс.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `ea2198df6bbeb535940746db28ffd9ac1755cfa0` |
| Родитель и основа | `c4ce53cd0d967feda7626bb744f495c429bf9d0f` |
| Ref | `refs/heads/codex/rustdesk-session-evidence-20261229` |
| SHA-256 бандла | `205d0d0b3b2b5c68ebacbd519f8be440ceb68a49567a1938a10b32cd97ae0919` |
| candidate.tar | `5db5419a65bcb0fc1bcdddc5d88e83394324d1ebe6c4a2b87b9eeef6151ae74f` |
| parent.tar | `4549add995e2d4d30f85dcdb602575f71a9ae1009d0dd7f2fd8a7da6f1c28fd9` |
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
code=ea2198df6bbeb535940746db28ffd9ac1755cfa0
parent=c4ce53cd0d967feda7626bb744f495c429bf9d0f
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/rustdesk-session-evidence-20261229
card=docs/handoff/P1-RUSTDESK-SESSION-EVIDENCE-THINKCENTRE-2026-12-29.md
bundle=docs/handoff/artifacts/xgw-p1-rustdesk-session-evidence.bundle
pin=$(mktemp -d /var/tmp/xgw-rustdesk-session.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-rustdesk-session-evidence-2026-12-29-ea2198df' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-rustdesk-session-evidence-2026-12-29-ea2198df.{md,json})"
test "$(git rev-parse "$task^")" = b16fb224351d0bb04e033a90b16fd908cc7b3159
test "$(git rev-parse "$task^^")" = 82d484e1a71cb052b778836fcb95dcb9cc6c3f9e
test "$(git rev-parse "$task^^^")" = 5345c917d7cac1e81683a7de4c83bdda16e7b787
test "$(git rev-parse "$task^^^^")" = c2e94d161459d79554bda32f575b0b25fdfb296a
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "5345c917d7cac1e81683a7de4c83bdda16e7b787:docs/handoff/P1-MOBILE-R3-PROJECTION-INPUTS-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'd3138ad0ebedc2e8512d26d018a6ba489f1bfc64580334fd7c46d7414ec851a7  -'
git show "5345c917d7cac1e81683a7de4c83bdda16e7b787:docs/handoff/artifacts/xgw-p1-mobile-r3-projection-inputs.bundle" | sha256sum | grep -Fx 'bc82de1bc5e3cc7760d57fd8ebf3bb21b2fc78e1c62b4bf465b35bfa6c5a4b14  -'
git show "b16fb224351d0bb04e033a90b16fd908cc7b3159:docs/reports/p1-mobile-r3-projection-inputs-2026-12-29-c4ce53cd.md" | sha256sum | grep -Fx '05382410067deae3166369f311e4e75a7dd309e0cbc063ba7927ea0e27020fc5  -'
git show "b16fb224351d0bb04e033a90b16fd908cc7b3159:docs/reports/p1-mobile-r3-projection-inputs-2026-12-29-c4ce53cd.json" | sha256sum | grep -Fx 'bbfbaa0b8377ce6bb80990437f23c8a07edbeee8bf532128cf93422c73caccd8  -'
git show "c2e94d161459d79554bda32f575b0b25fdfb296a:docs/reports/p1-mobile-r3-dns-projection-2026-12-29-12cdc514.json" | sha256sum | grep -Fx '6d7b53037712b2fafdf8b307fca8cf62408f48c8b35781a0d41581ca26ecdd83  -'
git show "46941787a6e40eac1b5b39e6c545de0e0b947021:docs/handoff/P1-MOBILE-APPLY-R15-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'b422b706a27ae9d966780ce13d896ee1784d234bb7b2b4dd28bba89ef01c01f5  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx '6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2  -'
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t97')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t37')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/rustdesk_session_evidence.py\ntests/test_rustdesk_session_evidence.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = src/xgw/watch/status.py
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 38
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
205d0d0b3b2b5c68ebacbd519f8be440ceb68a49567a1938a10b32cd97ae0919  code.bundle
5db5419a65bcb0fc1bcdddc5d88e83394324d1ebe6c4a2b87b9eeef6151ae74f  candidate.tar
4549add995e2d4d30f85dcdb602575f71a9ae1009d0dd7f2fd8a7da6f1c28fd9  parent.tar
a6afee307ee6b59e5657796351a636fd5cd74e18b0f5ddc023de44f850db0f0b  files
b5961d74ca1255ae4a2eff7b1c381f497447b35f0d9765f0bac3ecfcd00acd2e  delta
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
~~~

## B. Входы и контракты

Задайте абсолютные XGW_R2_ARCHIVE и XGW_R3_ARCHIVE. При наличии сохранённого XML проверки c4ce53cd задайте PRIOR_XML, иначе укажите NOT_AVAILABLE. Используйте готовый TEST_PY. При недоступности архива выполняйте только контракты и отмечайте зависимые стадии BLOCKED. Прежняя проекция DNS закрыта.

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input candidate contract-home contract-tmp fixture-root
install -m 0400 candidate.tar delta names input/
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
    copy_input "$PRIOR_XML" prior.xml 9f0c17ccabe50da7b9c161ab82465579d0606151ff9265d0272639c049d4f85a
fi
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
tar -xf input/candidate.tar -C candidate
cd "$pin/candidate"
test_py=$TEST_PY
[[ "$test_py" = /* && -x "$test_py" ]]
contract_rc=0
env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 XGW_ROOT="$pin/fixture-root" \
    TMPDIR="$pin/contract-tmp" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 10s 5m "$test_py" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --junitxml="$pin/contracts.xml" tests/test_rustdesk_session_evidence.py \
    tests/test_zapret2.py::test_rustdesk_policy_is_scoped_and_keeps_source_routes \
    tests/test_zapret2_management.py::test_selective_youtube_client_priority \
    tests/test_daemon_main.py::test_rustdesk_zapret_change_preserves_only_current_vpn \
    tests/test_nft.py::test_rustdesk_kernel_offload_keeps_both_transports_in_capture \
    tests/test_desync_vpn_control.py::test_vpn_connect_attribution_uses_exact_window_and_route \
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
assert len(cases) == 27 and all(row["outcome"] == "passed" for row in cases.values())
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_rustdesk_session_evidence": 13, "test_zapret2": 2, "test_zapret2_management": 6,
    "test_daemon_main": 3, "test_nft": 1, "test_desync_vpn_control": 2,
}
added = [name for name in cases if "::test_rustdesk_session_" in name]
assert len(added) == 13 and all("test_rustdesk_session_evidence" in name for name in added)
print("SESSION_EVIDENCE=PASS", sorted(added))
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 53 and all(row["outcome"] == "passed" for row in old.values())
    assert not old.keys() & cases.keys()
    print("PRIOR_XML=PASS PREVIOUS=53/53")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
if [[ -f "$pin/contract-check.log" ]]; then sha256sum "$pin/contract-check.log"; fi
~~~


Для C нужны 27/27 без пропусков. Проверьте два места и три этапа, TCP и UDP, обе группы Xray и sing-box, отказ при неоднозначной записи, несовместимых снимках, постороннем порте, недостаточных счётчиках и открытом доступе к файлу. Сверьте правила маршрутизации, сохранение выбора VPN, приоритеты устройств, исключение разгрузки ядра и обработку потери zapret2. При расхождении остановитесь до чтения шлюза.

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
PYTHONPATH=.:src /usr/bin/python3 -B -P - <<'PY' >"$pin/live-counts.json"
from pathlib import Path
import json
from xgw.paths import Paths
from xgw.watch.status import read_status
from docs.helpers.install_code_runtime import snapshot_summary
import time

snapshot = read_status(Paths(root=Path("/")), max_age=180)
if snapshot is None or any(not isinstance(snapshot.get(key), list) for key in ("members", "spares")):
    print(json.dumps({"status": "BLOCKED"}))
else:
    counts = {key: len(snapshot[key]) for key in ("members", "spares")}
    nodes = snapshot.get("nodes")
    reported = {key: nodes.get(key) if isinstance(nodes, dict) else None for key in counts}
    summary = snapshot_summary(snapshot, time.time(), include_rotation=True)
    view = snapshot.get("zapret2")
    state = view.get("state") if isinstance(view, dict) else None
    if state not in ("active", "off", "pending", "preparing", "blocked", "fallback"):
        state = "unknown"
    capture = snapshot.get("capture") or {}
    summary["capture_local"] = capture.get("local") is True
    summary["capture_lan"] = capture.get("lan") is True
    summary["zapret2_state"] = state
    summary["standalone_reported"] = bool(snapshot.get("standalone_path"))
    print(json.dumps({"status": "OBSERVED", "actual": counts, "reported": reported,
                      "summary": summary,
                      "match": counts == reported, "state": snapshot.get("state")}))
PY
sha256sum "$pin/live-counts.json"
~~~

## C. Привязка маршрута RustDesk к сеансу

В B укажите состояние шлюза, свежесть, фазу watchdog, доступность захвата на самой машине и в LAN, состояние zapret2 и наличие признака standalone. Активность zapret2 сама по себе не доказывает маршрут RustDesk. По снимку не определяйте фактическое значение routing.rustdesk_direct.

Для проверки реального сеанса нужны четыре уже сохранённых приватных файла одного испытания. Инструмент не выполняет запросы и не создаёт соединений. Если материалов нет, не запускайте C и отметьте `RECORDED_SESSIONS=NOT_AVAILABLE`. При наличии проверьте только явно переданные владельцем записи, по одной группе за раз. Файлы должны принадлежать текущему пользователю и быть закрыты для остальных.

- `record.json` содержит `site` (gateway или lan), `stage` (before, selective или restored), `transport` (tcp или udp), `session` (connected, failed или unknown), `start_us` и `end_us` в микросекундах Unix, `source`, `target` и `inbound`. Источник и назначение должны быть получены из наблюдения за сокетом клиента RustDesk. Не определяйте принадлежность приложению по порту. Состояние connected требует независимого подтверждения работающего сеанса владельцем.
- `before.json` и `after.json` — приватные снимки счётчиков Xray в формате `xgw.desync.route_evidence` до и после одной попытки. Интервал до 35 секунд, единый процесс, согласованные часы, один неизменный набор маршрутов внутри попытки. Для selective требуется активное правило YouTube, для before и restored оно должно отсутствовать. Не смешивайте снимки разных попыток.
- `journal.jsonl` — записи Xray в JSON за тот же интервал. Нужен однозначный источник и назначение в том же процессе, на том же входе и транспорте. Сохраняйте границы исходного журнала. При 512 строках и более подтверждение отклоняется.

~~~bash
set -euo pipefail
cd "$pin/candidate"
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1' "$pin/DELTA-R2-R3.log"
test "$SESSION_DIR" != / && [[ "$SESSION_DIR" = /* ]]
session_rc=0
PYTHONPATH=.:src /usr/bin/python3 -B -P -m docs.helpers.rustdesk_session_evidence \
    "$SESSION_DIR/record.json" "$SESSION_DIR/journal.jsonl" \
    "$SESSION_DIR/before.json" "$SESSION_DIR/after.json" || session_rc=$?
printf 'SESSION RC=%s\n' "$session_rc"
~~~

В отчёте отделите состояние клиента от подтверждённого маршрута. Успешный сеанс требует RC=0, `session=connected` и `route=subscription`. Заключение о VPN требует совпадения сокета, подтверждения группы подписки и прироста обоих счётчиков на соответствующем выходе. При `route=direct`, `blocked`, `zapret2`, `other` или неопределённом маршруте укажите наблюдаемое значение. Один успешный TCP-сеанс не доказывает маршрут UDP. Для обоих мест отдельно укажите покрытие до переключения, во время YouTube + VPN и после возврата. Публичный сценарий закрывается только после подтверждения реальных сеансов на обоих устройствах и восстановления. Синтетические материалы оставьте в разделе контрактов.

## D. Отчёт и передача результата

Опубликуйте `docs/reports/p1-rustdesk-session-evidence-2026-12-29-ea2198df.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, delta_sha256, names_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256, UTC, версии, RC, счётчики и SHA-256 доступных артефактов. Для PIN, TARGET_HEADS, INPUTS, CONTRACTS, SESSION_EVIDENCE, PRIOR_XML, DELTA_R2, LIVE_COUNTS, RECORDED_SESSIONS и OVERALL укажите исход и первую причину отказа. Сохраните полные хеши sources.sha256, XML, журналов контрактов и обезличенной сводки снимка. Не публикуйте приватные материалы и их хеши, адреса, имена устройств, пути, журналы, XML, настройки, токены и идентификаторы. Укажите OBSERVATION=NOT_RUN, READINESS=NOT_RUN, HOST_READY=BLOCKED, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. При отсутствии записей итог PASS относится только к инструменту и контрактам. Не расширяйте его на живой RustDesk.
