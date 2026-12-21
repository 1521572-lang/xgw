# ThinkCentre · P1 · Повтор REGRESSION FreePool

**Итог: PASS.** В одноразовой Ubuntu 24.04 LTS VM на том же кандидате `bcb802ca`
`REGRESSION` прошёл **9/9 passed, 0 failed, 0 errors, 0 skipped** за 10,64 с;
`qemu-img` доступен и в госте, и в окружении тестового процесса. Отсутствие
`qemu-img` в принятом Qt-кеше (первый результат P1: 4 passed, 5 skipped
`qemu-img is required`) устранено **отдельным гостевым образом**: в свежий
оверлей установлены из Ubuntu-архива `qemu-utils 1:8.2.2+ds-0ubuntu1.20` и
`liburing2 2.5-1build1`; исходный кеш не менялся. Новый образ —
`685051da70da6ff59364f038f74c515f2315e93367298a83747bbb822576be13`
(58 982 400 байт), инвентарь —
`8970b403e4ed8654435da6ddd60aface5829f885d0a223fcbd6d1e3cddc733b5`.
`PIN`, `GUEST_TOOLCHAIN`, `REGRESSION`, `CLEANUP`, `SHUTDOWN` — PASS.
Кандидат, архив `8d80e276…` и прежние архивы не менялись; `HOST_SUDO`,
`PRIORITY_CHANGE`, `HOST_RELOAD`, `APPLY` — `SKIPPED`; рабочий шлюз, службы,
секреты и прежние архивы не затрагивались; `SYSTEMD_RELOAD_PENDING` остаётся
на владельце. Задание ручное до регистрации рецептуры и подписанной карточки.

| Поле | Значение |
| --- | --- |
| ID | `p1-freepool-web-regression-recheck-2026-12-21-bcb802ca` |
| Кандидат | `bcb802ca4678ee87d10c05cf91ba3ee2e4a75764` |
| Родитель | `09a60efbe699b73be3785b60a2a52d975f04055b` |
| SHA ТЗ | `c39bd689f81a98f32b2fd6b2cfc9649752d19473` |
| SHA бандла | `f08d8a8b62fa61d0f6df9a794361ebdcfd12d39354fffef4c8fc57c7ee419cf2`; `bundle verify` OK, `list-heads` = кандидат, SHA-256 совпал |
| candidate.tar | `e7a2fe6429a09a8542834f6e3b3811889e781fbed258cd9d8f3bafd8616595c9` |
| Поставка | `8d80e276da5feee05e113bf67421fa7fbede82b42c98268d7ecc66d0abc59389` |
| Исходный Noble qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — не менялся |
| Qt-кеш | `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялся |
| Новый гостевой образ | `685051da70da6ff59364f038f74c515f2315e93367298a83747bbb822576be13`, 58 982 400 байт; создан из свежего оверлея Qt-кеша; сохранён локально отдельно |
| Инвентарь нового образа | `8970b403e4ed8654435da6ddd60aface5829f885d0a223fcbd6d1e3cddc733b5`; `dpkg-query -W` 961 пакет; относительно `unit-qt-environment.txt` добавлены/изменены только `qemu-utils` `1:8.2.2+ds-0ubuntu1.20` и `liburing2` `2.5-1build1`, удалённых нет; в тестовом госте тот же инвентарь |
| Пакеты из разрешённого источника | Ubuntu archive: `qemu-utils_1%3a8.2.2+ds-0ubuntu1.20_amd64.deb` `38bed91d5a7f8b1f007234bf49e0c855bbb3d72a778a76feca93da0cb3ce32d5`; `liburing2_2.5-1build1_amd64.deb` `c2aef62accee92a06263c3ad4ef46132c13e409b54296c44792a20491830a7b0`; скачаны обычным пользователем на хосте, установлены только внутри гостя, хост не менялся |
| Версии | хост: Ubuntu 24.04.5 LTS, x86_64, QEMU 8.2.2; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2; `qemu-img 8.2.2 (Debian 1:8.2.2+ds-0ubuntu1.20)`; `qemu-utils 1:8.2.2+ds-0ubuntu1.20`; `liburing2 2.5-1build1`; `boot_id` до/после совпал, значения не публикуются |
| Окна VM | подготовка образа: 18:18:19–18:19:18Z (≈59 с; старт гостя 18:18:39Z); тестовый гость: 18:22:20–18:24:07Z (≈107 с; старт гостя 18:23:17Z) |

## PIN и сохранность

Проверены: SHA-256 бандла и `git bundle verify`/`list-heads` (ветка
`codex/freepool-web-archive-20261221` = `bcb802ca…`), родитель `09a60efb…`,
`candidate.tar` `e7a2fe64…`, поставка `8d80e276…`, принятый qcow2, Qt-кеш и
его инвентарь. Все SHA совпали, исходники и кеши не менялись. Первый отчёт P1
(`3438f464…`) подтвердил сборки, дельты, `PACKED_NODE` 66/66, `TARGET` 29/29,
`BUILD_CONTRACT` 33/33, `PACKED_PANEL` 18/18 и браузеры; в нём `REGRESSION`
был 4 passed + 5 skipped из-за отсутствия `qemu-img`. Эти фазы не повторялись.

## GUEST_TOOLCHAIN: новый образ с qemu-utils

Из принятого Qt-кеша создан новый оверлей. В него внутри гостя установлены
`liburing2 2.5-1build1` и `qemu-utils 1:8.2.2+ds-0ubuntu1.20` из `.deb`
Ubuntu-архива (без сети внутри гостя: пакеты переданы через входной диск).
`dpkg -i` завершился RC=0; `qemu-img` — `/usr/bin/qemu-img`, версия
`8.2.2 (Debian 1:8.2.2+ds-0ubuntu1.20)`; от имени обычного пользователя
выполнена функциональная проба `qemu-img create/info` (1 MiB qcow2, 196 KiB).
Полный инвентарь после установки — `inventory.txt`, SHA-256
`8970b403…`; сравнение с принятым `unit-qt-environment.txt`: добавлены только
`qemu-utils` и `liburing2`, удалённых пакетов 0. Образ после подготовки
проверен `qemu-img check` (0 ошибок) и получил SHA-256 `685051da…`; он
сохранён отдельно. Исходный Qt-кеш и принятый Noble qcow2 не изменялись.

## REGRESSION: 9/9

Тестовый гость запущен на новом одноразовом оверлее, опирающемся на
подготовленный образ; вход `candidate.tar` смонтирован `ro,noatime`, сеть —
только `lo`. Перед pytest проверено: `GUEST_WHICH_QEMU_IMG=/usr/bin/qemu-img`,
`TEST_PROCESS_QEMU_IMG=/usr/bin/qemu-img`,
`TEST_PROCESS_VERSION=qemu-img version 8.2.2 (Debian 1:8.2.2+ds-0ubuntu1.20)`,
`GUEST_QEMU_UTILS=1:8.2.2+ds-0ubuntu1.20`, `GUEST_LIBURING2=2.5-1build1`
(`GUEST_TOOLCHAIN_RC=0`). Выполнена команда REGRESSION из раздела проверки
панели исходного ТЗ:

```text
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=.:src:tests
pytest -o addopts= -p no:cacheprovider -ra \
  --junitxml=REGRESSION.xml \
  tests/test_noble_browser_image.py tests/test_noble_vm_shutdown.py
