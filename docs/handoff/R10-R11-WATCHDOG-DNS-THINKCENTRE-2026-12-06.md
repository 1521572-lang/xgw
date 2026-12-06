# ThinkCentre · R-10/R-11 · запросы watchdog и порядок ответов DNS

Приёмка на Ubuntu 24.04 amd64. Сравните прежний код и кандидат на
управляемых последовательностях потоков. Источник запросов — панель,
получатель — шаг watchdog. DNS-ответы подставляются локально. Рабочие
службы, адреса подписок и сеть для этой проверки не задействованы.
[Кандидат](https://github.com/1521572-lang/xgw/commit/e2b1f93d051e16af107e9dc160680c87f05606c3)

| Поле | Закреплённое значение |
|---|---|
| ID | p2-r10-r11-watchdog-dns-2026-12-06-e2b1f93d |
| Кандидат | e2b1f93d051e16af107e9dc160680c87f05606c3 |
| Родитель для сравнения | 5da752281650d1fac5210abddaa3cd611263fe8d |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/r10-r11-watchdog-dns-20261206 |
| SHA-256 бандла | 569abc4c5babec8fe6cee702bdd24cbbeb667ea09f85ca7c22efd221638c51d5 |

[Бандл](artifacts/xgw-r10-r11-watchdog-dns.bundle)

## A. Закрепление

Укажите `TASK_SHA` из постоянной ссылки на карточку, если она есть.
Иначе команда выберет коммит публикации карточки из ветки отчётов.
`TEST_PY` — абсолютный путь к Python 3.12 с pytest и зависимостями XGW.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
repo=$(git rev-parse --show-toplevel)
remote=https://github.com/1521572-lang/xgw.git
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
parent=5da752281650d1fac5210abddaa3cd611263fe8d
candidate=e2b1f93d051e16af107e9dc160680c87f05606c3
ref=refs/heads/test/r10-r11-watchdog-dns-20261206
card=docs/handoff/R10-R11-WATCHDOG-DNS-THINKCENTRE-2026-12-06.md
work=$(mktemp -d /tmp/xgw-r10-r11.XXXXXXXX)
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
task=${TASK_SHA:-$(git -C "$repo" log -1 --format=%H FETCH_HEAD -- "$card")}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" show "$task:$card" >/dev/null
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r10-r11-watchdog-dns.bundle" >"$work/code.bundle"
printf '%s  %s\n' 569abc4c5babec8fe6cee702bdd24cbbeb667ea09f85ca7c22efd221638c51d5 \
    "$work/code.bundle" | sha256sum --strict -c -
if ! git -C "$repo" cat-file -e "$base^{commit}"; then
    git -C "$repo" fetch --no-tags "$remote" "$base"
fi
git clone --quiet --shared --no-checkout "$repo" "$work/src"
git -C "$work/src" bundle verify "$work/code.bundle"
git -C "$work/src" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/src" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/src" rev-parse "$candidate^")" = "$parent"
git -C "$work/src" switch --detach "$candidate"
git clone --quiet --shared --no-checkout "$work/src" "$work/baseline"
git -C "$work/baseline" switch --detach "$parent"
printf 'TASK_SHA=%s\nCANDIDATE_SHA=%s\nWORK=%s\n' "$task" "$candidate" "$work"
~~~

## B. Родитель и кандидат

Только в отдельное дерево родителя скопируйте два файла с новыми тестами.
Код и остальные фикстуры родителя остаются его собственными. Код возврата
1 на родителе ожидаем для воспроизведённых гонок. Разберите причины каждого
отказа. Ошибки загрузки, неподготовленная среда и таймаут ожидания
потока сами по себе дефект не подтверждают.

~~~bash
cases=(
    tests/test_engine.py::test_slow_negative_dns_reply_cannot_overwrite_newer_answer
    tests/test_engine.py::test_manual_reset_prevents_return_of_an_earlier_negative_reply
    tests/test_engine.py::test_slow_positive_dns_reply_cannot_reopen_a_newly_quarantined_domain
    tests/test_daemon.py::test_manual_requests_are_kept_when_the_panel_still_calls_the_previous_daemon
    'tests/test_daemon.py::test_background_build_discards_stale_inputs[dns_refresh]'
)
cp "$work/src/tests/"{test_engine,test_daemon}.py "$work/baseline/tests/"
cd "$work/baseline"
test "$(git rev-parse HEAD)" = "$parent"
test -z "$(git diff --name-only -- src)"
baseline_status=0
PYTHONPATH="$work/baseline/src:$work/baseline" "$TEST_PY" -m pytest -q "${cases[@]}" || baseline_status=$?
printf 'BASELINE_EXIT=%s\n' "$baseline_status"

cd "$work/src"
test "$(git rev-parse HEAD)" = "$candidate"
PYTHONPATH="$work/src/src:$work/src" "$TEST_PY" -m pytest -q "${cases[@]}"
~~~

Разметьте отдельно потерю команды при смене экземпляра демона, пришедшие
во время смены команды, повтор целевого замера, устаревшие положительные
и отрицательные ответы DNS, ручной сброс карантина и отбрасывание фоновой
сборки. При одновременных запросах подтверждается последнее актуальное
наблюдение. Пока DNS ждёт ответ, кнопка «Обновить» доступна, а сброс
уменьшает карантин сразу. Новый ручной запрос после чтения очереди
сохраняется на следующую обработку.

## C. Смежные контракты

~~~bash
cd "$work/src"
PYTHONPATH="$work/src/src:$work/src" "$TEST_PY" -m pytest -q \
    tests/test_engine.py tests/test_daemon.py tests/test_panel.py tests/test_scan_pacing.py
~~~

Сверьте сроки DNS-кэша и карантина, сохранение прежнего адреса при
недоступности резолвера, совместимость кнопок панели, порядок фоновых
сборок и сканов. Замеры работы внешнего DNS не входят в этот прогон.

## Отчёт

Опубликуйте `docs/reports/<UTC>_r10-r11-watchdog-dns.md` в
`docs/thinkcentre-updates`. Запишите SHA карточки, ветки отчётов,
кандидата и родителя, SHA-256 бандла, исходы `PIN`, `BASELINE`,
`REQUEST_HANDOFF`, `DNS_ORDER`, `DNS_RESET`, `STALE_BUILD` и
`CONTRACTS`. Дайте числа и первые ошибки по родителю и кандидату.
Подтверждённое расхождение родителя и результат кандидата укажите
раздельно. Для PASS нужны правильные итоги детерминированных
контрактов, измерения рабочего трафика сюда не входят.
