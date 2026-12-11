# ThinkCentre · приёмка установленных клиентов Proton

Рабочая замена 631 файла и точный возврат в VM приняты. `xgw.service` перезапущен один раз, контрольный HTTPS прошёл напрямую и через прокси. В рабочем отчёте запускали запасное окно через `--builtin`, а браузерные снимки сделаны до завершения загрузки данных. Закройте эти проверки на уже установленном пакете. [Отчёт рабочего окна](https://github.com/1521572-lang/xgw/blob/e81a95fcb67672593310fd413269b5e829247f83/docs/reports/2026-12-11T0233Z_proton-code-live-r2.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `proton-installed-clients-2026-12-11-b86f316b` |
| Кандидат проверки | `b86f316b86fbe076b2ed96b9201558fe07c8a6a2` |
| Родитель кандидата | `a7c9be780fdd1fab2d41272d026a2b0e6bee5a48` |
| Исходник установленного пакета | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого Linux-архива R4 | `bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b` |
| Отпечаток установленного пакета | `7482c7c74523aa55` |
| Бандл рабочего окна R2 | `635e9f7fd2a438d12d947a9442aa1369b340ab3c3d55caad314265c4cbf901ed` (уже проверен, новый бандл для этой карточки не нужен) |

Все фазы выполняются от обычного пользователя на ThinkCentre. Команды установки, рестартов и переключения VPN в эту проверку не входят. Для браузера используйте одноразовый вход штатной командой панели. Снимки и журналы с рабочими данными храните локально.

## A. Закрепление

Из рабочего клона укажите полный `TASK_SHA` коммита публикации карточки. В отдельном каталоге извлеките только проверку и ресурсы, с которыми будет сопоставляться ответ установленной панели.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
task=${TASK_SHA:?Укажите полный SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
candidate=b86f316b86fbe076b2ed96b9201558fe07c8a6a2
parent=a7c9be780fdd1fab2d41272d026a2b0e6bee5a48
release=1914cda32d140b71616a1557dafd83abffc46d3e
card=docs/handoff/PROTON-INSTALLED-CLIENTS-THINKCENTRE-2026-12-11.md
check=docs/helpers/proton_installed_check.py
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "${TMPDIR:-/tmp}/xgw-proton-clients.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$candidate"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" rev-parse "$candidate^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$release" "$candidate"
git -C "$repo" diff --quiet "$release" "$candidate" -- src packaging third_party vpn_ui config.example.toml README.md pyproject.toml
git -C "$repo" show "$candidate:$check" >"$work/check.py"
mkdir "$work/ui"
for asset in app.css zapret2.css; do
    git -C "$repo" show "$release:src/xgw/ui/$asset" >"$work/ui/$asset"
done
/usr/bin/python3 -IB -c '
import sys
from pathlib import Path
sys.path.insert(0, "/opt/xgw/lib")
from xgw.gui import app
assert Path(app.__file__).resolve().is_relative_to(Path("/opt/xgw/lib"))
assert app.code_stamp() == "7482c7c74523aa55"
'
printf 'PIN=PASS INSTALLED_CODE=PASS\n'
~~~

При расхождении установленного отпечатка остановите рабочие фазы и сообщите `INSTALLED_CODE=FAIL`. Повтор предыдущего рабочего окна не требуется.

## B. Установленная веб-панель

Укажите абсолютный `WEB_PY` существующего окружения с Playwright и Firefox. Выполняйте C независимо от результата B.

~~~bash
test -x "${WEB_PY:?Укажите абсолютный путь к Python с Playwright}"
[[ "$WEB_PY" = /* ]]
timeout -k 5s 160s "$WEB_PY" -BI "$work/check.py" "$work/ui"
~~~

Помощник проверяет в свежем профиле Firefox экран входа на `/`, затем ждёт `/api/state` и `/api/zapret2/overview` с HTTP 200 и ухода индикатора «Загрузка…». Проверяются светлая и тёмная системные темы, переключатель `/zapret2` и совпадение обоих CSS с исходником релиза. Экран входа обслуживается на `/` без cookie. У страницы управления отдельного GET `/login` нет. Отметьте `WEB_INSTALLED=BLOCKED` с причиной, если браузер или штатный одноразовый вход недоступен. Допустимо дополнить результат визуальной проверкой фокуса клавишей Tab в обеих темах.

## C. Установленный Qt и трей

В графическом сеансе проверьте `/usr/local/bin/xgw gui` с отдельными временными настройками, сеансом и именем локального сокета. Для проверки наличия окна допустим изолированный X11-сеанс. Трей проверяйте только там, где есть рабочая область уведомлений. Текущие окна пользователя оставьте открытыми.

~~~bash
mkdir -m 700 "$work/qt"
export XDG_CONFIG_HOME="$work/qt"
export XGW_GUI_SESSION="$work/qt/session.json"
export XGW_GUI_INSTANCE="xgw-proton-${work##*.}"
/usr/local/bin/xgw gui
~~~

1. Проверьте появление главного окна Proton с картой и встроенной навигацией, затем второй запуск с тем же окружением выводит это окно вперёд. Если доступен штатный вход из окна, используйте его во временном сеансе. Зафиксируйте `QT_PROTON` и `QT_SINGLE_INSTANCE` отдельно.
2. Переключите тёмную и светлую темы в самом окне. Откройте семь разделов в главном окне, один доступный локальный диалог настроек и сверните рейку при ширине менее 760 px. Закройте окно, запустите снова и проверьте сохранённую тему. В режиме с системной рамкой сначала выполните `/usr/local/bin/xgw gui --set-default proton-native` в том же временном профиле. Укажите `QT_THEMES`, `QT_NAV` и `QT_NATIVE`.
3. В доступной области уведомлений проверьте, что пункт открытия GUI поднимает окно. Проверка не требует отключать прежний трей. При отсутствии области уведомлений укажите `TRAY=NOT_RUN` и причину. Для явного сравнения запасное окно можно проверить командой `/usr/local/bin/xgw gui --builtin` после закрытия тестового Proton. Удалите временный профиль только после завершения тестовых процессов.

## D. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите ID, SHA ТЗ, кандидата, исходника релиза, отпечаток и результат каждой фазы. Отдельно укажите `PASS`, `FAIL`, `BLOCKED` или `NOT_RUN` по браузеру, штатному окну, каждой теме и трею. Сохраните локально значения cookie, одноразовые ссылки, сетевые адреса, рабочие журналы и снимки с данными. Приложите краткие шаги и наблюдаемое поведение для каждого `FAIL`. Перед отправкой повторно сверьте статус шлюза без перезапуска служб.
