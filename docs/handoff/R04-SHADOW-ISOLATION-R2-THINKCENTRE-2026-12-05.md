# ThinkCentre · R-04 · повтор проверки изоляции теневого Xray

Первый прогон остановился до запуска Xray. В модуле shadow вызывался os.geteuid() без импорта os. На повторном кандидате добавлен импорт. Сценарии, рабочая платформа и границы доступа прежние. [Отчёт первого прогона](../reports/2026-12-05T201000Z_r04-shadow-isolation.md) · [Изменение кода](https://github.com/1521572-lang/xgw/commit/294cee6fabdbb9af1e6d97cd7323815a66cf4a07)

| Поле | Закреплённое значение |
|---|---|
| ID | p0-r04-shadow-isolation-r2-2026-12-05-294cee6f |
| Кандидат | 294cee6fabdbb9af1e6d97cd7323815a66cf4a07 |
| Родитель | 45d55ff7b5fe6f497e1bbabbde1c232bfe90d7bc |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка внутри бандла | refs/heads/test/r04-shadow-isolation-r2-20261205 |
| SHA-256 бандла | 353c1a9cb6b05915251e4598d842d23695eda43fbb99165cfe322639371c1996 |

[Бандл](./artifacts/xgw-r04-shadow-isolation-r2.bundle)

## A. Закрепление

Задайте TASK_SHA из ссылки на это ТЗ и TEST_PY как абсолютный путь к Python с pytest. Для живых фаз задайте XGW_XRAY_BIN как абсолютный путь к проверенному Xray.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-r04-r2.XXXXXXXX)
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r04-shadow-isolation-r2.bundle" \
    >"$work/code.bundle"
printf '%s  %s\n' 353c1a9cb6b05915251e4598d842d23695eda43fbb99165cfe322639371c1996 \
    "$work/code.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$repo" "$work/git"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r04-shadow-isolation-r2-20261205
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = 294cee6fabdbb9af1e6d97cd7323815a66cf4a07
test "$(git -C "$work/git" rev-parse "$sha^")" = 45d55ff7b5fe6f497e1bbabbde1c232bfe90d7bc
mkdir "$work/source"
git -C "$work/git" archive "$sha" | tar -xf - -C "$work/source"
PYTHONPATH="$work/source/src" "$TEST_PY" -B -c \
    'from xgw.watch import shadow; assert callable(shadow.os.geteuid)'
~~~

## B. Контракты и живые фазы

На подготовленном дереве выполните фазы B и C исходного ТЗ с тем же каталогом work и теми же переменными TEST_PY, XGW_XRAY_BIN. Зафиксируйте независимые исходы PIN, CONTRACTS, LIVE_USER, LIVE_SYSTEMD и HOST_FIELDS. Признаки завершения LIVE_SYSTEMD включают ненулевые UID/GID, только CAP_NET_RAW, NoNewPrivs, недоступность конфига постороннему UID и рост счётчика метки в приватной сети. При отсутствии разрешённого sudo выполните непривилегированные фазы и зафиксируйте LIVE_SYSTEMD=BLOCKED. [Фазы B и C с командами](https://github.com/1521572-lang/xgw/blob/88b774cf0d291653d6a68911956b47216c6d9690/docs/handoff/R04-SHADOW-ISOLATION-THINKCENTRE-2026-12-05.md#b-контракты-и-непривилегированный-xray)

## C. Отчёт

При любом исходе опубликуйте один обезличенный файл вида <UTC>_r04-shadow-isolation-r2.md в docs/reports/ на docs/thinkcentre-updates. Укажите SHA ТЗ, кандидата, версию ОС, ядра, systemd и Xray, исходы фаз и первую ошибку без приватных данных. Полные логи и JUnit сохраните локально.
