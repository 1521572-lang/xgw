# ThinkCentre · P1 · Повторная проверка поставки перед интеграцией

Flash, повторите прединтеграционную приёмку в одноразовой Ubuntu 24.04 VM. В [первом отчёте](../reports/2026-12-20T0512Z_p1-release-integration-preflight.md) совпали все 710 входных файлов и вершины целевых веток. Полный Unit and Qt дал один отказ демона при 5 503 успешных проверках и 96 пропусках. Две сборки в госте совпали между собой, а на принятом тулчейне одна сборка совпала с рабочим архивом. Повторите полный прогон в прежнем кеше Qt и отдельно подтвердите две сборки на принятом тулчейне. Шлюз и целевые ветки не входят в область работ.

| Поле | Закреплённое значение |
| --- | --- |
| ID | p1-release-integration-preflight-r2-2026-12-20 |
| Отчёт первого прогона | f183cf8deadc73a6c3f37ba4c1b0d1fce400568e |
| Исходное ТЗ и кандидат | dbb3b68bcf2f274c35b073653441c6dc1f384866 / 7db4d121930caf6df886e8250e2705625165b810 |
| Отчёт рабочего обновления | 733b907877a131396ee1d0bf1579486278e7dc65 |
| Принятый код Linux-поставки | b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1 |
| SHA-256 принятого Linux-архива, размер | ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236, 2 210 773 байта |
| main | 71ba93b15a430460f275817ac41dc9cf373cbfef |
| integration/proton-ui-20261211 | 032eecd6473dcaf3a8c9f004ced4ea00d466d574 |
| Кандидат | 2ecf02f594cc5dfc3e2a24b377324ab8badc6869 |
| Родитель и предок бандла | 89a1175148f4e53b955100e8fab9892165613932 |
| Ветка бандла | refs/heads/codex/release-integration-preflight-r2-20261220 |
| Файл бандла | docs/handoff/artifacts/xgw-p1-release-integration-preflight-r2.bundle |
| SHA-256 бандла | 42c0418e9e2e2eb0496fbe730c18c6d7aa31ea0d4d4a57b9ccb3e9af15f234c4 |
| SHA-256 candidate.tar | bcc5e39a3338ff06476a6d43112feeb92df01a82b448071033e3268462992327 |
| SHA-256 принятого qcow2 | b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 |
| SHA-256 принятого кеша Qt | 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb |
| SHA-256 записи кеша / инвентаря | dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 / cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 |
| SHA-256 принятого JUnit | 47164420039d74f321742f3aeb66ed4c42b0036168d30b2a0ed3ba72a6c9ec9d, ревизия dfa17b974bcf5385ef2be07eaf055e5df27599fb, 5 539 случаев |
| Тулчейн принятой сборки | cc 13.3.0-6ubuntu2~24.04.2, libc6 2.39-0ubuntu8.13, Ubuntu 24.04 x86_64 |

## A. Закрепление исходников

