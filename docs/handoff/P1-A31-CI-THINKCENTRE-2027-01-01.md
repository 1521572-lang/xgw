# P1 · Проверка CI, порогов покрытия и SHA-256 архива

**Flash · задание `p1-a31-ci-2027-01-01-c77d96f1`.** Проверьте [A31-P1.4](https://github.com/1521572-lang/xgw/blob/8bc9b21a6b4089cb8712f4e84e3675d34babbe4c/docs/plans/MECHANISMS-2026-12-31.md) после [приёмки A31-P1.2](https://github.com/1521572-lang/xgw/blob/f3ad3e24230202c7a27d69f7beb7c1c0f6f35775/docs/reports/p1-a31-reads-fix-2027-01-01-06f661de.md). Задача объединяет проверку кода в автономной VM и один запуск GitHub Actions для этого же коммита. Обязательные этапы CI включают Ruff, обе проверки Node и семь групп Python/Qt. Верификатор архива должен сверить соседний файл .sha256 до обращения к GitHub CLI. Проверки подписи используют подмену subprocess. Отдельный выпуск и публикация архива не входят в этот проход.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в одноразовую VM и обратно, управление VM. Сеть выключена с подготовки. Готовый образ Ubuntu 24.04 для Python/Qt. Все проверки внутри гостя обычным пользователем с временным XGW_ROOT. Используйте только подмены CLI, временную SQLite и loopback. В госте исключите внешнюю сеть, установку и запуск CI. На ThinkCentre исключите доступ к устройствам, рабочему шлюзу, VPN и Tailscale. Для удалённой проверки используйте только GitHub Actions по разделу E вне гостя. Исключите любые изменения кандидата, хоста и инструментов. Не снимайте ограничения времени выполнения. При утрате изоляции или целостности остановитесь. При отсутствии инструмента укажите BLOCKED и закончите независимые фазы. Один отчёт при любом исходе.

| Данные | Значение |
|---|---|
| Кандидат | `c77d96f12ec1a8c1a1d9b95b15cfa009187b12e5` |
| Родитель · Исправления | `06f661de6f1ca6ba8780c9b37f51ce3033ac53bf` |
| Панель | `071472cf0f94203e264b7ef0f201a4662603921c` |
| Android | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| Волна 1 | `c0c2a53cc964197d3ad1db2bad1719ec3de3b640` |
| Основа · main | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` |
| База интеграции | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Ref | `refs/heads/codex/a31-ci-20270101` |
| SHA-256 бандла | `5f3c805d45bc718e6649c7413e39851819d2a410a0f6114adec2ac1426535f90` |
| SHA-256 candidate.tar | `d621d4e14da3919221d21a07a8a9d8546913f1a310b9d630324f54c82859b295` |
| SHA-256 parent.tar | `2a764822c55df758cc359ac37d14a1d72563745566cded08d1d9a4100ba4e1fe` |
| SHA-256 files · 8 путей | `e56ea0a9cc77f0c8ae18b12c951ad0e7bd9ef9730bdf2019f066d0478ee31249` |
| SHA-256 sources.sha256 · 61 строка | `3b50121ab4b80e891175070d70637fc5fb12695866781dea1dcaf2dc5cdf55b1` |
| SHA-256 inputs.sha256 · 3 строки | `a659b75628022a3951d45581925e0edfdfedd95e1c22a0adc77809133eff97f7` |
| SHA-256 environment.txt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |

## A. Привязка на ThinkCentre

Задайте TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC начала. Одна сессия Bash в рабочей копии Git. Все создаваемые файлы в новом временном каталоге.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${TASK_SHA:?} =~ ^[a-f0-9]{40}$ && ${TASK_SHA256:?} =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=c77d96f12ec1a8c1a1d9b95b15cfa009187b12e5
parent=06f661de6f1ca6ba8780c9b37f51ce3033ac53bf
reads=071472cf0f94203e264b7ef0f201a4662603921c
android=7e48111c6db91672cbf7bc45e98efbfb5cf418af
first=c0c2a53cc964197d3ad1db2bad1719ec3de3b640
base=8bc9b21a6b4089cb8712f4e84e3675d34babbe4c
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/a31-ci-20270101
card=docs/handoff/P1-A31-CI-THINKCENTRE-2027-01-01.md
bundle=docs/handoff/artifacts/xgw-p1-a31-ci.bundle
previous=f3ad3e24230202c7a27d69f7beb7c1c0f6f35775
prior_task=3ceb17aa0ba1b80cc4b5628179c73239fddfa8ab
pin=$(mktemp -d /var/tmp/xgw-a31.XXXXXXXX)
input="$pin/input"
mkdir -m 700 "$input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$reads" "$android" "$first" "$base" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-a31-ci-2027-01-01-c77d96f1' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
test "$(git rev-parse "$task^")" = "$previous"
test "$(git rev-parse "$task^^")" = "695d14e5a0783a01b5aec55595eb1b79e3928d75"
test "$(git rev-parse "$task^^^")" = "$prior_task"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$parent^")" = "$reads"
test "$(git rev-parse "$reads^")" = "$android"
test "$(git rev-parse "$android^")" = "$first"
test "$(git rev-parse "$first^")" = "$base"
test "$(git rev-parse "$base^")" = "$target"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/a31-reads-fix-20270101' 'refs/heads/codex/a31-reads-20261231' 'refs/heads/codex/a31-android-20261231' 'refs/heads/codex/a31-wave1-20261231' \
    refs/heads/main refs/heads/integration/proton-ui-20261211 refs/heads/docs/thinkcentre-updates >"$pin/refs"
printf '%s\t%s\n' "$code" "$ref" "$parent" 'refs/heads/codex/a31-reads-fix-20270101' \
    "$reads" 'refs/heads/codex/a31-reads-20261231' \
    "$android" 'refs/heads/codex/a31-android-20261231' \
    "$first" 'refs/heads/codex/a31-wave1-20261231' \
    "$base" refs/heads/main "$target" refs/heads/integration/proton-ui-20261211 \
    "$docs" refs/heads/docs/thinkcentre-updates >"$pin/expected"
LC_ALL=C sort "$pin/refs" >"$pin/remote.sorted"
LC_ALL=C sort "$pin/expected" | cmp - "$pin/remote.sorted"
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 5f3c805d45bc718e6649c7413e39851819d2a410a0f6114adec2ac1426535f90 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git diff --exit-code "$target" "$base" -- README.md config.example.toml pyproject.toml src packaging vpn_ui third_party
git diff --exit-code "$parent" "$code" -- android src vpn_ui third_party config.example.toml pyproject.toml
git diff --exit-code "$parent" "$code" -- .github ':!.github/workflows/unit.yml'
git diff --exit-code "$parent" "$code" -- packaging ':!packaging/verify_release.py' ':!packaging/README.md'
git diff --name-only "$parent" "$code" >"$input/files"
test "$(wc -l <"$input/files")" = 8
git -c tar.umask=0002 archive --format=tar "$code" >"$input/candidate.tar"
git -c tar.umask=0002 archive --format=tar "$parent" >"$input/parent.tar"
git rev-list --left-right --count "$parent...$code" >"$pin/ancestry.txt"
git rev-list --left-right --count "$reads...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$android...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$first...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$base...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$target...$code" >>"$pin/ancestry.txt"
printf '0\t1\n0\t2\n0\t3\n0\t4\n0\t5\n0\t6\n' | cmp - "$pin/ancestry.txt"
cat >"$input/sources.sha256" <<'SOURCES'
667dfac07917fc904e5b95f46bf45c5f35d87a8f9f0ed1db163549d0d19a8f0a  candidate/.github/workflows/unit.yml
0c38025b9aa57aac3a0a50ca35149c3e39c7ee4c8c264ec62053cd483f7e6f0d  candidate/docs/helpers/acceptance_test_gate.py
e2259cb3ca5843655b5ee79931dd0fb3ea5eb60313cdb7678d82456569a32d0b  candidate/packaging/README.md
a985076b66881c7de1ae26c1b0da2acc44d1ef6bd464f4734ecf9f061cbfe74e  candidate/packaging/verify_release.py
716b1ed0bd6f4170d6604cd25849af36a3b77e549024f4bbf2cc986fb6fb5768  candidate/tests/requirements-ci.txt
faa033e9f1dece7078e8950dd1a53751bc3738261f244cc23f352e3d69603942  candidate/tests/run_unit_ci.sh
9da366d9f5fb4ac9f959e1bf1806747b715721d71b073629a82e95e3b58cc328  candidate/tests/test_acceptance_gate.py
15f5a8281d7a43a63ea152a25517a1ea0f5e11fab26de374c53fc664155d670c  candidate/tests/test_release_provenance.py
01650716db98b7e1268d2a8f3899cecc230691de828eca1ecad806cb8f81ac96  candidate/AGENTS.md
4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  candidate/docs/helpers/noble_qt_environment.sh
51cfeaee04f877c145e018fd1e6472f895cb11e47a7da83edf39319e73f61534  candidate/docs/helpers/release_ci_summary.py
bea981f365c5b51911f92afe82b1e67c0d083f28c2c2dfad738634811b3ca462  candidate/pyproject.toml
0b895353f8ea777cd0bed0b04db2f230fc91c87ca52083b1d6da4d80d056b8ed  candidate/.github/workflows/linux-release-provenance.yml
0b700c892719e303d9bdef6a2eb2a430e7e5d9b23603ad6838171d7b9c0e4e26  candidate/packaging/build_release.py
c4c2334a4efa21759b1d796bb9dad91e7691ac527f1a8a61e6b471e2049c3043  candidate/packaging/release-files.txt
fa1a9b9e1a0001b8576e051263da61e4087f6ad6fef6fc515b4442735ba09656  candidate/packaging/install.sh
ddbaa85795431f7df83e83630b055ef0af0695b9a3a8185505990669386a6369  candidate/src/xgw/gui/proton-files.txt
ba7367458f18343e5574bf8d6781e4fa6a4c4be48f5b443bd6ec35d3bb1ae70b  candidate/src/xgw/zapret2_bundle.py
47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  candidate/tests/conftest.py
8dfb073284d9e7ed3814591fd5095c93d5068ac3b029ba48566fbb35018590a7  candidate/tests/test_build_release.py
0cf98723ddbbcddaec2e96e8c5b7c9ffd4ab53bd385ff7296b87d7760d65348c  candidate/tests/test_release_ci_summary.py
f30a23659e2aeebd19d0a7dfc0cf618731d66835f76b613c0184673fd3a47e72  candidate/tests/test_panel_reads_web.cjs
b50bfae43476d2b9fc8f5ec99eeaf01d95293a6793df60796b273bf5d09fa7e8  candidate/tests/test_zapret2_web_refresh.cjs
10e71421837123325b637f4beb14c3185bd206d14554e59b901b2389253eaf83  candidate/tests/test_gui_poll.py
500966e749743511fda312cbb4563a4bdb593f834797c3d0c36ff53620354686  candidate/tests/test_gui_qt.py
37bde6ae29fb49481a3a8cf12fcff54fadef3510866751b24f19f6c75c13cb61  candidate/tests/test_vpn_ui_dashboard.py
253e7e236c51db212d646ce20072c015e8166c3ccd68348f9c5dd35d11dc2e5b  candidate/tests/test_vpn_ui_map_visibility.py
ad7c327cfb4c1d012820f283e988afcfce761b8745fc8241f50cede32c1ed0a1  candidate/tests/test_vpn_ui_sidebar.py
92341d4db197883aaaca4343247ca1b52d865b80dca305c509456a0e68cdf048  candidate/tests/test_vpn_ui_window.py
1b725238d1154e66efd80702876787f34166ceb8d845df08284fd4e1b35780f9  candidate/tests/test_usage.py
f89a94bd21c7bb8f5765b02f2833bc70267864680dbaa11da3c3afbb3a09d49a  candidate/tests/test_daemon.py
01498a8e0bd3c76927a031ea6f197a27c6dfe6e04d62124ac50a63d34d0c3ddf  candidate/tests/test_freepool_diary_window.py
e17feb31d9fc5572664f2bddf01f22a3e3f408cc30a22230d014013b330c518b  candidate/tests/test_freepool_diary_collect.py
8eb2e2bd877a36350661acf17497ec561d9b04030e776c1d70fdb148dfa617a4  candidate/tests/test_panel.py
c08a0c36bcab699e2b9eb564a53a21d1cebd7c1c290f106f4750add241c72715  candidate/tests/test_zapret2_panel.py
90e8b6541864b0b41bb3b1f6f9e67952319a7745d2cd28c3b1fc845ed9cd83eb  candidate/src/xgw/watch/panel.py
cb8fb0361d3c4f50ba79a0fe737f739a890d23909acb4c57abfc8e254d9b3f54  candidate/src/xgw/watch/panel_read_http.py
9ea4cf0bd787a912664255138241ab34064f91416b10c058af877d37584e7497  candidate/src/xgw/watch/panel_status_runtime.py
be64e7a6ae366b6aada3b4560a76d01600c6a21269385027ddb325b70163a0e2  candidate/src/xgw/watch/appapi.py
57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657  candidate/src/xgw/ui/app.js
334992a7f984836c5005d14b3c260e151773f9b8648619703cac33fe8c6b4a50  candidate/src/xgw/ui/zapret2.js
cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2  candidate/src/xgw/ui/index.html
00f0eb21b52a96037c98e28693c3d058addfa60d0b09fa440a80815227d7419b  candidate/src/xgw/ui/zapret2.html
82798d469ddd85385dd652be5acf97a77def508985f17496652cec76a6acd733  candidate/src/xgw/gui/bundle.py
6653e0a6212c8da2b5be04b89df13016d24a3e708881364dc7a7df2d0de88ddf  candidate/third_party/zapret2/UPSTREAM.json
5a06c511a5e1a9f1b8d70be945c0e98e4a522d06363fb94e5459ec2e8929385d  parent/.github/workflows/unit.yml
b5770137c932923e0868ff480350524263c83fda5a472b955c0d1e8df4a4706f  parent/docs/helpers/acceptance_test_gate.py
7d140c29e602b0e522743f794451d8e1b10e7a0919093297c2de6b53c6f92f30  parent/packaging/README.md
ef8b1203de5d4cc36202cd146e4bc447b266e83341fc6ad8b65edb56da84a49b  parent/packaging/verify_release.py
7da683297b156e0e3e436792da3b7cc7e8a7caead401717118244e8922ca9918  parent/tests/requirements-ci.txt
90f08c7de822cfcaf96e333935359524d2d2981ae74cf42d334117314f823f30  parent/tests/run_unit_ci.sh
6e882a04c5a8ebeb46766ef69b8f8250097baf6c677cf2ca005d24044b2385a6  parent/tests/test_acceptance_gate.py
70877610d5ef476af41b1a283bc153246eb41edcd7e943a9c9f853bee4033192  parent/tests/test_release_provenance.py
cf5a6d75db8af7b3609a8c5b7d2cccee0ff8573ec58155731bf93b9d9ff13eaa  parent/docs/plans/MECHANISMS-2026-12-31.md
24b87fcf35fb86e6296e804e4f5e10cc8bd059a5c8b88270f49fe079798dad5d  parent/docs/handoff/NEXT_STEP.md
0b353ae3cb5191a43cd346c0ccb4faf17001e6c4fdd974a60de8362c11c7baf4  parent/docs/plans/ROADMAP.md
cc6734969c402791109661e2a030eb6b57f53945f1cbfd0312559ea17512aa06  parent/docs/plans/STATUS-INDEX.md
a70a90b21d31a8146bafe98e2d37ae1dfd93a2aefa423ae615db119446b74f12  previous-report/docs/reports/p1-a31-reads-fix-2027-01-01-06f661de.md
8fd173ffc6998de37c02241b0469bbd2cca75c784200a0ebf72b82d3bddb7c15  previous-report/docs/reports/p1-a31-reads-fix-2027-01-01-06f661de.json
a1eaf57be9267280fcd22f66fbd070ef51a81fb2c9a0d5b865f0f6a9daf9d2dd  previous-task/docs/handoff/P1-A31-READS-FIX-THINKCENTRE-2027-01-01.md
576e3d24974c5124f4014376f6f49404373a25ae691ca5824764236f174ffd12  previous-task/docs/handoff/artifacts/xgw-p1-a31-reads-fix.bundle
SOURCES
cat >"$input/inputs.sha256" <<'INPUTS'
d621d4e14da3919221d21a07a8a9d8546913f1a310b9d630324f54c82859b295  candidate.tar
2a764822c55df758cc359ac37d14a1d72563745566cded08d1d9a4100ba4e1fe  parent.tar
e56ea0a9cc77f0c8ae18b12c951ad0e7bd9ef9730bdf2019f066d0478ee31249  files
INPUTS
printf '%s  %s\n' 3b50121ab4b80e891175070d70637fc5fb12695866781dea1dcaf2dc5cdf55b1 "$input/sources.sha256" \
    a659b75628022a3951d45581925e0edfdfedd95e1c22a0adc77809133eff97f7 "$input/inputs.sha256" | sha256sum --strict -c -
test "$(wc -l <"$input/sources.sha256")" = 61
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

Скопируйте только `candidate.tar`, `parent.tar`, `files`, `inputs.sha256`, `sources.sha256` на входной носитель. На хосте выполните `(cd "$input" && sha256sum --strict -c inputs.sha256)` и повторите сверку в госте. Обе ведомости сверяются с ТЗ. Носитель входов подключите только для чтения. Для результатов используйте отдельный пустой том. Зафиксируйте UTC, SHA-256 исходного образа и идентификатор окружения, отсутствие адаптера с подготовки и срок отключения. Используйте проверенный образ Python/Qt из отчёта f3ad3e24 с SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b`. Задайте предел работы VM в три часа с учётом прошлого прогона за 1 ч 45 мин. При достижении предела остановите VM и отметьте незавершённые фазы. В этом проходе используются синтетические данные. Оставьте Android, подключение устройств и живые маршруты для отдельных окон.

## C. Изолированные проверки

Задайте XGW_INPUT_DIR и XGW_RESULT_DIR по точкам монтирования. Сохраните коды возврата каждой фазы. Не используйте исходники из другого checkout. Если в готовой VM нет Ruff или Node, соответствующие фазы отметьте BLOCKED. Для CI проверьте наличие Ruff 0.17.5 в удалённом запуске отдельно. Если отсутствует часть зависимостей общего набора, выполните доступные целевые проверки. Никаких загрузок.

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
out="$XGW_RESULT_DIR/p1-a31-ci-2027-01-01-c77d96f1"
mkdir -m 700 "$out" "$pin"/{candidate,parent,home,tmp,runtime,assets}
input=$XGW_INPUT_DIR
test_py="$HOME/dns-env/bin/python"
[[ -x "$test_py" ]]
printf '%s  %s\n' 3b50121ab4b80e891175070d70637fc5fb12695866781dea1dcaf2dc5cdf55b1 "$input/sources.sha256" \
    a659b75628022a3951d45581925e0edfdfedd95e1c22a0adc77809133eff97f7 "$input/inputs.sha256" | sha256sum --strict -c -
(cd "$input" && sha256sum --strict -c inputs.sha256)
tar -xf "$input/candidate.tar" -C "$pin/candidate"
tar -xf "$input/parent.tar" -C "$pin/parent"
(cd "$pin" && head -n 57 "$input/sources.sha256" | sha256sum --strict -c -)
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
phase LINT_DIFF ruff check --no-cache docs/helpers/acceptance_test_gate.py \
    packaging/verify_release.py tests/test_acceptance_gate.py tests/test_release_provenance.py
phase WEB_READS node tests/test_panel_reads_web.cjs
phase WEB_REFRESH node tests/test_zapret2_web_refresh.cjs
phase FOCUS "$test_py" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --junitxml="$out/focus.xml" --basetemp="$pin/pytest-focus" \
    tests/test_acceptance_gate.py tests/test_release_provenance.py tests/test_release_ci_summary.py
phase REGRESSION "$test_py" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --junitxml="$out/regression.xml" --basetemp="$pin/pytest-regression" \
    tests/test_build_release.py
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

## D. Критерии A31-P1.4

Укажите результат каждой строки и фактические данные. В FOCUS ожидаются 47 отдельных случаев в трёх файлах. Для REGRESSION укажите количество случаев из test_build_release.py. Этот модуль проверяет упаковку на временных файлах с подменой компилятора. Не запускайте сборку за пределами теста. Повторные прохождения в UNIT не суммируйте с FOCUS и REGRESSION.

| ID | Проверка |
|---|---|
| SHA | В test_release_provenance.py подтвердите корректную пару, имя с пробелами и двоичный формат sha256sum. Семь отказов должны завершиться с кодом 1 до вызова gh. Проверьте отсутствие файла, пустую запись, неверный хеш, чужое имя, лишнюю строку, неверный символ и изменённый архив. |
| SLSA | После успешной сверки SHA остаются проверки коммита, ref, издателя, workflow и ID репозитория. Подтвердите обычный и автономный режимы с подменой gh, отказ при неверных параметрах, отрицательном ответе CLI и чужом ID. |
| COVERAGE | Проверьте оба точных порога 85 % строк и 80 % ветвей. При 84999/100000 строк или 79999/100000 ветвей результат отрицательный даже при округлении до порога. Отдельно проверьте одновременное нарушение. Сравните с абсолютными числами из coverage.xml после объединения семи групп. |
| WEB | Оба файла Node обязательны. Ожидаются 46/46 и 13/13. Отдельно укажите версию Node, число отказов и пропусков. |
| CI | Подтвердите запуск unit.yml на полном SHA кандидата. В GitHub Actions обязательны Ruff 0.17.5 с проверкой src, vpn_ui и tests, два вызова Node, UNIT с порогами покрытия и выгрузка отчётов. |

Для UNIT укажите число прошедших, причины пропусков, отказы и ошибки по семи группам. Приведите числители и знаменатели обеих метрик. Для SUMMARY требуется 9/9. Сверьте коды UNIT и SUMMARY независимо. Даже при нарушении порога должны сохраниться JUnit и coverage.xml. Если Ruff недоступен в VM, укажите обе локальные фазы LINT и LINT_DIFF как BLOCKED. При ошибке запишите первое существенное расхождение, точное имя теста или путь и правило Ruff. Отделите замечания в изменённых файлах от остальных.

## E. GitHub Actions

Только Flash. После остановки VM сверяйте CI через GitHub с доступом к Actions в репозитории. Используйте существующий запуск для указанного SHA, если он уже есть. При отсутствии запуска и наличии прав вызовите только unit.yml через workflow_dispatch один раз. Хостовые проверки ограничены Git, сверкой SHA и переносом результатов. Для Actions используйте интерфейс GitHub или подключённый GitHub CLI вне гостя. Не меняйте права, настройки, ветки или секреты.

~~~bash
repo=1521572-lang/xgw
branch=codex/a31-ci-20270101
code=c77d96f12ec1a8c1a1d9b95b15cfa009187b12e5
gh run list -R "$repo" --workflow unit.yml --branch "$branch" --commit "$code" \
    --json databaseId,headSha,event,status,conclusion,url
~~~

Если список пуст, ещё раз сверьте вершину ветки с `$code`. Только при совпадении и доступном workflow запустите

~~~bash
gh workflow run unit.yml -R "$repo" --ref "$branch"
~~~

Дождитесь результата. В случае неоднозначного ответа проверьте список повторно без повторной отправки. Для найденного запуска укажите его числовой ID в RUN_ID и сверьте сведения.

~~~bash
gh run view "$RUN_ID" -R "$repo" --json headSha,headBranch,workflowName,event,status,conclusion,url,jobs
~~~

Запишите ID, ссылку, полный headSha, событие, время, версии инструментов, результат каждого этапа и наличие артефакта xgw-unit-results. Для покрытия укажите опубликованные счётчики строк и ветвей. Если запуск недоступен, отметьте CI=BLOCKED и причину. Если в Actions воспроизводится отказ, приложите обезличенный диагноз. Укажите число замечаний Ruff по правилам и файлам, если они есть. Сохраните локальные результаты в любом случае. [GitHub CLI](https://cli.github.com/manual/gh_workflow_run) · [Список запусков](https://cli.github.com/manual/gh_run_list)

## F. Публикация

После завершения работы в госте сверить ведомость, выключить VM и подтвердить остановку. На хосте проверить SHA перенесённых данных. Исключить сырые журналы, JUnit, конфигурации, пользовательские пути, домены и адреса. Публиковать только `docs/reports/p1-a31-ci-2027-01-01-c77d96f1.md` и `docs/reports/p1-a31-ci-2027-01-01-c77d96f1.json` одним коммитом с `[skip ci]` в docs/thinkcentre-updates без force и без изменения других документов.

Запишите UTC начала и конца, job_id, task_sha, task_sha256, candidate_sha, parent, reads, android, first, base, target, bundle_ref, bundle_sha256, docs_head, previous_report и обе суммы предыдущего отчёта. Обе версии отчёта должны совпадать по решениям, числам и привязкам. Для фаз PIN, SOURCES, INPUTS, ENVIRONMENT, LINT, LINT_DIFF, WEB_READS, WEB_REFRESH, FOCUS, REGRESSION, UNIT, SUMMARY, CONTRACT, SHUTDOWN, CI и OVERALL укажите фактические коды, статусы, причины, счётчики и отдельные исходы пяти строк D. Сохраните changed_files и ancestry.txt в порядке 0/1, 0/2, 0/3, 0/4, 0/5, 0/6. В JSON включите inputs.files по трём именам, inputs.sources_sha256, inputs.inputs_sha256 и artifact_hashes для всех файлов, SHA256SUMS, ancestry.txt, двух входных ведомостей и подтверждения выключения. Повторите полные SHA в MD. Укажите порядок строк SHA256SUMS, включая префикс ./ при его наличии. В поле ci укажите данные из раздела E. При недоступном CI укажите причину и null для отсутствующих данных. Отсутствующие значения в остальных полях также обозначьте null. Сеть и изменение образа опишите отдельно с начала подготовки.

PASS требует успеха всех обязательных фаз и пяти критериев. Укажите отдельный итог VM и результат GitHub Actions. Отсутствие Ruff в VM фиксируется независимо от CI. Для Ruff обязательна успешная проверка в Actions. FAIL для воспроизводимого дефекта. BLOCKED для недоступной обязательной фазы, включая отсутствие доступа к GitHub Actions. При смешанном результате отдайте приоритет подтверждённой ошибке. Опишите незавершённое и точную причину. Следующий кандидат получает своё ТЗ.

Зафиксируйте DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false. Установку R6 и переход на другой кандидат согласовывают отдельно.
