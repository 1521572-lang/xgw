# ThinkCentre · повтор базового прогона после исправлений

Проверить кандидат `ce5a8272dbfca0db35d195bbc255ceb228684dc1` на Ubuntu 24.04 LTS amd64. Предыдущий полный прогон на `5174394` завершился за 23 минуты с 3403 прошедшими тестами, 24 падениями и 42 пропусками. Все группы GUI исполнялись. Миграция SQLite `2f60dcd` принята по отдельным фазам A и B1. [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/2f3c3ccd1e95141aca16b08aea97d130350f7f34/docs/reports/2026-11-29T010054Z_audit-state-db-baseline.md) · [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/4249a79989077cc5ff95ece596ad442df1be8b9d/docs/handoff/artifacts/xgw-audit-unit-baseline-r2.bundle)

Flash сама выполняет обе фазы и публикует один обезличенный отчёт. Пользоваться тем же ThinkCentre, Python 3.12, pytest 8.4.2 и Qt offscreen. Сохранить параметры изоляции и перечень исключений предыдущего прогона. Запросить терминал или sudo при необходимости. При блокере описать причину и завершить доступную фазу в изолированном окружении. Изменения кода по найденным дефектам делает разработчик.

## Подготовка

Выполнить блоки в одной оболочке Bash из полного клона обычной учётной записью. Нужны доступ к удалённой ветке, sudo для временных systemd-юнитов и 2 ГиБ свободного места. При необходимости исполнитель обновляет сеанс sudo командой `sudo -v`. На закрытой машине использовать доверенный локальный каталог колёс через PIP_FIND_LINKS и PIP_NO_INDEX. Каталог D приватный. Для полного повтора нужен тот же профиль Qt. Расхождение версий зафиксировать перед сравнением.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-audit.XXXXXXXX)
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=ce5a8272dbfca0db35d195bbc255ceb228684dc1
ART=4249a79989077cc5ff95ece596ad442df1be8b9d
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-audit-unit-baseline-r2.bundle" >"$D/code.bundle"
printf '%s  %s\n' '7464b3a367f23712f423b411a0aedc43a93e07330cd14cbf3f3ad1622f9cc37a' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
mkdir "$D"/{tree,focused-home,focused-tmp,reordered-home,reordered-tmp,full-home,full-tmp}
git -C "$REPO" archive "$CODE" | tar -xf - -C "$D/tree"
fields() {
    local svc info
    for svc in xgw.service xgw-xray.service xgw-singbox.service xgw-singbox-blue.service xgw-singbox-green.service; do
        info=$(timeout 5 systemctl show "$svc" -p LoadState -p ActiveState -p MainPID) ||
            [[ "$info" == *LoadState=not-found* ]] || return 1
        [[ "$info" == *LoadState=* && "$info" == *ActiveState=* && "$info" == *MainPID=* ]] || return 1
        printf '%s\n%s\n' "$svc" "$info"
    done
}
fields >"$D/before" || echo HOST_BEFORE=UNKNOWN
~~~

## Исходные падения, повтор порядка и полный набор

~~~bash
V="$D/env/bin/python"
ENV_OK=0
if /usr/bin/python3 -m venv --system-site-packages "$D/env" >"$D/env.log" 2>&1; then
    if ! "$V" -c 'import pytest; assert pytest.__version__ == "8.4.2"'; then
        timeout -k 3 120 "$V" -m pip install --disable-pip-version-check 'pytest==8.4.2' >>"$D/env.log" 2>&1 || true
    fi
    if ! "$V" -c 'from PyQt6 import QtWidgets, QtSvg, QtTest'; then
        timeout -k 3 120 "$V" -m pip install --disable-pip-version-check PyQt6 >>"$D/env.log" 2>&1 || true
    fi
    if "$V" -c 'import sys,pytest; assert sys.version_info[:2]==(3,12) and pytest.__version__=="8.4.2"; print(sys.version.split()[0],pytest.__version__)'; then
        ENV_OK=1
    fi
