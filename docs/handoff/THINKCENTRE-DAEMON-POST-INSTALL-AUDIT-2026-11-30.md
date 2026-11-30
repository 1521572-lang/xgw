# ThinkCentre · проверка полного комплекта после установки XGW

Рабочий `cb3a23785c8312582641643d6c24d79b4a5e7629` установлен, контрольный перезапуск принят. Установщик завершился за 60 с. Контрольный перезапуск занял 2,169 с, штатная остановка по журналу прежней активации — 1,833 с. Шлюз восстановился, PID Xray сохранился. Строка версии осталась `0.2.0`, поэтому ревизию подтверждаем по составу и хэшам файлов. Это ТЗ подтверждает полный установленный комплект, файлы systemd, состояние уже загруженных юнитов и обновление статуса демона. Оно заменяет прежнюю проверку состава до установки. [Отчёт рабочего окна](https://github.com/1521572-lang/xgw/blob/ed5914ea352ff102cf36c5db2630e26e3d42f6d0/docs/reports/2026-11-30T095518Z_daemon-live-shutdown.md) · [Бандл помощника](https://github.com/1521572-lang/xgw/blob/5a9a4539ffc0bcef57b59c9ad0dbc72300449246/docs/handoff/artifacts/xgw-daemon-post-install-audit.bundle)

DeepSeek самостоятельно выполняет проверки на ThinkCentre с Ubuntu 24.04 LTS и запрашивает доступ, если терминал недоступен. На работающем шлюзе используются только команды чтения, один ограниченный HTTPS-запрос через действующий прокси и временный каталог. Полная установка и контрольный перезапуск уже приняты.

## Подготовка двух комплектов

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-post-install.XXXXXXXX)
ART=5a9a4539ffc0bcef57b59c9ad0dbc72300449246
HELPER=6d64537c76cde464486fbfbe9e962141d3d125d5
BASE=08f21e2e09d0c9dbd6bde2369289e33fdaff0fc4
APP=cb3a23785c8312582641643d6c24d79b4a5e7629
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-daemon-post-install-audit.bundle" >"$D/code.bundle"
printf '%s  %s\n' '301f3f20506c386be422ee208defa4ab3f218a8ee56589c3223ba10da79810a3' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e '9e4c025^{commit}' ||
    git -C "$REPO" fetch --no-tags origin 9e4c025efb5404086ae601f3dc535a9e881521dd
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$HELPER" ]]
mkdir "$D/old" "$D/new" "$D/test" "$D/tmp"
for pair in "old:$BASE" "new:$APP"; do
    label=${pair%:*}
    revision=${pair#*:}
    git -C "$REPO" archive "$revision" src packaging third_party vpn_ui README.md pyproject.toml config.example.toml |
        tar -xf - -C "$D/$label"
    /usr/bin/python3 -I -B - "$D/$label" "$D/$label-payload" <<'PY'
import runpy
import sys
from pathlib import Path

root, target = map(Path, sys.argv[1:])
runpy.run_path(str(root / "packaging/build_release.py"))["stage_sources"](root, target)
PY
done
git -C "$REPO" archive "$HELPER" src tests docs/helpers pyproject.toml |
    tar -xf - -C "$D/test"
printf 'PREP=PASS\nPRIVATE_ARTIFACTS=%s\n' "$D"
set +e
~~~

Каждый комплект формируется собственным манифестом из закреплённой ревизии. Для проверки используются только временные деревья.

## Установленные файлы и загруженные юниты

~~~bash
(
    cd "$D/test" || exit 2
    env PYTHONPATH=.:src:tests XGW_ROOT="$D/test-root" TMPDIR="$D/tmp" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 4s 4m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q \
        tests/test_install_code_readiness.py tests/test_install_code_live.py tests/test_install_code_runtime.py
) >"$D/contracts.log" 2>&1
printf 'CONTRACTS_RC=%s\n' "$?"
tail -n 6 "$D/contracts.log"

/usr/bin/python3 -I -B - "$D/new-payload/src" >"$D/units.list" <<'PY'
import sys
sys.path.insert(0, sys.argv[1])
from xgw.install import UNIT_FILES
print("\n".join(UNIT_FILES))
PY
units_rc=$?
printf 'DECLARED_UNITS_RC=%s\n' "$units_rc"
if [[ $units_rc == 0 && -s "$D/units.list" ]]; then
    args=()
    while IFS= read -r unit; do args+=(--unit "$unit"); done <"$D/units.list"
    /usr/bin/python3 -I -B "$D/test/docs/helpers/install_code_readiness.py" \
        "$D/old-payload" "$D/new-payload" --root / "${args[@]}" \
        >"$D/attest.json" 2>"$D/attest.err"
    attest=$?
    printf 'ATTEST_RC=%s\n' "$attest"
    if [[ $attest == 0 ]]; then cat "$D/attest.json"; fi
fi
timeout 10s systemctl show \
    xgw.service xgw-xray.service xgw-core-recover@xray.service xgw-panel-read.socket \
    -p Id -p ActiveState -p Result -p FragmentPath -p NeedDaemonReload -p DropInPaths >"$D/manager"
printf 'MANAGER_RC=%s\n' "$?"
~~~

Для файлов ожидаются `state=CANDIDATE`, `expected=627` и `matched_candidate=627` при нулевых `missing/extra/drift`. В `registered_units` ожидаются 10 совпадений по списку установщика и пустые `missing/modified`. Код 0 помощника означает, что сравнение выполнено. Итог `ATTEST` определяется этими полями. Для каждого из четырёх юнитов в `MANAGER` укажи состояние, результат, совпадение пути с установленным файлом, `NeedDaemonReload` и наличие drop-in. Для экземпляра восстановления ожидаемый файл — `xgw-core-recover@.service`, состояние может быть неактивным после успешного завершения. При переопределении или `NeedDaemonReload=yes` зафиксируй расхождение и продолжи остальные проверки. [Свойства юнитов systemd 255](https://github.com/systemd/systemd/blob/v255/src/core/dbus-unit.c)

## Контроль работающего процесса

Выполни в той же оболочке после подготовки. Команды сохраняют выходы отдельно. Ошибка чтения в одной фазе оставляет результаты остальных доступными. При ограничении доступа сначала запроси доступ к конкретному чтению. Если получить его нельзя, укажи `BLOCKED_ACCESS` для затронутой фазы.

~~~bash
run_check() {
    local name=$1 rc=0
    shift
    "$@" >"$D/$name.log" 2>"$D/$name.err" || rc=$?
    printf '%s_RC=%s\n' "$name" "$rc"
}

runtime_reader="$D/test/docs/helpers/install_code_runtime.py"
run_check RUNTIME_BEFORE timeout 40s /usr/bin/python3 -I -B "$runtime_reader" runtime
run_check SETTINGS_BEFORE timeout 15s /usr/bin/python3 -I -B "$runtime_reader" settings

run_check STATUS env PYTHONPATH="$D/test:$D/test/src" \
    timeout -k 5s 4m /usr/bin/python3 -B -P - <<'PY'
import json
import time
from pathlib import Path

from docs.helpers.install_code_live import units

path = Path("/run/xgw/status.json")

def read_status():
    data = json.loads(path.read_bytes())
    if not (data["daemon"] is True and data["xray"]["ok"] is True
            and data["pending_restart"] is False
            and 0 <= time.time() - data["updated"] <= 180):
        raise SystemExit("STATUS=FAIL_UNREADY")
    return data["updated"]

before = read_status()
units_before = units()
deadline = time.monotonic() + 180
while time.monotonic() < deadline:
    time.sleep(5)
    if read_status() > before:
        break
else:
    raise SystemExit("STATUS=FAIL_NOT_ADVANCING")

if units() != units_before:
    raise SystemExit("STATUS=FAIL_UNIT_CHANGED")
print("STATUS=PASS UPDATED_ADVANCED=YES UNIT_FIELDS=MATCH")
PY

run_check RUNTIME_AFTER timeout 40s /usr/bin/python3 -I -B "$runtime_reader" runtime
run_check SETTINGS_AFTER timeout 15s /usr/bin/python3 -I -B "$runtime_reader" settings

run_check HTTPS env PYTHONPATH="$D/test:$D/test/src" \
    timeout -k 3s 25s /usr/bin/python3 -B -P - <<'PY'
import tomllib
from pathlib import Path

from docs.helpers.install_code_live import https

with Path("/etc/xgw/config.toml").open("rb") as config:
    port = tomllib.load(config).get("xray", {}).get("http_port", 10809)
if type(port) is not int or not 1 <= port <= 65535:
    raise SystemExit("HTTPS=FAIL_INVALID_PORT")
https(port)
PY

run_check SQLITE timeout -k 3s 25s /usr/bin/python3 -I -B - <<'PY'
import sqlite3
from contextlib import closing

with closing(sqlite3.connect("file:/var/lib/xgw/state.db?mode=ro", uri=True, timeout=5)) as db:
    if db.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
        raise SystemExit("SQLITE=FAIL_QUICK_CHECK")
print("SQLITE=PASS QUICK_CHECK=OK")
PY
~~~

Сравни `RUNTIME_BEFORE.log` с `RUNTIME_AFTER.log` и `SETTINGS_BEFORE.log` с `SETTINGS_AFTER.log` только при нулевых кодах соответствующих команд. `RUNTIME=PASS` означает совпадение слота и порта при здоровом состоянии служб. `SETTINGS=PASS` означает совпадение снимков настроек. Публикуй только итог сравнения и имя слота. В `STATUS` зафиксируй обновление времени и сохранение полей служб. В `HTTPS` укажи код ответа, в `SQLITE` — результат `quick_check`. При ненулевом коде смотри отдельный файл `.err` и приводи только обезличенную причину.

Проверка прежнего InvocationID дополнительная. Если он сохранён приватно, сверь одну строку `complete` прежней активации и запиши длительность и число фаз. Если ID недоступен, укажи `OLD_JOURNAL=NOT_RUN`. Первичный замер уже принят предыдущим отчётом.

## Отчёт

При любом исходе DeepSeek публикует один обезличенный Markdown в `docs/reports/` ветки `docs/thinkcentre-updates` с суффиксом `_daemon-post-install-audit.md`. Укажи SHA карточки, помощника `6d64537c76cde464486fbfbe9e962141d3d125d5`, приложения `cb3a2378`, версии ОС и systemd, отдельные итоги `PREP`, `CONTRACTS`, `ATTEST`, `MANAGER`, `STATUS`, `RUNTIME`, `SETTINGS`, `HTTPS`, `SQLITE` и `OLD_JOURNAL`. Основные фазы получают `PASS`, `FAIL`, `BLOCKED` или `NOT_RUN` с причиной. Общий `PASS` требует прохождения всех основных фаз. В `ATTEST` укажи число совпадений по полному комплекту и управляемым юнитам. Рабочие хэши, PID, ID запусков, адреса и полное содержимое журналов оставь в приватной области.
