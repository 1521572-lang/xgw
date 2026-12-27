# ThinkCentre · P0 · Выбор живых серверов подписок в окне XGW

**Flash · одно задание `p0-subscription-label-guard-2026-12-27-7db7985a` · 27 декабря 2026 года.**

Проверить число отвечающих серверов в Qt, исключение меток и очистку списка после обновления подписки. Сопоставить старый счётчик включённых строк с ответившими на одном снимке. Пример с 15 ответами из 126 в тесте искусственный. Реальное число определяется измерениями. Не ограничивать список числом 15, страной, ценой или названием провайдера.

[Отчёт R2](https://github.com/1521572-lang/xgw/blob/7def03878381cbbf53af8cbef1ee466a5a60b723/docs/reports/p1-subscription-health-watch-r2-2026-12-27-2f85e6b0.md) подтвердил исправление тестовых часов (221/221). Конец наблюдения DEGRADED 4/5, возраст отказа 47 с. Журнал обрезан. Проверки готовности не было. В этом задании изменены 11 поставляемых файлов. Архив b555e481 для прежнего состава исключён из очереди на установку. HOST_READY остаётся BLOCKED. Главная задача этого прохода — исправление выбора серверов и проверка новой сборки.

| Привязка | SHA |
|---|---|
| [Кандидат](https://github.com/1521572-lang/xgw/commit/7db7985abd5ec88cd90a7141daf05dfbc6f0e48a) | `7db7985abd5ec88cd90a7141daf05dfbc6f0e48a` |
| Родитель кандидата, диагностика | `f7ac940edf4b6f7480903725e021713568b730d8` |
| Основа двухкоммитного бандла | `2f85e6b0f7d6a1383cc0d92ae4a9754a0030a2c4` |
| Ref | `refs/heads/codex/subscription-label-guard-20261227` |
| SHA-256 бандла | `9c935006fc900078e68db9eb8b5185f03a793615463f1cd6f1e40b634bda690a` |
| candidate.tar | `382eedc5e256e31464ccba31190264a78337c00cd8ee6d242e60b4d600c2eee7` |
| parent.tar | `c7e8ac39ddb3a8a132a7867a0bf2233bcfb456f3fc5b767ec3ad6f81e4270157` |
| base.tar | `907fb0f197e67bf148927357308bdbcd015d98bc53a0173dd67163cce81efff7` |
| Отчёт R2 и ТЗ | `7def03878381cbbf53af8cbef1ee466a5a60b723` / `8cd606f7a873818a6f13677023a439341a2d9da4` |

**Границы.** Хост используется только для работы с Git, приватных временных файлов и чтения в B. Без sudo, установки, изменений /opt, БД, конфигов, запуска GUI на шлюзе, логина, обращения к API, опроса провайдера, сетевых проб, ручной ротации и перезапусков. Не читать ключи, кэши тел подписок или сеансы. Проверки кода, сборка, Qt и локальная HTTP-панель только в одноразовой отключённой от сети Ubuntu 24.04 x86_64 с loopback. Не переносить туда рабочие данные. Не запускать строгий допуск старого архива. Окна установки нет. Один обезличенный отчёт при любом исходе.

## A. Привязка в полной копии Git

Из NEXT_STEP возьмите TASK_SHA и TASK_SHA256. Убедитесь, что отчёта с этим job_id ещё нет. Запишите UTC старта. Используйте Bash. Хеши кода и карточки относятся к разным веткам.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ ]]
task=$TASK_SHA
code=7db7985abd5ec88cd90a7141daf05dfbc6f0e48a
parent=f7ac940edf4b6f7480903725e021713568b730d8
base=2f85e6b0f7d6a1383cc0d92ae4a9754a0030a2c4
ref=refs/heads/codex/subscription-label-guard-20261227
prev=7def03878381cbbf53af8cbef1ee466a5a60b723
prior=8cd606f7a873818a6f13677023a439341a2d9da4
pair=docs/reports/p1-subscription-health-watch-r2-2026-12-27-2f85e6b0
card=docs/handoff/P0-SUBSCRIPTION-LABEL-GUARD-THINKCENTRE-2026-12-27.md
bundle=docs/handoff/artifacts/xgw-p0-subscription-label-guard.bundle
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
pin=$(mktemp -d /var/tmp/xgw-choices.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$base" "$target"
test "$(git rev-parse "$task^")" = "$prev"
test "$(git rev-parse "$prev^")" = 17742c4fd1775384971dc171b98ec09440a6edec
test "$(git rev-parse "$prev^^")" = "$prior"
for f in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$f")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$prior:docs/handoff/P1-SUBSCRIPTION-HEALTH-WATCH-R2-THINKCENTRE-2026-12-27.md" | sha256sum | grep -Fx 'a22a08002bd85daeaae9e15f39aa58fac1506df28e0ac3998fa9a18b088d73e8  -'
git show "$prior:docs/handoff/artifacts/xgw-p1-subscription-health-watch-r2.bundle" | sha256sum | grep -Fx '838d3855968e8722ff43c24884b065df2201edd214c4d55af88e73c58e60935f  -'
git show "$prev:$pair.md" | sha256sum | grep -Fx '5d5c352a22c010987e032f1b917d97488ea88c9057bacc92dfda791f9bd312b2  -'
git show "$prev:$pair.json" >"$pin/previous.json"
git show "$task:$bundle" >"$pin/code.bundle"
(cd "$pin" && sha256sum -c --strict - <<'PINS'
9c935006fc900078e68db9eb8b5185f03a793615463f1cd6f1e40b634bda690a  code.bundle
2217e16995eb43ca11f77879b90def560be020277db1c885932a525a2560bce2  previous.json
PINS
)
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git show -s --format=%P "$parent")" = "$base"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 | tee "$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
git -c tar.umask=0002 archive --format=tar "$base" | sha256sum | grep -Fx '907fb0f197e67bf148927357308bdbcd015d98bc53a0173dd67163cce81efff7  -'
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'c7e8ac39ddb3a8a132a7867a0bf2233bcfb456f3fc5b767ec3ad6f81e4270157  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$base" "$parent" -- "${ship[@]}"
git diff --exit-code "$target" "$code" -- packaging third_party .github/workflows/linux-release-provenance.yml
git diff --name-only "$base" "$code" >"$pin/files"
git diff --name-only "$base" "$code" -- "${ship[@]}" >"$pin/ship"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
(cd "$pin" && sha256sum --strict -c - <<'PINS'
382eedc5e256e31464ccba31190264a78337c00cd8ee6d242e60b4d600c2eee7  candidate.tar
7eb7ef40fab060ce30438086991c6dcd8610104f1e44d0f2b9b572fb4dc79bf0  files
968facf1cb38abfb1dde67e2c63b3b8780f0df13d5eb528934f7c60e73305fda  ship
485b0bc4689599dafbf8a6fe06c4928af64f6997099586f6a98ae85c3ed8cc06  names
PINS
)
mkdir "$pin/src"
tar -xf "$pin/candidate.tar" -C "$pin/src"
tree_rc=0
/usr/bin/python3 -I -B "$pin/src/docs/helpers/release_integration_preflight.py" \
    --repo "$(git rev-parse --show-toplevel)" --accepted "$base" --candidate "$code" \
    --target "$target" >"$pin/tree.json" || tree_rc=$?
