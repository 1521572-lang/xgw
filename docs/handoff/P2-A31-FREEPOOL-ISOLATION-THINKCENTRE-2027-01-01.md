# P2 · Изоляция проверок FreePool по A31-P2.1.5

**Flash · задание `p2-a31-freepool-isolation-2027-01-01-d315735e`.** Проверьте запуск временных ядер Xray и sing-box для FreePool по [пункту A31-P2.1.5](https://github.com/1521572-lang/xgw/blob/8bc9b21a6b4089cb8712f4e84e3675d34babbe4c/docs/plans/MECHANISMS-2026-12-31.md). Пункты 1–4 приняты в [отчёте d66680cb](https://github.com/1521572-lang/xgw/blob/d66680cbafdcdb01a12a5a93776cf327d970c385/docs/reports/p2-a31-standalone-cache-fix-2027-01-01-87912b60.md). Проверьте на подменах, что при UID 0 обе пробы используют изолированный сервис, а ошибка запуска исключает прямой вызов ядра. Сохраните результаты проверок отмены, трафика и диагностики. Реальные ядра и службы в этом задании не запускайте.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в одноразовую VM и обратно, управление VM. Сеть выключена с подготовки. Готовый образ Ubuntu 24.04 для Python/Qt. Все проверки внутри гостя обычным пользователем с временным XGW_ROOT. Подмените systemd, ядра, сетевые вызовы и запуск SSTP в новых тестах. Для прежних проверок разрешены только временные файлы, SQLite и loopback. Не запускайте реальные службы systemd, Xray, sing-box, SSTP или pppd. В госте исключите внешнюю сеть, установку и запуск CI. На ThinkCentre исключите доступ к устройствам, рабочему шлюзу, VPN и Tailscale. Для удалённой проверки используйте только GitHub Actions по разделу E вне гостя. Исключите любые изменения кандидата, хоста и инструментов. Не снимайте ограничения времени выполнения. При утрате изоляции или целостности остановитесь. При отсутствии инструмента укажите BLOCKED и закончите независимые фазы. Один отчёт при любом исходе.

| Данные | Значение |
|---|---|
| Кандидат | `d315735e9d6dacbf149bf4795a318ef42c2848e4` |
| Родитель · принятые пункты A31-P2.1.1–4 | `87912b6011a5a8ada4d8db7f05d6626aaa24512c` |
| Первые изменения панели, Qt и кэшей | `518cf4ceb0066239d0c3421487f363e054651466` |
| Принятый A31-P1.4 | `88c6569f6d673c1a05b81a88452dd84287fb481f` |
| Предыдущий Ruff | `dff423ce5174162f87b7d5c1a11f3628862491a5` |
| Первый CI | `c77d96f12ec1a8c1a1d9b95b15cfa009187b12e5` |
| Исправления A31-P1.2 | `06f661de6f1ca6ba8780c9b37f51ce3033ac53bf` |
| Панель | `071472cf0f94203e264b7ef0f201a4662603921c` |
| Android | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| Волна 1 | `c0c2a53cc964197d3ad1db2bad1719ec3de3b640` |
| Основа · main | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` |
| База интеграции | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Ref | `refs/heads/codex/a31-freepool-isolation-20270101` |
| SHA-256 бандла | `a71458c4750b087017839912142cee75f533801762c17eef9ad9c8ba6865e62d` |
| SHA-256 candidate.tar | `a94720a5832dafd248a3a12d7dbe266dc0c7cc933860f4cc39de86dcc6849714` |
| SHA-256 parent.tar | `8e45328c89ec2d94e26a7ec21b7eb1dcd4d3910480d117f4f8fc129a1357ac72` |
| SHA-256 files · 7 путей | `585d27b9205562b51379d534f5e47f2d31d4e2916c180579ea9ade06eefcd744` |
| SHA-256 sources.sha256 · 129 строк | `52304b4927e60716320c2a9fb4061b81f81e0602c95026422c7e3a6dbd475bca` |
| SHA-256 inputs.sha256 · 3 строки | `4935e3e12534a6966c4c908cc10a273004a10e5bbdd629baa1afb17870d30638` |
| SHA-256 environment.txt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |

## A. Привязка на ThinkCentre

Задайте TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC начала. Одна сессия Bash в рабочей копии Git. Все создаваемые файлы в новом временном каталоге.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${TASK_SHA:?} =~ ^[a-f0-9]{40}$ && ${TASK_SHA256:?} =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=d315735e9d6dacbf149bf4795a318ef42c2848e4
parent=87912b6011a5a8ada4d8db7f05d6626aaa24512c
standalone=518cf4ceb0066239d0c3421487f363e054651466
accepted=88c6569f6d673c1a05b81a88452dd84287fb481f
ruff_base=dff423ce5174162f87b7d5c1a11f3628862491a5
ci=c77d96f12ec1a8c1a1d9b95b15cfa009187b12e5
fix=06f661de6f1ca6ba8780c9b37f51ce3033ac53bf
reads=071472cf0f94203e264b7ef0f201a4662603921c
android=7e48111c6db91672cbf7bc45e98efbfb5cf418af
first=c0c2a53cc964197d3ad1db2bad1719ec3de3b640
base=8bc9b21a6b4089cb8712f4e84e3675d34babbe4c
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/a31-freepool-isolation-20270101
card=docs/handoff/P2-A31-FREEPOOL-ISOLATION-THINKCENTRE-2027-01-01.md
bundle=docs/handoff/artifacts/xgw-p2-a31-freepool-isolation.bundle
previous=d66680cbafdcdb01a12a5a93776cf327d970c385
prior_task=ad0c6e8f0186f3f151763e3ff97ba1ca92342dd6
pin=$(mktemp -d /var/tmp/xgw-a31.XXXXXXXX)
input="$pin/input"
mkdir -m 700 "$input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$standalone" "$accepted" "$ruff_base" "$ci" "$fix" "$reads" "$android" "$first" "$base" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p2-a31-freepool-isolation-2027-01-01-d315735e' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
test "$(git rev-parse "$task^")" = "$previous"
git show "$prior_task:docs/handoff/P2-A31-STANDALONE-CACHE-FIX-THINKCENTRE-2027-01-01.md" | sha256sum | grep -Fx 'e7c945677c92663de1cc63fd16c84cbb574850e0d16b8d58ee1d258dacfd04c8  -'
test "$(git rev-parse "$task^^")" = "13a0eaa1105eff1fcf7183495e8230a78cdd862e"
test "$(git rev-parse "$task^^^")" = "$prior_task"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$parent^")" = "$standalone"
test "$(git rev-parse "$standalone^")" = "$accepted"
test "$(git rev-parse "$accepted^")" = "$ruff_base"
test "$(git rev-parse "$ruff_base^")" = "$ci"
test "$(git rev-parse "$ci^")" = "$fix"
test "$(git rev-parse "$fix^")" = "$reads"
test "$(git rev-parse "$reads^")" = "$android"
test "$(git rev-parse "$android^")" = "$first"
test "$(git rev-parse "$first^")" = "$base"
test "$(git rev-parse "$base^")" = "$target"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/a31-standalone-cache-fix-20270101' 'refs/heads/codex/a31-standalone-cache-20270101' 'refs/heads/codex/a31-ruff-fix-20270101' 'refs/heads/codex/a31-ruff-20270101' 'refs/heads/codex/a31-ci-20270101' 'refs/heads/codex/a31-reads-fix-20270101' 'refs/heads/codex/a31-reads-20261231' 'refs/heads/codex/a31-android-20261231' 'refs/heads/codex/a31-wave1-20261231' \
    refs/heads/main refs/heads/integration/proton-ui-20261211 refs/heads/docs/thinkcentre-updates >"$pin/refs"
printf '%s\t%s\n' "$code" "$ref" "$parent" 'refs/heads/codex/a31-standalone-cache-fix-20270101' "$standalone" 'refs/heads/codex/a31-standalone-cache-20270101' "$accepted" 'refs/heads/codex/a31-ruff-fix-20270101' "$ruff_base" 'refs/heads/codex/a31-ruff-20270101' "$ci" 'refs/heads/codex/a31-ci-20270101' \
    "$fix" 'refs/heads/codex/a31-reads-fix-20270101' \
    "$reads" 'refs/heads/codex/a31-reads-20261231' \
    "$android" 'refs/heads/codex/a31-android-20261231' \
    "$first" 'refs/heads/codex/a31-wave1-20261231' \
    "$base" refs/heads/main "$target" refs/heads/integration/proton-ui-20261211 \
    "$docs" refs/heads/docs/thinkcentre-updates >"$pin/expected"
LC_ALL=C sort "$pin/refs" >"$pin/remote.sorted"
LC_ALL=C sort "$pin/expected" | cmp - "$pin/remote.sorted"
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' a71458c4750b087017839912142cee75f533801762c17eef9ad9c8ba6865e62d "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git diff --exit-code "$target" "$base" -- README.md config.example.toml pyproject.toml src packaging vpn_ui third_party
git diff --exit-code "$parent" "$code" -- .github android docs packaging third_party pyproject.toml
git diff --exit-code "$parent" "$code" -- tests/requirements-ci.txt tests/run_unit_ci.sh vpn_ui
git diff --name-only "$parent" "$code" >"$input/files"
test "$(wc -l <"$input/files")" = 7
cat <<'PATHS' | cmp - "$input/files"
src/xgw/freepool/probe.py
src/xgw/freepool/traffic.py
src/xgw/watch/shadow.py
tests/test_freepool.py
tests/test_freepool_backend.py
tests/test_freepool_cancel.py
tests/test_freepool_candidates.py
PATHS
git diff --name-only "$accepted" "$parent" | sha256sum | grep -Fx '560601b09763a3d27036a4543a11c4495efc853f8d7f81caec0a20e0e6808e63  -'
git diff "$parent" "$code" -- src/xgw/watch/shadow.py src/xgw/freepool/probe.py \
    src/xgw/freepool/traffic.py >"$pin/isolation.diff"
git -c tar.umask=0002 archive --format=tar "$code" >"$input/candidate.tar"
git -c tar.umask=0002 archive --format=tar "$parent" >"$input/parent.tar"
git rev-list --left-right --count "$parent...$code" >"$pin/ancestry.txt"
git rev-list --left-right --count "$standalone...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$accepted...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$ruff_base...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$ci...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$fix...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$reads...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$android...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$first...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$base...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$target...$code" >>"$pin/ancestry.txt"
printf '0\t1\n0\t2\n0\t3\n0\t4\n0\t5\n0\t6\n0\t7\n0\t8\n0\t9\n0\t10\n0\t11\n' | cmp - "$pin/ancestry.txt"
cat >"$input/sources.sha256" <<'SOURCES'
9ac7759b768a9a7cbebbaeef712539f4879ad2f03523ece3c80c9eed50aaa52e  candidate/src/xgw/freepool/probe.py
2e45e79ed942f17ed75220997b049ff0a051a69c81c84130541118f9f396b48e  candidate/src/xgw/freepool/traffic.py
603bb49046d7093dd8424c962ac1c2f35a5cbbd3986e0179df16b378666ade22  candidate/src/xgw/watch/shadow.py
64a619c6a2b33eafb42cbe7accfcc86ce0f63ebb8a44bdeb5060480b7db2a7fe  candidate/tests/test_freepool.py
85479e0924fb411197a6266fe86fda8bc7fe5c18ee89b34d7165adf219964ad4  candidate/tests/test_freepool_backend.py
00fc02049e037f0489263e4ed406040b275ea150266381cd39e41355893417d2  candidate/tests/test_freepool_cancel.py
7cc2be94ee6b9e7fb6872d6665d4b089a9f706e10a6cb73387e0a017f4ef446a  candidate/tests/test_freepool_candidates.py
582aa2e6ee09217a9f75271e7ac829bc90d6df8233038cc3a489618c03787561  parent/src/xgw/freepool/probe.py
5bd01e6db993211aa56dc09e316730aa6d3eb7a5030d44161dfb6b7e2f0d8759  parent/src/xgw/freepool/traffic.py
cd810da2d8aeed4244fa878f8fec4623241e9b675b400fa2870c90fc792b12e0  parent/src/xgw/watch/shadow.py
872e9d851de83cd0ee8b17223df7a5d9db5a76fffea53e69b32acdf55c92d837  parent/tests/test_freepool.py
c61fd694a63a348b8af535e7a8ec649cb8bb6e78f78e0b4f010d4960a05704a5  parent/tests/test_freepool_backend.py
f1b696f493b6fbe44ef70c20d75716c1cf0739e660c8966239ea8f32bed5526d  parent/tests/test_freepool_cancel.py
0f0fd7ddfcf1510c14bdb379966312abd9db0abc24744843f16f7372b50e6f87  parent/tests/test_freepool_candidates.py
37727c1984918cfbd9280f2b76c58bbe6de80f14c5a0f6f001c4b8a90292275d  parent/vpn_ui/xgw/backend.py
c1666a23ce59039547caae75caf2214be7404d0e03be42622ff65676f3dd74aa  parent/src/xgw/actions.py
82d31d5ff6dd9ce589d5af05e7e876ccdb9cb50d8422b146998bc34b2910c6cf  parent/src/xgw/freepool/pool.py
fe63155ebf03a9bdb8e71bb351956535969b9e64ec7a79486fb62115a6f67ad7  parent/src/xgw/freepool/store.py
a06fef3e9c048160af5161e484073bdab5b13321bf7d4e6c997b00753de8eb25  parent/src/xgw/gui/pages.py
2bea00f33aaf10143b0d5837f4ba372bf3ba4bba8cc6f0e37ae5ed59cbaec32e  parent/src/xgw/gui/zapret2.py
bdf9a527a832c47e4196a237d49834a527ca69a298a4ce38d3c9a447f73d329f  parent/src/xgw/managed.py
6bc437e50ea085f05e325036d75533e6267f71a5859dda067bd675466621d9be  parent/src/xgw/store.py
cacc3daa16ea93a78500071b268c35eafe6cf4400c43f2a64b998f38d9f9d9cd  parent/src/xgw/watch/panel.py
7b36a48f7e7cfd9efb2dfb47507938702be0842d6ab05d09817ca93c0433d5dc  parent/tests/test_cli_commands.py
bdf4c23deb80cc3ee8cb37271b181c60a91e42126e2ccfe1bf88cfd817511016  parent/tests/test_freepool_sources.py
d54890f089b7070c6c6708b86f0be99987dafc84962c76ee34b4922fbfce31e1  parent/tests/test_panel.py
a429e0a811c30e6e541470241a4424d028409798db6811c94f328b4b489954a9  parent/tests/test_store.py
b3a15e92d142256386754bd1a3e033541b89071ddb0d1b5284bfbfc0991966d9  parent/tests/test_vpn_ui_window.py
8286e657a7a9371b3cb8453f1d0f51a83464b3dd3d29c2e16df7a0a35f80e773  parent/vpn_ui/xgw/tools_window.py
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
e17feb31d9fc5572664f2bddf01f22a3e3f408cc30a22230d014013b330c518b  parent/tests/test_freepool_diary_collect.py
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
0e4636b9abe516e3b0638dc328fa4abf5d0d23bbd1921299d543cc7c66ea8cc0  parent/src/xgw/gui/model.py
c517a77deae35aaf13610dcbd1859c00cb2ab7c213fa79d5c30ca3094a7158ee  parent/src/xgw/gui/client.py
36d40798a87cd85611c22535c832ad1c46c54e3d5114b39e2b0a2a9f0c4c6ce8  parent/src/xgw/gui/operations.py
0977d24d51083845572251dde587bc842df8a187f63f34735d2123b8224e8d81  parent/src/xgw/gui/devices.py
2f80a864d0ae647385e45d9d813590c41bccb1714c1a805d44da12d82cfeea3f  parent/src/xgw/gui/traffic.py
4199e8fba534c0307568e55ba0b6948b72716debb72adc852785f7d9fe893006  parent/src/xgw/paths.py
14be6c7b059ecc688454560fcb5b1f363b6bc17243ab0c568b40b2473e849c18  parent/src/xgw/parsers/common.py
8516f2563122fda017f7d3a995b6e992e559b8801e89116fe9464b536bc45a2f  parent/src/xgw/parsers/wireguard.py
b1b1ead4308fc0edd969a70a22c00ebb4c3693adf018b07df75de4c0e23175b9  parent/src/xgw/parsers/anytls.py
df61a3b53bb6ee4300a18e2bd2814781e1cad65c24e082fc1f0bec3308753b75  parent/src/xgw/parsers/tuic.py
4b32735c368a1c80da1c9204c266e7c55e92fb8f873354d61ec6b3aea33b47e6  parent/src/xgw/daemon.py
5cc08eff02ba78a597d5269a6988254d67eab41ac50732d703df7fb4881af785  parent/src/xgw/engine.py
1cb1c90ab25c092d165bd57e7c41f2abce9dbd63a5ad531c5d5c0143ad4e6b66  parent/src/xgw/cli.py
74562dfa10d2a41ba23134e448a100406d26f19086a64126d05d29d0fda327fe  parent/tests/test_engine.py
9ebb378fc2a5ed42c72c36aafabd49cdef60d21b7ef5005d0a91f896a48261fb  parent/tests/test_freepool_background.py
57d5fd064c99696ea11281a973c26b5ef11adb9b3b1bcb8d3a2dcf53576b84b1  parent/tests/links.py
3164a37896c09f8dada19f13d3b65a53045d650d28a7606f5d6e50f0926e2a0b  parent/tests/fixtures/gui/state-work.json
59f302f661b1d55f14097f26f995be84b46a6ac7cc2ddbd9854a10c0bf60dcf6  parent/docs/helpers/gui_dashboard_demo.py
cb09eaddf71acf4beb002a7d5086646951cdac6df78f161240a1ef1d3ddedb61  parent/tests/test_convert.py
84e1029827f9702c835c0456286d8cd7b90f723ea464164e90223f903f350dfa  parent/tests/test_zapret2_panel.py
c483a5d600431d8eabc06312b71272d99a6b9c91d3f404702943e5cccbda69f3  parent/src/xgw/watch/zapret2_control.py
5baea38fc398e683a3f9f52c9d02898d422d69c7e5d5257fa1cef49693143228  parent/vpn_ui/xgw/window.py
cecdb94b69283ee1efa2e5a25e2140ea32b9f375a071be641a37e34f48336a42  parent/vpn_ui/core/bridge.py
888f7c5d46af6790d7b1a758f4ec700502d225dd7c578cf19aa9cc377ee36686  parent/src/xgw/freepool/models.py
02b4c08440142a04ac8bd1e33aef5c045014bc86475d90cf7c5a6b40580516e1  parent/src/xgw/freepool/backend.py
beddd0916d2ee5ce592acd910a3cc8b539b16d1a32660bc05f477c2a6a654f3d  parent/src/xgw/freepool/agent.py
fb580c4ddb705b740a910097638cdd7702f1f441ffb6f0d068e5d053023e5476  parent/src/xgw/freepool/selection.py
c324c59d8d2364960e5c399c318de271d8c98b056493b12a939530b4d943c020  parent/src/xgw/watch/checks.py
0ac772bb0c890e8447a2a031b65a76c2e24a7ab81c3a7005f8e276a4298d4eda  parent/src/xgw/watch/scan.py
6a4de90f0d40bec52f24047b30cebef43120ab67a006f5d15b3d79a1e9d545b7  parent/src/xgw/xraycore/binary.py
b596fef0043bbcdaca729ad6b7c5f337474d10c2fe830fed9907eec2d35572de  parent/src/xgw/generator/builder.py
75a9eaa82952c3945f30a00a70eca949dad4629412fe83bf6a5084069dcebd50  parent/src/xgw/generator/singbox.py
0cb490612a06c25d893b3be43654a7951a38e0cca2fc098a08fd7624bff17afe  parent/src/xgw/masking.py
798b108ecc9a25f457bf5d3bb55f36186a42cb7eee363c3120202b17a8e3504e  parent/src/xgw/fetch.py
da6e24bea4c44555c3c6a0391345a149cc3ff235a444ad7ab170ceb0910f6060  parent/src/xgw/config.py
2dbddde3733f843dac290cb3a080a16a683ae015a6475bd0adea5cf41775456b  parent/packaging/xgw.service
62ff70256b26eca4e057a4bb5819909124960b1812da2de74e3566fca404c5f6  parent/packaging/xgw-xray.service
a61346fcf010f7d436fd564ecd02c44e145eb087f1b2e6543c4e7d9898010b72  parent/packaging/xgw-singbox.service
bc52337e51d422414870af87962f286361c725db25c17eeca964453bd32003f8  parent/packaging/xgw-fp@.service
a2e64cdb0075056b0aa1ed617b085025abe65370c00c8f45036ed69708a9d407  parent/tests/test_shadow.py
fdab8d3e2c537cc3e6df877e408791cbd298fb79690c6605c8cda37796942e2f  parent/tests/test_xray_outbound_layout.py
70ade0b0b72969d671462dec979a83eb5e8ca3c51117622a0620c29117e5d91c  parent/tests/test_freepool_traffic.py
35a95beb9f25de0ec6675ebd3b3ce0f943081c2f21ea922948ba3c5507d8e0f6  parent/tests/test_freepool_targeted.py
94fbc826f1eae36b3043f96c33267adf5e800bca2ab1e9a5522153652a84ec77  parent/tests/test_dualcore.py
780756ed1b3f51e9aa3d833607eeabe169a0cd3b7826f3a83923d87eb2170b00  parent/tests/test_cdn_tcp_observation.py
3ea3849888130f76b7507828c6cb7bd3f263db7487b6d65b1c382684d001605b  parent/tests/fixtures/freepool/vpngate.html
c1c8628fddb6b470ebf72ff3892a7cd63a9de34fa1cad687594686e8b651258f  previous-report/docs/reports/p2-a31-standalone-cache-fix-2027-01-01-87912b60.md
0778f8f2247ca70f68f32273c738512f5bfd6514d858ff39659c36ca986548aa  previous-report/docs/reports/p2-a31-standalone-cache-fix-2027-01-01-87912b60.json
e7c945677c92663de1cc63fd16c84cbb574850e0d16b8d58ee1d258dacfd04c8  previous-task/docs/handoff/P2-A31-STANDALONE-CACHE-FIX-THINKCENTRE-2027-01-01.md
3254acaf78ab91f02edd1b450ca1de5bbe7fc95a5c98ebc196eda19a5b5b3cc2  previous-task/docs/handoff/artifacts/xgw-p2-a31-standalone-cache-fix.bundle
SOURCES
cat >"$input/inputs.sha256" <<'INPUTS'
a94720a5832dafd248a3a12d7dbe266dc0c7cc933860f4cc39de86dcc6849714  candidate.tar
8e45328c89ec2d94e26a7ec21b7eb1dcd4d3910480d117f4f8fc129a1357ac72  parent.tar
585d27b9205562b51379d534f5e47f2d31d4e2916c180579ea9ade06eefcd744  files
INPUTS
printf '%s  %s\n' 52304b4927e60716320c2a9fb4061b81f81e0602c95026422c7e3a6dbd475bca "$input/sources.sha256" \
    4935e3e12534a6966c4c908cc10a273004a10e5bbdd629baa1afb17870d30638 "$input/inputs.sha256" | sha256sum --strict -c -
test "$(wc -l <"$input/sources.sha256")" = 129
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

Скопируйте только `candidate.tar`, `parent.tar`, `files`, `inputs.sha256`, `sources.sha256` на входной носитель. На хосте выполните `(cd "$input" && sha256sum --strict -c inputs.sha256)` и повторите сверку в госте. Обе ведомости сверяются с ТЗ. Носитель входов подключите только для чтения. Для результатов используйте отдельный пустой том. Зафиксируйте UTC, SHA-256 исходного образа и идентификатор окружения, отсутствие адаптера с подготовки и срок отключения. Используйте проверенный образ Python/Qt из отчёта d66680cb с SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b`. Задайте предел работы VM в три часа с учётом прошлого прогона за 2 ч 05 мин. При достижении предела остановите VM и отметьте незавершённые фазы. В этом проходе используются синтетические данные. Оставьте Android, подключение устройств и живые маршруты для отдельных окон.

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
out="$XGW_RESULT_DIR/p2-a31-freepool-isolation-2027-01-01-d315735e"
mkdir -m 700 "$out" "$pin"/{candidate,parent,home,tmp,runtime,assets}
input=$XGW_INPUT_DIR
test_py="$HOME/dns-env/bin/python"
[[ -x "$test_py" ]]
printf '%s  %s\n' 52304b4927e60716320c2a9fb4061b81f81e0602c95026422c7e3a6dbd475bca "$input/sources.sha256" \
    4935e3e12534a6966c4c908cc10a273004a10e5bbdd629baa1afb17870d30638 "$input/inputs.sha256" | sha256sum --strict -c -
(cd "$input" && sha256sum --strict -c inputs.sha256)
tar -xf "$input/candidate.tar" -C "$pin/candidate"
tar -xf "$input/parent.tar" -C "$pin/parent"
(cd "$pin" && head -n 125 "$input/sources.sha256" | sha256sum --strict -c -)
cd "$pin/candidate"
bash docs/helpers/noble_qt_environment.sh "$test_py" >"$out/environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$out/environment.txt" | sha256sum --strict -c -
export HOME="$pin/home" TMPDIR="$pin/tmp" XDG_RUNTIME_DIR="$pin/runtime" XGW_ROOT="$pin/root"
export PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen
export PYTHONDONTWRITEBYTECODE=1 LANG=C.UTF-8
export PATH="$(dirname "$test_py"):/usr/bin:/bin"
unset XGW_XRAY_BIN XGW_SINGBOX_BIN XGW_REGEN_GOLDEN XRAY_LOCATION_ASSET
unset XGW_TEST_FREEPOOL_XRAY XGW_TEST_SHADOW_NETNS XGW_LAYOUT_STABLE_XRAY XGW_LAYOUT_FLAT_XRAY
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
test "${#changed[@]}" = 7
phase LINT_DIFF ruff check --no-cache "${changed[@]}"
phase WEB_READS node tests/test_panel_reads_web.cjs
phase WEB_REFRESH node tests/test_zapret2_web_refresh.cjs
phase FOCUS "$test_py" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --junitxml="$out/focus.xml" --basetemp="$pin/pytest-focus" \
    tests/test_freepool_cancel.py::test_root_pool_probe_isolated \
    tests/test_freepool_cancel.py::test_unprivileged_probe_stops_stuck_process \
    tests/test_freepool_backend.py::test_sstp_releases_lease_if_isolated_probe_cannot_start \
    tests/test_freepool_candidates.py::test_core_stop_failure_keeps_traffic_and_explains_rejection \
    tests/test_freepool.py::test_probe_core_failure_is_told_without_secrets \
    tests/test_freepool.py::test_singbox_probe_config_mirrors_the_bridge \
    tests/test_freepool_cancel.py::test_outbound_certificate_time_requires_failed_probe_and_explicit_evidence \
    tests/test_freepool_cancel.py::test_cancelled_core_start_cleans_process_and_files \
    tests/test_shadow.py::test_root_probe_uses_an_isolated_unit_and_cleans_credentials \
    tests/test_xray_outbound_layout.py::test_temporary_xray_probes_use_flat_settings_when_required
phase REGRESSION "$test_py" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --junitxml="$out/regression.xml" --basetemp="$pin/pytest-regression" \
    tests/test_acceptance_gate.py \
    tests/test_release_provenance.py \
    tests/test_release_ci_summary.py \
    tests/test_build_release.py \
    tests/test_panel.py::test_panel_pool_read_matches_cli_cached_admission \
    tests/test_panel.py::test_subscription_is_added_shown_at_once_and_removed \
    tests/test_panel.py::test_state_reads_pin_and_probe_budget_once_per_request \
    tests/test_panel.py::test_server_links_are_added_and_removed \
    tests/test_panel.py::test_subscription_edit_detects_an_equivalent_concurrent_write \
    tests/test_cli_commands.py::test_pin_and_unpin \
    tests/test_cli_commands.py::test_pin_api_error \
    tests/test_engine.py::test_subscription_stub_keeps_the_last_good_cache \
    tests/test_engine.py::test_tunneled_subscription_populates_cache_for_warm_start \
    tests/test_store.py::test_subscription_cache_roundtrip \
    tests/test_store.py::test_subscription_cache_is_private \
    tests/test_store.py::test_host_cache_addresses_expire_one_by_one \
    tests/test_vpn_ui_window.py \
    tests/test_freepool_cancel.py::test_cancelled_check_preserves_health_and_counts_bytes \
    tests/test_freepool_background.py::test_summary_uses_one_candidate_snapshot_for_all_counters \
    tests/test_freepool_sources.py::test_concurrent_catalog_commit_rejects_an_older_poll_after_the_writer \
    tests/test_freepool_candidates.py::test_candidates_distinguishes_empty_and_unreadable_cache \
    tests/test_freepool.py::test_checks_prefer_the_wanted_region_and_respect_the_budget \
    tests/test_freepool.py::test_github_servers_are_checked_without_the_budget \
    tests/test_freepool.py::test_server_name_must_resolve_to_a_public_address \
    tests/test_freepool.py::test_records_of_vanished_servers_are_pruned \
    tests/test_freepool_backend.py::test_socks_readiness_and_core_failure_reasons \
    tests/test_freepool_backend.py::test_sstp_server_is_checked_through_its_tunnel \
    tests/test_freepool_backend.py::test_tunnel_that_came_up_is_recorded_even_when_the_worker_fails \
    tests/test_freepool_backend.py::test_without_backend_sstp_falls_back_to_the_address_check \
    tests/test_freepool_backend.py::test_exhausted_source_does_not_block_the_other \
    tests/test_freepool_backend.py::test_exhausted_day_limit_says_when_it_frees \
    tests/test_freepool_backend.py::test_server_without_public_address_spends_no_handshake \
    tests/test_freepool_candidates.py::test_probe_failure_metadata_is_recorded_and_rendered \
    tests/test_freepool_candidates.py::test_candidates_show_timeout_phases_for_recent_cached_checks \
    tests/test_freepool_candidates.py::test_freepool_saves_tls_timeout_timing_from_probe \
    tests/test_freepool_candidates.py::test_freepool_saves_timeout_waiting_for_connect_reply \
    tests/test_freepool_targeted.py::test_manual_probe_respects_routine_budget_and_counts_cancelled_slot \
    tests/test_freepool_targeted.py::test_recovery_waits_survives_restart_and_returns_after_a_fresh_check \
    tests/test_freepool_targeted.py::test_recovery_does_not_retry_unrelated_failures_early \
    tests/test_freepool_traffic.py::test_admitted_are_fresh_working_servers_of_the_region_with_an_address \
    tests/test_freepool_traffic.py::test_panel_rows_tell_why_a_pool_server_is_not_admitted \
    tests/test_freepool_traffic.py::test_region_evidence_invalidates_on_trace_conflict_or_changed_address \
    tests/test_freepool_background.py::test_pause_allows_member_health_and_defers_new_candidates \
    tests/test_freepool_background.py::test_exploration_cancellation_stays_latched_through_resume \
    tests/test_dualcore.py::test_ephemeral_singbox_probe_keeps_mark_while_main_service_uses_uid_bypass \
    tests/test_cdn_tcp_observation.py::test_freepool_egress_keeps_only_the_child_socket \
    tests/test_freepool_sources.py::test_candidate_update_keeps_concurrent_handshake_and_ledger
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

## D. Критерии A31-P2.1.5

В FOCUS ожидаются 40 случаев в шести файлах. По 11 случаев для каждого ядра при имитации UID 0, два случая непривилегированного запуска, один отказ в SSTP и один учёт ошибки остановки. Остальные 14 проверяют теневую пробу, формат Xray, настройки sing-box, ошибки ядра, отмену и сроки сертификатов. Запишите итог по каждому сценарию и ядру. При имитации UID 0 перехватывайте вызовы systemd и запрещайте прямой запуск. В новых тестах используйте только синтетические данные.

В REGRESSION ожидаются 136 случаев в 19 файлах. Повторите 108 проверок из отчёта d66680cb, включая все 12 случаев окна Qt, и 28 дополнительных проверок FreePool и связанных компонентов. Укажите число случаев по файлам. Проверки упаковки используют временные файлы и подмену компилятора. Не запускайте сборку за пределами теста. Не суммируйте повторы в UNIT. На родителе прошли 5575 тестов при 96 пропусках. Добавлены 26 случаев. Ожидаются 5601 прошедший и 96 пропусков. Объясните расхождения.

| ID | Проверка |
|---|---|
| ISOLATION | Сверьте пути запуска по изменению из A и тестам. Оба ядра и проба через SSTP передают управление общему probe_core. При UID 0 каждая проба получает отдельный xgw-pool-*.service с DynamicUser, NoNewPrivileges, защитой файловой системы, Home, устройств и временных файлов. Сверьте ограничение семейств сокетов, CAP_NET_RAW для метки, время запуска и остановки, предел 45 с и отключение дампов. Проверьте, что при отказе или тайм-ауте запуска прямой вызов отсутствует. |
| CREDENTIALS | Для обоих ядер конфигурация передаётся через LoadCredential. В аргументах ядра указывается путь к конфигурации внутри CREDENTIALS_DIRECTORY. Сверьте разрешения каталога 0700 и файлов 0600, пароль входа, метку обхода и отсутствие секретов в аргументах и сообщении об ошибке. Проверьте параметры закрытого файла вывода, ограничение 1 МиБ и перенаправление stderr туда же. Сохраните подтверждение удаления файлов. Для теневой пробы проверьте по коду прежний вывод в null. |
| LIFECYCLE | Сверьте отмену до запуска, во время ожидания и при загрузке, отказ открытия порта, тайм-аут и ошибку остановки, код 5 уже выгруженного сервиса и штатный исход. При запуске и даже при его отказе проверяйте запрос остановки того же сервиса. При отказе остановки после загрузки ожидается UNTESTED с этапом core_stop и сохранением 17 байт в учёте. При отмене сохраняется прежняя оценка. В SSTP проверяется освобождение поколения и учёт счётчиков при отказе ядра. |
| DIRECT | Для UID 1000 проверьте прямой запуск каждого ядра с конфигурацией из временного каталога и без systemd. Убедитесь в последовательности terminate, wait, kill, wait для зависшего процесса. Сверьте прежнее маскирование ошибки, распознавание просроченного сертификата только при наличии доказательств, совместимость плоского формата Xray и сохранение метки у sing-box. |
| WEB | Node WEB_READS 46/46 и WEB_REFRESH 13/13. Укажите версии, числа отказов и пропусков. |
| CI | Для нового SHA нужен успешный unit.yml. Обязательны Ruff 0.17.5 без замечаний, оба Node-шага, семь групп Python/Qt, пороги 85 % строк и 80 % ветвей и выгрузка отчётов. Сравните с запуском 53155627467 на родителе, где замечаний было 0. |

Сверьте свойства транзиентного сервиса со справкой Ubuntu 24.04. [systemd.exec](https://manpages.ubuntu.com/manpages/noble/man5/systemd.exec.5.html) · [systemd-run](https://manpages.ubuntu.com/manpages/noble/man1/systemd-run.1.html)

Для UNIT укажите число прошедших, причины пропусков, отказы и ошибки по семи группам. Приведите числители и знаменатели обеих метрик. Для SUMMARY требуется 9/9. Сверьте коды UNIT и SUMMARY независимо. Даже при нарушении порога должны сохраниться JUnit и coverage.xml. Если Ruff недоступен в VM, укажите обе локальные фазы LINT и LINT_DIFF как BLOCKED. При ошибке запишите первое существенное расхождение, точное имя теста или путь и правило Ruff. Подтвердите отсутствие изменений в pyproject.toml, unit.yml и списке зависимостей CI. Укажите все новые замечания отдельно от оставшихся.

## E. GitHub Actions

Только Flash. После остановки VM сверяйте CI через GitHub с доступом к Actions в репозитории. Используйте существующий запуск для указанного SHA, если он уже есть. При отсутствии запуска и наличии прав вызовите только unit.yml через workflow_dispatch один раз. Хостовые проверки ограничены Git, сверкой SHA и переносом результатов. Для Actions используйте интерфейс GitHub или подключённый GitHub CLI вне гостя. Не меняйте права, настройки, ветки или секреты.

~~~bash
repo=1521572-lang/xgw
branch=codex/a31-freepool-isolation-20270101
code=d315735e9d6dacbf149bf4795a318ef42c2848e4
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

После завершения работы в госте сверить ведомость, выключить VM и подтвердить остановку. На хосте проверить SHA перенесённых данных. Исключить сырые журналы, JUnit, конфигурации, пользовательские пути, домены и адреса. Публиковать только `docs/reports/p2-a31-freepool-isolation-2027-01-01-d315735e.md` и `docs/reports/p2-a31-freepool-isolation-2027-01-01-d315735e.json` одним коммитом с `[skip ci]` в docs/thinkcentre-updates без force и без изменения других документов.

Запишите UTC начала и конца, job_id, task_sha, task_sha256, candidate_sha, parent, standalone, accepted, ruff_base, ci_base (значение переменной ci), fix, reads, android, first, base, target, bundle_ref, bundle_sha256, docs_head, previous_report и обе суммы предыдущего отчёта. Обе версии отчёта должны совпадать по решениям, числам и привязкам. Для фаз PIN, SOURCES, INPUTS, ENVIRONMENT, LINT, LINT_DIFF, WEB_READS, WEB_REFRESH, FOCUS, REGRESSION, UNIT, SUMMARY, CONTRACT, SHUTDOWN, CI и OVERALL укажите фактические коды, статусы, причины, счётчики и отдельные исходы шести строк D. Сохраните changed_files и ancestry.txt в порядке 0/1, 0/2, 0/3, 0/4, 0/5, 0/6, 0/7, 0/8, 0/9, 0/10, 0/11. В JSON включите inputs.files по трём именам, inputs.sources_sha256, inputs.inputs_sha256 и artifact_hashes для всех файлов, SHA256SUMS, ancestry.txt, двух входных ведомостей и подтверждения выключения. Повторите полные SHA в MD. Укажите порядок строк SHA256SUMS, включая префикс ./ при его наличии. В поле ci укажите данные из раздела E. При недоступном CI укажите причину и null для отсутствующих данных. Отсутствующие значения в остальных полях также обозначьте null. Сеть и изменение образа опишите отдельно с начала подготовки. Для предыдущего отчёта укажите SHA-256 MD `c1c8628fddb6b470ebf72ff3892a7cd63a9de34fa1cad687594686e8b651258f` и JSON `0778f8f2247ca70f68f32273c738512f5bfd6514d858ff39659c36ca986548aa`.

PASS требует успеха всех обязательных фаз и шести критериев. Укажите отдельный итог VM и результат GitHub Actions. В отчёте приведите SHA всех двенадцати коммитов из таблицы A полностью. Проверка Ruff в Actions обязательна. Для A31-P2.1.5 укажите отдельный итог по подменам. Отметьте LIVE_SYSTEMD=NOT_RUN, LIVE_FREEPOOL=NOT_RUN и LIVE_SINGBOX=NOT_RUN. Зафиксируйте, что модель проверяет параметры запуска и результаты отказов на подменах, а фактическую смену UID и применение ограничений PID 1 можно проверить только в отдельном разрешённом окне. Если в готовой VM нет Ruff, отметьте LINT и LINT_DIFF как BLOCKED и оцените обязательный критерий CI по результату Actions. Отсутствие локального Ruff само по себе не препятствует PASS при чистом Ruff в Actions и успехе прочих обязательных фаз. FAIL для воспроизводимого дефекта. BLOCKED для недоступной обязательной фазы, включая отсутствие доступа к GitHub Actions. При смешанном результате отдайте приоритет подтверждённой ошибке. Опишите незавершённое и точную причину. Следующий кандидат получает своё ТЗ.

Зафиксируйте DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false. Установку R6 и переход на другой кандидат согласовывают отдельно.
