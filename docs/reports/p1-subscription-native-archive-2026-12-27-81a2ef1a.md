# ThinkCentre · P1 · Нативная сборка и архивы подписок в изолированной Ubuntu 24.04

**Итог: PASS — нативная сборка воспроизводит принятые архивы побайтно.**
Контрольная сборка v0.2.0 из исходников `30bff0ad` дала `ae5c6b30…`
(2 210 773 байта); две независимые сборки кандидата `81a2ef1a` дали
одинаковый архив `b555e481…` (2 223 007 байт), совпавший с репетиционным.
`TOOLCHAIN` — `ok=true`, `differences=[]`; `CONTRACTS` — 33/33;
`AUDIT` — `ok=true`, `reproducible=true`, 766 членов, 33 изменения,
0 отличий каждой сборки от эталона; `CLEANUP`, `MANIFEST` и `SHUTDOWN` —
PASS. Среда сборки воспроизведена в отдельной VM по снимку пакетов
`20261220T150000Z`: `gcc-13 13.3.0-6ubuntu2~24.04.2`, `libc6/libc6-dev/libc-bin
2.39-0ubuntu8.13`; новый образ `native-base.qcow2` запечатан (`9e2d43bc…`).
Полный CI, Qt/браузеры, установка XGW, перезагрузка служб и публикация
бинарников не выполнялись.