# Состав намеренно изменился. Проверить точный список, одного RC=2 недостаточно.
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
assert old["candidate"] == base and old["task_sha"] == "8cd606f7a873818a6f13677023a439341a2d9da4"
assert old["card_sha256"] == "a22a08002bd85daeaae9e15f39aa58fac1506df28e0ac3998fa9a18b088d73e8" and old["bundle_sha256"] == "838d3855968e8722ff43c24884b065df2201edd214c4d55af88e73c58e60935f"
assert old["candidate_tar_sha256"] == "907fb0f197e67bf148927357308bdbcd015d98bc53a0173dd67163cce81efff7" and old["status"] == "BLOCKED"
assert old["contracts"]["passed"] == old["contracts"]["total"] == 221
assert old["prior_xml"]["previous_failures_now_pass"] == 24
assert old["observation"]["readings"] == 121 and not old["observation"]["start_fresh_check"]
assert old["rotation_delta"]["journal"]["status"] == "TRUNCATED"
assert old["readiness"]["runs"] == 0 and old["host_ready"]["status"] == "BLOCKED"
tree = json.loads(read("tree.json"))
assert tree["candidate"] == code and tree["accepted"] == base and tree["ok"] is False
assert tree["accepted_history"] == dict(target=base, target_only=0, candidate_only=2)
assert tree["targets"] == [dict(target="30bff0adb238e87b833bdc267fc7cb5741235d5e", target_only=0, candidate_only=57)]
delta = read("ship").decode().splitlines()
assert len(delta) == 11 and len(read("names").splitlines()) == 35
assert tree["release_inputs"] == dict(accepted_count=710, candidate_count=710,
    added=[], removed=[], changed=delta)
