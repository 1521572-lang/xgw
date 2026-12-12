# ThinkCentre · A2 · происхождение sing-box 1.14.9

Проверено происхождение обоих Linux-архивов sing-box 1.14.9. Хеши обоих архивов совпали с
закреплёнными, для каждого из них прошли аттестация выпуска и SLSA provenance, оба ожидаемых отказа
воспроизведены, контракты в гостевой VM прошли. Итог — **`PASS`**; приёмка моста, смены поколения и
отката остаётся на следующий этап A2.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `a2-singbox-1-14-9-provenance-2026-12-12-8176b597` |
| SHA ТЗ (коммит публикации карточки) | `d5ab78ea03482b183199675e50a8478a646e899b` |
| Кандидат | `8176b597e847087b10291503575ef1614989fd27` |
| Родитель и предок бандла | `b7c52879d0c3b9bc05dfa18000d78bbc8d14daed` — совпал (`code^`) |
| Ссылка внутри бандла | `refs/heads/test/a2-singbox-1-14-9-provenance-20261212` — `list-heads` = кандидат |
| SHA-256 бандла | `f38cfbdedf0211f57ed519031b530fb5afcd27f3a2542c691846b4b7338e995d` — `sha256sum --strict -c` OK, `bundle verify` OK |
| Тег издателя | `v1.14.9` → `45705f2fd5aaece9b64ee55802b5ec04e658c6a0` |
| SHA-256 Linux amd64 | `24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33` — совпал |
| SHA-256 Linux arm64 | `4b5430e10694163a03abe0781213a4e1d9120394c21b65edcd6337d1b3a0d505` — совпал |
| GitHub CLI | **2.107.0** (2026-12-10), официальный выпуск `cli/cli`, SHA-256 `3ff57ee1d323cf8ccb836f8fa4e59b9490aec0ebf596478e90f2ddd796bbb270` сверен по `gh_2.107.0_checksums.txt`; вход `1521572-lang` (токен только на чтение, локально) |
| Чтение Go | официальный **Go 1.27.5** linux/amd64, SHA-256 `174b28eaedab04ef98bf14ee72d24122d14f66fcde618c76028b61d9f88fff91` сверен по `go.dev/dl`; только `go version -m` |
| Гость для контрактов | Ubuntu **24.04.5 LTS**, amd64, ядро **6.8.0-155-generic**, Python 3.12.3, pytest 8.4.2, без сетевого адаптера |
| Принятый образ | `base-noble-6.8.0-155-20261212.qcow2`, SHA-256 `b87f0ac5…` — производный диск, базовый образ не менялся |
| Хост | Ubuntu 24.04.5 LTS, amd64, ядро **7.0.0-44-generic**, QEMU **8.2.2** с KVM |
| Время UTC | 16:10Z — 16:26Z (~16 мин) |

## Результаты по фазам

| Фаза | Итог | Подтверждение |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла совпал, `bundle verify` OK, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `code^` = родитель; приёмка R2 `cf73ad6b` — предок кандидата; дифф родителя пуст в `src/`, `packaging/`, `.github/`; `source.tar` собран |
| `ORIGIN amd64` | **PASS** | `ARCHIVE_SHA256=PASS` (`24cadd90…`), `RELEASE_TAG=PASS` (тег `v1.14.9` → `45705f2f…`), `BUILD_PROVENANCE=PASS` |
| `ORIGIN arm64` | **PASS** | `ARCHIVE_SHA256=PASS` (`4b5430e1…`), `RELEASE_TAG=PASS`, `BUILD_PROVENANCE=PASS` |
| `TAMPER_REJECTED` | **PASS** | копия amd64-архива с одним изменённым байтом: `ARCHIVE_SHA256=FAIL (хеш архива не совпал с закреплённым)`, код 1 |
| `WRONG_SOURCE` | **PASS** | `gh attestation verify` с `--source-digest` от 1.14.7 отвергнут: `Error: expected SourceRepositoryDigest to be 36c518d82febfc36a2ce65ab5557ab14948e9afa, got 45705f2fd5aaece9b64ee55802b5ec04e658c6a0`, код 1 |
| `ORIGIN_REPEAT` | **PASS** | повторная проверка amd64-архива после негативных опытов — снова `ARCHIVE_SHA256=PASS`, `RELEASE_TAG=PASS`, `BUILD_PROVENANCE=PASS` |
| `CONTRACTS` | **PASS (RC=0)** | 236 случаев: **231 passed, 5 skipped, 0 failed**, 195,27 с |
| `GO_METADATA amd64` | **PASS `go1.26.11`** | архив сверен по закреплённому SHA-256, ELF прочитан `go version -m` |
| `GO_METADATA arm64` | **PASS `go1.26.11`** | то же для arm64 |

