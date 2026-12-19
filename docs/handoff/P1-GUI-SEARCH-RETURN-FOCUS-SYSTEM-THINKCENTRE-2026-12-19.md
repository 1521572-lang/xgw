# ThinkCentre · P1 · Установка и откат архива с возвратом фокуса к полю поиска Qt

По указанию владельца завершается подготовка рабочего обновления. Проверены две независимые сборки и 125 сценариев Qt из временной установки. Проверьте принятый Linux-архив в отдельной Noble VM с вложенным `systemd-nspawn`. Системный тест проверяет установку, обновление, откат и возврат локальных юнитов после перезагрузки. Проверьте отдельные отказы неполного архива без веб-страницы, Qt-списка, карты, основного окна и модуля стран. Сверьте обновлённый `sidebar.py`, остальные Qt-файлы, отпечаток запуска и HTTP-ответы. Подключите сохранённый архив к гостю только для чтения. После репетиции выполните свежую сверку готовности рабочего шлюза обычным пользователем. Установка на рабочий шлюз будет оформлена отдельным ТЗ. `APPLY=SKIPPED`.

[Отчёт приёмки архива](https://github.com/1521572-lang/xgw/blob/a9b64caa7be2a783b111f69039359c5defdc095f/docs/reports/2026-12-19T1954Z_p1-gui-search-return-focus-release.md) · [Предыдущая системная приёмка](https://github.com/1521572-lang/xgw/blob/70a94b6a1de3d9c8e8bd5a66788cc27e55c6b5dd/docs/reports/2026-12-19T1201Z_p1-gui-search-results-focus-system.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-search-return-focus-system-2026-12-19-b5cbbdeb` |
| Предыдущий отчёт очереди | `a9b64caa7be2a783b111f69039359c5defdc095f` |
| Кандидат со стендом | `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1` |
| Помощник готовности рабочего окна | `b3f7f908a9753828bc440336496f5bba5505994b` |
| Принятый системный тест | `28afcdc3c8d21d4d6f7b172627e3c2f85bd4a896` |
| Коммит со штатным бандлом | `e6354572d3b12fba65f04a06ce677dc3c7a7c077` |
| ТЗ приёмки архива | `e6354572d3b12fba65f04a06ce677dc3c7a7c077` |
| Родитель и предок бандла | `a8707111e85e10563d321334800dc7eb2947bec3` |
| Ветка бандла | `refs/heads/codex/gui-search-return-focus-release-20261219` |
| SHA-256 бандла | `3124264fd19c0473135ffcf088c5c81412089556e5864ba2ea82eb834562189d` |
| SHA-256 candidate.tar | `b8d568615f35d10a5385f07016b0958239af33e20267af8d8923611cca0bbd53` |
| SHA-256 списка изменённых путей | `d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a` |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` |
| Отпечаток предыдущего принятого архива | `94228b7dc7f33b31` |
| Размер Linux-архива | 2 210 773 байта |
| SHA-256 Linux-архива | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| SHA-256 нового `app.js` | `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657` |
| SHA-256 `app.js` базы | `af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd` |
| SHA-256 нового `index.html` | `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2` |
| SHA-256 `index.html` базы | `0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed` |
| SHA-256 `sidebar.py` архива | `6f1968240d226666e2f3ee85b5cadd55466729eb252d69f80fb9e776dc9c9f10` |
| SHA-256 `locations.py` архива | `82bb557c9f5451b60d2d3d160882dbaad2d1760d0ea2bf629371b04e45888ed9` |
| `locations.py` базы | отсутствует |
| SHA-256 `sidebar.py` базы | `dd0cd5ee9df32f00a823823b4d70ecf9b060ff60bd8461d065e92cec5ac14588` |
| SHA-256 `main_xgw.py` архива | `762a001c41eede84317f50178ca4df3fc2dd54b5d50e324cf5268a5f525e449a` |
| SHA-256 `main_xgw.py` базы | `b3abfab8ae3cb6f5547e0822f38be98c9103ace57a1ace0b3514056b70db20d8` |
| SHA-256 Qt-манифеста архива | `ddbaa85795431f7df83e83630b055ef0af0695b9a3a8185505990669386a6369` |
| SHA-256 Qt-манифеста базы | `aa0a19855c270caf3464c51b5230cb3f226a11e66d7371c0dc7d7e449c463f41` |
| SHA-256 `map_points.json` архива и базы | `e63255ebdca271f02bb7536b986c9d1d38cd20dea8a1938aa00dca0daeb501a9` |
| SHA-256 `window.py` архива | `30750748975fdc683d9b9fce84af4297a19bbb7ac6e19042a21b6518f96562e6` |
| SHA-256 `window.py` базы | `4bc2104d18502b9e48bb44a413c4a4ece2789c375c31eff80dfa50ed88b12491` |
| SHA-256 архива Xray 26.11.9 amd64 | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` |
| SHA-256 архива sing-box 1.14.7 amd64 | `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников

На хосте задайте полный `TASK_SHA` коммита публикации карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar`, `baseline.tar` и `sources.sha256` гостю на отдельном диске только для чтения. Запустите копию Ubuntu 24.04 без сетевого адаптера и ведите последовательный журнал с загрузки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1
parent=a8707111e85e10563d321334800dc7eb2947bec3
report=a9b64caa7be2a783b111f69039359c5defdc095f
ref=refs/heads/codex/gui-search-return-focus-release-20261219
card=docs/handoff/P1-GUI-SEARCH-RETURN-FOCUS-SYSTEM-THINKCENTRE-2026-12-19.md
artifact=docs/handoff/artifacts/xgw-p1-gui-search-return-focus-release.bundle
source_task=e6354572d3b12fba65f04a06ce677dc3c7a7c077
system_test=28afcdc3c8d21d4d6f7b172627e3c2f85bd4a896
pin_dir=$(mktemp -d /tmp/xgw-gui-search-return-focus-system-pins.XXXXXXXX)
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$source_task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
git merge-base --is-ancestor "$source_task" "$task"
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
printf '%s\n' docs/helpers/release_archive_gui.py tests/test_release_archive_gui.py |
    diff - "$pin_dir/changed-files.txt"
printf '%s  %s\n' d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
baseline=1914cda32d140b71616a1557dafd83abffc46d3e
readiness=b3f7f908a9753828bc440336496f5bba5505994b
for revision in "$baseline" "$system_test" "$readiness"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git merge-base --is-ancestor "$system_test" "$code"
git diff --exit-code "$readiness" "$code" -- docs/helpers/release_archive_window_readiness.py \
    docs/helpers/install_code_readiness.py docs/helpers/install_code_runtime.py \
    tests/test_release_archive_window_readiness.py
git diff --exit-code "$system_test" "$code" -- tests/stand/test_machine.py docs/helpers/noble_stand_cleanup.py \
    tests/test_noble_stand_cleanup.py tests/test_noble_vm_shutdown.py
git diff --exit-code '36c90b25eafce15b3c78abf6482489c5d3852abb' "$code" -- docs/helpers/noble_stand_cleanup.py
test "$(git show "$code:src/xgw/ui/app.js" | sha256sum | cut -d' ' -f1)" = 57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657
test "$(git show "$baseline:src/xgw/ui/app.js" | sha256sum | cut -d' ' -f1)" = af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd
test "$(git show "$code:src/xgw/ui/index.html" | sha256sum | cut -d' ' -f1)" = cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2
test "$(git show "$baseline:src/xgw/ui/index.html" | sha256sum | cut -d' ' -f1)" = 0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed
test "$(git show "$code:vpn_ui/xgw/sidebar.py" | sha256sum | cut -d' ' -f1)" = 6f1968240d226666e2f3ee85b5cadd55466729eb252d69f80fb9e776dc9c9f10
test "$(git show "$baseline:vpn_ui/xgw/sidebar.py" | sha256sum | cut -d' ' -f1)" = dd0cd5ee9df32f00a823823b4d70ecf9b060ff60bd8461d065e92cec5ac14588
test "$(git show "$code:vpn_ui/main_xgw.py" | sha256sum | cut -d' ' -f1)" = 762a001c41eede84317f50178ca4df3fc2dd54b5d50e324cf5268a5f525e449a
test "$(git show "$baseline:vpn_ui/main_xgw.py" | sha256sum | cut -d' ' -f1)" = b3abfab8ae3cb6f5547e0822f38be98c9103ace57a1ace0b3514056b70db20d8
test "$(git show "$code:src/xgw/gui/proton-files.txt" | sha256sum | cut -d' ' -f1)" = ddbaa85795431f7df83e83630b055ef0af0695b9a3a8185505990669386a6369
test "$(git show "$baseline:src/xgw/gui/proton-files.txt" | sha256sum | cut -d' ' -f1)" = aa0a19855c270caf3464c51b5230cb3f226a11e66d7371c0dc7d7e449c463f41
test "$(git show "$code:vpn_ui/assets/map_points.json" | sha256sum | cut -d' ' -f1)" = e63255ebdca271f02bb7536b986c9d1d38cd20dea8a1938aa00dca0daeb501a9
test "$(git show "$baseline:vpn_ui/assets/map_points.json" | sha256sum | cut -d' ' -f1)" = e63255ebdca271f02bb7536b986c9d1d38cd20dea8a1938aa00dca0daeb501a9
test "$(git show "$code:vpn_ui/xgw/window.py" | sha256sum | cut -d' ' -f1)" = 30750748975fdc683d9b9fce84af4297a19bbb7ac6e19042a21b6518f96562e6
test "$(git show "$baseline:vpn_ui/xgw/window.py" | sha256sum | cut -d' ' -f1)" = 4bc2104d18502b9e48bb44a413c4a4ece2789c375c31eff80dfa50ed88b12491
test "$(git show "$code:vpn_ui/xgw/locations.py" | sha256sum | cut -d' ' -f1)" = 82bb557c9f5451b60d2d3d160882dbaad2d1760d0ea2bf629371b04e45888ed9
if git cat-file -e "$baseline:vpn_ui/xgw/locations.py" 2>/dev/null; then
    printf 'PIN=FAIL locations.py присутствует в рабочей базе\n' >&2
    exit 1
fi
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline"
printf '%s  %s\n' b8d568615f35d10a5385f07016b0958239af33e20267af8d8923611cca0bbd53 candidate.tar \
    f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d baseline.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-search-return-focus-system.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

Системный тест взят из принятой ревизии без изменений. При установке и обновлении помощник сверяет байты и пути `sidebar.py`, `window.py` и `locations.py` через `find_spec`. В базовой установке, после отказов и после отката помощник подтверждает отсутствие файла и модуля `locations.py`. Ревизия `candidate.tar` совпадает с ревизией сборки Linux-архива.

## B. Входные архивы и ядра

Сверьте принятый Linux-архив. По отчёту 19:54 UTC обе локальные сборки сохранены. Если файл недоступен, воспроизведите сборку из `b5cbbdeb` по разделу B ТЗ `e6354572`. Для этого создайте `candidate.tar` командой `git -c tar.umask=0002 archive --format=tar "$code"` и сверьте хеш исходников из таблицы. Для системного прогона используйте архив размером 2 210 773 байт с закреплённым SHA-256. [ТЗ приёмки архива](https://github.com/1521572-lang/xgw/blob/e6354572d3b12fba65f04a06ce677dc3c7a7c077/docs/handoff/P1-GUI-SEARCH-RETURN-FOCUS-RELEASE-THINKCENTRE-2026-12-19.md).

Положите на диск входов для VM `candidate.tar`, `baseline.tar`, `sources.sha256`, Linux-архив XGW, `Xray-linux-64.zip` и `sing-box-1.14.7-linux-amd64.tar.gz`. Ядра берите из доверенного кеша или соответствующих официальных выпусков. [Проверка Xray 26.11.9](https://github.com/1521572-lang/xgw/blob/92b47b9a29e9cce987498bb7285f03af391fffa3/docs/reports/2026-12-05T212800Z_a2-xray-linux-26-11-9.md) · [Проверка sing-box 1.14.7](https://github.com/1521572-lang/xgw/blob/a1276e909bd100dc8cc1db0dc2ff74f4e399aff7/docs/reports/2026-12-05T223800Z_a2-singbox-1-14-7.md).

## C. Прогон стенда внутри одноразовой VM

В госте задайте XGW_INPUT_DIR и TEST_PY. В госте нужны пакеты из первого прогона, включая пять библиотек запуска nfqws2. Проверьте их заранее. Подготовку пакетов выполните по схеме принятого системного прогона. Измерительный гость запускается с `-nic none`, диск входов передаётся с `readonly=on` и монтируется с `ro`. Команды `sudo` выполняются в гостевой VM. Тест создаёт вложенный контейнер с отдельной сетью и затем удаляет его. Если в оверлее активны `unattended-upgrades` и `apt-daily*`, при подготовке гостя остановите и замаскируйте их только в одноразовой VM, как в принятом системном прогоне 01:54 UTC. Это исключит задержку остановки при перезагрузке стенда. Если подготовка вложенного стенда недоступна, укажите причину и выполните фазу D.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /var/tmp/xgw-gui-search-return-focus-system.XXXXXXXX)
printf 'WORK=%s\n' "$work"
names=(xgw-0.2.0-linux-x86_64-zapret2.tar.gz Xray-linux-64.zip sing-box-1.14.7-linux-amd64.tar.gz)
test "$(stat -c '%s' -- "$XGW_INPUT_DIR/${names[0]}")" = 2210773
printf '%s  %s\n' ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "${names[0]}" b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82 "${names[1]}" f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a "${names[2]}" >"$work/inputs.sha256"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 "$work/inputs.sha256")
mkdir -m 700 -- "$work/candidate" "$work/baseline" "$work/xray" "$work/sing-box"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
tar -xf "$XGW_INPUT_DIR/baseline.tar" -C "$work/baseline"
unzip -qj "$XGW_INPUT_DIR/${names[1]}" xray geoip.dat geosite.dat -d "$work/xray"
tar -xzf "$XGW_INPUT_DIR/${names[2]}" -C "$work/sing-box" --strip-components=1 \
    sing-box-1.14.7-linux-amd64/sing-box
chmod 0700 -- "$work/xray/xray" "$work/sing-box/sing-box"
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log"
for package in systemd-container network-manager iproute2 nftables ufw dnsmasq-base \
    sstp-client curl dnsutils openssl liblua5.4-0 libnetfilter-queue1 libnfnetlink0 libmnl0 zlib1g; do
    test "$(dpkg-query -W -f='${db:Status-Status}' "$package")" = installed
done
for tool in systemd-nspawn machinectl nsenter ip nft nmcli ufw dnsmasq sstpc curl rg; do
    command -v "$tool"
done
test_rc=0
PYTHONPATH=. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 90s "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    --junitxml="$work/TARGET.xml" tests/test_noble_stand_cleanup.py tests/test_noble_vm_shutdown.py \
    2>&1 | tee "$work/TARGET.log" || test_rc=$?
printf 'TARGET RC=%s\n' "$test_rc"
machine_root="/var/lib/xgw-gui-search-return-focus-system.${work##*.}"
observer="$work/candidate/docs/helpers/noble_stand_cleanup.py"
sudo -n /usr/bin/machinectl --version >/dev/null
/usr/bin/python3 -I -B "$observer" --root "$machine_root" | tee "$work/CLEANUP-BEFORE.json"
[[ ! -e "$machine_root" ]]
system_rc=0
sudo -n /usr/bin/timeout -k 30s 20m /usr/bin/env \
    "PYTHONPATH=$work/candidate/src:$work/candidate" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    "XGW_XRAY_BIN=$work/xray/xray" "XGW_SINGBOX_BIN=$work/sing-box/sing-box" \
    "XGW_MACHINE_DIR=$machine_root" "XGW_TEST_PREVIOUS_SOURCE=$work/baseline" \
    "XGW_TEST_RELEASE_ARCHIVE=$XGW_INPUT_DIR/${names[0]}" XGW_TEST_RELEASE_PANEL_GATE=1 \
    XGW_TEST_RELEASE_PANEL_HTTP=1 XGW_TEST_RELEASE_UNIT_TRANSITION=1 \
    XGW_TEST_RELEASE_LOCAL_UNIT_ROLLBACK=1 XGW_TEST_RELEASE_GUI_SIDEBAR=1 \
    XGW_TEST_RELEASE_GUI_ASSETS=1 XGW_TEST_RELEASE_GUI_WINDOW=1 XGW_TEST_RELEASE_GUI_LOCATIONS=1 \
    "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider -ra -s --tb=short \
    --basetemp="$work/pytest" --junitxml="$work/SYSTEM.xml" \
    tests/stand/test_machine.py::test_release_archive_install_upgrade_and_restore \
    2>&1 | tee "$work/SYSTEM.log" || system_rc=$?
printf 'SYSTEM RC=%s\n' "$system_rc"
cleanup_rc=0
timeout -k 5s 180s /usr/bin/python3 -I -B "$observer" --root "$machine_root" --wait-seconds 150 \
    | tee "$work/CLEANUP-AFTER.json" || cleanup_rc=$?
printf 'CLEANUP RC=%s\n' "$cleanup_rc"
markers_rc=0
for marker in 'RELEASE_CORE xray ' 'RELEASE_CORE sing-box ' RELEASE_FRESH_OK \
    RELEASE_INCOMPLETE_PANEL_REJECTED RELEASE_UPGRADE_OK RELEASE_RESTORE_OK \
    RELEASE_LAN_SINGBOX_OK RELEASE_REMOVAL_OK RELEASE_UNITS_LOCAL_MODEL_OK \
    RELEASE_UNITS_REJECTED_UNCHANGED RELEASE_UNITS_EFFECTIVE_OK RELEASE_UNITS_BASELINE_OK \
    RELEASE_UNITS_BACKUP_OK RELEASE_UNITS_LOCAL_RESTORE_OK RELEASE_INCOMPLETE_GUI_REJECTED \
    RELEASE_INCOMPLETE_GUI_MAP_REJECTED RELEASE_INCOMPLETE_GUI_WINDOW_REJECTED \
    RELEASE_INCOMPLETE_GUI_LOCATIONS_REJECTED; do
    rg -F "$marker" "$work/SYSTEM.log" || markers_rc=1
done
match_hash() {
    local mark=$1 phase=$2 sha=$3
    rg -Fx "RELEASE_$mark $phase SHA256=$sha" "$work/SYSTEM.log" || markers_rc=1
}
for phase in FRESH UPGRADE; do
    match_hash PANEL_JS "$phase" 57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657
    match_hash PANEL_HTML "$phase" cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2
    match_hash SIDEBAR "$phase" 6f1968240d226666e2f3ee85b5cadd55466729eb252d69f80fb9e776dc9c9f10
    match_hash LAUNCHER "$phase" 762a001c41eede84317f50178ca4df3fc2dd54b5d50e324cf5268a5f525e449a
    match_hash GUI_MANIFEST "$phase" ddbaa85795431f7df83e83630b055ef0af0695b9a3a8185505990669386a6369
    match_hash GUI_MAP "$phase" e63255ebdca271f02bb7536b986c9d1d38cd20dea8a1938aa00dca0daeb501a9
    match_hash GUI_WINDOW "$phase" 30750748975fdc683d9b9fce84af4297a19bbb7ac6e19042a21b6518f96562e6
    match_hash GUI_LOCATIONS "$phase" 82bb557c9f5451b60d2d3d160882dbaad2d1760d0ea2bf629371b04e45888ed9
done
for phase in PREVIOUS REJECTED REJECTED_SIDEBAR REJECTED_GUI_MAP REJECTED_GUI_WINDOW REJECTED_GUI_LOCATIONS RESTORE LOCAL_RESTORE; do
    match_hash PANEL_JS "$phase" af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd
    match_hash PANEL_HTML "$phase" 0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed
    match_hash SIDEBAR "$phase" dd0cd5ee9df32f00a823823b4d70ecf9b060ff60bd8461d065e92cec5ac14588
    match_hash LAUNCHER "$phase" b3abfab8ae3cb6f5547e0822f38be98c9103ace57a1ace0b3514056b70db20d8
    match_hash GUI_MANIFEST "$phase" aa0a19855c270caf3464c51b5230cb3f226a11e66d7371c0dc7d7e449c463f41
    match_hash GUI_MAP "$phase" e63255ebdca271f02bb7536b986c9d1d38cd20dea8a1938aa00dca0daeb501a9
    match_hash GUI_WINDOW "$phase" 4bc2104d18502b9e48bb44a413c4a4ece2789c375c31eff80dfa50ed88b12491
    rg -Fx "RELEASE_GUI_LOCATIONS $phase ABSENT" "$work/SYSTEM.log" || markers_rc=1
    rg -Fx "RELEASE_GUI_STAMP $phase LEGACY" "$work/SYSTEM.log" || markers_rc=1
done
fresh_stamp=$(sed -nE 's/^RELEASE_GUI_STAMP FRESH ([a-f0-9]{16})$/\1/p' "$work/SYSTEM.log")
upgrade_stamp=$(sed -nE 's/^RELEASE_GUI_STAMP UPGRADE ([a-f0-9]{16})$/\1/p' "$work/SYSTEM.log")
[[ "$fresh_stamp" =~ ^[a-f0-9]{16}$ && "$fresh_stamp" = "$upgrade_stamp" \
   && "$fresh_stamp" != 94228b7dc7f33b31 ]] || markers_rc=1
rg -q '1 passed' "$work/SYSTEM.log" || markers_rc=1
inputs_rc=0
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 "$work/inputs.sha256") || inputs_rc=$?
printf 'MARKERS RC=%s\nFINAL_INPUT_SHA RC=%s\n' "$markers_rc" "$inputs_rc"
[[ "$test_rc" -eq 0 && "$system_rc" -eq 0 && "$cleanup_rc" -eq 0 && "$markers_rc" -eq 0 && "$inputs_rc" -eq 0 ]]
~~~

