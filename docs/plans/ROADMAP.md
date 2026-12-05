# План доработки XGW

На приёмку передан R‑33 на 6b174d9e. Общее дерево включает A1 и R‑04. В ТЗ есть проверки Standalone, Unix-сокета, прав доверенных файлов, Linux-архива и изолированного запуска Xray с исполняемой файловой системы. [ТЗ R‑33](../handoff/R33-STANDALONE-CONTRACTS-THINKCENTRE-2026-12-05.md) · [Отчёт A1](../reports/2026-12-05T202300Z_a1-release-runtime.md) · [Отчёт R‑04 R2](../reports/2026-12-05T203000Z_r04-shadow-isolation-r2.md)

[Полная дорожная карта](https://github.com/1521572-lang/xgw/blob/codex/r33-standalone-contracts-20261205/docs/plans/ROADMAP.md#точка-продолжения--аудит-5-декабря-2026-года) · [Реестр](https://github.com/1521572-lang/xgw/blob/codex/r33-standalone-contracts-20261205/docs/plans/STATUS-INDEX.md#аудит-5-декабря-2026-года) · [Очередь ThinkCentre](../handoff/NEXT_STEP.md)

## Продолжение после приёмки 5 декабря

ThinkCentre подтвердил допуск внутри команды сбора Selective на кандидате `50d9f91b24d4c885d418bfcb6f837adc57b8826d`. В живом окне правило присутствовало во всех 44 снимках, очередь была непрерывной и обработала 1 205 пакетов при нулевом фоне. Обе клиентские серии остались неполными из-за TLS-таймаутов. Сравнение задержки, наблюдение восстановления маршрута и сравнение профилей остаются открытыми. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/e7c56a11940c1ab7b602a2d6dedf5752479775f2/docs/reports/2026-12-05T190200Z_p1-nfqueue-selective-collect-admission.md)
