# ThinkCentre · R-30/R-31 · первый вход и режим шлюза

Приёмка на Ubuntu 24.04 amd64. Проверьте вход в административную панель
без подписок и работающего Xray, предупреждение перед сменой режима и
отображение подтверждённого маршрута. Прогоны используют временный префикс,
loopback, подменённую сеть и Qt offscreen. Рабочие службы, настройки и
подписки в задании не используются. [Кандидат](https://github.com/1521572-lang/xgw/commit/bd9d664e85e6cca9d854a1a0920bea2ea2fc6b0c)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-r30-r31-gateway-mode-2026-12-06-bd9d664e |
| Кандидат | bd9d664e85e6cca9d854a1a0920bea2ea2fc6b0c |
| Родитель | f771dc2f1bc71a7a48b3e0eb941279ad51ef8cc8 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/r30-r31-gateway-mode-20261206 |
| SHA-256 бандла | 5c0cbc8fb6f706bf5738ad03fcfb4f40eecc9efcfc971dd0d7ef0385eee2c05f |

[Бандл](artifacts/xgw-r30-r31-gateway-mode.bundle)

## A. Закрепление

Укажите `TASK_SHA` из постоянной ссылки на карточку, если она есть. Иначе
команда получит коммит публикации карточки из ветки отчётов. Для B и D
задайте `TEST_PY` как абсолютный путь к Python 3.12 с pytest, зависимостями
XGW и PyQt6. Для C нужен Node.js с `node --test`.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
repo=$(git rev-parse --show-toplevel)
remote=https://github.com/1521572-lang/xgw.git
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
parent=f771dc2f1bc71a7a48b3e0eb941279ad51ef8cc8
candidate=bd9d664e85e6cca9d854a1a0920bea2ea2fc6b0c
ref=refs/heads/test/r30-r31-gateway-mode-20261206
card=docs/handoff/R30-R31-GATEWAY-MODE-THINKCENTRE-2026-12-06.md
work=$(mktemp -d /tmp/xgw-r30-r31.XXXXXXXX)
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
task=${TASK_SHA:-$(git -C "$repo" log -1 --format=%H FETCH_HEAD -- "$card")}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" show "$task:$card" >/dev/null
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r30-r31-gateway-mode.bundle" >"$work/code.bundle"
printf '%s  %s\n' 5c0cbc8fb6f706bf5738ad03fcfb4f40eecc9efcfc971dd0d7ef0385eee2c05f \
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
printf 'TASK_SHA=%s\nCANDIDATE_SHA=%s\nWORK=%s\n' "$task" "$candidate" "$work"
~~~

## B. Первый вход и состояние маршрута

~~~bash
cd "$work/src"
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
PYTHONPATH="$work/src/src:$work/src" "$TEST_PY" -m pytest -q \
    tests/test_panel.py tests/test_zapret2_panel.py tests/test_notify_page.py \
    tests/test_daemon.py tests/test_desync_standalone.py
~~~

На первом входе запрос без сессии получает 401. После штатного входа
открываются главная панель, форма первого источника и управление zapret2.
Пустые подписки, отсутствующие участники и остановленный Xray не требуют
менять сеть. Для подтверждённого Standalone видно, что весь шлюз работает
без VPN. Устаревший снимок, другая ревизия политики и блокировка дают
неподтверждённое состояние. После запроса выхода из Standalone статус
`vpn_restoring` сохраняется, пока демон обслуживает переход. Обычный
снимок снимает переходную метку. Отдельно сверьте чтение со страницы LAN.

## C. Веб-интерфейс

~~~bash
cd "$work/src"
node --version
node --test tests/test_zapret2_web_refresh.cjs
~~~

Проверьте обе точки подтверждения. Отмена перехода не отправляет команду.
Подтверждение использует текущую ревизию политики. В предупреждении вход
относится ко всему шлюзу. Возврат требует настроенного сервера, а во время
ожидания скрыты отметки активного VPN. После свежего состояния с готовым
перехватом и сервером обычная индикация восстанавливается.

## D. Qt

~~~bash
cd "$work/src"
QT_QPA_PLATFORM=offscreen PYTHONPATH="$work/src/src:$work/src" "$TEST_PY" -m pytest -q \
    tests/test_gui_model.py tests/test_gui_qt.py tests/test_vpn_ui_window.py
~~~

Сверьте состояние в резервном и основном окнах, подпись при возврате и
отсутствие действующего VPN-сервера на карте до подтверждения. Отдельно
отметьте невозможность запуска Qt или Node, если среда их не предоставляет.

## Отчёт

Опубликуйте `docs/reports/<UTC>_r30-r31-gateway-mode.md` в
`docs/thinkcentre-updates`. Запишите SHA карточки, ветки отчётов,
кандидата и родителя, SHA-256 бандла, исходы `PIN`, `FIRST_RUN`,
`ROUTE_STATE`, `LAN_STATUS`, `WEB_CONFIRMATION` и `QT_STATUS`.
Укажите числа тестов и первую ошибку по каждой фазе. Приёмка относится к
показу состояния и командам на стенде. Проверка рабочего маршрута и
инсталляция остаются отдельными фазами.