fi
run_lab() {
    local phase=$1 limit=$2 unit rc=0
    shift 2
    unit="xgw-audit-$(basename "$D" | cut -d. -f2)-$phase"
    sudo -n systemd-run --quiet --wait --pipe --collect --unit="$unit" \
        --uid="$(id -u)" --gid="$(id -g)" --property="RuntimeMaxSec=$limit" \
        --property=PrivateNetwork=yes --property=PrivateTmp=yes --property=NoNewPrivileges=yes \
        --property=PrivateDevices=yes --property=ProtectSystem=strict --property=ProtectHome=tmpfs \
        --property=CapabilityBoundingSet= --property=TemporaryFileSystem=/run \
        --property='InaccessiblePaths=-/etc/xgw -/var/lib/xgw -/opt/xgw' \
        --property="BindPaths=$D:/tmp/xgw-audit" --property=ReadWritePaths=/tmp/xgw-audit \
        --working-directory=/tmp/xgw-audit/tree /usr/bin/env -i PATH=/usr/bin:/bin \
        HOME=/tmp/xgw-audit/$phase-home TMPDIR=/tmp/xgw-audit/$phase-tmp \
        XGW_ROOT=/tmp/xgw-audit/$phase-root \
        LANG=C.UTF-8 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        PYTHONPATH=.:src:tests /tmp/xgw-audit/env/bin/python -B -P -m pytest \
        -o addopts= -p no:cacheprovider -q --tb=short -rfE --durations=10 \
        --junitxml="/tmp/xgw-audit/$phase.xml" "$@" >"$D/$phase.log" 2>&1 || rc=$?
    printf '%s_RC=%s\n' "$phase" "$rc"
    if systemctl is-active --quiet "$unit.service"; then
        printf '%s_UNIT_ACTIVE\n' "$phase"
    else
        printf '%s_UNIT_INACTIVE\n' "$phase"
    fi
}
background=tests/test_background_build_helper.py
wave3=tests/test_wave3_recovery.py
topology=tests/test_standalone_topology.py
if [[ $ENV_OK == 1 ]] && sudo -n true; then
    run_lab focused 10min \
        "$background::test_partial_copy_restores_both_files" \
        "$background::test_failed_baseline_leaves_no_directory_then_degraded_prepares" \
        "$background::test_failed_prepare_copy_cleans_only_its_temporary_directory" \
        "$background::test_restore_keeps_working_network_without_code_proof" \
        "$background::test_terminal_refresh_claim_prevents_second_request" \
        "$background::test_atomic_write_retains_target_and_allows_retry" \
        tests/test_cli.py::test_broken_subscription_falls_back_to_cache \
        tests/test_cli.py::test_server_rejected_by_xray_is_dropped \
        tests/test_cli_commands.py::test_failed_reload_closes_preserved_nfqws2 \
        tests/test_diag.py::test_time_sleep_and_ipv6 \
        tests/test_events.py::test_missing_program_is_skipped_with_a_warning \
        tests/test_exit_node.py::test_tailnet_internet_goes_through_xray_and_direct_devices_around_it \
        'tests/test_exit_node.py::test_exit_node_without_capture[blocked]' \
        tests/test_nfq_lab.py::test_runtime_preflight_remains_non_intercepting_and_tls_only \
        tests/test_nfq_lab.py::test_inline_init_is_discarded_only_for_the_pinned_recipe \
        tests/test_notify_page.py::test_desktop_sink_runs_notify_send_as_the_session_user \
        tests/test_paths.py::test_system_resolver_calls_are_confined_to_the_fetch_compatibility_path \
        tests/test_fetch.py::test_system_resolver_answer_is_checked_too \
        tests/test_fetch.py::test_strict_direct_does_not_fall_back_to_system_resolution \
        tests/test_singbox_generation_stream.py::test_existing_alternative_and_no_retry_after_summary \
        tests/test_singbox_generations.py::test_standalone_return_keeps_legacy_until_managed_bridge_is_verified \
        "$topology::test_stable_takes_final_sample_at_the_deadline" \
        tests/test_states.py::test_leak_detected \
        tests/test_tspu.py::test_a_lone_frozen_member_is_replaced_at_once_and_tried_with_fragmenting_as_a_spare \
        "$wave3::test_install_stops_controller_before_code_and_starts_without_second_sigterm" \
        "$wave3::test_fixed_window_cannot_be_cancelled_or_extended_by_operator_files"
    run_lab reordered 6min \
        "$wave3::test_fixed_window_cannot_be_cancelled_or_extended_by_operator_files" \
        "$topology::test_stable_takes_final_sample_at_the_deadline" \
        tests/test_events.py::test_missing_program_is_skipped_with_a_warning \
        tests/test_cli.py::test_broken_subscription_falls_back_to_cache
    if "$V" -c 'from PyQt6 import QtWidgets, QtSvg, QtTest' &&
        (( $(df -Pk "$D" | awk 'END{print $4}') >= 2097152 )); then
        run_lab full 45min --ignore=tests/stand tests
    else
        echo FULL=BLOCKED_QT_OR_SPACE
    fi
else
    echo RUN=BLOCKED_ENV_OR_SUDO
fi
if fields >"$D/after" && [[ -s $D/before ]] && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

## Сводка JUnit

