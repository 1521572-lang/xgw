# P1 · Совместная приёмка A31 и подписок R6

**Flash · задание `p1-a31-subscription-integration-2027-01-01-07a47c3b`.** Проверьте объединённое дерево двух веток. [A31-P2.2](https://github.com/1521572-lang/xgw/blob/a480f43ed74248dabeadb802dff38c27b00fff73/docs/reports/p2-a31-builtin-theme-2027-01-01-6cd6d8fa.md) принят на первом родителе. [Две подписки](https://github.com/1521572-lang/xgw/blob/86f77594067267fe4b05e19a71a322f342dd5904/docs/reports/p1-subscription-visibility-no-links-2026-12-31-58b32813.md) приняты на втором. В новом кандидате проверьте одновременную работу обоих наборов изменений на синтетических данных. Пакеты и службы рабочего шлюза вне задания.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в одноразовую VM и обратно, управление VM. Сеть выключена с подготовки. Готовый образ Ubuntu 24.04 для Python/Qt. Все проверки внутри гостя обычным пользователем с временным XGW_ROOT. Не запускайте стенды из tests/stand, живые сетевые проверки или реальные обновления. Для Qt используйте только offscreen, временные QSettings и синтетические данные. Для прежних проверок разрешены только временные файлы, SQLite и loopback. Не запускайте реальные службы systemd, Xray, sing-box, SSTP или pppd. В госте исключите внешнюю сеть, установку и запуск CI. На ThinkCentre исключите доступ к устройствам, рабочему шлюзу, VPN и Tailscale. Для удалённой проверки используйте только GitHub Actions по разделу E вне гостя. Исключите любые изменения кандидата, хоста и инструментов. Не снимайте ограничения времени выполнения. При утрате изоляции или целостности остановитесь. При отсутствии инструмента укажите BLOCKED и закончите независимые фазы. Один отчёт при любом исходе.

| Данные | Значение |
|---|---|
| Кандидат | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| Первый родитель · A31-P2.2 | `6cd6d8fac0125ae696a16a660d57695b785c3c57` |
| Второй родитель · подписки R6 | `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| Изоляция FreePool | `d315735e9d6dacbf149bf4795a318ef42c2848e4` |
| Принятые пункты A31-P2.1.1–4 | `87912b6011a5a8ada4d8db7f05d6626aaa24512c` |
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
| Ref | `refs/heads/codex/a31-subscription-integration-20270101` |
| SHA-256 бандла | `09a859a9f7adb32dd374d43bd008521f30beb0c31b668bfed0a9ced9e4399f26` |
| SHA-256 candidate.tar | `8e36a5a3a7f7d5d3c416fbcc6ab86f9e100d8b7b158143c7227180b24562763c` |
| SHA-256 parent.tar | `0ab4af71e4d0ce70af7c0fcd8813f038ae94ecbd93ca7d049b201c886f11cc84` |
| SHA-256 subscription.tar | `fcc937e64cea61567e32189eb8c8418dba65d0af7cf7537b19f806c99d2ba8cd` |
| SHA-256 subscription-files · 180 путей | `1655af9fe69333f3ca7ec5cf214937fce30cfeff7796b7e2a4e9e2588e19be5a` |
| SHA-256 files · 157 путей | `ff2a007b5e19c2f4fdc5a0f21a36fb96559b2cc55b694441df8cb2c0fa3e1e9b` |
| SHA-256 sources.sha256 · 452 строки | `ce944b11f6b623b22f101670ffdd73ffe247f895d05e786cc68258b9f935f010` |
| SHA-256 inputs.sha256 · 5 строк | `009792e5ae30426f3eefe095eb6e600b932bcb08624bd85e9bf9b816aef456ea` |
| SHA-256 environment.txt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |

## A. Привязка на ThinkCentre

Задайте TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC начала. Одна сессия Bash в рабочей копии Git. Все создаваемые файлы в новом временном каталоге.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${TASK_SHA:?} =~ ^[a-f0-9]{40}$ && ${TASK_SHA256:?} =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26
parent=6cd6d8fac0125ae696a16a660d57695b785c3c57
subscription=58b3281389036fa42a25a8b5f7aa589df1578e8a
subref=refs/heads/codex/subscription-visibility-no-links-20261231
sub_report=86f77594067267fe4b05e19a71a322f342dd5904
sub_task=ee01469d65526eb323c9ddf1cf658098be683af1
theme=d315735e9d6dacbf149bf4795a318ef42c2848e4
isolation=87912b6011a5a8ada4d8db7f05d6626aaa24512c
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
ref=refs/heads/codex/a31-subscription-integration-20270101
card=docs/handoff/P1-A31-SUBSCRIPTION-INTEGRATION-THINKCENTRE-2027-01-01.md
bundle=docs/handoff/artifacts/xgw-p1-a31-subscription-integration.bundle
previous=a480f43ed74248dabeadb802dff38c27b00fff73
prior_task=ca5ed7abe41d941d3cfbd4f691980483967972a8
pin=$(mktemp -d /var/tmp/xgw-a31.XXXXXXXX)
input="$pin/input"
mkdir -m 700 "$input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$subscription" "$sub_report" "$sub_task" "$theme" "$isolation" "$standalone" "$accepted" "$ruff_base" "$ci" "$fix" "$reads" "$android" "$first" "$base" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-a31-subscription-integration-2027-01-01-07a47c3b' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
test "$(git rev-parse "$task^")" = "$previous"
git show "$prior_task:docs/handoff/P2-A31-BUILTIN-THEME-THINKCENTRE-2027-01-01.md" | sha256sum | grep -Fx '9cb6cebdec7c54454530f41a922c3c0a341365b26e940df483efcbdd77e7ffca  -'
test "$(git rev-parse "$task^^")" = "cf7cb860e40aad0c8aaf2cf4647b079eb539490c"
test "$(git rev-parse "$task^^^")" = "$prior_task"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$code^2")" = "$subscription"
test "$(git merge-base "$parent" "$subscription")" = "$target"
test "$(git rev-parse "$parent^")" = "$theme"
test "$(git rev-parse "$theme^")" = "$isolation"
test "$(git rev-parse "$isolation^")" = "$standalone"
test "$(git rev-parse "$standalone^")" = "$accepted"
test "$(git rev-parse "$accepted^")" = "$ruff_base"
test "$(git rev-parse "$ruff_base^")" = "$ci"
test "$(git rev-parse "$ci^")" = "$fix"
test "$(git rev-parse "$fix^")" = "$reads"
test "$(git rev-parse "$reads^")" = "$android"
test "$(git rev-parse "$android^")" = "$first"
test "$(git rev-parse "$first^")" = "$base"
test "$(git rev-parse "$base^")" = "$target"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" "$subref" 'refs/heads/codex/a31-builtin-theme-20270101' 'refs/heads/codex/a31-freepool-isolation-20270101' 'refs/heads/codex/a31-standalone-cache-fix-20270101' 'refs/heads/codex/a31-standalone-cache-20270101' 'refs/heads/codex/a31-ruff-fix-20270101' 'refs/heads/codex/a31-ruff-20270101' 'refs/heads/codex/a31-ci-20270101' 'refs/heads/codex/a31-reads-fix-20270101' 'refs/heads/codex/a31-reads-20261231' 'refs/heads/codex/a31-android-20261231' 'refs/heads/codex/a31-wave1-20261231' \
    refs/heads/main refs/heads/integration/proton-ui-20261211 refs/heads/docs/thinkcentre-updates >"$pin/refs"
printf '%s\t%s\n' "$code" "$ref" "$subscription" "$subref" "$parent" 'refs/heads/codex/a31-builtin-theme-20270101' "$theme" 'refs/heads/codex/a31-freepool-isolation-20270101' "$isolation" 'refs/heads/codex/a31-standalone-cache-fix-20270101' "$standalone" 'refs/heads/codex/a31-standalone-cache-20270101' "$accepted" 'refs/heads/codex/a31-ruff-fix-20270101' "$ruff_base" 'refs/heads/codex/a31-ruff-20270101' "$ci" 'refs/heads/codex/a31-ci-20270101' \
    "$fix" 'refs/heads/codex/a31-reads-fix-20270101' \
    "$reads" 'refs/heads/codex/a31-reads-20261231' \
    "$android" 'refs/heads/codex/a31-android-20261231' \
    "$first" 'refs/heads/codex/a31-wave1-20261231' \
    "$base" refs/heads/main "$target" refs/heads/integration/proton-ui-20261211 \
    "$docs" refs/heads/docs/thinkcentre-updates >"$pin/expected"
LC_ALL=C sort "$pin/refs" >"$pin/remote.sorted"
LC_ALL=C sort "$pin/expected" | cmp - "$pin/remote.sorted"
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 09a859a9f7adb32dd374d43bd008521f30beb0c31b668bfed0a9ced9e4399f26 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git diff --exit-code "$target" "$base" -- README.md config.example.toml pyproject.toml src packaging vpn_ui third_party
git diff --exit-code "$parent" "$code" -- .github android docs/plans docs/handoff packaging third_party pyproject.toml
git diff --exit-code "$parent" "$code" -- tests/requirements-ci.txt tests/run_unit_ci.sh
git diff --name-only "$parent" "$code" >"$input/files"
git diff --name-only "$subscription" "$code" >"$input/subscription-files"
test "$(wc -l <"$input/files")" = 157
test "$(wc -l <"$input/subscription-files")" = 180
test "$(git rev-list --count --first-parent "$target..$code")" = 13
git diff --check "$parent" "$code"
git -c tar.umask=0002 archive --format=tar "$code" >"$input/candidate.tar"
git -c tar.umask=0002 archive --format=tar "$parent" >"$input/parent.tar"
git -c tar.umask=0002 archive --format=tar "$subscription" >"$input/subscription.tar"
git rev-list --left-right --count "$parent...$code" >"$pin/ancestry.txt"
git rev-list --left-right --count "$theme...$code" >>"$pin/ancestry.txt"
git rev-list --left-right --count "$isolation...$code" >>"$pin/ancestry.txt"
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
git rev-list --left-right --count "$subscription...$code" >>"$pin/ancestry.txt"
printf '0\t141\n0\t142\n0\t143\n0\t144\n0\t145\n0\t146\n0\t147\n0\t148\n0\t149\n0\t150\n0\t151\n0\t152\n0\t153\n0\t13\n' | cmp - "$pin/ancestry.txt"
cat >"$input/sources.sha256" <<'SOURCES'
0b895353f8ea777cd0bed0b04db2f230fc91c87ca52083b1d6da4d80d056b8ed  candidate/.github/workflows/linux-release-provenance.yml
667dfac07917fc904e5b95f46bf45c5f35d87a8f9f0ed1db163549d0d19a8f0a  candidate/.github/workflows/unit.yml
01650716db98b7e1268d2a8f3899cecc230691de828eca1ecad806cb8f81ac96  candidate/AGENTS.md
0c0105006a95db8d7e86f95da29271eb2b46cf9d845d825ba3c5453ea2469def  candidate/README.md
bbdf6430188af5f75aecca5be53683afb1e543694c73dc43cc62ba56ca4fdb5c  candidate/android/app/build.gradle.kts
2b5bd7cb39ab17e792839f7fcd487a667d8a7a6807be480ead348d9c14e7bf03  candidate/config.example.toml
24b87fcf35fb86e6296e804e4f5e10cc8bd059a5c8b88270f49fe079798dad5d  candidate/docs/handoff/NEXT_STEP.md
886675a234835a7020f66916ff23f122a83a0c65e2e5c10a51f024ded88549fe  candidate/docs/helpers/acceptance_test_gate.py
59f302f661b1d55f14097f26f995be84b46a6ac7cc2ddbd9854a10c0bf60dcf6  candidate/docs/helpers/gui_dashboard_demo.py
2fcec42d7dd62c32ba1bf4973b50b2097e866828d6d1807eea8a4b438b6b5b75  candidate/docs/helpers/headless_playback.py
c944d5a069c52d0ec7c20ed57a30ec10f3fd4538957231063dc63c79c844d97c  candidate/docs/helpers/noble_browser_recovery.py
4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  candidate/docs/helpers/noble_qt_environment.sh
be800fef3eadee7b5767ee105a5458b55753876aeb10389a9c130e7d64eff5fd  candidate/docs/helpers/panel_sqlite_profile.py
4c8838a29952083d9c6efd0e2a7be75af0c259f72d2308cddcbf58aed5571789  candidate/docs/helpers/panel_state_profile.py
4d9c61cddc2ec144dd66301a19348a69d7f98a87e71aaa749e38893687b2a867  candidate/docs/helpers/release_archive_delta.py
6ba17b71b15cecc3025c73230b264a0227c3497579a716372a0115bf486bfaeb  candidate/docs/helpers/release_archive_gui.py
fb057e33a06e5249db9665d98314b799e8c3cbc02254bbce313dc5c2f6bd5000  candidate/docs/helpers/release_archive_panel.py
4760af447c2f2306942bfac4910b7ae2dcf4f4673fb1110dce013295f45544b9  candidate/docs/helpers/release_archive_web.py
4d12787a6df7bdbf610a2d94fe11db46f92c1735ca14e7049245f13da50592ff  candidate/docs/helpers/release_archive_window_readiness.py
ca8ebefb23eb127bb32a61c1e139e041e03ac4e9269ceb7243f35483270ea9c9  candidate/docs/helpers/release_backup_window.py
0fb133a9577568d72b39869e4b72816ca042ff7a93bd40cc3a3cec254012be95  candidate/docs/helpers/release_ci_evidence.py
04cef4a922a61ce6f0b0154839675094299e29cd4b3a0ea3abbf10caadcf234d  candidate/docs/helpers/release_ci_summary.py
644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613  candidate/docs/helpers/release_handoff_bundle.py
ad7c10341580d2230a63f089d5bed9f879dd3dace3d553d895d3195dde318ba4  candidate/docs/helpers/release_health_watch.py
dea9fde61158ba02f8c6e299e4eccc44f3d2c79ddfafc31519f617fa943b5b24  candidate/docs/helpers/release_mobile_probe.py
337470f9d82b15b842b9212fcd59549a70952086e34b97b48422c822c0e13484  candidate/docs/helpers/release_mobile_regression.py
c65256802db856bfeecdeade9d57efd761ed0eb37d5d0ea4acbca1b4a9507791  candidate/docs/helpers/release_native_audit.py
74900a06c679eb0436a82170cecc0303957f5667750a66dc6258480aa9afb13e  candidate/docs/helpers/release_panel_snapshot.py
cc87af218ec213725f182bac944284cbe98b09b55bcc1116c5973f9c3e791679  candidate/docs/helpers/release_pool_replies_probe.py
84121f598037861f26e15310d7288f70a7522312a42bd127fb32e7ee3b0dd508  candidate/docs/helpers/release_repack.py
9e28427c7f8bc8a9d783e1f8908eda4f8232e297f230021c78481bbfa8a57513  candidate/docs/helpers/release_selective_probe.py
a82e82d6fafc4073599519345b60843a559b09fbf9e4556b59232038fefce52d  candidate/docs/helpers/release_subscription_prefix.py
e4ccfdd9dea461e0cf2983585df677e76f9352e544fb6fd6d546abbc37bc8a90  candidate/docs/helpers/release_subscription_probe.py
5b810410d85e983aa395213eebe5d447ce877f27cb12b21114546bdec7a8333c  candidate/docs/helpers/release_subscription_ui.py
8c6fe2158b0a3ca751c64176e2b3c8d8f0f87994a4c763832eaf6a40ea5071bb  candidate/docs/helpers/release_web_rollback.py
dd8fc3474f0cc9e40ef01895b783df1c3bcf6b516596eae024fe914986bff5af  candidate/docs/helpers/rotation_journal.py
5bdaf2c2b60b3d221340b9c298078d173d3eb1a0f960cdea9843b8127d012ddf  candidate/docs/helpers/rustdesk_session_evidence.py
94922126828b9224f4a0b75d547c9cbb541b60ff42effdf439b5ddc632cab89c  candidate/docs/helpers/selective_admission.py
7da7475b009f4dc6452271cf6f3da44e1bdc390c40106b2effe49215598685aa  candidate/docs/helpers/selective_day_evidence.py
d5598fe1704e7e4bba46cb121ed575643b377f224dc12b4c56077bd1ff018ff6  candidate/docs/helpers/selective_fallback_evidence.py
cbdca5d998da825a5febeb81519a8787c7e086873be62dbef631bec5729ad411  candidate/docs/helpers/selective_flow_evidence.py
814b7e1d0e93a7b1fb48da1866256d141a7a262b4c869de12f247f20cf0b3d48  candidate/docs/helpers/selective_media_evidence.py
b1ecf7ce4c7180c094a8e0f7641f64cf2b85960db681ad780dc9f20afc864748  candidate/docs/helpers/selective_split_evidence.py
949f3d7decbe77b9316071a13e699035cf16e914cbc7c7f6dc8ff236ce6dfe3b  candidate/docs/helpers/selective_vpn_range.py
c94e863b941bc93d488ac61470df4970f240209d21ac7de3fcfe45e73f92be84  candidate/docs/helpers/selective_vpn_seek.sh
f213ca1e5c08ac350ae94f6a4221fdf7b5c06c2931e7632ec0305670cf6b9ac6  candidate/docs/helpers/standalone_cdn_compare.py
bc3326c8d667031862fcdaa0679d0154400277f275d353e58dd727c4aa90240d  candidate/docs/helpers/standalone_return_live.sh
50b31b7d59eecb2b6c26e7338d1cbe4a01b7f143630f0200967ffa74d7b8d42f  candidate/docs/helpers/subscription_browser_results.py
c6cd6c90413d0a35700c19271fbce871b096a89637f95fa57172c60a9c0039fe  candidate/docs/helpers/subscription_choices.py
a308a243f636995fb48171dd6f7228040b0e3a1bac179985848888d9c5b7769e  candidate/docs/helpers/subscription_ui_session.py
40e0345d629e3f3e597e1f6d1427d8701b45fd958cad84bc16c83f9463ea3e56  candidate/docs/helpers/xray_restart_sections.py
cf5a6d75db8af7b3609a8c5b7d2cccee0ff8573ec58155731bf93b9d9ff13eaa  candidate/docs/plans/MECHANISMS-2026-12-31.md
0b353ae3cb5191a43cd346c0ccb4faf17001e6c4fdd974a60de8362c11c7baf4  candidate/docs/plans/ROADMAP.md
cc6734969c402791109661e2a030eb6b57f53945f1cbfd0312559ea17512aa06  candidate/docs/plans/STATUS-INDEX.md
e2259cb3ca5843655b5ee79931dd0fb3ea5eb60313cdb7678d82456569a32d0b  candidate/packaging/README.md
0b700c892719e303d9bdef6a2eb2a430e7e5d9b23603ad6838171d7b9c0e4e26  candidate/packaging/build_release.py
fa1a9b9e1a0001b8576e051263da61e4087f6ad6fef6fc515b4442735ba09656  candidate/packaging/install.sh
c4c2334a4efa21759b1d796bb9dad91e7691ac527f1a8a61e6b471e2049c3043  candidate/packaging/release-files.txt
a985076b66881c7de1ae26c1b0da2acc44d1ef6bd464f4734ecf9f061cbfe74e  candidate/packaging/verify_release.py
bc52337e51d422414870af87962f286361c725db25c17eeca964453bd32003f8  candidate/packaging/xgw-fp@.service
a61346fcf010f7d436fd564ecd02c44e145eb087f1b2e6543c4e7d9898010b72  candidate/packaging/xgw-singbox.service
62ff70256b26eca4e057a4bb5819909124960b1812da2de74e3566fca404c5f6  candidate/packaging/xgw-xray.service
2dbddde3733f843dac290cb3a080a16a683ae015a6475bd0adea5cf41775456b  candidate/packaging/xgw.service
bea981f365c5b51911f92afe82b1e67c0d083f28c2c2dfad738634811b3ca462  candidate/pyproject.toml
326c7fa9edb8c58bd31607ef3ae065846597a719dd2413d459d1694d4335040c  candidate/src/xgw/actions.py
e4fa31c94202e5dbd759e549324a3fd8dbddc19a9ea830ad8f1dda5939ea5b35  candidate/src/xgw/apply/applier.py
1cb1c90ab25c092d165bd57e7c41f2abce9dbd63a5ad531c5d5c0143ad4e6b66  candidate/src/xgw/cli.py
dcc3a99f7feeb3d1d4dd645257967a2509082683542eb3caa95b842ba9303636  candidate/src/xgw/config.py
a1c8671be6ceb90c943b101a0426b33edb3826304221a7becc3a2003c45c4c7a  candidate/src/xgw/cores.py
bdd2154ba055b73147b049a0865eaaa75f3a4de7eadc7b7d4eed20a64c11b255  candidate/src/xgw/cost.py
5ec771fbe56b574f19deda2c03bac4f207247ea762605620e691108b48516c0b  candidate/src/xgw/daemon.py
56106d140d7de87a4654a10f9b043c0859fdfeeee8066742534d8d5c4ed0f30e  candidate/src/xgw/diag.py
bed6093540b5dd45fd3b2feaa948dba061df3445da03cf83b4885922f57a612b  candidate/src/xgw/engine.py
1b3ceb4254ee790076e28f667204f7f3741e504c429c1f0d9ded50ec4edbbc97  candidate/src/xgw/fetch.py
beddd0916d2ee5ce592acd910a3cc8b539b16d1a32660bc05f477c2a6a654f3d  candidate/src/xgw/freepool/agent.py
02b4c08440142a04ac8bd1e33aef5c045014bc86475d90cf7c5a6b40580516e1  candidate/src/xgw/freepool/backend.py
888f7c5d46af6790d7b1a758f4ec700502d225dd7c578cf19aa9cc377ee36686  candidate/src/xgw/freepool/models.py
82d31d5ff6dd9ce589d5af05e7e876ccdb9cb50d8422b146998bc34b2910c6cf  candidate/src/xgw/freepool/pool.py
9ac7759b768a9a7cbebbaeef712539f4879ad2f03523ece3c80c9eed50aaa52e  candidate/src/xgw/freepool/probe.py
fb580c4ddb705b740a910097638cdd7702f1f441ffb6f0d068e5d053023e5476  candidate/src/xgw/freepool/selection.py
be887dc07c874fd16b59606fa753c0ce23ab4639e43d99a2391d511b769ab191  candidate/src/xgw/freepool/store.py
2e45e79ed942f17ed75220997b049ff0a051a69c81c84130541118f9f396b48e  candidate/src/xgw/freepool/traffic.py
7a05b36815c45a252db848b0914275961fe90de235c4c94c7e5c7bf2ad4549f2  candidate/src/xgw/generator/builder.py
9858039d6cec7e40a8d3aa51c73b4e003e2e1f822587d71c6c6baba760f3a237  candidate/src/xgw/generator/phone.py
75a9eaa82952c3945f30a00a70eca949dad4629412fe83bf6a5084069dcebd50  candidate/src/xgw/generator/singbox.py
2f1452d505bf0b1eff3304cf19ccad6b1a2b54c395ea12beea223837cdf0dbd5  candidate/src/xgw/gui/app.py
82798d469ddd85385dd652be5acf97a77def508985f17496652cec76a6acd733  candidate/src/xgw/gui/bundle.py
c517a77deae35aaf13610dcbd1859c00cb2ab7c213fa79d5c30ca3094a7158ee  candidate/src/xgw/gui/client.py
0977d24d51083845572251dde587bc842df8a187f63f34735d2123b8224e8d81  candidate/src/xgw/gui/devices.py
860118e7f93d54f2529534643fbae02e0db3aa2d1dfad65733bdd6c56308de61  candidate/src/xgw/gui/listing.py
0a19b35cba49132c71183388e71428c54504d4517d1f567991a52a484afac61a  candidate/src/xgw/gui/login.py
85b8df994d5fe18664484ed881472687a0f4a8f7d08bd0222e44fd231cace915  candidate/src/xgw/gui/model.py
2070e9b5f737eb4b035c17de11f98143ef69df6349c10700c179a413318ae4f9  candidate/src/xgw/gui/operations.py
7fbe495a61049e1043c8ac07e0bff18b1e6b9e79e7a9f890f902168a0a3610c5  candidate/src/xgw/gui/pages.py
ddbaa85795431f7df83e83630b055ef0af0695b9a3a8185505990669386a6369  candidate/src/xgw/gui/proton-files.txt
a29c8a0d9d7ae26bba11ad5ac94377e870b8f4452b563a583359623b37bddb78  candidate/src/xgw/gui/theme.py
2f80a864d0ae647385e45d9d813590c41bccb1714c1a805d44da12d82cfeea3f  candidate/src/xgw/gui/traffic.py
5c20da147e6e3fb64437ec34e7f3738bcb2da12aecdfe63c773f7c4ae65c436d  candidate/src/xgw/gui/widgets.py
3d91b0a02a1a89c8c5f968f2c3413d109639a20e4fab936e8aab777fe678882a  candidate/src/xgw/gui/window.py
2ed077a82380279db66bd6d1f532a15ac83054af8dcb0efc659d0adb93a885d9  candidate/src/xgw/gui/zapret2.py
1944543bdf99eb2af6a6cf396a60d7dbb3187c8796b84e8486ff64f29ef5378e  candidate/src/xgw/install.py
55b701c245ec8e42698d302a896f2a8756f8c29c3cd6ec00adbfb70e55666f14  candidate/src/xgw/logs.py
affc4052ac03af346b2a100dcedb046b63a5cfcae4fcdd8ee2c3382b86dac40f  candidate/src/xgw/managed.py
0cb490612a06c25d893b3be43654a7951a38e0cca2fc098a08fd7624bff17afe  candidate/src/xgw/masking.py
f0a7d6d452f8ff8d064f478afa8b2e96071317c5213363e568a7effe262e5a9c  candidate/src/xgw/model.py
c7ba9b01a949f32a136cca53a6cd7f8fe1b7fefaa13f35b5e36b8af8f476932f  candidate/src/xgw/net/capture.py
46321a67163d438d2885c958c4448513b2e1375d706b3f3351689ad6e66cd523  candidate/src/xgw/net/nft.py
b1b1ead4308fc0edd969a70a22c00ebb4c3693adf018b07df75de4c0e23175b9  candidate/src/xgw/parsers/anytls.py
14be6c7b059ecc688454560fcb5b1f363b6bc17243ab0c568b40b2473e849c18  candidate/src/xgw/parsers/common.py
472295f2b78ec347565cdf10734d0c724638ebdfc87fb214448d0ea36a6e9400  candidate/src/xgw/parsers/convert.py
df61a3b53bb6ee4300a18e2bd2814781e1cad65c24e082fc1f0bec3308753b75  candidate/src/xgw/parsers/tuic.py
8516f2563122fda017f7d3a995b6e992e559b8801e89116fe9464b536bc45a2f  candidate/src/xgw/parsers/wireguard.py
2555f1a8a5f16ff42c2a4197c8f71b13a3e8c7f572f66907abc002b281d2cb95  candidate/src/xgw/paths.py
ec5b5ad8789ea71185ef4d2ca7610a59ab0874ce5d14bd9eeba2f48f8bf30e85  candidate/src/xgw/reality.py
e701376eafe1fa3d62d09084752d5e86029d1e3a2b5e50bb524ab7e51cf40b2e  candidate/src/xgw/sbcore/binary.py
ffbf49ecd75ed27c3729e57932ad272e351144c423d72afc499c955c327f0c3e  candidate/src/xgw/sbcore/update.py
6bc437e50ea085f05e325036d75533e6267f71a5859dda067bd675466621d9be  candidate/src/xgw/store.py
1c74418221cd9ce189d8762cea1fd4326aa89de7986b179fd6443291413a4aba  candidate/src/xgw/trayapp.py
57af2e0da6f0a265dd145dc7cceaa50ae86906402944f76d83a921baa125a544  candidate/src/xgw/ui/app.css
30f94c863f8506f1fe1b4c8b54b30096aa800de81b6fe0bdbb995149adc3b5a5  candidate/src/xgw/ui/app.js
8e79bbc6bc1e18fe1d50a50172dda7246c3d61fcc9676b8bc88f17f374f658b8  candidate/src/xgw/ui/index.html
434f929fcc75c0df4fb1f80cd973fd8eb12e1b00e476011fd84df156c4fcaecd  candidate/src/xgw/ui/zapret2.css
4dcffe324eb453a4865927b1158fe3711195332c9e9b2a83b84e42049b4c0400  candidate/src/xgw/ui/zapret2.html
47d460d53a7b624aae40ddca3a101ff2400d6495454a3ebf03914b2f717473da  candidate/src/xgw/ui/zapret2.js
be64e7a6ae366b6aada3b4560a76d01600c6a21269385027ddb325b70163a0e2  candidate/src/xgw/watch/appapi.py
c324c59d8d2364960e5c399c318de271d8c98b056493b12a939530b4d943c020  candidate/src/xgw/watch/checks.py
f56f44b978e49061dff63627fc9f03e9e3a751bffbceba79995e184ddf5733ba  candidate/src/xgw/watch/panel.py
505b405823e8bfd0296c168621c808d8697b163ada3ef7344c21f0215d818419  candidate/src/xgw/watch/panel_netcheck.py
cb8fb0361d3c4f50ba79a0fe737f739a890d23909acb4c57abfc8e254d9b3f54  candidate/src/xgw/watch/panel_read_http.py
82bb77bb6e763e420ad765fc7001c71fab47f6e17e7e525a7de3fecb13234d8a  candidate/src/xgw/watch/resolvers.py
0ac772bb0c890e8447a2a031b65a76c2e24a7ab81c3a7005f8e276a4298d4eda  candidate/src/xgw/watch/scan.py
603bb49046d7093dd8424c962ac1c2f35a5cbbd3986e0179df16b378666ade22  candidate/src/xgw/watch/shadow.py
47957a6803b65795e0b0c1ca65844b51a6b369b1a696e5fdf828e01c55100eb6  candidate/src/xgw/watch/status.py
2adcf07f913396eab037917ff94ef6f8d6409bb85983b45b0ce6a0bff0321559  candidate/src/xgw/watch/zapret2_control.py
ac4f1b7f162a7fee4f6276941f9eb442b7c986ca72e6b04be4a7c8771f269633  candidate/src/xgw/watch/zapret2_management.py
6a4de90f0d40bec52f24047b30cebef43120ab67a006f5d15b3d79a1e9d545b7  candidate/src/xgw/xraycore/binary.py
7b6304e43e91db261c44fe4be273f09a6ac3f76a3e6525c44858cd937b7c164e  candidate/src/xgw/xraycore/update.py
3853087548344e4c80baa2596dec37e44c32ea69a654966ffeaafe5df7c76dee  candidate/src/xgw/zapret2.py
ba7367458f18343e5574bf8d6781e4fa6a4c4be48f5b443bd6ec35d3bb1ae70b  candidate/src/xgw/zapret2_bundle.py
47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  candidate/tests/conftest.py
3ea3849888130f76b7507828c6cb7bd3f263db7487b6d65b1c382684d001605b  candidate/tests/fixtures/freepool/vpngate.html
f9cc62ce4ca5f07241ab93213b9575949c60d6b4b6ccd66fcfce842a6f4722f0  candidate/tests/fixtures/golden/full_config.json
3164a37896c09f8dada19f13d3b65a53045d650d28a7606f5d6e50f0926e2a0b  candidate/tests/fixtures/gui/state-work.json
57d5fd064c99696ea11281a973c26b5ef11adb9b3b1bcb8d3a2dcf53576b84b1  candidate/tests/links.py
1ef6e758797e0781d1014a8eb8e5bd548d60dd259e63d5fcc1b913ada0a88701  candidate/tests/panel_server_tabs_browser.py
875355ed6b7ac3cc7fabbb09f42b566418d20e9fe71a4866fef5cd71d65ba0c0  candidate/tests/release_selective_loopback.py
23f7649d62d2e36bbfc8b42806d1f65f8bcc9f2a2b05f4f376d052ff7d8be3b4  candidate/tests/release_selective_tls.py
f186246210df01fba79c6c12b30d54cb03553faab1be8f1697710d84552ad1c0  candidate/tests/release_stable_health_pair.py
716b1ed0bd6f4170d6604cd25849af36a3b77e549024f4bbf2cc986fb6fb5768  candidate/tests/requirements-ci.txt
aa2b90c4661ee7b70aa2232b71695022e717dcec1bdd7abe8c77e7866b4e207a  candidate/tests/run_archive_gui.sh
faa033e9f1dece7078e8950dd1a53751bc3738261f244cc23f352e3d69603942  candidate/tests/run_unit_ci.sh
8dc1c918afad5ef34ac25ce1387770f2a7e8bdaedebcd275ccad080584d6b64e  candidate/tests/stand/doh_h2.cjs
f73ad97ec2ce77fe13ba1295535ae0f43fb3697123a7355695a0f696305a63af  candidate/tests/stand/test_machine.py
d3eb649a691113d44898494be1e1451ddbb4f8276e0f66a626b7594acd64cc3a  candidate/tests/stand/test_stand_dns_protection.py
25f3ab33312b91937d5e94fb32b0a282f6ed9d6d489aa7d1b4e55a2d32b4944c  candidate/tests/stand/test_stand_rustdesk.py
9da366d9f5fb4ac9f959e1bf1806747b715721d71b073629a82e95e3b58cc328  candidate/tests/test_acceptance_gate.py
ba0c990d159ae0fc4aabf06e1b6eb87bb9933eee16aa567835409a3ea821926c  candidate/tests/test_applier.py
3eb1d2a959a464776fd4a6037f567cbaebd8940307f5d6a48438da4fdc8337dd  candidate/tests/test_build_release.py
780756ed1b3f51e9aa3d833607eeabe169a0cd3b7826f3a83923d87eb2170b00  candidate/tests/test_cdn_tcp_observation.py
7b36a48f7e7cfd9efb2dfb47507938702be0842d6ab05d09817ca93c0433d5dc  candidate/tests/test_cli_commands.py
cb09eaddf71acf4beb002a7d5086646951cdac6df78f161240a1ef1d3ddedb61  candidate/tests/test_convert.py
c62593306dcb0abfd4ad40c49ad5fb63089167e1660c3bec5a25b3d0ba10f128  candidate/tests/test_cores.py
3f02a61f8b631bc370231d54e8ecaf688051f15b03283c314e47ca05028e67a8  candidate/tests/test_cost.py
1c2ef1e17e1ad5ae8802dcbc3b4f9292d538ffa039d44128bff19d95eaeb4355  candidate/tests/test_daemon.py
dd1b2458b604d2e0927c8360ab46ded32d92cc4390c77cc9e6c967103816012e  candidate/tests/test_daemon_main.py
e5c1ba7207e964de5450785391535b25a3a620a24286f3a065868dbfd425ecf9  candidate/tests/test_desync_event_socket.py
ef14cdd1bf9ab7f375f5607bfaa57f0eb91922c8c5d63a28f2fd13e999d3e6b8  candidate/tests/test_diag.py
9f3129ccb26c23a2e715f38ad3dd8904dce13c3f8df7362a71ef4879c6351c9b  candidate/tests/test_dns_protection.py
94fbc826f1eae36b3043f96c33267adf5e800bca2ab1e9a5522153652a84ec77  candidate/tests/test_dualcore.py
74562dfa10d2a41ba23134e448a100406d26f19086a64126d05d29d0fda327fe  candidate/tests/test_engine.py
364fd20933993c792d71ecf347b0a485040be175ce507ec10c933dc37f729d36  candidate/tests/test_fetch.py
64a619c6a2b33eafb42cbe7accfcc86ce0f63ebb8a44bdeb5060480b7db2a7fe  candidate/tests/test_freepool.py
85479e0924fb411197a6266fe86fda8bc7fe5c18ee89b34d7165adf219964ad4  candidate/tests/test_freepool_backend.py
9ebb378fc2a5ed42c72c36aafabd49cdef60d21b7ef5005d0a91f896a48261fb  candidate/tests/test_freepool_background.py
00fc02049e037f0489263e4ed406040b275ea150266381cd39e41355893417d2  candidate/tests/test_freepool_cancel.py
7cc2be94ee6b9e7fb6872d6665d4b089a9f706e10a6cb73387e0a017f4ef446a  candidate/tests/test_freepool_candidates.py
e17feb31d9fc5572664f2bddf01f22a3e3f408cc30a22230d014013b330c518b  candidate/tests/test_freepool_diary_collect.py
bdf4c23deb80cc3ee8cb37271b181c60a91e42126e2ccfe1bf88cfd817511016  candidate/tests/test_freepool_sources.py
35a95beb9f25de0ec6675ebd3b3ce0f943081c2f21ea922948ba3c5507d8e0f6  candidate/tests/test_freepool_targeted.py
43a7c71ecbd14b04533ace56276d35e6220697b1da15b580e0b2e4ecceca8130  candidate/tests/test_freepool_traffic.py
5655f157e71e5a0337f447952dd15aeb6e7f8ecbc2c7142a343abc3057aa8d5f  candidate/tests/test_generator.py
15894bdf9a77a9150ef7181a7b0ac07fd83de26677237f80b7e38c009f5b88ef  candidate/tests/test_gui_listing.py
609d35fe8b396bc057f3e632f8abfb579606f0bd56d97ce78f7b72dcec09a938  candidate/tests/test_gui_poll.py
f76cf7c0cf6c45b667e0297b7d05198f9dc09f5f1591afed37e3fac23d030ccd  candidate/tests/test_gui_pool_replies.py
8dd8fcb315b8355f375ab386fba5f2c35df84d3246bcf7d9ea139d7c7da31a2a  candidate/tests/test_gui_qt.py
45ee32efd97c0ee467cc3a200d75a47e4bb8c8586daae650fd2298734b19c116  candidate/tests/test_managed.py
45bac7196193fd58aa9cc170d029f18299386bc6bf8000bdecd000037f0155eb  candidate/tests/test_media_range_proof.py
34d7b0332100167893bdf93f3caeb4ba25b1e6eab1e6630b38308b35013729e3  candidate/tests/test_net.py
468f4d2ec86afe35c20ac6f61c5e3f88e1707c27611062bb0a67fa5c592ff1b0  candidate/tests/test_nft.py
060a216542a508ae74cf7301f5586fae1bb68af8c0ce3c441041c4cff90f2147  candidate/tests/test_ops.py
c4d67a1a7415a2e01644d4f8c93cf94faa26a7e10179b16d4eaddecfdf9a2e22  candidate/tests/test_panel.py
0102cddd633c45eb933794eaf903f1c7462c45abf72912b73a61d7416eea69cd  candidate/tests/test_panel_installed_trial.py
d215d7dc0a99defbd8750c444dbb5f4635a39e62ade5955b7f12bea8c0896c6c  candidate/tests/test_panel_reads_web.cjs
57f8db849be0244076699132af90aaea6eef87ccf4bfd25957a907eb34204f63  candidate/tests/test_panel_state_profile.py
c99d01a5399e51931e77b910c607c1360ed3182c9b3563e669ce47642ef5c1c3  candidate/tests/test_paths.py
988ca79bd99eed6cd35d91a145dfba56143691022e93f8dbdc83156f19f89f53  candidate/tests/test_playback_seek_flow.py
e8c668a755e806f4f3b854c40d8ab962ab46e362a48f05d756c7544a2ffce4ff  candidate/tests/test_playback_seek_replay.py
dedb4b67f5d53f297b9fbba98741dc7caae63fa915571fbb7e39fc3cbc210a26  candidate/tests/test_proton_code_backup.py
0a2db2e7f4887231b3a4614688e74e93d474ec46dcdcf9fc045d5562473beb86  candidate/tests/test_reality.py
e91fa1542305160d9f02742a662df5c2133ed30356ef4381b94b567a8a0d7473  candidate/tests/test_release_archive_delta.py
d00bd02cc9cec18886dfc30c90f887e3712e899e73b0b7aa8ca1949d04b4dcce  candidate/tests/test_release_archive_gui.py
3bfb4afc8c24c83fcac79d151d532a4a85c37870b81c8bdf6bec5b327d8526a3  candidate/tests/test_release_archive_panel.py
8709fbfc92efa655518260c0bbaf430f3c10e05a2dad9545f852244cdc9c7362  candidate/tests/test_release_archive_web.py
3e49221fab2cbb95b6400a61d481e028937e2b23a7f83c14b66ad3c1aa3a9cf9  candidate/tests/test_release_archive_window_readiness.py
d58c6b49b783903f5796c761eb57e21dca6cd85397ea28a7e77183aa3a851a12  candidate/tests/test_release_backup_window.py
02b160a063f729f4d358ceca6b77799d01b2faa5db40b0c95e50892cf59f1b0b  candidate/tests/test_release_ci_evidence.py
46ede5cc9bd1ac31e17691c3a1f894d165dfa041f6e1390cd85a94f8cb6fb067  candidate/tests/test_release_ci_summary.py
3b26972caf9a99414b8389d5956725a67b1d11e0cda9cfab9c65c655845f71dc  candidate/tests/test_release_handoff_bundle.py
4cf5d3327c6fb570662a41943d97663f20703640fd6d7ffb95fd726febb9b42d  candidate/tests/test_release_health_watch.py
1ec7ec58a2e46e30dd3d3e681c8ae3aaed65865cf961fdaeb6f7044e84b7f600  candidate/tests/test_release_measured_health.py
97f9e849eec9e7efae0f05d65105bc4adf8ac988b5bb6479b0688630fd1bfea6  candidate/tests/test_release_mobile_probe.py
adb4dbfbfb35568ac39128ae1424119850de3dbe765f5b04d3acbdbae29f4075  candidate/tests/test_release_mobile_regression.py
ebb69b941b67cc999006b2753dc871229bfd0ad8b87b4a71d7e17f90d1ccb854  candidate/tests/test_release_native_audit.py
8878f46c1f53165b9e17cd4efe6a1c57bbe3b1d7400bfa5116a823bf8bc53406  candidate/tests/test_release_panel_snapshot.py
c531bbc25af9a4b857907bdf111a00c60a4c350f7a229559e2aaa084dda21645  candidate/tests/test_release_pool_replies_probe.py
54ff4635d36770e38457d3b6731664b1b9e9326ef497364e952da5335fc55204  candidate/tests/test_release_provenance.py
a84beabc838952a7e40f9cbc86376d7f1c87946523617ea3f46a24c2ef8b7270  candidate/tests/test_release_selective_probe.py
63f9135d66dc9f7a131c15d0bedca271214b44060fdf0525833f480f1ab7a0be  candidate/tests/test_release_stable_health.py
958d0bb347a670cf5451c16450e0585642522f369d589f553b1a9297ec9762d7  candidate/tests/test_release_status_rollback.py
05c7289662b2d3291546d6ba605832742115d85082545c723fea6f7289c2aeb3  candidate/tests/test_release_subscription_rollback.py
ed48951c23f8a49b3576b78743742408b02c4dd00c9efa7c2bf81eb45097c64d  candidate/tests/test_release_systemd_recheck.py
8c6de00363b7aa8207bc4217ce8ed60fd8510ebd5bcd9ee9e208ddd2cb1766e1  candidate/tests/test_release_web_rollback.py
19caff37a9117e581fd133cc5433140c605db6353939280e2f58d93cb8cc07fe  candidate/tests/test_release_window_archives.py
3e206c0882320273004aa8dbef82d574d644d3475fc299ff195f8c0f26f6a256  candidate/tests/test_rotation.py
f3a91589614ee4ae9886aa1451cb8c82fe5ae75c3c29e7cc96abe01f206b7696  candidate/tests/test_rotation_journal.py
4c7475e36eac694d05d0167e16eb1daccacfa962d03694e1bcf0274f86739f4a  candidate/tests/test_runtime.py
5f50e6d50c38ad1046fa68bc96bd71d4398c2d5dcff7ef1e8cf37e5c46ec483a  candidate/tests/test_rustdesk_session_evidence.py
1c05cbbd8ba5905bf76da6ad726f5540f14d68e0c88e47a2f628bd64bade5545  candidate/tests/test_selective_admission.py
be7044350c5d2166cac1da123b20d4c518ec7ed8d6f3f543f94a15a7d68599e3  candidate/tests/test_selective_day_evidence.py
e799b4a296a50f41a3954403ca828f60a46672f5ec55b9f8bf5e3683e2a0bb0e  candidate/tests/test_selective_fallback_evidence.py
6e95dbe2694fbfbad5e4de0fabf2ee415346a9c2e9f0d292b3953deb2a54bfff  candidate/tests/test_selective_split_evidence.py
c35f11bcef45f306ff0245367ab38129ac2fe8aafb8ac4e64c6c0fa1a8f59b5d  candidate/tests/test_selective_vpn_return.py
56466a8c93b49eca70de4834559fcb911bd182fb1f3ff9b3c217464c8b183df0  candidate/tests/test_selective_vpn_seek.py
a2e64cdb0075056b0aa1ed617b085025abe65370c00c8f45036ed69708a9d407  candidate/tests/test_shadow.py
75f346ea0186a06c03dbfb558a0d858390cd22edc21dcdf4ec253affc730891d  candidate/tests/test_singbox_generations.py
43d725f4479d1bd6c8b243c0f5c99ac7d04d4f8fec2dd001fa9d0a8a14b3a4ef  candidate/tests/test_standalone_cdn_compare.py
a429e0a811c30e6e541470241a4424d028409798db6811c94f328b4b489954a9  candidate/tests/test_store.py
c214bda8ff3505ede37a523ca599f65b61749721bf9539d2cb4617cc72fbf25a  candidate/tests/test_subscription_access.py
41a257b0c0cd1e3ef1089eba8eab3c5b495fea5fdd1ed6125dc9129ab2c1b61e  candidate/tests/test_subscription_browser_recovery.py
d3168e59f7f9d3fa591f4b6cda0485fbc256398f3b131cfacee3df7a627b2f26  candidate/tests/test_subscription_pipeline.py
d304531e4bb7ce3d1c01b357a30f0256260d5694867510c2f8ca162fb745992d  candidate/tests/test_subscription_review.py
b29f69290eb4a6ec5e43439bced324ac2fa3e1659f5130b25b8f3249a26d30e6  candidate/tests/test_t11_panel_login_check.py
c99196f7c630aec197bb06c27a4775613e640140ac1cef7d2f5f99d25424ff84  candidate/tests/test_vpn_ui_dashboard.py
4b76e754ce34eb9ac2de98ce6e720b7daea8a2a46bfaf31c51d7a3fe56041b78  candidate/tests/test_vpn_ui_map_visibility.py
14c94c62fec5364f97e7d5354f7732c09b6f048888037a943e6c828ef4c395e3  candidate/tests/test_vpn_ui_sidebar.py
b3a15e92d142256386754bd1a3e033541b89071ddb0d1b5284bfbfc0991966d9  candidate/tests/test_vpn_ui_window.py
fdab8d3e2c537cc3e6df877e408791cbd298fb79690c6605c8cda37796942e2f  candidate/tests/test_xray_outbound_layout.py
6b83df8ff767974b1b58cdf80c2337e787d005febe5fce0be9530e48a83e5c91  candidate/tests/test_xray_restart_sections.py
35c57d1e76e751555b695a515111c0e897e293facd382f9da5062b6a4c148990  candidate/tests/test_xray_traffic_rpc.py
0462958d4da2d3d79f37bcaa8cc6187279632606ffefa1cb2acfdd28fcb87a8a  candidate/tests/test_xray_transition.py
0646c7c722b1d8d04134e2e461367492010105c829b295d492dbb60d237807fe  candidate/tests/test_zapret2.py
aaacdb86af8545851a60889565c829a73b3fc87dd7c511de6319511e2d43262b  candidate/tests/test_zapret2_bundle.py
87975ef57f7a3cd258ab8b2ac45b3ab393d0d481a707b22a8e5200478f35b80c  candidate/tests/test_zapret2_management.py
ed5c386213713417ec44a66775ce744a170bd87c095f356e1f95da71c7d51dc5  candidate/tests/test_zapret2_management_linux.py
2650313cc9efba7eaa3bd0a59b177e5c7ed94eace220904f58a779b9f7078999  candidate/tests/test_zapret2_panel.py
86cc440545aa284a85df075d82771a9ebddef97aa462622ff1cb3c9f52def893  candidate/tests/test_zapret2_web_refresh.cjs
6653e0a6212c8da2b5be04b89df13016d24a3e708881364dc7a7df2d0de88ddf  candidate/third_party/zapret2/UPSTREAM.json
cecdb94b69283ee1efa2e5a25e2140ea32b9f375a071be641a37e34f48336a42  candidate/vpn_ui/core/bridge.py
3237d558e16c5d0495378615b99f67b7070c285e58ea263e2948380985c6d652  candidate/vpn_ui/main_xgw.py
161d6e35834460e2bb4328294ee64f1732447eb9317314b04b27fb30367b5453  candidate/vpn_ui/theme/__init__.py
9badb02aacd87c54a8861c291df2455ead6e320f6862b4dff26977867807b27e  candidate/vpn_ui/views/main_window.py
e4c6658757b954229eff45395c073515986055d185640c455fde9bf3e675c856  candidate/vpn_ui/xgw/backend.py
c87938a3214057c57acbefef13a0d155e411124328ff71d74041f6e8d2aff832  candidate/vpn_ui/xgw/catalog.py
81e544967db84a974b237addac0b9578be76783cb0bd43d3611d1628748c44b4  candidate/vpn_ui/xgw/overview.py
e8fb4ca38cc11001b4a03a8bdd711ef57b8ad6beb8d02c521b1864e8c35dfb07  candidate/vpn_ui/xgw/sidebar.py
8286e657a7a9371b3cb8453f1d0f51a83464b3dd3d29c2e16df7a0a35f80e773  candidate/vpn_ui/xgw/tools_window.py
3485dcaceb8e605ad3be2fa597161a228336963fb138990e184d8b44ae0427d5  candidate/vpn_ui/xgw/window.py
667dfac07917fc904e5b95f46bf45c5f35d87a8f9f0ed1db163549d0d19a8f0a  parent/.github/workflows/unit.yml
a84b4aeffedbc61c360bdfd32bf8f22b0c43b2407881a0b4e68fb62fdf1471c3  parent/README.md
bbdf6430188af5f75aecca5be53683afb1e543694c73dc43cc62ba56ca4fdb5c  parent/android/app/build.gradle.kts
4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  parent/docs/helpers/noble_qt_environment.sh
51cfeaee04f877c145e018fd1e6472f895cb11e47a7da83edf39319e73f61534  parent/docs/helpers/release_ci_summary.py
cf5a6d75db8af7b3609a8c5b7d2cccee0ff8573ec58155731bf93b9d9ff13eaa  parent/docs/plans/MECHANISMS-2026-12-31.md
bea981f365c5b51911f92afe82b1e67c0d083f28c2c2dfad738634811b3ca462  parent/pyproject.toml
c1666a23ce59039547caae75caf2214be7404d0e03be42622ff65676f3dd74aa  parent/src/xgw/actions.py
a915170587ad6e7ec201072d76593cdf9e65aceccd8029736995541d66f6ea3b  parent/src/xgw/apply/applier.py
da6e24bea4c44555c3c6a0391345a149cc3ff235a444ad7ab170ceb0910f6060  parent/src/xgw/config.py
bdd2154ba055b73147b049a0865eaaa75f3a4de7eadc7b7d4eed20a64c11b255  parent/src/xgw/cost.py
4b32735c368a1c80da1c9204c266e7c55e92fb8f873354d61ec6b3aea33b47e6  parent/src/xgw/daemon.py
5cc08eff02ba78a597d5269a6988254d67eab41ac50732d703df7fb4881af785  parent/src/xgw/engine.py
9ac7759b768a9a7cbebbaeef712539f4879ad2f03523ece3c80c9eed50aaa52e  parent/src/xgw/freepool/probe.py
fe63155ebf03a9bdb8e71bb351956535969b9e64ec7a79486fb62115a6f67ad7  parent/src/xgw/freepool/store.py
2e45e79ed942f17ed75220997b049ff0a051a69c81c84130541118f9f396b48e  parent/src/xgw/freepool/traffic.py
b596fef0043bbcdaca729ad6b7c5f337474d10c2fe830fed9907eec2d35572de  parent/src/xgw/generator/builder.py
1635e611ed6911eb6e0fe33dcdea70fdd35d82213c2bedc23230f70a4d64ad7a  parent/src/xgw/generator/phone.py
2f1452d505bf0b1eff3304cf19ccad6b1a2b54c395ea12beea223837cdf0dbd5  parent/src/xgw/gui/app.py
82798d469ddd85385dd652be5acf97a77def508985f17496652cec76a6acd733  parent/src/xgw/gui/bundle.py
c517a77deae35aaf13610dcbd1859c00cb2ab7c213fa79d5c30ca3094a7158ee  parent/src/xgw/gui/client.py
0977d24d51083845572251dde587bc842df8a187f63f34735d2123b8224e8d81  parent/src/xgw/gui/devices.py
e4a1003543633db3d5a06fc989f2414164062ba5583d494482cbb4372421083c  parent/src/xgw/gui/listing.py
0e4636b9abe516e3b0638dc328fa4abf5d0d23bbd1921299d543cc7c66ea8cc0  parent/src/xgw/gui/model.py
36d40798a87cd85611c22535c832ad1c46c54e3d5114b39e2b0a2a9f0c4c6ce8  parent/src/xgw/gui/operations.py
a06fef3e9c048160af5161e484073bdab5b13321bf7d4e6c997b00753de8eb25  parent/src/xgw/gui/pages.py
a29c8a0d9d7ae26bba11ad5ac94377e870b8f4452b563a583359623b37bddb78  parent/src/xgw/gui/theme.py
2f80a864d0ae647385e45d9d813590c41bccb1714c1a805d44da12d82cfeea3f  parent/src/xgw/gui/traffic.py
5c20da147e6e3fb64437ec34e7f3738bcb2da12aecdfe63c773f7c4ae65c436d  parent/src/xgw/gui/widgets.py
3d91b0a02a1a89c8c5f968f2c3413d109639a20e4fab936e8aab777fe678882a  parent/src/xgw/gui/window.py
2bea00f33aaf10143b0d5837f4ba372bf3ba4bba8cc6f0e37ae5ed59cbaec32e  parent/src/xgw/gui/zapret2.py
55b701c245ec8e42698d302a896f2a8756f8c29c3cd6ec00adbfb70e55666f14  parent/src/xgw/logs.py
bdf9a527a832c47e4196a237d49834a527ca69a298a4ce38d3c9a447f73d329f  parent/src/xgw/managed.py
c0afbda50ca5d6d679923f6bab50b7f4677aae5e3d47cfcf2a1fc0093df472e9  parent/src/xgw/model.py
472295f2b78ec347565cdf10734d0c724638ebdfc87fb214448d0ea36a6e9400  parent/src/xgw/parsers/convert.py
2555f1a8a5f16ff42c2a4197c8f71b13a3e8c7f572f66907abc002b281d2cb95  parent/src/xgw/paths.py
e701376eafe1fa3d62d09084752d5e86029d1e3a2b5e50bb524ab7e51cf40b2e  parent/src/xgw/sbcore/binary.py
6bc437e50ea085f05e325036d75533e6267f71a5859dda067bd675466621d9be  parent/src/xgw/store.py
cacc3daa16ea93a78500071b268c35eafe6cf4400c43f2a64b998f38d9f9d9cd  parent/src/xgw/watch/panel.py
603bb49046d7093dd8424c962ac1c2f35a5cbbd3986e0179df16b378666ade22  parent/src/xgw/watch/shadow.py
22b55d21bc1d729ed68088117b1cee184c59b77440c9590915a6925a34a1b22e  parent/src/xgw/watch/standalone.py
ba7367458f18343e5574bf8d6781e4fa6a4c4be48f5b443bd6ec35d3bb1ae70b  parent/src/xgw/zapret2_bundle.py
716b1ed0bd6f4170d6604cd25849af36a3b77e549024f4bbf2cc986fb6fb5768  parent/tests/requirements-ci.txt
faa033e9f1dece7078e8950dd1a53751bc3738261f244cc23f352e3d69603942  parent/tests/run_unit_ci.sh
fc1674eb4e053beb7a46223bd2e8241673dcdea60dd8cd73530fd85edb707030  parent/tests/stand/test_machine.py
9da366d9f5fb4ac9f959e1bf1806747b715721d71b073629a82e95e3b58cc328  parent/tests/test_acceptance_gate.py
42d46c64f84bc2905f840ac925c3b250c00a62ae24bfbf1d4addb75ec31b7c8d  parent/tests/test_appapi.py
71705b3fc4cf2db170ebc5287b66742439f208d8ed852c80e2b38eb0a2365681  parent/tests/test_applier.py
8dfb073284d9e7ed3814591fd5095c93d5068ac3b029ba48566fbb35018590a7  parent/tests/test_build_release.py
7b36a48f7e7cfd9efb2dfb47507938702be0842d6ab05d09817ca93c0433d5dc  parent/tests/test_cli_commands.py
cb09eaddf71acf4beb002a7d5086646951cdac6df78f161240a1ef1d3ddedb61  parent/tests/test_convert.py
c62593306dcb0abfd4ad40c49ad5fb63089167e1660c3bec5a25b3d0ba10f128  parent/tests/test_cores.py
3f02a61f8b631bc370231d54e8ecaf688051f15b03283c314e47ca05028e67a8  parent/tests/test_cost.py
445a70e99bf0e121c3981baaf56ae1f4b31a42c2ad8c3e371025e497d106eef3  parent/tests/test_daemon.py
cdf9485f1eefdc4cc4cd6536b833c79495239c3d29de4102949d35d6d8537ada  parent/tests/test_daemon_main.py
e7e99e30dad400d1988135454438da810d2994bd28d7b85f03cd845939314108  parent/tests/test_diff.py
74562dfa10d2a41ba23134e448a100406d26f19086a64126d05d29d0fda327fe  parent/tests/test_engine.py
85479e0924fb411197a6266fe86fda8bc7fe5c18ee89b34d7165adf219964ad4  parent/tests/test_freepool_backend.py
9ebb378fc2a5ed42c72c36aafabd49cdef60d21b7ef5005d0a91f896a48261fb  parent/tests/test_freepool_background.py
00fc02049e037f0489263e4ed406040b275ea150266381cd39e41355893417d2  parent/tests/test_freepool_cancel.py
7cc2be94ee6b9e7fb6872d6665d4b089a9f706e10a6cb73387e0a017f4ef446a  parent/tests/test_freepool_candidates.py
bdf4c23deb80cc3ee8cb37271b181c60a91e42126e2ccfe1bf88cfd817511016  parent/tests/test_freepool_sources.py
b6d451399de634b508add2474572b6b699a9cba0cd9dc09e67ca91f11e90f9e8  parent/tests/test_generator.py
8a6bcf115012ac3658ba20860157d2e1fe3b2ceb8c2cdfd8a366d0c93d21a472  parent/tests/test_gui_listing.py
609d35fe8b396bc057f3e632f8abfb579606f0bd56d97ce78f7b72dcec09a938  parent/tests/test_gui_poll.py
387a462bc9385ab466c712f9959cbc9298ca66f86f89b65689117ca178ad9217  parent/tests/test_gui_qt.py
060a216542a508ae74cf7301f5586fae1bb68af8c0ce3c441041c4cff90f2147  parent/tests/test_ops.py
d54890f089b7070c6c6708b86f0be99987dafc84962c76ee34b4922fbfce31e1  parent/tests/test_panel.py
f30a23659e2aeebd19d0a7dfc0cf618731d66835f76b613c0184673fd3a47e72  parent/tests/test_panel_reads_web.cjs
c99d01a5399e51931e77b910c607c1360ed3182c9b3563e669ce47642ef5c1c3  parent/tests/test_paths.py
1d114f0c67f6b271225d93f563392a15ec134138bfcdad38ab315f0067963b0d  parent/tests/test_release_archive_gui.py
f820cf9090c4c92860dc32c3a045e1109922c05653e7ee8e97493a74d75edbd7  parent/tests/test_release_archive_web.py
7825422c78ce0f7bf82c1b5e89a21097a39a8844a38d943dc033b40692589cf2  parent/tests/test_release_ci_summary.py
54ff4635d36770e38457d3b6731664b1b9e9326ef497364e952da5335fc55204  parent/tests/test_release_provenance.py
a429e0a811c30e6e541470241a4424d028409798db6811c94f328b4b489954a9  parent/tests/test_store.py
4ca173ff15c71194d62b21f85dabd8db64a36d8dc9627a1fdab3174606edcef9  parent/tests/test_tspu.py
cb574ec9e79a0cade38c0943e12569508a468203845685f87506546fba563298  parent/tests/test_vpn_ui_dashboard.py
b3a15e92d142256386754bd1a3e033541b89071ddb0d1b5284bfbfc0991966d9  parent/tests/test_vpn_ui_window.py
aaacdb86af8545851a60889565c829a73b3fc87dd7c511de6319511e2d43262b  parent/tests/test_zapret2_bundle.py
b50bfae43476d2b9fc8f5ec99eeaf01d95293a6793df60796b273bf5d09fa7e8  parent/tests/test_zapret2_web_refresh.cjs
6653e0a6212c8da2b5be04b89df13016d24a3e708881364dc7a7df2d0de88ddf  parent/third_party/zapret2/UPSTREAM.json
3237d558e16c5d0495378615b99f67b7070c285e58ea263e2948380985c6d652  parent/vpn_ui/main_xgw.py
37727c1984918cfbd9280f2b76c58bbe6de80f14c5a0f6f001c4b8a90292275d  parent/vpn_ui/xgw/backend.py
76528cad73a8ac20c5a246fd167e9a4d6e573b71bd8ce90d8c3959a5ca96574a  parent/vpn_ui/xgw/catalog.py
e93f2979e958bf6bc1db26b789ef575e8fb3cb74533713da1985c451ffd7321e  parent/vpn_ui/xgw/sidebar.py
8286e657a7a9371b3cb8453f1d0f51a83464b3dd3d29c2e16df7a0a35f80e773  parent/vpn_ui/xgw/tools_window.py
3485dcaceb8e605ad3be2fa597161a228336963fb138990e184d8b44ae0427d5  parent/vpn_ui/xgw/window.py
5a06c511a5e1a9f1b8d70be945c0e98e4a522d06363fb94e5459ec2e8929385d  subscription/.github/workflows/unit.yml
c1aac31e36ff4425f06cb5c1a5bb1b382cd5fcab2b9c61a5b20f5bd588e51905  subscription/README.md
3f4410d677ef21763357bf1a2f5dcc61b5a2ad07cd489f1a81746d366854d6d1  subscription/android/app/build.gradle.kts
4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  subscription/docs/helpers/noble_qt_environment.sh
04cef4a922a61ce6f0b0154839675094299e29cd4b3a0ea3abbf10caadcf234d  subscription/docs/helpers/release_ci_summary.py
bea981f365c5b51911f92afe82b1e67c0d083f28c2c2dfad738634811b3ca462  subscription/pyproject.toml
771a3422c2efc98dd48852d94cfe649057eb163541b6d969846c8d6d11385de8  subscription/src/xgw/actions.py
3c03e6531a1fdfa33880249093ad60a3c862e0bcd5df26a12eb1558b64e40155  subscription/src/xgw/apply/applier.py
8453f4fbb8318ddd246b312111b5b9a5a91227a3e59400eaca960f0270673d12  subscription/src/xgw/config.py
ce83d250f3df70edfa9f6fc965475d8aa1faa887630965fd1a70edb0b4d92e6c  subscription/src/xgw/cost.py
11bfa03588aaaa5ecf3d1f8393f52472304861f0da173cd1f288ef4b4c57f7f3  subscription/src/xgw/daemon.py
dd1dbceb5cc14ffb98aec4b38c630526ccd5964ec63e0b6836f434f80ec26231  subscription/src/xgw/engine.py
582aa2e6ee09217a9f75271e7ac829bc90d6df8233038cc3a489618c03787561  subscription/src/xgw/freepool/probe.py
5d2cd80bfd4d23edb62649e2873ec13bd6ba967a303b15875dffb737758f7c8b  subscription/src/xgw/freepool/store.py
5bd01e6db993211aa56dc09e316730aa6d3eb7a5030d44161dfb6b7e2f0d8759  subscription/src/xgw/freepool/traffic.py
48c18286d584a2d524c16bb01f0d8c3c540eefd279eda2d005c9994402df6765  subscription/src/xgw/generator/builder.py
bd9ada192641f1f33720f2d80006aaa5fb7bd4c91d84a2e90625244226fb1970  subscription/src/xgw/generator/phone.py
de6d9b01ed82eed6da754215f8e651984cfc868f37689f92474f5c06a79e0019  subscription/src/xgw/gui/app.py
82798d469ddd85385dd652be5acf97a77def508985f17496652cec76a6acd733  subscription/src/xgw/gui/bundle.py
c517a77deae35aaf13610dcbd1859c00cb2ab7c213fa79d5c30ca3094a7158ee  subscription/src/xgw/gui/client.py
0977d24d51083845572251dde587bc842df8a187f63f34735d2123b8224e8d81  subscription/src/xgw/gui/devices.py
df40dc030503caa566f58224a031f2d76a7f254c4f63d70b86d32e6b63d85451  subscription/src/xgw/gui/listing.py
2c0e866817d08202dd3ef61df71f37259c57f172ac2fd6185c7cfd847d4603e8  subscription/src/xgw/gui/model.py
9badc0afee73c19f422778bca04420d4129de110a79643aa41f6779254fc527c  subscription/src/xgw/gui/operations.py
d7cd319b8f4e5414c5966a7efbe11ac1bb24f90a633673b931d890a81c089e8f  subscription/src/xgw/gui/pages.py
07b92ed9cab7064fcabf0779e63d80ad238bf6361321e1064aebab293362d7e0  subscription/src/xgw/gui/theme.py
e4cf6f1c8993146192ed512d9eb7593f46dcc83d42d7dba31f9d99fdffd04a28  subscription/src/xgw/gui/traffic.py
5c20da147e6e3fb64437ec34e7f3738bcb2da12aecdfe63c773f7c4ae65c436d  subscription/src/xgw/gui/widgets.py
b78ae2d162b89b10409df61a821f5f5ff3bebad6d1f355f5891df1052ab7ff42  subscription/src/xgw/gui/window.py
7f0725b64886c9645e62e6d554421388383003df479cbb6014837e9eb3c8059a  subscription/src/xgw/gui/zapret2.py
c1b7a451d3cb62d5602a3153d3e4cdb6f2ab7ea10539d5fd20970a0967ba5654  subscription/src/xgw/logs.py
e7401b29c934dce96d7b11cfacb798e731e786397b799010e9b5e5a6f0fe9aab  subscription/src/xgw/managed.py
f0a7d6d452f8ff8d064f478afa8b2e96071317c5213363e568a7effe262e5a9c  subscription/src/xgw/model.py
7a10d865c44bcc098a2f4ad3be3969b31389d139b659ee9d310a65736fdb82df  subscription/src/xgw/parsers/convert.py
228a56d4a4e02f210be7fc0d1243bb3f288a2c2c2de7fb4b28cc0c0668dd5939  subscription/src/xgw/paths.py
e701376eafe1fa3d62d09084752d5e86029d1e3a2b5e50bb524ab7e51cf40b2e  subscription/src/xgw/sbcore/binary.py
64211149b5c18588ed7ac35880afdacd33e55ab05fd858a73d951a9ff5cdf777  subscription/src/xgw/store.py
2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d  subscription/src/xgw/watch/panel.py
505b405823e8bfd0296c168621c808d8697b163ada3ef7344c21f0215d818419  subscription/src/xgw/watch/panel_netcheck.py
cd810da2d8aeed4244fa878f8fec4623241e9b675b400fa2870c90fc792b12e0  subscription/src/xgw/watch/shadow.py
2271c546034b313fa27cbd1a16e844c61640f4ad08e4c7ba303e4ea5c9aeef4a  subscription/src/xgw/watch/standalone.py
ba7367458f18343e5574bf8d6781e4fa6a4c4be48f5b443bd6ec35d3bb1ae70b  subscription/src/xgw/zapret2_bundle.py
7da683297b156e0e3e436792da3b7cc7e8a7caead401717118244e8922ca9918  subscription/tests/requirements-ci.txt
90f08c7de822cfcaf96e333935359524d2d2981ae74cf42d334117314f823f30  subscription/tests/run_unit_ci.sh
ff2809e6dd43e8c37fbd42c95b76f42690c931bb28f1c0181229b317f05b2d45  subscription/tests/stand/test_machine.py
6e882a04c5a8ebeb46766ef69b8f8250097baf6c677cf2ca005d24044b2385a6  subscription/tests/test_acceptance_gate.py
06e3940e07d48857d80815936e78246ac0aae7f233552c0726d8bd43e60649ce  subscription/tests/test_appapi.py
9d3fa8c6f0d844252ff3a711f5b0dd353876c27350822900b12a44f1a80f4f95  subscription/tests/test_applier.py
3eb1d2a959a464776fd4a6037f567cbaebd8940307f5d6a48438da4fdc8337dd  subscription/tests/test_build_release.py
61a8cdf5b7d2c23e6b5930d4cdb221a041c65f4ad6596b7c2222f8d8f5a411d7  subscription/tests/test_cli_commands.py
c422d1721237fabba16856bd0c25b1984728a0f268f2745d19636b402277e645  subscription/tests/test_convert.py
9e39c5a5506f7b539b643c3aaf5be3021100843dbbb10aa12a51b93caf8c083e  subscription/tests/test_cores.py
3f02a61f8b631bc370231d54e8ecaf688051f15b03283c314e47ca05028e67a8  subscription/tests/test_cost.py
99fe1b8046d1e19fac0df26995d6b8193948ae9e046ff549039eb6ab7932fb4a  subscription/tests/test_daemon.py
fd7aa495805cc99c5b2e139ecc7e23a6b375a0a75282d638597396acf13b01bf  subscription/tests/test_daemon_main.py
fb42d92713c8589a53187a72f95ae907ccd7b3f09abc53e2de7496ea84445610  subscription/tests/test_diff.py
50e1117a1cad4aeaba2e74013246fe9964b5cff6f154461be3026b66c10adf22  subscription/tests/test_engine.py
c61fd694a63a348b8af535e7a8ec649cb8bb6e78f78e0b4f010d4960a05704a5  subscription/tests/test_freepool_backend.py
9ebb378fc2a5ed42c72c36aafabd49cdef60d21b7ef5005d0a91f896a48261fb  subscription/tests/test_freepool_background.py
f1b696f493b6fbe44ef70c20d75716c1cf0739e660c8966239ea8f32bed5526d  subscription/tests/test_freepool_cancel.py
0f0fd7ddfcf1510c14bdb379966312abd9db0abc24744843f16f7372b50e6f87  subscription/tests/test_freepool_candidates.py
f0891d08202d6ba3bba0e5849cae753c2e13cef55c76e4eb25e38f0b459c9ec1  subscription/tests/test_freepool_sources.py
2d1aa53a4e621008425bec6e4b5adde03d5a809624af3d5b5a85c7888d93f2e5  subscription/tests/test_generator.py
15894bdf9a77a9150ef7181a7b0ac07fd83de26677237f80b7e38c009f5b88ef  subscription/tests/test_gui_listing.py
10e71421837123325b637f4beb14c3185bd206d14554e59b901b2389253eaf83  subscription/tests/test_gui_poll.py
f76cf7c0cf6c45b667e0297b7d05198f9dc09f5f1591afed37e3fac23d030ccd  subscription/tests/test_gui_pool_replies.py
5059bc09ec1f4d8e8d7405295f74d4ce34f64d913ff28ccc69858f4893b7e825  subscription/tests/test_gui_qt.py
96356efe8e2a763afe5076ee2d9d7a07b27950c8775adbf21c4adf479fad42f3  subscription/tests/test_ops.py
f916265200adc9f0ca0c02c43687cf5ee4b777e81125962b55d4afddfc2c1ef3  subscription/tests/test_panel.py
d215d7dc0a99defbd8750c444dbb5f4635a39e62ade5955b7f12bea8c0896c6c  subscription/tests/test_panel_reads_web.cjs
d34e66e0dda5118e96ff48462aff5df315e8afe98c4eaca5de2c9aa41883cd3a  subscription/tests/test_paths.py
c53ebdf8eab71eafc779b7e2d31fa49201001672465a08bb724fe432d694f4cb  subscription/tests/test_release_archive_gui.py
8709fbfc92efa655518260c0bbaf430f3c10e05a2dad9545f852244cdc9c7362  subscription/tests/test_release_archive_web.py
46ede5cc9bd1ac31e17691c3a1f894d165dfa041f6e1390cd85a94f8cb6fb067  subscription/tests/test_release_ci_summary.py
70877610d5ef476af41b1a283bc153246eb41edcd7e943a9c9f853bee4033192  subscription/tests/test_release_provenance.py
ebe3e672fd8b63be5bc543fe0be07116c595b24fb6f0099620e9f85c70b38463  subscription/tests/test_store.py
c214bda8ff3505ede37a523ca599f65b61749721bf9539d2cb4617cc72fbf25a  subscription/tests/test_subscription_access.py
d3168e59f7f9d3fa591f4b6cda0485fbc256398f3b131cfacee3df7a627b2f26  subscription/tests/test_subscription_pipeline.py
4ca173ff15c71194d62b21f85dabd8db64a36d8dc9627a1fdab3174606edcef9  subscription/tests/test_tspu.py
fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b  subscription/tests/test_vpn_ui_dashboard.py
92341d4db197883aaaca4343247ca1b52d865b80dca305c509456a0e68cdf048  subscription/tests/test_vpn_ui_window.py
aaacdb86af8545851a60889565c829a73b3fc87dd7c511de6319511e2d43262b  subscription/tests/test_zapret2_bundle.py
86cc440545aa284a85df075d82771a9ebddef97aa462622ff1cb3c9f52def893  subscription/tests/test_zapret2_web_refresh.cjs
6653e0a6212c8da2b5be04b89df13016d24a3e708881364dc7a7df2d0de88ddf  subscription/third_party/zapret2/UPSTREAM.json
762a001c41eede84317f50178ca4df3fc2dd54b5d50e324cf5268a5f525e449a  subscription/vpn_ui/main_xgw.py
203c79437b1ff052aa89f3924f6197cc95b79dc1e6870a835c38761579941937  subscription/vpn_ui/xgw/backend.py
c87938a3214057c57acbefef13a0d155e411124328ff71d74041f6e8d2aff832  subscription/vpn_ui/xgw/catalog.py
a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd  subscription/vpn_ui/xgw/sidebar.py
ef36ef0c640b729c0b573f7aaab87bd29d7046cc2477823e6381ba647a30ec03  subscription/vpn_ui/xgw/tools_window.py
30750748975fdc683d9b9fce84af4297a19bbb7ac6e19042a21b6518f96562e6  subscription/vpn_ui/xgw/window.py
70b1fddcf04f4ff6b9ea28de34618074bf580c57015622aff709f0bac0dac218  previous-report/docs/reports/p2-a31-builtin-theme-2027-01-01-6cd6d8fa.md
59d0a8e10b4ad2d3b34832e7a10137e9fc73b70d0fd1564fb20737e64672c6db  previous-report/docs/reports/p2-a31-builtin-theme-2027-01-01-6cd6d8fa.json
9cb6cebdec7c54454530f41a922c3c0a341365b26e940df483efcbdd77e7ffca  previous-task/docs/handoff/P2-A31-BUILTIN-THEME-THINKCENTRE-2027-01-01.md
66c53253f9fea017d69ea6094945dcd9a1ea98fd3751d430413fa0ae515e2690  previous-task/docs/handoff/artifacts/xgw-p2-a31-builtin-theme.bundle
b8ad87b0260cbe8f9dd0e89f145fe0174e9962529f92a82de5231d5cb2eb70f4  subscription-report/docs/reports/p1-subscription-visibility-no-links-2026-12-31-58b32813.md
b16a83672877a620b2f654c4aec5d2ea676890afeba7ecafb71859351c949997  subscription-report/docs/reports/p1-subscription-visibility-no-links-2026-12-31-58b32813.json
c3b6b60c591efb760a589be1187bf6591c55deb2a6ed024dea2c7bbaea2c0aa3  subscription-task/docs/handoff/P1-SUBSCRIPTION-VISIBILITY-NO-LINKS-THINKCENTRE-2026-12-31.md
60349f4ec4c7615822da0687f658a245d2e9e65aca9570699f2094244f6bd1b7  subscription-task/docs/handoff/artifacts/xgw-p1-subscription-visibility-no-links.bundle
SOURCES
cat >"$input/inputs.sha256" <<'INPUTS'
8e36a5a3a7f7d5d3c416fbcc6ab86f9e100d8b7b158143c7227180b24562763c  candidate.tar
0ab4af71e4d0ce70af7c0fcd8813f038ae94ecbd93ca7d049b201c886f11cc84  parent.tar
fcc937e64cea61567e32189eb8c8418dba65d0af7cf7537b19f806c99d2ba8cd  subscription.tar
ff2a007b5e19c2f4fdc5a0f21a36fb96559b2cc55b694441df8cb2c0fa3e1e9b  files
1655af9fe69333f3ca7ec5cf214937fce30cfeff7796b7e2a4e9e2588e19be5a  subscription-files
INPUTS
printf '%s  %s\n' ce944b11f6b623b22f101670ffdd73ffe247f895d05e786cc68258b9f935f010 "$input/sources.sha256" \
    009792e5ae30426f3eefe095eb6e600b932bcb08624bd85e9bf9b816aef456ea "$input/inputs.sha256" | sha256sum --strict -c -
test "$(wc -l <"$input/sources.sha256")" = 452
while read -r hash path; do
    case "$path" in
        candidate/*) commit=$code ;;
        parent/*) commit=$parent ;;
        subscription/*) commit=$subscription ;;
        subscription-report/*) commit=$sub_report ;;
        subscription-task/*) commit=$sub_task ;;
        previous-report/*) commit=$previous ;;
        previous-task/*) commit=$prior_task ;;
        *) exit 1 ;;
    esac
    git show "$commit:${path#*/}" | sha256sum | grep -Fx "$hash  -" >/dev/null
done <"$input/sources.sha256"
printf '%s\n' PIN=PASS SOURCES=PASS
~~~

## B. Передача

Скопируйте только `candidate.tar`, `parent.tar`, `subscription.tar`, `files`, `subscription-files`, `inputs.sha256`, `sources.sha256` на входной носитель. На хосте выполните `(cd "$input" && sha256sum --strict -c inputs.sha256)` и повторите сверку в госте. Обе ведомости сверяются с ТЗ. Носитель входов подключите только для чтения. Для результатов используйте отдельный пустой том. Зафиксируйте UTC, SHA-256 исходного образа и идентификатор окружения, отсутствие адаптера с подготовки и срок отключения. Используйте проверенный образ Python/Qt из отчёта a480f43e с SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b`. Задайте предел работы VM в четыре часа с учётом прошлого прогона за 1 ч 51 мин и расширенного набора. При достижении предела остановите VM и отметьте незавершённые фазы. В этом проходе используются синтетические данные. Оставьте Android, подключение устройств и живые маршруты для отдельных окон.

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
out="$XGW_RESULT_DIR/p1-a31-subscription-integration-2027-01-01-07a47c3b"
mkdir -m 700 "$out" "$pin"/{candidate,parent,subscription,home,tmp,runtime,assets}
input=$XGW_INPUT_DIR
test_py="$HOME/dns-env/bin/python"
[[ -x "$test_py" ]]
printf '%s  %s\n' ce944b11f6b623b22f101670ffdd73ffe247f895d05e786cc68258b9f935f010 "$input/sources.sha256" \
    009792e5ae30426f3eefe095eb6e600b932bcb08624bd85e9bf9b816aef456ea "$input/inputs.sha256" | sha256sum --strict -c -
(cd "$input" && sha256sum --strict -c inputs.sha256)
tar -xf "$input/candidate.tar" -C "$pin/candidate"
tar -xf "$input/parent.tar" -C "$pin/parent"
tar -xf "$input/subscription.tar" -C "$pin/subscription"
(cd "$pin" && head -n 444 "$input/sources.sha256" | sha256sum --strict -c -)
cd "$pin/candidate"
bash docs/helpers/noble_qt_environment.sh "$test_py" >"$out/environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$out/environment.txt" | sha256sum --strict -c -
export XDG_CONFIG_HOME="$pin/home/.config"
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
test "${#changed[@]}" = 157
mapfile -t python_paths < <(grep -E '^(src|vpn_ui|tests)/.*\.py$' "$input/files")
test "${#python_paths[@]}" = 103
phase LINT_DIFF ruff check --no-cache "${python_paths[@]}"
phase WEB_READS node tests/test_panel_reads_web.cjs
phase WEB_REFRESH node tests/test_zapret2_web_refresh.cjs
phase FOCUS "$test_py" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --junitxml="$out/focus.xml" --basetemp="$pin/pytest-focus" \
    tests/test_subscription_pipeline.py \
    tests/test_daemon_main.py::test_mobile_groups_persist_after_refresh_and_revoke_stale_routes \
    tests/test_daemon_main.py::test_mobile_only_feed_cannot_reuse_old_pin_or_create_direct_route \
    tests/test_daemon_main.py::test_label_during_partial_refresh_retires_old_pin_and_pending_config \
    tests/test_panel.py::test_state_reads_pin_and_probe_budget_once_per_request \
    tests/test_panel.py::test_state_keeps_missing_meta_distinct_from_a_sqlite_failure \
    tests/test_panel.py::test_state_does_not_reopen_or_replay_metadata_when_snapshot_fails \
    tests/test_panel.py::test_state_keeps_one_snapshot_while_writer_commits \
    tests/test_panel.py::test_state_counts_applied_servers_after_mobile_retirement \
    tests/test_panel.py::test_mobile_group_consent_and_aliases_across_subscriptions \
    tests/test_panel.py::test_subscription_replies_require_fresh_health_and_exclude_old_labels \
    tests/test_applier.py::test_deferred_hosts_use_latest_config_once_at_restart_window \
    tests/test_applier.py::test_deferred_hosts_never_overwrite_another_apply \
    tests/test_applier.py::test_mobile_routes_cannot_return_from_last_good_after_revocation \
    tests/test_gui_qt.py::test_builtin_theme_survives_reopen \
    tests/test_gui_qt.py::test_builtin_theme_uses_light_without_a_valid_preference \
    tests/test_gui_qt.py::test_builtin_keeps_empty_subscription_until_hidden \
    tests/test_gui_qt.py::test_builtin_mobile_group_is_separate_and_requires_confirmation \
    tests/test_gui_qt.py::test_zapret2_primary_keeps_vpn_and_separates_gateway_actions \
    tests/test_vpn_ui_window.py \
    tests/test_vpn_ui_dashboard.py::test_subscription_picker_never_counts_enabled_rows_as_live \
    tests/test_vpn_ui_dashboard.py::test_subscription_picker_shows_both_catalogs_with_one_reply \
    tests/test_vpn_ui_dashboard.py::test_subscription_directory_distinguishes_mobile_only_from_hidden \
    tests/test_vpn_ui_dashboard.py::test_mobile_group_stays_separate_and_restores_subscription_filter \
    tests/test_daemon.py::test_one_scan_query_and_speed_snapshot_for_both_publications \
    tests/test_daemon.py::test_tick_refreshes_written_rows_and_expires_scans_without_another_query \
    tests/test_daemon.py::test_balancer_observation_is_shared_only_until_a_pin_or_the_next_tick \
    tests/test_appapi.py::test_phone_config_filters_gateway_only_balancers \
    tests/test_appapi.py::test_get_state_cannot_move_the_public_phone_endpoint \
    tests/test_cli_commands.py::test_pin_event_failure_rolls_back_metadata \
    tests/test_freepool_cancel.py::test_root_pool_probe_isolated \
    tests/test_freepool_backend.py::test_sstp_releases_lease_if_isolated_probe_cannot_start \
    tests/test_freepool_candidates.py::test_core_stop_failure_keeps_traffic_and_explains_rejection
phase REGRESSION "$test_py" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --junitxml="$out/regression.xml" --basetemp="$pin/pytest-regression" \
    tests/test_subscription_access.py \
    tests/test_gui_poll.py \
    tests/test_release_ci_summary.py::test_release_summary_enforces_previous_cases \
    tests/test_gui_pool_replies.py::test_default_filter_order_counts_search_and_manual_choice \
    tests/test_gui_pool_replies.py::test_pinned_server_expires_without_summary_change \
    tests/test_gui_pool_replies.py::test_cached_warning_session_and_disabled_pool \
    tests/test_gui_pool_replies.py::test_limit_after_search_preserves_hidden_pin \
    tests/test_tspu.py::test_whitelist_is_detected_reported_and_offered_but_nothing_changes \
    tests/test_tspu.py::test_e2e_tries_another_host_and_rests_the_one_that_answered_403 \
    tests/test_generator.py::test_subscription_rejects_nonpublic_service_addresses \
    tests/test_generator.py::test_private_manual_server_and_public_subscription \
    tests/test_diff.py::test_shared_dialers_are_added_before_clients_and_removed_last \
    tests/test_engine.py::test_subscription_stub_keeps_the_last_good_cache \
    tests/test_engine.py::test_tunneled_subscription_populates_cache_for_warm_start \
    tests/test_store.py::test_subscription_cache_roundtrip \
    tests/test_store.py::test_subscription_cache_is_private \
    tests/test_store.py::test_host_cache_addresses_expire_one_by_one \
    tests/test_freepool_cancel.py::test_cancelled_check_preserves_health_and_counts_bytes \
    tests/test_freepool_background.py::test_summary_uses_one_candidate_snapshot_for_all_counters \
    tests/test_freepool_sources.py::test_concurrent_catalog_commit_rejects_an_older_poll_after_the_writer \
    tests/test_freepool_candidates.py::test_candidates_distinguishes_empty_and_unreadable_cache \
    tests/test_build_release.py \
    tests/test_acceptance_gate.py \
    tests/test_release_provenance.py \
    tests/test_cores.py::test_readme_tracks_the_base_versions_and_the_reviewed_singbox_archive \
    tests/test_cores.py::test_the_pinned_singbox_hash_belongs_to_its_own_version_only \
    tests/test_zapret2_bundle.py::test_managed_lua_pins_match_the_build_inputs \
    tests/test_ops.py::test_log_export_contains_no_secrets \
    tests/test_ops.py::test_log_export_masks_errors_and_opens_state_read_only \
    tests/test_ops.py::test_logs_shutdown_json_validates_normalizes_and_omits_raw_messages \
    tests/test_convert.py::test_round_trip_keeps_the_server \
    tests/test_paths.py::test_file_lock_creates_the_file_with_the_given_mode \
    tests/test_paths.py::test_file_lock_is_exclusive \
    tests/test_paths.py::test_file_lock_caps_the_last_poll_at_the_remaining_budget \
    tests/test_paths.py::test_file_lock_reports_io_errors_without_retrying \
    tests/test_cost.py::test_limited_subscriptions_are_those_with_a_traffic_total \
    tests/test_cost.py::test_costs_zero_for_unlimited_and_the_multiplier_for_limited \
    tests/test_release_archive_web.py::test_archive_driver_uses_installed_prefix_and_baselines \
    tests/test_release_archive_web.py::test_freepool_controls_from_archive_cli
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

## D. Критерии совместной приёмки

В FOCUS ожидается 121 случай в 13 файлах. По модулям ожидаются `test_subscription_pipeline` 50, `test_daemon_main` 4, `test_panel` 8, `test_applier` 4, `test_gui_qt` 8, `test_vpn_ui_window` 12, `test_vpn_ui_dashboard` 4, `test_daemon` 3, `test_appapi` 2, `test_cli_commands` 2, `test_freepool_cancel` 22, `test_freepool_backend` 1, `test_freepool_candidates` 1. В REGRESSION ожидаются 198 случаев в 23 файлах. По модулям ожидаются `test_subscription_access` 48, `test_gui_poll` 12, `test_release_ci_summary` 6, `test_gui_pool_replies` 4, `test_tspu` 2, `test_generator` 9, `test_diff` 1, `test_engine` 2, `test_store` 3, `test_freepool_cancel` 1, `test_freepool_background` 1, `test_freepool_sources` 1, `test_freepool_candidates` 1, `test_build_release` 39, `test_acceptance_gate` 20, `test_release_provenance` 21, `test_cores` 2, `test_zapret2_bundle` 1, `test_ops` 3, `test_convert` 8, `test_paths` 4, `test_cost` 2, `test_release_archive_web` 7. Если числа расходятся, укажите точные имена и исходы по JUnit. Четыре проверки FreePool из предыдущего ТЗ теперь явно включены в REGRESSION. Проверки упаковки выполняются только с временными файлами и подменами. Не суммируйте повторы в UNIT.

| ID | Проверка |
|---|---|
| SUBSCRIPTIONS | Все 50 случаев test_subscription_pipeline на одном синтетическом состоянии панели. Проверьте два источника, переключение второй подписки, скрытие, возврат, обновление ответа, отсутствие отдельной ссылки в шести сценариях видимости. Проверьте 0, 110 и 125 мобильных из 125, пустой, просроченный и живой второй источник. В «Отвечают» должны оставаться обе подписи и группы. Укажите результаты Qt offscreen. |
| MOBILE | Выборка и исключение подписок, общие узлы, старый инвентарь, цепочки, отказ ручного выбора и сохранение исключений пользователя. В обоих окнах отделена группа мобильных списков. Без согласия мобильные узлы не попадают в VPN, прежний выбор и отложенные маршруты отзываются. Проверить тесты полного и частичного обновления и отказ восстановления запрещённых маршрутов. |
| SNAPSHOT | Сверьте общий снимок событий, pin и бюджета в GET /api/state при параллельной записи в WAL и DELETE. При ошибке чтения проверьте отсутствие повторной выборки. GET не меняет настройки публичного входа. На шаге демона проверьте перечитывание сканов после записи и очистки, кэш выбора и сброс после pin, атомарность записи события. |
| ROUTES | Отложенные dns.hosts и немедленный отзыв маршрута работают вместе. Проверить порядок dialer, отказ от служебных адресов подписки при допустимом частном адресе ручной ссылки, конфигурацию телефона без висячих балансировщиков, сохранение работоспособности при резервном хосте. |
| QT | Подтвердите меню «Тема» и общий выбор, восстановление после открытия, смену режима по подтверждению, ограничения действий в трёх состояниях standalone и доступный возврат. Проверьте четыре случая свежести FreePool и отсутствие выбора мёртвых узлов. |
| FREEPOOL | На подменах проверьте 22 случая запуска при UID 0, освобождение поколения SSTP и учёт ошибки остановки. Подтвердите отмену без потери оценки, единую выборку счётчиков, защиту свежей записи при конкуренции и различение пустого и нечитаемого кэша. Реальный systemd вне задания. |
| WEB | Node WEB_READS и WEB_REFRESH. Сравните с родителем 46 и 13, укажите дополнительные случаи по каждому файлу и отсутствие отказов. |
| CI | Для нового SHA нужен успешный unit.yml. Обязательны Ruff 0.17.5 без замечаний, оба Node-шага, восемь групп Python/Qt, пороги 85 % строк и 80 % ветвей и выгрузка отчётов. Сравните с запуском 53189983486 на первом родителе, где замечаний было 0. |

Для UNIT используйте список групп из docs/helpers/release_ci_summary.py. К семи прежним группам добавлена test_gui_pool_replies. На первом родителе прошли 5607 проверок при 96 пропусках. Укажите изменения итогов, все причины пропусков и сведения о новых случаях. Отдельно укажите, где учтены 50 проверок test_subscription_pipeline. Для SUMMARY требуется 9/9. Не подменяйте несовпавшие файлы и не исправляйте исходники при прогоне. Если есть сбой, опишите его и соберите все доступные результаты.

Для UNIT укажите отказы и ошибки по восьми группам. Приведите числители и знаменатели обеих метрик. Сверьте коды UNIT и SUMMARY независимо. Даже при нарушении порога должны сохраниться JUnit и coverage.xml. Если Ruff недоступен в VM, укажите обе локальные фазы LINT и LINT_DIFF как BLOCKED. При ошибке запишите первое существенное расхождение, точное имя теста или путь и правило Ruff. Подтвердите отсутствие изменений в pyproject.toml, unit.yml и списке зависимостей CI. Укажите все новые замечания отдельно от оставшихся.

## E. GitHub Actions

Только Flash. После остановки VM сверяйте CI через GitHub с доступом к Actions в репозитории. Используйте существующий запуск для указанного SHA, если он уже есть. При отсутствии запуска и наличии прав вызовите только unit.yml через workflow_dispatch один раз. Хостовые проверки ограничены Git, сверкой SHA и переносом результатов. Для Actions используйте интерфейс GitHub или подключённый GitHub CLI вне гостя. Не меняйте права, настройки, ветки или секреты.

~~~bash
repo=1521572-lang/xgw
branch=codex/a31-subscription-integration-20270101
code=07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26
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

Запишите ID, ссылку, полный headSha, событие, время, версии инструментов, результат каждого этапа и наличие артефакта xgw-unit-results. Для покрытия укажите опубликованные счётчики строк и ветвей. Если запуск недоступен, отметьте CI=BLOCKED и причину. Если в Actions воспроизводится отказ, приложите обезличенный диагноз. Укажите число замечаний Ruff по правилам и файлам, если они есть. Для каждого остатка запишите путь, строку, столбец и код правила. Зафиксируйте хеши всех десяти файлов артефакта при его наличии. Сохраните локальные результаты в любом случае. [GitHub CLI](https://cli.github.com/manual/gh_workflow_run) · [Список запусков](https://cli.github.com/manual/gh_run_list)

## F. Публикация

После завершения работы в госте сверить ведомость, выключить VM и подтвердить остановку. На хосте проверить SHA перенесённых данных. Исключить сырые журналы, JUnit, конфигурации, пользовательские пути, домены и адреса. Публиковать только `docs/reports/p1-a31-subscription-integration-2027-01-01-07a47c3b.md` и `docs/reports/p1-a31-subscription-integration-2027-01-01-07a47c3b.json` одним коммитом с `[skip ci]` в docs/thinkcentre-updates без force и без изменения других документов.

Запишите UTC начала и конца, job_id, task_sha, task_sha256, candidate_sha, parent, subscription, theme (изоляция FreePool), isolation (пункты 1–4), standalone, accepted, ruff_base, ci_base (значение переменной ci), fix, reads, android, first, base, target, bundle_ref, bundle_sha256, docs_head, previous_report и обе суммы предыдущего отчёта. Укажите также sub_report и sub_task с их SHA-256. В MD и JSON приведите полные SHA всех 15 коммитов из таблицы, обе ветки, общую базу, SHA-256 пяти входов в inputs.files, inputs.sources_sha256, inputs.inputs_sha256, два списка путей changed_files и subscription_files, ancestry.content, ancestry.sha256, все выходы в artifact_hashes, SHA256SUMS и обе ведомости. Укажите порядок строк SHA256SUMS, включая префикс ./ при его наличии. Укажите по каждому из восьми критериев решение и фактические данные. Для PIN, SOURCES, INPUTS, ENVIRONMENT, LINT, LINT_DIFF, WEB_READS, WEB_REFRESH, FOCUS, REGRESSION, UNIT, SUMMARY, CONTRACT, SHUTDOWN, CI и OVERALL укажите фактические коды, статусы и причины. Для CI укажите данные из E. Отсутствующие значения обозначьте null.

Предыдущий отчёт A31 в MD имеет SHA-256 `70b1fddcf04f4ff6b9ea28de34618074bf580c57015622aff709f0bac0dac218`, в JSON `59d0a8e10b4ad2d3b34832e7a10137e9fc73b70d0fd1564fb20737e64672c6db`. Отчёт о подписках имеет SHA-256 MD `b8ad87b0260cbe8f9dd0e89f145fe0174e9962529f92a82de5231d5cb2eb70f4`, JSON `b16a83672877a620b2f654c4aec5d2ea676890afeba7ecafb71859351c949997`. Его ТЗ имеет SHA-256 `c3b6b60c591efb760a589be1187bf6591c55deb2a6ed024dea2c7bbaea2c0aa3`, бандл `60349f4ec4c7615822da0687f658a245d2e9e65aca9570699f2094244f6bd1b7`. Результат PASS требует успеха всех обязательных фаз и восьми критериев. Если в готовой VM нет Ruff, отметьте LINT и LINT_DIFF как BLOCKED и оцените CI по результату Actions. Отсутствие локального Ruff само по себе не препятствует PASS при чистом Ruff в Actions и успехе прочих обязательных фаз. FAIL для воспроизводимого дефекта. BLOCKED для недоступной обязательной фазы, включая отсутствие доступа к GitHub Actions. При смешанном результате отдайте приоритет подтверждённой ошибке. Опишите незавершённое и точную причину. Следующий кандидат получает своё ТЗ.

Отметьте LIVE_SYSTEMD=NOT_RUN, LIVE_FREEPOOL=NOT_RUN и LIVE_SINGBOX=NOT_RUN. Фактическая смена UID и проверка ограничений PID 1 требуют отдельного окна. Зафиксируйте DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false. Установку R6 и переход на другой кандидат согласовывают отдельно.
