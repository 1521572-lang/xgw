# ThinkCentre · частые снимки TCP короткой пробы

Задание `P1-NFQUEUE-SELECTIVE-FAST-EGRESS-THINKCENTRE-2026-12-03`. У `seqovl` на рабочем исходящем сокете подтверждены повторы без ACK полезной нагрузки и без входящих TCP-данных. У `hostfakesplit_md5` HTTPS прошёл, но ни одно чтение целиком не попало в 425 мс пробы, а соседний снимок вышел за границу на 49 мс. Проверьте короткую пробу с периодом 100 мс и проверкой дескрипторов конкретного процесса Xray. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/88c5061be2906395674c9ce61265f10543db41a3/docs/reports/2026-12-03T125252Z_p1-nfqueue-selective-tls-egress.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS. Автозапуск требует регистрации рецептуры контролируемого наблюдения на ThinkCentre. Рабочие фазы требуют согласия владельца на конкретное окно, источник, обе HTTPS-пробы, профиль `hostfakesplit_md5`, чтение счётчиков сокетов и возврат настроек. При отсутствии окна выполните доступные фазы A и укажите `WINDOW=BLOCKED_WINDOW`.

## A. Закрепление и допуск

Выполните из полного клона с `origin`. [Бандл](./artifacts/xgw-p1-nfqueue-selective-fast-egress.bundle)

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-selective-fast-egress.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-SELECTIVE-FAST-EGRESS-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
git -C "$REPO" show "$TASK:docs/handoff/artifacts/xgw-p1-nfqueue-selective-fast-egress.bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 11540acf066ba1c5700e99de01cc374e53a5422f73f898f95b8b4c1007f25cec "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-selective-fast-egress-20261203
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
test "$SHA" = 923356d8280aaea1d4f73337a5e09e9147f782c1
test "$(git -C "$D/git" rev-parse "$SHA^")" = 6005f1f575deb69a0e185c5c9ff85761f8fc4cbc
git -C "$D/git" diff --exit-code eff172623763099b25565eb1affedb802134ffea "$SHA" \
    -- src packaging third_party vpn_ui config.example.toml
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"

live_base=PASS
for file in zapret2.py watch/zapret2_control.py desync/client.py watch/checks.py net/nft.py; do
    if ! cmp -s -- "$TREE/src/xgw/$file" "/opt/xgw/lib/xgw/$file"; then
        printf 'LIVE_BASE_MISMATCH=%s\n' "$file"
        live_base=UNVERIFIED
    fi
done
printf 'LIVE_BASE=%s\n' "$live_base"
(
    cd "$TREE"
    env PYTHONPATH=src:tests:. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 5s 90 "${XGW_TEST_PYTHON:-/usr/bin/python3}" -B -P -m pytest \
        -q -o addopts= -p no:cacheprovider tests/test_selective_tls_egress.py \
        tests/test_cdn_tcp_observation.py tests/test_selective_tls_evidence.py \
        tests/test_selective_probe_watch.py
)
~~~

При расхождении рабочей базы, непрошедших контрактах или недоступной сессии выполните доступную часть A и запишите блокер.

## B. Одна короткая проба в согласованном окне

