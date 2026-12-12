# ThinkCentre · GUI XGW · всплывающие подсказки кнопок

Flash, проверьте новую версию интерфейса в одном изолированном проходе на Ubuntu 24.04. В [предыдущем отчёте](https://github.com/1521572-lang/xgw/blob/fcfc1e02c66258de8053fcb6d06c335d7e7ae355/docs/reports/2026-12-12T1733Z_gui-quick-release.md) приняли быстрый доступ, проверку установки и архив. Архив с SHA-256 `17ea1c99ef20275a4f3b3090a91a40a5d5ff4ea14fefc4dbc4f640da2c9eb175` выпущен до изменения подсказок. Оставьте его отдельно. Для текущей версии нужны новые сборки.

Обычный пользователь, без sudo. Рабочие службы, основной значок, сеансы, настройки, соединения и файлы шлюза оставить без изменений. Не запускайте рабочий клиент, установку в систему и `proton_code_live`. Публикуется один обезличенный отчёт при любом исходе.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `gui-button-tooltips-2026-12-12-9aaedf48` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/9aaedf488fd1dcafddafde82d379138907dbe77c) | `9aaedf488fd1dcafddafde82d379138907dbe77c` |
| Родитель и предок бандла | `7835ec6249eaae9f1f00fef8ce2ce9540d5bfd77` |
| Ветка бандла | `refs/heads/test/gui-button-tooltips-20261212` |
| SHA-256 бандла | `1b7848693d9bfdf8fb2446f3bdfa95d14ac92f76895b952befbc905a10932b21` |
| Принятый кандидат до подсказок | `f71731f77a8cb843ee6745b9a8c5c2d57281ceb7` |
| База рабочей версии | `1914cda32d140b71616a1557dafd83abffc46d3e` |

## A. Закрепление

В Bash из имеющегося клона задайте полный SHA публикации ТЗ из NEXT_STEP в `TASK_SHA`. Используйте Python с PyQt6, QtSvg и pytest из R3, при необходимости укажите абсолютный `TEST_PY`. Все шаги в одной оболочке.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
code=9aaedf488fd1dcafddafde82d379138907dbe77c
parent=7835ec6249eaae9f1f00fef8ce2ce9540d5bfd77
ref=refs/heads/test/gui-button-tooltips-20261212
card=docs/handoff/GUI-BUTTON-TOOLTIPS-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-gui-button-tooltips.bundle
prior=f71731f77a8cb843ee6745b9a8c5c2d57281ceb7
baseline=1914cda32d140b71616a1557dafd83abffc46d3e
repo=$(git rev-parse --show-toplevel)
run=$(mktemp -d /var/tmp/xgw-tooltips.XXXXXXXX)
mkdir "$run"/{checkout,baseline,tmp,shots,config}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$prior" "$baseline"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$run/code.bundle"
printf '%s  %s\n' 1b7848693d9bfdf8fb2446f3bdfa95d14ac92f76895b952befbc905a10932b21 \
    "$run/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$run/code.bundle"
test "$(git bundle list-heads "$run/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$run/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" diff --check "$parent" "$code"
files=(tests/test_vpn_ui_dashboard.py vpn_ui/README.md vpn_ui/theme/qss_builder.py
       vpn_ui/views/settings_drawer_view.py vpn_ui/xgw/overview.py vpn_ui/xgw/panels.py
       vpn_ui/xgw/sidebar.py vpn_ui/xgw/tools_window.py)
git -C "$repo" diff --name-only "$parent" "$code" >"$run/files"
printf '%s\n' "${files[@]}" | cmp - "$run/files"
git -C "$repo" diff --quiet "$prior" "$code" -- src packaging config.example.toml
git -C "$repo" diff --name-only "$prior" "$code" -- vpn_ui >"$run/ui"
printf '%s\n' "${files[@]:1}" | cmp - "$run/ui"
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
phase LINT ruff check --no-cache "${files[0]}" "${files[@]:2}"
suite() {
    local name=$1
    shift
    phase "$name" env QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 \
        XDG_CONFIG_HOME="$run/config" XGW_DASHBOARD_SCREENSHOTS="$run/shots" \
        "$py" -B -m pytest -o addopts= -p no:cacheprovider -q -rs \
        --junitxml="$run/$name.xml" "$@"
}
suite DASHBOARD tests/test_vpn_ui_dashboard.py
suite HOME tests/test_vpn_ui_window.py tests/test_vpn_ui_map_visibility.py tests/test_vpn_ui_sidebar.py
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

Сверьте JUnit. Ожидаются DASHBOARD 15, HOME 20 и PACKAGE 26 без пропусков. Из них пять новых случаев проверяют подсказки, доступное описание, отсутствие прежнего текста под кнопкой и переход по клику. Сверьте четыре снимка `tooltip-layout-*` и восемь обычных PNG главного окна и настроек. При отсутствии PyQt6 зафиксируйте BLOCKED. HOST читает только файлы поставки. Ожидается BASELINE без расхождений.

