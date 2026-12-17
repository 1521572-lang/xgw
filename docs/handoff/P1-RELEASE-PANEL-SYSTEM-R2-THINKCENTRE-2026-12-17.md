# ThinkCentre · P1 · Повтор системной приёмки Linux-архива

Повторите системную приёмку того же Linux-архива после правки тестовой конфигурации. Первый прогон дошёл до чистой установки, а затем испытание остановилось на сравнении config.toml. Установщик штатно закомментировал устаревший `xray.version`, записанный стендом. Теперь стенд не задаёт этот ключ, а проверка побайтного сохранения настроек остаётся строгой. Изменился только `tests/stand/stand.py`. В одноразовой VM проверьте отказ при отсутствии `index.html`, обычное обновление, возврат к `1914cda3`, доступность тестового LAN через мост sing-box и удаление. [Отчёт первого прогона](https://github.com/1521572-lang/xgw/blob/5c111b2aaaa2d6ac4a7ddbd7de1568019a6ffd05/docs/reports/2026-12-17T1525Z_p1-release-panel-system.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-panel-system-r2-2026-12-17-2079b39b` |
| Предыдущий отчёт очереди | `5c111b2aaaa2d6ac4a7ddbd7de1568019a6ffd05` |
| Поставляемая ревизия | `23c5b49d3fc776ce72a826dabeb0e0a1fb8dc733` |
| Кандидат со стендом | `2079b39b9aae7ada98f2035d411fcc54197be5ba` |
| Родитель и предок бандла | `13d40f39d6d827b03d6be9edeed01d9462e86814` |
| Ветка бандла | `refs/heads/codex/release-panel-system-r2-20261217` |
| SHA-256 бандла | `24114531918620f235258b33bcbc5120461d6594353bf44215d2b629517a9cee` |
| SHA-256 candidate.tar | `97c760e4aed92760488e0c0e11f2b0a217ddf69dccb56496745567b13b8f6d44` |
| SHA-256 списка изменённых путей | `7f40613356699fc0c4a752fcee31591f235515a69d90025fb57883fb650ffe23` |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` |
| SHA-256 Linux-архива | `394c328c0261c0c50a125754241e440de7291d7a36bb41017a6222522b315439` |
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
code=2079b39b9aae7ada98f2035d411fcc54197be5ba
parent=13d40f39d6d827b03d6be9edeed01d9462e86814
report=5c111b2aaaa2d6ac4a7ddbd7de1568019a6ffd05
ref=refs/heads/codex/release-panel-system-r2-20261217
card=docs/handoff/P1-RELEASE-PANEL-SYSTEM-R2-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p1-release-panel-system-r2.bundle
pin_dir=$(mktemp -d /tmp/xgw-release-panel-system-r2-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 24114531918620f235258b33bcbc5120461d6594353bf44215d2b629517a9cee "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' 7f40613356699fc0c4a752fcee31591f235515a69d90025fb57883fb650ffe23 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
baseline=1914cda32d140b71616a1557dafd83abffc46d3e
git cat-file -e "$baseline^{commit}" || git fetch --no-tags origin "$baseline"
git diff --exit-code 23c5b49d3fc776ce72a826dabeb0e0a1fb8dc733 "$code" -- packaging src vpn_ui third_party pyproject.toml config.example.toml
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline"
printf '%s  %s\n' 97c760e4aed92760488e0c0e11f2b0a217ddf69dccb56496745567b13b8f6d44 candidate.tar \
    f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d baseline.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-release-panel-system-r2.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

Изменён только `tests/stand/stand.py`. Со времени предыдущего стенда архив и проверка сценария установки совпадают.

## B. Входные архивы и ядра

Сверьте принятый Linux-архив. Если копия не сохранена, пересоберите его обычным пользователем Ubuntu 24.04 amd64 из `candidate.tar` по командам первой приёмки. Сравните с закреплённым SHA-256. При отличии сохраните первый расходящийся SHA и версии системных библиотек. Для теста сойдутся только байты закреплённого архива.

Положите на диск входов для VM `candidate.tar`, `baseline.tar`, `sources.sha256`, Linux-архив XGW, `Xray-linux-64.zip` и `sing-box-1.14.7-linux-amd64.tar.gz`. Ядра берите из доверенного кеша или соответствующих официальных выпусков. [Проверка Xray 26.11.9](https://github.com/1521572-lang/xgw/blob/92b47b9a29e9cce987498bb7285f03af391fffa3/docs/reports/2026-12-05T212800Z_a2-xray-linux-26-11-9.md) · [Проверка sing-box 1.14.7](https://github.com/1521572-lang/xgw/blob/a1276e909bd100dc8cc1db0dc2ff74f4e399aff7/docs/reports/2026-12-05T223800Z_a2-singbox-1-14-7.md).

## C. Прогон стенда внутри одноразовой VM

В госте задайте XGW_INPUT_DIR и TEST_PY. В госте нужны пакеты из первого прогона, включая пять библиотек запуска nfqws2. Проверьте их заранее. Если пакетов нет, можно использовать проверенные пакеты Noble в одноразовой VM. Гость без сетевого адаптера. Команды sudo направлены в эту VM, тест создаёт вложенный контейнер с отдельной сетью и утилизирует его. Если подготовка вложенного стенда недоступна, укажите причину и выполните фазу D.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw ]]
work=$(mktemp -d /var/tmp/xgw-release-panel-system-r2.XXXXXXXX)
printf 'WORK=%s\n' "$work"
names=(xgw-0.2.0-linux-x86_64-zapret2.tar.gz Xray-linux-64.zip sing-box-1.14.7-linux-amd64.tar.gz)
printf '%s  %s\n' 394c328c0261c0c50a125754241e440de7291d7a36bb41017a6222522b315439 "${names[0]}" b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82 "${names[1]}" f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a "${names[2]}" >"$work/inputs.sha256"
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
(
    set -euo pipefail
    for package in systemd-container network-manager iproute2 nftables ufw dnsmasq-base \
        sstp-client curl dnsutils openssl liblua5.4-0 libnetfilter-queue1 libnfnetlink0 libmnl0 zlib1g; do
        status=$(dpkg-query -W -f='${db:Status-Status}' "$package" 2>/dev/null || true)
        if [[ "$status" != installed ]]; then
            printf 'Отсутствует пакет %s\n' "$package"
            exit 1
        fi
    done
    for tool in systemd-nspawn machinectl nsenter ip nft nmcli ufw dnsmasq sstpc; do
        command -v "$tool"
    done
    machine_root="/var/lib/xgw-release-panel-system-r2.${work##*.}"
    clear_stand() {
        if sudo -n /usr/bin/machinectl show xgwm >/dev/null 2>&1 ||
           ip netns list | awk '{print $1}' | rg -x 'xgwm-(inet|lan)' ||
           ip link show dev xgwm-wan >/dev/null 2>&1 ||
           ip link show dev xgwm-lan >/dev/null 2>&1 ||
           mountpoint -q "$machine_root" || mountpoint -q "$machine_root/root"; then
            printf 'Ресурс стенда уже занят или не удалён\n'
            return 1
        fi
    }
    sudo -n /usr/bin/machinectl --version >/dev/null
    clear_stand
    [[ ! -e "$machine_root" ]]
    rc=0
    sudo -n /usr/bin/timeout -k 30s 20m /usr/bin/env \
        "PYTHONPATH=$work/candidate/src:$work/candidate" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "XGW_XRAY_BIN=$work/xray/xray" "XGW_SINGBOX_BIN=$work/sing-box/sing-box" \
        "XGW_MACHINE_DIR=$machine_root" "XGW_TEST_PREVIOUS_SOURCE=$work/baseline" \
        "XGW_TEST_RELEASE_ARCHIVE=$XGW_INPUT_DIR/${names[0]}" XGW_TEST_RELEASE_PANEL_GATE=1 \
        "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider -ra -s --tb=short \
        --basetemp="$work/pytest" --junitxml="$work/SYSTEM.xml" \
        tests/stand/test_machine.py::test_release_archive_install_upgrade_and_restore || rc=$?
    clear_stand
    printf 'CLEANUP=PASS\n'
    test "$rc" -eq 0
) 2>&1 | tee "$work/SYSTEM.log"
for marker in 'RELEASE_CORE xray ' 'RELEASE_CORE sing-box ' RELEASE_FRESH_OK \
    RELEASE_INCOMPLETE_PANEL_REJECTED RELEASE_UPGRADE_OK RELEASE_RESTORE_OK \
    RELEASE_LAN_SINGBOX_OK RELEASE_REMOVAL_OK; do
    rg -F "$marker" "$work/SYSTEM.log"
done
test "$(rg -c '1 passed' "$work/SYSTEM.log")" -ge 1
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 "$work/inputs.sha256")
~~~

SYSTEM считается пройденным, когда тест дал 1 passed и все метки. RELEASE_INCOMPLETE_PANEL_REJECTED должен подтвердить прежний PID, доступность тестового LAN и сохранность настроек. Укажите версии обоих ядер и каким способом подготовлены пакеты в VM.

## D. Файловая репетиция при недоступном вложенном стенде

В той же VM выполните проверку во временном префиксе от обычного пользователя. Она дополняет отчёт результатом файлового возврата с тем же архивом.

~~~bash
set -euo pipefail
[[ "$EUID" != 0 && "$work" = /var/tmp/xgw-release-panel-system-r2.* ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
mkdir -m 700 -- "$work/rehearsal"
cd "$work/candidate"
PYTHONPATH=.:src timeout -k 5s 6m "$TEST_PY" -B -P \
    -m docs.helpers.release_archive_rollback --archive "$XGW_INPUT_DIR/xgw-0.2.0-linux-x86_64-zapret2.tar.gz" \
    --sha256 394c328c0261c0c50a125754241e440de7291d7a36bb41017a6222522b315439 --baseline "$work/baseline" \
    --output "$work/rehearsal" 2>&1 | tee "$work/FILES.log"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 "$work/inputs.sha256")
~~~

## E. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 180 секунд на штатное выключение. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-release-panel-system-r2.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-release-panel-system-r2.md` при любом исходе. Приведите закреплённые SHA ТЗ, кандидата, родителя и базы, SHA-256 входов, PIN, IMAGE, PACKAGES, SYSTEM, CLEANUP, SHUTDOWN и APPLY=SKIPPED для рабочего шлюза. Если выполнена файловая репетиция, укажите результат отдельно. При первом незавершённом этапе запишите точный блокер.
