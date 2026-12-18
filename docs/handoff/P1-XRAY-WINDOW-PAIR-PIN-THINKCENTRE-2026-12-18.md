# ThinkCentre · P1 · Сверка принятой пары Xray перед рабочим окном

Обе конфигурации Xray из отчёта 00:57 UTC приняты ядром в изолированной VM. Проверьте, что независимая сумма манифеста связывает именно эту пару с проверками свежести и результата окна. На изолированном стенде воспроизведите замену пары и её манифеста между проверкой трафика и применением. Убедитесь, что исходный процесс, файл и рабочие метрики стенда сохранились. На рабочем шлюзе только чтения. `APPLY=SKIPPED`.

[Приёмка текущей пары](https://github.com/1521572-lang/xgw/blob/a5257a3dc139b783a1966444ab16584bf64063d8/docs/reports/2026-12-18T0057Z_p1-xray-current-pair-validation.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-window-pair-pin-2026-12-18-89cece96` |
| Кандидат | `89cece96765b7b4f792133a36b4c420b18cfb932` |
| Родитель и предок бандла | `cbb49178f93f041ce4ec0c63d72e017fd6902e45` |
| Ветка бандла | `refs/heads/codex/xray-window-pair-pin-20261218` |
| SHA-256 бандла | `c9ee47041809e550c2b2b086714c08ae5f8cea5aa291bbebd592cae29f1598c3` |
| Предыдущий отчёт очереди | `a5257a3dc139b783a1966444ab16584bf64063d8` |
| SHA-256 candidate.tar | `f79e8a5c8610f797d6d888f367e0d40b5ca8b604c43f955b380c318fe3537db0` |
| SHA-256 списка изменённых путей | `ffeef16a0d58c55a3d9627df2f48d6e626238dd6a6a41c1796e12bcdb1e64fbc` |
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
code=89cece96765b7b4f792133a36b4c420b18cfb932
parent=cbb49178f93f041ce4ec0c63d72e017fd6902e45
ref=refs/heads/codex/xray-window-pair-pin-20261218
card=docs/handoff/P1-XRAY-WINDOW-PAIR-PIN-THINKCENTRE-2026-12-18.md
artifact=docs/handoff/artifacts/xgw-p1-xray-window-pair-pin.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-xray-window-pair-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task"
git -C "$repo" cat-file -e "$parent^{commit}" || git -C "$repo" fetch --no-tags origin "$parent"
git -C "$repo" merge-base --is-ancestor 'a5257a3dc139b783a1966444ab16584bf64063d8' "$task"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' c9ee47041809e550c2b2b086714c08ae5f8cea5aa291bbebd592cae29f1598c3 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/xray_restart_sections.py tests/test_xray_restart_sections.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -c tar.umask=0002 -C "$repo" archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' f79e8a5c8610f797d6d888f367e0d40b5ca8b604c43f955b380c318fe3537db0 candidate.tar >"$pin_dir/candidate.tar.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- candidate.tar.sha256)
git -C "$repo" show "$code:docs/helpers/noble_vm_shutdown.py" >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-window-pair-pin.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Контракты и нативный сценарий в Noble VM

На временной копии Noble без сетевого адаптера задайте `TEST_PY` на абсолютный путь к Python 3 с pytest и `XGW_INPUT_DIR` на диск исходников. `XGW_XRAY_BIN` и `XRAY_LOCATION_ASSET` указывают на публичное ядро и ресурсы, проверенные в отчёте 00:57 UTC. Приватная пара рабочего шлюза для этой фазы не нужна. Контракты используют синтетические данные и локальный тестовый сервер.

Ожидаются TARGET 7/7, PROJECTION 78/78 с одним исключённым прежним нативным тестом и RUNTIME 6/6 без пропусков. В сценарии `pair_changed` контрольная сумма должна отклонить замену до записи рабочих файлов стенда. В штатном сценарии метрики переходят с TCP на Unix и возвращаются на TCP после отката.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* ]]
[[ "${XGW_XRAY_BIN:?}" = /* && -x "$XGW_XRAY_BIN" && "${XRAY_LOCATION_ASSET:?}" = /* ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- candidate.tar.sha256)
printf '%s  %s\n' \
    e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d "$XGW_XRAY_BIN" \
    283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4 "$XRAY_LOCATION_ASSET/geoip.dat" \
    daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7 "$XRAY_LOCATION_ASSET/geosite.dat" |
    sha256sum --strict --status -c -
guest_work=$(mktemp -d /var/tmp/xgw-xray-window-pair-pin.XXXXXXXX)
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$guest_work"
cd "$guest_work"
export PYTHONPATH=.:src:tests
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
export XGW_XRAY_BIN XRAY_LOCATION_ASSET
run_tests() {
    local phase=$1 rc=0
    shift
    timeout -k 5s 12m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$guest_work/$phase.xml" "$@" \
        2>&1 | tee "$guest_work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
}
run_tests TARGET tests/test_xray_restart_sections.py \
    -k 'validate_rehearsal or window_verification_binds_to_pair'
run_tests PROJECTION tests/test_xray_restart_sections.py -k 'not test_xray_check_accepts'
run_tests RUNTIME tests/test_api_integration.py::test_xray_metrics_migration_restart_and_rollback
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- candidate.tar.sha256)
~~~

## C. Чтение сохранённой пары на ThinkCentre

Задайте `XGW_ACCEPTED_PAIR` на приватный каталог пары, принятой по ТЗ `6b90afb1`, и `XGW_ACCEPTED_PIN_FILE` на отдельно записанную при её экспорте сумму. Пару и запись берите из сохранённых локальных результатов предыдущего запуска. При недоступной копии отметьте `HOST_VERIFY=BLOCKED`. При устаревшей паре сохраните код причины и верните её на отдельную повторную приёмку. Проверки в VM выполняются при любом исходе этой фазы.

~~~bash
set -euo pipefail
umask 077
pair=${XGW_ACCEPTED_PAIR:?Укажите сохранённую пару}
pin_file=${XGW_ACCEPTED_PIN_FILE:?Укажите отдельную запись суммы}
[[ "$pair" = /* && "$pin_file" = /* ]]
pin=$(sudo -n cat -- "$pin_file")
[[ "$pin" =~ ^[0-9a-f]{64}$ ]]
(cd "$pin_dir" && sha256sum --strict -c -- candidate.tar.sha256)
host_work=$(mktemp -d /var/tmp/xgw-xray-window-pin-source.XXXXXXXX)
tar -xf "$pin_dir/candidate.tar" -C "$host_work"
unit_stamp() {
    LC_ALL=C systemctl show xgw.service xgw-xray.service -p InvocationID -p MainPID
}
before=$(unit_stamp)
[[ -n "$before" ]]
host_env=(/usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8
          "PYTHONPATH=$host_work:$host_work/src" /usr/bin/python3 -B -P)
rc=0
sudo -n "${host_env[@]}" -m docs.helpers.xray_restart_sections \
    --verify-rehearsal "$pair" --pair-sha256 "$pin" \
    >"$host_work/VERIFY.json" 2>"$host_work/VERIFY.err" || rc=$?
test "$(unit_stamp)" = "$before"
printf 'HOST_VERIFY RC=%s APPLY=SKIPPED\n' "$rc"
~~~

В отчёте укажите `state` и результат проверки свежести. Идентификаторы служб, пути пары, исходные конфигурации и сумма остаются локально. Рабочее окно требует отдельного согласования владельцем.

## D. Завершение гостя и отчёт

Выключите VM одним `sudo -n systemctl poweroff` и сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-xray-window-pair-pin.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -I -B "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте `docs/reports/<UTC>_p1-xray-window-pair-pin.md` с SHA отчёта, ТЗ, кандидата, родителя и бандла. Укажите `PIN`, `IMAGE`, `TARGET`, `PROJECTION`, `RUNTIME`, `HOST_VERIFY`, `SHUTDOWN` и `APPLY=SKIPPED`. Для `RUNTIME` запишите результат `pair_changed`, сохранность процесса и исходного конфига, а для штатного сценария — работу метрик после применения и отката. Для первой незавершённой фазы запишите причину.
