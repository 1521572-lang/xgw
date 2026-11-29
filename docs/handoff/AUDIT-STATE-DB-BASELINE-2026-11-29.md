# ThinkCentre · приёмка миграции state.db и базовый прогон после аудита

Цель — проверить исправление `2f60dcd` на копии рабочего журнала и измерить фактическое состояние тестов рабочей ветки. Аудиты описывали `43ae326` и pytest 7.4.4. Кандидат с исправлением и новым разделом `docs/plans/ROADMAP.md` — `5174394c0a994c624f47fd9f94bca5c020d3de86`. [Бандл исходников и плана](https://github.com/1521572-lang/xgw/blob/7cfb112664c8f144217b6e735d2860e692eb2037/docs/handoff/artifacts/xgw-audit-state-db-baseline.bundle)

Flash сама открывает терминал, получает нужный доступ и запускает фазы. Один обезличенный отчёт публикуется при любом исходе. Штатная база читается только через SQLite backup. Для всех записей используются временные копии. Полный pytest выполняется с отдельной сетью, каталогом пользователя и без привилегий. Настройки и службы шлюза остаются под управлением работающей версии. Если запрошенный доступ недоступен, отметить конкретную фазу BLOCKED, выполнить независимые фазы и опубликовать результат. Изменения кода по найденным ошибкам делает разработчик.

## Подготовка

Запускать блоки последовательно в одной оболочке Bash из полного клона репозитория обычным пользователем на ThinkCentre с Ubuntu 24.04 LTS amd64. Сохранить путь D приватно. Если требуется, запросить доступ к терминалу и sudo. Права sudo нужны только для штатной SQLite-копии и временного изолированного юнита. Базовые контракты доступны с правами обычного пользователя. Для приватного виртуального окружения использовать системные пакеты Qt, при отсутствии pytest ≥8 или PyQt6 установить их в это окружение. На закрытой машине использовать доверенный локальный каталог колёс через PIP_FIND_LINKS и PIP_NO_INDEX. При недоступности окружения выполнить группу DB с системным Python 3.12.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-audit.XXXXXXXX)
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=5174394c0a994c624f47fd9f94bca5c020d3de86
ART=7cfb112664c8f144217b6e735d2860e692eb2037
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-audit-state-db-baseline.bundle" >"$D/code.bundle"
printf '%s  %s\n' 'feb7bef18e30dd6be9c694c397a4f6b46030f9d3fab1056df83527b2a4d6beb9' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
mkdir "$D"/{tree,home,tmp,b2-home,b2-tmp}
git -C "$REPO" archive "$CODE" | tar -xf - -C "$D/tree"
fields() {
    local svc info
    for svc in xgw.service xgw-xray.service xgw-singbox.service xgw-singbox-blue.service xgw-singbox-green.service; do
        info=$(timeout 5 systemctl show "$svc" -p LoadState -p ActiveState -p MainPID) ||
            [[ "$info" == *LoadState=not-found* ]] || return 1
        [[ "$info" == *LoadState=* && "$info" == *ActiveState=* && "$info" == *MainPID=* ]] || return 1
        printf '%s\n%s\n' "$svc" "$info"
    done
}
fields >"$D/before" || echo HOST_BEFORE=UNKNOWN
~~~

## A · частная копия SQLite

Выполнить при наличии доступа. Копия учитывает WAL и согласована на уровне SQLite. Предельный размер 128 МиБ, предельное время чтения 40 с. При превышении границы зафиксировать BLOCKED и перейти к B. В тесте сверяются строки существующих таблиц XGW по исходным колонкам, контроль целостности, версия, повторное открытие и работа штатного интерфейса журнала. В отчёт включить только агрегаты. Для ранее неизвестной версии схемы остановить A и сообщить её номер.

