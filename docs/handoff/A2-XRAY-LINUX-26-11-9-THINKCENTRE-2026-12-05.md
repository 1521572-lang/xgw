# ThinkCentre · A2 · базовый Xray-core 26.11.9 для Linux

DeepSeek Harness выполняет один изолированный непривилегированный прогон на ThinkCentre с Ubuntu 24.04 LTS. Кандидат переводит базовую установку Linux на стабильный выпуск Xray-core 26.11.9 для amd64 и arm64. Проверка использует временный каталог, петлевые адреса и штатный загрузчик XGW. Рабочий шлюз останется вне этого прогона.

| Поле | Закреплённое значение |
|---|---|
| ID | `p0-a2-xray-linux-26-11-9-2026-12-05-d2ae40ee` |
| Кандидат | `d2ae40ee693a1675ce197a88b6965157c5a45d1f` |
| Родитель | `6b174d9e79da64843f3180914551fecb3d33e959` |
| Ветка бандла | `refs/heads/test/a2-xray-linux-26-11-9-20261205` |
| SHA-256 бандла | `895f835973cf22eb319d5c1081109f5d36ea97508c2fba2fcfc8320f813a61bd` |
| SHA-256 `Xray-linux-64.zip` | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` |
| SHA-256 `Xray-linux-arm64-v8a.zip` | `64ed6858982a7f5eb85d88b811089063bd4f17561f4c8f44e0f1dc8e6f6430be` |

[Бандл кандидата](./artifacts/xgw-a2-xray-linux-26-11-9.bundle) · [Релиз поставщика](https://github.com/XTLS/Xray-core/releases/tag/v26.11.9)

## A. Закрепление

Задайте `TASK_SHA` из опубликованной ссылки на это ТЗ и `TEST_PY` как абсолютный путь к Python с pytest. Начните из полного клона XGW с доступным предком `ef0ef9da5ce458479697fcce419c212f8d4854b0`.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-a2-xray.XXXXXXXX)
task=${TASK_SHA:?Укажите SHA коммита публикации}
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-a2-xray-linux-26-11-9.bundle" >"$work/code.bundle"
printf '%s  %s\n' 895f835973cf22eb319d5c1081109f5d36ea97508c2fba2fcfc8320f813a61bd \
    "$work/code.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$repo" "$work/git"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/a2-xray-linux-26-11-9-20261205
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = d2ae40ee693a1675ce197a88b6965157c5a45d1f
test "$(git -C "$work/git" rev-parse "$sha^")" = 6b174d9e79da64843f3180914551fecb3d33e959
mkdir "$work/source"
git -C "$work/git" archive "$sha" | tar -xf - -C "$work/source"
~~~

## B. Контракты и откат

Из `$work/source` выполните следующий набор обычным пользователем. Он проверяет загрузчик, несовпадение хэшей, старый конфиг, диагностику, атомарный переход на новый базовый выпуск и возврат старого бинарника со штатным состоянием в тестовом префиксе.

~~~bash
cd "$work/source"
export PYTHONPATH="$work/source:$work/source/src:$work/source/tests"
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
"$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    tests/test_binary.py tests/test_config.py tests/test_diag.py tests/test_cores.py \
    tests/test_validate.py tests/test_generator.py
~~~

## C. Официальные архивы и временный процесс

Сверьте тег и статус релиза поставщика. Для amd64 выполните штатную загрузку в новый каталог. Для arm64 скачайте архив с того же тега и проверьте его хэш. Исполнение arm64 учитывается отдельной фазой `ARM64_RUNTIME=NOT_RUN`, если доступна только машина amd64.

~~~bash
cd "$work/source"
"$TEST_PY" -B - "$work/xray" <<'PY'
import sys
from pathlib import Path

from xgw.config import XRAY_VERSION
from xgw.xraycore import binary

assert XRAY_VERSION == "26.11.9"
assert binary.platform_pair() == ("linux", "x86_64")
tag, path = binary.download_release(Path(sys.argv[1]), XRAY_VERSION)
assert tag == "v26.11.9"
assert binary.installed_version(path) == (26, 11, 9)
print("AMD64_INSTALL=PASS")
PY
~~~

~~~bash
curl --fail --location --max-time 180 \
    https://github.com/XTLS/Xray-core/releases/download/v26.11.9/Xray-linux-arm64-v8a.zip \
    -o "$work/Xray-linux-arm64-v8a.zip"
printf '%s  %s\n' 64ed6858982a7f5eb85d88b811089063bd4f17561f4c8f44e0f1dc8e6f6430be \
    "$work/Xray-linux-arm64-v8a.zip" | sha256sum -c -
~~~

После успешной установки amd64 запустите API-проверки. Исход скачивания arm64 учитывается отдельно.

~~~bash
XGW_XRAY_BIN="$work/xray/xray" XRAY_LOCATION_ASSET="$work/xray" \
    "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    tests/test_api_integration.py
~~~

При недоступности архива или реального запуска сохраните контрактные результаты и укажите причину для соответствующей фазы. Для временного API проверьте, что процесс завершился после тестов. При появлении пропусков укажите их причины.

## D. Отчёт

При любом исходе опубликуйте один обезличенный Markdown `<UTC>_a2-xray-linux-26-11-9.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, SHA кандидата, SHA-256 бандла, ОС, архитектуру, `PIN`, `CONTRACTS`, `ROLLBACK`, `AMD64_INSTALL`, `ARM64_DIGEST`, `ARM64_RUNTIME` и `API_LOCAL`. Укажите число успешных, пропущенных и неуспешных проверок, первую обезличенную ошибку и шаги, оставшиеся открытыми. Сырые журналы сохраняются локально.

Проход ручной. Для автозапуска требуется зарегистрировать на ThinkCentre рецептуру с загрузкой двух закреплённых архивов и запуском временного процесса Xray.
