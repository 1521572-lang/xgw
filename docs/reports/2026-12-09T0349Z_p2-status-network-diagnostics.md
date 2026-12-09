# ThinkCentre · P2 · проверки хостов и bootstrap-DNS в снимке демона

**Вердикт: FAIL.** Продуктовое поведение кандидата `1a2ce1e9` работает: `read_status`/`collect_status`
нормализуют `probe_hosts` и `resolvers` (отбрасывают повреждённые элементы, сохраняют действительные
наблюдения, прежний хост и время проверки), CLI применяет ту же проверку к разовому снимку из
SQLite, Web-панель фильтрует неверные формы ответов, а `hosts.describe` больше не ставит отметку
активного при неизвестном `current` — это подтверждают все зачётные проверки, кроме двух **новых
тестов кандидата, которые детерминированно падают из-за неверных ожиданий**:
`tests/test_panel.py::test_state_keeps_valid_network_observations` ждёт **немаскированный** URL
(`https://probe.example/a`), хотя панель по штатному дизайну маскирует все URL до
`https://probe.example/…`; `tests/test_panel_reads_web.cjs` (тест «network notes ignore damaged
rows…») ждёт разделитель `, ` между хостами, тогда как `app.js` штатно соединяет их через `; `.
Из-за этого `WEB` — 27/28, `PANEL` — 99/100, итог **448/450**, вердикт FAIL; для приёмки нужен R2 с
исправленными ожиданиями. Остальные фазы прошли: `PIN=PASS`, `STATUS` 117/117, `PROBES` 31/31,
`LAN` 45/45, `CLI` 77/77, `SCAN` 4/4, `MODEL` 18/18, `QT` 30/30.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-status-network-diagnostics-2026-12-09-1a2ce1e9` |
| SHA ТЗ (коммит публикации) | `4dc2c5e17a58d3deca01b02e3e0651721a95d6d9` |
| Кандидат | `1a2ce1e9c887468abcee5b40c4defc85a8883d7a` |
| Родитель и предок бандла | `8148b79aeb28280fdc11b30db818428addab8f1d` |
| Ветка бандла | `refs/heads/test/p2-status-network-diagnostics-20261209` |
| SHA-256 бандла | `35ede2ea8a38665e9f31cade410e293a11363ca60cd81e311beb540485a10c40` — **совпал** |
| Хост | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро **`7.0.0-44-generic`**, QEMU с KVM; load average в период прогона ≈ 6,1–9,5 на 4 ядрах |
| VM | Ubuntu 24.04.5 LTS (cloud image без SSH-входа), ядро **`6.8.0-147-generic`**, 4 vCPU, 6 ГиБ RAM; Python **3.12.3**, pytest **8.4.2**, Node **18.19.1**, Qt **6.4.2** (PyQt6 6.6.1) |
| Время UTC | 03:32Z — 03:44Z (полный прогон); 03:47Z — 03:49Z (верификация в том же гостевом образе) |
| Режим | одноразовая VM **без входа по SSH** (cloud-init, последовательная консоль, результаты через отдельный диск); временный префикс, фикстуры и демонстрационные HTTP-интерфейсы на loopback; установленный шлюз не участвует |

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | `TASK_SHA` = коммит карточки; sha256 бандла, `bundle verify` (предок `8148b79a…`); кандидат и родитель совпали |
| `WEB` | **FAIL** | **27 passed / 1 failed** из 28, `RC=1`, 6,4 с — новый тест «network notes ignore damaged rows…» |
| `PANEL` | **FAIL** | **99 passed / 1 failed** из 100, `RC=1`, 129,0 с — новый `test_state_keeps_valid_network_observations` |
| `STATUS` | **PASS** | 117 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 30,3 с |
| `PROBES` | **PASS** | 31 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 185,6 с |
| `LAN` | **PASS** | 45 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 15,2 с |
| `CLI` | **PASS** | 77 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 148,2 с |
| `SCAN` | **PASS** | 4 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 30,1 с |
| `MODEL` | **PASS** | 18 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 4,2 с |
| `QT` | **PASS** | 30 passed / 0 failed / 0 errors / 0 skipped, `RC=0`, 70,0 с (`offscreen`) |

Итого по фазам: **450** тестов, **448 passed / 2 failed / 0 errors / 0 skipped**.

## Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `fetch` по `TASK_SHA` (HTTP/1.1), `log -1 --format=%H -- <карточка>` | **PASS** |
| SHA-256 бандла, `bundle verify` (предок `8148b79a…`) | **PASS** (`35ede2ea…`) |
| `fetch` из бандла, кандидат и родитель | `1a2ce1e9…` / `8148b79a…` — **совпали** |
| `candidate^` | равен родителю `8148b79aeb28280fdc11b30db818428addab8f1d` |
| Состав кандидата (8 файлов, +170/−9) | `src/xgw/watch/status_snapshot.py` (+49: `_valid_probe_host`, `_valid_resolver_result`, `normalize_network_diagnostics`), `src/xgw/watch/status.py` (+7/−2), `src/xgw/watch/hosts.py` (+2/−2: отметка активного только при известном `current`), `src/xgw/ui/app.js` (+6/−4), `tests/test_runtime.py` (+32), `tests/test_cli_commands.py` (+35), `tests/test_panel.py` (+17), `tests/test_panel_reads_web.cjs` (+21/−4) |

## Причина FAIL: два новых теста кандидата с неверными ожиданиями

### `PANEL`: ожидание немаскированного URL

```text
tests/test_panel.py:1211: in test_state_keeps_valid_network_observations
    assert state["probe_hosts"] == {"current": host["url"], "hosts": [host]}