~~~bash
db_phase() (
    set -e
    local copy
    copy=$(mktemp "$D/private.XXXXXXXX")
    trap 'rm -f -- "$copy" "$copy-wal" "$copy-shm" "$copy-journal"' EXIT
    sudo -n timeout -k 2 40 /usr/bin/python3 -I -B - >"$copy" <<'PY'
import sqlite3
import sys
from contextlib import closing

with closing(sqlite3.connect("file:/var/lib/xgw/state.db?mode=ro", uri=True, timeout=2)) as src:
    cap = 128 * 1024 * 1024
    page_size = src.execute("PRAGMA page_size").fetchone()[0]
    if src.execute("PRAGMA page_count").fetchone()[0] * page_size > cap:
        raise SystemExit("snapshot_size_limit")
    def progress(status, remaining, total):
        if total * page_size > cap:
            raise SystemExit("snapshot_size_limit")
    with closing(sqlite3.connect(":memory:")) as dst:
        src.backup(dst, pages=128, progress=progress, sleep=0.05)
        sys.stdout.buffer.write(dst.serialize())
PY
    cd "$D/tree"
    PYTHONPATH="$PWD/src" timeout -k 2 120 /usr/bin/python3 -P -B - "$copy" <<'PY'
import hashlib
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from xgw.store import Store, SCHEMA_VERSION

path = Path(sys.argv[1])
def values(db, columns):
    result = {}
    for table, names in columns.items():
        select = ", ".join('"' + n.replace('"', '""') + '"' for n in names)
        digest = hashlib.sha256()
        count = 0
        for row in db.execute(f'SELECT {select} FROM "{table}" ORDER BY rowid'):
            payload = repr(tuple(row)).encode()
            digest.update(len(payload).to_bytes(8, "big"))
            digest.update(payload)
            count += 1
        result[table] = count, digest.digest()
    return result

with closing(sqlite3.connect(path)) as db:
    assert db.execute("PRAGMA quick_check").fetchall() == [("ok",)]
    source_version = db.execute("PRAGMA user_version").fetchone()[0]
    print("SOURCE_VERSION", source_version, flush=True)
    columns = {}
    for table in ("meta", "nodes", "events", "scans", "scan_bodies", "usage"):
        names = [r[1] for r in db.execute(f'PRAGMA table_info("{table}")')]
        if names:
            columns[table] = names
    assert "scan_bodies" in columns
    before = values(db, columns)
for read_only in (False, False, True):
    with closing(Store(path, read_only=read_only)) as store:
        assert store.conn.execute("PRAGMA user_version").fetchone()[0] == SCHEMA_VERSION
        assert store.conn.execute("PRAGMA quick_check").fetchone()[0] == "ok"
        assert values(store.conn, columns) == before
        assert "by_purpose" in store.scan_bodies_24h(0)
print("COPY_ROWS_PRESERVED", len(before), "TABLES", sum(n for n, _ in before.values()), "ROWS")
PY
)
set +e
db_phase >"$D/db.log" 2>&1
db_rc=$?
set -e
printf 'DB_RC=%s\n' "$db_rc"
~~~

## B · контракты и полный базовый прогон

Сначала проверить окружение. При неудаче у одного шага прочитать приватный лог и отметить затронутую группу. В чистом виртуальном окружении pytest 8 и Qt используются только для проверки. Для B2 нужны sudo, 2 ГиБ свободного пространства и один временный юнит. При нехватке места выполнить B1. В B2 файлы хоста доступны только для чтения, каталоги XGW скрыты. Внешние ядра и привилегированные стенды в этот набор не входят.

~~~bash
V="$D/env/bin/python"
ENV_OK=0
if /usr/bin/python3 -m venv --system-site-packages "$D/env" >"$D/env.log" 2>&1; then
    if ! "$V" -c 'import pytest; assert int(pytest.__version__.split(".")[0]) >= 8'; then
        "$V" -m pip install --disable-pip-version-check 'pytest>=8,<9' >>"$D/env.log" 2>&1 || true
    fi
    if ! "$V" -c 'from PyQt6 import QtWidgets, QtSvg, QtTest'; then
        "$V" -m pip install --disable-pip-version-check PyQt6 >>"$D/env.log" 2>&1 || true
    fi
    if "$V" -c 'import sys,pytest; assert sys.version_info[:2]==(3,12) and int(pytest.__version__.split(".")[0])>=8; print(sys.version.split()[0],pytest.__version__)'; then
        ENV_OK=1
    fi
