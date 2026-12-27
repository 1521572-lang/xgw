# ThinkCentre · P0 · Выбор живых серверов подписки, повторная проверка R2

**Flash · одно задание `p0-subscription-label-guard-r2-2026-12-27-8cea3964` · 27 декабря 2026 года.**

[Отчёт R1](https://github.com/1521572-lang/xgw/blob/17ea37e28f36967f9a5e8820ef2400c4e3d1c6fd/docs/reports/p0-subscription-label-guard-2026-12-27-7db7985a.md) завершился FAIL. Пройдены FOCUS 30/30 и HEALTH 235/235. Четыре сценария карты упали, затем общий процесс остановлен по тайм-ауту на выборе более быстрого запасного. Причина задержки без стека не установлена. В R2 тест «Недавних» задаёт свежий замер относительно времени снимка. Отдельный сценарий проверяет истечение результата без автоматического возврата к полному списку. Правила допуска не менялись.

Проверить все прежние сценарии раздельно, сохранить диагностику первого отказа и проверить счётчик, карту и фильтр на точном архиве из R1. Обезличенный пример со 125 строками моделирует пропорции применённой группы. Ни 8, ни 15 не являются фиксированным лимитом. Полный состав подписки и причина расхождения с другим клиентом по снимку применённых серверов неизвестны. Не повторять сбор данных на машине.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/8cea396484f2746589df1d64c9ba7e32d5f46ff1) | `8cea396484f2746589df1d64c9ba7e32d5f46ff1` |
| Родитель и основа однокоммитного бандла | `7db7985abd5ec88cd90a7141daf05dfbc6f0e48a` |
| Ref | `refs/heads/codex/subscription-label-guard-r2-20261227` |
| SHA-256 бандла | `cf3c25a9fb0ef16bac5c54e742d4a6a16eb8fce0c7aabd1b28806f2b875ccf2a` |
| candidate.tar | `a30fbd13a239743d00f44550bc88daf8c8a80ec4ff23c5454e04982aae775101` |
| parent.tar | `382eedc5e256e31464ccba31190264a78337c00cd8ee6d242e60b4d600c2eee7` |
| Отчёт R1 и ТЗ | `17ea37e28f36967f9a5e8820ef2400c4e3d1c6fd` / `eef19326aadab659984a1d44faa9a75d393f9684` |
| Приватный архив R1, 2 224 423 байта | `841f1a27fc1de1c62f83062b7a8ee99a5da53347990155b1a0ef915238fd2e91` |

**Границы.** На хосте только Git, сверка входов и работа с одноразовой VM. Без sudo, чтения состояния, конфигурации, подписок или сеансов шлюза, подключения к панели, перезапусков, изменения системы и сети. Проверки запускать непривилегированно в изолированной Ubuntu 24.04 x86_64 без внешней сети, с loopback и синтетическими данными. Не подключать рабочие диски. Только временный префикс внутри VM. При любом исходе один обезличенный отчёт. Установка на шлюз не разрешена.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=8cea396484f2746589df1d64c9ba7e32d5f46ff1
parent=7db7985abd5ec88cd90a7141daf05dfbc6f0e48a
base=7db7985abd5ec88cd90a7141daf05dfbc6f0e48a
ref=refs/heads/codex/subscription-label-guard-r2-20261227
prev=17ea37e28f36967f9a5e8820ef2400c4e3d1c6fd
prior=eef19326aadab659984a1d44faa9a75d393f9684
pair=docs/reports/p0-subscription-label-guard-2026-12-27-7db7985a
card=docs/handoff/P0-SUBSCRIPTION-LABEL-GUARD-R2-THINKCENTRE-2026-12-27.md
bundle=docs/handoff/artifacts/xgw-p0-subscription-label-guard-r2.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-choices.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = 0e9992811335f5a08934f61d95c35efc3042dcf1
test "$(git rev-parse "$prev^^")" = "$prior"
for f in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$f")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P0-SUBSCRIPTION-LABEL-GUARD-THINKCENTRE-2026-12-27.md" | sha256sum | grep -Fx 'ddf45b1eba51b4dd04322b39eac7c73c3b884706e41b273d163a7b63d8fcf051  -'
git show "$prior:docs/handoff/artifacts/xgw-p0-subscription-label-guard.bundle" | sha256sum | grep -Fx '9c935006fc900078e68db9eb8b5185f03a793615463f1cd6f1e40b634bda690a  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx '846317ffea73560ac353070277e380f6730474742ec6238a0257737c6bd65026  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
cf3c25a9fb0ef16bac5c54e742d4a6a16eb8fce0c7aabd1b28806f2b875ccf2a  code.bundle
40c5b2df20d6092d4f9f8f08f46f410651825641f2f9bb4ad58ba2d5e6da1901  previous.json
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
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '382eedc5e256e31464ccba31190264a78337c00cd8ee6d242e60b4d600c2eee7  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
git diff --name-only "$base" "$code" >"$pin/files"
git diff --name-only 2f85e6b0f7d6a1383cc0d92ae4a9754a0030a2c4 "$parent" >"$pin/previous-files"
test "$(wc -l <"$pin/previous-files")" -eq 21
test "$(wc -l <"$pin/files")" -eq 3
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
(cd "$pin" && sha256sum --strict -c - <<'PINS'
a30fbd13a239743d00f44550bc88daf8c8a80ec4ff23c5454e04982aae775101  candidate.tar
0188f1524b9666a3acaed303945032ce7d73ebc97abbe81b7be8a505b9dd0398  files
7eb7ef40fab060ce30438086991c6dcd8610104f1e44d0f2b9b572fb4dc79bf0  previous-files
485b0bc4689599dafbf8a6fe06c4928af64f6997099586f6a98ae85c3ed8cc06  names
PINS
)
mkdir "$pin/src"
tar -xf "$pin/candidate.tar" -C "$pin/src"
tree_rc=0
/usr/bin/python3 -I -B "$pin/src/docs/helpers/release_integration_preflight.py" \
    --repo "$(git rev-parse --show-toplevel)" --accepted "$base" --candidate "$code" \
    --target "$target" >"$pin/tree.json" || tree_rc=$?