Ожидаются TARGET 10/10, SYSTEM 1/1, 20 совпадающих SHA-256 по HTTP и 60 сверок Qt (10 этапов × 6 проверок). Это 52 сверки SHA-256 и восемь проверок отсутствия `locations.py`. Укажите результаты `FRESH`, `PREVIOUS`, `REJECTED`, `REJECTED_SIDEBAR`, `REJECTED_GUI_MAP`, `REJECTED_GUI_WINDOW`, `REJECTED_GUI_LOCATIONS`, `UPGRADE`, `RESTORE` и `LOCAL_RESTORE`. При каждом из пяти отказов должны сохраниться процесс, локальные юниты, веб-панель, все проверяемые Qt-файлы, настройки и тестовый LAN. При установке и обновлении ожидается один новый отпечаток запуска. На базе, после отказов и после отката ожидается `LEGACY`. Подтвердите возврат локальных юнитов с перезагрузкой. Для `CLEANUP=PASS` нужны код 0 и пустой `remaining` до выключения VM. Укажите, потребовалось ли ожидание.

## D. Файловая репетиция отката

В той же VM выполните проверку во временном префиксе от обычного пользователя. Она использует закреплённые входы и может начаться до фазы C. Выполните её также при успешном `SYSTEM`: она независимо проверяет возвращение файлов, настроек и целостность базы на синтетической копии. Результат `FILES` укажите отдельно от `SYSTEM`.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
fallback=$(mktemp -d /var/tmp/xgw-gui-search-return-focus-files.XXXXXXXX)
archive="$XGW_INPUT_DIR/xgw-0.2.0-linux-x86_64-zapret2.tar.gz"
printf '%s  %s\n' b8d568615f35d10a5385f07016b0958239af33e20267af8d8923611cca0bbd53 candidate.tar \
    f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d baseline.tar \
    ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "${archive##*/}" >"$fallback/inputs.sha256"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- "$fallback/inputs.sha256")
