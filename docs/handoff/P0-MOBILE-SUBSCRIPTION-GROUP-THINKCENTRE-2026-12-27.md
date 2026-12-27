# ThinkCentre · P0 · Мобильный интернет в подписках XGW

**Flash · одно задание `p0-mobile-subscription-group-2026-12-27-da3130c8` · 27 декабря 2026 года.**

По [отчёту R2](https://github.com/1521572-lang/xgw/blob/cf2b2c2f0f2dd79ab288b0ccace43776b51a244e/docs/reports/p0-subscription-label-guard-r2-2026-12-27-8cea3964.md) прошли 878 проверок и 19 проверок установленного Qt. Новое поручение владельца заменяет полное скрытие мобильных серверов отдельной группой. Настройка распространяется на все подписки. Только подтверждённое разрешение включает участие в автоматическом выборе VPN. Отключённые и убранные записи сохраняют свои ограничения.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/da3130c8ff04124af0f44fbb99f76db73240d406) | `da3130c8ff04124af0f44fbb99f76db73240d406` |
| Родитель и основа бандла | `8cea396484f2746589df1d64c9ba7e32d5f46ff1` |
| Ref | `refs/heads/codex/subscription-mobile-group-20261227` |
| SHA-256 бандла | `515500ad95b22f87e2539b156f4817c79d401dfbddc627cf0f0d9b91181bb99b` |
| candidate.tar | `a28a35a176867eaa90bb53938f4fef912a62002206f443ae256fff9340ae6475` |
| parent.tar | `a30fbd13a239743d00f44550bc88daf8c8a80ec4ff23c5454e04982aae775101` |
| Отчёт R2 и ТЗ | `cf2b2c2f0f2dd79ab288b0ccace43776b51a244e` / `040189681b05144be367d7c8974c36a8a5f646f5` |

**Границы.** На хосте только Git, сверка входов, работа с временными файлами и одноразовыми VM. Все проверки только на изолированной Ubuntu 24.04 x86_64 с loopback, синтетическими подписками и временным префиксом. Без доступа к рабочему шлюзу, его конфигурации, аккаунтам, подпискам, журналам и БД. Без sudo, внешних сетевых проб, установки, перезапусков и ручного изменения маршрутов на хосте. Сохранить первое свидетельство каждого этапа и выполнить независимые этапы при отказе. При любом исходе опубликовать один обезличенный отчёт.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=da3130c8ff04124af0f44fbb99f76db73240d406
parent=8cea396484f2746589df1d64c9ba7e32d5f46ff1
base=8cea396484f2746589df1d64c9ba7e32d5f46ff1
ref=refs/heads/codex/subscription-mobile-group-20261227
prev=cf2b2c2f0f2dd79ab288b0ccace43776b51a244e
prior=040189681b05144be367d7c8974c36a8a5f646f5
pair=docs/reports/p0-subscription-label-guard-r2-2026-12-27-8cea3964
card=docs/handoff/P0-MOBILE-SUBSCRIPTION-GROUP-THINKCENTRE-2026-12-27.md
bundle=docs/handoff/artifacts/xgw-p0-mobile-subscription-group.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-choices.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = 74da4293f83c2f097c999c9a4b7556ca6a0dc646
test "$(git rev-parse "$prev^^")" = db00b4d5be871b817e7e17c70cd46bb22b609d00
test "$(git rev-parse "$prev^^^")" = "$prior"
for f in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$f")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P0-SUBSCRIPTION-LABEL-GUARD-R2-THINKCENTRE-2026-12-27.md" | sha256sum | grep -Fx 'ecfa2262514fa4d6822cb494f7399d2fe8847e64dbe73680bb090184152421d8  -'
git show "$prior:docs/handoff/artifacts/xgw-p0-subscription-label-guard-r2.bundle" | sha256sum | grep -Fx 'cf3c25a9fb0ef16bac5c54e742d4a6a16eb8fce0c7aabd1b28806f2b875ccf2a  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx '197c8542bbb57d204b3c90e5aeccced5f629fc08fe06f7110a6c23ad4044bdb1  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
515500ad95b22f87e2539b156f4817c79d401dfbddc627cf0f0d9b91181bb99b  code.bundle
03a4ef63c4e737229cee14e82b4236a8d77b50bbe9993afe2bc35e30482513ff  previous.json
PINS
)
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$parent" = "$base"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 | tee "$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'a30fbd13a239743d00f44550bc88daf8c8a80ec4ff23c5454e04982aae775101  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
git diff --name-only "$base" "$code" >"$pin/files"
git diff --name-only "$base" "$code" -- "${ship[@]}" >"$pin/ship"
test "$(wc -l <"$pin/files")" -eq 27
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
(cd "$pin" && sha256sum --strict -c - <<'PINS'
a28a35a176867eaa90bb53938f4fef912a62002206f443ae256fff9340ae6475  candidate.tar
77dd83aa2cef92c605e39f36d9fe7f21e5496b3916a584c614edc3f67a06f311  files
b9e542d214c0a5c367f48032418d5782c66a2156ea048ecd3ef618d26f7a80f7  ship
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
)
mkdir "$pin/src"
tar -xf "$pin/candidate.tar" -C "$pin/src"
tree_rc=0
/usr/bin/python3 -I -B "$pin/src/docs/helpers/release_integration_preflight.py" \
    --repo "$(git rev-parse --show-toplevel)" --accepted "$base" --candidate "$code" \
    --target "$target" >"$pin/tree.json" || tree_rc=$?
