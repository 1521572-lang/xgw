# ThinkCentre · P1 · Нативная проверка текущей пары конфигураций Xray

Последняя проекция не нашла причин перезапуска при последующей ротации после моделируемого согласования. Экспортируйте текущую пару конфигураций, сверьте её с рабочим файлом и проверьте обе конфигурации нативной командой Xray в VM без сети. Содержимое пары и её контрольная сумма остаются локально. Рабочий шлюз только читается. `APPLY=SKIPPED`.

[Отчёт проекции Xray](https://github.com/1521572-lang/xgw/blob/ec07773056b018620e36d49f6fd186959a5d8b24/docs/reports/2026-12-18T0037Z_p1-rotation-current-projection.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-current-pair-validation-2026-12-18-04f66acf` |
| Кандидат | `04f66acf2e980d9147de437a44f950f863a1fa2b` |
| Родитель и предок бандла | `ef7c8706e45fe9754238d22408ffbe1732c9d4d8` |
| Ветка бандла | `refs/heads/codex/xray-current-pair-validation-20261218` |
| SHA-256 бандла | `8fc4698edbfcb7a1b7a1645b5d32c70931bdba51cc89013880a3d5c8f69938f9` |
| Предыдущий отчёт очереди | `ec07773056b018620e36d49f6fd186959a5d8b24` |
| SHA-256 candidate.tar | `de518a24f18f26411f8cebdd5c0f1633b99851df0a155c13190915b0184cace9` |
| SHA-256 списка изменённых путей | `307a531f851a63aa7cc38c05d7a5130cd294ee2e443e8e5afb84a04651feda5d` |
| Xray для VM | `26.11.9`, amd64 |
| SHA-256 Xray | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| SHA-256 geoip.dat | `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4` |
| SHA-256 geosite.dat | `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

Из клона с доступом к GitHub укажите полный TASK_SHA коммита публикации карточки и абсолютный XGW_ACCEPTED_VM_IMAGE. Передайте candidate.tar и candidate.tar.sha256 в VM. Загрузите одноразовый qcow2 без сетевого адаптера.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=04f66acf2e980d9147de437a44f950f863a1fa2b
parent=ef7c8706e45fe9754238d22408ffbe1732c9d4d8
ref=refs/heads/codex/xray-current-pair-validation-20261218
card=docs/handoff/P1-XRAY-CURRENT-PAIR-VALIDATION-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p1-xray-current-pair-validation.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-xray-current-pair-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
git -C "$repo" cat-file -e "$parent^{commit}" || git -C "$repo" fetch --no-tags origin "$parent"
git -C "$repo" merge-base --is-ancestor 'ec07773056b018620e36d49f6fd186959a5d8b24' "$task"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 8fc4698edbfcb7a1b7a1645b5d32c70931bdba51cc89013880a3d5c8f69938f9 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/xray_restart_sections.py tests/test_xray_restart_sections.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' de518a24f18f26411f8cebdd5c0f1633b99851df0a155c13190915b0184cace9 candidate.tar >"$pin_dir/candidate.tar.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- candidate.tar.sha256)
git -C "$repo" show "$code:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-current-pair.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Контракты в Noble VM

На временной копии Noble без сетевого адаптера задайте `TEST_PY` на абсолютный путь к Python 3 с pytest и `XGW_INPUT_DIR` на диск с исходниками. Ожидается TARGET 5/5, PROJECTION 76/76 с одним исключённым прежним нативным тестом. Фаза D проверяет актуальные файлы на настоящем ядре.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- candidate.tar.sha256)
guest_work=$(mktemp -d /var/tmp/xgw-xray-current-pair.XXXXXXXX)
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$guest_work"
cd "$guest_work"
export PYTHONPATH=.:src:tests
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
run_tests() {
    local phase=$1 rc=0
    shift
    timeout -k 5s 12m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$guest_work/$phase.xml" "$@" \
        2>&1 | tee "$guest_work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
}
run_tests TARGET tests/test_xray_restart_sections.py -k validate_rehearsal
run_tests PROJECTION tests/test_xray_restart_sections.py -k 'not test_xray_check_accepts'
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- candidate.tar.sha256)
~~~

## C. Приватная пара с ThinkCentre

На рабочем ThinkCentre из проверенного `candidate.tar` подготовьте пару и проверьте её повторным расчётом. Нужен прежний допуск к чтению закрытой конфигурации. Единственные записываемые файлы на хосте находятся в приватных временных каталогах. При смене запуска или входов повторите экспорт в новый каталог.

~~~bash
set -euo pipefail
umask 077
(cd "$pin_dir" && sha256sum --strict -c -- candidate.tar.sha256)
host_work=$(mktemp -d /var/tmp/xgw-xray-current-pair-source.XXXXXXXX)
tar -xf "$pin_dir/candidate.tar" -C "$host_work"
unit_stamp() {
    LC_ALL=C systemctl show xgw.service xgw-xray.service -p InvocationID -p MainPID
}
before=$(unit_stamp)
[[ -n "$before" ]]
private=$(sudo -n mktemp -d /var/tmp/xgw-xray-current-pair-private.XXXXXXXX)
host_env=(/usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8
          "PYTHONPATH=$host_work:$host_work/src" /usr/bin/python3 -B -P)
sudo -n "${host_env[@]}" -m docs.helpers.xray_restart_sections \
    --export-rehearsal "$private/pair" >"$host_work/EXPORT.json"
sudo -n "${host_env[@]}" -m docs.helpers.xray_restart_sections \
    --verify-rehearsal "$private/pair" >"$host_work/VERIFY.json"
sudo -n cmp -s -- /etc/xgw/xray/config.json "$private/pair/baseline.json"
# Сохраните локально независимо от диска с парой. Значение в отчёт не включается.
sudo -n sha256sum -- "$private/pair/configs.sha256" | cut -d' ' -f1 >"$host_work/pair.sha256"
test "$(unit_stamp)" = "$before"
printf 'HOST_EXPORT=PASS VERIFY_FRESH=PASS BASELINE_BYTES=MATCH\n'
~~~

Передайте три файла пары измерительному гостю на отдельном диске только для чтения. В госте перенесите их в каталог с правами `0700` под обычного пользователя, файлы должны иметь права `0600`. Используйте отдельно сохранённую при экспорте сумму `configs.sha256`. Пара, сумма и сырые конфигурации на GitHub не публикуются.

## D. Нативная проверка пары и файловый возврат

В той же VM задайте `XGW_PAIR` на закрытый локальный каталог гостя, `XGW_PAIR_SHA256` на отдельно записанную при экспорте сумму, `XGW_XRAY_BIN` и `XRAY_LOCATION_ASSET` на пути к проверенному Xray и его ресурсам. Используйте предоставленный запуск без сетевого адаптера. Команды выполняются обычным пользователем из `$guest_work`.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_PAIR:?}" = /* && "${XGW_XRAY_BIN:?}" = /* ]]
[[ "${XRAY_LOCATION_ASSET:?}" = /* && "${XGW_PAIR_SHA256:?}" =~ ^[0-9a-f]{64}$ ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
printf '%s  %s\n' \
    e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d "$XGW_XRAY_BIN" \
    283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4 "$XRAY_LOCATION_ASSET/geoip.dat" \
    daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7 "$XRAY_LOCATION_ASSET/geosite.dat" |
    sha256sum --strict --status -c -
printf '%s  %s\n' "$XGW_PAIR_SHA256" "$XGW_PAIR/configs.sha256" | sha256sum --strict --status -c -
(cd "$XGW_PAIR" && sha256sum --strict --status -c -- configs.sha256)
cd "$guest_work"
PYTHONPATH=.:src:tests timeout -k 5s 140s "$TEST_PY" -B -P \
    -m docs.helpers.xray_restart_sections --validate-rehearsal "$XGW_PAIR" \
    --pair-sha256 "$XGW_PAIR_SHA256" --xray-bin "$XGW_XRAY_BIN" \
    --xray-assets "$XRAY_LOCATION_ASSET" | tee "$guest_work/PAIR_VALIDATION.json"
lab=$(mktemp -d /var/tmp/xgw-xray-current-pair-rehearsal.XXXXXXXX)
install -m 0600 -- "$XGW_PAIR/baseline.json" "$lab/config.json"
install -m 0600 -- "$XGW_PAIR/candidate.json" "$lab/config.next"
mv -T -- "$lab/config.next" "$lab/config.json"
cmp -s -- "$lab/config.json" "$XGW_PAIR/candidate.json"
install -m 0600 -- "$XGW_PAIR/baseline.json" "$lab/config.next"
mv -T -- "$lab/config.next" "$lab/config.json"
cmp -s -- "$lab/config.json" "$XGW_PAIR/baseline.json"
printf '%s  %s\n' "$XGW_PAIR_SHA256" "$XGW_PAIR/configs.sha256" | sha256sum --strict --status -c -
(cd "$XGW_PAIR" && sha256sum --strict --status -c -- configs.sha256)
printf 'FILE_ROLLBACK=PASS\n'
~~~

Ожидаются `state=verified`, `configs.baseline=accepted`, `configs.candidate=accepted` и `FILE_ROLLBACK=PASS`. При отказе опишите статус каждой конфигурации и этап, на котором он зафиксирован. Вывод Xray с параметрами конфигурации в отчёт не попадает.

## E. Завершение гостя и отчёт

Выключите VM одним `sudo -n systemctl poweroff` и сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-xray-current-pair.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -I -B "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-xray-current-pair-validation.md` с SHA отчёта, ТЗ, кандидата, родителя и бандла. Укажите `PIN`, `IMAGE`, `TARGET`, `PROJECTION`, `HOST_EXPORT`, `VERIFY_FRESH`, два результата `PAIR_VALIDATION`, `FILE_ROLLBACK`, `SHUTDOWN` и `APPLY=SKIPPED`. Укажите версии и хеши публичного ядра и ресурсов. Для первой незавершённой фазы запишите причину. Сведения о приватной паре ограничьте результатами проверок.
