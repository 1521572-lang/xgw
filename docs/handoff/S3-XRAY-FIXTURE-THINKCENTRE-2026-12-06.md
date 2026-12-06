# ThinkCentre · завершение приёмки S3 на Xray 26.11.9

На `6835c39a` прошли 189 проверок регрессии, в том числе три
DNS-контракта S1. Проверка конфигурации с дроблением остановилась на
тестовом VLESS mKCP без TLS с адресом `203.0.113.15`. В той же
фикстуре есть VLESS TCP без TLS с адресом `203.0.113.17`. Оба адреса
попадают под ограничение Xray 26.11.9. Кандидат использует для этих
двух узлов приватные IPv4 только в проверке временной конфигурации.
[Отчёт повторной приёмки](../reports/2026-12-06T0612Z_wave-s1-s3-dns-contracts.md) · [Проверка безопасности в Xray 26.11.9](https://github.com/XTLS/Xray-core/blob/676eaf66f8f05d4d558ee7a74b4736623d3feeb9/infra/conf/xray.go#L238-L262)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-wave-s3-xray-fixture-2026-12-06-2678f300 |
| Кандидат | 2678f3003f63d8ed5390e080fb7bb6bcf9768ef0 |
| Родитель · DNS-контракты S1/S3 | 6835c39a9b62a496f9fe92100d44f10863776872 |
| Предок · импорт S3 | b2782234ddb391badbbfb8cb32fb8deb48e979fa |
| Исходный отчёт | 9e1804fabe0381b62cd606da3a0bd0a0f9866f7f |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/wave-s3-xray-fixture-20261206 |
| SHA-256 бандла | 421d544956e3fb64c6617a10cf6152ece7193f085823d2769030a748d0629be3 |

[Бандл](artifacts/xgw-wave-s3-xray-fixture.bundle)

## A. Закрепление

Прогон на Ubuntu 24.04 amd64 от обычного пользователя. Начните из
полного клона. Укажите `TASK_SHA` из постоянной ссылки на карточку,
`TEST_PY` как абсолютный путь к Python 3.12 с pytest и зависимостями
XGW. Для фазы B нужен проверенный Xray 26.11.9 с его файлами данных.
Прогон ограничен временным деревом и синтетическими настройками.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
repo=$(git rev-parse --show-toplevel)
remote=https://github.com/1521572-lang/xgw.git
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
parent=6835c39a9b62a496f9fe92100d44f10863776872
candidate=2678f3003f63d8ed5390e080fb7bb6bcf9768ef0
ref=refs/heads/test/wave-s3-xray-fixture-20261206
card=docs/handoff/S3-XRAY-FIXTURE-THINKCENTRE-2026-12-06.md
work=$(mktemp -d /tmp/xgw-s3-fixture.XXXXXXXX)
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
task=${TASK_SHA:-$(git -C "$repo" log -1 --format=%H FETCH_HEAD -- "$card")}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" merge-base --is-ancestor "$task" FETCH_HEAD
git -C "$repo" show "$task:$card" >/dev/null
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-wave-s3-xray-fixture.bundle" >"$work/code.bundle"
printf '%s  %s\n' 421d544956e3fb64c6617a10cf6152ece7193f085823d2769030a748d0629be3 \
    "$work/code.bundle" | sha256sum --strict -c -
if ! git -C "$repo" cat-file -e "$base^{commit}"; then
    git -C "$repo" fetch --no-tags "$remote" "$base"
fi
git clone --quiet --shared --no-checkout "$repo" "$work/src"
git -C "$work/src" bundle verify "$work/code.bundle"
git -C "$work/src" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/src" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/src" rev-parse "$candidate^")" = "$parent"
git -C "$work/src" merge-base --is-ancestor b2782234ddb391badbbfb8cb32fb8deb48e979fa "$candidate"
test "$(git -C "$work/src" diff --name-only "$parent" "$candidate")" = tests/test_fragment.py
git -C "$work/src" switch --detach "$candidate"
export XGW_ROOT="$work/root"
export PYTHONPATH="$work/src/src:$work/src"
printf 'TASK_SHA=%s\nCANDIDATE_SHA=%s\nWORK=%s\n' "$task" "$candidate" "$work"
~~~

## B. Конфигурации Xray

Ожидаются два успешных теста. Конфигурация с дроблением по-прежнему
содержит четыре узла VLESS. Дробление получают REALITY/TCP и TLS/WS.
У mKCP и TCP без TLS остаются их транспорты и отсутствует дробление.
Второй тест повторяет валидацию конфигураций с FinalMask и ключом
проверки ML‑DSA‑65. Оба теста используют `xray run -test`.
При отсутствии проверенной версии ядра отметьте фазу как `BLOCKED`
и выполните C.

~~~bash
cd "$work/src"
export XGW_XRAY_BIN="${XGW_XRAY_BIN:?Укажите абсолютный путь к Xray 26.11.9}"
[[ "$XGW_XRAY_BIN" = /* ]]
test -x "$XGW_XRAY_BIN"
version=$("$XGW_XRAY_BIN" version)
test "$(awk 'NR == 1 {print $2}' <<<"$version")" = 26.11.9
xray_config_rc=0
"$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -v -rs --tb=short --basetemp "$work/pt-xray" --junitxml "$work/xray.xml" \
    tests/test_fragment.py::test_xray_accepts_the_config_with_fragmenting \
    tests/test_apply_live.py::test_xray_accepts_subscription_finalmask_and_mldsa65_verify_key \
    || xray_config_rc=$?
printf 'XRAY_CONFIG_EXIT=%s\n' "$xray_config_rc"
~~~

## C. Движок и регрессия

Ожидаются 189 успешных проверок без пропусков. Один тест конфигурации
из `test_fragment.py` выполняется в фазе B. Отдельно укажите итог
трёх DNS-контрактов из [предыдущего отчёта](../reports/2026-12-06T0612Z_wave-s1-s3-dns-contracts.md).

~~~bash
cd "$work/src"
regression_rc=0
env -u XGW_XRAY_BIN "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -v -rs --tb=short --basetemp "$work/pt-regression" --junitxml "$work/regression.xml" \
    --deselect=tests/test_fragment.py::test_xray_accepts_the_config_with_fragmenting \
    tests/test_parsers.py tests/test_convert.py tests/test_fragment.py tests/test_masking.py \
    tests/test_model.py tests/test_generator.py tests/test_engine.py || regression_rc=$?
printf 'REGRESSION_EXIT=%s\n' "$regression_rc"
~~~

## Отчёт

Опубликуйте `docs/reports/<UTC>_wave-s3-xray-fixture.md` в
`docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и
исходного отчёта, SHA-256 бандла, ОС, версию Xray и исходы `PIN`,
`XRAY_CONFIG`, `ENGINE_DNS`, `REGRESSION`. Для каждой фазы
укажите число успешных, пропущенных и упавших проверок, первую
обезличенную ошибку и причину блокировки, если она была. Закрытие S3
требует успешных результатов обеих тестовых фаз. Ключ и seed
ML‑DSA‑65 оставьте за пределами отчёта. JUnit сохраните в закрытом
каталоге ThinkCentre и удалите временное дерево.
