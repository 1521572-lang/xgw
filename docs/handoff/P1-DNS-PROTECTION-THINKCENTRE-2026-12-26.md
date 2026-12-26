# ThinkCentre · P1 · Защита DNS в XGW

**Flash, приоритет у проверки DNS.** Нужен один обезличенный отчёт при любом исходе. Проверки идут только в одноразовой Ubuntu 24.04 amd64. На хосте обычным пользователем разрешены Git, сверка файлов и работа QEMU с временными дисками. Службы, конфигурацию, трафик, БД, журнал и установленный XGW хоста не трогать. Без sudo на хосте, сетевых проб провайдера, внешних DNS-запросов в ходе тестов, установки на шлюз, слияния, тега или выпуска. В разделе C команда enable относится только к имитации шлюза в гостевой VM.

| Поле | Закреплено |
| --- | --- |
| ID | `p1-dns-protection-2026-12-26-37e83ae7` |
| Кандидат | [`37e83ae728b910a4d164e56678cecd4558127e5e`](https://github.com/1521572-lang/xgw/commit/37e83ae728b910a4d164e56678cecd4558127e5e) |
| Родитель | `8510bc167cd52cbfecad5e4c7f388e01c0551397` |
| Ветка | `refs/heads/codex/dns-protection-20261226` |
| Бандл | `docs/handoff/artifacts/xgw-p1-dns-protection.bundle` |
| SHA-256 бандла | `6b60181ea2173f0e52f839849c0ee08f62d8d921966ac17a04a79dbd744ebbf4` |
| SHA-256 candidate.tar | `6ad6a7daec4fa8739838a3f43963632e5e6ef72cb1ac8c9624766eea3322247b` |
| SHA-256 parent.tar | `8cb0fc9de744022b4fc563eff23222fe122ded75b464cb2aa249f9f304aba597` |
| Предыдущий отчёт | [`9adc40bc005b8c4b856d2e5c1a018edf3875076e`](https://github.com/1521572-lang/xgw/blob/9adc40bc005b8c4b856d2e5c1a018edf3875076e/docs/reports/p1-freepool-qt-ci-2026-12-26-8510bc16.md) |
| Предыдущее ТЗ | [`9078664a45009956dfaf59c3cc412e6d5285eed2`](https://github.com/1521572-lang/xgw/blob/9078664a45009956dfaf59c3cc412e6d5285eed2/docs/handoff/P1-FREEPOOL-QT-CI-THINKCENTRE-2026-12-26.md) |
| Исходная VM | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## Что проверяем

В [наблюдении на Хабре](https://habr.com/ru/articles/1075272/) запрос по UDP/53 вернул NXDOMAIN, а другой транспорт дал адрес. Само расхождение не устанавливает причину или положение дел на ThinkCentre. Обычный TCP/53 тоже передаёт открытый DNS. XGW использует [DoH](https://www.rfc-editor.org/rfc/rfc8484), проверку [соответствия ответа запросу](https://www.rfc-editor.org/rfc/rfc5452#section-9.1) и [теги DNS-клиентов Xray](https://xtls.github.io/en/config/dns.html). [Код Xray 26.11.9](https://github.com/XTLS/Xray-core/blob/v26.11.9/app/dns/nameserver_doh.go) передаёт обычный https через маршрутизатор ядра. Нужно подтвердить его поведение на живом стенде.

В auto старые 1.1.1.1 и 8.8.8.8 на стандартном порту преобразуются в DoH в памяти. Маршрут определяется ролью запроса. Для прямого и основного DoH на одном IP должны различаться выходы. В selective маршрут видео и остального HTTPS сохраняется. В strict порт 53 из LAN перехватывается и для bypass_hosts. При отказе ядра и после disable в strict порту 53 запрещён выход из LAN. В auto и manual исключения и открытая пересылка вне перехвата сохраняются. DNS самого приложения поверх HTTPS и DNS других сетей сюда не входят.

Родитель получил TREE и PAIR, но в отчёте отсутствуют кеш Qt и сохранённый JUnit. Для DNS они не нужны. Подготовьте новый кеш и контрольный прогон как отдельный результат, если есть ресурсы. Старые файлы, суммы и результаты не заменять. В отчёте 9adc40bc в строке PIN неверно назван родитель f6e5b045. В Git это 1d414302. Зафиксируйте фактическую цепочку.

## A. Привязка на хосте

В полной копии репозитория задайте TASK_SHA из NEXT_STEP и абсолютный XGW_NOBLE_IMAGE. XGW_XRAY_BIN указывает на ранее проверенный стендовый Xray с двумя файлами геоданных рядом. Когда их нет, пропустите только зависящие от ядра тесты. Проверьте свободное место перед созданием дисков. Используйте отдельный новый каталог для свидетельств, без очистки других заданий.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?}
code=37e83ae728b910a4d164e56678cecd4558127e5e
parent=8510bc167cd52cbfecad5e4c7f388e01c0551397
report=9adc40bc005b8c4b856d2e5c1a018edf3875076e
prior=9078664a45009956dfaf59c3cc412e6d5285eed2
pair=docs/reports/p1-freepool-qt-ci-2026-12-26-8510bc16
base=28b7e78f0f19597d709069451b0e5ec9fd47562b
ref=refs/heads/codex/dns-protection-20261226
card=docs/handoff/P1-DNS-PROTECTION-THINKCENTRE-2026-12-26.md
bundle=docs/handoff/artifacts/xgw-p1-dns-protection.bundle
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "${XGW_NOBLE_IMAGE:?}" = /* ]]
test "$(git rev-parse --is-shallow-repository)" = false
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^^")" = "$prior"
test "$(git rev-parse "$parent^")" = f6e5b0455847aafe9669dac2778f59561fb8ae54
test "$(git rev-parse "$parent^^")" = 1d414302dc31b44a379a5fec536748c02f7b9a9a
for file in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$report:$pair.md" | sha256sum | grep -Fx 'f60de3c2cbaf49c490ad54dd5664726ac41f815755036cef15cafaa49cf46614  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '0c9459d989580da33f071079729e8f0d718d81aaee9d9186d44fa6e16c123cf9  -'
git show "$prior:docs/handoff/artifacts/xgw-p1-freepool-qt-ci.bundle" |
    sha256sum | grep -Fx '1b62032b08a322a8de2d5520e9d7525fff56971f03740acc45c7c0994d4b7e13  -'
pin=$(mktemp -d /var/tmp/xgw-dns.XXXXXXXX)
mkdir "$pin"/{input,prep,tools}
git show "$task:$card" | sha256sum | tee "$pin/card.sha256"
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 6b60181ea2173f0e52f839849c0ee08f62d8d921966ac17a04a79dbd744ebbf4 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/input/changed"
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '8cb0fc9de744022b4fc563eff23222fe122ded75b464cb2aa249f9f304aba597  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/reference.tar" "$base"
cat >"$pin/input/sources.sha256" <<'FILES'
6ad6a7daec4fa8739838a3f43963632e5e6ef72cb1ac8c9624766eea3322247b  candidate.tar
356ea53b1dd0b399a9b1968e59c7d0a0614c180c06fa15f847d68372caf1563f  reference.tar
c67ab9b8138243fcb0b124d4eb776ec04f2846678e711f98f7e5d244b107bef3  changed
FILES
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/tools" docs/helpers tests/requirements-ci.txt
cp "$pin/tools/docs/helpers/"{noble_vm_baseline.sh,noble_qt_environment.sh} "$pin/prep/"
cp "$pin/tools/tests/requirements-ci.txt" "$pin/prep/"
(cd "$pin/prep" && sha256sum --strict -c - <<'FILES'
434afb1230cb37cca2fab3cb6b4e7dab51653346c5e35f7bad0983d53e7f6c86  noble_vm_baseline.sh
4633a5dc1d17628c253214b21bfbb16ca139567df1e6dff57b3dfd917fb0bf98  noble_qt_environment.sh
7da683297b156e0e3e436792da3b7cc7e8a7caead401717118244e8922ca9918  requirements-ci.txt
FILES
)
if [[ "${XGW_XRAY_BIN:-}" = /* && -f "$XGW_XRAY_BIN" &&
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
image=$(realpath "$XGW_NOBLE_IMAGE")
image_sha=b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747
printf '%s  %s\n' "$image_sha" "$image" >"$pin/image.sha256"
sha256sum --strict -c "$pin/image.sha256"
df -h "$pin"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin/prepare.qcow2"
echo PIN=PASS
~~~

## B. Подготовка одноразовой VM

Используйте обычный запуск QEMU пользователя без проброса портов, домашнего каталога и устройств хоста. Задайте уникальный instance-id при каждой новой подготовке. Сеть для получения пакетов допустима только при подготовке чистого гостя. В эту фазу подключайте только prep из A для чтения и отдельный диск для инвентаря. Исходники XGW, ядро и тестовые данные к этому запуску не подключайте. Ориентир по Qt — [схема подготовки и запечатывания](https://github.com/1521572-lang/xgw/blob/08589834948d3f643a57dc334233d1c3f6186b85/docs/handoff/P2-NOBLE-QT-IMAGE-REUSE-THINKCENTRE-2026-12-19.md). В госте задайте пути PREP_IN и PREP_OUT к этим двум дискам.

~~~bash
set -euo pipefail
[[ "$EUID" != 0 && "${PREP_IN:?}" = /* && "${PREP_OUT:?}" = /* ]]
systemd-detect-virt --vm --quiet
. /etc/os-release
[[ "$ID" = ubuntu && "$VERSION_ID" = 24.04 && "$(uname -m)" = x86_64 ]]
[[ "$(findmnt -no OPTIONS --target "$PREP_IN")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$PREP_OUT")" = "$PREP_OUT"
sudo -n apt-get update
sudo -n apt-get install -y --no-install-recommends python3-venv openssl nftables iproute2 nodejs
/usr/bin/python3 -m venv --system-site-packages "$HOME/dns-env"
TEST_PY="$HOME/dns-env/bin/python"
"$TEST_PY" -m pip install -r "$PREP_IN/requirements-ci.txt"
node --version
bash "$PREP_IN/noble_vm_baseline.sh"
if sudo -n apt-get install -y python3-pyqt6 python3-pyqt6.qtsvg xvfb xauth dbus-x11 \
    libxcb-cursor0 libxcb-xinerama0 x11-utils libxkbcommon-x11-0 libgl1 libegl1 \
    trayer xdotool make gcc pkg-config liblua5.4-dev libnetfilter-queue-dev \
    libnfnetlink-dev libmnl-dev libcap-dev zlib1g-dev &&
    bash "$PREP_IN/noble_qt_environment.sh" "$TEST_PY" >"$PREP_OUT/environment.txt"; then
    sha256sum "$PREP_OUT/environment.txt"
else
    echo QT_PREPARE=BLOCKED
fi
sync
sudo -n systemctl poweroff
~~~

Если пакеты уже есть в базовом госте или доступны из проверенных локальных колёс, используйте их с теми же версиями. При недоступном Qt выполните DNS с Python 3.12 и pytest 8.4.2. При отсутствии Node отдельно выполните Python и nft. При любом исходе выключите подготовительную VM и дождитесь выхода QEMU. Укажите на хосте PREP_SERIAL_LOG и PREP_QEMU_RC. После успешной подготовки Qt задайте PREP_ENVIRONMENT как путь к выгруженному environment.txt. При нехватке места на запечатывание сначала сохраните проверку DNS в дочернем слое подготовленного диска. Все qcow2 должны быть закрыты до сверки и копирования.

~~~bash
set -euo pipefail
[[ "$EUID" != 0 && "${PREP_SERIAL_LOG:?}" = /* && "${PREP_QEMU_RC:?}" = 0 ]]
cd "$pin/tools"
sha256sum --strict -c "$pin/image.sha256"
qemu-img check -f qcow2 "$pin/prepare.qcow2"
/usr/bin/python3 -I -B docs/helpers/noble_vm_shutdown.py --serial-log "$PREP_SERIAL_LOG" \
    --qemu-exit "$PREP_QEMU_RC" --image-check-exit 0 | tee "$pin/PREP_SHUTDOWN.json"
helper=(env PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image)
if [[ -n "${PREP_ENVIRONMENT:-}" && -s "$PREP_ENVIRONMENT" && "${SAVE_CACHE:-yes}" = yes ]]; then
    env_sha=$(sha256sum "$PREP_ENVIRONMENT" | cut -d' ' -f1)
    "${helper[@]}" seal --accepted "$image" --prepared "$pin/prepare.qcow2" \
        --accepted-sha256 "$image_sha" --cache "$pin/cache" --environment "$PREP_ENVIRONMENT" \
        --environment-sha256 "$env_sha" --serial-log "$PREP_SERIAL_LOG" \
        --qemu-exit "$PREP_QEMU_RC" | tee "$pin/SEALED.json"
    cache_sha=$(sha256sum "$pin/cache/unit-qt-base.qcow2" | cut -d' ' -f1)
    sha256sum "$pin/cache/"* >"$pin/cache.sha256"
    "${helper[@]}" overlay --cache "$pin/cache" --accepted-sha256 "$image_sha" \
        --image-sha256 "$cache_sha" --environment-sha256 "$env_sha" --work "$pin/dns"
else
    mkdir "$pin/dns"
    qemu-img create -f qcow2 -F qcow2 -b "$pin/prepare.qcow2" "$pin/dns/trial.qcow2"
fi
~~~

## C. Изолированная проверка

Запускайте только `$pin/dns/trial.qcow2` с `-nic none`, без сетевого адаптера, общих каталогов и проброса портов. Диск `$pin/input` только для чтения. Отдельный диск для результатов. На госте задайте их точки монтирования XGW_INPUT_DIR и XGW_RESULT_DIR. Действия с sudo относятся только к виртуальной машине. Не запускайте тесты в исходном образе или в подготовительном слое.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${XGW_RESULT_DIR:?}" = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
TEST_PY="$HOME/dns-env/bin/python"
test -x "$TEST_PY"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
work=$(mktemp -d /tmp/dns.XXXXXX)
out="$XGW_RESULT_DIR/p1-dns-protection-2026-12-26-37e83ae7"
mkdir "$out" "$work"/{src,home,tmp,run,bin}
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest | tee "$out/OFFLINE.log"
cat /proc/sys/kernel/random/boot_id >"$out/boot-id"
ip netns list >"$out/ns-before"
phase() {
    local label=$1 rc=0 start=$SECONDS
    shift
    "$@" >"$out/$label.log" 2>&1 || rc=$?
    printf '%s RC=%s seconds=%s\n' "$label" "$rc" "$((SECONDS-start))" | tee -a "$out/rc.log"
}
focus() {
    local name=$1
    shift
    phase "$name" env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
        XDG_RUNTIME_DIR="$work/run" PYTHONPATH=.:src:tests XGW_ROOT="$work/root-$name" \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
        timeout -k 10s 20m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
        -v -ra --tb=short --junitxml="$out/$name.xml" "$@"
}
focus TARGET tests/test_dns_protection.py \
    tests/test_net.py::test_strict_dns_waits_for_the_applied_generation_and_recovers
focus FETCH tests/test_fetch.py tests/test_config.py tests/test_engine.py \
    tests/test_tspu.py tests/test_diag.py
focus ROUTING tests/test_generator.py tests/test_diff.py tests/test_net.py tests/test_nft.py \
    tests/test_freepool_traffic.py tests/test_appapi.py tests/test_zapret2.py -k 'not real_nft'
if command -v node; then
    phase WEB timeout -k 5s 3m node --test tests/test_panel_reads_web.cjs
else
    echo WEB=BLOCKED | tee -a "$out/rc.log"
fi
guest_root=(sudo -n /usr/bin/timeout -k 20s 12m /usr/bin/env \
    "PATH=/usr/sbin:/usr/bin:/sbin:/bin" "PYTHONPATH=$work/src:$work/src/src:$work/src/tests" \
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1)
phase NFT "${guest_root[@]}" "XGW_ROOT=$work/fake-root" "$TEST_PY" -B -P -m pytest \
    -o addopts= -p no:cacheprovider -v -ra --tb=short -k real_nft \
    --junitxml="$work/NFT.xml" tests/test_nft.py
if [[ -f "$XGW_INPUT_DIR/xray" ]]; then
    install -m 0700 "$XGW_INPUT_DIR/xray" "$work/bin/xray"
    install -m 0600 "$XGW_INPUT_DIR/"{geoip.dat,geosite.dat} "$work/bin/"
    for file in xray geoip.dat geosite.dat; do cmp "$XGW_INPUT_DIR/$file" "$work/bin/$file"; done
    phase XRAY "${guest_root[@]}" "XGW_XRAY_BIN=$work/bin/xray" "$TEST_PY" -B -P -m pytest \
        -o addopts= -p no:cacheprovider -v -ra --tb=short --basetemp="$work/x" \
        --junitxml="$work/XRAY.xml" tests/stand/test_stand_dns_protection.py
    phase COMPAT "${guest_root[@]}" "XGW_XRAY_BIN=$work/bin/xray" "$TEST_PY" -B -P -m pytest \
        -o addopts= -p no:cacheprovider -v -ra --tb=short --basetemp="$work/c" \
        --junitxml="$work/COMPAT.xml" tests/stand/test_stand_dns_route.py \
        tests/stand/test_stand_server_dns.py
else
    echo XRAY=BLOCKED COMPAT=BLOCKED | tee -a "$out/rc.log"
fi
for name in NFT XRAY COMPAT; do
    if [[ -f "$work/$name.xml" ]]; then sudo -n cat "$work/$name.xml" >"$out/$name.xml"; fi
done
ip netns list >"$out/ns-after"
phase CLEANUP diff -u "$out/ns-before" "$out/ns-after"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
test "$(cat "$out/boot-id")" = "$(cat /proc/sys/kernel/random/boot_id)"
(cd "$out" && sha256sum ./*.xml ./*.log >DNS.sha256 && sha256sum --strict -c DNS.sha256)
sync
~~~

Проверьте JUnit и RC каждой фазы. Любой фактический отказ сохраняйте вместе с первой причиной. Пропуск обязательного сценария означает BLOCKED. Если какой-то из старых тестов требует отдельной зависимости, укажите имя и причину. Для DNS нужны следующие свидетельства.

- TARGET охватывает миграцию без записи, ошибочный режим, строгую валидацию адресов, политику до перезапуска, раздельные маршруты, защиту от чужого ID, вопроса, порта, неверного типа DoH, TC, редиректа, ошибочного CNAME и отрицательного ответа по UDP при недоступном TLS. Проверьте согласованное отсутствие и расхождение ответов, отсутствие личных данных в сообщениях.
- FETCH и ROUTING должны сохранить существующие проверки, включая обычные пользовательские серверы, Android, VPN, selective, standalone, FreePool и отсутствие перехода от пустого пула к подписке. WEB должен убрать предупреждение, когда свежая пара ответов согласуется. В NFT отдельно найдите три strict-сценария.
- XRAY требует 1/1 без пропуска. Получить различные ответы от /vpn и /direct на одном IP по HTTP/2 в изолированных пространствах имён. Проверить TCP и UDP, адрес шлюза и два внешних адреса, обычное устройство и bypass_hosts. Проверить обычный HTTP через VPN и прямой выход исключения. На стороне имитации провайдера счётчик TCP/UDP 53 равен нулю, в том числе после отключения DoH, остановки Xray и disable. Подменять этот тест просмотром JSON нельзя.
- COMPAT требует две проверки смены WAN и одну проверку TLS с тёплым и холодным стартом. Перед завершением проверьте, что процессов стенда и новых netns не осталось. Сохраните коды, длительности, счётчики passed/failed/errors/skipped, хеши JUnit и журналов на локальном диске.

## D. Восстановление контрольного JUnit отдельно от DNS

При успешном запечатывании нового кеша и наличии места используйте второй чистый оверлей от того же кеша. Сначала выключите гостя C и пройдите E. Для второго оверлея повторите команду overlay из B с `--work "$pin/ref"`. Запуск также с `-nic none`, исходники только из reference.tar. Тот же путь к Python. При отсутствии ресурсов укажите REFERENCE=BLOCKED, независимо от DNS. Цель — новый сопоставимый результат на прежнем [исходном коде](https://github.com/1521572-lang/xgw/commit/28b7e78f0f19597d709069451b0e5ec9fd47562b). Утраченному JUnit с SHA-256 `1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b` он не тождественен. Не присваивайте ему старую сумму. Исходная приёмка 8510bc16 остаётся открытой до сравнения по именам.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${XGW_RESULT_DIR:?}" = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
TEST_PY="$HOME/dns-env/bin/python"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
work=$(mktemp -d /tmp/ref.XXXXXX)
out="$XGW_RESULT_DIR/qt-reference-28b7e78f"
mkdir "$out"
tar -xf "$XGW_INPUT_DIR/reference.tar" -C "$work"
cd "$work"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest | tee "$out/OFFLINE.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/before.txt"
cat /proc/sys/kernel/random/boot_id >"$out/boot-id"
rc=0
timeout -k 20s 65m bash tests/run_unit_ci.sh "$TEST_PY" "$out/unit-qt" \
    >"$out/UNIT_QT.log" 2>&1 || rc=$?
summary=0
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_ci_summary "$out/unit-qt" \
    >"$out/summary.json" || summary=$?
printf 'REFERENCE RC=%s SUMMARY RC=%s\n' "$rc" "$summary"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/after.txt"
cmp "$out/before.txt" "$out/after.txt"
(cd "$out" && sha256sum unit-qt/*.xml before.txt after.txt summary.json >REFERENCE.sha256 &&
    sha256sum --strict -c REFERENCE.sha256)
sync
~~~

Для REFERENCE нужны оба RC=0, 5 844 разных случая, 5 748 успешных, 96 пропусков, совпадающий с инвентарём B хеш before/after и отдельный boot_id. Любое отличие перечислите. Сохраните все XML, контрольные суммы и инвентарь локально для следующего ТЗ.

## E. Завершение каждого тестового запуска

При любом исходе в госте сохраните выбранные результаты, выполните sync и один `sudo -n systemctl poweroff`. Дождитесь выхода QEMU. Укажите на хосте PASS_ID=dns или ref, QEMU_RC и XGW_SERIAL_LOG от этого запуска. Проверьте отдельно оба запуска, если их было два. Оверлеи после выключения повторно не загружать.

~~~bash
set -euo pipefail
[[ "$EUID" != 0 && "${PASS_ID:?}" =~ ^(dns|ref)$ && "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
check_rc=0
qemu-img check -f qcow2 "$pin/$PASS_ID/trial.qcow2" || check_rc=$?
/usr/bin/python3 -I -B "$pin/tools/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$check_rc" \
    | tee "$pin/$PASS_ID/SHUTDOWN.json"
sha256sum --strict -c "$pin/image.sha256"
if [[ -s "$pin/cache.sha256" ]]; then sha256sum --strict -c "$pin/cache.sha256"; fi
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
~~~

## F. Публикация

В `docs/thinkcentre-updates` одним коммитом опубликуйте `docs/reports/p1-dns-protection-2026-12-26-37e83ae7.{md,json}` по schema=1. Включите job_id, task_sha из NEXT_STEP, card_sha256, candidate, parent, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, prior_report_sha, prior_task_sha, суммы Markdown и JSON предыдущего отчёта, версии и время UTC. В outcomes и phases отразите PIN, PREPARE, OFFLINE, TARGET, FETCH, ROUTING, WEB, NFT, XRAY, COMPAT, CLEANUP, SHUTDOWN и независимые CACHE, REFERENCE, REF_SHUTDOWN. Для каждой VM нужны время выхода QEMU и результат выключения. Для полученного кеша нужны SHA-256 qcow2, записи JSON и инвентаря. Для REFERENCE нужны суммы JUnit, coverage, манифеста и факт сохранения доступных входов.

Разделите DNS и восстановление Qt. PASS по DNS требует успешных обязательных фаз C и E. Неподтверждённое отмечайте BLOCKED, ошибки — FAIL. Укажите оба результата даже при частичной блокировке. HOST_SUDO, HOST_RELOAD, HOST_READY и APPLY остаются SKIPPED, LIVE_YOUTUBE и DAY_SELECTIVE остаются NOT_RUN. Не публикуйте исходные журналы, архивы VM, сертификаты, ключи, локальные пути, адреса реальных клиентов или домены подписок. Поставку для нового кандидата не собирайте. Архив `5e1b0a58…` относится к родителю и изменений DNS не содержит.
