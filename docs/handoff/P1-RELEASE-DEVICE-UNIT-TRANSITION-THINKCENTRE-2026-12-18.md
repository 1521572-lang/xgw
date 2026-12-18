# ThinkCentre · P1 · Установка и откат с моделью локальных юнитов systemd

В отчёте 05:36 UTC у рабочего `xgw.service` отсутствуют четыре пакетные директивы защиты, у `xgw-core-recover@.service` — три. Воспроизведите эти отсутствующие строки на базовой установке в одноразовом контейнере. Отличие `xgw-net.service` представлено комментарием. Значения из рабочего шлюза для модели не нужны. Проверьте, что отказ неполного архива сохраняет все фрагменты побайтно, обновление применяет пакетные юниты и защиты, а возврат к базовому пакету восстанавливает его юниты. Сверьте панель и тестовый путь LAN на штатных этапах, подтвердите очистку до выключения VM. Для рабочего шлюза `APPLY=SKIPPED`.

[Сравнение локальных юнитов](https://github.com/1521572-lang/xgw/blob/4751a7bd561f3d67e30d386bf1d28114d09cc521/docs/reports/2026-12-18T0536Z_p1-release-device-unit-directives.md) · [Принятая проверка очистки](https://github.com/1521572-lang/xgw/blob/f240418934808e55bf1a80e2d588e3ec655561c3/docs/reports/2026-12-18T0416Z_p1-noble-stand-cleanup.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-device-unit-transition-2026-12-18-85ab7c70` |
| Предыдущий отчёт очереди | `4751a7bd561f3d67e30d386bf1d28114d09cc521` |
| Поставляемая ревизия | `210c3f9b412e010679c6c2347397439449957ee6` |
| Кандидат со стендом | `85ab7c70b18208799f27d6c447521ccb5a86135e` |
| Родитель и предок бандла | `f2a8294e30a7365772756a69ef6e0e86b1da8a6f` |
| Ветка бандла | `refs/heads/codex/release-device-unit-transition-20261218` |
| SHA-256 бандла | `74661ec2153d2018188d887b0c05545ef224fcf26822cea8498132dfa53b0e6a` |
| SHA-256 candidate.tar | `83ffff337619b2556fec376907669d19fc8beeffd4eaaea475ef581bccddb1d3` |
| SHA-256 списка изменённых путей | `d3c323fa1673127b6e64bc430012ae06fe299f4db5505a5bec47ede75a5d5467` |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` |
| SHA-256 Linux-архива | `2119d50233f846e6d54d1a84f285a51209bb1568efeee842319480b04e90c3fd` |
| SHA-256 исходников Linux-архива | `0df327657f33c502d8347e697a470b3771aca3fd75d30a036b8e4d06c9afff82` |
| SHA-256 нового `app.js` | `57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657` |
| SHA-256 `app.js` базы | `af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd` |
| SHA-256 нового `index.html` | `cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2` |
| SHA-256 `index.html` базы | `0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed` |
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
code=85ab7c70b18208799f27d6c447521ccb5a86135e
parent=f2a8294e30a7365772756a69ef6e0e86b1da8a6f
report=4751a7bd561f3d67e30d386bf1d28114d09cc521
ref=refs/heads/codex/release-device-unit-transition-20261218
card=docs/handoff/P1-RELEASE-DEVICE-UNIT-TRANSITION-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p1-release-device-unit-transition.bundle
pin_dir=$(mktemp -d /tmp/xgw-release-device-unit-transition-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 74661ec2153d2018188d887b0c05545ef224fcf26822cea8498132dfa53b0e6a "$pin_dir/code.bundle" | sha256sum --strict -c -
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
release=210c3f9b412e010679c6c2347397439449957ee6
for revision in "$baseline" "$release"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git diff --exit-code "$release" "$code" -- README.md pyproject.toml config.example.toml src packaging vpn_ui third_party
git diff --exit-code '36c90b25eafce15b3c78abf6482489c5d3852abb' "$code" -- docs/helpers/noble_stand_cleanup.py
test "$(git show "$code:src/xgw/ui/app.js" | sha256sum | cut -d' ' -f1)" = 57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657
test "$(git show "$baseline:src/xgw/ui/app.js" | sha256sum | cut -d' ' -f1)" = af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd
test "$(git show "$code:src/xgw/ui/index.html" | sha256sum | cut -d' ' -f1)" = cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2
test "$(git show "$baseline:src/xgw/ui/index.html" | sha256sum | cut -d' ' -f1)" = 0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline"
printf '%s  %s\n' 83ffff337619b2556fec376907669d19fc8beeffd4eaaea475ef581bccddb1d3 candidate.tar \
    f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d baseline.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-device-unit-transition.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

Изменён только системный тест. Поставляемые файлы и помощник очистки совпадают с принятыми ревизиями.

## B. Входные архивы и ядра

Сверьте принятый Linux-архив. В отчёте 02:59 UTC подтверждено, что локальная сборка на 2 209 494 байта сохранена. Если файл недоступен, воспроизведите сборку из `210c3f9b` по инструкциям двух сборок в разделе B ТЗ `d8e4e4ec`. Для этого создайте `candidate.tar` командой `git -c tar.umask=0002 archive --format=tar "$release"` и сверьте хеш исходников из таблицы. Для системного прогона используйте архив с закреплённым SHA-256. При отличии запишите полученную сумму и версии системных библиотек. [ТЗ приёмки сборки](https://github.com/1521572-lang/xgw/blob/d8e4e4ec4c5d228b948703c2d092629064903c0e/docs/handoff/P1-PANEL-DEVICE-FOCUS-RELEASE-THINKCENTRE-2026-12-18.md).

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
work=$(mktemp -d /var/tmp/xgw-release-device-unit-transition.XXXXXXXX)
printf 'WORK=%s\n' "$work"
names=(xgw-0.2.0-linux-x86_64-zapret2.tar.gz Xray-linux-64.zip sing-box-1.14.7-linux-amd64.tar.gz)
printf '%s  %s\n' 2119d50233f846e6d54d1a84f285a51209bb1568efeee842319480b04e90c3fd "${names[0]}" b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82 "${names[1]}" f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a "${names[2]}" >"$work/inputs.sha256"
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
machine_root="/var/lib/xgw-release-device-unit-transition.${work##*.}"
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
    RELEASE_UNITS_REJECTED_UNCHANGED RELEASE_UNITS_EFFECTIVE_OK RELEASE_UNITS_BASELINE_OK; do
    rg -F "$marker" "$work/SYSTEM.log" || markers_rc=1
done
for phase in FRESH UPGRADE; do
    rg -Fx "RELEASE_PANEL_JS $phase SHA256=57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657" "$work/SYSTEM.log" || markers_rc=1
    rg -Fx "RELEASE_PANEL_HTML $phase SHA256=cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2" "$work/SYSTEM.log" || markers_rc=1
done
for phase in PREVIOUS REJECTED RESTORE; do
    rg -Fx "RELEASE_PANEL_JS $phase SHA256=af2bf8754a4170e9beab387691690a6f065fc3b0a89177808df2a8e3e181fafd" "$work/SYSTEM.log" || markers_rc=1
    rg -Fx "RELEASE_PANEL_HTML $phase SHA256=0d1b63813f34c4683d56f91601fae139428510bed353681c595fb8de18cb20ed" "$work/SYSTEM.log" || markers_rc=1
done
rg -q '1 passed' "$work/SYSTEM.log" || markers_rc=1
inputs_rc=0
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 "$work/inputs.sha256") || inputs_rc=$?
printf 'MARKERS RC=%s\nFINAL_INPUT_SHA RC=%s\n' "$markers_rc" "$inputs_rc"
[[ "$test_rc" -eq 0 && "$system_rc" -eq 0 && "$cleanup_rc" -eq 0 && "$markers_rc" -eq 0 && "$inputs_rc" -eq 0 ]]
~~~

Ожидаются 10 проверок TARGET, один прошедший системный тест и десять совпадающих SHA-256 по HTTP. Метки `RELEASE_UNITS_*` подтверждают создание модели, побайтную сохранность всех управляемых unit-файлов после отказа неполного архива, действующие защитные настройки из архива и совпадение файлов юнитов после отката с базовым пакетом. При откате на базовый пакет локальная модель заменяется пакетными файлами. Зафиксируйте это отдельно от сохранности после отказа. Укажите содержимое `initial` и `remaining` из JSON, а также время ожидания. Для `CLEANUP=PASS` нужен код 0 и пустой `remaining` до запуска `poweroff`. Если остановка прошла сразу, это допустимый результат, поскольку контракт отдельно проверяет задержку и недоступность наблюдения. При `BUSY` или `UNCONFIRMED` сохраните результат и завершите гостя штатно.

## D. Файловая репетиция при недоступном вложенном стенде

В той же VM выполните проверку во временном префиксе от обычного пользователя. Она дополняет отчёт результатом файлового возврата с тем же архивом.

~~~bash
set -euo pipefail
[[ "$EUID" != 0 && "$work" = /var/tmp/xgw-release-device-unit-transition.* ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
mkdir -m 700 -- "$work/rehearsal"
cd "$work/candidate"
PYTHONPATH=.:src timeout -k 5s 6m "$TEST_PY" -B -P \
    -m docs.helpers.release_archive_rollback --archive "$XGW_INPUT_DIR/xgw-0.2.0-linux-x86_64-zapret2.tar.gz" \
    --sha256 2119d50233f846e6d54d1a84f285a51209bb1568efeee842319480b04e90c3fd --baseline "$work/baseline" \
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
qemu-img check -f qcow2 "$pin_dir/noble-device-unit-transition.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-release-device-unit-transition.md` при любом исходе. Укажите закреплённые SHA ТЗ, предыдущего отчёта, кандидата, родителя и базы, SHA-256 входов, результаты `PIN`, `IMAGE`, `PACKAGES`, `TARGET`, `SYSTEM`, `PANEL_HTTP`, `UNIT_TRANSITION`, `CLEANUP`, `SHUTDOWN` и `APPLY=SKIPPED`. Сохраните обе суммы для каждого этапа HTTP и отчёт наблюдения до выключения. Одноразовые ссылки и cookies в отчёт не включайте. При первом незавершённом этапе запишите его причину.
