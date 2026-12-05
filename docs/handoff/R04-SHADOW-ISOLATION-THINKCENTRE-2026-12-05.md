# ThinkCentre · R-04 · изоляция теневого Xray

Один ручной прогон на Ubuntu 24.04 LTS. Сначала выполните непривилегированные фазы. Для фазы с systemd используйте разрешённый запуск от root, проверенный Xray и новое сетевое пространство имён. Правила добавляются только в это пространство. Штатные юниты и файлы шлюза используются только для чтения.

| Поле | Закреплённое значение |
|---|---|
| ID | p0-r04-shadow-isolation-2026-12-05-9dc129e1 |
| Кандидат | 9dc129e15040cfcb8206643060a03905d0e9e316 |
| Принятый родитель R-32 | 718ac29df1d8f1e6fa343e48c4f54daed55e33c9 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка внутри бандла | refs/heads/test/r04-shadow-isolation-20261205 |
| SHA-256 бандла | 40633dad94f12a04d4589f7b4ba04acc8949c6394216db9bc0a995e5b9b9df9f |

[Бандл](./artifacts/xgw-r04-shadow-isolation.bundle) · [Код](https://github.com/1521572-lang/xgw/commit/9dc129e15040cfcb8206643060a03905d0e9e316) · [Отчёт R-32](../reports/2026-12-05T195000Z_r32-daemon-recovery.md)

## A. Закрепление

Задайте TASK_SHA из ссылки на опубликованное ТЗ, TEST_PY как абсолютный путь к Python с pytest, XGW_XRAY_BIN как абсолютный путь к проверенному бинарнику Xray. Если Xray недоступен, выполните PIN и непривилегированные контракты. При доступной подписанной карточке штатный диспетчер сверяет подпись и закреплённые хеши.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r04.XXXXXXXX)
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r04-shadow-isolation.bundle" >"$work/code.bundle"
printf '%s  %s\n' 40633dad94f12a04d4589f7b4ba04acc8949c6394216db9bc0a995e5b9b9df9f \
    "$work/code.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$repo" "$work/git"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r04-shadow-isolation-20261205
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = 9dc129e15040cfcb8206643060a03905d0e9e316
test "$(git -C "$work/git" rev-parse "$sha^")" = 718ac29df1d8f1e6fa343e48c4f54daed55e33c9
mkdir "$work/source"
git -C "$work/git" archive "$sha" | tar -xf - -C "$work/source"
~~~

## B. Контракты и непривилегированный Xray

~~~bash
cd "$work/source"
export PYTHONPATH="$work/source/src"
"$TEST_PY" -m pytest --junitxml="$work/contracts.xml" \
    tests/test_shadow.py::test_root_probe_uses_an_isolated_unit_and_cleans_credentials \
    tests/test_tspu.py tests/test_freepool_cancel.py tests/test_desync_jobs.py
~~~

При доступном Xray выполните отдельную фазу LIVE_USER. Из этого же каталога запустите команду с абсолютным путём к бинарнику.

~~~bash
test -x "${XGW_XRAY_BIN:?Укажите бинарник Xray}"
XGW_XRAY_BIN="$XGW_XRAY_BIN" "$TEST_PY" -m pytest --junitxml="$work/live-user.xml" \
    tests/test_shadow.py::test_shadow_xray_answers_a_scan_and_stops
~~~

## C. Изолированная служба и метка сокета

Проверьте поля основной службы до и после. Привилегированная команда копирует проверенный бинарник в одноразовый каталог под /run, чтобы unit с ProtectHome и PrivateTmp мог его запустить. Тест добавляет счётчик nft только в приватной сети и направляет пробы на два loopback-сокета внутри этой сети. Штатный Xray остаётся в исходном пространстве имён.

~~~bash
systemctl show xgw-xray.service -p ActiveState -p SubState -p MainPID -p InvocationID \
    >"$work/host-before.txt"
if sudo -n env TEST_PY="$TEST_PY" SOURCE="$work/source" XRAY_SOURCE="$XGW_XRAY_BIN" \
    unshare --net bash -se <<'ROOT' | tee "$work/live-systemd.log"; then
set -euo pipefail
umask 077
lab=$(mktemp -d /run/xgw-r04.XXXXXXXX)
trap 'rm -rf -- "$lab"' EXIT
chmod 0755 "$lab"
install -m 0755 "$XRAY_SOURCE" "$lab/xray"
ip link set lo up
cd "$SOURCE"
export PYTHONPATH="$SOURCE/src"
export XGW_XRAY_BIN="$lab/xray" XGW_TEST_SHADOW_NETNS=1
"$TEST_PY" -m pytest --basetemp="$lab/tmp" \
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

После любой ошибки фазы снимите поля штатного юнита повторно. При совпадении укажите HOST_FIELDS=MATCH. При дрейфе укажите изменившиеся поля и причину, если она установлена. Для отказа sudo отметьте LIVE_SYSTEMD=BLOCKED и сохраните результаты фаз A и B.

| Фаза | Условие PASS |
|---|---|
| PIN | Сверены SHA ТЗ, SHA-256 бандла, кандидат и его родитель |
| CONTRACTS | Проверены запуск через systemd, отказ запуска, отмена, ошибка остановки, права временного каталога и регрессии выбора теневой пробы. В отчёте указаны счётчики и причины пропусков |
| LIVE_USER | Отдельный Xray без привилегий вернул тело loopback-ответа и очистил временный конфиг |
| LIVE_SYSTEMD | Запущенный Xray имеет свои ненулевые UID/GID и только CAP_NET_RAW в Effective, Permitted, Bounding и Ambient. NoNewPrivs включён. Посторонний UID не читает конфиг. Loopback-проба прошла, счётчик пакетов с ожидаемой меткой вырос, временный процесс завершился и конфиг удалён |
| HOST_FIELDS | Поля рабочего Xray совпали до и после фазы C |

## D. Отчёт

При любом исходе опубликуйте один обезличенный файл вида <UTC>_r04-shadow-isolation.md в docs/reports/ на docs/thinkcentre-updates. Укажите SHA ТЗ, кандидата, версию ОС, ядра, systemd и Xray, исходы фаз и первую ошибку без приватных данных. Полные логи, PID, пути, временные имена unit и поля рабочей машины сохраните локально. Для фазы C отдельно укажите результат счётчика метки и проверки доступности конфига постороннему UID.
