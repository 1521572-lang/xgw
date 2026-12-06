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

S3 принят на `2678f300`. Прошли 189 проверок регрессии, три DNS-контракта S1 и оба теста конфигураций на Xray 26.11.9. [Итоговый отчёт S3](https://github.com/1521572-lang/xgw/blob/56088b23eb804cdc16949aa34c7ced711a9f8420/docs/reports/2026-12-06T0632Z_wave-s3-xray-fixture.md)

S4 принят на `0d0c59d5`. Изолированный стенд зафиксировал зависание через 20 058 мс при глубине 5. Второе поколение доставило контрольную дейтаграмму. Прошли 257 проверок, 32 подтеста и 13 веб-тестов. Четыре проверки прав предпроверки пропущены. Снимки шлюза совпали. [Отчёт S4](https://github.com/1521572-lang/xgw/blob/9829f74eede1f53115e78d5b20d278bfa8f7aa17/docs/reports/2026-12-06T0706Z_wave-s4-worker-stall.md)

Диагностика M1/D4 принята на `472740a0`. Прошли 94 теста и 32 подтеста, фактические флаги WAN совпали с `ethtool -k`. Серии UDP, Tailscale и Hysteria 2 заблокированы до выделенного стенда и инструментов. Решение об автоприменении остаётся открытым. [Отчёт M1](https://github.com/1521572-lang/xgw/blob/07e094be3ef04874aeb829481e57133785a9611e/docs/reports/2026-12-06T0722Z_wave-m1-udp-gro-diag.md)

M2/D5 принят на `823c8c10`. Прошли 177 проверок без пропусков. sing-box 1.14.7 принял пять конфигураций, включая список портов, Gecko и Salamander. [Отчёт M2](https://github.com/1521572-lang/xgw/blob/452809104d8678d68e70ed0f54ddc00a1beff588/docs/reports/2026-12-06T0742Z_wave-m2-hysteria2-import.md)

M3 принят на `6fd45c4f`. ThinkCentre подтвердил профиль FinalMask, параметры XHTTP XMUX и порядок применения через API. Прошли 237 тестов без пропусков. Xray 26.11.9 принял обе конфигурации. Замер CPU ждёт выделенного стенда. [Отчёт M3](https://github.com/1521572-lang/xgw/blob/2ed0321ad61543a77bfd39963801ae6c45681f9d/docs/reports/2026-12-06T0812Z_wave-m3-xray-transport.md)

На 43a3c422 подтверждены настройка и откат буферов QUIC в тестах и чтение ядра. Исходная регрессия вышла за 240 с, при расширенном бюджете прошли 364 теста. Проверка применения в VM и замер CAKE ждут отдельных стендов. [Отчёт M4a](https://github.com/1521572-lang/xgw/blob/504f063db52d26dc47a5b07681a61877a0083d22/docs/reports/2026-12-06T0850Z_wave-m4-quic-buffers.md)

`p1-wave-m4a-regression-budget-2026-12-06-43a3c422`, `43a3c422c5cb00cbb5b26cecdc79d495e9362014` — **PASS.** `PIN`, `CONTRACTS` и `INSTALL` прошли. ThinkCentre выполнил 237 контрактов за 38,7 с и 127 тестов установки за 229,6 с, без таймаутов и пропусков. [Отчёт повтора M4a](https://github.com/1521572-lang/xgw/blob/d87f48cf5acecad61fa00619fe736b65302d57a9/docs/reports/2026-12-06T0950Z_wave-m4a-regression-budget.md)

`p1-wave-m4b-bootstrap-dns-diag-2026-12-06-9182877f`, `9182877f7830f1921770b72228658dffe7fcbc46` — **PASS в изоляции.** Подтверждены отдельные исходы `DNS_BLOCKED`, `WAN_DOWN`, `DNS_WAN_UNKNOWN` и обработка NXDOMAIN. Все 177 тестов прошли без пропусков. [Отчёт диагностики M4b](https://github.com/1521572-lang/xgw/blob/54648dac0a2579559ac58b26e5dcbd6a1f6671ae/docs/reports/2026-12-06T1012Z_wave-m4b-bootstrap-dns-diag.md)

`p1-wave-m4b-tunnel-subscription-cache-2026-12-06-7d344cb6`, `7d344cb62033e710f65e6d73ac67938bd62e3653` — **PASS в изоляции.** Подтверждены проверка TLS по имени, запись пригодного адреса, чтение с диска при тёплом старте и прямой запрос при недоступном DNS. Все 159 тестов прошли без пропусков. [Отчёт по кэшу HTTPS-подписок](https://github.com/1521572-lang/xgw/blob/d1f6c86f850a2cb269cf5bf66b7dd877896e4871/docs/reports/2026-12-06T1024Z_wave-m4b-tunnel-subscription-cache.md)

Восстановление DNS при сборке принято на `29af7b8b`. Прошли 182 теста без пропусков. Подтверждены резервный DoH/DoT через Xray, публичные IP из применённой конфигурации и сохранение карантина при прямом NXDOMAIN. [Отчёт по восстановлению DNS при сборке](https://github.com/1521572-lang/xgw/blob/ec4ea8348102798a7f1a3eee4467b5f0f669c2d3/docs/reports/2026-12-06T1038Z_wave-m4b-vpn-server-dns.md)

На `f3e5f0cb` прошли 292 DNS-контракта. В наборе демона было 22 отказа. Из них 21 воспроизвёлся на `29af7b8b`, один вызван присваиванием `probe_enabled` в новом тесте. Сквозная проверка ожидает VM. [Отчёт первого прогона](https://github.com/1521572-lang/xgw/blob/191b244407fffdc92515dca086840324060ce005/docs/reports/2026-12-06T1106Z_wave-m4b-vpn-server-dns-refresh.md)

Фоновое обновление DNS принято в изоляции на `dff767fb`. Прошли 292 DNS-контракта и 211 тестов демона без пропусков. Шесть целевых проверок watchdog прошли повторно. Сквозной холодный и тёплый старт ждут отдельную VM. [Отчёт M4b R2](https://github.com/1521572-lang/xgw/blob/d73a82888041de8ddb293d2ef42332df82f74cbc/docs/reports/2026-12-06T1130Z_wave-m4b-vpn-server-dns-refresh-r2.md)

R-09 принят в изоляции на `ee9f36e6`. Прошли 241 тест регрессии и четыре проверки watchdog без пропусков. Подтверждены оба порядка завершения записей и одно пробуждение после окна. Нативный прогон не проводился. [Отчёт R-09](https://github.com/1521572-lang/xgw/blob/37e1362113e135f8b825e60502b19d3768852044/docs/reports/2026-12-06T1204Z_r09-network-rule-events.md)

R-13/R-14 приняты на `0556e950`. Прошли 156 тестов регрессии и целевые проверки при `umask` 002 и 077. При бюджете 250 мс измеренный таймаут составил 250–251 мс у кандидата и 401–403 мс у родителя. Подтверждена уборка осиротевших временных файлов. [Отчёт R-13/R-14](https://github.com/1521572-lang/xgw/blob/905402c42b719b5135eb7f6587a3b9c939d974dc/docs/reports/2026-12-06T1234Z_r13-r14-apply-storage.md)

`p2-r27-freepool-catalog-write-2026-12-06-80cd5b6b`, `80cd5b6b5950c427f83c462958e48fb547b58cf3` — **PASS.** Прошли 130 тестов без пропусков. Подтверждены целостность архива, обновление `last_attempt` при 429 и отклонение запоздалой записи. На 2 000 строках объём записи уменьшился на 36,3 % в обеих операциях. Замер пика на родителе завершён с расширенным бюджетом 900 с. [Отчёт R-27](https://github.com/1521572-lang/xgw/blob/5e7356fed649649aa144add68c72e56bf1c2bf58/docs/reports/2026-12-06T1312Z_r27-freepool-catalog-write.md)

Flash проверяет память загрузки ответов по заданию `p2-r28-fetch-response-memory-2026-12-06-b28cfae9` для `b28cfae9df895d45c155deff33b775ef1eb9025f`. Для автоматического запуска нужна регистрация фазы R-28 на ThinkCentre. [ТЗ для Flash](../handoff/R28-FETCH-RESPONSE-MEMORY-THINKCENTRE-2026-12-06.md)

[Полная дорожная карта](https://github.com/1521572-lang/xgw/blob/codex/r27-freepool-catalog-write-20261206/docs/plans/ROADMAP.md#точка-продолжения--аудит-5-декабря-2026-года) · [Реестр](https://github.com/1521572-lang/xgw/blob/codex/r27-freepool-catalog-write-20261206/docs/plans/STATUS-INDEX.md#аудит-5-декабря-2026-года) · [Очередь ThinkCentre](../handoff/NEXT_STEP.md)

## Продолжение после приёмки 5 декабря

ThinkCentre подтвердил допуск внутри команды сбора Selective на кандидате `50d9f91b24d4c885d418bfcb6f837adc57b8826d`. В живом окне правило присутствовало во всех 44 снимках, очередь была непрерывной и обработала 1 205 пакетов при нулевом фоне. Обе клиентские серии остались неполными из-за TLS-таймаутов. Сравнение задержки, наблюдение восстановления маршрута и сравнение профилей остаются открытыми. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/e7c56a11940c1ab7b602a2d6dedf5752479775f2/docs/reports/2026-12-05T190200Z_p1-nfqueue-selective-collect-admission.md)
