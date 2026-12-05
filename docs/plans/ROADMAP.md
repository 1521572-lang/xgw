# План доработки XGW

R-33 принят на `6b174d9e79da64843f3180914551fecb3d33e959`. Проверены восстановление Standalone, перезапуск Unix-сокета, реальные права файлов, Linux-архив и системная изоляция Xray. Следующий шаг A2/A10 — сопоставить пакет загруженного ядра Ubuntu и статус Canonical по CVE-2026-98432. [Отчёт R-33](https://github.com/1521572-lang/xgw/blob/9ac210ca4315688ce4896346fb7be73ab209c138/docs/reports/2026-12-05T204800Z_r33-standalone-contracts.md) · [ТЗ A2/A10](../handoff/A2-A10-KERNEL-PROVENANCE-THINKCENTRE-2026-12-05.md)

[Полная дорожная карта](https://github.com/1521572-lang/xgw/blob/codex/r33-standalone-contracts-20261205/docs/plans/ROADMAP.md#точка-продолжения--аудит-5-декабря-2026-года) · [Реестр](https://github.com/1521572-lang/xgw/blob/codex/r33-standalone-contracts-20261205/docs/plans/STATUS-INDEX.md#аудит-5-декабря-2026-года) · [Очередь ThinkCentre](../handoff/NEXT_STEP.md)

## Продолжение после приёмки 5 декабря

ThinkCentre подтвердил допуск внутри команды сбора Selective на кандидате `50d9f91b24d4c885d418bfcb6f837adc57b8826d`. В живом окне правило присутствовало во всех 44 снимках, очередь была непрерывной и обработала 1 205 пакетов при нулевом фоне. Обе клиентские серии остались неполными из-за TLS-таймаутов. Сравнение задержки, наблюдение восстановления маршрута и сравнение профилей остаются открытыми. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/e7c56a11940c1ab7b602a2d6dedf5752479775f2/docs/reports/2026-12-05T190200Z_p1-nfqueue-selective-collect-admission.md)
