# ThinkCentre · согласованное окно обновления XGW и проверка API NFQUEUE

Нативная сборка `29b3a5f223474be995aad90dc5e554e20623b728` прошла проверку импорта демона и возвращение к рабочей базе в приватном префиксе. На ThinkCentre совпали 627 файлов установленной базы и 10 управляемых юнитов. Помощник `de73ebb3e29d925f599223e02f115ec3de586d29` проверяет 36 изменившихся путей и объём обеих поставок при допуске, установке и возврате. Состав устанавливаемого кода совпадает с принятым архивом. [Отчёт о допуске](https://github.com/1521572-lang/xgw/blob/4b493225d2bbb474ac6bd3256bb6de3186548b17/docs/reports/2026-12-02T203500Z_p1-nfqueue-window-readiness.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS amd64. Подготовка выполняется обычной учётной записью. Рабочий файловый переход и перезапуск `xgw.service` требуют явного согласования владельцем конкретного окна для кандидата `29b3a5f223474be995aad90dc5e554e20623b728`. При отсутствии согласия выполнить доступную подготовку и опубликовать результат с `WINDOW=BLOCKED_WINDOW`. Автоматическая очередь требует регистрации отдельной рецептуры. Для рабочего окна требуется явное согласие независимо от способа запуска.

## A. Закрепление и подготовка

В полном клоне проверить SHA ТЗ, помощника и бандла. При ошибке закрепления остальные фазы отметить `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-nfqueue.XXXXXXXX)
TREE=$D/candidate
BASELINE=$D/baseline
mkdir "$TREE" "$BASELINE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-LIVE-WINDOW-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-nfqueue-live-window.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 712438329d799dfebe50aa7053d98b9b6ccdd599efff8bafa5c348db9e055f55 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-live-window-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = de73ebb3e29d925f599223e02f115ec3de586d29
test "$PARENT" = 29b3a5f223474be995aad90dc5e554e20623b728
git -C "$D/git" diff --exit-code "$PARENT" "$SHA" -- src packaging third_party vpn_ui config.example.toml
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
WORKING_BASE=b508a1b8e255a9af0d0515879bf337a3f8db9f2d
git -C "$D/git" merge-base --is-ancestor "$WORKING_BASE" "$SHA"
git -C "$D/git" archive "$WORKING_BASE" | tar -xf - -C "$BASELINE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

Задать `XGW_RELEASE_ARCHIVE` приватным путём к сохранённому архиву из отчёта. Если архив отсутствует или SHA-256 не совпадает, указать `PREP=BLOCKED_ARCHIVE`. При наличии отдельного Python 3 с pytest 8 или новее указать его путь в `XGW_TEST_PYTHON`. По контрактам ожидаются 26 успешных случаев. При отказе чтения, расхождении файлов, юнитов, launcher, нативного комплекта или режима `lib` указать первый блокер. Проверку выполняют без записи в рабочий префикс.

~~~bash
A=${XGW_RELEASE_ARCHIVE:-}
test -f "$A"
printf '%s  %s\n' d9709c42e5bb8a24e6a6d03d0a7d49023f2bb74ce4cb0d38d9966e9ecf359a1c "$A" | sha256sum --check --status -
export PYTHONPATH="$TREE:$TREE/src"
env PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 \
    timeout -k 5s 120 "${XGW_TEST_PYTHON:-/usr/bin/python3}" -m pytest -q -o addopts= \
    -p no:cacheprovider "$TREE/tests/test_install_code_live.py" \
    "$TREE/tests/test_install_code_readiness.py" "$TREE/tests/test_install_code_runtime.py"
echo CONTRACTS=PASS

/usr/bin/python3 -B -P - "$D" "$A" <<'PY'
import runpy
import sys
import tarfile
from pathlib import Path
from docs.helpers import install_code_live as live
from xgw.install import UNIT_FILES
from xgw import zapret2_bundle

work, archive = map(Path, sys.argv[1:])
source = work / "baseline"
old, new = work / "staged-baseline", work / "staged-candidate"
script = runpy.run_path(str(source / "packaging/build_release.py"))
script["stage_sources"](source, old)
with tarfile.open(archive, "r:gz") as stream:
    stream.extractall(work / "unpacked", filter="data")
(work / "unpacked/xgw").rename(new)

live.disk(old, new, "BASELINE", nfqueue_layout=True)
units = live.attestation.registered_units(old, Path("/"), list(UNIT_FILES))
assert units["expected"] == units["matched"] == 10
live.entrypoint()
manifest = zapret2_bundle.validate(new / zapret2_bundle.RELATIVE)
assert zapret2_bundle.check_install_target(Path("/opt/xgw"), manifest) is not None
assert (Path("/opt/xgw/lib").stat().st_mode & 0o7777) == 0o755
print("PREP=PASS")
PY
~~~

## B. Рабочее окно

Запускать только после `PIN=PASS`, `CONTRACTS=PASS`, `PREP=PASS` и явного согласия на текущее окно. Только после согласия задать `XGW_LIVE_CODE_CONSENT` полным SHA устанавливаемого кода `29b3a5f223474be995aad90dc5e554e20623b728`. Исключить параллельные обновления. Перед запуском повторить сверку рабочих файлов из A с уже подготовленными эталонами, если после A изменилось состояние хоста. При отсутствии доступа к точным командам `sudo -n` запросить доступ в окне. При истечении или отзыве согласия B не начинать.

~~~bash
(
set -euo pipefail
test "${XGW_LIVE_CODE_CONSENT:-}" = '29b3a5f223474be995aad90dc5e554e20623b728'
ROOT_STAGE=$(sudo -n /usr/bin/mktemp -d /var/backups/xgw-nfqueue-stage.XXXXXXXX)
sudo -n /usr/bin/cp -R -- "$TREE/docs" "$D/staged-baseline" "$D/staged-candidate" "$ROOT_STAGE/"
unit="xgw-nfqueue-${ROOT_STAGE##*.}.service"
rc=0
sudo -n /usr/bin/systemd-run --unit="$unit" --wait --collect --property=Type=exec \
    --property=RuntimeMaxSec=15min /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin \
    LANG=C.UTF-8 /usr/bin/python3 -I -B -c \
    'import sys; sys.path.insert(0, sys.argv.pop(1)); from docs.helpers.install_code_live import main; raise SystemExit(main())' \
    "$ROOT_STAGE" --baseline "$ROOT_STAGE/staged-baseline" \
    --candidate "$ROOT_STAGE/staged-candidate" --nfqueue-layout >"$D/maintenance.log" 2>&1 || rc=$?
sudo -n /usr/bin/journalctl --no-pager -o cat -u "$unit" -n 120 >"$D/window.log" 2>&1 || true
grep -E '^(APPLY=(PASS|FAILED REASON=[A-Za-z_]+)|ROLLBACK=(PASS|FAILED)|INSTALLED_LEASES=PASS|HTTPS 200 BYTES [0-9]+|BEFORE_SLOT=(legacy|blue|green)|DAEMON_RESTART=PASS CORES=MATCH SETTINGS=MATCH SLOT=(legacy|blue|green))$' \
    "$D/window.log" || true
printf 'WINDOW_RC=%s\n' "$rc"
)
~~~

Помощник повторно сверяет базу, состояние служб, генерации, конфигурацию и контрольный HTTPS до переключения. Он сохраняет приватный резерв и переключает файлы через `Installer._code()` с подготовкой до остановки демона. Самостоятельно проверяет 628 путей кандидата и восстановление работы. В случае ошибки после начала переключения помощник пытается вернуть базу и проверяет 627 путей, прежний launcher и контрольный HTTPS. Считать окно успешным при `WINDOW_RC=0` и `APPLY=PASS`. При `ROLLBACK=FAILED` или недоступном результате остановить дальнейшие фазы и сообщить владельцу фактическое состояние. Не запускать повторное обновление в том же окне. Рабочее окно ограничено файловым переходом, перезапуском демона и контрольными проверками.

## C. Чтение рабочего API

Только после `APPLY=PASS` от обычной учётной записи с действующей сессией панели. Команда выдаёт лишь итог проверки схемы. Для ручного режима без Engine допустим `SCHEMA_PRESENT_OFF`. `ACTIVE_FIELDS_PRESENT` подтверждает согласованные поля активной очереди. При `ACTIVE_FIELDS_NOT_OBSERVED` поля схемы присутствуют, но активная выборка остаётся открытой. При `FIELDS_MISSING`, `FIELDS_INVALID` или недоступности зафиксировать причину. Профили здесь не переключать. Сравнение A/B проводится отдельно после подтверждения API и согласования пары профилей одного режима и сопоставимой нагрузки. [Критерии сравнения профилей](https://github.com/1521572-lang/xgw/blob/dc446fff412f85717ced3c42dae1f24cdec1f407/docs/handoff/P1-NFQUEUE-PROFILE-WINDOW-THINKCENTRE-2026-12-02.md)

~~~bash
PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
PYTHONPATH="$TREE/src" timeout -k 3s 15s "$PY" -B -P - >"$D/preflight.json" <<'PYTHON'
import http.client
import json
import time

from xgw.desync.client import Client, _HTTPFailure
from xgw.desync.monitor_queue import queue_strategy
from xgw.desync.worker import monitor_queue_sample


def preflight(state, now):
    card = state.get("zapret2") if isinstance(state, dict) else None
    if not isinstance(card, dict):
        return "FIELDS_MISSING"
    counters = card.get("counters")
    evidence = card.get("evidence")
    if (not isinstance(counters, dict) or "queue_pending_packets" not in counters
            or not isinstance(evidence, dict) or "queue_loss_sample" not in evidence
            or "strategy" not in card):
        return "FIELDS_MISSING"
    if (card.get("state") == "off" and card.get("fresh") is True
            and card.get("policy_matched") is True):
        if any(value is not None for value in (counters["queue_pending_packets"],
                                              evidence["queue_loss_sample"], card["strategy"])):
            return "FIELDS_INVALID"
        return "SCHEMA_PRESENT_OFF"
    if not queue_strategy(card):
        return "ACTIVE_FIELDS_NOT_OBSERVED"
    sample = monitor_queue_sample(evidence["queue_loss_sample"], now)
    if not sample or not all(key in sample for key in ("pending_packets", "packet_ids")):
        return "ACTIVE_FIELDS_NOT_OBSERVED"
    depth = counters["queue_pending_packets"]
    return ("ACTIVE_FIELDS_PRESENT" if type(depth) is int and depth == sample["pending_packets"]
            else "FIELDS_INVALID")


def main():
    try:
        session = Client()
    except (OSError, ValueError):
        return "BLOCKED_ACCESS"
    try:
        state = session.request("/api/state")
    except _HTTPFailure as exc:
        return "BLOCKED_ACCESS" if exc.status in (401, 403) else "API_UNAVAILABLE"
    except (OSError, http.client.HTTPException):
        return "API_UNAVAILABLE"
    except (ValueError, RecursionError):
        return "FIELDS_INVALID"
    return preflight(state, time.time())


if __name__ == "__main__":
    print(json.dumps({"api_preflight": main()}))
PYTHON
cat "$D/preflight.json"
~~~

## Отчёт

При любом исходе опубликовать один Markdown `docs/reports/<UTC>_p1-nfqueue-live-window.md` в `docs/thinkcentre-updates`. Записать ID `P1-NFQUEUE-LIVE-WINDOW-THINKCENTRE-2026-12-02`, полный SHA задания, кандидата `29b3a5f223474be995aad90dc5e554e20623b728`, SHA помощника `de73ebb3e29d925f599223e02f115ec3de586d29`, SHA-256 бандла и архива, ОС, исходы `PIN`, `CONTRACTS`, `PREP`, `WINDOW`, `APPLY`, `ROLLBACK`, `RUNTIME_API`, `COMPARE=NOT_RUN` и факт согласования окна. Для пропуска указать причину. Отдельно указать наблюдённые контрольный HTTPS и статус служб. Публиковать только агрегаты и обезличенные причины. Снимки, секреты, данные сессии, архивы и журналы оставить у исполнителя.
