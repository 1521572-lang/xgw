# ThinkCentre · P1 · Различия директив systemd перед установкой архива панели

Сверка текстовых назначений установленных unit-фрагментов рабочего ThinkCentre с рабочей
базой `1914cda3` и принятым архивом `210c3f9b` (SHA-256 `2119d502…`). Новый режим
`--unit-directives` разобрал четыре отличающихся фрагмента (`xgw.service`,
`xgw-net.service`, `xgw-core-recover@.service`, `xgw-core.service`): все **`state=observed`**,
неразобранных фрагментов (`unclassified`) нет, недоступных для сравнения версий (`null`)
нет. Относительно базы и архива собраны имена добавленных, отсутствующих и изменившихся
директив; значения директив локальны и в отчёт не включены. `daemon_snapshot="current"`,
`blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]`; снимок свежий, `DEGRADED` (2 живых, 3 мёртвых);
systemd — 5 из 5 юнитов подтверждены; дерево — `BASELINE` без расхождений;
`registered_units` — `expected=10`, `matched=6`, `missing=[]`, те же четыре отличающихся
фрагмента и то же происхождение, что в отчёте 05:17 UTC. В одноразовой VM: `TARGET` 21/21
(3,71 с) и `REGRESSION` 92/92 (34,59 с). `PIN`, `IMAGE`, `PACKAGES`, `TARGET`,
`REGRESSION`, `READINESS`, `SYSTEMD`, `UNIT_DIRECTIVES`, `SHUTDOWN` — **PASS**; рабочий
шлюз только читался — **`APPLY=SKIPPED`**. Итог — **`PASS`** (техническая готовность
подтверждена; установка требует свежего `HEALTHY` и согласованного окна владельца).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-device-unit-directives-2026-12-18-02ba022e` |
| SHA ТЗ (коммит публикации карточки) | `de89b19a679dff01a4b457efca41c0b2d7d2e395` |
| Предыдущий отчёт очереди (05:17 UTC) | `efd29f078ef31fc2861976ba2955252c27a4502b` — `2026-12-18T0517Z_p1-release-device-window-readiness.md`, входит в ТЗ |
| Поставляемая ревизия | `210c3f9b412e010679c6c2347397439449957ee6` |
| Кандидат с помощником | `02ba022ee131c954d27b73922c3637cdf1d91749` |
| Родитель и предок бандла | `4c69da07b6ca94c80a9ebe2770bee7ecdeaf11de` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/release-device-unit-directives-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `0ec4db8cd23121098c782fafd4072710adf622d4824d7981033baceb95128d8a` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `ee72ade60b01a425078173eab755d3f96ac88e3bec9c2de9c9aa3785e4934bc4` — изменены 2 файла: `docs/helpers/release_archive_window_readiness.py`, `tests/test_release_archive_window_readiness.py` (`a98adf18768a5a883e69d1e7fa290f16fbad7152e052b8d47df47f196d519700`); `git diff --exit-code 210c3f9b → 02ba022e` по поставляемым файлам — отличий нет; сверен на хосте и в госте |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 `baseline.tar` `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` — сверен на хосте |
| Linux-архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 209 494 байт, SHA-256 `2119d50233f846e6d54d1a84f285a51209bb1568efeee842319480b04e90c3fd` — сверен на хосте и в госте; использована сохранённая локальная сборка |
| SHA-256 исходников Linux-архива | `0df327657f33c502d8347e697a470b3771aca3fd75d30a036b8e4d06c9afff82` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, systemd `255.4-1ubuntu8.19`; `boot_id` гостя `e495e153-1e9b-48a1-ba07-869525e5b6ff` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent`, `baseline`, `release` существуют, предыдущий отчёт — предок ТЗ; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла `docs/helpers/release_archive_window_readiness.py`, `tests/test_release_archive_window_readiness.py`; поставляемый код кандидата побайтно равен `210c3f9b`; SHA-256 `candidate.tar`, `baseline.tar`, Linux-архива и `sources.sha256` сверены |
| `IMAGE` | **PASS** | `qemu-img check` оверлея — 0 ошибок (0,57 % allocated); SHA-256 принятого qcow2 совпал до и после; гость без сети (`-nic none`, только `lo`), входы на отдельном ext4-диске с `readonly=on`, смонтированы `ro` (`INPUTS_OPTIONS=ro,relatime`) |
| `PACKAGES` | **PASS** | `PACKAGES=PASS`; `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS` (`6.8.0-155.155`), `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `TARGET` | **PASS** | **21 passed in 3.71s**, RC=0 (`tests/test_release_archive_window_readiness.py`): две версии одного фрагмента; порядок повторных назначений и сброс пустым значением; переносы строк; комментарии; перестановка без иных изменений; недоступный либо неполный фрагмент; прежние контракты текущего процесса и юнитов; живой systemd в этой фазе не опрашивался |
| `REGRESSION` | **PASS** | **92 passed in 34.59s**, RC=0: `tests/test_install_code_readiness.py` (7) + `tests/test_install_code_runtime.py` (58) + `tests/test_zapret2_bundle.py` (27); 0 failed, 0 skipped; соответствует закреплённому ожиданию 92/92 |
| `READINESS` | **PASS (чтение, RC=0)** | один JSON помощника (`ARCHIVE=PASS SHA256=2119d502…`); `daemon_snapshot="current"`; `blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]`; дерево `BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=548`, `changed=88`, `missing=0`, `extra=0`, `drift=0`, `code_only=false`; `release_bundle={"source":"VALID","target":"ABSENT","version":"1.0.9"}`; снимок свежий `DEGRADED`, возраст 7,9 с; `registered_units` — `expected=10`, `matched=6`, `missing=[]`, `modified` = 4 фрагмента (`xgw-core-recover@.service`, `xgw-core.service`, `xgw-net.service`, `xgw.service`); `matches_baseline=["xgw-core.service"]`, `differs_from_both=["xgw-core-recover@.service","xgw-net.service","xgw.service"]` |
| `SYSTEMD` | **PASS** | `checked=5, confirmed=5`; `unconfirmed=[]`, `fragment_mismatch=[]`, `drop_ins=[]`, `reload_pending=[]`; пять ответов: `xgw.service`, `xgw-net.service`, `xgw-core.service`, `xgw-core-recover@xray.service`, `xgw-core-recover@sing-box.service`; все `LoadState=loaded`, `FragmentPath` совпал с установленным фрагментом, drop-in отсутствуют, `NeedDaemonReload` не `yes` |
| `UNIT_DIRECTIVES` | **PASS** | все 4 отличающихся фрагмента `state=observed`, `unclassified=[]`, `null`-сравнений нет; для каждого — `added_locally`, `missing_locally`, `changed_values`, `reordered_only` отдельно к базе и к архиву (таблица ниже); `added_locally` пуст во всех сравнениях; `reordered_only=true` не встречается; значения директив не публикуются |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~1 мин 30 с, от `POWEROFF_REQUEST` до `reboot: Power down` ~4,0 с |
| `APPLY` | **`SKIPPED`** | установка и перезапуск в это ТЗ не входят и не выполнялись; рабочий шлюз только читался |

Незавершённых фаз нет; первая причина недоступности отсутствует. Установка требует
свежего `HEALTHY` и согласованного окна владельца; на момент чтения снимок `DEGRADED` с
единственным блокером `XGW_GATEWAY_NOT_HEALTHY`.

## `UNIT_DIRECTIVES`: сравнение по обеим ревизиям

Установленные фрагменты прочитаны из системного каталога unit-фрагментов под обычным пользователем;
ссылки — `packaging/<name>` из рабочей базы `1914cda3` и из архива `210c3f9b`. В таблице
только имена директив (в формате `Секция.Директива`), без значений. `reordered_only`
означает перестановку строк при совпадающем составе назначений; `null` означал бы
недоступную версию для сравнения (таких нет).

| Фрагмент | Сравнение | `added_locally` | `missing_locally` | `changed_values` | `reordered_only` |
| --- | --- | --- | --- | --- | --- |
| `xgw.service` | к базе | `[]` | `Service.MemoryDenyWriteExecute`, `Service.SystemCallErrorNumber`, `Service.SystemCallFilter`, `Service.UMask` | `[]` | `false` |
| `xgw.service` | к архиву | `[]` | `Service.MemoryDenyWriteExecute`, `Service.SystemCallErrorNumber`, `Service.SystemCallFilter`, `Service.UMask` | `[]` | `false` |
| `xgw-net.service` | к базе | `[]` | `[]` | `[]` | `false` |
| `xgw-net.service` | к архиву | `[]` | `[]` | `[]` | `false` |
| `xgw-core-recover@.service` | к базе | `[]` | `Service.CapabilityBoundingSet`, `Service.PrivateNetwork`, `Service.UMask` | `[]` | `false` |
| `xgw-core-recover@.service` | к архиву | `[]` | `Service.CapabilityBoundingSet`, `Service.PrivateNetwork`, `Service.UMask` | `Service.ReadWritePaths` | `false` |
| `xgw-core.service` | к базе | `[]` | `[]` | `[]` | `false` |
| `xgw-core.service` | к архиву | `[]` | `[]` | `Service.ReadWritePaths` | `false` |

Неразобранных фрагментов нет (`state=observed` у всех четырёх). Наблюдённая картина:

- **`xgw.service`** локально не содержит четырёх директив, присутствующих и в базе, и в
  архиве: `MemoryDenyWriteExecute`, `SystemCallErrorNumber`, `SystemCallFilter`, `UMask`
  (`Service.*`); других отличий назначений нет ни к базе, ни к архиву.
- **`xgw-net.service`** не имеет директивных отличий ни к базе, ни к архиву; отличия
  байтового фрагмента (по `registered_units` он отличается от обеих ревизий) не связаны с
  назначениями директив (например, оформление/комментарии).
- **`xgw-core-recover@.service`** локально не содержит `CapabilityBoundingSet`,
  `PrivateNetwork`, `UMask` относительно обеих ревизий; относительно архива дополнительно
  отличается значение `ReadWritePaths`; к базе изменённых значений нет.
- **`xgw-core.service`** относительно базы не имеет директивных отличий; относительно
  архива отличается значение `ReadWritePaths`.

Сопоставление `registered_units` с отчётом 05:17 UTC: `expected=10`, `matched=6`,
`missing=[]`, `modified` — те же четыре фрагмента (`xgw-core.service`,
`xgw-core-recover@.service`, `xgw-net.service`, `xgw.service`), происхождение то же
(`matches_baseline=["xgw-core.service"]`,
`differs_from_both=["xgw-core-recover@.service","xgw-net.service","xgw.service"]`).
`daemon_snapshot="current"`, `blocked_by=["XGW_GATEWAY_NOT_HEALTHY"]`; снимок свежий
(7,9 с), `DEGRADED`: 2 живых, 3 мёртвых, старейший и новейший отказ — 104 794,9 с
(~29 ч 06 мин); запасных 74, просканировано 45; `eligible_paths=29`, `eligible_spares=37`;
`assembly_state=idle`, `decision=null`, `last_rotation_age_s=null`, `watchdog_phase=complete`;
`release_bundle=VALID/ABSENT/1.0.9`; установленное дерево — `BASELINE` с теми же
счётчиками (`expected=631`, `changed=88`, `matched_baseline=631`, `matched_candidate=548`,
`missing=0`, `extra=0`, `drift=0`). Значения директив, содержимое файлов, PID,
`InvocationID` и времена запуска в отчёт не включены.

## Изоляция, сохранность и рабочий шлюз

Рабочий ThinkCentre только читался: `--systemd --unit-directives`-чтение помощника,
`systemctl show` и D-Bus-запрос времени запуска; установок, перезапусков, правок
unit-файлов или конфигурации не выполнялось. Контрольные суммы конфигурационных файлов
шлюза и состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
`NRestarts=0`) совпали до и после. `daemon_snapshot="current"` подтверждает, что свежий
снимок относится к текущему процессу демона на момент чтения. Временный каталог чтения и
pin-каталог с распакованными исходниками удалены; JSON и журнал чтения сохранены
локально. Гость запущен с `-nic none`, входы — только для чтения; временные диски, seed,
оверлей и кандидат удалены. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `02ba022e` добавляет в помощник readiness режим `--unit-directives` (разбор
текстовых назначений установленных unit-фрагментов и сравнение с базой и архивом без
публикации значений) и контракты к нему: `TARGET` 21/21, `REGRESSION` 92/92; поставляемый
код `210c3f9b` не изменён. На рабочем ThinkCentre `daemon_snapshot="current"`, systemd —
5 из 5 юнитов, дерево — `BASELINE` без расхождений; `blocked_by` — только
`XGW_GATEWAY_NOT_HEALTHY` (снимок свежий, `DEGRADED`: 2 живых, 3 мёртвых). Сравнение
директив четырёх отличающихся фрагментов с обеими ревизиями выполнено: неразобранных нет,
локально добавленных директив нет; у `xgw.service` отсутствуют четыре директивы из
обеих ревизий, у `xgw-core-recover@.service` — три плюс изменён `ReadWritePaths`
относительно архива, у `xgw-core.service` изменён `ReadWritePaths` относительно архива,
`xgw-net.service` директивно совпадает с обеими ревизиями. Гость выключен штатно,
принятый образ и входы не изменились, рабочий шлюз не затронут — **`APPLY=SKIPPED`**.
Итог — **`PASS`**; установка требует свежего `HEALTHY` и согласованного окна владельца.
