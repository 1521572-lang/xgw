# ThinkCentre · A2 · базовый sing-box 1.14.7

DeepSeek Harness выполняет один изолированный непривилегированный проход на ThinkCentre с Ubuntu 24.04 LTS. Кандидат закрепляет sing-box 1.14.7 для Linux. Оба архива проверяются по SHA-256 и двум аттестациям. Для моста, смены поколения и отката используются временные каталоги и loopback.

| Поле | Закреплённое значение |
|---|---|
| ID | `p0-a2-singbox-1-14-7-2026-12-06-254e2d34` |
| Кандидат | `254e2d341b22cb37bedab834385f84a556c1d660` |
| Родитель | `eaf3ba658036213b61b8e0f0b1b290e75eb46bc3` |
| Ветка бандла | `refs/heads/test/a2-singbox-1-14-7-20261206` |
| SHA-256 бандла | `7ada6a2d6187f0442e3efee6ad09d84c4ea015227463891fed312f231675fdd4` |
| Исходный тег издателя | `v1.14.7` → `36c518d82febfc36a2ce65ab5557ab14948e9afa` |
| SHA-256 Linux amd64 | `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` |
| SHA-256 Linux arm64 | `281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a` |

[Бандл кандидата](./artifacts/xgw-a2-singbox-1-14-7.bundle) · [Релиз поставщика](https://github.com/SagerNet/sing-box/releases/tag/v1.14.7)

## A. Закрепление

Задайте `TASK_SHA` из опубликованной ссылки на ТЗ и `TEST_PY` как абсолютный путь к Python с pytest. Начните из полного клона с предком `ef0ef9da5ce458479697fcce419c212f8d4854b0`.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-a2-singbox.XXXXXXXX)
task=${TASK_SHA:?Укажите SHA коммита публикации}
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-a2-singbox-1-14-7.bundle" >"$work/code.bundle"
printf '%s  %s\n' 7ada6a2d6187f0442e3efee6ad09d84c4ea015227463891fed312f231675fdd4 \
    "$work/code.bundle" | sha256sum -c -
git -C "$repo" bundle verify "$work/code.bundle"
git clone -q --bare --no-hardlinks --no-local "$repo" "$work/git"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/a2-singbox-1-14-7-20261206
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = 254e2d341b22cb37bedab834385f84a556c1d660
test "$(git -C "$work/git" rev-parse "$sha^")" = eaf3ba658036213b61b8e0f0b1b290e75eb46bc3
mkdir "$work/source"
git -C "$work/git" archive "$sha" | tar -xf - -C "$work/source"
~~~

## B. Контракты и происхождение

Из `$work/source` выполните `"$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q tests/test_singbox.py tests/test_singbox_attestation.py tests/test_cores.py tests/test_diag.py tests/test_singbox_generations.py`. Контракты проверяют закреплённый хэш, отклонение противоречивого digest, разбор конфигурации, переход на 1.14.7 и атомарный возврат предыдущего бинарника.

Скачайте `sing-box-1.14.7-linux-amd64.tar.gz` и `sing-box-1.14.7-linux-arm64.tar.gz` из неизменяемого релиза, сверьте хэши выше и положите оба архива под исходными именами в `$work`. Для каждого выполните `"$TEST_PY" -I -B docs/helpers/verify_singbox_attestation.py 1.14.7 "$archive"` с доверенным GitHub CLI. Нужны `RELEASE_TAG=PASS` и `BUILD_PROVENANCE=PASS` для обеих архитектур. В отдельной копии одного архива измените один байт и повторите проверку с исходным именем файла. Ожидается отказ. Сохраните проверенные исходные копии.

## C. Временный мост и откат

На amd64 извлеките `sing-box` из проверенного архива в закрытый исполняемый префикс. Подтвердите `sing-box version` = 1.14.7. Используйте проверенный Xray 26.11.9 как `XRAY` и укажите абсолютный путь к извлечённому sing-box как `SINGBOX`. Для запуска нужны отдельные ещё не созданные каталоги прогона.

~~~bash
cd "$work/source"
export PYTHONPATH="$work/source:$work/source/src:$work/source/tests"
timeout -k 5s 160s "$TEST_PY" -B -P -m docs.helpers.singbox_loopback_handoff \
    "$work/handoff" "$XRAY" "$SINGBOX"
timeout -k 5s 160s "$TEST_PY" -B -P -m docs.helpers.singbox_loopback_handoff \
    --rollback removed "$work/rollback" "$XRAY" "$SINGBOX"
~~~

Подтвердите `HANDOFF_BLUE_PATH=PASS`, `HANDOFF_GREEN_PATH=PASS`, `HANDOFF_CLEANUP=PASS` и `ROLLBACK_REMOVED=PASS`. Запишите исход проверки временных процессов после завершения. При недоступной фазе укажите причину и сохраните остальные результаты. Если доступен только amd64, отдельно отметьте `ARM64_RUNTIME=NOT_RUN`.

## D. Отчёт

При любом исходе опубликуйте один обезличенный Markdown `<UTC>_a2-singbox-1-14-7.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, SHA кандидата, SHA-256 бандла, ОС, архитектуру и результаты `PIN`, `CONTRACTS`, `AMD64_ATTESTATIONS`, `ARM64_ATTESTATIONS`, `TAMPER_REJECTED`, `AMD64_RUNTIME`, `HANDOFF`, `ROLLBACK` и `ARM64_RUNTIME`. Укажите первую ошибку без приватных данных, пропуски и блокировки. Полные логи остаются локально.

Проход выполняется вручную. Для автоматического запуска требуется зарегистрировать на ThinkCentre рецептуру совместной проверки аттестаций, моста и отката.
