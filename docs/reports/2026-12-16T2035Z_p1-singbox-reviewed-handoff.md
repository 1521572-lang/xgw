# ThinkCentre · P1 · Подготовка перехода на sing-box 1.14.9

Проверка включения официальных архивов sing-box 1.14.9 в регулярную сверку `--reviewed` и сравнение
дескрипторов/RSS во время двух полных переключений поколений — в контрольной группе с 1.14.7 и в
смешанной паре 1.14.7/1.14.9. До решения о базовой версии поставка использует 1.14.7. Итог —
**`PASS`**: `ATTESTATIONS` PASS (8 архивов, 8×RELEASE_TAG, 8×BUILD_PROVENANCE, 2×ARCHIVE_SHA256 для
1.14.9), `TARGET` 12/12, `REGRESSION` 160/160, `CONTROL` и `MIXED` — `FULL_DRAIN=PASS` с двумя
полными дренажами по 300 с каждый; `RESOURCE_COMPARISON` — устойчивого роста, отличного от контроля,
не выявлено (FD неизменен, RSS-различия в пределах ~0,5 МиБ); гость завершён штатно
(`SHUTDOWN=PASS`); **`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-singbox-reviewed-handoff-2026-12-16-c1a5d8a9` |
| SHA ТЗ (коммит публикации карточки) | `ab03a0c1f0346aa6b27f6a182d75133df7d20efc` |
| Предыдущий отчёт очереди | `c91bc47bc248297f95c876028dfd36524433b059` — предок ТЗ (`2026-12-16T1950Z_p1-xray-transition-systemd.md`) |
| Кандидат | `c1a5d8a91e631506d6477aadda64f721ab1e1646` |
| Родитель и предок бандла | `df11bc30eb3fe3679bc24cc9c8ea093a66e5c867` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/singbox-reviewed-handoff-20261216` — `list-heads` = кандидат |
| SHA-256 бандла | `8ae53679918f0bfc22d69232bd9b25afc898b5abb1603963d46a8da67a0c28b5` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `614145b0d41d4a2a7f7d911038f7802c262ede39e137009cba2bcd3d30f4e2fe` — сверен в хосте и госте |
| Изменённые файлы кандидата | ровно 3: `docs/helpers/singbox_loopback_handoff.py`, `docs/helpers/verify_singbox_attestation.py`, `tests/test_singbox_attestation.py` |
| SHA-256 stable-xray ELF | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` — `Xray 26.11.9 … 676eaf6 (go1.27.3 linux/amd64)` |
| SHA-256 sing-box 1.14.7 Linux amd64 (архив) | `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` — сверен в хосте и госте |
| SHA-256 sing-box 1.14.9 Linux amd64 (архив) | `24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33` — сверен в хосте и госте |
| SHA-256 sing-box 1.14.9 Linux arm64 (архив) | `4b5430e10694163a03abe0781213a4e1d9120394c21b65edcd6337d1b3a0d505` — сверен в ходе `--reviewed` |
| Коммит выпуска 1.14.9 | `45705f2fd5aaece9b64ee55802b5ec04e658c6a0` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4, `gh` 2.107.0; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; OpenSSL 3.0.13, iproute2 6.1.0; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `0dba1620-f7e6-4466-85fe-ac82de77ed54` |
| Go в ELF sing-box | 1.14.7: `go1.26.11 linux/amd64`, revision `36c518d82febfc36a2ce65ab5557ab14948e9afa`, CGO disabled; 1.14.9: `go1.26.11 linux/amd64`, revision `45705f2fd5aaece9b64ee55802b5ec04e658c6a0`, CGO disabled |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; `parent^{commit}` существует, предыдущий отчёт входит в ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно три файла; SHA-256 `candidate.tar` и `assets.sha256` сверены на хосте и в госте; SHA-256 stable-xray и архивов sing-box совпали |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — без ошибок |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`, `PACKAGES=PASS`; измеримый гость без адаптера (только `lo`) |
| `ATTESTATIONS` | **PASS** | `verify_singbox_attestation.py --reviewed` на хосте: 8 архивов (1.14.3, 1.14.5, 1.14.7, 1.14.9 × amd64/arm64) — **8/8** `RELEASE_TAG=PASS`, **8/8** `BUILD_PROVENANCE=PASS`; для 1.14.9 дополнительно **2/2** `ARCHIVE_SHA256=PASS` (amd64, arm64); `ATTESTATIONS=PASS`, RC=0 |
| `TARGET` | **PASS** | 12 passed, 0 failed, 0 errors, 0 skipped за 3,73 с (JUnit: 12 tests, 0 failures) — `tests/test_singbox_attestation.py` |
| `REGRESSION` | **PASS** | 160 passed, 0 failed, 0 errors, 0 skipped за 106,33 с (1:46): `test_singbox` 34, `test_singbox_generations` 97, `test_freepool` 29 |
| `CONTROL` | **PASS** | `FULL_DRAIN=PASS`; два полных дренажа по 300 с (`BLUE_DRAIN`, `GREEN_DRAIN`), по 20 выборок `DRAIN_RESOURCES` каждый; `BLUE_DRAIN_GRACE=PASS samples=20 last_second=1`, `GREEN_DRAIN_GRACE=PASS samples=20 last_second=1`; `BLUE_DRAIN_CLEANUP=PASS`, `GREEN_DRAIN_CLEANUP=PASS`; RC=0 |
| `MIXED` | **PASS** | `FULL_DRAIN=PASS`; те же два дренажа и 20 выборок каждый; `BLUE_DRAIN_GRACE=PASS`, `GREEN_DRAIN_GRACE=PASS`, обе очистки PASS; RC=0 |
| `RESOURCE_COMPARISON` | **PASS (NO_SUSTAINED_GROWTH)** | FD=14 неизменно во всех выборках; RSS в обеих группах ступенчато меняется на десятки КиБ (суммарный прирост за 300 с ≤196 КиБ, в контроле столько же); разница mixed−control по медианам последней минуты от −488 до +348 КиБ; устойчивого роста, отличного от контроля, нет; повтор не потребовался |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; от запроса до `reboot: Power down` ~5,3 с |

Незавершённых фаз нет.

## ATTESTATIONS: регулярная сверка `--reviewed`

Системный `gh` 2.45.0 не содержит команд `attestation` и `release verify-asset`, поэтому на хосте
использован официальный `gh` 2.107.0 (скачан в `tools/` рабочего каталога). Проверка выполнена
скриптом кандидата `docs/helpers/verify_singbox_attestation.py --reviewed`:

| Версия | Архитектуры | RELEASE_TAG | BUILD_PROVENANCE | ARCHIVE_SHA256 |
| --- | --- | --- | --- | --- |
| 1.14.3 | amd64, arm64 | 2/2 PASS | 2/2 PASS | не закреплён |
| 1.14.5 | amd64, arm64 | 2/2 PASS | 2/2 PASS | не закреплён |
| 1.14.7 | amd64, arm64 | 2/2 PASS | 2/2 PASS | не закреплён |
| 1.14.9 | amd64, arm64 | 2/2 PASS | 2/2 PASS | **2/2 PASS** |

`BUILD_PROVENANCE` проверен с `--signer-workflow SagerNet/sing-box/.github/workflows/build.yml`,
`--source-ref refs/heads/stable`, `--source-digest` коммита выпуска и
`--deny-self-hosted-runners`; для 1.14.9 закреплённые SHA-256 архивов сверены до/вместе с аттестациями
(`ARCHIVE_SHA256=PASS`). Итог: `ATTESTATIONS=PASS`, `ARCHIVE_PASS=8`, `RELEASE_TAG=PASS=8`,
`BUILD_PROVENANCE=PASS=8`; лог `ATTESTATIONS.log` сохранён. Для VM ассеты `stable-xray`,
`sing-box-1.14.7-linux-amd64.tar.gz`, `sing-box-1.14.9-linux-amd64.tar.gz` дополнительно сверены по
`assets.sha256`; `sing-box-control` — побайтная копия ELF 1.14.7 (`CONTROL_COPY_CMP=OK`,
SHA-256 `9e78e52b…`), ELF 1.14.9 — `82b7f19e…`. Обе сборки сообщают `go1.26.11 linux/amd64` и
`CGO: disabled`; ревизии совпали с коммитами выпусков.

## TARGET и REGRESSION

- `TARGET` 12/12: проверки того, что `--reviewed` требует оба подписанных доказательства
  (`RELEASE_TAG` и `BUILD_PROVENANCE`) для каждого архива, включает 1.14.9 в `SOURCE_COMMITS` и
  `ARCHIVE_SHA256`, проверяет закреплённый SHA-256 до двух аттестаций, не принимает чужой архив или
  отсутствие `gh`, и требует скачивания/проверки всех восьми архивов для обеих архитектур.
- `REGRESSION` 160/160: `test_singbox` 34, `test_singbox_generations` 97, `test_freepool` 29 — без
  падений и пропусков; изменения в `singbox_loopback_handoff.py` (сэмплирование ресурсов) не
  затронули смежные контракты.

## CONTROL и MIXED: полные переключения и ресурсы

В обеих группах выполнены два полных дренажа по 300 с: `BLUE_DRAIN` (активно зелёное поколение,
завершается синее) и `GREEN_DRAIN` (активно новое синее, завершается зелёное). В контрольной группе
зелёное поколение использует отдельную побайтную копию ELF 1.14.7 (`sing-box-control`), в смешанной —
ELF 1.14.9; тем самым привязка процесса к экземпляру бинарника (`HANDOFF_BLUE_IMAGE=PASS`,
`HANDOFF_GREEN_IMAGE=PASS`, `HANDOFF_MEASUREMENT_CONTEXT=PASS`) подтверждена одинаково в обеих
группах. В каждом дренаже — 20 выборок (интервал ~15 с; 4 выборки начальной минуты прогрева и 16
после неё), плюс отдельная выборка после очистки (`*_DRAIN_CLEANUP`). Всего 42 строки
`DRAIN_RESOURCES` на группу. `HANDOFF_BLUE_PATH`, `HANDOFF_GREEN_PATH`, `HANDOFF_GREEN_IMAGE`,
`RETURN_BLUE_PATH`, `HANDOFF_BLUE_IMAGE` — PASS в обеих группах; старый поток закрыт после очистки
(`old_flow=CLOSED`).

Сводка по RSS (КиБ) и FD; «первая/последняя минута» — медианы выборок после минутного прогрева
(`60 ≤ t < 120` и `t ≥ 240`):

| Группа · дренаж · роль | Выборок (всего/после прогрева) | FD (min–max) | RSS первая минута | RSS последняя минута | RSS max | Δ последняя−первая |
| --- | --- | --- | --- | --- | --- | --- |
| CONTROL · BLUE · active (green) | 20 / 16 | 14–14 | 56 140 | 56 276 | 56 276 | +136 |
| CONTROL · BLUE · draining (blue) | 20 / 16 | 14–14 | 56 472 | 56 668 | 56 668 | +196 |
| CONTROL · GREEN · active (new blue) | 20 / 16 | 14–14 | 56 592 | 56 756 | 56 756 | +164 |
| CONTROL · GREEN · draining (green) | 20 / 16 | 14–14 | 56 280 | 56 280 | 56 280 | 0 |
| MIXED · BLUE · active (green 1.14.9) | 20 / 16 | 14–14 | 56 380 | 56 556 | 56 556 | +176 |
| MIXED · BLUE · draining (blue 1.14.7) | 20 / 16 | 14–14 | 55 984 | 56 180 | 56 180 | +196 |
| MIXED · GREEN · active (new blue 1.14.7) | 20 / 16 | 14–14 | 56 288 | 56 412 | 56 412 | +124 |
| MIXED · GREEN · draining (green 1.14.9) | 20 / 16 | 14–14 | 56 588 | 56 628 | 56 628 | +40 |

Разница mixed−control по медиане последней минуты: `BLUE active` **+280 КиБ**, `BLUE draining`
**−488 КиБ**, `GREEN active` **−344 КиБ**, `GREEN draining` **+348 КиБ** — то есть в пределах
±0,5 МиБ (~0,9 %) и с разным знаком для разных поколений. После очистки активный процесс остаётся с
FD=14 и RSS: CONTROL — 56 276 (BLUE_CLEANUP) и 56 756 (GREEN_CLEANUP); MIXED — 56 556 и 56 412 КиБ.
Отдельных выбросов RSS не было.

Вывод `RESOURCE_COMPARISON`: **устойчивого роста, отличного от контроля, нет**. Приращения RSS
ступенчатые, небольшие (десятки КиБ; суммарно ≤196 КиБ за 300 с), присутствуют в контрольной группе с
той же амплитудой; FD во всех 80 выборках дренажей и 4 выборках очистки неизменен (14). Результат
полон (20 выборок на дренаж, обе группы, оба направления, обе очистки), поэтому повтор групп в той же
VM не требовался; `RESOURCE_COMPARISON=NO_SUSTAINED_GROWTH` (PASS).

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера (единственный
интерфейс — `lo`), с отдельным журналом последовательной консоли с начала загрузки; QEMU ожидался тем
же Bash, который его запустил. Дополнительная подготовка зависимостей не потребовалась: в образе есть
Python 3.12, PyQt6/QtSvg, OpenSSL, iproute2 и venv с pytest 8.4.2; тесты и loopback-стенд выполнялись
локально, без внешней сети. `candidate.tar`, `sources.sha256`, `assets.sha256`, `stable-xray` и оба
amd64-архива sing-box переданы на отдельном диске; после прогона их SHA-256 на диске совпали с
закреплёнными, `sources.sha256` и `assets.sha256` проверены повторно — входы не изменялись.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 20:30:37 UTC,
`reboot: Power down` примерно через 5,3 с (метки ядра 1455,62 → 1460,89 с), QEMU завершился с кодом 0,
`qemu-img check` — без ошибок (0 ошибок, 2,01 % allocated), помощник — `state=PASS`,
`guest_power_down=true`, ошибок диска до и после маркера 0/0; ошибок ввода-вывода и замечаний ext4 в
журнале нет. Ограничение 120 с не сработало, общий сторож 5400 с не сработал; от запуска QEMU до
выключения — около 24 мин 35 с. Логи, JUnit и исходные строки `DRAIN_RESOURCES` сохранены локально.

Рабочий шлюз в проверке не участвовал и не менялся: контрольные суммы его конфигурационных файлов
совпали до и после, службы `xgw`, `xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет. Для
рабочего шлюза — **`APPLY=SKIPPED`**. Одноразовая копия, `seed.iso`, обменный диск и временные каталоги
удалены; логи, JUnit, `ATTESTATIONS.log`, `CONTROL.log`, `MIXED.log` и `analyze_resources.py` сохранены
локально.

## Вывод

Кандидат `c1a5d8a9` включает sing-box 1.14.9 в регулярную сверку `--reviewed`: аттестации
`RELEASE_TAG` и `BUILD_PROVENANCE` проходят для всех восьми архивов (1.14.3/1.14.5/1.14.7/1.14.9 ×
amd64/arm64), а для 1.14.9 дополнительно подтверждены закреплённые SHA-256 обоих архивов до
аттестаций; `TARGET` 12/12 и `REGRESSION` 160/160 подтверждают поведение и отсутствие регрессий.
Обе группы полных переключений (`CONTROL` с отдельной побайтной копией 1.14.7 и `MIXED` с
1.14.7/1.14.9) прошли два дренажа по 300 с с `FULL_DRAIN=PASS` и корректной очисткой; FD неизменен,
RSS-различия mixed−control в пределах ±0,5 МиБ и без устойчивого роста, повтор не требовался.
Версии Go в ELF — `go1.26.11` у обеих сборок; вопрос применимости исправлений Go 1.26.12 к рабочим
профилям остаётся отдельным критерием смены базы. Гость завершён штатно (`SHUTDOWN=PASS`); рабочий
шлюз не затронут — **`APPLY=SKIPPED`**. Итог приёмки — **`PASS`**.
