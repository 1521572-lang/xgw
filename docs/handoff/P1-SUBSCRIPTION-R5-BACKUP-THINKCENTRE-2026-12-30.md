# ThinkCentre · P1 · Проверка копии для возврата к R2 после строгой проверки R5

**Flash · задание `p1-subscription-r5-backup-2026-12-30-c2ad93b4` · 30 декабря 2026 года.**

[Отчёт за предыдущее окно](https://github.com/1521572-lang/xgw/blob/5f5015952492b3197302eedbaf672ca4dc47ef5a/docs/reports/p1-subscription-r5-window-2026-12-30-9ba0abea.md) подтвердил 586 сценариев на стенде. Проверьте переход от успешного окна R5 к началу и концу резервного копирования. Возьмите число измеренных участников из результата строгой проверки. Сверьте три участника и 58 запасных с синтетическим снимком. Проверьте неизменность состава по локальным идентификаторам, включая случай замены одного участника при том же количестве. Прежний вызов для R2 по умолчанию требует пять участников.

В предыдущем ТЗ блок D копировал environment.txt, который блок C не создавал. Flash добавила сбор и сверку локально. Здесь блок C получает этот файл и проверяет его до запуска pytest. Для публикуемых хешей используйте значения из проверенных списков входов и выходов. В предыдущем отчёте уже установлена причина расхождения контрольной суммы R4. Новую проверку привяжите к фактическому файлу.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка сохранённых артефактов, временные файлы и управление одноразовой VM. Выполните все проверки кода в Ubuntu 24.04 amd64 без сети, обычным пользователем. Используйте отдельный XGW_ROOT. Не обращайтесь к рабочему шлюзу, его конфигурации, подпискам, журналам и БД. Не запускайте CI, службы, наблюдение, строгий допуск, установку, откат, выпуск или слияние. Результат ограничен проверкой архивов, сохранённых свидетельств и синтетических контрактов. Установка R5 требует отдельного согласия владельца.

| Привязка | Значение |
|---|---|
| Кандидат стенда | `c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a` |
| Родитель | `9ba0abea33a1797769f4beb09840fb03ce104977` |
| Ref | `refs/heads/codex/subscription-r5-backup-20261230` |
| SHA-256 бандла | `e610552dba7a1c83d38ff2983199d48f431fa902ce6456c48fee713dbf80f6f4` |
| candidate.tar | `8aee450beb77189d0f9588f1eccd8c23b8d4daa3a9ee96fc457b497d0a6c8b79` |
| parent.tar | `56d249e01911a450be72710894e760b2d9d12a2b90d816e1abd94be3600b1f3b` |
| files | `cb7cd2be7f13f357ec85bdd20d9ea1d9be559192c96fc089f7d2ee1de0e436d2` |
| release_backup_window.py | `ba5558ee0d18c1f43d7dec65baa466c9c18c830af0b4921cdfaf94edf886aa5d` |
| test_release_backup_window.py | `5ea8fef795bbfa52a5036193b3cc1567d88fc0eac30145557687ba9ba158277d` |
| release_archive_window_readiness.py | `7353560ae3aaad8beae2b14306110a53a7b44ff0574c341569ece737208bfc6a` |
| test_release_stable_health.py | `e1d82b965792e114ca9e25ea829a108d33911e3f3b363c5172f6b84fe85ee6ce` |
| test_release_window_archives.py | `396ca08077524e9fdbac2fdb46f6449fa1c3572db02b98dceb2f926019bc53e6` |
| Отчёт окна | `5f5015952492b3197302eedbaf672ca4dc47ef5a` |
| MD | `7d41d5eb097b9ecbdd0cbe8cdb0034c08658841a53fd0a4702e4bfa7fe8db579` |
| JSON | `715513245a3d6c25eeb427ec2017e35a31782076988eed29ade5e059daeeb3a6` |
| contracts.xml предыдущего окна | `d8e3528dc30fda0edb27bd05875918521ad6307690cf4923f2c44b7c81a57b08` |
| Окружение Qt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R5 · 2 233 002 байта | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| status.py · R2 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` |
| status.py · R5 | `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` |
| SHA-256 sidecar R5 | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| Архив R4 для отрицательного контроля | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |
| SHA-256 sidecar R4 | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| sidebar.py · R2 | `0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603` |
| sidebar.py · R4 | `9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16` |
| sidebar.py · R5 | `a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd` |
| Qt R2 → R5 → R2 в VM | `0ca812dfc4852181 → ab5114b533b5b968 → 0ca812dfc4852181` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a
parent=9ba0abea33a1797769f4beb09840fb03ce104977
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/subscription-r5-backup-20261230
card=docs/handoff/P1-SUBSCRIPTION-R5-BACKUP-THINKCENTRE-2026-12-30.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-r5-backup.bundle
pin=$(mktemp -d /var/tmp/xgw-r5-backup.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" "d922e198b1f341eff357be49e0a46b0bc986be4d" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-subscription-r5-backup-2026-12-30-c2ad93b4' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-subscription-r5-backup-2026-12-30-c2ad93b4.{md,json})"
test "$(git rev-parse "$task^")" = 5f5015952492b3197302eedbaf672ca4dc47ef5a
test "$(git rev-parse "$task^^")" = 58c0b82462a714ec60461e61eee826dab70fbe61
test "$(git rev-parse "$task^^^")" = 8dd3df0b1e142d5e6f6149ee5505e14da8d0c517

for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "8dd3df0b1e142d5e6f6149ee5505e14da8d0c517:docs/handoff/P1-SUBSCRIPTION-R5-WINDOW-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx '46a551bb3d919b0beffd006be6f95b15efe7ae4feb337edc828f53568557bb11  -'
git show "8dd3df0b1e142d5e6f6149ee5505e14da8d0c517:docs/handoff/artifacts/xgw-p1-subscription-r5-window.bundle" | sha256sum | grep -Fx '98591fdc77103c17d8133c05a7771fdddb344d5d3a3b8aa20f3da777b8e8c24e  -'
git show "5f5015952492b3197302eedbaf672ca4dc47ef5a:docs/reports/p1-subscription-r5-window-2026-12-30-9ba0abea.md" | sha256sum | grep -Fx '7d41d5eb097b9ecbdd0cbe8cdb0034c08658841a53fd0a4702e4bfa7fe8db579  -'
git show "5f5015952492b3197302eedbaf672ca4dc47ef5a:docs/reports/p1-subscription-r5-window-2026-12-30-9ba0abea.json" | sha256sum | grep -Fx '715513245a3d6c25eeb427ec2017e35a31782076988eed29ade5e059daeeb3a6  -'
git show "be892f8545822825edf80e9cfa947cab8157519f:docs/reports/p1-subscription-r5-pair-2026-12-30-370418b0.json" | sha256sum | grep -Fx '3f9856287c801f7ce2b0f2c29c699adcf181fc0c2ee188066fda81d01a2bc785  -'
git show "be892f8545822825edf80e9cfa947cab8157519f:docs/reports/p1-subscription-r5-pair-2026-12-30-370418b0.md" | sha256sum | grep -Fx '06234464ff3b36141d50419947d01dd27659204f5d8c3c2f48bfbb1204698893  -'
git show "b3761657d3733bd9652a1c010da9df23c52cf469:docs/handoff/P1-SUBSCRIPTION-R5-PAIR-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx '0830c9024d8e5c3d0041699d53d8a5f4ed8487104b27310ebfff5e84d0604dba  -'
git show "b3761657d3733bd9652a1c010da9df23c52cf469:docs/handoff/artifacts/xgw-p1-subscription-r5-pair.bundle" | sha256sum | grep -Fx 'bc9789fc647105340e151c28db189fcc6d0ae73e3e18cdebd7d569b8e7099579  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx '6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2  -'
git show "384df9185ad76326383ab38771785c26cea6ebd6:docs/reports/p1-gui-subscription-readiness-2026-12-30-aae69cd1.json" | sha256sum | grep -Fx 'a7979594cf4983d95e305956dab25a2e1630881cd3216d41f3e9c9fc76f762f8  -'

git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t125')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t65')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
git -c http.version=HTTP/1.1 ls-remote --heads origin refs/heads/codex/subscription-r5-window-20261230 | grep -Fx "$(printf '%s\t%s' "$parent" 'refs/heads/codex/subscription-r5-window-20261230')"
git show "c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a:docs/helpers/release_backup_window.py" | sha256sum | grep -Fx 'ba5558ee0d18c1f43d7dec65baa466c9c18c830af0b4921cdfaf94edf886aa5d  -'
git show "c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a:tests/test_release_backup_window.py" | sha256sum | grep -Fx '5ea8fef795bbfa52a5036193b3cc1567d88fc0eac30145557687ba9ba158277d  -'
git show "9ba0abea33a1797769f4beb09840fb03ce104977:docs/helpers/release_backup_window.py" | sha256sum | grep -Fx 'b4fbd3fba1f5db97c725ea8261acbeb31185d320e9a54c9787c7eb81cb847027  -'
git show "9ba0abea33a1797769f4beb09840fb03ce104977:tests/test_release_backup_window.py" | sha256sum | grep -Fx '6dece5820f1177466c911a475f73123f06ecee2426aec307acda8f51d10464b9  -'
git show "c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a:docs/helpers/install_code_runtime.py" | sha256sum | grep -Fx 'c0f7b455a647ddaf3cbc3c7fe9d8f2552ef92764ee94a898d35dbbe41fd9bef2  -'
git show "c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a:docs/helpers/install_code_readiness.py" | sha256sum | grep -Fx '513b9879159c87a17cabf4db9de262b8abe57136979797863324b89923f05d2f  -'
git show "c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a:docs/helpers/acceptance_test_gate.py" | sha256sum | grep -Fx 'd1d42efb4758c2aa1f2531bc99a958d79495860d466595f80a0397f7b139a26f  -'
git show "c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a:docs/helpers/noble_qt_environment.sh" | sha256sum | grep -Fx '4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  -'
git show "c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a:docs/helpers/release_archive_window_readiness.py" | sha256sum | grep -Fx '7353560ae3aaad8beae2b14306110a53a7b44ff0574c341569ece737208bfc6a  -'
git show "c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a:tests/test_release_window_archives.py" | sha256sum | grep -Fx '396ca08077524e9fdbac2fdb46f6449fa1c3572db02b98dceb2f926019bc53e6  -'
git show "c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a:tests/test_release_stable_health.py" | sha256sum | grep -Fx 'e1d82b965792e114ca9e25ea829a108d33911e3f3b363c5172f6b84fe85ee6ce  -'
git show "cf36f302f41e354e34f79e7bc19fec073bdd0abf:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx '0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603  -'
git show "d922e198b1f341eff357be49e0a46b0bc986be4d:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx '9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16  -'
git show "c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx 'a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd  -'
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/release_backup_window.py\ntests/test_release_backup_window.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git diff --name-only d922e198b1f341eff357be49e0a46b0bc986be4d "$code" -- "${ship[@]}" >"$pin/delta4"
test "$(cat "$pin/delta4")" = vpn_ui/xgw/sidebar.py
git diff --exit-code "$parent" "$code" -- docs/helpers/release_archive_window_readiness.py tests/test_release_window_archives.py tests/test_release_stable_health.py docs/helpers/install_code_readiness.py docs/helpers/install_code_runtime.py docs/helpers/noble_qt_environment.sh
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
e610552dba7a1c83d38ff2983199d48f431fa902ce6456c48fee713dbf80f6f4  code.bundle
8aee450beb77189d0f9588f1eccd8c23b8d4daa3a9ee96fc457b497d0a6c8b79  candidate.tar
56d249e01911a450be72710894e760b2d9d12a2b90d816e1abd94be3600b1f3b  parent.tar
cb7cd2be7f13f357ec85bdd20d9ea1d9be559192c96fc089f7d2ee1de0e436d2  files
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1  delta4
PINS
~~~

Сверьте два изменённых файла стенда. Код поставки совпадает с R5. Число коммитов от цели и от R2 для родителя равно 124 и 64, для кандидата 125 и 65.

## B. Проверенные входы

Возьмите сохранённые архивы и оба файла контрольных сумм. В предыдущем отчёте окна подтверждены исходный reference.sha256 и SHA-256 архива R4. В списке входов должно быть десять записей при наличии prior.xml и девять без него. Сам sources.sha256 входит в общее количество файлов.

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input
install -m 0400 candidate.tar delta delta4 names input/
copy_input() {
    local src=$1 name=$2 digest=$3
    if [[ -z "$src" || ! -f "$src" ]]; then
        printf '%s=BLOCKED\n' "$name" | tee -a inputs.log
        return
    fi
    [[ "$src" = /* && ! -L "$src" ]]
    printf '%s  %s\n' "$digest" "$src" | sha256sum --strict -c -
    install -m 0400 -- "$src" "input/$name"
}
copy_input "${XGW_R2_ARCHIVE:-}" baseline.tar.gz 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
copy_input "${XGW_R5_ARCHIVE:-}" candidate.tar.gz d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634
copy_input "${XGW_R5_SIDECAR:-}" candidate.sha256 6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581
copy_input "${XGW_R4_ARCHIVE:-}" reference.tar.gz d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee
copy_input "${XGW_R4_SIDECAR:-}" reference.sha256 cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599
if [[ -n ${PRIOR_XML:-} ]]; then
    copy_input "$PRIOR_XML" prior.xml d8e3528dc30fda0edb27bd05875918521ad6307690cf4923f2c44b7c81a57b08
fi
test ! -e inputs.log
if [[ -n ${PRIOR_XML:-} ]]; then test -f input/prior.xml; fi
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
sha256sum input/sources.sha256
(cd input && awk 'NF != 2 {exit 1} {print $2, $1}' sources.sha256)
~~~

Для этой задачи возьмите сохранённые архивы R2, R4, R5 и два файла контрольных сумм. PRIOR_XML при наличии указывает на `contracts.xml` из `5f5015952492b3197302eedbaf672ca4dc47ef5a` (586 случаев). Используйте подготовленный образ Qt SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b` из приёмки R5 без подготовки дополнительных пакетов. Создайте новый instance-id и одноразовый оверлей. Метод KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов. Передайте input через носитель только для чтения и отдельный диск для результатов. При отсутствии обязательного входа оформите BLOCKED. Сохраните код QEMU, признак штатного выключения и результат qemu-img check после остановки. Не публикуйте приватные файлы.

## C. Проверки в VM

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo && "$(uname -m)" = x86_64 ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw && ! -e /etc/xgw && ! -e /var/lib/xgw ]]
pin=$(mktemp -d /var/tmp/xgw-r5-backup.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-subscription-r5-backup-2026-12-30-c2ad93b4"
mkdir -m 700 "$out" "$pin"/{candidate,contract-home,contract-tmp,fixture-root}
ln -s "$XGW_INPUT_DIR" "$pin/input"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' 8aee450beb77189d0f9588f1eccd8c23b8d4daa3a9ee96fc457b497d0a6c8b79 "$pin/input/candidate.tar" | sha256sum --strict -c -
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
cd "$pin/candidate"
test_py="$HOME/dns-env/bin/python"
[[ "$test_py" = /* && -x "$test_py" ]]
bash docs/helpers/noble_qt_environment.sh "$test_py" >"$pin/environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$pin/environment.txt" | sha256sum --strict -c -
printf '%s\n' ENVIRONMENT=PASS
contract_rc=0
env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 XGW_ROOT="$pin/fixture-root" \
    TMPDIR="$pin/contract-tmp" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 10s 5m "$test_py" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
    --junitxml="$pin/contracts.xml" tests/test_release_health_watch.py \
    tests/test_release_stable_health.py tests/test_release_measured_health.py \
    tests/test_release_systemd_recheck.py tests/test_release_archive_window_readiness.py \
    tests/test_rotation_journal.py tests/test_release_window_archives.py tests/test_release_backup_window.py \
    tests/test_rotation.py tests/test_daemon.py::test_no_plan_context_planner_delay_by_state \
    2>&1 | tee "$pin/contracts.log" || contract_rc=$?
printf 'CONTRACTS RC=%s\n' "$contract_rc"
if [[ $contract_rc == 0 ]]; then

    PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' | tee "$pin/contract-check.log"
import json, sys
from collections import Counter
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
pin = Path(sys.argv[1])
cases = read(pin / "contracts.xml", Path.cwd())
assert len(cases) == 602 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 214, "test_release_stable_health": 102,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 43,
    "test_release_window_archives": 75, "test_release_backup_window": 34,
    "test_rotation": 21, "test_daemon": 4,
}
mobile = [name for name in cases if "::test_mobile_" in name]
assert len(mobile) == 21 and all("test_release_window_archives" in name for name in mobile)
added = {name for name in cases if
         "test_release_window_archives::test_subscription_picker_requires_exact_r2_to_r4_transition" in name}
assert len(added) == 18
assert sum("test_mobile_status_requires_exact_r2_to_r3_transition" in name for name in cases) == 11
print("SUBSCRIPTION_PICKER_R4=PASS", len(added))
r5 = {name for name in cases if
      "test_release_window_archives::test_subscription_picker_requires_exact_r2_to_r5_transition[" in name}
assert len(r5) == 24
assert {name.rsplit("[", 1)[-1][:-1] for name in r5} == {
    "none", "wrong_base", "wrong_candidate", "non_strict", "mixed_modes", "wrong_path",
    "status_only", "extra_change", "wrong_layout", "renamed", "incomplete_install",
    "wrong_units", "bundle", "mixed_install", "code_only", "incorrect_overlap",
    "wrong_delta", "prior_block", "r4_for_r5", "r5_for_r4", "both_pickers",
    "base_sidebar", "r4_sidebar", "foreign_sidebar",
}
print("SUBSCRIPTION_PICKER_R5=PASS", sorted(r5))
window = {name for name in cases if
          "test_release_stable_health::test_r5_strict_window_with_three_members[" in name}
assert len(window) == 10
assert {name.rsplit("[", 1)[-1].split("-", 1)[0] for name in window} == {
    "healthy", "checking", "new_member", "unavailable", "unmeasured",
    "assembly", "daemon", "mixed_files", "missing_unit", "bundle",
}
print("WINDOW=PASS", sorted(window))
handoff = {name for name in cases if
           "test_release_backup_window::test_r5_backup_handoff_" in name}
assert len(handoff) == 16
expected = {
    "reordered": {"3"},
    "rejects_gate": {"wrong_pair", "blocked", "unstable", "short", "stale",
                     "unmeasured", "empty", "missing", "incomplete"},
    "rejects_drift": {"count", "replacement", "build", "settings", "daemon", "gap"},
}
for group, expected_ids in expected.items():
    selected = [name for name in handoff if f"test_r5_backup_handoff_{group}[" in name]
    assert len(selected) == len(expected_ids)
    for name in selected:
        params = name.rsplit("[", 1)[-1][:-1].split("-")
        assert "3" in params and sum(item in expected_ids for item in params) == 1
    assert {item for name in selected for item in name.rsplit("[", 1)[-1][:-1].split("-")
            if item in expected_ids} == expected_ids
print("BACKUP_HANDOFF=PASS", sorted(handoff))
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 586 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() == cases.keys() - handoff
    assert window <= old.keys()
    assert fixed[0] in old
    print("PRIOR_XML=PASS PREVIOUS=586/586")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
test "$contract_rc" = 0
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~
Проверьте 602/602 в десяти модулях. Сверьте все 586 прежних ключей при наличии XML, включая 18 R4, 24 R5, 10 сценариев окна и 18 сценариев копирования. Для 16 новых случаев укажите отдельно успешное изменение порядка трёх участников, 9 отклонений до чтения снимка и 6 отказов на границе копирования. Укажите точную причину каждого отказа. Сохраните проверку, что вызов R2 без явного размера на трёх участниках отклоняется.

## D. Сверка архивов и проверка копии на временном дереве

~~~bash
set -euo pipefail
cd "$pin/candidate"
grep -Fx CONTRACTS=PASS "$pin/contracts.pass"
test "$(stat -c %s "$pin/input/baseline.tar.gz")" = 2231692
test "$(stat -c %s "$pin/input/candidate.tar.gz")" = 2233002
test "$(stat -c %s "$pin/input/reference.tar.gz")" = 2232428
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
printf '%s  xgw-0.2.0-linux-x86_64-zapret2.tar.gz\n' d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 | cmp - "$pin/input/candidate.sha256"
printf '%s  xgw-0.2.0-linux-x86_64-zapret2.tar.gz\n' d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee | cmp - "$pin/input/reference.sha256"
mapfile -t delta <"$pin/input/delta"
test "${#delta[@]}" = 7
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$pin/input/baseline.tar.gz" --previous-sha256 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e \
    --archive "$pin/input/candidate.tar.gz" --sha256 d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 \
    --source "$pin/candidate" "${delta[@]}" | tee "$pin/DELTA-R2-R5.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=7' "$pin/DELTA-R2-R5.log"
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$pin/input/reference.tar.gz" --previous-sha256 d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee \
    --archive "$pin/input/candidate.tar.gz" --sha256 d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634 \
    --source "$pin/candidate" vpn_ui/xgw/sidebar.py | tee "$pin/DELTA-R4-R5.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1' "$pin/DELTA-R4-R5.log"
env -i HOME="$pin/contract-home" PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=.:src \
    TMPDIR="$pin/contract-tmp" /usr/bin/python3 -B -P - "$pin/input" <<'PY' | tee "$pin/pair.log"
import json, shutil, sys
from pathlib import Path
from types import SimpleNamespace
from tempfile import TemporaryDirectory
from docs.helpers import release_archive_window_readiness as check
from docs.helpers import release_backup_window as backup
from docs.helpers.release_native_audit import MOBILE_REHEARSAL
from xgw import zapret2_bundle
from xgw.install import DESKTOP_ENTRY
from xgw.paths import Paths

source = Path(sys.argv[1])
assert MOBILE_REHEARSAL == "2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e"
assert check.SUBSCRIPTION_PICKER_SHA256 == "d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee"
assert check.SUBSCRIPTION_PICKER_R5_SHA256 == "d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634"
assert check.R5_SIDEBARS == ("0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603",
                             "a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd")
with TemporaryDirectory() as work:
    trees = {}
    for name, digest in (("baseline", MOBILE_REHEARSAL), ("reference", check.SUBSCRIPTION_PICKER_SHA256),
                         ("candidate", check.SUBSCRIPTION_PICKER_R5_SHA256)):
        folder = Path(work) / name
        folder.mkdir()
        check.prepare_archive(source / (name + ".tar.gz"), digest, folder)
        trees[name] = folder / "xgw"
    old, r4, r5 = [trees[name] for name in ("baseline", "reference", "candidate")]
    changes = check.SUBSCRIPTION_PICKER_CHANGES
    assert len(changes) == 7
    check.check_archive_changes(old, r4, changes, "subscription")
    check.check_archive_changes(old, r5, changes, "subscription", sidebars=check.R5_SIDEBARS)
    check.check_archive_changes(r4, r5, {check.SIDEBAR}, "subscription")
    assert check.files.manifest(r4)[check.SIDEBAR] == "9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16"
    try:
        check.check_archive_changes(old, r4, changes, "subscription", sidebars=check.R5_SIDEBARS)
    except ValueError as exc:
        assert str(exc) == "unexpected subscription sidebar"
    else:
        raise AssertionError("R4 accepted as R5")
    print("PAIR_LAYOUT=PASS FILES=636 UNCHANGED=629 CHANGED=7 R4_TO_R5=1")
    print("R4_AS_R5=REJECTED")
    root = Path(work) / "fixture"
    root.mkdir()
    for source_dir, target_dir in check.files.LAYOUT:
        shutil.copytree(old / source_dir, root / target_dir)
    shutil.copyfile(old / "config.example.toml", root / check.files.EXAMPLE)
    before = check.files.readiness(old, r5, root)
    assert before["state"] == "BASELINE" and before["expected"] == before["matched_baseline"] == 636
    assert before["matched_candidate"] == 629 and before["changed"] == 7
    assert not any(before[key] for key in ("missing", "extra", "drift"))
    target = root / check.SIDEBAR
    shutil.copyfile(r5 / "vpn_ui/xgw/sidebar.py", target)
    mixed = check.files.readiness(old, r5, root)
    assert mixed["state"] == "MIXED" and mixed["matched_baseline"] == 635
    assert mixed["matched_candidate"] == 630 and mixed["changed"] == 7
    shutil.copyfile(old / "vpn_ui/xgw/sidebar.py", target)
    assert check.files.readiness(old, r5, root) == before
    print("STAGED_LAYOUT=PASS BASELINE=636 MIXED=635 RESTORED=636")
    # Use only the temporary R2 tree. Simulate the daemon and the clock.
    paths = Paths(root)
    paths.systemd_dir.mkdir(parents=True)
    for name in check.UNIT_FILES:
        shutil.copyfile(old / "packaging" / name, paths.systemd_dir / name)
    shutil.copytree(old / zapret2_bundle.RELATIVE, paths.opt / zapret2_bundle.RELATIVE)
    paths.launcher.parent.mkdir(parents=True)
    paths.launcher.write_text(check.LAUNCHER.format(lib=paths.lib_dir.as_posix()))
    paths.launcher.chmod(0o700)
    paths.desktop_file.parent.mkdir(parents=True)
    paths.desktop_file.write_text(DESKTOP_ENTRY.format(
        launcher=paths.launcher.as_posix(), icon="xgw", url="http://127.0.0.1:8080/"))
    runtime = check.runtime
    paths.etc.mkdir(parents=True, exist_ok=True)
    (paths.etc / "config.toml").write_text("[xray]\nhttp_port = 10809\n")
    (paths.etc / "panel.json").write_text("{}")
    (root / runtime.BASE_CONFIG).parent.mkdir(parents=True)
    (root / runtime.BASE_CONFIG).write_text("{}")
    paths.run.mkdir(parents=True)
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
    gate = check.assess(old, r5, root, inspect_systemd=True, recheck_systemd=True,
                        inspect_unit_directives=True, inspect_desktop_entrypoints=True,
                        desktop_data_dirs=(Path("/usr/local/share"),), require_measured_health=True,
                        require_stable_health=True, strict_window=True, wait_for_idle=True,
                        wait_for_members=True)
    check.check_mobile_installation(gate, subscription_picker=True)
    gate["archives"] = {"baseline_sha256": MOBILE_REHEARSAL,
                        "upgrade_sha256": check.SUBSCRIPTION_PICKER_R5_SHA256}
    assert gate["window_check"]["state"] == "CHECKS_PASSED" and not gate["blocked_by"]
    assert gate["health_window"]["completed"] == 31 and clock.t == 300
    assert gate["health_window"]["observed_s"] == gate["health_window"]["measurement_span_s"] == 300
    assert gate["snapshot"]["members"] == {"alive": 3, "dead": 0, "unmeasured": 0}
    assert gate["snapshot"]["spares"]["total"] == 58
    assert gate["installed"] == before and gate["registered_units"]["matched"] == 10
    assert gate["release_bundle"]["target"] == "MATCH" and gate["systemd"]["confirmed"] == 5
    assert gate["desktop_entrypoints"] == {"launcher": "MATCH", "desktop_file": "MATCH"}
    assert gate["session_desktop_entrypoint"] == {"state": "MATCH", "source": "system"}
    assert gate["systemd_recheck"]["state"] == "STABLE"
    assert "fixture-" not in json.dumps(gate)
    print("SYNTHETIC_WINDOW=PASS READS=31 SECONDS=300 MEMBERS=3 SPARES=58 FILES=636 UNITS=10")
    gate = json.loads(json.dumps(gate))
    anchor = backup.sample_after_r5_window(root, opening, gate)
    copy = Path(work) / "copy"
    shutil.copytree(root, copy)
    assert check.files.readiness(old, r5, copy) == before
    assert check.files.registered_units(r5, copy, list(check.UNIT_FILES))["matched"] == 10
    assert check.files.release_bundle_status(r5, copy)["target"] == "MATCH"
    assert runtime.settings(copy) == opening["settings"]
    row["members"].reverse()
    advance(10)
    end = backup.sample_after_r5_window(root, opening, gate, previous=anchor)
    assert end["builds"] == anchor["builds"] == 10 and end["settings"] == anchor["settings"]
    print("COPY_BOUNDARIES=PASS REORDER=PASS FILES=636 UNITS=10 BUNDLE=MATCH")
    row["members"][0]["fingerprint"] = "fixture-other"
    paths.status_file.write_text(json.dumps(row))
    try:
        backup.sample_after_r5_window(root, opening, gate, previous=anchor)
    except runtime.StateError as exc:
        assert str(exc) == "XGW_MEMBERS_CHANGED"
    else:
        raise AssertionError("changed roster accepted")
    print("SAME_COUNT_REPLACEMENT=REJECTED REASON=XGW_MEMBERS_CHANGED")

PY
grep -Fx 'PAIR_LAYOUT=PASS FILES=636 UNCHANGED=629 CHANGED=7 R4_TO_R5=1' "$pin/pair.log"
grep -Fx R4_AS_R5=REJECTED "$pin/pair.log"
grep -Fx 'STAGED_LAYOUT=PASS BASELINE=636 MIXED=635 RESTORED=636' "$pin/pair.log"
grep -Fx 'SYNTHETIC_WINDOW=PASS READS=31 SECONDS=300 MEMBERS=3 SPARES=58 FILES=636 UNITS=10' "$pin/pair.log"
grep -Fx 'COPY_BOUNDARIES=PASS REORDER=PASS FILES=636 UNITS=10 BUNDLE=MATCH' "$pin/pair.log"
grep -Fx 'SAME_COUNT_REPLACEMENT=REJECTED REASON=XGW_MEMBERS_CHANGED' "$pin/pair.log"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
for name in environment.txt contracts.xml contracts.log contract-check.log DELTA-R2-R5.log DELTA-R4-R5.log pair.log; do
    install -m 0400 "$pin/$name" "$out/$name"
done
(cd "$out" && sha256sum * >SHA256SUMS && sha256sum --strict -c SHA256SUMS)
sha256sum "$out/SHA256SUMS"
(cd "$out" && awk 'NF != 2 {exit 1} {print $2, $1}' SHA256SUMS)
~~~

При сбое сохраните доступные свидетельства и код первой ошибки, завершите гостя штатно. Сверьте неизменность образа после остановки. Подтвердите проверку семи выходов по SHA256SUMS. Временная копия проверяется только на стенде. Указанные 31 чтение относятся к синтетическому окну, а два чтения по краям копии выполняются отдельно.

## E. Отчёт Flash

Опубликуйте `docs/reports/p1-subscription-r5-backup-2026-12-30-c2ad93b4.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите UTC, job_id, task_sha, task_sha256, candidate, candidate_sha, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, backup_helper_sha256, backup_tests_sha256, helper_sha256, window_tests_sha256, tests_sha256, delta_sha256, delta4_sha256 и names_sha256. Поля helper_sha256, window_tests_sha256 и tests_sha256 относятся соответственно к release_archive_window_readiness.py, test_release_stable_health.py и test_release_window_archives.py. В prior_report_sha, prior_report_md_sha256, prior_report_json_sha256 укажите отчёт окна. Для prior.xml при наличии укажите prior_contracts_report_sha и prior_contracts_xml_sha256.

Укажите полные SHA-256 архивов R2, R4, R5, двух sidecar, каждого sidebar.py, входов, образа, окружения, SHA256SUMS и выходов. Для JSON перенесите значения из проверенных списков входов и выходов. Сопоставьте отдельные поля с этими списками. Для каждой фазы приведите результат и RC, для контрактов состав групп, число уникальных случаев, наличие прежнего XML, сравнение ключей и 16 новых случаев. Укажите PIN, TARGET_HEADS, INPUTS, ENVIRONMENT, CONTRACTS, WINDOW, PRIOR_XML, BACKUP_HANDOFF, DELTA_R2, DELTA_R4, PAIR_LAYOUT, R4_AS_R5, STAGED_LAYOUT, SYNTHETIC_WINDOW, COPY_BOUNDARIES, SAME_COUNT_REPLACEMENT, SHUTDOWN и OVERALL. В JSON задайте `"candidate": "c2ad93b47e97ed41ddbcc0f5d1f66a4e15a6a57a"` один раз и повторите SHA в candidate_sha. Зафиксируйте любые локальные поправки команд и первое отклонение.

Рабочий шлюз остаётся на R2. Укажите DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. Не публикуйте конфигурации, логи, XML, пути, имена подписок или токены. Завершите работу отчётом.
