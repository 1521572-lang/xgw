# План доработки XGW

R-33 принят на `6b174d9e79da64843f3180914551fecb3d33e959`. Проверены восстановление Standalone, перезапуск Unix-сокета, реальные права файлов, Linux-архив и системная изоляция Xray. По A2/A10 подтверждён статус `FIXED` для CVE-2026-98432 у загруженного ядра Ubuntu `7.0.0-44-generic`. [Отчёт R-33](https://github.com/1521572-lang/xgw/blob/9ac210ca4315688ce4896346fb7be73ab209c138/docs/reports/2026-12-05T204800Z_r33-standalone-contracts.md) · [Отчёт A2/A10](https://github.com/1521572-lang/xgw/blob/9fabc3fb85c6c0e105459698827fffe9e76c7472/docs/reports/2026-12-05T210600Z_a2-a10-kernel-provenance.md)

Базовый Xray-core 26.11.9 для Linux принят на amd64. Контракты, откат, штатная загрузка и API временного процесса прошли. Архив arm64 проверен по SHA-256. Исполнение arm64 остаётся открытым. [Отчёт A2 Linux](https://github.com/1521572-lang/xgw/blob/92b47b9a29e9cce987498bb7285f03af391fffa3/docs/reports/2026-12-05T212800Z_a2-xray-linux-26-11-9.md)

Xray-core 26.11.9 в Android принят по двум ABI debug, сборке arm64 release и совместимости APK 8→9 с одноразовой подписью. Подмена архива по прежнему пути и чужой сертификат отклонены. [Отчёт A2 Android](https://github.com/1521572-lang/xgw/blob/d6ad76aaf785bd7304dbf0b7afaf3f524a6e5bb0/docs/reports/2026-12-05T220500Z_a2-xray-android-26-11-9.md)

DeepSeek Harness проверяет кандидат sing-box `254e2d341b22cb37bedab834385f84a556c1d660`. Локально в WSL прошли 175 проверок, включая реальный loopback на официальных Xray и sing-box. Подпись релиза и SLSA provenance подтверждены для amd64 и arm64. ThinkCentre проверяет смену поколения и откат в одном изолированном проходе. Для автозапуска нужна регистрация рецептуры. [ТЗ A2 sing-box](../handoff/A2-SINGBOX-1-14-7-THINKCENTRE-2026-12-06.md)

[Полная дорожная карта](https://github.com/1521572-lang/xgw/blob/codex/r33-standalone-contracts-20261205/docs/plans/ROADMAP.md#точка-продолжения--аудит-5-декабря-2026-года) · [Реестр](https://github.com/1521572-lang/xgw/blob/codex/r33-standalone-contracts-20261205/docs/plans/STATUS-INDEX.md#аудит-5-декабря-2026-года) · [Очередь ThinkCentre](../handoff/NEXT_STEP.md)

## Продолжение после приёмки 5 декабря

ThinkCentre подтвердил допуск внутри команды сбора Selective на кандидате `50d9f91b24d4c885d418bfcb6f837adc57b8826d`. В живом окне правило присутствовало во всех 44 снимках, очередь была непрерывной и обработала 1 205 пакетов при нулевом фоне. Обе клиентские серии остались неполными из-за TLS-таймаутов. Сравнение задержки, наблюдение восстановления маршрута и сравнение профилей остаются открытыми. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/e7c56a11940c1ab7b602a2d6dedf5752479775f2/docs/reports/2026-12-05T190200Z_p1-nfqueue-selective-collect-admission.md)
