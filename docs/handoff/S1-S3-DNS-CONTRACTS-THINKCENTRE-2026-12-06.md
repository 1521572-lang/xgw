# ThinkCentre · повторная приёмка S1/S3

В первом прогоне S3 прошли проверки импорта и валидация Xray. Три
контракта движка упали и на S3, и на его родителе S1. Они проверяли
полное содержимое `dns.hosts` по схеме до появления двух записей
NXDOMAIN. Кандидат уточняет ожидания этих контрактов и проверяет
совместную работу карантина, DNS-кэша и политики S1.
[Первый отчёт S3](../reports/2026-12-06T0557Z_wave-s3-subscription-import.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-wave-s1-s3-dns-contracts-2026-12-06-6835c39a |
| Кандидат | 6835c39a9b62a496f9fe92100d44f10863776872 |
| Родитель · S3 | b2782234ddb391badbbfb8cb32fb8deb48e979fa |
| Предок · S1 | 3d0bb09d8d430eefe1e30a3014ec13e93a5c1974 |
| Исходный отчёт S3 | c733506b47298fd2e0479b21e0722436a66d068a |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/wave-s1-s3-dns-contracts-20261206 |
| SHA-256 бандла | 6ecf41744c9bff1a61b5d29e8c53b3af3e089615bfcd62fbc94123030bc9e9de |

[Бандл](artifacts/xgw-wave-s1-s3-dns-contracts.bundle)

## A. Закрепление

Прогон на Ubuntu 24.04 amd64 от обычного пользователя. Начните из
полного клона. Укажите `TASK_SHA` из постоянной ссылки на карточку,
`TEST_PY` как абсолютный путь к Python 3.12 с pytest и зависимостями
XGW. Для фазы C нужен проверенный Xray 26.11.9 с его файлами данных.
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
parent=b2782234ddb391badbbfb8cb32fb8deb48e979fa
candidate=6835c39a9b62a496f9fe92100d44f10863776872
ref=refs/heads/test/wave-s1-s3-dns-contracts-20261206
card=docs/handoff/S1-S3-DNS-CONTRACTS-THINKCENTRE-2026-12-06.md
work=$(mktemp -d /tmp/xgw-s1-s3.XXXXXXXX)
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
task=${TASK_SHA:-$(git -C "$repo" log -1 --format=%H FETCH_HEAD -- "$card")}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" merge-base --is-ancestor "$task" FETCH_HEAD
git -C "$repo" show "$task:$card" >/dev/null
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-wave-s1-s3-dns-contracts.bundle" >"$work/code.bundle"
printf '%s  %s\n' 6ecf41744c9bff1a61b5d29e8c53b3af3e089615bfcd62fbc94123030bc9e9de \
    "$work/code.bundle" | sha256sum --strict -c -
if ! git -C "$repo" cat-file -e "$base^{commit}"; then
    git -C "$repo" fetch --no-tags "$remote" "$base"
fi
git clone --quiet --shared --no-checkout "$repo" "$work/src"
git -C "$work/src" bundle verify "$work/code.bundle"
git -C "$work/src" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/src" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/src" rev-parse "$candidate^")" = "$parent"
git -C "$work/src" merge-base --is-ancestor 3d0bb09d8d430eefe1e30a3014ec13e93a5c1974 "$candidate"
test "$(git -C "$work/src" diff --name-only "$parent" "$candidate")" = tests/test_engine.py
git -C "$work/src" switch --detach "$candidate"
export XGW_ROOT="$work/root"
export PYTHONPATH="$work/src/src:$work/src"
printf 'TASK_SHA=%s\nCANDIDATE_SHA=%s\nWORK=%s\n' "$task" "$candidate" "$work"
~~~

## B. Движок и регрессия

Ожидаются 189 успешных проверок без пропусков. Один тест проверки
конфигурации из `test_fragment.py` выполните в фазе C. Проверьте
отдельно статусы `test_server_with_a_dead_domain_is_set_aside_and_not_asked_again`
и обеих параметризаций
`test_slow_negative_dns_reply_cannot_overwrite_newer_answer`.
Полный словарь содержит ровно две записи политики S1 и адрес
разрешившегося узла. Просроченный отрицательный ответ и очистка
исходного списка адресов не должны менять результат.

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

Проверка генератора в этом наборе покрывает включение и выключение
политики S1 для VPN, `pool_all` и Standalone. Если фаза B упала,
зафиксируйте первую обезличенную ошибку и выполните фазу C.

## C. Конфигурации Xray

Выполните два точечных теста с Xray 26.11.9. Проверяются синтетические
конфигурации через `xray run -test`, включая проверку ML‑DSA‑65.
При отсутствии проверенной версии отметьте эту фазу как `BLOCKED`.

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

## Отчёт

Опубликуйте один `docs/reports/<UTC>_wave-s1-s3-dns-contracts.md` в
`docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и
первого отчёта, SHA-256 бандла, ОС, версию Xray и исходы `PIN`,
`ENGINE_DNS`, `REGRESSION`, `XRAY_CONFIG`. Для каждой фазы
укажите число успешных, пропущенных и упавших проверок, первую
обезличенную ошибку и причину блокировки, если она была. Для полной
приёмки должны пройти три прежних случая и оба теста с Xray.
Ключ и seed ML‑DSA‑65 не публикуйте. JUnit оставьте в закрытом каталоге
ThinkCentre, временное дерево после прогона удалите.
