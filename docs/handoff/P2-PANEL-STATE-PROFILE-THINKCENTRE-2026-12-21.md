# ThinkCentre · P2 · SQLite на полном запросе GET /api/state

Flash, по [принятому профилю двух полей](https://github.com/1521572-lang/xgw/blob/0089702237581fef4eb157ac681d05a9462824fd/docs/reports/2026-12-20T0055Z_p2-panel-sqlite-reuse-profile.md) экономия времени внутри SQLite зависела от порядка запуска и наличия писателя. Теперь сравните время получения всего ответа панели, включая вход по cookie, события, сетевую диагностику, каталог, маскирование и JSON. Убедитесь, что кэшированные соединения видят обновление и закрываются до восстановления. [Общий Unit and Qt R2](https://github.com/1521572-lang/xgw/blob/3e2a0b3bae78b1f4ecb41c5597c3100d98d074d7/docs/reports/2026-12-21T0650Z_p2-combined-ci-evidence-r2.md) принят на родителе, повторять его не требуется.

Изменены только два помощника и тесты. Рабочая панель и поставка не менялись. В обоих вариантах чтение событий и сетевой диагностики проходит в отдельной штатной транзакции Store. Различается только открытие соединения для запроса pin и бюджета. Сеть и внешние службы заменены фикстурами, слушатель доступен только на loopback гостя.

**Граница работы.** Одноразовая Ubuntu 24.04 VM без сети. На хосте только тестовый клон, хеши, диски VM, QEMU со штатным приоритетом и публикация отчёта. Никаких sudo на хосте, смены приоритета, операций systemd хоста, обращений к рабочим файлам, панели, трафику, резервной копии отката. Не снимать новую копию БД. Не менять журнал рабочей БД, не устанавливать, не сливать и не пересобирать архив. Нарушение границы исключает общий PASS.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-panel-state-profile-2026-12-21-08e21c88` |
| Предыдущий отчёт | `3e2a0b3bae78b1f4ecb41c5597c3100d98d074d7` |
| Предыдущее ТЗ | `9a7fa59a7af54e75a5b2d351be2127886831cb35` |
| Кандидат | `08e21c887e5bfd5de702e55cd6c8f76fd6bd414f` |
| Родитель и предок бандла | `3b892a6d0e6e2cad7d7f4ddc02afac7bcb1f0a7f` |
| Ветка бандла | `refs/heads/codex/panel-state-profile-20261221` |
| Бандл | `docs/handoff/artifacts/xgw-p2-panel-state-profile.bundle` |
| SHA-256 бандла | `cb7be331a1cfc428d43faf6df77f7d9db21f4c34e12a62437064c37188351e57` |
| SHA-256 candidate.tar | `3600e3ed1f91781026c68dec78dc961131357ee09b9b02272298239bd7a81301` |
| main и integration/proton-ui-20261211 | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Ревизия принятого архива и отчёт | `6911124241835b31c2b8ce22f156f4b217a1a977` и `3836f8903b8ca4da3cfe6215b46a39488f50fc0c` |
| SHA-256 принятого архива обновления | `128689600fcf9e3598f13caf1f12aee2bb89920096f55d57137326b8c7c43452` |
| SHA-256 qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 кеша Qt | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` |
| SHA-256 записи кеша и инвентаря | `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` и `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| Предыдущий профиль SQLite | `0089702237581fef4eb157ac681d05a9462824fd` |

## A. Закрепление и сравнение поставки

В полном тестовом клоне задайте `TASK_SHA` коммита этой карточки и бандла, абсолютные `XGW_NOBLE_IMAGE` и `XGW_QT_CACHE` из R2. Работайте в новом оверлее. Сверьте образ и все входы до и после.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "${XGW_NOBLE_IMAGE:?}" = /* ]]
test "$(git rev-parse --is-shallow-repository)" = false
code=08e21c887e5bfd5de702e55cd6c8f76fd6bd414f
parent=3b892a6d0e6e2cad7d7f4ddc02afac7bcb1f0a7f
accepted=6911124241835b31c2b8ce22f156f4b217a1a977
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=3e2a0b3bae78b1f4ecb41c5597c3100d98d074d7
ref=refs/heads/codex/panel-state-profile-20261221
card=docs/handoff/P2-PANEL-STATE-PROFILE-THINKCENTRE-2026-12-21.md
bundle=docs/handoff/artifacts/xgw-p2-panel-state-profile.bundle
pin=$(mktemp -d /var/tmp/xgw-panel-state.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
git merge-base --is-ancestor 9a7fa59a7af54e75a5b2d351be2127886831cb35 "$report"
git merge-base --is-ancestor "$report" "$task"
git merge-base --is-ancestor 3836f8903b8ca4da3cfe6215b46a39488f50fc0c "$task"
test "$(git log -1 --format=%H "$task" -- docs/reports/2026-12-21T0650Z_p2-combined-ci-evidence-r2.md)" = "$report"
git show 9a7fa59a7af54e75a5b2d351be2127886831cb35:docs/handoff/artifacts/xgw-p2-combined-ci-evidence-r2.bundle | sha256sum | grep -Fx '59bb038a2574375c96f8ceda55e7c5c57059f82f1523e3c5bbd599d9ba3e4216  -'
git merge-base --is-ancestor 0089702237581fef4eb157ac681d05a9462824fd "$task"
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' cb7be331a1cfc428d43faf6df77f7d9db21f4c34e12a62437064c37188351e57 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
printf '%s\n' docs/helpers/panel_sqlite_profile.py docs/helpers/panel_state_profile.py tests/test_panel_state_profile.py | diff - "$pin/changed"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 3600e3ed1f91781026c68dec78dc961131357ee09b9b02272298239bd7a81301 candidate.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
git ls-remote --heads origin refs/heads/main refs/heads/integration/proton-ui-20261211 \
    | tee "$pin/target-heads.txt"
tar -xOf "$pin/input/candidate.tar" docs/helpers/release_integration_preflight.py >"$pin/tree.py"
tree_rc=0
/usr/bin/python3 -I -B "$pin/tree.py" --repo "$(git rev-parse --show-toplevel)" \
    --accepted "$accepted" --candidate "$code" --target "$target" \
    >"$pin/TREE.json" || tree_rc=$?
printf 'PIN=PASS TREE_RC=%s\n' "$tree_rc"
tar -xOf "$pin/input/candidate.tar" docs/helpers/noble_vm_shutdown.py >"$pin/shutdown.py"
printf '%s  %s\n' c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8 "$pin/shutdown.py" | sha256sum --strict -c -
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$pin/accepted-image.sha256"
sha256sum --strict -c "$pin/accepted-image.sha256"
[[ "${XGW_QT_CACHE:?}" = /* ]]
printf '%s  %s\n' \
    5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb unit-qt-base.qcow2 \
    dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 unit-qt-base.json \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt \
    >"$pin/cache.sha256"
(cd "$XGW_QT_CACHE" && sha256sum --strict -c "$pin/cache.sha256")
mkdir "$pin/tools"
tar -xf "$pin/input/candidate.tar" -C "$pin/tools" \
    docs/helpers/noble_vm_shutdown.py docs/helpers/noble_image_cache.py docs/helpers/noble_qt_image.py
(cd "$pin/tools" && env -i PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=. \
    /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
    --cache "$XGW_QT_CACHE" --work "$pin/guest" \
    --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    --image-sha256 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb \
    --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89)
test -f "$pin/guest/trial.qcow2"
~~~

В `TREE.json` ожидаются `ok=true`, 710/710 входов, пустые added/removed/changed **относительно `69111242`**, расхождения 0/5 для принятого архива и 0/10 для общей вершины обеих веток. Сравнение состава с v0.2.0 уже показало девять изменений. Запишите фактические головы обеих веток и при расхождении отметьте `TARGET_HEADS=CHANGED`. Остальные независимые фазы выполните на закреплённых SHA. При нарушении PIN или изоляции не запускайте код.

## B. Один гость, полный ответ и регрессия

Загрузите `$pin/guest/trial.qcow2` с `-nic none` и последовательным журналом с начала загрузки. Передайте `$pin/input` через отдельный диск `readonly=on`, монтирование `ro,noatime`. Задайте в госте `XGW_INPUT_DIR` и `TEST_PY` из принятого окружения. Запускать обычным пользователем.

Можно передать только уже подготовленную переносимую частную копию `state.snapshot` в формате DELETE с отдельной строкой `<sha256>  state.snapshot` в `snapshot.sha256` на другом диске `readonly=on`. Если она доступна, задайте `XGW_SNAPSHOT_DIR` внутри гостя. При отсутствии оставьте переменную пустой и запишите `SNAPSHOT_PROFILE=NOT_AVAILABLE`. Код на временной копии подставляет тестовые события, закрепление, бюджет и диагностику. Входные диски неизменяемы. Файл копии, её хеш и журналы в Git не добавлять.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" = 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf '%s  %s\n' 3600e3ed1f91781026c68dec78dc961131357ee09b9b02272298239bd7a81301 "$XGW_INPUT_DIR/candidate.tar" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-state.XXXXXXXX)
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"

run_panel_phase() {
    local label=$1 rc=0
    shift
    env -i HOME="$work/home" TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" \
        XGW_ROOT="$work/root-$label" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        timeout -k 10s 30m "$TEST_PY" -B -P -u -m "$@" >"$work/$label.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$label" "$rc" | tee -a "$work/rc.log"
}
pt=(pytest -o addopts= -p no:cacheprovider -q --tb=short)
run_panel_phase TARGET "${pt[@]}" --junitxml="$work/TARGET.xml" tests/test_panel_state_profile.py
run_panel_phase STATE docs.helpers.panel_state_profile --synthetic --requests 128 --workers 6
run_panel_phase REUSE docs.helpers.panel_sqlite_profile --synthetic --reuse --requests 32 --workers 6
run_panel_phase LEGACY docs.helpers.panel_sqlite_profile --synthetic --combined --requests 32 --workers 6
run_panel_phase REGRESSION "${pt[@]}" --junitxml="$work/REGRESSION.xml" \
    tests/test_panel.py tests/test_zapret2_panel.py tests/test_store.py tests/test_hotpath_optimizations.py
if [[ -n "${XGW_SNAPSHOT_DIR:-}" ]]; then
    [[ "$XGW_SNAPSHOT_DIR" = /* ]]
    [[ "$(findmnt -n -o OPTIONS --target "$XGW_SNAPSHOT_DIR")" =~ (^|,)ro(,|$) ]]
    verify_panel_input() (
        cd "$XGW_SNAPSHOT_DIR"
        [[ ! -L state.snapshot && -f state.snapshot && ! -L snapshot.sha256 ]]
        [[ "$(cat snapshot.sha256)" =~ ^[0-9a-f]{64}[[:space:]][[:space:]]state\.snapshot$ ]]
        sha256sum --strict -c -- snapshot.sha256
    )
    verify_panel_input
    run_panel_phase SNAPSHOT_PROFILE docs.helpers.panel_state_profile \
        --snapshot "$XGW_SNAPSHOT_DIR/state.snapshot" --requests 128 --workers 6
    verify_panel_input
else
    printf 'SNAPSHOT_PROFILE=NOT_AVAILABLE\n' | tee -a "$work/rc.log"
fi
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
sha256sum "$work"/*.xml
~~~

Проверить каждый код в `rc.log`. Продолжение после ошибки нужно для независимых фаз. Код последней команды не заменяет результат проверки. Если есть уже установленный Ruff, проверьте три изменённых файла через `ruff check --no-cache`. При его отсутствии напишите `LINT=NOT_AVAILABLE`, ничего не скачивайте.

| Фаза | Критерий |
| --- | --- |
| TARGET | 23/23, без ошибок и пропусков. Оба журнала, отказ без cookie, повторные чтения, неполный HTTP 200, ошибки SQLite, копия и защита входов, сравнение порядков и совместимость. |
| STATE | RC=0, 16 строк STATE_PROFILE с `ok=true`, 2 STATE_RESTORE и 4 STATE_COMPARE. У каждого замера своя рабочая копия. Каталог из 128 тестовых записей, пять участников, 3 200 событий истории плюс маркер, чтение последних 30. Это модель нагрузки панели. Список FreePool загружается другим маршрутом. |
| STATE_RESTORE | DELETE и WAL, для каждого семь true. Без cookie ответ 401 до чтения метаданных. На прогретом соединении записать переносимую копию, увидеть новые значения после фиксации, закрыть все соединения, завершить журнал через SQLite, восстановить базу в DELETE и увидеть прежние значения в новом экземпляре панели. |
| STATE_PROFILE | Четыре прогрева вне замера. В каждой строке 128/128 полных HTTP 200 и 128 чтений метаданных. Нет warmup_failures, ошибок, busy, mismatch, роста FD. Для reused сумма opened и hits равна 132, hits ≥ 4, idle_peak ≤ 4, leased и idle после завершения равны 0. С писателем больше одного коммита, без писателя 0. |
| STATE_COMPARE | В каждой паре одинаковы журнал, нагрузка, источник и параллельность. Сначала combined, reused, затем reused, combined. В `http_delta_us` первая и вторая пары показывают разность reused минус combined для медианы и p95. `both_lower` только при снижении обеих величин в обоих порядках. `inconclusive` допустим для стенда. `invalid` означает отказ. |
| REUSE и LEGACY | RC=0, старые ключи SQLite сохранены. REUSE 16 строк, REUSE_PROBE 9/9, LOCK_PROBE 2/2. LEGACY 24 строки, LOCK_PROBE 3/3 без reuse_stats. CLEANUP=PASS в обоих. |
| REGRESSION | Ожидается 377 успешных, включая шесть случаев доменов YouTube. Привести разбивку, объяснить расхождения. |
| SNAPSHOT_PROFILE | При наличии копии те же критерии, что у STATE, отдельно от синтетики. Если она отсутствует, статус NOT_AVAILABLE не блокирует приёмку стенда. |

Раздельно для DELETE и WAL, с писателем и без него, приведите медиану и p95 `http_ok` и `meta_latency`, обе разности HTTP, число коммитов и p95 писателя. HTTP включает получение всего тела, разбор JSON клиентом идёт после отметки времени. `meta_latency` охватывает только запрос двух полей. Отдельно укажите эффект в DELETE с писателем. Изменение знака, ухудшение p95 писателя или отсутствие сравнения на характерной копии не дают оснований внедрять пул. Даже `both_lower` в синтетике не означает согласования внедрения. Восстановление проверяется при остановленной тестовой панели.

## C. Завершение и отчёт

Сохраните JUnit, логи и код каждой фазы. До и после выключения сверьте входы. Из гостя один раз выполните `sudo -n systemctl poweroff`, дождитесь завершения QEMU до 480 секунд. На хосте подставьте фактические `QEMU_RC` и `XGW_SERIAL_LOG` после остановки VM.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin/guest/trial.qcow2" 2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
shutdown_rc=0
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json" || shutdown_rc=$?
sha256sum --strict -c "$pin/accepted-image.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
(cd "$XGW_QT_CACHE" && sha256sum --strict -c "$pin/cache.sha256")
printf 'SHUTDOWN RC=%s\n' "$shutdown_rc"
~~~

После остановки и сверки всех входов сохраните локально логи и JUnit. Удалите созданные временные диски и каталог подготовки. При любом результате опубликуйте один обезличенный `docs/reports/<UTC>_p2-panel-state-profile.md` в `docs/thinkcentre-updates`. Запишите SHA отчёта R2, предыдущего и текущего ТЗ, кандидата, родителя и ветку. Укажите SHA-256 бандла, tar, образа, кеша и обоих JUnit, версии, длительность и коды всех фаз, PIN, TARGET_HEADS, TREE, IMAGE, PACKAGES, OFFLINE_GUEST, LINT, CLEANUP, SHUTDOWN. Зафиксируйте фактические HOST_SUDO, PRIORITY_CHANGE, HOST_RELOAD и APPLY, ожидаются SKIPPED. Не публикуйте cookie, токены, адреса, тела ответов, локальные пути, данные копии и сырые логи. Не повторяйте неуспешный этап до получения желаемого результата. При блокировке укажите причину и доступные свидетельства.
