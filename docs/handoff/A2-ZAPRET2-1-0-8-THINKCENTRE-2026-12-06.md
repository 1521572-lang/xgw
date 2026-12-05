# ThinkCentre · A2 · встроенный zapret2 1.0.8

DeepSeek Harness выполняет один изолированный непривилегированный проход на ThinkCentre с Ubuntu 24.04 LTS. Кандидат обновляет закреплённые исходники и комплект XGW до zapret2 1.0.8. Проверки включают Git-объекты издателя, две сборки, манифест комплекта и совместимость уже заданных пользователем путей 1.0.7. Используйте временные каталоги и синтетические данные тестов. Рабочие службы и сетевые правила находятся вне задания.

| Поле | Закреплённое значение |
|---|---|
| ID | `p0-a2-zapret2-1-0-8-2026-12-06-0c6f69a9` |
| Кандидат | `0c6f69a9b0ae945e65da5b38ef45fd5fe531aa2e` |
| Родитель | `254e2d341b22cb37bedab834385f84a556c1d660` |
| Ветка бандла | `refs/heads/test/a2-zapret2-1-0-8-20261206` |
| SHA-256 бандла | `9f042d09837bb96f600cfdf5f370a70d54a647041bb979c1c3d457ab54918128` |
| Тег и коммит исходников | `v1.0.8`, `93fbe9af8110107f44b70dba1ee956a0902f65b6` |
| Время исходного коммита | `1795594966` |

[Бандл кандидата](./artifacts/xgw-a2-zapret2-1-0-8.bundle) · [Релиз поставщика](https://github.com/bol-van/zapret2/releases/tag/v1.0.8)

## A. Закрепление

Задайте `TASK_SHA` из опубликованной ссылки на ТЗ и `TEST_PY` как абсолютный путь к Python с pytest. Начните из полного клона с предком `ef0ef9da5ce458479697fcce419c212f8d4854b0`.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-a2-zapret2.XXXXXXXX)
task=${TASK_SHA:?Укажите SHA коммита публикации}
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-a2-zapret2-1-0-8.bundle" >"$work/code.bundle"
printf '%s  %s\n' 9f042d09837bb96f600cfdf5f370a70d54a647041bb979c1c3d457ab54918128 \
    "$work/code.bundle" | sha256sum -c -
git -C "$repo" bundle verify "$work/code.bundle"
git clone -q --bare --no-hardlinks --no-local "$repo" "$work/git"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/a2-zapret2-1-0-8-20261206
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = 0c6f69a9b0ae945e65da5b38ef45fd5fe531aa2e
test "$(git -C "$work/git" rev-parse "$sha^")" = 254e2d341b22cb37bedab834385f84a556c1d660
mkdir "$work/source"
git -C "$work/git" archive "$sha" | tar -xf - -C "$work/source"
~~~

## B. Исходники и контракты

~~~bash
cd "$work/source"
git init --bare "$work/upstream.git"
git -C "$work/upstream.git" fetch --no-tags --depth=1 https://github.com/bol-van/zapret2.git \
    refs/tags/v1.0.8:refs/tags/v1.0.8
"$TEST_PY" -I -B packaging/build_release.py --check-upstream "$work/upstream.git"
"$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    tests/test_build_release.py tests/test_zapret2_bundle.py tests/test_desync_schema.py \
    tests/test_desync_worker.py tests/test_nfqws2.py tests/test_zapret2.py
~~~

Ожидаются совпадение 68 файлов с Git-объектами тега и отказ тестам подмены. Для совместимости запишите исходы загрузки явных путей 1.0.7, проверки комплекта по его закреплённому коммиту и отклонения Lua из другого комплекта. Отдельно укажите доступность подписи издателя. Локальная сверка GitHub показывает `immutable=false` и неподписанный исходный коммит.

## C. Две нативные сборки

При наличии компилятора, make, pkg-config и библиотек Lua 5.4, libnetfilter_queue, libnfnetlink, libmnl и zlib соберите архив обычным пользователем:

~~~bash
cd "$work/source"
(umask 077 && "$TEST_PY" -I -B packaging/build_release.py --output "$work/first")
(umask 022 && "$TEST_PY" -I -B packaging/build_release.py --output "$work/second")
(cd "$work/first" && sha256sum -c -- *.sha256)
(cd "$work/second" && sha256sum -c -- *.sha256)
first=$(find "$work/first" -maxdepth 1 -name '*.tar.gz' -print)
second=$(find "$work/second" -maxdepth 1 -name '*.tar.gz' -print)
cmp -- "$first" "$second"
~~~

Проверьте извлечённый `zapret2/1.0.8/bundle.json` штатным валидатором из кандидата. Зафиксируйте хэш ELF, версию и коммит манифеста, результат штатной проверки параметров при сборке, версию Lua и совпадение архивов. Для self-built ELF строка `--version` содержит время сборки и `lua_compat_ver`, закреплённые версия и коммит берутся из проверенного манифеста. Если зависимость отсутствует, укажите блокировку сборки и сохраните результаты фазы B.

## D. Отчёт

При любом исходе опубликуйте один обезличенный Markdown `<UTC>_a2-zapret2-1-0-8.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, SHA кандидата, SHA-256 бандла, ОС, архитектуру, результаты `PIN`, `UPSTREAM_SOURCE`, `CONTRACTS`, `LEGACY_PATHS`, `BUILD_NATIVE`, `PACKAGE_VALIDATE` и `REPRODUCIBLE`. Укажите блокировки, пропущенные сценарии и первую обезличенную ошибку. Полные логи и архивы сохраняются локально.

Проход выполняется вручную. Для автоматического запуска требуется зарегистрировать на ThinkCentre рецептуру сверки исходного тега и двух нативных сборок.
