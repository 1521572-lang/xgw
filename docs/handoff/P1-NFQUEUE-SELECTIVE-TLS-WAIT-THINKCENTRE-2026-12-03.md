# ThinkCentre · P2-OBS-14 · измерение ожидания TLS в Selective

Сверка рабочего пути `hostfakesplit_md5` принята. Дельты счётчика правила, ID ядра и обновлённого API составили 147, 148 и 148. У `seqovl` остаётся TLS-таймаут пробы страницы. Кандидат публикует уже измеряемые длительности TLS и объёмы TCP через контроллер, панель и клиент наблюдения. [Отчёт сверки счётчиков](https://github.com/1521572-lang/xgw/blob/8c72ada839bf1982e8aff8b4566128a1395f2720/docs/reports/2026-12-03T095500Z_p1-nfqueue-selective-counter-timing.md)

Один ручной прогон DeepSeek Harness на ThinkCentre с Ubuntu 24.04 LTS. Проверки выполняются из распакованного дерева и используют локальный loopback. Для автозапуска нужна регистрация этой группы тестов в рецептуре ThinkCentre. Диагностика рабочей пробы `seqovl` зависит от приёмки и применения поставки в отдельном согласованном окне.

## Закрепление

[Бандл](./artifacts/xgw-p1-nfqueue-selective-tls-wait.bundle) опубликован в том же коммите, что и задание. Выполнить из клона репозитория XGW с `origin`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-selective-tls.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-SELECTIVE-TLS-WAIT-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-nfqueue-selective-tls-wait.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 947e9784fc92e9a804879e9e2c6b3681dbd543fe20b2636a288bfd746665ced4 "$D/candidate.bundle" | sha256sum -c -
git -C "$REPO" clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-selective-tls-wait-20261203
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
test "$SHA" = 8b3a39a669537737d0625a9c0d2171070e2890d6
test "$(git -C "$D/git" rev-parse "$SHA^")" = 5e11c733a13b788520c475d18fb8224d51c496ff
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## Две группы проверок

В той же оболочке использовать абсолютный путь к Python с pytest в `XGW_TEST_PYTHON`, если системный Python не содержит pytest. Снять поля `LoadState`, `ActiveState`, `SubState`, `InvocationID` и `NRestarts` штатных служб до и после проверки. При недоступной зависимости указать `BLOCKED` для затронутой фазы.

~~~bash
PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
cd "$TREE"
run_tests() {
    env PYTHONPATH=src:tests:. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "$PY" -B -P -m pytest \
        -o addopts= -p no:cacheprovider -q "$@"
}
socket_rc=0
run_tests tests/test_checks.py::test_tls_timeout_has_tls_phase_after_connect \
    tests/test_checks.py::test_tls_timeout_counts_bytes_after_connect \
    tests/test_checks.py::test_tls_timeout_respects_deadline \
    tests/test_checks.py::test_tls_deadline_boundary_distinguishes_io_from_setup || socket_rc=$?
printf 'TLS_SOCKET_RC=%s\n' "$socket_rc"
export_rc=0
run_tests tests/test_zapret2.py::test_youtube_page_failure_records_phase_and_preserves_closed_route \
    tests/test_zapret2_panel.py::test_transport_probe_details_are_private_and_revision_bound \
    tests/test_desync_jobs.py::test_monitor_keeps_only_sanitized_tls_wait || export_rc=$?
printf 'TLS_EXPORT_RC=%s\n' "$export_rc"
~~~

- `TLS_SOCKET=PASS` при успешной проверке таймаута после CONNECT, различия лимитов, и нулевого либо положительного объёма входящих данных на локальном TCP-сокете. Указать число успешных и пропущенных тестов.
- `TLS_EXPORT=PASS` при успешной записи `tls_wait` в контроллере, устойчивом fallback и проекции только разрешённых полей для текущей ревизии в панели и клиенте. Проверить, что отсутствие данных и нулевой счётчик интерпретируются раздельно.
- Сопоставить поля служб и указать `HOST_FIELDS=MATCH`, `DIFFER` или `UNAVAILABLE`. `LIVE_SEQOVL` и парные рабочие замеры — `NOT_RUN`.

## Отчёт

При любом исходе опубликовать один Markdown `docs/reports/<UTC>_p1-nfqueue-selective-tls-wait.md`. Указать ID `P1-NFQUEUE-SELECTIVE-TLS-WAIT-THINKCENTRE-2026-12-03`, SHA задания, кандидата `8b3a39a669537737d0625a9c0d2171070e2890d6`, родителя `5e11c733a13b788520c475d18fb8224d51c496ff`, SHA-256 бандла, ОС, `PIN`, `TLS_SOCKET`, `TLS_EXPORT`, `HOST_FIELDS`, `LIVE_SEQOVL` и первое расхождение при наличии. При ошибке закрепления записать `PIN=FAIL` и `NOT_RUN` для остальных технических фаз. Сырые журналы остаются у исполнителя.
