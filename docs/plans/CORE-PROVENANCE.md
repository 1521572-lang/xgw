# Происхождение бинарных архивов Linux

На 12 декабря в Linux закреплены [Xray 26.11.9](../../src/xgw/xraycore/binary.py) и [sing-box 1.14.7](../../src/xgw/sbcore/binary.py) для amd64 и arm64. Сохранены хеши Xray 26.10.21 и sing-box 1.14.3. Для других выпусков sing-box загрузчик использует digest API. Xray также сверяется с .dgst и полем digest API при наличии. [Базовая проверка загрузки](https://github.com/1521572-lang/xgw/blob/6b296b55af60b5fa9d830088b2a8f1ecd93bf9fd/docs/reports/2026-11-29T124314Z_p1-core-release-integrity.md)

Для 1.14.7 [обе аттестации подтверждены](https://github.com/1521572-lang/xgw/blob/a1276e909bd100dc8cc1db0dc2ff74f4e399aff7/docs/reports/2026-12-05T223800Z_a2-singbox-1-14-7.md). На [`c1a5d8a9`](https://github.com/1521572-lang/xgw/commit/c1a5d8a91e631506d6477aadda64f721ab1e1646) в `--reviewed` добавлена 1.14.9. Обе аттестации приняты для всех восьми архивов. [Отчёт ThinkCentre `9cde32f3`](https://github.com/1521572-lang/xgw/blob/9cde32f3980b75b3f9ec69232f3d65d6cfa72760/docs/reports/2026-12-16T2035Z_p1-singbox-reviewed-handoff.md). [ТЗ ThinkCentre `ab03a0c1`](https://github.com/1521572-lang/xgw/blob/ab03a0c1f0346aa6b27f6a182d75133df7d20efc/docs/handoff/P1-SINGBOX-REVIEWED-HANDOFF-THINKCENTRE-2026-12-16.md). Кандидат 1.14.9 прошёл сверку SHA-256 и двух аттестаций для amd64 и arm64 при явном вызове. Хеши Linux-архивов добавлены в загрузчик, базовая версия 1.14.7. [Отчёт происхождения](https://github.com/1521572-lang/xgw/blob/2657879572b02d06736c87308255523638468cf8/docs/reports/2026-12-12T1630Z_a2-singbox-1-14-9-provenance.md) [ТЗ проверки происхождения](https://github.com/1521572-lang/xgw/blob/d5ab78ea03482b183199675e50a8478a646e899b/docs/handoff/A2-SINGBOX-1-14-9-PROVENANCE-THINKCENTRE-2026-12-12.md) Для [zapret2 1.0.8](https://github.com/1521572-lang/xgw/blob/144d7ce48d05c0351e703a3700ae965a3b824c1a/docs/reports/2026-12-05T230700Z_a2-zapret2-1-0-8.md) проверены 68 исходников и две сборки.

## Историческая выборка от 29 ноября

| Издатель и проверенная выборка | Доступные свидетельства | Проверка в XGW |
|---|---|---|
| XTLS, Xray 26.10.21 и 26.11.9, Linux amd64 и arm64 | .dgst и digest. Запрос attestations для архивов amd64 от 29 ноября 2026 года вернул HTTP 404. Метаданные обоих выпусков указывают immutable=false. | Сверка SHA-256 и тега, пины для обеих версий и архитектур. [26.10.21](https://github.com/XTLS/Xray-core/releases/tag/v26.10.21) · [26.11.9](https://github.com/XTLS/Xray-core/releases/tag/v26.11.9) |
| SagerNet, sing-box 1.14.3 и 1.14.5 | На неизменяемых выпусках обнаружены аттестация выпуска и SLSA provenance. На ThinkCentre обе проверки прошли для всех четырёх архивов amd64 и arm64, изменённая копия отклонена. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/31495bc4ca43b1328e56dff4234f8d072bfbaca1/docs/reports/2026-11-29T134413Z_p1-singbox-attestation.md) | Сверка SHA-256 и тега в установщике. Отдельная проверка обеих аттестаций перед приёмкой релиза. [1.14.3](https://github.com/SagerNet/sing-box/releases/tag/v1.14.3) · [1.14.5](https://github.com/SagerNet/sing-box/releases/tag/v1.14.5) |
| bol-van, zapret2 1.0.7 | Опубликован sha256sum.txt. Запрос свидетельств для zapret2-v1.0.7.tar.gz вернул HTTP 404. | XGW сверяет SHA-256 каждого включённого исходника и собирает собственный ELF. Приёмка дополнительно сравнивает байты с закреплёнными Git-объектами. [Выпуск upstream](https://github.com/bol-van/zapret2/releases/tag/v1.0.7) · [Манифест закреплённых исходников](../../third_party/zapret2/UPSTREAM.json) |

HTTP 404 фиксирует наблюдение по указанному файлу. GitHub публикует отдельные свидетельства для конкретных артефактов. Для Xray и zapret2 происхождение подлинной подписью при этой сверке не подтверждено. [API аттестаций GitHub](https://docs.github.com/en/rest/orgs/attestations)

## Проверка sing-box перед приёмкой

Из корня исходного дерева выполнить команду с архивом, скачанным в приватный каталог с оригинальным именем. Нужен доверенный GitHub CLI с командами release verify-asset и attestation verify. Использовать учётную запись с доступом на чтение в GitHub CLI. На ThinkCentre приёмка прошла с gh 2.106.0 из приватного каталога. Системный gh 2.45.0 не содержал attestation verify.

~~~bash
python3 -I -B docs/helpers/verify_singbox_attestation.py 1.14.7 /path/to/sing-box-1.14.7-linux-amd64.tar.gz
~~~

Первая фаза связывает байты с неизменяемым выпуском SagerNet и запрошенным тегом. Вторая фаза проверяет SLSA-предикат, издателя, сборку GitHub Actions, ветку stable и закреплённый исходный коммит. Для приёмки нужны код 0 и обе отметки PASS. Если издатель меняет workflow, ветку или подход к подписи, сначала сверить новую политику и данные выпуска. При отказе одной из проверок выпуск остаётся без подтверждённой аттестации. [Помощник](../helpers/verify_singbox_attestation.py) · [Проверка тега и архива](https://cli.github.com/manual/gh_release_verify-asset) · [Проверка сборки](https://cli.github.com/manual/gh_attestation_verify)

Для приёмки всех закреплённых версий выполнить из исходного дерева:

~~~bash
python3 -I -B docs/helpers/verify_singbox_attestation.py --reviewed
~~~

Команда скачивает официальные архивы amd64 и arm64 во временный каталог. Для каждого архива требуется подпись выпуска и SLSA provenance. При ошибке команда проверяет остальные архивы и завершает весь проход с ненулевым кодом. Для отдельного прогона добавить `--arch amd64` или `--arch arm64`. Скачивание ограничено 180 секундами на попытку. При временной ошибке curl делает один повтор. Workflow на Ubuntu 24.04 проверяет архитектуры в отдельных заданиях при изменении политики, загрузчика или тестов, а также при ручном запуске. На ThinkCentre обе подписи четырёх архивов и отказы изменённому архиву и неверному исходному SHA подтверждены. Первый запуск на GitHub-hosted runner ожидает приёмки. [Workflow](../../.github/workflows/singbox-provenance.yml) · [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/84663ba5e034005fbce05dc81d5a2458ac2e6dcd/docs/reports/2026-11-29T203844Z_p1-singbox-provenance-ci.md)

Проверка работает на этапе приёмки. Установка и обновление рабочего шлюза используют действующую политику SHA-256. Обязательная проверка подписей на шлюзе зависит от поставки верификатора и решения о работе при недоступном GitHub.

ThinkCentre подтвердил сверку всех 68 включённых файлов zapret2 и проверку официальных архивов Xray 26.11.9 для amd64 и arm64. Изменение файла вместе с локальным хешем отклонено. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/431a9a536ec6eff888e54ec4717c318749e0c0b4/docs/reports/2026-11-29T211414Z_p1-upstream-pins.md)

## Сверка исходников zapret2

Скачать тег v1.0.8 в отдельный bare-репозиторий. Команда проверяет, что тег указывает на закреплённый коммит, время коммита совпадает с манифестом, а хеши и байты каждого включённого файла совпадают с его Git-объектом. При проверке в рабочем дереве нужны только данные Git и Python. [Workflow](../../.github/workflows/zapret2-source.yml)

~~~bash
python3 -I -B packaging/build_release.py --check-upstream /path/to/zapret2.git
~~~

Проверенный тег указывает прямо на объект коммита. Сверка подтверждает совпадение с закреплённой ревизией. Подпись релизного архива остаётся отдельным критерием. [Выпуск издателя](https://github.com/bol-van/zapret2/releases/tag/v1.0.8)
