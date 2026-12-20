# ThinkCentre · P1 · Повторная репетиция выпуска Linux на принятом тулчейне

Flash, в [первой репетиции](../reports/2026-12-20T1432Z_p1-linux-release-rehearsal.md) обе сборки на GitHub совпали, а архив `d4beccf5…` отличался от принятого `ae5c6b30…` только `nfqws2` и `bundle.json`. Runner использовал GCC `~24.04.1` и libc6 `8.12`. Новый workflow запрашивает версии принятой сборки из подписанных репозиториев Ubuntu, сверяет фактический `/usr/bin/cc` и версии пакетов до сборки. Цель R2 — воспроизвести принятый архив и подтвердить его происхождение на новом тестовом ref.

| Поле | Закреплённое значение |
| --- | --- |
| ID | p1-linux-release-toolchain-2026-12-20 |
| Отчёт первой репетиции | a55b025eedc50cb5c432958614f19749b66929f8 |
| Исходное ТЗ | 5851aafa451aaf27d08e15afd2fec2516dc158fe |
| Кандидат R2 | 30bff0adb238e87b833bdc267fc7cb5741235d5e |
| Родитель и предок бандла | 01eedbbf28056f2e6c3bdc7e493a6dd7680e3f6f |
| Ref внутри бандла | refs/heads/codex/linux-release-toolchain-20261220 |
| Бандл | docs/handoff/artifacts/xgw-p1-linux-release-toolchain.bundle |
| SHA-256 бандла | 0defae98e6baf80f648c8755a0365b7f0d15135b2af69a7940e050fa253974ea |
| SHA-256 candidate.tar | e664a2eafec9d50f5c882b43b022ee7794de881835997f8252117470da2b76a8 |
| Тестовый ref R2 | refs/heads/test/xgw-release-provenance-r2-20261220 |
| main и integration/proton-ui-20261211 | 2ecf02f594cc5dfc3e2a24b377324ab8badc6869 |
| Принятый коммит архива | b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1 |
| SHA-256 принятого архива | ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236, 2 210 773 байта |
| Пакет gcc-13 и версия cc | 13.3.0-6ubuntu2~24.04.2 |
| libc6, libc6-dev и libc-bin | 2.39-0ubuntu8.13 |

## A. Закрепление и запуск

Повторите раздел A [первого ТЗ](https://github.com/1521572-lang/xgw/blob/5851aafa451aaf27d08e15afd2fec2516dc158fe/docs/handoff/P1-LINUX-RELEASE-REHEARSAL-THINKCENTRE-2026-12-20.md) с новыми `TASK_SHA`, `code`, `parent`, `ref`, `test_ref`, `card`, `artifact` и хешами из этой карточки. В проверке предков используйте оба отчёта, первый прединтеграционный R2 `76861ca9fc518835eb75722021301736e230f6f5` и первую репетицию `a55b025eedc50cb5c432958614f19749b66929f8`, а также исходное ТЗ и коммит слияния в плане. Изменён только `.github/workflows/linux-release-provenance.yml`. Ожидается TREE 710/710 без added/removed/changed. Для `main` ожидается 0/5 по истории, для принятого архива — 0/24. При сдвиге голов отметьте TARGET_HEADS=CHANGED и приведите фактические SHA.

По разделу B первого ТЗ опубликуйте проверенный SHA в новом тестовом ref и найдите единственный запуск `XGW Linux release provenance` с `event=push` и точным SHA. Официальный тег и GitHub Release находятся вне этой репетиции.

## B. Пакеты и архив

В логах шага Install native build dependencies сохраните краткий вывод `apt-cache policy gcc-13 libc6 libc6-dev libc-bin` и код установки. Если точная версия отсутствует в источниках runner, отметьте `TOOLCHAIN=BLOCKED_PACKAGE`, укажите пакет, версию и доступные кандидаты. Если версия доступна, а решатель APT отклонил установку, сохраните первую конфликтующую зависимость и отметьте `TOOLCHAIN=BLOCKED_DEPENDENCIES`. В этом запуске оставьте источники APT штатными. При сбое в отдельном шаге проверки установленного тулчейна отметьте фактическую версию пакета и `cc`. [Версии пакетов в Ubuntu](https://ubuntu.com/server/docs/tutorial/managing-software/).

При `TOOLCHAIN=PASS` сверяются обе независимые сборки, обе .sha256 и побайтовое сравнение. Для `ACCEPTED_ARCHIVE=MATCH` нужны полный SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` и размер 2 210 773 байта. При `ACCEPTED_ARCHIVE=MISMATCH` запишите хеши, размеры, отличающиеся члены и версии из сборочной сводки. Для сравнения версий возьмите принятую локальную копию архива, если она доступна. Подтвердите результат Unit and Qt на этом SHA, если он завершился.

## C. Аттестация и отчёт

Повторите раздел C первого ТЗ с новым SHA и тестовым ref, включая проверку в офлайн-VM и штатное выключение. Скачайте именно `xgw-linux-attested-<attempt>` из нового run ID. Для отрицательных проверок используйте копию с изменённым байтом, родительский SHA и ref тега `refs/tags/v0.2.0`. Укажите причину и код каждого ожидаемого отказа. Закреплённые версии пакетов сами по себе не подтверждают совпадение архива.

Опубликуйте один `docs/reports/<UTC>_p1-linux-release-toolchain.md` с SHA отчёта первой репетиции, ТЗ, кандидата, родителя и хешами бандла и candidate.tar. Приложите run ID, attempt, фактические версии и отдельные PIN, TARGET_HEADS, TREE, TOOLCHAIN, BUILD, REPRODUCIBLE, CHECKSUM, ACCEPTED_ARCHIVE, ATTEST, ONLINE, OFFLINE, OFFLINE_NETNS, CHANGED_ARCHIVE, WRONG_COMMIT, WRONG_REF, SHUTDOWN и APPLY=SKIPPED. Недоступные после отказа фазы пометьте как пропущенные с причиной. При совпадении архива результат готов к отдельному решению владельца о выпуске.
