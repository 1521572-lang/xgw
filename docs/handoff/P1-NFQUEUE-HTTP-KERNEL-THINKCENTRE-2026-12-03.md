# ThinkCentre · P2-OBS-14 · HTTP через NFQUEUE в изоляции

DeepSeek Harness выполняет один ручной прогон на ThinkCentre с Ubuntu 24.04 LTS. Цель — проверить, что неизменное расписание HTTP даёт наблюдаемый прирост ID и нулевые потери доставки в реальной NFQUEUE. Стенд использует отдельное сетевое пространство с одним loopback. Обработчик выносит только вердикты ACCEPT для ответов временного HTTP-сервера. Для автозапуска нужна регистрация этой фазы в рецептуре ThinkCentre. Парные рабочие замеры ждут согласования окна, источника и маршрута нагрузки. [Последний отчёт рабочего окна](https://github.com/1521572-lang/xgw/blob/ccd7ae096ef60da14e9723f8c1f79abbb8f11f97/docs/reports/2026-12-03T075400Z_p1-nfqueue-matched-window.md) · [ТЗ рабочего окна](https://github.com/1521572-lang/xgw/blob/001fa0ac45e7868ca63539b4bf7b35b6b00e66c6/docs/handoff/P1-NFQUEUE-MATCHED-WINDOW-THINKCENTRE-2026-12-03.md)

## Закрепление

[Бандл](./artifacts/xgw-p1-nfqueue-http-kernel.bundle) опубликован в том же коммите, что и задание. Выполнить из клона репозитория XGW с `origin`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-http-kernel.XXXXXXXX)
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-HTTP-KERNEL-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-nfqueue-http-kernel.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 20140f997a3c9f2bc98b9b3792f2c9cfad92da10b78e039779502c4acc308e08 "$D/candidate.bundle" | sha256sum -c -
git -C "$REPO" clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-http-kernel-20261203
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
test "$SHA" = 8634d3531a7d09e60f574c662d32eb97ec51e158
test "$(git -C "$D/git" rev-parse "$SHA^")" = 83c561992893a8e7ca844954e3d5f08b312cf87c
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## Изолированный прогон

Требуются `ip`, `nft`, `unshare`, `libnetfilter_queue.so.1` и привилегированный запуск ровно этой фазы. Снять до и после поля `LoadState`, `ActiveState`, `SubState`, `InvocationID`, `ExecMainStartTimestampMonotonic` и `NRestarts` для `xgw.service`, `xgw-xray.service` и активных `xgw-singbox*.service`. При отказе `sudo -n` запросить доступ для точной команды, при его отсутствии записать `HTTP_QUEUE=BLOCKED_ACCESS`. При недоступной зависимости, например библиотеке или NFQUEUE в ядре, записать `HTTP_QUEUE=BLOCKED_DEPENDENCY`.

~~~bash
run_http_lab() (
    local host_ns lab
    host_ns=$(stat -Lc %i /proc/self/ns/net) || return
    lab=$(sudo -n /usr/bin/mktemp -d /run/xgw-worker-diag.XXXXXXXX) || return
    trap 'sudo -n /usr/bin/rm -rf -- "$lab"' EXIT
    git -C "$D/git" archive "$SHA" src/xgw docs/helpers/nfq_http_fixture.py docs/helpers/worker_queue_check.py |
        sudo -n /usr/bin/tar --no-same-owner --no-same-permissions -xf - -C "$lab" || return
    LC_ALL=C sudo -n /usr/bin/timeout -k 3s 90s \
        /usr/bin/unshare --net --propagation private /usr/bin/python3 -I -B \
        "$lab/docs/helpers/worker_queue_check.py" --out "$lab" --host-netns "$host_ns" --http-only
)
rc=0
run_http_lab >"$D/http.log" 2>&1 || rc=$?
printf 'HTTP_QUEUE_RC=%s\n' "$rc"
~~~

- Для `HTTP_QUEUE=PASS` нужны код 0 и маркер `NFQUEUE_HTTP_LAB_OK`. В прямом контроле очередь отсутствует. В каждой из трёх серий ожидаются 40 успешных запросов, 0 ошибок и 737 280 байт.
- В A и B очередь сохраняет владельца в пределах серии, даёт положительный прирост ID, глубина на границах серии равна нулю, дельты сбросов и отказов netlink равны нулю. Число ID может отличаться из-за сегментации и состояния TCP. Привести дельты и p50/p95 HTTP-клиента отдельно для объектов 4 и 32 КиБ. При расхождении записать первое и указать `HTTP_QUEUE=FAIL` либо `PARTIAL`, если часть серий подтверждена.
- `COMPARE`, `DRAIN` и `LATENCY` рабочего окна указать как `NOT_RUN`. Окончание серии с нулевой глубиной не подтверждает переход от положительной глубины к нулю.

## Отчёт

При любом исходе опубликовать один Markdown `docs/reports/<UTC>_p1-nfqueue-http-kernel.md`. Указать ID `P1-NFQUEUE-HTTP-KERNEL-THINKCENTRE-2026-12-03`, SHA задания, кандидата `8634d3531a7d09e60f574c662d32eb97ec51e158`, родителя `83c561992893a8e7ca844954e3d5f08b312cf87c`, SHA-256 бандла, ОС, версию ядра, `PIN`, `HTTP_QUEUE`, `HOST_FIELDS`, фазы рабочего окна и фактические агрегаты. При ошибке закрепления записать `PIN=FAIL`, `HTTP_QUEUE=NOT_RUN`. Частные пути, адреса и журналы оставить у исполнителя.
