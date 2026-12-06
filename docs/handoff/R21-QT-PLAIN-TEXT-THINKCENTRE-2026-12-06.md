# ThinkCentre · R-21 · буквальный текст в Qt

Flash через DeepSeek Harness проверяет Qt на ThinkCentre с Ubuntu 24.04 LTS. Общие текстовые подписи окна используют `PlainText` для содержимого из состояния шлюза. Проверка выполняется непривилегированным пользователем с Qt offscreen, тестовой панелью на loopback и временными файлами. Для автоматического запуска нужна регистрация рецептуры R-21 на ThinkCentre. [Отчёт R‑29](https://github.com/1521572-lang/xgw/blob/0072404eff5a655f9344d8f40b2fa8aaf366c9d4/docs/reports/2026-12-06T1404Z_r29-uninstall-retry.md)

| Поле | Закреплённое значение |
|---|---|
| ID | p2-r21-qt-plain-text-2026-12-06-c5512564 |
| Кандидат | c5512564a7db6ed5501fe625a167f019b3de9984 |
| Родитель · принятый R-29 | 89e786830e00255e09b97877d62d4c6fef5fd63f |
| Отчёт R-29 | 0072404eff5a655f9344d8f40b2fa8aaf366c9d4 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/feat/r21-qt-plain-text-20261206 |
| SHA-256 бандла | 161dc361a691c3db9fcd3116e783fbb2363575cdb4ba7d7f603405719b2130ea |

[Бандл](artifacts/xgw-r21-qt-plain-text.bundle)

## Закрепление и запуск

Из полного клона XGW задайте `TASK_SHA` точным коммитом публикации этого ТЗ и `TEST_PY` абсолютным путём к Python 3.12 с pytest и PyQt6. При проблеме с закреплением опубликуйте `PIN=FAIL` либо `PIN=BLOCKED`, оставшиеся фазы отметьте `NOT_RUN`. Если недоступен PyQt6 или offscreen-плагин, укажите `QT_ENV=BLOCKED` и условия повтора.

~~~bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r21.XXXXXXXX)
remote=https://github.com/1521572-lang/xgw.git
candidate=c5512564a7db6ed5501fe625a167f019b3de9984
parent=89e786830e00255e09b97877d62d4c6fef5fd63f
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
ref=refs/heads/feat/r21-qt-plain-text-20261206
test -x "${TEST_PY:?}"
[[ "${TASK_SHA:?}" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
git -C "$repo" merge-base --is-ancestor "$TASK_SHA" FETCH_HEAD
git -C "$repo" show "$TASK_SHA:docs/handoff/R21-QT-PLAIN-TEXT-THINKCENTRE-2026-12-06.md" >/dev/null
git -C "$repo" show "$TASK_SHA:docs/handoff/artifacts/xgw-r21-qt-plain-text.bundle" \
    > "$work/code.bundle"
printf '%s  %s\n' 161dc361a691c3db9fcd3116e783fbb2363575cdb4ba7d7f603405719b2130ea "$work/code.bundle" | sha256sum --strict -c -
git -C "$repo" cat-file -e "$base^{commit}"
git clone --quiet --shared --no-checkout "$repo" "$work/repo"
git -C "$work/repo" bundle verify "$work/code.bundle"
git -C "$work/repo" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/repo" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/repo" rev-parse "$candidate^")" = "$parent"
mkdir "$work/src"
git -C "$work/repo" archive "$candidate" | tar -xf - -C "$work/src"
cd "$work/src"
export XGW_ROOT="$work/root" QT_QPA_PLATFORM=offscreen
export PYTHONPATH="$work/src/src:$work/src/tests"
timeout -k 3s 30s "$TEST_PY" -B -c 'from PyQt6.QtCore import PYQT_VERSION_STR, qVersion; from PyQt6.QtWidgets import QApplication; app = QApplication([]); print("PyQt6", PYQT_VERSION_STR, "Qt", qVersion(), "platform", app.platformName())'
run_phase() {
    local phase=$1 budget=$2 rc=0
    shift 2
    PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 3s "$budget" "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
        -q -rs --tb=short --basetemp "$work/pt-$phase" --junitxml "$work/$phase.xml" \
        "$@" || rc=$?
    printf '%s_EXIT=%s\n' "$phase" "$rc"
}
run_phase TEXT 90s tests/test_gui_qt.py -k subscription_labels_preserve_literal_text
run_phase REGRESSION 360s tests/test_gui_qt.py tests/test_gui_listing.py \
    tests/test_gui_model.py tests/test_gui_server_data.py
~~~

| Фаза | Критерий |
|---|---|
| `PIN` | Коммит ТЗ в истории ветки, SHA-256 бандла совпал, Git подтвердил кандидата и родителя. |
| `QT_ENV` | PyQt6 загружается, Qt использует offscreen. Записаны версии Python, PyQt6 и Qt. |
| `TEXT` | После обновления той же карточки имя, сведения об источнике и сообщение об ошибке сохраняют исходные символы тестовой строки при выделении текста. Режим всех трёх подписей — `PlainText`. Один выбранный тест должен пройти. |
| `REGRESSION` | Тесты окна Qt, модели состояния, списков и данных серверов проходят. Укажите счётчики и причины любых пропусков. |

## Отчёт

При любом исходе опубликуйте один обезличенный `docs/reports/<UTC>_r21-qt-plain-text.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата, родителя и SHA-256 бандла, ОС, версии Python/PyQt6/Qt, исходы `PIN`, `QT_ENV`, `TEXT`, `REGRESSION`, счётчики, длительность, коды и первую обезличенную ошибку. JUnit сохраните на ThinkCentre.