test "$tree_rc" = 2
/usr/bin/python3 -I -B - "$pin" "$task" "$TASK_SHA256" "$code" "$parent" "$base" "$ref" <<'PY' >"$pin/identity.json"
import hashlib, json, sys
from pathlib import Path
root = Path(sys.argv[1])
task, cs, code, parent, base, ref = sys.argv[2:]
def read(name):
    return (root / name).read_bytes()
def digest(name):
    return hashlib.sha256(read(name)).hexdigest()
old = json.loads(read("previous.json"))
assert old["job_id"] == "p0-subscription-label-guard-r2-2026-12-27-8cea3964" and old["candidate"] == parent == base
assert old["task_sha"] == "040189681b05144be367d7c8974c36a8a5f646f5" and old["card_sha256"] == "ecfa2262514fa4d6822cb494f7399d2fe8847e64dbe73680bb090184152421d8"
assert old["bundle_sha256"] == "cf3c25a9fb0ef16bac5c54e742d4a6a16eb8fce0c7aabd1b28806f2b875ccf2a" and old["candidate_tar_sha256"] == "a30fbd13a239743d00f44550bc88daf8c8a80ec4ff23c5454e04982aae775101"
assert old["status"] == "PASS" and old["b_summary"]["unique"] == 878
assert old["c_packed_gui"]["passed"] == 19 and old["archive_sha256"] == "841f1a27fc1de1c62f83062b7a8ee99a5da53347990155b1a0ef915238fd2e91"
assert old["outcomes"]["HOST_READY"] == "BLOCKED" and old["outcomes"]["APPLY"] == "SKIPPED"
tree = json.loads(read("tree.json"))
assert tree["candidate"] == code and tree["accepted"] == parent and tree["ok"] is False
assert tree["accepted_history"] == dict(target=base, target_only=0, candidate_only=1)
assert tree["targets"] == [dict(target="30bff0adb238e87b833bdc267fc7cb5741235d5e", target_only=0, candidate_only=59)]
delta = read("ship").decode().splitlines()
assert len(delta) == 17 and len(read("names").splitlines()) == 38
assert tree["release_inputs"] == dict(accepted_count=710, candidate_count=710,
    added=[], removed=[], changed=delta)
