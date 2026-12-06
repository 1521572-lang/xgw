# ThinkCentre · R-05 · ограничения загрузочного восстановления ядер

Первый этап R-05 проверяет юнит xgw-core-recover@.service. Временный юнит применяет настройки кандидата и выполняет восстановление двух ядер на тестовых каталогах. CAP_NET_ADMIN оставлен для проверки TUN в отдельном сетевом пространстве имён. [Отчёт R‑16](../reports/2026-12-06T002000Z_r16-appapi-admission.md) · [Код](https://github.com/1521572-lang/xgw/commit/239f1438367ab4d57124d21b8417f5d2d3ac4dd0) · [Директивы systemd](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-r05-boot-recovery-2026-12-06-239f1438 |
| Кандидат | 239f1438367ab4d57124d21b8417f5d2d3ac4dd0 |
| Родитель | c4b3d6b8c4919f1c7f0d9e042ba3924fcd6a2d74 |
| Принятый предок R-16 | f4996ffb17501ce2cf02559da3279ff03368accb |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/r05-boot-recovery-20261206 |
| SHA-256 бандла | 4825aed9c9658aa8cb503a088366f33c532a475cdd6e762051250b9637c481c3 |

[Бандл](./artifacts/xgw-r05-boot-recovery.bundle)

## A. Закрепление

Задайте TASK_SHA из ссылки на это ТЗ и TEST_PY как абсолютный путь к Python 3.12 с pytest и тестовыми зависимостями XGW. Фазы A и B выполняются от обычного пользователя.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r05.XXXXXXXX)
git -C "$repo" fetch --no-tags origin "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r05-boot-recovery.bundle" \
    >"$work/code.bundle"
printf '%s  %s\n' 4825aed9c9658aa8cb503a088366f33c532a475cdd6e762051250b9637c481c3 \
    "$work/code.bundle" | sha256sum -c -
git -C "$repo" bundle verify "$work/code.bundle"
git clone -q --bare --no-local "$repo" "$work/git"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r05-boot-recovery-20261206
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = 239f1438367ab4d57124d21b8417f5d2d3ac4dd0
test "$(git -C "$work/git" rev-parse "$sha^")" = c4b3d6b8c4919f1c7f0d9e042ba3924fcd6a2d74
git -C "$work/git" merge-base --is-ancestor f4996ffb17501ce2cf02559da3279ff03368accb "$sha"
mkdir "$work/source"
git -C "$work/git" archive "$sha" | tar -xf - -C "$work/source"
~~~

## B. Контракты

~~~bash
cd "$work/source"
unset XGW_R05_HOST_NETNS
"$TEST_PY" -B -m pytest --tb=short --basetemp="$work/pytest" \
    --junitxml="$work/contracts.xml" tests/test_cores.py tests/test_install.py \
    tests/test_build_release.py
~~~

## C. Изолированная служба

Используйте проверенные бинарники Xray и sing-box. Подставить другие пути можно через XGW_R05_XRAY_BIN и XGW_R05_SINGBOX_BIN. Для файлов стенда используется каталог на исполняемой файловой системе, по умолчанию /opt. При отказе sudo или недоступности требуемого ядра зафиксируйте BOOT_SANDBOX=BLOCKED и сохраните фазы A и B. Штатные юниты используются только для чтения полей.

~~~bash
xray=${XGW_R05_XRAY_BIN:-/opt/xgw/xray/xray}
singbox=${XGW_R05_SINGBOX_BIN:-/opt/xgw/sing-box/sing-box}
systemctl show xgw-xray.service xgw-singbox.service -p ActiveState -p SubState \
    -p MainPID -p InvocationID >"$work/host-before.txt"
if sudo -n env TEST_PY="$TEST_PY" XGW_R05_SOURCE="$work/source" \
    XGW_R05_XRAY_BIN="$xray" XGW_R05_SINGBOX_BIN="$singbox" \
    XGW_R05_LAB_DIR="${XGW_R05_LAB_DIR:-/opt}" \
    bash -se <<'ROOT' | tee "$work/sandbox.log"; then