```

Результат: **9 passed in 10.64s**, RC=0, 0 failed/errors/skipped;
`tests/test_noble_browser_image.py` — 5 passed, `tests/test_noble_vm_shutdown.py`
— 4 passed. JUnit: `JUNIT REGRESSION TOTAL=9 PASSED=9 FAILED=0 SKIPPED=0
EXPECTED=9 PASS`, `REGRESSION_AUDIT=PASS`, `AUDIT RC=0`. `REGRESSION.xml` SHA-256
`f1b9270451d8ffcfc6d8fa74ae18b0018a9a24950ff46902ae28aa591bd80d7b`,
`REGRESSION.log` `581df49793a05cd341ab86710c000808b29fb368a9ae4b4377f7b00545c1875c`,
`REGRESSION-AUDIT.log` `eee5cb0a60c4a826ac89a25e53ab8efffedfe4762a764d29fa6f258723036039`.
Дефектов кандидата не выявлено.

### Первые результаты и их причины

1. **Первый результат P1 (до recheck)**: 4 passed, 5 skipped, причина
`qemu-img is required` — в принятом Qt-кеше не было `qemu-img`; это
исправлено отдельным гостевым образом, исходный кеш не менялся.
2. **Первая попытка recheck**: тестовый гость с `qemu-img` собрал 2 ошибки
`ModuleNotFoundError: No module named 'docs'`, потому что в нашей обвязке
recheck были пропущены `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` и
`PYTHONPATH=.:src:tests` (не экспортированы перед pytest). Это дефект обвязки,
а не кандидата. Свидетельства сохранены отдельно (`recheck-run1`): серийный
журнал `aaffd9f7…`, `REGRESSION.xml` `811f46fd…`, `REGRESSION.log`
`30cc66f6…`. Обвязка исправлена, тестовый гость перезапущен на новом
одноразовом оверлее, опирающемся на тот же подготовленный образ; итог — 9/9
PASS. Подготовленный образ при этом не менялся (`685051da…` до и после).

## CLEANUP и SHUTDOWN

Подготовительный гость выключен штатно (`POWEROFF_RC=0`), `qemu-img check`
нового образа — 0 ошибок (0,27 % allocated, 19,21 % fragmented, end offset
58 982 400). Тестовый гость выключен одним `sudo -n systemctl poweroff`
(`POWEROFF_RC=0`), QEMU завершился штатно; `qemu-img check` тестового
оверлея — 0 ошибок (0,41 % allocated, 16,92 % fragmented, end offset
88 866 816); помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`,
`qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0. Рабочий
каталог тестового гостя удалён (`WORKDIR_REMOVED=1`), временных каталогов 0,
процессов pytest/Xvfb/xvfb-run/dbus 0, `CLEANUP=PASS`; `INPUTS_AFTER_RC=0`,
`BOOT_ID_SAME=1`, `XGW_ABSENT=1`; признаков установки XGW нет. Временные
диски, seed-ISO, оверлей тестового гостя, входной диск и распакованные
каталоги удалены; подготовленный образ `qemu-utils-guest.qcow2`, пакеты,
JUnit, журналы, инвентарь и `SHA-256` сохранены локально. На хосте не
выполнялись `sudo`, `renice`/`chrt`, `systemctl`, установка, слияние, тег,
выпуск и внешние пробы; `HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`,
`HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`. Рабочий шлюз, службы, секреты и
прежние архивы не затрагивались.

## SHA-256 журналов и свидетельств

- Подготовка: `serial-prep.log` `80b74b0dd52b6e5a0992e7d8dd2debfd8c1b9eeb71d34293deed12367e843dd3`;
  `IMAGE-CHECK-prep.log` `f0a3f68cc73cadf69112874705a3986390b97ff515d1a86e6819f2f415a4e29b`;
  `inventory.txt` `8970b403e4ed8654435da6ddd60aface5829f885d0a223fcbd6d1e3cddc733b5`;
  новые `.deb`: `38bed91d…` (qemu-utils), `c2aef62a…` (liburing2);
  новый образ `685051da70da6ff59364f038f74c515f2315e93367298a83747bbb822576be13`.
- Тестовый гость: `serial-test.log` `a4989cef01fe65a38a50764997db0bffb3cfb0897bf0f7ab2b7e1336f3bd3bcd`;
  `IMAGE-CHECK-test.log` `4bc07b5ef16762aae915a1906bbe9cddb49f934d3a475b8d888f2a74e3df6f1b`;
  `SHUTDOWN-test.json` `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305`;
  `REGRESSION.xml` `f1b9270451d8ffcfc6d8fa74ae18b0018a9a24950ff46902ae28aa591bd80d7b`;
  `REGRESSION.log` `581df49793a05cd341ab86710c000808b29fb368a9ae4b4377f7b00545c1875c`;
  `REGRESSION-AUDIT.log` `eee5cb0a60c4a826ac89a25e53ab8efffedfe4762a764d29fa6f258723036039`;
  `GUEST-TOOLCHAIN.log` `9de755d473fdc3e6b88d84d8b14e2953c9a75c2330832559f8581eb9f6c57746`;
  `cleanup.log` `9f3cd483570a7b90129e29f3cd55dd0cf79d1954f0bbd9419089c5b17103c159`;
  `INVENTORY-test.txt` `8970b403…`.
- Первая попытка recheck (`recheck-run1`): `serial-test.log` `aaffd9f7…`,
  `REGRESSION.xml` `811f46fd…`, `REGRESSION.log` `30cc66f6…`.
- Входы: `candidate.tar` `e7a2fe6429a09a8542834f6e3b3811889e781fbed258cd9d8f3bafd8616595c9`;
  поставка `8d80e276…`; бандл `f08d8a8b…`.

## Вывод

**Итог — PASS.** На новом отдельном образе с `qemu-utils` (исходный Qt-кеш не
менялся) `REGRESSION` прошёл **9/9** без пропусков и ошибок за 10,64 с;
`qemu-img 8.2.2` подтверждён в госте и в окружении тестового процесса. Новый
образ и инвентарь зафиксированы (`685051da…`, `8970b403…`); очистка и штатное
выключение — PASS. Первый результат P1 (5 пропусков из-за отсутствия
`qemu-img`) и первая попытка recheck (ошибка нашей обвязки без `PYTHONPATH`)
раскрыты и сохранены; итоговый прогон выполнен на исправленной обвязке без
изменения кандидата, образа и входов. `APPLY=SKIPPED`,
`HOST_RELOAD=SKIPPED`; рабочий шлюз и прежние архивы не тронуты; решение
`SYSTEMD_RELOAD_PENDING` остаётся за владельцем. После PASS разработчик может
назначить системную репетицию обновления и отката в VM на проверенном архиве.