1. Используйте [YouTube Terms](https://www.youtube.com/t/terms) и [Google Video HTTPS](https://redirector.googlevideo.com/generate_204). Сначала сохраните исходные настройки. Возьмите из [ТЗ рабочей пробы](https://github.com/1521572-lang/xgw/blob/187e9549e9a53c243e7cb89749f80279dcb9d7b5/docs/handoff/P1-NFQUEUE-SELECTIVE-LIVE-TLS-THINKCENTRE-2026-12-03.md) функцию `observe` и процедуру включения и возврата профиля. Увеличьте длительность монитора с 90 до 110 секунд и ожидание подтверждения с 70 до 100 секунд. Оставьте `PYTHONPATH="$TREE:$TREE/src"` для экспорта. Возьмите из [ТЗ исходящего TCP](https://github.com/1521572-lang/xgw/blob/210dd03a8b0176c8f76c88b18320d27ae1290f0b/docs/handoff/P1-NFQUEUE-SELECTIVE-TLS-EGRESS-THINKCENTRE-2026-12-03.md) только функцию `egress` для итогового сопоставления.
2. С разрешения владельца подготовьте временную защищённую копию штатного сборщика и сделайте короткое чтение. `read` подтверждает возможность съёма данных. При недоступном `sudo -n` укажите `EGRESS_B=BLOCKED_READ`. Сбор панели по-прежнему возможен в согласованном окне.

~~~bash
TOOLS=$(sudo -n /usr/bin/mktemp -d /var/tmp/xgw-fast-egress.XXXXXXXX)
git -C "$D/git" archive "$SHA" src/xgw docs/helpers/selective_probe_watch.py |
    sudo -n /usr/bin/tar --no-same-owner -xf - -C "$TOOLS"
socket_read() {
    timeout -k 3s 126 sudo -n /usr/bin/python3 -I -B -c \
        'import sys; sys.path[:0] = [sys.argv[1], sys.argv[1] + "/src"]; del sys.argv[1]; from docs.helpers.selective_probe_watch import main; main()' \
        "$TOOLS" --marked-sockets --seconds "$1" --owner-pid "$2" --socket-interval-ms 100
}
pid=$(systemctl show xgw-xray.service -p MainPID --value)
test "$pid" -gt 0
socket_read 1 "$pid" >"$D/socket-check.jsonl"
~~~

3. Выполните одну попытку B. Запустите сбор за несколько секунд до включения профиля, включите его в первые 20 секунд. Сопоставление требует одного и того же процесса Xray до и после попытки и свежего ключа политики. Перед попыткой сохраните частный набор IPv4-адресов только одобренной страницы.

~~~bash
getent ahostsv4 www.youtube.com | awk '{print $1}' | sort -u >"$D/peers-B"
systemctl show xgw-xray.service -p MainPID -p InvocationID >"$D/xray-before-B"
pid=$(sed -n 's/^MainPID=//p' "$D/xray-before-B")
test "$pid" -gt 0
date '+%s.%N' >"$D/start-B"
socket_read 120 "$pid" >"$D/socket-B.jsonl" 2>"$D/socket-B.log" &
reader=$!
observe_rc=0
observe B hostfakesplit_md5 || observe_rc=$?
date '+%s.%N' >"$D/end-B"
systemctl show xgw-xray.service -p MainPID -p InvocationID >"$D/xray-after-B"
wait "$reader" || echo SOCKET_COLLECTION=INCOMPLETE
printf 'OBSERVE_RC=%s\n' "$observe_rc"
egress B
~~~

4. Запишите фактическую частоту и длительность чтений, число целиком попавших в подтверждённый интервал снимков, исход сопоставления и доступные счётчики. При `socket_unobserved`, `owner_unconfirmed`, `ambiguous` или недоступном чтении укажите наблюдённое ограничение. Соседние обрезанные снимки допускаются как отдельное наблюдение. Отдельно укажите результат прямого штатного контроля. Верните режим, профиль, домены и прежние пробы. Проверьте панель, HTTPS и поля служб. `LIVE_SEQOVL`, `RELEASE_B`, `COMPARE`, `DRAIN`, `LATENCY` в этом задании — `NOT_RUN`.

## Отчёт

При любом исходе опубликуйте один Markdown `docs/reports/<UTC>_p1-nfqueue-selective-fast-egress.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата `923356d8280aaea1d4f73337a5e09e9147f782c1`, родителя `6005f1f575deb69a0e185c5c9ff85761f8fc4cbc`, установленной базы `eff172623763099b25565eb1affedb802134ffea`, SHA-256 бандла, ОС, исходы `PIN`, `LIVE_BASE`, `CONTRACTS`, `WINDOW`, `LIVE_CONTROL`, `EGRESS_B`, `PROFILE_RESTORE` и `HOST_FIELDS`. Отметьте покрытие, результат прямого контроля и причины пропусков. Публикуйте обезличенные метрики. Журналы, адреса, номера процессов, ключи политик, параметры источника и сессия остаются на ThinkCentre.
