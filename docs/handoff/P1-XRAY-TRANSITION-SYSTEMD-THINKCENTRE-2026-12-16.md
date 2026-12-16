# ThinkCentre · P1 · Восстановление конфигов Xray в systemd

В принятой проверке журнала Xray аварийные сценарии выполнялись с подменённой службой, а
фаза SCOPE сверяла содержимое двух файлов юнитов. В этом задании Flash проверяет четыре
состояния журнала под ограничениями systemd из принятого юнита восстановления. В одноразовой
Ubuntu 24.04 VM временная служба получает его свойства, а список каталогов для записи
переносится в изолированные префиксы. Реальные ELF выполняют `xray run -test`. У обеих сборок
версия 26.11.9, поэтому тест присваивает новой сборке условную версию только в проверке
идентичности комплекта. Доступ к сети и запуск службы Xray заменены локальными операциями.
[Принятый отчёт по журналу](https://github.com/1521572-lang/xgw/blob/8cbd613e570c73a6bf1bb651960d6e5f103ea3bf/docs/reports/2026-12-16T1905Z_p1-xray-transition-journal.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-transition-systemd-2026-12-16-3bb35bab` |
| Предыдущий отчёт очереди | `8cbd613e570c73a6bf1bb651960d6e5f103ea3bf` |
| Кандидат | `3bb35bab7d5a7a56550ba368b5268af409edc552` |
| Родитель и предок бандла | `253d5a4b8b295b543863e7f76699260b3fb81782` |
| Ветка бандла | `refs/heads/codex/xray-transition-systemd-20261216` |
| SHA-256 бандла | `acdf33490cf9dab6c259fb1f3a4324077ba155402bf6ee2282c797ee6578a6e9` |
| SHA-256 candidate.tar | `9447a2c45c5c2a7f38468d537fa88bf34a3c2c99e0dfb4c4030c8693c9a07988` |
| SHA-256 stable-xray ELF | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| SHA-256 flat-xray ELF | `7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки и абсолютный
`XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar` и `sources.sha256` на отдельном диске только
для чтения вместе с `stable-xray` и `flat-xray` из принятого прогона. Запустите VM с созданной
копией без сетевого адаптера и ведите последовательный журнал с загрузки.
[Подготовка обоих ELF](https://github.com/1521572-lang/xgw/blob/4c7c1e3d458c09699d585027eaffeb6cc2acfca3/docs/handoff/P1-XRAY-FLAT-SETTINGS-GENERATION-THINKCENTRE-2026-12-16.md#b-подготовка-настоящих-ядер).

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=3bb35bab7d5a7a56550ba368b5268af409edc552
parent=253d5a4b8b295b543863e7f76699260b3fb81782
report=8cbd613e570c73a6bf1bb651960d6e5f103ea3bf
ref=refs/heads/codex/xray-transition-systemd-20261216
card=docs/handoff/P1-XRAY-TRANSITION-SYSTEMD-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p1-xray-transition-systemd.bundle
pin_dir=$(mktemp -d /tmp/xgw-transition-systemd-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' acdf33490cf9dab6c259fb1f3a4324077ba155402bf6ee2282c797ee6578a6e9 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/core_boot_native_vm.py tests/test_cores.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py \
    >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 9447a2c45c5c2a7f38468d537fa88bf34a3c2c99e0dfb4c4030c8693c9a07988 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-transition-systemd.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Приёмка в Ubuntu 24.04 VM

Задайте `TEST_PY` на абсолютный путь к Python 3.12 с pytest, `XGW_INPUT_DIR` на диск
с исходниками и бинарниками. Временная служба запускает этот Python с ограниченными
возможностями root, поэтому путь к интерпретатору и окружению pytest должен быть доступен
ей для чтения и обхода каталогов. Выполните команды в Bash в госте от обычной учётной записи.
Используйте sudo только для временной службы в VM и выключения гостя. При отказе одной фазы
сохраните вывод и выполните независимые проверки.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /var/tmp/xgw-transition-systemd.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/candidate" "$work/home" "$work/runtime" "$work/tmp"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" 2>&1 | tee "$work/PACKAGES.log"
cd "$work/candidate"

scope_rc=0
for unit in packaging/xgw-core.service packaging/xgw-core-recover@.service; do
    grep -Fxq 'ProtectSystem=strict' "$unit" &&
        grep -Fxq 'ReadWritePaths=/opt/xgw /var/lib/xgw -/run/xgw -/etc/xgw/xray' "$unit" ||
        scope_rc=1
done
printf 'SCOPE RC=%s\n' "$scope_rc"

cat >"$work/cores.sha256" <<'SUMS'
e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d  stable-xray
7c79a63ce1cb7fd8b6618d8629448fcd02d334eb960e092c30dc2fb6d120ae8f  flat-xray
SUMS
if (cd "$XGW_INPUT_DIR" && sha256sum --strict -c "$work/cores.sha256"); then
    install -m 0700 -- "$XGW_INPUT_DIR/stable-xray" "$work/stable-xray"
    install -m 0700 -- "$XGW_INPUT_DIR/flat-xray" "$work/flat-xray"
    systemd_rc=0
    sudo -n -- "$TEST_PY" -I -B "$work/candidate/docs/helpers/core_boot_native_vm.py" \
        --python "$TEST_PY" --xray "$work/stable-xray" --xray-flat "$work/flat-xray" \
        --junit "$work/SYSTEMD.xml" 2>&1 | tee "$work/SYSTEMD.log" || systemd_rc=$?
    printf 'SYSTEMD RC=%s\n' "$systemd_rc"
else
    printf 'SYSTEMD=BLOCKED reason=binary_missing_or_digest_mismatch\n'
fi

regression_rc=0
timeout --kill-after=10s 45m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
    XDG_RUNTIME_DIR="$work/runtime" TMPDIR="$work/tmp" XGW_ROOT="$work/root-regression" \
    PYTHONPATH=.:src:tests QT_QPA_PLATFORM=offscreen PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --junitxml="$work/REGRESSION.xml" tests/test_cores.py tests/test_applier.py \
    tests/test_ops.py tests/test_xray_transition.py \
    -k 'not real_xray_preflight and not test_boot_recovers_xray_transition_with_restricted_systemd_unit' \
    2>&1 | tee "$work/REGRESSION.log" || regression_rc=$?
printf 'REGRESSION RC=%s\n' "$regression_rc"
~~~

В `SYSTEMD` ожидаются четыре пройденных сценария без пропусков, `CLEANUP=PASS` и
`CORE_NATIVE=PASS xray_transition=4`. Во всех четырёх случаях сверяются ограничения
`CAP_NET_ADMIN`, `NoNewPrivileges`, `UMask`, изоляция сети и отказ записи рядом с разрешённым
каталогом. В проверке учтены режимы конфигов Xray `0640` в каталоге setgid и резервной копии
`0600`, а также режим журнала `0600`. Штатная приёмка по-прежнему требует кода 0 в REGRESSION.

| Сценарий | Критерий |
| --- | --- |
| `partial-config` | После прерывания изменён один конфиг. Recovery восстанавливает его с исходными правами, возвращает исходные байты всех файлов и удаляет журнал. |
| `after-exchange` | Recovery возвращает старый каталог по inode, побайтно восстанавливает все три конфига и удаляет журнал. |
| `conflict` | Конфликтующий файл, остальные файлы и журнал сохранены. Видны оба комплекта. Recovery завершает команду с кодом 1 до запуска ядра. |
| `verified` | Новый ELF остаётся активным, исходный комплект попадает в `.prev`, общая форма сохранена, журнал удалён. |

Во всех сценариях перезапуск при `cores recover xray --before-start` считается ошибкой.
Команда проверяет файлы через ELF, но не запускает daemon Xray и не меняет службы шлюза.

## C. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-transition-systemd.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-xray-transition-systemd.md`
с SHA ТЗ, кандидата, родителя и предыдущего отчёта, хешами бандла, tar, образа и обоих ELF.
Приведите результаты `PIN`, `IMAGE`, `PACKAGES`, `SCOPE`, `SYSTEMD`, `REGRESSION`,
`SHUTDOWN`, четыре исхода восстановления, очистку временного юнита и первую ошибку при её
наличии. Для рабочего шлюза укажите `APPLY=SKIPPED`. Сохраните локально логи и JUnit.
