# P1 · Повторная проверка Ruff и CI

**Flash · задание `p1-a31-ruff-2027-01-01-dff423ce`.** Проверьте [A31-P1.4](https://github.com/1521572-lang/xgw/blob/8bc9b21a6b4089cb8712f4e84e3675d34babbe4c/docs/plans/MECHANISMS-2026-12-31.md) после [отчёта о первом запуске](https://github.com/1521572-lang/xgw/blob/6ac4b501df744b45d6b00c4f1e5526a272a6e285/docs/reports/p1-a31-ci-2027-01-01-c77d96f1.md). На родителе запуск [53099413645](https://github.com/1521572-lang/xgw/actions/runs/53099413645) завершился с 267 замечаниями Ruff в 117 файлах. Проверки архива, порогов и веб-панели прошли. Кандидат исправляет указанные места в Python. Проверьте тот же набор правил Ruff 0.17.5, оба файла Node, семь групп Python/Qt и результаты проверки SHA-256. Сверяйте SLSA с подменой subprocess.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в одноразовую VM и обратно, управление VM. Сеть выключена с подготовки. Готовый образ Ubuntu 24.04 для Python/Qt. Все проверки внутри гостя обычным пользователем с временным XGW_ROOT. Используйте только подмены CLI, временную SQLite и loopback. В госте исключите внешнюю сеть, установку и запуск CI. На ThinkCentre исключите доступ к устройствам, рабочему шлюзу, VPN и Tailscale. Для удалённой проверки используйте только GitHub Actions по разделу E вне гостя. Исключите любые изменения кандидата, хоста и инструментов. Не снимайте ограничения времени выполнения. При утрате изоляции или целостности остановитесь. При отсутствии инструмента укажите BLOCKED и закончите независимые фазы. Один отчёт при любом исходе.

| Данные | Значение |
|---|---|
| Кандидат | `dff423ce5174162f87b7d5c1a11f3628862491a5` |
| Родитель · CI | `c77d96f12ec1a8c1a1d9b95b15cfa009187b12e5` |
| Исправления A31-P1.2 | `06f661de6f1ca6ba8780c9b37f51ce3033ac53bf` |
| Панель | `071472cf0f94203e264b7ef0f201a4662603921c` |
| Android | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| Волна 1 | `c0c2a53cc964197d3ad1db2bad1719ec3de3b640` |
| Основа · main | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` |
| База интеграции | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Ref | `refs/heads/codex/a31-ruff-20270101` |
| SHA-256 бандла | `7c8d74f526dea969de9a86e2153a048a8e3c848e8a7659ca79229583d0d2a137` |
| SHA-256 candidate.tar | `d041fd912075a99f4cee39338993675d30df78d2b721119c2c92b5ab6026cc41` |
| SHA-256 parent.tar | `d621d4e14da3919221d21a07a8a9d8546913f1a310b9d630324f54c82859b295` |
| SHA-256 files · 117 путей | `3686f33a1b33c44830b4ab868d9d543128d68f00aa81ee6cbf01160c61111ec8` |
| SHA-256 sources.sha256 · 275 строк | `21a56a56be65f5cf7cebd9ecdbc23db4ef4e9742f17e03b38f79fb5a401880ea` |
| SHA-256 inputs.sha256 · 3 строки | `08e49e69d469bf901c77b712ade1d8468369d1ec006c8bc29cd5ed2f64ce6282` |
| SHA-256 environment.txt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |

## A. Привязка на ThinkCentre

Задайте TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC начала. Одна сессия Bash в рабочей копии Git. Все создаваемые файлы в новом временном каталоге.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${TASK_SHA:?} =~ ^[a-f0-9]{40}$ && ${TASK_SHA256:?} =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=dff423ce5174162f87b7d5c1a11f3628862491a5
parent=c77d96f12ec1a8c1a1d9b95b15cfa009187b12e5
fix=06f661de6f1ca6ba8780c9b37f51ce3033ac53bf
reads=071472cf0f94203e264b7ef0f201a4662603921c
android=7e48111c6db91672cbf7bc45e98efbfb5cf418af
first=c0c2a53cc964197d3ad1db2bad1719ec3de3b640
base=8bc9b21a6b4089cb8712f4e84e3675d34babbe4c
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/a31-ruff-20270101
card=docs/handoff/P1-A31-RUFF-THINKCENTRE-2027-01-01.md
bundle=docs/handoff/artifacts/xgw-p1-a31-ruff.bundle
previous=6ac4b501df744b45d6b00c4f1e5526a272a6e285
prior_task=0b48f30a81e6cb05971eb194b8a9432a215bcd68
pin=$(mktemp -d /var/tmp/xgw-a31.XXXXXXXX)
input="$pin/input"
mkdir -m 700 "$input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$fix" "$reads" "$android" "$first" "$base" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-a31-ruff-2027-01-01-dff423ce' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
test "$(git rev-parse "$task^")" = "$previous"
test "$(git rev-parse "$task^^")" = "e192dd5aed324d1fbf97f97be99c674893aeff79"
test "$(git rev-parse "$task^^^")" = "$prior_task"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$parent^")" = "$fix"
test "$(git rev-parse "$fix^")" = "$reads"
test "$(git rev-parse "$reads^")" = "$android"
test "$(git rev-parse "$android^")" = "$first"
test "$(git rev-parse "$first^")" = "$base"
test "$(git rev-parse "$base^")" = "$target"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/a31-ci-20270101' 'refs/heads/codex/a31-reads-fix-20270101' 'refs/heads/codex/a31-reads-20261231' 'refs/heads/codex/a31-android-20261231' 'refs/heads/codex/a31-wave1-20261231' \
    refs/heads/main refs/heads/integration/proton-ui-20261211 refs/heads/docs/thinkcentre-updates >"$pin/refs"
printf '%s\t%s\n' "$code" "$ref" "$parent" 'refs/heads/codex/a31-ci-20270101' \
    "$fix" 'refs/heads/codex/a31-reads-fix-20270101' \
    "$reads" 'refs/heads/codex/a31-reads-20261231' \
    "$android" 'refs/heads/codex/a31-android-20261231' \
    "$first" 'refs/heads/codex/a31-wave1-20261231' \
    "$base" refs/heads/main "$target" refs/heads/integration/proton-ui-20261211 \
    "$docs" refs/heads/docs/thinkcentre-updates >"$pin/expected"
LC_ALL=C sort "$pin/refs" >"$pin/remote.sorted"
LC_ALL=C sort "$pin/expected" | cmp - "$pin/remote.sorted"
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 7c8d74f526dea969de9a86e2153a048a8e3c848e8a7659ca79229583d0d2a137 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git diff --exit-code "$target" "$base" -- README.md config.example.toml pyproject.toml src packaging vpn_ui third_party
git diff --exit-code "$parent" "$code" -- .github android docs packaging third_party pyproject.toml
git diff --exit-code "$parent" "$code" -- tests/requirements-ci.txt tests/run_unit_ci.sh
git diff --name-only "$parent" "$code" >"$input/files"
test "$(wc -l <"$input/files")" = 117
git -c tar.umask=0002 archive --format=tar "$code" >"$input/candidate.tar"
git -c tar.umask=0002 archive --format=tar "$parent" >"$input/parent.tar"
git rev-list --left-right --count "$parent...$code" >"$pin/ancestry.txt"
git rev-list --left-right --count "$fix...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$reads...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$android...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$first...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$base...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$target...$code" >>"$pin/ancestry.txt"
printf '0\t1\n0\t2\n0\t3\n0\t4\n0\t5\n0\t6\n0\t7\n' | cmp - "$pin/ancestry.txt"
cat >"$input/sources.sha256" <<'SOURCES'
f4e5219b7db1ea8247d0d6d30a1bb91a3a89ddee87384b7dfcd2e952dd31fec4  candidate/src/xgw/actions.py
1e945e6d88574c0a3e58f3cf5302c2619c6e891c0783b8ff9fa1ff7ae538ea65  candidate/src/xgw/apply/singbox_generation.py
35ec6ecf31725b6fc27a7a5c05f0404e05dfa26659d4e9409fa2cd1cccda9d3f  candidate/src/xgw/apply/singbox_process.py
1cb1c90ab25c092d165bd57e7c41f2abce9dbd63a5ad531c5d5c0143ad4e6b66  candidate/src/xgw/cli.py
da6e24bea4c44555c3c6a0391345a149cc3ff235a444ad7ab170ceb0910f6060  candidate/src/xgw/config.py
a1c8671be6ceb90c943b101a0426b33edb3826304221a7becc3a2003c45c4c7a  candidate/src/xgw/cores.py
4b32735c368a1c80da1c9204c266e7c55e92fb8f873354d61ec6b3aea33b47e6  candidate/src/xgw/daemon.py
ebcf269792e95707fb07291bb095d5bc0b3c748f80b940a58f6b5cb77e3b028a  candidate/src/xgw/desync/cache.py
d1f7b78cf9f4f9227df68a2434b26f899cbb572e49f43f78988f01dad82374ca  candidate/src/xgw/desync/client.py
9067f76ca7f4040612e126b80c996f89b52e6b2965ea503a3863b490d354bf64  candidate/src/xgw/desync/experiment.py
40aa4486c08a4542e7e8b45b8216662ce7d78900ad126f2fa9e8dd4fa352e63d  candidate/src/xgw/desync/flowseal.py
f8a8ad77720d68f3ce7092e8b2cf7ce8c0f601e461608bd6ae8aaca7472457ef  candidate/src/xgw/desync/monitor_recovery.py
de081f204e581bfbac5a0a518204f629a4f6fd1f4a93b41d08009b8cc669df5f  candidate/src/xgw/desync/schema.py
be774532f39b1021d825e977a30dca4988affadce10bc0a6445a6eb6fbe0998e  candidate/src/xgw/desync/vpn_control.py
80f4bdb8bc6cd8fc5de20aebbcb83298538fc01e470e9b669acc10268d44bea1  candidate/src/xgw/desync/worker.py
866d0ff07bc8c2d269826b16de6d302ab15d1442e4213da13826cc8bb12eccbf  candidate/src/xgw/diag.py
46b59cfd2c8980578492247d20357ccce8b962a3aaf3342d368b809d627c006d  candidate/src/xgw/freepool/stats.py
6dd5e0a9f994d2b8396668545c88b3b16fea10733c0a016525c235186ee09aed  candidate/src/xgw/generator/profiles.py
e4a1003543633db3d5a06fc989f2414164062ba5583d494482cbb4372421083c  candidate/src/xgw/gui/listing.py
0e4636b9abe516e3b0638dc328fa4abf5d0d23bbd1921299d543cc7c66ea8cc0  candidate/src/xgw/gui/model.py
36d40798a87cd85611c22535c832ad1c46c54e3d5114b39e2b0a2a9f0c4c6ce8  candidate/src/xgw/gui/operations.py
70bfb7aae75d91e7bd79389343f1e78b411b274d1f4f336148417d58d2910975  candidate/src/xgw/gui/pages.py
2f80a864d0ae647385e45d9d813590c41bccb1714c1a805d44da12d82cfeea3f  candidate/src/xgw/gui/traffic.py
79e329e68b8fa365b2049faaf239483183971f82965302c2f8717b14644d1657  candidate/src/xgw/gui/zapret2.py
1944543bdf99eb2af6a6cf396a60d7dbb3187c8796b84e8486ff64f29ef5378e  candidate/src/xgw/install.py
63eb3545803b53c39eb45f7db59fe28ddf72fd65519856f8d5113e43d9c3e367  candidate/src/xgw/logs.py
cf0cd4984c63a880eba54cbc3265c457e73bca2cf1f635b2cada4cd2c1c8d950  candidate/src/xgw/net/lan.py
fbe03b27d923027d684e31c96782ab3ae89ed9c770a28fed90a2bde9662ab692  candidate/src/xgw/nfqws2.py
079ef0ac5575b2ac25a63048456638d9d5b4e2df5e2d9b6168cf502072ad464f  candidate/src/xgw/uninstall.py
0c7fc30010bd37230dc4eb6a6c6efd0a0dbba6fc04ce3bd7dea7db9d5b60dbb9  candidate/src/xgw/watch/panel.py
ce15c46eb0ee23d0c3788ec4d2c46cbb583d0c55738336700a919aa867f53c77  candidate/src/xgw/watch/panel_status_runtime.py
22b55d21bc1d729ed68088117b1cee184c59b77440c9590915a6925a34a1b22e  candidate/src/xgw/watch/standalone.py
5c7990a69f577c9becb60f62bc2b50bb96be14f01d346bed70c8ecb950c70919  candidate/src/xgw/watch/status.py
ec0830420c1e2752b1c11bc4e8572995175109843b5b2366284edad2e3a7bda1  candidate/src/xgw/watch/status_page.py
520e759e167f285ce487f3c69c014062f0ff5a46a85093642f0ccbc4fdab2670  candidate/src/xgw/watch/status_snapshot.py
c483a5d600431d8eabc06312b71272d99a6b9c91d3f404702943e5cccbda69f3  candidate/src/xgw/watch/zapret2_control.py
afba9b9b4755a9c4962403bee7876fe623b56df5b45adcb60a739f8e11d180fa  candidate/src/xgw/watch/zapret2_management.py
6a4de90f0d40bec52f24047b30cebef43120ab67a006f5d15b3d79a1e9d545b7  candidate/src/xgw/xraycore/binary.py
8cb0a255831b310e85ce886bde68448cf76aebfe89e5c9d3cad9079bd5e1fce7  candidate/src/xgw/xraycore/service.py
8f6454333b4209f183ad0016442ce469d009bb2f7c7eace3a3ac93bbe74e488f  candidate/src/xgw/zapret2.py
80bc1cf1e1781d9d6abab82f1f7fd98ae7eb3d4b212d07f3b8664cbc2482c4a7  candidate/tests/stand/lan_client.py
fc1674eb4e053beb7a46223bd2e8241673dcdea60dd8cd73530fd85edb707030  candidate/tests/stand/test_machine.py
2bac12ee5e0fb6b7fd6175ae74161e31825672c7a52b9d367705705f472d1a19  candidate/tests/stand/test_stand_parts.py
df3c5427d5b8d6f04ba28fd4d81fe600457920cbd84a7b90b5f1d48630383b49  candidate/tests/stand/test_stand_tailscale.py
d4608daf3223fe1dea56c1666cac706e559e18f98fc85cf4c0e63e3506bdaeec  candidate/tests/test_api_integration.py
f9b8fb4921d13d06d8298b67075a7e882aa031b8f82b02b62e8c802294944f06  candidate/tests/test_apply_live.py
2c28f4dfb1282deecc2dc4d7880836482f7e9ffad1794b5fd844de1795ca4e90  candidate/tests/test_cli_commands.py
cb09eaddf71acf4beb002a7d5086646951cdac6df78f161240a1ef1d3ddedb61  candidate/tests/test_convert.py
55cd709ddf12e1fd1dd3b01613c0b5d6fc9201b8e132466bc3b7691a97b22662  candidate/tests/test_cores.py
445a70e99bf0e121c3981baaf56ae1f4b31a42c2ad8c3e371025e497d106eef3  candidate/tests/test_daemon.py
cdf9485f1eefdc4cc4cd6536b833c79495239c3d29de4102949d35d6d8537ada  candidate/tests/test_daemon_main.py
2a76b256b75a6c152313dda1c12551525576e143fb7bd91e79392392bf7087ed  candidate/tests/test_desync_cache.py
e5c1ba7207e964de5450785391535b25a3a620a24286f3a065868dbfd425ecf9  candidate/tests/test_desync_event_socket.py
11e0b0de383e4f23545516c9aba9a41db01080b05008cbd6663ea336347bbbb4  candidate/tests/test_desync_flowseal.py
d960e03beeb043d156e9e8fa458af8e2136520d68e2c4aa90b616b87d9c54c88  candidate/tests/test_desync_monitor_policy.py
3ff67aa718edbb19c77de5c1987ad72388898e68d4bd5a29c8e9bc35e2df81d4  candidate/tests/test_desync_vpn_control.py
da2d582c26d19b8d260b9999dc39e59c197b4c268ee40d61f2f23b3950782821  candidate/tests/test_desync_worker.py
ef14cdd1bf9ab7f375f5607bfaa57f0eb91922c8c5d63a28f2fd13e999d3e6b8  candidate/tests/test_diag.py
94fbc826f1eae36b3043f96c33267adf5e800bca2ab1e9a5522153652a84ec77  candidate/tests/test_dualcore.py
74562dfa10d2a41ba23134e448a100406d26f19086a64126d05d29d0fda327fe  candidate/tests/test_engine.py
30c724008321287b2af2bfd74fe1f505a0b30980644378a3b4cc5df6a3bad3cd  candidate/tests/test_events.py
f94425ef15109783f4e55932cdfae6a07dd5c3a79a91e9a98e7a599a5201cf2b  candidate/tests/test_fq_codel_guarded_rollback.py
ad0fa0e324bca84ebbf332bbb5eb0825693bcc2a97b24e09a5844dfa3e0773ff  candidate/tests/test_fragment.py
8bc53e5d40874d3cea204267a85c11da00905b5682a29c6fb1176caab14838cf  candidate/tests/test_freepool_diary_window.py
70ade0b0b72969d671462dec979a83eb5e8ca3c51117622a0620c29117e5d91c  candidate/tests/test_freepool_traffic.py
b6d451399de634b508add2474572b6b699a9cba0cd9dc09e67ca91f11e90f9e8  candidate/tests/test_generator.py
c60ad959c9f8abccacbd4ca7a2a20b738ed6b8ce2fa10bc3bc551e0701b3f1f9  candidate/tests/test_gui_map_https.py
609d35fe8b396bc057f3e632f8abfb579606f0bd56d97ce78f7b72dcec09a938  candidate/tests/test_gui_poll.py
0ac41a57f3369ba06b2a596952c0ad495bc1c9e0ede19a77111e5096d02a2fbe  candidate/tests/test_install.py
7cefa39f75430fc478ffb4a55a09734d5608411b29d81a96eab5246680d0e4da  candidate/tests/test_install_code_readiness.py
cfdb821f27feab6217d163f6e3b4e482c72db871387fba56124438563a6f66b0  candidate/tests/test_leak_incident.py
08bc5f171d6645f0f2686f48bd1cde8949fb103de7503e33c1a565b58267e30a  candidate/tests/test_masking.py
a559c446a93d76f570d655ac0c9aacd1864061fb2c01f5ca8ae83a02decdf800  candidate/tests/test_nfqws2.py
5d27aa9d07f2a6c159f7cf32c72f85a8ed221720e9d5587cb948375bb7787994  candidate/tests/test_noble_qt_image.py
1a9526e8a01c17f43e5511deda638ffdde4bcdb95eb0a8ab99ac3b1beef6da76  candidate/tests/test_noble_stand_cleanup.py
6d26fb5cfc48df6821263c5eceee87cdcdd4cee18fe10aed4931d56a9bf5a8d3  candidate/tests/test_noble_xray_inventory.py
cb99022c0880ef457ac59f5b5411eaf6101eff444b6a2899821a3ac32969321f  candidate/tests/test_notify_page.py
060a216542a508ae74cf7301f5586fae1bb68af8c0ce3c441041c4cff90f2147  candidate/tests/test_ops.py
0102cddd633c45eb933794eaf903f1c7462c45abf72912b73a61d7416eea69cd  candidate/tests/test_panel_installed_trial.py
c99d01a5399e51931e77b910c607c1360ed3182c9b3563e669ce47642ef5c1c3  candidate/tests/test_paths.py
dedb4b67f5d53f297b9fbba98741dc7caae63fa915571fbb7e39fc3cbc210a26  candidate/tests/test_proton_code_backup.py
f00a4402d855233c858a9032c7db96578422fffeff6fef21aabfaa6a0ee9ec07  candidate/tests/test_proton_code_live.py
1d114f0c67f6b271225d93f563392a15ec134138bfcdad38ab315f0067963b0d  candidate/tests/test_release_archive_gui.py
f820cf9090c4c92860dc32c3a045e1109922c05653e7ee8e97493a74d75edbd7  candidate/tests/test_release_archive_web.py
3e49221fab2cbb95b6400a61d481e028937e2b23a7f83c14b66ad3c1aa3a9cf9  candidate/tests/test_release_archive_window_readiness.py
7825422c78ce0f7bf82c1b5e89a21097a39a8844a38d943dc033b40692589cf2  candidate/tests/test_release_ci_summary.py
54ff4635d36770e38457d3b6731664b1b9e9326ef497364e952da5335fc55204  candidate/tests/test_release_provenance.py
20054c64636e97048af7c02e60354f3b46b5d8848322dbf361838f2302b40ebc  candidate/tests/test_rotation_journal.py
15695562b09928b463630c3a9a5ad44527f676807c3282e420023d56eba325d8  candidate/tests/test_selective_admission.py
e0784139eb00632a4834c1a6b262bdf3290859fe922e01e4236187f864fd2f43  candidate/tests/test_selective_vpn_range.py
00b533e189726fcd940b58d129305895f72257c8652a17ae1e44d9982eeea9ef  candidate/tests/test_shutdown_invocation_acceptance.py
83c62429c3349c0213e739efd83c16f5d6dc2fb01723a0b30753fadaa7616952  candidate/tests/test_singbox_attestation.py
5208716b183ad772e02e6f325841f7fc4fb30c53e289c5d8473e5eceb75ad8cb  candidate/tests/test_singbox_generations.py
f961843e61fe89b9bc7359ecf3b7490fb854ab533dd2d7d33fcd7e5e42cb6d2f  candidate/tests/test_singbox_live.py
a3d6a02f2d1297ca9f7130dc8b6ab69ed2e671b49ada1397b2a4ba8b004715b1  candidate/tests/test_standalone_cdn_compare.py
0df16f2a92b2ea70773cf99edd602af6a08a386bb203ed99e33537dfc33646bc  candidate/tests/test_standalone_exit_evidence.py
1b6d56e8023e10b43b225c059d1721db0b112a892718b2617eba422f3026921c  candidate/tests/test_state_db_live_audit.py
1a32b9645df5d65b1efd91ece34f4e008148645c1a6c01b36d5016fc4cfae73d  candidate/tests/test_store.py
b29f69290eb4a6ec5e43439bced324ac2fa3e1659f5130b25b8f3249a26d30e6  candidate/tests/test_t11_panel_login_check.py
874f5da68f9a1afa74fec2a8c5ffec17fd3cbc58a320a65f626c1b8afaa99ab3  candidate/tests/test_thinkcentre_acceptance_plan.py
e69c658d4b2c0f522cc6a1d93a2bb7df167e27766366b5f50e9b651cffec68e2  candidate/tests/test_usage.py
06527d914a70437849911c3b6bcf2952e892008313d4cc20d6bc5e971ebca4f1  candidate/tests/test_verify_apk_update.py
cb574ec9e79a0cade38c0943e12569508a468203845685f87506546fba563298  candidate/tests/test_vpn_ui_dashboard.py
4b76e754ce34eb9ac2de98ce6e720b7daea8a2a46bfaf31c51d7a3fe56041b78  candidate/tests/test_vpn_ui_map_visibility.py
b1968a1293d2a32ac660c5d5436d84de9cbbed96fe545859808602c5bbfae90a  candidate/tests/test_vpn_ui_sidebar.py
64fd614b946783d1281b18a1daab3954cac5659916f219702425eb5fb6e9a4fb  candidate/tests/test_watchdog_progress_gate.py
fdab8d3e2c537cc3e6df877e408791cbd298fb79690c6605c8cda37796942e2f  candidate/tests/test_xray_outbound_layout.py
51770e2340de649721bb01b6389ca318cd72564009c72da91df17865ff7d2854  candidate/tests/test_xray_restart_sections.py
35c57d1e76e751555b695a515111c0e897e293facd382f9da5062b6a4c148990  candidate/tests/test_xray_traffic_rpc.py
0462958d4da2d3d79f37bcaa8cc6187279632606ffefa1cb2acfdd28fcb87a8a  candidate/tests/test_xray_transition.py
9d86b1f7dea7c10b11b707005b6158f27aa961619aaeba06933f07deb59e0c0c  candidate/tests/test_zapret2.py
84e1029827f9702c835c0456286d8cd7b90f723ea464164e90223f903f350dfa  candidate/tests/test_zapret2_panel.py
e70535617101847e4392b509c1cc03d5ca99354c5951aa3b89900fa57ab9c6c1  candidate/tests/test_zapret2_redirect.py
2e1268d10737a05f862d925aed34e1a071efd5f82307c31bb9b0689ed2b8d527  candidate/tests/test_zapret2_status_reader.py
73cfd065623e447e4e864834645e4fd304e23eeb7ecf3432be60c91bf4632e3e  candidate/vpn_ui/xgw/panels.py
e93f2979e958bf6bc1db26b789ef575e8fb3cb74533713da1985c451ffd7321e  candidate/vpn_ui/xgw/sidebar.py
f37fd0542ba6ae0696547febd5cf1da677757e407f4d67421ac920c192ae5747  candidate/vpn_ui/xgw/window.py
667dfac07917fc904e5b95f46bf45c5f35d87a8f9f0ed1db163549d0d19a8f0a  candidate/.github/workflows/unit.yml
0c38025b9aa57aac3a0a50ca35149c3e39c7ee4c8c264ec62053cd483f7e6f0d  candidate/docs/helpers/acceptance_test_gate.py
e2259cb3ca5843655b5ee79931dd0fb3ea5eb60313cdb7678d82456569a32d0b  candidate/packaging/README.md
a985076b66881c7de1ae26c1b0da2acc44d1ef6bd464f4734ecf9f061cbfe74e  candidate/packaging/verify_release.py
716b1ed0bd6f4170d6604cd25849af36a3b77e549024f4bbf2cc986fb6fb5768  candidate/tests/requirements-ci.txt
faa033e9f1dece7078e8950dd1a53751bc3738261f244cc23f352e3d69603942  candidate/tests/run_unit_ci.sh
9da366d9f5fb4ac9f959e1bf1806747b715721d71b073629a82e95e3b58cc328  candidate/tests/test_acceptance_gate.py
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
f30a23659e2aeebd19d0a7dfc0cf618731d66835f76b613c0184673fd3a47e72  candidate/tests/test_panel_reads_web.cjs
b50bfae43476d2b9fc8f5ec99eeaf01d95293a6793df60796b273bf5d09fa7e8  candidate/tests/test_zapret2_web_refresh.cjs
500966e749743511fda312cbb4563a4bdb593f834797c3d0c36ff53620354686  candidate/tests/test_gui_qt.py
92341d4db197883aaaca4343247ca1b52d865b80dca305c509456a0e68cdf048  candidate/tests/test_vpn_ui_window.py
e17feb31d9fc5572664f2bddf01f22a3e3f408cc30a22230d014013b330c518b  candidate/tests/test_freepool_diary_collect.py
8eb2e2bd877a36350661acf17497ec561d9b04030e776c1d70fdb148dfa617a4  candidate/tests/test_panel.py
cb8fb0361d3c4f50ba79a0fe737f739a890d23909acb4c57abfc8e254d9b3f54  candidate/src/xgw/watch/panel_read_http.py
be64e7a6ae366b6aada3b4560a76d01600c6a21269385027ddb325b70163a0e2  candidate/src/xgw/watch/appapi.py
57bc686809c75afd6ceede465010d9950fafebf182fdb7ad60866efd977c9657  candidate/src/xgw/ui/app.js
334992a7f984836c5005d14b3c260e151773f9b8648619703cac33fe8c6b4a50  candidate/src/xgw/ui/zapret2.js
cd03f1422be04cf348b439a877cebc390c384b92379490356b06159c9eb805c2  candidate/src/xgw/ui/index.html
00f0eb21b52a96037c98e28693c3d058addfa60d0b09fa440a80815227d7419b  candidate/src/xgw/ui/zapret2.html
82798d469ddd85385dd652be5acf97a77def508985f17496652cec76a6acd733  candidate/src/xgw/gui/bundle.py
6653e0a6212c8da2b5be04b89df13016d24a3e708881364dc7a7df2d0de88ddf  candidate/third_party/zapret2/UPSTREAM.json
d4755d0bdd453e25953ac75c8f629136f84f9d67f19179d7c8278aacd656d710  parent/src/xgw/actions.py
ce8163ea2d1702660eee4ab072fc4efaf1898185b86f61bccc62f9ee7b36d555  parent/src/xgw/apply/singbox_generation.py
35335f38512b6ff5566be3ded04855937e3074bf0c709cd8a153c860562373af  parent/src/xgw/apply/singbox_process.py
d951e6e8d7f7b032692abf9551e653f656171e751f3dfc058101b04653fc813b  parent/src/xgw/cli.py
384302c72c54eddeee57384b773b42479a8e90f3b06fbc03b44d56634ccf7d02  parent/src/xgw/config.py
5835c2a2096e9f593afaba060481db8ffd50db1904b081a91533bdc142a88049  parent/src/xgw/cores.py
58e2995a0bfd61a80d37e175a8114bd2d0d60008d5ae33d81e629a8bc7dda0ca  parent/src/xgw/daemon.py
ad1d6ce73a6d24d30d6900f7ce9b9bbd96c9028463dfc96d38b3f4343836f394  parent/src/xgw/desync/cache.py
f3f9ea626c808739b1a6445aec27fe21bcf0d1460b218d8b10a147220142d8c7  parent/src/xgw/desync/client.py
58ed88a78f03f77cbd73f4237fbc0387ce8bcee0c06ec623dd03b9566de38e2b  parent/src/xgw/desync/experiment.py
d853dec8e69ee0fd227acbde626cfd84882626f7c91c582321f87c0d5c6ad027  parent/src/xgw/desync/flowseal.py
f6c560cc4949d0f113d1700a601ea13c4e6984487328367428bae38dac041426  parent/src/xgw/desync/monitor_recovery.py
cb55ee5fb2f565bf7948d524b8122561b081279bdc86ac91b178a56243acc222  parent/src/xgw/desync/schema.py
c11418cb34f4d5a14f5b16cffe85a650e729fe6b5fea54fd8cb1edd85ff01d8a  parent/src/xgw/desync/vpn_control.py
07a2c134d9a7114d940fc7230830e6e6f28f517c1b554d8aba5e882f75549fe4  parent/src/xgw/desync/worker.py
3f9c7f8d944b8a2b7627a40747aae5825b9832b3b23aff760dd707dc6abef6ca  parent/src/xgw/diag.py
bd74caf22292d196e3c0535f89fe51f2475ea96569c3d8521c04988a07fef1bc  parent/src/xgw/freepool/stats.py
4853987b8a42be92f7b2f82c4c343efb0901cc5cd0eabe280e1e4a45a2dbfcae  parent/src/xgw/generator/profiles.py
d4ebd997bdd1249a5b227220ad0a03ec2d8b91a26997a4884bafe301b3f7673f  parent/src/xgw/gui/listing.py
26823edc6ec94fabcb866436d8acba3b8c6d644de84a4594cd9221fe66adfa63  parent/src/xgw/gui/model.py
f58f1e1b2360dc04ea54273be13e0d4772f479ba673cbfe675b3640b0cea28e9  parent/src/xgw/gui/operations.py
b1e4ad8869728be11d19332c5eabda8a29587bc77fa09a9787cf7d63c23c588a  parent/src/xgw/gui/pages.py
e4cf6f1c8993146192ed512d9eb7593f46dcc83d42d7dba31f9d99fdffd04a28  parent/src/xgw/gui/traffic.py
816b0ca7dbcecc95451e880e649e2c77c03fb1437504f66e2f4890c2307f9c14  parent/src/xgw/gui/zapret2.py
75e2d8df2cf9b551c6df8064b06b219f5671a8a4ffd32be2d30e677edf8ed99a  parent/src/xgw/install.py
bbeccf8f96a4c56a65d4860e44992718cb8d2000af6b1ecbe5b7b6eef2525aaf  parent/src/xgw/logs.py
61335881fac3afbce4fab8d0f382c8c6fadbc6cf4dbdf1b95e6689f7fdbe1537  parent/src/xgw/net/lan.py
35686c7a27cbf50513d776e3af5a6ffdf4782275c16ca33590ffd5105fbcbdff  parent/src/xgw/nfqws2.py
e3b7ca93497e16c2db72b73935aa0dec1586f41bc46ed82c4937cfa41972c826  parent/src/xgw/uninstall.py
90e8b6541864b0b41bb3b1f6f9e67952319a7745d2cd28c3b1fc845ed9cd83eb  parent/src/xgw/watch/panel.py
9ea4cf0bd787a912664255138241ab34064f91416b10c058af877d37584e7497  parent/src/xgw/watch/panel_status_runtime.py
2271c546034b313fa27cbd1a16e844c61640f4ad08e4c7ba303e4ea5c9aeef4a  parent/src/xgw/watch/standalone.py
8de7f84cc1d4e329d1e5c84a26073ce030dc4e77a13e941ca371ea7f7314d51b  parent/src/xgw/watch/status.py
56965c6d8713f9055de63b708368b0390e860ddda7e515ba80dfe79059bdeb03  parent/src/xgw/watch/status_page.py
01ba87019f6b7bb545f919b3ef9b9e42c88d53cfd062aa5474412de002191207  parent/src/xgw/watch/status_snapshot.py
cfc5614f80423eaeedd021aa0b0b276c25b14cb5e03e4f06d1fe4d9ca68f1dd1  parent/src/xgw/watch/zapret2_control.py
89cffe606ab38f58c4009548b3174a0d596a474c6312ead09a11272514913037  parent/src/xgw/watch/zapret2_management.py
320ef100364522ccde3f49cef48506d0c62dacd6aa80e33465b2c7bbefb36b3e  parent/src/xgw/xraycore/binary.py
4324ae3147bbae131094e458e17e38abde615baebc85585431f469d21b3698e1  parent/src/xgw/xraycore/service.py
ad30182951661a54cd5eda8eda968b5d501d4ec13135f4cedb42f1e8c4c0c25f  parent/src/xgw/zapret2.py
d516d34b67cf862fe529e04a079a793d4443577e409a0bcfaef206173578feb8  parent/tests/stand/lan_client.py
9b1ad0fc22c4ac2697c7a4688d8353ad47546d73e57798d6e935aad93b0b07c0  parent/tests/stand/test_machine.py
4c65973f93bb55d2bb0efb24359c31be53a42edc484fd76ff20fd02aca9f8f9b  parent/tests/stand/test_stand_parts.py
c6d805e77978f778e22c3c13ff6959498b90bbab407626d6ccc1b5ccc8819cf2  parent/tests/stand/test_stand_tailscale.py
f0c36e2f66cbfb07aeaf62facf5b99cb64e7a3046171b7174e238500910710d8  parent/tests/test_api_integration.py
3d0565fb6dacd9b9a90ea856c4eb8743933314400151fc70f99ef1e732d8c177  parent/tests/test_apply_live.py
61a8cdf5b7d2c23e6b5930d4cdb221a041c65f4ad6596b7c2222f8d8f5a411d7  parent/tests/test_cli_commands.py
c422d1721237fabba16856bd0c25b1984728a0f268f2745d19636b402277e645  parent/tests/test_convert.py
9e39c5a5506f7b539b643c3aaf5be3021100843dbbb10aa12a51b93caf8c083e  parent/tests/test_cores.py
f89a94bd21c7bb8f5765b02f2833bc70267864680dbaa11da3c3afbb3a09d49a  parent/tests/test_daemon.py
99254b97a93f09f9efed42e7dcd36561162459bf6b90a121639515ec954fa1ea  parent/tests/test_daemon_main.py
c771fd8d97b9e192ec04b35c15c7aa216ce0faf60fbad8d7e4d8c8548781a714  parent/tests/test_desync_cache.py
e63a77c82abf67bb5dbc6d123569b3636c21ef4149a4e109b228ba21435b1059  parent/tests/test_desync_event_socket.py
1bfe5c7bdbe90c49e44b7d6d7188648f5d77f7f81af2fdc1343cf1c88618cc6f  parent/tests/test_desync_flowseal.py
91fbbd1de06b34d49e90fb3c63f522e5b60883a5867c50fdf66a6526a72b4312  parent/tests/test_desync_monitor_policy.py
209e28399a4e9eb801b76b53ea713b543e869a171fd038c2abfea266410d1fe0  parent/tests/test_desync_vpn_control.py
c5af90b1b1e80ea97a22f32f623c3b7b9c20f743ce0ddd6bf565df66d0dcaaf9  parent/tests/test_desync_worker.py
ea713bb0ec71fb0b4fde4016b8f052eba16ae4d37f7f8445ca09dae3fdf268e8  parent/tests/test_diag.py
1b6f4594df92989d5d95def815d888659a4ff2b9c826851db481c49ee97e76b9  parent/tests/test_dualcore.py
6016fee1a4f8960242b7cd31ee7dc0af5b467aad4cbe72f611c31f9e7c93eaa5  parent/tests/test_engine.py
3f706d6bf1de39aeeb574d9fa4116260829ccedbdf753a593deacd26a93ce94a  parent/tests/test_events.py
337899395048f627e1ffa65547a6c565d19baa6862abe1994aee666a74eb83a0  parent/tests/test_fq_codel_guarded_rollback.py
fc505bb2ff072f79856b092bd8e26dd962d4c58d27c4613e8fae74634c0c832a  parent/tests/test_fragment.py
01498a8e0bd3c76927a031ea6f197a27c6dfe6e04d62124ac50a63d34d0c3ddf  parent/tests/test_freepool_diary_window.py
b4b3840260a6960e17af80a3376fa7cbea6e0ae42f9a3af0cc06145553f23302  parent/tests/test_freepool_traffic.py
ca7e15f09aeef0401e3a297584e37bae987a814fb27487b7cb467b8ff446d50a  parent/tests/test_generator.py
b16a43df7cc5a01e07bb2dfe5a21ab161ecf0fed433d56a0b352d3f60236493c  parent/tests/test_gui_map_https.py
10e71421837123325b637f4beb14c3185bd206d14554e59b901b2389253eaf83  parent/tests/test_gui_poll.py
db1166665d09bfc00d90196f0702f43bf00191ff5abb1e4cd488dd69a400143c  parent/tests/test_install.py
463d3dd6149f6a44c95f81b38fe8f705450b3fc41d24832cb1acda15e8ccdf82  parent/tests/test_install_code_readiness.py
8a13d18dfb8d85d17abfc1d20b2b5f192295ee324fd126e8e6c48b4291a357f0  parent/tests/test_leak_incident.py
1facabdffed339cedbb69dde5fbdc31feba5b22c1f80dff1398380bee41b6859  parent/tests/test_masking.py
aa25431df2431a544af8d0f0980ede2c4280fe7f4646e288101d79b5cc64e14d  parent/tests/test_nfqws2.py
1e85d90f9eb4cb2ae63390b57287884e8434000e022ce3886332dcbebdb765fe  parent/tests/test_noble_qt_image.py
af1c153800647b8a81b019362ee53d2b8766032845722047d2e9cc806ddfc448  parent/tests/test_noble_stand_cleanup.py
23a226f7b3d5858172605d2e5c95f70db07cdeb097a13ca544a4ca76dada051e  parent/tests/test_noble_xray_inventory.py
c720cb16ce0c383022661beece8548c363e9132b41cc4a1e98d85dced1e2b533  parent/tests/test_notify_page.py
dd2f5c2d63cf3a3efc3b89ef09bb015d3faec011ff5937a5f6966aaac44e14c3  parent/tests/test_ops.py
bdc733fc27228704119f0d3750d75072be4c232da3036e7f0b2073adb8fefff3  parent/tests/test_panel_installed_trial.py
d34e66e0dda5118e96ff48462aff5df315e8afe98c4eaca5de2c9aa41883cd3a  parent/tests/test_paths.py
3cb2f4332d8a2538d0eb4e3072335bafc14006ae6b76c90ff76930c53dd6a68a  parent/tests/test_proton_code_backup.py
58183afe9f815c2cb0bc6c3d782bb15bf15324f843afc7a03ecd48a6d2ceb1e6  parent/tests/test_proton_code_live.py
0ddc0a23398a668f3411607ae2e2a66c9041aa116388ea3dbe510e6d33461f4c  parent/tests/test_release_archive_gui.py
5e705838c1671842d1f8bce641fc3e792428718a10d79b944fa42ed3cfa9dab6  parent/tests/test_release_archive_web.py
dbbd9e392d9722c38d4df93001ee2c34743cc079329709df25da6158fdce4585  parent/tests/test_release_archive_window_readiness.py
0cf98723ddbbcddaec2e96e8c5b7c9ffd4ab53bd385ff7296b87d7760d65348c  parent/tests/test_release_ci_summary.py
15f5a8281d7a43a63ea152a25517a1ea0f5e11fab26de374c53fc664155d670c  parent/tests/test_release_provenance.py
4e5eac5beba5b572b678d7af9ed872e5cda3bfbf04fbfb1e5c7a8252c3d5cd8d  parent/tests/test_rotation_journal.py
13201f8c5b7313524c5efea083965f74c8c363b312331f5502c2c2bc3bf8d553  parent/tests/test_selective_admission.py
1ed155766cd8914ebed8343701dc325d473772b2f162fca9b63cacb21a9db0fa  parent/tests/test_selective_vpn_range.py
ec2fa9084c86b49436d276d9dd3f2c3d8c7c09230704afe7728c79e153a39c2a  parent/tests/test_shutdown_invocation_acceptance.py
b1c7f5c9b28a46c054f9b278f9b204a72a0ed72218aaf5f77049a97176d40b8b  parent/tests/test_singbox_attestation.py
38d2e63a5be30dc054487e518e1dba2f25706980f2aa40c9a92a48903d2c15b3  parent/tests/test_singbox_generations.py
02b37ac2b69ca657b224b6370df8e48e7d9da77d2fb89c03bf6f01c194635c03  parent/tests/test_singbox_live.py
a624a33416573d448700c5ea8aa4e30b726588167c131a9271f99b063b9bf815  parent/tests/test_standalone_cdn_compare.py
7f01d23c11595e8551639bb8f3f36e145fdcee8bfa229f0d205108e5e885f6e9  parent/tests/test_standalone_exit_evidence.py
db1a2daffa0f709c1a7ed6e9ac86103b4187fcb36bb4033c6b89132f15929726  parent/tests/test_state_db_live_audit.py
267c2b086d667da26380a3a62ee708169ac1947770ef40f626649f4695963ed7  parent/tests/test_store.py
6b97f130103a34b2079e120180f1e203eea631c22af6297b37b93a9dabe7336d  parent/tests/test_t11_panel_login_check.py
64ca2ef8e3fe0b1855a00ccc1e15d7f6335a21040d564e64954f9a8dde487533  parent/tests/test_thinkcentre_acceptance_plan.py
1b725238d1154e66efd80702876787f34166ceb8d845df08284fd4e1b35780f9  parent/tests/test_usage.py
b859c19684d6b9ce397c546339c63656ecce633fba5ed22115f519896a9e36fe  parent/tests/test_verify_apk_update.py
37bde6ae29fb49481a3a8cf12fcff54fadef3510866751b24f19f6c75c13cb61  parent/tests/test_vpn_ui_dashboard.py
253e7e236c51db212d646ce20072c015e8166c3ccd68348f9c5dd35d11dc2e5b  parent/tests/test_vpn_ui_map_visibility.py
ad7c327cfb4c1d012820f283e988afcfce761b8745fc8241f50cede32c1ed0a1  parent/tests/test_vpn_ui_sidebar.py
61119adb9f3a1ad6bc44669ecb71a87c1b804f7b144e35128eea69dd8d182bf5  parent/tests/test_watchdog_progress_gate.py
73e3d48a62940f4db3992d886edb9073fa1944c2c2274b02fb3dd3e5e55193c0  parent/tests/test_xray_outbound_layout.py
158be42049460ad43b03b54616b31ff0557db49b296089e0a77a5bd554c71adb  parent/tests/test_xray_restart_sections.py
15a84a4f99f8c233e25d51a92bd7353d9754354257fd3d936f968647237a66b2  parent/tests/test_xray_traffic_rpc.py
8dac1e3e65625be91cc9bd6d850cc91c0379c98a299fd9a3e06e34019b50db4c  parent/tests/test_xray_transition.py
966cc1ab82610262ffadbfa02288f6388e32e5fbd1ecd2521204d363015415d5  parent/tests/test_zapret2.py
c08a0c36bcab699e2b9eb564a53a21d1cebd7c1c290f106f4750add241c72715  parent/tests/test_zapret2_panel.py
2221bef688112c7a47633801e223846ecd70f8768def990d0a82c3a9d6dcb72f  parent/tests/test_zapret2_redirect.py
a034a0d5185238cf7fb0a143e3f6c4aca39b8b7594a2fcc17f118019e4cd89be  parent/tests/test_zapret2_status_reader.py
48e26795c739cdfe694acfef9f68aaacd9def2c22ecc3e194474ad33190137b2  parent/vpn_ui/xgw/panels.py
6f1968240d226666e2f3ee85b5cadd55466729eb252d69f80fb9e776dc9c9f10  parent/vpn_ui/xgw/sidebar.py
30750748975fdc683d9b9fce84af4297a19bbb7ac6e19042a21b6518f96562e6  parent/vpn_ui/xgw/window.py
cf5a6d75db8af7b3609a8c5b7d2cccee0ff8573ec58155731bf93b9d9ff13eaa  parent/docs/plans/MECHANISMS-2026-12-31.md
24b87fcf35fb86e6296e804e4f5e10cc8bd059a5c8b88270f49fe079798dad5d  parent/docs/handoff/NEXT_STEP.md
0b353ae3cb5191a43cd346c0ccb4faf17001e6c4fdd974a60de8362c11c7baf4  parent/docs/plans/ROADMAP.md
cc6734969c402791109661e2a030eb6b57f53945f1cbfd0312559ea17512aa06  parent/docs/plans/STATUS-INDEX.md
1645875ad66c0fb7e00792b3064a4a34fb536b1e7234877b0efd06725eba01c7  previous-report/docs/reports/p1-a31-ci-2027-01-01-c77d96f1.md
237f09f6313268d54a4e0c10e7f22e82951ab58b6ea33067745b4352bd659a21  previous-report/docs/reports/p1-a31-ci-2027-01-01-c77d96f1.json
6eccb162646dbf0f0a209fca7fb7e2dc541aa6a3c6c797b883e9f905a1bbfc81  previous-task/docs/handoff/P1-A31-CI-THINKCENTRE-2027-01-01.md
5f3c805d45bc718e6649c7413e39851819d2a410a0f6114adec2ac1426535f90  previous-task/docs/handoff/artifacts/xgw-p1-a31-ci.bundle
SOURCES
cat >"$input/inputs.sha256" <<'INPUTS'
d041fd912075a99f4cee39338993675d30df78d2b721119c2c92b5ab6026cc41  candidate.tar
d621d4e14da3919221d21a07a8a9d8546913f1a310b9d630324f54c82859b295  parent.tar
3686f33a1b33c44830b4ab868d9d543128d68f00aa81ee6cbf01160c61111ec8  files
INPUTS
printf '%s  %s\n' 21a56a56be65f5cf7cebd9ecdbc23db4ef4e9742f17e03b38f79fb5a401880ea "$input/sources.sha256" \
    08e49e69d469bf901c77b712ade1d8468369d1ec006c8bc29cd5ed2f64ce6282 "$input/inputs.sha256" | sha256sum --strict -c -
test "$(wc -l <"$input/sources.sha256")" = 275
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

Скопируйте только `candidate.tar`, `parent.tar`, `files`, `inputs.sha256`, `sources.sha256` на входной носитель. На хосте выполните `(cd "$input" && sha256sum --strict -c inputs.sha256)` и повторите сверку в госте. Обе ведомости сверяются с ТЗ. Носитель входов подключите только для чтения. Для результатов используйте отдельный пустой том. Зафиксируйте UTC, SHA-256 исходного образа и идентификатор окружения, отсутствие адаптера с подготовки и срок отключения. Используйте проверенный образ Python/Qt из отчёта 6ac4b501 с SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b`. Задайте предел работы VM в три часа с учётом прошлого прогона за 1 ч 22 мин. При достижении предела остановите VM и отметьте незавершённые фазы. В этом проходе используются синтетические данные. Оставьте Android, подключение устройств и живые маршруты для отдельных окон.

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
out="$XGW_RESULT_DIR/p1-a31-ruff-2027-01-01-dff423ce"
mkdir -m 700 "$out" "$pin"/{candidate,parent,home,tmp,runtime,assets}
input=$XGW_INPUT_DIR
test_py="$HOME/dns-env/bin/python"
[[ -x "$test_py" ]]
printf '%s  %s\n' 21a56a56be65f5cf7cebd9ecdbc23db4ef4e9742f17e03b38f79fb5a401880ea "$input/sources.sha256" \
    08e49e69d469bf901c77b712ade1d8468369d1ec006c8bc29cd5ed2f64ce6282 "$input/inputs.sha256" | sha256sum --strict -c -
(cd "$input" && sha256sum --strict -c inputs.sha256)
tar -xf "$input/candidate.tar" -C "$pin/candidate"
tar -xf "$input/parent.tar" -C "$pin/parent"
(cd "$pin" && head -n 271 "$input/sources.sha256" | sha256sum --strict -c -)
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
test "${#changed[@]}" = 117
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

Укажите результат каждой строки и фактические данные. В FOCUS ожидаются 47 отдельных случаев в трёх файлах. Для REGRESSION укажите число случаев по файлам, в том числе 33 из test_build_release.py. Подтвердите проверки замыканий, контекстных менеджеров, диагностических сообщений, пути при отказе и поведения Qt из списка C. Модуль test_build_release.py проверяет упаковку на временных файлах с подменой компилятора. Не запускайте сборку за пределами теста. Повторные прохождения в UNIT не суммируйте с FOCUS и REGRESSION.

| ID | Проверка |
|---|---|
| SHA | В test_release_provenance.py подтвердите корректную пару, имя с пробелами и двоичный формат sha256sum. Семь отказов должны завершиться с кодом 1 до вызова gh. Проверьте отсутствие файла, пустую запись, неверный хеш, чужое имя, лишнюю строку, неверный символ и изменённый архив. |
| SLSA | После успешной сверки SHA остаются проверки коммита, ref, издателя, workflow и ID репозитория. Подтвердите обычный и автономный режимы с подменой gh, отказ при неверных параметрах, отрицательном ответе CLI и чужом ID. |
| COVERAGE | Проверьте оба точных порога 85 % строк и 80 % ветвей. При 84999/100000 строк или 79999/100000 ветвей результат отрицательный даже при округлении до порога. Отдельно проверьте одновременное нарушение. Сравните с абсолютными числами из coverage.xml после объединения семи групп. |
| WEB | Оба файла Node обязательны. Ожидаются 46/46 и 13/13. Отдельно укажите версию Node, число отказов и пропусков. |
| CI | Подтвердите запуск unit.yml на полном SHA кандидата. В GitHub Actions обязательны Ruff 0.17.5 с проверкой src, vpn_ui и tests, два вызова Node, UNIT с порогами покрытия и выгрузка отчётов. Для Ruff требуется 0 замечаний. Сверьте результат с 267 замечаниями в 117 файлах родителя. Отдельно укажите остаток по каждому правилу и файлу. |

Для UNIT укажите число прошедших, причины пропусков, отказы и ошибки по семи группам. Приведите числители и знаменатели обеих метрик. Для SUMMARY требуется 9/9. Сверьте коды UNIT и SUMMARY независимо. Даже при нарушении порога должны сохраниться JUnit и coverage.xml. Если Ruff недоступен в VM, укажите обе локальные фазы LINT и LINT_DIFF как BLOCKED. При ошибке запишите первое существенное расхождение, точное имя теста или путь и правило Ruff. Подтвердите отсутствие изменений в pyproject.toml, unit.yml и списке зависимостей CI. Укажите все новые замечания отдельно от оставшихся.

## E. GitHub Actions

Только Flash. После остановки VM сверяйте CI через GitHub с доступом к Actions в репозитории. Используйте существующий запуск для указанного SHA, если он уже есть. При отсутствии запуска и наличии прав вызовите только unit.yml через workflow_dispatch один раз. Хостовые проверки ограничены Git, сверкой SHA и переносом результатов. Для Actions используйте интерфейс GitHub или подключённый GitHub CLI вне гостя. Не меняйте права, настройки, ветки или секреты.

~~~bash
repo=1521572-lang/xgw
branch=codex/a31-ruff-20270101
code=dff423ce5174162f87b7d5c1a11f3628862491a5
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

После завершения работы в госте сверить ведомость, выключить VM и подтвердить остановку. На хосте проверить SHA перенесённых данных. Исключить сырые журналы, JUnit, конфигурации, пользовательские пути, домены и адреса. Публиковать только `docs/reports/p1-a31-ruff-2027-01-01-dff423ce.md` и `docs/reports/p1-a31-ruff-2027-01-01-dff423ce.json` одним коммитом с `[skip ci]` в docs/thinkcentre-updates без force и без изменения других документов.

Запишите UTC начала и конца, job_id, task_sha, task_sha256, candidate_sha, parent, fix, reads, android, first, base, target, bundle_ref, bundle_sha256, docs_head, previous_report и обе суммы предыдущего отчёта. Обе версии отчёта должны совпадать по решениям, числам и привязкам. Для фаз PIN, SOURCES, INPUTS, ENVIRONMENT, LINT, LINT_DIFF, WEB_READS, WEB_REFRESH, FOCUS, REGRESSION, UNIT, SUMMARY, CONTRACT, SHUTDOWN, CI и OVERALL укажите фактические коды, статусы, причины, счётчики и отдельные исходы пяти строк D. Сохраните changed_files и ancestry.txt в порядке 0/1, 0/2, 0/3, 0/4, 0/5, 0/6, 0/7. В JSON включите inputs.files по трём именам, inputs.sources_sha256, inputs.inputs_sha256 и artifact_hashes для всех файлов, SHA256SUMS, ancestry.txt, двух входных ведомостей и подтверждения выключения. Повторите полные SHA в MD. Укажите порядок строк SHA256SUMS, включая префикс ./ при его наличии. В поле ci укажите данные из раздела E. При недоступном CI укажите причину и null для отсутствующих данных. Отсутствующие значения в остальных полях также обозначьте null. Сеть и изменение образа опишите отдельно с начала подготовки.

PASS требует успеха всех обязательных фаз и пяти критериев. Укажите отдельный итог VM и результат GitHub Actions. Отсутствие Ruff в VM фиксируется независимо от CI. Для Ruff обязательна успешная проверка в Actions. FAIL для воспроизводимого дефекта. BLOCKED для недоступной обязательной фазы, включая отсутствие доступа к GitHub Actions. При смешанном результате отдайте приоритет подтверждённой ошибке. Опишите незавершённое и точную причину. Следующий кандидат получает своё ТЗ.

Зафиксируйте DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false. Установку R6 и переход на другой кандидат согласовывают отдельно.
