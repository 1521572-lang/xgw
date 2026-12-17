# ThinkCentre · P1 · Системная приёмка Linux-архива с защитой веб-ресурсов

Проверка полного цикла установки принятого Linux-архива `394c328c…` с настоящими службами
в контейнере `systemd-nspawn` внутри одноразовой VM Ubuntu 24.04: родительский стенд поднят,
свежая установка архива прошла (`RELEASE_FRESH_OK`), удаление очистило систему, но
системный тест **не прошёл** (`SYSTEM RC=1`, 1 failed). Первый блокер — проверка сохранности
настроек после установки и удаления: установщик штатно комментирует устаревшую строку
`[xray] version = "26.10.21"` (`_tidy_config`/`retire_obsolete`, актуальная версия Xray
`26.11.9`), тогда как тест ожидает побайтно исходный `config.toml`; `panel.json` не изменён.
Поэтому фаза `RELEASE_INCOMPLETE_PANEL_REJECTED` и последующие `RELEASE_UPGRADE_OK`,
`RELEASE_RESTORE_OK`, `RELEASE_LAN_SINGBOX_OK`, `RELEASE_REMOVAL_OK` не достигнуты.
`PIN`, `IMAGE`, `PACKAGES`, `CLEANUP`, `SHUTDOWN` — **PASS**; сборка архива и установка на
шлюз не выполнялись, рабочий шлюз не затрагивался — **`APPLY=SKIPPED`**. Итог — **`FAIL`**
(стенд и окружение работоспособны; остановка на проверке настроек).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-panel-system-2026-12-17-e7a74036` |
| SHA ТЗ (коммит публикации карточки) | `3478d5a7ea72747b68674641e33863861cb386bb` |
| Предыдущий отчёт очереди | `e924ad7a932778cd3ea53dbaa6f3c30c132764b3` — `2026-12-17T1435Z_p1-install-panel-assets.md`, входит в ТЗ |
| Поставляемая ревизия | `23c5b49d3fc776ce72a826dabeb0e0a1fb8dc733` |
| Кандидат со стендом | `e7a7403682fc7a58a5eb4893bc5db5a029debfe3` |
| Родитель и предок бандла | `3725f0a7df1e8bc26dcba6d48bec0c0ae2793fc0` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/release-panel-system-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `fc2d729d069c677689689d2fcd753823ed3fd23b73e731b2a45c15ccca954b42` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `a000a60fc2cb9b48bbdf770269a3918b8f93a4e1c270fd8c7ac24570d67593bc` — сверен на хосте и в госте |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` — рабочая база `1914cda32d140b71616a1557dafd83abffc46d3e`; сверен на хосте и в госте |
| SHA-256 списка изменённых путей | `d3c323fa1673127b6e64bc430012ae06fe299f4db5505a5bec47ede75a5d5467` — 1 файл: `tests/stand/test_machine.py` |
| SHA-256 Linux-архива | `394c328c0261c0c50a125754241e440de7291d7a36bb41017a6222522b315439` — `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`; сверен на хосте и в VM |
| SHA-256 Xray 26.11.9 amd64 | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` — `Xray-linux-64.zip`; сверен |
| SHA-256 sing-box 1.14.7 amd64 | `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` — `sing-box-1.14.7-linux-amd64.tar.gz`; сверен |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, systemd `255 (255.4-1ubuntu8.19)`, ядра стенда Xray `26.11.9` и sing-box `1.14.7`; `qemu-img` 8.2.2; `boot_id` последнего прогона `1769f93f-b63d-4e38-a9c9-830dff3aa103` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}` и `baseline^{commit}` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 1 файл `tests/stand/test_machine.py`; `git diff --exit-code 23c5b49d → e7a74036` по `packaging`, `src`, `vpn_ui`, `third_party`, `pyproject.toml`, `config.example.toml` — отличий нет; SHA-256 `candidate.tar`, `baseline.tar`, Linux-архива, Xray и sing-box сверены |
| `IMAGE` | **PASS** | SHA-256 принятого qcow2 совпал до создания копии и после выключения VM; `qemu-img check` копии — 0 ошибок, 8,52 % allocated |
| `PACKAGES` | **PASS** | `PACKAGES RC=0`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS`, `PACKAGES=PASS`; гость без сетевого адаптера (единственный интерфейс — `lo`) |
| `SYSTEM` | **FAIL** | `SYSTEM RC=1`: `1 failed` в `tests/stand/test_machine.py::test_release_archive_install_upgrade_and_restore`; достигнуты `RELEASE_CORE xray 26.11.9`, `RELEASE_CORE sing-box 1.14.7`, `RELEASE_FRESH_OK`; остановка на `tests/stand/test_machine.py:1364` — `assert (config_file.read_bytes(), panel_file.read_bytes()) == settings`; `panel.json` совпал, `config.toml` отличается комментарием устаревшей строки `xray.version` (см. ниже) |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`: контейнер `xgwm`, пространства имён `xgwm-inet`/`xgwm-lan`, ссылки veth, tmpfs/оверлей и `/var/lib/xgw-release-panel-system.*` удалены; повторная `clear_stand` после падения теста подтвердила отсутствие ресурсов |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU завершился с кодом 0; `qemu-img check` — код 0; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` (15:19:10Z) до `reboot: Power down` около 7,9 с; от запуска QEMU до выхода около 3 мин 37 с |
| `APPLY` | **`SKIPPED`** | повторная сборка архива и установка на шлюз не выполнялись; рабочий шлюз только читался и не менялся |

Первая незавершённая фаза — `SYSTEM`; точный блокер приведён ниже. `RELEASE_INCOMPLETE_PANEL_REJECTED`,
`RELEASE_UPGRADE_OK`, `RELEASE_RESTORE_OK`, `RELEASE_LAN_SINGBOX_OK`, `RELEASE_REMOVAL_OK`
не достигнуты.

## Подготовка VM и стенда

Сборка архива и установка на шлюз в этом задании не выполнялись. Для вложенного стенда в
одноразовой VM с временной сетью установлены пакеты Ubuntu 24.04 (apt, обычный пользователь
через `sudo -n`):

- `systemd-container 255.4-1ubuntu8.19` (`systemd-nspawn`, `machinectl`, `nsenter`),
  `network-manager 1.46.0-1ubuntu2.9`, `nftables 1.0.9-1ubuntu0.2`, `ufw 0.36.2-6`,
  `dnsmasq-base 2.91-0ubuntu0.24.04.2`, `sstp-client 1.0.19-1build2`,
  `iproute2 6.1.0-1ubuntu6.4`, `curl 8.5.0-2ubuntu10.16`, `dnsutils 1:9.18.39-0ubuntu0.24.04.9`,
  `openssl 3.0.13-0ubuntu3.18`;
- библиотеки запуска zapret2: `liblua5.4-0 5.4.6-3build2`, `libnetfilter-queue1 1.0.5-4build1`,
  `libnfnetlink0 1.0.2-2build1`, `libmnl0 1.0.5-2build1`, `zlib1g 1:1.3.dfsg-3.1ubuntu2.3`.

Первый прогон стенда после установки только первого набора пакетов остановился на установке
`liblua5.4-0`: контейнер без сети пытался взять пакет из `archive.ubuntu.com`
(`Could not resolve 'archive.ubuntu.com'`), установка откатилась до изменений. После
установки библиотек запуска в VM (второй подготовительный цикл) повторный прогон дошёл до
свежей установки архива и остановился уже на проверке настроек (ниже); это не сетевой и не
пакетный сбой.

Перед измерительным прогоном пакеты и подготовленная VM проверены, копия qcow2 запущена без
сетевого адаптера (только `lo`), входы переданы на диске только для чтения; их SHA-256
сверены до и после (`FINAL_INPUTS_SHA_RC=0`). Стенд поднялся: `gw`-фикстура создала
контейнер с оверлеем и отдельной сетью, `RELEASE_CORE xray 26.11.9` и
`RELEASE_CORE sing-box 1.14.7` напечатаны, свежая установка архива завершилась
`RELEASE_FRESH_OK`, удаление вернуло службы/сеть/снимок системы, `CLEANUP=PASS`.

## Блокер SYSTEM: расхождение `config.toml` после установки/удаления

Официальный прогон с параметрами карточки (`--tb=short`): `1 failed in 151.88s`. Для
точной диагностики выполнен повтор того же теста с `-vv --tb=long` на том же закреплённом
окружении: `1 failed in 167.17s`; оба прогона одинаково дошли до `RELEASE_FRESH_OK` и
упали на строке `tests/stand/test_machine.py:1364`:

```
assert (config_file.read_bytes(), panel_file.read_bytes()) == settings
```

Сравнение показало:

- `panel.json` совпал побайтно (`{"sticky": false}\n`);
- `config.toml` отличается ровно в одной строке: в ожидаемом файле (снимок `settings` до
  установки) в секции `[xray]` присутствует `version = "26.10.21"`, а в фактическом файле
  после установки/удаления эта строка заменена на
  `# не используется: version = "26.10.21"` (значение сохранено в комментарии).

