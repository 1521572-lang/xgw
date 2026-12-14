# ThinkCentre · P1 · Установка GUI 06fbbf65 в согласованное окно

Flash, установите принятый пакет только после явного согласования владельцем окна с доступом к местной консоли и краткой остановкой `xgw.service`. В последнем отчёте снимок был несвежим и показывал `DEGRADED`. Проверьте текущий снимок при подготовке окна. Продолжайте только при свежем `HEALTHY` и выполнении остальных условий раздела A. Эта карточка заменяет прежнее задание установки архива `d5026fb9`. [Приёмка комплекта](https://github.com/1521572-lang/xgw/blob/6dc7c2ad1a05086f24275c42c1a3c38fe92f0395/docs/reports/2026-12-14T0856Z_p1-gui-window-archive.md) · [Проверка рабочей копии для отката](https://github.com/1521572-lang/xgw/blob/6a5fbdeef5dfb8a8b3f4d812b87a1cc2037de52e/docs/reports/2026-12-14T0433Z_p1-gui-backup-unit-reference.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-live-window-2026-12-14-06fbbf65` |
| Исходник Linux-архива и значение --candidate | `06fbbf65bd517adbe1fdcd47b5690b60ae564a6b` |
| SHA помощника установки | `88ded7e6273168faa24699e3f27a98e626b7a38a` |
| ТЗ помощника установки и бандл | `89796462f2e4b63acb477f8158c1862b06e29f50` · `b3dfa3923b9b1a58ab39f1f11d23c79859d15179fdfc045cc8066908d16810cc` (SHA-256) |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Источник внешнего xgw.service | `ca7bc7a9a5953c78b915b66702b4dbd0d111ca13` |
| SHA-256 внешнего юнита | `bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719` |
| SHA-256 Linux-архива | `2748227c5d9ce79badbf09f087acea9a733b376edc94727444b59d991217f273` |
| SHA-256 window.tar | `a049de25a804d3fd74e524b3d204731a1d966daa422b3dce84d5c0a25188bbc1` |
| Состав файлов приложения | 631 до окна, 635 после обновления |

## A. Готовность

Используйте принятые release.tar.gz и window.tar, сохранённые после проверки комплекта. При отсутствии window.tar восстановите его из `88ded7e6` командой раздела A ТЗ проверки комплекта и сверьте хеш. Для CURRENT_PAYLOAD_SHA256 прочитайте отдельную запись, сохранённую при подготовке рабочей копии. [ТЗ проверки комплекта 89796462](https://github.com/1521572-lang/xgw/blob/89796462f2e4b63acb477f8158c1862b06e29f50/docs/handoff/P1-GUI-WINDOW-ARCHIVE-THINKCENTRE-2026-12-14.md).

Из сверенной распаковки window.tar выполните без sudo `PYTHONPATH=.:src python3 -B -P -m docs.helpers.install_code_runtime gui-snapshot`. Нужны `state=HEALTHY`, `ready=true` и код 0. Если снимок не готов или владелец ещё не подтвердил окно, статус `APPLY=SKIPPED`. При изменении причины отложения опубликуйте отчёт по разделу D. Для продолжения сверьте рабочую копию командой `tar --compare --numeric-owner --directory=/`, полный хеш внешнего юнита, состояние служб, прямой и проксированный HTTPS, DHCP, подключение перехвата и `PRAGMA quick_check`. Любое расхождение откладывает окно.

После согласования сохраните локально резервную копию SQLite через `.backup`, состояния юнитов, хеши конфигурации и внешнего юнита. Приватные файлы и запись согласования остаются на ThinkCentre.

## B. Установка в согласованное окно

Задайте абсолютные RELEASE_ARCHIVE, WINDOW_ARCHIVE, CURRENT_PAYLOAD и независимо записанный CURRENT_PAYLOAD_SHA256. Задайте APPROVED_WINDOW=gui-06fbbf65 только после явного согласования владельцем. Для sudo сначала используйте точную команду с -n. Сверка готовности повторяется прямо перед вызовом помощника.

~~~bash
set -euo pipefail
umask 077
[[ "${APPROVED_WINDOW:-}" == gui-06fbbf65 ]]
[[ "${RELEASE_ARCHIVE:?}" = /* && "${WINDOW_ARCHIVE:?}" = /* && "${CURRENT_PAYLOAD:?}" = /* ]]
[[ "${CURRENT_PAYLOAD_SHA256:?}" =~ ^[0-9a-f]{64}$ ]]
code=06fbbf65bd517adbe1fdcd47b5690b60ae564a6b
release_sha=2748227c5d9ce79badbf09f087acea9a733b376edc94727444b59d991217f273
window_sha=a049de25a804d3fd74e524b3d204731a1d966daa422b3dce84d5c0a25188bbc1
unit_sha=bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719
printf '%s  %s\n' "$release_sha" "$RELEASE_ARCHIVE" "$window_sha" "$WINDOW_ARCHIVE" \
    "$CURRENT_PAYLOAD_SHA256" "$CURRENT_PAYLOAD" | sha256sum --strict -c - >/dev/null
printf '%s  %s\n' "$unit_sha" /etc/systemd/system/xgw.service | sha256sum --strict -c -

stage=$(sudo -n mktemp -d /var/backups/xgw-proton-window.XXXXXXXX)
sudo -n install -m 0600 -- "$WINDOW_ARCHIVE" "$stage/window.tar"
sudo -n install -m 0600 -- "$RELEASE_ARCHIVE" "$stage/release.tar.gz"
sudo -n install -m 0600 -- "$CURRENT_PAYLOAD" "$stage/current-payload.tar"
printf '%s  %s\n' "$window_sha" "$stage/window.tar" "$release_sha" "$stage/release.tar.gz" \
    "$CURRENT_PAYLOAD_SHA256" "$stage/current-payload.tar" | sudo -n sha256sum --strict -c -
sudo -n tar --compare --numeric-owner --directory=/ --file="$stage/current-payload.tar"
sudo -n tar -xf "$stage/window.tar" -C "$stage"
sudo -n /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$stage:$stage/src" /usr/bin/python3 -B -P -m docs.helpers.install_code_runtime \
    gui-snapshot
unit="${stage##*/}.service"
printf 'PRIVATE_STAGE=%s\nPRIVATE_UNIT=%s\n' "$stage" "$unit"
sudo -n /usr/bin/systemd-run --unit="$unit" --wait --collect --property=Type=exec \
    --property=UMask=0077 /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$stage:$stage/src" /usr/bin/python3 -B -P -m docs.helpers.proton_code_live \
    --work "$stage" --candidate "$code"
~~~

В окне используется проверенный помощник точечной замены кода. Полный установщик, миграция БД и вмешательство в ядра относятся к отдельным работам. При прерывании окна или `ROLLBACK=FAILED` сохраните комплект и передайте владельцу результат с местной консоли. Повтор согласовывается после сверки состояния.

## C. Приёмка на рабочем столе

При `APPLY=PASS` повторите проверки шлюза из A и сравните 635 файлов с распаковкой принятого архива через `install_code_readiness`. Сверьте хеши настроек, исторический юнит, SQLite и журнал окна. При `ROLLBACK=PASS` подтвердите исходный набор из 631 файла и работоспособность шлюза. Установку для проверки отката повторно не запускайте.

В пользовательском сеансе проверьте одно окно Proton после `xgw gui`, семь встроенных разделов, подсказки при наведении и обе темы с возвратом прежней темы. Проверьте график на четырёх свежих отсчётах, остановку при сворачивании и возобновление после возврата. Проверьте текущий значок трея и открытие того же окна. В браузере обновите `/` и `/zapret2`. В чистой сессии открытие `/` должно вернуть страницу входа и 200, `/api/state` — 401, `/login` — 404. При естественном `DEGRADED` после приёмки отметьте, появилось ли предупреждение и сохранились ли метрики. Если такого состояния в окне не было, достаточно свидетельства из VM, искусственно вызывать отказ не требуется.

## D. Отчёт

В docs/thinkcentre-updates опубликуйте docs/reports/<UTC>_p1-gui-live-window-06fbbf65.md с SHA карточки, исходника Linux-архива, помощника и базовой ревизии, а также SHA-256 Linux-архива и window.tar. Укажите WINDOW, BASELINE, APPLY, ROLLBACK, HOST, GUI, WAN, TRAY и WEB. Для пропуска или ошибки отметьте первую причину. Приватные пути, файлы, сумму копии, ответы панели, SQLite и данные сеансов сохраните локально.
