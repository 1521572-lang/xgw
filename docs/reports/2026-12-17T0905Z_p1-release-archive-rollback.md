# ThinkCentre · P1 · Репетиция замены и возврата файлов полного Linux-архива

Проверка совместной замены кода, десяти unit-файлов и комплекта zapret2 1.0.9 с
последующим возвратом сохранённых байтов выполнялась в одноразовой VM Ubuntu 24.04 без
сетевого адаптера, во временном префиксе, с моделированием systemd. Архив принят и
распакован, базовая раскладка установлена (`ARCHIVE=PASS`, `MANIFEST=MATCH FILES=631`), но
репетиция **не прошла**: помощник остановился на этапе замены кода до первого
смоделированного вызова systemctl. Причина — фикстура `runner` в
`release_archive_rollback.py` ожидает только пять команд `systemctl`, тогда как штатный
установщик до них вызывает через тот же `runner` команду
`<python> -I -m compileall -q …`; фикстура отклоняет её с `RuntimeError: Unexpected
installer command`. В результате `SYSTEMD_SEQUENCE`, `UPDATE` и `ROLLBACK` не
подтверждены, `UNITS_CHANGED` и результат проверки SQLite не получены. `REGRESSION`
прошла полностью (112/112), гость выключен штатно, рабочий шлюз не затрагивался. Итог —
**`FAIL`** (первая незавершённая фаза — `SYSTEMD_SEQUENCE`/замена кода); для рабочего шлюза
**`APPLY=SKIPPED`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-archive-rollback-2026-12-17-9da6ccda` |
| SHA ТЗ (коммит публикации карточки) | `18de16784582f131a0771a196aede19f4c9afb05` |
| Предыдущий отчёт очереди | `8cea98768e66f30c991f3b8db7ba3633055da1d4` — `2026-12-17T0830Z_p1-rotation-evidence.md`, входит в ТЗ |
| Кандидат с помощником | `9da6ccda577195b70e8fabb5efa574592eee7dfd` |
| Родитель и предок бандла | `c2d3701c7d6347803fefad51903474a3b518610a` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/release-archive-rollback-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `638f69b0a57a99711591f665485d69da2875a1ef5aed508eb796d63ac1e7622c` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `6826e7b35c5c7865d77c13be65d0c4895b1955350d73bc30aeb0916c0e4d51da` — сверен на хосте и в госте |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` — рабочая базовая ревизия `1914cda32d140b71616a1557dafd83abffc46d3e`; сверен на хосте и в госте |
| SHA-256 release.tar.gz | `f3be3add43b3d3e3db84ec3c9b483ccd07fe3aa4a70176050aa916e7a3d86f3c` — исходный коммит архива `5709e26133742f4f1f1cc59b257eb0d1c7e2f38e`; сверен на хосте и в госте |
| SHA-256 списка изменённых путей | `dc36e1ad3f5cb4ce7d1c0df35e421ca6f78c01a8c72ffd5b9dfb87b98396a3ff` — ровно 2 файла: `docs/helpers/proton_code_rehearsal.py`, `docs/helpers/release_archive_rollback.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, SQLite 3.45.1, PyQt6 6.6.1, Qt 6.4.2; `qemu-img` 8.2.2; `boot_id` `a687bf82-0e7a-480f-b8c8-50465df1a468` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}` и `baseline^{commit}` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей, ровно 2 ожидаемых файла; SHA-256 `candidate.tar`, `baseline.tar`, `release.tar.gz` и `sources.sha256` сверены на хосте и в госте (до и после прогона) |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` одноразовой копии — 0 ошибок, 0,97 % allocated |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; гость без сетевого адаптера (единственный интерфейс — `lo`) |
| `ARCHIVE` | **PASS** | `ARCHIVE=PASS SHA256=f3be3add…` — принятый архив сверен и распакован; базовая раскладка во временном префиксе установлена: `MANIFEST=MATCH FILES=631`; до отказа других строк `UPDATE`/`ROLLBACK` в журнале нет |
| `SYSTEMD_SEQUENCE` | **FAIL (первая незавершённая фаза)** | ожидаемые пять смоделированных вызовов `systemctl` не выполнены (0 из 5): установщик до них вызвал через фикстуру `runner` команду `compileall`, которую фикстура не ожидает; строка `SYSTEMD_SEQUENCE=PASS (simulated)` не напечатана |
| `UPDATE` | **не выполнена** | `UPDATE=PASS` не напечатан; подтверждение 636 файлов, 10 совпадающих unit-файлов и комплекта 1.0.9 не получено; переключение кода не произошло |
| `ROLLBACK` | **не выполнена** | `ROLLBACK=PASS` не напечатан; возврат байтов, проверка `DB=OK`, `OLD_BUNDLE=MATCH`, `NEW_BUNDLE=ABSENT` не выполнялись; `PRAGMA quick_check` не вызывался |
| `REGRESSION` | **PASS** | 112 passed, 0 failed, 0 errors, **0 skipped** за 41,79 с: `test_proton_code_backup` 6, `test_proton_code_live` 72, `test_install_code_readiness` 7, `test_zapret2_bundle` 27; JUnit: 112 тестов, 0 ошибок/пропусков |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU завершился с кодом 0; `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, ошибок диска до/после 0/0, `guest_power_down=true`; выключение заняло около 2 мин 29 с (штатная остановка `unattended-upgrades.service` — около 1 мин 55 с), журнал сохранён, `reboot: Power down` достигнут |
| `APPLY` | **`SKIPPED`** | установочное окно не открывалось; рабочий шлюз только читался и не менялся |

