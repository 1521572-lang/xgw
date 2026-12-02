# ThinkCentre · P2-OBS-14 · NFQUEUE под сопоставимой нагрузкой

Два активных окна на `29b3a5f223474be995aad90dc5e554e20623b728` подтвердили поля API и сбор по разным профилям одного режима. В окне A выделено 280 ID за 54,2 с, в B — 54 ID за 56,5 с. Оба окна прошли без отказов доставки и переполнения. Однородность нагрузки и задержка остаются открыты. [Отчёт активных окон](https://github.com/1521572-lang/xgw/blob/06f1a54d2a078a8ec0e65ec30e332a2c75e378ab/docs/reports/2026-12-02T214000Z_p1-nfqueue-active-profiles.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS с [закреплённым бандлом](https://github.com/1521572-lang/xgw/blob/418ab89ef3138ebaeda900874c08030e0ca72853/docs/handoff/artifacts/xgw-p1-nfqueue-window-readiness.bundle). Перед рабочими замерами владелец подтверждает отдельное окно, ту же пару профилей, источник контролируемых запросов и исходное состояние для возврата. Автозапуск зависит от регистрации на ThinkCentre рецептуры контролируемого наблюдения. При отсутствии окна указать `WINDOW=BLOCKED_WINDOW`, при отсутствии согласованного источника нагрузки — `LOAD=BLOCKED_FIXTURE`. В этих случаях выполнить только доступную подготовку и чтение API.

## Закрепление и подготовка

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-nfqueue.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-MATCHED-LOAD-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-nfqueue-window-readiness.bundle
git -C "$REPO" show "418ab89ef3138ebaeda900874c08030e0ca72853:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' c8b3b8a0f717d220e37ecef19fd1c224242e10aad451ddad6e321af9e35174de "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-window-readiness-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = 29b3a5f223474be995aad90dc5e554e20623b728
test "$PARENT" = 86db5be091af462393e9b3496347e7fc0cdebc02
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

В той же оболочке выполнить из [закреплённого ТЗ наблюдения](https://github.com/1521572-lang/xgw/blob/b63745e0b071d4fcee3950714d740f35d503460b/docs/handoff/P1-NFQUEUE-ACTIVE-PROFILES-THINKCENTRE-2026-12-02.md) начало второго блока раздела «Закрепление и подготовка» от `PY=` до `cd "$TREE"` включительно и следующий блок для сверки четырёх рабочих файлов и чтения API. 165 контрактов того же SHA уже приняты. Повторять их при изменении окружения проверки. При расхождении файлов или недоступности API записать исход и сохранить снимок служб.

## Парные замеры

1. Согласовать один ограниченный сценарий на разрешённом тестовом источнике. Для обоих профилей сохранить один и тот же приватный сценарий запросов, клиент, маршрут, набор объектов, размеры ответов, расписание и лимит времени. Записать план и фактическое число попыток по каждому виду запроса, успехи, ошибки и полученные байты. Фоновый трафик оценить короткими чтениями счётчиков до обоих запусков. При существенном различии фоновой нагрузки по заранее согласованному пределу указать `LOAD=UNMATCHED`.
2. Владелец включает первый профиль и подтверждает его после появления стабильного поколения. Выполнить `api_check`, при `ACTIVE_FIELDS_PRESENT` начать `observe A` из «Активных выборок» и согласованный сценарий в пределах того же интервала. Повторить для B после подтверждения второго профиля. При смене профиля, поколения или конфигурации внутри выборки сохранить фактический частичный исход. Использовать отдельные журналы.
3. После обоих замеров владелец возвращает исходный режим и профиль. Повторить чтение панели и контрольный HTTPS. Снять итоговые поля служб. Перезапуск ядра, смену поколения и состояние балансировщика сообщать отдельно от возврата профиля.
4. Выполнить блоки сравнения и контроля служб из закреплённого ТЗ. `LOAD=MATCH` требует одинакового сценария и сопоставимого фона. Для `COMPARE=PASS` нужны `LOAD=MATCH`, два успешных окна разных профилей одного режима, подтверждённые активные поля и непрерывные счётчики. Опубликовать глубину, доставку и потери для обоих окон с числом ID и секунд. Непрерывная нулевая глубина означает `DRAIN=NOT_OBSERVED`. При измеренном переходе от положительной глубины к нулю указать интервал наблюдения. Замер времени доставки требует отдельного измерения.
5. Если клиент зафиксировал задержку сопоставимых запросов, опубликовать число измерений, метод, p50 и p95 по одинаковым видам запросов и отдельно число ошибок. Иначе записать `LATENCY=NOT_RUN`.

## Отчёт

При любом исходе опубликовать один Markdown `docs/reports/<UTC>_p1-nfqueue-matched-load.md` в `docs/thinkcentre-updates`. Записать ID `P1-NFQUEUE-MATCHED-LOAD-THINKCENTRE-2026-12-03`, SHA задания, кандидата `29b3a5f223474be995aad90dc5e554e20623b728`, родителя `86db5be091af462393e9b3496347e7fc0cdebc02`, SHA-256 бандла и ОС. Указать `PIN`, `WINDOW`, `LOAD`, `LIVE_FILES`, `API_A`, `API_B`, исходы сборов, `COMPARE`, `DRAIN`, `LATENCY`, `HOST_FIELDS`, `PROFILE_RESTORE`. Обезличенные агрегаты достаточны. Адреса, записи API, настройки, журналы и данные сессии оставить у исполнителя.