E   AssertionError: assert {'current': '…https://probe.example/…'…} == {'current': '…https://probe.example/a'…}
```

Панель по штатному дизайну маскирует все URL при отдаче состояния (`masking.mask_obj` →
`https://<host>/…`): это существующее поведение всей панели, а не изменение кандидата. Проба в том же
госте (кандидатский модуль `xgw.masking`) подтверждает:

```text
mask_url: probe.example
mask_text: Проверочные хосты: probe.example url=https://probe.example/…
mask_obj: {"probe_hosts": {"current": "https://probe.example/…",
           "hosts": [{"host": "probe.example", "url": "https://probe.example/…"}]}}
```

То есть действительные строки и фильтрация повреждённых работают, неверно только ожидание теста
(он сравнивает с исходным `https://probe.example/a`).

### `WEB`: неверный разделитель между хостами

```text
error: The input did not match the regular expression /old\.example, probe\.example — ошибок 2/
actual: 'Проверочные хосты: old.example; probe.example — ошибок 2. bootstrap-DNS: …'
```

`src/xgw/ui/app.js` штатно соединяет строки хостов через `"; "` (`.join("; ")` — это прежнее
поведение, кандидат его не менял), а новый тест ждёт разделитель `", "`. Фильтрация повреждённых
строк при этом работает: предшествующие проверки теста (`note.hidden === false`, отсутствие
«активный» и «unknown» в тексте) проходят, число подтверждённых DNS-проверок («1 из 1») совпадает.

Оба падения **воспроизведены повторно** в том же гостевом образе отдельными запусками:
`tests/test_panel.py::test_state_keeps_valid_network_observations` — `1 failed in 10,65s`;
`node --test tests/test_panel_reads_web.cjs` — `not ok 6` с тем же текстом. Это детерминированные
ошибки ожиданий в новых тестах, а не плавающий сбой и не регрессия продуктового кода.

## Что подтверждено по карточке (продуктовое поведение)

| Требование | Где подтверждено | Итог |
| --- | --- | --- |
| Повреждённые элементы `probe_hosts`/`resolvers` отбрасываются, действительные наблюдения, текущий хост и время проверки сохраняются | `STATUS` `test_read_status_keeps_valid_network_observations` (2 случая: смешанный список и неверные формы), оба режима возраста, байты файла не меняются | **PASS** |
| Прежний формат хоста **без URL** виден без отметки активного | `CLI` `test_status_preserves_valid_network_observations` (`old.example: удачно 0, ошибок 1`, без «(активный)») | **PASS** |
| Число действительных DNS-проверок считается только по записям с явным итогом | `CLI` (`bootstrap-DNS: не отвечают 1 из 2`), `WEB` (1 из 1 при фильтрации) | **PASS** |
| Разовый снимок из SQLite с повреждённой записью bootstrap-DNS | `CLI` `test_one_shot_status_keeps_valid_bootstrap_dns_results` | **PASS** |
| Панель сохраняет действительные строки в авторизованном API | `PANEL` (фильтрация выполняется; падает только сравнение с немаскированным URL) | **частично** |
| Web-панель обрабатывает смешанные списки и поля другого типа, сохраняя статус и число подтверждённых проверок | `WEB` (фильтрация и число проверок верны; падает только разделитель) | **частично** |
| Наблюдение за хостами и резолверами на фикстурах | `PROBES` `tests/test_tspu.py` — 31/31 | **PASS** |

## Остальные фазы

