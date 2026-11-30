# ThinkCentre · P0 · проверка артефактов CI для текущего кандидата

Кандидат `2ea62c766de9d64daa9ac22aa2c49b5ac319c145` проверяет счётчики строк и ветвей в `coverage.xml` и выводит абсолютные числа вместе с процентами. Прогоны с отсутствующими или недопустимыми счётчиками отклоняются. На ThinkCentre выполни один полный запуск того же скрипта, который использует workflow Ubuntu 24.04. [Прежний отчёт полного набора](https://github.com/1521572-lang/xgw/blob/deb9e187d329f899275b19511da0ddbeefb21987/docs/reports/2026-11-29T092704Z_unit-ci-ubuntu2404-r2.md) · [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/b85377936e2ab8bf876df3e822863e087e13e52f/docs/handoff/artifacts/xgw-p0-ci-coverage-evidence.bundle)

DeepSeek открывает терминал и самостоятельно запускает фазы. Доступ запрашивается, если фаза ограничена правами. Автоматическая очередь ещё не поддерживает полный Qt-набор с покрытием и временным системным юнитом. Для неё нужна регистрация отдельной фазы. Используй сеанс исполнителя. Итог ThinkCentre засчитывается для общего скрипта CI. Проверка workflow на GitHub-hosted runner остаётся открытой до публикации ветки с workflow.

## Подготовка

Выполняй блоки в одной оболочке Bash. Пакеты устанавливаются только во временное окружение. Для закрытого доступа к пакетам допустим доверенный локальный каталог колёс.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-ci-evidence.XXXXXXXX)
CODE=2ea62c766de9d64daa9ac22aa2c49b5ac319c145
ART=b85377936e2ab8bf876df3e822863e087e13e52f
STAGE=5a9a4539ffc0bcef57b59c9ad0dbc72300449246
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
APP=cb3a23785c8312582641643d6c24d79b4a5e7629
BUNDLE_HEAD=6d64537c76cde464486fbfbe9e962141d3d125d5
ref=refs/heads/feat/reproducible-proton-ui-and-manifest

git -C "$REPO" fetch --no-tags origin "$ART" "$STAGE"
git -C "$REPO" show "$STAGE:docs/handoff/artifacts/xgw-daemon-post-install-audit.bundle" >"$D/base.bundle"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p0-ci-coverage-evidence.bundle" >"$D/ci.bundle"
printf '%s  %s\n' '301f3f20506c386be422ee208defa4ab3f218a8ee56589c3223ba10da79810a3' "$D/base.bundle" \
    '4877a8fa5c268326bf9ed25dbc00550c8fbab7412ef4c5d1493f0caf51cfb20c' "$D/ci.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
git -C "$REPO" bundle verify "$D/base.bundle"
git -C "$REPO" fetch --no-tags "$D/base.bundle" "$ref"
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$BUNDLE_HEAD" ]]
git -C "$REPO" bundle verify "$D/ci.bundle"
git -C "$REPO" fetch --no-tags "$D/ci.bundle" "$ref"
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
git -C "$REPO" merge-base --is-ancestor "$APP" "$CODE"
mkdir "$D/tree" "$D/tmp"
git -C "$REPO" archive "$CODE" | tar -xf - -C "$D/tree"
printf 'PREP=PASS\nPRIVATE_ARTIFACTS=%s\n' "$D"

snapshot() {
    local unit result
    for unit in xgw.service xgw-xray.service xgw-singbox.service xgw-singbox-blue.service xgw-singbox-green.service; do
        result=$(timeout 5s systemctl show "$unit" -p LoadState -p ActiveState -p MainPID) ||
            [[ $result == *LoadState=not-found* ]] || return 1
        [[ $result == *LoadState=* && $result == *ActiveState=* && $result == *MainPID=* ]] || return 1
        printf '%s\n%s\n' "$unit" "$result"
    done
}
before=0
snapshot >"$D/before" || before=$?
set +e
~~~

## Контракты и общий набор

