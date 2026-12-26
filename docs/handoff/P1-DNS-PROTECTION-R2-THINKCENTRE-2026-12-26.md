# ThinkCentre · P1 · Защита DNS, повторная проверка Xray и восстановление JUnit

**Flash, выполните два независимых прогона и опубликуйте один отчёт.** Сначала проверьте Xray. Затем на другой чистой VM получите контрольный JUnit от `28b7e78f`. Рабочий шлюз, конфигурацию, systemd, трафик, журнал и БД хоста не трогать. Без sudo и изменения приоритетов на хосте. Без сетевых проб, новой подготовки образа, установки, слияния, тега и выпуска. Разрешены Git, сверка артефактов и QEMU от обычного пользователя. Все команды с sudo ниже относятся только к одноразовым гостям.

| Поле | Закреплено |
| --- | --- |
| ID | `p1-dns-protection-r2-2026-12-26-a4336222` |
| Кандидат | [`a433622221c81fa6270696ac14428bf54b99c929`](https://github.com/1521572-lang/xgw/commit/a433622221c81fa6270696ac14428bf54b99c929) |
| Родитель | `37e83ae728b910a4d164e56678cecd4558127e5e` |
| Ветка | `refs/heads/codex/dns-protection-r2-20261226` |
| Бандл | `docs/handoff/artifacts/xgw-p1-dns-protection-r2.bundle` |
| SHA-256 бандла | `4ef45cf80b2968495155aa6ac61abd3214b688e44499986668f0af0ade9820f6` |
| SHA-256 candidate.tar | `744b948c84257b163892eaa6184f00ea988f21888f1141cda2a4d631c75af2ea` |
| SHA-256 parent.tar | `6ad6a7daec4fa8739838a3f43963632e5e6ef72cb1ac8c9624766eea3322247b` |
| Предыдущий отчёт | [`a6e2c02ac34e6dc8e9277ab89d8a44b1288f2b5c`](https://github.com/1521572-lang/xgw/blob/a6e2c02ac34e6dc8e9277ab89d8a44b1288f2b5c/docs/reports/p1-dns-protection-2026-12-26-37e83ae7.md) · [JSON](https://github.com/1521572-lang/xgw/blob/a6e2c02ac34e6dc8e9277ab89d8a44b1288f2b5c/docs/reports/p1-dns-protection-2026-12-26-37e83ae7.json) |
| Предыдущее ТЗ | [`9564eb63070594790046795a7ba333fa4e5a272d`](https://github.com/1521572-lang/xgw/blob/9564eb63070594790046795a7ba333fa4e5a272d/docs/handoff/P1-DNS-PROTECTION-THINKCENTRE-2026-12-26.md) |
| Контрольный код Qt и unit | `28b7e78f0f19597d709069451b0e5ec9fd47562b` |
| SHA-256 reference.tar | `356ea53b1dd0b399a9b1968e59c7d0a0614c180c06fa15f847d68372caf1563f` |

## Основание

В первом прогоне `lan_client.main()` добавил к правильным `answers` и `from` длительность `seconds`. Исправлен только `tests/stand/test_stand_dns_protection.py`. При совпадении PIN переносим подтверждённые в `a6e2c02a` результаты TARGET 53/53, FETCH 316/316, ROUTING 498 и три старых пропуска, WEB 52/52, NFT 17/17 и COMPAT 3/3. Эти группы и PREPARE повторно не запускать. В отчёте отделить перенесённые результаты от новых. Проверка XRAY остаётся обязательной.

Первый REFERENCE прерван по лимиту 65 минут на 17–18% группы unit. [Прежний полный прогон](https://github.com/1521572-lang/xgw/blob/472bd52cb3e2abd886a2c586e5838f4af1b1f5e2/docs/reports/p2-selective-youtube-ci-2026-12-21-28b7e78f.md) занял около 70 минут. Теперь на весь CI отведено до 480 минут с отдельным ограничением для каждой Qt-группы. Стандартный скрипт собирает единое покрытие в своём временном каталоге, поэтому ему нужны все шесть Qt-групп и unit за один запуск. Не смешивайте остатки прошлого запуска с новым. Старый утраченный JUnit `1d7ad319…` не переименовывайте и не приравнивайте к новому результату.

## A. Привязка на хосте

В полной копии репозитория задайте TASK_SHA из NEXT_STEP и абсолютные пути XGW_NOBLE_IMAGE, XGW_QT_CACHE (новый кеш отчёта a6e2c02a) и XGW_XRAY_BIN с двумя файлами геоданных рядом. Хостовые блоки используйте в одном Bash. Проверьте запас места для двух оверлеев, журналов и XML. Старые артефакты не удаляйте.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?}
code=a433622221c81fa6270696ac14428bf54b99c929
parent=37e83ae728b910a4d164e56678cecd4558127e5e
ref=refs/heads/codex/dns-protection-r2-20261226
report=a6e2c02ac34e6dc8e9277ab89d8a44b1288f2b5c
prior=9564eb63070594790046795a7ba333fa4e5a272d
pair=docs/reports/p1-dns-protection-2026-12-26-37e83ae7
base=28b7e78f0f19597d709069451b0e5ec9fd47562b
card=docs/handoff/P1-DNS-PROTECTION-R2-THINKCENTRE-2026-12-26.md
bundle=docs/handoff/artifacts/xgw-p1-dns-protection-r2.bundle
[[ $EUID != 0 && $task =~ ^[0-9a-f]{40}$ ]]
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^^")" = "$prior"
test "$(git rev-parse "$parent^")" = 8510bc167cd52cbfecad5e4c7f388e01c0551397
for file in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$report:$pair.md" | sha256sum | grep -Fx '89e7046076287f51d27946fcc7cd427fad2759b0a00bcec2f04754211445d3f3  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '3d8f3993773a198214297e7fd96096602909d3bd94fa03e51639ff975347d896  -'
git show "$prior:docs/handoff/P1-DNS-PROTECTION-THINKCENTRE-2026-12-26.md" | sha256sum | grep -Fx '646378f2b48d71e22e421684973ba60d290b5b591c6fea254d533c15ffd0eeb0  -'
git show "$prior:docs/handoff/artifacts/xgw-p1-dns-protection.bundle" | sha256sum | grep -Fx '6b60181ea2173f0e52f839849c0ee08f62d8d921966ac17a04a79dbd744ebbf4  -'
pin=$(mktemp -d /var/tmp/xgw-dns-r2.XXXXXXXX)
mkdir "$pin"/{input,tools}
git show "$task:$card" | sha256sum | tee "$pin/card.sha256"
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 4ef45cf80b2968495155aa6ac61abd3214b688e44499986668f0af0ade9820f6 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git diff --name-only "$parent" "$code")" = tests/stand/test_stand_dns_protection.py
git show "$code:tests/stand/test_stand_dns_protection.py" | sha256sum | grep -Fx 'd3eb649a691113d44898494be1e1451ddbb4f8276e0f66a626b7594acd64cc3a  -'
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '6ad6a7daec4fa8739838a3f43963632e5e6ef72cb1ac8c9624766eea3322247b  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/reference.tar" "$base"
[[ ${XGW_NOBLE_IMAGE:?} = /* && ${XGW_QT_CACHE:?} = /* ]]
df -h "$pin" "$XGW_QT_CACHE"
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$pin/image.sha256"
printf '%s  %s\n' \
    56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b "$XGW_QT_CACHE/unit-qt-base.qcow2" \
    db7ddd3ea7621ec81230405f88ba978b2344ae64507b63c5379684fa87e9be8c "$XGW_QT_CACHE/unit-qt-base.json" \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_QT_CACHE/unit-qt-environment.txt" >"$pin/cache.sha256"
sha256sum --strict -c "$pin/image.sha256"
sha256sum --strict -c "$pin/cache.sha256"
install -m 0400 "$XGW_QT_CACHE/unit-qt-environment.txt" "$pin/input/"
cat >"$pin/input/sources.sha256" <<'FILES'
744b948c84257b163892eaa6184f00ea988f21888f1141cda2a4d631c75af2ea  candidate.tar
356ea53b1dd0b399a9b1968e59c7d0a0614c180c06fa15f847d68372caf1563f  reference.tar
cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89  unit-qt-environment.txt
FILES
if [[ ${XGW_XRAY_BIN:-} = /* && -f "$XGW_XRAY_BIN" &&
      -f "${XGW_XRAY_BIN%/*}/geoip.dat" && -f "${XGW_XRAY_BIN%/*}/geosite.dat" ]]; then
    install -m 0400 "$XGW_XRAY_BIN" "$pin/input/xray"
    install -m 0400 "${XGW_XRAY_BIN%/*}/"{geoip.dat,geosite.dat} "$pin/input/"
    cat >>"$pin/input/sources.sha256" <<'FILES'
e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d  xray
283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4  geoip.dat
daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7  geosite.dat
FILES
else
    echo XRAY_INPUT=BLOCKED
fi
(cd "$pin/input" && sha256sum --strict -c sources.sha256 && sha256sum sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/tools" docs/helpers
create_guest() (
    cd "$pin/tools"
    PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
        --cache "$XGW_QT_CACHE" --work "$pin/$1" \
        --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
        --image-sha256 56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b \
        --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89
)
echo PIN=PASS
~~~

Создавайте оверлеи по очереди командой `create_guest dns` и после выключения первой VM командой `create_guest ref`. При отсутствии Xray пропустите только dns. Отсутствие нужного файла означает BLOCKED, расхождение хеша означает FAIL. Не подменяйте входы. При ошибке общего PIN остановите зависимые проверки.

Загружайте только `$pin/dns/trial.qcow2` или `$pin/ref/trial.qcow2` с `-nic none`, уникальным instance-id, без общих каталогов и проброса портов. При штатном доступе обычного пользователя предпочтителен KVM. Отметьте фактический ускоритель и число vCPU. Не меняйте права на устройства хоста. Для ref выделите окно с запасом на загрузку, проверку и выключение (внешний лимит от 510 минут). Подключайте входы из `$pin/input` диском readonly и отдельный диск для результатов. При сбое dns всё равно выполните независимый ref и наоборот. Завершайте каждую VM по E даже при ошибке.

## B. В каждой из двух VM

В новом Bash гостя задайте PASS_ID=dns или ref по назначению VM, XGW_INPUT_DIR и XGW_RESULT_DIR как абсолютные точки монтирования. После B в том же Bash выполните только C либо только D.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 && ${PASS_ID:?} =~ ^(dns|ref)$ ]]
[[ ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
TEST_PY="$HOME/dns-env/bin/python"
test -x "$TEST_PY"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
work=$(mktemp -d /var/tmp/r2.XXXXXX)
out="$XGW_RESULT_DIR/p1-dns-protection-r2-2026-12-26-a4336222-$PASS_ID"
mkdir "$out" "$work/src"
archive=candidate.tar
if [[ $PASS_ID = ref ]]; then archive=reference.tar; fi
tar -xf "$XGW_INPUT_DIR/$archive" -C "$work/src"
cd "$work/src"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest | tee "$out/OFFLINE.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/before.txt"
cmp "$out/before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
cat /proc/sys/kernel/random/boot_id >"$out/boot-id"
ip netns list >"$out/ns-before"
test ! -s "$out/ns-before"
df -h /tmp "$work" "$out"
~~~

## C. Только dns, повтор XRAY

~~~bash
[[ $PASS_ID = dns ]]
printf '%s  %s\n' d3eb649a691113d44898494be1e1451ddbb4f8276e0f66a626b7594acd64cc3a tests/stand/test_stand_dns_protection.py | sha256sum --strict -c -
mkdir "$work/bin"
install -m 0700 "$XGW_INPUT_DIR/xray" "$work/bin/xray"
install -m 0600 "$XGW_INPUT_DIR/"{geoip.dat,geosite.dat} "$work/bin/"
for file in xray geoip.dat geosite.dat; do cmp "$XGW_INPUT_DIR/$file" "$work/bin/$file"; done
rc=0
start=$SECONDS
sudo -n /usr/bin/timeout -k 20s 12m /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin \
    "PYTHONPATH=$work/src:$work/src/src:$work/src/tests" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    "XGW_XRAY_BIN=$work/bin/xray" "$TEST_PY" -B -P -m pytest -o addopts= \
    -p no:cacheprovider -v -s -ra --tb=short --basetemp="$work/x" \
    --junitxml="$work/XRAY.xml" tests/stand/test_stand_dns_protection.py \
    >"$out/XRAY.log" 2>&1 || rc=$?
printf 'XRAY RC=%s seconds=%s\n' "$rc" "$((SECONDS-start))" | tee "$out/rc.log"
if [[ -f "$work/XRAY.xml" ]]; then sudo -n cat "$work/XRAY.xml" >"$out/XRAY.xml"; fi
grep -oE 'DNS_STAGE=[[:alpha:]]+ PLAIN_53=[0-9]+' "$out/XRAY.log" >"$out/stages.txt" || :
cat "$out/stages.txt"
~~~

Нужны RC=0, JUnit 1/1 без пропуска и четыре строки `PLAIN_53=0` в порядке online, offline, stopped, disabled. Строка online означает, что прошли HTTP через подписку и прямой выход исключения, два пути DoH по HTTP/2 на одном IP, восемь проверок ответов и их адресов источника по UDP и TCP. На имитации провайдера счётчик в prerouting охватывает и нелокальные назначения. При выключенном DoH ядро должно оставаться запущенным. Затем проверяются остановленное ядро и disable. На каждом из трёх этапов проверяются оба типа устройств, оба транспорта и два адресата. Пустой ответ допустим лишь при работающем ядре и недоступном DoH. Не принимайте сбой разбора за сетевую блокировку. При отказе сохраните первый сбой, последний маркер и обезличенный тип расхождения. Не меняйте ожидания на месте.

## D. Только ref, полный контрольный JUnit

Используйте исходные файлы reference.tar. systemd внутри гостя запускает CI с UID и GID обычного пользователя и завершает оставшиеся процессы этой группы при остановке. Обёртка не должна менять исходники и не должна запускать тесты от root. Сохраните сведения о ходе выполнения из UNIT_QT.log, особенно последний завершённый тест, если прогон прервётся.

~~~bash
[[ $PASS_ID = ref ]]
printf '%s  %s\n' 90f08c7de822cfcaf96e333935359524d2d2981ae74cf42d334117314f823f30 tests/run_unit_ci.sh | sha256sum --strict -c -
rc=0
start=$SECONDS
sudo -n /usr/bin/systemd-run --wait --pipe --collect --unit=xgw-ref-r2 \
    --uid="$(id -u)" --gid="$(id -g)" --working-directory="$work/src" \
    --property=KillMode=control-group --property=TimeoutStopSec=30s \
    --property=RuntimeMaxSec=490min --setenv=XGW_CI_QT_TIMEOUT=30m \
    /usr/bin/timeout -k 30s 480m /usr/bin/bash tests/run_unit_ci.sh "$TEST_PY" "$out/unit-qt" \
    >"$out/UNIT_QT.log" 2>&1 || rc=$?
printf 'REFERENCE RC=%s seconds=%s\n' "$rc" "$((SECONDS-start))" | tee "$out/rc.log"
summary=0
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_ci_summary "$out/unit-qt" \
    >"$out/summary.json" || summary=$?
printf 'SUMMARY RC=%s\n' "$summary" | tee -a "$out/rc.log"
audit=0
/usr/bin/python3 -I -B - "$out/summary.json" <<'PY' || audit=$?
import json, sys
from pathlib import Path
data = json.loads(Path(sys.argv[1]).read_text())
assert data["ok"] is True
expected = dict(unit=5528, test_gui_poll=12, test_gui_qt=60, test_vpn_ui_map_visibility=1,
                test_vpn_ui_sidebar=44, test_vpn_ui_window=9, test_vpn_ui_dashboard=94)
assert data["total"] == dict(passed=5748, skipped=96, failure=0, error=0)
assert set(data["suites"]) == set(expected)
for name, passed in expected.items():
    assert data["suites"][name] == dict(passed=passed, skipped=96 if name == "unit" else 0,
                                         failure=0, error=0), name
print("REFERENCE_AUDIT=PASS TOTAL=5844 PASSED=5748 SKIPPED=96")
PY
printf 'AUDIT RC=%s\n' "$audit" | tee -a "$out/rc.log"
~~~

Требуются три RC=0, все семь групп, полный junit.xml, coverage.xml и сводка. При прерывании сохраните фактически записанное, отметьте отсутствующие файлы null. Укажите прогресс, первую ошибку до сигнала и отдельно ошибки при завершении. Не считайте частичные итоги полным прогоном. Новый JUnit с собственной суммой понадобится для сравнения по именам в следующем задании. Здесь не запускайте CI кандидата FreePool или DNS.

## E. Завершение каждого прогона

В госте сохраните результаты и коды даже при ошибке. Проверьте отсутствие остаточных процессов стенда, pytest, coverage и тестовой службы. Сверьте инвентарь, пространства имён, входы и boot-id. Запишите любые отличия в CLEANUP. На выходе всегда выполните sync и одно штатное выключение гостя.

~~~bash
ip netns list >"$out/ns-after"
diff -u "$out/ns-before" "$out/ns-after"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/after.txt"
cmp "$out/before.txt" "$out/after.txt"
test "$(cat "$out/boot-id")" = "$(cat /proc/sys/kernel/random/boot_id)"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
(
    cd "$out"
    shopt -s nullglob
    sha256sum ./*.xml ./*.log ./*.txt ./*.json ./unit-qt/*.xml >results.sha256
    sha256sum --strict -c results.sha256
)
sync
sudo -n systemctl poweroff
~~~

Дождитесь выхода QEMU. В Bash хоста задайте PASS_ID=dns или ref, QEMU_RC и XGW_SERIAL_LOG текущей VM. Сохраните результаты на отдельном локальном диске и проверьте манифест после извлечения. Сравните boot-id двух запусков только локально. Оверлеи повторно не загружайте.

~~~bash
[[ $EUID != 0 && ${PASS_ID:?} =~ ^(dns|ref)$ && ${QEMU_RC:?} =~ ^[0-9]+$ ]]
[[ ${XGW_SERIAL_LOG:?} = /* && -f "$XGW_SERIAL_LOG" ]]
check_rc=0
qemu-img check -f qcow2 "$pin/$PASS_ID/trial.qcow2" || check_rc=$?
/usr/bin/python3 -I -B "$pin/tools/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$check_rc" \
    | tee "$pin/$PASS_ID/SHUTDOWN.json"
sha256sum --strict -c "$pin/image.sha256"
sha256sum --strict -c "$pin/cache.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
~~~

## F. Публикация

В `docs/thinkcentre-updates` одним коммитом опубликуйте `docs/reports/p1-dns-protection-r2-2026-12-26-a4336222.{md,json}` при любом исходе. Schema=1, job_id из таблицы, task_sha из NEXT_STEP, card_sha256, candidate, parent, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, reference_base_sha, reference_tar_sha256, prior_report_sha, prior_task_sha, суммы обоих файлов предыдущего отчёта, кеша, инвентаря, входов, результаты и время UTC. Включите версии, ускоритель VM, коды и длительности PIN, CACHE, OFFLINE, XRAY, CLEANUP, SHUTDOWN и отдельно REF_OFFLINE, REFERENCE, SUMMARY, AUDIT, REF_CLEANUP, REF_SHUTDOWN. Для каждой VM укажите время выхода QEMU и проверку выключения. Для XRAY нужны числа JUnit и маркеры. Для REFERENCE приведите результаты групп, покрытие, SHA-256 нового junit.xml, coverage.xml, сводки и манифеста. Подтвердите сохранение XML, кеша и обоих манифестов для следующего задания.

Отдельно оцените DNS и REFERENCE. PASS требует успешных обязательных фаз своего прогона с очисткой и выключением. Ошибки дают FAIL, недоступные проверки дают BLOCKED. HOST_SUDO, PRIORITY_CHANGE, HOST_READY, HOST_RELOAD, APPLY остаются SKIPPED. LIVE_YOUTUBE и DAY_SELECTIVE остаются NOT_RUN. Не публикуйте локальные пути, boot-id, адреса клиентов, журналы, XML, сертификаты, ключи или образы.