| Фаза | Тестов | Итог | Длительность | Комментарий |
| --- | --- | --- | --- | --- |
| `STATUS` | 117 | **PASS** | 30,3 с | нормализация сетевых наблюдений + все прежние проверки снимка |
| `PROBES` | 31 | **PASS** | 185,6 с | полный `tests/test_tspu.py`: хосты, резолверы, фикстуры |
| `LAN` | 45 | **PASS** | 15,2 с | HTML/`/status.json`, авторизация, GET/HEAD |
| `CLI` | 77 | **PASS** | 148,2 с | текст и JSON, смешанные списки, разовый снимок из SQLite |
| `SCAN` | 4 | **PASS** | 30,1 с | ожидание WAN и скан на восстановлении, мёртвый `probe.url`, очередь |
| `MODEL` | 18 | **PASS** | 4,2 с | `tests/test_gui_model.py` |
| `QT` | 30 | **PASS** | 70,0 с | `tests/test_gui_qt.py`, `offscreen` |

## Отклонения

- Выполнено две загрузки одного одноразового гостевого образа: полный прогон карточки
  (03:32–03:44) и верификация (03:47–03:49) — повтор двух упавших тестов и проба маскирования.
  Обе — без SSH, под обычным пользователем, с отдельными seed и дисками результатов.
- Первый прогон уже дал оба падения; они воспроизведены повторно. Полный набор заново не
  прогонялся: дефект детерминированный (маскирование и разделитель — постоянное поведение),
  повтор не изменил бы вердикт.
- Посторонних прогонов нет: у гостя нет SSH-доступа и сервисов; git-операции по HTTP/1.1, повторы
  fetch не понадобились.

## Очистка

Журналы, JUnit, повторные запуски и проба остались на хосте в `artifacts/` (обезличенные копии;
коды входа, cookies и сырые сетевые журналы в них не попадали). VM, её диск, seed-ISO и диски
результатов удалены. Конфигурация XGW на хосте не менялась: `config.toml` — `89bf2a67…`,
`panel.json` — `b42cd972…`, все юниты (`xgw`, `xgw-xray`, `xgw-singbox-green` — активный слот,
`xgw-dhcp`) активны, состояние шлюза после прогона — **HEALTHY** (с 09.12 02:46), `xgw 0.2.0`.

## Первая ошибка

```text
tests/test_panel.py:1211: in test_state_keeps_valid_network_observations
    assert state["probe_hosts"] == {"current": host["url"], "hosts": [host]}
E   AssertionError: assert {'current': 'https://probe.example/…'} == {'current': 'https://probe.example/a'}
```

и второй детерминированный сбой `WEB` (`tests/test_panel_reads_web.cjs:246`, ожидание `", "` вместо
`"; "`). Причина — неверные ожидания в новых тестах кандидата; продуктовый код ведёт себя штатно
(URL маскируются панелью, хосты разделяются `"; "`). Рекомендация для R2: в `PANEL`-тесте сравнивать
с маскированным URL (`https://probe.example/…`) либо проверять только `host`/`errors`/`current`
через `masking.mask_url`; в `WEB`-тесте ожидать разделитель `"; "` (или проверять подстроки
`old.example` и `probe.example — ошибок 2` без предположения о разделителе).

## Границы

Проверка выполнена в одноразовой VM (KVM, 4 vCPU, 6 ГиБ) при нагрузке хоста ≈ 6,1–9,5 на 4 ядрах.
Панель и LAN-страница — демонстрационные HTTP-интерфейсы на loopback; реальный шлюз, физический
WAN и рабочий стол пользователя не задействованы. Смешанные списки и повреждённые формы
моделировались фикстурами; реальные проверки хостов и DNS в сеть не ходили.

## Итог

`PIN=PASS`, `WEB=FAIL` (27/28), `PANEL=FAIL` (99/100), `STATUS=PASS` (117/117), `PROBES=PASS`
(31/31), `LAN=PASS` (45/45), `CLI=PASS` (77/77), `SCAN=PASS` (4/4), `MODEL=PASS` (18/18),
`QT=PASS` (30/30). Итоговый вердикт — **FAIL**: нормализация сетевых наблюдений реализована и
подтверждена (`STATUS`, `CLI`, `PROBES`, `LAN`), но два новых теста кандидата детерминированно
падают из-за неверных ожиданий — немаскированный URL в панели (панель штатно маскирует URL) и
разделитель `", "` вместо `"; "` в Web-заметке. Для приёмки нужен R2 с исправленными ожиданиями;
регрессий продуктового кода не выявлено.