Проверки выпуска: `gh release verify-asset v1.14.9 <архив> --repo SagerNet/sing-box`; проверки сборки:
`gh attestation verify <архив> --repo SagerNet/sing-box --signer-workflow
SagerNet/sing-box/.github/workflows/build.yml --source-ref refs/heads/stable
--source-digest <коммит 1.14.9> --deny-self-hosted-runners
--predicate-type https://slsa.dev/provenance/v1`. Метаданные SLSA: `refs/heads/stable` и
`.github/workflows/build.yml`, как закреплено в карточке. Аттестация выпуска дополнительно подтвердила
соответствие байтов архива тегу `v1.14.9` и коммиту `45705f2f…`.

Контракты: `tests/test_singbox_attestation.py`, `tests/test_singbox.py`, `tests/test_cores.py`,
`tests/test_diag.py` — 231 passed; 5 штатных пропусков: 4 ×
`test_boot_recovery_with_restricted_systemd_unit` (нужен изолированный systemd-фикстур) и
`test_xray_precheck_with_the_real_binary` (нужен реальный Xray-бинарник). Падений нет.

## Go в обоих ELF

Из метаданных сборки обоих бинарников (`go version -m`, первая строка журнала):

| Поле | amd64 | arm64 |
| --- | --- | --- |
| Go | **`go1.26.11`** | **`go1.26.11`** |
| `vcs.revision` | `45705f2fd5aaece9b64ee55802b5ec04e658c6a0` | то же |
| `vcs.time` | `2026-12-10T23:10:25Z` | то же |
| `vcs.modified` | `false` | `false` |
| `GOARCH` / `GOOS` | `amd64` / `linux` | `arm64` / `linux` |
| `CGO_ENABLED` / `trimpath` | `0` / `true` | `0` / `true` |

Теги сборки включают `with_clash_api`, `with_quic`, `with_wireguard`, `with_utls`, `with_gvisor`,
`with_tailscale` и др. Ревизия из ELF совпала с коммитом, на который указывает тег `v1.14.9`, и с
`--source-digest` аттестации; `vcs.modified=false` — бинарники собраны из неизменённого дерева.

## Бюллетень Go 1.26.12 и применимость к XGW

