# ThinkCentre · P1 · Версия Go в официальных сборках sing-box

Снятие метаданных Go из четырёх закреплённых архивов sing-box 1.14.7 и 1.14.9 для Linux amd64 и
arm64: помощник сверяет SHA-256 архива, извлекает бинарник как данные (без запуска sing-box) и
запускает проверенный `go version -m -json` (Go 1.26.12), сопоставляя пакет, `GOOS`/`GOARCH` и
`vcs.revision` с закреплёнными коммитами. Итог — **`PASS`**: `ASSETS=PASS`, `GO_TOOL=PASS`,
`TARGET` 15/15, `REGRESSION` 178 passed + 9 штатных skipped (0 ошибок), четыре `METADATA` RC=0;
все четыре сборки содержат **Go 1.26.11** и имеют статус **`below_bulletin_floor`**; гость завершён
штатно (`SHUTDOWN=PASS`); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-singbox-go-inventory-2026-12-17-80b3fe0e` |
| SHA ТЗ (коммит публикации карточки) | `fb2b88c19931f6e49a6d7e896b4a0a494c7ecfbd` |
| Предыдущий отчёт очереди | `1042711d4d2efe22b59d2d6984215093ba2230a1` — предок ТЗ (`2026-12-17T0005Z_p2-panel-sqlite-portable-backup.md`) |
| Кандидат | `80b3fe0e29ded040a637b85b44d35aec1fdd5017` |
| Родитель и предок бандла | `52f1fcb842a47f2f49f18594b17d89f4f19dd9b5` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/singbox-go-inventory-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `c10b8541be435228b65aee977833f0b105f03360ea45b9c0445743a059755ae1` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `2359c5d58104c05ffef039f59acd4d9539c3ad9aad7635238d4d4bfa9ebc83ec` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно 2: `docs/helpers/singbox_go_inventory.py`, `tests/test_singbox_go_inventory.py` |
| SHA-256 Go 1.26.12 (linux-amd64) | `625e6b3f7170876645a980a9c5813c1bba8b3182ba2d06f002b8dcbb599b9f1f` — проверен в хосте и госте; `go version go1.26.12 linux/amd64` |
| SHA-256 sing-box 1.14.7 amd64 / arm64 | `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` / `281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a` |
| SHA-256 sing-box 1.14.9 amd64 / arm64 | `24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33` / `4b5430e10694163a03abe0781213a4e1d9120394c21b65edcd6337d1b3a0d505` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; Go для чтения метаданных 1.26.12; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `e539dfe2-1515-4bbc-b5af-00e9927ddb35` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно два файла; SHA-256 `candidate.tar` сверен на хосте и в госте |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; `baseline`: `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `ASSETS` | **PASS** | Go 1.26.12 linux-amd64 и четыре архива sing-box (1.14.7/1.14.9 × amd64/arm64) скачаны на хосте, SHA-256 сверены по `assets.sha256`; в госте `assets.sha256` проверен до и после (`FINAL_ASSETS_SHA_RC=0`), каждый архив дополнительно сверен перед метаданными; Go распакован в госте только после сверки хеша |
| `GO_TOOL` | **PASS** | `GO_TOOL=PASS go1.26.12 linux/amd64` — распакованный Go сообщает ровно `go version go1.26.12 linux/amd64`; среда `GOENV=off`, `GOFLAGS=''`, `GOTOOLCHAIN=local`, `GOWORK=off` |
| `TARGET` | **PASS** | 15 passed, 0 failed, 0 errors, 0 skipped за 2,02 с (`tests/test_singbox_go_inventory.py`); JUnit: 15 tests, 0 failures |
| `REGRESSION` | **PASS** | 178 passed, 0 failed, 0 errors, 9 skipped за 142,60 с (2:22), код 0: `test_singbox_attestation` 12, `test_cores` 141 (9 skipped), `test_singbox` 34 |
| `METADATA` | **PASS (4/4)** | `METADATA-1.14.7-amd64`, `METADATA-1.14.7-arm64`, `METADATA-1.14.9-amd64`, `METADATA-1.14.9-arm64` — все RC=0, JSON сохранены; результаты ниже |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~4,1 с |

Незавершённых фаз нет; первая ошибка отсутствует. `FINAL_INPUT_SHA_RC=0` — tar и `sources.sha256`
после прогона не изменились.

## Четыре результата METADATA

