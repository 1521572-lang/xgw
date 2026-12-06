# ThinkCentre · R-05 · ограничения основного демона

Второй этап R-05. Сверьте UMask, фильтр системных вызовов и запрет одновременно записываемой и исполняемой памяти. Стенд использует настройки из xgw.service во временном юните и отдельном сетевом пространстве имён. [Отчёт загрузочного этапа](../reports/2026-12-06T004800Z_r05-boot-recovery.md) · [Код](https://github.com/1521572-lang/xgw/commit/7770657f12a10392aec5d755b606aa247c6b2ecf) · [Директивы systemd](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-r05-daemon-sandbox-2026-12-06-7770657f |
| Кандидат | 7770657f12a10392aec5d755b606aa247c6b2ecf |
| Родитель | 1ed3b8cb472d5041aae084a14bf6b74817b9b874 |
| Принятый предок загрузочного этапа | 239f1438367ab4d57124d21b8417f5d2d3ac4dd0 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/r05-daemon-sandbox-20261206 |
| SHA-256 бандла | 96b8d21028201cbe58d6df2f4ed1d9ef2c8461d095926eb0adc3e64329510e7b |

[Бандл](./artifacts/xgw-r05-daemon-sandbox.bundle)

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
work=$(mktemp -d /tmp/xgw-r05-daemon.XXXXXXXX)
git -C "$repo" fetch --no-tags origin "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r05-daemon-sandbox.bundle" \
    >"$work/code.bundle"
printf '%s  %s\n' 96b8d21028201cbe58d6df2f4ed1d9ef2c8461d095926eb0adc3e64329510e7b \
    "$work/code.bundle" | sha256sum -c -
git -C "$repo" bundle verify "$work/code.bundle"
git clone -q --bare --no-local "$repo" "$work/git"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r05-daemon-sandbox-20261206
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = 7770657f12a10392aec5d755b606aa247c6b2ecf
test "$(git -C "$work/git" rev-parse "$sha^")" = 1ed3b8cb472d5041aae084a14bf6b74817b9b874
git -C "$work/git" merge-base --is-ancestor 239f1438367ab4d57124d21b8417f5d2d3ac4dd0 "$sha"
mkdir "$work/source"
git -C "$work/git" archive "$sha" | tar -xf - -C "$work/source"
~~~

## B. Контракты

~~~bash
cd "$work/source"
"$TEST_PY" -B -m pytest --tb=short --basetemp="$work/pytest" \
    --junitxml="$work/contracts.xml" tests/test_install.py tests/test_build_release.py \
    tests/test_panel_ipc.py tests/test_zapret2_status_reader.py
~~~

## C. Изолированная служба

Для проверки нужен доступный Xray. Используйте уже проверенный установленный бинарник или задайте XGW_XRAY_BIN. Данные и копия бинарника помещаются в каталог на исполняемой файловой системе. Рабочие юниты используются только для чтения полей. При недоступной предпосылке отметьте DAEMON_SANDBOX=BLOCKED и сохраните результаты A и B.

~~~bash
xray=${XGW_XRAY_BIN:-/opt/xgw/xray/xray}
systemctl show xgw.service xgw-xray.service xgw-singbox.service -p ActiveState -p SubState \
    -p MainPID -p InvocationID >"$work/host-before.txt"
if sudo -n env TEST_PY="$TEST_PY" XGW_R05_SOURCE="$work/source" XGW_XRAY_BIN="$xray" \
    XGW_R05_LAB_DIR="${XGW_R05_LAB_DIR:-/opt}" \
    bash -se <<'ROOT' | tee "$work/sandbox.log"; then
set -euo pipefail
umask 077
lab=$(mktemp -d -- "$XGW_R05_LAB_DIR/xgw-r05-daemon.XXXXXXXX")
trap 'rm -rf -- "$lab"' EXIT
mount_opts=$(findmnt -no OPTIONS -T "$lab")
case ",$mount_opts," in
    *,noexec,*) printf '%s\n' 'DAEMON_SANDBOX=BLOCKED_NOEXEC'; exit 2 ;;
esac
test -x "$XGW_XRAY_BIN"
mkdir "$lab/source" "$lab/python"
cp -R "$XGW_R05_SOURCE/." "$lab/source/"
pytest_site=$("$TEST_PY" -B -c 'from pathlib import Path; import pytest; print(Path(pytest.__file__).resolve().parents[1])')
cp -R "$pytest_site/." "$lab/python/"
install -m 0755 "$XGW_XRAY_BIN" "$lab/xray"
cd "$lab/source"
PYTHONPATH="$lab/python" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 XGW_XRAY_BIN="$lab/xray" \
    /usr/bin/python3 -B -m pytest -p no:cacheprovider --basetemp="$lab/pytest" \
    tests/stand/test_stand_tailscale.py::test_service_sandbox_allows_what_the_daemon_does
ROOT
    sandbox_rc=0
else
    sandbox_rc=$?
fi
systemctl show xgw.service xgw-xray.service xgw-singbox.service -p ActiveState -p SubState \
    -p MainPID -p InvocationID >"$work/host-after.txt"
cmp "$work/host-before.txt" "$work/host-after.txt"
test "$sandbox_rc" -eq 0
~~~

## D. Отчёт

Публикуйте один обезличенный файл вида <UTC>_r05-daemon-sandbox.md в docs/reports/ на docs/thinkcentre-updates. Укажите SHA ТЗ и кандидата, версию ОС, systemd и Xray, исходы всех фаз и первую ошибку без приватных данных. Полные логи, JUnit и поля рабочих служб сохраняются локально.

| Фаза | Условие PASS |
|---|---|
| PIN | Сверены кандидат, родитель, принятый предок и SHA-256 бандла |
| CONTRACTS | Прошли проверка директив, контракты установщика, релиза и IPC. Укажите счётчики и причины пропусков |
| DAEMON_SANDBOX | В тестовой службе зафиксированы UMask 0077 и активный seccomp. Одновременная запись и исполнение памяти отклонены |
| DAEMON_COMPAT | Подтверждены отдельная сеть стенда, чтение /proc/PID/fd у тестового процесса, netlink, AF_PACKET, IPv6, TUN, nft, ip_forward, Unix-сокет, runuser и запуск Xray для проверки конфига |
| HOST_FIELDS | Поля трёх рабочих служб совпали до и после фазы C |
