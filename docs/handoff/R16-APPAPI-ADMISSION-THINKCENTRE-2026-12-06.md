# ThinkCentre · R-16 · допуск к чтению запросов AppAPI

Один непривилегированный прогон на Ubuntu 24.04 LTS. AppAPI слушает только loopback на временном порту. Состояние, телефоны и коды созданы тестами. Заполненные лимиты представлены занятыми разрешениями внутри тестового процесса. [Принятый отчёт R‑17/R‑18](../reports/2026-12-05T235400Z_r17-r18-http-access.md) · [Кандидат](https://github.com/1521572-lang/xgw/commit/f4996ffb17501ce2cf02559da3279ff03368accb)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-r16-appapi-admission-2026-12-06-f4996ffb |
| Кандидат | f4996ffb17501ce2cf02559da3279ff03368accb |
| Родитель | add404970add77e597ac66bd7df703443afbfb2e |
| Принятый предок R-17/R-18 | 56ac9dce348b42c4fefcd5d157ebd39fb94fa11f |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/r16-appapi-admission-20261206 |
| SHA-256 бандла | 0b436c8bffe4ffa385a05306bdc08c989eaab4bebf3adeebd4ce71336fc52160 |

[Бандл](./artifacts/xgw-r16-appapi-admission.bundle)

## A. Закрепление

Задайте TASK_SHA из ссылки на это ТЗ и TEST_PY как абсолютный путь к Python с pytest и тестовыми зависимостями XGW.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r16.XXXXXXXX)
git -C "$repo" fetch --no-tags origin "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r16-appapi-admission.bundle" \
    >"$work/code.bundle"
printf '%s  %s\n' 0b436c8bffe4ffa385a05306bdc08c989eaab4bebf3adeebd4ce71336fc52160 \
    "$work/code.bundle" | sha256sum -c -
git -C "$repo" bundle verify "$work/code.bundle"
git clone -q --bare --no-local "$repo" "$work/git"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r16-appapi-admission-20261206
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = f4996ffb17501ce2cf02559da3279ff03368accb
test "$(git -C "$work/git" rev-parse "$sha^")" = add404970add77e597ac66bd7df703443afbfb2e
git -C "$work/git" merge-base --is-ancestor 56ac9dce348b42c4fefcd5d157ebd39fb94fa11f "$sha"
mkdir "$work/source"
git -C "$work/git" archive "$sha" | tar -xf - -C "$work/source"
~~~

## B. Контракты

~~~bash
cd "$work/source"
"$TEST_PY" -B -m pytest --tb=short --basetemp="$work/pytest" \
    --junitxml="$work/http.xml" \
    tests/test_appapi.py tests/test_notify_page.py tests/test_panel.py \
    tests/test_panel_ipc.py tests/test_panel_read_http.py tests/test_zapret2_status_reader.py
~~~

| Фаза | Условие PASS |
|---|---|
| PIN | Сверены SHA-256 бандла, кандидат, родитель и принятый предок |
| FIRST_CHECK | Неподходящий Host и непригодные заголовки не приводят к чтению тела. Предварительная проверка сохраняет одноразовый номер до проверки подписи и учитывает отзыв телефона |
| PAIR_BUDGET | При занятых местах привязки действие уже привязанного телефона проходит. После освобождения места код привязки работает |
| SIGNED_BUDGET | При занятых местах чтения подписанных тел телефон получает статус без тела запроса. Запрос действия получает 429, не выполняется и после освобождения места может использовать тот же одноразовый номер |
| RELEASE_SLOT | Неполное или прерванное чтение возвращает разрешение в лимит |
| REGRESSION | Привязка, подпись, повтор запроса, чтение состояния, команды, отзыв телефона и чтение записей сохраняют контракт. Укажите результаты AppAPI, панели и IPC, число пропусков и причину |

## C. Отчёт

При любом исходе опубликуйте один обезличенный файл вида <UTC>_r16-appapi-admission.md в docs/reports/ на docs/thinkcentre-updates. Запишите SHA ТЗ и кандидата, версию ОС, итоги фаз и первую ошибку без приватных данных. Полные логи и JUnit оставьте локально. Ключи, подписи и одноразовые коды в отчёт не включайте.
