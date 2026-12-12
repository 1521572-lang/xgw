# ThinkCentre · GUI XGW · быстрый доступ и подготовка архива

Flash, выполните один проход на Ubuntu 24.04. В [предыдущей репетиции](https://github.com/1521572-lang/xgw/blob/6e5bab15f9b36a30b7e9188cdb04e5dfb5318da6/docs/reports/2026-12-12T1717Z_gui-dashboard-prefix.md) прошли WAN, трей и возврат старого кода. Отключённая «Открыть XGW» сохраняла акцентный цвет. В этой версии исправлены оформление и положение карточки при изменении длины статуса. Помощник установки сопоставляет файлы с манифестом, снятым перед заменой. Число файлов выросло с 631 до 632 при добавлении `locations.py`.

Рабочая версия остаётся без изменений. Все команды без sudo. Не запускайте `proton_code_live` на машине, не меняйте зафиксированный в нём SHA прежнего архива. Тесты этого модуля используют временный каталог, имитацию служб и контрольных запросов. Не трогайте рабочий значок, службы, настройки, соединения или графический сеанс. Нужен один обезличенный отчёт при любом исходе.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `gui-quick-release-2026-12-12-f71731f7` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/f71731f77a8cb843ee6745b9a8c5c2d57281ceb7) | `f71731f77a8cb843ee6745b9a8c5c2d57281ceb7` |
| Родитель и предок бандла | `df0d0884f62ce1d200f6a9d81690b77b007a56cb` |
| Ветка бандла | `refs/heads/test/gui-quick-release-20261212` |
| SHA-256 бандла | `4bf7128398bfd95cd38f773fb4f98308494a8b67c846c08649d70d3f5ee41e14` |
| Предыдущая репетиция | `de473522f59512d99b77b74bf19296a06bace545` |
| База рабочей версии | `1914cda32d140b71616a1557dafd83abffc46d3e` |

## A. Закрепление

В Bash из имеющегося клона задайте полный SHA публикации ТЗ из NEXT_STEP в `TASK_SHA`. Используйте Python с PyQt6, QtSvg и pytest из R3, при необходимости укажите абсолютный `TEST_PY`. Все шаги в одной оболочке.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
code=f71731f77a8cb843ee6745b9a8c5c2d57281ceb7
parent=df0d0884f62ce1d200f6a9d81690b77b007a56cb
ref=refs/heads/test/gui-quick-release-20261212
card=docs/handoff/GUI-QUICK-RELEASE-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-gui-quick-release.bundle
prior=de473522f59512d99b77b74bf19296a06bace545
baseline=1914cda32d140b71616a1557dafd83abffc46d3e
repo=$(git rev-parse --show-toplevel)
run=$(mktemp -d /var/tmp/xgw-dashboard-prefix.XXXXXXXX)
mkdir "$run"/{checkout,baseline,tmp,shots,config}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$prior" "$baseline"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$run/code.bundle"
printf '%s  %s\n' 4bf7128398bfd95cd38f773fb4f98308494a8b67c846c08649d70d3f5ee41e14 \
    "$run/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$run/code.bundle"
test "$(git bundle list-heads "$run/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$run/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" diff --check "$parent" "$code"
files=(docs/helpers/gui_dashboard_prefix.py docs/helpers/install_code_readiness.py
       docs/helpers/proton_code_live.py src/xgw/trayapp.py tests/test_gui_qt.py
       tests/test_proton_code_live.py)
git -C "$repo" diff --name-only "$parent" "$code" >"$run/files"
printf '%s\n' "${files[@]}" | cmp - "$run/files"
test "$(git -C "$repo" diff --name-only "$prior" "$code" -- \
    src vpn_ui packaging config.example.toml)" = src/xgw/trayapp.py
git -C "$repo" archive "$baseline" src/xgw vpn_ui packaging config.example.toml \
    | tar -xf - -C "$run/baseline"
