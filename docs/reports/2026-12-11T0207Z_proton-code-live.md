# ThinkCentre · Proton · рабочая замена файлов XGW

Карточка ограничивает окно кодом: замена файлов поставки и launcher через проверенную транзакцию
`Installer._code()` с остановкой и запуском только `xgw.service`, точный возврат из фактического
архива R2. Блок **A не пройден**: контрактный набор окна упал на собственной новой проверке кандидата
(`test_failed_control_restores_exact_installed_code`) — `tar --compare` в тестовой фикстуре
показывает «Mod time differs». Поэтому **B (рабочее окно) и C не запускались** (карточка: «Запускайте
B после успешного A»), шлюз не изменялся. При этом репетиция точного возврата из этого же помощника
прошла полностью, а `window.tar` собран. Вердикт: **FAIL** (нужен R2 — исправить тестовую фикстуру).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `proton-code-live-2026-12-11-171246b4` |
| SHA ТЗ (коммит публикации) | `11bbc076f81ec450a4f7a7e578611dd4fcb772c1` |
| Помощник (кандидат) | `171246b4e9e9668827162ad6de38fc1133d1ad44` |
| Родитель и предок бандла | `9cbbb55682c443d854f29e7d1fbc32b4e3bd489d` |
| Бандл | `38697543e50979a3d382c70410a81bf0554cad55b140676a21481f10e14f428b` — **совпал** |
| Принятый исходник релиза | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Linux-архив R4 | `bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b` — сверен (`OK`) |
| Копия фактического пакета R2 | `7f24707f…1ee7` — `tar --compare` с установленными файлами: без расхождений |
| `window.tar` (для переноса помощников) | 4 065 280 байт, sha256 `859c377b048fcff65ad29b366c270c1e408f46da910d303e52ba732c41a4cbda` |
| VM | Ubuntu 24.04.5 LTS (cloud image), ядро **`6.8.0-147-generic`**, 4 vCPU, 6 ГиБ; Python **3.12.3**, pytest **8.4.2** |
| Время UTC | 02:02Z — 02:04Z (VM A); повторные проверки на хосте — 02:04Z — 02:07Z |

## A. Закрепление и испытание возврата

| Проверка | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | `TASK_SHA` = коммит карточки; sha256 бандла, `bundle verify` (предок `9cbbb556…`); кандидат и родитель совпали |
| `WINDOW_CONTRACTS` | **FAIL** | 4 набора (`test_proton_code_live.py`, `test_install_code_live.py`, `test_install_code_runtime.py`, `test_install_code_readiness.py`): **28 passed / 1 failed**, 6,79 с |
| Репетиция точного возврата | **PASS** | помощник этой ревизии: `CODE_INSTALL=PASS FILES=631 VERSION=xgw 0.2.0`, `EXACT_ROLLBACK=PASS SETTINGS=MATCH UNIT=MATCH DB=OK` (выполнено на хосте после остановки A) |
| `window.tar` | **собран** | `git archive` из закреплённой ревизии: `src` + 5 помощников (`proton_code_live`, `proton_code_rehearsal`, `install_code_live`, `install_code_readiness`, `install_code_runtime`), sha256 `859c377b…` |
| `B` / `C` | **NOT_RUN** | условие карточки: B запускается только после успешного A |

## Первая ошибка (кандидат, детерминированно)

```
tests/test_proton_code_live.py:84: in test_failed_control_restores_exact_installed_code
    window.run_window(root, candidate, backup, work)
docs/helpers/proton_code_live.py:131: in run_window → compare_backup(root, backup)
E   subprocess.CalledProcessError: Command '['/usr/bin/tar', '--compare', '--numeric-owner',
    '--directory', '.../root', '--file', '.../window/current-payload.tar']' returned non-zero exit status 1
```

Ручное воспроизведение с видимым выводом GNU tar показало причину — **расхождение времени
модификации**:

```
opt/xgw/lib/xgw/old: Mod time differs
opt/xgw/packaging/old: Mod time differs
opt/xgw/config.example.toml: Mod time differs
usr/local/bin/xgw: Mod time differs
etc/systemd/system/xgw.service: Mod time differs
```

Тестовая фикстура создаёт `current-payload.tar` через Python `tarfile` (время хранится с точностью до
секунды), а файлы на диске имеют подсекундную часть mtime; GNU tar 1.35 сравнивает наносекунды и
считает это расхождением. Тот же провал воспроизведён на хосте (детерминированно). В **рабочем**
сценарии архив создаётся GNU tar (pax с наносекундами), поэтому `tar --compare` по фактической копии
R2 проходит (проверено `rc=0`) — дефект в тестовой фикстуре, а не в помощнике установки.

## Репетиция и `window.tar`

- Репетиция точного возврата из фактического архива R2 (помощник этой ревизии) прошла:
  установка кода — `CODE_INSTALL=PASS FILES=631 VERSION=xgw 0.2.0`; возврат — `EXACT_ROLLBACK=PASS
  SETTINGS=MATCH UNIT=MATCH DB=OK` (файлы/режимы восстановлены, настройки и юнит не тронуты, SQLite
  `ok`). Ранее в гостевом прогоне A этот шаг не выполнился, так как прогон прервался на контрактах.
- `window.tar` собран из закреплённой ревизии тем же `git archive`, что указан в A; размер 4 065 280
  байт, sha256 `859c377b…`.

## Состояние шлюза (B/C не выполнялись)

Снят исходный снимок: `/etc/xgw/config.toml` `89bf2a67…`, `/etc/xgw/panel.json` `b42cd972…`;
`state.db` — `quick_check=ok`, `user_version=1`, согласованная копия через `.backup` снята; службы
(`xgw`, `xgw-xray`, `xgw-singbox`, `xgw-net`, `xgw-dhcp`, `xgw-panel-read`) сняты по
`LoadState/ActiveState/SubState/MainPID/InvocationID/ExecMainStartTimestampMonotonic`; `xgw status
--json` сохранён; DHCP-аренды и `capture.json` сохранены; контрольный HTTPS — **200**. Установка,
перезапуск служб и любые записи не выполнялись: `NRestarts=0`, хэши настроек не изменились,
статус — `HEALTHY`, контрольный трафик — 200.

## Отклонения и замечания

- Гостевой прогон A остановился на контрактах (`CARD_RUN_RC=1`), поэтому `window.tar` и репетиция
  выполнены на хосте после его завершения — теми же командами и из той же закреплённой ревизии;
  отличий окружения (tar 1.35, Ubuntu 24.04) нет.
- Журналы, приватные архивы, `window.tar`, хэши и копия SQLite остались локально; в отчёт включены
  только агрегаты.
- Для R2: создавать тестовый архив через GNU tar либо в pax-формате с дробными mtime (или
  сравнивать с допуском/целыми секундами); помощник установки и его реальный путь возврата менять не
  требуется — репетиция точного возврата PASS.

## Итог

**FAIL.** `PIN` — PASS, `WINDOW_CONTRACTS` — **FAIL** (28 passed / 1 failed): новая проверка кандидата
`test_failed_control_restores_exact_installed_code` детерминированно падает на `tar --compare` из-за
потери подсекундной точности mtime при создании тестового архива через Python `tarfile`. `B` и `C`
(рабочее окно) **не выполнялись** — шлюз не изменялся (`NRestarts=0`, `HEALTHY`, HTTPS 200).
Сам помощник рабочего окна работоспособен: репетиция точного возврата из фактического архива R2 —
`EXACT_ROLLBACK=PASS`, `window.tar` собран (`859c377b…`). Требуется R2 (исправление фикстуры), после
чего окно можно готовить к запуску.
