# ThinkCentre · P0 · A2/A10 · обновление копии тестовой VM

Flash готовит обновлённую копию гостевого образа Noble GA для следующих приёмок. В исходном образе загружено ядро `6.8.0-147.147`, а `libsqlite3-0` имеет версию `3.45.1-1ubuntu2.8`. Оба пакета Python проходят сверку. [Отчёт исходного образа](https://github.com/1521572-lang/xgw/blob/abb3839cdce4331bf2a969bae051d89692b380a3/docs/reports/2026-12-12T0626Z_p0-a2-a10-vm-baseline.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p0-a2-a10-vm-refresh-2026-12-12-2afc2119` |
| Кандидат | `2afc2119a8eecf3d14c3b42494fb615c782ebeca` |
| Родитель и предок бандла | `07419a1771efc44bd4dcbd08cfd13fd8a2596cdb` |
| Ссылка внутри бандла | `refs/heads/test/p0-noble-vm-refresh-20261212` |
| SHA-256 бандла | `59efc016efae0c6ec500e2a020b071b840f25cd7428a7d26cc15ecdb8a004a72` |
| SHA-256 исходного образа | `4282e07c8c7240c6d85ee05cc24ad1a5d8445c4d97afd58e46a9d05c78a71fef` |

## A. Закрепление и создание копии

Укажите `TASK_SHA` из ссылки в NEXT_STEP и `XGW_ORIGINAL_VM_IMAGE` с абсолютным путём к qcow2 из предыдущего отчёта. Выключите гостевые процессы, использующие этот образ, перед чтением его диска. Выполните блок в клоне на ThinkCentre обычным пользователем. `qemu-img convert` создаст отдельный диск для обновления. Перед запуском через существующий сценарий QEMU/KVM сверьте по его параметрам файл диска, который открыт на запись.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
original=${XGW_ORIGINAL_VM_IMAGE:?Укажите абсолютный путь к базовому qcow2}
[[ "$original" = /* && -f "$original" ]]
code=2afc2119a8eecf3d14c3b42494fb615c782ebeca
parent=07419a1771efc44bd4dcbd08cfd13fd8a2596cdb
ref=refs/heads/test/p0-noble-vm-refresh-20261212
card=docs/handoff/P0-A2-A10-VM-REFRESH-THINKCENTRE-2026-12-12.md
artifact=docs/handoff/artifacts/xgw-p0-noble-vm-refresh.bundle
repo=$(git rev-parse --show-toplevel)
refresh_dir=$(mktemp -d /var/tmp/xgw-noble-refresh.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$refresh_dir/code.bundle"
printf '%s  %s\n' 59efc016efae0c6ec500e2a020b071b840f25cd7428a7d26cc15ecdb8a004a72 \
    "$refresh_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$refresh_dir/code.bundle"
test "$(git bundle list-heads "$refresh_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$refresh_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" archive -o "$refresh_dir/source.tar" "$code"
printf 'PIN=PASS\n'

printf '%s  %s\n' 4282e07c8c7240c6d85ee05cc24ad1a5d8445c4d97afd58e46a9d05c78a71fef \
    "$original" >"$refresh_dir/original.sha256"
sha256sum --strict -c "$refresh_dir/original.sha256"
patched="$refresh_dir/noble-patched.qcow2"
qemu-img convert -f qcow2 -O qcow2 "$original" "$patched"
printf 'IMAGE_COPY=PASS\n'
~~~

При несовпадении реквизитов укажите `FAIL` в соответствующей фазе. При недоступном файле или инструменте укажите `BLOCKED` и конкретную причину. Используйте `source.tar` для переноса проверяемого дерева в гостя.

## B. Обновление гостевых пакетов

Запустите `noble-patched.qcow2` с временным исходящим подключением для APT. Для тестов будет отдельная загрузка без сетевого адаптера. Войдите в гостя обычным пользователем и распакуйте `source.tar` в приватный каталог `XGW_VM_WORK/source`. Держите `XGW_VM_WORK` на диске гостя, чтобы считать идентификатор первой загрузки после выключения. Значения идентификаторов остаются локально.

~~~bash
set -euo pipefail
umask 077
: "${XGW_VM_WORK:?Укажите абсолютный путь к рабочему каталогу в госте}"
[[ "$XGW_VM_WORK" = /* ]]
cd "$XGW_VM_WORK/source"
before_rc=0
bash docs/helpers/noble_vm_baseline.sh >"$XGW_VM_WORK/packages-before.log" || before_rc=$?
cat "$XGW_VM_WORK/packages-before.log"
test "$before_rc" -eq 1
grep -Fx 'RUNNING_KERNEL=6.8.0-147-generic' "$XGW_VM_WORK/packages-before.log"
grep -q '^KERNEL_CVE=BELOW ' "$XGW_VM_WORK/packages-before.log"
grep -q '^KERNEL_USN=BELOW ' "$XGW_VM_WORK/packages-before.log"
grep -q '^PYTHON_MINIMAL=MEETS ' "$XGW_VM_WORK/packages-before.log"
grep -q '^PYTHON_STDLIB=MEETS ' "$XGW_VM_WORK/packages-before.log"
grep -q '^SQLITE=BELOW .*version=3[.]45[.]1-1ubuntu2[.]8 ' "$XGW_VM_WORK/packages-before.log"
grep -Fx 'RUNTIME=PASS python=3.12.3 sqlite=3.45.1' "$XGW_VM_WORK/packages-before.log"
cat /proc/sys/kernel/random/boot_id >"$XGW_VM_WORK/boot-before"
printf 'BASELINE_MATCH=PASS\n'
~~~

Перед установкой сверьте происхождение кандидатов `linux-image-generic` и `libsqlite3-0` в `apt-cache policy`. Используйте подписанные архивы Ubuntu для Noble и его карманов security/updates. Проверьте, что симуляция выбирает Noble GA 6.8 generic и версии от `6.8.0-155.155` и `3.45.1-1ubuntu2.12`. Если отсутствуют инструменты из раздела D, подготовьте их тем же способом перед выключением VM. [Порог GA](https://ubuntu.com/security/notices/USN-9768-1) · [Порог SQLite](https://ubuntu.com/security/notices/USN-9259-2) · [Порог Python](https://ubuntu.com/security/notices/USN-9293-1)

~~~bash
set -euo pipefail
sudo -n apt-get -o APT::Update::Error-Mode=any update
apt-cache policy linux-image-generic libsqlite3-0
sudo -n apt-get --simulate --no-remove install linux-image-generic libsqlite3-0
~~~

После сверки установите пакеты и выключите гостя.

~~~bash
set -euo pipefail
sudo -n apt-get --no-remove install linux-image-generic libsqlite3-0
audit=$(sudo -n dpkg --audit)
if [[ -n "$audit" ]]; then
    printf '%s\n' "$audit"
    exit 1
fi
sudo -n apt-get check
printf 'APT=PASS\n'
sudo -n systemctl poweroff
~~~

Для `APT=PASS` нужны успешная установка и проверка зависимостей без незавершённых настроек пакетов. Зафиксируйте статусы до выключения.

## C. Чистый запуск и проверка пакетов

После завершения процесса VM вернитесь к переменным раздела A. Сверьте целостность qcow2 и запишите хеши исходного и нового образов. Создайте производный диск для тестов. Подключите его как диск гостя, отключите сетевой адаптер и выполните обычную загрузку с диска.

~~~bash
qemu-img check -f qcow2 "$patched"
sha256sum --strict -c "$refresh_dir/original.sha256"
sha256sum "$patched" >"$refresh_dir/patched.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$patched" "$refresh_dir/noble-acceptance.qcow2"
~~~

В загруженной VM выполните следующий блок с тем же `XGW_VM_WORK`. Помощник сверяет выпуск из `uname -r` с файлом ядра, его владельцем и версией из `/proc/version_signature`. Затем он проверяет все пять порогов и запускает SQLite `quick_check` на базе в памяти.

~~~bash
set -euo pipefail
umask 077
: "${XGW_VM_WORK:?Укажите тот же рабочий каталог в госте}"
[[ "$XGW_VM_WORK" = /* ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
test -s "$XGW_VM_WORK/boot-before"
test "$(cat "$XGW_VM_WORK/boot-before")" != "$(cat /proc/sys/kernel/random/boot_id)"
printf 'BOOT=PASS\n'
cd "$XGW_VM_WORK/source"
bash docs/helpers/noble_vm_baseline.sh | tee "$XGW_VM_WORK/packages-after.log"
~~~

Если `BOOT` или `PACKAGES` не проходит, установите причину и завершите отчёт с фактическим результатом. Запишите версию загруженного ядра и владельца файла. Наличие нового ядра только на диске требует исправить загрузку и повторить проверку.

## D. Повтор NFQUEUE и IPv6

В той же VM повторите три фазы **раздела B** карточки NFQUEUE от 8 декабря и пять именованных тестов раздела **«Сетевые регрессии»** карточки IPv6 от 7 декабря. Обе фазы используют код нового кандидата из `$XGW_VM_WORK/source`. Остальные части старых карточек относятся к прежним бандлам. Используйте локальные Xray 26.11.9, geodata и Python с pytest, уже принятые на стенде. Сверьте происхождение Xray и хеш geodata по карточке IPv6. [NFQUEUE](https://github.com/1521572-lang/xgw/blob/abb3839cdce4331bf2a969bae051d89692b380a3/docs/handoff/R06-R07-NFQUEUE-BYPASS-VM-THINKCENTRE-2026-12-08.md#b-изолированная-очередь-ядра) · [IPv6](https://github.com/1521572-lang/xgw/blob/abb3839cdce4331bf2a969bae051d89692b380a3/docs/handoff/R17-R18-STAND-CLEANUP-THINKCENTRE-2026-12-07.md#сетевые-регрессии)

Для трёх вызовов `native_phase` замените строку `git archive` из старого блока следующей командой. Задайте `work="$XGW_VM_WORK"` и текущий каталог `"$work/source"` перед обеими фазами. Сохраните локально логи и JUnit.

~~~bash
tar -cf - src/xgw |
    sudo -n tar --no-same-owner --no-same-permissions -xf - -C "$staging" || exit $?
~~~

Требуются три успешных режима `PENDING`, `BYPASS` и `STALL` с очисткой, а также 5 пройденных проверок IPv6 без пропусков и оставшихся пространств имён. Если недоступна часть окружения, выполните доступные фазы и объясните блокировку в одном отчёте. После остановки VM на хосте повторите `sha256sum --strict -c "$refresh_dir/original.sha256" "$refresh_dir/patched.sha256"`. Сохраните обновлённый qcow2 для следующих запусков по его хешу. Удалите временный производный диск после сохранения результатов.

## E. Один обезличенный отчёт

Опубликуйте `<UTC>_p0-a2-a10-vm-refresh.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Включите ID, SHA ТЗ, кандидата, родителя и бандла, SHA-256 двух образов, версии пакетов до и после, результаты `PIN`, `IMAGE_COPY`, `BASELINE_MATCH`, `APT`, `BOOT`, `PACKAGES`, `PENDING`, `BYPASS`, `STALL`, `IPV6_NETNS` и `CLEANUP`. Для очистки укажите оба результата по временным ресурсам и совпадение обоих хешей на хосте.

`PASS` требует выполнение всех фаз. При блокировке укажите недостающий ресурс, при отказе — первую ошибку и фактические версии. Укажите, готова ли обновлённая копия для общего прогона P1. Сами диски, ключи, настройки виртуальной машины и полные журналы остаются локально.
