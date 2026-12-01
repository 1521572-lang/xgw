# ThinkCentre · P2 · учётные данные SSTP в FreePool

Цель — проверить, как агент передаёт вход поколения в установленный клиент Ubuntu. Кандидат убирает логин и пароль из команды sstpc. Их читает pppd из файла `ppp.options` в PrivateTmp службы. Это также меняет способ передачи ключей MPPE в sstpc. На пакетах Ubuntu клиент подключает `sstp-pppd-plugin.so`. Приёмка должна охватить и файл, и реальный запуск дочернего pppd. [План P2](https://github.com/1521572-lang/xgw/blob/ef0ef9da5ce458479697fcce419c212f8d4854b0/docs/plans/ROADMAP.md) · [Режимы клиента в исходнике 1.0.19](https://gitlab.com/sstp-project/sstp-client/-/blob/b9e4b2db88f0a46f9f77f9cdb4b3a98b55619c5a/src/sstp-option.c) · [Формирование argv pppd](https://gitlab.com/sstp-project/sstp-client/-/blob/b9e4b2db88f0a46f9f77f9cdb4b3a98b55619c5a/src/sstp-pppd.c)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `e941b5091afa616ec724fdb1b348be3d3fe91a9d` |
| Родитель | `9635ea1dfb738825a017b20ed6ae199c2912358b` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/freepool-sstp-credentials-20261201` |
| SHA-256 | `c6ccc103d1d5154e5b742fab03ccea9272f781033bcf894f61f1400036e4970f` |

[Бандл кандидата](artifacts/xgw-freepool-sstp-credentials.bundle) · [Последний принятый родитель](https://github.com/1521572-lang/xgw/blob/e1fdde7a5b418e03b0232242480a97411f270f0c/docs/reports/2026-12-01T143201Z_p0-nfq-engine-freepool-assignments.md)

Исполнитель — тестовая модель на ThinkCentre, Ubuntu 24.04 amd64, обычная учётная запись. Всё задание выполняется за один проход. Нужны Python 3.12 с зависимостями из `tests/requirements-ci.txt` и системным PyQt6, пакеты sstp-client и ppp, strace, openssl, util-linux и iproute2. Для нативной фазы нужны непривилегированные пользовательские пространства имён. Она работает на loopback с синтетическим именем и одноразовым паролем. Установка кандидата на шлюз, реальные данные подписок и соединения с публичными SSTP-серверами в объём этого задания не входят.

## 1. Закрепить дерево

Запустить в Bash из имеющегося полного клона XGW. Каталог D использовать до конца задания. Если PIN расходится, остановить выполнение кода кандидата и записать первое расхождение в отчёт.

~~~bash
set -eu
umask 077
D=$(mktemp -d /tmp/xgw-sstp.XXXXXXXX)
TREE=$D/tree
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin docs/thinkcentre-updates
card=docs/handoff/P2-FREEPOOL-SSTP-CREDENTIALS-THINKCENTRE-2026-12-01.md
TASK=$(git -C "$REPO" log -1 --format=%H FETCH_HEAD -- "$card")
bundle=docs/handoff/artifacts/xgw-freepool-sstp-credentials.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' c6ccc103d1d5154e5b742fab03ccea9272f781033bcf894f61f1400036e4970f "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/freepool-sstp-credentials-20261201
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
test "$SHA" = e941b5091afa616ec724fdb1b348be3d3fe91a9d
test "$(git -C "$D/git" rev-parse "$SHA^")" = 9635ea1dfb738825a017b20ed6ae199c2912358b
set -o pipefail
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## 2. Выполнить четыре фазы

Задать `XGW_TEST_PYTHON` абсолютным путём к Python среды приёмки. Для каждой фазы сохранить её код завершения. При отказе отдельной фазы продолжить остальные. Не публиковать сырые трассировки, конфиги, адреса, данные для входа или идентификаторы служб.

~~~bash
cd "$TREE"
PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
snapshot() {
    local slots
    slots=$(systemctl list-units --plain --no-legend --state=active 'xgw-singbox*.service' |
            awk '{print $1}') || return 1
    systemctl show -p Id -p LoadState -p ActiveState -p SubState -p InvocationID \
        -p ExecMainStartTimestampMonotonic -p NRestarts \
        xgw.service xgw-xray.service $slots
}
host_before=0
snapshot >"$D/before" || host_before=$?
dpkg-query -W -f='${Package} ${Version}\n' sstp-client ppp strace || true

phase() {
    local label=$1 limit=$2 rc=0
    shift 2
    mkdir -p "$D/$label"/{home,tmp,run}
    env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 HOME="$D/$label/home" \
        TMPDIR="$D/$label/tmp" XDG_RUNTIME_DIR="$D/$label/run" XGW_ROOT="$D/$label/xgw" \
        PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        timeout -k 10s "$limit" "$@" >"$D/$label/log" 2>&1 || rc=$?
    printf '%s_RC=%d\n' "$label" "$rc"
}
phase FREEPOOL 12m "$PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q -rs \
    --junitxml="$D/freepool.xml" tests/test_freepool*.py
phase NATIVE 90s "$PY" -B -P tests/stand/freepool_sstp.py
phase RELEASE 8m "$PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q -rs \
    --junitxml="$D/release.xml" tests/test_build_release.py
phase UNIT_CI 50m bash tests/run_unit_ci.sh "$PY" "$D/ci"
host_after=0
snapshot >"$D/after" || host_after=$?
if (( host_before || host_after )) || ! grep -q '^LoadState=loaded$' "$D/before" ||
   grep -q '^LoadState=not-found$' "$D/before" "$D/after"; then
    echo HOST_FIELDS=UNAVAILABLE
elif cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DIFFER
fi
~~~

| Фаза | Критерий PASS |
| --- | --- |
| FREEPOOL | Группа возвращает код 0. Отдельно проверить в JUnit `test_sstpc_and_pppd_get_only_what_the_tunnel_needs`, `test_agent_guards_first_and_routes_only_while_the_tunnel_is_up`, `test_ppp_options_retry_after_write_error`, `test_existing_ppp_directory_is_left_alone` и все параметры `test_client_refusal_ends_the_generation`. Они должны выполниться. Проверяются синтетические учётные данные, каталог 0700, файл 0600, удаление при остановке и отказе, успешный повтор после ошибки записи. |
| NATIVE | Код 0 и отметки `SSTPC_EXEC=PASS PPPD_EXEC=PASS OPTIONS_PARSE=PASS PLUGIN_LOAD=PASS`. Штатный sstpc проходит TLS и принимает SSTP Call Connect Ack на loopback. Установленный pppd загружает модуль, читает весь файл и доходит до контрольной опции. Обе команды запуска сверены на отсутствие синтетической пары. Запись версий пакетов обязательна. |
| RELEASE | Код 0, записаны счётчики JUnit по контрактам сборки. |
| UNIT_CI | Код 0, присутствуют junit.xml и coverage.xml, штатная проверка четырёх Qt-групп и счётчиков покрытия прошла. Привести прошедшие, пропуски с причинами, падения, проценты покрытия строк и ветвей. |
| HOST_FIELDS | MATCH по доступным полям одних и тех же служб. При DIFFER указать имя поля и службу без публикации значения. |

Нативный стенд завершает pppd опцией `--version` после разбора файла и до запуска PPP. В отчёте указать границу проверки: вход на внешний сервер, завершение MS-CHAPv2, обмен ключами MPPE с удалённым узлом и передача пользовательского трафика по SSTP остаются отдельной живой приёмкой M2б.3. Если на машине недоступны пространство имён, пакеты или полная CI-среда, записать `BLOCKED_DEPENDENCY` либо `BLOCKED_ACCESS` для соответствующей фазы. Отказ утверждения в коде отмечать как `FAIL`.

## 3. Опубликовать результат

При любом исходе опубликовать один обезличенный Markdown `docs/reports/<UTC>_p2-freepool-sstp-credentials.md` в `docs/thinkcentre-updates`. Перед публикацией проверить, появился ли отчёт по этому же кандидату. Включить SHA карточки и кандидата, SHA-256 бандла, окно UTC, ОС и версии, таблицу PIN / FREEPOOL / NATIVE / RELEASE / UNIT_CI / HOST_FIELDS, первое расхождение и границы результата. При неполном наборе обязательных фаз общий итог — PARTIAL или FAIL с причиной. JUnit, покрытие и журналы оставить у исполнителя. После публикации вернуть ссылку на отчёт и SHA коммита.