Причина — штатная очистка устаревших ключей установщиком: `Installer._tidy_config()` →
`config.retire_obsolete()` комментирует `xray.version`, если его значение не равно
актуальному `XRAY_VERSION = "26.11.9"`; стенд `tests/stand/stand.py` записывает в
тестовый конфиг закреплённое старое значение `26.10.21`. Удаление XGW конфиг не
восстанавливает (он остаётся пользовательским), поэтому после `uninstall()` файл уже
отличается от исходного снимка. Тест же ожидает, что установка и удаление не изменят байты
`config.toml` и `panel.json`.

Достигнутые маркеры: `RELEASE_CORE xray 26.11.9`, `RELEASE_CORE sing-box 1.14.7`,
`RELEASE_FRESH_OK`. Не достигнуты: `RELEASE_INCOMPLETE_PANEL_REJECTED` (проверка прежнего
PID, байтов панели, настроек и LAN при удалённом `index.html`), `RELEASE_UPGRADE_OK`,
`RELEASE_RESTORE_OK`, `RELEASE_LAN_SINGBOX_OK`, `RELEASE_REMOVAL_OK`. Таким образом,
панельный gate, штатное обновление, возврат к базе и финальное удаление в этом прогоне не
проверены; `CLEANUP=PASS` подтверждён. Файловая репетиция фазы D не выполнялась: вложенный
стенд был доступен, и `SYSTEM` остановился на проверке настроек, а не на подготовке стенда.