| sing-box | Архитектура | `go_version` | `archive_sha256` | `source_commit` (`vcs.revision`) | `december_bulletin_status` |
| --- | --- | --- | --- | --- | --- |
| 1.14.7 | amd64 | **go1.26.11** | `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` | `36c518d82febfc36a2ce65ab5557ab14948e9afa` | **below_bulletin_floor** |
| 1.14.7 | arm64 | **go1.26.11** | `281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a` | `36c518d82febfc36a2ce65ab5557ab14948e9afa` | **below_bulletin_floor** |
| 1.14.9 | amd64 | **go1.26.11** | `24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33` | `45705f2fd5aaece9b64ee55802b5ec04e658c6a0` | **below_bulletin_floor** |
| 1.14.9 | arm64 | **go1.26.11** | `4b5430e10694163a03abe0781213a4e1d9120394c21b65edcd6337d1b3a0d505` | `45705f2fd5aaece9b64ee55802b5ec04e658c6a0` | **below_bulletin_floor** |

Все четыре результата совпали с прежним замером (`go1.26.11`), расхождений нет. Каждый JSON
содержит также `sing_box_version` и `architecture`; `source_commit` совпал с
`SOURCE_COMMITS` из `verify_singbox_attestation.py`, `GOOS=linux`/`GOARCH` — с запрошенной
архитектурой. sing-box при этом не запускался: бинарник извлекался из архива как данные и
проверялся только `go version -m -json`.

## Вывод по декабрьскому бюллетеню Go

Бюллетень от 8 декабря 2026 (Go 1.26.12 и 1.27.5) включает исправления безопасности в
`mime`, `mime/multipart` и `net/http`; минимальные версии для двух веток — **Go 1.26.12** и
**Go 1.27.5**. Обе сборки sing-box (1.14.7 и 1.14.9) собраны с **go1.26.11**, то есть ниже
порога (`below_bulletin_floor`). Следовательно, **переход на sing-box 1.14.9 сам по себе не
закрывает декабрьский бюллетень**: обе версии несут Go 1.26.11. Для закрытия нужна сборка с
Go ≥ 1.26.12 (или ≥ 1.27.5) либо новый выпуск sing-box, собранный с такой версией; решение о
рабочей базовой версии остаётся за владельцем.

## Статическая сверка применимости по кандидату

- **`src/xgw/generator/singbox.py`**: Clash API в основном конфиге sing-box всегда привязан к
  loopback: `LOCAL = "127.0.0.1"`, `experimental.clash_api.external_controller =
  f"{LOCAL}:{clash_port(previous, cfg.core.api_port)}"` (строки 318–321); `clash_port()`
  (строки 182–187) принимает из предыдущего конфига только `host == LOCAL` и порт 1024–65535,
  иначе берёт `cfg.core.api_port` (по умолчанию `10087`, `src/xgw/config.py:554`).
  Аутентификация — `clash_api.secret`: `clash_secret(previous) or secrets.token_urlsafe(24)`
  (строки 258–259); `clash_secret()` (строки 175–180) переиспользует непустую строку из
  предыдущего применённого конфига, иначе генерируется случайный секрет. Других присваиваний
  `external_controller` в генераторе нет. Мосты Xray→sing-box также слушают `127.0.0.1` и
  защищены паролем (`bridge_password(previous) or secrets.token_urlsafe(24)`).
- **`src/xgw/freepool/probe.py`**: пробы используют **отдельную** временную конфигурацию.
  `singbox_config()` (строки 305–332) собирает собственный dict: `log`, `dns` с hosts,
  HTTP-inbound `pool-in` на `127.0.0.1` со случайным портом и паролем
  `secrets.token_urlsafe(16)` (строки 289–294, 345–346), outbound-сервер варианта и `route`;
  **`experimental`/`clash_api` в этой конфигурации отсутствуют**. `_run_probe()` (строки 191–203)
  пишет её во временный каталог с режимом `0600` и запускает ядро с `run -c`. Проба Xray
  (`xray_config`, строки 280–301) устроена так же: отдельный HTTP-inbound на `127.0.0.1` со
  случайным паролем и один outbound, без Clash API.
- **Что подтверждает конфигурация генератора:** в основном конфиге sing-box Clash API
  привязан только к `127.0.0.1` и требует секрет; пробы запускаются с отдельными loopback-only
  конфигурациями, не содержащими Clash API; обе версии ядра — Go 1.26.11. Это ограничивает
  сетевую поверхность Clash API и отделяет пробовые процессы от основного.
