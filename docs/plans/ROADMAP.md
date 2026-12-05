# План доработки XGW

На приёмку переданы две задачи. R-04 R2 устраняет ошибку импорта первого кандидата. A1 добавляет проверку Python-манифеста и запуск из временной распаковки перед заменой архива. Проверки можно провести независимо. [Отчёт первого прогона R-04](https://github.com/1521572-lang/xgw/blob/01c11219bcceaee60d65cc2b447307181e84b9cd/docs/reports/2026-12-05T201000Z_r04-shadow-isolation.md) · [ТЗ R-04 R2](../handoff/R04-SHADOW-ISOLATION-R2-THINKCENTRE-2026-12-05.md) · [ТЗ A1](../handoff/A1-RELEASE-RUNTIME-THINKCENTRE-2026-12-05.md)

[Полная дорожная карта](https://github.com/1521572-lang/xgw/blob/codex/a1-release-runtime-20261205/docs/plans/ROADMAP.md#точка-продолжения--аудит-5-декабря-2026-года) · [Реестр](https://github.com/1521572-lang/xgw/blob/codex/a1-release-runtime-20261205/docs/plans/STATUS-INDEX.md#аудит-5-декабря-2026-года) · [Очередь ThinkCentre](../handoff/NEXT_STEP.md)

## Продолжение после приёмки 5 декабря

ThinkCentre подтвердил допуск внутри команды сбора Selective на кандидате `50d9f91b24d4c885d418bfcb6f837adc57b8826d`. В живом окне правило присутствовало во всех 44 снимках, очередь была непрерывной и обработала 1 205 пакетов при нулевом фоне. Обе клиентские серии остались неполными из-за TLS-таймаутов. Сравнение задержки, наблюдение восстановления маршрута и сравнение профилей остаются открытыми. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/e7c56a11940c1ab7b602a2d6dedf5752479775f2/docs/reports/2026-12-05T190200Z_p1-nfqueue-selective-collect-admission.md)
