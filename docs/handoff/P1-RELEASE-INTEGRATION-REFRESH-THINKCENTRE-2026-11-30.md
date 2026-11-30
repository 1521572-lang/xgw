# ThinkCentre · P1 · приёмка обновлённого кандидата поставки XGW

Кандидат `0459c7068b020204f4690cca0054ea0e05c31a53` сохраняет историю принятого пробного слияния и включает новые проверки установки, состояния демона, CI и файлов сборки. По отношению к текущей рабочей ветке слияние добавляет два исторических отчёта. В предыдущей приёмке `f123ae62` все три нативные сборки дали одинаковую пару. Новый контракт использует два разных архива и подтверждает саму блокировку второго писателя. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/073f808ae5c686b92d3569bfb167b24b7d152fe2/docs/reports/2026-11-30T125101Z_release-artifact-publication.md) · [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/0283e6e536bae1e6c878fad6df50a06d0d09fc4d/docs/handoff/artifacts/xgw-release-integration-refresh.bundle)

DeepSeek самостоятельно выполняет фазы в сеансе на ThinkCentre с Ubuntu 24.04 LTS amd64 и запрашивает доступ к терминалу или к конкретной команде при необходимости. Рабочий шлюз используется для чтения контрольных полей. Сборка, Qt и тесты работают с приватными временными каталогами. Для автоматической очереди нужна регистрация фаз сборки и полного CI. Запуск GitHub-hosted Actions отслеживается отдельно после согласованной публикации ветки с workflow.

## A · Получение и сверка дерева

Выполняй блоки в одной оболочке Bash. Если проверка ревизии или бандла не проходит, запиши причину и приложи исходы доступных контрольных чтений.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-release-refresh.XXXXXXXX)
CODE=0459c7068b020204f4690cca0054ea0e05c31a53
WORK=4929ab99ba6fef13c1c3fe7d9b1bf3bd1af6044c
PREVIOUS=3cdb09eee8942d54d95e535d7b7418d952e1918d
ART=0283e6e536bae1e6c878fad6df50a06d0d09fc4d
MAIN=71ba93b15a430460f275817ac41dc9cf373cbfef
INTEGRATION=43ae326c377d429704c7ff417c17ea8539504a14
STAGE=5a9a4539ffc0bcef57b59c9ad0dbc72300449246
COMMON=9e4c025efb5404086ae601f3dc535a9e881521dd
BASE_APP=cb3a23785c8312582641643d6c24d79b4a5e7629
git -C "$REPO" fetch --no-tags origin "$ART" "$STAGE"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-release-integration-refresh.bundle" >"$D/release.bundle"
printf '%s  %s\n' 'd618cc2d9ce673bf1d77dda094d5e3953668a7cde39e7ded027202fb7aba8b66' "$D/release.bundle" | sha256sum -c -
if ! git -C "$REPO" cat-file -e "$BASE_APP^{commit}"; then
    git -C "$REPO" show "$STAGE:docs/handoff/artifacts/xgw-daemon-post-install-audit.bundle" >"$D/base.bundle"
    printf '%s  %s\n' '301f3f20506c386be422ee208defa4ab3f218a8ee56589c3223ba10da79810a3' \
        "$D/base.bundle" | sha256sum -c -
    git -C "$REPO" cat-file -e "$COMMON^{commit}" || git -C "$REPO" fetch --no-tags origin "$COMMON"
    git -C "$REPO" bundle verify "$D/base.bundle"
    git -C "$REPO" fetch --no-tags "$D/base.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
    [[ $(git -C "$REPO" rev-parse FETCH_HEAD) == 6d64537c76cde464486fbfbe9e962141d3d125d5 ]]
fi
git -C "$REPO" bundle verify "$D/release.bundle"
git -C "$REPO" fetch --no-tags "$D/release.bundle" refs/heads/test/release-integration-20261130
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
for commit in "$WORK" "$PREVIOUS" "$MAIN" "$INTEGRATION"; do
    git -C "$REPO" merge-base --is-ancestor "$commit" "$CODE"