test "$tree_rc" = 0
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
assert old["job_id"] == "p0-subscription-label-guard-2026-12-27-7db7985a"
assert old["candidate"] == parent == base and old["task_sha"] == "eef19326aadab659984a1d44faa9a75d393f9684"
assert old["card_sha256"] == "ddf45b1eba51b4dd04322b39eac7c73c3b884706e41b273d163a7b63d8fcf051" and old["bundle_sha256"] == "9c935006fc900078e68db9eb8b5185f03a793615463f1cd6f1e40b634bda690a"
assert old["candidate_tar_sha256"] == "382eedc5e256e31464ccba31190264a78337c00cd8ee6d242e60b4d600c2eee7" and old["status"] == "FAIL"
assert old["files_sha256"] == digest("previous-files") and old["names_sha256"] == digest("names")
assert old["focus"]["passed"] == 30 and old["health"]["passed"] == 235
assert [old["regression"][k] for k in ("selected", "passed", "failed", "not_run", "rc")] == [774, 402, 4, 368, 124]
assert old["repack"]["archive_sha256"] == "841f1a27fc1de1c62f83062b7a8ee99a5da53347990155b1a0ef915238fd2e91"
assert old["host_ready"] == "BLOCKED" and old["outcomes"]["APPLY"] == "SKIPPED"
tree = json.loads(read("tree.json"))
assert tree["candidate"] == code and tree["accepted"] == parent and tree["ok"] is True
assert tree["accepted_history"] == dict(target=base, target_only=0, candidate_only=1)
assert tree["targets"] == [dict(target="30bff0adb238e87b833bdc267fc7cb5741235d5e", target_only=0, candidate_only=58)]
assert tree["release_inputs"] == dict(accepted_count=710, candidate_count=710, added=[], removed=[], changed=[])
assert read("files").decode().splitlines() == ["docs/helpers/release_archive_gui.py",
    "tests/test_release_archive_gui.py", "tests/test_vpn_ui_dashboard.py"]
assert len(read("names").splitlines()) == 35
print(json.dumps(dict(schema=1, job_id="p0-subscription-label-guard-r2-2026-12-27-8cea3964", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="382eedc5e256e31464ccba31190264a78337c00cd8ee6d242e60b4d600c2eee7",
    prior_report_sha="17ea37e28f36967f9a5e8820ef2400c4e3d1c6fd", prior_task_sha="eef19326aadab659984a1d44faa9a75d393f9684",
    prior_report_md_sha256="846317ffea73560ac353070277e380f6730474742ec6238a0257737c6bd65026", prior_report_json_sha256=digest("previous.json"),
    previous_files_sha256=digest("previous-files"), files_sha256=digest("files"), names_sha256=digest("names"),
    archive_sha256=old["repack"]["archive_sha256"], tree_sha256=digest("tree.json")), indent=2))
