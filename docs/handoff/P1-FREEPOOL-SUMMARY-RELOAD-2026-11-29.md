# ThinkCentre · P1 · сводка FreePool при перечитывании настроек

Проверить кандидат `49bdb4eb9a8a47c8877674b0f5ff4fa3ebb0e7e9` на Ubuntu 24.04 LTS. Фоновый поток сохраняет сводку в общем объекте FreePool. При перечитывании с прежней политикой завершившийся поток передаёт результат новому экземпляру демона. При смене региона или источника геоданных старая сводка снимается, результат предыдущего расчёта отбрасывается, свежий публикуется на следующем доступном шаге. В режиме off сводка отсутствует. Счётчики за сутки используют одну копию записей проверок. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/2c26d365a099dcb0de9932ce7ba0a67f0217659d/docs/handoff/artifacts/xgw-p1-freepool-summary-reload.bundle)

Flash сама выполняет один полный прогон с покрытием в отдельном непривилегированном юните и публикует один обезличенный отчёт. При необходимости запросить доступ к терминалу. Сначала использовать `sudo -n systemd-run`. Пароль запрашивать в окне, если его требует именно эта команда. Сценарии используют тестовые записи и отдельный каталог. Живой LAN, работающий пул и службы шлюза не привлекаются. [Базовая линия watchdog](https://github.com/1521572-lang/xgw/blob/0f97944b1324b8f175dae8f5ec532172f21a389f/docs/reports/2026-11-29T102941Z_p1-watchdog-failure-status.md)

## Подготовка

Выполнить блоки в одной оболочке Bash из полного клона обычной учётной записью. Для прогона требуется Ubuntu 24.04 LTS amd64, Python 3.12, системный PyQt6 с QtSvg, iproute2 и OpenSSL. Допустимо использовать доверенный каталог колёс через PIP_FIND_LINKS и PIP_NO_INDEX для установки pytest и coverage во временное окружение. При отсутствии Qt, доступа или места выполнить доступные проверки и зафиксировать конкретный блокер.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-audit.XXXXXXXX)
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=49bdb4eb9a8a47c8877674b0f5ff4fa3ebb0e7e9
ART=2c26d365a099dcb0de9932ce7ba0a67f0217659d
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-freepool-summary-reload.bundle" >"$D/code.bundle"
printf '%s  %s\n' '4814b68a8e0b9ca85de0ffaa0938aa681c7373d52662c968edf8f5bc22e24216' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
mkdir "$D"/{tree,tmp}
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

## Прогон общего скрипта

~~~bash
V="$D/env/bin/python"
if /usr/bin/python3 -m venv --system-site-packages "$D/env" &&
   timeout -k 5 240 "$V" -m pip install --disable-pip-version-check -r "$D/tree/tests/requirements-ci.txt" &&
   "$V" -c 'import pytest,coverage; from PyQt6 import QtWidgets,QtSvg,QtTest; assert pytest.__version__=="8.4.2" and coverage.__version__=="7.10.7"' &&
   command -v openssl >/dev/null && command -v ss >/dev/null; then
    echo PREP=PASS
    env_ok=1
else
    echo PREP=BLOCKED_DEPS
    env_ok=0
fi

