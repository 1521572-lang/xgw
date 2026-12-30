# ThinkCentre · P1 · Проверка пары R2 и R5 и сверка результатов отката в автономной VM

**Flash · задание `p1-subscription-r5-pair-2026-12-30-370418b0` · 30 декабря 2026 года.**

[Отчёт стенда R5](https://github.com/1521572-lang/xgw/blob/10711fc7f9d4addd2753e51e2b592b9693cc06f0/docs/reports/p1-subscription-r5-rollback-2026-12-30-63330a0b.md) содержит PASS для 16 фаз, двух возвратов, 11 отказов и обеих подписок. Сверьте расхождения в оформлении отчёта, проверьте новую привязку архивов R2 и R5, сохраните результаты тестов в одном отчёте. В R4 и R5 изменены одни и те же семь путей относительно R2. У R5 есть отдельная кнопка для другой подписки. Отличайте сборки по полным SHA-256 архива и sidebar.py.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка сохранённых артефактов, временные файлы и управление одноразовой VM. Выполните все проверки кода в Ubuntu 24.04 amd64 без сети, обычным пользователем. Используйте отдельный XGW_ROOT. Не обращайтесь к рабочему шлюзу, его конфигурации, подпискам, журналам и БД. Не запускайте CI, службы, наблюдение, строгий допуск, установку, откат, выпуск или слияние. Результат ограничен проверкой архивов, сохранённых свидетельств и синтетических контрактов. Установка R5 требует отдельного согласия владельца.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `370418b0ece3185c90b64be255482cd414a59511` |
| Родитель и основа | `63330a0b4baa4cc22de64bd60e3319e4f3c220f6` |
| Ref | `refs/heads/codex/subscription-r5-pair-20261230` |
| SHA-256 бандла | `bc9789fc647105340e151c28db189fcc6d0ae73e3e18cdebd7d569b8e7099579` |
| candidate.tar | `7cc000ce4aecf08ec71c7faee2c1619adeb339e9c2c76f3348a89e70ec8b2a76` |
| parent.tar | `8cdc0d2f4c5bf0cb196e6823799cf793c821462201509844958f45bcf3fb418e` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R5 · 2 233 002 байта | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| status.py · R2 | `3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68` |
| status.py · R5 | `85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb` |
| SHA-256 sidecar R5 | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| Отчёт стенда R5 | `10711fc7f9d4addd2753e51e2b592b9693cc06f0` |
| Архив R4 для отрицательного контроля | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |
| SHA-256 sidecar R4 | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| Проверка пары | `7353560ae3aaad8beae2b14306110a53a7b44ff0574c341569ece737208bfc6a` |
| Проверки контрактов | `396ca08077524e9fdbac2fdb46f6449fa1c3572db02b98dceb2f926019bc53e6` |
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
code=370418b0ece3185c90b64be255482cd414a59511
parent=63330a0b4baa4cc22de64bd60e3319e4f3c220f6
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/subscription-r5-pair-20261230
card=docs/handoff/P1-SUBSCRIPTION-R5-PAIR-THINKCENTRE-2026-12-30.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-r5-pair.bundle
pin=$(mktemp -d /var/tmp/xgw-r5-pair.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent" "$target" "d922e198b1f341eff357be49e0a46b0bc986be4d" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-subscription-r5-pair-2026-12-30-370418b0' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-subscription-r5-pair-2026-12-30-370418b0.{md,json})"
test "$(git rev-parse "$task^")" = 10711fc7f9d4addd2753e51e2b592b9693cc06f0
test "$(git rev-parse "$task^^")" = 26b26c1f1a321ff15b468763526ed6760f8b24d6
test "$(git rev-parse "$task^^^")" = 98ce023d9c8619ba5a1c5663b1420edaa14a2850

for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" >"$pin/code.bundle"
git show "98ce023d9c8619ba5a1c5663b1420edaa14a2850:docs/handoff/P1-SUBSCRIPTION-R5-ROLLBACK-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx '5f8d66587b98e16331222328db50cd95b8c9f3e69650ecb924fbb7f282931d63  -'
git show "98ce023d9c8619ba5a1c5663b1420edaa14a2850:docs/handoff/artifacts/xgw-p1-subscription-r5-rollback.bundle" | sha256sum | grep -Fx 'd18d87b3c7eacc314e3142a5ba04839348a62ee6acf49311658f3a34525fb609  -'
git show "10711fc7f9d4addd2753e51e2b592b9693cc06f0:docs/reports/p1-subscription-r5-rollback-2026-12-30-63330a0b.md" | sha256sum | grep -Fx '46dcd7ee0eeaff451f4dfee62bef7f463ce6f1f344612a60c66ae15650691075  -'
git show "10711fc7f9d4addd2753e51e2b592b9693cc06f0:docs/reports/p1-subscription-r5-rollback-2026-12-30-63330a0b.json" | sha256sum | grep -Fx '8e725405eb813bb9f7f70bc82fa4d8a556fda6b10e275e5bb0bfc289ed2bf43d  -'
git show "07051cbb782ee684aae77ccaf80a756f04170006:docs/handoff/P1-NO-PLAN-CONTEXT-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx 'ee7ef2a9de41397cb5f351ca6e76004978933bac6725ecdcb9d5df25e765aaa5  -'
git show "07051cbb782ee684aae77ccaf80a756f04170006:docs/handoff/artifacts/xgw-p1-no-plan-context.bundle" | sha256sum | grep -Fx '09e540f4229473db06dfc8a49b738acc44d9f0afbecf172b37cedecb15f7ae34  -'
git show "df7906be3035554028eb40f20d522dffa0cff06d:docs/reports/p1-no-plan-context-2026-12-30-dc1b982a.md" | sha256sum | grep -Fx '57825eb07167762305a07de74b2eb38eb4a505df25138bd593c446ae9c43a9e7  -'
git show "df7906be3035554028eb40f20d522dffa0cff06d:docs/reports/p1-no-plan-context-2026-12-30-dc1b982a.json" | sha256sum | grep -Fx '5cbd86cedeee6057dc32b565076fbc811e5242a3f930c8e47354c53387ccbaf7  -'
git show "4b3cea20ce02e710bbedd6dcb4eaafdb282c2793:docs/handoff/P1-SUBSCRIPTION-PACKED-ORDER-THINKCENTRE-2026-12-30.md" | sha256sum | grep -Fx 'b75e31f6ec2b048dc549e3c0bf9734de8fee004cf5fa5dfda62dfbb30951dd27  -'
git show "4b3cea20ce02e710bbedd6dcb4eaafdb282c2793:docs/handoff/artifacts/xgw-p1-subscription-packed-order.bundle" | sha256sum | grep -Fx '55f82770e77c942951ed8b3f23bd621762606816053868d8697c0ef23f2e5a8d  -'
git show "67477abbeb553bc166d58e08dad152ed45578ed8:docs/reports/p1-subscription-packed-order-2026-12-30-5823730c.md" | sha256sum | grep -Fx 'c97c83f1c4dd0f8a69893ad6fb7d9e01d91b2d6eb62080b26aa46e3a934337b7  -'
git show "67477abbeb553bc166d58e08dad152ed45578ed8:docs/reports/p1-subscription-packed-order-2026-12-30-5823730c.json" | sha256sum | grep -Fx '06328cd05a13625be89b76befc96aae99a14aaadb50ac7bf5341e49c2b813e7b  -'

git show "46941787a6e40eac1b5b39e6c545de0e0b947021:docs/handoff/P1-MOBILE-APPLY-R15-THINKCENTRE-2026-12-29.md" | sha256sum | grep -Fx 'b422b706a27ae9d966780ce13d896ee1784d234bb7b2b4dd28bba89ef01c01f5  -'
git show "b24eb7be6c017abb104a6c5dc82431c687bab46b:docs/reports/p1-mobile-apply-r15-2026-12-29-ef1021ee.json" | sha256sum | grep -Fx '6a8f58dddd8a87bbcbba24c7113802417735831eb83838dc7003aff39410b2e2  -'
git show "384df9185ad76326383ab38771785c26cea6ebd6:docs/reports/p1-gui-subscription-readiness-2026-12-30-aae69cd1.json" | sha256sum | grep -Fx 'a7979594cf4983d95e305956dab25a2e1630881cd3216d41f3e9c9fc76f762f8  -'

git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t123')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t63')"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
git -c http.version=HTTP/1.1 ls-remote --heads origin refs/heads/codex/subscription-r5-rollback-20261230 | grep -Fx "$(printf '%s\t%s' "$parent" 'refs/heads/codex/subscription-r5-rollback-20261230')"
git show "$code:docs/helpers/release_archive_window_readiness.py" | sha256sum | grep -Fx '7353560ae3aaad8beae2b14306110a53a7b44ff0574c341569ece737208bfc6a  -'
git show "$code:tests/test_release_window_archives.py" | sha256sum | grep -Fx '396ca08077524e9fdbac2fdb46f6449fa1c3572db02b98dceb2f926019bc53e6  -'
git show "$parent:docs/helpers/release_web_rollback.py" | sha256sum | grep -Fx '83f3b320c7648601ae2fe4572ac8d857701bb859ff9f85fd870fee5248936687  -'
git show "$parent:docs/helpers/release_subscription_prefix.py" | sha256sum | grep -Fx 'abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab  -'
git show "$source_r2:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx '0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603  -'
git show "d922e198b1f341eff357be49e0a46b0bc986be4d:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx '9714079cec794437b80493c279a7cc323d78be0493e405ef8970a50da52fee16  -'
git show "$code:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx 'a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd  -'
ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = "$(printf 'docs/helpers/release_archive_window_readiness.py\ntests/test_release_window_archives.py')"
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git diff --name-only d922e198b1f341eff357be49e0a46b0bc986be4d "$code" -- "${ship[@]}" >"$pin/delta4"
test "$(cat "$pin/delta4")" = vpn_ui/xgw/sidebar.py
git diff --exit-code dc1b982a278afc482a0b6ea4a52686a7e8d42138 "$parent" -- tests/test_release_health_watch.py tests/test_release_stable_health.py \
    tests/test_release_measured_health.py tests/test_release_systemd_recheck.py tests/test_release_archive_window_readiness.py \
    tests/test_rotation_journal.py tests/test_release_window_archives.py tests/test_release_backup_window.py \
    tests/test_rotation.py tests/test_daemon.py docs/helpers/release_health_watch.py
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
bc9789fc647105340e151c28db189fcc6d0ae73e3e18cdebd7d569b8e7099579  code.bundle
7cc000ce4aecf08ec71c7faee2c1619adeb339e9c2c76f3348a89e70ec8b2a76  candidate.tar
8cdc0d2f4c5bf0cb196e6823799cf793c821462201509844958f45bcf3fb418e  parent.tar
8457be56adcd004c6b73fdcc88f852af54bff58891072e788aed161946a2e4fb  files
eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1  delta4
PINS
~~~

Сверьте два файла стенда. Код поставки совпадает с R5. Число коммитов от цели и от R2 для родителя равно 122 и 62, для кандидата 123 и 63.

## B. Уточнение отчёта R5 и входы

В отчёте `10711fc7f9d4addd2753e51e2b592b9693cc06f0` указаны 106 и 46, хотя в привязанном ТЗ для родителя требовались 122 и 62. Уточните по сохранённому A.log, какие команды фактически выполнены. Подтвердите либо опровергните исполнение исходных проверок Git. Сравните с повторной проверкой тех же объектов. Для `audit_sha256` указан SHA-256 AUDIT.log, для `driver_sha256` — SHA-256 release_web_rollback.py. Отдельно укажите четыре полных хеша для release_web_rollback.py, release_subscription_prefix.py, AUDIT.log и SYSTEM.log. Сверьте 27 файлов гостя из SHA256SUMS, наличие и хеш самого списка. Если исходного файла нет, укажите отсутствие и отдельно сохраните сверку по перечню. Проверьте происхождение подготовленного окружения и отсутствие сети в тестовой VM. Подготовительная VM в предыдущем прогоне использовала репозитории Ubuntu. Укажите эту процедуру отдельно от соответствия исходному ТЗ, которое требовало локальный кеш. Не повторяйте сетевую подготовку. Не редактируйте прежний отчёт.
Сведения предыдущего прогона для повторной сверки. SHA-256 A.log `7aa457a0875df335ae50b5886d89a17b1982e55927f45dfe5faad4d892c8d21c`, AUDIT.log `5f52edbe1a45e31e58b60cb95c6a098166c56a8e5b908170b999aafba44b51c5`, SYSTEM.log `4f49d45aea21fd2a5987378e093478fc28812cbca048af12d54cd93b8d4b3243`, SYSTEM.xml `02c595f4d07ab1a46b23002a023c4c8ea64a5f9bf67ef31c890ba620596fd524`, TARGET.xml `5324b2a3920274749276e967f95d0d86df6acc2a7a252d41401216af5479bcda`, test-serial.log `488166af26e23de0ae1b8a007bfca7e302d1da94a8f1f56316999936f79ebcae`. Сверьте хеши исходников по Git, в том числе `83f3b320c7648601ae2fe4572ac8d857701bb859ff9f85fd870fee5248936687` для release_web_rollback.py и `abe6c420a2a805d9fdc8bbc0c4435c60bc57b8ef6a84c2e60e15c3a91c08f2ab` для release_subscription_prefix.py. Для старого отчёта отдельно укажите три хеша до проверки отката. SHA-256 sources.sha256 `2249d71cc73733eaed6d359216d85f2dd259c54d9683dde2e662b606379bb7e9`, packed.sha256 `e1b15479398211fd064326243de1ffabd09b8a0fcd91fcbf6be24dfbadb39b56`, results.sha256 `f8b06f19246ea67439a00c062d98be0bfa25407978f4d582e6a603136d30dfe7`. Проверку предыдущего отчёта проведите независимо от результата новых контрактов.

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
    copy_input "$PRIOR_XML" prior.xml aca0d4edc016cb6bd4d9506444968478e1dc82dde3e6fe90733d1e05436dbaa2
fi
test ! -e inputs.log
if [[ -n ${PRIOR_XML:-} ]]; then test -f input/prior.xml; fi
(cd input && sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
sha256sum input/sources.sha256
~~~

Для этой задачи возьмите сохранённые архивы R2, R4, R5 и два файла контрольных сумм. PRIOR_XML при наличии указывает на `contracts.xml` из `df7906be3035554028eb40f20d522dffa0cff06d` (552 случая). Используйте подготовленный образ Qt SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b` из приёмки R5 без подготовки дополнительных пакетов. Создайте новый instance-id и одноразовый оверлей. Метод KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов. Передайте input через носитель только для чтения и отдельный диск для результатов. При отсутствии обязательного входа оформите BLOCKED. Сохраните код QEMU, признак штатного выключения и результат qemu-img check после остановки. Не публикуйте приватные файлы.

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
pin=$(mktemp -d /var/tmp/xgw-r5-pair.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-subscription-r5-pair-2026-12-30-370418b0"
mkdir -m 700 "$out" "$pin"/{candidate,contract-home,contract-tmp,fixture-root}
ln -s "$XGW_INPUT_DIR" "$pin/input"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' 7cc000ce4aecf08ec71c7faee2c1619adeb339e9c2c76f3348a89e70ec8b2a76 "$pin/input/candidate.tar" | sha256sum --strict -c -
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
cd "$pin/candidate"
bash docs/helpers/noble_qt_environment.sh "$HOME/dns-env/bin/python" >"$pin/environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$pin/environment.txt" | sha256sum --strict -c -
test_py="$HOME/dns-env/bin/python"
[[ "$test_py" = /* && -x "$test_py" ]]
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
assert len(cases) == 576 and all(row["outcome"] == "passed" for row in cases.values())
fixed = [name for name in cases if name.endswith("test_release_stable_health::test_cli_passes_wait_for_members")]
assert len(fixed) == 1 and cases[fixed[0]]["outcome"] == "passed"
print("CLI_REGRESSION=PASS", fixed[0])
groups = Counter(name.split("::")[0].split(".")[-1] for name in cases)
assert groups == {
    "test_release_health_watch": 214, "test_release_stable_health": 92,
    "test_release_measured_health": 38, "test_release_systemd_recheck": 18,
    "test_release_archive_window_readiness": 53, "test_rotation_journal": 43,
    "test_release_window_archives": 75, "test_release_backup_window": 18,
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
prior = pin / "input/prior.xml"
if prior.is_file():
    old = read(prior, Path.cwd())
    assert len(old) == 552 and all(row["outcome"] == "passed" for row in old.values())
    assert old.keys() == cases.keys() - r5
    assert fixed[0] in old
    print("PRIOR_XML=PASS PREVIOUS=552/552")
else:
    print("PRIOR_XML=NOT_AVAILABLE")
print("CONTRACTS=PASS", dict(groups), "TOTAL", len(cases))
PY
    printf '%s\n' CONTRACTS=PASS >"$pin/contracts.pass"
fi
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
test "$contract_rc" = 0
sha256sum "$pin/contracts.xml" "$pin/contracts.log"
~~~

Проверьте 576/576 в десяти модулях. Требуются 552 прежних случая, в том числе 18 для R4, и 24 для R5. При наличии входного XML сопоставьте все прежние ключи. Для нового режима подтвердите отказ при обеих перекрёстных подменах R4 и R5, двух флагах, неправильном исходном или новом sidebar.py, в том числе при старом R4. Сверьте блокировку при неполной установке, неправильном числе юнитов, несоответствии комплекта и прежнем блокирующем признаке. В этих сценариях проверка установки использует подменённые данные.

## D. Сверка трёх архивов без обращения к установленному шлюзу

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
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from docs.helpers import release_archive_window_readiness as check
from docs.helpers.release_native_audit import MOBILE_REHEARSAL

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
PY
grep -Fx 'PAIR_LAYOUT=PASS FILES=636 UNCHANGED=629 CHANGED=7 R4_TO_R5=1' "$pin/pair.log"
grep -Fx R4_AS_R5=REJECTED "$pin/pair.log"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
for name in environment.txt contracts.xml contracts.log contract-check.log DELTA-R2-R5.log DELTA-R4-R5.log pair.log; do
    install -m 0400 "$pin/$name" "$out/$name"
done
(cd "$out" && sha256sum * >SHA256SUMS && sha256sum --strict -c SHA256SUMS)
~~~

При сбое сохраните доступные свидетельства и код первой ошибки, завершите гостя штатно. Сверьте неизменность образа после остановки. Отдельно укажите вердикт о прежней привязке и вердикт о новой проверке. Для отчёта R5 разберите исходные журналы, если они доступны. Если отсутствует часть предыдущих доказательств, укажите, какие выводы можно подтвердить по опубликованным хешам. Сохраните оба результата, даже если исходные журналы недоступны.

## E. Отчёт Flash

Опубликуйте `docs/reports/p1-subscription-r5-pair-2026-12-30-370418b0.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите UTC, job_id, task_sha, task_sha256, candidate, candidate_sha, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, helper_sha256, tests_sha256, delta_sha256, delta4_sha256, names_sha256, prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256 для отчёта отката, prior_contracts_report_sha и prior_contracts_xml_sha256 при наличии. Укажите полные SHA-256 архивов R2, R4, R5, двух sidecar, каждого sidebar.py, входов, образа, окружения, списка SHA256SUMS и всех выходов. Для каждой фазы приведите результат и RC, для контрактов — состав групп, число уникальных случаев, наличие прежнего XML, сравнение ключей и 24 новых случая. Укажите PIN, TARGET_HEADS, INPUTS, REPORT_REVIEW, ENVIRONMENT, CONTRACTS, PRIOR_XML, DELTA_R2, DELTA_R4, PAIR_LAYOUT, R4_AS_R5, SHUTDOWN и OVERALL. В JSON задайте `"candidate": "370418b0ece3185c90b64be255482cd414a59511"` один раз и повторите SHA в candidate_sha. Зафиксируйте любые локальные поправки команд и первое отклонение. Рабочий шлюз остаётся на R2. Укажите DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. Не публикуйте конфигурации, логи, XML, пути, имена подписок или токены. Завершите работу отчётом.
