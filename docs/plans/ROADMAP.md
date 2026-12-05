# План доработки XGW

R-32 принят на 718ac29d. Следующее задание ThinkCentre — R-04, изоляция теневого Xray на кандидате 9dc129e1. После отчёта следующий пункт аудита — полнота поставки (A1). [Отчёт R-32](https://github.com/1521572-lang/xgw/blob/817b0066c9ec690d4146e6e06a7d0c8525daee41/docs/reports/2026-12-05T195000Z_r32-daemon-recovery.md) · [ТЗ R-04](../handoff/R04-SHADOW-ISOLATION-THINKCENTRE-2026-12-05.md) · [Дорожная карта](https://github.com/1521572-lang/xgw/blob/codex/r04-shadow-isolation-20261205/docs/plans/ROADMAP.md#точка-продолжения--аудит-5-декабря-2026-года) · [Статусы R-01–R-33](https://github.com/1521572-lang/xgw/blob/codex/r04-shadow-isolation-20261205/docs/plans/STATUS-INDEX.md#аудит-5-декабря-2026-года)

[Очередь ThinkCentre](../handoff/NEXT_STEP.md)

## Продолжение после приёмки 5 декабря

ThinkCentre подтвердил допуск внутри команды сбора Selective на кандидате `50d9f91b24d4c885d418bfcb6f837adc57b8826d`. В живом окне правило присутствовало во всех 44 снимках, очередь была непрерывной и обработала 1 205 пакетов при нулевом фоне. Обе клиентские серии остались неполными из-за TLS-таймаутов. Сравнение задержки, наблюдение восстановления маршрута и сравнение профилей остаются открытыми. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/e7c56a11940c1ab7b602a2d6dedf5752479775f2/docs/reports/2026-12-05T190200Z_p1-nfqueue-selective-collect-admission.md)
