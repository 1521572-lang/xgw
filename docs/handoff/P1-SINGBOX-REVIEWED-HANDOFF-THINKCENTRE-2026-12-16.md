# ThinkCentre · P1 · Подготовка перехода на sing-box 1.14.9

Проверьте включение официальных архивов sing-box 1.14.9 в регулярную сверку `--reviewed`.
В одной Ubuntu 24.04 VM сравните дескрипторы и RSS во время двух полных переключений поколений
с 1.14.7 и со смешанной парой 1.14.7/1.14.9. До решения о базовой версии поставка использует
1.14.7. [Выпуск 1.14.9](https://github.com/SagerNet/sing-box/releases/tag/v1.14.9) ·
[Принятая проверка происхождения](https://github.com/1521572-lang/xgw/blob/2657879572b02d06736c87308255523638468cf8/docs/reports/2026-12-12T1630Z_a2-singbox-1-14-9-provenance.md) ·
[Принятый переход между версиями](https://github.com/1521572-lang/xgw/blob/1aea780b89a8f9c33791581ee04554b4208fa530/docs/reports/2026-12-12T1645Z_a2-singbox-1-14-9-compatibility.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-singbox-reviewed-handoff-2026-12-16-c1a5d8a9` |
| Предыдущий отчёт очереди | `c91bc47bc248297f95c876028dfd36524433b059` |
| Кандидат | `c1a5d8a91e631506d6477aadda64f721ab1e1646` |
| Родитель и предок бандла | `df11bc30eb3fe3679bc24cc9c8ea093a66e5c867` |
| Ветка бандла | `refs/heads/codex/singbox-reviewed-handoff-20261216` |
| SHA-256 бандла | `8ae53679918f0bfc22d69232bd9b25afc898b5abb1603963d46a8da67a0c28b5` |
| SHA-256 candidate.tar | `614145b0d41d4a2a7f7d911038f7802c262ede39e137009cba2bcd3d30f4e2fe` |
| SHA-256 stable-xray ELF | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| SHA-256 sing-box 1.14.7 Linux amd64 | `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` |
| SHA-256 sing-box 1.14.9 Linux amd64 | `24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33` |
| SHA-256 sing-box 1.14.9 Linux arm64 | `4b5430e10694163a03abe0781213a4e1d9120394c21b65edcd6337d1b3a0d505` |
| Коммит выпуска 1.14.9 | `45705f2fd5aaece9b64ee55802b5ec04e658c6a0` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки, абсолютный
`XGW_ACCEPTED_VM_IMAGE` и `XGW_ACCEPTED_XRAY` с путём к ранее принятому ELF Xray 26.11.9.
Передайте гостю `candidate.tar`, `sources.sha256`, `assets.sha256`, два amd64-архива sing-box
и `stable-xray` на отдельном диске только для чтения. Запустите копию VM без сетевого адаптера
и ведите последовательный журнал с загрузки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
xray=${XGW_ACCEPTED_XRAY:?Укажите стабильный ELF Xray из отчёта}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" &&
   "$xray" = /* && -f "$xray" && "$EUID" != 0 ]]
code=c1a5d8a91e631506d6477aadda64f721ab1e1646
parent=df11bc30eb3fe3679bc24cc9c8ea093a66e5c867
report=c91bc47bc248297f95c876028dfd36524433b059
ref=refs/heads/codex/singbox-reviewed-handoff-20261216
card=docs/handoff/P1-SINGBOX-REVIEWED-HANDOFF-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p1-singbox-reviewed-handoff.bundle
pin_dir=$(mktemp -d /tmp/xgw-singbox-reviewed-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 8ae53679918f0bfc22d69232bd9b25afc898b5abb1603963d46a8da67a0c28b5 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/singbox_loopback_handoff.py \
    docs/helpers/verify_singbox_attestation.py tests/test_singbox_attestation.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py \
    >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' 614145b0d41d4a2a7f7d911038f7802c262ede39e137009cba2bcd3d30f4e2fe candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-singbox-reviewed.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Входы и аттестации на хосте

В том же Bash на хосте используйте gh с доступом к публичным аттестациям. Сохраните локально
код выхода и результаты всех восьми архивов. Для 1.14.9 ожидаются по две проверки аттестаций
и по одному совпадению закреплённого SHA-256 на каждой архитектуре. У скрипта свой временный
каталог. Не передавайте гостю токен.

~~~bash
mkdir -m 700 -- "$pin_dir/source"
tar -xf "$pin_dir/candidate.tar" -C "$pin_dir/source"
attestation_rc=0
python3 -I -B "$pin_dir/source/docs/helpers/verify_singbox_attestation.py" --reviewed \
    2>&1 | tee "$pin_dir/ATTESTATIONS.log" || attestation_rc=$?
printf 'ATTESTATIONS RC=%s\n' "$attestation_rc"

install -m 0700 -- "$xray" "$pin_dir/stable-xray"
for version in 1.14.7 1.14.9; do
    file=sing-box-$version-linux-amd64.tar.gz
    curl -q --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
        --max-time 180 --retry 1 --max-filesize 83886080 --output "$pin_dir/$file" \
        "https://github.com/SagerNet/sing-box/releases/download/v$version/$file"
done
cat >"$pin_dir/assets.sha256" <<'SUMS'
e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d  stable-xray
f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a  sing-box-1.14.7-linux-amd64.tar.gz
24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33  sing-box-1.14.9-linux-amd64.tar.gz
SUMS
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256 assets.sha256)
~~~

## C. Контракты и смена поколений в VM

В госте задайте `TEST_PY` на абсолютный путь к Python 3.12 с pytest, `XGW_INPUT_DIR` на
диск с файлами. Прогоны выполняются от обычной учётной записи в одноразовой VM. Оба прогона
проходят через один и тот же Xray и локальную фикстуру TCP, каждый включает два периода по
300 секунд. В контрольном прогоне у зелёного поколения отдельная побайтная копия ELF 1.14.7,
поэтому привязка процесса к экземпляру бинарника подтверждается одинаково в обеих группах.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /var/tmp/xgw-singbox-reviewed.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 assets.sha256)
mkdir -m 700 -- "$work/candidate" "$work/home" "$work/runtime" "$work/tmp"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" 2>&1 | tee "$work/PACKAGES.log"
install -m 0700 -- "$XGW_INPUT_DIR/stable-xray" "$work/xray"
for version in 1.14.7 1.14.9; do
    stem=sing-box-$version-linux-amd64
    tar -xOf "$XGW_INPUT_DIR/$stem.tar.gz" "$stem/sing-box" >"$work/sing-box-$version"
    chmod 0700 "$work/sing-box-$version"
    "$work/sing-box-$version" version | tee "$work/sing-box-$version.log"
done
install -m 0700 -- "$work/sing-box-1.14.7" "$work/sing-box-control"
cmp -s "$work/sing-box-1.14.7" "$work/sing-box-control"
cd "$work/candidate"
run() (
    phase=$1 limit=$2
    shift 2
    rc=0
    timeout -k 15s "$limit" env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" TMPDIR="$work/tmp" XGW_ROOT="$work/root-$phase" \
        PYTHONPATH=.:src:tests QT_QPA_PLATFORM=offscreen PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "$TEST_PY" -B -P -u -m "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
)
run TARGET 5m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --junitxml="$work/TARGET.xml" tests/test_singbox_attestation.py
run REGRESSION 30m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --junitxml="$work/REGRESSION.xml" tests/test_singbox.py tests/test_singbox_generations.py \
    tests/test_freepool.py
run CONTROL 14m docs.helpers.singbox_loopback_handoff "$work/control" "$work/xray" \
    "$work/sing-box-1.14.7" --next-singbox "$work/sing-box-control" --full-drain --measure-resources
run MIXED 14m docs.helpers.singbox_loopback_handoff "$work/mixed" "$work/xray" \
    "$work/sing-box-1.14.7" --next-singbox "$work/sing-box-1.14.9" --full-drain --measure-resources
~~~

В `TARGET` ожидаются 12/12, в `REGRESSION` код 0. Для `CONTROL` и `MIXED` подтвердите привязку
обоих поколений к ELF, сохранение активного Xray и трафика по старому и новому соединению,
обратный переход, обе очистки и `FULL_DRAIN=PASS`. В каждом направлении подтвердите замеры
`DRAIN_RESOURCES` для двух поколений в течение 300 секунд и замер оставшегося процесса после
очистки. Сравните число выборок, медианы первой и последней минуты после начальной минуты
прогрева, максимумы и динамику FD/RSS отдельно для активного и завершающего поколения.
Укажите устойчивый рост, если он наблюдается, и разницу с контролем. Повторите обе группы в
той же VM, если рост выглядит устойчивым или результат неполон. При неоднозначном повторе
укажите `RESOURCE_COMPARISON=INCONCLUSIVE`. Одно повышенное значение RSS фиксируйте в
отчёте вместе с рядом наблюдений. Этот замер относится к локальному переключению поколений.

## D. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-singbox-reviewed.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-singbox-reviewed-handoff.md` с SHA ТЗ,
кандидата, родителя и предыдущего отчёта, хешами бандла, tar, образа и ассетов. Укажите итоги
`PIN`, `IMAGE`, `PACKAGES`, `ATTESTATIONS`, `TARGET`, `REGRESSION`, `CONTROL`, `MIXED`,
`RESOURCE_COMPARISON` и `SHUTDOWN`, версии сборок Go из ELF и первую ошибку при её наличии.
В принятых ELF 1.14.9 ранее подтверждён Go 1.26.11. Разбор применимости исправлений Go
1.26.12 к рабочим профилям остаётся отдельным критерием смены базы. Для рабочего шлюза укажите
`APPLY=SKIPPED`. Сохраните локально журналы, JUnit и исходные строки замеров.
[История выпусков Go](https://go.dev/doc/devel/release#go1.26.12).