bash -n "$D/tree/tests/run_unit_ci.sh"
if (( env_ok )) && (( $(df -Pk "$D" | awk 'END{print $4}') >= 2097152 )); then
    unit="xgw-fp-status-$(basename "$D" | cut -d. -f2)"
    unit_args=(--quiet --wait --pipe --collect --unit="$unit"
        --uid="$(id -u)" --gid="$(id -g)" --property=RuntimeMaxSec=55min
        --property=PrivateNetwork=yes --property=PrivateTmp=yes --property=NoNewPrivileges=yes
        --property=PrivateDevices=yes --property=ProtectSystem=strict --property=ProtectHome=tmpfs
        --property=CapabilityBoundingSet= --property=TemporaryFileSystem=/run
        --property='InaccessiblePaths=-/etc/xgw -/var/lib/xgw -/opt/xgw'
        --property="BindPaths=$D:/tmp/xgw-audit" --property=ReadWritePaths=/tmp/xgw-audit
        --working-directory=/tmp/xgw-audit/tree /usr/bin/env -i PATH=/usr/bin:/bin
        HOME=/tmp/xgw-audit TMPDIR=/tmp/xgw-audit/tmp
        /bin/bash tests/run_unit_ci.sh /tmp/xgw-audit/env/bin/python /tmp/xgw-audit/results
    )
    rc=0
    LC_ALL=C sudo -n systemd-run "${unit_args[@]}" >"$D/unit.log" 2>&1 || rc=$?
    if (( rc != 0 )) && grep -q '^sudo: a password is required$' "$D/unit.log"; then
        echo UNIT=BLOCKED_SUDO_PASSWORD
    else
        printf 'UNIT_RC=%s\n' "$rc"
        if systemctl is-active --quiet "$unit.service"; then echo UNIT_ACTIVE; else echo UNIT_INACTIVE; fi
        tail -n 16 "$D/unit.log"
    fi
else
    echo UNIT=BLOCKED_DEPS_OR_SPACE
fi

if fields >"$D/after" && [[ -s $D/before ]] && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

При `UNIT=BLOCKED_SUDO_PASSWORD` запросить пароль в окне для той же команды. После получения доступа выполнить следующий блок и повторить сверку полей служб после выхода юнита. Для уже запущенного юнита использовать исходные журналы и результаты. Блок ниже предназначен для случая, когда первый вызов остановился на запросе пароля.

~~~bash
rc=0
sudo systemd-run "${unit_args[@]}" >"$D/unit.log" 2>&1 || rc=$?
printf 'UNIT_RC=%s\n' "$rc"
~~~

## Сводка артефактов

~~~bash
/usr/bin/python3 -I -B - "$D/results" <<'PY'
import collections
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

root = Path(sys.argv[1])
for name in ("junit.xml", "coverage.xml"):
    path = root / name
    try:
        report = ET.parse(path).getroot()
    except (OSError, ET.ParseError):
        print(name, "MISSING_OR_INVALID")
        continue
    if name == "junit.xml":
        outcomes = collections.Counter(
            next((child.tag for child in case if child.tag in ("failure", "error", "skipped")), "passed")
            for case in report.iter("testcase")
        )
        print("JUNIT", dict(outcomes), "TOTAL", sum(outcomes.values()))
    else:
        print("COVERAGE", {key: report.attrib.get(key) for key in (
            "lines-covered", "lines-valid", "branches-covered", "branches-valid",
            "line-rate", "branch-rate",
        )})
        print("COVERED_FILES", len(report.findall(".//class")))
PY
~~~

## Критерии отчёта

- Зафиксировать PREP, UNIT_RC и версии ОС, Python, SQLite, pytest, coverage, PyQt6 и Qt. Предыдущая базовая линия — 3434 прошедших и 42 ожидаемых пропуска. Ожидаются 3439 прошедших, 42 прежних пропуска и все четыре группы GUI.
- Из JUnit выделить четыре варианта `test_freepool_worker_publishes_only_for_compatible_reload` (`unrelated`, `region`, `geolocation`, `off`) и `test_summary_uses_one_candidate_snapshot_for_all_counters`. Первый проверяет передачу результата фонового потока при совместимых настройках, отбрасывание результата при изменившейся политике, публикацию свежего результата и отсутствие публикации в off. Второй проверяет единственное чтение записей для счётчиков туннелей, рукопожатий и расхода.
- Указать длительность, покрытие строк и ветвей, завершение временного юнита и совпадение полей штатных служб. JUnit, XML покрытия и журналы сохранить в частном каталоге. В GitHub публиковать только агрегаты и первый обезличенный отказ.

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
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p1-freepool-summary-reload.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P1 FreePool summary reload')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
