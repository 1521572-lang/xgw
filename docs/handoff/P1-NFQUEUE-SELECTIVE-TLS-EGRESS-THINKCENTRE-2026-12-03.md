# ThinkCentre · исходящее TCP-соединение пробы TLS

Задание `P1-NFQUEUE-SELECTIVE-TLS-EGRESS-THINKCENTRE-2026-12-03`. Снятие слушателя `seqovl` наблюдалось в пределах 47–98 мс после конца TLS-пробы. Контрольный `hostfakesplit_md5` дважды ушёл в `fallback` при успешном прямом HTTPS, поэтому выключение из `active` осталось открытым. Проверьте, видны ли отправка, транспортные подтверждения, повторные передачи или входящие данные на новом исходящем сокете рабочего Xray. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/86c943d7dde7b2ac756e4ce6dacb44aa6958fee8/docs/reports/2026-12-03T123008Z_p1-nfqueue-selective-queue-release.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS. Автозапуск требует регистрации рецептуры контролируемого наблюдения на ThinkCentre. Рабочие фазы требуют согласия владельца на конкретное окно, источник, обе HTTPS-пробы, оба профиля, чтение счётчиков сокетов и возврат настроек. При отсутствии окна выполните доступные фазы A и укажите `WINDOW=BLOCKED_WINDOW`.

## A. Закрепление и допуск

Выполните из полного клона с `origin`. [Бандл](./artifacts/xgw-p1-nfqueue-selective-tls-egress.bundle)

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-selective-tls-egress.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-SELECTIVE-TLS-EGRESS-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
git -C "$REPO" show "$TASK:docs/handoff/artifacts/xgw-p1-nfqueue-selective-tls-egress.bundle" >"$D/candidate.bundle"
printf '%s  %s\n' d18f468ef471ea74d5d611d55ba98fdaa0460a8be02f2eb0bc3f0f3d09ff4b31 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-selective-tls-egress-20261203
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
test "$SHA" = 6005f1f575deb69a0e185c5c9ff85761f8fc4cbc
test "$(git -C "$D/git" rev-parse "$SHA^")" = bccf18b52fc8fb9030985a3158a1300b13017084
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
        tests/test_cdn_tcp_observation.py tests/test_selective_tls_evidence.py
)
~~~

При расхождении рабочей базы, непрошедших контрактах или недоступной сессии выполните доступную часть A и запишите блокер.

## B. Наблюдение в рабочем окне

