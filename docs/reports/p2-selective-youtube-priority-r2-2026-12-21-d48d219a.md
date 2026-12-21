# ThinkCentre · P2 · YouTube через zapret2 при включённом VPN · проверка R2

**Итог — PASS.** В одноразовой VM на кандидате `d48d219a` исходный дефект
родителя воспроизведён: `BASELINE` — 12 passed и ровно один ожидаемый отказ
`test_selective_priority_preserves_scoped_tcp_rules[scope1]` (`StopIteration`);
`scope0` и шесть случаев портов подписки прошли. На R2 `TARGET` — **15/15**
(включая два новых случая `test_selective_controller_preserves_scoped_inbounds_on_fallback`
и все прежние), `ROUTES` — **217/217**, `CARRIER` — **10/10**, `PRIORITIES`
— 7/7, `DAEMON` — 4/4, `API` — 3/3, `QT` — 4/4; `AUDIT` — RC=0,
`AUDIT=PASS REPRODUCED=1 CONTROLS=12 TARGET=15 ROUTES=217 CARRIER=10`,
`JUNIT_OK=1`. `PIN`, `IMAGE`, `PACKAGES`, `OFFLINE_GUEST`, `ENVIRONMENT`,
`CLEANUP`, `SHUTDOWN` — PASS. **Итог — PASS.** `HOST_SUDO`,
`PRIORITY_CHANGE`, `HOST_READY`, `HOST_RELOAD`, `APPLY` — `SKIPPED`;
перехват/Xray/VPN не запускались, рабочая установка и шлюз не затрагивались;
`SYSTEMD_RELOAD_PENDING` остаётся за владельцем. Проверка не подтверждает
воспроизведение видео или состояние рабочего шлюза; обновление плана остаётся
за разработчиком.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-selective-youtube-priority-r2-2026-12-21-d48d219a` |
| SHA ТЗ (коммит карточки и бандла) | `3d388ead4bc56162145f467f0d3e46968020c2f1` |
| Кандидат | `d48d219a000af5a0d30f029aadd88ded966073be` |
| Родитель | `0d8bea79fe6a044c37eacc58cd86f59d5e640398` |
| Отчёт и ТЗ родителя | `9f149f6f0c50ff4de0ed8247d6c8aabf2ab3c92f` (MD `fa6d6f1b78b0f34abf4c108f566795e4d2bd52566792d0491df2480f40f12ceb`, JSON `e4d92874eae11eb8b57e20576e65039761be60a2c39435474b9734fb9ee1c4ed`) и `df485343b4b55a9903bbd880d53e35d597e5c44d` |
| Ветка и SHA-256 бандла | `refs/heads/codex/selective-youtube-priority-r2-20261221`; `f32a3bdb2a5ba216c1525e7fc88e567d15cc4b02d27eb4101c90d75e2a20605d` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `28cf069e7fa42a380e4c0b88a18a22fbd47a55a298c88e1f58b9ac2ae239ff12`; изменены 3 файла: `src/xgw/generator/builder.py`, `tests/test_freepool_traffic.py`, `tests/test_zapret2.py` |
| SHA-256 parent.tar | `74cd56f487d144372e66c88f229ba03a42e476f95e70a06ccea6c8a866e7cbb5` |
| SHA-256 `sources.sha256` | `38513a447decd92ba42cac33626d428b45076d47a9ddd9d42f2180c3f74ccec3` |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM (итоговый прогон) | 21:27:38–21:29:37Z (1 мин 59 с; старт гостя 21:28:02Z); первый прогон 21:24:13–21:26:21Z (2 мин 08 с) |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; отчёт родителя `9f149f6f…` и его ТЗ, отчёт `e97095b7…` в истории; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `0d8bea79…`; изменены ровно 3 файла; SHA-256 кандидата/родителя, `candidate.tar`, `parent.tar`, `unit-qt-environment.txt`, `sources.sha256`, принятого qcow2 и Qt-кеша совпали; оверлей создан из Qt-кеша |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш сверены до/после; гость с `-nic none` (только `lo`), вход `readonly=on` и `ro,noatime`; `qemu-img check` итогового оверлея — 0 ошибок (0,82 % allocated, 15,64 % fragmented, end offset 176 291 840) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевого адаптера в госте нет |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt` (сравнение в блоке карточки прошло) |
| `BASELINE` | **PASS (ожидаемый контроль)** | на родителе `0d8bea79`: 13 случаев — **12 passed, 1 failed** (5,72 с), RC=1; единственный отказ — `test_selective_priority_preserves_scoped_tcp_rules[scope1]`, `tests/test_zapret2.py:150`, `StopIteration`; `scope0` и все шесть случаев портов подписки (`single`, `inside`, `lower`, `upper`, `other-ports`, `no-ports`) прошли. Отказ тот же, что в отчёте `9f149f6f`, и не является отказом кандидата |
| `TARGET` | **PASS** | **15 passed, 0 failed, 0 errors, 0 skipped** (5,49 с), RC=0; включая `BASELINE`-набор и два новых случая `test_selective_controller_preserves_scoped_inbounds_on_fallback[http]` / `[both]`; прежний `scope1` теперь проходит |
| `ROUTES` | **PASS** | **217 passed, 0 failed/errors/skipped** (15,18 с), RC=0; включает 15 целевых случаев; одиночный 443 и границы диапазонов, pool/block и отсутствие общего выхода подписки |
| `CARRIER` | **PASS** | **10 passed**, 0 failed/errors/skipped (3,42 с), RC=0; девять вариантов правила и сверка режима демоном/диагностикой; неполные/лишние/повторные/чужие/ограниченные входы исключают совпадение |
| `PRIORITIES` | **PASS** | **7 passed**, 0 failed/errors/skipped (6,01 с), RC=0; правила устройств, выбор медиасервера, режим всего пула, отсутствие подходящего сервера |
| `DAEMON` | **PASS** | **4 passed**, 0 failed/errors/skipped (19,65 с), RC=0; потеря обработчика, истечение допуска, две реакции на перезагрузку |
| `API` | **PASS** | **3 passed**, 0 failed/errors/skipped (6,17 с), RC=0; бюджет, ревизия, origin |
| `QT` | **PASS** | **4 passed**, 0 failed/errors/skipped (6,22 с), RC=0; основное действие `selective` и обе темы |
| `AUDIT` | **PASS** | `AUDIT RC=0`, `JUNIT_OK=1`; `AUDIT=PASS REPRODUCED=1 CONTROLS=12 TARGET=15 ROUTES=217 CARRIER=10`; сверены 8 XML, коды и состав тестов; `JUNIT_OK` — из блока карточки, не из прежнего ошибочного поля |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; все проверенные процессы (`pytest`, `test_zapret2`, `test_generator`, `test_freepool_traffic`, `test_daemon`, `test_panel`, `test_gui_qt`, `test_vpn_ui_dashboard`, `Xvfb`, `xvfb-run`, `dbus-run-session`) — 0; `INPUTS_AFTER_RC=0`, `BOOT_ID_SAME=1`, `XGW_ABSENT=1`; признаков установки XGW нет |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; `serial.log` SHA-256 `7780ac1728a62e5bf105c2d390f7d755202adbb001459ef3713f88d4a8f2e2cc` |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, процессам, журналам и настройкам на хосте не выполнялись |
| `APPLY` | **SKIPPED** | перехват не включался, реальные обработчики/Xray/VPN не запускались, XGW не устанавливался; сборка, выпуск, слияние и рабочее обновление не выполнялись |

