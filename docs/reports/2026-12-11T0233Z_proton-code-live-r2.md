# ThinkCentre · Proton · рабочая замена файлов XGW · R2

Рабочее окно выполнено на ThinkCentre по проверенной схеме: код XGW заменён транзакцией
`Installer._code()` из принятого Linux-архива с остановкой и запуском только `xgw.service`, с
автоматическим контролем и точным возвратом из фактического архива R2 при сбое. Итог:
**APPLY=PASS** — 631 файл, ядра не тронуты, настройки/юнит/БД совпали; шлюз после окна `HEALTHY`,
контрольный HTTPS — 200, новое окно Proton запускается, веб-панель отдаёт `/` и `/zapret2`.
Вердикт: **PASS** (полный PASS открывает подготовку интеграции ветки).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `proton-code-live-r2-2026-12-11-01228af2` |
| SHA ТЗ (коммит публикации) | `eb65bac274f97c1eb19b6b72f2dca4920818af31` |
| Помощник (кандидат) | `01228af2ac4f4fdc2bc14a090eff9dbbf3beb671` |
| Родитель и предок бандла | `0ce8f8013c1e730ddfe54c80f127e2e9ac32cf3b` |
| Бандл | `635e9f7fd2a438d12d947a9442aa1369b340ab3c3d55caad314265c4cbf901ed` — **совпал** |
| Принятый исходник релиза | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Linux-архив R4 | `bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b` — сверен (`OK`) |
| Копия фактического пакета R2 | `7f24707f…1ee7` — сверена (`OK`), `tar --compare` без расхождений |
| `window.tar` | 4 065 280 байт, sha256 `68d89ddc291e3d4175941f0ef1887e812f17c9cfc6a0e224a97edef9e7f96692` |
| Хост | Ubuntu 24.04.5 LTS, amd64, ядро **`7.0.0-44-generic`** (физическая машина) |
| Время UTC | A: 02:23Z — 02:25Z (VM); B: 02:27Z (окно, 53 с); C: 02:28Z — 02:32Z |

## A. Закрепление и испытание возврата (VM) — PASS

| Проверка | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | `TASK_SHA` = коммит карточки; sha256 бандла, `bundle verify` (предок `0ce8f801…`); кандидат и родитель совпали |
| `WINDOW_CONTRACTS` | **PASS** | 4 набора контрактов окна: **29 passed**, 7,41 с |
| Контракты установки/готовности | **PASS** | `test_install_code_readiness` + `test_install_code_runtime`: **15 passed**, 5,70 с |
| Репетиция точного возврата | **PASS** | `CODE_INSTALL=PASS FILES=631 VERSION=xgw 0.2.0`; `EXACT_ROLLBACK=PASS SETTINGS=MATCH UNIT=MATCH DB=OK` |
| `window.tar` | **PASS** | собран `git archive` из закреплённой ревизии (src + 5 помощников), sha256 `68d89ddc…` |

## B. Рабочее окно (ThinkCentre) — APPLY=PASS

Исходный снимок снят до окна: настройки `89bf2a67…`/`b42cd972…`, юниты (`xgw`, `xgw-xray`,
`xgw-singbox`, `xgw-net`, `xgw-dhcp`, `xgw-panel-read`) с `LoadState/ActiveState/SubState/MainPID/
InvocationID/ExecMainStartTimestampMonotonic`, `state.db` `quick_check=ok` + согласованная копия
`.backup`, `capture.json` и DHCP-аренды, `xgw status --json`; контрольный HTTPS напрямую — 200 и через
локальный прокси `127.0.0.1:10809` — 200 (57 620 байт).

Окно выполнено прозрачным временным юнитом (`systemd-run --wait --collect`) в приватном каталоге
`/var/backups/xgw-proton-window.luWwkTVn` (0700 root): проверены sha256 всех трёх архивов, `tar
--compare` копии пакета с установленными файлами, затем `docs.helpers.proton_code_live --work`.
Журнал юнита (`xgw-proton-window.luWwkTVn.service`, результат `success`, 53,2 с):

