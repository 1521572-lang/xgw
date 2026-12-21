# ThinkCentre · P1 · Установка и откат архива с веб-фильтром FreePool в одноразовой VM

Flash, используйте две сохранённые поставки. [Архив с фильтром «Отвечают»](https://github.com/1521572-lang/xgw/blob/3438f4649edaf3035e18496dcf444c1d7766ef58/docs/reports/2026-12-21T1805Z_p1-freepool-web-archive.md) принят с учётом [повторной проверки 9/9](https://github.com/1521572-lang/xgw/blob/288ad6c45132f4a7d05ef78f16b9bdc2f8d165fc/docs/reports/p1-freepool-web-regression-recheck-2026-12-21-bcb802ca.md). База обновления и отката — v0.2.0. В кандидате изменились только стенд, помощник аудита и его тесты. Архивы имеют одинаковое имя. Сохраните прежний промежуточный архив `7925cdf1…` отдельно. Сборку, браузеры, Node и GUI-тесты из прежних ТЗ не повторяйте.

Установка, перезагрузка контейнера, восстановление и удаление относятся только к вложенному стенду одноразовой Ubuntu 24.04 VM. На хосте не использовать sudo, не менять приоритет, не обращаться к рабочей установке, службам, панели, БД, журналам и резервной копии. Никаких запросов к реальным подпискам или сайтам для проверки трафика. `APPLY=SKIPPED`. Опубликуйте один обезличенный отчёт при любом исходе.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-freepool-web-rollback-2026-12-21-fd0bcdb4` |
| Отчёт архива и его ТЗ | `3438f4649edaf3035e18496dcf444c1d7766ef58` и `9ff3e9f790e011c04fe81c125a12bbbb164da36d` |
| Отчёт повтора и его ТЗ | `288ad6c45132f4a7d05ef78f16b9bdc2f8d165fc` и `c39bd689f81a98f32b2fd6b2cfc9649752d19473` |
| Кандидат со стендом | `fd0bcdb4c342b5a33bdc51d48b91e52d881379d3` |
| Родитель и кандидат архива | `bcb802ca4678ee87d10c05cf91ba3ee2e4a75764` |
| Ref бандла | `refs/heads/codex/freepool-web-rollback-20261221` |
| Бандл | `docs/handoff/artifacts/xgw-p1-freepool-web-rollback.bundle` |
| SHA-256 бандла | `1e84cb9d39be9868a9955a86d4ee1eceb7dc6f2f9355dc2a728535d01bc083a6` |
| SHA-256 candidate.tar | `689221358e2fa1791ce79484d6686b869768dc42049a54cda716453504c0cd0c` |
| SHA-256 архива обновления, размер | `8d80e276da5feee05e113bf67421fa7fbede82b42c98268d7ecc66d0abc59389`, 2 213 829 байт |
| [Базовый архив v0.2.0](https://github.com/1521572-lang/xgw/releases/tag/v0.2.0), SHA-256 и размер | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, 2 210 773 байта |
| База по последнему отчёту установки | `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1`, отпечаток Qt `567839ff1b755248` |
| Xray 26.11.9, SHA-256 исполняемого файла | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| sing-box 1.14.9, SHA-256 исполняемого файла | `82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f` |

Задание ручное до регистрации рецептуры и подписанной карточки на ThinkCentre. Установка в рабочую систему, перечитывание systemd хоста, слияние, тег и выпуск не назначены. Решение `SYSTEMD_RELOAD_PENDING` остаётся за владельцем.

## A. Закрепление

В тестовом клоне задайте `TASK_SHA` по опубликованному коммиту ТЗ. Передайте кандидат, оба архива и два ранее проверенных бинарника ядер с файлами geoip.dat и geosite.dat из принятого комплекта Xray на отдельном диске только для чтения. Назовите архивы на диске `baseline.tar.gz` и `upgrade.tar.gz`, бинарники — `xray` и `sing-box`. Храните эти файлы и контрольные суммы в каталоге входов стенда.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 ]]
test "$(git rev-parse --is-shallow-repository)" = false
code=fd0bcdb4c342b5a33bdc51d48b91e52d881379d3
parent=bcb802ca4678ee87d10c05cf91ba3ee2e4a75764
report=288ad6c45132f4a7d05ef78f16b9bdc2f8d165fc
ref=refs/heads/codex/freepool-web-rollback-20261221
card=docs/handoff/P1-FREEPOOL-WEB-ROLLBACK-THINKCENTRE-2026-12-21.md
bundle=docs/handoff/artifacts/xgw-p1-freepool-web-rollback.bundle
pin=$(mktemp -d /var/tmp/xgw-freepool-web-rollback.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$report^")" = c39bd689f81a98f32b2fd6b2cfc9649752d19473
test "$(git rev-parse "$report^^")" = 3438f4649edaf3035e18496dcf444c1d7766ef58
git merge-base --is-ancestor 9ff3e9f790e011c04fe81c125a12bbbb164da36d 3438f4649edaf3035e18496dcf444c1d7766ef58
git show 9ff3e9f790e011c04fe81c125a12bbbb164da36d:docs/handoff/artifacts/xgw-p1-freepool-web-archive.bundle | sha256sum | grep -Fx 'f08d8a8b62fa61d0f6df9a794361ebdcfd12d39354fffef4c8fc57c7ee419cf2  -'
git show 3438f4649edaf3035e18496dcf444c1d7766ef58:docs/reports/2026-12-21T1805Z_p1-freepool-web-archive.md | sha256sum | grep -Fx 'd54f8e673a55dfd5ef2130ab43cd7fad80d39c38e2186bbeab15be97829b6848  -'
git show c39bd689f81a98f32b2fd6b2cfc9649752d19473:docs/handoff/P1-FREEPOOL-WEB-REGRESSION-RECHECK-THINKCENTRE-2026-12-21.md | sha256sum | grep -Fx '7059a57c06c52d33769dc7cd1b271d0fc02c548f77fed97ba32b145c1106b14b  -'
pair=docs/reports/p1-freepool-web-regression-recheck-2026-12-21-bcb802ca
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" | sha256sum | grep -Fx 'f2636a9133e246c7fee0da3429f39df475846b2876d7a747e5de832c0775baf0  -'
git show "$report:$pair.json" | sha256sum | grep -Fx 'ae274bf0bd351f8eefd1139749bd19961cdaab910931e3b079bd9d7d92e82174  -'
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'e7a2fe6429a09a8542834f6e3b3811889e781fbed258cd9d8f3bafd8616595c9  -'
git merge-base --is-ancestor "$report" "$task"
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' 1e84cb9d39be9868a9955a86d4ee1eceb7dc6f2f9355dc2a728535d01bc083a6 \
    "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed.txt"
printf '%s\n' docs/helpers/release_web_rollback.py tests/stand/test_machine.py \
    tests/test_release_web_rollback.py | diff - "$pin/changed.txt"
git diff --exit-code "$parent" "$code" -- src vpn_ui packaging third_party
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
cat >"$pin/input/sources.sha256" <<'SUMS'
689221358e2fa1791ce79484d6686b869768dc42049a54cda716453504c0cd0c  candidate.tar
ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236  baseline.tar.gz
8d80e276da5feee05e113bf67421fa7fbede82b42c98268d7ecc66d0abc59389  upgrade.tar.gz
e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d  xray
82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f  sing-box
283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4  geoip.dat
daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7  geosite.dat
SUMS
printf 'INPUT_DIR=%s\n' "$pin/input"
sha256sum "$pin/input/sources.sha256"
~~~

Используйте копии из предыдущих приёмок. Задайте абсолютные пути `XGW_BASELINE_ARCHIVE`, `XGW_UPGRADE_ARCHIVE`, `XGW_XRAY_BIN`, `XGW_SINGBOX_BIN` и `XGW_NOBLE_IMAGE`. Рядом с Xray нужны оба файла геоданных. Сверьте все семь сумм до передачи диска гостю. При недостающих или несовпадающих входах остановите зависимые шаги. Рабочие файлы ThinkCentre как источник не использовать.

~~~bash
set -euo pipefail
[[ "$EUID" != 0 && "${XGW_NOBLE_IMAGE:?}" = /* && "${XGW_XRAY_BIN:?}" = /* ]]
install -m 0400 -- "${XGW_BASELINE_ARCHIVE:?}" "$pin/input/baseline.tar.gz"
install -m 0400 -- "${XGW_UPGRADE_ARCHIVE:?}" "$pin/input/upgrade.tar.gz"
install -m 0400 -- "${XGW_XRAY_BIN:?}" "$pin/input/xray"
for geo in geoip.dat geosite.dat; do
    install -m 0400 -- "${XGW_XRAY_BIN%/*}/$geo" "$pin/input/$geo"
done
install -m 0400 -- "${XGW_SINGBOX_BIN:?}" "$pin/input/sing-box"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
test "$(stat -c %s "$pin/input/baseline.tar.gz")" = 2210773
test "$(stat -c %s "$pin/input/upgrade.tar.gz")" = 2213829
git show "$code:docs/helpers/noble_vm_shutdown.py" >"$pin/shutdown.py"
printf '%s  %s\n' c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8 "$pin/shutdown.py" | sha256sum --strict -c -
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$XGW_NOBLE_IMAGE" >"$pin/accepted-image.sha256"
sha256sum --strict -c "$pin/accepted-image.sha256"
cache_dir=${XGW_QT_CACHE_DIR:?Укажите ранее принятый кеш Qt}
[[ "$cache_dir" = /* && -d "$cache_dir" ]]
printf '%s  %s\n' 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb "$cache_dir/unit-qt-base.qcow2" \
    cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$cache_dir/unit-qt-environment.txt" \
    dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253 "$cache_dir/unit-qt-base.json" >"$pin/cache.sha256"
sha256sum --strict -c -- "$pin/cache.sha256"
mkdir -- "$pin/candidate"
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
(
    cd "$pin/candidate"
    PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.noble_qt_image overlay \
        --cache "$cache_dir" --accepted-sha256 b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
        --image-sha256 5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb \
        --environment-sha256 cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 \
        --work "$pin/system" | tee "$pin/TRIAL.json"
)
printf 'PIN=PASS IMAGE=PASS\n'
~~~

## B. Что проверяет стенд

При FRESH в базе нет записей `netcheck` и `zapret2_probe_budget`. При PREVIOUS один раз в существующую БД вложенного стенда вносятся две синтетические записи. Существующие ключи перезаписывать запрещено. Во всех дальнейших фазах требуется точное совпадение исходных строк и представления панели. Стенд сопоставляет уже полученный через HTTP ответ `GET /api/state` с метаданными через подключение SQLite только для чтения. Проверяются последняя длительность диагностики 0,125 с, расход 123 456 байт, остаток, лимит, время сброса, доступность событий и пустое закрепление. При переходе через полночь UTC ожидается `NEXT_DAY` с нулевым расходом в интерфейсе и сохранённой записью предыдущего дня в БД. Не менять часы. Отдельно проверяются пути и байты установленных `panel.py` и `panel_netcheck.py`.

При `XGW_TEST_RELEASE_FREEPOOL_WEB=1` стенд дополнительно запрашивает `/app.css` на каждом этапе, отдельно отклоняет неполную установку без `app.css` и без `app.js`. Отказ без `index.html` сохраняется. Сверяйте HTTP-ответы с установленными файлами и соответствующим архивом. Переход на новые ресурсы допустим только при FRESH и UPGRADE. В остальных состояниях нужны исходные ресурсы v0.2.0. Для проверки внешние подключения не нужны.

## C. Прогон внутри одноразовой VM

Используйте `$pin/system/trial.qcow2` по [схеме предыдущей репетиции](https://github.com/1521572-lang/xgw/blob/ad16064f0894fd4b1e998defec5b016a3799c0eb/docs/reports/2026-12-21T1100Z_p1-panel-snapshot-rollback.md). Пакеты при необходимости подготовьте в этом дочернем образе до подключения диска входов. После подготовки штатно выключите гостя, дождитесь QEMU RC=0, проверьте `qemu-img check`. Основной гость запускайте с `-nic none`. Монтируйте отдельный диск входов с `readonly=on` и `ro,noatime`. Укажите `XGW_INPUT_DIR` на этом диске и абсолютный `TEST_PY` из принятого окружения. Вложенный стенд systemd-nspawn использует локальную имитацию сети. Команды sudo этого раздела относятся исключительно к гостю. Запускайте блоки целиком, не переносите проверку журнала в самодельный скрипт.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
boot_id=$(cat /proc/sys/kernel/random/boot_id)
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw && ! -e /etc/xgw && ! -e /var/lib/xgw ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /var/tmp/xgw-freepool-web-rollback.XXXXXXXX)
printf 'WORK=%s\n' "$work"
printf '%s  %s\n' d2164206c5908afcfff56ba796e9bcbf42f1c1a3fbd9aea6c51aef40991b4e34 "$XGW_INPUT_DIR/sources.sha256" | sha256sum --strict -c -
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
test "$(stat -c %s "$XGW_INPUT_DIR/baseline.tar.gz")" = 2210773
test "$(stat -c %s "$XGW_INPUT_DIR/upgrade.tar.gz")" = 2213829
mkdir -m 700 -- "$work/candidate" "$work/baseline" "$work/xray" "$work/sing-box"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
tar -xzf "$XGW_INPUT_DIR/baseline.tar.gz" -C "$work/baseline"
install -m 0700 -- "$XGW_INPUT_DIR/xray" "$work/xray/xray"
for geo in geoip.dat geosite.dat; do
    install -m 0600 -- "$XGW_INPUT_DIR/$geo" "$work/xray/$geo"
    cmp -- "$XGW_INPUT_DIR/$geo" "$work/xray/$geo"
done
install -m 0700 -- "$XGW_INPUT_DIR/sing-box" "$work/sing-box/sing-box"
cd "$work/candidate"
sha256sum --strict -c - <<'FILES'
842078d68916f63fac02e4dc525d1536548c726948afed88a86c81dc3117453b  tests/stand/test_machine.py
69c364ef0b375a63bc05ec305784a7b8ed43fd89c0a7fb2e3bb28cfcd5c2a04f  docs/helpers/release_web_rollback.py
6787624df94d991d38589c30f915d8b8d6650f90faea3f0cbedce44bb70f39d5  tests/test_release_web_rollback.py
c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8  docs/helpers/noble_vm_shutdown.py
FILES
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/PACKAGES.log"
for package in systemd-container network-manager iproute2 nftables ufw dnsmasq-base \
    sstp-client curl dnsutils openssl liblua5.4-0 libnetfilter-queue1 libnfnetlink0 libmnl0 zlib1g; do
    test "$(dpkg-query -W -f='${db:Status-Status}' "$package")" = installed
done
for tool in systemd-nspawn machinectl nsenter ip nft nmcli ufw dnsmasq sstpc curl rg; do
    command -v "$tool"
done
test_rc=0
PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 180s "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    --junitxml="$work/TARGET.xml" tests/test_noble_stand_cleanup.py tests/test_noble_vm_shutdown.py \
    tests/test_release_panel_snapshot.py tests/test_release_web_rollback.py \
    2>&1 | tee "$work/TARGET.log" || test_rc=$?
printf 'TARGET RC=%s\n' "$test_rc"
machine_root="/var/lib/xgw-freepool-web-rollback.${work##*.}"
observer="$work/candidate/docs/helpers/noble_stand_cleanup.py"
sudo -n /usr/bin/machinectl --version >/dev/null
/usr/bin/python3 -I -B "$observer" --root "$machine_root" | tee "$work/CLEANUP-BEFORE.json"
[[ ! -e "$machine_root" ]]
system_rc=0
sudo -n /usr/bin/timeout -k 30s 45m /usr/bin/env \
    "PYTHONPATH=$work/candidate/src:$work/candidate" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    "XGW_XRAY_BIN=$work/xray/xray" "XGW_SINGBOX_BIN=$work/sing-box/sing-box" \
    "XGW_MACHINE_DIR=$machine_root" "XGW_TEST_PREVIOUS_SOURCE=$work/baseline/xgw" \
    "XGW_TEST_RELEASE_ARCHIVE=$XGW_INPUT_DIR/upgrade.tar.gz" XGW_TEST_RELEASE_PANEL_GATE=1 \
    XGW_TEST_ALLOW_NEWER_CORES=1 XGW_TEST_RELEASE_GUI_CATALOG=1 XGW_TEST_RELEASE_YOUTUBE_SELECTIVE=1 \
    XGW_TEST_RELEASE_PANEL_SNAPSHOT=1 XGW_TEST_RELEASE_PANEL_HTTP=1 XGW_TEST_RELEASE_UNIT_TRANSITION=1 \
    XGW_TEST_RELEASE_FREEPOOL_WEB=1 \
    XGW_TEST_RELEASE_LOCAL_UNIT_ROLLBACK=1 XGW_TEST_RELEASE_GUI_SIDEBAR=1 \
    XGW_TEST_RELEASE_GUI_ASSETS=1 XGW_TEST_RELEASE_GUI_WINDOW=1 XGW_TEST_RELEASE_GUI_LOCATIONS=1 \
    "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider -ra -s --tb=short \
    --basetemp="$work/pytest" --junitxml="$work/SYSTEM-raw.xml" \
    tests/stand/test_machine.py::test_release_archive_install_upgrade_and_restore \
    2>&1 | tee "$work/SYSTEM.log" || system_rc=$?
printf 'SYSTEM RC=%s\n' "$system_rc"
cleanup_rc=0
timeout -k 5s 180s /usr/bin/python3 -I -B "$observer" --root "$machine_root" --wait-seconds 150 \
    | tee "$work/CLEANUP-AFTER.json" || cleanup_rc=$?
printf 'CLEANUP RC=%s\n' "$cleanup_rc"
if [[ "$cleanup_rc" = 0 && -d "$machine_root" && ! -L "$machine_root" ]]; then
    sudo -n /usr/bin/rmdir -- "$machine_root" || cleanup_rc=$?
fi
[[ ! -e "$machine_root" && ! -L "$machine_root" ]] || cleanup_rc=1
printf 'CLEANUP_FINAL RC=%s\n' "$cleanup_rc"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

Ожидаются `TARGET` 53/53 (6 очистка, 4 выключение, 23 снимок панели, 20 аудит отката) и `SYSTEM` 1/1 без пропусков. Стенд проверяет пять основных состояний и одиннадцать отказов неполного архива. При каждом отказе нужны код возврата 1 с указанием отсутствующего файла, сохранение PID и состояний служб, конфигурации, юнитов и доступа через тестовый VPN. Проверьте восстановление локальных юнитов и их метаданных после перезагрузки контейнера. После успешного наблюдения за очисткой разрешено удалить только оставшийся пустой каталог стенда командой `rmdir` по точному пути. При остатках ресурсов сохраните отказ.

Для аудита в том же госте прочитайте оригинальный JUnit системного прогона без изменения его прав. Помощник проверяет оба JUnit, оба архива и порядок маркеров. На всех 16 этапах ожидаются 636 файлов, проверка SQLite, совпадение комплекта Zapret2, шесть HTTP-ответов с веб-ресурсами, один маркер проверки состояния и тринадцать хешей кода и ресурсов. Поле `youtube_scope=true` должно появиться только на FRESH и UPGRADE. Во всех фазах Zapret2 выключен, VPN включён. Новый отпечаток Qt соответствует `7925cdf1…`, так как поменялись только три веб-файла. Повторять принятые прогоны из-за ошибки чтения журнала не нужно.

~~~bash
set -euo pipefail
cd "$work/candidate"
[[ "$(cat /proc/sys/kernel/random/boot_id)" = "$boot_id" ]]
if [[ -f "$work/SYSTEM-raw.xml" && ! -L "$work/SYSTEM-raw.xml" ]]; then
    if [[ -r "$work/SYSTEM-raw.xml" ]]; then
        cat -- "$work/SYSTEM-raw.xml" >"$work/SYSTEM.xml"
    else
        sudo -n /usr/bin/cat -- "$work/SYSTEM-raw.xml" >"$work/SYSTEM.xml"
    fi
fi
audit_rc=0
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_web_rollback \
    --log "$work/SYSTEM.log" --inputs "$XGW_INPUT_DIR" \
    --baseline-sha256 ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 \
    --upgrade-sha256 8d80e276da5feee05e113bf67421fa7fbede82b42c98268d7ecc66d0abc59389 \
    --baseline-stamp 567839ff1b755248 --upgrade-stamp a25bf7a2a0e6be0b \
    2>&1 | tee "$work/AUDIT.log" || audit_rc=$?
printf 'AUDIT RC=%s\n' "$audit_rc"
for output in TARGET.xml SYSTEM.xml SYSTEM.log TARGET.log AUDIT.log CLEANUP-AFTER.json; do
    if [[ -s "$work/$output" ]]; then sha256sum -- "$work/$output"; fi
done
[[ "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)" ]]
printf 'BOOT_ID_SAME=1\n'
[[ "$test_rc" = 0 && "$system_rc" = 0 && "$cleanup_rc" = 0 && "$audit_rc" = 0 ]]
~~~

## D. Выключение VM

Выполните очистку и выключение при любом исходе. Проверьте отсутствие остатков стенда по `CLEANUP-AFTER.json`, сохраните JUnit, логи и итог аудита локально. Только в одноразовой VM запросите выключение один раз командой `sudo -n systemctl poweroff`. На хосте дождитесь выхода QEMU до 480 секунд, сохраните фактический код и последовательный журнал. После остановки QEMU выполните на хосте следующие команды.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
sha256sum -- "$XGW_SERIAL_LOG" >"$pin/serial.sha256"
image_rc=0
qemu-img check -f qcow2 "$pin/system/trial.qcow2" 2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
shutdown_rc=0
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json" || shutdown_rc=$?
sha256sum --strict -c "$pin/accepted-image.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
sha256sum --strict -c "$pin/serial.sha256"
sha256sum --strict -c -- "$pin/cache.sha256"
printf 'SHUTDOWN RC=%s\n' "$shutdown_rc"
[[ "$shutdown_rc" = 0 && "$image_rc" = 0 && "$QEMU_RC" = 0 ]]
~~~

## E. Отчёт

Опубликуйте при любом исходе один обезличенный отчёт в ветке `docs/thinkcentre-updates`. Нужна пара `docs/reports/p1-freepool-web-rollback-2026-12-21-fd0bcdb4.json` и `docs/reports/p1-freepool-web-rollback-2026-12-21-fd0bcdb4.md` в одном коммите. Сохраните [формат отчёта Flash](https://github.com/1521572-lang/xgw/blob/288ad6c45132f4a7d05ef78f16b9bdc2f8d165fc/docs/reports/p1-freepool-web-regression-recheck-2026-12-21-bcb802ca.json) с `schema=1`. Укажите `job_id=p1-freepool-web-rollback-2026-12-21-fd0bcdb4`, `candidate`, `parent`, `task_sha` (полный SHA коммита публикации этого ТЗ и бандла), `bundle_sha256`, `release_sha256`, `status`, `overall`, время UTC, модель, версию обвязки, `outcomes` и `phases` с фактическими RC и длительностями. В Markdown приведите SHA предыдущего отчёта, суммы обоих архивов, бандла, исходников, бинарников ядер, геоданных, образов, JUnit и журналов. Публиковать сами логи, пути, URL входа и значения boot_id нельзя.

Укажите PIN, IMAGE, OFFLINE_GUEST, PACKAGES, TARGET, SYSTEM, AUDIT, FILES, PANEL_STATE, REJECTED, GUI, WEB, YOUTUBE_SCOPE, LAN, DB, ROLLBACK, CLEANUP и SHUTDOWN. Для JUnit дайте passed, failed, errors и skipped отдельно. Проверьте `AUDIT=PASS PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=208 PANEL_STATE=16`, распределение EMPTY/PRESERVED/NEXT_DAY и оба отпечатка Qt. Подтвердите совпадение boot_id внутри гостя, выдачу всех трёх файлов FreePool на каждом этапе, возврат к прежним байтам после отката, восстановление из локальной копии и удаление. Запишите первый результат и любые отклонения обвязки. При блокировке укажите причину и результаты доступных независимых фаз.

`HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`, `HOST_READY=SKIPPED`, `HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`. Рабочая установка и слияние в задание не входят. Сохраните оба архива и их суммы вне временного каталога для следующего этапа. Закройте стенды и удалите только временные материалы этого задания после сохранения результатов. Логи, конфигурации, URL входа и данные учётных записей оставьте локально.
