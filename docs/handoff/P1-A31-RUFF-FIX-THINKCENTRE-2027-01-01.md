# P1 · Проверка трёх исправлений Ruff и CI A31-P1.4

**Flash · задание `p1-a31-ruff-fix-2027-01-01-88c6569f`.** Проверьте [A31-P1.4](https://github.com/1521572-lang/xgw/blob/8bc9b21a6b4089cb8712f4e84e3675d34babbe4c/docs/plans/MECHANISMS-2026-12-31.md) по [отчёту](https://github.com/1521572-lang/xgw/blob/36410f79751a4bb406b5c892d323fc952fadf9b0/docs/reports/p1-a31-ruff-2027-01-01-dff423ce.md) и [запуску 53112278390](https://github.com/1521572-lang/xgw/actions/runs/53112278390). В VM прошли все функциональные фазы. В Actions остались два I001 в `src/xgw/diag.py:13:1` и `tests/test_fragment.py:8:1`. В `vpn_ui/xgw/window.py:119:9` появился SIM102. Сверьте порядок импортов и единое условие закрытия подсказки. Требуется чистый Ruff на всём дереве, проверка поведения Qt и полный результат unit.yml.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в одноразовую VM и обратно, управление VM. Сеть выключена с подготовки. Готовый образ Ubuntu 24.04 для Python/Qt. Все проверки внутри гостя обычным пользователем с временным XGW_ROOT. Используйте только подмены CLI, временную SQLite и loopback. В госте исключите внешнюю сеть, установку и запуск CI. На ThinkCentre исключите доступ к устройствам, рабочему шлюзу, VPN и Tailscale. Для удалённой проверки используйте только GitHub Actions по разделу E вне гостя. Исключите любые изменения кандидата, хоста и инструментов. Не снимайте ограничения времени выполнения. При утрате изоляции или целостности остановитесь. При отсутствии инструмента укажите BLOCKED и закончите независимые фазы. Один отчёт при любом исходе.

| Данные | Значение |
|---|---|
| Кандидат | `88c6569f6d673c1a05b81a88452dd84287fb481f` |
| Родитель · Ruff | `dff423ce5174162f87b7d5c1a11f3628862491a5` |
| Первый CI | `c77d96f12ec1a8c1a1d9b95b15cfa009187b12e5` |
| Исправления A31-P1.2 | `06f661de6f1ca6ba8780c9b37f51ce3033ac53bf` |
| Панель | `071472cf0f94203e264b7ef0f201a4662603921c` |
| Android | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| Волна 1 | `c0c2a53cc964197d3ad1db2bad1719ec3de3b640` |
| Основа · main | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` |
| База интеграции | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Ref | `refs/heads/codex/a31-ruff-fix-20270101` |
| SHA-256 бандла | `b1c09f1ff3dfbbd4d5dfa968a45b7acb2d85abafac5e7464251331b9846194b8` |
| SHA-256 candidate.tar | `08dcd40ac652f93c0a0f3640e371ccce03c8c7ec9ebca5e2410cb6eb626e1df4` |
| SHA-256 parent.tar | `d041fd912075a99f4cee39338993675d30df78d2b721119c2c92b5ab6026cc41` |
| SHA-256 files · 3 пути | `bbfa0d6c5dc93629cccc043dba7a1ce4e5cb21ee07a1372284c2f6001da13ad8` |
| SHA-256 sources.sha256 · 62 строки | `d038a1730851e0bc3da09a62f67b4dd2dcc617f1c5c019ddf6fd576bbe080283` |
| SHA-256 inputs.sha256 · 3 строки | `4fe46d4bad5edb340c4fd1f99ac364808486c60d73eb1cb67c9175bff855f275` |
| SHA-256 environment.txt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |

## A. Привязка на ThinkCentre

Задайте TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC начала. Одна сессия Bash в рабочей копии Git. Все создаваемые файлы в новом временном каталоге.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${TASK_SHA:?} =~ ^[a-f0-9]{40}$ && ${TASK_SHA256:?} =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=88c6569f6d673c1a05b81a88452dd84287fb481f
parent=dff423ce5174162f87b7d5c1a11f3628862491a5
ci=c77d96f12ec1a8c1a1d9b95b15cfa009187b12e5
fix=06f661de6f1ca6ba8780c9b37f51ce3033ac53bf
reads=071472cf0f94203e264b7ef0f201a4662603921c
android=7e48111c6db91672cbf7bc45e98efbfb5cf418af
first=c0c2a53cc964197d3ad1db2bad1719ec3de3b640
base=8bc9b21a6b4089cb8712f4e84e3675d34babbe4c
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/a31-ruff-fix-20270101
card=docs/handoff/P1-A31-RUFF-FIX-THINKCENTRE-2027-01-01.md
bundle=docs/handoff/artifacts/xgw-p1-a31-ruff-fix.bundle
previous=36410f79751a4bb406b5c892d323fc952fadf9b0
prior_task=1031859213b38be99ec043d990292c58d30b38bc
pin=$(mktemp -d /var/tmp/xgw-a31.XXXXXXXX)
input="$pin/input"
mkdir -m 700 "$input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$ci" "$fix" "$reads" "$android" "$first" "$base" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-a31-ruff-fix-2027-01-01-88c6569f' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
test "$(git rev-parse "$task^")" = "$previous"
git show "$prior_task:docs/handoff/P1-A31-RUFF-THINKCENTRE-2027-01-01.md" | sha256sum | grep -Fx '54f5e79467ba6ed96684b2e94e3c1405370b6058f9a71a8a4df5863910653a63  -'
test "$(git rev-parse "$task^^")" = "826e75301a489babe87cccf97a68d9cebe66b698"
test "$(git rev-parse "$task^^^")" = "$prior_task"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$parent^")" = "$ci"
test "$(git rev-parse "$ci^")" = "$fix"
test "$(git rev-parse "$fix^")" = "$reads"
test "$(git rev-parse "$reads^")" = "$android"
test "$(git rev-parse "$android^")" = "$first"
test "$(git rev-parse "$first^")" = "$base"
test "$(git rev-parse "$base^")" = "$target"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/a31-ruff-20270101' 'refs/heads/codex/a31-ci-20270101' 'refs/heads/codex/a31-reads-fix-20270101' 'refs/heads/codex/a31-reads-20261231' 'refs/heads/codex/a31-android-20261231' 'refs/heads/codex/a31-wave1-20261231' \
    refs/heads/main refs/heads/integration/proton-ui-20261211 refs/heads/docs/thinkcentre-updates >"$pin/refs"
printf '%s\t%s\n' "$code" "$ref" "$parent" 'refs/heads/codex/a31-ruff-20270101' "$ci" 'refs/heads/codex/a31-ci-20270101' \
    "$fix" 'refs/heads/codex/a31-reads-fix-20270101' \
    "$reads" 'refs/heads/codex/a31-reads-20261231' \
    "$android" 'refs/heads/codex/a31-android-20261231' \
    "$first" 'refs/heads/codex/a31-wave1-20261231' \
    "$base" refs/heads/main "$target" refs/heads/integration/proton-ui-20261211 \
    "$docs" refs/heads/docs/thinkcentre-updates >"$pin/expected"
LC_ALL=C sort "$pin/refs" >"$pin/remote.sorted"
LC_ALL=C sort "$pin/expected" | cmp - "$pin/remote.sorted"
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' b1c09f1ff3dfbbd4d5dfa968a45b7acb2d85abafac5e7464251331b9846194b8 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git diff --exit-code "$target" "$base" -- README.md config.example.toml pyproject.toml src packaging vpn_ui third_party
git diff --exit-code "$parent" "$code" -- .github android docs packaging third_party pyproject.toml
git diff --exit-code "$parent" "$code" -- tests/requirements-ci.txt tests/run_unit_ci.sh
git diff --name-only "$parent" "$code" >"$input/files"
test "$(wc -l <"$input/files")" = 3
printf '%s\n' src/xgw/diag.py tests/test_fragment.py vpn_ui/xgw/window.py | cmp - "$input/files"
git -c tar.umask=0002 archive --format=tar "$code" >"$input/candidate.tar"
git -c tar.umask=0002 archive --format=tar "$parent" >"$input/parent.tar"
git rev-list --left-right --count "$parent...$code" >"$pin/ancestry.txt"
git rev-list --left-right --count "$ci...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$fix...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$reads...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$android...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$first...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$base...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$target...$code" >>"$pin/ancestry.txt"
printf '0\t1\n0\t2\n0\t3\n0\t4\n0\t5\n0\t6\n0\t7\n0\t8\n' | cmp - "$pin/ancestry.txt"
cat >"$input/sources.sha256" <<'SOURCES'
c32967c3030fe0bfdbf87b0643ea90389a57e1d06126f4fc57b2c2a5de54bf8a  candidate/src/xgw/diag.py
4e1e46da3a6a6a51d689d6e6a0fcf708d8d786cb3fa7cc526b6f9df179ee5c7e  candidate/tests/test_fragment.py
5baea38fc398e683a3f9f52c9d02898d422d69c7e5d5257fa1cef49693143228  candidate/vpn_ui/xgw/window.py
866d0ff07bc8c2d269826b16de6d302ab15d1442e4213da13826cc8bb12eccbf  parent/src/xgw/diag.py
ad0fa0e324bca84ebbf332bbb5eb0825693bcc2a97b24e09a5844dfa3e0773ff  parent/tests/test_fragment.py
f37fd0542ba6ae0696547febd5cf1da677757e407f4d67421ac920c192ae5747  parent/vpn_ui/xgw/window.py
667dfac07917fc904e5b95f46bf45c5f35d87a8f9f0ed1db163549d0d19a8f0a  parent/.github/workflows/unit.yml
0c38025b9aa57aac3a0a50ca35149c3e39c7ee4c8c264ec62053cd483f7e6f0d  parent/docs/helpers/acceptance_test_gate.py
e2259cb3ca5843655b5ee79931dd0fb3ea5eb60313cdb7678d82456569a32d0b  parent/packaging/README.md
a985076b66881c7de1ae26c1b0da2acc44d1ef6bd464f4734ecf9f061cbfe74e  parent/packaging/verify_release.py
716b1ed0bd6f4170d6604cd25849af36a3b77e549024f4bbf2cc986fb6fb5768  parent/tests/requirements-ci.txt
faa033e9f1dece7078e8950dd1a53751bc3738261f244cc23f352e3d69603942  parent/tests/run_unit_ci.sh
9da366d9f5fb4ac9f959e1bf1806747b715721d71b073629a82e95e3b58cc328  parent/tests/test_acceptance_gate.py
01650716db98b7e1268d2a8f3899cecc230691de828eca1ecad806cb8f81ac96  parent/AGENTS.md
4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  parent/docs/helpers/noble_qt_environment.sh
51cfeaee04f877c145e018fd1e6472f895cb11e47a7da83edf39319e73f61534  parent/docs/helpers/release_ci_summary.py
bea981f365c5b51911f92afe82b1e67c0d083f28c2c2dfad738634811b3ca462  parent/pyproject.toml
0b895353f8ea777cd0bed0b04db2f230fc91c87ca52083b1d6da4d80d056b8ed  parent/.github/workflows/linux-release-provenance.yml
0b700c892719e303d9bdef6a2eb2a430e7e5d9b23603ad6838171d7b9c0e4e26  parent/packaging/build_release.py
c4c2334a4efa21759b1d796bb9dad91e7691ac527f1a8a61e6b471e2049c3043  parent/packaging/release-files.txt
fa1a9b9e1a0001b8576e051263da61e4087f6ad6fef6fc515b4442735ba09656  parent/packaging/install.sh
ddbaa85795431f7df83e83630b055ef0af0695b9a3a8185505990669386a6369  parent/src/xgw/gui/proton-files.txt
ba7367458f18343e5574bf8d6781e4fa6a4c4be48f5b443bd6ec35d3bb1ae70b  parent/src/xgw/zapret2_bundle.py
47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  parent/tests/conftest.py
8dfb073284d9e7ed3814591fd5095c93d5068ac3b029ba48566fbb35018590a7  parent/tests/test_build_release.py
f30a23659e2aeebd19d0a7dfc0cf618731d66835f76b613c0184673fd3a47e72  parent/tests/test_panel_reads_web.cjs
b50bfae43476d2b9fc8f5ec99eeaf01d95293a6793df60796b273bf5d09fa7e8  parent/tests/test_zapret2_web_refresh.cjs
500966e749743511fda312cbb4563a4bdb593f834797c3d0c36ff53620354686  parent/tests/test_gui_qt.py
92341d4db197883aaaca4343247ca1b52d865b80dca305c509456a0e68cdf048  parent/tests/test_vpn_ui_window.py
e17feb31d9fc5572664f2bddf01f22a3e3f408cc30a22230d014013b330c518b  parent/tests/test_freepool_diary_collect.py
8eb2e2bd877a36350661acf17497ec561d9b04030e776c1d70fdb148dfa617a4  parent/tests/test_panel.py
cb8fb0361d3c4f50ba79a0fe737f739a890d23909acb4c57abfc8e254d9b3f54  parent/src/xgw/watch/panel_read_http.py
be64e7a6ae366b6aada3b4560a76d01600c6a21269385027ddb325b70163a0e2  parent/src/xgw/watch/appapi.py
57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657  parent/src/xgw/ui/app.js
334992a7f984836c5005d14b3c260e151773f9b8648619703cac33fe8c6b4a50  parent/src/xgw/ui/zapret2.js
cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2  parent/src/xgw/ui/index.html
00f0eb21b52a96037c98e28693c3d058addfa60d0b09fa440a80815227d7419b  parent/src/xgw/ui/zapret2.html
82798d469ddd85385dd652be5acf97a77def508985f17496652cec76a6acd733  parent/src/xgw/gui/bundle.py
6653e0a6212c8da2b5be04b89df13016d24a3e708881364dc7a7df2d0de88ddf  parent/third_party/zapret2/UPSTREAM.json
cf5a6d75db8af7b3609a8c5b7d2cccee0ff8573ec58155731bf93b9d9ff13eaa  parent/docs/plans/MECHANISMS-2026-12-31.md
24b87fcf35fb86e6296e804e4f5e10cc8bd059a5c8b88270f49fe079798dad5d  parent/docs/handoff/NEXT_STEP.md
0b353ae3cb5191a43cd346c0ccb4faf17001e6c4fdd974a60de8362c11c7baf4  parent/docs/plans/ROADMAP.md
cc6734969c402791109661e2a030eb6b57f53945f1cbfd0312559ea17512aa06  parent/docs/plans/STATUS-INDEX.md
cb574ec9e79a0cade38c0943e12569508a468203845685f87506546fba563298  parent/tests/test_vpn_ui_dashboard.py
ef14cdd1bf9ab7f375f5607bfaa57f0eb91922c8c5d63a28f2fd13e999d3e6b8  parent/tests/test_diag.py
7825422c78ce0f7bf82c1b5e89a21097a39a8844a38d943dc033b40692589cf2  parent/tests/test_release_ci_summary.py
54ff4635d36770e38457d3b6731664b1b9e9326ef497364e952da5335fc55204  parent/tests/test_release_provenance.py
4b76e754ce34eb9ac2de98ce6e720b7daea8a2a46bfaf31c51d7a3fe56041b78  parent/tests/test_vpn_ui_map_visibility.py
55cd709ddf12e1fd1dd3b01613c0b5d6fc9201b8e132466bc3b7691a97b22662  parent/tests/test_cores.py
e5c1ba7207e964de5450785391535b25a3a620a24286f3a065868dbfd425ecf9  parent/tests/test_desync_event_socket.py
445a70e99bf0e121c3981baaf56ae1f4b31a42c2ad8c3e371025e497d106eef3  parent/tests/test_daemon.py
c99d01a5399e51931e77b910c607c1360ed3182c9b3563e669ce47642ef5c1c3  parent/tests/test_paths.py
0102cddd633c45eb933794eaf903f1c7462c45abf72912b73a61d7416eea69cd  parent/tests/test_panel_installed_trial.py
3e49221fab2cbb95b6400a61d481e028937e2b23a7f83c14b66ad3c1aa3a9cf9  parent/tests/test_release_archive_window_readiness.py
35c57d1e76e751555b695a515111c0e897e293facd382f9da5062b6a4c148990  parent/tests/test_xray_traffic_rpc.py
0462958d4da2d3d79f37bcaa8cc6187279632606ffefa1cb2acfdd28fcb87a8a  parent/tests/test_xray_transition.py
b29f69290eb4a6ec5e43439bced324ac2fa3e1659f5130b25b8f3249a26d30e6  parent/tests/test_t11_panel_login_check.py
dedb4b67f5d53f297b9fbba98741dc7caae63fa915571fbb7e39fc3cbc210a26  parent/tests/test_proton_code_backup.py
80f9f6b7006a1612c5f27be1071e5ca552c1ca817845327310badf8dbb42eb1b  previous-report/docs/reports/p1-a31-ruff-2027-01-01-dff423ce.md
af9a31d6d1dff1ecadebcc26319666c45492b345eeee0a24bcc9305559dfe7d0  previous-report/docs/reports/p1-a31-ruff-2027-01-01-dff423ce.json
54f5e79467ba6ed96684b2e94e3c1405370b6058f9a71a8a4df5863910653a63  previous-task/docs/handoff/P1-A31-RUFF-THINKCENTRE-2027-01-01.md
7c8d74f526dea969de9a86e2153a048a8e3c848e8a7659ca79229583d0d2a137  previous-task/docs/handoff/artifacts/xgw-p1-a31-ruff.bundle
SOURCES
cat >"$input/inputs.sha256" <<'INPUTS'
08dcd40ac652f93c0a0f3640e371ccce03c8c7ec9ebca5e2410cb6eb626e1df4  candidate.tar
d041fd912075a99f4cee39338993675d30df78d2b721119c2c92b5ab6026cc41  parent.tar
bbfa0d6c5dc93629cccc043dba7a1ce4e5cb21ee07a1372284c2f6001da13ad8  files
INPUTS
printf '%s  %s\n' d038a1730851e0bc3da09a62f67b4dd2dcc617f1c5c019ddf6fd576bbe080283 "$input/sources.sha256" \
    4fe46d4bad5edb340c4fd1f99ac364808486c60d73eb1cb67c9175bff855f275 "$input/inputs.sha256" | sha256sum --strict -c -
test "$(wc -l <"$input/sources.sha256")" = 62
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

Скопируйте только `candidate.tar`, `parent.tar`, `files`, `inputs.sha256`, `sources.sha256` на входной носитель. На хосте выполните `(cd "$input" && sha256sum --strict -c inputs.sha256)` и повторите сверку в госте. Обе ведомости сверяются с ТЗ. Носитель входов подключите только для чтения. Для результатов используйте отдельный пустой том. Зафиксируйте UTC, SHA-256 исходного образа и идентификатор окружения, отсутствие адаптера с подготовки и срок отключения. Используйте проверенный образ Python/Qt из отчёта 36410f79 с SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b`. Задайте предел работы VM в три часа с учётом прошлого прогона за 1 ч 22 мин. При достижении предела остановите VM и отметьте незавершённые фазы. В этом проходе используются синтетические данные. Оставьте Android, подключение устройств и живые маршруты для отдельных окон.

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
out="$XGW_RESULT_DIR/p1-a31-ruff-fix-2027-01-01-88c6569f"
mkdir -m 700 "$out" "$pin"/{candidate,parent,home,tmp,runtime,assets}
input=$XGW_INPUT_DIR
test_py="$HOME/dns-env/bin/python"
[[ -x "$test_py" ]]
printf '%s  %s\n' d038a1730851e0bc3da09a62f67b4dd2dcc617f1c5c019ddf6fd576bbe080283 "$input/sources.sha256" \
    4fe46d4bad5edb340c4fd1f99ac364808486c60d73eb1cb67c9175bff855f275 "$input/inputs.sha256" | sha256sum --strict -c -
(cd "$input" && sha256sum --strict -c inputs.sha256)
tar -xf "$input/candidate.tar" -C "$pin/candidate"
tar -xf "$input/parent.tar" -C "$pin/parent"
(cd "$pin" && head -n 58 "$input/sources.sha256" | sha256sum --strict -c -)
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
mapfile -t changed <"$input/files"
test "${#changed[@]}" = 3
phase LINT_DIFF ruff check --no-cache "${changed[@]}"
phase WEB_READS node tests/test_panel_reads_web.cjs
phase WEB_REFRESH node tests/test_zapret2_web_refresh.cjs
phase FOCUS "$test_py" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --junitxml="$out/focus.xml" --basetemp="$pin/pytest-focus" \
    tests/test_acceptance_gate.py tests/test_release_provenance.py tests/test_release_ci_summary.py
phase REGRESSION "$test_py" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --junitxml="$out/regression.xml" --basetemp="$pin/pytest-regression" \
    tests/test_build_release.py \
    tests/test_cores.py::test_withdrawn_installed_version_is_a_warning_with_a_notification \
    tests/test_diag.py::test_core_identity_checks_running_uid_and_all_capability_sets \
    tests/test_desync_event_socket.py::test_stalled_queue_event_survives_cursor_projection_without_a_healthy_sample \
    tests/test_daemon.py::test_stop_attempts_background_drain_and_store_close_after_an_early_error \
    tests/test_daemon.py::test_tick_refreshes_written_rows_and_expires_scans_without_another_query \
    tests/test_fragment.py::test_one_udp_path_rule_for_alternatives_and_direct_tcp_check \
    tests/test_paths.py::test_file_lock_caps_the_last_poll_at_the_remaining_budget \
    tests/test_panel_installed_trial.py::test_rollback_detects_an_unexpected_edit_before_stopping_xgw \
    tests/test_release_archive_window_readiness.py::test_unit_directive_changes_reports_unclassified_inputs \
    tests/test_xray_traffic_rpc.py::test_failure_falls_back_and_recovers_after_cooldown \
    tests/test_xray_transition.py::test_preflight_stops_while_a_transition_is_unsettled \
    tests/test_t11_panel_login_check.py \
    tests/test_proton_code_backup.py::test_capture_refuses_an_unexpected_installed_baseline \
    tests/test_vpn_ui_dashboard.py::test_f1_shows_focused_control_help \
    tests/test_vpn_ui_dashboard.py::test_gateway_metric_can_copy_from_keyboard \
    tests/test_vpn_ui_dashboard.py::test_f1_closes_help_when_geometry_or_content_changes \
    tests/test_vpn_ui_dashboard.py::test_f1_respects_settings_scroll_visibility \
    tests/test_vpn_ui_dashboard.py::test_f1_leaves_a_control_without_help_alone \
    tests/test_vpn_ui_dashboard.py::test_f1_tooltip_closes_when_focus_moves \
    tests/test_vpn_ui_dashboard.py::test_f1_tooltip_yields_to_mouse_help \
    tests/test_vpn_ui_window.py \
    tests/test_vpn_ui_map_visibility.py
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

Укажите результат каждой строки и фактические данные. В FOCUS ожидаются 47 отдельных случаев в трёх файлах. В REGRESSION ожидаются 83 случая в 16 файлах, в том числе 33 из test_build_release.py и 17 на подсказки и копирование метрик в test_vpn_ui_dashboard.py. Отдельно укажите результат по каждому файлу. Проверьте, что при наведении на элемент с подсказкой в том же окне подсказка F1 закрывается, а при пустом тексте остаётся. Смена текста у активного элемента закрывает подсказку, повторная установка того же текста сохраняет её. Проверьте прокрутку, уход фокуса, изменение размера и повторное открытие через F1. Сверьте диагностику прав процесса и правило выбора маршрута из списка C. Модуль test_build_release.py проверяет упаковку на временных файлах с подменой компилятора. Не запускайте сборку за пределами теста. Повторные прохождения в UNIT не суммируйте с FOCUS и REGRESSION.

| ID | Проверка |
|---|---|
| SHA | В test_release_provenance.py подтвердите корректную пару, имя с пробелами и двоичный формат sha256sum. Семь отказов должны завершиться с кодом 1 до вызова gh. Проверьте отсутствие файла, пустую запись, неверный хеш, чужое имя, лишнюю строку, неверный символ и изменённый архив. |
| SLSA | После успешной сверки SHA остаются проверки коммита, ref, издателя, workflow и ID репозитория. Подтвердите обычный и автономный режимы с подменой gh, отказ при неверных параметрах, отрицательном ответе CLI и чужом ID. |
| COVERAGE | Проверьте оба точных порога 85 % строк и 80 % ветвей. При 84999/100000 строк или 79999/100000 ветвей результат отрицательный даже при округлении до порога. Отдельно проверьте одновременное нарушение. Сравните с абсолютными числами из coverage.xml после объединения семи групп. |
| WEB | Оба файла Node обязательны. Ожидаются 46/46 и 13/13. Отдельно укажите версию Node, число отказов и пропусков. |
| CI | Подтвердите запуск unit.yml на полном SHA кандидата. В GitHub Actions обязательны Ruff 0.17.5 с проверкой src, vpn_ui и tests, два вызова Node, UNIT с порогами покрытия и выгрузка отчётов. Для Ruff требуется 0 замечаний. Сравните с тремя замечаниями родителя в запуске 53112278390. Укажите итог по двум I001 и одному SIM102 отдельно. Для любых новых замечаний запишите правило, путь, строку и столбец. |

Для UNIT укажите число прошедших, причины пропусков, отказы и ошибки по семи группам. Приведите числители и знаменатели обеих метрик. Для SUMMARY требуется 9/9. Сверьте коды UNIT и SUMMARY независимо. Даже при нарушении порога должны сохраниться JUnit и coverage.xml. Если Ruff недоступен в VM, укажите обе локальные фазы LINT и LINT_DIFF как BLOCKED. При ошибке запишите первое существенное расхождение, точное имя теста или путь и правило Ruff. Подтвердите отсутствие изменений в pyproject.toml, unit.yml и списке зависимостей CI. Укажите все новые замечания отдельно от оставшихся.

## E. GitHub Actions

Только Flash. После остановки VM сверяйте CI через GitHub с доступом к Actions в репозитории. Используйте существующий запуск для указанного SHA, если он уже есть. При отсутствии запуска и наличии прав вызовите только unit.yml через workflow_dispatch один раз. Хостовые проверки ограничены Git, сверкой SHA и переносом результатов. Для Actions используйте интерфейс GitHub или подключённый GitHub CLI вне гостя. Не меняйте права, настройки, ветки или секреты.

~~~bash
repo=1521572-lang/xgw
branch=codex/a31-ruff-fix-20270101
code=88c6569f6d673c1a05b81a88452dd84287fb481f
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

Запишите ID, ссылку, полный headSha, событие, время, версии инструментов, результат каждого этапа и наличие артефакта xgw-unit-results. Для покрытия укажите опубликованные счётчики строк и ветвей. Если запуск недоступен, отметьте CI=BLOCKED и причину. Если в Actions воспроизводится отказ, приложите обезличенный диагноз. Укажите число замечаний Ruff по правилам и файлам, если они есть. Для каждого остатка запишите путь, строку, столбец и код правила. Зафиксируйте хеши всех девяти файлов артефакта при его наличии. Сохраните локальные результаты в любом случае. [GitHub CLI](https://cli.github.com/manual/gh_workflow_run) · [Список запусков](https://cli.github.com/manual/gh_run_list)

## F. Публикация

После завершения работы в госте сверить ведомость, выключить VM и подтвердить остановку. На хосте проверить SHA перенесённых данных. Исключить сырые журналы, JUnit, конфигурации, пользовательские пути, домены и адреса. Публиковать только `docs/reports/p1-a31-ruff-fix-2027-01-01-88c6569f.md` и `docs/reports/p1-a31-ruff-fix-2027-01-01-88c6569f.json` одним коммитом с `[skip ci]` в docs/thinkcentre-updates без force и без изменения других документов.

Запишите UTC начала и конца, job_id, task_sha, task_sha256, candidate_sha, parent, ci_base (значение переменной ci), fix, reads, android, first, base, target, bundle_ref, bundle_sha256, docs_head, previous_report и обе суммы предыдущего отчёта. Обе версии отчёта должны совпадать по решениям, числам и привязкам. Для фаз PIN, SOURCES, INPUTS, ENVIRONMENT, LINT, LINT_DIFF, WEB_READS, WEB_REFRESH, FOCUS, REGRESSION, UNIT, SUMMARY, CONTRACT, SHUTDOWN, CI и OVERALL укажите фактические коды, статусы, причины, счётчики и отдельные исходы пяти строк D. Сохраните changed_files и ancestry.txt в порядке 0/1, 0/2, 0/3, 0/4, 0/5, 0/6, 0/7, 0/8. В JSON включите inputs.files по трём именам, inputs.sources_sha256, inputs.inputs_sha256 и artifact_hashes для всех файлов, SHA256SUMS, ancestry.txt, двух входных ведомостей и подтверждения выключения. Повторите полные SHA в MD. Укажите порядок строк SHA256SUMS, включая префикс ./ при его наличии. В поле ci укажите данные из раздела E. При недоступном CI укажите причину и null для отсутствующих данных. Отсутствующие значения в остальных полях также обозначьте null. Сеть и изменение образа опишите отдельно с начала подготовки. Для предыдущего отчёта укажите SHA-256 MD `80f9f6b7006a1612c5f27be1071e5ca552c1ca817845327310badf8dbb42eb1b` и JSON `af9a31d6d1dff1ecadebcc26319666c45492b345eeee0a24bcc9305559dfe7d0`.

PASS требует успеха всех обязательных фаз и пяти критериев. Укажите отдельный итог VM и результат GitHub Actions. В отчёте приведите SHA всех девяти коммитов из таблицы A полностью. Проверка Ruff в Actions обязательна. Если в готовой VM нет Ruff, отметьте LINT и LINT_DIFF как BLOCKED и оцените обязательный критерий CI по результату Actions. Отсутствие локального Ruff само по себе не препятствует PASS при чистом Ruff в Actions и успехе прочих обязательных фаз. FAIL для воспроизводимого дефекта. BLOCKED для недоступной обязательной фазы, включая отсутствие доступа к GitHub Actions. При смешанном результате отдайте приоритет подтверждённой ошибке. Опишите незавершённое и точную причину. Следующий кандидат получает своё ТЗ.

Зафиксируйте DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false. Установку R6 и переход на другой кандидат согласовывают отдельно.
