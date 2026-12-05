# План доработки XGW

R-33 принят на `6b174d9e79da64843f3180914551fecb3d33e959`. Проверены восстановление Standalone, перезапуск Unix-сокета, реальные права файлов, Linux-архив и системная изоляция Xray. По A2/A10 подтверждён статус `FIXED` для CVE-2026-98432 у загруженного ядра Ubuntu `7.0.0-44-generic`. [Отчёт R-33](https://github.com/1521572-lang/xgw/blob/9ac210ca4315688ce4896346fb7be73ab209c138/docs/reports/2026-12-05T204800Z_r33-standalone-contracts.md) · [Отчёт A2/A10](https://github.com/1521572-lang/xgw/blob/9fabc3fb85c6c0e105459698827fffe9e76c7472/docs/reports/2026-12-05T210600Z_a2-a10-kernel-provenance.md)

Базовый Xray-core 26.11.9 для Linux принят на amd64. Контракты, откат, штатная загрузка и API временного процесса прошли. Архив arm64 проверен по SHA-256. Исполнение arm64 остаётся открытым. [Отчёт A2 Linux](https://github.com/1521572-lang/xgw/blob/92b47b9a29e9cce987498bb7285f03af391fffa3/docs/reports/2026-12-05T212800Z_a2-xray-linux-26-11-9.md)

DeepSeek Harness проверяет Android-кандидат `eaf3ba658036213b61b8e0f0b1b290e75eb46bc3`. Локально собран debug APK, проверены два ABI, совпадение содержимого с архивами поставщика после обработки NDK, отказ при изменении архива по прежнему пути и успешная сборка после возврата байтов. В целевой проход входят совместимость release APK и одноразовые подписи. Для автозапуска нужна регистрация рецептуры на ThinkCentre. [ТЗ A2 Android](../handoff/A2-XRAY-ANDROID-26-11-9-THINKCENTRE-2026-12-06.md)

[Полная дорожная карта](https://github.com/1521572-lang/xgw/blob/codex/r33-standalone-contracts-20261205/docs/plans/ROADMAP.md#точка-продолжения--аудит-5-декабря-2026-года) · [Реестр](https://github.com/1521572-lang/xgw/blob/codex/r33-standalone-contracts-20261205/docs/plans/STATUS-INDEX.md#аудит-5-декабря-2026-года) · [Очередь ThinkCentre](../handoff/NEXT_STEP.md)

## Продолжение после приёмки 5 декабря

ThinkCentre подтвердил допуск внутри команды сбора Selective на кандидате `50d9f91b24d4c885d418bfcb6f837adc57b8826d`. В живом окне правило присутствовало во всех 44 снимках, очередь была непрерывной и обработала 1 205 пакетов при нулевом фоне. Обе клиентские серии остались неполными из-за TLS-таймаутов. Сравнение задержки, наблюдение восстановления маршрута и сравнение профилей остаются открытыми. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/e7c56a11940c1ab7b602a2d6dedf5752479775f2/docs/reports/2026-12-05T190200Z_p1-nfqueue-selective-collect-admission.md)
