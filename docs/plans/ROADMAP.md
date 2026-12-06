# План доработки XGW

R-33 принят на `6b174d9e79da64843f3180914551fecb3d33e959`. Проверены восстановление Standalone, перезапуск Unix-сокета, реальные права файлов, Linux-архив и системная изоляция Xray. По A2/A10 подтверждён статус `FIXED` для CVE-2026-98432 у загруженного ядра Ubuntu `7.0.0-44-generic`. [Отчёт R-33](https://github.com/1521572-lang/xgw/blob/9ac210ca4315688ce4896346fb7be73ab209c138/docs/reports/2026-12-05T204800Z_r33-standalone-contracts.md) · [Отчёт A2/A10](https://github.com/1521572-lang/xgw/blob/9fabc3fb85c6c0e105459698827fffe9e76c7472/docs/reports/2026-12-05T210600Z_a2-a10-kernel-provenance.md)

Базовый Xray-core 26.11.9 для Linux принят на amd64. Контракты, откат, штатная загрузка и API временного процесса прошли. Архив arm64 проверен по SHA-256. Исполнение arm64 остаётся открытым. [Отчёт A2 Linux](https://github.com/1521572-lang/xgw/blob/92b47b9a29e9cce987498bb7285f03af391fffa3/docs/reports/2026-12-05T212800Z_a2-xray-linux-26-11-9.md)

Xray-core 26.11.9 в Android принят по двум ABI debug, сборке arm64 release и совместимости APK 8→9 с одноразовой подписью. Подмена архива по прежнему пути и чужой сертификат отклонены. [Отчёт A2 Android](https://github.com/1521572-lang/xgw/blob/d6ad76aaf785bd7304dbf0b7afaf3f524a6e5bb0/docs/reports/2026-12-05T220500Z_a2-xray-android-26-11-9.md)

sing-box 1.14.7 принят на amd64. Подтверждены обе аттестации для двух архитектур, смена поколения временного моста и откат. Запуск на arm64 остаётся открытым. [Отчёт sing-box](https://github.com/1521572-lang/xgw/blob/a1276e909bd100dc8cc1db0dc2ff74f4e399aff7/docs/reports/2026-12-05T223800Z_a2-singbox-1-14-7.md)

Встроенный комплект zapret2 1.0.8 принят по совпадению 68 исходников с тегом, воспроизводимости двух сборок и совместимости явно заданных путей 1.0.7. Нативная приёмка прошла на amd64. [Отчёт zapret2](https://github.com/1521572-lang/xgw/blob/144d7ce48d05c0351e703a3700ae965a3b824c1a/docs/reports/2026-12-05T230700Z_a2-zapret2-1-0-8.md)

R‑08 принят на a319f30b. На ThinkCentre прошли все 26 контрактов читателя статуса. [Отчёт R‑08](../reports/2026-12-05T232500Z_r08-panel-status-recovery.md)

R‑17/R‑18 приняты на 56ac9dce по 252 непривилегированным контрактам. Стенд LAN/WAN остался открытым. [Отчёт R‑17/R‑18](../reports/2026-12-05T235400Z_r17-r18-http-access.md)

R‑16 принят на f4996ffb. Повтор с Xray дал 168 успешных проверок без пропусков. [Отчёт R‑16](../reports/2026-12-06T002000Z_r16-appapi-admission.md)

Загрузочный этап R‑05 принят на 239f1438. Восстановление Xray и sing-box прошло в четырёх изолированных случаях. [Отчёт загрузочного этапа](../reports/2026-12-06T004800Z_r05-boot-recovery.md)

R‑10/R‑11 приняты на e2b1f93d. Шесть сценариев воспроизвели дефекты родителя и прошли на кандидате. В смежном прогоне прошли 336 проверок. Внешний DNS не измерялся. [Отчёт R-10/R-11](https://github.com/1521572-lang/xgw/blob/003a3febe37c98de9630b30eb4ec890ed93768e0/docs/reports/2026-12-06T022500Z_r10-r11-watchdog-dns.md)

R-12 принят на `7575f4259d4f722af06ba1ec64ec21830482f03f`. ThinkCentre подтвердил восстановление шести записей с расходом 24 576 байт и квотой 49 152 байта после блокировки SQLite. Повтор не создал дублей. Все 284 контракта прошли. [Отчёт R-12](https://github.com/1521572-lang/xgw/blob/36210e69ebef7b11fc229c3e93639a8ba9250278/docs/reports/2026-12-06T025200Z_r12-scan-ledger-replay.md)

Восстановление пути сокета R-08 принято на `62036bec9a551de3fde268e1abe6265bf30e3cfe`. Все 28 тестов прошли на Ubuntu 24.04.5 LTS. При исчезновении пути у открытого сокета статус восстановился через новый сокет. Посторонний файл по прежнему пути сохранён. Все 26 проверок регрессии прошли, пропусков и блокировок нет. [Отчёт R-08](https://github.com/1521572-lang/xgw/blob/ee719209302a5b9f29636d418723dad8d08a1141/docs/reports/2026-12-06T031200Z_r08-panel-status-path.md)

Автономная аттестация R-02 принята на `ec814adc210d1522c7525e34cd01eddbe77842a6`. Аттестация исходного Linux-архива подтверждена в отдельном сетевом пространстве с одним loopback и без маршрутов по умолчанию. Изменённый архив отклонён по дайджесту. Непривилегированный USERNS заблокирован, резервный способ создал изоляцию и запустил проверку от тестового UID. [Отчёт R-02](https://github.com/1521572-lang/xgw/blob/57a0fb07d4ca768de4b0e244db894632c61f72f7/docs/reports/2026-12-06T033000Z_r02-release-offline-netns.md)

Системная фаза R-17/R-18 на `62036bec9a551de3fde268e1abe6265bf30e3cfe` остаётся открытой. Три HTTP-контракта прошли. LAN_WAN_STAND=BLOCKED из-за отсутствия отдельной VM. CLEANUP=NOT_RUN, стенд не создавался. [Отчёт LAN/WAN](https://github.com/1521572-lang/xgw/blob/f2d1bc5f4d526d38696db66f5502e46f9419ba74/docs/reports/2026-12-06T034500Z_r17-r18-lan-wan.md)

Привязка HTTP-слушателей R-17/R-18 принята на `62036bec9a551de3fde268e1abe6265bf30e3cfe`. В отдельном сетевом пространстве ThinkCentre страница статуса приняла штатный вход на заданном адресе, а панель отвечала только на loopback. NETNS, STATUS_BIND и PANEL_BIND прошли. Системная установка и LAN/WAN остались NOT_RUN. [Отчёт R-17/R-18](https://github.com/1521572-lang/xgw/blob/8eb825199a52afd9e1ca182b801c3e25d10241ed/docs/reports/2026-12-06T040700Z_r17-r18-private-binding.md)

S2 принят на `07fe2c46d3eff29f3665d6b38917d534c3a26127`. ThinkCentre прошёл 103 теста без пропусков. Xray 26.11.9 принял конфиг, выбрал маршрут по SNI и доставил неизменённый ClientHello по исходному IP. [Отчёт S2](https://github.com/1521572-lang/xgw/blob/6bf32946a9009a8666817ce3ce552a13adc82e16/docs/reports/2026-12-06T0452Z_wave-s2-xray-sniffing.md)

S1 принят на 3d0bb09d. Все 175 проверок и валидация шести конфигов прошли с Xray 26.11.9. Локальный прогон подтвердил правила разрешения и отказ без пересылки неадресных запросов. [Отчёт S1](../reports/2026-12-06T0526Z_wave-s1-xray-dns.md)

На S3 прошли проверки импорта. На `6835c39a` прошли три DNS-контракта S1 и все 189 проверок регрессии. Xray 26.11.9 принял конфиги с FinalMask и ключом ML‑DSA‑65. Тест дробления упал на mKCP без TLS из фикстуры. Проверка конфигураций и регрессии повторяется на `2678f300`. [Отчёт](https://github.com/1521572-lang/xgw/blob/9e1804fabe0381b62cd606da3a0bd0a0f9866f7f/docs/reports/2026-12-06T0612Z_wave-s1-s3-dns-contracts.md) · [ТЗ](https://github.com/1521572-lang/xgw/blob/96da05b4ce88e68a560e614c1e570cd5e1ea4686/docs/handoff/S3-XRAY-FIXTURE-THINKCENTRE-2026-12-06.md)

[Полная дорожная карта](https://github.com/1521572-lang/xgw/blob/codex/wave-s3-xray-fixture-20261206/docs/plans/ROADMAP.md#точка-продолжения--аудит-5-декабря-2026-года) · [Реестр](https://github.com/1521572-lang/xgw/blob/codex/wave-s3-xray-fixture-20261206/docs/plans/STATUS-INDEX.md#аудит-5-декабря-2026-года) · [Очередь ThinkCentre](../handoff/NEXT_STEP.md)

## Продолжение после приёмки 5 декабря

ThinkCentre подтвердил допуск внутри команды сбора Selective на кандидате `50d9f91b24d4c885d418bfcb6f837adc57b8826d`. В живом окне правило присутствовало во всех 44 снимках, очередь была непрерывной и обработала 1 205 пакетов при нулевом фоне. Обе клиентские серии остались неполными из-за TLS-таймаутов. Сравнение задержки, наблюдение восстановления маршрута и сравнение профилей остаются открытыми. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/e7c56a11940c1ab7b602a2d6dedf5752479775f2/docs/reports/2026-12-05T190200Z_p1-nfqueue-selective-collect-admission.md)
