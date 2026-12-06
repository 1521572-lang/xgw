# ThinkCentre · повторная приёмка S1/S3 · контракты DNS

Один непривилегированный проход по заданию повторной приёмки S1/S3 на Ubuntu 24.04 amd64:
кандидат уточняет ожидания трёх контрактов движка под политику DNS из S1 и проверяет
совместную работу карантина, DNS-кэша и политики S1. Прогон ограничен временным деревом и
синтетическими настройками; службы шлюза не задействованы. `PIN=PASS`: SHA-256 бандла совпал,
`bundle verify` прошёл, кандидат `6835c39a`, родитель `b2782234` (S3), предок S1 `3d0bb09d`
и известный предок `ef0ef9da` подтверждены, дифф от родителя — ровно `tests/test_engine.py`.
**`ENGINE_DNS=PASS`** — три прежних контракта проходят: полный словарь `dns.hosts` содержит
ровно две записи политики S1 и адрес разрешившегося узла, просроченный отрицательный ответ и
очистка исходного списка адресов результат не меняют. **`REGRESSION=PASS`** — 189 passed,
0 skipped, 0 failed (один тест конфигурации из `test_fragment.py` по карточке вынесен в фазу C).
**`XRAY_CONFIG=FAIL`** — из двух точечных тестов с Xray 26.11.9 прошёл один
(FinalMask + ML-DSA-65), а `test_xray_accepts_the_config_with_fragmenting` падает: ядро
26.11.9 запрещает VLESS без TLS для адреса не из приватного диапазона, а фикстура содержит
mKCP-узел без TLS на `203.0.113.15`. Тот же тест падает и на родителе `b2782234` (проверено),
поэтому это несовместимость фикстуры с закреплённым ядром, а не вклад кандидата. Полная
приёмка «три прежних случая + оба теста с Xray» не достигнута: 1 из 2 тестов Xray не прошёл.

| Поле | Значение |
| --- | --- |
| ID | `p1-wave-s1-s3-dns-contracts-2026-12-06-6835c39a` |
| SHA ТЗ (коммит публикации карточки) | `c8d968fd5d70f2dedb2b93f8aa93fd0ab5f1a9c4` |
| Кандидат | `6835c39a9b62a496f9fe92100d44f10863776872` |
| Родитель · S3 | `b2782234ddb391badbbfb8cb32fb8deb48e979fa` |
| Предок · S1 | `3d0bb09d8d430eefe1e30a3014ec13e93a5c1974` |
| Исходный отчёт S3 | `c733506b47298fd2e0479b21e0722436a66d068a` |
| Известный предок бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ветка бандла | `refs/heads/test/wave-s1-s3-dns-contracts-20261206` |
| SHA-256 бандла | `6ecf41744c9bff1a61b5d29e8c53b3af3e089615bfcd62fbc94123030bc9e9de` — **совпал** |
| ОС / архитектура | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро `7.0.0-44-generic`, Python 3.12.3 |
| Xray | 26.11.9 (`676eaf6`, go1.27.3 linux/amd64) |
| Время UTC | 2026-12-06T06:04Z — 06:12Z |
| Режим | непривилегированный; временное дерево и синтетические настройки, службы шлюза не задействованы |
| Тестовый Python | venv-интерпретатор с pytest 9.1.1 |

| Фаза | Итог | Тесты |
| --- | --- | --- |
| `PIN` | **PASS** | — |
| `ENGINE_DNS` | **PASS** | 3 из 3 |
| `REGRESSION` | **PASS** | 189 passed, 0 skipped, 0 failed (1 deselected) |
| `XRAY_CONFIG` | **FAIL** | 1 passed, 1 failed |

## A. Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| SHA карточки из ветки отчётов (`git log -1 -- <карточка>`) | `c8d968fd…` |
| `git merge-base --is-ancestor <task> FETCH_HEAD` | **PASS** |
| SHA-256 бандла (`sha256sum --strict -c`) | **совпал** (`6ecf4174…`) |
| `bundle verify` и `fetch` из бандла | **PASS** (содержит `refs/heads/test/wave-s1-s3-dns-contracts-20261206`) |
| Кандидат / родитель | `6835c39a…` / `b2782234…` — **совпали** |
| Предок S1 `3d0bb09d` | `merge-base --is-ancestor` — **PASS** |
| Дифф родитель → кандидат | ровно `tests/test_engine.py` — **PASS** |
| `switch --detach` кандидата | **PASS** |

Кандидат — `test: align engine DNS host expectations with the discovery policy [skip ci]`,
единственный изменённый файл `tests/test_engine.py`: константа с двумя именами обнаружения
`#3` и три уточнённых ожидания `dns.hosts` (адрес узла + записи политики S1).

## B. Движок и регрессия

### Контракты движка (`ENGINE_DNS`)