done
git -C "$REPO" diff --name-only "$WORK" "$CODE" >"$D/tree-diff"
printf '%s\n' docs/reports/2026-11-26T052503Z_flowseal-policy-scope.md \
    docs/reports/2026-11-26T052638Z_flowseal-policy-scope.md >"$D/expected"
cmp "$D/expected" "$D/tree-diff"
mkdir "$D/tree" "$D/home" "$D/tmp" "$D/unpacked"
git -C "$REPO" archive "$CODE" | tar -xf - -C "$D/tree"
printf 'GIT_TREE=PASS\nPRIVATE_ARTIFACTS=%s\n' "$D"

snapshot() {
    local svc info
    for svc in xgw.service xgw-xray.service xgw-singbox.service xgw-singbox-blue.service xgw-singbox-green.service; do
        info=$(timeout 5s systemctl show "$svc" -p LoadState -p ActiveState -p MainPID) ||
            [[ $info == *LoadState=not-found* ]] || return 1
        [[ $info == *LoadState=* && $info == *ActiveState=* && $info == *MainPID=* ]] || return 1
        printf '%s\n%s\n' "$svc" "$info"
    done
}
before=0
snapshot >"$D/before" || before=$?
set +e
~~~

## B · Контракты и проверка Linux-архива

Для контрактов и Qt можно задать `XGW_TEST_PYTHON`. Для полного CI ниже создаётся отдельное окружение с закреплёнными зависимостями. При недоступности Qt или toolchain выполни независимые проверки и укажи блокер.

~~~bash
cd "$D/tree" || exit 2
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
env HOME="$D/home" TMPDIR="$D/tmp" XGW_ROOT="$D/contracts-root" PYTHONPATH=.:src:tests \
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 5s 6m "$TEST_PY" -B -P -m pytest \
    -o addopts= -p no:cacheprovider -q --tb=short --junitxml="$D/contracts.xml" \
    tests/test_build_release.py tests/test_zapret2_bundle.py tests/test_acceptance_gate.py \
    >"$D/contracts.log" 2>&1
printf 'CONTRACTS_RC=%s\n' "$?"

