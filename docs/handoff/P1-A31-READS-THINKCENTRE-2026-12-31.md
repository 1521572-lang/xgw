# P1 · Чтение состояния панели и данные одного шага watchdog

**Flash · задание `p1-a31-reads-2026-12-31-071472cf`.** Проверьте A31-P1.2 по [критериям аудита](https://github.com/1521572-lang/xgw/blob/8bc9b21a6b4089cb8712f4e84e3675d34babbe4c/docs/plans/MECHANISMS-2026-12-31.md). [Волна Android](https://github.com/1521572-lang/xgw/blob/9e4e843b67730c198aa42876749c30f09b58d713/docs/reports/p0-a31-android-2026-12-31-7e48111c.md) остановилась на отсутствии SDK, JDK и трёх архивов. У этой независимой проверки три входа из Git. Принятые проверки Android сохраняют свой результат. Окно Android откроется после появления локального комплекта.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в одноразовую VM и обратно, управление VM. Сеть выключена с подготовки. Готовый образ Ubuntu 24.04 для Python/Qt. Все проверки внутри гостя обычным пользователем с временным XGW_ROOT. Используйте только подмены CLI, временную SQLite и loopback. Никаких реальных команд VPN, подключения Tailscale, установки, CI, доступа к телефону, рабочему шлюзу или запросов во внешнюю сеть. Исключите любые изменения кандидата, хоста и инструментов. Не снимайте ограничения времени выполнения. При утрате изоляции или целостности остановитесь. При отсутствии инструмента укажите BLOCKED и закончите независимые фазы. Один отчёт при любом исходе.

| Данные | Значение |
|---|---|
| Кандидат | `071472cf0f94203e264b7ef0f201a4662603921c` |
| Родитель · Android | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| Волна 1 | `c0c2a53cc964197d3ad1db2bad1719ec3de3b640` |
| Основа · main | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` |
| База интеграции | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Ref | `refs/heads/codex/a31-reads-20261231` |
| SHA-256 бандла | `dfee8fae0e9895618c6d5dcd0dda69c215eeaf98d94bfd97a09a7a380dae871a` |
| SHA-256 candidate.tar | `9c7e07ca5e8273701d2e240efb5b5ceca54a00c02c7bc537ee812abb81e2e737` |
| SHA-256 parent.tar | `f75d81cce535234c642aad53ba479189a6891120d7828eee4b6fc4d54e128daf` |
| SHA-256 files · 8 путей | `a76fa082346ff6de9a3b74823e07b2cf859aba7e419f05e483c3d050f597d5bd` |
| SHA-256 sources.sha256 · 63 строк | `de414c49287a67cc8fd972e1c6bf8a0f239481f587af315f9becd7cd63236c7e` |
| SHA-256 inputs.sha256 · 3 строки | `33fc461537259c522f716d5d327a9ab83d95eb3ceb0e0ab5e9c740a31cabab5e` |
| SHA-256 environment.txt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |

## A. Привязка на ThinkCentre

Задайте TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC начала. Одна сессия Bash в рабочей копии Git. Все создаваемые файлы в новом временном каталоге.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${TASK_SHA:?} =~ ^[a-f0-9]{40}$ && ${TASK_SHA256:?} =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=071472cf0f94203e264b7ef0f201a4662603921c
parent=7e48111c6db91672cbf7bc45e98efbfb5cf418af
first=c0c2a53cc964197d3ad1db2bad1719ec3de3b640
base=8bc9b21a6b4089cb8712f4e84e3675d34babbe4c
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/a31-reads-20261231
card=docs/handoff/P1-A31-READS-THINKCENTRE-2026-12-31.md
bundle=docs/handoff/artifacts/xgw-p1-a31-reads.bundle
previous=9e4e843b67730c198aa42876749c30f09b58d713
prior_task=289b1e64080f4a9270e0cc942499e58f170c96c0
pin=$(mktemp -d /var/tmp/xgw-a31.XXXXXXXX)
input="$pin/input"
mkdir -m 700 "$input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$first" "$base" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-a31-reads-2026-12-31-071472cf' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
test "$(git rev-parse "$task^")" = "$previous"
test "$(git rev-parse "$task^^")" = "d5fd4102de8901d3f2193191e070f44cf7dc191a"
test "$(git rev-parse "$task^^^")" = "$prior_task"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$parent^")" = "$first"
test "$(git rev-parse "$first^")" = "$base"
test "$(git rev-parse "$base^")" = "$target"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/a31-android-20261231' 'refs/heads/codex/a31-wave1-20261231' \
    refs/heads/main refs/heads/integration/proton-ui-20261211 refs/heads/docs/thinkcentre-updates >"$pin/refs"
printf '%s\t%s\n' "$code" "$ref" '7e48111c6db91672cbf7bc45e98efbfb5cf418af' 'refs/heads/codex/a31-android-20261231' \
    "$first" 'refs/heads/codex/a31-wave1-20261231' \
    "$base" refs/heads/main "$target" refs/heads/integration/proton-ui-20261211 \
    "$docs" refs/heads/docs/thinkcentre-updates >"$pin/expected"
LC_ALL=C sort "$pin/refs" >"$pin/remote.sorted"
LC_ALL=C sort "$pin/expected" | cmp - "$pin/remote.sorted"
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' dfee8fae0e9895618c6d5dcd0dda69c215eeaf98d94bfd97a09a7a380dae871a "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git diff --exit-code "$target" "$base" -- README.md config.example.toml pyproject.toml src packaging vpn_ui third_party
git diff --exit-code "$parent" "$code" -- android packaging .github config.example.toml pyproject.toml
git diff --exit-code "$parent" "$code" -- src ':!src/xgw/daemon.py' ':!src/xgw/managed.py' \
    ':!src/xgw/store.py' ':!src/xgw/watch/panel.py' ':!src/xgw/watch/status.py'
git diff --name-only "$parent" "$code" >"$input/files"
test "$(wc -l <"$input/files")" = 8
git -c tar.umask=0002 archive --format=tar "$code" >"$input/candidate.tar"
git -c tar.umask=0002 archive --format=tar "$parent" >"$input/parent.tar"
git rev-list --left-right --count "$parent...$code" >"$pin/ancestry.txt"
git rev-list --left-right --count "$first...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$base...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$target...$code" >>"$pin/ancestry.txt"
printf '0\t1\n0\t2\n0\t3\n0\t4\n' | cmp - "$pin/ancestry.txt"
cat >"$input/sources.sha256" <<'SOURCES'
ab4dca7f757a2222ce2ffac47334c3df43449c1e2347ac59ec3e5106c42b4b64  candidate/src/xgw/daemon.py
9ac94ff907f83cac9e40b4dd57143f953dce7196b570e87c3a77bda1b0c34536  candidate/src/xgw/managed.py
da917af2dd840697082810dc2a77280ade74dc190060bbad748e3cbc5f18c83f  candidate/src/xgw/store.py
90e8b6541864b0b41bb3b1f6f9e67952319a7745d2cd28c3b1fc845ed9cd83eb  candidate/src/xgw/watch/panel.py
8de7f84cc1d4e329d1e5c84a26073ce030dc4e77a13e941ca371ea7f7314d51b  candidate/src/xgw/watch/status.py
42d46c64f84bc2905f840ac925c3b250c00a62ae24bfbf1d4addb75ec31b7c8d  candidate/tests/test_appapi.py
0cf78ac38b9ef5731b8666341b3741d7c1fd3ece2cd47e990469b62947207f31  candidate/tests/test_daemon.py
f6ebaff0eb752a171c2ac02c8cce39cc31b25e1e2e358b209ff17eb8824818f6  candidate/tests/test_tailscale_t2.py
5a06c511a5e1a9f1b8d70be945c0e98e4a522d06363fb94e5459ec2e8929385d  candidate/.github/workflows/unit.yml
01650716db98b7e1268d2a8f3899cecc230691de828eca1ecad806cb8f81ac96  candidate/AGENTS.md
b5770137c932923e0868ff480350524263c83fda5a472b955c0d1e8df4a4706f  candidate/docs/helpers/acceptance_test_gate.py
4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  candidate/docs/helpers/noble_qt_environment.sh
51cfeaee04f877c145e018fd1e6472f895cb11e47a7da83edf39319e73f61534  candidate/docs/helpers/release_ci_summary.py
bea981f365c5b51911f92afe82b1e67c0d083f28c2c2dfad738634811b3ca462  candidate/pyproject.toml
d951e6e8d7f7b032692abf9551e653f656171e751f3dfc058101b04653fc813b  candidate/src/xgw/cli.py
384302c72c54eddeee57384b773b42479a8e90f3b06fbc03b44d56634ccf7d02  candidate/src/xgw/config.py
5cc08eff02ba78a597d5269a6988254d67eab41ac50732d703df7fb4881af785  candidate/src/xgw/engine.py
b596fef0043bbcdaca729ad6b7c5f337474d10c2fe830fed9907eec2d35572de  candidate/src/xgw/generator/builder.py
c0afbda50ca5d6d679923f6bab50b7f4677aae5e3d47cfcf2a1fc0093df472e9  candidate/src/xgw/model.py
4199e8fba534c0307568e55ba0b6948b72716debb72adc852785f7d9fe893006  candidate/src/xgw/paths.py
2c30f3730b9b1a86b5acf3ec9f8cb0845e866392230a2237988a30d3aff6cb40  candidate/src/xgw/pin.py
d70c90e0883c2f123084d07f8da367b9ae95037678d03645643f190dfe4965c6  candidate/src/xgw/tailscale.py
be64e7a6ae366b6aada3b4560a76d01600c6a21269385027ddb325b70163a0e2  candidate/src/xgw/watch/appapi.py
cb8fb0361d3c4f50ba79a0fe737f739a890d23909acb4c57abfc8e254d9b3f54  candidate/src/xgw/watch/panel_read_http.py
9ea4cf0bd787a912664255138241ab34064f91416b10c058af877d37584e7497  candidate/src/xgw/watch/panel_status_runtime.py
0ac772bb0c890e8447a2a031b65a76c2e24a7ab81c3a7005f8e276a4298d4eda  candidate/src/xgw/watch/scan.py
d00dd7fa13b10514536decf3554562219aa366055e8a7ee300fdbc3e27c6f75e  candidate/src/xgw/watch/speed.py
2271c546034b313fa27cbd1a16e844c61640f4ad08e4c7ba303e4ea5c9aeef4a  candidate/src/xgw/watch/standalone.py
f2a6bd8aee348026d90c7e6e1ee68d04692faf0b1867f0ec6ef5560b139a60d4  candidate/src/xgw/watch/states.py
01ba87019f6b7bb545f919b3ef9b9e42c88d53cfd062aa5474412de002191207  candidate/src/xgw/watch/status_snapshot.py
0073006a7fbe2070283eab340721ce4cf936cb330d139e062bb4aabd160cbf78  candidate/src/xgw/xraycore/api.py
47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  candidate/tests/conftest.py
698273f3411ae5b80677fed3dd3faf86a3d29a9faaa84e01a1ba46ee3e514eb5  candidate/tests/fake_tailscale.py
57d5fd064c99696ea11281a973c26b5ef11adb9b3b1bcb8d3a2dcf53576b84b1  candidate/tests/links.py
7da683297b156e0e3e436792da3b7cc7e8a7caead401717118244e8922ca9918  candidate/tests/requirements-ci.txt
90f08c7de822cfcaf96e333935359524d2d2981ae74cf42d334117314f823f30  candidate/tests/run_unit_ci.sh
99254b97a93f09f9efed42e7dcd36561162459bf6b90a121639515ec954fa1ea  candidate/tests/test_daemon_main.py
35abed79a58b6ff14ff2d5b834d990e940e1c826c142625e7212aa8d9c26bfa7  candidate/tests/test_managed.py
aa25431df2431a544af8d0f0980ede2c4280fe7f4646e288101d79b5cc64e14d  candidate/tests/test_nfqws2.py
8eb2e2bd877a36350661acf17497ec561d9b04030e776c1d70fdb148dfa617a4  candidate/tests/test_panel.py
f30a23659e2aeebd19d0a7dfc0cf618731d66835f76b613c0184673fd3a47e72  candidate/tests/test_panel_reads_web.cjs
3349149bc72a42ae9ce7555d0cd5e19665229b37d7a35c4673d1123c16d3483f  candidate/tests/test_path_diversity.py
10d8a1eaa82b61bdd2297ee6f7d58e182b9e214bd4b98b158499c4c697055413  candidate/tests/test_speed.py
ebe3e672fd8b63be5bc543fe0be07116c595b24fb6f0099620e9f85c70b38463  candidate/tests/test_store.py
cae5cce3a34433a109f3d00ead4c996e1980d393aee9959a70d8c67bc13aebd2  candidate/tests/test_tailscale.py
158be42049460ad43b03b54616b31ff0557db49b296089e0a77a5bd554c71adb  candidate/tests/test_xray_restart_sections.py
b50bfae43476d2b9fc8f5ec99eeaf01d95293a6793df60796b273bf5d09fa7e8  candidate/tests/test_zapret2_web_refresh.cjs
b225a69834672f78a757bbfa5bb46ac1a7e5991a28d186b961a6ff64ec4f74c1  parent/src/xgw/daemon.py
8a32ef6f7930a2420d69b04e3e6482720c555925fd93f87e011f64e75857daaf  parent/src/xgw/managed.py
64211149b5c18588ed7ac35880afdacd33e55ab05fd858a73d951a9ff5cdf777  parent/src/xgw/store.py
24b8ff035c70881710e47d95df77d8c15a2eecf05c01942d18819de7cb71a27c  parent/src/xgw/watch/panel.py
58ad8c7c33fc5430bd636cf6a38fb21aa72a363b8eda0398359b899cd2cffe8c  parent/src/xgw/watch/status.py
b5bbefdc9972e2ba6a907115be0cfb6dc332c969734a705cad597a2f0cfd8c86  parent/tests/test_appapi.py
62805bcde03ae18d88d0657833e5e8d626dc7b3ba50c3718aac311e77d382645  parent/tests/test_daemon.py
a09e30c6cd4c35ef59fea7285e46b2dfde2e81c06fb95fe83ea40d72ad607bf0  parent/tests/test_tailscale_t2.py
cf5a6d75db8af7b3609a8c5b7d2cccee0ff8573ec58155731bf93b9d9ff13eaa  parent/docs/plans/MECHANISMS-2026-12-31.md
24b87fcf35fb86e6296e804e4f5e10cc8bd059a5c8b88270f49fe079798dad5d  parent/docs/handoff/NEXT_STEP.md
0b353ae3cb5191a43cd346c0ccb4faf17001e6c4fdd974a60de8362c11c7baf4  parent/docs/plans/ROADMAP.md
cc6734969c402791109661e2a030eb6b57f53945f1cbfd0312559ea17512aa06  parent/docs/plans/STATUS-INDEX.md
7d1bf249b416771ee2e61d49a735acc251e4fc7663f6b5a198cf1c5d9ed76dcf  previous-report/docs/reports/p0-a31-android-2026-12-31-7e48111c.md
55c2deb6c5c6832f4df12af0f383236ab0b9b603afcf8ade72ba0123feeca8af  previous-report/docs/reports/p0-a31-android-2026-12-31-7e48111c.json
921cbe9d9ca4660a8b3d45731761ef5f75ba2e7f96920d98f7ce68df6404369d  previous-task/docs/handoff/P0-A31-ANDROID-THINKCENTRE-2026-12-31.md
34151bccdd8ef272c97417930eab13881dab2067c0598831040467618c257fdd  previous-task/docs/handoff/artifacts/xgw-p0-a31-android.bundle
SOURCES
cat >"$input/inputs.sha256" <<'INPUTS'
9c7e07ca5e8273701d2e240efb5b5ceca54a00c02c7bc537ee812abb81e2e737  candidate.tar
f75d81cce535234c642aad53ba479189a6891120d7828eee4b6fc4d54e128daf  parent.tar
a76fa082346ff6de9a3b74823e07b2cf859aba7e419f05e483c3d050f597d5bd  files
INPUTS
printf '%s  %s\n' de414c49287a67cc8fd972e1c6bf8a0f239481f587af315f9becd7cd63236c7e "$input/sources.sha256" \
    33fc461537259c522f716d5d327a9ab83d95eb3ceb0e0ab5e9c740a31cabab5e "$input/inputs.sha256" | sha256sum --strict -c -
test "$(wc -l <"$input/sources.sha256")" = 63
while read -r hash path; do
    case "$path" in
        candidate/*) commit=$code ;;
        parent/*) commit=$parent ;;
        previous-report/*) commit=$previous ;;
        previous-task/*) commit=$prior_task ;;
        *) exit 1 ;;
    esac
    git show "$commit:${path#*/}" | sha256sum | grep -Fx "$hash  -" >/dev/null
done <"$input/sources.sha256"
printf '%s\n' PIN=PASS SOURCES=PASS
~~~

## B. Передача

Скопируйте только `candidate.tar`, `parent.tar`, `files`, `inputs.sha256`, `sources.sha256` на входной носитель. На хосте выполните `(cd "$input" && sha256sum --strict -c inputs.sha256)` и повторите сверку в госте. Обе ведомости сверяются с ТЗ. Носитель входов подключите только для чтения. Для результатов используйте отдельный пустой том. Зафиксируйте UTC, SHA-256 исходного образа и идентификатор окружения, отсутствие адаптера с подготовки и срок отключения. Выберите готовый проверенный Python/Qt образ из отчёта 9e4e843b. В этом проходе используются синтетические данные. Оставьте Android, подключение устройств и живые маршруты для отдельных окон.

## C. Изолированные проверки

Задайте XGW_INPUT_DIR и XGW_RESULT_DIR по точкам монтирования. Сохраните коды возврата каждой фазы. Не используйте исходники из другого checkout. В фазах LINT и WEB отсутствие инструмента в готовой VM означает BLOCKED. Если отсутствует часть зависимостей общего набора, выполните доступные целевые проверки. Никаких загрузок.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo && "$(uname -m)" = x86_64 ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw && ! -e /etc/xgw && ! -e /var/lib/xgw ]]
pin=$(mktemp -d /var/tmp/xgw-a31.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-a31-reads-2026-12-31-071472cf"
mkdir -m 700 "$out" "$pin"/{candidate,parent,home,tmp,runtime,assets}
input=$XGW_INPUT_DIR
test_py="$HOME/dns-env/bin/python"
[[ -x "$test_py" ]]
printf '%s  %s\n' de414c49287a67cc8fd972e1c6bf8a0f239481f587af315f9becd7cd63236c7e "$input/sources.sha256" \
    33fc461537259c522f716d5d327a9ab83d95eb3ceb0e0ab5e9c740a31cabab5e "$input/inputs.sha256" | sha256sum --strict -c -
(cd "$input" && sha256sum --strict -c inputs.sha256)
tar -xf "$input/candidate.tar" -C "$pin/candidate"
tar -xf "$input/parent.tar" -C "$pin/parent"
(cd "$pin" && head -n 59 "$input/sources.sha256" | sha256sum --strict -c -)
cd "$pin/candidate"
bash docs/helpers/noble_qt_environment.sh "$test_py" >"$out/environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$out/environment.txt" | sha256sum --strict -c -
export HOME="$pin/home" TMPDIR="$pin/tmp" XDG_RUNTIME_DIR="$pin/runtime" XGW_ROOT="$pin/root"
export PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen
export PYTHONDONTWRITEBYTECODE=1 LANG=C.UTF-8
export PATH="$(dirname "$test_py"):/usr/bin:/bin"
unset XGW_XRAY_BIN XGW_SINGBOX_BIN XGW_REGEN_GOLDEN XRAY_LOCATION_ASSET
ulimit -c 0
printf 'ENVIRONMENT=PASS\n' >"$out/phases"
phase() {
    local label=$1 rc=0
    shift
    "$@" >"$out/$label.log" 2>&1 || rc=$?
    printf '%s RC=%d\n' "$label" "$rc" >>"$out/phases"
}
phase LINT ruff check --no-cache src vpn_ui tests
phase LINT_DIFF ruff check --no-cache src/xgw/daemon.py \
    src/xgw/managed.py \
    src/xgw/store.py \
    src/xgw/watch/panel.py \
    src/xgw/watch/status.py \
    tests/test_appapi.py \
    tests/test_daemon.py \
    tests/test_tailscale_t2.py
phase WEB_READS node tests/test_panel_reads_web.cjs
phase WEB_REFRESH node tests/test_zapret2_web_refresh.cjs
phase FOCUS "$test_py" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --junitxml="$out/focus.xml" --basetemp="$pin/pytest-focus" \
    tests/test_daemon.py::test_watchdog_wakes_at_pool_region_deadline \
    tests/test_daemon.py::test_one_scan_query_and_speed_snapshot_for_both_publications \
    tests/test_daemon.py::test_tick_refreshes_written_rows_and_expires_scans_without_another_query \
    tests/test_daemon.py::test_balancer_observation_is_shared_only_until_a_pin_or_the_next_tick \
    tests/test_daemon.py::test_fresh_health_is_published_before_optional_work_without_faking_new_observation \
    tests/test_appapi.py::test_get_state_cannot_move_the_public_phone_endpoint \
    tests/test_tailscale_t2.py::test_renamed_gateway_keeps_the_panel_on_its_new_name \
    tests/test_tailscale_t2.py::test_rename_keeps_disabled_services_off_and_preserves_a_newer_edit \
    tests/test_tailscale_t2.py::test_stopped_sync_does_not_commit_a_late_tailnet_reply
phase REGRESSION "$test_py" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --junitxml="$out/regression.xml" --basetemp="$pin/pytest-regression" \
    tests/test_appapi.py \
    tests/test_daemon.py \
    tests/test_tailscale_t2.py \
    tests/test_daemon_main.py \
    tests/test_managed.py \
    tests/test_panel.py \
    tests/test_path_diversity.py \
    tests/test_speed.py \
    tests/test_store.py \
    tests/test_tailscale.py
cat >"$pin/counts.py" <<'PROBE'
import os
import sqlite3
import tempfile
from unittest.mock import patch

import test_daemon as harness

original = sqlite3.connect
counts = []


def observe(statement):
    normalized = " ".join(statement.upper().split())
    if normalized == "SELECT * FROM SCANS" and counts:
        counts[-1] += 1


def traced(*args, **kwargs):
    conn = original(*args, **kwargs)
    conn.set_trace_callback(observe)
    return conn


with tempfile.TemporaryDirectory(dir=os.environ["TMPDIR"]) as home:
    os.environ["XGW_ROOT"] = home
    paths = harness.Paths.from_env()
    paths.ensure()
    cfg = harness.Config()
    cfg.filters.max_members = 2
    cfg.filters.exclude_regex = ""
    cfg.dns.bootstrap = []
    cfg.speed.sticky = False
    cfg.speed.unlimited_hours = cfg.speed.limited_hours = 0
    daemon = harness.Harness(cfg, paths)
    try:
        harness._started(daemon)
        with patch.object(sqlite3, "connect", traced):
            for _ in range(2):
                counts.append(0)
                daemon.store.conn.set_trace_callback(observe)
                daemon.tick()
                daemon.store.conn.set_trace_callback(None)
                assert daemon.status()["watchdog"]["phase"] == "complete"
    finally:
        daemon.store.close()
print("SCAN_SELECT_COUNTS", counts)
assert counts == [1, 1]
PROBE
phase COUNTS "$test_py" -B "$pin/counts.py"
phase UNIT bash tests/run_unit_ci.sh "$test_py" "$out/unit"
if [[ -s "$out/unit/junit.xml" && -s "$out/unit/coverage.xml" ]]; then
    phase SUMMARY "$test_py" -B -m docs.helpers.release_ci_summary "$out/unit"
else
    printf '%s\n' SUMMARY=BLOCKED >>"$out/phases"
fi
test "$(ls /sys/class/net)" = lo
(cd "$out" && find . -type f ! -name SHA256SUMS -print0 | LC_ALL=C sort -z | \
    xargs -0 sha256sum >SHA256SUMS)
(cd "$out" && sha256sum --strict -c SHA256SUMS)
~~~


## D. Что подтвердить

Каждый пункт требует наблюдения в госте и ссылки на тест. Обе публикации статуса намеренны. Во время необязательных проверок панель должна видеть свежий результат проверки связи.

| ID | Критерий A31-P1.2 |
|---|---|
| READ | Два GET /api/state с принудительно устаревшей карточкой при смене имени в фиктивном CLI. Для Serve и Funnel байты panel.json идентичны исходным и событие демона сброшено. До синхронизации разрешён ранее сохранённый Host. |
| SYNC | Отдельный фоновый проход обновляет имя активного сервиса. Старый Host отклоняется, новый работает. Поздний ответ после остановки, параллельное отключение или новая правка сохраняют более свежие настройки. Отключённые сервисы остаются выключенными. |
| SQL | На двух обычных шагах зафиксируйте счётчики обращений к Store.scans и get_meta("speed") для каждого шага. Нужно по одному чтению каждого с учётом публикаций и повторов. Приведите также фактическое число SELECT из scans через sqlite3.set_trace_callback в отдельном проходе синтетической фикстуры. В отчёт идут только числа. |
| FRESH | Сохранение и удаление меняют результат в том же шаге. Длинный шаг учитывает истечение срока скана и исключение узла на время смены профиля. При обновлении скорости и подмене инвентаря видны свежие данные. После исключения и на следующем шаге снимок очищен. |
| BALANCER | Повторный запрос выбора, включая пустой ответ, обращается к _selected и к API один раз до смены закрепления. После pin требуется новое чтение. Отказ API на следующем шаге и последующее восстановление отражаются сразу. |
| WATCHDOG | Промежуточный status.json имеет фазу checks, итоговый complete. Отметка наблюдения общая. При отсутствии финальной записи из-за ошибки остаётся последнее подтверждённое наблюдение. |

Для COUNTS запуск выполняется в госте на отдельной фикстуре. Запросы сохраняются только в виде счётчиков. Предусмотрены два обычных шага после начальной сборки. Значения должны быть [1, 1]. Приведите число SQL-запросов рядом с наблюдениями FOCUS.

В FOCUS нужны 9 разных nodeid без отказов и пропусков. Подтвердите полный сбор 10 файлов REGRESSION по JUnit. Повторы FOCUS, REGRESSION и UNIT не складывайте. WEB_READS ожидает 46 и WEB_REFRESH 13 успешных сценариев. Для UNIT используйте все семь групп, укажите число прошедших, причины пропусков и точные числители и знаменатели покрытия строк и ветвлений. Для SUMMARY требуется 9/9. Отразите отдельно достижение ориентиров 85 % строк и 80 % ветвей. LINT_DIFF разделяет замечания восьми путей и общие замечания LINT. Если в готовом образе отсутствует ruff, запишите обе фазы BLOCKED. Для диагноза отказа запишите точное имя теста и первое существенное расхождение.

## E. Публикация

После завершения работы в госте сверить ведомость, выключить VM и подтвердить остановку. На хосте проверить SHA перенесённых данных. Исключить сырые журналы, JUnit, конфигурации, пользовательские пути, домены и адреса. Публиковать только `docs/reports/p1-a31-reads-2026-12-31-071472cf.md` и `docs/reports/p1-a31-reads-2026-12-31-071472cf.json` одним коммитом с `[skip ci]` в docs/thinkcentre-updates без force и без изменения других документов.

Запишите UTC начала и конца, job_id, task_sha, task_sha256, candidate_sha, parent, first, base, target, bundle_ref, bundle_sha256, docs_head, previous_report и обе суммы предыдущего отчёта. Обе версии отчёта должны совпадать по решениям, числам и привязкам. Для фаз PIN, SOURCES, INPUTS, ENVIRONMENT, LINT, LINT_DIFF, WEB_READS, WEB_REFRESH, FOCUS, COUNTS, REGRESSION, UNIT, SUMMARY, CONTRACT, SHUTDOWN и OVERALL укажите фактические коды, статусы, причины, счётчики и отдельные исходы шести строк D. Сохраните changed_files и ancestry.txt в порядке 0/1, 0/2, 0/3, 0/4. В JSON включите inputs.files по трём именам, inputs.sources_sha256, inputs.inputs_sha256 и artifact_hashes для всех файлов, SHA256SUMS, ancestry.txt, двух входных ведомостей и подтверждения выключения. Повторите полные SHA в MD. Укажите порядок строк SHA256SUMS, включая префикс ./ при его наличии. Отсутствующие данные обозначьте null. Сеть и изменение образа опишите отдельно с начала подготовки.

PASS требует успеха всех обязательных фаз и шести критериев. FAIL для воспроизводимого дефекта. BLOCKED для отсутствующей предпосылки, включая недоступный ruff. При смешанном результате отдайте приоритет подтверждённой ошибке. Опишите незавершённое и точную причину. Следующий кандидат получает своё ТЗ.

Зафиксируйте DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false. Установку R6 и переход на другой кандидат согласовывают отдельно.