git -C "$repo" archive "$code" | tar -xf - -C "$run/checkout"
cd "$run/checkout"
py=${TEST_PY:-python3}
export PYTHONPATH="$PWD:$PWD/src" PYTHONDONTWRITEBYTECODE=1 TMPDIR="$run/tmp"
printf 'PIN=PASS\n'
~~~

При расхождении PIN остановитесь и опишите причину. После PIN сохраните результат каждой доступной фазы.

## B. Контракты и исходное состояние

~~~bash
phase() {
    local name=$1 rc=0
    shift
    "$@" >"$run/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
    tail -n 10 "$run/$name.log"
}
phase QT "$py" -B -c 'from PyQt6 import QtCore, QtSvg, QtWidgets; print(QtCore.PYQT_VERSION_STR, QtCore.QT_VERSION_STR)'
phase LINT ruff check --no-cache "${files[@]}"
suite() {
    local name=$1
    shift
    phase "$name" env QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 \
        XDG_CONFIG_HOME="$run/config" XGW_DASHBOARD_SCREENSHOTS="$run/shots" \
        "$py" -B -m pytest -o addopts= -p no:cacheprovider -q -rs \
        --junitxml="$run/$name.xml" "$@"
}
suite TRAY tests/test_gui_qt.py tests/test_tray.py
suite INSTALL tests/test_gui_dashboard_prefix.py tests/test_install_code_readiness.py \
    tests/test_install_code_live.py tests/test_proton_code_live.py
suite PACKAGE tests/test_build_release.py tests/test_gui_home_install.py
ls -1 "$run/shots"
phase HOST "$py" -B - "$run/baseline" <<'PY'
import sys
from pathlib import Path
from docs.helpers.install_code_readiness import readiness

info = readiness(Path(sys.argv[1]), Path.cwd(), Path("/"))
print("HOST", info["state"], "MISSING", info["missing"], "EXTRA", info["extra"],
      "DRIFT", info["drift"])
PY
~~~

Сверьте JUnit. Ожидаются TRAY 70, INSTALL 30, PACKAGE 26 без пропусков. Назовите отдельно результаты двух тем и изменения высоты при появлении и исчезновении второй строки статуса. Сравните `quick-{dark,light}-{enabled,disabled}.png` и `quick.png`. На включённой основной кнопке остаётся фиолетовый акцент. На отключённой фон совпадает с фоном неактивных вторичных кнопок. Проверьте читаемость. Для `test_proton_code_live.py` нужны три исхода с успешными тестами, включая откат при отказе HTTPS и при изменении хеша файла с сохранением числа путей. HOST должен показать BASELINE без расхождений. При другом результате зафиксируйте отличие и продолжайте изолированные фазы.

## C. Репетиция с действующей областью уведомлений

До команды подготовьтесь открыть меню **фиолетового значка T** с подсказкой **XGW TEST**. В графическом сеансе при наличии доступа к области уведомлений оставьте `--tray`. Если рабочий стол недоступен для взаимодействия, уберите только этот флаг.

~~~bash
rc=0
env -u QT_QPA_PLATFORM "$py" -B -m docs.helpers.gui_dashboard_prefix \
    "$run/baseline" --tray 2>&1 | tee "$run/prefix.log" || rc=$?
printf 'REHEARSAL RC=%s\n' "$rc"
~~~

