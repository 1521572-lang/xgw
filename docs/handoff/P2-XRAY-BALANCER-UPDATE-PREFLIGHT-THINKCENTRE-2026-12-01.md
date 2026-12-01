# ThinkCentre · предпроверка обновления XGW с JSON балансировщика

Кандидат `b508a1b8` прошёл на ThinkCentre интеграцию с Xray v26.10.21 и v26.11.9. Проверка готовности сравнивает его с установленным `affb5990` и подтверждает обновление и возврат файлов в приватном префиксе. [Отчёт по балансировщику](https://github.com/1521572-lang/xgw/blob/d3ea9675c9fd529770f6b41564f72cbb23aebc07/docs/reports/2026-12-01T011030Z_p2-xray-balancer-json.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `b508a1b8e255a9af0d0515879bf337a3f8db9f2d` |
| Установленная база | `affb5990d70cc68c2c8f139ef1f8f7ac5545a912` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/xray-balancer-json-20261201` |
| SHA-256 бандла | `9ddc873e39c3a1a44e21fdb95c163b7068194d3ceff1fed26ca0ca0b7af8e137` |

[Бандл кандидата](https://github.com/1521572-lang/xgw/blob/1ede0cb2e44da5d644d9a27032e9100f53caaff8/docs/handoff/artifacts/xgw-xray-balancer-json.bundle) · [Отчёт установки базы](https://github.com/1521572-lang/xgw/blob/7d58c40c0cbf5e2177f81318edb2a5def4d62f0a/docs/reports/2026-12-01T000022Z_p0-zapret2-install-window.md)

DeepSeek Harness выполняет доступные фазы на ThinkCentre с Ubuntu 24.04 LTS от обычной учётной записи в приватном клоне. На рабочем шлюзе выполняются чтение установленных файлов, юнитов и полей служб. Пробный файловый переход выполняется в новом приватном префиксе. Установка на шлюзе, перезапуск и откат рабочего кода требуют согласованного окна.

1. Задай `D` как абсолютный путь к новому приватному каталогу. Сверь SHA-256 и `git bundle verify`, импортируй закреплённый ref и проверь SHA `FETCH_HEAD` и его родителя. Извлеки полные деревья через `git archive` в `$D/baseline` и `$D/candidate` соответственно. Запиши исход `PIN`.
2. Сравни `ActiveState`, `SubState`, `InvocationID`, `ExecMainStartTimestampMonotonic` и `NRestarts` для `xgw`, `xgw-xray` и `xgw-singbox` до и после. Публикуй только агрегат `HOST_FIELDS=MATCH`, `DIFFER` или `UNAVAILABLE`.
3. Сформируй эталоны штатным `stage_sources`. `PAYLOAD=PASS` требует 627 путей в обоих манифестах и единственного отличия `xraycore/api.py`.

~~~bash
umask 077
cat >"$D/check.py" <<'PY'
from pathlib import Path
import json
import runpy
import subprocess
import sys

from docs.helpers import install_code_readiness as check
from xgw.config import Config
from xgw.install import Installer, UNIT_FILES
from xgw.paths import Paths
from xgw.zapret2_bundle import RELATIVE

mode, work = sys.argv[1], Path(sys.argv[2]).resolve(strict=True)
old, new = work / "staged-baseline", work / "staged-candidate"
expected_change = Path("opt/xgw/lib/xgw/xraycore/api.py")

if mode == "stage":
    for label, destination in (("baseline", old), ("candidate", new)):
        source = work / label
        build = runpy.run_path(str(source / "packaging/build_release.py"))
        build["stage_sources"](source, destination)
    before, after = check.manifest(old), check.manifest(new)
    assert before.keys() == after.keys() and len(after) == 627
    changed = {path for path in after if before[path] != after[path]}
    assert changed == {expected_change}
    print(json.dumps({"phase": "PAYLOAD", "paths": len(after), "changed": 1}))
elif mode == "installed":
    view = check.readiness(old, new, Path("/"))
    units = check.registered_units(new, Path("/"), list(UNIT_FILES))
    print(json.dumps({"phase": "INSTALLED", **view,
                      "units_expected": units["expected"], "units_matched": units["matched"]}))
    if not (view["state"] == "BASELINE" and view["changed"] == 1 and view["code_only"]
            and view["matched_baseline"] == view["expected"] == 627
            and units["expected"] == units["matched"]):
        raise SystemExit(1)
elif mode == "switch":
    stage = Path(sys.argv[3]).resolve(strict=True)
    if stage not in (old, new):
        raise SystemExit("unexpected staged source directory")
    paths = Paths(root=work / "prefix")
    if not paths.root.is_dir() or paths.root.is_symlink() or paths.root.resolve() != paths.root:
        raise SystemExit("private prefix required")

    def compile_stage(argv, *, timeout):
        target = paths.lib_dir / "xgw"
        pending = target.with_name("xgw.new")
        assert argv == [sys.executable, "-I", "-m", "compileall", "-q",
                        "-s", str(pending), "-p", str(target), str(pending)]
        subprocess.run(argv, timeout=timeout, check=True)

    Installer(Config(), paths, runner=compile_stage, source_root=stage, out=lambda _: None)._code()
    expected = "BASELINE" if stage == old else "CANDIDATE"
    view = check.readiness(old, new, paths.root)
    assert view["state"] == expected and view["code_only"] and view["changed"] == 1
    assert view["expected"] == 627 and not any(view[key] for key in ("missing", "extra", "drift"))
    launcher = subprocess.check_output([sys.executable, str(paths.launcher), "--version"],
                                       text=True, timeout=10)
    assert "0.2.0" in launcher
    assert paths.config_file.read_bytes() == b"# fixture\n"
    assert (paths.opt / RELATIVE / "bundle.json").read_bytes() == b"private fixture\n"
    print(json.dumps({"phase": "PRIVATE_SWITCH", "state": expected, "paths": view["expected"]}))
else:
    raise SystemExit("unknown phase")
PY
(
    cd "$D/candidate" || exit 2
    env PYTHONPATH=.:src python3 -B -P "$D/check.py" stage "$D"
)
~~~

4. Сверь рабочие файлы в пределах доступных прав чтения. `INSTALLED=PASS` требует состояния `BASELINE`, 627 совпадений, отсутствия прерванной установки и совпадения всех заявленных юнитов. При расхождении укажи только статус и числа, при отказе чтения — `BLOCKED_ACCESS`.

~~~bash
(
    cd "$D/candidate" || exit 2
    env PYTHONPATH=.:src timeout -k 2s 60s python3 -B -P "$D/check.py" installed "$D"
)
~~~

5. Проверь переход `BASELINE → CANDIDATE → BASELINE` в приватном префиксе. На каждом шаге манифесты и запуск launcher с `--version` должны пройти, а фикстуры конфигурации и `bundle.json` сохраниться. `PRIVATE_SWITCH=PASS` относится к файловому переходу в этом префиксе.

~~~bash
(
set -euo pipefail
umask 077
mkdir -p "$D/prefix/etc/xgw" "$D/prefix/opt/xgw/zapret2/1.0.7"
printf '# fixture\n' >"$D/prefix/etc/xgw/config.toml"
printf 'private fixture\n' >"$D/prefix/opt/xgw/zapret2/1.0.7/bundle.json"
for label in baseline candidate baseline; do
    staged="$D/staged-$label"
    env PYTHONPATH="$staged/src:$D/candidate" \
        python3 -B -P "$D/check.py" switch "$D" "$staged"
done
)
~~~

6. Выполни контракты установщика, чтения состояния и сокета. Для отдельного окружения pytest задай `XGW_TEST_PYTHON` абсолютным путём к его Python.

~~~bash
(
set -euo pipefail
umask 077
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
cd "$D/candidate"
mkdir -p "$D/home" "$D/tmp" "$D/run"
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$D/home" TMPDIR="$D/tmp" \
    XDG_RUNTIME_DIR="$D/run" XGW_ROOT="$D/test-root" PYTHONPATH=.:src:tests \
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 5s 12m "$TEST_PY" -B -P -m pytest \
    -o addopts= -p no:cacheprovider -q -rs --tb=short --basetemp "$D/pytest" \
    --junitxml="$D/contracts.xml" tests/test_install.py tests/test_install_code_readiness.py \
    tests/test_install_code_live.py tests/test_install_code_runtime.py tests/test_runtime.py \
    tests/test_api_socket.py
)
~~~

Фазы префикса, контрактов и чтения служб выполняются независимо, если нужные входы доступны. При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p2-xray-balancer-update-preflight.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, `PIN`, `PAYLOAD`, `INSTALLED`, `PRIVATE_SWITCH`, `CONTRACTS` и `HOST_FIELDS`. Для контрактов укажи число прошедших, пропусков и код выхода. Приватные файлы и снимки остаются у исполнителя.

`xgw-acceptance-v1` не содержит этой проверки рабочего префикса. Один Markdown допустим для текущего ручного прогона. Для автоматического запуска нужна регистрация фазы на ThinkCentre.