set -euo pipefail
umask 077
lab=$(mktemp -d -- "$XGW_R05_LAB_DIR/xgw-r05.XXXXXXXX")
trap 'rm -rf -- "$lab"' EXIT
mount_opts=$(findmnt -no OPTIONS -T "$lab")
case ",$mount_opts," in
    *,noexec,*) printf '%s\n' 'BOOT_SANDBOX=BLOCKED_NOEXEC'; exit 2 ;;
esac
test -x "$XGW_R05_XRAY_BIN"
test -x "$XGW_R05_SINGBOX_BIN"
mkdir "$lab/source" "$lab/python" "$lab/state"
cp -R "$XGW_R05_SOURCE/." "$lab/source/"
pytest_site=$("$TEST_PY" -B -c 'from pathlib import Path; import pytest; print(Path(pytest.__file__).resolve().parents[1])')
cp -R "$pytest_site/." "$lab/python/"
install -m 0755 "$XGW_R05_XRAY_BIN" "$lab/xray"
install -m 0755 "$XGW_R05_SINGBOX_BIN" "$lab/sing-box"
host_netns=$(stat -Lc '%i' /proc/self/ns/net)
mapfile -t props < <(awk \
    '/^(CapabilityBoundingSet|PrivateNetwork|PrivateTmp|NoNewPrivileges|UMask|ProtectSystem|TimeoutStartSec)=/ { print "--property=" $0 }' \
    "$lab/source/packaging/xgw-core-recover@.service")
test "${#props[@]}" -eq 7
systemd-run --quiet --collect --wait --pipe --service-type=oneshot \
    --unit="${lab##*/}.service" --working-directory="$lab/source" \
    "${props[@]}" --property="ReadWritePaths=$lab/state" \
    --setenv="PYTHONPATH=$lab/python" --setenv=PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    --setenv="XGW_R05_HOST_NETNS=$host_netns" --setenv="XGW_R05_XRAY_BIN=$lab/xray" \
    --setenv="XGW_R05_SINGBOX_BIN=$lab/sing-box" \
    /usr/bin/python3 -B -m pytest -p no:cacheprovider --basetemp="$lab/state/pytest" \
    tests/test_cores.py::test_boot_recovery_with_restricted_systemd_unit
ROOT
    sandbox_rc=0
else
    sandbox_rc=$?
fi
systemctl show xgw-xray.service xgw-singbox.service -p ActiveState -p SubState \
    -p MainPID -p InvocationID >"$work/host-after.txt"
cmp "$work/host-before.txt" "$work/host-after.txt"
test "$sandbox_rc" -eq 0
~~~

## D. Отчёт

В отчёте <UTC>_r05-boot-recovery.md в docs/reports/ на docs/thinkcentre-updates укажите SHA ТЗ и кандидата, версию ОС, systemd и бинарников, фактические исходы фаз и первую ошибку без приватных данных. Полные логи, JUnit и поля рабочей машины сохраните локально.

| Фаза | Условие PASS |
|---|---|
| PIN | Сверены кандидат, родитель, принятый предок и SHA-256 бандла |
| CONTRACTS | Прошли проверки восстановления, установки и состава релиза. Укажите число пройденных и пропущенных, включая четырёхвариантный стенд из фазы C |
| UNIT_POLICY | В тестовой службе зафиксированы UMask 0077, NoNewPrivs, только CAP_NET_ADMIN и отдельное сетевое пространство имён |
| BOOT_SANDBOX | Xray с TUN-конфигом и sing-box прошли фактическую проверку конфигурации в фазах activating и verified. Журнал обновления убран, ожидаемый комплект на месте, конфиг и штатные ядра сохранены |
| HOST_FIELDS | Поля штатных Xray и sing-box совпали до и после фазы C |