```
HTTPS 200 BYTES 57620
HTTPS 200 BYTES 57620
APPLY=PASS FILES=631 CORES=MATCH SETTINGS=MATCH UNIT=MATCH DB=OK
```

## C. Контроль после окна — PASS

| Проверка | Результат |
| --- | --- |
| Код установлен | `install_code_readiness` с релизным payload: **BASELINE**, `expected 631`, `missing/extra/drift = 0`, `matched 631` |
| Отпечаток кода | `code_stamp` сменился `ce68a28d…` → **`7482c7c74523aa55`** |
| `xgw.service` | перезапущен в окне: active/running, MainPID `3285992`, InvocationID `e410e79c…`, старт 05:27:51 MSK, `NRestarts=0` |
| Ядра | `xgw-xray` не тронут (MainPID `1906`, InvocationID `32d1dbd5…`); `xgw-singbox` inactive — как до окна (`CORES=MATCH` подтверждён помощником) |
| Настройки | хэши `config.toml`/`panel.json` совпали с исходными (`SETTINGS_MATCH`) |
| SQLite | `quick_check=ok`, `user_version=1` |
| Юнит на диске | `/etc/systemd/system/xgw.service` не изменён: sha256 `bdf57000…` = сохранённому в R2 (`UNIT=MATCH`) |
| Контрольный трафик | напрямую **200**, через локальный прокси **200 / 57 620 байт** |
| DHCP и перехват | аренды DHCP идентичны исходным; `capture.json` совпал (перехват `on`) |
| Статус | свежий `status.json`: `daemon=True`, `state=HEALTHY`, `xray.ok=True`, `capture.mode=on`, `pending_restart=False` |
| GUI | новое окно Proton запущено под Xvfb (`xgw gui --builtin`): отрисован новый интерфейс («Обзор», «Серверы», «VPN включён», метрики, «Защищено», версии XGW 0.2.0 · Xray 26.11.9 · sing-box 1.14.6); снимок сохранён локально. Трей в headless-сеансе не проверялся |
| Веб-панель | `/` — 200, `/zapret2` — 200; после одноразовой ссылки `xgw panel` страницы открываются в чистом профиле Chromium — отрисован новый интерфейс панели и `/zapret2` |

## Отклонения и замечания

- Визуальная проверка выполнена в изолированном Xvfb-сеансе: подтверждена замена старого окна на новое
  и отрисовка светлой темы, страницы `/` и `/zapret2`; переключение тёмной темы и трей в интерактивном
  рабочем сеансе пользователя не проверялись (нет доступа к его графической сессии без вмешательства).
- На снимках веб-панели видна надпись «Загрузка…» — снимок сделан сразу после навигации, до
  завершения первого запроса `/api/state`; сами страницы отдают 200 и рендерят новый интерфейс.
- Рабочее окно заняло 53 с; приватный каталог `/var/backups/xgw-proton-window.luWwkTVn` с фактическим
  архивом, сохранённым кодом и журналами оставлен локально (для аудита/возврата). Хэши настроек,
  копия SQLite, PID и файлы сеансов — локально.
- Шлюз остаётся в новом состоянии; при необходимости возврата используется сохранённый
  `current-payload.tar` (GNU tar, точные mtimes) и помощник `proton_code_live` (репетиция возврата —
  PASS).

## Итог

**PASS.** A — контракты окна 29/29, контракты установки 15/15, репетиция точного возврата PASS,
`window.tar` собран (`68d89ddc…`). B — `APPLY=PASS FILES=631 CORES=MATCH SETTINGS=MATCH UNIT=MATCH
DB=OK`, контрольный HTTPS 200 до/после. C — установленный код совпадает с релизным payload
(`BASELINE` 631/631, drift 0), `xgw.service` перезапущен один раз, ядра не тронуты, настройки,
юнит и БД сохранены, DHCP/перехват те же, статус `HEALTHY`, новое окно Proton и веб-панель
(`/`, `/zapret2`) работают. Полный PASS — открывается подготовка интеграции ветки.
