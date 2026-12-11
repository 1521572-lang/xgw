# ThinkCentre · Proton · рабочая установка и контроль

На `1914cda3` прошли 88 уникальных проверок без пропусков. Подтверждены смена источника в обеих темах, зазор рядом со вкладками и совпадение Linux-архива с R3. Копия рабочего пакета и прежнего `xgw.service` повторно совпала с файлами шлюза. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/d5f1ffcca76716d27e07ed98c249935ba45d5c9b/docs/reports/2026-12-11T0103Z_proton-ui-install-preflight-r4.md)

Задание выполняет тестовая модель из локальной консоли ThinkCentre в согласованное окно обслуживания. Полная команда из плана обновляет файлы XGW, зарегистрированные юниты и может переустановить зависимости и перенастроить LAN, DHCP и правила. Копия R2 покрывает пакет XGW и старый `xgw.service`. Для полного отката нужна проверенная точка восстановления затронутого состояния системы. Актуальная установленная сборка имеет `DRIFT` относительно известных ревизий, поэтому для возврата используется фактический снимок ThinkCentre. [План внедрения](https://github.com/1521572-lang/xgw/blob/0fc205fb92afdd62ec47b83016cbc1e36729a255/docs/handoff/PROTON-WINDOWS-UI-ROLLOUT-2026-12-10.md) · [Репетиция](https://github.com/1521572-lang/xgw/blob/221e85be9a8e70d0e87d30830535dad8b3ca8465/docs/reports/2026-12-11T0029Z_proton-ui-install-preflight-r3.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `proton-ui-live-install-2026-12-11-1914cda3` |
| Кандидат | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Родитель и предок бандла | `4be4b82dc00d7803d06ddfa441fdbdd566ac77d3` |
| Коммит R4 с бандлом | `c5d64e229fb40db66b248390f2cbc9eef30b415b` |
| Ветка бандла | `refs/heads/test/proton-ui-install-preflight-r4-20261211` |
| SHA-256 бандла | `24a01eee43cbe984fc66955b7182605704d2e655efa4a2a60b9eae75966d0626` |
| SHA-256 Linux-архива | `bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b` |

## A. Закрепление и исходный снимок

Выполните из полного клона обычным пользователем. Укажите полный `TASK_SHA` коммита публикации этой карточки и абсолютные пути `RELEASE_ARCHIVE` и `CURRENT_PAYLOAD` к архиву R4 и сверенной копии рабочего пакета R2. При необходимости пересоберите Linux-архив на отдельной VM из закреплённого исходника и сверьте ожидаемую сумму.

~~~bash
#!/usr/bin/env bash
set -euo pipefail
umask 077
. /etc/os-release
test "$ID" = ubuntu
test "$VERSION_ID" = 24.04
test "$(uname -m)" = x86_64
test "$(id -u)" -ne 0
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
parent=4be4b82dc00d7803d06ddfa441fdbdd566ac77d3
candidate=1914cda32d140b71616a1557dafd83abffc46d3e
ref=refs/heads/test/proton-ui-install-preflight-r4-20261211
card=docs/handoff/PROTON-UI-LIVE-INSTALL-THINKCENTRE-2026-12-11.md
artifact=docs/handoff/artifacts/xgw-proton-ui-install-preflight-r4.bundle
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-proton-ui-preflight-r4.XXXXXXXX")
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
r4_task=c5d64e229fb40db66b248390f2cbc9eef30b415b
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$r4_task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$r4_task"
git -C "$repo" show "$r4_task:$artifact" >"$work/code.bundle"
printf '%s  %s\n' 24a01eee43cbe984fc66955b7182605704d2e655efa4a2a60b9eae75966d0626 \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -c http.version=HTTP/1.1 -C "$work/git" fetch --depth=1 --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
~~~

В том же сеансе сохраните исходное состояние. Для повторной установки должны читаться оба файла настроек, архив возврата должен совпадать с установленными файлами, база должна пройти проверку. Зафиксируйте состояние DHCP, перехвата и выбранного VPN-маршрута с локальной консоли и выполните один штатный контрольный HTTPS-запрос по этому маршруту, чтобы повторить его после установки.

~~~bash
release_digest=bd32e1d2616d861d39afc7e80f40365c9e43dd0a5742c1e430f2041da46eaf9b
[[ "${RELEASE_ARCHIVE:?}" = /* && "${CURRENT_PAYLOAD:?}" = /* ]]
printf '%s  %s\n' "$release_digest" "$RELEASE_ARCHIVE" | sha256sum --strict -c -
sudo -n tar --compare --numeric-owner --directory=/ --file="$CURRENT_PAYLOAD" \
    >"$work/current-compare.log" 2>&1
sudo -n sha256sum -- /etc/xgw/config.toml /etc/xgw/panel.json >"$work/settings.before"
units=(xgw.service xgw-xray.service xgw-singbox.service xgw-singbox-blue.service xgw-singbox-green.service
       xgw-net.service xgw-dhcp.service xgw-panel-read.socket)
systemctl show "${units[@]}" -p Id -p LoadState -p ActiveState -p SubState -p InvocationID \
    -p MainPID -p FragmentPath -p DropInPaths -p NeedDaemonReload >"$work/units.before"
sudo -n sqlite3 -readonly /var/lib/xgw/state.db 'PRAGMA quick_check;' >"$work/db.before"
test "$(cat "$work/db.before")" = ok
sudo -n xgw status --json >"$work/status.before.json"
printf 'READINESS_FILES=PASS\n'
~~~

Подготовьте точку восстановления рабочего системного тома или иной уже принятый способ возврата всех затрагиваемых файлов и системных настроек с локальной консоли. Проверьте доступность из среды восстановления, состав томов, читаемость архива R2 и возможность вернуть предыдущую загрузку. Отдельно сохраните согласованную копию SQLite через штатный механизм резервного копирования SQLite и действующие настройки сети. В журнале отметьте время, версионную привязку и факт проверки восстановления, а также ожидаемую длительность окна. Без подтверждённого возврата выполните только A и оформите конкретную причину.

## B. Установка в рабочем окне

Непосредственно перед установкой повторно сверьте файлы и валидность точки возврата. Установщик запросит подтверждение после показа плана. Оставьте вывод в закрытом журнале. Изменения ядра или сетевого режима сверх плана требуют сначала зафиксировать неожиданное состояние. Если установка выдаёт ошибку или требуется обход проверки параметром `--force`, перейдите к проверке и откату.

~~~bash
sudo -n tar --compare --numeric-owner --directory=/ --file="$CURRENT_PAYLOAD" \
    >"$work/current-compare-before-install.log" 2>&1
sudo -n sha256sum -- /etc/xgw/config.toml /etc/xgw/panel.json >"$work/settings.preinstall"
cmp -s "$work/settings.before" "$work/settings.preinstall"
stage=$(sudo -n mktemp -d /var/tmp/xgw-proton-install.XXXXXXXX)
sudo -n install -m 0600 -- "$RELEASE_ARCHIVE" "$stage/candidate.tar.gz"
printf '%s  %s\n' "$release_digest" "$stage/candidate.tar.gz" | sudo -n sha256sum --strict -c -
sudo -n tar -xf "$stage/candidate.tar.gz" -C "$stage"
sudo -n sh "$stage/xgw/packaging/install.sh" 2>&1 | tee "$work/install.log"
~~~

## C. Проверка и возврат

1. Сразу после завершения B повторите сверку хэшей, `PRAGMA quick_check`, состояний служб и контрольный HTTPS. Сверьте свежесть снимка `/run/xgw/status.json`, состояние Xray и фактически используемый слот sing-box. Отметьте состояние перехвата и DHCP, если они были активны до обновления. Укажите исход нового запуска `xgw.service` и ошибки последнего запуска по `journalctl -u xgw`. PID и журналы сохраните локально.
2. Сверьте установленный код и юниты с распакованным архивом. Эталонные пути можно получить из `packaging/release-files.txt`, `src/xgw/gui/proton-files.txt` и списка `UNIT_FILES`. Используйте `docs/helpers/install_code_readiness.py` из закреплённого исходника с двумя одинаковыми распакованными эталонами для проверки полного состава. При таком вызове ожидается `BASELINE` (оба эталона равны), нулевые `missing/extra/drift` и полное совпадение зарегистрированных юнитов. Прочитайте `NeedDaemonReload` и проверьте, что загруженные пути соответствуют файлам на диске.
3. В графическом сеансе обычного пользователя запустите `xgw gui`, проверьте замену старого окна по `code_stamp`, трей и обе темы. Сверьте полное описание FreePool и кнопки при 280 и 200 px, масштаб сеанса и возврат к карте. Обновите веб-панель с очисткой кэша и проверьте `/` и `/zapret2`. Штатная страница входа открывается на `/` в чистом профиле.
4. Если сбой ограничен клиентским окном, можно восстановить быстрый доступ командой `xgw gui --set-default builtin` и открыть встроенный GUI. Это считается возвратом интерфейса. Если нарушены настройки, SQLite, актуальность статуса, режим перехвата или контрольный трафик, восстановите исходный снимок из A и повторите исходную сверку. Архив R2 применяется к сохранённым в нём путям. При отказе остановите повторное применение, сохраните результаты и сообщите, работает ли исходный шлюз.

## Отчёт и интеграция

Опубликуйте `<UTC>_proton-ui-live-install.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите SHA карточки, кандидата, родителя и архивов, допуск к рабочему окну, исход каждой фазы, первую ошибку, состояние настроек, служб, SQLite, контрольного трафика и какая версия фактически работает в конце окна. Укажите отдельно состояние проверок клиента. Из отчёта достаточно агрегатов: хэши закрытых настроек, идентификаторы процессов, файлы сеансов, сырые журналы и снимки остаются локально. Полный `PASS` служит основанием для следующего шага по интеграции ветки.