Первая незавершённая фаза — `SYSTEMD_SEQUENCE` (замена кода/симуляция systemd); причина и
наблюдаемое состояние префикса описаны ниже.

## Первая незавершённая фаза: причина и состояние префикса

`ROLLBACK.log` содержит `ARCHIVE=PASS SHA256=f3be3add…` и `MANIFEST=MATCH FILES=631`, после
чего помощник завершился с `REHEARSAL RC=1`. Вложенный вызов REPLACE-скрипта вернул код 1:

- `Installer._code(before_switch=_prepare_code_switch)` вызвал `_install_code` →
  `_replace_code_files`;
- `_replace_code_files` скопировал staging-деревья `.new` и вызвал
  `self.runner([<TEST_PY>, "-I", "-m", "compileall", "-q", "-s", <prefix>/opt/xgw/lib/xgw.new,
  "-p", <prefix>/opt/xgw/lib/xgw, <prefix>/opt/xgw/lib/xgw.new])`;
- фикстура `runner` в `release_archive_rollback.py` ожидает только пять команд `systemctl`
  (`is-active`, `stop`, `is-active`, `daemon-reload`, `enable`) и на любой другой вызов
  выбрасывает `RuntimeError: Unexpected installer command`, поэтому `compileall` был
  отклонён;
- так как `_install_code` вызывается для замены отдельного дерева кода, вызов `compileall`
  происходит всегда и до `before_switch`; следовательно, отказ детерминирован для данной
  фикстуры и не является сетевым или временным сбоем.

Наблюдаемое состояние временного префикса на момент отказа: базовая раскладка установлена и
сверена (`MANIFEST=MATCH FILES=631`), созданы фикстуры старых unit-файлов (дополнительные
комментарии в трёх файлах), настроек, SQLite-базы и версии 1.0.8; сохранены копии
изменяемых путей; для кода созданы staging-деревья `.new`, но переключение/переименование
не выполнялось. Вызовы `systemctl` не производились, демон не останавливался, этап
`_units()` не начинался. После исключения `TemporaryDirectory` удалил временный каталог
репетиции; остатков `trial`/префикса в госте нет. На хосте изменений нет.

