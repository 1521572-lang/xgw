# ThinkCentre · рабочая проба TLS для Selective

Задание `P1-NFQUEUE-SELECTIVE-LIVE-TLS-THINKCENTRE-2026-12-03`. Поставка `eff172623763099b25565eb1affedb802134ffea` принята на ThinkCentre: совпали 628 путей, вывод рабочего шлюза `HEALTHY`, контрольный HTTPS вернул 200. Цель нового прогона — измерить текущую пробу страницы у `seqovl` и наблюдать контрольную попытку `hostfakesplit_md5` при тех же входных данных. [Отчёт о поставке](https://github.com/1521572-lang/xgw/blob/d7a4ea4aa51723edf93d4c6571419372f8bbe4b9/docs/reports/2026-12-03T103200Z_p1-nfqueue-selective-tls-rollout.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS. Рецептуру контролируемого наблюдения нужно зарегистрировать на ThinkCentre для автозапуска. Выполните доступное закрепление, проверки и чтение панели даже при блокировке окна. Запишите `WINDOW=BLOCKED_WINDOW` при отсутствии отдельного согласия владельца. ТЗ поставки и прежние окна к этому прогону согласия не дают.

## A. Закрепление и допуск

Выполните из полного клона с `origin`. [Бандл](./artifacts/xgw-p1-nfqueue-selective-live-tls.bundle)

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-selective-live-tls.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-SELECTIVE-LIVE-TLS-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
git -C "$REPO" show "$TASK:docs/handoff/artifacts/xgw-p1-nfqueue-selective-live-tls.bundle" >"$D/candidate.bundle"
printf '%s  %s\n' df8438337c3d567eb35f892148f57110289ea4073ee2a26d3400dc0e0b766244 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-selective-live-tls-20261203
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
LIVE_SHA=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = 4c1e3f6f7346ebc71e2c6926d27f0904531aa707
test "$LIVE_SHA" = eff172623763099b25565eb1affedb802134ffea
git -C "$D/git" diff --exit-code "$LIVE_SHA" "$SHA" -- src packaging third_party vpn_ui config.example.toml
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"

live_base=PASS
for file in zapret2.py watch/zapret2_control.py desync/client.py watch/checks.py; do
    if ! cmp -s -- "$TREE/src/xgw/$file" "/opt/xgw/lib/xgw/$file"; then
        printf 'LIVE_BASE_MISMATCH=%s\n' "$file"
        live_base=UNVERIFIED
    fi
done
printf 'LIVE_BASE=%s\n' "$live_base"
~~~

В той же оболочке проверьте отбор текущей попытки и экспорт разрешённых полей. При недоступном pytest укажите `CONTRACTS=BLOCKED_TEST_ENV`.

~~~bash
(
    cd "$TREE"
    env PYTHONPATH=src:tests:. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 5s 90 "${XGW_TEST_PYTHON:-/usr/bin/python3}" -B -P -m pytest \
        -q -o addopts= -p no:cacheprovider tests/test_selective_tls_evidence.py \
        tests/test_desync_jobs.py::test_monitor_keeps_only_sanitized_tls_wait \
        tests/test_zapret2_panel.py::test_transport_probe_details_are_private_and_revision_bound
)
~~~

До рабочего этапа нужна действующая сессия панели от пользователя рабочего стола и возможность чтения текущей поставки. При `PIN=FAIL` остановите выполнение. При `LIVE_BASE=UNVERIFIED`, непрошедших контрактах или недоступном API выполните доступные фазы A и укажите блокер.

## B. Одна попытка на профиль в согласованном окне

1. Владелец подтверждает конкретное окно, источник штатных запросов, оба адреса, пару профилей и возврат исходного состояния. Страница — [YouTube Terms](https://www.youtube.com/t/terms). Служебная проба CDN — [Google Video HTTPS](https://redirector.googlevideo.com/generate_204). Используйте одинаковые домены, режим и HTTPS-пробы для обеих попыток. Сохраните исходные настройки приватно и используйте штатную форму по [ТЗ готовности Selective](https://github.com/1521572-lang/xgw/blob/c7432ed557c2a7ceec0fab20e910fbf6654bc104/docs/handoff/P1-NFQUEUE-SELECTIVE-READINESS-THINKCENTRE-2026-12-03.md). Ответ 204 подтверждает доступность служебного адреса. Проверка видео не входит в этот прогон.
2. Перед каждой попыткой отметьте начало в приватном журнале. Из устойчивого исходного состояния владелец включает Selective для назначенного профиля, пока монитор уже читает панель. Вызовите `observe A seqovl`, затем после фиксации исхода и погашения прежнего запуска — `observe B hostfakesplit_md5`. После применения дождитесь свежего `Active` или `fallback` в панели. Нажмите Enter в терминале только для этого профиля. При истечении времени окна остановите сбор и верните исходные настройки.

~~~bash
observe() (
    local label=$1 profile=$2 start end watcher
    start=$(date '+%s.%N')
    env PYTHONPATH="$TREE/src" timeout -k 3s 115 /usr/bin/python3 -B -P \
        -m xgw.desync.client monitor --seconds 90 --interval 15 \
        --output "$D/probe-$label.jsonl" >"$D/probe-$label.log" 2>&1 &
    watcher=$!
    printf 'Профиль %s. После свежего Active или fallback нажмите Enter.\n' "$profile"
    local key_rc=1
    if read -r -t 70; then
        env PYTHONPATH="$TREE/src" timeout -k 3s 15 /usr/bin/python3 -B -P \
            - "$profile" >"$D/key-$label" 2>"$D/key-$label.log" <<'PY' && key_rc=0
import sys
from xgw.desync.client import Client

card = Client().request("/api/state")["zapret2"]
key = card.get("config_key")
assert card.get("mode") == "selective"
assert card.get("configured_strategy") == card.get("selected_strategy") == sys.argv[1]
assert card.get("state") in ("active", "fallback")
assert card.get("fresh") is True and card.get("policy_matched") is True
assert isinstance(key, str) and key
print(key)
PY
    fi
    if ! wait "$watcher"; then
        printf '%s: OBSERVE=INCOMPLETE\n' "$label"
        return 0
    fi
    end=$(date '+%s.%N')
    if (( key_rc )); then
        printf '%s: POLICY=UNCONFIRMED\n' "$label"
        return 0
    fi
    env PYTHONPATH="$TREE:$TREE/src" /usr/bin/python3 -B -P \
        -m docs.helpers.selective_tls_evidence "$D/probe-$label.jsonl" \
        --key-file "$D/key-$label" --start "$start" --end "$end"
)
~~~

3. Укажите `EVIDENCE=PASS` для A при `TLS_TIMEOUT` с заполненными `limit`, `pre_tls_ms`, `budget_ms` и `wait_ms`. Нулевые TCP-счётчики сохраните числами. Отсутствие счётчиков отметьте отдельно. Они относятся к локальному CONNECT-туннелю. При `PARTIAL`, `NOT_OBSERVED` или `AMBIGUOUS` не делайте вывода о причине задержки. `PAGE_PASS` при `seqovl` означает, что таймаут в текущей попытке не воспроизвёлся. Для B запишите фактический результат страницы и CDN, если он есть. Встроенный `connect_http=0` означает отсутствие записанного ответа CONNECT в этой строке. `cdn=null` означает отсутствие свежего наблюдения CDN. При неуспешной странице CDN-проба штатно пропускается.
4. Верните режим, профиль, домены и прежние пробы. Проверьте панель, штатный контрольный HTTPS и поля служб. Зафиксируйте `PROFILE_RESTORE` и `HOST_FIELDS`, объясните расхождения. Сравнение пропускной способности, повторные серии, `COMPARE`, `DRAIN` и `LATENCY` — `NOT_RUN`.

## Отчёт

При любом исходе опубликуйте один Markdown `docs/reports/<UTC>_p1-nfqueue-selective-live-tls.md` в `docs/thinkcentre-updates`. Запишите ID задания, SHA ТЗ, кандидата `4c1e3f6f7346ebc71e2c6926d27f0904531aa707`, установленной базы `eff172623763099b25565eb1affedb802134ffea`, SHA-256 бандла, ОС, исходы `PIN`, `LIVE_BASE`, `CONTRACTS`, `WINDOW`, `LIVE_SEQOVL`, `LIVE_CONTROL`, `EVIDENCE`, `PROFILE_RESTORE` и `HOST_FIELDS`. Отметьте пропуски и их причины. Публикуйте только итог и обезличенные метрики. Исходные журналы, ключи политик, сведения источника, настройки и сессия остаются на ThinkCentre.
