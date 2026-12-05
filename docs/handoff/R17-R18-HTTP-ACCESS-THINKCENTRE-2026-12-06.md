# ThinkCentre · R-17 и R-18 · вход на страницу статуса и отзыв сессий

Один непривилегированный прогон на Ubuntu 24.04 LTS. Страница статуса и панель слушают loopback на временных портах. Токены и состояние создаются в каталоге тестов. Приёмка использует синтетическое состояние шлюза. [Принятый отчёт R‑08](../reports/2026-12-05T232500Z_r08-panel-status-recovery.md) · [Код](https://github.com/1521572-lang/xgw/commit/56ac9dce348b42c4fefcd5d157ebd39fb94fa11f)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-r17-r18-http-access-2026-12-06-56ac9dce |
| Кандидат | 56ac9dce348b42c4fefcd5d157ebd39fb94fa11f |
| Принятый родитель R-08 | a319f30bc4c6c4fcb788fc8bad5b76b4c8c29bf6 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/r17-r18-http-20261206 |
| SHA-256 бандла | fe3c86da2772388845eea64fba5e4e0f12d9ea2c61cef4769005c877f5d98071 |

[Бандл](./artifacts/xgw-r17-r18-http.bundle)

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
work=$(mktemp -d /tmp/xgw-r17-r18.XXXXXXXX)
git -C "$repo" fetch --no-tags origin "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r17-r18-http.bundle" >"$work/code.bundle"
printf '%s  %s\n' fe3c86da2772388845eea64fba5e4e0f12d9ea2c61cef4769005c877f5d98071 \
    "$work/code.bundle" | sha256sum -c -
git -C "$repo" bundle verify "$work/code.bundle"
git clone -q --bare --no-local "$repo" "$work/git"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r17-r18-http-20261206
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = 56ac9dce348b42c4fefcd5d157ebd39fb94fa11f
test "$(git -C "$work/git" rev-parse "$sha^")" = a319f30bc4c6c4fcb788fc8bad5b76b4c8c29bf6
mkdir "$work/source"
git -C "$work/git" archive "$sha" | tar -xf - -C "$work/source"
~~~

## B. Контракты HTTP и регрессии

~~~bash
cd "$work/source"
"$TEST_PY" -B -m pytest --tb=short --basetemp="$work/pytest" \
    --junitxml="$work/http.xml" \
    tests/test_notify_page.py tests/test_panel.py tests/test_panel_ipc.py \
    tests/test_panel_read_http.py tests/test_zapret2_status_reader.py tests/test_install.py
~~~

В JUnit выделите сценарии ниже. При PANEL_ROTATION тестовый процесс остаётся одним между первым входом, заменой и удалением файла. Для проверки границы LAN/WAN доступно обновлённое штатное задание tests/stand/test_machine.py на одноразовой машине со штатной последовательностью установки. Если стенд не предусмотрен для этого прогона, укажите LAN_WAN_STAND=NOT_RUN.

| Фаза | Условие PASS |
|---|---|
| PIN | SHA бандла, кандидат и принятый родитель сверены |
| STATUS_LOGIN | Форма принимает корректный токен и возвращает 303 на корень с HttpOnly и SameSite=Strict. По cookie доступны HTML и JSON. Старый URL не создаёт сессию |
| STATUS_LIMITS | Используются штатный ограниченный сервер и предельный срок чтения. Некорректная форма и запрос с чужого источника отклоняются. GET и HEAD сохраняют прежнюю семантику чтения |
| PANEL_ROTATION | Старые GET и POST получают отказ после замены. Новый одноразовый вход проходит. Удаление файла и создание нового токена отзывают прежнюю cookie без перезапуска |
| REGRESSION | В остальных тестах панели, IPC, читателя статуса и установщика нет регрессий. Укажите счётчики и причины пропусков |
| LAN_WAN_STAND | При доступном nspawn тест страницы прошёл из LAN, с WAN доступа нет |

## C. Отчёт

При любом исходе опубликуйте один обезличенный файл вида <UTC>_r17-r18-http-access.md в docs/reports/ на docs/thinkcentre-updates. Укажите SHA ТЗ и кандидата, версию ОС, итоги фаз и первую ошибку без приватных данных. Сохраните локально логи и JUnit. Значения заголовков Cookie и Set-Cookie, токенов и кодов входа не переносите в отчёт.
