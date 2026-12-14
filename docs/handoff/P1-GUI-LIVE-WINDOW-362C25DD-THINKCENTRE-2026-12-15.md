# ThinkCentre · P1 · Установка GUI 362c25dd в согласованное окно

Flash, используйте эту карточку для принятого GUI `362c25dd` и помощника `7013d984`. Она заменяет карточку установки пакета `77877ecd`. В последнем отчёте три снимка на ThinkCentre были свежими. Шлюз оставался `DEGRADED`, отвечали 2 из 5 участников. Установка доступна при свежем `HEALTHY`, совпавшей копии для отката и явном согласовании владельцем окна с местной консолью и кратким перезапуском `xgw.service`. При отсутствии допуска выполните доступные чтения и запишите `APPLY=SKIPPED`. [Сверка рабочего комплекта](https://github.com/1521572-lang/xgw/blob/11e7aa7c82311cefcddeb9ee68edee4c1ceb779e/docs/reports/2026-12-14T2326Z_p1-gui-live-window-362c25dd-preflight.md) · [Приёмка снимка](https://github.com/1521572-lang/xgw/blob/2759f1c49635d0a37c57542e2af96df2bf04ac66/docs/reports/2026-12-14T2346Z_p1-gui-window-snapshot-clock.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-live-window-2026-12-15-362c25dd-7013d984` |
| Исходник Linux-архива и `--candidate` | `362c25dd76f297508ca88ec6c2e9bb2c58a7c609` |
| SHA-256 Linux-архива | `018a1a4981af432649a6efe1184776a391c679d6962dfc7f67936f3466de21a6` |
| Помощник и исходник window.tar | `7013d9845e83416bad6e5cfe3f58944b6d2f9b85` |
| ТЗ помощника | `e6af9f8ffd9c083977e5b22470987fbc6b625a23` |
| Родитель и предок бандла | `3a41253232d6922ae2d19e3ee7c271c4237929fd` |
| SHA-256 бандла | `72e4a5009ad14c25e5dbebce5fb139b90d0f121586c6a3be9c0d58eb840b5f64` |
| SHA-256 window.tar | `b5284aab533f6d7888f768ce2c0dfeda66232f51029241a65501bae5459023c6` |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Источник внешнего `xgw.service` | `ca7bc7a9a5953c78b915b66702b4dbd0d111ca13` |
| SHA-256 внешнего юнита | `bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719` |
| Состав файлов приложения | 631 до окна, 635 после обновления |

## A. Закрепление комплекта

Укажите полный `TASK_SHA` коммита публикации этой карточки и абсолютный `RELEASE_ARCHIVE` сохранённого пакета. Для восстановления пакета из исходников используйте прежнюю проверенную сборку с совпадением SHA-256. Этот раздел только готовит временные файлы и не требует sudo. [Восстановление пакета](https://github.com/1521572-lang/xgw/blob/e6f7bf5ae5442271fb4cb60fda96f51d648eff43/docs/handoff/P1-GUI-PACKAGED-KEYBOARD-THINKCENTRE-2026-12-15.md#b-подготовка-гостя-и-две-сборки).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
[[ "${RELEASE_ARCHIVE:?}" = /* && -f "$RELEASE_ARCHIVE" ]]
code=362c25dd76f297508ca88ec6c2e9bb2c58a7c609
helper=7013d9845e83416bad6e5cfe3f58944b6d2f9b85
parent=3a41253232d6922ae2d19e3ee7c271c4237929fd
helper_task=e6af9f8ffd9c083977e5b22470987fbc6b625a23
report=2759f1c49635d0a37c57542e2af96df2bf04ac66
card=docs/handoff/P1-GUI-LIVE-WINDOW-362C25DD-THINKCENTRE-2026-12-15.md
bundle_file=docs/handoff/artifacts/xgw-p1-gui-window-snapshot-clock.bundle
ref=refs/heads/codex/gui-live-window-362c25dd-20261215
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-window-live.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$code" 1914cda32d140b71616a1557dafd83abffc46d3e
git -C "$repo" merge-base --is-ancestor "$report" "$task"
git -C "$repo" merge-base --is-ancestor "$helper_task" "$report"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$helper_task" -- "$bundle_file")" = "$helper_task"
git -C "$repo" show "$helper_task:$bundle_file" >"$pin_dir/helper.bundle"
printf '%s  %s\n' 72e4a5009ad14c25e5dbebce5fb139b90d0f121586c6a3be9c0d58eb840b5f64 "$pin_dir/helper.bundle" | sha256sum --strict -c -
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
printf '%s  %s\n' b5284aab533f6d7888f768ce2c0dfeda66232f51029241a65501bae5459023c6 "$WINDOW_ARCHIVE" \
    018a1a4981af432649a6efe1184776a391c679d6962dfc7f67936f3466de21a6 "$RELEASE_ARCHIVE" | sha256sum --strict -c -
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

Запишите код выхода, `snapshot_time_state`, возраст снимка, число отвечающих участников и причины отказа. Нужны `snapshot_time_state=fresh`, `state=HEALTHY`, `ready=true` и код 0. Сверьте 631 файл рабочей базы с `install_code_readiness`, хеш внешнего юнита, состояние служб, перехват, DHCP, прямой и проксированный HTTPS и SQLite `PRAGMA quick_check` через подключение только для чтения. Сопоставьте устройства для `/var/backups`, `/opt/xgw/lib`, `/opt/xgw` и `/usr/local/bin`. Подготовка отката проходит на одном устройстве.

Прочитайте `CURRENT_PAYLOAD_SHA256` из записи, созданной при подготовке приватной копии. Сверьте SHA-256 и сравните архив с диском через `tar --compare --numeric-owner --directory=/`. При недоступной записи или несовпадении отложите окно. Для чтений, которым нужны повышенные права, сначала используйте точную команду с `sudo -n`. Точка отсчёта и результаты разных чтений должны оставаться локально до согласования. [Приёмка копии для отката](https://github.com/1521572-lang/xgw/blob/6a5fbdeef5dfb8a8b3f4d812b87a1cc2037de52e/docs/reports/2026-12-14T0433Z_p1-gui-backup-unit-reference.md).

Если снимок не готов или владелец ещё не согласовал окно, остановитесь на `APPLY=SKIPPED`. Повторяйте чтения перед согласованным окном или при сообщении об изменившемся состоянии. Перед применением сохраните локально резервную копию SQLite через `.backup`, состояния юнитов и хеши настроек.

## C. Применение после согласования

Запустите этот блок из согласованного окна с доступом к местной консоли. Задайте `APPROVED_WINDOW=gui-362c25dd` только после явного согласования владельцем. Укажите абсолютные пути к принятому `RELEASE_ARCHIVE`, `WINDOW_ARCHIVE` из A и `CURRENT_PAYLOAD`. Возьмите `CURRENT_PAYLOAD_SHA256` из независимой записи. Повторная сверка выполняется по приватным копиям, а снимок читается прямо перед запуском. Рабочее окно Xray ведётся отдельно.

~~~bash
set -euo pipefail
umask 077
[[ "${APPROVED_WINDOW:-}" == gui-362c25dd ]]
[[ "${RELEASE_ARCHIVE:?}" = /* && "${WINDOW_ARCHIVE:?}" = /* && "${CURRENT_PAYLOAD:?}" = /* ]]
[[ "${CURRENT_PAYLOAD_SHA256:?}" =~ ^[0-9a-f]{64}$ ]]
code=362c25dd76f297508ca88ec6c2e9bb2c58a7c609
release_sha=018a1a4981af432649a6efe1184776a391c679d6962dfc7f67936f3466de21a6
window_sha=b5284aab533f6d7888f768ce2c0dfeda66232f51029241a65501bae5459023c6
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

При `APPLY=PASS` сверьте 635 файлов, состояние служб, местный и проксированный HTTPS, настройки, внешний юнит и SQLite. В пользовательском сеансе проверьте открытие GUI, семь встроенных разделов, подсказки кнопок и клавиатурный обход по Tab и Shift+Tab в настройках и разделах с возвратом фокуса после Esc. Проверьте обе темы с возвратом прежней, четыре свежих WAN-отсчёта, приостановку графика при сворачивании и возобновление после возврата. Повторный запуск и левый клик по трею должны открыть то же окно; средний щелчок открывает быстрые действия, Esc закрывает их. Проверьте `/` и `/zapret2`, а в чистой сессии ответы `/` 200, `/api/state` 401 и `/login` 404. При естественном `DEGRADED` отметьте предупреждение и доступность метрик. Для искусственного отказа используется уже принятый стенд.

Опубликуйте `docs/reports/<UTC>_p1-gui-live-window-362c25dd.md` с SHA карточки, пакета, помощника и рабочего основания, SHA-256 Linux-архива и window.tar. Укажите `PIN`, `BASELINE`, `HOST`, `APPLY`, `ROLLBACK`, `GUI`, `WAN`, `TRAY`, `WEB`. При пропуске запишите первую причину. Приватные пути и файлы, запись согласования, контрольная сумма рабочей копии, ответы панели и данные сеансов остаются на ThinkCentre.
