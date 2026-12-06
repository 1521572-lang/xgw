# ThinkCentre · M3 · FinalMask и XHTTP XMUX

Кандидат добавляет профиль `xray:finalmask` при
`fragment.finalmask = true`. Профиль идёт после обычного дробления и
нарезки и использует отдельный TCP-выход `fragment-finalmask`.
Опциональная таблица `xray.xhttp_xmux` задаёт четыре диапазона XMUX
для XHTTP. Значения подписки имеют приоритет. Когда Xray читает
настройки транспорта из `extra`, параметры добавляются туда.
[XHTTP в Xray 26.11.9](https://github.com/XTLS/Xray-core/blob/676eaf66f8f05d4d558ee7a74b4736623d3feeb9/infra/conf/transport_method.go#L300-L330) · [FinalMask в Xray 26.11.9](https://github.com/XTLS/Xray-core/blob/676eaf66f8f05d4d558ee7a74b4736623d3feeb9/infra/conf/transport_finalmask.go#L262-L320)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-wave-m3-xray-transport-2026-12-06-6fd45c4f |
| Кандидат | 6fd45c4f59f0f58a1626d565fb05b749f9f2a57d |
| Родитель · принятый M2 | 823c8c1094d97478d99701cb0c28ecf03b939c96 |
| Отчёт M2 | 452809104d8678d68e70ed0f54ddc00a1beff588 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/wave-m3-xray-transport-20261206 |
| SHA-256 бандла | 7914265d8d3b1b901359d95793bce07dd2852497a9bf51c1ae580437a3be75a3 |

[Бандл](artifacts/xgw-wave-m3-xray-transport.bundle)

## A. Закрепление

Начните из полного клона на Ubuntu 24.04 amd64 от обычного
пользователя. Укажите `TASK_SHA` из постоянной ссылки на ТЗ и
`TEST_PY` как абсолютный путь к Python 3.12 с pytest и
зависимостями XGW. Для фазы C нужен проверенный Xray 26.11.9
с файлами данных его выпуска.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
repo=$(git rev-parse --show-toplevel)
remote=https://github.com/1521572-lang/xgw.git
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
parent=823c8c1094d97478d99701cb0c28ecf03b939c96
candidate=6fd45c4f59f0f58a1626d565fb05b749f9f2a57d
ref=refs/heads/test/wave-m3-xray-transport-20261206
card=docs/handoff/M3-XRAY-TRANSPORT-THINKCENTRE-2026-12-06.md
work=$(mktemp -d /tmp/xgw-m3.XXXXXXXX)
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
task=${TASK_SHA:-$(git -C "$repo" log -1 --format=%H FETCH_HEAD -- "$card")}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" merge-base --is-ancestor "$task" FETCH_HEAD
git -C "$repo" show "$task:$card" >/dev/null
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-wave-m3-xray-transport.bundle" >"$work/code.bundle"
printf '%s  %s\n' 7914265d8d3b1b901359d95793bce07dd2852497a9bf51c1ae580437a3be75a3 \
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
export XGW_ROOT="$work/root"
export PYTHONPATH="$work/src/src:$work/src"
printf 'TASK_SHA=%s\nCANDIDATE_SHA=%s\nWORK=%s\n' "$task" "$candidate" "$work"
~~~

## B. Контракты генератора и применения

~~~bash
cd "$work/src"
contracts_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 3s 180s "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -v -rs --tb=short --basetemp "$work/pt" --junitxml "$work/contracts.xml" \
    --deselect=tests/test_fragment.py::test_xray_accepts_the_config_with_fragmenting \
    --deselect=tests/test_fragment.py::test_xray_accepts_managed_finalmask_and_xhttp_xmux \
    tests/test_config.py tests/test_fragment.py tests/test_generator.py tests/test_engine.py \
    tests/test_convert.py tests/test_applier.py || contracts_rc=$?
printf 'CONTRACTS_EXIT=%s\n' "$contracts_rc"
~~~

| Фаза | Критерий |
|---|---|
| `PROFILE` | При настройках по умолчанию профиль отсутствует. При включении он доступен после обычных ступеней Xray, восстанавливается из применённого конфига и исчезает в режиме `off`. |
| `FINALMASK` | TCP-выход содержит `streamSettings.finalmask.tcp` и метку шлюза. Импортированные маски и цепочки сохраняются, UDP-каналы и локальные мосты пропускаются. Профиль не назначает обработчик NFQUEUE. |
| `XMUX` | Валидные диапазоны доходят до верхнего или вложенного XHTTP. Поля подписки и приоритет `maxConnections` сохраняются. Заголовки и канал загрузки остаются на месте. |
| `APPLY` | Добавление и снятие вспомогательного выхода планируется через API. При добавлении он предшествует своим клиентам, при удалении снимается после них. |
| `REGRESSION` | Смежные контракты проходят, два теста с реальным Xray вынесены в C. |

## C. Проверка конфигураций Xray 26.11.9

Принятие двух конфигураций проверяйте через `xray run -test`:
классический профиль и FinalMask вместе с XMUX. В этом прогоне
создаётся временная конфигурация. При отсутствии указанной версии
ядра отметьте `CORE_CONFIG=BLOCKED`.

~~~bash
cd "$work/src"
export XGW_XRAY_BIN="${XGW_XRAY_BIN:?Укажите абсолютный путь к Xray 26.11.9}"
[[ "$XGW_XRAY_BIN" = /* ]]
test -x "$XGW_XRAY_BIN"
version=$("$XGW_XRAY_BIN" version)
test "$(awk 'NR == 1 {print $2}' <<<"$version")" = 26.11.9
xray_rc=0
PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 3s 90s "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -v -rs --tb=short --basetemp "$work/pt-xray" --junitxml "$work/xray.xml" \
    tests/test_fragment.py::test_xray_accepts_the_config_with_fragmenting \
    tests/test_fragment.py::test_xray_accepts_managed_finalmask_and_xhttp_xmux || xray_rc=$?
printf 'XRAY_EXIT=%s\n' "$xray_rc"
~~~

## D. Нагрузка на выделенном стенде

Сравните классический профиль Xray и FinalMask на одном стендовом
выходе с одинаковыми MTU, объёмом данных, параллелизмом и временем
измерения. Снимите по три чередующихся прогона и укажите CPU Xray,
скорость и ошибки соединения. Сверьте GRO/GSO/TSO через `ethtool -k`
до и после. Если выделенного стенда нет, отметьте `BENCH_WAN=BLOCKED`.
Замер относится к стендовому интерфейсу и синтетическому трафику.

## Отчёт

Опубликуйте `docs/reports/<UTC>_wave-m3-xray-transport.md` в
`docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата и
родителя, SHA-256 бандла, ОС, версию Xray и итоги `PIN`,
`PROFILE`, `FINALMASK`, `XMUX`, `APPLY`, `REGRESSION`,
`CORE_CONFIG`, `BENCH_WAN`. Укажите число тестов, пропуски,
первую обезличенную ошибку и блокеры. JUnit, образцы конфигурации
и сырые измерения остаются в закрытом каталоге ThinkCentre.
