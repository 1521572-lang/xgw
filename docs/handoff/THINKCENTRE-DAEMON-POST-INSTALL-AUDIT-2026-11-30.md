# ThinkCentre · проверка полного комплекта после установки XGW

Рабочий `cb3a23785c8312582641643d6c24d79b4a5e7629` установлен, контрольный перезапуск принят. В опубликованном отчёте сверены три файла телеметрии, проверена одна запись старого запуска и восстановление. Это ТЗ подтверждает полный установленный комплект, файлы systemd, состояние уже загруженных юнитов и обновление статуса демона. Оно заменяет прежнюю проверку состава до установки. [Отчёт рабочего окна](https://github.com/1521572-lang/xgw/blob/ed5914ea352ff102cf36c5db2630e26e3d42f6d0/docs/reports/2026-11-30T095518Z_daemon-live-shutdown.md) · [Бандл помощника](https://github.com/1521572-lang/xgw/blob/5a9a4539ffc0bcef57b59c9ad0dbc72300449246/docs/handoff/artifacts/xgw-daemon-post-install-audit.bundle)

DeepSeek выполняет проверки в Ubuntu 24.04 LTS на ThinkCentre и запрашивает доступ к терминалу при необходимости. Используй только подготовку временных файлов и команды чтения. Проверка состояния шлюза идёт на уже установленном комплекте, дополнительных перезапусков для неё не требуется.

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

Для файлов ожидается `CANDIDATE` и 627 совпадений, нулевые `missing/extra/drift`. Отдельно сверь `registered_units` для списка установщика. У активных юнитов отметь совпадение источника загруженного файла, отсутствие потребности в перечитывании и наличие локальных drop-in. Укажи результат службы восстановления Xray. Если есть локальные переопределения, их содержимое оставь в приватном каталоге. [Свойства юнитов systemd 255](https://github.com/systemd/systemd/blob/v255/src/core/dbus-unit.c)

## Контроль работающего процесса

~~~bash
env PYTHONPATH="$D/test:$D/test/src" timeout -k 5s 4m /usr/bin/python3 -B -P - <<'PY'
import json
import sqlite3
import time
from pathlib import Path

from docs.helpers.install_code_live import https, units
from docs.helpers.install_code_runtime import runtime, settings

root = Path("/")
status = root / "run/xgw/status.json"
units_before = units()
settings_before = settings(root)
slot, port = runtime(root, time.time())
https(port)
before = json.loads(status.read_bytes())["updated"]
deadline = time.monotonic() + 180
while time.monotonic() < deadline:
    time.sleep(5)
    if json.loads(status.read_bytes())["updated"] > before:
        break
else:
    raise SystemExit("RUNTIME=BLOCKED_FRESHNESS")

new_slot, new_port = runtime(root, time.time())
assert (new_slot, new_port) == (slot, port)
assert settings(root) == settings_before
assert units() == units_before
https(port)
with sqlite3.connect("file:/var/lib/xgw/state.db?mode=ro", uri=True, timeout=5) as db:
    assert db.execute("PRAGMA quick_check").fetchall() == [("ok",)]
print(f"RUNTIME=PASS SLOT={slot} STATUS_ADVANCED=YES HOST_FIELDS=MATCH SQLITE=OK")
PY
printf 'RUNTIME_RC=%s\n' "$?"
~~~

Если доступ на чтение настроек или журнала ограничен, зафиксируй отдельный блокер. Для остальных фаз выполни доступные чтения. Из прошлого окна можно повторно прочитать прежний InvocationID только по уже сохранённому приватному значению. Проверить одну строку `complete` у прежнего запуска, записать длительность и число фаз. Если ID недоступен, используй сигнал `OLD_JOURNAL=NOT_RUN`. Первичный замер уже принят предыдущим отчётом.

## Отчёт

При любом исходе DeepSeek публикует один обезличенный Markdown в `docs/reports/` ветки `docs/thinkcentre-updates` с суффиксом `_daemon-post-install-audit.md`. Укажи SHA карточки, помощника `6d64537c76cde464486fbfbe9e962141d3d125d5`, приложения `cb3a2378`, версии ОС и systemd, итоги `PREP`, `CONTRACTS`, `ATTEST`, `MANAGER`, `RUNTIME` и `OLD_JOURNAL`. В `ATTEST` укажи число совпадений по полному комплекту и управляемым юнитам. Рабочие хэши, PID, ID запусков, адреса и полное содержимое журналов оставь в приватной области.
