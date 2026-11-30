# ThinkCentre · подтверждение интервала таймера очереди

Подписанная проба `p1-queue-timer-watchdog-2026-11-30-89a344f0` на `89a344f036dc122796f7b87510dd8e6d3b15188d` прошла. JSON и Markdown опубликованы одним коммитом. В JSON фаза `01-pytest-watchdog` завершилась с кодом 0 за 1,462 с, `HOST_FIELDS.match=true`. Markdown содержит строку «опрос каждые 5 минут». В сообщении о настройке указан интервал 10 минут. Для определения фактического расписания нужны данные менеджера systemd и журнала запусков. [Отчёт очереди](https://github.com/1521572-lang/xgw/blob/64c7e2340ea80ed7fb4533f8438de25cf9a85099/docs/reports/p1-queue-timer-watchdog-2026-11-30-89a344f0.md) · [JSON очереди](https://github.com/1521572-lang/xgw/blob/64c7e2340ea80ed7fb4533f8438de25cf9a85099/docs/reports/p1-queue-timer-watchdog-2026-11-30-89a344f0.json)

DeepSeek выполняет это уточнение в сеансе на ThinkCentre. Контрольный ID уже выполнен. Для проверки расписания следующий тик может быть пустым. ThinkCentre выполнил отдельную проверку Qt для `5619ad13` в сеансе. Прошли все шесть прогонов. [Отчёт Qt](https://github.com/1521572-lang/xgw/blob/d93af729be34ab5e78fd45b2ec306e875c794bb2/docs/reports/2026-11-30T170947Z_p1-release-archive-gui-lifecycle.md). [Основное ТЗ диагностики](https://github.com/1521572-lang/xgw/blob/814be6d95dc2de3fb8c0e5a382955fb8d7191b88/docs/handoff/P1-THINKCENTRE-QUEUE-TIMER-DIAGNOSTICS-2026-11-30.md)

## Проверка

1. Найди фактический менеджер и таймер, которые обслуживают очередь. Сними `TimersCalendar`, `TimersMonotonic`, `NextElapseUSecRealtime`, `LastTriggerUSec`, `AccuracyUSec`, `RandomizedDelayUSec` и `Triggers`. Для пользовательского юнита команды выполняются в менеджере владельца очереди. Для системной установки убери `--user` и используй `--unit` при чтении журнала. Если имена отличаются, подставь обнаруженные.

   ~~~bash
   timer=xgw-thinkcentre-queue.timer
   worker=xgw-thinkcentre-queue.service
   TZ=UTC systemctl --user show "$timer" -p TimersCalendar -p TimersMonotonic \
       -p NextElapseUSecRealtime -p LastTriggerUSec -p AccuracyUSec \
       -p RandomizedDelayUSec -p Triggers -p ActiveState -p SubState
   TZ=UTC systemctl --user show "$worker" -p TriggeredBy -p InvocationID \
       -p ExecMainStartTimestamp -p ExecMainExitTimestamp
   journalctl --user --user-unit "$timer" --user-unit "$worker" --utc --no-pager \
       --since '2026-11-30 16:45:00 UTC' -n 180
   ~~~

2. По журналу сопоставь запуск пробы в `17:00:33Z` с вызовом службы. Укажи доказанный способ запуска. Если источник прежнего запуска не сохранился, укажи `UNKNOWN`. Возьми два последовательных естественных тика после установки текущего расписания. Сопоставь время запуска службы и её InvocationID с показаниями таймера, учти допуск и случайную задержку. Проверь, что выполненный ID не запускается ещё раз. К публикации приложи только времена UTC, рассчитанный интервал и исход каждой фазы.
3. Если на самом деле работает прежний 5-минутный таймер, восстанови разрешённое 10-минутное расписание по основному ТЗ, затем повтори наблюдение двух тиков. Проверь отдельно интервал публикатора, если он автономный. Если система показывает 10 минут, а «5 минут» приходит из шаблона отчёта, зафиксируй источник строки. Для правки шаблона укажи файл или модуль, если его удалось определить. Прежний отчёт очереди сохраняет исходные данные.
4. При любом исходе самостоятельно опубликуй один обезличенный `docs/reports/<UTC>_p1-queue-timer-diagnostics.md` в `docs/thinkcentre-updates`. Укажи SHA основного ТЗ и дополнения, контрольный ID, источник запуска, настройки и UTC двух тиков, состояние очереди, публикатора и рабочих служб. Укажи, какие параметры изменены, если для 10 минут потребовалась правка. Для закрытия интервала нужны действующее 10-минутное расписание и два естественных тика. При блокировке зафиксируй конкретный недостающий источник или доступ.