archive_ok=0
if command -v cc >/dev/null && command -v make >/dev/null &&
   pkg-config --exists lua5.4 libnetfilter_queue libnfnetlink libmnl zlib; then
    build=0
    env HOME="$D/home" TMPDIR="$D/tmp" timeout -k 10s 8m /usr/bin/python3 -I -B \
        packaging/build_release.py --output "$D/dist" >"$D/build.log" 2>&1 || build=$?
    printf 'BUILD_RC=%s\n' "$build"
    archives=("$D"/dist/*.tar.gz)
    if [[ $build == 0 && ${#archives[@]} == 1 && -f ${archives[0]} ]] &&
       (cd "$D/dist" && sha256sum -c ./*.sha256) &&
       tar -xzf "${archives[0]}" -C "$D/unpacked"; then
        (
            cd "$D/unpacked/xgw" || exit 2
            /usr/bin/python3 -I -B - <<'PY'
import sys
from pathlib import Path

root = Path.cwd()
sys.path.insert(0, str(root / "src"))
from xgw import zapret2_bundle
from xgw.gui import bundle

ui = root / "vpn_ui"
expected = set(bundle.source_files(ui))
actual = {path.relative_to(ui) for path in ui.rglob("*") if path.is_file()}
if actual != expected:
    raise SystemExit("PROTON_MANIFEST_MISMATCH")
zapret2_bundle.validate(root / zapret2_bundle.RELATIVE)
print("PROTON_MANIFEST", len(expected), "NATIVE_BUNDLE=PASS")
PY
        ) && archive_ok=1
    fi
else
    printf 'BUILD=BLOCKED_TOOLCHAIN\n'
fi

if (( archive_ok )) && "$TEST_PY" -c 'import pytest; from PyQt6 import QtWidgets, QtSvg, QtTest'; then
    (
        set -e
        cd "$D/unpacked/xgw"
        [[ ! -e tests ]]
        cp -a "$D/tree/tests" tests
        env HOME="$D/home" XDG_CONFIG_HOME="$D/home/config" XDG_DATA_HOME="$D/home/data" \
            TMPDIR="$D/tmp" XGW_ROOT="$D/gui-root" PYTHONPATH=.:src:tests QT_QPA_PLATFORM=offscreen \
            XGW_UI_QT=PyQt6 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
            timeout -k 10s 10m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
            -q --tb=short --junitxml="$D/archive-gui.xml" tests/test_gui_qt.py \
            tests/test_vpn_ui_sidebar.py tests/test_vpn_ui_window.py tests/test_vpn_ui_map_visibility.py
    ) >"$D/archive-gui.log" 2>&1
    printf 'ARCHIVE_GUI_RC=%s\n' "$?"
else
    printf 'ARCHIVE_GUI=NOT_RUN\n'
fi
~~~

В `CONTRACTS` отдельно подтверди `test_publication_serializes_distinct_archives`, два отказа упаковки и проверку XML. Для `ARCHIVE_GUI` подсчитай прошедшие тесты каждой из четырёх групп из JUnit. Для `BUILD` укажи SHA-256, число файлов Proton и результат проверки встроенного комплекта.

## C · Полный CI того же кандидата

Запусти полный набор один раз в отдельном временном юните с теми же свойствами, что в принятой проверке покрытия. Python из фазы B может находиться вне песочницы, поэтому для C окружение создаётся под `D`.

~~~bash
V="$D/env/bin/python"
deps=0
(
    set -e
    /usr/bin/python3 -m venv --system-site-packages "$D/env"
    timeout -k 5s 240s "$V" -m pip install --disable-pip-version-check -r "$D/tree/tests/requirements-ci.txt"
    "$V" -c 'import pytest,coverage; from PyQt6 import QtWidgets,QtSvg,QtTest; assert (pytest.__version__,coverage.__version__)==("8.4.2","7.10.7")'
    command -v openssl >/dev/null && command -v ss >/dev/null
) >"$D/ci-deps.log" 2>&1 || deps=$?
printf 'CI_DEPS_RC=%s\n' "$deps"
if [[ $deps == 0 ]] && (( $(df -Pk "$D" | awk 'END{print $4}') >= 2097152 )); then
    unit="xgw-release-ci-$(basename "$D" | cut -d. -f2)"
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
    ci=0
    LC_ALL=C sudo -n systemd-run "${unit_args[@]}" >"$D/ci.log" 2>&1 || ci=$?
    printf 'CI_RC=%s\n' "$ci"
else
    printf 'CI=BLOCKED_ENV_OR_SPACE\n'
fi
~~~

Если точный вызов `sudo -n` требует пароль, запроси доступ в окне исполнителя. Повтори тот же вызов только после подтверждения, что первый юнит не был создан. В итогах отрази факт выгрузки юнита, оба XML, числа прошедших и пропущенных, выполнение четырёх Qt-групп и абсолютные счётчики покрытия. Сверь `snapshot >"$D/after"` с `"$D/before"`, если оба снимка прочитались успешно.

## Публикация результата

При любом исходе самостоятельно опубликуй один обезличенный `docs/reports/<UTC>_p1-release-integration-refresh.md` в ветке `docs/thinkcentre-updates`. Укажи полный SHA этой карточки, кандидата, бандла, версии Ubuntu, Python, Qt и компилятора. Отдельно перечисли `GIT_TREE / CONTRACTS / BUILD / ARCHIVE_GUI / CI / HOST_FIELDS`. Для `PASS` все фазы должны пройти, поля служб должны совпасть. При блокировке или сбое опубликуй доступные результаты и первую конкретную обезличенную ошибку. XML, журналы и архив хранятся приватно. Тег, GitHub Release и рабочая установка относятся к отдельному согласованию.