~~~bash
V="$D/env/bin/python"
deps=0
(
    set -e
    /usr/bin/python3 -m venv --system-site-packages "$D/env"
    timeout -k 5s 240s "$V" -m pip install --disable-pip-version-check -r "$D/tree/tests/requirements-ci.txt"
    "$V" -c 'import pytest, coverage; assert (pytest.__version__, coverage.__version__) == ("8.4.2", "7.10.7")'
) >"$D/deps.log" 2>&1 || deps=$?
printf 'DEPS_RC=%s\n' "$deps"

if [[ $deps == 0 ]]; then
    (
        cd "$D/tree" || exit 2
        env PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 3s 120s "$V" -B -P -m pytest \
            -o addopts= -p no:cacheprovider -q tests/test_acceptance_gate.py
    ) >"$D/contracts.log" 2>&1
    printf 'CONTRACTS_RC=%s\n' "$?"
else
    printf 'CONTRACTS=BLOCKED_ENV\n'
fi

if [[ $deps == 0 ]] && "$V" -c 'from PyQt6 import QtCore, QtSvg, QtTest, QtWidgets' &&
   command -v openssl >/dev/null && command -v ss >/dev/null &&
   (( $(df -Pk "$D" | awk 'END{print $4}') >= 2097152 )); then
    unit="xgw-ci-evidence-$(basename "$D" | cut -d. -f2)"
    unit_args=(--quiet --wait --pipe --collect --unit="$unit"
        --uid="$(id -u)" --gid="$(id -g)" --property=RuntimeMaxSec=55min
        --property=PrivateNetwork=yes --property=PrivateTmp=yes --property=NoNewPrivileges=yes
        --property=PrivateDevices=yes --property=ProtectSystem=strict --property=ProtectHome=tmpfs
        --property=CapabilityBoundingSet= --property=TemporaryFileSystem=/run
        --property='InaccessiblePaths=-/etc/xgw -/var/lib/xgw -/opt/xgw'
        --property="BindPaths=$D:/tmp/xgw-audit" --property=ReadWritePaths=/tmp/xgw-audit
        --working-directory=/tmp/xgw-audit/tree /usr/bin/env -i PATH=/usr/bin:/bin
        HOME=/tmp/xgw-audit TMPDIR=/tmp/xgw-audit/tmp
        /bin/bash tests/run_unit_ci.sh /tmp/xgw-audit/env/bin/python /tmp/xgw-audit/results)
    rc=0
    LC_ALL=C sudo -n systemd-run "${unit_args[@]}" >"$D/unit.log" 2>&1 || rc=$?
    printf 'UNIT_RC=%s\n' "$rc"
else
    printf 'UNIT=BLOCKED_ENV_OR_SPACE\n'
fi
~~~

Если `sudo -n` требует пароль, запроси его в окне исполнителя и повтори точную команду с теми же аргументами, только если первый вызов не создал юнит. После выполнения сверь поля и окончание временного юнита.

~~~bash
after=0
snapshot >"$D/after" || after=$?
if [[ $before != 0 || $after != 0 ]]; then
    printf 'HOST_FIELDS=BLOCKED\n'
elif cmp -s "$D/before" "$D/after"; then
    printf 'HOST_FIELDS=MATCH\n'
else
    printf 'HOST_FIELDS=DIFF\n'
fi
if [[ -n ${unit:-} ]]; then
    systemctl show "$unit.service" -p LoadState -p ActiveState
fi
~~~

## Критерии и публикация

Для `PASS` нужны успешные контракты и полный набор, пройденные тесты каждой из четырёх Qt-групп, оба XML и `HOST_FIELDS=MATCH`. Для покрытия приведи процент и абсолютные числа строк и ветвей из `LINE_COVERAGE_COUNTS` и `BRANCH_COVERAGE_COUNTS`. Отдельно укажи ожидаемые отказы на неверном типе XML, отсутствующих счётчиках, нулевом числе ветвей и невозможном покрытии свыше числа строк.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p0-ci-coverage-evidence.md` в `docs/thinkcentre-updates`. Укажи закреплённый SHA этой карточки, SHA кандидата и бандла, версии Ubuntu, Python, pytest, Qt, coverage, итоги `PREP / DEPS / CONTRACTS / UNIT / ARTIFACTS / HOST_FIELDS`, числа тестов и время. Если отдельная фаза заблокирована, включи результаты остальных. Сырые XML и журналы сохраняй в приватном каталоге ThinkCentre.
