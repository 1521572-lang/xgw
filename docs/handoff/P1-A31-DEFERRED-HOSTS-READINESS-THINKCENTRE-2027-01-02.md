# P1 · Условия обновления R2 и возврат из копии для архива A31 с исправлением Xray

**Flash · задание `p1-a31-deferred-hosts-readiness-2027-01-02-4a1c111b` · 2 января 2027 года.** [Отчёт Flash](https://github.com/1521572-lang/xgw/blob/015a574f11745c75aabe522cdc7ab03ba1592165/docs/reports/p1-a31-deferred-hosts-archive-2027-01-02-d5bf2906.md) подтвердил две одинаковые сборки A31 с проверкой окна перезапуска Xray. Используйте эту пару из закрытого каталога. Проверьте строгий режим `--a31-deferred-hosts`, обе границы копирования и восстановление R2 из копии. Для контроля подмены используйте прежний A31. В новом коммите только два помощника и два файла тестов. Приёмка относится к условиям обновления в VM. Для работы со шлюзом нужно отдельное решение владельца.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в одноразовую VM и обратно, управление VM. На хосте исключите сборку, распаковку, запуск проверок и доступ к рабочему шлюзу, устройствам, конфигурации, БД и журналам. Используйте готовую Ubuntu 24.04 amd64 Qt, обычную учётную запись, `-nic none` с подготовки, отдельные HOME, TMPDIR, XDG_RUNTIME_DIR, XGW_ROOT. Разрешены только синтетические данные, временный SQLite, loopback и Xvfb внутри гостя. Используйте только локальные заглушки служб. Проверка проходит без sudo, установки пакетов, сетевых испытаний и CI. Работа с рабочим шлюзом, выпуск и слияние требуют отдельного задания. Для временной установки кода используйте только `Installer._code()` через существующий помощник. Утрату изоляции или целостности считайте основанием для остановки. Если нет локального входа или инструмента, отметьте зависимую фазу BLOCKED. Завершите независимые проверки, сохраните первый отказ и опубликуйте один отчёт.

| Привязка | Значение |
|---|---|
| Кандидат | `4a1c111b4fbc7a6a2ada9098f7f3186fa668d6f4` |
| Родитель · исходники принятого архива | `d5bf2906cf01cdb519f75007cd86995753f76988` |
| Исходники прежнего A31 | `56da379129dd8dde4d06e4d45dde92e804486a1e` |
| Объединение · родители A31 и подписки R6 | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` / `6cd6d8fac0125ae696a16a660d57695b785c3c57` / `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| Общая база · main · исходники R2 | `30bff0adb238e87b833bdc267fc7cb5741235d5e` / `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` / `cf36f302f41e354e34f79e7bc19fec073bdd0abf` |
| Ветка | `refs/heads/codex/a31-deferred-hosts-readiness-20270102` |
| SHA-256 бандла | `2a04304362103e6d984bafa72899aec303347aaacea5f2040fb6b8c4f713d1b9` |
| Предыдущее ТЗ · SHA-256 | `511d548548d20946520fbe9082af45314553dc78` / `f22499c0933419b9224ce69e9d6e9a94c4165d39064995065f4e8ae4576abe6c` |
| Отчёт · SHA-256 MD / JSON | `015a574f11745c75aabe522cdc7ab03ba1592165` / `3955fcdc1a091ea5c799794470f4cb4726beb85562467e7a5910a2306eba785b` / `7f07f4bab04425edcd1c94a2ad763db8412029d14fa5ca54d2fc71a5b3642bd1` |
| SHA-256 источников · 44 строки | `6d130cf2c5a047cc61eebdd20ee58d4e15e2a11f3ec459c248796f4ecfdbb57d` |
| SHA-256 состава поставки · 710 исходных файлов | `143026fc0bc4c39664a9cb89a20aa21105d412f4cc972e4cf98bb3a3e64f37cd` |
| SHA-256 входов · 16 строк | `1a8c5b5690d43acd8dcd35a039f423f02ea2eeb57932e7f14d6ac07d58d072cf` |
| SHA-256 ancestry.txt | `c226b4e69ad9f18097f938e19ada541f94400b6d103a331d76f4ded8fe8d1aa0` |
| SHA-256 окружения Qt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| SHA-256 applier.py | `ae8c11948f48e669772b24c9411318cacfaea36d401b90a8a39013466076c1e0` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R6 · 2 233 108 байт | `4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48` |
| Файл контрольной суммы R6 | `5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849` |
| Прежний A31 · 2 239 325 байт | `1bfa110caa37e43de59d5435f08b2364d9220e7a3add080f8d6c117ef1806710` |
| Файл контрольной суммы прежнего A31 | `55a80f62533935ad6785ddfce13752e818ed114c6aff6609d797ac21048756cb` |
| A31 с исправлением · 2 239 371 байт | `a6ed93e967d4752b01f768889993bbde02a99c97217375254f297e0f161e33fa` |
| Файл контрольной суммы A31 с исправлением · 104 байта | `8d86d15cb885d01216440b3a1bca21c40025e0c93a2b45f17ff7809bf218d985` |

## A. Привязка в Git

Задайте TASK_SHA и TASK_SHA256 из NEXT_STEP и запишите UTC начала. Используйте полную копию Git и одну сессию Bash. Сверьте три отчёта, задания и бандлы. Число путей считайте через `wc -l`. Сохраните бандлы и журнал Git вне каталога input.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${TASK_SHA:?} =~ ^[a-f0-9]{40}$ && ${TASK_SHA256:?} =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=4a1c111b4fbc7a6a2ada9098f7f3186fa668d6f4
parent=d5bf2906cf01cdb519f75007cd86995753f76988
merge=07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26
orig=6cd6d8fac0125ae696a16a660d57695b785c3c57
subscription=58b3281389036fa42a25a8b5f7aa589df1578e8a
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
base=8bc9b21a6b4089cb8712f4e84e3675d34babbe4c
ref=refs/heads/codex/a31-deferred-hosts-readiness-20270102
subref=refs/heads/codex/subscription-visibility-no-links-20261231
previous=015a574f11745c75aabe522cdc7ab03ba1592165
prior_task=511d548548d20946520fbe9082af45314553dc78
old_a31=56da379129dd8dde4d06e4d45dde92e804486a1e
old_a31_report=f8b3d82460901ef227f5446526d7b7184d4a6b25
old_a31_task=2da73ab6379dafe2ec94a2f0fe53ee47595e84ef
sub_report=86f77594067267fe4b05e19a71a322f342dd5904
sub_task=ee01469d65526eb323c9ddf1cf658098be683af1
card=docs/handoff/P1-A31-DEFERRED-HOSTS-READINESS-THINKCENTRE-2027-01-02.md
bundle=docs/handoff/artifacts/xgw-p1-a31-deferred-hosts-readiness.bundle
pin=$(mktemp -d /var/tmp/xgw-a31-readiness.XXXXXXXX)
input="$pin/input"
mkdir -m 700 "$input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$merge" "$orig" \
    "$subscription" "$source_r2" "$target" "$base" "$old_a31" "$old_a31_report" "$old_a31_task" \
    "$sub_report" "$sub_task" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-a31-deferred-hosts-readiness-2027-01-02-4a1c111b' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
git show "$task:$bundle" | sha256sum | grep -Fx '2a04304362103e6d984bafa72899aec303347aaacea5f2040fb6b8c4f713d1b9  -'
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
test "$(git rev-parse "$task^")" = "$previous"
test "$(git rev-parse "$previous^")" = "f9365ad1b6fd2007ad52f55a479fb20857796831"
test "$(git rev-parse "$previous^^")" = "$prior_task"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$parent^")" = "461de23fae1d13eeed2f3d6b6ce8a81a2aa6a852"
test "$(git rev-parse "$parent^^")" = "$old_a31"
test "$(git rev-parse "$parent^^^")" = "657fc1d52e8decbe7e95b926881d4511ddb39444"
test "$(git rev-parse "$parent^^^^")" = "$merge"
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
for row in "parent $parent 1" "merge $merge 5" "orig $orig 146" "base $base 157" \
    "target $target 158" "subscription $subscription 18" "source_r2 $source_r2 98"; do
    read -r label tip count <<<"$row"
    actual=$(git rev-list --left-right --count "$tip...$code")
    test "$actual" = "$(printf '0\t%s' "$count")"
    printf '%s %s %s\n' "$label" "$tip" "$actual"
done | tee "$pin/ancestry.txt"
printf '%s  %s\n' c226b4e69ad9f18097f938e19ada541f94400b6d103a331d76f4ded8fe8d1aa0 "$pin/ancestry.txt" | sha256sum --strict -c -
test "$(git rev-list --left-right --count "$source_r2...$subscription")" = "$(printf '0\t80')"
git show "$code:docs/helpers/release_handoff_bundle.py" >"$pin/export.py"
printf '%s  %s\n' 644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613 "$pin/export.py" | sha256sum --strict -c -
/usr/bin/python3 -I -B "$pin/export.py" --task "$task" --card "$card" --card-sha256 "$TASK_SHA256" \
    --bundle "$bundle" --bundle-sha256 2a04304362103e6d984bafa72899aec303347aaacea5f2040fb6b8c4f713d1b9 \
    --candidate "$code" --ref "$ref" --output "$pin/code.bundle" | tee "$pin/handoff.log"
git show "$prior_task:docs/handoff/artifacts/xgw-p1-a31-deferred-hosts-window.bundle" >"$pin/parent.bundle"
git bundle verify "$pin/parent.bundle"
test "$(git bundle list-heads "$pin/parent.bundle")" = "$parent refs/heads/codex/a31-deferred-hosts-window-20270102"
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
git show "$old_a31_task:docs/handoff/artifacts/xgw-p1-a31-subscription-card-check.bundle" >"$pin/old-a31.bundle"
git bundle verify "$pin/old-a31.bundle"
test "$(git bundle list-heads "$pin/old-a31.bundle")" = "$old_a31 refs/heads/codex/a31-subscription-card-check-20270102"
git show "$sub_task:docs/handoff/artifacts/xgw-p1-subscription-visibility-no-links.bundle" >"$pin/subscription.bundle"
git bundle verify "$pin/subscription.bundle"
test "$(git bundle list-heads "$pin/subscription.bundle")" = "$subscription $subref"
git diff --name-only "$parent" "$code" >"$input/files"
git diff --name-only "$subscription" "$code" >"$input/subscription-files"
test "$(wc -l <"$input/files")" -eq 4
test "$(wc -l <"$input/subscription-files")" -eq 192
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only "$source_r2" "$subscription" -- "${ship[@]}" >"$input/delta-r2-r6"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$input/delta-r2"
git diff --name-only "$subscription" "$code" -- "${ship[@]}" >"$input/delta-r6"
git diff --name-only "$old_a31" "$code" -- "${ship[@]}" >"$input/delta-a31"
test "$(wc -l <"$input/delta-r2-r6")" -eq 8
test "$(wc -l <"$input/delta-r2")" -eq 72
test "$(wc -l <"$input/delta-r6")" -eq 70
test "$(cat "$input/delta-a31")" = src/xgw/apply/applier.py
git -c tar.umask=0002 archive --format=tar -o "$input/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$input/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$input/subscription.tar" "$subscription"
cat >"$input/sources.sha256" <<'SOURCES'
886675a234835a7020f66916ff23f122a83a0c65e2e5c10a51f024ded88549fe  candidate/docs/helpers/acceptance_test_gate.py
baa2f230938ca99cc4a35131ea7b767def0a5adb2b64775430cb97f2226a69c1  candidate/docs/helpers/gui_dashboard_prefix.py
513b9879159c87a17cabf4db9de262b8abe57136979797863324b89923f05d2f  candidate/docs/helpers/install_code_readiness.py
c0f7b455a647ddaf3cbc3c7fe9d8f2552ef92764ee94a898d35dbbe41fd9bef2  candidate/docs/helpers/install_code_runtime.py
4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  candidate/docs/helpers/noble_qt_environment.sh
acb0a335aec611af75726737d9aed5631ff7d3da242f5911d7fe7d8c633fab28  candidate/docs/helpers/proton_code_rehearsal.py
4d9c61cddc2ec144dd66301a19348a69d7f98a87e71aaa749e38893687b2a867  candidate/docs/helpers/release_archive_delta.py
6ba17b71b15cecc3025c73230b264a0227c3497579a716372a0115bf486bfaeb  candidate/docs/helpers/release_archive_gui.py
549353d90c96127483dcf5a41d0f0df43ba04479bf0d051128d724cc8ce4d1c6  candidate/docs/helpers/release_archive_rollback.py
f3d41d8d0f4265f46cd0685a8385f6fce237d1f77da5539758f3bce44d7b918f  candidate/docs/helpers/release_archive_window_readiness.py
71c96a29fa550a5e8c52d0b62e46b3523bec45ff5d50b83d96a09ec868ba3c3a  candidate/docs/helpers/release_backup_window.py
644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613  candidate/docs/helpers/release_handoff_bundle.py
ad7c10341580d2230a63f089d5bed9f879dd3dace3d553d895d3195dde318ba4  candidate/docs/helpers/release_health_watch.py
c65256802db856bfeecdeade9d57efd761ed0eb37d5d0ea4acbca1b4a9507791  candidate/docs/helpers/release_native_audit.py
dd8fc3474f0cc9e40ef01895b783df1c3bcf6b516596eae024fe914986bff5af  candidate/docs/helpers/rotation_journal.py
ae8c11948f48e669772b24c9411318cacfaea36d401b90a8a39013466076c1e0  candidate/src/xgw/apply/applier.py
47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  candidate/tests/conftest.py
698273f3411ae5b80677fed3dd3faf86a3d29a9faaa84e01a1ba46ee3e514eb5  candidate/tests/fake_tailscale.py
a0ca603bb3b82164af29ebcc76dce533088209b5d776f1166a3de86622489104  candidate/tests/fakenet.py
2ac6f06086ef234daf549e2e85acc3369d38027bb8d7097d3507b020f9be912d  candidate/tests/fakesys.py
1d2373c5ca1fd32c91576c840c697d7cd54ca646284a7a356c469534be42ec22  candidate/tests/fakexray.py
57d5fd064c99696ea11281a973c26b5ef11adb9b3b1bcb8d3a2dcf53576b84b1  candidate/tests/links.py
1c2ef1e17e1ad5ae8802dcbc3b4f9292d538ffa039d44128bff19d95eaeb4355  candidate/tests/test_daemon.py
3e49221fab2cbb95b6400a61d481e028937e2b23a7f83c14b66ad3c1aa3a9cf9  candidate/tests/test_release_archive_window_readiness.py
8134ca7da627bec50685c945f122ad84fe1dca56b754684bbbbbb834ea9a3321  candidate/tests/test_release_backup_window.py
2a2a8939617042c994f048389d23cb5f9451003bf361b08cb8b1e930842ef8a9  candidate/tests/test_release_health_watch.py
1ec7ec58a2e46e30dd3d3e681c8ae3aaed65865cf961fdaeb6f7044e84b7f600  candidate/tests/test_release_measured_health.py
ed17e06b587ffc87c8333c9478f7c6570941c1869c5f7eae88db20968bef8868  candidate/tests/test_release_stable_health.py
ed48951c23f8a49b3576b78743742408b02c4dd00c9efa7c2bf81eb45097c64d  candidate/tests/test_release_systemd_recheck.py
bfab41cbb72fe4cb53bab9cf5d88dd004ed30676bbcb473761998a0581c587b8  candidate/tests/test_release_window_archives.py
3e206c0882320273004aa8dbef82d574d644d3475fc299ff195f8c0f26f6a256  candidate/tests/test_rotation.py
7a23fb194d74ac45fbeacde57f968b1582b7859e34a68a0fc1143062fa6f103e  candidate/tests/test_rotation_journal.py
3955fcdc1a091ea5c799794470f4cb4726beb85562467e7a5910a2306eba785b  evidence/p1-a31-deferred-hosts-archive-2027-01-02-d5bf2906.md
7f07f4bab04425edcd1c94a2ad763db8412029d14fa5ca54d2fc71a5b3642bd1  evidence/p1-a31-deferred-hosts-archive-2027-01-02-d5bf2906.json
f22499c0933419b9224ce69e9d6e9a94c4165d39064995065f4e8ae4576abe6c  evidence/P1-A31-DEFERRED-HOSTS-ARCHIVE-THINKCENTRE-2027-01-02.md
c31aec5191a576496aa521451bfbd55dce6931a68d4c1b25e84e981eb302b7ad  evidence/xgw-p1-a31-deferred-hosts-window.bundle
4362955f315170f377383168cb3386a262358a6495085834fc9c7b9669c2c9eb  evidence/p1-a31-subscription-archive-2027-01-02-56da3791.md
bea3865e6a7765aa2693cbb0bcda7489619e1cbb9fd06d9df9b12135258119e9  evidence/p1-a31-subscription-archive-2027-01-02-56da3791.json
96d8dccf1ea6bea9454048b74acbbbaf3c6e5a7c2935b9a6d2112d5b9d8b224a  evidence/P1-A31-SUBSCRIPTION-ARCHIVE-THINKCENTRE-2027-01-02.md
43d6633190082328654bf4b118eca6dc64d4aaf6906aa44f2218e69279a7bca5  evidence/xgw-p1-a31-subscription-card-check.bundle
b8ad87b0260cbe8f9dd0e89f145fe0174e9962529f92a82de5231d5cb2eb70f4  evidence/p1-subscription-visibility-no-links-2026-12-31-58b32813.md
b16a83672877a620b2f654c4aec5d2ea676890afeba7ecafb71859351c949997  evidence/p1-subscription-visibility-no-links-2026-12-31-58b32813.json
c3b6b60c591efb760a589be1187bf6591c55deb2a6ed024dea2c7bbaea2c0aa3  evidence/P1-SUBSCRIPTION-VISIBILITY-NO-LINKS-THINKCENTRE-2026-12-31.md
60349f4ec4c7615822da0687f658a245d2e9e65aca9570699f2094244f6bd1b7  evidence/xgw-p1-subscription-visibility-no-links.bundle
SOURCES
printf '%s  %s\n' 6d130cf2c5a047cc61eebdd20ee58d4e15e2a11f3ec459c248796f4ecfdbb57d "$input/sources.sha256" | sha256sum --strict -c -
while read -r digest path; do
    case "$path" in
        candidate/*) item="$code:${path#candidate/}" ;;
        evidence/p1-a31-deferred-hosts-archive-2027-01-02-d5bf2906.md) item="$previous:docs/reports/p1-a31-deferred-hosts-archive-2027-01-02-d5bf2906.md" ;;
        evidence/p1-a31-deferred-hosts-archive-2027-01-02-d5bf2906.json) item="$previous:docs/reports/p1-a31-deferred-hosts-archive-2027-01-02-d5bf2906.json" ;;
        evidence/P1-A31-DEFERRED-HOSTS-ARCHIVE-THINKCENTRE-2027-01-02.md) item="$prior_task:docs/handoff/P1-A31-DEFERRED-HOSTS-ARCHIVE-THINKCENTRE-2027-01-02.md" ;;
        evidence/xgw-p1-a31-deferred-hosts-window.bundle) item="$prior_task:docs/handoff/artifacts/xgw-p1-a31-deferred-hosts-window.bundle" ;;
        evidence/p1-a31-subscription-archive-2027-01-02-56da3791.md) item="$old_a31_report:docs/reports/p1-a31-subscription-archive-2027-01-02-56da3791.md" ;;
        evidence/p1-a31-subscription-archive-2027-01-02-56da3791.json) item="$old_a31_report:docs/reports/p1-a31-subscription-archive-2027-01-02-56da3791.json" ;;
        evidence/P1-A31-SUBSCRIPTION-ARCHIVE-THINKCENTRE-2027-01-02.md) item="$old_a31_task:docs/handoff/P1-A31-SUBSCRIPTION-ARCHIVE-THINKCENTRE-2027-01-02.md" ;;
        evidence/xgw-p1-a31-subscription-card-check.bundle) item="$old_a31_task:docs/handoff/artifacts/xgw-p1-a31-subscription-card-check.bundle" ;;
        evidence/p1-subscription-visibility-no-links-2026-12-31-58b32813.md) item="$sub_report:docs/reports/p1-subscription-visibility-no-links-2026-12-31-58b32813.md" ;;
        evidence/p1-subscription-visibility-no-links-2026-12-31-58b32813.json) item="$sub_report:docs/reports/p1-subscription-visibility-no-links-2026-12-31-58b32813.json" ;;
        evidence/P1-SUBSCRIPTION-VISIBILITY-NO-LINKS-THINKCENTRE-2026-12-31.md) item="$sub_task:docs/handoff/P1-SUBSCRIPTION-VISIBILITY-NO-LINKS-THINKCENTRE-2026-12-31.md" ;;
        evidence/xgw-p1-subscription-visibility-no-links.bundle) item="$sub_task:docs/handoff/artifacts/xgw-p1-subscription-visibility-no-links.bundle" ;;
        *) exit 2 ;;
    esac
    git show "$item" | sha256sum | grep -Fx "$digest  -" > /dev/null
done <"$input/sources.sha256"
test "$(wc -l <"$input/sources.sha256")" -eq 44
printf '%s\n' SOURCES=PASS
~~~

## B. Входы и перенос

Для R2 используйте архив по отчёту об установке. Для R6 и двух версий A31 возьмите локальные пары из закрытых каталогов по отчётам [R6](https://github.com/1521572-lang/xgw/blob/530c3f12c3231c290a79ac1d65f3bfdbffa5330a/docs/reports/p1-subscription-r6-transfer-2026-12-31-12befc2e.md), [прежний A31](https://github.com/1521572-lang/xgw/blob/f8b3d82460901ef227f5446526d7b7184d4a6b25/docs/reports/p1-a31-subscription-archive-2027-01-02-56da3791.md) и [A31 с исправлением](https://github.com/1521572-lang/xgw/blob/015a574f11745c75aabe522cdc7ab03ba1592165/docs/reports/p1-a31-deferred-hosts-archive-2027-01-02-d5bf2906.md). Задайте XGW_A31_ARCHIVE и XGW_A31_SIDECAR для прежней пары, XGW_DEFERRED_ARCHIVE и XGW_DEFERRED_SIDECAR для новой. Сохраните исходные имена новой пары. Если архив отсутствует, сохраните результаты Git и выполните C по доступному candidate.tar. При несовпадении хеша остановитесь.

~~~bash
copy_input() {
    local origin=$1 name=$2 digest=$3
    [[ -f "$origin" && ! -L "$origin" ]]
    printf '%s  %s\n' "$digest" "$origin" | sha256sum --strict -c -
    cp -- "$origin" "$input/$name"
}
copy_input "${XGW_R2_ARCHIVE:?}" r2.tar.gz 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
copy_input "${XGW_R6_ARCHIVE:?}" r6.tar.gz 4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48
copy_input "${XGW_R6_SIDECAR:?}" r6.sha256 5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849
copy_input "${XGW_A31_ARCHIVE:?}" a31.tar.gz 1bfa110caa37e43de59d5435f08b2364d9220e7a3add080f8d6c117ef1806710
copy_input "${XGW_A31_SIDECAR:?}" a31.sha256 55a80f62533935ad6785ddfce13752e818ed114c6aff6609d797ac21048756cb
copy_input "${XGW_DEFERRED_ARCHIVE:?}" xgw-0.2.0-linux-x86_64-zapret2.tar.gz a6ed93e967d4752b01f768889993bbde02a99c97217375254f297e0f161e33fa
copy_input "${XGW_DEFERRED_SIDECAR:?}" xgw-0.2.0-linux-x86_64-zapret2.tar.gz.sha256 8d86d15cb885d01216440b3a1bca21c40025e0c93a2b45f17ff7809bf218d985
cat >"$input/inputs.sha256" <<'INPUTS'
36eac015a3719b564244acf9a640d4dfdc788317fccbd5611544bc21c0d7e354  candidate.tar
f9178e1d76d0155338e0a411f4b9cb4f9819e556eb995043104d2e6f559ee33f  parent.tar
fcc937e64cea61567e32189eb8c8418dba65d0af7cf7537b19f806c99d2ba8cd  subscription.tar
166560337a89735bd8b474bfa254657150a6f53ba4ee94f6348cf6e902ba2a5f  files
f8f7f652e10fa8a2573d94d64df24bc3761a95f48c1f5cbb2c9ddf5a2a2f4a55  subscription-files
3105fcdb596e9a5c649f649ac7632a54b31419aa2234eee3a85eeb39d3b39552  delta-r2
c6238d2a3c2b2c2843e5d2b361d74105515c2d09e672ce5d213bd71305c0c03f  delta-r6
f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22  delta-r2-r6
f1d767fc2831e7a44897fa143ab305884b9654026d7787a700bfa4d1079889b3  delta-a31
2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e  r2.tar.gz
4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48  r6.tar.gz
5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849  r6.sha256
1bfa110caa37e43de59d5435f08b2364d9220e7a3add080f8d6c117ef1806710  a31.tar.gz
55a80f62533935ad6785ddfce13752e818ed114c6aff6609d797ac21048756cb  a31.sha256
a6ed93e967d4752b01f768889993bbde02a99c97217375254f297e0f161e33fa  xgw-0.2.0-linux-x86_64-zapret2.tar.gz
8d86d15cb885d01216440b3a1bca21c40025e0c93a2b45f17ff7809bf218d985  xgw-0.2.0-linux-x86_64-zapret2.tar.gz.sha256
INPUTS
printf '%s  %s\n' 1a8c5b5690d43acd8dcd35a039f423f02ea2eeb57932e7f14d6ac07d58d072cf "$input/inputs.sha256" | sha256sum --strict -c -
(cd "$input" && sha256sum --strict -c inputs.sha256)
(cd "$input" && sha256sum --strict -c xgw-0.2.0-linux-x86_64-zapret2.tar.gz.sha256)
test "$(find "$input" -maxdepth 1 -type f | wc -l)" -eq 18
~~~

Передайте только 18 файлов input в гостя на носителе только для чтения. Для входного образа выделите 220 МБ с учётом метаданных файловой системы. Задайте XGW_INPUT_DIR и XGW_RESULT_DIR абсолютными путями внутри VM. Для результатов используйте отдельный носитель. Храните исходные отчёты, карту SHA, XML и логи локально. Лимит VM 4 часа. Не включайте в отчёт имена устройств, подписки, адреса, рабочие журналы или содержимое конфигурации.

## C. Проверка помощников в VM

Используйте одну сессию Bash внутри гостя. Для pytest и помощников, которые запускают pytest через sys.executable, используйте только `$test_py`. Здесь 719 прежних случаев и 42 новых для архива с исправлением. При отказе CONTRACTS сохраните XML и первую ошибку. При целых входах выполните независимую проверку пары D. При отсутствии архивов сверяйте доступные входы по отдельности. Полный прогон требует всех 16 входов.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo && "$(uname -m)" = x86_64 ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw && ! -e /etc/xgw && ! -e /var/lib/xgw ]]
pin=$(mktemp -d /var/tmp/xgw-a31-readiness.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-a31-deferred-hosts-readiness-2027-01-02-4a1c111b"
mkdir -m 700 "$out" "$pin"/{candidate,contract-home,contract-tmp,fixture-root,xdg}
ln -s "$XGW_INPUT_DIR" "$pin/input"
chmod 700 "$pin/xdg"
printf '%s  %s\n' 1a8c5b5690d43acd8dcd35a039f423f02ea2eeb57932e7f14d6ac07d58d072cf "$pin/input/inputs.sha256" | sha256sum --strict -c -
if [[ -f "$pin/input/xgw-0.2.0-linux-x86_64-zapret2.tar.gz" && -f "$pin/input/a31.tar.gz" && -f "$pin/input/a31.sha256" && -f "$pin/input/r2.tar.gz" && -f "$pin/input/r6.tar.gz" && -f "$pin/input/r6.sha256" && -f "$pin/input/xgw-0.2.0-linux-x86_64-zapret2.tar.gz.sha256" ]]; then
    (cd "$pin/input" && sha256sum --strict -c inputs.sha256)
else
    printf '%s\n' INPUTS=BLOCKED
fi
printf '%s  %s\n' 36eac015a3719b564244acf9a640d4dfdc788317fccbd5611544bc21c0d7e354 "$pin/input/candidate.tar" | sha256sum --strict -c -
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
printf '%s  %s\n' 6d130cf2c5a047cc61eebdd20ee58d4e15e2a11f3ec459c248796f4ecfdbb57d "$pin/input/sources.sha256" | sha256sum --strict -c -
(cd "$pin" && awk '$2 ~ /^candidate\// {print}' input/sources.sha256 | sha256sum --strict -c -)
cd "$pin/candidate"
export XDG_RUNTIME_DIR="$pin/xdg"
test_py="$HOME/dns-env/bin/python"
[[ "$test_py" = /* && -x "$test_py" ]]
bash docs/helpers/noble_qt_environment.sh "$test_py" >"$pin/environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$pin/environment.txt" | sha256sum --strict -c -
printf '%s\n' ENVIRONMENT=PASS
contract_rc=0
env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 XGW_ROOT="$pin/fixture-root" \
    XDG_RUNTIME_DIR="$pin/xdg" TMPDIR="$pin/contract-tmp" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 10s 5m "$test_py" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --junitxml="$pin/contracts.xml" tests/test_release_health_watch.py \
    tests/test_release_stable_health.py tests/test_release_measured_health.py \
    tests/test_release_systemd_recheck.py tests/test_release_archive_window_readiness.py \
    tests/test_rotation_journal.py tests/test_release_window_archives.py tests/test_release_backup_window.py \
    tests/test_rotation.py tests/test_daemon.py::test_no_plan_context_planner_delay_by_state \
    2>&1 | tee "$pin/contracts.log" || contract_rc=$?
printf 'CONTRACTS RC=%s\n' "$contract_rc" | tee "$pin/steps.log"
if [[ $contract_rc == 0 ]]; then

    PYTHONPATH=. "$test_py" -B -P - "$pin" <<'PY' | tee "$pin/contract-check.log"
import json, sys
from collections import Counter
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
pin = Path(sys.argv[1])
cases = read(pin / "contracts.xml", Path.cwd())
assert len(cases) == 761 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 214, "test_release_stable_health": 122,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 43,
    "test_release_window_archives": 157, "test_release_backup_window": 91,
    "test_rotation": 21, "test_daemon": 4,
}
new = Counter(name.split("::")[0].split(".")[-1] for name in cases if "::test_a31_deferred_hosts_" in name)
assert new == {"test_release_window_archives": 30, "test_release_backup_window": 12}
print("CONTRACTS=PASS CASES=761 DEFERRED_HOSTS=42", json.dumps(groups, sort_keys=True))
PY
fi
~~~

## D. Сопоставление архивов

Проверьте 766 членов, 710 исходников, 15 файлов zapret2, 41 каталог, порядок и метаданные. Сравните списки замен R2 → R6, R2 → новый A31, R6 → новый A31 и прежний A31 → новый A31. Сверьте 710 файлов с деревом кандидата. Изменения README.md вне установки. Проверьте запреты подмены архивов и файла контрольной суммы. Прежний A31 имеет тот же список 71 изменившегося пути. Новая проверка должна отклонить его по хешу applier.py. Все записи идут в личный каталог VM.

~~~bash
(cd "$pin/input" && sha256sum --strict -c inputs.sha256)
mkdir -m 700 "$pin/subscription" "$pin/trees" "$pin/simulation-tmp" "$pin/simulation-home"
tar -xf "$pin/input/subscription.tar" -C "$pin/subscription"
export HOME="$pin/simulation-home" TMPDIR="$pin/simulation-tmp" XGW_ROOT="$pin/fixture-root" PYTHONPATH=.:src
"$test_py" -I -B - >"$pin/payload.sha256" <<'PY'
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
printf '%s  %s\n' 143026fc0bc4c39664a9cb89a20aa21105d412f4cc972e4cf98bb3a3e64f37cd "$pin/payload.sha256" | sha256sum --strict -c -
sha256sum --strict -c "$pin/payload.sha256" >"$pin/source-check.log"
"$test_py" -B -P - "$pin" <<'PY' | tee "$pin/pair.log"
import sys
from pathlib import Path
from xgw import zapret2_bundle
from docs.helpers import release_archive_delta as delta
from docs.helpers import release_archive_window_readiness as check
from docs.helpers.release_native_audit import MOBILE_REHEARSAL

pin = Path(sys.argv[1])
source = (pin / "input").resolve(strict=True)
r2, r6, a31 = source / "r2.tar.gz", source / "r6.tar.gz", source / check.A31_ARCHIVE_NAME
assert MOBILE_REHEARSAL == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e"
assert check.SUBSCRIPTION_PICKER_R6_SHA256 == "4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48"
assert check.A31_DEFERRED_HOSTS_SHA256 == "a6ed93e967d4752b01f768889993bbde02a99c97217375254f297e0f161e33fa"
assert check.A31_DEFERRED_HOSTS_SIDECAR_SHA256 == "8d86d15cb885d01216440b3a1bca21c40025e0c93a2b45f17ff7809bf218d985"
assert a31.stat().st_size == 2239371 and a31.with_name(a31.name + ".sha256").stat().st_size == 104
assert check.check_a31_sidecar(a31, deferred_hosts=True) == check.A31_DEFERRED_HOSTS_SIDECAR_SHA256
previous = source / "a31.tar.gz"
assert check.A31_ARCHIVE_SHA256 == "1bfa110caa37e43de59d5435f08b2364d9220e7a3add080f8d6c117ef1806710"
assert check.A31_SIDECAR_SHA256 == "55a80f62533935ad6785ddfce13752e818ed114c6aff6609d797ac21048756cb"
assert check.A31_DEFERRED_HOSTS_APPLIER_SHA256 == "ae8c11948f48e669772b24c9411318cacfaea36d401b90a8a39013466076c1e0"
assert (source / "a31.sha256").read_text() == f"{check.A31_ARCHIVE_SHA256}  {a31.name}\n"
assert (source / "r6.sha256").read_text() == f"{check.SUBSCRIPTION_PICKER_R6_SHA256}  {a31.name}\n"
for old, old_sha, new, new_sha, checkout, name, count in (
    (r2, MOBILE_REHEARSAL, r6, check.SUBSCRIPTION_PICKER_R6_SHA256, "subscription", "delta-r2-r6", 8),
    (r2, MOBILE_REHEARSAL, a31, check.A31_DEFERRED_HOSTS_SHA256, "candidate", "delta-r2", 72),
    (r6, check.SUBSCRIPTION_PICKER_R6_SHA256, a31, check.A31_DEFERRED_HOSTS_SHA256, "candidate", "delta-r6", 70),
    (previous, check.A31_ARCHIVE_SHA256, a31, check.A31_DEFERRED_HOSTS_SHA256, "candidate", "delta-a31", 1),
):
    changes = (source / name).read_text().splitlines()
    assert len(changes) == count
    assert delta.compare(old, old_sha, new, new_sha, pin / checkout, changes) == 766
    print(name, "PASS", count)
records = delta.snapshot(a31, check.A31_DEFERRED_HOSTS_SHA256)
source_files = {}
for row in (pin / "payload.sha256").read_text().splitlines():
    digest, path = row.split("  ", 1)
    source_files["xgw/" + path] = digest
native = "xgw/" + zapret2_bundle.RELATIVE.as_posix() + "/"
files = {path: digest for path, (_, digest) in records.items() if digest is not None}
assert len(source_files) == 710 and len(files) == 725
assert all(files[path] == digest for path, digest in source_files.items())
assert all(path.startswith(native) for path in files.keys() - source_files.keys())
assert sum(digest is None for _, digest in records.values()) == 41
for name, archive, digest in (("r2", r2, MOBILE_REHEARSAL), ("r6", r6, check.SUBSCRIPTION_PICKER_R6_SHA256),
                              ("previous", previous, check.A31_ARCHIVE_SHA256),
                              ("a31", a31, check.A31_DEFERRED_HOSTS_SHA256)):
    folder = pin / "trees" / name
    folder.mkdir()
    check.prepare_archive(archive, digest, folder)
old, reference, new = (pin / "trees" / name / "xgw" for name in ("r2", "r6", "a31"))
check.check_archive_changes(old, reference, check.R6_CHANGES, "R6")
prior = pin / "trees/previous/xgw"
check.check_archive_changes(old, prior, check.A31_CHANGES, "A31")
check.check_archive_changes(prior, new, {check.A31_APPLIER}, "A31-to-deferred")
check.check_archive_changes(old, new, check.A31_CHANGES, "A31",
                            applier_sha256=check.A31_DEFERRED_HOSTS_APPLIER_SHA256)
try:
    check.check_archive_changes(old, prior, check.A31_CHANGES, "A31",
                                applier_sha256=check.A31_DEFERRED_HOSTS_APPLIER_SHA256)
except ValueError as exc:
    assert str(exc) == "unexpected A31 applier"
else:
    raise AssertionError("previous applier accepted")
print("OLD_APPLIER=REJECTED")
assert len(check.A31_CHANGES) == 71
before, after = check.files.manifest(reference), check.files.manifest(new)
assert len(before) == 636 and before.keys() == after.keys()
assert sum(before[path] != after[path] for path in before) == 69
assert len(check.UNIT_FILES) == 10
for name in check.UNIT_FILES:
    assert (old / "packaging" / name).read_bytes() == (new / "packaging" / name).read_bytes()
for tree, expected, label in ((reference, check.A31_CHANGES, "R6_AS_A31"), (new, check.R6_CHANGES, "A31_AS_R6")):
    try:
        check.check_archive_changes(old, tree, expected, label)
    except ValueError as exc:
        assert str(exc) == f"unexpected {label} change"
    else:
        raise AssertionError(label)
    print(label + "=REJECTED")
wrong = pin / a31.name
for name in ("r6.sha256", "a31.sha256"):
    wrong.with_name(wrong.name + ".sha256").write_bytes((source / name).read_bytes())
    try:
        check.check_a31_sidecar(wrong, deferred_hosts=True)
    except ValueError:
        print("WRONG_SIDECAR=REJECTED", name)
    else:
        raise AssertionError("wrong sidecar accepted")
assert check.check_a31_sidecar(wrong) == check.A31_SIDECAR_SHA256
print("PAIR=PASS MEMBERS=766 FILES=636 R2_TO_A31=71 R6_TO_A31=69 PRIOR_TO_NEW=1 UNITS=10")
PY
~~~

## E. Строгая проверка и возврат из копии

Проверяйте только временный префикс R2. Перед вызовом проверки пути разрешите ссылку input на носитель, поскольку помощник отклоняет ссылки в пути к файлу контрольной суммы. Время, состав пула, systemd и состояние демона моделируются. Условие допуска — 31 чтение за 300 секунд, 3/0/0 и 58 запасных, подтверждение 10 юнитов, совпадающий комплект zapret2, обе точки запуска и стабильная регистрация. Проверка копии должна отклонить смену состава при том же количестве. При отказе на любой границе остановите переход. Восстановите код из копии, проверьте файлы, права и состояние синтетической БД. Снимки состояния, настройки и копия остаются в VM.

~~~bash
grep -Fx 'PAIR=PASS MEMBERS=766 FILES=636 R2_TO_A31=71 R6_TO_A31=69 PRIOR_TO_NEW=1 UNITS=10' "$pin/pair.log"
"$test_py" -B -P - "$pin" <<'PY' | tee "$pin/window.log"
import json
import os
import shutil
import sqlite3
import sys
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from docs.helpers import release_archive_window_readiness as check
from docs.helpers import release_backup_window as backup
from docs.helpers.gui_dashboard_prefix import stage
from docs.helpers.proton_code_rehearsal import CODE_PATHS, fingerprint, restore_code
from docs.helpers.release_archive_rollback import save_paths
from docs.helpers.release_native_audit import MOBILE_REHEARSAL
from xgw import zapret2_bundle
from xgw.install import DESKTOP_ENTRY
from xgw.paths import Paths

pin = Path(sys.argv[1]).resolve(strict=True)
old, new = (pin / "trees" / name / "xgw" for name in ("r2", "a31"))
assert pin.parent == Path("/var/tmp") and pin.name.startswith("xgw-a31-readiness.")
assert os.geteuid() != 0 and not (Path("/") / "opt/xgw").exists()
check.check_a31_sidecar((pin / "input").resolve(strict=True) / check.A31_ARCHIVE_NAME, deferred_hosts=True)
check.check_archive_changes(old, new, check.A31_CHANGES, "A31",
                            applier_sha256=check.A31_DEFERRED_HOSTS_APPLIER_SHA256)
with TemporaryDirectory(dir=pin) as work:
    root = Path(work) / "fixture"
    root.mkdir(mode=0o700)
    env = {**os.environ, "XGW_ROOT": str(root)}
    stage(old, root, env)
    before = check.files.readiness(old, new, root)
    assert check.subscription_baseline_matches(before, 71)
    assert before["matched_candidate"] == 565
    target = root / check.PANEL
    shutil.copyfile(new / "src/xgw/watch/panel.py", target)
    mixed = check.files.readiness(old, new, root)
    assert mixed["state"] == "MIXED" and mixed["matched_baseline"] == 635
    assert mixed["matched_candidate"] == 566
    shutil.copyfile(old / "src/xgw/watch/panel.py", target)
    assert check.files.readiness(old, new, root) == before
    mixed_gate = {"installed": mixed, "registered_units": {"expected": 10, "matched": 10},
                  "release_bundle": {"source": "VALID", "target": "MATCH"},
                  "window_check": {"state": "CHECKS_PASSED"}, "blocked_by": []}
    check.check_mobile_installation(mixed_gate, a31=True)
    assert mixed_gate["window_check"]["state"] == "BLOCKED"
    assert "SUBSCRIPTION_PICKER_BASELINE_MISMATCH" in mixed_gate["blocked_by"]
    print("MIXED=REJECTED BASELINE=636 OVERLAP=565")
    # Use only the temporary R2 tree. Simulate the daemon and the clock.
    paths = Paths(root)
    paths.systemd_dir.mkdir(parents=True, exist_ok=True)
    for name in check.UNIT_FILES:
        shutil.copyfile(old / "packaging" / name, paths.systemd_dir / name)
    shutil.copytree(old / zapret2_bundle.RELATIVE, paths.opt / zapret2_bundle.RELATIVE)
    assert paths.launcher.is_file()
    paths.desktop_file.parent.mkdir(parents=True, exist_ok=True)
    paths.desktop_file.write_text(DESKTOP_ENTRY.format(
        launcher=paths.launcher.as_posix(), icon="xgw", url="http://127.0.0.1:8080/"))
    runtime = check.runtime
    paths.etc.mkdir(parents=True, exist_ok=True)
    (paths.etc / "config.toml").write_text("[xray]\nhttp_port = 10809\n")
    (paths.etc / "panel.json").write_text("{}")
    (root / runtime.BASE_CONFIG).parent.mkdir(parents=True)
    (root / runtime.BASE_CONFIG).write_text("{}")
    paths.run.mkdir(parents=True, exist_ok=True)
    clock = SimpleNamespace(t=0)
    clock.time = lambda: 2000 + clock.t
    clock.monotonic = lambda: 500 + clock.t
    identity = check.DaemonIdentity("fixture", 123, 1000)
    check.time = backup.time = clock
    check.daemon_identity = lambda: identity
    def unit_properties(name, keys):
        assert keys == check.SYSTEMD_PROPERTIES
        fragment = check.SYSTEMD_FRAGMENTS[name]
        return {"LoadState": "loaded", "FragmentPath": str(Path("/") / check.files.SYSTEMD / fragment),
                "DropInPaths": "", "NeedDaemonReload": "no"}
    check._unit_properties = unit_properties
    def unit_state(name):
        if name in ("xgw.service", "xgw-xray.service", runtime.SERVICE["legacy"]):
            return "loaded", "active", 123
        assert name in runtime.SERVICE.values()
        return "loaded", "inactive", 0
    runtime.unit_state = unit_state
    row = {
        "since": 1500, "daemon": True, "state": "HEALTHY", "pending_restart": False,
        "capture": {"mode": "on", "lifecycle": "connected"}, "xray": {"ok": True},
        "singbox": {"generations": {"active": "legacy"}},
        "members": [{"fingerprint": f"fixture-{i}", "alive": True} for i in range(3)],
        "spares": [{} for _ in range(58)], "assembly": {"state": "idle", "builds": 10},
        "watchdog": {"phase": "complete", "tick_failed_at": None},
    }
    def advance(seconds):
        assert seconds in (0, 10) and clock.t <= 300
        clock.t += seconds
        row["updated"] = clock.time()
        row["watchdog"]["health_observed"] = clock.monotonic()
        paths.status_file.write_text(json.dumps(row))
    clock.sleep = advance
    advance(0)
    opening = {"invocation": identity.invocation, "since": row["since"],
               "members": sorted(map(list, check._member_keys(row["members"]))),
               "slot": "legacy", "port": 10809, "settings": runtime.settings(root)}
    gate = check.assess(old, new, root, inspect_systemd=True, recheck_systemd=True,
                        inspect_unit_directives=True, inspect_desktop_entrypoints=True,
                        desktop_data_dirs=(Path("/usr/local/share"),), require_measured_health=True,
                        require_stable_health=True, strict_window=True, wait_for_idle=True,
                        wait_for_members=True)
    check.check_mobile_installation(gate, a31=True)
    gate["archives"] = {"baseline_sha256": MOBILE_REHEARSAL,
                        "upgrade_sha256": check.A31_DEFERRED_HOSTS_SHA256,
                        "sidecar_sha256": check.A31_DEFERRED_HOSTS_SIDECAR_SHA256}
    assert gate["window_check"]["state"] == "CHECKS_PASSED" and not gate["blocked_by"]
    assert gate["health_window"]["completed"] == 31 and clock.t == 300
    assert gate["health_window"]["observed_s"] == gate["health_window"]["measurement_span_s"] == 300
    assert gate["snapshot"]["members"] == {"alive": 3, "dead": 0, "unmeasured": 0}
    assert gate["snapshot"]["spares"]["total"] == 58
    assert gate["installed"] == before and gate["registered_units"]["matched"] == 10
    assert gate["release_bundle"]["target"] == "MATCH" and gate["release_bundle"]["source"] == "VALID"
    assert gate["systemd"]["confirmed"] == 5
    assert gate["desktop_entrypoints"] == {"launcher": "MATCH", "desktop_file": "MATCH"}
    assert gate["session_desktop_entrypoint"] == {"state": "MATCH", "source": "system"}
    assert gate["systemd_recheck"]["state"] == "STABLE"
    assert "fixture-" not in json.dumps(gate)
    print("SYNTHETIC_WINDOW=PASS READS=31 SECONDS=300 MEMBERS=3 SPARES=58 FILES=636 UNITS=10")
    database = Path("var/lib/xgw/state.db")
    (root / database).parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(root / database)) as db, db:
        db.execute("CREATE TABLE fixture (value INTEGER NOT NULL)")
        db.execute("INSERT INTO fixture VALUES (1)")

    def verify_db(prefix):
        with closing(sqlite3.connect((prefix / database).as_uri() + "?mode=ro", uri=True)) as db:
            assert db.execute("PRAGMA quick_check").fetchall() == [("ok",)]
            assert db.execute("SELECT value FROM fixture").fetchall() == [(1,)]

    protected = (Path("etc/xgw/config.toml"), Path("etc/xgw/panel.json"), database,
                 runtime.BASE_CONFIG, paths.desktop_file.relative_to(root),
                 paths.opt.relative_to(root) / zapret2_bundle.RELATIVE,
                 *(check.files.SYSTEMD / name for name in check.UNIT_FILES))
    verify_db(root)
    gate = json.loads(json.dumps(gate))
    anchor = backup.sample_after_a31_deferred_hosts_window(root, opening, gate)
    original, fixed = fingerprint(root, CODE_PATHS), fingerprint(root, protected)
    saved = Path(work) / "saved"
    saved.mkdir(mode=0o700)
    save_paths(root, saved, CODE_PATHS + protected)
    assert fingerprint(saved, CODE_PATHS) == original and fingerprint(saved, protected) == fixed
    assert check.files.readiness(old, new, saved) == before
    assert check.files.registered_units(new, saved, list(check.UNIT_FILES))["matched"] == 10
    assert check.files.release_bundle_status(new, saved)["target"] == "MATCH"
    verify_db(saved)
    row["members"].reverse()
    advance(10)
    end = backup.sample_after_a31_deferred_hosts_window(root, opening, gate, previous=anchor)
    assert end["builds"] == anchor["builds"] == 10 and end["settings"] == anchor["settings"]
    print("BACKUP=PASS REORDER=PASS FILES=636 UNITS=10 BUNDLE=MATCH DB=OK")

    def reject(sampler, result, reason):
        try:
            sampler(root, opening, result, previous=anchor)
        except runtime.StateError as exc:
            assert str(exc) == reason
        else:
            raise AssertionError(reason)
        print(reason + "=REJECTED")

    wrong_pair = {**gate, "archives": {**gate["archives"], "upgrade_sha256": check.SUBSCRIPTION_PICKER_R6_SHA256}}
    reject(backup.sample_after_a31_deferred_hosts_window, wrong_pair, "A31_DEFERRED_HOSTS_BACKUP_ARCHIVE_MISMATCH")
    reject(backup.sample_after_r6_window, gate, "R6_BACKUP_ARCHIVE_MISMATCH")
    reject(backup.sample_after_a31_window, gate, "A31_BACKUP_ARCHIVE_MISMATCH")
    old_pair = {**gate, "archives": {**gate["archives"], "upgrade_sha256": check.A31_ARCHIVE_SHA256,
                                     "sidecar_sha256": check.A31_SIDECAR_SHA256}}
    reject(backup.sample_after_a31_deferred_hosts_window, old_pair, "A31_DEFERRED_HOSTS_BACKUP_ARCHIVE_MISMATCH")
    old_sidecar = {**gate, "archives": {**gate["archives"], "sidecar_sha256": check.A31_SIDECAR_SHA256}}
    reject(backup.sample_after_a31_deferred_hosts_window, old_sidecar, "A31_DEFERRED_HOSTS_BACKUP_ARCHIVE_MISMATCH")
    member = row["members"][0]
    original_member = member["fingerprint"]
    member["fingerprint"] = "fixture-other"
    paths.status_file.write_text(json.dumps(row))
    reject(backup.sample_after_a31_deferred_hosts_window, gate, "XGW_MEMBERS_CHANGED")
    member["fingerprint"] = original_member
    paths.status_file.write_text(json.dumps(row))
    assert backup.sample_after_a31_deferred_hosts_window(root, opening, gate, previous=anchor) == end
    assert fingerprint(root, CODE_PATHS) == original and fingerprint(root, protected) == fixed

    stage(new, root, env)
    installed = check.files.readiness(old, new, root)
    assert installed["state"] == "CANDIDATE" and installed["matched_candidate"] == 636
    assert installed["matched_baseline"] == 565 and installed["changed"] == 71
    assert check.files.digest(root / check.A31_APPLIER) == check.A31_DEFERRED_HOSTS_APPLIER_SHA256
    assert fingerprint(root, protected) == fixed
    verify_db(root)
    print("SWITCH=PASS CANDIDATE=636 PROTECTED=MATCH DB=OK")
    restore_code(root, saved, Path(work) / "replaced", paths=CODE_PATHS)
    assert check.files.readiness(old, new, root) == before
    assert fingerprint(root, CODE_PATHS) == original and fingerprint(root, protected) == fixed
    assert check.files.registered_units(old, root, list(check.UNIT_FILES))["matched"] == 10
    assert check.files.release_bundle_status(old, root)["target"] == "MATCH"
    verify_db(root)
    print("RESTORE=PASS R2=636 MODES=MATCH UNITS=10 BUNDLE=MATCH DB=OK")
PY
~~~

## F. Результаты

Соберите результаты даже при отказе. Копируйте только контрольные суммы, списки путей, XML и журналы проверок. Не копируйте временные деревья, настройки, БД или архивы. Проверьте отсутствие посторонних сетевых интерфейсов. Завершите VM штатно и сверьте хеши на хосте. Сохраните локально исходные материалы и результаты в закрытом каталоге. Укажите результаты проверки образа и носителей.

~~~bash
[[ "$(ls /sys/class/net)" = lo ]]
for file in environment.txt steps.log contracts.xml contracts.log contract-check.log payload.sha256 source-check.log pair.log window.log; do
    if [[ -f "$pin/$file" ]]; then install -m 0400 "$pin/$file" "$out/$file"; fi
done
for file in sources.sha256 inputs.sha256 files subscription-files delta-r2 delta-r6 delta-r2-r6 delta-a31; do
    if [[ -f "$pin/input/$file" ]]; then install -m 0400 "$pin/input/$file" "$out/$file"; fi
done
(cd "$out" && LC_ALL=C sha256sum -- * > SHA256SUMS && sha256sum --strict -c SHA256SUMS)
(cd "$out" && sha256sum SHA256SUMS > SHA256SUMS.sha256 && sha256sum --strict -c SHA256SUMS.sha256)
~~~

**Критерии.** Укажите PASS только при выполнении всех пунктов.

1. Git, бандл, исходники, 16 входов и окружение совпали. В поставке нет изменений от родителя. Три прежних отчёта, задания и бандлы сверены.
2. CONTRACTS 761/761 без пропусков. Подтверждены 42 новых случая, включая 30 проверок выбора архива и 12 проверок копии. Сохранены 719 прежних случаев и проверка передачи параметров ожидания.
3. PAIR подтвердил четыре списка замен, точные 71 и 69 установленных путей, 10 юнитов, все 710 исходников и 15 файлов комплекта. Единственная замена от прежнего A31 — applier.py. Прежний applier.py, неверная контрольная сумма и подмена R6 отклонены.
4. WINDOW подтвердил полный R2, отклонил смешанное дерево и принял 31 измерение. Проверены оба параметра времени по 300 секунд, три участника, 58 запасных и условия строгого режима.
5. BACKUP подтвердил обе границы, полное совпадение копии и сохранение состава при перестановке. Подмены R6, прежнего A31, его файла контрольной суммы и участника при том же количестве отклонены.
6. SWITCH и RESTORE подтвердили 636 файлов A31 и 636 файлов R2. Сравнены режимы, настройки, комплект, 10 юнитов, ярлык, целостность и содержимое БД.
7. SHUTDOWN и SHA256SUMS подтверждены. Сеть выключена с подготовки. Отчёт ограничен результатами VM.

**Один отчёт.** Опубликуйте `docs/reports/p1-a31-deferred-hosts-readiness-2027-01-02-4a1c111b.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите job_id, task_sha, task_sha256, docs_head, candidate_sha, parent, merge, orig, subscription, source_r2, target, base, bundle_ref, bundle_sha256, previous_report и previous_task со всеми SHA-256, sub_report, sub_task, old_a31_report, old_a31_task, old_a31, ancestry и значения для каждого входа. Приложите четыре полных списка замен с контрольными суммами, четыре пути от родителя и число путей от подписок. Укажите SHA-256 обоих архивов R2 и R6, обеих пар A31 и файлов результата, число строк и хеши sources.sha256, inputs.sha256, payload.sha256, SHA256SUMS, SHA256SUMS.sha256 и содержимое SHA256SUMS. Укажите версии, UTC, коды возврата, длительность, результат каждой фазы и критерий. При отказе сохраните первый сбой и результат независимых проверок. Приведите фактическое число случаев по модулям, отказы и пропуски. В JSON используйте поля status, outcomes, phases, criteria, inputs, artifact_hashes, changed_files, subscription_files, delta_r2, delta_r6, delta_r2_r6, delta_a31, contracts, window, backup, restore, shutdown. Для ancestry укажите content и sha256. Для inputs запишите files, sources_sha256, sources_lines, inputs_sha256, inputs_lines и payload_sha256.

Укажите `CI=NOT_RUN`, `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `LIVE_SYSTEMD=NOT_RUN`, `LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`. Условия в VM разрешения на установку не дают.
