# ThinkCentre · P1 · Сверка рабочего юнита при подготовке отката GUI

Flash, подготовьте приватную копию для отката GUI с двумя закреплёнными источниками. Код установленной базы сверяется с `1914cda3`, а действующий внешний юнит `xgw.service` — с файлом из `ca7bc7a9`. Предыдущий отчёт зафиксировал совпадающее начало SHA-256. Сверьте полный хеш юнита независимо от рабочей копии. [Отчёт по копии и возврату](https://github.com/1521572-lang/xgw/blob/9b7c838059e50a899245013273674cc981343eb7/docs/reports/2026-12-14T0414Z_p1-gui-baseline-backup.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-backup-unit-reference-2026-12-14-858b73f9` |
| Кандидат помощника копии | `858b73f93f5267e1c464d93617794809a08e4a84` |
| Родитель и предок бандла | `c5117a875f9078aaa4d24dd23d88f371d1a6de18` |
| Принятый кандидат копии в VM | `ce7804b518698155eee2106836619432e5c2a414` |
| Базовая ревизия кода | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Источник рабочего `xgw.service` | `ca7bc7a9a5953c78b915b66702b4dbd0d111ca13` |
| SHA-256 эталонного `xgw.service` | `bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719` |
| Исходник готового Linux-архива | `d5026fb925b52c9f11c6c9590cfd45a9f559ad9e` |
| Ветка бандла | `refs/heads/test/p1-gui-backup-unit-reference-20261214` |
| SHA-256 бандла | `a05bc9155876dc33800a057423815c5103fcaae68b0273503c5559451c1fb75d` |
| SHA-256 Linux-архива | `0c87376020263c2374d5a9e2a5b9ddab073ea5bf48730cc98e046efddb1f8b63` |
| SHA-256 ранее принятого `window.tar` | `883d96cd3b4e40009c73d018949ba9551a9f1bc7e17a0c88c629f9d8ec17eefb` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление на ThinkCentre

Из клона с доступом к GitHub укажите `TASK_SHA` коммита публикации карточки и `XGW_ACCEPTED_VM_IMAGE` с абсолютным путём к принятому qcow2. После закрепления перенесите в гостя три исходных архива, `window.tar`, `sources.sha256`, файл `baseline-xgw.service` и принятый Linux-архив. Запустите производный диск без сетевого адаптера, например с `-nic none`.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=858b73f93f5267e1c464d93617794809a08e4a84
parent=c5117a875f9078aaa4d24dd23d88f371d1a6de18
previous=ce7804b518698155eee2106836619432e5c2a414
ref=refs/heads/test/p1-gui-backup-unit-reference-20261214
card=docs/handoff/P1-GUI-BACKUP-UNIT-REFERENCE-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-gui-backup-unit-reference.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-unit-backup-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' a05bc9155876dc33800a057423815c5103fcaae68b0273503c5559451c1fb75d \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$previous" "$parent"
git -C "$repo" diff --quiet "$previous" "$parent" -- src android vpn_ui tests packaging pyproject.toml .github docs/helpers
expected=$(printf '%s\n' docs/helpers/proton_code_backup.py tests/test_proton_code_backup.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" diff --quiet "$previous" "$code" -- src vpn_ui packaging config.example.toml pyproject.toml
git -C "$repo" archive --format=tar --output="$pin_dir/window.tar" "3f9256d03c17c9eda2a4a1f1b985f64602a15c8c" \
    src docs/helpers/proton_code_live.py docs/helpers/proton_code_rehearsal.py \
    docs/helpers/install_code_live.py docs/helpers/install_code_readiness.py \
    docs/helpers/install_code_runtime.py
printf '%s  %s\n' 883d96cd3b4e40009c73d018949ba9551a9f1bc7e17a0c88c629f9d8ec17eefb "$pin_dir/window.tar" | sha256sum --strict -c -
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" archive -o "$pin_dir/installed-base.tar" "1914cda32d140b71616a1557dafd83abffc46d3e"
git -C "$repo" show "ca7bc7a9a5953c78b915b66702b4dbd0d111ca13:packaging/xgw.service" >"$pin_dir/baseline-xgw.service"
printf '%s  %s\n' bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719 "$pin_dir/baseline-xgw.service" | sha256sum --strict -c -
(cd "$pin_dir" && sha256sum candidate.tar parent.tar installed-base.tar window.tar \
    baseline-xgw.service >sources.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-unit-backup-test.qcow2"
printf 'IMAGE=PASS\n'
~~~

В госте задайте `XGW_INPUT_DIR` с абсолютным путём к переданным файлам и `TEST_PY` из принятой среды Python 3.12 с pytest и PyQt6/QtSvg. Локальный HTTP работает через loopback. Каждая группа запускается в своём процессе и временном окружении.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?Укажите абсолютный путь к Python}" = /* && -x "$TEST_PY" ]]
[[ "${XGW_INPUT_DIR:?Укажите абсолютный путь к архивам}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-unit-backup.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate parent installed-base; do
    mkdir "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"
~~~

## B. Отдельные тесты и копия смешанной базы в госте

Выполните BACKUP и проверку работающего помощника окна отдельными процессами pytest, используя `run_suite` из предыдущего ТЗ `afd0a111`. Для BACKUP возьмите `tests/test_proton_code_backup.py`, для WINDOW — `tests/test_proton_code_live.py`. Ожидаются 6 и 8 случаев соответственно. INSTALL 141/141 уже принят и код установщика совпадает.

Разверните `installed-base.tar` в отдельный префикс через `stage`, как в предыдущем ТЗ. Во внешнем каталоге этого **тестового** префикса установите файл `baseline-xgw.service` из этапа A. Внутренний файл пакета `opt/xgw/packaging/xgw.service` должен остаться файлом `1914cda3`. Без параметра `--unit-revision` помощник отклонит смешанную базу. С указанным SHA архив должен содержать исторический внешний юнит и полный код `1914cda3`.

~~~bash
mkdir -m 700 -- "$work/backup"
install -D -m 0644 -- "$XGW_INPUT_DIR/baseline-xgw.service" \
    "$work/installed-prefix/etc/systemd/system/xgw.service"
(
    cd "$work/candidate"
    rejected=0
    "$TEST_PY" -B -m docs.helpers.proton_code_backup \
        --baseline "$work/installed-base" --root "$work/installed-prefix" --output "$work/backup" \
        >"$work/no-unit-reference.log" 2>&1 || rejected=$?
    test "$rejected" -eq 2
    grep -Fxq 'BACKUP=FAIL BASELINE_UNIT_MISMATCH' "$work/no-unit-reference.log"
    test -z "$(ls -A -- "$work/backup")"
    "$TEST_PY" -B -m docs.helpers.proton_code_backup \
        --baseline "$work/installed-base" --root "$work/installed-prefix" --output "$work/backup" \
        --unit-revision ca7bc7a9a5953c78b915b66702b4dbd0d111ca13
) | tee "$work/capture.log"
capture_dir=$(sed -n 's/^BACKUP=PASS DIR=//p' "$work/capture.log")
test -n "$capture_dir"
(cd "$capture_dir" && sha256sum --strict -c current-payload.tar.sha256)
tar -xOf "$capture_dir/current-payload.tar" etc/systemd/system/xgw.service | \
    cmp - "$XGW_INPUT_DIR/baseline-xgw.service"
~~~

Возьмите распаковку принятого Linux-архива с закреплённой суммой и повторите `proton_code_rehearsal --backup "$capture_dir/current-payload.tar"` с ней в качестве `--source`. Требуются 635 файлов при временной установке, точный возврат 631 файла и совпадение исторического внешнего юнита, тестовых настроек и SQLite. Сценарий изменения юнита во время захвата проверяется в BACKUP. При расхождении архива со снимком ожидается `CAPTURED_PAYLOAD_MISMATCH` и отсутствие сохранённой копии.

## C. Чтение рабочей базы на ThinkCentre

Из новой распаковки закреплённого кандидата создайте приватный каталог для копии. Сверьте `/etc/systemd/system/xgw.service` с полной эталонной суммой из A. Если она совпала, вызовите `proton_code_backup` с `--baseline` на закреплённую распаковку `1914cda3`, `--root /` и `--unit-revision ca7bc7a9a5953c78b915b66702b4dbd0d111ca13`. Проверьте сумму архива и `tar --compare --numeric-owner --directory=/` в режиме чтения. Запишите контрольную сумму копии отдельно, локально. При расхождении байтов или отказе доступа укажите HOST=BLOCKED и первую причину. Обновление рабочей установки, юнита или настроек относится к другим этапам.

## D. Отчёт

После остановки VM сверьте хеш принятого образа. Опубликуйте `docs/reports/<UTC>_p1-gui-backup-unit-reference.md` в `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и обе базовые ревизии, SHA-256 бандла, Linux-архива, `window.tar` и qcow2. Запишите PIN, IMAGE, PACKAGES, BACKUP, WINDOW, DEFAULT_REFUSAL, HISTORICAL_CAPTURE, EXACT_ROLLBACK и HOST с указанием, совпала ли полная эталонная сумма действующего юнита. Приватный путь, контрольную сумму новой рабочей копии и сам архив оставьте локально. Рабочее окно укажите отдельным статусом.
