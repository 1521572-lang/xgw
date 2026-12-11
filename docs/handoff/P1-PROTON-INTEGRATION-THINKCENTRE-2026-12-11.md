# ThinkCentre · P1 · сведение поставки Proton

Развёртывание Proton на ThinkCentre принято. Отчёты подтвердили установку, веб-панель, Qt и открытие того же окна из трея. Проверьте уже опубликованный интеграционный снимок перед решением владельца по `main`. Его дерево поставки совпадает с `1914cda3`, а история включает закреплённые вершины `main`, `integration/zapret2-batch1` и прежнего кандидата P1. Полный набор CI этого снимка и сборка архива остаются зачётными фазами этого ТЗ. [Отчёт трея](https://github.com/1521572-lang/xgw/blob/cce0a6fa44b3dc7c57e568c211adf01f53b37f98/docs/reports/2026-12-11T0651Z_proton-installed-tray.md) · [Интеграционный снимок](https://github.com/1521572-lang/xgw/tree/c46a18c3e91b69a6e9ce0d2e14b04da4a6269dff)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-proton-integration-2026-12-11-c46a18c3` |
| Кандидат интеграции | `c46a18c3e91b69a6e9ce0d2e14b04da4a6269dff` |
| Родитель кандидата | `6abe69dbf112691b61dca59fb307225135d25650` |
| Исходник принятой поставки | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 принятого Linux-архива R4 | `bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b` |
| `main` на момент постановки | `71ba93b15a430460f275817ac41dc9cf373cbfef` |
| `integration/zapret2-batch1` на момент постановки | `43ae326c377d429704c7ff417c17ea8539504a14` |
| Прежний кандидат P1 | `0459c7068b020204f4690cca0054ea0e05c31a53` |

Фазы проходят в одноразовой Ubuntu 24.04 amd64 от обычного пользователя. Слияние в `main`, теги, выпуск артефактов и операции на рабочем шлюзе остаются вне этого прогона. Получите объекты напрямую с GitHub, бандл для снимка не требуется.

## A. Закрепление и дерево

Укажите полный SHA коммита публикации карточки в `TASK_SHA`. Сохраните тот же терминал для B и C.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ "$ID" == ubuntu && "$VERSION_ID" == 24.04 && "$(uname -m)" == x86_64 && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
task=${TASK_SHA:?Укажите полный SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
code=c46a18c3e91b69a6e9ce0d2e14b04da4a6269dff
parent=6abe69dbf112691b61dca59fb307225135d25650
release=1914cda32d140b71616a1557dafd83abffc46d3e
main=71ba93b15a430460f275817ac41dc9cf373cbfef
integration=43ae326c377d429704c7ff417c17ea8539504a14
previous=0459c7068b020204f4690cca0054ea0e05c31a53
card=docs/handoff/P1-PROTON-INTEGRATION-THINKCENTRE-2026-12-11.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "${TMPDIR:-/tmp}/xgw-proton-integration.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$code"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" rev-parse --verify "$code^")" = "$parent"
for ancestor in "$release" "$main" "$integration" "$previous"; do
    git -C "$repo" merge-base --is-ancestor "$ancestor" "$code"
done
git -C "$repo" diff --quiet "$release" "$code" -- . ':(exclude)docs/**' ':(exclude)tests/**'
git -C "$repo" rev-list --left-right --count "$main...$code"
git -C "$repo" rev-list --left-right --count "$integration...$code"
for name in integrated accepted; do mkdir "$work/$name"; done
git -C "$repo" archive "$code" | tar -xf - -C "$work/integrated"
git -C "$repo" archive "$release" | tar -xf - -C "$work/accepted"
printf 'PIN=PASS TREE=PASS\n'
~~~

При расхождении в A остановите прогон и укажите причину. B и C независимы друг от друга.

## B. Поставка из двух закреплённых деревьев

Соберите принятый и интеграционный снимки в одном госте одной версией компилятора. Используйте зависимости из `packaging/README.md`. Сборщик проверяет CLI из распакованной поставки. Сравните также итоговые файлы архива побайтно.

~~~bash
bash -euo pipefail -s -- "$work" <<'BUILD' || printf 'ARCHIVE_PAIR=FAIL\n'
work=$1
mkdir "$work/home" "$work/tmp"
archive=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
for name in integrated accepted; do
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
        timeout -k 10s 8m /usr/bin/python3 -IB "$work/$name/packaging/build_release.py" \
        --output "$work/$name-dist" >"$work/$name-build.log" 2>&1
    (cd "$work/$name-dist" && sha256sum --strict -c -- "$archive.sha256")
done
cmp "$work/integrated-dist/$archive" "$work/accepted-dist/$archive"
printf 'ARCHIVE_PAIR=PASS SHA256='
sha256sum -- "$work/integrated-dist/$archive" | cut -d ' ' -f 1
BUILD
~~~

Укажите отдельно, совпал ли общий SHA-256 с историческим R4. Если оба новых архива равны, а их хеш отличается от исторического, приложите версии Ubuntu, компилятора и зависимостей из `bundle.json` пересобранного архива. Не обозначайте побайтовое совпадение с R4 без совпадения SHA-256. Расхождение самих двух пересборок укажите как `ARCHIVE_PAIR=FAIL`.

## C. Штатный набор Unit and Qt

Укажите абсолютный `TEST_PY` существующего окружения с зависимостями из `tests/requirements-ci.txt` и системными PyQt6/QtSvg. Штатный сценарий сам задаёт временные HOME, XGW_ROOT и offscreen Qt.

~~~bash
if [[ "${TEST_PY:-}" = /* && -x "$TEST_PY" ]]; then
    if timeout -k 10s 55m bash "$work/integrated/tests/run_unit_ci.sh" \
        "$TEST_PY" "$work/ci" >"$work/ci.log" 2>&1; then
        printf 'UNIT_QT=PASS\n'
    else
        printf 'UNIT_QT=FAIL RC=%s\n' "$?"
    fi
else
    printf 'UNIT_QT=BLOCKED\n'
fi
~~~

Подсчитайте passed/failed/skipped из `junit.xml`, отметьте четыре группы GUI и оба показателя покрытия из `coverage.xml`. При новом падении укажите точный узел. Если требуется понять, связано ли оно со снимком интеграции, повторите только этот узел и сравните с принятым деревом в том же госте. При отсутствии инструментария одной фазы выполните доступную фазу и запишите точный блокер.

## D. Отчёт

Опубликуйте один обезличенный отчёт в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и релиза, итог `PIN`, `TREE`, `ARCHIVE_PAIR`, сравнение с R4 и `UNIT_QT`. Укажите оба счётчика истории, версию ОС, сводку покрытия и ошибки по отдельным узлам при их наличии. Архивы, XML и журналы оставьте локально. После полного PASS передайте владельцу решение о слиянии в `main`.
