# ThinkCentre · GUI XGW · исправление предпросмотра и рабочая приёмка подсказок

Flash, выполните доступные фазы и опубликуйте один отчёт при любом результате. [Отчёт по подсказкам](https://github.com/1521572-lang/xgw/blob/cb4bd5542bc95aa2b1f81bb58ef48ff39987ebdd/docs/reports/2026-12-12T1806Z_gui-button-tooltips.md) подтвердил 61/61, две одинаковые сборки и возврат из копии. На Xvfb при открытии zapret2 в тёмной теме остался `KeyError: 'title'`. Теперь демонстрация использует штатную карточку панели с локальным снимком выключенного режима. Проверяем открытие и повторную отрисовку, включая настройки и результаты.

Кандидат меняет только демонстрацию, помощник и тесты. Устанавливать можно только принятый архив `9aaedf48`. Он содержит также изменения демона, учёта WAN, парсеров и сети после `1914cda3`. **Эта карточка не согласует окно.** Без подтверждённого владельцем окна для этой версии и местной консоли выполните A–C без sudo и опубликуйте результат с D=NOT_RUN. Не ожидайте открытия окна перед отчётом.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `gui-tooltip-window-2026-12-12-6d0ff0fb` |
| [Кандидат](https://github.com/1521572-lang/xgw/commit/6d0ff0fbfc88496d53486d07c829b8043196f138) | `6d0ff0fbfc88496d53486d07c829b8043196f138` |
| Родитель и предок бандла | `7b51613bd526e97025a3fdabf2810936f172edec` |
| Ветка бандла | `refs/heads/test/gui-tooltip-window-20261212` |
| SHA-256 бандла | `a152e545360d8a59fb2c935740179d8ec4a965d33442a4772344b4d4491257fc` |
| Проверенный исходник | `9aaedf488fd1dcafddafde82d379138907dbe77c` |
| SHA-256 Linux-архива | `f571a02717dd3271fa5e316ecb20a5c913726663bf3af9f541717d0744c18e9a` |
| База рабочего шлюза | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 window.tar | `4e0a42b44384363e7605968f4256196233496c49c4f5a4acdb0799e07dac555e` |

## A. Закрепление

Ubuntu 24.04 amd64, Bash, обычный пользователь, полный клон. Укажите полный SHA ТЗ из NEXT_STEP в `TASK_SHA`, при необходимости абсолютный путь к Python с pytest, PyQt6 и QtSvg в `TEST_PY`. При ошибке PIN остановитесь. Далее сохраните результаты независимых фаз даже при частичной блокировке.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
candidate=6d0ff0fbfc88496d53486d07c829b8043196f138
parent=7b51613bd526e97025a3fdabf2810936f172edec
accepted=9aaedf488fd1dcafddafde82d379138907dbe77c
base=1914cda32d140b71616a1557dafd83abffc46d3e
ref=refs/heads/test/gui-tooltip-window-20261212
card=docs/handoff/GUI-TOOLTIP-WINDOW-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-gui-tooltip-window.bundle
repo=$(git rev-parse --show-toplevel)
run=$(mktemp -d /var/tmp/xgw-tooltip-window.XXXXXXXX)
mkdir "$run"/{source,baseline,config,unpack,tmp}
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$accepted" "$base"
for path in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$path")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$run/code.bundle"
printf '%s  %s\n' a152e545360d8a59fb2c935740179d8ec4a965d33442a4772344b4d4491257fc "$run/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$run/code.bundle"
test "$(git bundle list-heads "$run/code.bundle")" = "$candidate $ref"
git -C "$repo" fetch --no-tags "$run/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$repo" rev-parse "$candidate^")" = "$parent"
git -C "$repo" diff --check "$parent" "$candidate"
files=(docs/helpers/gui_dashboard_demo.py docs/helpers/proton_code_live.py
       tests/test_proton_code_live.py tests/test_vpn_ui_dashboard.py)
git -C "$repo" diff --name-only "$parent" "$candidate" >"$run/files"
printf '%s\n' "${files[@]}" | cmp - "$run/files"
git -C "$repo" diff --quiet "$accepted" "$candidate" -- src vpn_ui packaging config.example.toml
git -C "$repo" archive "$base" src/xgw vpn_ui packaging config.example.toml | tar -xf - -C "$run/baseline"
git -C "$repo" archive "$candidate" | tar -xf - -C "$run/source"
cd "$run/source"
py=${TEST_PY:-python3}
export PYTHONPATH="$PWD:$PWD/src" PYTHONDONTWRITEBYTECODE=1 TMPDIR="$run/tmp"
export XGW_ROOT="$run/root-tests" XDG_CONFIG_HOME="$run/config" XGW_UI_QT=PyQt6
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTEST_ADDOPTS=
printf 'PIN=PASS\n'
~~~

## B. Изолированная проверка

~~~bash
phase() {
    local name=$1 rc=0
    shift
    "$@" >"$run/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
    tail -n 8 "$run/$name.log"
}
phase LINT ruff check --no-cache "${files[@]}"
suite() {
    local name=$1
    shift
    phase "$name" env QT_QPA_PLATFORM=offscreen "$py" -B -P -m pytest -o addopts= \
        -p no:cacheprovider -q -rs --junitxml="$run/$name.xml" "$@"
}
suite DASHBOARD tests/test_vpn_ui_dashboard.py
suite WINDOW tests/test_proton_code_live.py tests/test_install_code_live.py \
    tests/test_install_code_runtime.py tests/test_install_code_readiness.py
~~~

Ожидаются DASHBOARD 17 и WINDOW 33, без пропусков. Подтвердите два открытия страницы в разных темах, извлечение эталонного образца и отказ при дописанном байте до создания каталога. Сверьте также возврат при ошибке HTTPS и изменении файлов. Все команды управления в тестах подменены.

В графической сессии или на отдельном Xvfb откройте демонстрацию. В каждой теме через настройки перейдите в zapret2, дождитесь двух обновлений по три секунды, закройте раздел и откройте его снова. Проверьте заголовок, статус «Выключен», настройки, результаты и подсказки. Откройте остальные шесть разделов. Закрывайте окно штатно. Команд шлюзу не отправляйте. Если дисплей недоступен, отметьте DEMO=BLOCKED и выполните C.

~~~bash
for theme in dark light; do
    phase "DEMO-$theme" env -u QT_QPA_PLATFORM "$py" -B docs/helpers/gui_dashboard_demo.py --theme "$theme"
    if grep -Eq 'Traceback|KeyError|Unhandled exception' "$run/DEMO-$theme.log"; then
        printf 'DEMO-%s=FAIL\n' "$theme"
    fi
done
~~~

## C. Поставка и возврат без изменения хоста

В той же оболочке на ThinkCentre укажите абсолютные пути `RELEASE_ARCHIVE` и `CURRENT_PAYLOAD` к приватным файлам прошлой проверки и `CURRENT_PAYLOAD_SHA256` из сохранённой записи. При отсутствии копии или расхождении укажите причину и остановитесь до D. Не пересчитывайте ожидаемую сумму с проверяемого файла.

~~~bash
WINDOW_ARCHIVE="$run/window.tar"
WINDOW_SHA256=4e0a42b44384363e7605968f4256196233496c49c4f5a4acdb0799e07dac555e
git -C "$repo" archive --format=tar --output="$WINDOW_ARCHIVE" "$candidate" \
    src docs/helpers/proton_code_live.py docs/helpers/proton_code_rehearsal.py \
    docs/helpers/install_code_live.py docs/helpers/install_code_readiness.py docs/helpers/install_code_runtime.py
printf '%s  %s\n' "$WINDOW_SHA256" "$WINDOW_ARCHIVE" | sha256sum --strict -c -
[[ "${RELEASE_ARCHIVE:?}" = /* && "${CURRENT_PAYLOAD:?}" = /* ]]
[[ "${CURRENT_PAYLOAD_SHA256:?}" =~ ^[0-9a-f]{64}$ ]]
printf '%s  %s\n' f571a02717dd3271fa5e316ecb20a5c913726663bf3af9f541717d0744c18e9a "$RELEASE_ARCHIVE" \
    "$CURRENT_PAYLOAD_SHA256" "$CURRENT_PAYLOAD" | sha256sum --strict -c - >/dev/null
tar --compare --numeric-owner --directory=/ --file="$CURRENT_PAYLOAD"
cp -- "$RELEASE_ARCHIVE" "$run/unpack/release.tar.gz"
"$py" -B -P - "$run" <<'PY'
import sys
from pathlib import Path
from docs.helpers.install_code_readiness import manifest, readiness
from docs.helpers.proton_code_live import unpack_release

run = Path(sys.argv[1])
release = unpack_release(run / "unpack")
expected = manifest(Path.cwd())
if len(expected) != 632 or manifest(release) != expected:
    raise SystemExit("RELEASE_MISMATCH")
host = readiness(run / "baseline", release, Path("/"))
if host["state"] != "BASELINE" or host["matched_baseline"] != 631:
    raise SystemExit("BASELINE_MISMATCH")
print("HOST=BASELINE FILES=631 RELEASE=MATCH FILES=632")
PY
"$py" -B -P -m docs.helpers.proton_code_rehearsal --backup "$CURRENT_PAYLOAD" \
    --source "$run/unpack/xgw" --output "$run"
~~~

Требуются CODE_INSTALL=PASS FILES=632 и EXACT_ROLLBACK=PASS SETTINGS=MATCH UNIT=MATCH DB=OK. При отсутствии окна оставьте проверенный window.tar с приватным комплектом. Сохраните путь к распаковке для сверки после установки. Перед рабочими командами завершите изолированное окружение, откройте новую оболочку и задайте абсолютные пути и проверенные суммы заново.

## D. Только в согласованное окно

После полного PASS A–C на локальной консоли и подтверждения владельцем краткой остановки `xgw.service` укажите `APPROVED_WINDOW=gui-9aaedf48`. Проверьте рабочую базу повторно при задержке. При ином состоянии, проблемах с DHCP, перехватом, HTTPS или БД установку пропустите. Сохраните приватно исходные состояния юнитов, контрольный HTTPS напрямую и через локальный прокси, DHCP, перехват, хеши настроек и юнита, `PRAGMA quick_check` и согласованную резервную копию SQLite через `.backup`. Не запускайте полный установщик, миграцию БД, смену режима или перезапуск ядер. Для sudo сначала используйте точную команду с -n по AGENTS.md.

~~~bash
set -euo pipefail
umask 077
[[ "${RELEASE_ARCHIVE:?}" = /* && "${CURRENT_PAYLOAD:?}" = /* && "${WINDOW_ARCHIVE:?}" = /* ]]
[[ "${WINDOW_SHA256:?}" =~ ^[0-9a-f]{64}$ && "${CURRENT_PAYLOAD_SHA256:?}" =~ ^[0-9a-f]{64}$ ]]
[[ "$WINDOW_SHA256" = 4e0a42b44384363e7605968f4256196233496c49c4f5a4acdb0799e07dac555e ]]
[[ "${APPROVED_WINDOW:-}" = 'gui-9aaedf48' ]]
stage=$(sudo -n mktemp -d /var/backups/xgw-proton-window.XXXXXXXX)
sudo -n install -m 0600 -- "$WINDOW_ARCHIVE" "$stage/window.tar"
sudo -n install -m 0600 -- "$RELEASE_ARCHIVE" "$stage/release.tar.gz"
sudo -n install -m 0600 -- "$CURRENT_PAYLOAD" "$stage/current-payload.tar"
printf '%s  %s\n' "$WINDOW_SHA256" "$stage/window.tar" \
    "$CURRENT_PAYLOAD_SHA256" "$stage/current-payload.tar" \
    f571a02717dd3271fa5e316ecb20a5c913726663bf3af9f541717d0744c18e9a "$stage/release.tar.gz" |
    sudo -n sha256sum --strict -c -
sudo -n tar --compare --numeric-owner --directory=/ --file="$stage/current-payload.tar"
sudo -n tar -xf "$stage/window.tar" -C "$stage"
unit="${stage##*/}.service"
printf 'PRIVATE_STAGE=%s\nPRIVATE_UNIT=%s\n' "$stage" "$unit"
sudo -n /usr/bin/systemd-run --unit="$unit" --wait --collect --property=Type=exec \
    --property=UMask=0077 /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$stage:$stage/src" /usr/bin/python3 -B -P -m docs.helpers.proton_code_live --work "$stage"
~~~

Сверьте журнал временного юнита. После ошибки запишите фазу, APPLY и ROLLBACK. При возврате проверьте исходные 631 файл и работоспособность. При прерывании или неудаче возврата сохраните приватный каталог, сообщите владельцу с консоли и не повторяйте установку автоматически.

После APPLY=PASS FILES=632 CORES=MATCH SETTINGS=MATCH UNIT=MATCH DB=OK повторите исходные проверки и подтвердите свежий HEALTHY, отсутствие рестартов ядер и точное совпадение 632 файлов с архивом через install_code_readiness. Отдельно проверьте обычным пользователем на реальном рабочем столе:

1. Запустите `xgw gui`, проверьте фактический Proton, смену старого окна и отсутствие дублей. Если выбран builtin, сохраните выбор пользователя и отметьте причину пропуска. Проверьте подсказки, семь переходов, zapret2 и обе темы с возвратом прежней темы.
2. Проверьте получение WAN через рабочую панель, минимум четыре обновления и три интервала, паузу при сворачивании и восстановление. Не публикуйте содержимое ответов, токены и адреса.
3. Для ранее работающего значка выполните штатный `xgw tray --replace` в пользовательском сеансе с сохранением процесса после закрытия терминала. Проверьте один основной значок, быстрое меню и открытие окна. Не меняйте соединение. Обновите веб-панель без кэша и проверьте / и /zapret2. При проблеме только с GUI доступен разовый `xgw gui --builtin`.

## E. Отчёт

В ветке `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_gui-tooltip-window.md`. Укажите ID, SHA ТЗ, кандидата, родителя и исходника релиза, SHA-256 бандла, Linux-архива и window.tar, PIN, LINT, DASHBOARD, WINDOW, DEMO по темам и типу дисплея, HOST, RELEASE, RESTORE. Отдельно запишите допуск D, APPLY, ROLLBACK, состояние шлюза, установленный клиент, WAN и трей. При блокировке или сбое укажите первую причину и выполненные фазы. Оставьте приватными настройки, хеши частных файлов, архивы, снимки, пути, БД, сеансы, журналы и XML. Удалите только собственный временный каталог после сохранения результатов.