Фактическая версия Go в ELF — `1.26.11`, то есть **ниже 1.26.12**. [Изменения Go 1.26.12](https://go.dev/doc/devel/release#go1.26.12)
(2026-12-08) включают исправления пяти CVE ([перечень исправлений](https://linuxsecurity.com/advisories/suse/suse-2026-5760-1-go1-26), [разбор CVE-2026-97048](https://pkg.go.dev/vuln/GO-2026-7037)):

| CVE | Пакет | Суть |
| --- | --- | --- |
| CVE-2026-97044 | `net/http` | избыточное потребление CPU при обработке IDNA-имён |
| CVE-2026-97047 | `net/http/httputil` | избыточное потребление CPU в `ReverseProxy` при большом числе трейлеров |
| [CVE-2026-97048](https://pkg.go.dev/vuln/GO-2026-7037) | `mime`, `mime/multipart`, `net/http` | избыточные аллокации при разборе `Content-Type`/`Content-Disposition` (RFC 2231 continuation) |
| CVE-2026-97049 | `mime/multipart` | удержание крупного заголовка `Content-Disposition` |
| CVE-2026-97053 | `net/http` | переиспользование HTTPS proxy-соединения через HTTP/2 (прокси может увидеть содержимое HTTPS) |

Открытый разбор применимости к конфигурации XGW (без утверждения об эксплуатации):

- XGW запускает sing-box как второй core и включает `experimental.clash_api` на
  `127.0.0.1:<api_port>` с `secret` (`src/xgw/generator/singbox.py`, `LOCAL = "127.0.0.1"`;
  `src/xgw/apply/singbox_generation.py`). HTTP-сервер sing-box слушает только loopback и требует
  секрет: удалённого сетевого слушателя нет, поверхность ограничена локальными процессами.
- `ReverseProxy` (`net/http/httputil`) в конфигурации XGW не используется — соответствующий путь
  (CVE-2026-97047) не задействован.
- CVE-2026-97048/97049 относятся к разбору заголовков HTTP-сервером/клиентом: в XGW достижимы через
  loopback Clash API (локальный DoS) либо через ответы внешних HTTP-серверов, которым доверяет
  оператор; удалённого неаутентифицированного HTTP-входа у sing-box в XGW нет.
- CVE-2026-97053 (наиболее тяжёлый — утечка HTTPS-содержимого через переиспользованное прокси-соединение)
  относится к `net/http` как к HTTPS-прокси-клиенту; в XGW прокси-путь реализуют протокольные outbound'ы
  Xray/sing-box, а не `net/http`-форвард-прокси.
- Вопросы к владельцу: уточнить, не включает ли какая-либо поставка XGW HTTP-прокси-outbound на базе
  `net/http` и не выносится ли Clash API за loopback (в текущем коде — loopback + секрет).
  Рекомендация — при следующей пересборке sing-box издателем взять сборку с Go ≥ 1.26.12; менять
  конфигурацию XGW сейчас не требуется.

## Замечания по методике

- Дистрибутивный `gh` 2.45.0 не содержит `attestation verify` и `release verify-asset`; использован
  официальный выпуск `gh` 2.107.0, его SHA-256 сверен по опубликованному файлу контрольных сумм.
  Вход в GitHub — существующий локальный (только чтение), токен не публиковался и не сохранялся в отчёте.
- На стенде не было `go`; для чтения метаданных использован официальный Go 1.27.5, SHA-256 сверен по
  `go.dev/dl`; компиляция не выполнялась.
- Контракты выполнены в производном диске принятого образа **без сетевого адаптера** (в госте только
  `lo`); базовый образ не изменялся (SHA-256 `b87f0ac5…`).
- Архивы, полные журналы (`proof-amd64.log`, `proof-arm64.log`, `tampered.log`, `wrong-source.log`,
  `origin-repeat.log`), JUnit контрактов и токены остались локально; временные каталоги и диски удалены.
- Рабочий шлюз не изменялся и не перезапускался (SHA-256 `config.toml`/`panel.json` до и после
  совпадают, `MainPID=2154`, `NRestarts=0`).

## Итог

**`PASS`.** Обе архитектуры подтверждены: `ARCHIVE_SHA256`, `RELEASE_TAG` и `BUILD_PROVENANCE` —
PASS для amd64 и arm64; оба ожидаемых отказа (изменённый байт и чужой исходный коммит) воспроизведены;
контракты — 231 passed / 5 skipped / 0 failed; метаданные Go читаются, ELF собраны из закреплённого
коммита `45705f2f…` без локальных изменений на `go1.26.11`. Версия Go ниже 1.26.12 — открытый вопрос
применимости пяти CVE к конфигурации XGW разобран выше; критичного пути эксплуатации в текущей
конфигурации не выявлено, рекомендация — пересборка издателя с Go ≥ 1.26.12. Приёмка моста, смены
поколения и отката — следующий этап A2.
