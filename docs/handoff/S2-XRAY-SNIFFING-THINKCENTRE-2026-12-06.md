# ThinkCentre · S2 · маршрутизация по домену с сохранением адреса

DeepSeek Harness выполняет один непривилегированный проход на Ubuntu 24.04 LTS с Xray 26.11.9. Проверка использует временный конфиг и loopback. Кандидат содержит изменения S2 и опирается на принятый R-08-R2. S1 остаётся отдельной доработкой контура DNS. [Инженерное ТЗ волны S](https://github.com/1521572-lang/xgw/blob/74fbe1006e5bf48890b6be7c7f81ff2d428d2656/docs/handoff/AUDIT-WAVE-S-IMPROVEMENTS-2026-12-06.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p1-wave-s2-xray-sniffing-2026-12-06-07fe2c46` |
| Кандидат | `07fe2c46d3eff29f3665d6b38917d534c3a26127` |
| Родитель | `62036bec9a551de3fde268e1abe6265bf30e3cfe` |
| Ветка бандла | `refs/heads/test/wave-s2-xray-sniffing-20261206` |
| SHA-256 бандла | `af5179356da3223a76814e51136a7b2048c9bec52a0f05b1b1c107551e0af0a2` |

[Бандл кандидата](./artifacts/xgw-wave-s2-xray-sniffing.bundle)

## Закрепление

Начните из полного клона с предком `ef0ef9da5ce458479697fcce419c212f8d4854b0`. Укажите `TASK_SHA` из опубликованной ссылки на ТЗ, `TEST_PY` как абсолютный путь к Python с pytest и `XGW_XRAY_BIN` как абсолютный путь к проверенному Xray 26.11.9.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-s2.XXXXXXXX)
git -C "$repo" fetch --no-tags origin "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-wave-s2-xray-sniffing.bundle" >"$work/code.bundle"
printf '%s  %s\n' af5179356da3223a76814e51136a7b2048c9bec52a0f05b1b1c107551e0af0a2 \
    "$work/code.bundle" | sha256sum -c -
git -C "$repo" bundle verify "$work/code.bundle"
git clone -q --bare --no-local "$repo" "$work/git"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/wave-s2-xray-sniffing-20261206
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = 07fe2c46d3eff29f3665d6b38917d534c3a26127
test "$(git -C "$work/git" rev-parse "$sha^")" = 62036bec9a551de3fde268e1abe6265bf30e3cfe
mkdir "$work/source"
git -C "$work/git" archive "$sha" | tar -xf - -C "$work/source"
~~~

## Приёмка

~~~bash
cd "$work/source"
export XGW_XRAY_BIN="${XGW_XRAY_BIN:?Укажите абсолютный путь к Xray 26.11.9}"
[[ "$XGW_XRAY_BIN" = /* ]]
test -x "$XGW_XRAY_BIN"
version=$("$XGW_XRAY_BIN" version)
test "$(awk 'NR == 1 {print $2}' <<<"$version")" = 26.11.9
PYTHONPATH="$work/source/src" "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -v -rs --tb=short --basetemp "$work/pt" --junitxml "$work/results.xml" \
    tests/test_config.py tests/test_generator.py \
    tests/test_apply_live.py::test_installed_version_and_validation \
    tests/test_apply_live.py::test_standalone_sniffing_routes_by_sni_preserving_original_ip
~~~

Если Xray 26.11.9 недоступен, выполните `tests/test_config.py tests/test_generator.py` отдельно и отметьте `XRAY_CONFIG` и `SNI_ROUTE` как `BLOCKED`.

| Фаза | Критерий |
|---|---|
| `CONFIG` | `sniffing_route_only` включён по умолчанию. Проверены пустой список исключений, пользовательское исключение и возврат к умолчаниям при неверных типах или недопустимых значениях. |
| `GENERATOR` | Параметры передаются в TUN и TPROXY обоих семейств. Локальные HTTP/SOCKS получают их в Standalone. Пустой список исключений не попадает в JSON. |
| `XRAY_CONFIG` | Xray 26.11.9 принимает конфиг генератора. |
| `SNI_ROUTE` | Standalone HTTP-вход направляет TLS ClientHello по правилу домена. Локальный получатель на исходном IP получает тот же ClientHello, хотя в тестовом DNS домен указывает на другой IP. |

При любом исходе опубликуйте один обезличенный Markdown `<UTC>_wave-s2-xray-sniffing.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ и кандидата, SHA-256 бандла, ОС, версию Xray, исходы `PIN` и всех фаз, число тестов, пропуски и первую обезличенную ошибку. Полный JUnit сохраните на ThinkCentre.

Для автоматического запуска требуется зарегистрировать на ThinkCentre рецептуру проверки маршрутизации по SNI через локальный Xray.
