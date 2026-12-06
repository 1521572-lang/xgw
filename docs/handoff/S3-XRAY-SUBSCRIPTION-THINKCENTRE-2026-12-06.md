# ThinkCentre · S3 · импорт параметров Xray из подписок

Приёмка на Ubuntu 24.04 amd64. Проверьте импорт параметров REALITY и
FinalMask, выбор совместимого ядра, независимость вариантов одного узла
и маскирование диагностического вывода. Проверка Xray использует
синтетические настройки и режим валидации. Службы шлюза в прогоне
не задействованы. [Кандидат](https://github.com/1521572-lang/xgw/commit/b2782234ddb391badbbfb8cb32fb8deb48e979fa) · [Формат ссылок XTLS](https://github.com/XTLS/Xray-core/discussions/716) · [Команда ML‑DSA‑65 в Xray 26.11.9](https://github.com/XTLS/Xray-core/blob/v26.11.9/main/commands/all/mldsa65.go)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-wave-s3-subscription-import-2026-12-06-b2782234 |
| Кандидат | b2782234ddb391badbbfb8cb32fb8deb48e979fa |
| Родитель · принятый S1 | 3d0bb09d8d430eefe1e30a3014ec13e93a5c1974 |
| Предок · принятый S2 | 07fe2c46d3eff29f3665d6b38917d534c3a26127 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/wave-s3-subscription-import-20261206 |
| SHA-256 бандла | fb6eae36041bf48b70f9cc3e1024e799c9505dcca865a2f3d01bfbb6f496e7ba |

[Бандл](artifacts/xgw-wave-s3-subscription-import.bundle)

## A. Закрепление

Укажите `TASK_SHA` из постоянной ссылки на карточку, если она есть.
Иначе команда выберет коммит публикации карточки из ветки отчётов.
`TEST_PY` — абсолютный путь к Python 3.12 с pytest и зависимостями XGW.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
repo=$(git rev-parse --show-toplevel)
remote=https://github.com/1521572-lang/xgw.git
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
parent=3d0bb09d8d430eefe1e30a3014ec13e93a5c1974
candidate=b2782234ddb391badbbfb8cb32fb8deb48e979fa
ref=refs/heads/test/wave-s3-subscription-import-20261206
card=docs/handoff/S3-XRAY-SUBSCRIPTION-THINKCENTRE-2026-12-06.md
work=$(mktemp -d /tmp/xgw-s3.XXXXXXXX)
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
task=${TASK_SHA:-$(git -C "$repo" log -1 --format=%H FETCH_HEAD -- "$card")}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" show "$task:$card" >/dev/null
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-wave-s3-subscription-import.bundle" >"$work/code.bundle"
printf '%s  %s\n' fb6eae36041bf48b70f9cc3e1024e799c9505dcca865a2f3d01bfbb6f496e7ba \
    "$work/code.bundle" | sha256sum --strict -c -
if ! git -C "$repo" cat-file -e "$base^{commit}"; then
    git -C "$repo" fetch --no-tags "$remote" "$base"
fi
git clone --quiet --shared --no-checkout "$repo" "$work/src"
git -C "$work/src" bundle verify "$work/code.bundle"
git -C "$work/src" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/src" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/src" rev-parse "$candidate^")" = "$parent"
git -C "$work/src" merge-base --is-ancestor 07fe2c46d3eff29f3665d6b38917d534c3a26127 "$candidate"
git -C "$work/src" switch --detach "$candidate"
printf 'TASK_SHA=%s\nCANDIDATE_SHA=%s\nWORK=%s\n' "$task" "$candidate" "$work"
~~~

## B. Контракты разбора и диагностики

~~~bash
cd "$work/src"
export XGW_ROOT="$work/root"
env -u XGW_XRAY_BIN PYTHONPATH="$work/src/src:$work/src" "$TEST_PY" -m pytest -q -rs \
    tests/test_parsers.py tests/test_convert.py tests/test_fragment.py \
    tests/test_masking.py tests/test_model.py tests/test_generator.py tests/test_engine.py
~~~

Сверьте отдельно VLESS и Trojan. `pqv` переносится в `mldsa65Verify`,
`fm` в объект `finalmask`. Разные настройки одного адреса и идентификатора
различаются в списке узлов. Испорченный, пустой и не объектный JSON дают
одно предупреждение без значения поля. Следующая строка подписки
сохраняется. Узлы с FinalMask и дополнительной проверкой REALITY
остаются у Xray. Прежние ссылки и VMess проходят регрессию. Защита
проверки сертификата в sing-box сохраняется.

На основном и отдельном загрузочном канале XHTTP не назначается
дополнительное дробление поверх собственной FinalMask. Обычный
загрузочный канал продолжает получать выбранный профиль. Имитация
диагностики Xray подтверждает скрытие пароля, ключа, строки пакета и URI.

## C. Принятие конфига Xray 26.11.9

~~~bash
cd "$work/src"
export XGW_XRAY_BIN="${XGW_XRAY_BIN:?Укажите абсолютный путь к проверенному Xray 26.11.9}"
[[ "$XGW_XRAY_BIN" = /* ]]
test -x "$XGW_XRAY_BIN"
version=$("$XGW_XRAY_BIN" version)
test "$(awk 'NR == 1 {print $2}' <<<"$version")" = 26.11.9
PYTHONPATH="$work/src/src:$work/src" "$TEST_PY" -m pytest -q -rs \
    tests/test_apply_live.py::test_xray_accepts_subscription_finalmask_and_mldsa65_verify_key
~~~

Тест проверяет два временных конфига через `xray run -test`. Ключ проверки
ML‑DSA‑65 генерируется самим проверяемым Xray. Сам ключ и seed в отчёт
не переносить. Если точная версия ядра недоступна, выполните B и отметьте C
как `BLOCKED`.

## Отчёт

Опубликуйте `docs/reports/<UTC>_wave-s3-subscription-import.md` в
`docs/thinkcentre-updates`. Запишите SHA карточки, ветки отчётов,
кандидата и родителя, SHA-256 бандла, исходы `PIN`, `URI_IMPORT`,
`VARIANTS`, `XRAY_ONLY`, `XHTTP_LEGS`, `MASKING`, `XRAY_CONFIG`
и `REGRESSION`. Укажите результаты и пропуски по фазам, версию Xray и
первую обезличенную ошибку. Установку и проверку рабочего трафика
в этот прогон не включать.
