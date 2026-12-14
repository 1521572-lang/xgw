# ThinkCentre · P1 · Проверка HTTPS и команды рабочего окна Xray

Flash, выполните разделы A–C. Раздел D выполняется отдельным запуском после принятия этих результатов и явного согласования владельцем окна с доступом к местной консоли. В предыдущем проходе 172 проверки и пять сценариев с настоящим процессом Xray подтвердили перенос метрик, проверку трафика и побайтный откат. [Отчёт по применению и откату](https://github.com/1521572-lang/xgw/blob/e64956d406fd241ff27b0f1fc7a6b20de94f2267/docs/reports/2026-12-14T1438Z_p1-xray-reconcile-window-transaction.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-reconcile-live-window-2026-12-14-ded950f2` |
| Кандидат | `ded950f262a01c0f295d27b0c46b93959cd15977` |
| Родитель и предок бандла | `62ddc0abf8fd9e8d4d2384865e05eb410775572f` |
| Ветка бандла | `refs/heads/test/p1-xray-reconcile-live-window-20261214` |
| SHA-256 бандла | `90283412275e09062d97ee5ebb7bf17f9b45d1c7260b933b5f10964f6e4fa454` |
| Предыдущий отчёт | `e64956d406fd241ff27b0f1fc7a6b20de94f2267` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный TASK_SHA коммита публикации карточки и абсолютный XGW_ACCEPTED_VM_IMAGE. Передайте кандидат, манифест и уже проверенные файлы Xray локальным диском в одноразовую Noble VM без сетевого адаптера (`-nic none`). Этот же архив используется для пробы на ThinkCentre.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=ded950f262a01c0f295d27b0c46b93959cd15977
parent=62ddc0abf8fd9e8d4d2384865e05eb410775572f
report=e64956d406fd241ff27b0f1fc7a6b20de94f2267
ref=refs/heads/test/p1-xray-reconcile-live-window-20261214
card=docs/handoff/P1-XRAY-RECONCILE-LIVE-WINDOW-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-xray-reconcile-live-window.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-xray-live-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent" "$report"
git -C "$repo" merge-base --is-ancestor "$report" "$task"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 90283412275e09062d97ee5ebb7bf17f9b45d1c7260b933b5f10964f6e4fa454 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/xray_restart_sections.py \
    tests/test_api_integration.py tests/test_xray_restart_sections.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
(cd "$pin_dir" && sha256sum candidate.tar >candidate.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-xray-live-preflight.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Модель и реальные процессы в Noble VM

Задайте абсолютный TEST_PY (Python с pytest) и XGW_INPUT_DIR (архив). Ожидаются 40 проверок PROJECTION, 92 GENERATIONS, 35 APPLIER и 12 DIFF в отдельных процессах. Для RUNTIME укажите абсолютные XGW_XRAY_BIN и XRAY_LOCATION_ASSET. Нужен прежний Xray 26.11.9 с проверенными файлами данных.

В RUNTIME ожидаются шесть выполненных сценариев без пропусков. Пять повторяют применение и откат из предыдущего отчёта. Шестой подтверждает локальный HTTPS с доверенным сертификатом через Xray, отказ при недоверенном сертификате и отказ при остановленном HTTP-входе. PROJECTION включает отсутствие согласия, отказ для тестового префикса, состояние демона и ядра и проверку параметров HTTPS.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-xray-live-preflight.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- candidate.tar.sha256)
mkdir -m 700 -- "$work/candidate"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"
run_suite() {
    local name=$1 rc=0 envdir="$work/$1-env"
    shift
    mkdir -p "$envdir/home" "$envdir/tmp" "$envdir/runtime" "$envdir/root"
    (cd "$work/candidate" &&
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$envdir/home" TMPDIR="$envdir/tmp" \
            XDG_RUNTIME_DIR="$envdir/runtime" XGW_ROOT="$envdir/root" PYTHONPATH=.:src:tests \
            XGW_XRAY_BIN="${xray_bin:-}" XRAY_LOCATION_ASSET="${xray_assets:-}" \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 15s 25m "$TEST_PY" -B -P -m pytest \
            -o addopts= -p no:cacheprovider -q --junitxml="$work/$name.xml" "$@") \
        >"$work/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
}
run_suite PROJECTION tests/test_xray_restart_sections.py -k 'not test_xray_check_accepts'
run_suite GENERATIONS tests/test_singbox_generations.py
run_suite APPLIER tests/test_applier.py
run_suite DIFF tests/test_diff.py
if [[ "${XGW_XRAY_BIN:-}" = /* && -x "$XGW_XRAY_BIN" && "${XRAY_LOCATION_ASSET:-}" = /* ]] &&
    printf '%s  %s\n' \
        e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d "$XGW_XRAY_BIN" \
        283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4 "$XRAY_LOCATION_ASSET/geoip.dat" \
        daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7 "$XRAY_LOCATION_ASSET/geosite.dat" |
    sha256sum --strict --status -c -; then
    xray_bin=$XGW_XRAY_BIN
    xray_assets=$XRAY_LOCATION_ASSET
    "$xray_bin" version
    printf 'XRAY_ASSETS=PASS\n'
    run_suite RUNTIME \
        tests/test_api_integration.py::test_xray_metrics_migration_restart_and_rollback \
        tests/test_api_integration.py::test_window_https_uses_applied_xray_ingress
else
    printf 'XRAY_ASSETS=BLOCKED RUNTIME=BLOCKED\n'
fi
~~~

## C. Проба на ThinkCentre при работающих службах

Задайте XGW_INPUT_DIR как абсолютный путь к локальному каталогу архива из фазы A. Проба проверяет HTTPS через настроенный HTTP-вход применённого Xray. Она сохраняет только исход `confirmed` или код отказа. Сведения о URL, хешах конфигураций и процессах оставьте локально. При недоступных правах отметьте HOST_HTTPS=BLOCKED.

~~~bash
set -euo pipefail
umask 077
[[ "${XGW_INPUT_DIR:?}" = /* ]]
local_dir=$(mktemp -d /var/tmp/xgw-xray-live-read.XXXXXXXX)
src_root="$local_dir/candidate"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- candidate.tar.sha256)
mkdir -m 700 -- "$src_root"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$src_root"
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
if ! snapshot >"$local_dir/before"; then
    printf 'HOST_HTTPS=BLOCKED APPLY=WAITING_OWNER\n'
    exit 0
fi
rc=0
run_check --probe-window >"$local_dir/https.json" 2>"$local_dir/https.err" || rc=$?
if snapshot >"$local_dir/after" && cmp -s -- "$local_dir/before" "$local_dir/after"; then
    printf 'HOST_STABILITY=MATCH HOST_HTTPS_RC=%s APPLY=WAITING_OWNER\n' "$rc"
else
    printf 'HOST_STABILITY=CHANGED HOST_HTTPS_RC=%s APPLY=WAITING_OWNER\n' "$rc"
fi
~~~

## D. Отдельное согласованное окно

После принятия кандидата получите явное подтверждение владельца на остановку демона и перезапуск Xray, время окна и доступ к местной консоли. Используйте тот же закреплённый архив и повторите раздел C непосредственно перед окном. Начинайте с `HOST_STABILITY=MATCH` и `HOST_HTTPS_RC=0`. Сохраните локально снимок служб, хеши конфигураций, состояние перехвата и активный слот sing-box. Продолжите в той же оболочке. Свежий приватный экспорт нужен после остановки демона. Пробу трафика и возврат при отказе выполняет команда применения. Старый приватный каталог из отчёта удалён.

~~~bash
set -euo pipefail
umask 077
[[ "${XGW_XRAY_WINDOW_APPROVED:-}" == xray-reconcile-20261214 ]]
[[ "${rc:-1}" == 0 ]]
cmp -s -- "$local_dir/before" "$local_dir/after"
private=$(sudo -n mktemp -d /var/tmp/xgw-xray-live-pair.XXXXXXXX)
systemctl is-active --quiet xgw.service
systemctl is-active --quiet xgw-xray.service
resume_daemon() {
    sudo -n /usr/bin/systemctl start xgw.service
}
trap resume_daemon EXIT
sudo -n /usr/bin/systemctl stop xgw.service
run_check --export-rehearsal "$private/pair" >"$local_dir/export.json"
run_check --verify-rehearsal "$private/pair" >"$local_dir/verify.json"
apply_rc=0
run_check --apply-window "$private/pair" --confirm-window >"$local_dir/apply.json" ||
    apply_rc=$?
printf 'APPLY_RC=%s\n' "$apply_rc"
resume_daemon
trap - EXIT
systemctl is-active --quiet xgw.service
systemctl is-active --quiet xgw-xray.service
run_check --probe-window >"$local_dir/post-https.json"
if [[ "$apply_rc" == 0 ]]; then
    sudo -n /usr/bin/test -S /run/xgw-xray/metrics.sock
    sudo -n /usr/bin/test ! -e /run/xgw/api-dirty
fi
~~~

Передайте в отчёте исход применения, транспорта метрик, HTTPS после запуска демона и сравнение состояния перехвата. При откате отдельно подтвердите совпадение исходного файла с `baseline.json`. При неподтверждённом трафике после возврата используйте местную консоль и оставьте приватный комплект для разбора. Смена поколения sing-box и установка GUI имеют собственные критерии приёмки. [ТЗ рабочего окна GUI](https://github.com/1521572-lang/xgw/blob/016b08edf62320307e23fe0510636bed10fe8609/docs/handoff/P1-GUI-LIVE-WINDOW-06FBBF65-THINKCENTRE-2026-12-14.md).

## E. Отчёт текущего этапа

После выключения VM повторно сверьте хеш исходного диска по accepted-image.sha256. Опубликуйте `docs/reports/<UTC>_p1-xray-reconcile-live-window-preflight.md` с SHA карточки, кандидата, родителя и предыдущего отчёта, веткой и SHA-256 бандла. Отметьте PIN, IMAGE, PACKAGES, PROJECTION, GENERATIONS, APPLIER, DIFF, XRAY_ASSETS, RUNTIME, HOST_HTTPS, HOST_STABILITY и APPLY. В применении укажите `WAITING_OWNER`, если окно ещё ждёт согласования.