print(json.dumps(dict(schema=1, job_id="p0-mobile-subscription-group-2026-12-27-da3130c8", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="a30fbd13a239743d00f44550bc88daf8c8a80ec4ff23c5454e04982aae775101", prior_report_sha="cf2b2c2f0f2dd79ab288b0ccace43776b51a244e", prior_task_sha="040189681b05144be367d7c8974c36a8a5f646f5",
    prior_report_md_sha256="197c8542bbb57d204b3c90e5aeccced5f629fc08fe06f7110a6c23ad4044bdb1", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), ship_sha256=digest("ship"), names_sha256=digest("names"),
    tree_sha256=digest("tree.json")), indent=2))
PY
cat "$pin/identity.json"
~~~

В A ожидается RC=2 для TREE из-за 17 изменённых входов поставки. TREE_DELTA=PASS только при точном списке. Целевые ветки должны совпасть с 30bff0ad. Если изменилась привязка, прекратить проверку этого кандидата.

## B. Код и регрессия в VM

Передать из A candidate.tar и names, отдельно базовый архив Linux v0.2.0 под именем baseline.tar.gz на носителе только для чтения. Абсолютные переменные IN и TEST_PY. Нужен Python 3.12 с pytest, PyQt6, QtSvg и QtTest. Каждый модуль запускается отдельным процессом. Если архив отсутствует, B выполняется полностью. Сеть отключена, только loopback.

