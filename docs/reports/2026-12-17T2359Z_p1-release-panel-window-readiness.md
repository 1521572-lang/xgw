# ThinkCentre · P1 · Готовность рабочего шлюза к установке архива панели

Сверка принятого Linux-архива `ec829c6a` (SHA-256 `6aa7e828…`, 2 209 381 байт) с рабочей
базой `1914cda3`, контракты в одноразовой VM и чтение рабочего ThinkCentre с проверкой
пяти эффективных юнитов systemd. Контракты прошли: `TARGET` 6/6, `REGRESSION` 83/83.
Рабочий шлюз только читался: установленное дерево — `BASELINE` (631 файл, `changed=88`,
`drift=0`, `missing=0`, `extra=0`), `registered_units` — `expected=10`, `matched=6`,
`missing=[]`, четыре отличающихся unit-файла; systemd подтвердил все пять эффективных
юнитов без drop-in, несовпадений фрагментов и ожидающего перечитывания
(`checked=5, confirmed=5`). Снимок готовности свежий (`DEGRADED`), единственный блокер —
`XGW_GATEWAY_NOT_HEALTHY` (2 живых, 3 мёртвых члена); других технических блокеров нет,
но установка требует согласованного окна владельца. `PIN`, `IMAGE`, `PACKAGES`, `TARGET`,
`REGRESSION`, `READINESS`, `SYSTEMD`, `SHUTDOWN` — **PASS**; рабочий шлюз не менялся —
**`APPLY=SKIPPED`**. Итог — **`PASS`** (техническая готовность; установка — по решению
владельца в согласованном окне).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-panel-window-readiness-2026-12-17-5a480b15` |
| SHA ТЗ (коммит публикации карточки) | `aae5ac160ba973923f9e418e801e355cd21b5f9a` |
| Предыдущий отчёт очереди | `4a22a44abb8aa1339147757d49e6ea82c2d0eff6` — `2026-12-17T2338Z_p1-release-panel-dialog-system.md`, входит в ТЗ |
| Поставляемая ревизия | `ec829c6ae5553d2dbee88afa20f347ae82e500c0` |
| Кандидат с помощником | `5a480b15ae8439e65d1e2f567b72f97467bb085d` |
| Родитель и предок бандла | `a10d861633275e282060917417d7de62b001d15c` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/release-panel-window-readiness-20261217` — `list-heads` = кандидат |
| SHA-256 бандла | `a392f93f0624431ed4a800fd84cd67c34ca1e7726a61928227f4c83762afc010` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `7caa1086ab64295e2bce6abae19892e5b314f8e3f0d2af8241f61cdb98178c37` — изменены 2 файла: `docs/helpers/release_archive_window_readiness.py`, `tests/test_release_archive_window_readiness.py` (`a98adf18768a5a883e69d1e7fa290f16fbad7152e052b8d47df47f196d519700`); `git diff --exit-code ec829c6a → 5a480b15` по поставляемым файлам — отличий нет |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 `baseline.tar` `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` — сверен на хосте |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 209 381 байт, SHA-256 `6aa7e828133676e20c182d67bc4844cb962a496bc858064d70ea88deb8d588e7` — сверен на хосте и в госте; использован сохранённый архив |
| SHA-256 исходников Linux-архива | `a9125ab9e96fc45f6ae4c081d5528944671a2e2254ca5d25836f427c508bb807` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, systemd `255.4-1ubuntu8.19`; `boot_id` `63f2ba14-d748-47f1-9507-8b4ca4453984` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}` и `baseline^{commit}` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 файла (`release_archive_window_readiness.py` и его тест); поставляемый код кандидата побайтно равен ревизии `ec829c6a`; SHA-256 `candidate.tar`, `baseline.tar`, Linux-архива и `sources.sha256` сверены; сохранённый Linux-архив совпал по SHA-256, пересборка не потребовалась |
| `IMAGE` | **PASS** | `qemu-img check` оверлея — 0 ошибок (0,55 % allocated); SHA-256 принятого qcow2 совпал до и после; гость запущен без сети (`-nic none`, только `lo`), входы на отдельном ext4-диске с `readonly=on`, смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`) |
| `PACKAGES` | **PASS** | `PACKAGES=PASS`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS` (`6.8.0-155.155`), `PYTHON_MINIMAL/STDLIB=MEETS` (`3.12.3-1ubuntu0.18`), `SQLITE=MEETS` (`3.45.1-1ubuntu2.12`), `RUNTIME=PASS python=3.12.3 sqlite=3.45.1`; pytest 8.4.2 в venv гостя |
| `TARGET` | **PASS** | 6 passed, 0 failed, 0 errors, 0 skipped за 12,78 с (`tests/test_release_archive_window_readiness.py`): чистые юниты; перекрывающий фрагмент; drop-in; ожидающее перечитывание; неполный ответ; тайм-аут; приватные пути не попадают в JSON; живой systemd в этой фазе не опрашивался |
| `REGRESSION` | **PASS** | 83 passed, 0 failed, 0 errors, 0 skipped за 57,95 с: `tests/test_install_code_readiness.py` + `tests/test_install_code_runtime.py` + `tests/test_zapret2_bundle.py` |
| `READINESS` | **PASS (чтение, RC=0)** | один JSON помощника на рабочем ThinkCentre (`ARCHIVE=PASS SHA256=6aa7e828…`), `blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]`; установленное дерево `BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=548`, `changed=88`, `missing=0`, `extra=0`, `drift=0`, `code_only=false`; `release_bundle={"source":"VALID","target":"ABSENT","version":"1.0.9"}`; снимок свежий `DEGRADED`; входы после чтения сверены (`FINAL_INPUT_SHA_RC=0` в госте) |
| `SYSTEMD` | **PASS** | `checked=5, confirmed=5`; `unconfirmed=[]`, `fragment_mismatch=[]`, `drop_ins=[]`, `reload_pending=[]`; пять ответов: `xgw.service`, `xgw-net.service`, `xgw-core.service`, `xgw-core-recover@xray.service`, `xgw-core-recover@sing-box.service`; все `LoadState=loaded`, `FragmentPath` совпал с установленным фрагментом, drop-in отсутствуют, `NeedDaemonReload` не `yes` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~2 мин 49 с, от `POWEROFF_REQUEST` до `reboot: Power down` ~8,5 с |
| `APPLY` | **`SKIPPED`** | установка и перезапуск в это ТЗ не входят и не выполнялись; рабочий шлюз только читался |

Незавершённых фаз нет; первая причина недоступности отсутствует.

## `READINESS`: агрегаты чтения и `systemd`

| Показатель | Значение |
| --- | --- |
| `blocked_by` | `["XGW_GATEWAY_NOT_HEALTHY"]` |
| Установленное дерево | `state=BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=548`, `changed=88`, `missing=0`, `extra=0`, `drift=0`, `code_only=false` |
| `registered_units` | `expected=10`, `matched=6`, `missing=[]`; `modified`: `xgw-core-recover@.service`, `xgw-core.service`, `xgw-net.service`, `xgw.service`; происхождение: `matches_baseline=["xgw-core.service"]`, `differs_from_both=["xgw-core-recover@.service","xgw-net.service","xgw.service"]`, `baseline_unavailable=[]`, `installed_unreadable=[]` |
| `release_bundle` | `source=VALID`, `target=ABSENT`, `version=1.0.9` |
| Снимок | свежий (`snapshot_time_state=fresh`, возраст 18,5 с), `state=DEGRADED`, `ready=false`, `reasons=["XGW_GATEWAY_NOT_HEALTHY"]`; члены: живых 2, мёртвых 3, неизмеренных 0; запасные: всего 74, последнее сканирование 37; `replacement_unavailable_reported=false`; ротация: `assembly_state=idle`, `decision=null`, `watchdog_phase=complete`, `eligible_paths=26`, `eligible_spares=35`, `newest_dead_s=84461.9`, `oldest_dead_s=84461.9`, `last_rotation_age_s=null` |
| `systemd` | `checked=5`, `confirmed=5`, `unconfirmed=[]`, `fragment_mismatch=[]`, `drop_ins=[]`, `reload_pending=[]` |

Пять эффективных юнитов systemd: `xgw.service`, `xgw-net.service`, `xgw-core.service`,
`xgw-core-recover@xray.service`, `xgw-core-recover@sing-box.service` — все пять ответов
получены и подтверждены; недоступных ответов, несовпадающих фрагментов, drop-in и
ожидающего перечитывания нет. Сопоставление с предыдущим чтением (16:07 UTC):
`blocked_by` по-прежнему содержит только `XGW_GATEWAY_NOT_HEALTHY`; установленное дерево —
тот же `BASELINE` с теми же счётчиками (`expected=631`, `changed=88`, `matched_baseline=631`,
`matched_candidate=548`, `missing=0`, `extra=0`, `drift=0`); `registered_units` — те же
`expected=10`, `matched=6`, `missing=[]` и те же четыре отличающихся unit-файла с тем же
происхождением; снимок так же свежий и `DEGRADED` с единственной причиной
`XGW_GATEWAY_NOT_HEALTHY`. Новое в этом чтении — подтверждение пяти эффективных юнитов
systemd (`checked=5, confirmed=5`).

Пустой `blocked_by` означал бы техническую готовность на момент чтения; здесь он не пуст
только из-за `XGW_GATEWAY_NOT_HEALTHY` (2 живых и 3 мёртвых члена снимка). Остальные
технические проверки — дерево, юниты, release-bundle, systemd — препятствий не дают.
Установка в это ТЗ не входила и не выполнялась; даже при пустом списке блокеров она
требует согласованного окна владельца.

## Изоляция, сохранность и рабочий шлюз

Рабочий ThinkCentre только читался: запущены `--systemd`-чтение помощника и
`systemctl show`, никаких установок, перезапусков, правок unit-файлов или конфигурации не
выполнялось. Контрольные суммы `/etc/xgw/config.toml` и `/etc/xgw/panel.json` и состояние
служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`, `NRestarts=0`) совпали
до и после. Временный каталог чтения и pin-каталог с распакованными исходниками удалены;
JSON и журнал чтения сохранены локально и не публикуются с приватными путями. Гость
запущен с `-nic none`, входы — только для чтения; временные диски, seed, оверлей и
кандидат удалены. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `5a480b15` добавляет в помощник readiness чтение пяти эффективных юнитов
systemd и покрывающие его контракты (6/6) без изменения поставляемого кода архива
`ec829c6a`; `REGRESSION` 83/83 пройдены. На рабочем ThinkCentre чтение прошло: дерево —
`BASELINE` без расхождений, `registered_units` — `expected=10`, `matched=6`, `missing=[]`,
четыре отличающихся unit-файла (как и в предыдущем чтении), `release_bundle` — `VALID` /
`ABSENT`, systemd — 5 из 5 юнитов подтверждены, drop-in и ожидающего перечитывания нет.
Единственный блокер — `XGW_GATEWAY_NOT_HEALTHY` (снимок свежий, `DEGRADED`: 2 живых,
3 мёртвых члена); техническая готовность подтверждена, установка остаётся за владельцем в
согласованном окне. Гость выключен штатно, кеш/входы/принятый образ не изменились, рабочий
шлюз не затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
