# ThinkCentre · P2 · закрепление выхода FreePool после перезапуска Xray

Новый кандидат повторно закрепляет живой выход, если наблюдаемое поколение процесса Xray изменилось. Это работает и при прежнем файле конфигурации. До первых результатов проб действует принятое окно ожидания. При ошибке API демон сохраняет прежнее подтверждение и пробует снова на следующем шаге. Успешное закрепление прежнего выхода не считается переключением.

Родитель `a20f2a02` принят на ThinkCentre. Паритет составил 318 из 318, срочные перепроверки 7 из 7. Повторный полный прогон дал 3 681 прошедший тест и 42 штатных пропуска. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/c1ccd1a41fb940f5ad6932a57aa480c2f7efe474/docs/reports/2026-12-02T080146Z_p2-freepool-recovery-timing.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `4aa4dae8d0362ab1d30a307cd2208064635f964b` |
| Родитель для сравнения | `a20f2a028566c5310b3a199f63dc59b2e95e7bdb` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/freepool-pin-generation-20261202` |
| SHA-256 бандла | `6bbb0887248164762d78e89f86b5c291225b0867659399c6addf646a895458c7` |

[Бандл кандидата](artifacts/xgw-freepool-pin-generation.bundle)

Исполнитель — тестовая модель на ThinkCentre с Ubuntu 24.04 LTS. Все фазы выполняются от обычной учётной записи в приватных префиксах. В фазе LIVE стартует отдельный экземпляр Xray с синтетическим конфигом и портами на loopback. Установленный Xray используется как исполняемый файл, штатные службы используются только для чтения полей. При нестандартном пути задать `XGW_ACCEPTANCE_XRAY_BIN` абсолютным путём к установленному бинарнику. Для полного набора нужен Python 3.12 с PyQt6 и зависимостями из `tests/requirements-ci.txt`.

## 1. Закрепить оба дерева

Запустить в Bash из имеющегося полного клона XGW. При расхождении PIN записать первый отказ и остановить исполнение кандидата.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-pool-pin.XXXXXXXX)
TREE=$D/candidate
BASE=$D/baseline
mkdir "$TREE" "$BASE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin docs/thinkcentre-updates
card=docs/handoff/P2-FREEPOOL-PIN-GENERATION-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H FETCH_HEAD -- "$card")
bundle=docs/handoff/artifacts/xgw-freepool-pin-generation.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 6bbb0887248164762d78e89f86b5c291225b0867659399c6addf646a895458c7 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/freepool-pin-generation-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = 4aa4dae8d0362ab1d30a307cd2208064635f964b
test "$PARENT" = a20f2a028566c5310b3a199f63dc59b2e95e7bdb
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
git -C "$D/git" archive "$PARENT" | tar -xf - -C "$BASE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## 2. Прогнать фазы в одном сеансе

Задать `XGW_TEST_PYTHON` абсолютным путём к Python среды приёмки. При отказе отдельного этапа запустить остальные доступные фазы и сохранить коды.

~~~bash
PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
snapshot() {
    local slots
    slots=$(systemctl list-units --plain --no-legend --state=active 'xgw-singbox*.service' |
            awk '{print $1}' | sort) || return 1
    systemctl show -p Id -p LoadState -p ActiveState -p SubState -p InvocationID \
        -p ExecMainStartTimestampMonotonic -p NRestarts \
        xgw.service xgw-xray.service $slots
}
host_before=0
snapshot >"$D/before" || host_before=$?

phase() {
    local label=$1 checkout=$2 limit=$3 rc=0
    shift 3
    mkdir -p "$D/$label"/{home,tmp,run}
    (
        cd "$checkout"
        env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 HOME="$D/$label/home" \
            TMPDIR="$D/$label/tmp" XDG_RUNTIME_DIR="$D/$label/run" XGW_ROOT="$D/$label/xgw" \
            PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
            timeout -k 10s "$limit" "$@"
    ) >"$D/$label/log" 2>&1 || rc=$?
    printf '%s_RC=%d\n' "$label" "$rc"
    printf '%s\n' "$rc" >"$D/$label/return-code"
}
pytest_run=( "$PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q -rs )
shared=( tests/test_freepool_traffic.py tests/test_daemon.py tests/test_daemon_main.py tests/test_speed.py )
phase BASELINE "$BASE" 14m "${pytest_run[@]}" --junitxml="$D/baseline.xml" \
    -k 'not (test_freepool_pin_generation_ or test_freepool_speed_requires_the_current_xray_run)' "${shared[@]}"
phase CURRENT "$TREE" 14m "${pytest_run[@]}" --junitxml="$D/current.xml" \
    -k 'not (test_freepool_pin_generation_ or test_freepool_speed_requires_the_current_xray_run)' "${shared[@]}"
if test "$(cat "$D/BASELINE/return-code")" = 0 && test "$(cat "$D/CURRENT/return-code")" = 0; then
    phase PARITY "$TREE" 1m "$PY" -B -P - "$D" <<'PY'
import sys
from pathlib import Path

from docs.helpers.acceptance_test_gate import read

root = Path(sys.argv[1])
before = read(root / "baseline.xml", root / "baseline")
after = read(root / "current.xml", root / "candidate")
different = [node for node in sorted(before.keys() | after.keys())
             if before.get(node) != after.get(node)]
if different:
    raise SystemExit(f"First different outcome: {different[0]} ({len(different)} total)")
print(f"PARITY=PASS cases={len(before)}")
PY
else
    echo PARITY=NOT_RUN
fi
phase PIN_GENERATION "$TREE" 5m "${pytest_run[@]}" --junitxml="$D/pin-generation.xml" \
    -k 'test_freepool_pin_generation_ or test_freepool_speed_requires_the_current_xray_run' \
    tests/test_freepool_traffic.py tests/test_daemon.py
xray=${XGW_ACCEPTANCE_XRAY_BIN:-/opt/xgw/xray/xray}
if [[ ! -x "$xray" && -z "${XGW_ACCEPTANCE_XRAY_BIN:-}" ]]; then
    xray=$(command -v xray || true)
fi
if [[ -f "$xray" && -x "$xray" ]]; then
    xray=$(realpath -- "$xray")
    phase XRAY_VERSION "$TREE" 10s "$xray" version
    phase LIVE "$TREE" 2m env "XGW_XRAY_BIN=$xray" "${pytest_run[@]}" --junitxml="$D/live.xml" \
        tests/test_api_integration.py::test_freepool_pin_generation_with_real_xray_restart
else
    echo LIVE=BLOCKED_DEPENDENCY
fi
phase RELEASE "$TREE" 8m "${pytest_run[@]}" --junitxml="$D/release.xml" tests/test_build_release.py
phase UNIT_CI "$TREE" 70m bash tests/run_unit_ci.sh "$PY" "$D/ci"
host_after=0
snapshot >"$D/after" || host_after=$?
if (( host_before || host_after )) || ! grep -q '^LoadState=loaded$' "$D/before" ||
   grep -q '^LoadState=not-found$' "$D/before" "$D/after"; then
    echo HOST_FIELDS=UNAVAILABLE
elif cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DIFFER
fi
~~~

| Фаза | Критерий PASS |
| --- | --- |
| BASELINE / CURRENT / PARITY | Прогоны и сравнение завершились кодом 0. Все идентификаторы и исходы общей выборки совпали. Контракт скорости для текущего поколения перенесён в PIN_GENERATION, где проверяется новое ожидаемое повторное закрепление. |
| PIN_GENERATION | 5 из 5 без пропусков. Подтвердить повторное закрепление с прежним конфигом, ожидание результатов после перезапуска, успех после ошибки API, отсутствие дублирующих команд при временно неизвестном поколении и сохранение подтверждения при перечитывании настроек. Старая скорость скрыта в новом процессе, а дневник и события не получают переключение для прежнего выхода. |
| LIVE | Один пройденный тест без пропусков. Указать версию Xray из XRAY_VERSION. Подтвердить исчезновение override после перезапуска, отсутствие override до готовности наблюдения, повторное появление прежнего тега через API и совпадение байтов и mtime тестового конфига. |
| RELEASE | Код 0 и результаты контрактов сборки. |
| UNIT_CI | Код 0, валидные JUnit и coverage XML, четыре Qt-группы. Привести прошедшие тесты, штатные пропуски и покрытие строк и ветвей. При повторе указать причину, коды обоих запусков и сохранить их раздельные журналы. |
| HOST_FIELDS | MATCH по снимкам до и после. При DIFFER указать имя службы и поля без значения. |

## 3. Опубликовать результат

Опубликовать один обезличенный Markdown `docs/reports/<UTC>_p2-freepool-pin-generation.md` в `docs/thinkcentre-updates` при любом исходе. Указать SHA карточки, кандидата и родителя, SHA-256 бандла, ОС, окно UTC, таблицу фаз и первое расхождение. При недоступной зависимости указать `BLOCKED_DEPENDENCY` для её фазы. Сырые журналы, JUnit, coverage и значения полей штатных служб оставить в приватном каталоге. Вернуть ссылку и SHA отчёта.
