# Происхождение бинарных архивов Linux

Установщик XGW сверяет тег и SHA-256 архивов ядер. Для базовых Xray 26.10.21 и sing-box 1.14.3 в коде закреплены хеши Linux amd64 и arm64. Для новых выпусков Xray используется .dgst и поле digest API при наличии. Для новых выпусков sing-box используется digest API. [Отчёт о загрузке на ThinkCentre](https://github.com/1521572-lang/xgw/blob/6b296b55af60b5fa9d830088b2a8f1ecd93bf9fd/docs/reports/2026-11-29T124314Z_p1-core-release-integrity.md)

| Издатель и проверенная выборка | Доступные свидетельства | Проверка в XGW |
|---|---|---|
| XTLS, Xray 26.10.21 и 26.11.9, Linux amd64 | .dgst и digest. Запрос attestations для этих архивов от 29 ноября 2026 года вернул HTTP 404. | Сверка SHA-256 и тега. [26.10.21](https://github.com/XTLS/Xray-core/releases/tag/v26.10.21) · [26.11.9](https://github.com/XTLS/Xray-core/releases/tag/v26.11.9) |
| SagerNet, sing-box 1.14.3 и 1.14.5 | На неизменяемых выпусках обнаружены аттестация выпуска и SLSA provenance. На ThinkCentre обе проверки прошли для всех четырёх архивов amd64 и arm64, изменённая копия отклонена. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/31495bc4ca43b1328e56dff4234f8d072bfbaca1/docs/reports/2026-11-29T134413Z_p1-singbox-attestation.md) | Сверка SHA-256 и тега в установщике. Отдельная проверка обеих аттестаций перед приёмкой релиза. [1.14.3](https://github.com/SagerNet/sing-box/releases/tag/v1.14.3) · [1.14.5](https://github.com/SagerNet/sing-box/releases/tag/v1.14.5) |
| bol-van, zapret2 1.0.7 | Опубликован sha256sum.txt. Запрос свидетельств для zapret2-v1.0.7.tar.gz вернул HTTP 404. | XGW сверяет SHA-256 каждого закреплённого исходника и собирает собственный ELF. [Выпуск upstream](https://github.com/bol-van/zapret2/releases/tag/v1.0.7) · [Манифест закреплённых исходников](../../third_party/zapret2/UPSTREAM.json) |

HTTP 404 фиксирует наблюдение по указанному файлу. GitHub публикует отдельные свидетельства для конкретных артефактов. Для Xray и zapret2 происхождение подлинной подписью при этой сверке не подтверждено. [API аттестаций GitHub](https://docs.github.com/en/rest/orgs/attestations)

## Проверка sing-box перед приёмкой

Из корня исходного дерева выполнить команду с архивом, скачанным в приватный каталог с оригинальным именем. Нужен доверенный GitHub CLI с командами release verify-asset и attestation verify. Использовать учётную запись с доступом на чтение в GitHub CLI. На ThinkCentre приёмка прошла с gh 2.106.0 из приватного каталога. Системный gh 2.45.0 не содержал attestation verify.

~~~bash
python3 -I -B docs/helpers/verify_singbox_attestation.py 1.14.5 /path/to/sing-box-1.14.5-linux-amd64.tar.gz
~~~

Первая фаза связывает байты с неизменяемым выпуском SagerNet и запрошенным тегом. Вторая фаза проверяет SLSA-предикат, издателя, сборку GitHub Actions, ветку stable и закреплённый исходный коммит. Для приёмки нужны код 0 и обе отметки PASS. Если издатель меняет workflow, ветку или подход к подписи, сначала сверить новую политику и данные выпуска. При отказе одной из проверок выпуск остаётся без подтверждённой аттестации. [Помощник](../helpers/verify_singbox_attestation.py) · [Проверка тега и архива](https://cli.github.com/manual/gh_release_verify-asset) · [Проверка сборки](https://cli.github.com/manual/gh_attestation_verify)

Для приёмки всех закреплённых версий выполнить из исходного дерева:

~~~bash
python3 -I -B docs/helpers/verify_singbox_attestation.py --reviewed
~~~

Команда скачивает официальные архивы amd64 и arm64 во временный каталог. Для каждого архива требуется подпись выпуска и SLSA provenance. При ошибке команда проверяет остальные архивы и завершает весь проход с ненулевым кодом. Для отдельного прогона добавить `--arch amd64` или `--arch arm64`. Скачивание ограничено 180 секундами на попытку. При временной ошибке curl делает один повтор. Workflow на Ubuntu 24.04 проверяет архитектуры в отдельных заданиях при изменении политики, загрузчика или тестов, а также при ручном запуске. На ThinkCentre обе подписи четырёх архивов и отказы изменённому архиву и неверному исходному SHA подтверждены. Первый запуск на GitHub-hosted runner ожидает приёмки. [Workflow](../../.github/workflows/singbox-provenance.yml) · [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/84663ba5e034005fbce05dc81d5a2458ac2e6dcd/docs/reports/2026-11-29T203844Z_p1-singbox-provenance-ci.md)

Проверка работает на этапе приёмки. Установка и обновление рабочего шлюза используют действующую политику SHA-256. Обязательная проверка подписей на шлюзе зависит от поставки верификатора и решения о работе при недоступном GitHub.
