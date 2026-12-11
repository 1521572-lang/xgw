# ThinkCentre · установленный Qt Proton и трей · R2

На установленном `1914cda3` подтверждены веб-панель в обеих темах, загрузка данных на `/` и `/zapret2`, штатное главное окно Proton, один экземпляр, переключение темы и компактная рейка. В первой карточке ошибочно указан полный SHA родителя кандидата. Ниже он исправлен по объекту Git. Повторите сверку и выполните оставшиеся проверки Qt. [Отчёт R1](https://github.com/1521572-lang/xgw/blob/214f1fb00f324f34566f032142a4f020a7de9646/docs/reports/2026-12-11T0600Z_proton-installed-clients.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `proton-installed-clients-r2-2026-12-11-b86f316b` |
| Кандидат проверки | `b86f316b86fbe076b2ed96b9201558fe07c8a6a2` |
| Родитель кандидата | `a7c9be780fdd1fab2d41272d026a2c0c2eb1f9d9` |
| Исходник установленного пакета | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Отпечаток установленного пакета | `7482c7c74523aa55` |
| SHA-256 принятого Linux-архива R4 | `bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b` |
| SHA-256 принятого бандла рабочего окна R2 | `635e9f7fd2a438d12d947a9442aa1369b340ab3c3d55caad314265c4cbf901ed` |

Кандидат, установленный код и результаты веб-проверки из R1 сохраняют силу. Карточка R2 использует те же опубликованные объекты Git. Выполняйте проверки установленного пакета обычным пользователем. Открывайте разделы и диалоги для просмотра, закрывайте диалоги через «Отмена». Установка, рестарты и действия, меняющие трафик или настройки шлюза, в этот проход не входят.

## A. Закрепление

Укажите полный SHA коммита публикации этой карточки в `TASK_SHA`. Сохраните один терминал для команд фаз A и B.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
task=${TASK_SHA:?Укажите полный SHA коммита публикации ТЗ R2}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
candidate=b86f316b86fbe076b2ed96b9201558fe07c8a6a2
parent=a7c9be780fdd1fab2d41272d026a2c0c2eb1f9d9
release=1914cda32d140b71616a1557dafd83abffc46d3e
card=docs/handoff/PROTON-INSTALLED-CLIENTS-R2-THINKCENTRE-2026-12-11.md
repo=$(git rev-parse --show-toplevel)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$candidate"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" rev-parse --verify "$candidate^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$release" "$candidate"
git -C "$repo" diff --quiet "$release" "$candidate" -- src packaging third_party vpn_ui config.example.toml README.md pyproject.toml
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

При расхождении укажите `PIN=FAIL` или `INSTALLED_CODE=FAIL` и остановитесь перед запуском клиентов из этой карточки.

## B. Встроенные разделы после входа и сохранение темы

Откройте штатный Proton в отдельном профиле. Для запуска воспользуйтесь графическим сеансом пользователя или существующим Xvfb. В выделенном профиле сеанс и локальный сокет изолированы от текущих окон.

~~~bash
work=$(mktemp -d "${TMPDIR:-/tmp}/xgw-proton-qt-r2.XXXXXXXX")
mkdir -m 700 "$work/profile"
export XDG_CONFIG_HOME="$work/profile"
export XGW_GUI_SESSION="$work/profile/session.json"
export XGW_GUI_INSTANCE="xgw-proton-qt-r2-${work##*.}"
/usr/local/bin/xgw gui
~~~

Войдите кнопкой «Войти в панель». Если в Xvfb недоступен диалог `pkexec`, закройте только тестовое окно и создайте отдельный сеанс командой ниже в том же терминале. Она использует установленный `LoginFlow` и ранее подтверждённую команду `sudo -n xgw panel --gui-login`. Установленный клиент погасит одноразовый код и сохранит сеанс только во временный файл. После `QT_TEST_LOGIN=PASS` снова запустите `/usr/local/bin/xgw gui` с тем же окружением. Если штатная выдача кода недоступна, укажите `QT_LOGIN=BLOCKED` и продолжите C.

~~~bash
timeout -k 3s 30s /usr/bin/python3 -IB - <<'PY' || printf 'QT_TEST_LOGIN=BLOCKED\n'
import os
import sys
from pathlib import Path

from PyQt6.QtCore import QCoreApplication, QTimer

sys.path.insert(0, "/opt/xgw/lib")
from xgw.gui import client, login, model

app = QCoreApplication([])
path = Path(os.environ["XGW_GUI_SESSION"])
profile = Path(os.environ["XDG_CONFIG_HOME"])
if path.parent != profile or path.exists() or path.is_symlink():
    sys.exit("Для проверки нужен новый временный файл сеанса")

api = client.ApiClient(None)
flow = login.LoginFlow(
    api.exchange, command=lambda: (
        "/usr/bin/sudo", ["-n", "/usr/local/bin/xgw", "panel", "--gui-login"],
    ),
)

def finish(session, _error):
    if session is None:
        app.exit(1)
        return
    try:
        model.save_session(path, session)
    except OSError:
        app.exit(1)
        return
    app.exit(0)

flow.finished.connect(finish)
QTimer.singleShot(0, flow.start)
QTimer.singleShot(25_000, lambda: app.exit(1))
result = app.exec()
if result == 0:
    print("QT_TEST_LOGIN=PASS")
sys.exit(result)
PY
~~~

1. Дождитесь актуального состояния. Откройте `zapret2`, «Устройства», «Трафик», «Диагностика», «Подписки», «Серверы» и «Ещё» через рейку внутри главного окна. Для каждого раздела зафиксируйте итог загрузки или видимое сообщение об ошибке. Проверьте возврат к карте через «К карте» и `Esc`. Отметьте `QT_NAV` и способ штатного получения сеанса (`pkexec` или `sudo -n`).
2. Откройте доступный диалог настроек внутри раздела и отмените его. Проверьте читаемость основного окна, открытого раздела и диалога в обеих темах. Оставьте светлую тему, закройте тестовое окно и запустите его повторно с тем же профилем. Укажите `QT_DIALOG` и `QT_THEME_REOPEN`.

## C. Системная рамка и трей

- Системную рамку проверяйте под оконным менеджером. После закрытия тестового окна выполните `/usr/local/bin/xgw gui --set-default proton-native` в том же профиле и снова запустите `/usr/local/bin/xgw gui`. Убедитесь, что окно Proton получает системную рамку и реагирует на системные кнопки. Запишите `QT_NATIVE` и тип графического сеанса. Если менеджер недоступен, запишите `QT_NATIVE=NOT_RUN`.
- В рабочей области уведомлений выберите у уже запущенного значка «Открыть XGW». Проверьте, что открывается или поднимается штатное окно, а повторный выбор сохраняет то же окно. Не запускайте `xgw tray --replace`. Если есть только изолированный X11-сеанс, используйте отдельное тестовое окружение с уже доступным оконным менеджером и областью уведомлений. При отсутствии области уведомлений или разрешённого доступа к графическому сеансу запишите `TRAY=NOT_RUN` и точную причину.
- После проверки закройте только тестовые процессы. Когда они завершатся, удалите временный профиль с файлом сеанса. Повторно сверьте статус шлюза без перезапуска служб.

## D. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите ID, SHA ТЗ, кандидата, фактического родителя, исходника релиза и отпечаток. Укажите отдельный результат `PIN`, `INSTALLED_CODE`, `QT_LOGIN`, `QT_NAV`, `QT_DIALOG`, `QT_THEME_REOPEN`, `QT_NATIVE` и `TRAY`. Веб-проверка унаследована из отчёта R1. Если не хватает оконного менеджера или доступа к рабочему сеансу, завершите остальные фазы и приложите причину для каждой недоступной проверки. Cookie, одноразовые коды, рабочие журналы и снимки с данными оставьте локально.