`UI_MANUAL=BLOCKED` (графического сеанса нет); `HOST_SUDO`,
`PRIORITY_CHANGE`, `HOST_READY`, `HOST_RELOAD`, `APPLY` — `SKIPPED`;
`LIVE_RUSTDESK`, `LIVE_YOUTUBE`, `DAY_SELECTIVE` — `NOT_RUN`.
Рабочий шлюз, службы, сеть, маршруты, RustDesk, DNS, конфигурация, БД и
журналы не затрагивались.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-subscription-native-archive-2026-12-27-81a2ef1a` |
| SHA ТЗ / SHA-256 карточки | `20927c67b2133a0d0202b8c129c40c1bcae69684` / `e7902785d79a32dd743c7ec2c2760d2d7a5a9914f7ed5d5d5331eedfe73ff743` |
| Кандидат / родитель | `81a2ef1a7190e353cc3f2bb217151b85a967645b` / `9d1ceeeac464ddfdf30c44f74f78cca138a9866b` |
| Ветка и SHA-256 бандла | `refs/heads/codex/subscription-native-archive-20261227`; `0dd8473c75b8616ee976611beb62e0d987845a30abeb0c36ced80dd9d4bd19ab` |
| `candidate.tar` SHA-256 | `20c4c1d4c57c82f18949f4bf73aba2a6951f040a861fffaab079ed64714f3c4a` |
| `parent.tar` SHA-256 | `03ed7b9ede67da12d583dca5271c61d3425e854e09e3e0dcf613fb9071163139` |
| Контрольный источник / архив | `30bff0adb238e87b833bdc267fc7cb5741235d5e`; `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773 байта) |
| Репетиционный архив | `b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e` (2 223 007 байт) |
| Предыдущий отчёт / ТЗ | `b8a2beadb5326f18dd89c02ab60a5f018ce02f00` / `83c149f07ec62c607a0e8e08f70adc9ea2800ee2`; MD `92956382…`, JSON `318a0ea7…` — сверены |
| `PRIOR_SOURCES` / `PRIOR_LOCAL` | `d6ad5cebb1c84a20b43d70cbe942ad1c4a21665893f5044fea464418b1769333` / `PASS` (сохранённый `sources.sha256` предыдущего прогона совпал с восстановленным манифестом) |
| Поставка / TREE | `TREE=PASS`, 710/710, `changed=[]`; история `1/8/52`; `TREE.json` `43c84fed…`; `identity.json` `3ec44724…`; helper-файлов 2 (`772bb013…`), поставка и `packaging/third_party` не менялись |
| Изменённые файлы | `docs/helpers/release_native_audit.py`, `tests/test_release_native_audit.py` (`parent..code`); прочие изменения относительно `30bff0ad` — поставка из предыдущих этапов |
| Целевые ветки | `main` и `integration/proton-ui-20261211` = `30bff0adb238e87b833bdc267fc7cb5741235d5e` (`MATCH`) |
| Входы (6 файлов) | `sources.sha256` `04eb6e44…`; `candidate.tar` `20c4c1d4…`, `control.tar` `e664a2ea…`, `baseline.tar.gz` `ae5c6b30…`, `rehearsal.tar.gz` `b555e481…`, `names` `d184065e…`, `previous.json` `318a0ea7…` |
| Предыдущая опечатка | В MD и `inputs.files["candidate.tar"]` отчёта `b8a2bead` было пропущено `ca` в `03ed7b9e…dca527…`; верхнее поле отчёта и `sources.sha256` имеют полное значение; в этом отчёте `inputs.files` взят из фактического `sources.sha256` и полон |
| Снимок и версии | снапшот `20261220T150000Z`; до: libc `2.39-0ubuntu8.9`, gcc-13 `13.3.0-6ubuntu2~24.04.1`; после: libc6/libc6-dev/libc-bin `2.39-0ubuntu8.13`, gcc-13 `13.3.0-6ubuntu2~24.04.2`; `cc (Ubuntu 13.3.0-6ubuntu2~24.04.2) 13.3.0`, GNU ld `2.42`, Python `3.12.3`, `base-files 13ubuntu10.5` |
| Принятая база / новый кеш | база `b87f0ac5…` не изменена; `native-base.qcow2` `9e2d43bcd8d7648729752fa2e624312f5fbc984e918f64df62f88b3a372087e6` (6,4 ГБ); `native-base.json` `90413a232ef846f762700cb37c219416b306df8fce62ce27b1c60a629d495e19`; подготовленный образ `054df8a5…`; `seal.json`/`cache.sha256` `90413a23…` / `e4d4378e…` |
| Окно подготовительной VM | `2026-12-27T07:07:34Z`–`07:14:12Z` (398 с), `QEMU_RC=0`, выключение `PASS` |
| Окно нативной VM | `2026-12-27T07:21:16Z`–`07:26:14Z` (298 с), `QEMU_RC=0`, выключение `PASS`; гость `07:22:47Z`–`07:26:03Z` |
| Время отчёта | `started_at_utc=2026-12-27T07:05:49Z`, `finished_at_utc=2026-12-27T07:29:56Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | 41 с; `task^=b8a2bead`, `b8a2bead^^=83c149f0`, `prior^=0b408c79`; SHA карточки/бандла, tar-суммы, `parent=9d1ceeea`; `parent..code` = ровно 2 helper/тест-файла; полный `parent.tar` `03ed7b9e…dca527…`; `TREE=PASS` (4 с); `PRIOR_LOCAL=PASS`; `PIN=PASS` |
| `TREE` | **PASS** | `TREE=PASS FILES=710 CHANGED=0`; `ok=true`, `accepted=parent`, 710/710; история `1/8/52` |
| `TARGET_HEADS` | **MATCH** | обе ветки `30bff0ad…`; движения нет |
| `CONTRACTS` | **PASS** | **33/33** passed, 0 skipped (2,64 с): 16 проверок нового аудита + 17 проверок сравнения архивов; `CONTRACTS RC=0`; `contracts.xml` `7664e986…` |
| `PREPARE` | **PASS** | 398 с; снапшот `20261220T150000Z` доступен; `apt update` по подписанным индексам, policy показывает `gcc-13 13.3.0-6ubuntu2~24.04.2` и libc `2.39-0ubuntu8.13`; симуляция без `Remv`/`will be DOWNGRADED`; установлены точные версии; `cc`, GNU ld 2.42, Python 3.12.3; `PREPARE=PASS`, `PREP_SCRIPT_RC=0` |
| `PREP_SHUTDOWN` | **PASS** | `QEMU_RC=0`, `qemu-img check` 0, `guest_power_down=true`, IO ошибок 0/0, `reboot: Power down`; выход `07:14:12Z`; `PREP-SHUTDOWN.json` PASS |
| `SEAL` | **PASS** | `seal_image`: принятая база `b87f0ac5…` и prepared `054df8a5…` не изменены; новый `native-base.qcow2` `9e2d43bc…` и запись `90413a23…` в частном каталоге (0400); `source`-запись `snapshot=20261220T150000Z`; оверлей `native` создан |
| `OFFLINE_GUEST` | **PASS** | гость без сети (`-nic none`, только `lo`), без установки XGW; `OFFLINE_GUEST RC=0`; версии `gcc-13`/libc подтверждены до сборки; `before.txt=after.txt` |
| `TOOLCHAIN` | **PASS** | `ok=true`, `differences=[]`; компилятор `cc (Ubuntu 13.3.0-6ubuntu2~24.04.2) 13.3.0`; установленные пакеты совпали с эталонным манифестом v0.2.0: `gcc-13 13.3.0-6ubuntu2~24.04.2`, `libc6/libc6-dev/libc-bin 2.39-0ubuntu8.13`, `liblua5.4-0 5.4.6-3build2`, `libmnl0 1.0.5-2build1`, `libnetfilter-queue1 1.0.5-4build1`, `libnfnetlink0 1.0.2-2build1`, `zlib1g 1:1.3.dfsg-3.1ubuntu2.3`; `release=Ubuntu 24.04.5 LTS` |
| `CONTROL` | **PASS** | 56 с; `RC=0`; фактический запуск `cc … -std=gnu99 -Os -flto=auto -ffunction-sections -fdata-sections -I<lua5.4-include> -Wno-alloc-size-larger-than -fPIE -o nfqws2 *.c crypto/*.c -llua5.4 -lz -lnetfilter_queue -lnfnetlink -lmnl -lm -flto=auto -Wl,--gc-sections -pie`; `self-built version Dec 13 2026 13:33:58`; `command line parameters verified`; архив `ae5c6b30…`, 2 210 773 байта; `control-CHECKSUM RC=0` |
| `FIRST` | **PASS** | 59 с; `RC=0`; тот же фактический вызов `cc`; архив `b555e481…`, 2 223 007 байт; `first-CHECKSUM RC=0` |
| `SECOND` | **PASS** | 49 с; `RC=0`; тот же фактический вызов `cc`; архив `b555e481…`, 2 223 007 байт; `second-CHECKSUM RC=0` |
| Сверки сумм | **PASS** | `control`/`first`/`second` sidecar `.sha256` проверены до копирования; имена в sidecar канонические, копии в результатах — `control.tar.gz`, `first.tar.gz`, `second.tar.gz`; размеры совпали |
| `CONTROL_REFERENCE` | **PASS** | `cmp` control ↔ baseline: `RC=0` |
| `REPRODUCIBLE` | **PASS** | `cmp` first ↔ second: `RC=0` (побайтно) |
| `FIRST_REFERENCE` | **PASS** | `cmp` first ↔ rehearsal `b555e481…`: `RC=0` |
| `SECOND_REFERENCE` | **PASS** | `cmp` second ↔ rehearsal `b555e481…`: `RC=0` |
| `AUDIT` | **PASS** | `AUDIT RC=0`; `ok=true`, `reproducible=true`, `reference_members=766`, `reference_changes=33`; у control/first/second: `sidecar_ok=true`, `same_order=true`, `changed_members=0`, `changed_outside_bundle=0`, `binary_changed=false`, `manifest_changed=false`, `manifest_fields=[]`, `package_differences=[]`, `extra_packages=0`; SHA и размеры как выше; `binary_sha256` всех трёх `44667454…`, `manifest_sha256` `cdda1a17…` |
| `CLEANUP` | **PASS** | `CLEANUP RC=0`; `before.txt=after.txt` (пакеты не менялись при сборке); netns `ns-before/ns-after` пусты; временная установка XGW отсутствует; идентификатор загрузки не менялся; 6 входов OK; `cleanup.log` `22b74e7f…` |
| `MANIFEST` | **PASS** | `results.sha256` — 23 файла, SHA-256 `8d2d31c2defd42b6fc10b80d33e896867530510f332fefbde5b597b505a1ab5d`; гость `MANIFEST RC=0`, хостовая проверка всех записей — OK; после манифеста записей в каталог не было |
| `SHUTDOWN` | **PASS** | `QEMU_RC=0`, `qemu-img check` 0, `guest_power_down=true`, IO ошибок 0/0, `reboot: Power down`; выход `07:26:14Z`; внутренний `poweroff` выполнен, fallback обвязки вернул 1 во время идущего выключения (на итог не влияет) |
| `PRIOR_SOURCES` | **PASS** | `d6ad5cebb1c84a20b43d70cbe942ad1c4a21665893f5044fea464418b1769333`; восстановленный манифест совпал с фактическим `previous.json`/архивами и сохранённым файлом предыдущего отчёта |
| `PRIOR_LOCAL` | **PASS** | сохранённый `sources.sha256` предыдущего прогона (`d6ad5ceb…`) совпал с восстановленным |
| `UI_MANUAL` | **BLOCKED** | графического сеанса в VM нет; визуальный осмотр не выполнялся; автоматические проверки учтены отдельно |
| `ARCHIVE` | **SKIPPED** | архивная VM/упаковка/полный CI не повторялись; нативная сборка и сравнение архивов выполнены в этой задаче |
| `HOST_SUDO` / `PRIORITY_CHANGE` | **SKIPPED** | на хосте `sudo` и изменение приоритетов не выполнялись |
| `HOST_READY` / `HOST_RELOAD` / `APPLY` | **SKIPPED** | рабочий шлюз, systemd, БД, RustDesk и трафик не затрагивались; `SYSTEMD_RELOAD_PENDING` открыт |
| `LIVE_RUSTDESK` / `LIVE_YOUTUBE` / `DAY_SELECTIVE` | **NOT_RUN** | живые проверки не входили в ТЗ |

## Аудит сборок

| Сборка | SHA-256 | Байт | Члены | Sidecar | Порядок | Изменено членов | Вне bundle | Бинарник | Манифест | Поля манифеста | Пакеты | Доп. пакеты |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| control ↔ v0.2.0 | `ae5c6b30…` | 2 210 773 | 766 | OK | same | 0 | 0 | без изменений | без изменений | [] | [] | 0 |
| first ↔ репетиция | `b555e481…` | 2 223 007 | 766 | OK | same | 0 | 0 | без изменений | без изменений | [] | [] | 0 |
| second ↔ репетиция | `b555e481…` | 2 223 007 | 766 | OK | same | 0 | 0 | без изменений | без изменений | [] | [] | 0 |

`reference_members=766`, `reference_changes=33`; `ok=true`, `reproducible=true`.
`binary_sha256` всех трёх: `446674549919979c296f6cc6dbb513c810b93442399d4817820672bfb624ad1d`;
`manifest_sha256`: `cdda1a17377cd2a5a4589bd59a84e603731bf50143dbc089a1c1aeb4c0e3bb30`.

## Примечания

- В обвязке `PIN` до успешного прохождения были исправлены две локальные
  опечатки в ожидаемых строках (полный хеш `parent.tar` и хеш MD предыдущего
  отчёта); входы, старые отчёты и архивы не изменялись, итог `PIN=PASS`.
  Задача/продукт/среда ошибок не дали; `first_error=null`.
- В отчёте `b8a2bead` значение `candidate.tar` в `inputs.files` было с
  пропущенными `ca`; верхнее поле `candidate_tar_sha256` и фактический
  `sources.sha256` полны. Настоящий отчёт строит `inputs.files` из
  фактического файла; старое свидетельство не редактировалось.
- Оба архива и старый отчёт сохранены; кеш `REBUILT` предыдущего этапа не
  изменялся. `native-base.*` — новый самостоятельный кеш; происхождение
  `REBUILT` по снимку, а не подмена старых сумм.

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `pin.log` / `identity.json` / `TREE.json` / `target-heads.txt` | PASS | `08a77861…` / `3ec44724…` / `43c84fed…` / `80eafaf3…` |
| `previous-sources.sha256` / `prior-local.txt` | `d6ad5ceb…` / PASS | `d6ad5ceb…` / `434abfdb…` |
| `contracts.xml` / `contracts.log` | 33/33 / rc0 | `7664e986…` / `612f9117…` |
| `prep-serial.txt` / `prep-policy-versions.txt` / `PREP-SHUTDOWN.json` | PASS | `af00cd12…` / `a7285248…` / `b766c513…` |
| `prepared-native.qcow2` / `native-base.qcow2` / `native-base.json` | REBUILT | `054df8a5…` / `9e2d43bc…` / `90413a23…` |
| `seal.json` / `cache.sha256` / `prepared.sha256` | PASS | `90413a23…` / `e4d4378e…` / `e4ed32a8…` |
| `native-serial.txt` / `native-run-host.txt` / `native-SHUTDOWN.json` | PASS | `16465361…` / `d75789e4…` / `b766c513…` |
| `toolchain.json` / `audit.json` | PASS | `b0a89c75…` / `cccbf317…` |
| `control.log` / `first.log` / `second.log` | PASS | `a7f2ef35…` / `e704f4c0…` / `7d0e097b…` |
| `control-checksum.log` / `first-checksum.log` / `second-checksum.log` | PASS | `e5028079…` / `5093d207…` / `5093d207…` |
| `results.sha256` (23) / `cleanup.log` / `OFFLINE.log` | PASS | `8d2d31c2…` / `22b74e7f…` / `4079db5b…` |

Сырые логи, `toolchain.json`, `audit.json`, архивы control/first/second с
sidecar, `PREP-SHUTDOWN.json`, `contracts.*`, `identity.json`/`TREE.json`,
`native-base.qcow2`/`native-base.json` и подготовленный образ сохранены
локально. В публикацию не включены пути хоста и гостя, идентификаторы
загрузки, адреса, настройки, токены, архивы и образы; в отчёте нет сырых
журналов и XML.

## Вывод

Воспроизведение среды по снимку `20261220T150000Z` подтверждено:
`TOOLCHAIN ok=true`, `differences=[]`. Три нативные сборки прошли с
фактическим вызовом `cc`; control побайтно равен v0.2.0 (`ae5c6b30…`,
2 210 773), first и second побайтно равны друг другу и репетиции
(`b555e481…`, 2 223 007); все четыре `cmp` и аудит — PASS, 766 членов,
33 изменения, без расхождений бинарника/манифеста/пакетов. Очистка,
манифест 23 файлов и штатное выключение — PASS; `UI_MANUAL=BLOCKED`,
архив/хостовые действия — `SKIPPED`, живые проверки — `NOT_RUN`.