## Воспроизведение дефекта и исправление R2

На родителе `0d8bea79` подтверждён ровно один ожидаемый отказ
`test_selective_priority_preserves_scoped_tcp_rules[scope1]` (`StopIteration`,
`tests/test_zapret2.py:150`): правило с `inboundTag:["http-in"]` и
`balancerTag:"auto"` ошибочно включало признак «весь дом через пул», поэтому
`z.patch` не добавлял правило `outboundTag == xgw-zapret2`. Остальные 12
случаев `BASELINE` (включая `scope0` и все шесть случаев портов подписки)
прошли. На R2 `builder.applied_whole` требует общего правила для двух
служебных входов без дополнительных ограничений; `TARGET` проходит 15/15,
включая прежний `scope1` и два новых случая
`test_selective_controller_preserves_scoped_inbounds_on_fallback[http|both]`;
`ROUTES` 217/217, `CARRIER` 10/10. `TARGET` входит в `ROUTES` и отдельно как
независимый набор не суммируется.

## Замечание об обвязке

Первый прогон R2 (21:24:13–21:26:21Z) **по всем проверкам карточки прошёл**:
`TARGET RC=0`, `ROUTES RC=0`, `CARRIER RC=0`, `AUDIT RC=0`,
`AUDIT=PASS REPRODUCED=1 CONTROLS=12 TARGET=15 ROUTES=217 CARRIER=10`,
`CARD_JUNIT_OK=1`, `AUDIT_MARKER=1`. Наш дополнительный самопроверочный
JUnit-скрипт ошибочно выставил `JUNIT_OK=0`, потому что искал `StopIteration`
в `message`/`text` элемента `testcase`, а не вложенного `failure`; из-за этого
общий `GUEST_CHECK_RC` первого прогона был 1. Первый прогон и его свидетельства
сохранены локально отдельно. Проверка исправлена (читается вложенный
`failure`), создан свежий оверлей и новый share, тот же кандидат и те же входы
перезапущены; итоговый прогон дал `JUNIT_OK=1` и `GUEST_CHECK_RC=0`. `SYSTEM`
и отдельные фазы карточки между прогонами не менялись; код кандидата не
менялся.