~~~bash
if [[ -x $V ]]; then
    "$V" -c 'import sys,sqlite3,pytest; from PyQt6.QtCore import PYQT_VERSION_STR,qVersion; print(sys.version.split()[0],sqlite3.sqlite_version,pytest.__version__,PYQT_VERSION_STR,qVersion())' || echo VERSIONS=PARTIAL
fi
/usr/bin/python3 -I -B - "$D" <<'PY'
import collections
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

root = Path(sys.argv[1])
for phase in ("focused", "reordered", "full"):
    xml = root / (phase + ".xml")
    if not xml.is_file():
        print(phase, "NO_JUNIT")
        continue
    try:
        tree = ET.parse(xml)
    except ET.ParseError:
        print(phase, "INVALID_JUNIT")
        continue
    outcomes = collections.Counter()
    families = ("test_gui_qt", "test_vpn_ui_window", "test_vpn_ui_map_visibility", "test_vpn_ui_sidebar")
    executed = dict.fromkeys(families, 0)
    with (root / (phase + "-failures.private")).open("w", encoding="utf-8") as fp:
        for case in tree.iter("testcase"):
            name = case.get("classname", "")
            result = next((x.tag for x in case if x.tag in ("failure", "error", "skipped")), "passed")
            outcomes[result] += 1
            for family in families:
                if family in name.split(".") and result in ("passed", "failure"):
                    executed[family] += 1
            if result in ("failure", "error"):
                print(name, case.get("name"), result, file=fp)
    print(phase, dict(outcomes), "GUI_EXECUTED", executed)
PY
~~~

## Оценка

- **focused** должен дать 29 прошедших тестов, включая отдельно проверенные сбой записи с повтором, отбрасывание чужой и повторной Lua-инициализации, строгий DNS с пустым списком резолверов и совместимый системный DNS без переданного списка. **reordered** должен дать 6 прошедших. Указать результаты обоих вариантов конечного среза и обоих вариантов фиксированного окна.
- **full** должен завершить весь набор. Ожидаемая численность с тремя новыми тестами — 3472 случая. Подтвердить выполнение всех четырёх групп GUI по JUnit. Сверить пропуски с предыдущим отчётом. Новое падение, ошибка, неполный XML и таймауты фиксировать отдельно. Перечислить обезличенные nodeid оставшихся падений с первым расхождением. Проверить логи на закрытый поток журнала. Если доступен предыдущий приватный XML, сравнить наборы nodeid с учётом переименованной проверки DNS и новых регрессий.
- Записать SHA карточки, SHA кандидата, версии ОС, Python / SQLite / pytest / Qt, длительность каждой фазы, результат HOST_FIELDS и статус временных юнитов. Не публиковать содержимое журналов, переменные окружения, пути хоста и содержимое базы.

## Автоматическая публикация

Flash публикует один обезличенный отчёт при любом исходе. Включить SHA карточки и кандидата, UTC, версии Ubuntu, Python и pytest, исходы фаз и агрегаты. Задать абсолютный путь к подготовленному Markdown в `REPORT_SRC`. Выполнить из полного клона XGW. При недостатке прав записи запросить доступ и повторить с тем же отчётом.

~~~bash
(
    set -euo pipefail
    umask 077
    [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
    ref=refs/heads/docs/thinkcentre-updates
    repo=$(git rev-parse --show-toplevel)
    pub=$(mktemp -d)
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_audit-unit-baseline-r2.md
    export GIT_INDEX_FILE="$pub/index"
    local_ref=refs/xgw-report/$(basename "$pub")
    cleanup() {
        git -C "$repo" update-ref -d "$local_ref"
        rm -f -- "$GIT_INDEX_FILE"
        rmdir -- "$pub"
    }
    trap cleanup EXIT
    blob=$(git -C "$repo" hash-object -w -- "$REPORT_SRC")
    for i in 1 2 3; do
        git -C "$repo" fetch --quiet --no-tags --no-write-fetch-head origin "$ref:$local_ref"
        tip=$(git -C "$repo" rev-parse "$local_ref")
        if prev=$(git -C "$repo" rev-parse --verify "$tip:$file" 2>/dev/null); then
            [[ $prev == "$blob" ]] || exit 1
            printf 'PUBLISHED %s %s\n' "$tip" "$file"
            exit 0
        fi
        git -C "$repo" read-tree "$tip"
        git -C "$repo" update-index --add --cacheinfo "100644,$blob,$file"
        tree=$(git -C "$repo" write-tree)
        commit=$(git -C "$repo" -c user.name='XGW acceptance' \
            -c user.email='1521572-lang@users.noreply.github.com' \
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre audit unit baseline after fixes')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