1. Используйте [YouTube Terms](https://www.youtube.com/t/terms) и [Google Video HTTPS](https://redirector.googlevideo.com/generate_204). Сначала сохраните исходные настройки. Возьмите из [ТЗ рабочей пробы](https://github.com/1521572-lang/xgw/blob/187e9549e9a53c243e7cb89749f80279dcb9d7b5/docs/handoff/P1-NFQUEUE-SELECTIVE-LIVE-TLS-THINKCENTRE-2026-12-03.md) функцию `observe` и процедуру включения и возврата профиля. Увеличьте длительность монитора с 90 до 110 секунд и ожидание подтверждения с 70 до 100 секунд. Оставьте `PYTHONPATH="$TREE:$TREE/src"` для экспорта.
2. Запрашивайте только счётчики и владельца помеченных TCP-сокетов, без захвата пакетов. С разрешения владельца подготовьте временную защищённую копию для штатного сборщика и сделайте короткое чтение. При недоступном `sudo -n` укажите `EGRESS=BLOCKED_READ`. Сбор панели по-прежнему возможен в согласованном окне.

~~~bash
TOOLS=$(sudo -n /usr/bin/mktemp -d /var/tmp/xgw-tls-egress.XXXXXXXX)
git -C "$D/git" archive "$SHA" src/xgw docs/helpers/selective_probe_watch.py |
    sudo -n /usr/bin/tar --no-same-owner -xf - -C "$TOOLS"
socket_read() {
    timeout -k 3s 126 sudo -n /usr/bin/python3 -I -B -c \
        'import sys; sys.path[:0] = [sys.argv[1], sys.argv[1] + "/src"]; del sys.argv[1]; from docs.helpers.selective_probe_watch import main; main()' \
        "$TOOLS" --marked-sockets --seconds "$1"
}
socket_read 1 >"$D/socket-check.jsonl"
~~~

3. Выполните `trial A seqovl` и `trial B hostfakesplit_md5`. Запустите сбор за несколько секунд до включения профиля, включите его в первые 20 секунд. Сопоставление требует одного и того же процесса Xray до и после попытки и свежего ключа политики. Перед каждой попыткой сохраните частный набор IPv4-адресов только одобренной страницы, без запросов к другим назначениям. При расхождении адресов локального резолвера с фактическим peer Xray запишите отсутствие сопоставления.

~~~bash
trial() (
    local label=$1 profile=$2 reader observe_rc=0
    getent ahostsv4 www.youtube.com | awk '{print $1}' | sort -u >"$D/peers-$label"
    systemctl show xgw-xray.service -p MainPID -p InvocationID >"$D/xray-before-$label"
    date '+%s.%N' >"$D/start-$label"
    socket_read 120 >"$D/socket-$label.jsonl" 2>"$D/socket-$label.log" &
    reader=$!
    observe "$label" "$profile" || observe_rc=$?
    date '+%s.%N' >"$D/end-$label"
    systemctl show xgw-xray.service -p MainPID -p InvocationID >"$D/xray-after-$label"
    wait "$reader" || printf '%s: SOCKET_COLLECTION=INCOMPLETE\n' "$label"
    printf '%s: OBSERVE_RC=%s\n' "$label" "$observe_rc"
)
~~~

4. Для каждой подтверждённой попытки вызовите `egress A` или `egress B`. Исходящий сокет считается сопоставленным при единственном новом соединении, совпавшем по адресу страницы, владельцу, метке и времени. При неоднозначности или коротком недостаточном считывании сохраните соответствующий исход. Для прямого HTTPS используйте только обычный штатный контроль страницы и CDN отдельно от двух интервалов наблюдения.

~~~bash
egress() {
    env PYTHONPATH="$TREE:$TREE/src" /usr/bin/python3 -B -P - "$D" "$1" <<'PY'
import ipaddress
import json
import sys
from pathlib import Path

from docs.helpers.selective_media_evidence import read_log
from docs.helpers.selective_tls_egress import correlate
from docs.helpers.selective_tls_evidence import _attempt

root, label = Path(sys.argv[1]), sys.argv[2]
assert label in ("A", "B")
try:
    before = (root / f"xray-before-{label}").read_text()
    after = (root / f"xray-after-{label}").read_text()
    identity = dict(line.split("=", 1) for line in before.splitlines())
    if before != after or not identity.get("InvocationID"):
        raise ValueError("xray_generation_unconfirmed")
    pid = int(identity["MainPID"])
    peers = {str(ipaddress.IPv4Address(x)) for x in (root / f"peers-{label}").read_text().split()}
    key = (root / f"key-{label}").read_text().strip()
    start = float((root / f"start-{label}").read_text())
    end = float((root / f"end-{label}").read_text())
    attempts = {
        (hit[0], hit[2]["elapsed_ms"], hit[2]["phase"], hit[2]["kind"])
        for row in read_log(root / f"probe-{label}.jsonl")
        if (hit := _attempt(row, key, start, end)) is not None
    }
    if len(attempts) != 1:
        raise ValueError("probe_interval_unconfirmed")
    stamp, elapsed, phase, kind = attempts.pop()
    if type(elapsed) is not int or elapsed <= 0 or stamp + elapsed / 1000 > end:
        raise ValueError("probe_interval_unconfirmed")
    result = correlate(read_log(root / f"socket-{label}.jsonl"), peers=peers, pid=pid,
                       started=stamp, finished=stamp + elapsed / 1000,
                       tls_timeout=(phase, kind) == ("tls", "timeout"))
except (OSError, ValueError, RecursionError, KeyError, TypeError):
    result = {"state": "unconfirmed_input"}
print(json.dumps(result, sort_keys=True))
PY
}
~~~

В отчёте сохраняйте метрики подтверждений, повторных отправок и входящих TCP-данных отдельно. TCP ACK свидетельствует о приёме сегмента на транспортном уровне. Результат TLS устанавливайте по пробе панели. Верните исходные режим, профиль, домены и пробы. Проверьте панель, контрольный HTTPS и поля служб. `RELEASE_B`, `COMPARE`, `DRAIN`, `LATENCY` в этом задании — `NOT_RUN`.

## Отчёт

При любом исходе опубликуйте один Markdown `docs/reports/<UTC>_p1-nfqueue-selective-tls-egress.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата `6005f1f575deb69a0e185c5c9ff85761f8fc4cbc`, родителя `bccf18b52fc8fb9030985a3158a1300b13017084`, установленной базы `eff172623763099b25565eb1affedb802134ffea`, SHA-256 бандла, ОС, исходы `PIN`, `LIVE_BASE`, `CONTRACTS`, `WINDOW`, `LIVE_SEQOVL`, `LIVE_CONTROL`, `EGRESS_A`, `EGRESS_B`, `PROFILE_RESTORE` и `HOST_FIELDS`. Отметьте покрытие, результат прямого контроля и причины пропусков. Публикуйте обезличенные метрики. Журналы, адреса, номера процессов, ключи политик, параметры источника и сессия остаются на ThinkCentre.
