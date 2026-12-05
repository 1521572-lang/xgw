# ThinkCentre · R-33 · отказ и восстановление Standalone

Проверка объединённого дерева с принятыми A1 и R-04 и новыми контрактами Standalone. Запуск watchdog проверяется на временном конфиге с имитацией состояний Xray и владельца очереди. Сервер событий принимает настоящий Unix-клиент. Проверка доверенных файлов читает владельцев и права на диске. Повтор системной фазы R-04 использует проверенный Xray на исполняемой файловой системе, как в диагностическом прогоне. [A1](../reports/2026-12-05T202300Z_a1-release-runtime.md) · [R‑04 R2](../reports/2026-12-05T203000Z_r04-shadow-isolation-r2.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p0-r33-standalone-contracts-2026-12-05-6b174d9e |
| Кандидат | 6b174d9e79da64843f3180914551fecb3d33e959 |
| Объединённый родитель | 850c2db7bbf62ff939df47da5550a5e4fc73e5ae |
| Принятые предки | e6b83a5e56f5aabdc108a6390db3a8c16b08982f и 294cee6fabdbb9af1e6d97cd7323815a66cf4a07 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка внутри бандла | refs/heads/test/r33-standalone-contracts-20261205 |
| SHA-256 бандла | 199bba055c056b610966369b38a32d5c6d821041f2546c7168f0b4b3f2e94b5e |

[Бандл](./artifacts/xgw-r33-standalone-contracts.bundle) · [Код](https://github.com/1521572-lang/xgw/commit/6b174d9e79da64843f3180914551fecb3d33e959)

## A. Закрепление

Задайте TASK_SHA из ссылки на это ТЗ и TEST_PY как абсолютный путь к Python с pytest. Фазы A и B выполняются от обычного пользователя. Привилегированные фазы выполняются отдельно, при отсутствии разрешённого sudo запишите BLOCKED и сохраните доступные результаты.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r33.XXXXXXXX)
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r33-standalone-contracts.bundle" \
    >"$work/code.bundle"
printf '%s  %s\n' 199bba055c056b610966369b38a32d5c6d821041f2546c7168f0b4b3f2e94b5e \
    "$work/code.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$repo" "$work/git"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r33-standalone-contracts-20261205
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = 6b174d9e79da64843f3180914551fecb3d33e959
test "$(git -C "$work/git" rev-parse "$sha^")" = 850c2db7bbf62ff939df47da5550a5e4fc73e5ae
git -C "$work/git" merge-base --is-ancestor e6b83a5e56f5aabdc108a6390db3a8c16b08982f "$sha"
git -C "$work/git" merge-base --is-ancestor 294cee6fabdbb9af1e6d97cd7323815a66cf4a07 "$sha"
mkdir "$work/source"
git -C "$work/git" archive "$sha" | tar -xf - -C "$work/source"
~~~

## B. Standalone, сокет и регрессии

~~~bash
cd "$work/source"
unset XGW_R33_TRUST_DIR XGW_TEST_SHADOW_NETNS
"$TEST_PY" -m pytest --junitxml="$work/contracts.xml" \
    tests/test_daemon.py::test_standalone_tick_closes_direct_route_until_xray_and_worker_recover \
    tests/test_desync_standalone.py tests/test_desync_event_socket.py \
    tests/test_desync_worker.py tests/test_desync_jobs.py tests/test_build_release.py \
    tests/test_shadow.py::test_root_probe_uses_an_isolated_unit_and_cleans_credentials
~~~

В JUnit сверьте три состояния Xray в тесте Daemon.tick. При недоступном Xray контроллер отзывает разрешение для очереди и закрывает прямой маршрут. После восстановления метрик путь остаётся закрытым до подтверждения владельца очереди. Сокет принимает запрос, удаляет путь при остановке и на том же пути отвечает новым курсором после запуска.

При доступных зависимостях выполните штатную сборку A1 на этом же кандидате. Проверка импорта и справки встроена в сборщик. Сохраните лог и подтвердите SHA-256 опубликованной пары в приватном каталоге.

~~~bash
cd "$work/source"
pkg-config --exists lua5.4 libnetfilter_queue libnfnetlink libmnl zlib
/usr/bin/python3 -I -B packaging/build_release.py --output "$work/dist"
(cd "$work/dist"; sha256sum -c -- *.sha256)
~~~

## C. Права файлов на реальной ФС

Тест создаёт инертный файл и Lua-заглушку в приватном каталоге под /run. Он вызывает настоящий предикат доверия preflight. Проверка аргументов запуска использует тестовый исполнитель, который фиксирует вызов. Для этой фазы исполняемая файловая система не нужна.

~~~bash
sudo -n env TEST_PY="$TEST_PY" XGW_R33_SOURCE="$work/source" \
    bash -se <<'ROOT' | tee "$work/preflight.log"
set -euo pipefail
umask 077
lab=$(mktemp -d /run/xgw-r33-trust.XXXXXXXX)
trap 'rm -rf -- "$lab"' EXIT
cd "$XGW_R33_SOURCE"
XGW_R33_TRUST_DIR="$lab" "$TEST_PY" -B -m pytest -p no:cacheprovider --basetemp="$lab/tmp" \
    tests/test_desync_worker.py::test_preflight_validates_real_file_ownership_and_mode
ROOT
~~~

## D. Повтор R-04 из исполняемой файловой системы

По умолчанию используется уже проверенный установленный /opt/xgw/xray/xray. Для другого проверенного бинарника задайте XGW_XRAY_BIN. Выберите путь, доступный динамическому пользователю с ProtectHome и PrivateTmp. Каталог /run используется только для временных данных. Правила nft и loopback-пробы ограничены приватной сетью.

~~~bash
xray=$(realpath -e -- "${XGW_XRAY_BIN:-/opt/xgw/xray/xray}")
test -x "$xray"
mount_opts=$(findmnt -no OPTIONS -T "$xray")
case ",$mount_opts," in
    *,noexec,*) printf '%s\n' 'LIVE_SYSTEMD=BLOCKED_XRAY_NOEXEC'; exit 2 ;;
