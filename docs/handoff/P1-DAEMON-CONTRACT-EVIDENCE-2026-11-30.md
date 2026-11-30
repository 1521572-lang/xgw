# ThinkCentre · P1 · сохранение результата каждого прогона контрактов демона

Проверить `9b6184045527d72158f52d609498fe96c1405c22` на ThinkCentre с Ubuntu 24.04 LTS amd64. В принятом прогоне по InvocationID прошёл 361 тест с одним ожидаемым пропуском. Исполнитель указал одно более раннее падение без сохранённого журнала. Это задание проверяет повторяемость набора и сохраняет данные каждой попытки отдельно. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/2606ec7f9f1fafc0e1d01aae9aaf60763e1c7123/docs/reports/p1-daemon-shutdown-invocation-2026-11-30-d5044e86.md) · [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/e81725c40cbaa664b805438c5dea2e028f6e04d2/docs/handoff/artifacts/xgw-p1-daemon-contract-evidence.bundle)

DeepSeek запускает доступные команды самостоятельно. Если доступа к терминалу нет, запрашивает его. Рабочие службы используются только для чтения свойств, остальное выполняется во временных каталогах и одном временном пользовательском юните.

## Допуск к очереди

Проверь подпись `p1-daemon-contract-evidence-2026-11-30-9b618404` и зарегистрируй фиксированную рецептуру `daemon-contract-evidence-v1` по приведённым командам. Основной запуск сохраняет материалы двух попыток и свою сводку. При блокере очереди продолжи доступные фазы и укажи способ запуска в отчёте.

## Подготовка и контракты

Выполнять в Bash из полного клона XGW, обычной учётной записью. Если pytest имеется в другой среде, задать XGW_TEST_PYTHON абсолютным путём к её Python.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-daemon-evidence.XXXXXXXX)
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=9b6184045527d72158f52d609498fe96c1405c22
ART=e81725c40cbaa664b805438c5dea2e028f6e04d2
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
PY=/usr/bin/python3
TEST_PY=${XGW_TEST_PYTHON:-$PY}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-daemon-contract-evidence.bundle" >"$D/code.bundle"
printf '%s  %s\n' 'ec5a53f2b49b5ce8d393775a19b52ca6eeb838712141d16afef470e21d77471f' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
mkdir -p "$D"/{tree,home}
git -C "$REPO" archive "$CODE" | tar -xf - -C "$D/tree"
cd "$D/tree"

host_fields() {
    local unit info
    for unit in xgw.service xgw-xray.service xgw-singbox.service xgw-singbox-blue.service xgw-singbox-green.service; do
        info=$(timeout 5 systemctl show "$unit" -p LoadState -p ActiveState -p MainPID) ||
            [[ $info == *LoadState=not-found* ]] || return 1
        [[ $info == *LoadState=* && $info == *ActiveState=* && $info == *MainPID=* ]] || return 1
        printf '%s\n%s\n' "$unit" "$info"
    done
}
before=0
host_fields >"$D/before" && before=1


set +e
~~~

## Две попытки в отдельных каталогах

~~~bash
contracts=0
timeout -k 5s 26m bash tests/run_daemon_contracts.sh "$TEST_PY" "$D/contracts" \
    >"$D/contracts.log" 2>&1 || contracts=$?
printf 'CONTRACT_EVIDENCE_RC=%s\n' "$contracts"
cat -- "$D/contracts.log"
for round in 1 2; do
    for file in pytest.log junit.xml exit-code summary.json; do
        test -s "$D/contracts/round-$round/$file" || printf 'MISSING ROUND=%s FILE=%s\n' "$round" "$file"
    done
done
~~~

При любом падении сохраняй оригинальные `pytest.log` и `junit.xml` в приватном каталоге прогона, включая результаты успешной второй попытки. В публичный отчёт перенеси номер попытки, код, счётчики, имя первого теста без параметров, тип и хеш ошибки из `summary.json`. Если JUnit отсутствует или неполный, укажи стадию и код запуска. Падение первой попытки при успешной второй остаётся отдельным исходом.

## Системный контроль

~~~bash
fixture=0
env PYTHONPATH="$D/tree/src" timeout -k 5s 90s "$PY" -B -P \
    docs/helpers/shutdown_invocation_acceptance.py >"$D/invocation-fixture.log" 2>&1 || fixture=$?
printf 'INVOCATION_FIXTURE_RC=%s\n' "$fixture"
grep -F 'INVOCATION_FIXTURE=PASS' "$D/invocation-fixture.log" || true

if host_fields >"$D/after" && [[ $before == 1 ]] && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

| Фаза | Что указать в отчёте |
|---|---|
| PREP | SHA задания, кандидата и бандла, версии Ubuntu, Python, systemd и pytest. |
| CONTRACT_ROUNDS | Отдельные исходы, время и счётчики двух попыток. При падении указать первый тест, тип, хеш ошибки и доступность приватного JUnit. |
| INVOCATION_FIXTURE | Раздельное чтение двух запусков и пересечение с периодом. При отсутствии доступа указать конкретную заблокированную операцию. |
| HOST_FIELDS | Совпадение состояний и PID рабочих служб, очистка временного юнита. |
| QUEUE | Пара отчётов и отсутствие повторного запуска по тому же ID. |

## Публикация

При любом исходе опубликуй обезличенные `docs/reports/p1-daemon-contract-evidence-2026-11-30-9b618404.md` и `docs/reports/p1-daemon-contract-evidence-2026-11-30-9b618404.json` в `docs/thinkcentre-updates` одним коммитом через действующего публикатора. Если связь временно недоступна, сохрани пару файлов для повторной отправки. Проверь оба файла по опубликованному SHA GitHub.