## Завершение гостя и изоляция

Измеримый гость запущен на одноразовой копии принятого qcow2 без сетевого адаптера
(единственный интерфейс — `lo`), x86_64, с последовательным журналом с начала загрузки;
QEMU ожидался тем же Bash, который его запустил. После проверок отправлен один
`sudo -n systemctl poweroff` (код 0): `POWEROFF_REQUEST` в 15:19:10Z, `reboot: Power down`
примерно через 7,9 с; QEMU завершился с кодом 0, `qemu-img check` — без ошибок (0 ошибок,
8,52 % allocated), помощник — `state=PASS`, `guest_power_down=true`, ошибок диска до и после
маркера 0/0. Логи (`SYSTEM.log`, `SYSTEM.xml`, `PACKAGES.log`) и журналы консоли сохранены
локально.

Рабочий шлюз в проверке не менялся: контрольные суммы его конфигурационных файлов и
состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали до и после; таймеры, очереди, unit-файлы и файлы шлюза не
изменялись. Одноразовая копия, seed/обменные диски, распакованный кандидат, входы и
временные каталоги удалены; сборка архива и установка на шлюз не выполнялись. Для рабочего
шлюза — **`APPLY=SKIPPED`**.

## Вывод

Вложенный стенд `systemd-nspawn` и окружение подготовлены, пакеты и входы сверены по
SHA-256; свежая установка принятого архива `394c328c…` и удаление прошли, но системный
тест остановился на первом же сравнении настроек: `_tidy_config()` штатно комментирует
устаревшую строку `[xray] version = "26.10.21"` (актуальная версия Xray `26.11.9`), а
фикстура стенда ожидает неизменный `config.toml`; `panel.json` при этом не изменён. Из-за
этого не достигнуты `RELEASE_INCOMPLETE_PANEL_REJECTED`, `RELEASE_UPGRADE_OK`,
`RELEASE_RESTORE_OK`, `RELEASE_LAN_SINGBOX_OK` и `RELEASE_REMOVAL_OK`. `PIN`, `IMAGE`,
`PACKAGES`, `CLEANUP`, `SHUTDOWN` — PASS; `APPLY=SKIPPED`. Итог — **`FAIL`** с первым
блокером `tests/stand/test_machine.py:1364` (расхождение `config.toml` из-за комментария
устаревшего `xray.version`).