print(json.dumps(dict(schema=1, job_id="p0-subscription-label-guard-2026-12-27-7db7985a", task_sha=task,
    task_sha256=cs, card_sha256=cs, candidate=code, parent=parent, bundle_base=base,
    bundle_ref=ref, bundle_sha256=digest("code.bundle"), candidate_tar_sha256=digest("candidate.tar"),
    parent_tar_sha256="c7e8ac39ddb3a8a132a7867a0bf2233bcfb456f3fc5b767ec3ad6f81e4270157", base_tar_sha256="907fb0f197e67bf148927357308bdbcd015d98bc53a0173dd67163cce81efff7",
    prior_report_sha="7def03878381cbbf53af8cbef1ee466a5a60b723", prior_task_sha="8cd606f7a873818a6f13677023a439341a2d9da4",
    prior_report_md_sha256="5d5c352a22c010987e032f1b917d97488ea88c9057bacc92dfda791f9bd312b2", prior_report_json_sha256=digest("previous.json"),
    files_sha256=digest("files"), ship_sha256=digest("ship"), names_sha256=digest("names"),
    tree_sha256=digest("tree.json")), indent=2))
PY
cat "$pin/identity.json"
~~~

При неполной привязке остановитесь. Сравните две целевые ветки с 30bff0ad. Движение отметьте отдельно. TREE_DELTA=PASS означает точные 11 изменений из 710, поставка требует новой приёмки.

## B. Однократный подсчёт на ThinkCentre

Только обычный пользователь. Сопоставьте установленный код списка с базой, старым кандидатом и новым кодом. Сам факт совпадения файла не доказывает, что его загрузил существующий процесс. Если окно уже открыто и доступно визуально, зафиксируйте только режим фильтра и цифры счётчика. Не переключайте сервер и не меняйте фильтры.

~~~bash
for rev in "$target" "$base" "$code"; do
    git show "$rev:src/xgw/gui/listing.py" | sha256sum
