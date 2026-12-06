# ThinkCentre · R-29 · ошибки удаления файлов и повтор

Flash через DeepSeek Harness проверяет удаление XGW на ThinkCentre с Ubuntu 24.04 LTS. При отказе файловой системы команда сообщает путь, возвращает код 1 и даёт инструкцию для повторной попытки. Выполняйте тесты непривилегированным пользователем на временном дереве с подставными системными командами. Для автоматического запуска нужна регистрация рецептуры R-29 на ThinkCentre. [Отчёт R-28](https://github.com/1521572-lang/xgw/blob/cad97fd49218575545f8e3c2b5a8e0dadc601d12/docs/reports/2026-12-06T1330Z_r28-fetch-response-memory.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p2-r29-uninstall-retry-2026-12-06-89e78683 |
| Кандидат | 89e786830e00255e09b97877d62d4c6fef5fd63f |
| Родитель · принятый R-28 | b28cfae9df895d45c155deff33b775ef1eb9025f |
| Отчёт R-28 | cad97fd49218575545f8e3c2b5a8e0dadc601d12 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/feat/r29-uninstall-retry-20261206 |
| SHA-256 бандла | 3f6912a65b0d6b7dbbf83888ce04789150a4ae380c5af6ccd5852f35a482df82 |

[Бандл](artifacts/xgw-r29-uninstall-retry.bundle)

## Закрепление и запуск

Из полного клона XGW задайте `TASK_SHA` точным коммитом публикации этого ТЗ и `TEST_PY` абсолютным путём к Python 3.12 с pytest и зависимостями XGW. При проблеме с закреплением опубликуйте `PIN=FAIL` либо `PIN=BLOCKED`, оставшиеся фазы отметьте `NOT_RUN`.

~~~bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r29.XXXXXXXX)
remote=https://github.com/1521572-lang/xgw.git
candidate=89e786830e00255e09b97877d62d4c6fef5fd63f
parent=b28cfae9df895d45c155deff33b775ef1eb9025f
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/feat/r29-uninstall-retry-20261206
test -x "${TEST_PY:?}"
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" show "$TASK_SHA:docs/handoff/R29-UNINSTALL-RETRY-THINKCENTRE-2026-12-06.md" >/dev/null
git -C "$repo" show "$TASK_SHA:docs/handoff/artifacts/xgw-r29-uninstall-retry.bundle" \
    > "$work/code.bundle"
printf '%s  %s\n' 3f6912a65b0d6b7dbbf83888ce04789150a4ae380c5af6ccd5852f35a482df82 "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" cat-file -e "$base^{commit}"
git clone --quiet --shared --no-checkout "$repo" "$work/repo"
git -C "$work/repo" bundle verify "$work/code.bundle"
git -C "$work/repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/repo" rev-parse "$candidate^")" = "$parent"
mkdir "$work/src"
git -C "$work/repo" archive "$candidate" | tar -xf - -C "$work/src"
cd "$work/src"
export XGW_ROOT="$work/root"
export PYTHONPATH="$work/src/src:$work/src/tests"
run_phase() {
    local phase=$1 budget=$2 rc=0
    shift 2
    env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 3s "$budget" "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
        -q -rs --tb=short --basetemp "$work/pt-$phase" --junitxml "$work/$phase.xml" \
        "$@" || rc=$?
    printf '%s_EXIT=%s\n' "$phase" "$rc"
}
run_phase FILE_RETRY 90s tests/test_install.py -k "uninstall_reports or uninstall_on_a_clean_system"
run_phase REGRESSION 600s tests/test_install.py tests/test_ops.py tests/test_appapi.py \
    tests/test_tailscale_t2.py tests/test_tray.py
~~~

| Фаза | Критерий |
|---|---|
| `PIN` | Коммит ТЗ в истории ветки, SHA-256 бандла совпал, Git подтвердил кандидата и родителя. |
| `FILE_RETRY` | При отказе удаления каталога состояния, каталога настроек в режиме `--purge` или каталога времени выполнения исход 1, путь виден, итог об успешном удалении отсутствует. До начала удаления кода команда и журнал доступны. После устранения отказа повтор завершается с 0. Отказ удаления команды после очистки кода выдаёт путь и подсказку о запуске из сохранённой копии. Удаление на пустом дереве завершается с 0. |
| `REGRESSION` | Проходят проверки установки, удаления, команд CLI, мобильного API, Tailscale и трея. В этой фазе один сценарий AppAPI с живым Xray может быть пропущен по условию `XGW_XRAY_BIN`. Приведите фактические счётчики и причины пропусков. |

## Отчёт

При любом исходе опубликуйте один обезличенный `docs/reports/<UTC>_r29-uninstall-retry.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, ОС, версию Python, исходы `PIN`, `FILE_RETRY`, `REGRESSION`. Приложите счётчики, длительность, коды и первую обезличенную ошибку. JUnit сохраните на ThinkCentre. Удаление рабочего XGW в этот проход не входит.
