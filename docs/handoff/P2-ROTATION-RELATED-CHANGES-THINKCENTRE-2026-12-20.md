# ThinkCentre · P2 · Рейтинговые перестановки и применения профиля в журнале ротации

Flash, проверьте отдельную сводку результатов настройки Xray при рейтинговой перестановке и применении профиля. При наблюдении за здоровьем шлюза журнал показал одну рейтинговую перестановку и 12 API-применений профиля. Это другие события, чем замена неработающего участника, поэтому прежние счётчики rotation_committed и rotation_apply не изменились. Новый явный флаг --include-related-changes добавляет данные в related_changes. Предложение рейтинговой перестановки и итог применения считаются отдельно. [Отчёт наблюдения](https://github.com/1521572-lang/xgw/blob/d1a32ca4bd2179ae5ae41afcf21d181616059a15/docs/reports/2026-12-19T2308Z_p1-rotation-flapping-health.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | p2-rotation-related-changes-2026-12-20 |
| Предыдущий отчёт очереди | c6b8afbd94b421032978479e0f88ea84154aba69 |
| Отчёт наблюдения ротации | d1a32ca4bd2179ae5ae41afcf21d181616059a15 |
| Кандидат | 5613e6032eab1aba00f56450486f020f20cb65df |
| Родитель и предок бандла | eb76195bca9b3a6b1de165c54be095cea7cefcbd |
| Ветка бандла | refs/heads/codex/rotation-related-changes-20261220 |
| SHA-256 бандла | 8624e6deba2a6b9c5853e6331a8d290a867306016eb90d603ee3bc1badcf4bba |
| SHA-256 candidate.tar | f909fe406d673ca35579811e8433f0f26cde8ffca8faf123e19b1f8c478c66e0 |
| SHA-256 принятого qcow2 | b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный TASK_SHA и абсолютный XGW_ACCEPTED_VM_IMAGE. Передайте входы на read-only диске. Запустите одноразовый qcow2 с -nic none и включите последовательный журнал.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=5613e6032eab1aba00f56450486f020f20cb65df
parent=eb76195bca9b3a6b1de165c54be095cea7cefcbd
ref=refs/heads/codex/rotation-related-changes-20261220
card=docs/handoff/P2-ROTATION-RELATED-CHANGES-THINKCENTRE-2026-12-20.md
artifact=docs/handoff/artifacts/xgw-p2-rotation-related-changes.bundle
pin_dir=$(mktemp -d /var/tmp/xgw-rotation-related.XXXXXXXX)
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
for revision in c6b8afbd94b421032978479e0f88ea84154aba69 d1a32ca4bd2179ae5ae41afcf21d181616059a15; do
    git merge-base --is-ancestor "$revision" "$task"
done
for published in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$published")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 8624e6deba2a6b9c5853e6331a8d290a867306016eb90d603ee3bc1badcf4bba "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/install_code_runtime.py docs/helpers/rotation_journal.py \
    tests/test_install_code_runtime.py tests/test_rotation_journal.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' f909fe406d673ca35579811e8433f0f26cde8ffca8faf123e19b1f8c478c66e0 candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
tar -xOf "$pin_dir/candidate.tar" docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-rotation-related.qcow2"
~~~

## B. Контракты в госте

Укажите TEST_PY (Python 3.12 с pytest) и XGW_INPUT_DIR (read-only диск). Утверждённая подготовка офлайн-гостя используется после проверки изоляции. При временной занятости apt сохраните первый код, дождитесь штатного окончания и повторите подготовку в том же госте. При другом блокировщике запишите его и отметьте фактически выполненные стадии.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" == 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /var/tmp/xgw-rotation-related.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
run_tests() {
    local phase=$1 rc=0
    shift
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
        XDG_RUNTIME_DIR="$work/runtime" PYTHONPATH="$PWD:$PWD/src" \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 5s 12m "$TEST_PY" -B -P -u -m pytest \
        -o addopts= -p no:cacheprovider -q --junitxml="$work/$phase.xml" "$@" \
        >"$work/$phase.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
}
run_tests TARGET tests/test_rotation_journal.py tests/test_install_code_runtime.py -k related_changes
run_tests REGRESSION tests/test_rotation_journal.py tests/test_install_code_runtime.py \
    tests/test_xray_restart_sections.py -k 'not test_xray_check_accepts'
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

TARGET 6/6. Один синтетический журнал проверяет 12 profile_apply.api, отдельный отказ и unknown, два предложения рейтинговой перестановки, один её итог через API и один unchanged. Обычная замена учитывается только в прежних счётчиках. Проверьте прежний JSON без флага, точные префиксы, другое имя службы и InvocationID, границы окна, отсутствие необезличенного текста в выходе, отказ флага вне rotation-evidence и пустой журнал при устаревшем статусе. REGRESSION должна пройти без необъяснённых отказов и пропусков. Нативная проверка генератора Xray исключена явно, так как изменения относятся к чтению готового журнала.

При доступности уже сохранённого приватного JSONL наблюдения можно дополнительно выполнить локальный повтор на той же копии в госте. Используйте тот же InvocationID и интервал из сохранённых данных с секундами UTC. Дважды запустите docs.helpers.rotation_journal с одинаковыми --invocation, --window-seconds и --end-unix, во втором запуске добавьте --include-related-changes. Прежние счётчики должны совпасть. Сверяйте числа новых событий только внутри этого интервала. Публикуйте агрегаты, исходные сообщения, адреса, имена узлов и идентификаторы оставьте локально. При отсутствии сохранённого входа отметьте HISTORICAL_REPLAY=NOT_AVAILABLE. Стенд не требует чтения текущего журнала рабочего шлюза.

## C. Чистое выключение и отчёт

Выключите гостя одним sudo -n systemctl poweroff. На хосте задайте QEMU_RC и XGW_SERIAL_LOG по фактическому завершению.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-rotation-related.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -I -B "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" | tee "$pin_dir/SHUTDOWN.json"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один docs/reports/<UTC>_p2-rotation-related-changes.md с SHA карточки, кандидата, родителя и предыдущего отчёта, хешами бандла, tar и образа. Отметьте PIN, IMAGE, PACKAGES, OFFLINE_GUEST, TARGET, REGRESSION, HISTORICAL_REPLAY, SHUTDOWN и APPLY=SKIPPED. Для первой незавершённой фазы запишите точный код причины и границы выполненных проверок.
