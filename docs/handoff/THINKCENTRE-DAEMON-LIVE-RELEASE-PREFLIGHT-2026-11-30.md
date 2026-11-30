# ThinkCentre · проверка готовности полного комплекта XGW

**Архив ожидавшегося окна.** Установка `cb3a2378` и послеустановочная сверка уже приняты. В позднем прогоне проверку состава прошёл установленный кандидат, а `systemd-analyze verify` подтвердил четыре файла юнитов. Карточка относится к прежней базе `08f21e2`, повтор к рабочему окну не требуется. [Поздний отчёт](https://github.com/1521572-lang/xgw/blob/372319de39fc2a9738aaa1bca303084ad4e93fc6/docs/reports/2026-11-30T103650Z_daemon-live-release-preflight.md)

Штатный демон запускается из `08f21e2`. Чтение показало `A=BLOCKED_VERSION`, `B=NOT_RUN`. Ограниченный помощник прежнего обновления принимает ровно девять изменений кода. Кандидат `cb3a2378` также меняет поставку, юниты и GUI. Этап готовит доказательство для решения о полном обновлении. [Исходный отчёт](https://github.com/1521572-lang/xgw/blob/ae64c40ab2a1a46c09baf26131b17d310273dc2d/docs/reports/2026-11-30T094028Z_daemon-live-shutdown.md) · [Отчёт о составе](https://github.com/1521572-lang/xgw/blob/c961b95deda8558fdc390a189c9720973197cb51/docs/reports/2026-11-30T094851Z_daemon-live-shutdown.md) · [Бандл помощника](https://github.com/1521572-lang/xgw/blob/c20abcd62cffdbf6c9573c2e79cf6c1a349c75c3/docs/handoff/artifacts/xgw-daemon-live-release-preflight.bundle)

На ThinkCentre с Ubuntu 24.04 LTS DeepSeek запускает проверки самостоятельно. Если терминал недоступен, запрашивает доступ. Этот этап включает временную распаковку двух ревизий, тесты средств сверки и чтение состояния рабочего шлюза. Установку, изменение юнитов и контрольный перезапуск планируют отдельно после проверки состава.

## Подготовка двух комплектов

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-install-preflight.XXXXXXXX)
ART=c20abcd62cffdbf6c9573c2e79cf6c1a349c75c3
HELPER=5fce19deb33988a04ce5a4edfef5de3e3a7fc7b0
BASE=08f21e2e09d0c9dbd6bde2369289e33fdaff0fc4
APP=cb3a23785c8312582641643d6c24d79b4a5e7629
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-daemon-live-release-preflight.bundle" >"$D/code.bundle"
printf '%s  %s\n' '44a03ffe7d10d5536e5ee739c3c06bba5853859f35117141e3ff1ececbd97798' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e '9e4c025^{commit}' ||
    git -C "$REPO" fetch --no-tags origin 9e4c025efb5404086ae601f3dc535a9e881521dd
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$HELPER" ]]
mkdir "$D/old" "$D/new" "$D/test" "$D/tmp"
for pair in "old:$BASE" "new:$APP"; do
    label=${pair%:*}
    revision=${pair#*:}
    git -C "$REPO" archive "$revision" src packaging third_party vpn_ui README.md pyproject.toml config.example.toml |
        tar -xf - -C "$D/$label"
    /usr/bin/python3 -I -B - "$D/$label" "$D/$label-payload" <<'PY'
import runpy
import sys
from pathlib import Path

root, target = map(Path, sys.argv[1:])
runpy.run_path(str(root / "packaging/build_release.py"))["stage_sources"](root, target)
PY
done
git -C "$REPO" archive "$HELPER" src tests docs/helpers pyproject.toml |
    tar -xf - -C "$D/test"
printf 'PREP=PASS\nPRIVATE_ARTIFACTS=%s\n' "$D"
set +e
~~~

Каждый комплект формируется собственным манифестом из закреплённой ревизии. Для проверки используются только временные деревья.

## Контракты и сравнение установленного комплекта

~~~bash
(
    cd "$D/test" || exit 2
    env PYTHONPATH=.:src:tests XGW_ROOT="$D/test-root" TMPDIR="$D/tmp" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 4s 4m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q \
        tests/test_install_code_readiness.py tests/test_install_code_live.py tests/test_install_code_runtime.py \
        >"$D/contracts.log" 2>&1
)
printf 'CONTRACTS_RC=%s\n' "$?"
tail -n 6 "$D/contracts.log"

/usr/bin/python3 -I -B "$D/test/docs/helpers/install_code_readiness.py" \
    "$D/old-payload" "$D/new-payload" --root / >"$D/attest.json" 2>"$D/attest.err"
attest=$?
printf 'ATTEST_RC=%s\n' "$attest"
if [[ $attest == 0 ]]; then cat "$D/attest.json"; fi

SYSTEMD_UNIT_PATH="$D/new-payload/packaging:" timeout -k 3s 40s systemd-analyze verify \
    "$D/new-payload/packaging/xgw.service" "$D/new-payload/packaging/xgw-xray.service" \
    "$D/new-payload/packaging/xgw-singbox.service" "$D/new-payload/packaging/xgw-core-recover@.service" \
    >"$D/units.log" 2>&1
printf 'UNIT_VERIFY_RC=%s\n' "$?"
~~~

Для `systemd-analyze verify` передавай существующий файл шаблона `xgw-core-recover@.service`. Остальные три юнита проверяются из того же временного комплекта. При сообщении об отсутствующей зависимости укажи её имя и проверь, присутствует ли она в манифесте. Контроль выполняется без регистрации юнитов.

Для исходного шлюза ожидается `BASELINE`, 624 совпавших файла и нулевые `missing/extra/drift`. Локальная сверка двух чистых манифестов дала 627 файлов у кандидата, 40 изменений в отображаемых путях и `code_only=false`. Исходники zapret2 учитываются сборщиком отдельно. Сними штатные свойства службы и поколений, хэши настроек и контрольный HTTPS с тем же уже принятым маршрутом. Публикуй совпадение полей, код HTTPS и результат проверки базы без приватных значений.

## Отчёт

При любом исходе опубликуй один обезличенный Markdown в `docs/reports/` ветки `docs/thinkcentre-updates` с суффиксом `_daemon-live-release-preflight.md`. Укажи SHA карточки, помощника `5fce19deb33988a04ce5a4edfef5de3e3a7fc7b0`, кандидата `cb3a2378` и предполагаемой базы `08f21e2`, версии ОС, systemd, Python и pytest, результаты `PREP`, `CONTRACTS`, `ATTEST`, `UNIT_VERIFY` и контроля шлюза. Для `ATTEST` перенеси все счётчики и категорию состава. При исходе `BASELINE` и корректных юнитах можно готовить отдельное окно полного обновления. При несовпадении укажи категории и причину. Не публикуй хэши пользовательских настроек и адреса.

Применение кандидата и замер остановки остаются открытыми независимо от исхода этой карточки.
