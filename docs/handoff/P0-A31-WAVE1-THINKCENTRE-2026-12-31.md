# ThinkCentre · P0 · Аудит 31 декабря · Волна 1

**Flash · задание `p0-a31-wave1-2026-12-31-c0c2a53c` · 31 декабря 2026 года.**

Проверьте первую волну [плана на main](https://github.com/1521572-lang/xgw/blob/8bc9b21a6b4089cb8712f4e84e3675d34babbe4c/docs/handoff/NEXT_STEP.md) по [критериям аудита](https://github.com/1521572-lang/xgw/blob/8bc9b21a6b4089cb8712f4e84e3675d34babbe4c/docs/plans/MECHANISMS-2026-12-31.md). Основа кандидата — опубликованный main с аудитом. Сравнение подписок [R2 и R6](https://github.com/1521572-lang/xgw/blob/86f77594067267fe4b05e19a71a322f342dd5904/docs/reports/p1-subscription-visibility-no-links-2026-12-31-58b32813.md) завершено. У него отдельная ветка и отдельный результат. В этом задании проверяется код первой волны.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в одноразовую VM и обратно, управление VM. Все проверки только в автономной Ubuntu 24.04 amd64 под обычным пользователем. Сеть выключена с подготовки. Используйте готовый образ Qt и ранее проверенную локальную копию Xray 26.11.9 с ресурсами. Без sudo, установки зависимостей, обращения к рабочему шлюзу, внешних запросов, CI на GitHub, изменения веток main и integration, релиза или установки. Никаких живых подключений. При отсутствии инструмента укажите BLOCKED и выполните независимые фазы. При нарушении привязки, изоляции или целостности остановитесь. Один отчёт при любом исходе.

| Данные | Значение |
|---|---|
| Кандидат | `c0c2a53cc964197d3ad1db2bad1719ec3de3b640` |
| Родитель · main | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` |
| База до аудита · integration | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Ref | `refs/heads/codex/a31-wave1-20261231` |
| SHA-256 бандла | `b0989ad2a016d2c2b452e74ca9fdb409a6a3863ee86d0bebbbc82fe714e86001` |
| SHA-256 candidate.tar | `ca6e77ae0cdda744b02b2635515ad951f7713413ab73740d1d8a63781f5473d3` |
| SHA-256 parent.tar | `31024f5308ef8a888e1ef1acb76251c3affb5127f8397819953b1d3343511dbd` |
| SHA-256 files · 24 пути | `7e37b92b980366fd36b5f7b68cf6b535ac11e1a1a6c2a4c07e8510f46dad8ada` |
| SHA-256 sources.sha256 · 72 строк | `d576cedb22591e6a6875b48b2d16068ab5da76d47e8f60989655726ad4c2419c` |
| SHA-256 inputs.sha256 · 6 строк | `ecd94f06cb3dd0658d52ef9cf0eddeab84c2a42731b5a03cac8cd6af8d5e5e9d` |
| SHA-256 среды Qt | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |

## A. Привязка на ThinkCentre

Задайте TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC начала. Одна сессия Bash в рабочей копии Git. Все создаваемые файлы в новом временном каталоге.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${TASK_SHA:?} =~ ^[a-f0-9]{40}$ && ${TASK_SHA256:?} =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=c0c2a53cc964197d3ad1db2bad1719ec3de3b640
parent=8bc9b21a6b4089cb8712f4e84e3675d34babbe4c
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/a31-wave1-20261231
card=docs/handoff/P0-A31-WAVE1-THINKCENTRE-2026-12-31.md
bundle=docs/handoff/artifacts/xgw-p0-a31-wave1.bundle
previous=86f77594067267fe4b05e19a71a322f342dd5904
prior_task=ee01469d65526eb323c9ddf1cf658098be683af1
pin=$(mktemp -d /var/tmp/xgw-a31.XXXXXXXX)
input="$pin/input"
mkdir -m 700 "$input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$code" "$parent" "$target" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p0-a31-wave1-2026-12-31-c0c2a53c' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
test "$(git rev-parse "$task^")" = "$previous"
test "$(git rev-parse "$task^^")" = "ef48a5e670c0deb01acdffbe87f1ae0a681bb96a"
test "$(git rev-parse "$task^^^")" = "$prior_task"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$parent^")" = "$target"
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/subscription-visibility-no-links-20261231' \
    refs/heads/main refs/heads/integration/proton-ui-20261211 refs/heads/docs/thinkcentre-updates >"$pin/refs"
printf '%s\t%s\n' "$code" "$ref" '58b3281389036fa42a25a8b5f7aa589df1578e8a' 'refs/heads/codex/subscription-visibility-no-links-20261231' \
    "$parent" refs/heads/main "$target" refs/heads/integration/proton-ui-20261211 \
    "$docs" refs/heads/docs/thinkcentre-updates >"$pin/expected"
LC_ALL=C sort "$pin/refs" >"$pin/remote.sorted"
LC_ALL=C sort "$pin/expected" | cmp - "$pin/remote.sorted"
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' b0989ad2a016d2c2b452e74ca9fdb409a6a3863ee86d0bebbbc82fe714e86001 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git diff --exit-code "$target" "$parent" -- README.md config.example.toml pyproject.toml src packaging vpn_ui third_party
git diff --name-only "$parent" "$code" >"$input/files"
test "$(wc -l <"$input/files")" = 24
git -c tar.umask=0002 archive --format=tar "$code" >"$input/candidate.tar"
git -c tar.umask=0002 archive --format=tar "$parent" >"$input/parent.tar"
git rev-list --left-right --count "$parent...$code" >"$pin/ancestry.txt"
git rev-list --left-right --count "$target...$code" >>"$pin/ancestry.txt"
printf '0\t1\n0\t2\n' | cmp - "$pin/ancestry.txt"
cat >"$input/sources.sha256" <<'SOURCES'
a915170587ad6e7ec201072d76593cdf9e65aceccd8029736995541d66f6ea3b  candidate/src/xgw/apply/applier.py
ce8163ea2d1702660eee4ab072fc4efaf1898185b86f61bccc62f9ee7b36d555  candidate/src/xgw/apply/singbox_generation.py
b225a69834672f78a757bbfa5bb46ac1a7e5991a28d186b961a6ff64ec4f74c1  candidate/src/xgw/daemon.py
5cc08eff02ba78a597d5269a6988254d67eab41ac50732d703df7fb4881af785  candidate/src/xgw/engine.py
b596fef0043bbcdaca729ad6b7c5f337474d10c2fe830fed9907eec2d35572de  candidate/src/xgw/generator/builder.py
fe860ea859c7c9ed29ba605fb3fa914e7ee383455690ba22e575c2b7a6589ba2  candidate/src/xgw/generator/diff.py
1635e611ed6911eb6e0fe33dcdea70fdd35d82213c2bedc23230f70a4d64ad7a  candidate/src/xgw/generator/phone.py
bbeccf8f96a4c56a65d4860e44992718cb8d2000af6b1ecbe5b7b6eef2525aaf  candidate/src/xgw/logs.py
14be6c7b059ecc688454560fcb5b1f363b6bc17243ab0c568b40b2473e849c18  candidate/src/xgw/parsers/common.py
8f40b80b6a18e4c24fe21747c1fe5e5f3b127b8c3ad80691bfc78f0d287b3a08  candidate/src/xgw/parsers/sbjson.py
2b101e2b54d014d8161a5888cb697156c2b1b67a825dd3a65f2b4feb2a53a01c  candidate/src/xgw/parsers/xray_json.py
4199e8fba534c0307568e55ba0b6948b72716debb72adc852785f7d9fe893006  candidate/src/xgw/paths.py
e3b7ca93497e16c2db72b73935aa0dec1586f41bc46ed82c4937cfa41972c826  candidate/src/xgw/uninstall.py
58ad8c7c33fc5430bd636cf6a38fb21aa72a363b8eda0398359b899cd2cffe8c  candidate/src/xgw/watch/status.py
b5bbefdc9972e2ba6a907115be0cfb6dc332c969734a705cad597a2f0cfd8c86  candidate/tests/test_appapi.py
71705b3fc4cf2db170ebc5287b66742439f208d8ed852c80e2b38eb0a2365681  candidate/tests/test_applier.py
62805bcde03ae18d88d0657833e5e8d626dc7b3ba50c3718aac311e77d382645  candidate/tests/test_daemon.py
e7e99e30dad400d1988135454438da810d2994bd28d7b85f03cd845939314108  candidate/tests/test_diff.py
6016fee1a4f8960242b7cd31ee7dc0af5b467aad4cbe72f611c31f9e7c93eaa5  candidate/tests/test_engine.py
ca7e15f09aeef0401e3a297584e37bae987a814fb27487b7cb467b8ff446d50a  candidate/tests/test_generator.py
db1166665d09bfc00d90196f0702f43bf00191ff5abb1e4cd488dd69a400143c  candidate/tests/test_install.py
dd2f5c2d63cf3a3efc3b89ef09bb015d3faec011ff5937a5f6966aaac44e14c3  candidate/tests/test_ops.py
cb54965173790217953f71bf4002d1f8d05387a7a4d6cd07eb274d25fffd9729  candidate/tests/test_parsers.py
38d2e63a5be30dc054487e518e1dba2f25706980f2aa40c9a92a48903d2c15b3  candidate/tests/test_singbox_generations.py
4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  candidate/docs/helpers/noble_qt_environment.sh
51cfeaee04f877c145e018fd1e6472f895cb11e47a7da83edf39319e73f61534  candidate/docs/helpers/release_ci_summary.py
90f08c7de822cfcaf96e333935359524d2d2981ae74cf42d334117314f823f30  candidate/tests/run_unit_ci.sh
f30a23659e2aeebd19d0a7dfc0cf618731d66835f76b613c0184673fd3a47e72  candidate/tests/test_panel_reads_web.cjs
b50bfae43476d2b9fc8f5ec99eeaf01d95293a6793df60796b273bf5d09fa7e8  candidate/tests/test_zapret2_web_refresh.cjs
bea981f365c5b51911f92afe82b1e67c0d083f28c2c2dfad738634811b3ca462  candidate/pyproject.toml
47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  candidate/tests/conftest.py
48e61f9897ac7a162f1a4bdfd94a7a71cdf778cb78ebef38f0c698beb797a327  candidate/tests/fixtures/golden/full_config.json
158be42049460ad43b03b54616b31ff0557db49b296089e0a77a5bd554c71adb  candidate/tests/test_xray_restart_sections.py
4ca173ff15c71194d62b21f85dabd8db64a36d8dc9627a1fdab3174606edcef9  candidate/tests/test_tspu.py
c4ea4d8585c95e05297fed2884a539b5619ac3d99c675de910d895800a0b3e5f  candidate/src/xgw/generator/validate.py
798b108ecc9a25f457bf5d3bb55f36186a42cb7eee363c3120202b17a8e3504e  candidate/src/xgw/fetch.py
35335f38512b6ff5566be3ded04855937e3074bf0c709cd8a153c860562373af  candidate/src/xgw/apply/singbox_process.py
f2a6bd8aee348026d90c7e6e1ee68d04692faf0b1867f0ec6ef5560b139a60d4  candidate/src/xgw/watch/states.py
64211149b5c18588ed7ac35880afdacd33e55ab05fd858a73d951a9ff5cdf777  candidate/src/xgw/store.py
7a10d865c44bcc098a2f4ad3be3969b31389d139b659ee9d310a65736fdb82df  candidate/src/xgw/parsers/convert.py
cb5f8d75b0158c9ccac28c34cd685bd599a863338f70a8cda132b78ce17f0611  parent/src/xgw/apply/applier.py
5fd6f6fcf0ac2d59b57f09d4efd74842ddd4b36b17213724ae8b7bb462ef17a9  parent/src/xgw/apply/singbox_generation.py
51c6d187d19488a0f7b83ea210d08e2774fcf2f7ba82c71e30bf7ec88c2474e2  parent/src/xgw/daemon.py
2694956720622488789da40e699127b0c237103774f3662afd319190b8c6f704  parent/src/xgw/engine.py
7bec2135fa465a6fe5725904af83b73ec96b6163832f858f0181814ae435454c  parent/src/xgw/generator/builder.py
94c08a1a6987d53a91412f37873bf9c76b76a565f6c647edfbc518ad8b185065  parent/src/xgw/generator/diff.py
2576c269f36bfa239a4d568aee14d5c8dfbf0c05d4f793b6f32b5aa1736771f1  parent/src/xgw/generator/phone.py
c1b7a451d3cb62d5602a3153d3e4cdb6f2ab7ea10539d5fd20970a0967ba5654  parent/src/xgw/logs.py
c74f5d5e702764dbb5f8d44176ae23e647b6595d04e99d44118ca1c64d319632  parent/src/xgw/parsers/common.py
9cccc26800fd7f5993aba8a945e1c8794fd2734217b1f91ef14e6913d614e512  parent/src/xgw/parsers/sbjson.py
7d1c84d3f484050bf3f51ec04bf3b0a682c710210857cbe70f8f5b19ebcc579a  parent/src/xgw/parsers/xray_json.py
228a56d4a4e02f210be7fc0d1243bb3f288a2c2c2de7fb4b28cc0c0668dd5939  parent/src/xgw/paths.py
50af4b4c230591621af9b3c74e200c30283a233ae7d54fbba5edca1d891cb465  parent/src/xgw/uninstall.py
670c3f696146c6c2759c959f846b5432d712a97b297d20aa3459bcf3cc87351f  parent/src/xgw/watch/status.py
06e3940e07d48857d80815936e78246ac0aae7f233552c0726d8bd43e60649ce  parent/tests/test_appapi.py
eb8447c659c3f303cf2889da16698d6739fe4d92ec6b9a83238db99a9b770b9e  parent/tests/test_applier.py
3a38e11802c222784a3fb8ca0820457ad81e7c37abdd704e768af97f013ce356  parent/tests/test_daemon.py
fb42d92713c8589a53187a72f95ae907ccd7b3f09abc53e2de7496ea84445610  parent/tests/test_diff.py
50e1117a1cad4aeaba2e74013246fe9964b5cff6f154461be3026b66c10adf22  parent/tests/test_engine.py
67a3bf7e5ed309c7f95bc6cf784f9bb9f8a96a3666f302502ee42870850ebdb2  parent/tests/test_generator.py
a73618cc2125245a8f455fd9ad137daacc46325ba8cbf9703d160b71336304d6  parent/tests/test_install.py
96356efe8e2a763afe5076ee2d9d7a07b27950c8775adbf21c4adf479fad42f3  parent/tests/test_ops.py
f06dd1f3bf609d6589341812db48d3fb5d01c42861b10a90c14190b7bded08ee  parent/tests/test_parsers.py
3d16ed9142e149ca6cffc46dcf7e2980c64168b6134ba1fea473194edc3f9d0c  parent/tests/test_singbox_generations.py
cf5a6d75db8af7b3609a8c5b7d2cccee0ff8573ec58155731bf93b9d9ff13eaa  parent/docs/plans/MECHANISMS-2026-12-31.md
24b87fcf35fb86e6296e804e4f5e10cc8bd059a5c8b88270f49fe079798dad5d  parent/docs/handoff/NEXT_STEP.md
0b353ae3cb5191a43cd346c0ccb4faf17001e6c4fdd974a60de8362c11c7baf4  parent/docs/plans/ROADMAP.md
cc6734969c402791109661e2a030eb6b57f53945f1cbfd0312559ea17512aa06  parent/docs/plans/STATUS-INDEX.md
b8ad87b0260cbe8f9dd0e89f145fe0174e9962529f92a82de5231d5cb2eb70f4  previous-report/docs/reports/p1-subscription-visibility-no-links-2026-12-31-58b32813.md
b16a83672877a620b2f654c4aec5d2ea676890afeba7ecafb71859351c949997  previous-report/docs/reports/p1-subscription-visibility-no-links-2026-12-31-58b32813.json
c3b6b60c591efb760a589be1187bf6591c55deb2a6ed024dea2c7bbaea2c0aa3  previous-task/docs/handoff/P1-SUBSCRIPTION-VISIBILITY-NO-LINKS-THINKCENTRE-2026-12-31.md
60349f4ec4c7615822da0687f658a245d2e9e65aca9570699f2094244f6bd1b7  previous-task/docs/handoff/artifacts/xgw-p1-subscription-visibility-no-links.bundle
SOURCES
cat >"$input/inputs.sha256" <<'INPUTS'
ca6e77ae0cdda744b02b2635515ad951f7713413ab73740d1d8a63781f5473d3  candidate.tar
31024f5308ef8a888e1ef1acb76251c3affb5127f8397819953b1d3343511dbd  parent.tar
7e37b92b980366fd36b5f7b68cf6b535ac11e1a1a6c2a4c07e8510f46dad8ada  files
e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d  xray
283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4  geoip.dat
daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7  geosite.dat
INPUTS
printf '%s  %s\n' d576cedb22591e6a6875b48b2d16068ab5da76d47e8f60989655726ad4c2419c "$input/sources.sha256" \
    ecd94f06cb3dd0658d52ef9cf0eddeab84c2a42731b5a03cac8cd6af8d5e5e9d "$input/inputs.sha256" | sha256sum --strict -c -
test "$(wc -l <"$input/sources.sha256")" = 72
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

Скопируйте в input три ранее проверенных файла `xray`, `geoip.dat` и `geosite.dat` из локального набора для VM. Сверьте шесть входов командой `(cd "$input" && sha256sum --strict -c inputs.sha256)`. При отсутствии Xray или его ресурсов передайте только три Git-входа. Сверьте их командой `(cd "$input" && head -n 3 inputs.sha256 | sha256sum --strict -c -)` и пометьте XRAY как BLOCKED. При любом расхождении SHA остановитесь. Передайте входы и обе ведомости через носитель только для чтения. Отдельный пустой носитель для результатов. На хосте ничего из архива не исполняйте. Запишите SHA образа до запуска, состояние сетевых устройств и UTC.

## C. Изолированные проверки

Задайте XGW_INPUT_DIR и XGW_RESULT_DIR по точкам монтирования. Сохраните коды возврата каждой фазы. Не используйте исходники из другого checkout. При блокировке XRAY выполните остальные проверки. В фазах LINT и WEB отсутствие инструмента в готовой VM означает BLOCKED. Если отсутствует часть зависимостей общего набора, выполните доступные целевые проверки. Никаких загрузок.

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
out="$XGW_RESULT_DIR/p0-a31-wave1-2026-12-31-c0c2a53c"
mkdir -m 700 "$out" "$pin"/{candidate,parent,home,tmp,runtime,assets}
input=$XGW_INPUT_DIR
test_py="$HOME/dns-env/bin/python"
[[ -x "$test_py" ]]
printf '%s  %s\n' d576cedb22591e6a6875b48b2d16068ab5da76d47e8f60989655726ad4c2419c "$input/sources.sha256" \
    ecd94f06cb3dd0658d52ef9cf0eddeab84c2a42731b5a03cac8cd6af8d5e5e9d "$input/inputs.sha256" | sha256sum --strict -c -
(cd "$input" && head -n 3 inputs.sha256 | sha256sum --strict -c -)
tar -xf "$input/candidate.tar" -C "$pin/candidate"
tar -xf "$input/parent.tar" -C "$pin/parent"
(cd "$pin" && head -n 68 "$input/sources.sha256" | sha256sum --strict -c -)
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
phase LINT ruff check src vpn_ui tests
phase WEB_READS node tests/test_panel_reads_web.cjs
phase WEB_REFRESH node tests/test_zapret2_web_refresh.cjs
phase FOCUS "$test_py" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --junitxml="$out/focus.xml" --basetemp="$pin/pytest-focus" \
    tests/test_appapi.py::test_phone_config_filters_gateway_only_balancers \
    tests/test_appapi.py::test_phone_config_is_the_gateway_set_for_a_tun_inbound \
    tests/test_daemon.py::test_alternate_host_resets_failure_streak_at_threshold \
    tests/test_tspu.py::test_probe_target_state_only_when_every_host_is_down \
    tests/test_daemon.py::test_fetch_can_start_again_after_thread_failure \
    tests/test_daemon.py::test_build_keeps_request_after_thread_failure \
    tests/test_daemon.py::test_failed_generation_finish_requeues_request_once \
    tests/test_daemon.py::test_deferred_dns_waits_for_window_and_core_update \
    tests/test_singbox_generations.py::test_crash_after_api_commit_is_finished_on_next_step \
    tests/test_parsers.py::test_bad_vmess_alter_id_skips_only_one_node \
    tests/test_parsers.py::test_excessive_json_depth_is_a_subscription_error \
    tests/test_parsers.py::test_json_array_preserves_valid_configs_after_bad_items \
    tests/test_engine.py::test_subscription_drops_chain_with_private_hop_but_keeps_freedom \
    tests/test_generator.py::test_subscription_rejects_nonpublic_service_addresses \
    tests/test_generator.py::test_private_manual_server_and_public_subscription \
    tests/test_ops.py::test_log_export_masks_errors_and_opens_state_read_only \
    tests/test_ops.py::test_log_export_contains_no_secrets \
    tests/test_install.py::test_uninstall_reports_directory_removal_failure_and_allows_retry \
    tests/test_install.py::test_uninstall_reports_launcher_removal_failure_after_code_cleanup \
    tests/test_diff.py::test_shared_dialers_are_added_before_clients_and_removed_last \
    tests/test_applier.py::test_nfqws2_dialer_is_applied_and_removed_via_api \
    tests/test_applier.py::test_deferred_hosts_use_latest_config_once_at_restart_window \
    tests/test_applier.py::test_deferred_hosts_never_overwrite_another_apply
if [[ -f "$input/xray" && -f "$input/geoip.dat" && -f "$input/geosite.dat" ]]; then
    (cd "$input" && sha256sum --strict -c inputs.sha256)
    cp "$input"/{xray,geoip.dat,geosite.dat} "$pin/assets/"
    chmod 700 "$pin/assets/xray"
    (cd "$pin/assets" && tail -n 3 "$input/inputs.sha256" | sha256sum --strict -c -)
    phase XRAY env XGW_XRAY_BIN="$pin/assets/xray" XRAY_LOCATION_ASSET="$pin/assets" \
        "$test_py" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
        --junitxml="$out/xray.xml" --basetemp="$pin/pytest-xray" \
        tests/test_appapi.py::test_phone_config_passes_live_xray_test
else
    printf '%s\n' XRAY=BLOCKED >>"$out/phases"
fi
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

## D. Критерии

| ID | Подтверждение в VM |
|---|---|
| A31-P0.1 | В телефоне остаются правила для auto и известных выходов. При добавленных youtube и pool получен тот же конфиг, исходные данные сохранены. XRAY проверяет оба варианта через `xray run -test` на синтетическом конфиге. Нужен один прошедший тест без пропуска, с двумя успешными вызовами ядра. |
| A31-P0.2 | На пороге отказов при доступном запасном хосте e2e_ok=true, оба счётчика равны нулю, все участники неизвестны. HEALTHY, без ALL_DEAD. Проверить также прежний сценарий полного отказа в test_tspu.py. |
| A31-P0.3 | Ошибка запуска потока освобождает слот опроса или сборки, повтор сохраняет заявку. После ошибки finish повторная сборка вызывает продолжение один раз. В uncertain только совпавшие PID, время старта и идентичность разрешают активацию. Для другой пары, отсутствующего процесса или ошибки идентичности оба поколения сохранены. |
| A31-P0.4 | Повреждённые VMess и элементы массива пропускаются отдельно, чрезмерная вложенность даёт ParseError. Внешние локальные, link-local и CGNAT-адреса исключены, включая звено цепочки. Ручной локальный сервер, публичные адреса и штатный мост sing-box сохранены. |
| A31-P0.5 | В трёх ошибочных записях экспорта нет маркера секрета, БД открыта read_only. Временная установка после отказа при удалении opt, launcher или var сохраняет журнал. Повтор завершается, пользователь удаляется однократно. |
| A31-P1.1 | Добавление, замена и снятие nfqws2-* и FINALMASK идут через API в правильном порядке. Отложенные dns.hosts переживают смену маршрутов. В окне происходит один перезапуск с последним конфигом. При конкурентной записи, pending, dirty и обновлении ядра перезапуск отложен. Секции, требующие перезапуска, сохраняют прежнее поведение. |

FOCUS ожидает 42 уникальных случая без ошибок, пропусков и отказов. Сравните ключи JUnit с указанными узлами и параметрами. Для UNIT используйте фактические результаты всех групп, включая test_xray_restart_sections.py. Отдельно укажите пропущенные сценарии и причины. Не суммируйте повторные проверки FOCUS, XRAY и UNIT. При неуспехе сохраните обезличенный ключ и первый существенный факт, без исправления кода и перезапуска исходного задания.

## E. Отчёт и завершение

Остановите VM и подтвердите выключение. Сверьте SHA256SUMS после переноса. Публикуйте только пару `docs/reports/p0-a31-wave1-2026-12-31-c0c2a53c.md` и `docs/reports/p0-a31-wave1-2026-12-31-c0c2a53c.json` одним коммитом с `[skip ci]` в docs/thinkcentre-updates, без force. Запишите UTC начала и конца, job_id, task_sha, task_sha256, candidate_sha, parent, target, bundle_ref, bundle_sha256, docs_head, previous_report, результат PIN, SOURCES, INPUTS, ENVIRONMENT, LINT, WEB_READS, WEB_REFRESH, FOCUS, XRAY, UNIT, SUMMARY, CONTRACT, SHUTDOWN и OVERALL. В JSON дайте полные SHA-256 в `inputs.files` по шести именам входов, `inputs.sources_sha256`, `inputs.inputs_sha256` и `artifact_hashes` для всех выходов и SHA256SUMS. Включите число проверок, отчёт по каждому из шести ID, версию Xray и два результата проверки, версии ruff и Node, исходы групп, пропуски и покрытие. Для отсутствующих значений ставьте null. Сведите оба формата к одному решению. PASS только при выполнении всех критериев. FAIL для воспроизводимого дефекта, BLOCKED для отсутствующей предпосылки. При обрыве укажите последнюю завершённую фазу и причину. Не публикуйте сырые журналы, JUnit, конфиги, IP, пути пользователя и секреты.

Зафиксируйте DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false. Установку R6 и переход на другой кандидат согласовывают отдельно.