~~~bash
set -euo pipefail
umask 077
ulimit -c 0
[[ $EUID != 0 && $IN = /* && $TEST_PY = /* && -x $TEST_PY ]]
out=$(mktemp -d /tmp/xgw.XXXXXXXX)
(cd "$IN" && printf '%s  candidate.tar\n' a28a35a176867eaa90bb53938f4fef912a62002206f443ae256fff9340ae6475 | sha256sum --strict -c -)
mkdir "$out/src" "$out/home"
tar -xf "$IN/candidate.tar" -C "$out/src"
cd "$out/src"
run_suite() {
    local name=$1 limit=$2 rc=0
    local box="$out/$name"
    shift 2
    mkdir -p "$box"/{tmp,home,xdg}
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$box/home" TMPDIR="$box/tmp" \
        XDG_RUNTIME_DIR="$box/xdg" XGW_ROOT="$box/root" PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 \
        timeout -k 15s "$limit" "$TEST_PY" -B -P -u -m pytest -o addopts= \
        -o faulthandler_timeout=45 -p no:cacheprovider -vv -ra --tb=short --durations=5 \
        --basetemp="$box/p" --junitxml="$out/$name.xml" "$@" >"$out/$name.log" 2>&1 || rc=$?
    printf '%s %s\n' "$name" "$rc" | tee -a "$out/rc"
}
promotion=tests/test_daemon_main.py::test_faster_spare_is_promoted_and_becomes_the_main
run_suite promotion 150s "$promotion"
run_suite dashboard 8m tests/test_vpn_ui_dashboard.py
run_suite daemon 15m tests/test_daemon_main.py --deselect "$promotion"
run_suite access 5m tests/test_subscription_access.py
run_suite settings 5m tests/test_managed.py
run_suite applier 8m tests/test_applier.py
run_suite archive 5m tests/test_release_archive_gui.py
for module in gui_qt gui_pool_replies vpn_ui_sidebar gui_listing gui_server_data \
              reality engine generator panel cli_commands hotpath_optimizations; do
    run_suite "$module" 12m "tests/test_$module.py"
done
summary_rc=0
env -i PATH=/usr/bin:/bin HOME="$out/home" LANG=C.UTF-8 PYTHONPATH=.:src \
    "$TEST_PY" -B -P - "$out" >"$out/summary.json" <<'PY' || summary_rc=$?
import json, sys
from collections import Counter
from pathlib import Path
from xml.etree.ElementTree import ParseError
from docs.helpers.acceptance_test_gate import read
root = Path(sys.argv[1])
expected = set("promotion dashboard daemon access settings applier archive gui_qt gui_pool_replies vpn_ui_sidebar gui_listing gui_server_data reality engine generator panel cli_commands hotpath_optimizations".split())
seen, suites, errors = set(), {}, []
for line in (root / "rc").read_text().splitlines():
    group, rc = line.split()
    if group in suites or group not in expected:
        errors.append("unexpected_group")
        continue
    item = suites[group] = dict(rc=int(rc))
    if int(rc):
        errors.append(group + "_rc")
    try:
        cases = read(root / (group + ".xml"), Path.cwd())
    except (OSError, ValueError, ParseError):
        errors.append(group + "_xml")
        continue
    item["total"] = len(cases)
    item["results"] = dict(Counter(row["outcome"] for row in cases.values()))
    if item["results"] != {"passed": len(cases)} or seen.intersection(cases):
        errors.append(group + "_outcome_or_duplicate")
    seen.update(cases)
    if group == "promotion" and (len(cases) != 1 or not next(iter(cases)).endswith(
            "test_daemon_main::test_faster_spare_is_promoted_and_becomes_the_main")):
        errors.append("promotion_case")
for group in sorted(expected - suites.keys()):
    errors.append(group + "_missing")
names = {k.partition("::")[2] for k in seen}
required = {"test_map_markers_follow_visible_recent_servers[" + name + "]"
            for name in ("history", "search", "source", "new-session")}
required.update(("test_subscription_map_tracks_fresh_replies_and_label_changes",
                 "test_subscription_picker_never_counts_enabled_rows_as_live",
                 "test_current_feed_wins_over_old_core_but_incomplete_feed_can_fall_back",
                 "test_subscription_replies_require_fresh_health_and_exclude_old_labels",
                 "test_label_during_partial_refresh_retires_old_pin_and_pending_config"))
if not required <= names:
    errors.append("missing_focus")
required.update(("test_mobile_group_consent_and_aliases_across_subscriptions",
                 "test_mobile_groups_persist_after_refresh_and_revoke_stale_routes",
                 "test_mobile_only_feed_cannot_reuse_old_pin_or_create_direct_route",
                 "test_builtin_mobile_group_is_separate_and_requires_confirmation",
                 "test_mobile_group_stays_separate_and_restores_subscription_filter",
                 "test_mobile_routes_cannot_return_from_last_good_after_revocation",
                 "test_mobile_policy_filters_all_sources_and_preserves_user_exclusions",
                 "test_old_mobile_chains_are_excluded_even_when_their_child_names_are_ordinary"))
if not required <= names:
    errors.append("missing_mobile_cases")
if (len(seen) - sum(suites.get(k, {}).get("total", 0) for k in ("settings", "applier")) != 911
        or suites.get("access", {}).get("total") != 54
        or suites.get("archive", {}).get("total") != 73
        or sum(x.startswith("test_mobile_lists_requires_explicit_boolean_consent") for x in names) != 6):
    errors.append("case_count")
print(json.dumps(dict(groups=suites, unique=len(seen), errors=errors, ok=not errors), indent=2))
sys.exit(int(bool(errors)))
PY
printf 'SUMMARY_RC=%s\n' "$summary_rc"
cat "$out/summary.json"
~~~

* В 16 группах R2 ожидается 911 уникальных успешных случаев, включая 54 в access, 97 в dashboard, 61 в gui_qt, 267 в panel и 73 в archive. В daemon 72 плюс отдельно promotion. Ещё два модуля settings и applier выполнить целиком. Записать их фактические числа. Проверить отчёты по всем 18 процессам. Пропуски обязательных случаев, отсутствие XML, новые отказы и потеря сценариев блокируют приёмку. При тайм-ауте сохранить стек faulthandler и последний сценарий, продолжить остальные группы.
* Проверить варианты «бел. списки», «Белые списки», смешанное написание, номера, явные метки мобильных сетей и обычные названия. Подписка с одним таким сервером, только мобильные записи и смесь из нескольких источников. По умолчанию исключить мобильные узлы из участников, запасных, резерва, закрепления и правил устройств. Сохранить заблокированные псевдонимы, зависимости цепочек и удалённые записи при обновлении. Отдельно проверить частичный ответ и восстановление после перезапуска, запрет отката на старый маршрут, отзыв согласия и защиту от прямого выхода. При разрешении проверить сохранение отключённых и удалённых записей. При отмене подтверждения запрос отсутствует.
* При наличии инструментов в госте проверить Python-файлы из списка files через ruff и синтаксис app.js через node. Отдельно указать недоступные инструменты. Не устанавливать дополнительные зависимости. Если подтверждённый отказ обнаружен в условиях теста, приложить точный assert и минимальное описание данных. Не менять тесты для получения PASS.

## C. Две перепаковки и сравнение содержимого

В VM из B использовать проверенный v0.2.0. Сохранить результат проверки содержимого отдельно от логов сборок. Запустить весь блок вместе с кодом между маркерами PY. Если архив отсутствует, C и зависимые проверки отметить BLOCKED. Ожидается 725 файлов, 38 изменений относительно v0.2.0. Новый архив должен отличаться от 841f1a27. Проверить обе контрольные суммы и размер.

~~~bash
cd "$out/src"
baseline="$IN/baseline.tar.gz"
printf '%s  %s\n' ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "$baseline" | sha256sum --strict -c -
file=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
for n in 1 2; do
    mkdir "$out/tree$n"
    tar -xf "$IN/candidate.tar" -C "$out/tree$n"
    env -i HOME="$out/home" TMPDIR="$out/tmp" LANG=C.UTF-8 PATH=/usr/bin:/bin \
        timeout -k 10s 5m /usr/bin/python3 -I -B "$out/tree$n/docs/helpers/release_repack.py" \
        --baseline "$baseline" --output "$out/dist$n"
    (cd "$out/dist$n" && sha256sum --strict -c "$file.sha256")
done
cmp "$out/dist1/$file" "$out/dist2/$file"
test "$(sha256sum "$out/dist1/$file" | cut -d' ' -f1)" != 841f1a27fc1de1c62f83062b7a8ee99a5da53347990155b1a0ef915238fd2e91
sha256sum "$out/dist1/$file"
stat -c %s "$out/dist1/$file"
/usr/bin/python3 -I -B - "$baseline" "$out/dist1/$file" "$IN/names" <<'PY'
import hashlib, sys, tarfile
from pathlib import Path
def contents(path):
    result = {}
    with tarfile.open(path, "r:gz") as archive:
        for item in archive:
            if item.isdir():
                continue
            assert item.isfile() and item.name.startswith("xgw/")
            name = item.name[4:]
            assert name not in result
            result[name] = (item.mode, hashlib.sha256(archive.extractfile(item).read()).hexdigest())
    return result
old, new = map(contents, sys.argv[1:3])
assert old.keys() == new.keys()
changed = sorted(k for k in new if old[k] != new[k])
assert changed == Path(sys.argv[3]).read_text().splitlines()
assert len(new) == 725 and len(changed) == 38
print("FILES", len(new), "CHANGED", len(changed))
PY
~~~

## D. Установленный интерфейс во временном префиксе VM

Передать в гостевые среды для Qt и браузеров те же candidate.tar и архив из C под именем upgrade.tar.gz. Закрепить ARCHIVE_SHA256 по результату C до передачи, записать его и размер в отчёт. В каждой VM отдельно сверить оба файла. Допускаются разные VM для Qt и браузеров. Не создавать каталоги результатов заранее. Запускать от обычного пользователя, с отключённой внешней сетью и проверенным кешем браузеров. Для Qt использовать TEST_PY, для браузеров BROWSER_ROOT с venv и browsers. Указать VIEWS как строку "builtin proton" или "chromium firefox" соответственно.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $IN = /* && $ARCHIVE_SHA256 =~ ^[0-9a-f]{64}$ ]]
(cd "$IN" && sha256sum --strict -c - <<PINS
a28a35a176867eaa90bb53938f4fef912a62002206f443ae256fff9340ae6475  candidate.tar
$ARCHIVE_SHA256  upgrade.tar.gz
PINS
)
ui_work=$(mktemp -d /tmp/xgw-mobile.XXXXXXXX)
mkdir "$ui_work/src" "$ui_work/private"
tar -xf "$IN/candidate.tar" -C "$ui_work/src"
cd "$ui_work/src"
for view in $VIEWS; do
    rc=0
    case "$view" in
        proton|builtin) runtime="$TEST_PY"; options=() ;;
        chromium|firefox)
            runtime="$BROWSER_ROOT/venv/bin/python"
            options=(--browser-root "$BROWSER_ROOT") ;;
        *) exit 2 ;;
    esac
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$ui_work/private" PYTHONPATH=.:src \
        timeout -k 15s 5m "$runtime" -B -P -u -m docs.helpers.release_subscription_ui \
        --archive "$IN/upgrade.tar.gz" --role candidate --view "$view" \
        --mobile-sha256 "$ARCHIVE_SHA256" "${options[@]}" >"$ui_work/$view.log" 2>&1 || rc=$?
    printf '%s rc=%s\n' "$view" "$rc" | tee -a "$ui_work/results"
    grep -E '^(MANIFEST=|MOBILE_GROUP=|IMPORTS=|SUBSCRIPTION_UI=|VIEWPORT=)' \
        "$ui_work/$view.log" || true
done
(cd "$ui_work" && sha256sum *.log results >checks.sha256)
~~~

Обязательны MANIFEST=MATCH, MOBILE_GROUP=PASS, IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS и SUBSCRIPTION_UI=PASS. В браузерах проверить 1280 и 390 пикселей. В обеих оболочках Qt пройти группу и вернуться к обычным серверам. При закрытом разрешении в группе один сервер с источником, в списках два отвечающих и шесть обычных записей. Смена вкладок, поиск, потеря и восстановление связи не меняют группировку. Проверить отмену диалога в обоих браузерах. Сохранить первый результат каждого прогона. Сверить хеши входов после работы, штатно завершить каждую VM и зафиксировать SHUTDOWN.

## E. Итог

Одним коммитом с `[skip ci]` в docs/thinkcentre-updates добавить только `docs/reports/p0-mobile-subscription-group-2026-12-27-da3130c8.md` и одноимённый JSON. Перенести поля identity.json на верхний уровень. В обоих форматах указать полные SHA ТЗ, кандидата, родителя, бандла и отчёта R2, контрольные суммы и размеры, время UTC, окружение, модель, результат каждой группы, первый отказ, коды возврата, SHA-256 свидетельств и нового архива. Отдельно указать PIN, TREE_DELTA, TARGET_HEADS, MOBILE_POLICY, DAEMON, REGRESSION, REPACK, BUILTIN, PROTON, CHROMIUM, FIREFOX, SHUTDOWN. В отчёте только обезличенные данные. Бинарные файлы, XML, логи, снимки, пути хоста, секреты и реальные имена не публиковать.

PASS требует точной привязки, полной B, двух совпадающих архивов и успешного сравнения состава, всех интерфейсов D и штатного выключения. При отказе указать FAIL, при недоступном обязательном этапе без отказов BLOCKED. HOST_READY=BLOCKED, APPLY=SKIPPED, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN. Приёмка относится к VM. Сохранить новый архив приватно для следующего этапа. Код, планы и прежние отчёты оставьте без изменений.