fi
if [[ $ENV_OK == 1 ]]; then
    (
        cd "$D/tree"
        env -i PATH=/usr/bin:/bin HOME="$D/home" TMPDIR="$D/tmp" XGW_ROOT="$D/b1-root" \
            PYTHONPATH="$PWD:$PWD/src:$PWD/tests" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
            QT_QPA_PLATFORM=offscreen timeout -k 5 360 "$V" -B -P -m pytest -o addopts= \
            -p no:cacheprovider -q --tb=short --junitxml="$D/b1.xml" tests/test_store.py \
            tests/test_freepool_backend.py::test_pool_rules_exist_only_with_the_pool_and_go_first tests/test_scan_pacing.py
    ) >"$D/b1.log" 2>&1 && echo B1=PASS || echo B1=FAIL
else
    echo B1=BLOCKED_ENV
fi
unit="xgw-audit-$(basename "$D" | cut -d. -f2)"
if [[ $ENV_OK == 1 ]] && "$V" -c 'from PyQt6 import QtWidgets,QtSvg,QtTest' &&
   (( $(df -Pk "$D" | awk 'END{print $4}') >= 2097152 )); then
    rc=0
    sudo -n systemd-run --quiet --wait --pipe --collect --unit="$unit" \
        --uid="$(id -u)" --gid="$(id -g)" --property=RuntimeMaxSec=45min \
        --property=PrivateNetwork=yes --property=PrivateTmp=yes --property=NoNewPrivileges=yes \
        --property=PrivateDevices=yes --property=ProtectSystem=strict --property=ProtectHome=tmpfs \
        --property=CapabilityBoundingSet= --property=TemporaryFileSystem=/run \
        --property='InaccessiblePaths=-/etc/xgw -/var/lib/xgw -/opt/xgw' \
        --property="BindPaths=$D:/tmp/xgw-audit" --property=ReadWritePaths=/tmp/xgw-audit \
        --working-directory=/tmp/xgw-audit/tree /usr/bin/env -i PATH=/usr/bin:/bin \
        HOME=/tmp/xgw-audit/b2-home TMPDIR=/tmp/xgw-audit/b2-tmp XGW_ROOT=/tmp/xgw-audit/b2-root \
        LANG=C.UTF-8 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        PYTHONPATH=.:src:tests /tmp/xgw-audit/env/bin/python -B -P -m pytest \
        -o addopts= -p no:cacheprovider -q --tb=short -rfE --durations=10 \
        --junitxml=/tmp/xgw-audit/b2.xml --ignore=tests/stand tests >"$D/b2.log" 2>&1 || rc=$?
    printf 'B2_RC=%s\n' "$rc"
    if systemctl is-active --quiet "$unit.service"; then echo UNIT_ACTIVE; else echo UNIT_INACTIVE; fi
else
    echo B2=BLOCKED_ENV_OR_SPACE
fi
if fields >"$D/after" && [[ -s $D/before ]] && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

Проверить полноту JUnit отдельно от кода процесса. Сводка показывает реально исполненные тесты для каждого семейства GUI и сохраняет имена отказов только в приватном каталоге.

~~~bash
if [[ -x $V ]]; then
    "$V" -c 'import sys,sqlite3,pytest; from PyQt6.QtCore import PYQT_VERSION_STR,qVersion; print(sys.version.split()[0],sqlite3.sqlite_version,pytest.__version__,PYQT_VERSION_STR,qVersion())' || echo VERSIONS=PARTIAL
fi
/usr/bin/python3 -I -B - "$D" <<'PY'
import collections
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

