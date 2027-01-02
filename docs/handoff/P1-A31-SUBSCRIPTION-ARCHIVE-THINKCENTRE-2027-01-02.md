# P1 · Проверка Linux-архива A31 и подписок R6 в VM

**Flash · задание `p1-a31-subscription-archive-2027-01-02-56da3791` · 2 января 2027 года.** [Отчёт 7263df5a](https://github.com/1521572-lang/xgw/blob/7263df5afc341cfee3274bcbef020e803e4cd382/docs/reports/p1-a31-subscription-card-check-2027-01-02-56da3791.md) подтвердил восемь критериев для исходников `56da379129dd8dde4d06e4d45dde92e804486a1e`. Проверьте этот же SHA из двух независимо собранных Linux-архивов. Сравните состав с принятыми R2 и R6, подтвердите работу подписок, мобильной группы, обеих оболочек Qt и панели из временной установки. Сохраните проверенный архив и файл контрольной суммы. Для сравнения используйте R2 и R6 из прежних заданий. [Приёмка R6](https://github.com/1521572-lang/xgw/blob/86f77594067267fe4b05e19a71a322f342dd5904/docs/reports/p1-subscription-visibility-no-links-2026-12-31-58b32813.md) · [Запуск 53238490080](https://github.com/1521572-lang/xgw/actions/runs/53238490080).

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в одноразовую VM и обратно, управление VM. На хосте исключите сборку, распаковку, запуск проверок и доступ к рабочему шлюзу, устройствам, конфигурации, БД и журналам. Используйте готовую Ubuntu 24.04 amd64 Qt, обычную учётную запись, `-nic none` с подготовки, отдельные HOME, TMPDIR, XDG_RUNTIME_DIR, XGW_ROOT. Разрешены только синтетические данные, временный SQLite, loopback и Xvfb внутри гостя. Исключите sudo, установку пакетов, реальные службы systemd, Xray, sing-box, SSTP, pppd, рабочий VPN, сетевые испытания, CI, выпуск, слияние, установку и откат рабочего шлюза. Для временной установки кода используйте только `Installer._code()` через существующий помощник. Утрату изоляции или целостности считайте основанием для остановки. Если нет локального входа или инструмента, отметьте зависимую фазу BLOCKED. Завершите независимые проверки, сохраните первый отказ и опубликуйте один отчёт.

| Привязка | Значение |
|---|---|
| Кандидат | `56da379129dd8dde4d06e4d45dde92e804486a1e` |
| Родитель | `657fc1d52e8decbe7e95b926881d4511ddb39444` |
| Объединение | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| Родители объединения · A31 и R6 | `6cd6d8fac0125ae696a16a660d57695b785c3c57` / `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| Общая база · main | `30bff0adb238e87b833bdc267fc7cb5741235d5e` / `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` |
| Исходники R2 | `cf36f302f41e354e34f79e7bc19fec073bdd0abf` |
| Ref | `refs/heads/codex/a31-subscription-card-check-20270102` |
| SHA-256 бандла | `43d6633190082328654bf4b118eca6dc64d4aaf6906aa44f2218e69279a7bca5` |
| Предыдущее ТЗ · SHA-256 | `75758ee3548961fe22bdd7368a5e9325ffd96845` / `3c7c913adcbb158057898859bca1b85e1fa3fee476c8812d9b1a3b93dec223e6` |
| Отчёт · SHA-256 MD / JSON | `7263df5afc341cfee3274bcbef020e803e4cd382` / `295b8d479b1b13af6c1bc7dcc4959ff4a3d9d19d04a0a54a23589fedb199269e` / `5b158c0facb977123794747425a2e929df6099d27eb7aa95026155576cf7bd6f` |
| SHA-256 источников · 53 строки | `a70f97c01d62e64e212c71042502f6bd55c99c99b105bbfbe2e7324bac5f19ab` |
| SHA-256 состава поставки · 710 исходных файлов | `e844c049a85567da157226d5f359519832da7d47e38b05349c913577b5ad6b08` |
| SHA-256 входов · 11 строк | `f845179223f236103fd962870ed4219f4b64bdbc0dd0e8f0737f202f6d8c1b96` |
| SHA-256 ancestry.txt | `5bd3b0b7c8ee0d9ce509c7d2186725fd4b4fc3d6dd712fd13f52c0225356de9e` |
| SHA-256 окружения Qt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| Linux v0.2.0 · 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R6 · 2 233 108 байт | `4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48` |
| Sidecar R6 | `5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849` |

## A. Привязка в Git

Задайте TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC начала. Используйте одну сессию Bash. Сверьте указатели Git, предыдущие отчёты, ТЗ и бандлы. Новый бандл для того же SHA не требуется. Архивы R2 и R6 служат для сравнения и проверки возврата файлов в VM. Все файлы проверки подготовьте в новом временном каталоге.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${TASK_SHA:?} =~ ^[a-f0-9]{40}$ && ${TASK_SHA256:?} =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=56da379129dd8dde4d06e4d45dde92e804486a1e
parent=657fc1d52e8decbe7e95b926881d4511ddb39444
merge=07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26
orig=6cd6d8fac0125ae696a16a660d57695b785c3c57
subscription=58b3281389036fa42a25a8b5f7aa589df1578e8a
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
base=8bc9b21a6b4089cb8712f4e84e3675d34babbe4c
ref=refs/heads/codex/a31-subscription-card-check-20270102
subref=refs/heads/codex/subscription-visibility-no-links-20261231
previous=7263df5afc341cfee3274bcbef020e803e4cd382
prior_task=75758ee3548961fe22bdd7368a5e9325ffd96845
sub_report=86f77594067267fe4b05e19a71a322f342dd5904
sub_task=ee01469d65526eb323c9ddf1cf658098be683af1
card=docs/handoff/P1-A31-SUBSCRIPTION-ARCHIVE-THINKCENTRE-2027-01-02.md
bundle=docs/handoff/artifacts/xgw-p1-a31-subscription-card-check.bundle
pin=$(mktemp -d /var/tmp/xgw-a31-archive.XXXXXXXX)
input="$pin/input"
mkdir -m 700 "$input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$merge" "$orig" \
    "$subscription" "$source_r2" "$target" "$base" "$sub_report" "$sub_task" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-a31-subscription-archive-2027-01-02-56da3791' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
git show "$task:$bundle" | sha256sum | grep -Fx '43d6633190082328654bf4b118eca6dc64d4aaf6906aa44f2218e69279a7bca5  -'
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
test "$(git rev-parse "$task^")" = "$previous"
test "$(git rev-parse "$previous^")" = "5e6e86a660a338ad88b72c5058b8e2eecdbced72"
test "$(git rev-parse "$previous^^")" = "$prior_task"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$parent^")" = "$merge"
test "$(git rev-parse "$merge^")" = "$orig"
test "$(git rev-parse "$merge^2")" = "$subscription"
test "$(git merge-base "$orig" "$subscription")" = "$target"
test "$(git rev-parse "$base^")" = "$target"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" "$subref" \
    refs/heads/main refs/heads/integration/proton-ui-20261211 refs/heads/docs/thinkcentre-updates >"$pin/refs"
printf '%s\t%s\n' "$code" "$ref" "$subscription" "$subref" "$base" refs/heads/main \
    "$target" refs/heads/integration/proton-ui-20261211 "$docs" refs/heads/docs/thinkcentre-updates >"$pin/expected"
LC_ALL=C sort "$pin/refs" >"$pin/remote.sorted"
LC_ALL=C sort "$pin/expected" | cmp - "$pin/remote.sorted"
for row in "parent $parent 1" "merge $merge 2" "orig $orig 143" "base $base 154" \
    "target $target 155" "subscription $subscription 15" "source_r2 $source_r2 95"; do
    read -r label tip count <<<"$row"
    actual=$(git rev-list --left-right --count "$tip...$code")
    test "$actual" = "$(printf '0\t%s' "$count")"
    printf '%s %s %s\n' "$label" "$tip" "$actual"
done | tee "$pin/ancestry.txt"
printf '%s  %s\n' 5bd3b0b7c8ee0d9ce509c7d2186725fd4b4fc3d6dd712fd13f52c0225356de9e "$pin/ancestry.txt" | sha256sum --strict -c -
test "$(git rev-list --left-right --count "$source_r2...$subscription")" = "$(printf '0\t80')"
git show "$code:docs/helpers/release_handoff_bundle.py" >"$pin/export.py"
printf '%s  %s\n' 644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613 "$pin/export.py" | sha256sum --strict -c -
/usr/bin/python3 -I -B "$pin/export.py" --task "$task" --card "$card" --card-sha256 "$TASK_SHA256" \
    --bundle "$bundle" --bundle-sha256 43d6633190082328654bf4b118eca6dc64d4aaf6906aa44f2218e69279a7bca5 \
    --candidate "$code" --ref "$ref" --output "$pin/code.bundle" | tee "$pin/handoff.log"
git show "$sub_task:docs/handoff/artifacts/xgw-p1-subscription-visibility-no-links.bundle" >"$pin/subscription.bundle"
git bundle verify "$pin/subscription.bundle"
test "$(git bundle list-heads "$pin/subscription.bundle")" = "$subscription $subref"
git show "$prior_task:$bundle" | cmp - "$pin/code.bundle"
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
git diff --name-only "$parent" "$code" >"$input/files"
test "$(cat "$input/files")" = tests/test_subscription_pipeline.py
git diff --name-only "$subscription" "$code" >"$input/subscription-files"
test "$(wc -l <"$input/subscription-files")" -eq 190
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --exit-code a403ef1c355bc9d479f0a18e4246342166754958 "$subscription" -- "${ship[@]}"
git diff --name-only "$source_r2" "$subscription" -- "${ship[@]}" >"$input/delta-r2-r6"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$input/delta-r2"
git diff --name-only "$subscription" "$code" -- "${ship[@]}" >"$input/delta-r6"
test "$(wc -l <"$input/delta-r2-r6")" -eq 8
test "$(wc -l <"$input/delta-r2")" -eq 72
test "$(wc -l <"$input/delta-r6")" -eq 70
git -c tar.umask=0002 archive --format=tar -o "$input/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$input/subscription.tar" "$subscription"
cat >"$input/sources.sha256" <<'SOURCES'
886675a234835a7020f66916ff23f122a83a0c65e2e5c10a51f024ded88549fe  candidate/docs/helpers/acceptance_test_gate.py
59f302f661b1d55f14097f26f995be84b46a6ac7cc2ddbd9854a10c0bf60dcf6  candidate/docs/helpers/gui_dashboard_demo.py
baa2f230938ca99cc4a35131ea7b767def0a5adb2b64775430cb97f2226a69c1  candidate/docs/helpers/gui_dashboard_prefix.py
513b9879159c87a17cabf4db9de262b8abe57136979797863324b89923f05d2f  candidate/docs/helpers/install_code_readiness.py
c0f7b455a647ddaf3cbc3c7fe9d8f2552ef92764ee94a898d35dbbe41fd9bef2  candidate/docs/helpers/install_code_runtime.py
4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  candidate/docs/helpers/noble_qt_environment.sh
acb0a335aec611af75726737d9aed5631ff7d3da242f5911d7fe7d8c633fab28  candidate/docs/helpers/proton_code_rehearsal.py
4d9c61cddc2ec144dd66301a19348a69d7f98a87e71aaa749e38893687b2a867  candidate/docs/helpers/release_archive_delta.py
6ba17b71b15cecc3025c73230b264a0227c3497579a716372a0115bf486bfaeb  candidate/docs/helpers/release_archive_gui.py
fb057e33a06e5249db9665d98314b799e8c3cbc02254bbce313dc5c2f6bd5000  candidate/docs/helpers/release_archive_panel.py
4d12787a6df7bdbf610a2d94fe11db46f92c1735ca14e7049245f13da50592ff  candidate/docs/helpers/release_archive_window_readiness.py
644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613  candidate/docs/helpers/release_handoff_bundle.py
84121f598037861f26e15310d7288f70a7522312a42bd127fb32e7ee3b0dd508  candidate/docs/helpers/release_repack.py
a82e82d6fafc4073599519345b60843a559b09fbf9e4556b59232038fefce52d  candidate/docs/helpers/release_subscription_prefix.py
c6cd6c90413d0a35700c19271fbce871b096a89637f95fa57172c60a9c0039fe  candidate/docs/helpers/subscription_choices.py
47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  candidate/tests/conftest.py
698273f3411ae5b80677fed3dd3faf86a3d29a9faaa84e01a1ba46ee3e514eb5  candidate/tests/fake_tailscale.py
a0ca603bb3b82164af29ebcc76dce533088209b5d776f1166a3de86622489104  candidate/tests/fakenet.py
2ac6f06086ef234daf549e2e85acc3369d38027bb8d7097d3507b020f9be912d  candidate/tests/fakesys.py
1d2373c5ca1fd32c91576c840c697d7cd54ca646284a7a356c469534be42ec22  candidate/tests/fakexray.py
cdba2d8a8c470c0b72cde6d7efcda872d65a98d7cee77d01a13e05e57a30ff20  candidate/tests/fixtures/gui/pool-work.json
cc31bfa20ff0b7251b0dc9ce9bb79b8f9466f8e7395102c2c58f7899f3a0f175  candidate/tests/fixtures/gui/state-cores.json
b440e00d3e58b209b893c54339b27ef4440f7faffeac841cfd052817cb63f9fe  candidate/tests/fixtures/gui/state-empty.json
a159d15652f22ebbdee3e37a5dd360eab1299cc2aed078f13c39939dae84a285  candidate/tests/fixtures/gui/state-reserve.json
f290fbedaf66d7e2d51ba62424aa80b16d247c00e81b121abe2ba9ad29b5422a  candidate/tests/fixtures/gui/state-stranded.json
73736b6c3fa96ce6557c12c18f2b8f54f8eec2ca49c711b11ee1a43176e6ff1a  candidate/tests/fixtures/gui/state-trouble.json
a04a417332c0ef7f369b81b278bb0d6712150b67c4d162fbb3f57e2f1400c2de  candidate/tests/fixtures/gui/state-tspu.json
3164a37896c09f8dada19f13d3b65a53045d650d28a7606f5d6e50f0926e2a0b  candidate/tests/fixtures/gui/state-work.json
6edec1b9c42a0285dd0829d2c77c84f04c3acc413daa68724640d5ba8a07da38  candidate/tests/fixtures/gui/traffic-work.json
57d5fd064c99696ea11281a973c26b5ef11adb9b3b1bcb8d3a2dcf53576b84b1  candidate/tests/links.py
c1f5c6c3ae15aaef8125d3bcc087968281cdd774f1cd55bb00b917cfe919d574  candidate/tests/panel_demo.py
5655f157e71e5a0337f447952dd15aeb6e7f8ecbc2c7142a343abc3057aa8d5f  candidate/tests/test_generator.py
15894bdf9a77a9150ef7181a7b0ac07fd83de26677237f80b7e38c009f5b88ef  candidate/tests/test_gui_listing.py
8dd8fcb315b8355f375ab386fba5f2c35df84d3246bcf7d9ea139d7c7da31a2a  candidate/tests/test_gui_qt.py
58a7b96143975075ed81beef541232e8d051f992a51e4bd19ba74ddca84f2aaf  candidate/tests/test_gui_server_data.py
7867a403b4b4915bd885d1368781a8fb10c0c9b504db797d9cd9c9a28ba3d0c7  candidate/tests/test_netcheck.py
060a216542a508ae74cf7301f5586fae1bb68af8c0ce3c441041c4cff90f2147  candidate/tests/test_ops.py
c4d67a1a7415a2e01644d4f8c93cf94faa26a7e10179b16d4eaddecfdf9a2e22  candidate/tests/test_panel.py
4c7475e36eac694d05d0167e16eb1daccacfa962d03694e1bcf0274f86739f4a  candidate/tests/test_runtime.py
c214bda8ff3505ede37a523ca599f65b61749721bf9539d2cb4617cc72fbf25a  candidate/tests/test_subscription_access.py
c4b8d46959a772026f79d70c9d1d17eb8682e2e887afd0ff34c3fefa217f05bd  candidate/tests/test_subscription_pipeline.py
35c500bb28782177d1365b3bb739d2bc6bf983b94ce33f257bedc20f766725d6  candidate/tests/test_vpn_ui_dashboard.py
4b76e754ce34eb9ac2de98ce6e720b7daea8a2a46bfaf31c51d7a3fe56041b78  candidate/tests/test_vpn_ui_map_visibility.py
14c94c62fec5364f97e7d5354f7732c09b6f048888037a943e6c828ef4c395e3  candidate/tests/test_vpn_ui_sidebar.py
b3a15e92d142256386754bd1a3e033541b89071ddb0d1b5284bfbfc0991966d9  candidate/tests/test_vpn_ui_window.py
295b8d479b1b13af6c1bc7dcc4959ff4a3d9d19d04a0a54a23589fedb199269e  evidence/p1-a31-subscription-card-check-2027-01-02-56da3791.md
5b158c0facb977123794747425a2e929df6099d27eb7aa95026155576cf7bd6f  evidence/p1-a31-subscription-card-check-2027-01-02-56da3791.json
3c7c913adcbb158057898859bca1b85e1fa3fee476c8812d9b1a3b93dec223e6  evidence/P1-A31-SUBSCRIPTION-CARD-CHECK-THINKCENTRE-2027-01-02.md
43d6633190082328654bf4b118eca6dc64d4aaf6906aa44f2218e69279a7bca5  evidence/xgw-p1-a31-subscription-card-check.bundle
b8ad87b0260cbe8f9dd0e89f145fe0174e9962529f92a82de5231d5cb2eb70f4  evidence/p1-subscription-visibility-no-links-2026-12-31-58b32813.md
b16a83672877a620b2f654c4aec5d2ea676890afeba7ecafb71859351c949997  evidence/p1-subscription-visibility-no-links-2026-12-31-58b32813.json
c3b6b60c591efb760a589be1187bf6591c55deb2a6ed024dea2c7bbaea2c0aa3  evidence/P1-SUBSCRIPTION-VISIBILITY-NO-LINKS-THINKCENTRE-2026-12-31.md
60349f4ec4c7615822da0687f658a245d2e9e65aca9570699f2094244f6bd1b7  evidence/xgw-p1-subscription-visibility-no-links.bundle
SOURCES
printf '%s  %s\n' a70f97c01d62e64e212c71042502f6bd55c99c99b105bbfbe2e7324bac5f19ab "$input/sources.sha256" | sha256sum --strict -c -
while read -r digest path; do
    case "$path" in
        candidate/*) item="$code:${path#candidate/}" ;;
        evidence/p1-a31-subscription-card-check-2027-01-02-56da3791.*) item="$previous:docs/reports/${path#evidence/}" ;;
        evidence/p1-subscription-visibility-no-links-2026-12-31-58b32813.*) item="$sub_report:docs/reports/${path#evidence/}" ;;
        evidence/P1-A31-SUBSCRIPTION-CARD-CHECK-THINKCENTRE-2027-01-02.md) item="$prior_task:docs/handoff/P1-A31-SUBSCRIPTION-CARD-CHECK-THINKCENTRE-2027-01-02.md" ;;
        evidence/xgw-p1-a31-subscription-card-check.bundle) item="$prior_task:$bundle" ;;
        evidence/P1-SUBSCRIPTION-VISIBILITY-NO-LINKS-THINKCENTRE-2026-12-31.md) item="$sub_task:docs/handoff/P1-SUBSCRIPTION-VISIBILITY-NO-LINKS-THINKCENTRE-2026-12-31.md" ;;
        evidence/xgw-p1-subscription-visibility-no-links.bundle) item="$sub_task:docs/handoff/artifacts/xgw-p1-subscription-visibility-no-links.bundle" ;;
        *) exit 2 ;;
    esac
    git show "$item" | sha256sum | grep -Fx "$digest  -" > /dev/null
done <"$input/sources.sha256"
test "$(wc -l <"$input/sources.sha256")" -eq 53
printf '%s\n' SOURCES=PASS
~~~

## B. Входы и перенос

Используйте локальные копии с проверенными SHA-256. Для R6 возьмите пару из каталога release-copy по [отчёту о передаче](https://github.com/1521572-lang/xgw/blob/530c3f12c3231c290a79ac1d65f3bfdbffa5330a/docs/reports/p1-subscription-r6-transfer-2026-12-31-12befc2e.md). Для R2 используйте архив по отчёту об установке. С исходным Linux v0.2.0 сверяется комплект zapret2. Если вход отсутствует, укажите BLOCKED и сохраните доступные результаты сверки Git. В госте при наличии входов выполните C–E.

~~~bash
copy_input() {
    local origin=$1 name=$2 digest=$3
    [[ -f "$origin" && ! -L "$origin" ]]
    printf '%s  %s\n' "$digest" "$origin" | sha256sum --strict -c -
    cp -- "$origin" "$input/$name"
}
copy_input "${XGW_BASELINE_ARCHIVE:?}" baseline.tar.gz ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236
copy_input "${XGW_R2_ARCHIVE:?}" r2.tar.gz 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
copy_input "${XGW_R6_ARCHIVE:?}" r6.tar.gz 4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48
copy_input "${XGW_R6_SIDECAR:?}" r6.sha256 5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849
cat >"$input/inputs.sha256" <<'INPUTS'
e063523b712081a332fbdad53ac5ffaf3f2fa7b6860536292e195675ca71d583  candidate.tar
fcc937e64cea61567e32189eb8c8418dba65d0af7cf7537b19f806c99d2ba8cd  subscription.tar
c52e6480922cb6a56cc60149a780c299048f2b18a30474d0cd497c88446a6f38  files
58c0632e423846868c562c7c39ad743a561006c8a5a965bdd687afcb7319c7df  subscription-files
3105fcdb596e9a5c649f649ac7632a54b31419aa2234eee3a85eeb39d3b39552  delta-r2
c6238d2a3c2b2c2843e5d2b361d74105515c2d09e672ce5d213bd71305c0c03f  delta-r6
f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22  delta-r2-r6
ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236  baseline.tar.gz
2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e  r2.tar.gz
4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48  r6.tar.gz
5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849  r6.sha256
INPUTS
printf '%s  %s\n' f845179223f236103fd962870ed4219f4b64bdbc0dd0e8f0737f202f6d8c1b96 "$input/inputs.sha256" | sha256sum --strict -c -
(cd "$input" && sha256sum --strict -c inputs.sha256)
~~~

Передайте только содержимое input в гостя на носителе только для чтения. Задайте XGW_INPUT_DIR и XGW_RESULT_DIR абсолютными путями внутри VM. Для результатов используйте отдельный носитель. Храните исходные отчёты, карту SHA, XML и логи локально. Лимит VM 4 часа. Для Qt используйте свежий процесс и отдельные каталоги каждого запуска. Не включайте в отчёт имена устройств, подписки, адреса, рабочие журналы или содержимое конфигурации.

## C. Две сборки и проверка состава

Все команды C–E выполняйте в одной сессии Bash внутри отключённой от сети VM. После успешной проверки входов сохраните окружение и манифесты. Для фиксированного дерева берите состав из трёх манифестов. Отдельно сверьте хеши всех исходников в обоих архивах и 15 файлов комплекта zapret2 из подписанного v0.2.0.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
test "$(ls -1 /sys/class/net)" = lo
[[ "$XGW_INPUT_DIR" != "$XGW_RESULT_DIR" ]]
test_py="$HOME/dns-env/bin/python"
[[ "$test_py" = /* && -x "$test_py" ]]
pin=$(mktemp -d /var/tmp/xgw-a31-archive.XXXXXXXX)
input="$XGW_INPUT_DIR"
out="$XGW_RESULT_DIR/p1-a31-subscription-archive-2027-01-02-56da3791"
mkdir -m 700 "$out" "$pin"/{candidate,subscription,home,tmp,runtime}
export HOME="$pin/home" TMPDIR="$pin/tmp" XDG_RUNTIME_DIR="$pin/runtime" XGW_ROOT="$pin/root"
export LANG=C.UTF-8 PATH=/usr/bin:/bin
unset PYTHONPATH PYTHONHOME XGW_VISIBILITY_CONTROL DISPLAY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS
unset PYTHONOPTIMIZE PYTEST_ADDOPTS PYTEST_PLUGINS XAUTHORITY
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
printf '%s  %s\n' f845179223f236103fd962870ed4219f4b64bdbc0dd0e8f0737f202f6d8c1b96 "$input/inputs.sha256" \
    a70f97c01d62e64e212c71042502f6bd55c99c99b105bbfbe2e7324bac5f19ab "$input/sources.sha256" | sha256sum --strict -c -
(cd "$input" && sha256sum --strict -c inputs.sha256)
test "$(stat -c %s "$input/baseline.tar.gz")" = 2210773
test "$(stat -c %s "$input/r2.tar.gz")" = 2231692
test "$(stat -c %s "$input/r6.tar.gz")" = 2233108
name=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
printf '%s  %s\n' 4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48 "$name" | cmp - "$input/r6.sha256"
tar -xf "$input/candidate.tar" -C "$pin/candidate"
tar -xf "$input/subscription.tar" -C "$pin/subscription"
awk '$2 ~ /^candidate\//' "$input/sources.sha256" >"$pin/guest-sources"
test "$(wc -l <"$pin/guest-sources")" -eq 45
(cd "$pin" && sha256sum --strict -c guest-sources)
cd "$pin/candidate"
bash docs/helpers/noble_qt_environment.sh "$test_py" >"$out/environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$out/environment.txt" | sha256sum --strict -c -
grep -Fxq '        assert visible_names == names' tests/test_subscription_pipeline.py
cp "$input"/{sources.sha256,inputs.sha256,delta-r2,delta-r6,delta-r2-r6} "$out/"
/usr/bin/python3 -I -B - >"$out/payload.sha256" <<'PY'
import hashlib
import json
from pathlib import Path

core = Path("packaging/release-files.txt").read_text().splitlines()
gui = Path("src/xgw/gui/proton-files.txt").read_text().splitlines()
upstream = json.loads(Path("third_party/zapret2/UPSTREAM.json").read_text())["files"]
assert (len(core), len(gui), len(upstream)) == (209, 431, 70)
paths = core + ["vpn_ui/" + p for p in gui] + ["third_party/zapret2/" + p for p in upstream]
assert len(paths) == len(set(paths)) == 710
for path in sorted(paths):
    file = Path(path)
    assert file.is_file() and file.resolve() == Path.cwd() / file
    print(hashlib.sha256(file.read_bytes()).hexdigest(), path, sep="  ")
PY
printf '%s  %s\n' e844c049a85567da157226d5f359519832da7d47e38b05349c913577b5ad6b08 "$out/payload.sha256" | sha256sum --strict -c -
sha256sum --strict -c "$out/payload.sha256" >"$out/source-check.log"
record() {
    local phase=$1 rc=0
    shift
    "$@" >"$out/$phase.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc" | tee -a "$out/steps.log"
}
for label in A B; do
    mkdir -m 700 "$pin/tmp-$label"
    record REPACK-$label timeout -k 10s 5m env TMPDIR="$pin/tmp-$label" \
        /usr/bin/python3 -I -B docs/helpers/release_repack.py \
        --baseline "$input/baseline.tar.gz" --output "$pin/$label"
done
test -f "$pin/A/$name"
test -f "$pin/B/$name"
first="$pin/A/$name"
second="$pin/B/$name"
cmp "$first" "$second"
cmp "$first.sha256" "$second.sha256"
(cd "$pin/A" && sha256sum --strict -c "$name.sha256")
(cd "$pin/B" && sha256sum --strict -c "$name.sha256")
digest=$(sha256sum "$first" | cut -d' ' -f1)
printf '%s  %s\n' "$digest" "$name" | cmp - "$first.sha256"
printf 'REPRODUCIBLE=PASS SHA256=%s BYTES=%s\n' "$digest" "$(stat -c %s "$first")" | tee "$out/reproducible.log"
~~~

В случае отказа сборки или различия байтов сохраните результаты обеих попыток и причину. Переход к использованию архива допускается только после совпадения двух пар. Проверьте ровно три сравнения. В каждом проверяются порядок, типы, метаданные членов архива и точный список замен.

~~~bash
compare_archive() {
    local label=$1 previous=$2 previous_hash=$3 archive=$4 hash=$5 root=$6 list=$7
    local -a changed
    mapfile -t changed <"$input/$list"
    record "$label" env PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
        --previous "$previous" --previous-sha256 "$previous_hash" \
        --archive "$archive" --sha256 "$hash" --source "$root" "${changed[@]}"
}
compare_archive R2-R6 "$input/r2.tar.gz" 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e \
    "$input/r6.tar.gz" 4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48 "$pin/subscription" delta-r2-r6
compare_archive R2-CANDIDATE "$input/r2.tar.gz" 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e \
    "$first" "$digest" "$pin/candidate" delta-r2
compare_archive R6-CANDIDATE "$input/r6.tar.gz" 4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48 \
    "$first" "$digest" "$pin/candidate" delta-r6
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=8' "$out/R2-R6.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=72' "$out/R2-CANDIDATE.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=70' "$out/R6-CANDIDATE.log"
PYTHONPATH=.:src /usr/bin/python3 -B -P - "$pin" "$input" "$out" "$first" "$digest" <<'PY' | tee "$out/layout.log"
import sys
from pathlib import Path

from docs.helpers import install_code_readiness as files
from docs.helpers.release_archive_delta import snapshot
from docs.helpers.release_archive_gui import prepare_archive
from docs.helpers.release_archive_window_readiness import R6_CHANGES, check_archive_changes
from xgw import zapret2_bundle
from xgw.install import UNIT_FILES
from xgw.watch.panel import PANEL_UI_FILES, require_ui_files

pin, inputs, out, first = map(Path, sys.argv[1:5])
digest = sys.argv[5]
source = {}
for row in (out / "payload.sha256").read_text().splitlines():
    sha, path = row.split("  ", 1)
    source["xgw/" + path] = sha
native = "xgw/" + zapret2_bundle.RELATIVE.as_posix() + "/"
base = snapshot(inputs / "baseline.tar.gz", "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236")
native_files = {p: sha for p, (_, sha) in base.items() if p.startswith(native) and sha}
assert len(native_files) == 15
assert not source.keys() & native_files.keys()
expected = source | native_files
for archive in (first, pin / "B" / first.name):
    members = snapshot(archive, digest)
    assert len(members) == 766
    assert {p: sha for p, (_, sha) in members.items() if sha} == expected
    assert sum(sha is None for _, sha in members.values()) == 41
    assert all(members[p] == base[p] for p in native_files)
    print("PAYLOAD=PASS FILES=725 SOURCE=710 NATIVE=15 DIRS=41")
    assert {p for p, (_, sha) in members.items() if not sha} == {
        parent.as_posix() for p in expected for parent in Path(p).parents if parent != Path(".")
    }
trees = {}
for label, archive, sha in (
    ("R2", inputs / "r2.tar.gz", "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e"),
    ("R6", inputs / "r6.tar.gz", "4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48"),
    ("CANDIDATE", first, digest),
):
    folder = pin / ("tree-" + label)
    folder.mkdir()
    prepare_archive(archive, sha, folder)
    tree = folder / "xgw"
    trees[label] = tree
    assert len(files.manifest(tree)) == 636
    zapret2_bundle.validate(tree / zapret2_bundle.RELATIVE)
    require_ui_files(tree / "src/xgw/ui")
    assert len(PANEL_UI_FILES) == 10 and len(UNIT_FILES) == len(set(UNIT_FILES)) == 10
    for unit in UNIT_FILES:
        assert files.digest(tree / "packaging" / unit) == source["xgw/packaging/" + unit]
    for asset in PANEL_UI_FILES:
        assert files.digest(tree / "src/xgw/ui" / asset) == source["xgw/src/xgw/ui/" + asset]
    print(label, "MANIFEST=636 UNITS=10 WEB=10 NATIVE=VALID")

def installed_changes(path):
    selected = set()
    for item in path.read_text().splitlines():
        p = Path(item)
        if p == Path("README.md"):
            continue
        for src, dst in files.LAYOUT:
            if p.is_relative_to(src):
                selected.add(dst / p.relative_to(src))
                break
        else:
            raise ValueError(f"unexpected path: {item}")
    return selected

r2, r6, new = (trees[k] for k in ("R2", "R6", "CANDIDATE"))
delta2 = installed_changes(inputs / "delta-r2")
delta6 = installed_changes(inputs / "delta-r6")
assert len(delta2) == 71 and len(delta6) == 69
check_archive_changes(r2, r6, R6_CHANGES, "R2-R6")
check_archive_changes(r2, new, delta2, "R2-candidate")
check_archive_changes(r6, new, delta6, "R6-candidate")
assert files.digest(new / "src/xgw/watch/panel.py") == "f56f44b978e49061dff63627fc9f03e9e3a751bffbceba79995e184ddf5733ba"
print("LAYOUT=PASS R2_TO_R6=8 R2_TO_CANDIDATE=71 R6_TO_CANDIDATE=69")
PY
~~~

## D. Временная установка и проверки из архива

Выполните R2 → кандидат → R2 в отдельном временном дереве. Сверьте 636 файлов, 10 файлов юнитов, контрольные суммы и режимы исполняемых файлов. Для исходного состояния используйте только R2 из входов. Вызов stage копирует код во временный префикс через Installer._code. Десять файлов юнитов копируются в отдельный каталог внутри этого префикса для сравнения. Регистрацию и запуск служб исключите. Для проверок интерфейса разворачивайте кандидат отдельно из проверенного архива.

~~~bash
switch_rc=0
PYTHONPATH=.:src /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$out/switch.log" || switch_rc=$?
import os
import shutil
import sys
from pathlib import Path

from docs.helpers import install_code_readiness as files
from docs.helpers.gui_dashboard_prefix import stage
from docs.helpers.proton_code_rehearsal import CODE_PATHS, fingerprint
from xgw.install import UNIT_FILES

pin = Path(sys.argv[1])
r2 = pin / "tree-R2/xgw"
new = pin / "tree-CANDIDATE/xgw"
root = pin / "switch"
root.mkdir()
units = root / files.SYSTEMD
units.mkdir(parents=True)
for unit in UNIT_FILES:
    shutil.copyfile(r2 / "packaging" / unit, units / unit)
env = {**os.environ, "XGW_ROOT": str(root)}
before = None
for label, tree, state in (
    ("START", r2, "BASELINE"), ("UPDATE", new, "CANDIDATE"), ("RETURN", r2, "BASELINE"),
):
    stage(tree, root, env)
    result = files.readiness(r2, new, root)
    assert result["state"] == state and result["changed"] == 71
    assert result["expected"] == 636 and result["code_only"] is False
    assert all(result[field] == 0 for field in ("missing", "extra", "drift"))
    assert result["matched_baseline"] == (636 if tree == r2 else 565)
    assert result["matched_candidate"] == (565 if tree == r2 else 636)
    assert files.registered_units(tree, root, list(UNIT_FILES))["matched"] == 10
    current = fingerprint(root, (*CODE_PATHS, files.SYSTEMD))
    if label == "START":
        before = current
    if label == "RETURN":
        assert before == current
    print(label, state, "FILES=636 UNITS=10", flush=True)
print("SWITCH=PASS")
PY
printf 'SWITCH RC=%s\n' "$switch_rc" | tee -a "$out/steps.log"
record PANEL timeout -k 15s 12m env PYTHONPATH=.:src /usr/bin/python3 -P -B \
    -m docs.helpers.release_archive_panel --archive "$first" --sha256 "$digest" --output "$out/panel"
grep -Fx 'PACKED_PANEL=PASS CASES=18' "$out/PANEL.log" || printf '%s\n' PANEL_CHECK_REQUIRED
bootstrap='
from pathlib import Path
import sys
sys.path.insert(0, sys.argv.pop(1))
from docs.helpers.release_subscription_prefix import prepare, run
sys.path.pop(0)
'
setup="$bootstrap"'
prepare(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
'
driver="$bootstrap"'
raise SystemExit(run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[4:], panel_sha256=sys.argv[3]))
'
work="$pin/packed"
record PREFIX timeout -k 15s 8m "$test_py" -I -B -c "$setup" "$pin/candidate" "$first" "$digest" "$work"
grep -Fx PREFIX=PASS "$out/PREFIX.log"
grep -Fx 'MANIFEST=MATCH FILES=636' "$out/PREFIX.log"
for fixture in test_vpn_ui_dashboard.py test_panel.py test_subscription_pipeline.py \
    test_subscription_access.py test_vpn_ui_window.py test_gui_qt.py; do
    cmp "tests/$fixture" "$work/checks/tests/$fixture"
done
test "$(readlink -f "$work/checks/vpn_ui")" = "$work/prefix/opt/xgw/lib/xgw/_desktop/vpn_ui"
test "$(readlink -f "$work/checks/xgw")" = "$work/prefix/opt/xgw/lib/xgw"
pkg="$work/prefix/opt/xgw/lib/xgw"
panel=f56f44b978e49061dff63627fc9f03e9e3a751bffbceba79995e184ddf5733ba
printf '%s  %s\n' "$panel" "$pkg/watch/panel.py" | sha256sum --strict -c -
run_suite() {
    local phase=$1 platform=$2
    shift 2
    local -a launcher=()
    if [[ "$platform" == xcb ]]; then
        launcher=(xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' dbus-run-session --)
    fi
    mkdir -m 700 "$pin/home/$phase" "$pin/runtime/$phase" "$pin/tmp/$phase"
    record "$phase" timeout -k 15s 25m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
        HOME="$pin/home/$phase" XDG_RUNTIME_DIR="$pin/runtime/$phase" TMPDIR="$pin/tmp/$phase" \
        XGW_UI_QT=PyQt6 QT_QPA_PLATFORM="$platform" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "${launcher[@]}" "$test_py" -I -B -c "$driver" "$pin/candidate" "$work" \
        "$out/$phase.xml" "$panel" -o junit_family=xunit1 "$@"
}
run_suite OFFSCREEN offscreen tests/test_subscription_pipeline.py
run_suite X11 xcb tests/test_subscription_pipeline.py
run_suite ACCESS offscreen tests/test_subscription_access.py \
    tests/test_panel.py::test_state_counts_applied_servers_after_mobile_retirement \
    tests/test_panel.py::test_mobile_group_consent_and_aliases_across_subscriptions \
    tests/test_panel.py::test_subscription_replies_require_fresh_health_and_exclude_old_labels
run_suite QT offscreen tests/test_vpn_ui_window.py \
    tests/test_gui_qt.py::test_builtin_theme_survives_reopen \
    tests/test_gui_qt.py::test_builtin_theme_uses_light_without_a_valid_preference \
    tests/test_gui_qt.py::test_builtin_keeps_empty_subscription_until_hidden \
    tests/test_gui_qt.py::test_builtin_mobile_group_is_separate_and_requires_confirmation \
    tests/test_gui_qt.py::test_subscription_labels_preserve_literal_text_on_refresh \
    tests/test_gui_qt.py::test_subscription_refresh_wait_note_follows_current_state \
    tests/test_vpn_ui_dashboard.py::test_subscription_picker_never_counts_enabled_rows_as_live \
    tests/test_vpn_ui_dashboard.py::test_subscription_map_tracks_fresh_replies_and_label_changes \
    tests/test_vpn_ui_dashboard.py::test_subscription_input_reaches_second_catalog \
    tests/test_vpn_ui_dashboard.py::test_subscription_picker_shows_both_catalogs_with_one_reply \
    tests/test_vpn_ui_dashboard.py::test_other_subscription_switches_without_opening_popup \
    tests/test_vpn_ui_dashboard.py::test_subscription_popup_refresh_during_choice \
    tests/test_vpn_ui_dashboard.py::test_other_subscription_refresh_during_press \
    tests/test_vpn_ui_dashboard.py::test_other_subscription_tracks_identity_across_refresh \
    tests/test_vpn_ui_dashboard.py::test_other_subscription_fits_and_keeps_literal_name \
    tests/test_vpn_ui_dashboard.py::test_subscription_directory_distinguishes_mobile_only_from_hidden \
    tests/test_vpn_ui_dashboard.py::test_mobile_group_stays_separate_and_restores_subscription_filter \
    tests/test_vpn_ui_dashboard.py::test_hidden_server_cannot_be_current
record QT_HINT timeout -k 10s 2m env -i HOME="$pin/home" PATH=/usr/bin:/bin LANG=C.UTF-8 TMPDIR="$pin/tmp" \
    XDG_RUNTIME_DIR="$pin/runtime" XGW_ROOT="$work/prefix" XGW_UI_QT=PyQt6 QT_QPA_PLATFORM=offscreen \
    "$test_py" -I -B -c '
import sys
from pathlib import Path
pkg = Path(sys.argv[1])
sys.path[:0] = [str(pkg.parent), str(pkg / "_desktop")]
from types import SimpleNamespace

from PyQt6.QtWidgets import QApplication

from xgw.gui.pages import ServersPage

app = QApplication([])
client = SimpleNamespace(session=object(), actions=SimpleNamespace(busy=lambda _: False))
page = ServersPage(SimpleNamespace(client=client))
row = dict(name="бел. списки", sources=["A", "B"], source="A", fingerprint="1234abcd",
           status="member", tag="proxy-nl-1234", alive=True)
state = dict(now=100, updated=100, mobile_lists=False, mobile_servers=[row])
expected = (
    "Работающие участники и запасные со свежей успешной проверкой.",
    "Включая отключённые, недоступные и ожидающие проверки серверы.",
    "Серверы мобильных списков всех подписок.",
)
try:
    page.show_state(state)
    buttons = [page.subscription_filter.button(i) for i in range(3)]
    for button in buttons:
        button.click()
        page.show_state(dict(state, updated=101))
        assert tuple(item.toolTip() for item in buttons) == expected
    assert page.mobile_toggle.toolTip() == "Общее разрешение для мобильных списков всех подписок."
    page.tab_buttons[1].click()
    page.tab_buttons[0].click()
    assert tuple(item.toolTip() for item in buttons) == expected
    print("QT_HINT=PASS filters=3 toggle=1")
finally:
    page.close()
    app.processEvents()
' "$pkg"
~~~

В OFFSCREEN и X11 ожидаются по 50 проверок. В ACCESS ожидаются 55 случаев доступа к подпискам и три проверки панели. В QT ожидаются 12 проверок окна, 9 встроенного Qt и 42 сценария выбора подписки. Для проверки подсказок нужен отдельный QT_HINT. Если Xvfb или dbus-run-session отсутствует, укажите X11=BLOCKED. Проверки панели, доступа, подсказок и offscreen выполните независимо. Используйте исходные условия тестов. При тайм-ауте запишите длительность и последний известный тест.

~~~bash
PYTHONPATH=. /usr/bin/python3 -B -P - "$out" "$work" "$pin" "$panel" <<'PY' | tee "$out/contract.log"
import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from docs.helpers import install_code_readiness as files
from docs.helpers.acceptance_test_gate import read

out, work, pin = map(Path, sys.argv[1:4])
panel = sys.argv[4]
checks = work / "checks"
def passed(phase, expected):
    lines = (out / f"{phase}.log").read_text().splitlines()
    assert "IMPORTS=PREFIX" in lines
    assert lines.count("PANEL=PREFIX SHA256=" + panel) == 2
    path = out / f"{phase}.xml"
    rows = read(path, checks)
    assert all(row["outcome"] == "passed" for row in rows.values())
    counts = Counter(k.split("::")[0].split(".")[-1] for k in rows)
    assert counts == expected, counts
    print(phase, "PASS", len(rows), flush=True)
    return path

passed("ACCESS", {"test_subscription_access": 55, "test_panel": 3})
passed("QT", {"test_vpn_ui_window": 12, "test_gui_qt": 9, "test_vpn_ui_dashboard": 42})
assert "QT_HINT=PASS filters=3 toggle=1" in (out / "QT_HINT.log").read_text().splitlines()
assert "PACKED_PANEL=PASS CASES=18" in (out / "PANEL.log").read_text().splitlines()
assert "SWITCH=PASS" in (out / "switch.log").read_text().splitlines()
prefix = "tests.test_subscription_pipeline::"
new_test = prefix + "test_same_state_subscription_visibility["
expected = {
    "test_panel_state_reaches_second_subscription": 8,
    "test_second_subscription_survives_filter_and_refresh": 4,
    "test_panel_switch_keeps_both_subscriptions": 18,
    "test_hidden_subscription_stays_out_of_old_inventory": 8,
    "test_first_subscription_returns_without_stealing_selection": 6,
    "test_same_state_subscription_visibility": 6,
}
properties = {"panel_switch", "hidden_inventory", "hidden_transition", "first_return", "visibility"}

def collect(path):
    rows = read(path, checks)
    result = {}
    for case in ET.parse(path).iter("testcase"):
        key = case.get("classname") + "::" + case.get("name")
        assert key.startswith(prefix), key
        props = {}
        for prop in case.findall("./properties/property"):
            name = prop.get("name")
            if name in properties:
                assert name not in props
                props[name] = json.loads(prop.get("value"))
        result[key] = props
    assert result.keys() == rows.keys()
    return result

results = {}
for phase in ("OFFSCREEN", "X11"):
    current = collect(passed(phase, {"test_subscription_pipeline": 50}))
    new = {key: props for key, props in current.items() if key.startswith(new_test)}
    assert set(new) == {new_test + f"{mobile}-{reply}]" for mobile in (0, 110)
                        for reply in ("live", "stale", "waiting")}
    for key, props in sorted(new.items()):
        mobile, reply = key[len(new_test):-1].split("-")
        count = int(mobile)
        fresh = int(reply == "live")
        assert props == {"visibility": {
            "catalog": [125 - count, 1], "replies": [15, fresh], "managed": 2, "hidden": 1,
            "responding_groups": 2, "all_groups": 2, "search_groups": 1,
            "closed_labels": 2, "popup_sources": 2, "list_sources": 2,
            "selected_second": True, "second_replies": fresh, "second_all": 1, "mobile": count,
        }}
        print("VISIBILITY", phase, mobile, reply, json.dumps(props["visibility"], sort_keys=True))
    for test, number in expected.items():
        assert sum(key.startswith(prefix + test + "[") for key in current) == number
    assert sum("panel_switch" in props for props in current.values()) == 18
    assert sum("hidden_inventory" in props and "hidden_transition" in props
               for props in current.values()) == 8
    assert sum("first_return" in props for props in current.values()) == 6
    results[phase] = current
assert results["OFFSCREEN"] == results["X11"]
assert files.installed_matches(files.manifest(pin / "tree-CANDIDATE/xgw"), work / "prefix")
assert files.digest(work / "prefix" / files.PACKAGE / "watch/panel.py") == panel
phases = ["REPACK-A", "REPACK-B", "R2-R6", "R2-CANDIDATE", "R6-CANDIDATE",
          "SWITCH", "PANEL", "PREFIX", "OFFSCREEN", "X11", "ACCESS", "QT", "QT_HINT"]
assert (out / "steps.log").read_text().splitlines() == [phase + " RC=0" for phase in phases]
print("CONTRACT=PASS PAIRS=50 VISIBILITY=6 ACCESS=58 QT=63 PANEL=18")
PY
~~~

## E. Выгрузка и отчёт

Только после всех PASS выгрузите первую проверенную пару из VM на диск результатов. Передайте её одним каталогом. Сверьте байты перед выключением VM. Если проверка не завершена, сохраняйте логи и укажите EXPORT=SKIPPED. При ошибке переноса укажите EXPORT=BLOCKED. Не собирайте архив на ThinkCentre.

~~~bash
grep -Fx 'CONTRACT=PASS PAIRS=50 VISIBILITY=6 ACCESS=58 QT=63 PANEL=18' "$out/contract.log"
grep -Fx 'LAYOUT=PASS R2_TO_R6=8 R2_TO_CANDIDATE=71 R6_TO_CANDIDATE=69' "$out/layout.log"
test "$(grep -c '^PAYLOAD=PASS FILES=725 SOURCE=710 NATIVE=15 DIRS=41$' "$out/layout.log")" -eq 2
test "$(wc -l <"$out/steps.log")" -eq 13
(cd "$input" && sha256sum --strict -c inputs.sha256)
PYTHONPATH=. /usr/bin/python3 -P -B - "$first" "$digest" "$out/release" <<'PY' | tee "$out/export.log"
import sys
from pathlib import Path
from docs.helpers.release_subscription_prefix import export_archive

export_archive(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
PY
cmp "$first" "$out/release/$name"
cmp "$first.sha256" "$out/release/$name.sha256"
(cd "$out/release" && sha256sum --strict -c "$name.sha256")
(
    cd "$out"
    LC_ALL=C find . -type f ! -name SHA256SUMS -print0 | LC_ALL=C sort -z | xargs -0 sha256sum >SHA256SUMS
    sha256sum --strict -c SHA256SUMS
    sha256sum SHA256SUMS
)
~~~

Завершите гостя штатно. Сверьте неизменность образа-основы и состояние диска результатов. Откройте его только для чтения. Сверьте SHA256SUMS, пару и байты после переноса в новый закрытый локальный каталог. Укажите SHA-256, число байтов и имя архива, SHA-256 и точную строку файла контрольной суммы, статус передачи и обезличенное обозначение каталога release-copy. На GitHub публикуйте только отчёт.

**Критерии.** Укажите отдельный результат PASS, FAIL, BLOCKED или NOT_RUN для каждой фазы. Для выгрузки после отказа используйте SKIPPED. Отказ любой обязательной проверки означает FAIL. Если обязательный вход или инструмент отсутствует, итог BLOCKED при отсутствии подтверждённого дефекта. При несовпадении состава не используйте архив для последующих фаз. В случае раннего завершения сохраните доступные результаты с хешами, перечислите незапущенные фазы и причину. Различайте ошибки подготовки и продукта.

| Критерий | Что подтвердить |
|---|---|
| PIN | ТЗ, исходники, бандл, родители, оба предыдущих отчёта, 53 источника, 11 входов и окружение |
| REPACK | Две отдельные сборки, идентичные архивы и sidecar, проверка runtime внутри каждого |
| PAYLOAD | 710 исходных файлов, 15 файлов zapret2, 41 каталог, 766 членов, 10 ресурсов панели и 10 юнитов |
| DELTA | R2 → R6 8 замен, R2 → кандидат 72, R6 → кандидат 70. Только README.md из последних двух списков находится вне 636 устанавливаемых файлов |
| SWITCH | Временное дерево 636/636, 10/10 в каждой фазе, 71 замена относительно R2, возврат к исходным байтам и режимам |
| SUBSCRIPTIONS | В обоих режимах по 50 случаев, совпадение всех ключей и свойств. В шести вариантах порядок карточек main и backup, скрытая запись исключена. В «Отвечают» обе группы при отсутствии свежего ответа второго источника. В «Все» 125 или 15 и одна строка. Выбор второй подписки и сохранение при обновлении |
| ACCESS | 55 проверок доступности и три проверки панели. Мобильные узлы отделены, ручной выбор и маршруты без согласия исключены, устаревшие ответы не считаются живыми |
| QT | 63 случая, синхронизация темы, предупреждения и смена состояния, 3 фильтра и кнопка с подсказками. Укажите источник импортов и SHA установленного panel.py |
| PANEL | 18 проверок из временной установки по ключам JUnit. Целостность снимка и чтение событий, pin и бюджета |
| EXPORT | Проверенная пара и её sidecar переданы из VM. Зафиксированы оба SHA, размеры и совпадение байтов |
| SHUTDOWN | Гость выключен, исходный образ не изменён, проверка диска результатов и хешей на хосте успешна |

**Один отчёт.** Опубликуйте `docs/reports/p1-a31-subscription-archive-2027-01-02-56da3791.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, docs_head, candidate_sha, parent, merge, orig, subscription, source_r2, target, base, bundle_ref, bundle_sha256, previous_report и previous_task со всеми SHA-256, sub_report, sub_task, ancestry и значения для каждого входа. Приложите три полных списка замен с контрольными суммами, число и SHA-256 источников, состав поставки и SHA-256 payload.sha256, окружение, версии, UTC, коды возврата, длительность, результат каждой фазы и критерий. Для двух сборок укажите отдельные хеши, размеры и результат cmp. Для обоих режимов Qt укажите все шесть записей visibility, результаты сравнения XML, фактическое число случаев по модулям, пропуски и отказы. Укажите SHA-256 образа до и после, режимы носителей, состояние сети, результат проверки диска, содержимое SHA256SUMS и его SHA-256. Укажите точные имена и хеши файлов результата, включая пару, и первый отказ без публикации сырых журналов. В JSON используйте поля status, outcomes, phases, criteria, inputs, artifact_hashes, changed_files, subscription_files, delta_r2, delta_r6, delta_r2_r6, visibility и export. Для ancestry укажите content и sha256. Для inputs запишите files, sources_sha256, sources_lines, inputs_sha256, inputs_lines и payload_sha256.

Предыдущая приёмка исходников использует Actions 53238490080 с чистым Ruff 0.17.5. Дополнительный запуск 53255695682 отменён. Для этого задания CI=NOT_RUN. Зафиксируйте DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN, LIVE_SYSTEMD=NOT_RUN, LIVE_FREEPOOL=NOT_RUN, LIVE_SINGBOX=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false. Укажите gateway_touched=false, prep_network_used=false, test_network=none, host_repack=false. Временный возврат файлов в VM не заменяет проверку копии рабочего шлюза. Для установки требуется отдельное решение владельца, приёмка конкретного архива, строгая проверка и свежая сверенная копия.