| Проверка | Результат |
| --- | --- |
| `test_server_with_a_dead_domain_is_set_aside_and_not_asked_again` | **PASS** |
| `test_slow_negative_dns_reply_cannot_overwrite_newer_answer[False]` | **PASS** |
| `test_slow_negative_dns_reply_cannot_overwrite_newer_answer[True]` | **PASS** |
| Полный `dns.hosts` | ровно две записи политики S1 (`_dns.resolver.arpa`, `use-application-dns.net` → `#3`) + адрес разрешившегося узла (`203.0.113.50` / `203.0.113.77`) |
| Просроченный отрицательный ответ | **PASS** — результат не меняется |
| Очистка исходного списка адресов | **PASS** — результат не меняется, свежая сборка даёт тот же словарь |

### Полный регрессионный набор (`REGRESSION`)

Команда карточки: `env -u XGW_XRAY_BIN pytest -B … --deselect tests/test_fragment.py::test_xray_accepts_the_config_with_fragmenting`
— указанный тест вынесен в фазу C.

| Проверка | Результат |
| --- | --- |
| Код возврата | **0** |
| JUnit | `tests=189`, `failures=0`, `errors=0`, `skipped=0`, время **53.3 с** |
| Пропуски | **нет** |
| Покрытие политики S1 в генераторе | включение и выключение для VPN, `pool_all` и Standalone — **PASS** |

## C. Конфигурации Xray (`XRAY_CONFIG`)

| Тест | Итог | Время |
| --- | --- | --- |
| `test_apply_live.py::test_xray_accepts_subscription_finalmask_and_mldsa65_verify_key` | **PASS** | 0.28 с |
| `test_fragment.py::test_xray_accepts_the_config_with_fragmenting` | **FAIL** | 0.24 с |
| Код возврата | **1** | — |

Xray 26.11.9 сам сгенерировал ключ ML-DSA-65, и конфиг с FinalMask и verify-ключом принят
(`xray run -test`). Ключ и seed в отчёт не переносятся.

### Первая ошибка (обезличено)

`tests/test_fragment.py::test_xray_accepts_the_config_with_fragmenting` — валидатор получил
конфиг, в котором `xray run -test` отверг outbound `proxy-fr-5256`:

```
Failed to start: main: failed to load config files: … > infra/conf: failed to build outbound
config with tag proxy-fr-5256 > infra/conf: vless without TLS or other encryption is prohibited
unless the server address is a private IP or domain
```

Проверка этого выхода: фикстура `tests/test_fragment.py` использует mKCP-узел `FR-2`
(`vless://…@203.0.113.15:443?type=kcp`) — VLESS без TLS на адресе из диапазона документации.
Xray 26.11.9 считает такой outbound недопустимым (адрес не приватный). **Тот же тест падает и
на родителе `b2782234`** (отдельный прогон: `1 failed in 5.07 s`, та же ошибка про
`proxy-fr-5256`), а дифф кандидата трогает только `tests/test_engine.py`. Значит, это
несовместимость фикстуры с закреплённым ядром, унаследованная от предыдущих кандидатов, а не
вклад `6835c39a`.

## Границы и пропуски

| Поле | Значение |
| --- | --- |
| Первая ошибка | `test_fragment.py::test_xray_accepts_the_config_with_fragmenting` — Xray 26.11.9 отверг mKCP-узел без TLS на `203.0.113.15`; воспроизводится на родителе, к кандидату не относится |
| Пропуски | нет (в B — 0 skipped; один тест снят `--deselect` по карточке и запущен в C) |
| `BLOCKED` | не применялось: проверенный Xray 26.11.9 доступен |
| Полная приёмка | **не достигнута** — из двух тестов с Xray прошёл один; три прежних контракта и регрессия зелёные |
| Состояние шлюза | на момент прогона перехват включён (HEALTHY); прогон ничего не менял — контрольная сумма `/etc/xgw/config.toml` до и после совпала |
| Границы | только синтетические ссылки и конфиги, `xray run -test`; установка и рабочий трафик не проверялись; JUnit оставлен в закрытом каталоге ThinkCentre; временное дерево удалено |
| Секреты | ключ и seed ML-DSA-65 не публикуются |

## Итог

Карточка `c8d968fd…`, кандидат `6835c39a…` (родитель `b2782234…` — S3, предок S1 `3d0bb09d…`,
предки `ef0ef9da…`, исходный отчёт S3 `c733506b…`, бандл `6ecf4174…`) закреплены,
**`PIN=PASS`**; дифф — ровно `tests/test_engine.py`. **`ENGINE_DNS=PASS`** — три прежних
контракта зелёные, полный словарь `dns.hosts` = две записи политики S1 + адрес узла,
просроченный NXDOMAIN и очистка списка адресов результат не меняют. **`REGRESSION=PASS`** —
189 passed, 0 skipped, 0 failed. **`XRAY_CONFIG=FAIL`** — 1 из 2: конфиг с FinalMask и
ML-DSA-65 принят, а тест конфигурации с дроблением падает на mKCP-узле без TLS
(`203.0.113.15`) из-за политики Xray 26.11.9; тот же отказ воспроизводится на родителе, то
есть кандидат его не вносит. Полная приёмка карточки не достигнута из-за этого унаследованного
ограничения фикстуры. Рабочие интерфейсы, правила и службы не изменялись.
