# ThinkCentre · P1 · Установка актуального GUI в согласованное окно

Flash, установите принятый пакет только после явного подтверждения владельцем окна с доступом к местной консоли. В окно входит краткая остановка `xgw.service`; сборка, точный откат и приватная копия уже проверены. Если окно ещё не согласовано, выполните только разрешённую сверку в режиме чтения и при изменении состояния опубликуйте отчёт с причиной. [Отчёт о рабочей копии для отката](https://github.com/1521572-lang/xgw/blob/6a5fbdeef5dfb8a8b3f4d812b87a1cc2037de52e/docs/reports/2026-12-14T0433Z_p1-gui-backup-unit-reference.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-live-window-2026-12-14-d5026fb9` |
| Исходник принятого Linux-архива и значение `--candidate` | `d5026fb925b52c9f11c6c9590cfd45a9f559ad9e` |
| SHA помощника установки | `3f9256d03c17c9eda2a4a1f1b985f64602a15c8c` |
| ТЗ помощника установки | `7d5e7662060cc9e8e72206fff0c58c058362654e` |
| Помощник и ТЗ копии | `858b73f93f5267e1c464d93617794809a08e4a84` · `f06367dbcf22cff6d20d3bd29c6244a91bd409bd` |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Действующий `xgw.service` | `ca7bc7a9a5953c78b915b66702b4dbd0d111ca13` |
| SHA-256 действующего юнита | `bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719` |
| SHA-256 принятого Linux-архива | `0c87376020263c2374d5a9e2a5b9ddab073ea5bf48730cc98e046efddb1f8b63` |
| SHA-256 принятого `window.tar` | `883d96cd3b4e40009c73d018949ba9551a9f1bc7e17a0c88c629f9d8ec17eefb` |
| Состав файлов приложения | 631 до окна, 635 после обновления |

## A. Готовность

Используйте Linux-архив из отчёта о двух совпавших сборках. `window.tar` берётся из принятого комплекта либо собирается командой фазы A ТЗ `7d5e7662` из помощника `3f9256d0`. Для `CURRENT_PAYLOAD_SHA256` прочитайте отдельную запись, сохранённую при подготовке копии рабочей установки. Входные архивы и их хеши храните локально.

Сверьте архив с рабочим деревом `tar --compare --numeric-owner --directory=/` и полный хеш действующего юнита. На местной консоли подтвердите `HEALTHY`, рабочие ядра, прямой и проксированный HTTPS, DHCP, состояние перехвата и `PRAGMA quick_check`. Сохраните локально резервную копию SQLite через `.backup`, состояния юнитов, контрольные суммы конфигурации и юнита. При любом расхождении отложите окно до нового решения.

## B. Установка только после согласования

В новой оболочке задайте абсолютные пути `RELEASE_ARCHIVE`, `WINDOW_ARCHIVE` и `CURRENT_PAYLOAD`, независимо записанное `CURRENT_PAYLOAD_SHA256` и укажите `APPROVED_WINDOW=gui-d5026fb9` только после явного подтверждения владельцем. Для sudo сначала используйте точную команду с `-n` по AGENTS.md.

~~~bash
set -euo pipefail
umask 077
[[ "${APPROVED_WINDOW:-}" == gui-d5026fb9 ]]
[[ "${RELEASE_ARCHIVE:?}" = /* && "${WINDOW_ARCHIVE:?}" = /* && "${CURRENT_PAYLOAD:?}" = /* ]]
[[ "${CURRENT_PAYLOAD_SHA256:?}" =~ ^[0-9a-f]{64}$ ]]
code=d5026fb925b52c9f11c6c9590cfd45a9f559ad9e
release_sha=0c87376020263c2374d5a9e2a5b9ddab073ea5bf48730cc98e046efddb1f8b63
window_sha=883d96cd3b4e40009c73d018949ba9551a9f1bc7e17a0c88c629f9d8ec17eefb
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
unit="${stage##*/}.service"
printf 'PRIVATE_STAGE=%s\nPRIVATE_UNIT=%s\n' "$stage" "$unit"
sudo -n /usr/bin/systemd-run --unit="$unit" --wait --collect --property=Type=exec \
    --property=UMask=0077 /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$stage:$stage/src" /usr/bin/python3 -B -P -m docs.helpers.proton_code_live \
    --work "$stage" --candidate "$code"
~~~

Разрешён только проверенный помощник точечной замены кода. Полный установщик, миграция БД, смена режима перехвата и перезапуск ядер остаются отдельными этапами. Помощник проверяет возврат при ошибке. Если окно прервалось или сам возврат не прошёл, сохраните приватный комплект и передайте владельцу результат с местной консоли. Повтор согласовывается после сверки состояния.

## C. Приёмка на рабочем столе

При `APPLY=PASS` повторите A и сверьте 635 файлов с распаковкой принятого Linux-архива через `install_code_readiness`. Если был `ROLLBACK=PASS`, подтвердите исходные 631 файл, исторический юнит, свежий `HEALTHY` и работоспособность шлюза.

В пользовательском сеансе проверьте одно рабочее окно Proton после `xgw gui`, всплывающие подсказки, семь встроенных разделов и обе темы с возвратом прежней темы. Отдельно проверьте график на четырёх свежих отсчётах, остановку при сворачивании и возобновление после возврата. Проверьте уже используемый основной значок трея, его быстрые действия без выполнения команд шлюза и открытие того же окна. В браузере обновите `/` и `/zapret2`, проверьте `/login` на отдельной сессии.

## D. Отчёт

В `docs/thinkcentre-updates` опубликуйте `docs/reports/<UTC>_p1-gui-live-window.md` с SHA публикации ТЗ, исходника Linux-архива, помощника и базовой ревизии, а также SHA-256 Linux-архива и `window.tar`. Зафиксируйте WINDOW, BASELINE, APPLY, ROLLBACK, HOST, GUI, WAN, TRAY и WEB. Для пропущенной или неудачной фазы укажите первую причину. Частные пути, файлы, контрольную сумму копии, ответы панели, SQLite и данные сеансов сохраните только локально.