mkdir -m 700 -- "$fallback/candidate" "$fallback/baseline" "$fallback/rehearsal"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$fallback/candidate"
tar -xf "$XGW_INPUT_DIR/baseline.tar" -C "$fallback/baseline"
cd "$fallback/candidate"
PYTHONPATH=.:src timeout -k 5s 6m "$TEST_PY" -B -P \
    -m docs.helpers.release_archive_rollback --archive "$archive" --sha256 ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 \
    --baseline "$fallback/baseline" --output "$fallback/rehearsal" 2>&1 | tee "$fallback/FILES.log"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- "$fallback/inputs.sha256")
~~~

## E. Завершение гостя

Выключите гостя после прогона одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 480 секунд на штатное выключение. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-gui-search-return-focus-system.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

## F. Свежая сверка готовности рабочего шлюза

После системной репетиции выполните только чтение на ThinkCentre обычным пользователем в текущем графическом сеансе. Задайте PACKED_ARCHIVE на локально сохранённый архив SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`. Используйте `pin_dir` из A. Помощник уже принят на `b3f7f908`; его исходники в кандидате совпадают с принятой версией. [Предыдущая сверка готовности](https://github.com/1521572-lang/xgw/blob/1513b6424678c23bddd56d19c4cbc0ec6947d012/docs/reports/2026-12-19T1248Z_p1-gui-session-desktop-readiness.md). Техническим блокировщиком на 12:48 UTC был XGW_GATEWAY_NOT_HEALTHY (DEGRADED, отвечали 2 из 5 участников). Если графический сеанс недоступен, выполните остальные чтения без `--session-desktop-entrypoint` и отметьте SESSION_DESKTOP=BLOCKED. Значения директив, адрес панели, PID, пути, команды запуска и приватные данные остаются локально. В отчёте приводите только агрегаты и классификации.

~~~bash
set -euo pipefail
umask 077
archive=${PACKED_ARCHIVE:?Укажите абсолютный путь к принятому Linux-архиву}
[[ "$EUID" != 0 && "$archive" = /* && -f "$archive" ]]
test "$(stat -c '%s' -- "$archive")" = 2210773
printf '%s  %s\n' ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "$archive" | sha256sum --strict -c -
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
host_work=$(mktemp -d /var/tmp/xgw-gui-search-return-focus-readiness.XXXXXXXX)
for input in candidate baseline; do
    mkdir -m 700 -- "$host_work/$input"
    tar -xf "$pin_dir/$input.tar" -C "$host_work/$input"
done
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
    HOME="$HOME" XDG_DATA_HOME="${XDG_DATA_HOME-}" XDG_DATA_DIRS="${XDG_DATA_DIRS-}" \
    PYTHONPATH="$host_work/candidate:$host_work/candidate/src" \
    /usr/bin/python3 -B -P -m docs.helpers.release_archive_window_readiness \
    --archive "$archive" --sha256 ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 \
    --baseline "$host_work/baseline" --root / --systemd --unit-directives --desktop-entrypoints \
    --session-desktop-entrypoint \
    >"$host_work/READINESS.json" 2>"$host_work/READINESS.log"
printf 'READINESS=%s\n' "$host_work/READINESS.json"
~~~

В отчёте укажите `HOST_READINESS` отдельно от SYSTEM и FILES: совпадение 631 файла базы, состояние каталога поставки, зарегистрированных и эффективных юнитов, системной команды и ярлыка графического сеанса, свежесть снимка, состояние шлюза, число отвечающих участников, возраст незавершённых отказов, `blocked_by`. При неготовности отметьте `WORKING_UPDATE=BLOCKED`, перечислите причины и сохраните диагностику локально. При HEALTHY и отсутствии блокировщиков — `WORKING_UPDATE=READY_FOR_WINDOW`. Установка на шлюз в этой карточке не выполняется; проверка и резервная копия для рабочего обновления будут повторены непосредственно перед установкой.

## G. Отчёт и передача рабочего обновления

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-gui-search-return-focus-system.md` при любом исходе. Укажите закреплённые SHA ТЗ, предыдущего отчёта, коммита публикации повторно используемого бандла, кандидата, принятого системного теста и помощника готовности, родителя и базы, SHA-256 входов, результаты PIN, IMAGE, PACKAGES, TARGET, SYSTEM, PANEL_HTTP, SIDEBAR_SYSTEM, GUI_ASSETS_SYSTEM, GUI_WINDOW_SYSTEM, GUI_LOCATIONS_SYSTEM, GUI_STAMP, UNIT_TRANSITION, LOCAL_UNIT_ROLLBACK, CLEANUP, FILES, SHUTDOWN, HOST_READINESS, WORKING_UPDATE и APPLY=SKIPPED. Системную и файловую репетиции оцените отдельно от состояния работающего шлюза. Сохраните обе суммы для каждого этапа HTTP и отчёт наблюдения до выключения, а также точный архив и его контрольную сумму для рабочего окна. Одноразовые ссылки и cookies в отчёт не включайте. При первом незавершённом этапе запишите его причину.