root = Path(sys.argv[1])
for phase in ("b1", "b2"):
    xml = root / (phase + ".xml")
    if not xml.is_file():
        print(phase, "NO_JUNIT")
        continue
    try:
        tree = ET.parse(xml)
    except ET.ParseError:
        print(phase, "INVALID_JUNIT")
        continue
    outcomes = collections.Counter()
    families = ("test_gui_qt", "test_vpn_ui_window", "test_vpn_ui_map_visibility", "test_vpn_ui_sidebar")
    executed = dict.fromkeys(families, 0)
    with (root / (phase + "-failures.private")).open("w", encoding="utf-8") as fp:
        for case in tree.iter("testcase"):
            name = case.get("classname", "")
            result = next((x.tag for x in case if x.tag in ("failure", "error", "skipped")), "passed")
            outcomes[result] += 1
            for family in families:
                if family in name.split(".") and result in ("passed", "failure"):
                    executed[family] += 1
            if result in ("failure", "error"):
                print(name, case.get("name"), result, file=fp)
    print(phase, dict(outcomes), "GUI_EXECUTED", executed)
PY
~~~

## Оценка и публикация

- **A** проходит при DB_RC=0, успешном quick_check, сохранении всех исходных строк и трёх повторных открытиях с ожидаемой версией. Причину отказа взять из приватного db.log. **B1** должен выполнить весь указанный набор. Отдельно указать проверку четырёх соединений, откат после ошибки ALTER и отказ базы будущей версии.
- **B2** привести код завершения, число passed/failed/error/skipped, версии Python, SQLite, pytest и Qt, длительность и длительные группы. Подтвердить по JUnit, что тесты встроенного Qt, Proton-карты и бокового списка действительно выполнялись. Пропуск GUI означает неполную приёмку. Отсутствие XML, авария коллекции или остановка по времени — INCOMPLETE. Отсутствие sudo/окружения — BLOCKED. Отдельно перечислить причины штатных пропусков живых тестов. Для каждого упавшего теста указать обезличенный nodeid и первую различающуюся проверку, классифицировать как CODE / EXPECTATION / ENV / UNKNOWN. Итог базового набора зелёный только при завершении без ошибок и падений с исполненными GUI-тестами.
- Указать SHA задания и кандидата, контрольные исходы фаз, видимых изменений в штатных юнитах и факт завершения временного юнита. При B2_RC отличном от нуля сначала установить, стартовал ли pytest. Сбой окружения отличается от падения теста. Для проверки эффекта миграции использовать только результат A/B1. Исходный снимок базы автоматически удаляется при выходе из A. XML, трассировки, пути, адреса, содержимое базы, имена пользователя и секреты в публикацию не включать.

## Автоматическая публикация

Flash публикует один обезличенный отчёт при любом исходе. Включить SHA карточки и кандидата, UTC, версии Ubuntu, Python и pytest, исходы фаз и агрегаты. Задать абсолютный путь к подготовленному Markdown в `REPORT_SRC`. Выполнить из полного клона XGW. При недостатке прав записи запросить доступ и повторить с тем же отчётом.

~~~bash
(
    set -euo pipefail
    umask 077
    [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
    ref=refs/heads/docs/thinkcentre-updates
    repo=$(git rev-parse --show-toplevel)
    pub=$(mktemp -d)
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_audit-state-db-baseline.md
    export GIT_INDEX_FILE="$pub/index"
    local_ref=refs/xgw-report/$(basename "$pub")
    cleanup() {
        git -C "$repo" update-ref -d "$local_ref"
        rm -f -- "$GIT_INDEX_FILE"
        rmdir -- "$pub"
    }
    trap cleanup EXIT
    blob=$(git -C "$repo" hash-object -w -- "$REPORT_SRC")
    for i in 1 2 3; do
        git -C "$repo" fetch --quiet --no-tags --no-write-fetch-head origin "$ref:$local_ref"
        tip=$(git -C "$repo" rev-parse "$local_ref")
        if prev=$(git -C "$repo" rev-parse --verify "$tip:$file" 2>/dev/null); then
            [[ $prev == "$blob" ]] || exit 1
            printf 'PUBLISHED %s %s\n' "$tip" "$file"
            exit 0
        fi
        git -C "$repo" read-tree "$tip"
        git -C "$repo" update-index --add --cacheinfo "100644,$blob,$file"
        tree=$(git -C "$repo" write-tree)
        commit=$(git -C "$repo" -c user.name='XGW acceptance' \
            -c user.email='1521572-lang@users.noreply.github.com' \
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre state database and unit baseline')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