PY
cat "$pin/identity.json"
~~~

При несовпадении привязки остановиться. Целевые ветки сравнить с 30bff0ad и записать движение отдельно. TREE=PASS подтверждает совпадение всех 710 входов с R1. Приёмка R1 осталась незавершённой. Уточнение к первому отчёту по счётчику файлов — в списке с тем же SHA-256 ровно 21 путь (20 Python и один JS). В R2 изменены только три файла проверок.

## B. Независимые процессы в одноразовой VM

Передать только `candidate.tar` и приватный архив из R1 под именем `upgrade.tar.gz` (если сохранился) на носителе только для чтения. Если второго нет, вместо него допускается проверенный архив v0.2.0 как `baseline.tar.gz` для восстановления в C. Рабочие данные, прежние XML и журналы не переносить. Нужны абсолютные IN и TEST_PY с pytest 8.4.2, PyQt6, QtSvg и QtTest. Выполнять Bash от простого пользователя. При отсутствии архива B всё равно выполнить. Не смешивать Qt и фоновые потоки демона в одном процессе. Каждый XML, код возврата и подробный лог хранить отдельно. Не менять результат повтором.

~~~bash
set -euo pipefail
umask 077
ulimit -c 0
[[ $EUID != 0 && $IN = /* && $TEST_PY = /* && -x $TEST_PY ]]
out=$(mktemp -d /tmp/xgw.XXXXXXXX)
(cd "$IN" && printf '%s  candidate.tar\n' a30fbd13a239743d00f44550bc88daf8c8a80ec4ff23c5454e04982aae775101 | sha256sum --strict -c -)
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
expected = set("promotion dashboard daemon access archive gui_qt gui_pool_replies vpn_ui_sidebar gui_listing gui_server_data reality engine generator panel cli_commands hotpath_optimizations".split())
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
if len(seen) != 878 or suites.get("access", {}).get("total") != 26 or suites.get("archive", {}).get("total") != 73:
    errors.append("case_count")
print(json.dumps(dict(groups=suites, unique=len(seen), errors=errors, ok=not errors), indent=2))
sys.exit(int(bool(errors)))
PY
printf 'SUMMARY_RC=%s\n' "$summary_rc"
cat "$out/summary.json"
~~~

* В 13 прежних модулях ожидается 779 случаев. Включены все 778 прежних, в том числе четыре ранее проверенных отдельно в FOCUS, и одна новая проверка карты. Единственный `--deselect` компенсирован отдельным запуском promotion. Вместе с 26 случаями access и 73 archive ожидаются 878 уникальных успешных случаев в 16 процессах. Убедиться, что проверены все четыре прежних отказа. Пропуски, неожиданные числа и отсутствие XML не принимать за PASS.
* Зафиксировать отдельно PROMOTION и DAEMON. При превышении времени сохранить приватно весь вывод faulthandler и последнее имя случая. В отчёт включить только имена функций и номера строк проекта в вызывающем и рабочем потоках, фазу и длительность. Не включать локальные переменные и пути. При падении карты указать конкретный assert и обезличенные ожидаемое и полученное значения. Если отдельно всё прошло, написать, что тайм-аут не повторился в этих условиях. Причину R1 это само по себе не устанавливает.
* Для нового сценария проверяются 125 искусственных строк, 116 с метками, 8 ответов на границе срока, затем ноль через секунду при свежем снимке, один новый SLOW и повторное исключение после смены названия. Нельзя выбрать просроченный сервер или увидеть помеченный даже во «Все». Синтетическое сравнение 125 из 126 и 15 ответов проверяется независимо. HEALTH 235/235 из R1 сохраняется без повтора, код и контракты этой части не менялись.

## C. Проверка окна из архива R1

В той же VM после A и проверки candidate.tar выполнить независимо от результата тестов B. Не менять приватный оригинал. Предпочтителен уже сохранённый архив. Только при его отсутствии разрешено восстановить ровно те же байты из v0.2.0. Не использовать другие версии. При несовпадении SHA-256 или длины остановить C с FAIL. При отсутствии обоих входов отметить C=BLOCKED.

~~~bash
cd "$out/src"
expected=841f1a27fc1de1c62f83062b7a8ee99a5da53347990155b1a0ef915238fd2e91
file=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
archive="$IN/upgrade.tar.gz"
if [[ ! -f "$archive" && -f "$IN/baseline.tar.gz" ]]; then
    printf '%s  %s\n' ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "$IN/baseline.tar.gz" | sha256sum --strict -c -
    mkdir "$out/rebuild"
    tar -xf "$IN/candidate.tar" -C "$out/rebuild"
    env -i PATH=/usr/bin:/bin HOME="$out/home" LANG=C.UTF-8 \
        timeout -k 10s 5m /usr/bin/python3 -I -B "$out/rebuild/docs/helpers/release_repack.py" \
        --baseline "$IN/baseline.tar.gz" --output "$out/dist"
    (cd "$out/dist" && sha256sum --strict -c "$file.sha256")
    archive="$out/dist/$file"
fi
if [[ -f "$archive" ]]; then
    printf '%s  %s\n' "$expected" "$archive" | sha256sum --strict -c -
    test "$(stat -Lc %s "$archive")" = 2224423
    packed_rc=0
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" PYTHONPATH=.:src \
        timeout -k 15s 18m "$TEST_PY" -B -P -u -m docs.helpers.release_archive_gui \
        --archive "$archive" --sha256 "$expected" --output "$out/packed" \
        --recent-map-markers --subscription-choices >"$out/packed.log" 2>&1 || packed_rc=$?
    printf 'PACKED_RC=%s\n' "$packed_rc"
    cat "$out/packed.log"
else
    printf 'PACKED=BLOCKED MISSING_ARCHIVE\n'
fi
(cd "$out" && find . -maxdepth 2 -type f \( -name '*.log' -o -name '*.xml' \
    -o -name rc -o -name summary.json \) -print0 | sort -z | xargs -0r sha256sum >checks.sha256)
~~~

Сверить ARCHIVE, MANIFEST, PREFIX, PACKED_SIDEBAR_BYTES, PACKED_CATALOG_BYTES и PACKED_SUBSCRIPTION_BYTES. Нужны все восемь групп из временного префикса и подтверждение IMPORTS=INSTALLED_PREFIX в их логах. Базовые DEGRADED 4 и MOUSE_HANDOFF 3, RECENT_MAP 4+4, SUBSCRIPTION_COUNT 1+1, SUBSCRIPTION_MAP 1+1. Итого 19/19, offscreen 10 и X11 через Xvfb 9. При недоступности Xvfb или D-Bus записать BLOCKED и сохранить результаты доступных групп. Пустой лог или XML не доказывает выполнение. Сохранить приватно контрольные суммы, архив и свидетельства, выгрузить результаты перед штатным выключением одноразовой VM и подтвердить SHUTDOWN.

## D. Один отчёт

При любом исходе добавить в docs/thinkcentre-updates только `docs/reports/p0-subscription-label-guard-r2-2026-12-27-8cea3964.md` и одноимённый JSON одним коммитом с `[skip ci]`. В JSON перенести все поля identity.json на верхний уровень после успешной A. Отдельно указать фактический SHA-256 проверенного архива или null и способ получения. В обоих форматах дать полные SHA кандидата, родителя, ТЗ, карточки, бандла, candidate.tar и предыдущего отчёта, UTC, окружение, модель, исходы PIN, TREE, TARGET_HEADS, PROMOTION, DAEMON, DASHBOARD, REGRESSION, ARCHIVE, PACKED_GUI, SHUTDOWN и итог. Указать все RC, состав и числа каждой группы, четыре прежних падения, результат нового сценария, первый отказ каждой фазы и SHA-256 свидетельств. Отделить новые результаты от данных R1.

PASS требует точной привязки, TREE 710/710, всех 878/878 проверок B, точных байтов и 19/19 C, штатного выключения. Ошибка, тайм-аут теста или расхождение дают FAIL. Недоступный обязательный этап при отсутствии отказов даёт BLOCKED. Сохранить HOST_READY=BLOCKED, APPLY=SKIPPED, LIVE_RUSTDESK=NOT_RUN и LIVE_YOUTUBE=NOT_RUN. Никаких имён подписок, реальных серверов, адресов, путей машины, логов, XML, секретов, кадров, сырых снимков и бинарных вложений в публикации. Не менять код, планы, предыдущие отчёты или рабочую установку.
