# ThinkCentre · P1 · Установка и откат архива с исправлением фокуса Qt

Проверьте принятый архив `c13d02f7` в отдельной Noble VM с вложенным systemd-nspawn. Подтвердите чистую установку, отдельные отказы неполной веб-панели и неполного Qt-комплекта, обновление, возврат к базе и восстановление локальных юнитов из копии. На каждом этапе сверьте `sidebar.py`, выбранный загрузчиком установленного Qt, и оба HTTP-ответа панели. Отказ установки без `sidebar.py` должен сохранить рабочий процесс, файлы и тестовый LAN. Qt-поведение уже проверено в отчёте 07:37 UTC. Для рабочего шлюза `APPLY=SKIPPED`.

[Приёмка Qt из архива](https://github.com/1521572-lang/xgw/blob/0477df34acf621940b5ecd8cf9f24d26d9b0acbb/docs/reports/2026-12-18T0737Z_p1-gui-server-action-focus-release.md) · [Системная приёмка предыдущего архива](https://github.com/1521572-lang/xgw/blob/dc9c3a70c983b28d52bd454dc3b44ad75dd83cec/docs/reports/2026-12-18T0636Z_p1-release-device-local-unit-rollback.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-server-action-focus-system-2026-12-18-3862be4c` |
| Предыдущий отчёт очереди | `0477df34acf621940b5ecd8cf9f24d26d9b0acbb` |
| Поставляемая ревизия | `c13d02f775c74a4e870a95626b671490941b4ed3` |
| Кандидат со стендом | `3862be4c82ae486b9a46d611fd6647cc0813b569` |
| Родитель и предок бандла | `3a0d919a4233d84bd61698bb744735f63aa14c75` |
| Ветка бандла | `refs/heads/codex/gui-server-action-focus-system-20261218` |
| SHA-256 бандла | `a49f157efc73d8577cfe93af3867efe22c0ccffc60da96543fb62ce794d5135b` |
| SHA-256 candidate.tar | `3aebd1a4c00b5c10a6a961a0ba702e6dca7b559ab9020bf052cc81ccea1f3f62` |
| SHA-256 списка изменённых путей | `d3c323fa1673127b6e64bc430012ae06fe299f4db5505a5bec47ede75a5d5467` |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` |
| SHA-256 Linux-архива | `20e87e85d2b7f90cf4605cae37fab27d5c28d4be534717414bf88dd77badba9f` |
| SHA-256 исходников Linux-архива | `891378f1e3416cc80e8c14553bfa1dab4f2ccc3e88b123c60d1ed50e68d2f625` |
| SHA-256 нового `app.js` | `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657` |
| SHA-256 `app.js` базы | `af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd` |
| SHA-256 нового `index.html` | `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2` |
| SHA-256 `index.html` базы | `0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed` |
| SHA-256 `sidebar.py` архива | `146680c01b68601c8dbfce2c6ebc9ee5431997b1a25cec852f3a5381ed08c0b2` |
| SHA-256 `sidebar.py` базы | `dd0cd5ee9df32f00a823823b4d70ecf9b060ff60bd8461d065e92cec5ac14588` |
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
code=3862be4c82ae486b9a46d611fd6647cc0813b569
parent=3a0d919a4233d84bd61698bb744735f63aa14c75
report=0477df34acf621940b5ecd8cf9f24d26d9b0acbb
ref=refs/heads/codex/gui-server-action-focus-system-20261218
card=docs/handoff/P1-GUI-SERVER-ACTION-FOCUS-SYSTEM-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p1-gui-server-action-focus-system.bundle
pin_dir=$(mktemp -d /tmp/xgw-gui-server-action-focus-system-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' a49f157efc73d8577cfe93af3867efe22c0ccffc60da96543fb62ce794d5135b "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
test "$(cat "$pin_dir/changed-files.txt")" = tests/stand/test_machine.py
printf '%s  %s\n' d3c323fa1673127b6e64bc430012ae06fe299f4db5505a5bec47ede75a5d5467 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
baseline=1914cda32d140b71616a1557dafd83abffc46d3e
release=c13d02f775c74a4e870a95626b671490941b4ed3
for revision in "$baseline" "$release"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git diff --exit-code "$release" "$code" -- README.md pyproject.toml config.example.toml src packaging vpn_ui third_party
git diff --exit-code '36c90b25eafce15b3c78abf6482489c5d3852abb' "$code" -- docs/helpers/noble_stand_cleanup.py
test "$(git show "$code:src/xgw/ui/app.js" | sha256sum | cut -d' ' -f1)" = 57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657
test "$(git show "$baseline:src/xgw/ui/app.js" | sha256sum | cut -d' ' -f1)" = af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd
test "$(git show "$code:src/xgw/ui/index.html" | sha256sum | cut -d' ' -f1)" = cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2
test "$(git show "$baseline:src/xgw/ui/index.html" | sha256sum | cut -d' ' -f1)" = 0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed
test "$(git show "$code:vpn_ui/xgw/sidebar.py" | sha256sum | cut -d' ' -f1)" = 146680c01b68601c8dbfce2c6ebc9ee5431997b1a25cec852f3a5381ed08c0b2
test "$(git show "$baseline:vpn_ui/xgw/sidebar.py" | sha256sum | cut -d' ' -f1)" = dd0cd5ee9df32f00a823823b4d70ecf9b060ff60bd8461d065e92cec5ac14588
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline"
printf '%s  %s\n' 3aebd1a4c00b5c10a6a961a0ba702e6dca7b559ab9020bf052cc81ccea1f3f62 candidate.tar \
    f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d baseline.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-focus-system.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

Изменён только системный тест. Для проверки выбора файла используется штатный поиск корня установленного Qt-комплекта. Поставляемые файлы и помощник очистки совпадают с принятыми ревизиями.

## B. Входные архивы и ядра

Сверьте принятый Linux-архив. По отчёту 07:37 UTC обе локальные сборки сохранены. Если файл недоступен, воспроизведите сборку из `c13d02f7` по разделу B ТЗ `f8b9d7c8`. Для этого создайте `candidate.tar` командой `git -c tar.umask=0002 archive --format=tar "$release"` и сверьте хеш исходников из таблицы. Для системного прогона используйте архив размером 2 209 560 байт с закреплённым SHA-256. [ТЗ приёмки архива](https://github.com/1521572-lang/xgw/blob/f8b9d7c81524b7cf74872e34f280f717b8d81807/docs/handoff/P1-GUI-SERVER-ACTION-FOCUS-RELEASE-THINKCENTRE-2026-12-18.md).

Положите на диск входов для VM `candidate.tar`, `baseline.tar`, `sources.sha256`, Linux-архив XGW, `Xray-linux-64.zip` и `sing-box-1.14.7-linux-amd64.tar.gz`. Ядра берите из доверенного кеша или соответствующих официальных выпусков. [Проверка Xray 26.11.9](https://github.com/1521572-lang/xgw/blob/92b47b9a29e9cce987498bb7285f03af391fffa3/docs/reports/2026-12-05T212800Z_a2-xray-linux-26-11-9.md) · [Проверка sing-box 1.14.7](https://github.com/1521572-lang/xgw/blob/a1276e909bd100dc8cc1db0dc2ff74f4e399aff7/docs/reports/2026-12-05T223800Z_a2-singbox-1-14-7.md).

## C. Прогон стенда внутри одноразовой VM

В госте задайте XGW_INPUT_DIR и TEST_PY. В госте нужны пакеты из первого прогона, включая пять библиотек запуска nfqws2. Проверьте их заранее. Подготовку пакетов выполните по схеме принятого системного прогона. Измерительный гость запускается с `-nic none`, диск входов передаётся с `readonly=on` и монтируется с `ro`. Команды sudo направлены в эту VM, тест создаёт вложенный контейнер с отдельной сетью и утилизирует его. Если подготовка вложенного стенда недоступна, укажите причину и выполните фазу D.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /var/tmp/xgw-gui-server-action-focus-system.XXXXXXXX)
printf 'WORK=%s\n' "$work"
names=(xgw-0.2.0-linux-x86_64-zapret2.tar.gz Xray-linux-64.zip sing-box-1.14.7-linux-amd64.tar.gz)
printf '%s  %s\n' 20e87e85d2b7f90cf4605cae37fab27d5c28d4be534717414bf88dd77badba9f "${names[0]}" b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82 "${names[1]}" f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a "${names[2]}" >"$work/inputs.sha256"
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
    tests/test_noble_stand_cleanup.py tests/test_noble_vm_shutdown.py \
    2>&1 | tee "$work/TARGET.log" || test_rc=$?
printf 'TARGET RC=%s\n' "$test_rc"
machine_root="/var/lib/xgw-gui-server-action-focus-system.${work##*.}"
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
    RELEASE_UNITS_BACKUP_OK RELEASE_UNITS_LOCAL_RESTORE_OK RELEASE_INCOMPLETE_GUI_REJECTED; do
    rg -F "$marker" "$work/SYSTEM.log" || markers_rc=1
done
for phase in FRESH UPGRADE; do
    rg -Fx "RELEASE_PANEL_JS $phase SHA256=57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657" "$work/SYSTEM.log" || markers_rc=1
    rg -Fx "RELEASE_PANEL_HTML $phase SHA256=cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2" "$work/SYSTEM.log" || markers_rc=1
done
for phase in PREVIOUS REJECTED REJECTED_SIDEBAR RESTORE LOCAL_RESTORE; do
    rg -Fx "RELEASE_PANEL_JS $phase SHA256=af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd" "$work/SYSTEM.log" || markers_rc=1
    rg -Fx "RELEASE_PANEL_HTML $phase SHA256=0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed" "$work/SYSTEM.log" || markers_rc=1
done
for phase in FRESH UPGRADE; do
    rg -Fx "RELEASE_SIDEBAR $phase SHA256=146680c01b68601c8dbfce2c6ebc9ee5431997b1a25cec852f3a5381ed08c0b2" "$work/SYSTEM.log" || markers_rc=1
done
for phase in PREVIOUS REJECTED REJECTED_SIDEBAR RESTORE LOCAL_RESTORE; do
    rg -Fx "RELEASE_SIDEBAR $phase SHA256=dd0cd5ee9df32f00a823823b4d70ecf9b060ff60bd8461d065e92cec5ac14588" "$work/SYSTEM.log" || markers_rc=1
done
rg -q '1 passed' "$work/SYSTEM.log" || markers_rc=1
inputs_rc=0
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 "$work/inputs.sha256") || inputs_rc=$?
printf 'MARKERS RC=%s\nFINAL_INPUT_SHA RC=%s\n' "$markers_rc" "$inputs_rc"
[[ "$test_rc" -eq 0 && "$system_rc" -eq 0 && "$cleanup_rc" -eq 0 && "$markers_rc" -eq 0 && "$inputs_rc" -eq 0 ]]
~~~

Ожидаются TARGET 10/10, SYSTEM 1/1, четырнадцать совпадающих SHA-256 по HTTP и семь совпадающих сумм выбранного `sidebar.py`. Укажите результаты `FRESH`, `PREVIOUS`, `REJECTED`, `REJECTED_SIDEBAR`, `UPGRADE`, `RESTORE` и `LOCAL_RESTORE`. При отказе обоих неполных архивов должны сохраниться процесс, локальные юниты, веб-панель, `sidebar.py`, настройки и тестовый LAN. Прежние проверки восстановления локальных юнитов и перезагрузки сохраняются. Для `CLEANUP=PASS` нужны код 0 и пустой `remaining` до выключения VM. Укажите, потребовалось ли ожидание.

## D. Файловая репетиция при недоступном вложенном стенде

В той же VM выполните проверку во временном префиксе от обычного пользователя. Она дополняет отчёт результатом файлового возврата с тем же архивом.

~~~bash
set -euo pipefail
[[ "$EUID" != 0 && "$work" = /var/tmp/xgw-gui-server-action-focus-system.* ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
mkdir -m 700 -- "$work/rehearsal"
cd "$work/candidate"
PYTHONPATH=.:src timeout -k 5s 6m "$TEST_PY" -B -P \
    -m docs.helpers.release_archive_rollback --archive "$XGW_INPUT_DIR/xgw-0.2.0-linux-x86_64-zapret2.tar.gz" \
    --sha256 20e87e85d2b7f90cf4605cae37fab27d5c28d4be534717414bf88dd77badba9f --baseline "$work/baseline" \
    --output "$work/rehearsal" 2>&1 | tee "$work/FILES.log"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 "$work/inputs.sha256")
~~~

## E. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 480 секунд на штатное выключение. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-gui-focus-system.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-gui-server-action-focus-system.md` при любом исходе. Укажите закреплённые SHA ТЗ, предыдущего отчёта, кандидата, родителя и базы, SHA-256 входов, результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `SYSTEM`, `PANEL_HTTP`, `SIDEBAR_SYSTEM`, `UNIT_TRANSITION`, `LOCAL_UNIT_ROLLBACK`, `CLEANUP`, `SHUTDOWN` и `APPLY=SKIPPED`. Сохраните обе суммы для каждого этапа HTTP и отчёт наблюдения до выключения. Одноразовые ссылки и cookies в отчёт не включайте. При первом незавершённом этапе запишите его причину.