- **Для чего нужна дополнительная информация о рабочих профилях:** исходники и генератор не
  доказывают, какие именно HTTP-пути `net/http`/`mime`/`mime/multipart` достижимы в конкретных
  рабочих профилях (используется ли Clash API панелью/внешними клиентами, какие HTTP-клиенты,
  загрузки и парсеры задействованы, какие выходы/серверы активны и на какой версии sing-box
  работает шлюз). Детали уязвимости и условия эксплуатации из бюллетеня + состав рабочих
  профилей нужны, чтобы оценить применимость к ним. Рабочие конфиги, пробы по бюллетеню, запуск
  ядер и изменение шлюза в задание не входили и не выполнялись.

## TARGET

15/15 без пропусков: 10 случаев `december_bulletin_status` — `go1.26.9`, `go1.26.11` →
`below_bulletin_floor`; `go1.26.12`, `go1.26.13` → `meets_bulletin_floor`; `go1.27.4` →
`below_bulletin_floor`; `go1.27.5` → `meets_bulletin_floor`; `go1.28.0`, `go1.27rc1`, `go1.26`,
`devel go1.27.5` → `unknown`. Далее: проверка архива и вызова только `go version -m -json`
(без исполнения sing-box; временный файл без execute-бита, окружение `GOTOOLCHAIN=local`,
`GOFLAGS=''`), отказ при изменённом архиве **до** запуска Go и отказ при несовпадении
`GOOS`, `GOARCH` или `vcs.revision`. `REGRESSION` — 0 ошибок; 9 штатных пропусков:
4× `test_boot_recovery_with_restricted_systemd_unit` (изолированная systemd-приёмка), 4×
`test_boot_recovers_xray_transition_with_restricted_systemd_unit` (изолированная приёмка
Xray-перехода), 1× `test_xray_precheck_with_the_real_binary` (не задан `XGW_XRAY_BIN`).

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), x86_64, с отдельным журналом последовательной консоли с начала загрузки; QEMU
ожидался тем же Bash, который его запустил. `candidate.tar`, `sources.sha256`, `assets.sha256`,
Go 1.26.12 и четыре архива sing-box переданы на отдельном диске только для чтения; после прогона
SHA-256 tar, Go и всех архивов сверены повторно (`FINAL_INPUT_SHA_RC=0`,
`FINAL_ASSETS_SHA_RC=0`); Go распаковывался внутри гостя после сверки хеша; sing-box не запускался.
Сеть в госте не использовалась.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 00:26:26 UTC,
`reboot: Power down` примерно через 4,1 с (метки ядра 191,24 → 195,30 с), QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 2,14 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в
журнале нет. От запуска QEMU до выключения — около 3 мин 24 с. Логи, JSON и JUnit (`TARGET.*`,
`REGRESSION.*`, `METADATA-*.json`, `GO_TOOL.log`, `PACKAGES.log`) сохранены локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет;
рабочие конфиги и версия ядра не менялись. Для рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая
копия, Go-архив, архивы sing-box, `seed.iso` и временные каталоги удалены; логи и JSON сохранены
локально.

## Вывод

Кандидат `80b3fe0e` добавляет офлайн-инвентаризацию Go в архивах sing-box: SHA-256 архива
сверяется до чтения, бинарник извлекается как данные, `go version -m -json` читает метаданные,
проверяются пакет, платформа и `vcs.revision`, а версия Go классифицируется по декабрьскому
бюллетеню (порог 1.26.12 для ветки 1.26 и 1.27.5 для 1.27). Все четыре архива (1.14.7/1.14.9 ×
amd64/arm64) собраны с **go1.26.11** и получили **`below_bulletin_floor`**; переход на 1.14.9 сам
по себе декабрьский бюллетень не закрывает. `ASSETS=PASS`, `GO_TOOL=PASS`, `TARGET` 15/15,
`REGRESSION` 178 passed + 9 штатных skipped (0 ошибок), `METADATA` 4/4; статическая сверка
подтверждает loopback-привязку и секрет Clash API в генераторе и отдельную loopback-конфигурацию
проб без Clash API, а для оценки применимости к рабочим профилям нужны их состав и детали
бюллетеня. Гость завершён штатно (`SHUTDOWN=PASS`); рабочий шлюз не затронут — **`APPLY=SKIPPED`**.
Итог приёмки — **`PASS`**; решение о рабочей базовой версии остаётся за владельцем.
