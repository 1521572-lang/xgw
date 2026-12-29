# ThinkCentre · P1 · Число активных узлов после переноса серверов в «Мобильный интернет»

**Flash · задание `p1-mobile-live-counts-2026-12-29-9290d891` · 29 декабря 2026 года.**

[Отчёт установки R2](https://github.com/1521572-lang/xgw/blob/b24eb7be6c017abb104a6c5dc82431c687bab46b/docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.md) подтвердил HEALTHY, 3 участника, 58 запасных и 222 отключённых мобильных сервера. Два из прежних пяти участников ушли в мобильную группу. В строке «Узлов» остались 5 активных. Сводка последней сборки отстаёт от применённого состава, когда исключённые маршруты уже закрыты. Проверьте, что CLI, страница статуса и данные панели получают единые числа из одного снимка. Сохраните статистику разбора подписок.

**Границы.** Прогон только в отдельном временном дереве на ThinkCentre. Установка R2 завершена. Разрешение на неё использовано. Для сверки на рабочей машине разрешено только чтение состава установки, юнитов, комплекта и свежего status.json обычным пользователем. Не открывайте рабочие БД, конфигурации, подписки и копии состояния. Не запускайте установщик, перезапуск, откат, CLI шлюза, GUI, запросы панели, дополнительные пробы, CI или слияние. Без sudo, без изменения сети и без установки зависимостей. Не меняйте рабочие ветки и файлы шлюза. Временный каталог и все исходные данные оставьте приватными.

| Привязка | Значение |
|---|---|
| Кандидат | `9290d8911fec2ec980c533c20ce78b14cbc8f17f` |
| Родитель и основа бандла | `ef1021ee30ed00043e88d4d327949dbb5a099212` |
| Ref | `refs/heads/codex/mobile-live-counts-20261229` |
| SHA-256 бандла | `ba72a304ee9477c769b05d825acfc7f74dd8bacb4a2e93b31a1a80bda6c92273` |
| candidate.tar | `8173e5c743b24ac7e07da4700534765b939352ff0d73ce443b143850b8d9ae48` |
| parent.tar | `efc576840f0c533e69774a7f51d3828c72bddb10afd455ac0bdc0300656498bc` |
| Установка R2 | `b24eb7be6c017abb104a6c5dc82431c687bab46b` |
| Преддопуск R15 | `88ce3a55572c92d27548352baf4ac9191e796dcf` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| База v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |

## A. Привязка к опубликованным данным

В полной копии Git возьмите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. Перед началом убедитесь, что для job_id нет отчёта. Команды выполнять в одной сессии Bash. При нарушении привязки остановитесь и оформите отчёт.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=9290d8911fec2ec980c533c20ce78b14cbc8f17f
parent=ef1021ee30ed00043e88d4d327949dbb5a099212
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/mobile-live-counts-20261229
card=docs/handoff/P1-MOBILE-LIVE-COUNTS-THINKCENTRE-2026-12-29.md
bundle=docs/handoff/artifacts/xgw-p1-mobile-live-counts.bundle
pin=$(mktemp -d /var/tmp/xgw-mobile-counts.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-mobile-live-counts-2026-12-29-9290d891' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-mobile-live-counts-2026-12-29-9290d891.{md,json})"
test "$(git rev-parse "$task^")" = b24eb7be6c017abb104a6c5dc82431c687bab46b
test "$(git rev-parse "$task^^")" = 88ce3a55572c92d27548352baf4ac9191e796dcf
test "$(git rev-parse "$task^^^")" = 63b725da0c7f9c613cb83c01994d4bba2e0cbe8c
test "$(git rev-parse "$task^^^^")" = 46941787a6e40eac1b5b39e6c545de0e0b947021
test "$(git rev-parse "$task^^^^^")" = 6ae180d775bc12a781b2e054f657c325ceb8b1e4
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "46941787a6e40eac1b5b39e6c545de0e0b947021:docs/handoff/P1-MOBILE-APPLY-R15-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'b422b706a27ae9d966780ce13d896ee1784d234bb7b2b4dd28bba89ef01c01f5  -'
git show "6ae180d775bc12a781b2e054f657c325ceb8b1e4:docs/handoff/P1-MOBILE-R2-BACKUP-WINDOW-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx '2a73c71de49d3dd587aea21ab122743f43cd412eb81e8958c508083b51feeb55  -'
git show "6ae180d775bc12a781b2e054f657c325ceb8b1e4:docs/handoff/artifacts/xgw-p1-mobile-r2-backup-window.bundle" | sha256sum | grep -Fx '226598ff41487fdec96c5b9a48da22a4e98ef3dfc2560ca1043d0af6b3318e98  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.md" | sha256sum | grep -Fx 'aafe3467d0a198b70a6fec67a1a424baef673e91cb2c515ab7f83119b48bd7f7  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx '6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2  -'
git show "88ce3a55572c92d27548352baf4ac9191e796dcf:docs/reports/p1-mobile-r2-backup-window-2026-12-29-ef1021ee.md" | sha256sum | grep -Fx '1f69d477e8395bcad03f7c28d1d08d75e19d518077cbf011c24b9c072addb2e3  -'
git show "88ce3a55572c92d27548352baf4ac9191e796dcf:docs/reports/p1-mobile-r2-backup-window-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx 'd14601b24ea183efff8d28f206542ecc9a89ffb84fac30fb20dacd4a442bab4d  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" >"$pin/installed.json"
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t83')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'src/xgw/watch/status.py\ntests/test_runtime.py')"
test "$(git diff --name-only "$parent" "$code" -- "${ship[@]}")" = src/xgw/watch/status.py
git diff --name-only "$target" "$parent" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 38
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
ba72a304ee9477c769b05d825acfc7f74dd8bacb4a2e93b31a1a80bda6c92273  code.bundle
8173e5c743b24ac7e07da4700534765b939352ff0d73ce443b143850b8d9ae48  candidate.tar
efc576840f0c533e69774a7f51d3828c72bddb10afd455ac0bdc0300656498bc  parent.tar
ebebc9481fe254834248c17e677257c64076fda7389334c3c1409c0305f06cc4  files
3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8  names
PINS
mkdir -m 700 parent candidate
tar -xf parent.tar -C parent
tar -xf candidate.tar -C candidate
~~~

## B. Воспроизведение и регрессия в изоляции

Используйте абсолютный путь TEST_PY к готовому Python с pytest. Скопируйте только новый файл тестов в временное дерево родителя. Ожидаются два падения на сравнении счётчиков в родителе и два успешных исхода в кандидате. Сохраните оба JUnit, сверяйте точные имена и строки падения. Ошибка загрузки, пропуск или падение в другом месте не подтверждают дефект.

~~~bash
set -euo pipefail
cd "$pin"
test "${TEST_PY:0:1}" = /
test -x "$TEST_PY"
mkdir -m 700 home tmp fixture-root
cp candidate/tests/test_runtime.py parent/tests/test_runtime.py
run_checks() (
    local tree=$1 stage=$2
    shift 2
    cd "$pin/$tree"
    env -i HOME="$pin/home" PATH=/usr/bin:/bin LANG=C.UTF-8 XGW_ROOT="$pin/fixture-root" \
        TMPDIR="$pin/tmp" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 10s 5m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$pin/$stage.xml" "$@" >"$pin/$stage.log" 2>&1
)
cases=(
    tests/test_runtime.py::test_status_summary_uses_applied_roles_after_mobile_retirement
    tests/test_runtime.py::test_status_summary_handles_empty_view_and_missing_history
)
before=0
run_checks parent before "${cases[@]}" || before=$?
after=0
run_checks candidate after "${cases[@]}" || after=$?
regression=0
run_checks candidate regression tests/test_runtime.py tests/test_subscription_access.py \
    tests/test_cli_commands.py::test_status_one_shot_when_daemon_is_not_running \
    tests/test_cli_commands.py::test_status_prefers_fresh_daemon_snapshot \
    tests/test_cli_commands.py::test_status_json_and_quota \
    tests/test_engine.py::test_summary_counts_what_was_dropped_and_merged \
    tests/test_daemon_main.py::test_mobile_groups_persist_after_refresh_and_revoke_stale_routes \
    tests/test_daemon_main.py::test_mobile_only_feed_cannot_reuse_old_pin_or_create_direct_route \
    tests/test_daemon_main.py::test_label_during_partial_refresh_retires_old_pin_and_pending_config \
    tests/test_notify_page.py::test_page_shows_the_probe_url_warning_the_node_summary_and_the_monthly_traffic \
    tests/test_panel.py::test_state_carries_the_probe_budget_the_node_summary_and_the_probe_url_warning \
    tests/test_panel.py::test_mobile_group_consent_and_aliases_across_subscriptions || regression=$?
printf 'BEFORE=%s AFTER=%s REGRESSION=%s\n' "$before" "$after" "$regression"
sha256sum before.xml after.xml regression.xml
~~~

Проверьте в before.log, что сохранённая сводка показывает 5/2 вместо 3/1 и 5/58 вместо 0/0. В after.xml и regression.xml нужны все выбранные проверки без отказов, ошибок и пропусков. Подтвердите сохранение исходной сводки в БД, полей dropped, duplicates и excluded, пустой сводки при отсутствии истории и согласованность строки CLI со списками. Для страницы статуса и панели сверяйте передачу полей nodes по штатным тестам. Отдельно укажите, какие проверки выполнялись на фикстурах.

## C. Сверка установленного R2 только на чтение

В отчёте установки поле confirmed_bundle_sha256 совпадает с базой v0.2.0. Поля archive_sha256 и apply_archive_sha256 указывают на R2. Установите, что именно было хешировано для confirmed_bundle_sha256, по доступным локальным материалам установки. При отсутствии доказательства укажите UNKNOWN. Различайте SHA-256 архива XGW и версию комплекта zapret2. Отдельно сравните установленное дерево с обоими архивами. Для сопоставления используйте родителя ef1021ee, который соответствует R2. Кандидат 9290d891 содержит новое изменение.

Задайте XGW_BASELINE_ARCHIVE и XGW_R2_ARCHIVE абсолютными путями к сохранённым архивам. При их отсутствии укажите BLOCKED по сверке файлов. Снимок прочитайте отдельно при доступности. При любом расхождении сохраните факт и завершите диагностику без вмешательства.

~~~bash
set -euo pipefail
cd "$pin/parent"
test "$(wc -c <"$XGW_BASELINE_ARCHIVE")" -eq 2210773
test "$(wc -c <"$XGW_R2_ARCHIVE")" -eq 2231692
mapfile -t changes <"$pin/names"
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$XGW_BASELINE_ARCHIVE" --previous-sha256 ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 \
    --archive "$XGW_R2_ARCHIVE" --sha256 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e \
    --source "$pin/parent" "${changes[@]}" | tee "$pin/delta.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=38' "$pin/delta.log"
PYTHONPATH=.:src /usr/bin/python3 -B -P - "$pin" "$XGW_BASELINE_ARCHIVE" "$XGW_R2_ARCHIVE" <<'PY' >"$pin/files.json"
import contextlib
import json
from pathlib import Path
import sys
from docs.helpers import install_code_readiness as files
from docs.helpers.release_archive_gui import prepare_archive
from xgw.install import UNIT_FILES

pin, old, new = map(Path, sys.argv[1:])
for name, archive, digest in (
    ("baseline", old, "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"),
    ("r2", new, "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e"),
):
    directory = pin / name
    directory.mkdir(mode=0o700)
    with contextlib.redirect_stdout(sys.stderr):
        prepare_archive(archive, digest, directory)
source = pin / "r2/xgw"
root = Path("/")
result = {
    "installed": files.readiness(pin / "baseline/xgw", source, root),
    "units": files.registered_units(source, root, list(UNIT_FILES)),
    "release_bundle": files.release_bundle_status(source, root),
}
print(json.dumps(result))
PY
~~~

В files.json сохраните только JSON. Сообщения ARCHIVE=PASS оставьте в закрытом логе. Ожидаются CANDIDATE, 636/636 совпадений с R2, 599 с базой, 37 изменённых файлов, 0 drift, missing и extra, 10/10 юнитов, VALID/MATCH для 1.0.9. Укажите факт соответствия и результат анализа поля confirmed_bundle_sha256 отдельно. Не пересоздавайте архив.

~~~bash
set -euo pipefail
cd "$pin/parent"
PYTHONPATH=src /usr/bin/python3 -B -P - <<'PY' >"$pin/snapshot-counts.json"
import json
from pathlib import Path
from xgw.paths import Paths
from xgw.watch.status import read_status

snapshot = read_status(Paths(root=Path("/")), max_age=180)
if snapshot is None or not all(isinstance(snapshot.get(k), list) for k in ("members", "spares")):
    print(json.dumps({"status": "BLOCKED"}))
else:
    nodes = snapshot.get("nodes")
    counts = {key: len(snapshot[key]) for key in ("members", "spares")}
    reported = {key: nodes.get(key) if isinstance(nodes, dict) else None for key in counts}
    print(json.dumps({"status": "OBSERVED", "state": snapshot.get("state"),
                      "actual": counts, "reported": reported, "match": counts == reported}))
PY
sha256sum "$pin/snapshot-counts.json"
~~~

Сопоставьте числа внутри одного снимка с отчётом установки. Если текущий состав уже изменился, зафиксируйте это. Не требуйте повторения 3/58 и не ждите ротации. Если сводка снова расходится, укажите, что это наблюдение на установленном R2. Оценку кандидата ведите по B.

## D. Один отчёт Flash

Опубликуйте `docs/reports/p1-mobile-live-counts-2026-12-29-9290d891.md` и одноимённый JSON одним коммитом с `[skip ci]` в `docs/thinkcentre-updates`. Укажите job_id, task_sha, task_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256, обе привязки R15 и UTC. Для PIN, BEFORE, AFTER, REGRESSION, ARCHIVE_DELTA, INSTALLED, BUNDLE_FIELD, SNAPSHOT и OVERALL укажите исход, RC, первый сбой, счётчики и SHA-256 доступных артефактов. Для BEFORE ставьте PASS только при двух ожидаемых падениях на старых числах. Для BUNDLE_FIELD укажите источник старого хеша или UNKNOWN. При недоступных данных укажите BLOCKED по соответствующей фазе. Разделите исход исправления и сверки на шлюзе. При отсутствии обязательных доказательств не ставьте общий PASS. Укажите APPLY=SKIPPED, update_started=false. Не публикуйте приватные пути, адреса, настройки, токены, имена узлов, полные снимки, сырые журналы и XML. Завершите работу после отчёта.
