# ThinkCentre · воспроизведение реконсиляции на синтетических снимках

Задание `P1-NFQUEUE-SELECTIVE-RECONCILE-REPLAY-THINKCENTRE-2026-12-03`. ThinkCentre подтвердил путь через очередь (+1 084 по правилу и ID). Четвёртый снимок был в `active`, поэтому сценарий `pending route_reconcile` остался без проверки на машине. Штатное контрольное сравнение после окна пришлось пересчитать вручную из-за неверного пути к файлу. Новый прогон проверяет оба интерфейса на синтетических файлах в отдельном временном каталоге. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/03ffc841d755f3c808cd3adf9ab7ffc853a2322e/docs/reports/2026-12-03T203806Z_p1-nfqueue-selective-profile-reconcile.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS. Действия ограничены Git и тестами во временном каталоге. Автозапуск зависит от регистрации изолированной рецептуры на ThinkCentre.

## A. Закрепление кандидата

Выполните из полного клона с `origin`. [Бандл](./artifacts/xgw-p1-nfqueue-selective-reconcile-replay.bundle)

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-selective-reconcile-replay.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-SELECTIVE-RECONCILE-REPLAY-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
git -C "$REPO" show "$TASK:docs/handoff/artifacts/xgw-p1-nfqueue-selective-reconcile-replay.bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 48e563b43fa3ad326e4895fd21e0a7388a8cd8822a0aac5f1d72df1a442d1f66 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-selective-reconcile-replay-20261203
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
test "$SHA" = 5b6db282001653ffa8415ca405ebf32cb596a6eb
test "$(git -C "$D/git" rev-parse "$SHA^")" = 2f7b2c7fd1dadd26e7c87877f3863348dcc5f283
git -C "$D/git" diff --exit-code eff172623763099b25565eb1affedb802134ffea "$SHA" \
    -- src packaging third_party vpn_ui config.example.toml
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## B. Воспроизведение на синтетических файлах

Запустите из закреплённого архива с доступным Python 3 и pytest. Тесты `RECONCILE_REPLAY` сопоставляют пятый снимок после `pending` с журналом чтений. При неизменном владельце и непрерывной очереди ожидается `COUNTERS_OBSERVED`. При пропуске слушателя ожидается `END_STATE_UNCONFIRMED` с сохранённой дельтой серии. `COMPARE_WINDOW_REPLAY` проверяет три стандартных файла в одном каталоге, корректные числа, пустой и отсутствующий файлы. Успешные синтетические сценарии подтверждают интерфейс помощника на Ubuntu 24.04.

~~~bash
cd "$TREE"
run_check() {
    local phase=$1 code
    shift
    if env PYTHONPATH=src:tests:. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 5s 90 "${XGW_TEST_PYTHON:-/usr/bin/python3}" -B -P -m pytest \
        -q -o addopts= -p no:cacheprovider "$@"; then
        printf '%s=PASS\n' "$phase"
    else
        code=$?
        printf '%s=FAIL exit=%s\n' "$phase" "$code"
    fi
}
run_check CONTRACTS tests/test_selective_https_latency.py tests/test_selective_tls_queue.py \
    tests/test_selective_probe_watch.py tests/test_desync_monitor_queue.py
run_check RECONCILE_REPLAY \
    tests/test_selective_tls_queue.py::test_profile_path_cli_reads_followup_and_queue_files
run_check COMPARE_WINDOW_REPLAY \
    tests/test_selective_https_latency.py::test_compare_window_uses_standard_files_and_reports_incomplete_input
~~~

Стандартная команда пересчёта готового окна — `python3 -m docs.helpers.selective_https_latency compare-window "$OUT"`. Ей достаточно одного каталога со штатными файлами. Тест запускает ту же точку входа с синтетическими рядами, без HTTPS-запросов.

## Отчёт

При любом исходе опубликуйте один Markdown `docs/reports/<UTC>_p1-nfqueue-selective-reconcile-replay.md` в `docs/thinkcentre-updates`. Укажите ID, SHA ТЗ, кандидата `5b6db282001653ffa8415ca405ebf32cb596a6eb`, родителя `2f7b2c7fd1dadd26e7c87877f3863348dcc5f283`, SHA-256 бандла, ОС, `PIN`, `CONTRACTS`, `RECONCILE_REPLAY` и `COMPARE_WINDOW_REPLAY`. Для проверки на рабочем шлюзе укажите `LIVE_GATEWAY=NOT_RUN`. Публикуйте обезличенные исходы, количество тестов и первое расхождение.
