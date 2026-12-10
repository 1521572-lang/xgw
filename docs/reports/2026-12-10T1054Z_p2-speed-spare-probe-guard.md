# ThinkCentre · P2 · сохранность проверки запасного при замере скорости

Кандидат `f0b1ca1` добавляет охрану дополнительной пробы запасного при замере его скорости: в
`Daemon._ping_spare` при заданном `probe_target` или незавершённой диагностике (`_diag_partial`) проба
не выполняется, поэтому прежние вердикт проверки и RTT сохраняются; после восстановления следующая
ручная проба снова выполняется. Само изменение — 3 строки и по смыслу корректно. Однако **собственная
новая проверка кандидата падает детерминированно**: `ROUND` завершился с `RC=1`, 53 passed / 2 failed.
Первая ошибка — `OverflowError: cannot convert float infinity to integer` в
`Daemon._pacing` (`snapshot["scan_pacing"] = self._pacing()` при `daemon.tick()`). Итог: `PIN` — PASS,
`ROUND` — **FAIL**, `PROBE`/`PANEL`/`APP` — PASS. Вердикт: **FAIL** (нужен R2).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-speed-spare-probe-guard-2026-12-10-f0b1ca15` |
| SHA ТЗ (коммит публикации) | `8e5b2db3434bcb2fd927f77230f8bb27d3a7dfda` |
| Кандидат | `f0b1ca150db2e1cef8f138f3330ece5d354da97f` |
| Родитель и предок бандла | `e1fc2bfcf0c988f78c68cec4391652d99f7105de` |
| Ветка бандла | `refs/heads/test/p2-speed-spare-probe-guard-20261210` |
| SHA-256 бандла | `7ab4af83294e90130df02cf54f92b40ffce30dc48aee48e83840d70498eafeb3` — **совпал** |
| Хост | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро **`7.0.0-44-generic`**, QEMU 8.2.2 с KVM |
| VM | Ubuntu 24.04.5 LTS (cloud image), ядро **`6.8.0-147-generic`**, 4 vCPU, 6 ГиБ RAM; Python **3.12.3**, pytest **8.4.2**, Node **18.19.1**, Qt **6.4.2 (PyQt6 6.6.1)** |
| Время UTC | 10:40Z — 10:54Z (один чистый гость) |
| Режим | одноразовая VM (cloud-init, последовательная консоль, результаты через отдельный диск); локальные фикстуры HTTP, панели, приложения и демона; установленный шлюз не участвует |

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | `TASK_SHA` = коммит карточки; sha256 бандла, `bundle verify` (предок `e1fc2bfc…`); кандидат и родитель совпали |
| `ROUND` | **FAIL** | 53 passed / **2 failed** / 0 skipped, `RC=1`, 435,6 с |
| `PROBE` | **PASS** | 2 passed / 0 failed / 0 skipped, 224 deselected по `-k`, `RC=0`, 16,4 с |
| `PANEL` | **PASS** | 138 passed / 0 failed / 0 skipped, `RC=0`, 125,5 с |
| `APP` | **PASS** | 4 passed / 0 failed / 0 skipped, 40 deselected по `-k`, `RC=0`, 15,8 с |

Итого по фазам: **197** тестов выполнено (55 ROUND + 2 PROBE + 138 PANEL + 4 APP), 195 passed /
**2 failed** / 0 errors; средовых пропусков нет.

## Первая ошибка (`ROUND`)

```
tests/test_daemon_main.py:874: in test_spare_speed_preserves_the_scan_until_probe_target_recovers
    _step(daemon)
tests/test_daemon_main.py:90: in _step
    return daemon.tick()
src/xgw/daemon.py:1976: in tick
    self._write_status(view, observatory, signals.xray_ok, checkpoint=True)
src/xgw/daemon.py:8259: in _write_status
    snapshot["scan_pacing"] = self._pacing()  # PR-4: паузы плановых проб (п. 330)
src/xgw/daemon.py:4140: in _pacing
    "next_planned_in_s": round(max(0.0, self.next_scan - self.clock())),
E   OverflowError: cannot convert float infinity to integer
```

Падают обе параметризации новой проверки кандидата:
`test_spare_speed_preserves_the_scan_until_probe_target_recovers[unreachable]` и `[partial]`. Тест сам
задаёт `daemon.next_scan = float("inf")` (и нулевые плановые интервалы), после чего делает шаг
watchdog в состоянии `PROBE_TARGET_UNREACHABLE`; шаг пишет снимок, и `_pacing` округляет бесконечность.

## Разбор

- Изменение кандидата (`_ping_spare`: ранний выход при `probe_target`/`_diag_partial`) —
  3 строки в `src/xgw/daemon.py`, логически соответствует карточке и не содержит округлений.
- `Daemon._pacing` кандидат **не менял**: строка `"next_planned_in_s": round(max(0.0, self.next_scan -
  self.clock()))` идентична родителю `e1fc2bfc` (проверено сравнением исходников). То есть дефект
  «`next_scan` может быть `inf`, а `_pacing` его округляет» существует и до кандидата, но новая
  проверка кандидата его не учитывает и детерминированно падает.
- Детерминированность подтверждена: в гостевом прогоне падают обе параметризации, а на хосте
  (`.venv`, тот же исходник кандидата) повтор того же теста даёт `2 failed, 53 deselected` с той же
  `OverflowError` (лог: `hostcheck/repro/host-repro.log`).
- Остальные фазы (`PROBE`, `PANEL`, `APP`) прошли; остальные 53 теста `test_daemon_main.py` — без
  провалов.

## Что нужно для приёмки (R2)

1. Либо не задавать в новой проверке `next_scan = float("inf")` (например, моделировать отключённые
   интервалы без бесконечного срока), либо
2. Обработать бесконечный/`None` срок в `Daemon._pacing` (например, `math.isfinite` →
   `next_planned_in_s` = `None`/крупное значение), если такой режим достижим в реальной работе.

## Отклонения и замечания

- Один прогон, чистый гость; перезапуск не потребовался — оба варианта теста падают детерминированно.
- `PROBE` и `APP` выполнялись по фильтрам карточки (224 / 40 deselected) — предусмотрено карточкой.
- Все ответы панели и демона подменялись локальными фикстурами; настройки писались во временные
  каталоги.
- Гость развёрнут из подготовленного базового образа Ubuntu 24.04.5; фазы выполнялись в одноразовом
  overlay-диске с чистым репозиторием.

## Границы

- Установленный шлюз в прогоне не участвовал.
- Коды входа, cookies, адреса серверов и сырые сетевые журналы остались внутри гостя.

## Итог

**FAIL.** `PIN` — PASS; `PROBE`, `PANEL` и `APP` — PASS, но `ROUND` — **FAIL** (`RC=1`,
2 failed / 53 passed): новая проверка кандидата
`test_spare_speed_preserves_the_scan_until_probe_target_recovers[unreachable|partial]` детерминированно
падает с `OverflowError: cannot convert float infinity to integer` в `Daemon._pacing` из-за
`next_scan = float("inf")`. Кандидат `f0b1ca150db2e1cef8f138f3330ece5d354da97f` на родителе
`e1fc2bfcf0c988f78c68cec4391652d99f7105de` не проходит собственные проверки — требуется R2.
