# ThinkCentre · P1 · Установка GUI 77877ecd в согласованное окно

Flash, это рабочая карточка для принятого GUI `77877ecd` и помощника `44ac3e01`. Она заменяет карточку установки пакета `06fbbf65`. В последнем рабочем чтении статус был `DEGRADED`, отвечали 2 из 5 участников. Установка доступна только при свежем `HEALTHY`, совпавшей копии для отката и явном согласовании владельцем окна с местной консолью и кратким перезапуском `xgw.service`. При отсутствии допуска выполните доступные чтения и запишите `APPLY=SKIPPED`. [Отчёт рабочего чтения](https://github.com/1521572-lang/xgw/blob/cca6f0003b84d398ce4a999e30a1b749a8bcfad0/docs/reports/2026-12-14T1944Z_p1-gui-live-window-77877ecd-preflight.md) · [Приёмка отката](https://github.com/1521572-lang/xgw/blob/3d902c0b4f07310b8a5ec6073b343171a13488fb/docs/reports/2026-12-14T1956Z_p1-gui-window-status-rollback.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-live-window-2026-12-14-77877ecd-44ac3e01` |
| Исходник Linux-архива и `--candidate` | `77877ecde63c46392c739c0f8c4e80df4706f88a` |
| SHA-256 Linux-архива | `02997bc262457f950b9af8bd8107bfc5f4e9aaa4dd36771bea721b57885e8d0f` |
| Помощник и исходник window.tar | `44ac3e01d2259f1ba81ac36baebfc071d9ef0dca` |
| ТЗ помощника | `cf6c54168d46c98358d645c1445a28068fe46507` |
| Родитель и предок бандла | `48377dc895c5ed650b521e1982e05662298877df` |
| SHA-256 бандла | `b48d1697ede626db1730a623acb3c8cf4a2a78cc20aec091be2de8c79c4d6f4e` |
| SHA-256 window.tar | `0afca9504a916842fcbd1e6525138128322338198ccfa7d6575fb6436736e7cb` |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Источник внешнего `xgw.service` | `ca7bc7a9a5953c78b915b66702b4dbd0d111ca13` |
| SHA-256 внешнего юнита | `bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719` |
| Состав файлов приложения | 631 до окна, 635 после обновления |

## A. Закрепление комплекта

Укажите полный `TASK_SHA` коммита публикации этой карточки и абсолютный `RELEASE_ARCHIVE` сохранённого пакета. Для восстановления пакета из исходников используйте прежнюю проверенную сборку с совпадением SHA-256. Этот раздел только готовит временные файлы и не требует sudo. [Восстановление пакета](https://github.com/1521572-lang/xgw/blob/49afff47ba1d1e4146378610b48238752a0c7f62/docs/handoff/P1-GUI-PACKAGED-HANDOVER-TRAY-R2-THINKCENTRE-2026-12-14.md#a-закрепление-пакета-и-стенда).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
[[ "${RELEASE_ARCHIVE:?}" = /* && -f "$RELEASE_ARCHIVE" ]]
code=77877ecde63c46392c739c0f8c4e80df4706f88a
helper=44ac3e01d2259f1ba81ac36baebfc071d9ef0dca
parent=48377dc895c5ed650b521e1982e05662298877df
helper_task=cf6c54168d46c98358d645c1445a28068fe46507
report=3d902c0b4f07310b8a5ec6073b343171a13488fb
card=docs/handoff/P1-GUI-LIVE-WINDOW-77877ECD-THINKCENTRE-2026-12-14.md
bundle_file=docs/handoff/artifacts/xgw-p1-gui-window-status-rollback.bundle
ref=refs/heads/codex/gui-live-window-77877ecd-20261214
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-window-live.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$code" 1914cda32d140b71616a1557dafd83abffc46d3e
git -C "$repo" merge-base --is-ancestor "$report" "$task"
git -C "$repo" merge-base --is-ancestor "$helper_task" "$report"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$helper_task" -- "$bundle_file")" = "$helper_task"
git -C "$repo" show "$helper_task:$bundle_file" >"$pin_dir/helper.bundle"
printf '%s  %s\n' b48d1697ede626db1730a623acb3c8cf4a2a78cc20aec091be2de8c79c4d6f4e "$pin_dir/helper.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/helper.bundle"
test "$(git bundle list-heads "$pin_dir/helper.bundle")" = "$helper $ref"
git -C "$repo" fetch --no-tags "$pin_dir/helper.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$helper"
test "$(git -C "$repo" rev-parse "$helper^")" = "$parent"
WINDOW_ARCHIVE="$pin_dir/window.tar"
git -C "$repo" archive --format=tar -o "$WINDOW_ARCHIVE" "$helper" -- src \
    docs/helpers/proton_code_live.py docs/helpers/proton_code_rehearsal.py \
    docs/helpers/install_code_live.py docs/helpers/install_code_readiness.py \
    docs/helpers/install_code_runtime.py
git -C "$repo" archive -o "$pin_dir/installed-base.tar" 1914cda32d140b71616a1557dafd83abffc46d3e
printf '%s  %s\n' 0afca9504a916842fcbd1e6525138128322338198ccfa7d6575fb6436736e7cb "$WINDOW_ARCHIVE" \
    02997bc262457f950b9af8bd8107bfc5f4e9aaa4dd36771bea721b57885e8d0f "$RELEASE_ARCHIVE" | sha256sum --strict -c -
printf 'PIN=PASS\n'
~~~

## B. Чтения перед согласованием

От обычного пользователя запустите проверку снимка из сверенной распаковки комплекта.

~~~bash
view=$(mktemp -d /var/tmp/xgw-window-view.XXXXXXXX)
tar -xf "$WINDOW_ARCHIVE" -C "$view"
snapshot_rc=0
PYTHONPATH="$view:$view/src" /usr/bin/python3 -B -P -m docs.helpers.install_code_runtime gui-snapshot \
    || snapshot_rc=$?
printf 'SNAPSHOT RC=%s\n' "$snapshot_rc"
~~~

Запишите код выхода, свежесть, число отвечающих участников и причины отказа. Нужны `state=HEALTHY`, `ready=true` и код 0. Сверьте 631 файл рабочей базы с `install_code_readiness`, хеш внешнего юнита, состояние служб, перехват, DHCP, прямой и проксированный HTTPS и SQLite `PRAGMA quick_check` через подключение только для чтения. Сопоставьте устройства для `/var/backups`, `/opt/xgw/lib`, `/opt/xgw` и `/usr/local/bin`. Подготовка отката проходит на одном устройстве.

Прочитайте `CURRENT_PAYLOAD_SHA256` из записи, созданной при подготовке приватной копии. Сверьте SHA-256 и сравните архив с диском через `tar --compare --numeric-owner --directory=/`. При недоступной записи или несовпадении отложите окно. Для чтений, которым нужны повышенные права, сначала используйте точную команду с `sudo -n`. Точка отсчёта и результаты разных чтений должны оставаться локально до согласования. [Приёмка копии для отката](https://github.com/1521572-lang/xgw/blob/6a5fbdeef5dfb8a8b3f4d812b87a1cc2037de52e/docs/reports/2026-12-14T0433Z_p1-gui-backup-unit-reference.md).

Если снимок не готов или владелец ещё не согласовал окно, остановитесь на `APPLY=SKIPPED`. Повторяйте чтения перед согласованным окном или при сообщении об изменившемся состоянии. Перед применением сохраните локально резервную копию SQLite через `.backup`, состояния юнитов и хеши настроек.

## C. Применение после согласования

Запустите этот блок из согласованного окна с доступом к местной консоли. Задайте `APPROVED_WINDOW=gui-77877ecd` только после явного согласования владельцем. Укажите абсолютные пути к принятому `RELEASE_ARCHIVE`, `WINDOW_ARCHIVE` из A и `CURRENT_PAYLOAD`. Возьмите `CURRENT_PAYLOAD_SHA256` из независимой записи. Повторная сверка выполняется по приватным копиям, а снимок читается прямо перед запуском. Рабочее окно Xray ведётся отдельно.

~~~bash
set -euo pipefail
umask 077
[[ "${APPROVED_WINDOW:-}" == gui-77877ecd ]]
[[ "${RELEASE_ARCHIVE:?}" = /* && "${WINDOW_ARCHIVE:?}" = /* && "${CURRENT_PAYLOAD:?}" = /* ]]
[[ "${CURRENT_PAYLOAD_SHA256:?}" =~ ^[0-9a-f]{64}$ ]]
code=77877ecde63c46392c739c0f8c4e80df4706f88a
release_sha=02997bc262457f950b9af8bd8107bfc5f4e9aaa4dd36771bea721b57885e8d0f
window_sha=0afca9504a916842fcbd1e6525138128322338198ccfa7d6575fb6436736e7cb
unit_sha=bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719
printf '%s  %s\n' "$release_sha" "$RELEASE_ARCHIVE" "$window_sha" "$WINDOW_ARCHIVE" \
    "$CURRENT_PAYLOAD_SHA256" "$CURRENT_PAYLOAD" | sudo -n sha256sum --strict -c --status -
printf '%s  %s\n' "$unit_sha" /etc/systemd/system/xgw.service | sha256sum --strict -c -

stage=$(sudo -n mktemp -d /var/backups/xgw-proton-window.XXXXXXXX)
sudo -n install -m 0600 -- "$WINDOW_ARCHIVE" "$stage/window.tar"
sudo -n install -m 0600 -- "$RELEASE_ARCHIVE" "$stage/release.tar.gz"
sudo -n install -m 0600 -- "$CURRENT_PAYLOAD" "$stage/current-payload.tar"
printf '%s  %s\n' "$window_sha" "$stage/window.tar" "$release_sha" "$stage/release.tar.gz" \
    "$CURRENT_PAYLOAD_SHA256" "$stage/current-payload.tar" | sudo -n sha256sum --strict -c --status -
sudo -n tar --compare --numeric-owner --directory=/ --file="$stage/current-payload.tar"
sudo -n tar -xf "$stage/window.tar" -C "$stage"
sudo -n /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$stage:$stage/src" /usr/bin/python3 -B -P -m docs.helpers.install_code_runtime \
    gui-snapshot
unit_name="${stage##*/}.service"
printf 'PRIVATE_STAGE=%s\nPRIVATE_UNIT=%s\n' "$stage" "$unit_name"
sudo -n /usr/bin/systemd-run --unit="$unit_name" --wait --collect --property=Type=exec \
    --property=UMask=0077 /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$stage:$stage/src" /usr/bin/python3 -B -P -m docs.helpers.proton_code_live \
    --work "$stage" --candidate "$code"
~~~

Сохраните журнал временного юнита. При `ROLLBACK=PASS` проверьте исходные 631 файл и работоспособность шлюза. При `ROLLBACK=FAILED` или прерывании сохраните приватный комплект и передайте владельцу состояние с местной консоли. Повторное применение проводится после сверки и нового согласования.

## D. Приёмка и отчёт

При `APPLY=PASS` сверьте 635 файлов, состояние служб, местный и проксированный HTTPS, настройки, внешний юнит и SQLite. В пользовательском сеансе проверьте открытие GUI, семь встроенных разделов, подсказки кнопок, обе темы с возвратом прежней, четыре свежих WAN-отсчёта, приостановку графика при сворачивании и возобновление после возврата. Повторный запуск и левый клик по трею должны открыть то же окно; средний щелчок открывает быстрые действия, Esc закрывает их. Проверьте `/` и `/zapret2`, а в чистой сессии ответы `/` 200, `/api/state` 401 и `/login` 404. При естественном `DEGRADED` отметьте предупреждение и доступность метрик. Для искусственного отказа используется уже принятый стенд.

Опубликуйте `docs/reports/<UTC>_p1-gui-live-window-77877ecd.md` с SHA карточки, пакета, помощника и рабочего основания, SHA-256 Linux-архива и window.tar. Укажите `PIN`, `BASELINE`, `HOST`, `APPLY`, `ROLLBACK`, `GUI`, `WAN`, `TRAY`, `WEB`. При пропуске запишите первую причину. Приватные пути и файлы, запись согласования, контрольная сумма рабочей копии, ответы панели и данные сеансов остаются на ThinkCentre.