## JUnit, журналы и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `BASELINE/junit.xml` | 13 случаев: 12 passed, 1 expected failed | `e308bffd1c2d27390b4b773747ef105f017b74d902fe6d1c7fd92bba193f81d0` |
| `TARGET/junit.xml` | 15/15 passed | `0ed02e8b3ee4d99b468f58bfe526cc6fb3fb16ebebe555c4501215612c9450e2` |
| `ROUTES/junit.xml` | 217/217 passed | `dbd02d347e6752afeea8ca194943b5ff1fc01c68daef717c298f68b36a3546f6` |
| `CARRIER/junit.xml` | 10/10 passed | `1bf05d2196b02796fdecc3ede7bf382f307281bc816999b8b5ae5f23f5b92d8a` |
| `PRIORITIES/junit.xml` | 7/7 passed | `55e8edbb9e8efbc9ed29cac366a3fbcedca6319c9e42b69cd5b163226a020039` |
| `DAEMON/junit.xml` | 4/4 passed | `de6732ab8289c145672d87018ae22b6d8f4d5d0f009e5f78c5e24a0cd2cc6751` |
| `API/junit.xml` | 3/3 passed | `4619e237360cdf483d0912859b14a68eb9236d90e0dfb5ae45896defb7a6e1b9` |
| `QT/junit.xml` | 4/4 passed | `0ffeeda403cf53126e1fe7afb9fecfa724165764c65c30c08401594426d9c783` |
| `BASELINE/run.log` | 1 failed, 12 passed in 5.72s | `60cf6ca6482590e8df39963bc91493b9bbbf15a96998324cfe1e02d051b045cc` |
| `TARGET/run.log` | 15 passed in 5.49s | `7200a78563f79254e9fd04e50655380ec4e41139d9734a18796c53da22e366bc` |
| `ROUTES/run.log` | 217 passed in 15.18s | `7d1b4e76fa8226ef05dd75b01e1097370fc70b09fbe7962a9e29fd8d44d26764` |
| `CARRIER/run.log` | 10 passed in 3.42s | `f9ed1993f233f4843555beeca7c938483769c4fc796b2d66d6ee3150293076f1` |
| `audit.log` | `AUDIT=PASS …` | `9ce33d052272ac2937fac77ffd08e756f7ff54fc82f5434176f9d1ee3627e5ce` |
| `JUNIT-AUDIT.log` | `JUNIT_AUDIT=PASS`, `JUNIT_OK=1` | `020918804f10734e76878b28219b1c62c2b0cc1463c2d57ac2fbcb3d8e6e5bc8` |
| `rc.log` | BASELINE=1 (ожидаемо), остальные 0; `AUDIT_RC=0` | `29aca9cedd81151b9feae653ffd85cb962b0e544923d141ea38c958adff182de` |
| `card-BC.log` / `cleanup.log` | — | `7adedc9ec93c8f93a106dd35692eb987677e552dd0419bc7d3dfa75e93d5507e` / `eb90b70c2dbf30c17e441dda5bc041bcfdedf4af2110c0ac6eb421e639875268` |
| `serial.log` (итоговый) / `SHUTDOWN.json` | — | `7780ac1728a62e5bf105c2d390f7d755202adbb001459ef3713f88d4a8f2e2cc` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |

## Изоляция, сохранность и выключение

Гость запущен с `-nic none` (только `lo`), входной диск — `readonly=on` и
`ro,noatime`; реальные обращения к YouTube, VPN, оператору и внешним сервисам
не выполнялись, реальные обработчики/Xray/VPN не запускались. Входные суммы
сверены после опыта (`INPUTS_AFTER_RC=0`); принятый qcow2, Qt-кеш, архивы и
сохранённый JUnit `4cc38821…` не изменились; `boot_id` до/после совпал
(значение не публикуется). Рабочий каталог удалён, процессов и временных
каталогов нет, XGW не установлен. JUnit, журналы, `audit.log`, `rc.log` и
исходники сохранены локально; временные диски, seed, оверлеи и pin-каталог
удалены. Конфигурации, URL проб, сырые журналы, XML и локальные пути в отчёт
не включены. На хосте `sudo`, `renice`/`chrt`, команды systemd и обращения к
рабочему шлюзу не выполнялись.

## Вывод

**Итог — PASS.** Дефект `0d8bea79` воспроизведён на родителе ровно одним
ожидаемым отказом `test_selective_priority_preserves_scoped_tcp_rules[scope1]`
(`StopIteration`) при 12 положительных контролях. На R2 `TARGET` 15/15,
`ROUTES` 217/217, `CARRIER` 10/10, `PRIORITIES` 7/7, `DAEMON` 4/4, `API` 3/3,
`QT` 4/4; `AUDIT=PASS REPRODUCED=1 CONTROLS=12 TARGET=15 ROUTES=217 CARRIER=10`,
`JUNIT_OK=1`; `IMAGE`, `CLEANUP`, `SHUTDOWN` — PASS. Первый прогон R2 прошёл
все проверки карточки, но наш дополнительный JUnit-самоконтроль дал ложный
отрицательный результат из-за чтения `message` у `testcase` вместо `failure`;
обвязка исправлена, свежий оверлей перезапущен, итог — PASS. `HOST_SUDO`,
`PRIORITY_CHANGE`, `HOST_READY`, `HOST_RELOAD`, `APPLY` — SKIPPED; рабочая
установка и слияние не выполнялись, `SYSTEMD_RELOAD_PENDING` остаётся за
владельцем.