esac
systemctl show xgw-xray.service -p ActiveState -p SubState -p MainPID -p InvocationID \
    >"$work/host-before.txt"
if sudo -n env TEST_PY="$TEST_PY" XGW_R33_SOURCE="$work/source" XGW_XRAY_BIN="$xray" \
    unshare --net bash -se <<'ROOT' | tee "$work/live-systemd.log"; then
set -euo pipefail
umask 077
lab=$(mktemp -d /run/xgw-r33-systemd.XXXXXXXX)
trap 'rm -rf -- "$lab"' EXIT
ip link set lo up
cd "$XGW_R33_SOURCE"
XGW_TEST_SHADOW_NETNS=1 "$TEST_PY" -B -m pytest -p no:cacheprovider --basetemp="$lab/tmp" \
    tests/test_shadow.py::test_live_shadow_systemd_identity_and_packet_mark
ROOT
    live_rc=0
else
    live_rc=$?
fi
systemctl show xgw-xray.service -p ActiveState -p SubState -p MainPID -p InvocationID \
    >"$work/host-after.txt"
cmp "$work/host-before.txt" "$work/host-after.txt"
test "$live_rc" -eq 0
~~~

## E. Отчёт

Опубликуйте один обезличенный файл вида <UTC>_r33-standalone-contracts.md в docs/reports/ на docs/thinkcentre-updates. Запишите SHA ТЗ и кандидата, версию ОС, сводку результатов, первую ошибку и пропущенные фазы. Логи и JUnit оставьте локально.

| Фаза | Условие PASS |
|---|---|
| PIN | Сверены бандл, кандидат, объединённый родитель и оба принятых предка |
| DAEMON_STANDALONE | Все три состояния службы прошли через Daemon.tick. Проверены отзыв разрешения, закрытие маршрута и его восстановление после готовности Xray и очереди |
| EVENT_SOCKET | Реальный клиент получил события и новый курсор после штатной остановки и запуска |
| TRUSTED_PREFLIGHT | Доверенный файл принят, права и чужой владелец отклонены в трёх отдельных случаях, вызов получает проверенные канонические пути |
| CONTRACTS | Прошли смежные контракты Standalone, worker, R-32, R-04 и A1. Укажите счётчики и причины пропусков |
| RELEASE_NATIVE | Построен штатный Linux-архив, сработала проверка из распаковки, SHA-256 архива совпал |
| LIVE_SYSTEMD | Подтверждены динамические UID/GID, только CAP_NET_RAW, NoNewPrivs, приватность конфига и рост счётчика метки в отдельной сети. Временный процесс и конфиг удалены |
| HOST_FIELDS | Поля рабочего Xray совпали до и после фазы D |