1. BASELINE и PREFIX должны дать PASS. Штатный метод `Installer._code()` ставит старую и новую версии в один временный каталог. Проверьте последовательность MANIFEST=MATCH с числами 631, 632 и после восстановления снова 631. Эти числа относятся к указанным двум ревизиям. Код сравнивает каждый путь и хеш, запомненные перед установкой. Полная системная установка не выполняется.
2. WAN работает без входа и без HTTP. На единственном интерфейсе маршрута IPv4 по умолчанию метод панели читает четыре снимка. Помощник сверяет ifindex и границы счётчиков с ядром, затем три скорости приёма и отдачи с точками графика. Остальные данные окна взяты из фикстуры. Требуются `COUNTERS=4 INTERVALS=3 ACTIVITY=YES` и WAN=PASS. Отсутствие активности, смена или неоднозначность маршрута дают BLOCKED. Не создавайте трафик ради результата.
3. После `TRAY_TEST_READY` в течение 150 секунд через меню **только тестового значка T** выберите «Быстрый доступ». Проверьте текст «ТЕСТ XGW», доступность всей карточки в пределах экрана и три отключённые кнопки с приглушённым фоном. У «Открыть XGW» должен исчезнуть фиолетовый акцент. Подождите `QUICK=VISIBLE`, закройте Esc. Если меню не поддерживается, попробуйте среднюю кнопку по T. Укажите способ, событие QUICK_MENU либо ACTIVATION, наличие QUICK=CLOSED и результат TRAY. Если значок нельзя надёжно отличить от рабочего, дождитесь тайм-аута. Не имитируйте результат прямым вызовом обработчика.
4. RESTORE должен дать PASS даже при блокировке WAN или трея. Помощник заново устанавливает базовую версию в том же каталоге, сравнивает содержимое и режимы файлов с исходными, затем удаляет временный префикс. Это репетиция возврата из исходников, без проверки аварийного восстановления рабочей машины.

RC 0 означает успех обеих фаз и возврата. RC 77 означает BLOCKED хотя бы в одной фазе. При другом коде или отсутствии RESTORE=PASS разберите первую ошибку. Не подменяйте отсутствие GUI реальным значком шлюза.

## D. Две сборки и проверка состава

Выполните независимо от доступности трея. Архив проверьте с его штатной контрольной суммой и сопоставьте обе сборки побайтно. Распакуйте локальную сборку только во временный каталог и сверьте хеши всех файлов, используемых при смене версии.

~~~bash
phase BUILD1 "$py" -B packaging/build_release.py --output "$run/dist1"
phase BUILD2 "$py" -B packaging/build_release.py --output "$run/dist2"
phase ARCHIVE "$py" -B - "$run" <<'PY'
import hashlib
import subprocess
import sys
import tarfile
from pathlib import Path
from docs.helpers.install_code_readiness import manifest

root = Path(sys.argv[1])
archives = []
for number in (1, 2):
    dist = root / f"dist{number}"
    archive, = dist.glob("*.tar.gz")
    subprocess.run(["sha256sum", "--strict", "-c", archive.name + ".sha256"],
                   cwd=dist, check=True)
    archives.append(archive)
subprocess.run(["cmp", *archives], check=True)
with tarfile.open(archives[0], "r:gz") as payload:
    payload.extractall(root / "unpacked", filter="data")
expected = manifest(Path.cwd())
actual = manifest(root / "unpacked/xgw")
if actual != expected or len(expected) != 632:
    raise SystemExit("ARCHIVE_MANIFEST_MISMATCH")
with archives[0].open("rb") as stream:
    print("ARCHIVE_SHA256", hashlib.file_digest(stream, "sha256").hexdigest())
print("IDENTICAL=YES MANIFEST=MATCH FILES", len(actual))
PY
~~~

## E. Отчёт и передача

В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_gui-quick-release.md`. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Отдельно укажите PIN, QT, LINT, TRAY (Qt), INSTALL, PACKAGE, визуальную сверку, HOST, BASELINE, PREFIX, WAN, TRAY (значок T), RESTORE, BUILD1, BUILD2, ARCHIVE. Для каждой фазы приведите исход, RC, число проверок и пропусков, первую ошибку и способ воспроизведения. Запишите версии ПО, событие значка, результаты сравнения манифестов и полный SHA-256 итогового архива. Подтвердите отсутствие изменений рабочего шлюза.

При успешной сверке сохраните приватно одну пару архива и его файла `.sha256` для следующего этапа. Не публикуйте архив, пути пользователя, адреса, имена интерфейсов, значения счётчиков, снимки, XML или полные журналы. Удалите только собственный временный каталог после сохранения результатов. Установка в рабочий каталог и слияние в задание не входят.
