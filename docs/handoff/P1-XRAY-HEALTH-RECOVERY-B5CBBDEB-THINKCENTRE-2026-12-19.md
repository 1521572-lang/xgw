# ThinkCentre · P1 · Восстановление здоровья шлюза через согласование Xray

Flash, выполните A–C. Для D требуется отдельное явное согласие владельца на остановку xgw.service и перезапуск Xray в согласованное окно с местной консолью. E выполняется после D. Установку принятого Linux-архива проводит прежнее ТЗ после свежего HEALTHY.

Отчёт 21:21 UTC подтвердил DEGRADED (2/5, три отказа около 68,9 ч). За 24 ч зарегистрировано 99 generation_prepare_failed с xray_restart_required, при 26 пригодных запасных и 22 путях. Применённых ротаций и смен поколения 0. PIN=PASS, BASELINE 631/631, рабочая установка пропущена. Проекция без привилегий недоступна. [Отчёт рабочего обновления](https://github.com/1521572-lang/xgw/blob/5bc5a4ff399eff53843d3d6fb2282b23b5b2e0a9/docs/reports/2026-12-19T2121Z_p1-working-gateway-b5cbbdeb-update.md).

В [принятой проекции 18 декабря](https://github.com/1521572-lang/xgw/blob/ec07773056b018620e36d49f6fd186959a5d8b24/docs/reports/2026-12-18T0037Z_p1-rotation-current-projection.md) повтор с sudo -n обнаружил различия metrics, основных inbounds и outbounds; моделирование согласования сняло оставшиеся причины перезапуска, автоматический план допускал две замены через API. Требуется подтвердить это на свежих входах, закрепить точную пару конфигураций и проверить её до рабочего окна.

| Поле | Закреплённое значение |
| --- | --- |
| Отчёт | 5bc5a4ff399eff53843d3d6fb2282b23b5b2e0a9 |
| ТЗ рабочего обновления | dd484753ce3036d98750ca8ee832b25af2a66e8f |
| ТЗ системной приёмки | 29d81ddf12f65433924038f50962ab813d2921bc |
| ТЗ бандла | e6354572d3b12fba65f04a06ce677dc3c7a7c077 |
| Кандидат | b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1 |
| Родитель | a8707111e85e10563d321334800dc7eb2947bec3 |
| База рабочего дерева | 1914cda32d140b71616a1557dafd83abffc46d3e |
| Принятый код помощника | 46ef3bb6042e377847852da49a43e7cd11915f88 |
| Ветка бандла | refs/heads/codex/gui-search-return-focus-release-20261219 |
| SHA-256 бандла | 3124264fd19c0473135ffcf088c5c81412089556e5864ba2ea82eb834562189d |
| SHA-256 списка изменений | d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a |
| SHA-256 candidate.tar | b8d568615f35d10a5385f07016b0958239af33e20267af8d8923611cca0bbd53 |
| SHA-256 baseline.tar | f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d |
| SHA-256 Linux-архива | ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 |
| Размер Linux-архива | 2210773 |
| SHA-256 Xray 26.11.9 | e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d |
| SHA-256 geoip.dat | 283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4 |
| SHA-256 geosite.dat | daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7 |
| SHA-256 принятого qcow2 | b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 |

## A. Закрепление исходников

Выполните из клона GitHub с полным TASK_SHA опубликованной карточки и PACKED_ARCHIVE принятого архива. Каталог pin_dir сохраните локально. Бандл берётся из прежнего ТЗ, версия кода и архив остаются принятыми без пересборки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
archive=${PACKED_ARCHIVE:?Укажите принятый Linux-архив}
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "$archive" = /* && -f "$archive" ]]
code=b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1
baseline=1914cda32d140b71616a1557dafd83abffc46d3e
parent=a8707111e85e10563d321334800dc7eb2947bec3
report=5bc5a4ff399eff53843d3d6fb2282b23b5b2e0a9
source_task=e6354572d3b12fba65f04a06ce677dc3c7a7c077
working_task=dd484753ce3036d98750ca8ee832b25af2a66e8f
system_task=29d81ddf12f65433924038f50962ab813d2921bc
accepted_helper=46ef3bb6042e377847852da49a43e7cd11915f88
ref=refs/heads/codex/gui-search-return-focus-release-20261219
card=docs/handoff/P1-XRAY-HEALTH-RECOVERY-B5CBBDEB-THINKCENTRE-2026-12-19.md
artifact=docs/handoff/artifacts/xgw-p1-gui-search-return-focus-release.bundle
pin_dir=$(mktemp -d /var/tmp/xgw-xray-health-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task"
for revision in "$parent" "$baseline" "$accepted_helper"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
for revision in "$report" "$source_task" "$working_task" "$system_task"; do
    git merge-base --is-ancestor "$revision" "$task"
done
test "$(git log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git log -1 --format=%H "$source_task" -- "$artifact")" = "$source_task"
git show "$source_task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 3124264fd19c0473135ffcf088c5c81412089556e5864ba2ea82eb834562189d "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git diff --exit-code "$accepted_helper" "$code" -- docs/helpers/xray_restart_sections.py \
    docs/helpers/install_code_runtime.py tests/test_xray_restart_sections.py tests/test_api_integration.py \
    src ':(exclude)src/xgw/ui/app.js' ':(exclude)src/xgw/ui/index.html'
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline"
install -m 0400 -- "$archive" "$pin_dir/release.tar.gz"
test "$(stat -c '%s' "$pin_dir/release.tar.gz")" = 2210773
printf '%s  %s\n' b8d568615f35d10a5385f07016b0958239af33e20267af8d8923611cca0bbd53 candidate.tar \
    f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d baseline.tar \
    ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 release.tar.gz >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
~~~

## B. Свежая проекция и экспорт закрытой пары

Повторите фазу B прежнего ТЗ рабочего обновления на реальном графическом сеансе. Зафиксируйте состояние, актуальность, блокировщики, счётчики ротаций, захват, активный слот sing-box, здоровье Xray и наличие незавершённых операций. Если уже получен свежий HEALTHY, переходите к допуску прежнего ТЗ и завершайте эту диагностику как NOT_REQUIRED. Для восстановления нужен только блокировщик XGW_GATEWAY_NOT_HEALTHY, работающий Xray и подтверждённый захват в режиме on/connected. При других блокировщиках выясните их причину до D.

Используйте узкое чтение с sudo -n, которое уже принято по предыдущему отчёту. Скопируйте закреплённые исходники в root-owned приватный каталог, повторно сверьте хеш, распакуйте их там. Для run_check используйте только эту распаковку. Экспорт приватной пары пишет файлы исключительно в этот каталог.

~~~bash
set -euo pipefail
umask 077
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
private=$(sudo -n mktemp -d /var/backups/xgw-xray-health.XXXXXXXX)
sudo -n install -m 0600 -- "$pin_dir/candidate.tar" "$private/candidate.tar"
printf '%s  %s\n' b8d568615f35d10a5385f07016b0958239af33e20267af8d8923611cca0bbd53 "$private/candidate.tar" |
    sudo -n /usr/bin/sha256sum --strict -c -
src_root="$private/source"
sudo -n mkdir -m 0700 -- "$src_root"
sudo -n tar --no-same-owner --no-same-permissions -xf "$private/candidate.tar" -C "$src_root"
snapshot() {
    sudo -n /usr/bin/sha256sum /etc/xgw/config.toml /etc/xgw/panel.json \
        /etc/xgw/xray/config.json /etc/xgw/sing-box/config.json || return 1
    timeout 10s systemctl show -p ActiveState -p MainPID -p InvocationID -p NRestarts \
        xgw.service xgw-xray.service xgw-singbox.service
}
run_check() {
    sudo -n /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
        PYTHONPATH="$src_root:$src_root/src" /usr/bin/python3 -B -P \
        -m docs.helpers.xray_restart_sections "$@"
}
snapshot >"$pin_dir/before"
run_check --automatic-rotation-preflight >"$pin_dir/projection.json"
run_check --probe-window >"$pin_dir/https.json"
snapshot >"$pin_dir/after"
cmp -s -- "$pin_dir/before" "$pin_dir/after"
~~~

В проекции нужны reconcile.state=staged, remaining_restart_reasons=[], capture_change_required=false, отсутствие добавленных/удалённых/неуправляемых/дублированных capture-входов. automatic_rotation.reason=null, reconciled_restart_reasons=[], candidate_ports_disjoint=true, api_outbound_replacements>0. HTTPS=confirmed. Разрешена staged-миграция sniffing существующих capture-входов при сохранении портов. При ошибке прав, INPUTS_CHANGED, противоречии планов или новом неподдерживаемом различии завершите фазу с точным кодом причины. При дрейфе один раз повторите чтение со свежего снимка. Если reconcile.state=unchanged и шлюз по-прежнему деградировал, соберите текущий диагноз и завершите без рестарта.

Только после выполнения этих условий экспортируйте пару baseline.json/candidate.json и отдельно закрепите манифест.

~~~bash
set -euo pipefail
snapshot >"$pin_dir/export-before"
pair="$private/pair"
run_check --export-rehearsal "$pair" >"$pin_dir/export.json"
pair_sha=$(sudo -n /usr/bin/sha256sum "$pair/configs.sha256" | cut -d' ' -f1)
[[ "$pair_sha" =~ ^[0-9a-f]{64}$ ]]
printf '%s\n' "$pair_sha" >"$pin_dir/pair-pin"
sudo -n install -m 0600 -- "$pin_dir/pair-pin" "$private/pair-pin"
sudo -n /bin/sh -c 'cd "$1" && sha256sum --strict --status -c -- configs.sha256' sh "$pair"
run_check --verify-rehearsal "$pair" --pair-sha256 "$pair_sha" >"$pin_dir/verify.json"
snapshot >"$pin_dir/export-after"
cmp -s -- "$pin_dir/export-before" "$pin_dir/export-after"
~~~

Сохраните закрытую пару, отдельную запись пина, исходники и отчёт локально. Определите фактический исполняемый файл Xray по активной службе, каталог данных по эффективным параметрам службы и хеши этих трёх файлов. Сверьте с таблицей. Если ядро/данные отличаются, нужны проверка пары с точными фактическими байтами и подтверждение их происхождения до D. Запретите публикацию приватных конфигураций, их хешей, адресов, имён серверов, URL/токенов и журналов с секретами. Допустимы только агрегаты и обезличенные причины.

## C. Приёмка точной пары в изолированной VM

Принятый код помощника уже прошёл 78 проверок проекции и шесть сценариев с настоящим Xray, включая откат при отказе трафика. Если ранее принятая точная пара сохранилась, допустимо повторно использовать её при совпадении обоих файлов, исходной независимой суммы манифеста и всех трёх хешей ядра/данных, документированной приёмке пары и успешном свежем verify-rehearsal. Иначе выполните проверку нового экспорта.

Сверьте хеш принятого qcow2, создайте одноразовую копию с -nic none, передайте через приватный read-only диск точный candidate.tar, отдельный пин и пару. Ни один файл пары не должен попадать в публичные логи, снимки экрана или Git. В госте обычным пользователем распакуйте проверенные исходники, скопируйте пару в каталог владельца с режимом 0700, файлы с 0600. Задайте XGW_PAIR, XGW_PAIR_SHA256 (из отдельной записи экспорта), XGW_XRAY_BIN, XRAY_LOCATION_ASSET. Проверьте манифест, хеши исходников и реальные хеши ядра/ресурсов. Из каталога исходников выполните:

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "$XGW_PAIR" = /* && "$XGW_XRAY_BIN" = /* && "$XRAY_LOCATION_ASSET" = /* ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" == 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
[[ "$XGW_PAIR_SHA256" =~ ^[0-9a-f]{64}$ ]]
PYTHONPATH=.:src /usr/bin/python3 -B -P -m docs.helpers.xray_restart_sections \
    --validate-rehearsal "$XGW_PAIR" --pair-sha256 "$XGW_PAIR_SHA256" \
    --xray-bin "$XGW_XRAY_BIN" --xray-assets "$XRAY_LOCATION_ASSET"
work=$(mktemp -d /var/tmp/xgw-xray-file-rollback.XXXXXXXX)
install -m 0600 -- "$XGW_PAIR/baseline.json" "$work/config.json"
install -m 0600 -- "$XGW_PAIR/candidate.json" "$work/next.json"
mv -T -- "$work/next.json" "$work/config.json"
cmp -s -- "$XGW_PAIR/candidate.json" "$work/config.json"
install -m 0600 -- "$XGW_PAIR/baseline.json" "$work/next.json"
mv -T -- "$work/next.json" "$work/config.json"
cmp -s -- "$XGW_PAIR/baseline.json" "$work/config.json"
printf 'FILE_ROLLBACK=PASS\n'
~~~

Нужны state=verified для validation и обе проверки файлов, затем штатное выключение гостя, QEMU RC=0, qemu-img check без ошибок, исходный qcow2 с неизменным SHA-256. Примените прежний принятый noble_vm_shutdown.py. Удалите временные приватные носители после проверки и сохраните закрытую пару на хосте. Перед D повторите verify-rehearsal и проверку фактических ядра и ресурсов. Новый экспорт при любом несовпадении пары или входов отправляется на C заново.

## D. Отдельное согласованное окно восстановления Xray

Выполните **только** при явном согласии владельца на прекращение работы демона и перезапуск Xray, указанном времени окна и доступной местной консоли. Без этого WINDOW=WAITING_OWNER, XRAY_APPLY=SKIPPED. Согласие на обновление GUI само по себе этого допуска не даёт.

Повторите свежую фазу B прежнего ТЗ, проверьте условия B выше, стабильный capture, отсутствие pending/draining, core updates, api-dirty и pending_restart. Убедитесь, что все три службы активны, Xray использует проверенные исполняемый файл и ресурсы, контрольная HTTPS-проба проходит. Проверьте сохранённую принятую пару и отдельную запись. Сохраните локально исходные хеши, режим, владельца/группу, ACL конфигурации Xray и приватную резервную копию файла с метаданными, сверив её с baseline.json. Применение в принятом помощнике использует блокировку, сверяет пару, проверяет ядром кандидат, трафик до/после и выполняет возврат при отказе HTTPS.

~~~bash
set -euo pipefail
umask 077
[[ "${XGW_XRAY_WINDOW_APPROVED:-}" == xray-health-b5cbbdeb ]]
pair_sha=$(sudo -n cat -- "$private/pair-pin")
[[ "$pair_sha" =~ ^[0-9a-f]{64}$ ]]
for unit in xgw.service xgw-xray.service xgw-singbox.service; do
    systemctl is-active --quiet "$unit"
done
run_check --verify-rehearsal "$pair" --pair-sha256 "$pair_sha" >"$pin_dir/pre-window.json"
run_check --probe-window >"$pin_dir/pre-window-https.json"
sudo -n cp --preserve=all -- /etc/xgw/xray/config.json "$private/config.before"
sudo -n cmp -s -- "$private/config.before" "$pair/baseline.json"
resume_daemon() {
    sudo -n /usr/bin/systemctl start xgw.service
}
trap resume_daemon EXIT
sudo -n /usr/bin/systemctl stop xgw.service
run_check --verify-rehearsal "$pair" --pair-sha256 "$pair_sha" >"$pin_dir/paused-verify.json"
apply_rc=0
run_check --apply-window "$pair" --pair-sha256 "$pair_sha" --confirm-window \
    >"$pin_dir/apply.json" 2>"$pin_dir/apply.err" || apply_rc=$?
expected_state=baseline
if [[ "$apply_rc" == 0 ]]; then
    expected_state=candidate
fi
verify_rc=0
run_check --verify-window-result "$pair" --pair-sha256 "$pair_sha" \
    --expect-window-state "$expected_state" --verify-window-metrics \
    >"$pin_dir/window-result.json" 2>"$pin_dir/window-result.err" || verify_rc=$?
resume_daemon
trap - EXIT
printf 'XRAY_APPLY_RC=%s WINDOW_VERIFY_RC=%s\n' "$apply_rc" "$verify_rc"
systemctl is-active --quiet xgw.service
systemctl is-active --quiet xgw-xray.service
systemctl is-active --quiet xgw-singbox.service
run_check --probe-window >"$pin_dir/post-window-https.json"
test "$verify_rc" = 0
~~~

При apply_rc=0 подтвердите candidate и ответ метрик Unix. При штатном отказе/откате подтвердите baseline, исходные байты, прежний транспорт и трафик. В обоих случаях проверьте ожидаемые метаданные файла и перехват LAN/WAN, сохранность пользовательских конфигураций, отсутствие незавершённых операций. Если штатный возврат или постпроверка не подтверждены, остановите дальнейшие операции, зафиксируйте причину и восстановите исходный Xray из сохранённой проверенной копии под контролем местной консоли в этом же согласованном окне. При ручном восстановлении приостановите xgw.service, подтвердите отсутствие параллельного применения, верните файл атомарной заменой с исходными метаданными, проверьте ядром с фактическими ресурсами, перезапустите Xray, затем запустите xgw.service, подтвердите baseline и HTTPS. Если возврат не подтверждён, отмечайте ROLLBACK=FAILED и немедленно сообщите владельцу. Не повторяйте применение наугад. Рабочий Linux-архив в этом окне не устанавливается.

## E. Наблюдение и отчёт

После подтверждённого применения наблюдайте естественный watchdog не более 30 минут или двух завершённых циклов (достаточно и более раннего свежего HEALTHY). Повторите read-only rotation-evidence и readiness из фазы B прежнего ТЗ. Зафиксируйте новые generation_prepare_failed и их причины, смену поколения/rotation_committed, alive/dead/unmeasured, пригодные пути/запасные, capture и HTTPS. При DEGRADED после наблюдения запишите точный оставшийся блокировщик, без дополнительного принудительного применения. При свежем HEALTHY и пустом blocked_by вернитесь к ТЗ рабочего обновления dd484753ce3036d98750ca8ee832b25af2a66e8f для отдельного допуска, резервной копии и установки точного архива.

Опубликуйте docs/reports/<UTC>_p1-xray-health-recovery-b5cbbdeb.md. Укажите полный SHA текущего ТЗ, предыдущего отчёта, кандидата, родителя, рабочего ТЗ, ТЗ бандла, SHA-256 бандла и архива. Отметьте PIN, PROJECTION, HOST_HTTPS, HOST_STABILITY, EXPORT, XRAY_ASSETS, VALIDATION (PASS/REUSED/BLOCKED), FILE_ROLLBACK, SHUTDOWN, WINDOW (WAITING_OWNER/APPROVED/NOT_REQUIRED), XRAY_APPLY, WINDOW_VERIFY, ROLLBACK, WATCHDOG, HOST_READINESS, WORKING_UPDATE и APPLY=SKIPPED для рабочего Linux-архива. Укажите первую незавершённую фазу и причину. Если D ждёт согласия, опубликуйте результат A–C и продолжайте D только после согласованного окна.