- **Отличавшиеся unit-файлы:** фактический `UNITS_CHANGED` не напечатан, поскольку отказ
  произошёл до `_units()`. По подготовленным фикстурам (комментарии добавлены к
  `xgw-core-recover@.service`, `xgw-net.service`, `xgw.service`) и различию шаблонов
  базовой ревизии и архива `5709e261` (обновлены `xgw-core-recover@.service` и
  `xgw-core.service`) ожидались четыре имени: `xgw-core-recover@.service`,
  `xgw-core.service`, `xgw-net.service`, `xgw.service`. Это ожидание, а не подтверждённый
  вывод установщика.
- **SQLite:** фактический результат `PRAGMA quick_check` не получен — проверка выполняется
  только на этапе `ROLLBACK` после возврата байтов; фикстура базы создана до отказа.
  Строка `DB=OK` в журнале отсутствует.

`REGRESSION` прошла полностью (112/112), потому что в её составе нет тестов нового
помощника `release_archive_rollback.py`; ошибка фикстуры проявилась только в репетиции.

## REGRESSION: 112/112

| Файл | Результат |
| --- | --- |
| `tests/test_proton_code_backup.py` | 6 passed |
| `tests/test_proton_code_live.py` | 72 passed |
| `tests/test_install_code_readiness.py` | 7 passed |
| `tests/test_zapret2_bundle.py` | 27 passed |
| **Итого** | **112 passed, 0 failed, 0 errors, 0 skipped** за 41,79 с |

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера
(единственный интерфейс — `lo`), x86_64, с последовательным журналом с начала загрузки;
QEMU ожидался тем же Bash, который его запустил. `candidate.tar`, `baseline.tar`,
`release.tar.gz` и `sources.sha256` переданы на отдельном диске только для чтения; после
прогона их SHA-256 сверены повторно; входы не изменялись. Сеть в госте не использовалась.
`GUEST_RUN_RC=0` отражает завершение сценария гостя (регрессия и повторная сверка входов
прошли), а не успех репетиции: в журнале зафиксированы `REHEARSAL RC=1` и
`REGRESSION RC=0`.

После проверок отправлен один `sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в
08:55:28Z, `reboot: Power down` — в 08:57:56Z (около 2 мин 29 с); штатная остановка
`unattended-upgrades.service` заняла около 1 мин 55 с, после чего выключение завершилось
штатно. QEMU завершился с кодом 0, `qemu-img check` — без ошибок (0 ошибок, 0,97 %
allocated), помощник — `state=PASS`, `guest_power_down=true`, ошибок диска до и после
маркера 0/0. Журнал последовательной консоли сохранён полностью; логи, JUnit
(`REGRESSION.xml`), `ROLLBACK.log`, `PACKAGES.log` и `versions.txt` сохранены локально.

Рабочий шлюз в проверке не менялся: контрольные суммы его конфигурационных файлов и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали до и после; таймеры, очереди, unit-файлы и файлы шлюза не
изменялись. Одноразовая копия, `seed.iso`, обменный диск, распакованный кандидат и
временные каталоги удалены. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `9da6ccda` добавляет репетицию замены и возврата файлов архива, но её фикстура
`runner` не обрабатывает вызов `compileall`, который штатный установщик делает через тот же
`runner` перед переключением кода и до смоделированных команд `systemctl`. Поэтому
репетиция детерминированно останавливается с `REHEARSAL RC=1`: `ARCHIVE=PASS` и базовая
раскладка (`MANIFEST=MATCH FILES=631`) получены, но `SYSTEMD_SEQUENCE`, `UPDATE` и
`ROLLBACK` не подтверждены; имена отличавшихся unit-файлов и результат SQLite не получены.
`REGRESSION` 112/112 без пропусков, `PACKAGES`/`PIN`/`IMAGE`/`SHUTDOWN` — PASS, рабочий
шлюз не затронут — **`APPLY=SKIPPED`**. Итог репетиции — **`FAIL`**; требуется исправить
фикстуру `runner` (обработать `compileall` или смоделировать его) и повторить репетицию.
