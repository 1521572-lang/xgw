# ThinkCentre · P1 · Видимость двух подписок в Qt без отдельных ссылок на R2 и R6

**Flash · задание `p1-subscription-visibility-no-links-2026-12-31-58b32813` · 31 декабря 2026 года.**

[На R2](https://github.com/1521572-lang/xgw/blob/3cd394fe706e79030e67fa01e20842ef753aeca1/docs/reports/p1-gui-subscription-visibility-2026-12-29-cbe58946.md) в управлении видны две активные подписки с непустыми каталогами и одна убранная запись. В основном списке виден один раздел. Вкладка, фильтр и число свежих ответов каждой подписки неизвестны. Воспроизведите это сочетание на синтетических данных. Установите, когда один раздел виден во встроенном интерфейсе, а когда одна подпись видна на закрытом переключателе основного окна. Сравните с [архивом R6](https://github.com/1521572-lang/xgw/blob/530c3f12c3231c290a79ac1d65f3bfdbffa5330a/docs/reports/p1-subscription-r6-transfer-2026-12-31-12befc2e.md). [Предыдущая проверка](https://github.com/1521572-lang/xgw/blob/94eb43fd2bfce5a5a57ab02dfb5994aea129e30a/docs/reports/p1-subscription-r6-window-2026-12-31-bbdcb44e.md) прошла 661/661. Она касалась условий обновления и копии. Поставка R6 совпадает с родителем.

**Причина повтора.** В [отчёте Flash](https://github.com/1521572-lang/xgw/blob/52d08e492d38189a3232866c3cf9ab7aa3ee8084/docs/reports/p1-subscription-visibility-2026-12-31-240581e5.md) все шесть новых случаев остановились на «Все» в обоих режимах и версиях. Общая фикстура Rig по умолчанию содержит отдельную ссылку. Панель добавляла источник manual, хотя для него в синтетическом каталоге нет строк. Для этого сравнения удалена отдельная ссылка только в конфигурации тестового экземпляра. Проверьте отсутствие links и точный список двух источников. В остальных 44 случаях фикстура прежняя. Не изменяйте код поставки. Сравните результаты с четырьмя прежними XML, если они сохранены. На R2 при нулевом отклике второй подписки уже наблюдалась одна группа в «Отвечают», на R6 две. В предыдущем проходе поиск, раскрытие и выбор не были измерены.

**Границы.** Только Flash. На ThinkCentre разрешены Git, сверка SHA, временные файлы для переноса в VM и обратно, управление VM. Проверки в новой Ubuntu 24.04 amd64 обычным пользователем, без сети с подготовки, без sudo, только синтетические данные. Используйте два независимых временных префикса внутри гостя. Не открывайте рабочее окно шлюза, не обращайтесь к подпискам, службам, конфигурации, БД или журналам хоста. Не запускайте CI, сборку, установку на шлюз, слияние или выпуск. Для работы с реальным шлюзом нужно отдельное решение владельца.

В каждом случае передайте один снимок панели в обе версии интерфейса внутри проверяемого архива. Первая подписка содержит 125 строк, из них 0 или 110 мобильных. Вторая содержит одну обычную строку. У первой 15 свежих ответов, у второй один свежий, один устаревший или ни одного измерения. Убранная запись отдельная. В двух вариантах интерфейса измеряйте количество видимых групп, подписей закрытого переключателя и доступных источников. Убедитесь, что после выбора второй подписки показывается одна строка в «Все» даже при нуле ответов. Мобильные записи отключены для VPN. Проверьте ввод с клавиатуры, смену фильтра, поиск и очистку поиска. Запросов POST быть не должно.

| Привязка | Значение |
|---|---|
| Кандидат проверки | `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| Родитель | `240581e5d97cb537fb58252047ce863539d0061a` |
| Ref | `refs/heads/codex/subscription-visibility-no-links-20261231` |
| SHA-256 бандла | `60349f4ec4c7615822da0687f658a245d2e9e65aca9570699f2094244f6bd1b7` |
| candidate.tar | `fcc937e64cea61567e32189eb8c8418dba65d0af7cf7537b19f806c99d2ba8cd` |
| parent.tar | `2bef265fd1b2121f61b7af1ed7e2580371de5053da235f47335bd8b2ebc4601f` |
| files | `c52e6480922cb6a56cc60149a780c299048f2b18a30474d0cd497c88446a6f38` |
| R2 · 2 231 692 байта | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| R6 · 2 233 108 байт | `4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48` |
| Sidecar R6 | `5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849` |
| test_subscription_pipeline.py · родитель | `f435f001d78fce06aa06d59c28b9282a126b5839eba61633308ab735004eabb5` |
| test_subscription_pipeline.py · кандидат | `d3168e59f7f9d3fa591f4b6cda0485fbc256398f3b131cfacee3df7a627b2f26` |
| release_subscription_prefix.py | `a82e82d6fafc4073599519345b60843a559b09fbf9e4556b59232038fefce52d` |
| Список девяти модулей R2 | `16b564136bd3702506810c8f9029a3c2398954e405fd95318284414b9bdff608` |
| Список девяти модулей R6 | `8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56` |
| Отчёт предыдущего сравнения | `52d08e492d38189a3232866c3cf9ab7aa3ee8084` |
| MD | `2624bb9a55455e06256486a5085defdeccc4b6accc30ff34100dc60feb2e307c` |
| JSON | `1f6980d61850d771e047ccd48b08c508022b8f443c9b707d1933f1f00cd9ded9` |
| Отчёт о передаче R6 | `530c3f12c3231c290a79ac1d65f3bfdbffa5330a` |
| OFFSCREEN.xml | `739b78d805a195854c2e1a2c6f80c25d7bd15d1102cbd251873a8e7b4b51c8eb` |
| X11.xml | `33acbb38bdc0507688f5f1d1a2b42e64027d9e6e296ffb9092533715625af44a` |
| XML с отказами · R2-OFFSCREEN | `7832f46336a07595560d6603c869a396c402a06c192e4650c1bd1d4c9520a8a5` |
| XML с отказами · R2-X11 | `2513ec20f64257312a57b8300c9d105a788722cea6036d679f963872e1b9ef88` |
| XML с отказами · R6-OFFSCREEN | `607bf91e1caf28fd11e86c535dc1ac3969a83c27ceadad6b89d5a1f24892e667` |
| XML с отказами · R6-X11 | `9cefa4cfa5578558522fbe879bb70e1a62acdc7b8e58f879b657f355191b4901` |
| Исходное наблюдение о двух подписках | `3cd394fe706e79030e67fa01e20842ef753aeca1` |

## A. Привязка в полной копии Git

Укажите TASK_SHA и TASK_SHA256 из NEXT_STEP. Запишите UTC старта. При нарушении привязки остановитесь и оформите отчёт. Выполните блок в одной сессии Bash.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && $TASK_SHA =~ ^[a-f0-9]{40}$ && $TASK_SHA256 =~ ^[a-f0-9]{64}$ ]]
task=$TASK_SHA
code=58b3281389036fa42a25a8b5f7aa589df1578e8a
parent=240581e5d97cb537fb58252047ce863539d0061a
source_r2=cf36f302f41e354e34f79e7bc19fec073bdd0abf
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
ref=refs/heads/codex/subscription-visibility-no-links-20261231
card=docs/handoff/P1-SUBSCRIPTION-VISIBILITY-NO-LINKS-THINKCENTRE-2026-12-31.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-visibility-no-links.bundle
pin=$(mktemp -d /var/tmp/xgw-subscription-visibility-no-links.XXXXXXXX)
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" 7edb9312eaac94a3d4db1d19305714eceef94e13 3cd394fe706e79030e67fa01e20842ef753aeca1 fe1e1e72bee8b0c13628891ed0fefea42e396e24 530c3f12c3231c290a79ac1d65f3bfdbffa5330a "$code" "$parent" "$target" "64192ac2ea8c403872dfead09a3b854fb23ca4f9" "d922e198b1f341eff357be49e0a46b0bc986be4d" \
    refs/heads/docs/thinkcentre-updates:refs/remotes/origin/docs/thinkcentre-updates
docs=$(git rev-parse refs/remotes/origin/docs/thinkcentre-updates)
git merge-base --is-ancestor "$task" "$docs"
git show "$docs:docs/handoff/NEXT_STEP.md" >"$pin/next"
grep -Fq 'p1-subscription-visibility-no-links-2026-12-31-58b32813' "$pin/next"
grep -Fq "$task" "$pin/next"
grep -Fq "$TASK_SHA256" "$pin/next"
test -z "$(git ls-tree -r --name-only "$docs" -- docs/reports/p1-subscription-visibility-no-links-2026-12-31-58b32813.{md,json})"
test "$(git rev-parse "$task^")" = 52d08e492d38189a3232866c3cf9ab7aa3ee8084
test "$(git rev-parse "$task^^")" = ad495066dc9f75ea5780e54053df6a5398560766
test "$(git rev-parse "$task^^^")" = c5fc20f1ae8c19e14112e9516522891d37f1d0fb
for item in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$item")" = "$task"
done
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
git show "$task:$bundle" | sha256sum | grep -Fx '60349f4ec4c7615822da0687f658a245d2e9e65aca9570699f2094244f6bd1b7  -'
git -c http.version=HTTP/1.1 ls-remote --heads origin "$ref" 'refs/heads/codex/subscription-visibility-20261231' refs/heads/main \
    refs/heads/integration/proton-ui-20261211 >"$pin/heads"
grep -Fx "$(printf '%s\t%s' "$code" "$ref")" "$pin/heads"
grep -Fx "$(printf '%s\t%s' "$parent" 'refs/heads/codex/subscription-visibility-20261231')" "$pin/heads"
for branch in main integration/proton-ui-20261211; do
    grep -Fx "$(printf '%s\trefs/heads/%s' "$target" "$branch")" "$pin/heads"
done
git show "c5fc20f1ae8c19e14112e9516522891d37f1d0fb:docs/handoff/P1-SUBSCRIPTION-VISIBILITY-THINKCENTRE-2026-12-31.md" | sha256sum | grep -Fx '7bc37e067eb5ad12fe15f6909b3cdea024a221b62fb0c9f2154eefc74f7f2ed0  -'
git show "c5fc20f1ae8c19e14112e9516522891d37f1d0fb:docs/handoff/artifacts/xgw-p1-subscription-visibility.bundle" | sha256sum | grep -Fx '960feadd7bdd80549f0d13abb222aeff7ec3781f08a2f65287dd4805f7cfc35e  -'
git show "52d08e492d38189a3232866c3cf9ab7aa3ee8084:docs/reports/p1-subscription-visibility-2026-12-31-240581e5.md" | sha256sum | grep -Fx '2624bb9a55455e06256486a5085defdeccc4b6accc30ff34100dc60feb2e307c  -'
git show "52d08e492d38189a3232866c3cf9ab7aa3ee8084:docs/reports/p1-subscription-visibility-2026-12-31-240581e5.json" | sha256sum | grep -Fx '1f6980d61850d771e047ccd48b08c508022b8f443c9b707d1933f1f00cd9ded9  -'
git show "6a36bd74f6cf552eb4e30de2109cafbdaba1e5b6:docs/handoff/P1-SUBSCRIPTION-R6-WINDOW-THINKCENTRE-2026-12-31.md" | sha256sum | grep -Fx '723d63f679e4284d036a82d1b01d9c7eec142e426cd11a9c730442def6d3ef41  -'
git show "6a36bd74f6cf552eb4e30de2109cafbdaba1e5b6:docs/handoff/artifacts/xgw-p1-subscription-r6-window.bundle" | sha256sum | grep -Fx '7554efe21a9535d749574491a1a59f022acb0d96a68c9cc8b04d42b0fd04a0d1  -'
git show "94eb43fd2bfce5a5a57ab02dfb5994aea129e30a:docs/reports/p1-subscription-r6-window-2026-12-31-bbdcb44e.md" | sha256sum | grep -Fx '0e48e7e2e8f6f5de80a55244fa63d9efbf63b53ac74bf886167d793009432237  -'
git show "94eb43fd2bfce5a5a57ab02dfb5994aea129e30a:docs/reports/p1-subscription-r6-window-2026-12-31-bbdcb44e.json" | sha256sum | grep -Fx 'fc9efad232a1b6e1eab98ad3b9cb468c4ef30f2c067df039833f7fda5d650a08  -'
git show "fe1e1e72bee8b0c13628891ed0fefea42e396e24:docs/handoff/P1-SUBSCRIPTION-R6-TRANSFER-THINKCENTRE-2026-12-31.md" | sha256sum | grep -Fx 'f8de3ee2298c83f333f2e270f0d27c6d17a5331ed91628a0d4fc8803ca4f17c8  -'
git show "fe1e1e72bee8b0c13628891ed0fefea42e396e24:docs/handoff/artifacts/xgw-p1-subscription-r6-transfer.bundle" | sha256sum | grep -Fx '76058e566dbdb57eae9bc3f92cc6933763eec4cdad9e1434c785a552c16c796b  -'
git show "530c3f12c3231c290a79ac1d65f3bfdbffa5330a:docs/reports/p1-subscription-r6-transfer-2026-12-31-12befc2e.md" | sha256sum | grep -Fx '5e6bf9c8c44d04b10d7def634bc5284a82a91975fe8a1bfef99bb19995fd89fe  -'
git show "530c3f12c3231c290a79ac1d65f3bfdbffa5330a:docs/reports/p1-subscription-r6-transfer-2026-12-31-12befc2e.json" | sha256sum | grep -Fx '4ad8403a67e894f5953e9a37c0b0ad3d8ca81eadac5051028dbb2547315c7ddb  -'
git show "3cd394fe706e79030e67fa01e20842ef753aeca1:docs/reports/p1-gui-subscription-visibility-2026-12-29-cbe58946.md" | sha256sum | grep -Fx '89acbab825bbf077d5a8637988004ae22513380666592d8ead06a94fddb76815  -'
git show "3cd394fe706e79030e67fa01e20842ef753aeca1:docs/reports/p1-gui-subscription-visibility-2026-12-29-cbe58946.json" | sha256sum | grep -Fx '71a35197a2f82914bd36811b6a322d107fd7711877044996a0e2f89d7bc3f737  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:tests/test_subscription_pipeline.py" | sha256sum | grep -Fx 'd3168e59f7f9d3fa591f4b6cda0485fbc256398f3b131cfacee3df7a627b2f26  -'
git show "240581e5d97cb537fb58252047ce863539d0061a:tests/test_subscription_pipeline.py" | sha256sum | grep -Fx 'f435f001d78fce06aa06d59c28b9282a126b5839eba61633308ab735004eabb5  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:tests/test_vpn_ui_dashboard.py" | sha256sum | grep -Fx 'fbdf80674ea14e675ec6afedb59c52ca89ceb821e8c86d2c076884700d81d62b  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:tests/test_panel.py" | sha256sum | grep -Fx 'f916265200adc9f0ca0c02c43687cf5ee4b777e81125962b55d4afddfc2c1ef3  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:docs/helpers/release_subscription_prefix.py" | sha256sum | grep -Fx 'a82e82d6fafc4073599519345b60843a559b09fbf9e4556b59232038fefce52d  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:docs/helpers/release_archive_delta.py" | sha256sum | grep -Fx '4d9c61cddc2ec144dd66301a19348a69d7f98a87e71aaa749e38893687b2a867  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:docs/helpers/acceptance_test_gate.py" | sha256sum | grep -Fx 'd1d42efb4758c2aa1f2531bc99a958d79495860d466595f80a0397f7b139a26f  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:docs/helpers/install_code_readiness.py" | sha256sum | grep -Fx '513b9879159c87a17cabf4db9de262b8abe57136979797863324b89923f05d2f  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:docs/helpers/noble_qt_environment.sh" | sha256sum | grep -Fx '4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:docs/helpers/release_handoff_bundle.py" | sha256sum | grep -Fx '644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:docs/helpers/gui_dashboard_prefix.py" | sha256sum | grep -Fx 'baa2f230938ca99cc4a35131ea7b767def0a5adb2b64775430cb97f2226a69c1  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:tests/conftest.py" | sha256sum | grep -Fx '47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:tests/fixtures/gui/state-work.json" | sha256sum | grep -Fx '3164a37896c09f8dada19f13d3b65a53045d650d28a7606f5d6e50f0926e2a0b  -'
git show "cf36f302f41e354e34f79e7bc19fec073bdd0abf:src/xgw/model.py" | sha256sum | grep -Fx 'f0a7d6d452f8ff8d064f478afa8b2e96071317c5213363e568a7effe262e5a9c  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:src/xgw/model.py" | sha256sum | grep -Fx 'f0a7d6d452f8ff8d064f478afa8b2e96071317c5213363e568a7effe262e5a9c  -'
git show "cf36f302f41e354e34f79e7bc19fec073bdd0abf:src/xgw/watch/panel.py" | sha256sum | grep -Fx '957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:src/xgw/watch/panel.py" | sha256sum | grep -Fx '2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d  -'
git show "cf36f302f41e354e34f79e7bc19fec073bdd0abf:src/xgw/gui/listing.py" | sha256sum | grep -Fx '1e915c468ef87c68c365a79348df628878769e94f07073c1b723e7cc9fbf2489  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:src/xgw/gui/listing.py" | sha256sum | grep -Fx 'df40dc030503caa566f58224a031f2d76a7f254c4f63d70b86d32e6b63d85451  -'
git show "cf36f302f41e354e34f79e7bc19fec073bdd0abf:src/xgw/gui/pages.py" | sha256sum | grep -Fx '376f5f061278bad45482d3120a24b2ae3e5c08dad720da644caa16a8d10ed062  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:src/xgw/gui/pages.py" | sha256sum | grep -Fx 'd7cd319b8f4e5414c5966a7efbe11ac1bb24f90a633673b931d890a81c089e8f  -'
git show "cf36f302f41e354e34f79e7bc19fec073bdd0abf:src/xgw/watch/status.py" | sha256sum | grep -Fx '3bff8ae641e8e30749949fa75ecab22df4ebe21e478e5fcd459080649d465a68  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:src/xgw/watch/status.py" | sha256sum | grep -Fx '85b7aa26cb8229251051addc37a2bc4476a8637dee9b67f2a23a91fa49491beb  -'
git show "cf36f302f41e354e34f79e7bc19fec073bdd0abf:vpn_ui/xgw/backend.py" | sha256sum | grep -Fx '0c7cb7d27c2f0b8c0618870f328fc2651f24af384a0b158986093d1abcd1d2e3  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:vpn_ui/xgw/backend.py" | sha256sum | grep -Fx '203c79437b1ff052aa89f3924f6197cc95b79dc1e6870a835c38761579941937  -'
git show "cf36f302f41e354e34f79e7bc19fec073bdd0abf:vpn_ui/xgw/catalog.py" | sha256sum | grep -Fx 'e08e95e3b3a36314e483d0975382652605f9873014064183fd4147a9bb6b3f02  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:vpn_ui/xgw/catalog.py" | sha256sum | grep -Fx 'c87938a3214057c57acbefef13a0d155e411124328ff71d74041f6e8d2aff832  -'
git show "cf36f302f41e354e34f79e7bc19fec073bdd0abf:vpn_ui/xgw/overview.py" | sha256sum | grep -Fx '09bff76c5d086952739104787b1f6d87acb26f9d99f28ff0eec30602d1e49d41  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:vpn_ui/xgw/overview.py" | sha256sum | grep -Fx '81e544967db84a974b237addac0b9578be76783cb0bd43d3611d1628748c44b4  -'
git show "cf36f302f41e354e34f79e7bc19fec073bdd0abf:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx '0fa5c5ca2dbf8d7102f063f3e91aa1463c011d3162b12361408f9b676add8603  -'
git show "58b3281389036fa42a25a8b5f7aa589df1578e8a:vpn_ui/xgw/sidebar.py" | sha256sum | grep -Fx 'a835b2d5a06d90dd00cbc7e249a057a26afe5b6a370a5ef22a90465b5835bfcd  -'
git show "$code:docs/helpers/release_handoff_bundle.py" >"$pin/export.py"
printf '%s  %s\n' 644126c0e30c5d7eb91d5ff395ff505bf8c4d483da60d6703e9589feb9267613 "$pin/export.py" | sha256sum --strict -c -
export_current() {
    /usr/bin/python3 -I -B "$pin/export.py" --task "$task" --card "$card" \
        --card-sha256 "$TASK_SHA256" --bundle "$bundle" --bundle-sha256 60349f4ec4c7615822da0687f658a245d2e9e65aca9570699f2094244f6bd1b7 \
        --candidate "$code" --ref "$ref" --output "$pin/code.bundle"
}
export_current | tee "$pin/current.log"
grep -Fx "HANDOFF=PASS CANDIDATE=$code BUNDLE_SHA256=60349f4ec4c7615822da0687f658a245d2e9e65aca9570699f2094244f6bd1b7" "$pin/current.log"
git show "$task:$bundle" | cmp - "$pin/code.bundle"
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git rev-list --left-right --count "$target...$code")" = "$(printf '0\t140')"
test "$(git rev-list --left-right --count "$source_r2...$code")" = "$(printf '0\t80')"

count_row() {
    local label=$1 tip=$2 from_target from_r2
    from_target=$(git rev-list --left-right --count "$target...$tip")
    from_r2=$(git rev-list --left-right --count "$source_r2...$tip")
    test "$from_target" = "$(printf '0\t%s' "$3")"
    test "$from_r2" = "$(printf '0\t%s' "$4")"
    printf '%s %s %s %s\n' "$label" "$tip" "$3" "$4"
}
{
    count_row window bbdcb44eb1d9b9739c7afba3952cd729aea89d83 138 78
    count_row visibility "$parent" 139 79
    count_row no-links "$code" 140 80
} | tee "$pin/ancestry.txt"
printf '%s  %s\n' d1ae17cf0714a4cdd4b6f8bebd02ab3e73391b332aa4d65858c738b2a2cc9b43 "$pin/ancestry.txt" | sha256sum --strict -c -

ship=(README.md config.example.toml pyproject.toml src packaging vpn_ui third_party)
git diff --name-only "$parent" "$code" >"$pin/files"
test "$(cat "$pin/files")" = tests/test_subscription_pipeline.py
git diff --exit-code "$parent" "$code" -- "${ship[@]}"
git diff --name-only 64192ac2ea8c403872dfead09a3b854fb23ca4f9 "$code" -- "${ship[@]}" >"$pin/delta5"
test "$(cat "$pin/delta5")" = src/xgw/watch/panel.py
git diff --name-only "$source_r2" "$code" -- "${ship[@]}" >"$pin/delta"
test "$(cat "$pin/delta")" = "$(printf 'src/xgw/gui/listing.py\nsrc/xgw/gui/pages.py\nsrc/xgw/watch/panel.py\nsrc/xgw/watch/status.py\nvpn_ui/xgw/backend.py\nvpn_ui/xgw/catalog.py\nvpn_ui/xgw/overview.py\nvpn_ui/xgw/sidebar.py')"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
test "$(wc -l <"$pin/names")" -eq 39
git diff --exit-code "$parent" "$code" -- docs/helpers/install_code_readiness.py docs/helpers/install_code_runtime.py docs/helpers/noble_qt_environment.sh docs/helpers/release_handoff_bundle.py tests/test_vpn_ui_dashboard.py tests/test_panel.py tests/test_release_archive_gui.py docs/helpers/release_archive_gui.py tests/conftest.py tests/fixtures/gui/state-work.json docs/helpers/gui_dashboard_prefix.py docs/helpers/acceptance_test_gate.py vpn_ui/xgw/sidebar.py
git diff --exit-code "$parent" "$code" -- docs/helpers/release_subscription_prefix.py docs/helpers/release_native_audit.py docs/helpers/release_archive_delta.py
git -c tar.umask=0002 archive --format=tar -o "$pin/parent.tar" "$parent"
git -c tar.umask=0002 archive --format=tar -o "$pin/candidate.tar" "$code"
cd "$pin"
sha256sum --strict -c - <<'PINS'
60349f4ec4c7615822da0687f658a245d2e9e65aca9570699f2094244f6bd1b7  code.bundle
fcc937e64cea61567e32189eb8c8418dba65d0af7cf7537b19f806c99d2ba8cd  candidate.tar
2bef265fd1b2121f61b7af1ed7e2580371de5053da235f47335bd8b2ebc4601f  parent.tar
c52e6480922cb6a56cc60149a780c299048f2b18a30474d0cd497c88446a6f38  files
f1fcd3e3b21359ee7e47cf871f453edffed86be0ebc1d840b94f8c3a81cd2f22  delta
5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301  names
5d86c257c93a22be492db7a33aa10f77c56193d799d0318b73dd89b0d10c541f  delta5
PINS
~~~

Сверьте 45 источников, текущее ТЗ и бандл. delta сравнивает R2 и R6, delta5 сравнивает R5 и R6. Для ancestry.txt сохраните три строки в порядке window, visibility, no-links. Первое число после SHA относится к цели, второе к основе R2. Укажите полные значения и SHA-256 таблицы.

## B. Входы для VM

Возьмите архив R2, принятый при установке, и архив R6 с sidecar из каталога release-copy по отчёту о передаче. При отсутствии любого совпадающего входа зафиксируйте BLOCKED до загрузки VM. Входы проверяйте повторно после копирования. Подменять архивы или подставлять локальную сборку нельзя.

~~~bash
set -euo pipefail
umask 077
cd "$pin"
mkdir -m 700 input
install -m 0400 candidate.tar parent.tar delta5 delta names input/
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
copy_input "${XGW_R6_ARCHIVE:-}" r6.tar.gz 4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48
copy_input "${XGW_R6_SIDECAR:-}" r6.sha256 5d480635804d1d71f2fc13f88c40f1fca16755c04606bfa8f41d383575149849
if [[ -n ${PRIOR_OFFSCREEN:-} ]]; then
    copy_input "$PRIOR_OFFSCREEN" prior-OFFSCREEN.xml 739b78d805a195854c2e1a2c6f80c25d7bd15d1102cbd251873a8e7b4b51c8eb
fi
if [[ -n ${PRIOR_X11:-} ]]; then
    copy_input "$PRIOR_X11" prior-X11.xml 33acbb38bdc0507688f5f1d1a2b42e64027d9e6e296ffb9092533715625af44a
fi
test ! -e inputs.log
expected=8
if [[ -n ${FAILED_R2_OFFSCREEN:-} ]]; then
    copy_input "$FAILED_R2_OFFSCREEN" failed-R2-OFFSCREEN.xml 7832f46336a07595560d6603c869a396c402a06c192e4650c1bd1d4c9520a8a5
    ((expected+=1))
fi
if [[ -n ${FAILED_R2_X11:-} ]]; then
    copy_input "$FAILED_R2_X11" failed-R2-X11.xml 2513ec20f64257312a57b8300c9d105a788722cea6036d679f963872e1b9ef88
    ((expected+=1))
fi
if [[ -n ${FAILED_R6_OFFSCREEN:-} ]]; then
    copy_input "$FAILED_R6_OFFSCREEN" failed-R6-OFFSCREEN.xml 607bf91e1caf28fd11e86c535dc1ac3969a83c27ceadad6b89d5a1f24892e667
    ((expected+=1))
fi
if [[ -n ${FAILED_R6_X11:-} ]]; then
    copy_input "$FAILED_R6_X11" failed-R6-X11.xml 9cefa4cfa5578558522fbe879bb70e1a62acdc7b8e58f879b657f355191b4901
    ((expected+=1))
fi
if [[ -n ${PRIOR_OFFSCREEN:-} ]]; then ((expected+=1)); fi
if [[ -n ${PRIOR_X11:-} ]]; then ((expected+=1)); fi
test "$(find input -type f | wc -l)" -eq "$expected"
(cd input && LC_ALL=C sha256sum * >sources.sha256 && sha256sum --strict -c sources.sha256)
sha256sum input/sources.sha256
(cd input && awk 'NF != 2 {exit 1} {print $2, $1}' sources.sha256)
~~~

Входы передайте на носителе только для чтения. При наличии PRIOR_OFFSCREEN и PRIOR_X11 используйте одноимённые отчёты JUnit из `530c3f12c3231c290a79ac1d65f3bfdbffa5330a` (по 44 случая). Для каждого отсутствующего XML укажите NOT_AVAILABLE. При наличии четырёх XML из отчёта `52d08e492d38189a3232866c3cf9ab7aa3ee8084` задайте FAILED_R2_OFFSCREEN, FAILED_R2_X11, FAILED_R6_OFFSCREEN и FAILED_R6_X11. Для каждого отсутствующего XML укажите NOT_AVAILABLE. В sources.sha256 должно быть 8–14 строк. При недостающем обязательном входе оформите BLOCKED.

Используйте исходный готовый образ Qt SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b`, новый instance-id и одноразовый оверлей. Метод KVM, 4 vCPU, 4096 МБ, -nic none, без общих каталогов, отдельный диск для результатов. Сеть запрещена во всех фазах, включая подготовку. Не устанавливайте пакеты. Если образ или окружение отсутствуют, зафиксируйте ENVIRONMENT=BLOCKED. После штатного выключения проверьте код QEMU, qemu-img check, неизменность образа и совпадение перенесённых выходов с диском результатов.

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
pin=$(mktemp -d /var/tmp/xgw-subscription-visibility-no-links.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-subscription-visibility-no-links-2026-12-31-58b32813"
mkdir -m 700 "$out" "$pin"/{candidate,contract-home,contract-tmp,old,runtime}
ln -s "$XGW_INPUT_DIR" "$pin/input"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
printf '%s  %s\n' fcc937e64cea61567e32189eb8c8418dba65d0af7cf7537b19f806c99d2ba8cd "$pin/input/candidate.tar" | sha256sum --strict -c -
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
cd "$pin/candidate"
test_py="$HOME/dns-env/bin/python"
[[ "$test_py" = /* && -x "$test_py" ]]
bash docs/helpers/noble_qt_environment.sh "$test_py" >"$pin/environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$pin/environment.txt" | sha256sum --strict -c -
printf '%s\n' ENVIRONMENT=PASS
printf '%s  %s\n' 2bef265fd1b2121f61b7af1ed7e2580371de5053da235f47335bd8b2ebc4601f "$pin/input/parent.tar" | sha256sum --strict -c -
tar -xf "$pin/input/parent.tar" -C "$pin/old"
printf '%s  %s\n' f435f001d78fce06aa06d59c28b9282a126b5839eba61633308ab735004eabb5 "$pin/old/tests/test_subscription_pipeline.py" \
    d3168e59f7f9d3fa591f4b6cda0485fbc256398f3b131cfacee3df7a627b2f26 tests/test_subscription_pipeline.py \
    a82e82d6fafc4073599519345b60843a559b09fbf9e4556b59232038fefce52d docs/helpers/release_subscription_prefix.py | sha256sum --strict -c -
grep -Fq 'directory.panel.cfg.manual.links.clear()' tests/test_subscription_pipeline.py
grep -Fq 'assert state["links"] == [] and state["sources"] == names' tests/test_subscription_pipeline.py
test "$(stat -c %s "$pin/input/baseline.tar.gz")" = 2231692
test "$(stat -c %s "$pin/input/r6.tar.gz")" = 2233108
printf '%s  xgw-0.2.0-linux-x86_64-zapret2.tar.gz\n' 4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48 | cmp - "$pin/input/r6.sha256"
mapfile -t delta <"$pin/input/delta"
test "${#delta[@]}" = 8
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
    --previous "$pin/input/baseline.tar.gz" --previous-sha256 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e \
    --archive "$pin/input/r6.tar.gz" --sha256 4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48 \
    --source "$pin/candidate" "${delta[@]}" | tee "$pin/DELTA-R2-R6.log"
grep -Fx 'ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=8' "$pin/DELTA-R2-R6.log"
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
stage_release() {
    local version=$1 archive=$2 digest=$3
    timeout -k 15s 8m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$pin/contract-home" \
        TMPDIR="$pin/contract-tmp" XDG_RUNTIME_DIR="$pin/runtime" \
        "$test_py" -I -B -c "$setup" "$pin/candidate" "$archive" "$digest" "$pin/$version" \
        2>&1 | tee "$pin/stage-$version.log"
    grep -Fx PREFIX=PASS "$pin/stage-$version.log"
    grep -Fx 'MANIFEST=MATCH FILES=636' "$pin/stage-$version.log"
    for fixture in test_vpn_ui_dashboard.py test_panel.py test_subscription_pipeline.py; do
        cmp "$pin/candidate/tests/$fixture" "$pin/$version/checks/tests/$fixture"
    done
}
stage_release R2 "$pin/input/baseline.tar.gz" 2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e
stage_release R6 "$pin/input/r6.tar.gz" 4b76a9de1c9321341543797b9726a4ce1f80c0dff4240481e8a12f60e353df48
check_prefix() {
    local version=$1 moment=$2 digest=$3
    local pkg="$pin/$version/prefix/opt/xgw/lib/xgw"
    (
        cd "$pkg"
        sha256sum model.py watch/panel.py gui/{listing,pages}.py watch/status.py _desktop/vpn_ui/xgw/{backend,catalog,overview,sidebar}.py
    ) >"$pin/$version-modules-$moment.sha256"
    printf '%s  %s\n' "$digest" "$pin/$version-modules-$moment.sha256" | sha256sum --strict -c -
}
check_prefix R2 before 16b564136bd3702506810c8f9029a3c2398954e405fd95318284414b9bdff608
check_prefix R6 before 8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56
run_suite() (
    phase=$1 version=$2 platform=$3
    panel_hash=2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d
    cases=(tests/test_subscription_pipeline.py)
    control=()
    if [[ "$version" = R2 ]]; then
        panel_hash=957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956
        cases=(tests/test_subscription_pipeline.py::test_same_state_subscription_visibility)
        control=(XGW_VISIBILITY_CONTROL=R2)
    fi
    launcher=()
    if [[ "$platform" == xcb ]]; then
        launcher=(xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' dbus-run-session --)
    fi
    mkdir -m 700 "$pin/contract-home/$phase" "$pin/runtime/$phase" "$pin/contract-tmp/$phase" || return 2
    timeout -k 15s 18m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$pin/contract-home/$phase" \
        XDG_RUNTIME_DIR="$pin/runtime/$phase" TMPDIR="$pin/contract-tmp/$phase" \
        XGW_UI_QT=PyQt6 QT_QPA_PLATFORM="$platform" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "${control[@]}" "${launcher[@]}" "$test_py" -I -B -c "$driver" "$pin/candidate" "$pin/$version" \
        "$pin/$phase.xml" "$panel_hash" -o junit_family=xunit1 "${cases[@]}" 2>&1 | tee "$pin/$phase.log"
)
record() {
    local rc=0
    run_suite "$@" || rc=$?
    printf '%s RC=%s\n' "$1" "$rc" | tee -a "$pin/steps.log"
}
record R2-OFFSCREEN R2 offscreen
record R2-X11 R2 xcb
record R6-OFFSCREEN R6 offscreen
record R6-X11 R6 xcb
check_prefix R2 after 16b564136bd3702506810c8f9029a3c2398954e405fd95318284414b9bdff608
check_prefix R6 after 8defa8844fd9b1ba412c1694b574e4782c853f7a2d987b5ec2b753dee2c52f56
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
~~~

В R2 выполняйте только шесть сравнений с явной переменной XGW_VISIBILITY_CONTROL=R2. Для R6 переменная должна отсутствовать. Сохраните все четыре исхода, включая ошибки. При отказе любой фазы сохраните свидетельства остальных, укажите первое отклонение и завершите гостя штатно. Не изменяйте ожидания в тестах.

## D. Сопоставление состояний и результатов

~~~bash
set -euo pipefail
cd "$pin/candidate"
gate_rc=0
PYTHONPATH=. /usr/bin/python3 -B -P - "$pin" <<'PY' 2>&1 | tee "$pin/contract-check.log" || gate_rc=$?
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from docs.helpers.acceptance_test_gate import read

pin = Path(sys.argv[1])
phases = ["R2-OFFSCREEN", "R2-X11", "R6-OFFSCREEN", "R6-X11"]
assert (pin / "steps.log").read_text().splitlines() == [phase + " RC=0" for phase in phases]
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
    rows = read(path, Path.cwd())
    assert all(row["outcome"] == "passed" for row in rows.values())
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
for phase in phases:
    version, platform = phase.split("-")
    control = version == "R2"
    panel = "957bbe0089eb90b69ba44e541c700a5c8215dfda7d4f89fff6bb9ec0be078956" if control else "2c77c5a6d91b40426d235148040a79b1644d73e30e7770612d4b0bced3f4211d"
    lines = (pin / f"{phase}.log").read_text().splitlines()
    assert "IMPORTS=PREFIX" in lines
    assert [line for line in lines if line.startswith("PANEL=PREFIX ")] == [
        "PANEL=PREFIX SHA256=" + panel
    ] * 2
    current = collect(pin / f"{phase}.xml")
    assert len(current) == (6 if control else 50)
    new = {key: props for key, props in current.items() if key.startswith(new_test)}
    assert set(new) == {new_test + f"{mobile}-{reply}]" for mobile in (0, 110)
                        for reply in ("live", "stale", "waiting")}
    for key, props in sorted(new.items()):
        mobile, reply = key[len(new_test):-1].split("-")
        count = int(mobile)
        fresh = int(reply == "live")
        assert props == {"visibility": {
            "catalog": [125 - count, 1], "replies": [15, fresh], "managed": 2, "hidden": 1,
            "responding_groups": 1 if control and not fresh else 2, "all_groups": 2, "search_groups": 1,
            "closed_labels": 1 if control else 2, "popup_sources": 2, "list_sources": 2,
            "selected_second": True, "second_replies": fresh, "second_all": 1, "mobile": count,
        }}
        print("VISIBILITY", phase, mobile, reply, json.dumps(props["visibility"], sort_keys=True))
    if not control:
        for test, number in expected.items():
            assert sum(key.startswith(prefix + test + "[") for key in current) == number
        assert sum("panel_switch" in props for props in current.values()) == 18
        assert sum("hidden_inventory" in props and "hidden_transition" in props
                   for props in current.values()) == 8
        assert sum("first_return" in props for props in current.values()) == 6
        previous = pin / "input" / f"prior-{platform}.xml"
        if previous.is_file():
            old = collect(previous)
            assert len(old) == 44
            assert old == {key: props for key, props in current.items() if key not in new}
            print(f"PRIOR_{platform}=PASS CASES=44")
        else:
            print(f"PRIOR_{platform}=NOT_AVAILABLE")
    earlier = pin / "input" / f"failed-{phase}.xml"
    if earlier.is_file():
        prior = read(earlier, Path.cwd())
        assert prior.keys() == current.keys()
        failed = {key for key, row in prior.items() if row["outcome"] == "failure"}
        assert failed == new.keys()
        assert all(row["outcome"] == "passed" for key, row in prior.items() if key not in failed)
        failures = list(ET.parse(earlier).iter("failure"))
        assert len(failures) == 6
        assert all("manual" in (failure.get("message", "") + (failure.text or "")) for failure in failures)
        print(f"RECOVERY_{phase}=PASS FAILED_BEFORE=6 PASSED_NOW=6")
    else:
        print(f"RECOVERY_{phase}=NOT_AVAILABLE")
    results[phase] = current
    print(f"{phase}=PASS CASES={len(current)} PANEL_IMPORT=2")
for version in ("R2", "R6"):
    assert results[version + "-OFFSCREEN"] == results[version + "-X11"]
r2 = results["R2-OFFSCREEN"]
r6 = results["R6-OFFSCREEN"]
assert r2.keys() == {key for key in r6 if key.startswith(new_test)}
for key, props in r2.items():
    before, after = props["visibility"], r6[key]["visibility"]
    changed = {field for field in before if before[field] != after[field]}
    assert changed == ({"closed_labels", "responding_groups"} if not before["replies"][1]
                       else {"closed_labels"})
print("CONTRACT=PASS R2_PAIRS=6 R6_PAIRS=50 OLD=44 NEW=6 COMPARISONS=6")
PY
for name in environment.txt DELTA-R2-R6.log stage-{R2,R6}.log steps.log contract-check.log \
    {R2,R6}-modules-{before,after}.sha256 {R2,R6}-{OFFSCREEN,X11}.{xml,log}; do
    if [[ -f "$pin/$name" ]]; then install -m 0400 "$pin/$name" "$out/$name"; fi
done
(cd "$out" && LC_ALL=C sha256sum * >SHA256SUMS && sha256sum --strict -c SHA256SUMS)
sha256sum "$out/SHA256SUMS"
(cd "$out" && awk 'NF != 2 {exit 1} {print $2, $1}' SHA256SUMS)
test "$gate_rc" = 0
test "$(wc -l <"$out/SHA256SUMS")" = 18
~~~

Сопоставьте шесть пар входных условий. Для доступных XML с отказами сопоставьте все ключи, в том числе шесть прежних отказов на manual:0. Подтвердите, что именно эти шесть случаев прошли после исправления входных данных. В каждой версии отдельно подтвердите равенство свойств OFFSCREEN и X11. Для R2 ожидаются шесть случаев в каждом режиме. Для R6 ожидаются 50 в каждом режиме, включая 44 прежних и шесть новых. Не суммируйте повторы в разных режимах как уникальные проверки. При успехе сохраните 18 выходов и SHA256SUMS. Сверьте входы после выполнения, результаты на диске VM и копию после переноса. При сбое сохраните доступные свидетельства и значение RC. Проверьте штатное выключение гостя.

## E. Отчёт Flash

Опубликуйте `docs/reports/p1-subscription-visibility-no-links-2026-12-31-58b32813.md` и одноимённый JSON одним коммитом с `[skip ci]` в docs/thinkcentre-updates. Укажите UTC, job_id, task_sha, task_sha256, candidate, candidate_sha, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, files_sha256, pipeline_sha256, parent_pipeline_sha256, prefix_sha256, delta_sha256, delta5_sha256 и names_sha256. В prior_report_sha, prior_report_md_sha256 и prior_report_json_sha256 укажите отчёт предыдущего сравнения. Для четырёх XML с отказами укажите привязки failed_xml и результаты RECOVERY по фазам. Для прежних XML укажите prior_qt_report_sha, prior_offscreen_sha256 и prior_x11_sha256. Укажите control_report_sha, control_report_md_sha256, control_report_json_sha256 для исходного наблюдения о двух подписках.

Укажите полные SHA-256 R2, R6, sidecar R6, panel.py, sidebar.py, status.py, списков девяти модулей до и после для обеих версий, входов, образа, окружения и выходов. Для JSON перенесите значения из проверенных списков входов и выходов. Укажите SHA-256 sources.sha256, ancestry.txt и SHA256SUMS. Нужны PIN, TARGET_HEADS, HANDOFF, ANCESTRY, INPUTS, ENVIRONMENT, DELTA_R2, PREFIX_R2, PREFIX_R6, R2-OFFSCREEN, R2-X11, R6-OFFSCREEN, R6-X11, PRIOR_OFFSCREEN, PRIOR_X11, CONTRACT, SHUTDOWN и OVERALL. Для каждой фазы укажите RC, число уникальных случаев, первое отклонение и локальные поправки команд. Подтвердите отсутствие сети при подготовке и проверке, ноль POST.

Для шести сочетаний без отдельных ссылок приведите таблицу с числом обычных, мобильных и отвечающих строк, групп в «Отвечают», «Все» и при поиске, числом подписей закрытого переключателя, источников в открытом списке и строк у второй подписки. Дайте отдельные результаты R2 и R6 и укажите совпадение между режимами Qt. В JSON перенесите свойства visibility по каждому ключу для обеих версий. Укажите, какие условия дают одну видимую подпись при двух настроенных подписках. Ограничьте вывод синтетическими данными. Причина конкретного случая на рабочем шлюзе остаётся открытой.

Рабочий шлюз остаётся на R2. Укажите DIRECTORY=NOT_RECHECKED, prior_directory=TWO_CONFIGURED, HOST_READY=BLOCKED, OBSERVATION=NOT_RUN, READINESS=NOT_RUN, APPLY=SKIPPED, HOST_SUDO=SKIPPED, update_started=false, install_possible=false, LIVE_RUSTDESK=NOT_RUN, LIVE_YOUTUBE=NOT_RUN, DAY_SELECTIVE=NOT_RUN. Не публикуйте конфигурации, логи, XML, пути на машине, имена подписок или токены. Завершите работу отчётом при любом исходе.