## C. Проверка наведения в графической сессии

Откройте демонстрацию из распаковки с локальными данными. Закройте первое окно перед вторым. Если рабочий стол недоступен, отметьте INTERACTIVE=BLOCKED и продолжайте сборки.

~~~bash
for theme in dark light; do
    env -u QT_QPA_PLATFORM XDG_CONFIG_HOME="$run/config" XGW_UI_QT=PyQt6 \
        "$py" -B docs/helpers/gui_dashboard_demo.py --theme "$theme" || printf 'DEMO_FAILED %s\n' "$theme"
done
~~~

1. Откройте настройки через Ctrl+запятая. На каждой из семи кнопок видны значок, название и стрелка. Под названием и справа от «Ещё» нет постоянного пояснения. При ширине 566, 620, 720 и 1002 пикселя заголовки читаются. Проверьте прокрутку в узком окне.
2. Задержите указатель на значке, тексте, свободном месте и стрелке. Между проверками выводите указатель за пределы кнопки. Подсказка описывает действие, исчезает при уходе и не открывает раздел. Нажатие по любой части кнопки открывает нужный раздел один раз. Проверьте также Tab и пробел.
3. Проверьте семь переходов, включая «Ещё», боковую навигацию при ширине меньше 760 пикселей и правую панель при скрытых названиях. Подсказка у значка содержит название и действие. У заголовка раздела описание появляется при наведении. Сверьте «Недавние», «Страны», «Подписки» в обоих режимах, сортировку и выбор сервера. Не подтверждайте смену сервера.
4. Статус zapret2, страна и сервер, квоты, ошибки и предупреждения остаются видимыми при соответствующем состоянии. При переключении темы пояснения читаются. Укажите результаты по обеим темам.

## D. Две сборки и проверка состава

Выполните независимо от доступности графической сессии. Архив проверьте с его штатной контрольной суммой и сопоставьте обе сборки побайтно. Распакуйте локальную сборку только во временный каталог и сверьте хеши всех файлов, используемых при смене версии.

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

## E. Резервная копия и проверка возврата

Если HOST=BASELINE и ARCHIVE=PASS, подготовьте приватную копию только кода, launcher и юнита. На ThinkCentre из той же оболочки выполните следующие команды обычным пользователем. Если нет доступа к файлам, отметьте BACKUP=BLOCKED. Не расширяйте права и не меняйте содержимое установки.

~~~bash
paths=(opt/xgw/lib/xgw opt/xgw/packaging opt/xgw/config.example.toml
       usr/local/bin/xgw etc/systemd/system/xgw.service)
tar --create --format=pax --numeric-owner --exclude='*/__pycache__' \
    --directory=/ --file="$run/current-payload.tar" -- "${paths[@]}"
tar --compare --numeric-owner --directory=/ --file="$run/current-payload.tar"
sha256sum "$run/current-payload.tar" >"$run/backup.sha256"
printf 'BACKUP=PASS\n'
~~~

Проверьте восстановление в одноразовом каталоге с помощью прежнего помощника. Для проверки используйте только прошедшие сверку файлы. Помощник устанавливает код в копию, создаёт тестовые настройки и базу и возвращает исходные файлы. Не переносите в него рабочие настройки, базу или сеансы.

~~~bash
sha256sum --strict -c "$run/backup.sha256" >/dev/null
phase RESTORE env XGW_ROOT="$run/root-tests" "$py" -B -P -m docs.helpers.proton_code_rehearsal \
    --backup "$run/current-payload.tar" --source "$run/unpacked/xgw" --output "$run"
~~~

Ожидаются CODE_INSTALL=PASS FILES=632 и EXACT_ROLLBACK=PASS SETTINGS=MATCH UNIT=MATCH DB=OK. Отказ любой фазы зафиксируйте до завершения задания. Не запускайте рабочее обновление по этой карточке.

## F. Отчёт и передача

В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_gui-button-tooltips.md`. Укажите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла. Отдельно укажите PIN, QT, LINT, DASHBOARD, HOME, PACKAGE, визуальную сверку, INTERACTIVE, HOST, BUILD1, BUILD2, ARCHIVE, BACKUP и RESTORE. Приведите исходы, версии ПО, числа проверок, пропуски и первую ошибку с воспроизведением. Укажите полный SHA-256 нового релизного архива и наличие приватной копии. Подтвердите отсутствие изменений рабочего шлюза.

Сохраните приватно одну пару архива и его файла `.sha256`, а также точную копию кода с её контрольной суммой для следующего этапа. При переносе копии обновите путь в локальной записи суммы. Не публикуйте архивы, хеш частной копии, пути пользователя, адреса, снимки, XML или полные журналы. Удалите только собственный каталог прогона после сохранения результатов.