done
sha256sum /opt/xgw/lib/xgw/gui/listing.py || echo INSTALLED_LIST=UNAVAILABLE
cd "$pin/src"
audit() {
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=.:src \
        /usr/bin/python3 -B -P -m docs.helpers.subscription_choices "$@"
}
audit >"$pin/applied.json" || echo APPLIED_ONLY=UNAVAILABLE
if [[ -n ${PANEL_STATE_JSON:-} && -r $PANEL_STATE_JSON && $PANEL_STATE_JSON = /* ]]; then
    audit --panel-stdin <"$PANEL_STATE_JSON" >"$pin/panel.json" || echo PANEL=UNAVAILABLE
else
    echo PANEL=NOT_AVAILABLE
fi
~~~

PANEL_STATE_JSON только при наличии ранее разрешённого приватного снимка /api/state. Не извлекайте его из браузера или сеанса. По умолчанию считайте только участников и запасные из /run/xgw/status.json. Это неполный охват. Не выдавайте число записей ядра за размер подписки. Если доступен снимок панели, сравните rows и enabled_before с пользовательским счётчиком. По возможности выделите нужную группу локально. Не публикуйте названия, отпечатки, порядок источников и исходные данные. При неоднозначности или отсутствии свежего снимка укажите COUNT_MATCH=UNCONFIRMED. Способ сравнения с другим клиентом неизвестен. Сравнение с ним не критерий прохождения.

Если сохранён приватный result.json от R2, задайте абсолютный PRIOR_OBSERVATION. Не получать его заново. Проверить, как часто HEALTHY сочетался с неполными измерениями и сборкой.

~~~bash
if [[ -n ${PRIOR_OBSERVATION:-} && -r $PRIOR_OBSERVATION && $PRIOR_OBSERVATION = /* ]]; then
    env -i PATH=/usr/bin:/bin PYTHONPATH=.:src /usr/bin/python3 -B -P - "$PRIOR_OBSERVATION" <<'PY'
import hashlib, json, sys
from pathlib import Path
from docs.helpers.release_health_watch import summarize_blockers
raw = Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest() == "606ba4570f3a1178d9410fc9149a67a6259a7e590edaefa04fd8b6520d4757fe"
rows = json.loads(raw)["samples"]
counts = summarize_blockers(rows)
assert len(rows) == 121 and counts["complete"]["readings"] == 30
assert counts["complete"]["changed_config"] == 7
assert counts["complete"]["unavailable"] == counts["complete"]["unmeasured"] == 2
assert counts["complete"]["assembly_not_idle"] == 7
print(json.dumps(counts, sort_keys=True))
PY
else
    echo PRIOR_OBSERVATION=NOT_AVAILABLE
fi
~~~

Счётчики причин могут пересекаться. Исторические снимки не дают допуска. Не повторять 20-минутное наблюдение на старом архиве. Отсутствие данных хоста не мешает C и D. Неверный хеш входа записать как FAIL и не использовать его.

## C. Изолированная проверка кода в VM

Передайте только candidate.tar, ship и names из A, а также подписанный архив v0.2.0 при наличии. Укажите абсолютный IN с этими файлами на носителе только для чтения и TEST_PY с PyQt6 и pytest. Раздел D можно выполнить независимо от C после сверки входов. Запретите внешнюю сеть, оставьте loopback. Не инсталлировать на шлюз, не запускать нативные интеграционные стенды из pytest. Совместимость с интерфейсом старой панели проверяется на фикстурах.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $IN = /* && $TEST_PY = /* ]]
out=$(mktemp -d /var/tmp/xgw-choice-guest.XXXXXXXX)
(cd "$IN" && sha256sum -c --strict - <<'PINS'
382eedc5e256e31464ccba31190264a78337c00cd8ee6d242e60b4d600c2eee7  candidate.tar
968facf1cb38abfb1dde67e2c63b3b8780f0df13d5eb528934f7c60e73305fda  ship
485b0bc4689599dafbf8a6fe06c4928af64f6997099586f6a98ae85c3ed8cc06  names
PINS
)
mkdir -p "$out"/{src,tmp,home,xdg}
tar -xf "$IN/candidate.tar" -C "$out/src"
cd "$out/src"
run_suite() {
    local name=$1 rc=0
    shift
    env -i HOME="$out/home" TMPDIR="$out/tmp" XDG_RUNTIME_DIR="$out/xdg" \
        PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 \
        timeout -k 15s 45m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$out/$name.xml" "$@" >"$out/$name.log" 2>&1 || rc=$?
    printf '%s rc=%s\n' "$name" "$rc" | tee -a "$out/rc"
    tail -1 "$out/$name.log"
}
run_suite FOCUS tests/test_subscription_access.py \
    tests/test_panel.py::test_current_feed_wins_over_old_core_but_incomplete_feed_can_fall_back \
    tests/test_panel.py::test_subscription_replies_require_fresh_health_and_exclude_old_labels \
    tests/test_daemon_main.py::test_label_during_partial_refresh_retires_old_pin_and_pending_config \
    tests/test_vpn_ui_dashboard.py::test_subscription_picker_never_counts_enabled_rows_as_live
run_suite HEALTH tests/test_release_health_watch.py tests/test_release_stable_health.py \
    tests/test_release_measured_health.py tests/test_release_systemd_recheck.py \
    tests/test_release_archive_window_readiness.py tests/test_rotation_journal.py
run_suite REGRESSION tests/test_gui_listing.py tests/test_gui_server_data.py \
    tests/test_gui_pool_replies.py tests/test_gui_qt.py tests/test_vpn_ui_sidebar.py \
    tests/test_vpn_ui_dashboard.py tests/test_reality.py tests/test_engine.py \
    tests/test_generator.py tests/test_daemon_main.py tests/test_panel.py \
    tests/test_cli_commands.py tests/test_hotpath_optimizations.py \
    --deselect tests/test_panel.py::test_current_feed_wins_over_old_core_but_incomplete_feed_can_fall_back \
    --deselect tests/test_panel.py::test_subscription_replies_require_fresh_health_and_exclude_old_labels \
    --deselect tests/test_daemon_main.py::test_label_during_partial_refresh_retires_old_pin_and_pending_config \
    --deselect tests/test_vpn_ui_dashboard.py::test_subscription_picker_never_counts_enabled_rows_as_live
(cd "$out" && sha256sum *.xml *.log rc >checks.sha256)
python3 -I -B - "$out" <<'PY'
from collections import Counter
from pathlib import Path
import sys, xml.etree.ElementTree as ET
out = Path(sys.argv[1])
for name in ("FOCUS", "HEALTH", "REGRESSION"):
    cases = ET.parse(out / (name + ".xml")).findall(".//testcase")
    groups = Counter(c.get("classname", "").split(".")[-1] for c in cases)
    statuses = Counter(next((k for k in ("error", "failure", "skipped")
                             if c.find(k) is not None), "passed") for c in cases)
    print(name, len(cases), dict(groups), dict(statuses))
PY
~~~

* FOCUS ожидает 30/30, из них 26 в test_subscription_access и четыре адресных случая. Обязательны Qt без пропуска, 126 записей и 125 включённых в синтетической подписке, 15 свежих ответов, затем 12 при изменении вердикта, метки и времени. В Qt проверяется также потеря связи и выдача только запрещённых меток. Пустой результат не должен возвращать весь список. Проверить «Все», «Отвечают», повторные отпечатки, цепочки, выбор устройств, ручное закрепление, устаревший снимок, предыдущую версию панели, неполное обновление и возврат исчезнувшей записи. Одинаковые отображаемые имена с разными параметрами не считать дублями автоматически.
* HEALTH ожидает 235/235, группы 48, 58, 38, 18, 53, 20. Обязательны переполнение 2000 записей, общая граница интервалов с двумя событиями в одну микросекунду, потеря данных при чтении, лимиты запросов и времени, отсутствие частичной статистики при ошибке, закрытый перечень источников применения без сырых сообщений. Только синтетический журнал.
* REGRESSION требует RC=0, отсутствия ошибок и отказов. Записать причины пропусков и четыре исключения, уже проверенные в FOCUS. Пропуск обязательного теста или недоступный PyQt6 блокирует приёмку. Не заменять первый результат повтором. Если в VM доступны ruff и node, отдельно записать результат `ruff check` изменённых Python-файлов и `node --check src/xgw/ui/app.js`. Если инструмента нет, отметить это без установки пакетов.

## D. Две временные сборки Linux в VM

Для репетиции используйте только прежний проверенный нативный компонент. Если нет исходного архива, укажите REPACK=BLOCKED. Расхождение хеша означает FAIL. Перепаковка не закрывает полную приёмку новой поставки.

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
print("FILES", len(new), "CHANGED", len(changed))
PY
~~~

Сохранить в закрытой области один экземпляр нового архива, его размер и SHA-256, контрольный файл и свидетельства. Завершить VM штатно и отметить SHUTDOWN. Не публиковать бинарные файлы и приватные материалы.

## E. Один отчёт

При любом исходе одним коммитом в docs/thinkcentre-updates добавить только `docs/reports/p0-subscription-label-guard-2026-12-27-7db7985a.md` и одноимённый JSON. Включить все поля identity.json на верхнем уровне, если привязка прошла. В обоих форматах указать полный SHA ТЗ, карточки, кандидата, родителя, основы, бандла и candidate.tar, UTC, модель, окружение, исходы PIN, TREE_DELTA, TARGET_HEADS, INSTALLED_LIST, COUNT_MATCH, APPLIED_ONLY, PANEL, PRIOR_OBSERVATION, FOCUS, HEALTH, REGRESSION, REPACK, SHUTDOWN. Указать RC, реальные числа, первый отказ по каждой фазе, хеши свидетельств и нового архива. Выводить только агрегаты. Не включать имена источников или узлов, теги, адреса, отпечатки, пути хоста, переменные окружения, профили, журналы, XML и снимки.

Итог PASS возможен при подтверждённой привязке, точном составе, успешных C и D и штатном завершении VM. COUNT_MATCH оценить независимо. Без доступа к полному снимку нельзя утверждать, что прежние цифры полностью объяснены. Дефект кода или расхождение — FAIL, недоступная обязательная фаза — BLOCKED. В любом случае HOST_READY=BLOCKED, APPLY=SKIPPED, LIVE_RUSTDESK и LIVE_YOUTUBE=NOT_RUN. Рабочий шлюз остаётся на прежней версии до отдельной приёмки, согласования и подготовки отката. Не менять планы, код и предыдущие отчёты.
