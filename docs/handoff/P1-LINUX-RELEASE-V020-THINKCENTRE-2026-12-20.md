# ThinkCentre · P1 · Подтверждение Linux-архива на теге v0.2.0

Владелец подтвердил выпуск Linux v0.2.0. Ветки main и integration/proton-ui-20261211 продвинуты до принятого кандидата, тег уже указывает на этот коммит. Flash проверяет архив и аттестацию именно из сборки по тегу. После подтверждения разработчик публикует на GitHub проверенный комплект из трёх файлов.

| Поле | Закреплённое значение |
| --- | --- |
| ID | p1-linux-release-v020-2026-12-20 |
| Отчёт принятой репетиции | 25acd208aca76c4ed104f6b8615819c2d55ac18d |
| ТЗ принятой репетиции | ddbaab41b7b9e27037674cc56fb0b0cf5da531c8 |
| Ревизия выпуска | 30bff0adb238e87b833bdc267fc7cb5741235d5e |
| Родитель | 01eedbbf28056f2e6c3bdc7e493a6dd7680e3f6f |
| Объект аннотированного тега | e64e624ea3849d95f0a88064b151187efbef316f |
| Ref выпуска | refs/tags/v0.2.0 |
| GitHub Actions | run 50652833730, attempt 1 |
| Workflow | .github/workflows/linux-release-provenance.yml |
| Бандл исходников | docs/handoff/artifacts/xgw-p1-linux-release-toolchain.bundle, SHA-256 0defae98e6baf80f648c8755a0365b7f0d15135b2af69a7940e050fa253974ea |
| SHA-256 candidate.tar | e664a2eafec9d50f5c882b43b022ee7794de881835997f8252117470da2b76a8 |
| SHA-256 Linux-архива | ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236, 2 210 773 байта |

## Сверка публикации тега

Скачайте карточку из коммита публикации ТЗ и сверьте родителя и принятый отчёт. Возьмите бандл из коммита принятой репетиции `ddbaab41b7b9e27037674cc56fb0b0cf5da531c8`. Сверьте его SHA-256 и предка по принятому ТЗ. Проверьте `git ls-remote --heads --tags origin refs/heads/main refs/heads/integration/proton-ui-20261211 refs/tags/v0.2.0 'refs/tags/v0.2.0^{}'`. Ожидается объект тега из таблицы, а разрешённый коммит тега и обе ветки указывают на `30bff0ad`. Для `candidate.tar` используйте `git -c tar.umask=0002 archive --format=tar`.

Проверьте метаданные [запуска 50652833730](https://github.com/1521572-lang/xgw/actions/runs/50652833730) через GitHub CLI. Ожидаются `attempt=1`, `event=push`, `head_branch=v0.2.0`, `head_sha=30bff0adb238e87b833bdc267fc7cb5741235d5e` и путь workflow из таблицы. Запишите итог `build` и `attest`. Если инфраструктура остановила запуск, укажите первую причину и фактическую попытку.

## Архив и аттестация

Скачайте `xgw-linux-attested-1` из запуска по тегу. В комплекте ожидаются `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, файл `.sha256` этого архива и `xgw-release-provenance.jsonl`. Сверьте точный список, контрольную сумму, размер, закреплённый SHA-256 архива и SHA-256 двух сопроводительных файлов. В журнале build подтвердите версии GCC `~24.04.2`, glibc `8.13` и две побайтно одинаковые сборки. Артефакты тестовой ветки используйте только для сравнения.

Вызовите доверенный `packaging/verify_release.py` из проверенного коммита с архивом, `--commit 30bff0adb238e87b833bdc267fc7cb5741235d5e` и `--ref refs/tags/v0.2.0`. Повторите проверку с `--bundle xgw-release-provenance.jsonl --trusted-root trusted_root.jsonl` в отдельной Ubuntu 24.04 VM без сети. Корни получите независимо от артефакта через `gh attestation trusted-root`. Подтвердите отказ с ref тестовой репетиции `refs/heads/test/xgw-release-provenance-r2-20261220` вместо тега и с изменённой копией архива. Повторите финальную проверку оригинала. Проверьте штатное выключение гостя и целостность оверлея.

## Отчёт

Опубликуйте `docs/reports/<UTC>_p1-linux-release-v020.md` с SHA отчёта репетиции, ТЗ, тега, кандидата, бандла и candidate.tar, а также с run ID, attempt и полными SHA-256 трёх файлов. Укажите PIN, TARGET_HEADS, TAG_REF, TOOLCHAIN, BUILD, REPRODUCIBLE, CHECKSUM, ACCEPTED_ARCHIVE, ATTEST, ONLINE, OFFLINE, WRONG_REF, CHANGED_ARCHIVE, FINAL_POSITIVE, SHUTDOWN и APPLY=SKIPPED. Для первой незавершённой фазы запишите точное расхождение или зависимость. Публикацию релиза выполнит разработчик по принятому отчёту.
