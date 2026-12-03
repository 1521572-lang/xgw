# ThinkCentre · P2-OBS-14 · фаза отказа HTTPS-пробы на seqovl

На рабочей поставке `29b3a5f223474be995aad90dc5e554e20623b728` допуск Selective пройден. `hostfakesplit_md5` подтвердил путь через NFQUEUE, а четыре попытки `seqovl` дали `youtube_page_probe_failed`. Новый клиент сохраняет числовой статус CONNECT отдельно от HTTP-ответа сайта. [Отчёт окна](https://github.com/1521572-lang/xgw/blob/0e1854eca350de9d70310105b5a161f553bbdba5/docs/reports/2026-12-03T091600Z_p1-nfqueue-selective-readiness.md)

Один ручной прогон DeepSeek Harness на ThinkCentre с Ubuntu 24.04 LTS. Клиент `5e11c733a13b788520c475d18fb8224d51c496ff` запускается из распакованного дерева и читает API через штатную панель. Рабочие настройки меняет владелец в согласованном окне. Автозапуск зависит от регистрации на ThinkCentre рецептуры контролируемого наблюдения. При отсутствии окна указать `WINDOW=BLOCKED_WINDOW` и выполнить доступное закрепление и локальную проверку клиента.

## Закрепление

[Бандл](./artifacts/xgw-p1-nfqueue-selective-probe-evidence.bundle) опубликован в том же коммите, что и задание. Выполнить из клона репозитория XGW с `origin`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-selective-evidence.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-SELECTIVE-PROBE-EVIDENCE-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-nfqueue-selective-probe-evidence.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' f96c45398dd1819c0d41602162dabe736ad7ff9daaf0c6b583177471ac8939da "$D/candidate.bundle" | sha256sum -c -
git -C "$REPO" clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-selective-probe-evidence-20261203
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = 5e11c733a13b788520c475d18fb8224d51c496ff
test "$PARENT" = 29b3a5f223474be995aad90dc5e554e20623b728
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"

live_base=PASS
for file in desync/client.py desync/monitor_queue.py desync/worker.py watch/zapret2_control.py; do
    git -C "$D/git" show "$PARENT:src/xgw/$file" >"$D/live-file"
    if ! cmp -s -- "$D/live-file" "/opt/xgw/lib/xgw/$file"; then
        printf 'LIVE_BASE_MISMATCH=%s\n' "$file"
        live_base=UNVERIFIED
    fi
done
printf 'LIVE_BASE=%s\n' "$live_base"
~~~

Выполнить целевой контракт из распакованного кандидата. При необходимости задать абсолютный путь к Python с pytest в `XGW_TEST_PYTHON`. При недоступном pytest отметить `CONTRACT=BLOCKED` и сохранить доступные исходы.

~~~bash
(
    cd "$TREE"
    PYTHONPATH=src:tests:. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "${XGW_TEST_PYTHON:-/usr/bin/python3}" -B -P -m pytest \
        -o addopts= -p no:cacheprovider -q \
        tests/test_desync_jobs.py::test_monitor_whitelist_excludes_private_payload
)
~~~

## Один рабочий прогон

1. Согласовать окно, контролируемый источник и исходное состояние. Для обеих попыток использовать одинаковый набор доменов, настройки и пробы из предыдущего окна. Страница — [YouTube Terms](https://www.youtube.com/t/terms). CDN — [Google Video HTTPS](https://redirector.googlevideo.com/generate_204). Подготовку и возврат выполнить по [ТЗ готовности Selective](https://github.com/1521572-lang/xgw/blob/c7432ed557c2a7ceec0fab20e910fbf6654bc104/docs/handoff/P1-NFQUEUE-SELECTIVE-READINESS-THINKCENTRE-2026-12-03.md). При `LIVE_BASE=UNVERIFIED` зафиксировать расхождение и завершить доступный локальный контракт.
2. Запустить сбор командой ниже от пользователя активной сессии панели перед включением каждого профиля. Использовать аргумент `A` для `seqovl` и `B` для `hostfakesplit_md5`. Пока сбор идёт, владелец включает профиль. Одна попытка на профиль. Остаток времени оставить на возврат.

~~~bash
observe_probe() {
    local label=$1 rc=0
    timeout -k 3s 150s env PYTHONPATH="$TREE/src" /usr/bin/python3 -B -P \
        -m xgw.desync.client monitor --seconds 120 --interval 15 \
        --output "$D/probe-$label.jsonl" >"$D/probe-$label.log" 2>&1 || rc=$?
    printf 'OBSERVE_%s_RC=%s\n' "$label" "$rc"
}
~~~

3. Из приватного JSONL использовать только пробу страницы, относящуюся к переключению текущего профиля. Сверить время начала, `fresh`, `policy_matched` и `config_key` по панели. Для каждой попытки записать `state`, `reason`, `phase`, `kind`, `connect_http`, `http`, байты, время и факт запуска CDN. Нулевой CONNECT-код означает отсутствие зарегистрированного ответа CONNECT; при отсутствии поля указать «нет данных». Если результат не попал в свежую выборку текущего профиля, отметить `EVIDENCE=PARTIAL` и указать, какие поля доступны. Старые пробы не использовать для вывода.
4. При устойчивом Active выполнить короткий контроль пути по [ТЗ подтверждения маршрута](https://github.com/1521572-lang/xgw/blob/82de8efa7529d758fc03b3f5d0460380a53edf4a/docs/handoff/P1-NFQUEUE-MATCHED-PATH-THINKCENTRE-2026-12-03.md). При fallback короткий контроль этого профиля пропустить. После обеих попыток вернуть исходное состояние и зафиксировать `PROFILE_RESTORE` и `HOST_FIELDS`. Длинные серии, `COMPARE`, `DRAIN` и `LATENCY` указать как `NOT_RUN`.

## Отчёт

При любом исходе опубликовать один Markdown `docs/reports/<UTC>_p1-nfqueue-selective-probe-evidence.md`. Указать ID `P1-NFQUEUE-SELECTIVE-PROBE-EVIDENCE-THINKCENTRE-2026-12-03`, SHA задания, кандидата, родителя и SHA-256 бандла. Записать `PIN`, `LIVE_BASE`, `CONTRACT`, `WINDOW`, исходы A/B, `EVIDENCE`, `PATH_A`/`PATH_B`, `PROFILE_RESTORE` и `HOST_FIELDS`. Адреса клиента, сессию, идентификаторы конфигурации и сырые журналы оставить у исполнителя.
