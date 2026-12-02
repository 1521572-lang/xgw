# ThinkCentre · P2-OBS-14 · глубина NFQUEUE в веб-панели и Qt

Проверить показание «Пакеты в очереди» в веб-панели и Qt на ответах API с измеренным нулём, положительной глубиной и недоступным полем. Обе панели должны перестать показывать последнее число, когда подтверждение пропало. [Наблюдение за опустошением](https://github.com/1521572-lang/xgw/blob/ca1593dce3412bea485c6ba8e5633fdced5496f7/docs/reports/2026-12-02T180145Z_p1-nfqueue-drain-observation.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `3c25543f30c3402528d5ae0178cefce59f015411` |
| Родитель | `a58987541fd9eb5597b535b40ed7fee57f8695d8` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/nfqueue-panel-depth-20261202` |
| SHA-256 бандла | `cd06943ca3d16b9923d38d1cb6327e957b66598aafb06b75995463022e095b83` |

[Бандл кандидата](artifacts/xgw-p1-nfqueue-panel-depth.bundle)

DeepSeek Harness выполняет один ручной прогон на ThinkCentre с Ubuntu 24.04 LTS. Для автоматической очереди нужна регистрация этой группы контрактов, Web и Qt. Веб-проверка выполняет JavaScript страницы с тестовым DOM, Qt работает в offscreen, оба интерфейса получают синтетические данные. Контрольные поля рабочих служб читаются до и после. Сравнение метрик активных профилей при рабочей нагрузке требует согласованного окна.

## 1. Закрепить дерево кандидата

Запустить в Bash из имеющегося полного клона XGW. При отказе `PIN` опубликовать причину, остальные фазы отметить `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-nfqueue.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-PANEL-DEPTH-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-nfqueue-panel-depth.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' cd06943ca3d16b9923d38d1cb6327e957b66598aafb06b75995463022e095b83 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-panel-depth-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = 3c25543f30c3402528d5ae0178cefce59f015411
test "$PARENT" = a58987541fd9eb5597b535b40ed7fee57f8695d8
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## 2. Прогнать фазы

Укажи абсолютный путь к Python 3.12 с pytest и PyQt6 в `XGW_TEST_PYTHON`. При необходимости укажи абсолютный путь к Node.js с `node:test` в `XGW_TEST_NODE`. После ошибки любой фазы выполни доступные проверки.

~~~bash
PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
snapshot() {
    local slots
    slots=$(systemctl list-units --plain --no-legend --state=active 'xgw-singbox*.service' |
            awk '{print $1}' | sort) || return 1
    systemctl show -p Id -p LoadState -p ActiveState -p SubState -p InvocationID \
        -p ExecMainStartTimestampMonotonic -p NRestarts \
        xgw.service xgw-xray.service $slots
}
host_before=0
snapshot >"$D/before" || host_before=$?
cd "$TREE"
phase() {
    local label=$1 rc=0
    shift
    mkdir -p "$D/$label"/{home,tmp,run}
    chmod 0700 "$D/$label/run"
    env -i PATH=/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C.UTF-8 HOME="$D/$label/home" \
        TMPDIR="$D/$label/tmp" XDG_RUNTIME_DIR="$D/$label/run" \
        XGW_ROOT="$D/$label/xgw" PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        timeout -k 10s 5m "$@" >"$D/$label/log" 2>&1 || rc=$?
    printf '%s_RC=%d\n' "$label" "$rc"
}
pytest_run=( "$PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q -rs )
if "$PY" -B -P -c 'import pytest'; then
    phase CONTRACTS "${pytest_run[@]}" --junitxml="$D/contracts.xml" \
        tests/test_desync_worker.py tests/test_zapret2_panel.py tests/test_desync_monitor_queue.py \
        tests/test_desync_event_socket.py tests/test_cdn_queue_observation.py
else
    echo CONTRACTS=BLOCKED_DEPENDENCY
fi
NODE=${XGW_TEST_NODE:-$(command -v node || true)}
if [[ -n $NODE && -x $NODE ]]; then
    phase WEB "$NODE" --test tests/test_zapret2_web_refresh.cjs
else
    echo WEB=BLOCKED_DEPENDENCY
fi
if "$PY" -B -P -c 'import pytest; from PyQt6 import QtWidgets'; then
    phase QT "${pytest_run[@]}" --junitxml="$D/qt.xml" \
        tests/test_gui_qt.py::test_zapret2_queue_losses_are_visible_and_clear_on_stale_data
else
    echo QT=BLOCKED_DEPENDENCY
fi
host_after=0
snapshot >"$D/after" || host_after=$?
if (( host_before || host_after )) || ! grep -q '^LoadState=loaded$' "$D/before" ||
   grep -q '^LoadState=not-found$' "$D/before" "$D/after"; then
    echo HOST_FIELDS=UNAVAILABLE
elif cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DIFFER
fi
~~~

| Фаза | Критерий |
| --- | --- |
| `PIN` | SHA-256, ref, кандидат и родитель совпали. Дерево извлечено из коммита кандидата. |
| `CONTRACTS` | 164 теста проходят без пропусков. |
| `WEB` | 10 тестов без пропусков. Поле присутствует в HTML, показывает 0 и положительное значение. При устаревании, смене политики, выключенном состоянии, неверном или отсутствующем значении и потере связи поле показывает «Нет данных». |
| `QT` | Один тест без пропусков. Показаны 0 и положительное значение. При потере свежести или подтверждения строка убрана. При активной подтверждённой очереди и старом API показано «нет данных». Потери читаются отдельно. |
| `HOST_FIELDS` | `MATCH` по снимкам до и после. При `DIFFER` указать службы, названия отличающихся полей и установленную причину. При недоступных полях указать `UNAVAILABLE`. |

## 3. Опубликовать результат

При любом исходе опубликовать обезличенный Markdown `docs/reports/<UTC>_p1-nfqueue-panel-depth.md` в ветке `docs/thinkcentre-updates`. Указать ID `P1-NFQUEUE-PANEL-DEPTH-THINKCENTRE-2026-12-02`, SHA задания, кандидата, родителя и SHA-256 бандла, ОС, время UTC, исход каждой фазы, числа пройденных и пропущенных проверок и первое расхождение. Недоступную зависимость отметить `BLOCKED_DEPENDENCY`, недоступную операцию записи или чтения — `BLOCKED_ACCESS`. Логи, JUnit, значения полей юнитов и сведения о рабочих интерфейсах оставить у исполнителя. Вернуть ссылку и SHA отчёта.
