# ThinkCentre · P2-OBS-14 · замеры активных профилей NFQUEUE

Предпроверка на `29b3a5f223474be995aad90dc5e554e20623b728` завершена. 165 контрактов прошли, четыре файла наблюдения совпали с рабочим деревом, рабочий API отдаёт схему глубины при выключенной очереди. Активные выборки ждут отдельного окна. [Отчёт предпроверки](https://github.com/1521572-lang/xgw/blob/835bb35544f6a95d9f3eaaa47251b0cf448f0a32/docs/reports/2026-12-02T212100Z_p1-nfqueue-active-profiles.md)

DeepSeek Harness выполняет один ручной прогон на ThinkCentre с Ubuntu 24.04 LTS. Перед включением очереди получить явное согласие владельца на конкретное окно и согласовать два профиля одного режима, сопоставимую нагрузку и исходный профиль для возврата. Владелец подтверждает начало каждого замера. Для автоматического запуска нужна регистрация рецептуры контролируемого наблюдения на ThinkCentre. Допуск владельца к рабочим действиям требуется и при автоматическом запуске.

## Закрепление

Выполнить из полного клона. Используется [закреплённый бандл](https://github.com/1521572-lang/xgw/blob/418ab89ef3138ebaeda900874c08030e0ca72853/docs/handoff/artifacts/xgw-p1-nfqueue-window-readiness.bundle), уже принятый при предпроверке. При ошибке закрепления опубликовать `PIN=FAIL` и отметить последующие фазы `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-nfqueue.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-PROFILE-MEASUREMENT-THINKCENTRE-2026-12-03.md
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

## Измерения

Использовать команды из [закреплённого ТЗ предпроверки](https://github.com/1521572-lang/xgw/blob/b63745e0b071d4fcee3950714d740f35d503460b/docs/handoff/P1-NFQUEUE-ACTIVE-PROFILES-THINKCENTRE-2026-12-02.md). Для нового прогона сохранить отдельные журналы в `$D`.

1. Выполнить из второго блока «Закрепление и подготовка» строки от `PY=` до `cd "$TREE"` включительно. Они задают Python и снимают исходные поля служб. Для этого же SHA 165 контрактов подтверждены предыдущим отчётом. Повторить их, только если изменилось окружение исполнения.
2. Выполнить третий блок из того же раздела. Он сверяет четыре файла рабочего наблюдения и читает API. Для измерения нужны `LIVE_FILES=PASS` и подтверждённая схема поля глубины. При отказе чтения, расхождении файлов или недоступности панели записать фактический результат и прекратить замеры.
3. После согласования окна определить функцию `observe` из раздела «Активные выборки». Владелец включает первый согласованный профиль и подтверждает начало. Выполнить `api_check`, записать итог `API_A` и при `ACTIVE_FIELDS_PRESENT` выполнить `observe A`. Тем же способом снять `API_B` и `observe B` для второго профиля. При первом пропуске записать причину и выполнить доступное чтение второго профиля, если это разрешено в окне. При отсутствии согласия указать `COMPARE=BLOCKED_WINDOW` и перейти к контрольному снимку.
4. После выборок владелец возвращает зафиксированное исходное состояние и подтверждает его в панели. Записать `PROFILE_RESTORE`. Выполнить блок сравнения из «Активных выборок» и блок из «Контроля служб и отчёта». `COMPARE=PASS` требует двух успешных 60-секундных наблюдений с интервалом 15 секунд и подтверждённой сопоставимости нагрузки. Задержку p50/p95 указать при отдельном сопоставимом замере, иначе записать `LATENCY=NOT_RUN`.

## Отчёт

При любом исходе опубликовать один Markdown `docs/reports/<UTC>_p1-nfqueue-profile-measurement.md` в `docs/thinkcentre-updates`. Записать ID `P1-NFQUEUE-PROFILE-MEASUREMENT-THINKCENTRE-2026-12-03`, SHA задания, кандидата `29b3a5f223474be995aad90dc5e554e20623b728`, родителя `86db5be091af462393e9b3496347e7fc0cdebc02`, SHA-256 бандла и ОС. Привести `PIN`, подтверждение окна и нагрузки, `LIVE_FILES`, чтение API до окна и в A/B, исход каждого сбора, `COMPARE`, `LATENCY`, `HOST_FIELDS`, `PROFILE_RESTORE`. Для состоявшихся выборок указать агрегаты из исходного ТЗ и отметить любые неполные интервалы. Данные API, сессии, поля служб, адреса и записи нагрузки оставить в приватных журналах.
