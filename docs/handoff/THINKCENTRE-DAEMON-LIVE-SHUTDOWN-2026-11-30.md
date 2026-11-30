# ThinkCentre · приёмка остановки рабочего демона XGW

Кандидат `cb3a23785c8312582641643d6c24d79b4a5e7629` принят в окружении очереди после перезапуска пользовательского менеджера. Две фикстуры и журнальные контракты прошли. Следующий критерий — измерение фактической остановки одной активации `xgw.service` и подтверждение восстановления шлюза после перезапуска. [Последний отчёт](https://github.com/1521572-lang/xgw/blob/6acf522b537285ebbc3fdb3f44c385f71baae39f/docs/reports/p1-queue-journal-systemd-retry-2026-11-30-cb3a2378.md) · [Бандл](https://github.com/1521572-lang/xgw/blob/aa70e435a1e90aeb7d16fe417dc27faa2c05fdff/docs/handoff/artifacts/xgw-queue-journal-systemd.bundle)

DeepSeek запускает технические проверки самостоятельно на ThinkCentre с Ubuntu 24.04 LTS. Для A достаточно доступа на чтение. Для B нужно согласие владельца на конкретное окно и ровно один перезапуск `xgw.service`. Если согласия нет, выполни A и укажи `B=NOT_RUN`. Обе фазы выполняются из сеанса с доступом к терминалу.

## A. Подготовка и чтение

Из локального зеркала XGW получи закреплённый бандл по SHA `aa70e435a1e90aeb7d16fe417dc27faa2c05fdff`, проверь SHA‑256 `b02a8c9e336463dc78047259ba11fe5c57aba2519ba9189f518a15bad3a2137a` и `git bundle verify`. Импортируй только объект кандидата и извлеки его во временный каталог `D/tree` без установки. В приватной рабочей области выполни следующий блок. Необходимо убедиться, что текущий процесс запущен из проверенного комплекта. При расхождении файлов или невозможности подтвердить ревизию процесса отметь `A=BLOCKED_VERSION`. Приёмка обновления проводится по отдельному согласованному заданию.

~~~bash
umask 077
state=$(systemctl show xgw.service -p ActiveState --value)
invocation=$(systemctl show xgw.service -p InvocationID --value)
systemctl show xgw.service -p ExecStart -p KillMode -p TimeoutStopUSec -p MainPID >"$D/before.service"
if [[ $state != active || ! $invocation =~ ^[a-f0-9]{32}$ || $invocation == 00000000000000000000000000000000 ]]; then
    echo A=BLOCKED_SERVICE
elif ! cmp -s "$D/tree/src/xgw/daemon.py" /opt/xgw/lib/xgw/daemon.py ||
     ! cmp -s "$D/tree/src/xgw/cli.py" /opt/xgw/lib/xgw/cli.py ||
     ! cmp -s "$D/tree/src/xgw/logs.py" /opt/xgw/lib/xgw/logs.py; then
    echo A=BLOCKED_VERSION
elif ! timeout 20s /usr/local/bin/xgw logs --shutdown --json --invocation-id "$invocation" \
        >"$D/before.shutdown.json" 2>"$D/before.shutdown.err"; then
    echo A=BLOCKED_JOURNAL
else
    echo A=FILES_AND_JOURNAL_OK
fi
~~~

Сверь `ExecStart` со штатным launcher, время последней загрузки процесса с доказательством установленного кандидата и результат пустого либо непустого запроса. Сними приватный контроль конфигурации, состояний и PID ядер, активного слота и контрольного HTTPS через уже принятый маршрут. Для контрольного запроса используй тот же ресурс и тот же маршрут до и после. Без успешного контроля либо если идёт смена поколения, B остаётся закрытой. [Прежняя рабочая приёмка](INSTALL-CODE-LIVE-WINDOW-2026-11-28.md)

## B. Согласованный перезапуск одного юнита

1. Сразу перед операцией повтори A и сохрани актуальный InvocationID, PID демона и бюджет остановки. Запиши начало UTC. Если предыдущий кандидат, состояния или исходный HTTPS изменились, остановись на A.
2. Выполни одну операцию `sudo -n systemctl restart xgw.service`. Если sudo требует подтверждения, DeepSeek запрашивает его в окне. Измерь полное время команды, отдельно от `total_s` в журнале. После команды дождись `active` и готовности штатного контроля. При сбое восстановления сохрани приватный вывод и сообщи владельцу фактическое состояние.
3. Прочитай старую активацию командой `xgw logs --shutdown --json --invocation-id OLD_ID`. Если строка появится с задержкой, повтори чтение с ограниченным ожиданием до 15 секунд. Критерий — ровно одна запись `complete`, пустой `failed_phases`, все базовые фазы и `total_s` меньше действующего бюджета остановки. Базовые фазы — `finish_tick`, `retire_desync`, `background`, `diary`, `store`, `final_desync`. Фазы `cancel_provider_dns`, `status_page`, `net_events` и `panel` сверяй с тем, были ли активны соответствующие задачи и компоненты. У нового процесса должны быть новый ID и PID. Запрос старого ID сохраняет прежнюю строку, а новый ID её не возвращает. [Принятый системный сценарий](P1-DAEMON-SHUTDOWN-INVOCATION-2026-11-30.md)
4. Повтори контрольный HTTPS, состояния и PID ядер, сравнение слота и хэшей настроек. Проверь `PRAGMA quick_check` через SQLite в режиме `mode=ro`. Запиши отдельно восстановление автоматики и изменение только PID демона. При расхождении данных оставь в отчёте фактический исход, включая измеренную фазу сбоя.

## Отчёт

DeepSeek публикует один обезличенный Markdown в `docs/reports/` ветки `docs/thinkcentre-updates` с именем, оканчивающимся на `_daemon-live-shutdown.md`. Укажи SHA кандидата и карточки, A и B, итог команды restart, длительность остановки и восстановления, соответствие фаз и контроля до и после. Для отчёта этого задания достаточно Markdown. Сырые журналы, хэши настроек, идентификаторы запусков и адреса оставь в приватной рабочей области.