Повторите раздел A [первого ТЗ](https://github.com/1521572-lang/xgw/blob/dbb3b68bcf2f274c35b073653441c6dc1f384866/docs/handoff/P1-RELEASE-INTEGRATION-PREFLIGHT-THINKCENTRE-2026-12-20.md) со значениями из таблицы этой карточки и TASK_SHA её публикации. Среди предков TASK_SHA должны быть исходное ТЗ, первый отчёт и отчёт рабочего обновления. В сравнении parent..candidate ожидается только `tests/test_daemon.py`. Создайте candidate.tar из нового кандидата с `git -c tar.umask=0002 archive --format=tar` и передайте его и sources.sha256 в VM через read-only диск. Проверьте хеш tar также в госте и в среде сборки.

TREE ожидает 710/710 входов, пустые added/removed/changed и ноль собственных коммитов у main и интеграционной ветки. Расхождение с кандидатом ожидается 0/2184 для main, 0/555 для интеграционной ветки и 0/19 для принятого кода. Запишите фактические головы обеих веток и отдельно отметьте TARGET_HEADS=CHANGED, если они сдвинулись. TREE и целевые тесты повторяются для нового SHA.

## B. Unit and Qt в прежнем кеше

Используйте закреплённый qcow2 и кеш Qt. Одноразовый оверлей загружается с `-nic none`. Входы и сохранённый JUnit смонтируйте read-only. Сверьте хеши до и после. Откройте свежий каталог артефактов и выполните `noble_vm_baseline.sh --prepare-offline-guest` из нового кандидата после проверки изоляции. Режим тестов и семь групп CI соответствуют первому ТЗ.

Тест `test_home_exit_member_is_replaced_after_leak_clears` теперь выбирает существующий режим ожидания фоновой сборки на последнем шаге. Прежде шаг мог вернуть HEALTHY раньше применения сборки по истечении 100 мс. Это возможное объяснение первого сбоя. В тестовой подмене случайная пауза сканирования записывается и не задерживает поток. Критерии LEAK, ручного выбора, удаления участника и записи события ротации сохранены.

После подготовки каталогов `work/src`, `work/home`, `work/tmp`, `work/runtime` из первого ТЗ выполните следующий блок из `work/src`. Сохраните все коды возврата и журналы. При отказе отдельного повтора сохраните его первым и продолжите независимую проверку. Для служебного таймаута укажите точную команду и этап.

~~~bash
set -euo pipefail
test "$EUID" -ne 0
test "$(stat -c %u -- "${work:?}")" -eq "$EUID"
test -x "${TEST_PY:?}"
test -r "${XGW_BASELINE_JUNIT:?}"
[[ "$(findmnt -n -o OPTIONS --target "$XGW_BASELINE_JUNIT")" =~ (^|,)ro(,|$) ]]
printf '%s  %s\n' 47164420039d74f321742f3aeb66ed4c42b0036168d30b2a0ed3ba72a6c9ec9d "$XGW_BASELINE_JUNIT" |
    sha256sum --strict -c -

run_pytest() {
    local label=$1 limit=$2 seed=$3 rc=0
    shift 3
    env -i HOME="$work/home" TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" \
        PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONHASHSEED="$seed" PYTHONPATH="$PWD:$PWD/src" \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        timeout -k 10s "$limit" "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
        -q --tb=long --log-level=INFO --junitxml="$work/$label.xml" "$@" \
        >"$work/$label.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$label" "$rc"
}
run_pytest TARGET 12m 0 tests/test_release_integration_preflight.py
for seed in {0..9}; do
    run_pytest "ROTATION-FOCUS-$seed" 3m "$seed" \
        tests/test_daemon.py::test_home_exit_member_is_replaced_after_leak_clears
done
run_pytest DAEMON 30m 0 tests/test_daemon.py

ci_rc=0
XGW_CI_QT_TIMEOUT=15m timeout -k 30s 210m bash tests/run_unit_ci.sh "$TEST_PY" "$work/unit-qt" \
    >"$work/UNIT-QT.log" 2>&1 || ci_rc=$?
printf 'UNIT_QT RC=%s\n' "$ci_rc"
summary_rc=0
PYTHONPATH="$PWD:$PWD/src" "$TEST_PY" -B -P -m docs.helpers.release_ci_summary \
    "$work/unit-qt" --baseline "$XGW_BASELINE_JUNIT" >"$work/UNIT-SUMMARY.json" || summary_rc=$?
printf 'UNIT_SUMMARY RC=%s\n' "$summary_rc"
~~~

TARGET 5/5, ROTATION_FOCUS 10/10, DAEMON без отказов и ошибок. Для UNIT_QT нужны семь завершённых групп, полный JUnit и coverage.xml. Для UNIT_SUMMARY ожидаются `ok=true`, ноль failure/error, пустые missing_tests и new_skips относительно принятого JUnit. При повторном отказе сохраните строку проверки, состояние, состав, последнее решение о ротации и доступные отметки сборки. Укажите, поступил ли запрос и было ли применение завершено. Первый полный результат входит в отчёт, даже если диагностика позже проходит.

## C. Две сборки на принятом тулчейне

Используйте ранее принятую среду сборки из первого отчёта, только в пользовательском временном каталоге, либо отдельную VM с тем же тулчейном. Запишите версии `cc --version`, `dpkg-query -W gcc-13 libc6`, `make --version`, `pkg-config --version` и версии `lua5.4 libnetfilter_queue libnfnetlink libmnl libcap zlib` через pkg-config. Выполняйте как непривилегированный пользователь. При отсутствии совпадающего тулчейна отметьте BUILD=BLOCKED_TOOLCHAIN и укажите недостающие версии. Пакеты хоста и кеш Qt для этого не меняйте. Сборка со старым тулчейном из кеша Qt уже учтена в первом отчёте.

~~~bash
set -euo pipefail
test "$EUID" -ne 0
test "$(uname -m)" = x86_64
test "$(dpkg-query -W -f '${Version}' libc6)" = 2.39-0ubuntu8.13
[[ "$(cc --version)" == *13.3.0-6ubuntu2~24.04.2* ]]
pkg-config --exists lua5.4 libnetfilter_queue libnfnetlink libmnl libcap zlib
test -x "${BUILD_PY:?}"
tree_tar=${XGW_PINNED_TAR:?Укажите абсолютный путь к candidate.tar}
[[ "$BUILD_PY" = /* && "$tree_tar" = /* ]]
printf '%s  %s\n' bcc5e39a3338ff06476a6d43112feeb92df01a82b448071033e3268462992327 "$tree_tar" | sha256sum --strict -c -
build_work=$(mktemp -d /var/tmp/xgw-integration-build.XXXXXXXX)
mkdir -m 700 -- "$build_work/home" "$build_work/tmp"
archive=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
for mode in 022 077; do
    tree="$build_work/src-$mode"
    mkdir -m 700 -- "$tree"
    tar -xf "$tree_tar" -C "$tree"
    (
        cd "$tree"
        umask "$mode"
        env -i HOME="$build_work/home" TMPDIR="$build_work/tmp" PATH=/usr/bin:/bin LANG=C.UTF-8 \
            PYTHONPATH=src timeout -k 10s 15m "$BUILD_PY" -B -P \
            packaging/build_release.py --output "$build_work/dist-$mode"
    ) >"$build_work/BUILD-$mode.log" 2>&1
    (cd "$build_work/dist-$mode" && sha256sum --strict -c -- "$archive.sha256")
done
cmp -- "$build_work/dist-022/$archive" "$build_work/dist-077/$archive"
printf 'REPRODUCIBLE=PASS\n'
printf '%s  %s\n' ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "$build_work/dist-022/$archive" |
    sha256sum --strict -c -
test "$(stat -c %s -- "$build_work/dist-022/$archive")" -eq 2210773
printf 'ACCEPTED_ARCHIVE=MATCH\n'
~~~

Укажите хеши и размеры обеих сборок. При несовпадении раздельно зафиксируйте воспроизводимость и соответствие принятому архиву, версии тулчейна, изменённые члены и метаданные. Сохраните логи и удалите временные деревья сборки после проверки.

## D. Выключение VM и отчёт

Выключите VM одним `sudo -n systemctl poweroff` внутри гостя. По правилам первого ТЗ запишите время до Power down, QEMU_RC, итог `qemu-img check` оверлея и повторные хеши образа и кеша. Опубликуйте один `docs/reports/<UTC>_p1-release-integration-preflight-r2.md` с полными SHA отчёта первого прогона, ТЗ, кандидата, родителя и хешами бандла, tar, образа и архивов. Укажите PIN, TARGET_HEADS, TREE, IMAGE, PACKAGES, OFFLINE_GUEST, TARGET, ROTATION_FOCUS, DAEMON, UNIT_QT, UNIT_SUMMARY, BUILD, REPRODUCIBLE, ACCEPTED_ARCHIVE, SHUTDOWN и APPLY=SKIPPED. При выполнении всех критериев результат готов к отдельному решению владельца об интеграции.
