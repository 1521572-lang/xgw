# ThinkCentre · P2 · Выбор маршрута YouTube и возврат к подписке в локальном Xray

Flash, по [отчёту `5622049b`](https://github.com/1521572-lang/xgw/blob/5622049bdcef4370cc90bc400ca8fd3630f04ee4/docs/reports/p1-stable-health-pair-2026-12-22-d125812f.md) PAIR принят. Следующий шаг дополняет [проверку правил выборочной маршрутизации](https://github.com/1521572-lang/xgw/blob/dbfa96850cbcd65b8c57ac51f003c95069e5da2d/docs/reports/p2-selective-youtube-priority-r2-2026-12-21-d48d219a.md) наблюдением за выходом реального Xray. Примените один и тот же тест к старой версии с известным перекрытием порта, кандидату и коду XGW из принятого архива. Предыдущие задания на шлюзе не выполнять.

Входы HTTP CONNECT на 127.0.0.1 имитируют теги захвата и локальных прокси. Имена передаются как поля запроса. Для выбора пути используются клиентские правила XGW в исходном порядке, без правил IP, DNS и служебных входов. Xray получает только локальную тестовую конфигурацию. Стратегия AsIs, у балансировщика один локальный выход. Каждый выход перенаправлен на свой эхо-сервер внутри гостя. Контроллер получает искусственное подтверждение проверки и затем сигнал потери обработчика. Изменения правил проходят через API Xray в одном процессе. Не запускать настоящий zapret2, NFQUEUE, захват, сторонние VPN или обращения к внешним доменам. Результат ограничен выбором маршрута по имени, порту и тегу. Он не подтверждает TLS, перехват, скорость или воспроизведение YouTube.

На хосте разрешены работа с тестовым клоном, дисками и VM, сверка контрольных сумм и публикация одного обезличенного отчёта. Без sudo, изменения приоритета или класса планирования QEMU. Не обращаться к рабочему XGW, панели, настройкам, трафику, журналам и systemd хоста. Все тесты запускает Flash от обычного пользователя в одноразовой Ubuntu 24.04 VM без сети. Сборку, переустановку, перезапуск, слияние и выпуск не выполнять. `SYSTEMD_RELOAD_PENDING` остаётся открытым. Успешная регрессия не даёт разрешения изменить рабочий шлюз.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-youtube-xray-loopback-2026-12-22-28e9c8ce` |
| Предыдущий отчёт и ТЗ | `5622049bdcef4370cc90bc400ca8fd3630f04ee4` и `7f3fcd97d1b092af45c1febbb4eaa3d2fc4813d7` |
| Кандидат и родитель | `28e9c8ceeb6d73323e13b2194ebe0562a65430fb` и `d125812f5eb152d766bef93c77b419a6deaaf77f` |
| Ветка бандла | `refs/heads/codex/youtube-xray-loopback-20261222` |
| Бандл | `docs/handoff/artifacts/xgw-p2-youtube-xray-loopback.bundle` |
| SHA-256 бандла | `d135e437aa0c875519c4571a0a4e65f042c9bb46dae35f4c2483a7dad3d33e45` |
| SHA-256 candidate.tar | `1c6aa42789e21f8d531755f3042d7a4923a07a4f4eec7be0f69afe3da9c195f4` |
| SHA-256 parent.tar | `5a35fe00476fde753bf097f814192c42c08c11853a41b2cfc22744210606c543` |
| Исторический контроль и SHA-256 reference.tar | `16c0e437e02f275a1e04410e9df90b36e2a19cf6` и `e354cb610a94ac2685da48c05c5286f8c4bfb3cff0d5582266a16f8f89355425` |
| Источник обновления и отчёт репетиции | `2c511d828a6972327407b59480b124e3420a3794` и [`3d82b624c58a83b994be010b698f3876e45f0f11`](https://github.com/1521572-lang/xgw/blob/3d82b624c58a83b994be010b698f3876e45f0f11/docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md) |
| main и integration/proton-ui-20261211 | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| SHA-256 обновления, 2 214 124 байта | `efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03` |
| [Xray 26.11.9](https://github.com/1521572-lang/xgw/blob/eea2448ab81e9e8319078036644fc7197503a34f/docs/reports/2026-12-19T1715Z_p1-noble-xray-native-inventory.md) · SHA-256 ZIP | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` |
| SHA-256 ELF Xray | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` |
| SHA-256 qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| SHA-256 кеша Qt | `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb` |
| SHA-256 записи кеша и инвентаря | `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` и `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |

## A. Закрепление на хосте

До регистрации рецептуры и подписанной карточки запуск ручной. В полном тестовом клоне задайте `TASK_SHA` коммита публикации ТЗ и бандла из NEXT_STEP, абсолютные `XGW_NOBLE_IMAGE`, `XGW_QT_CACHE`, `XGW_STABLE_ARCHIVE` (принятый Xray-linux-64.zip из тестового кеша) и `XGW_UPGRADE_ARCHIVE` (принятый Linux-архив R2). При отсутствии архива XGW продолжите на двух деревьях, отметьте ARCHIVE=BLOCKED. Если нет Xray, выполните PIN и TREE по доступным материалам, отметьте зависимые фазы BLOCKED. Не использовать установленный бинарник, не менять кеш и не пересобирать архивы. При несовпадении сумм сохраните первый отказ и остановите зависимые фазы.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите SHA ТЗ}
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "${XGW_NOBLE_IMAGE:?}" = /* ]]
test "$(git rev-parse --is-shallow-repository)" = false
code=28e9c8ceeb6d73323e13b2194ebe0562a65430fb
parent=d125812f5eb152d766bef93c77b419a6deaaf77f
accepted=2c511d828a6972327407b59480b124e3420a3794
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
report=5622049bdcef4370cc90bc400ca8fd3630f04ee4
ref=refs/heads/codex/youtube-xray-loopback-20261222
card=docs/handoff/P2-YOUTUBE-XRAY-LOOPBACK-THINKCENTRE-2026-12-22.md
bundle=docs/handoff/artifacts/xgw-p2-youtube-xray-loopback.bundle
pin=$(mktemp -d /var/tmp/xgw-youtube-xray.XXXXXXXX)
mkdir -- "$pin/input"
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$parent"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^")" = 47260d7652b51b94a7e6095f61cd19cce14fd4d0
test "$(git rev-parse "$report^^")" = 7f3fcd97d1b092af45c1febbb4eaa3d2fc4813d7
pair=docs/reports/p1-stable-health-pair-2026-12-22-d125812f
for ext in md json; do
    test "$(git log -1 --format=%H "$task" -- "$pair.$ext")" = "$report"
done
git show "$report:$pair.md" | sha256sum | grep -Fx '8a985804f60e8476f1428a18328aef8cd37e8faebca137fceca0a83217f8f45f  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '9396aea3b496ae1cac4e2639dd4df04823c81a555976d9c3963f588fe650c60b  -'
git show 7f3fcd97d1b092af45c1febbb4eaa3d2fc4813d7:docs/handoff/P1-STABLE-HEALTH-PAIR-THINKCENTRE-2026-12-22.md | sha256sum | grep -Fx 'f0bf69748788122d53308a0e95e10d4374b75a641f2b79251a7d5a6a2d286f0e  -'
git show 7f3fcd97d1b092af45c1febbb4eaa3d2fc4813d7:docs/handoff/artifacts/xgw-p1-stable-health-pair.bundle | sha256sum | grep -Fx 'fa904f96cacbc94695f22dc9aed6f431fdb9ef1d80a8fcd29e0ee4955d2b5a0d  -'
git merge-base --is-ancestor 3d82b624c58a83b994be010b698f3876e45f0f11 "$report"
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.md | sha256sum | grep -Fx '0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c  -'
git show 3d82b624c58a83b994be010b698f3876e45f0f11:docs/reports/p1-selective-youtube-archive-2026-12-21-2c511d82.json | sha256sum | grep -Fx '0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8  -'
git merge-base --is-ancestor eea2448ab81e9e8319078036644fc7197503a34f "$report"
git show eea2448ab81e9e8319078036644fc7197503a34f:docs/reports/2026-12-19T1715Z_p1-noble-xray-native-inventory.md | sha256sum | grep -Fx 'f9f993d626cdf64a33c2b019df6201486f1a4da37f217131326268b4bfcb661a  -'
git merge-base --is-ancestor dbfa96850cbcd65b8c57ac51f003c95069e5da2d "$report"
git show dbfa96850cbcd65b8c57ac51f003c95069e5da2d:docs/reports/p2-selective-youtube-priority-r2-2026-12-21-d48d219a.md | sha256sum | grep -Fx 'f9744fdeb01296fd0056b15b26bfed7e2d492b294999064b68544a224320630d  -'
for path in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$path")" = "$task"
done
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' d135e437aa0c875519c4571a0a4e65f042c9bb46dae35f4c2483a7dad3d33e45 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin/changed"
printf '%s\n' tests/release_selective_loopback.py | diff - "$pin/changed"
reference=16c0e437e02f275a1e04410e9df90b36e2a19cf6
git merge-base --is-ancestor "$reference" "$accepted"
git diff --exit-code "$accepted" "$code" -- src
git diff --exit-code "$reference" "$code" -- docs/helpers/freepool_lifecycle.py tests/test_generator.py
git diff --name-only "$reference" "$code" -- src | diff - <(printf '%s\n' src/xgw/generator/builder.py src/xgw/zapret2.py)
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx '5a35fe00476fde753bf097f814192c42c08c11853a41b2cfc22744210606c543  -'
git -c tar.umask=0002 archive --format=tar -o "$pin/input/reference.tar" "$reference"
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 1c6aa42789e21f8d531755f3042d7a4923a07a4f4eec7be0f69afe3da9c195f4 candidate.tar >"$pin/input/sources.sha256"
printf '%s  %s\n' e354cb610a94ac2685da48c05c5286f8c4bfb3cff0d5582266a16f8f89355425 reference.tar >>"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
git -c http.version=HTTP/1.1 ls-remote --heads origin refs/heads/main refs/heads/integration/proton-ui-20261211 \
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
install -m 0400 -- "$XGW_QT_CACHE/unit-qt-environment.txt" "$pin/input/unit-qt-environment.txt"
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt >>"$pin/input/sources.sha256"
if [[ -z "${XGW_STABLE_ARCHIVE:-}" ]]; then
    printf 'XRAY=BLOCKED\n'
    exit 77
fi
[[ "$XGW_STABLE_ARCHIVE" = /* ]]
install -m 0400 -- "$XGW_STABLE_ARCHIVE" "$pin/input/Xray-linux-64.zip"
printf '%s  %s\n' b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82 Xray-linux-64.zip >>"$pin/input/sources.sha256"
if [[ -n "${XGW_UPGRADE_ARCHIVE:-}" ]]; then
    [[ "$XGW_UPGRADE_ARCHIVE" = /* ]]
    install -m 0400 -- "$XGW_UPGRADE_ARCHIVE" "$pin/input/upgrade.tar.gz"
    printf '%s  %s\n' efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03 upgrade.tar.gz >>"$pin/input/sources.sha256"
else
    printf 'ARCHIVE=BLOCKED\n'
fi
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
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

По `TREE.json` ожидаются `ok=true`, 710/710 входов и пустые added/removed/changed относительно `2c511d82`. История 0/7 от принятого архива и 0/32 от `30bff0ad`. При изменении голов отметьте `TARGET_HEADS=CHANGED` и продолжите на закреплённых SHA. До создания диска сверьте `sources.sha256`, наличие `shutdown.py` и контрольные суммы из каталога кеша. Сохраните первый результат каждого этапа.

## B. Изолированная VM и проверки на фикстурах

Запустите `$pin/guest/trial.qcow2` с `-nic none` и последовательным журналом с загрузки. Диск входов `$pin/input` подключите с `readonly=on` и смонтируйте `ro,noatime`. Задайте внутри VM `XGW_INPUT_DIR` на этом диске и `TEST_PY` из принятого окружения Python 3.12. Используйте один Bash для команд гостя. Не прерывайте активный прогон по интервалу опроса отчётов. Для извлечения команд из карточки сохраняйте блоки целиком, включая импорты и маркеры heredoc.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" = 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
boot_id=$(cat /proc/sys/kernel/random/boot_id)
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
printf '%s  %s\n' 1c6aa42789e21f8d531755f3042d7a4923a07a4f4eec7be0f69afe3da9c195f4 "$XGW_INPUT_DIR/candidate.tar" \
    e354cb610a94ac2685da48c05c5286f8c4bfb3cff0d5582266a16f8f89355425 "$XGW_INPUT_DIR/reference.tar" | sha256sum --strict -c -
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 "$XGW_INPUT_DIR/unit-qt-environment.txt" | sha256sum --strict -c -
work=$(mktemp -d /var/tmp/xgw-youtube-xray.XXXXXXXX)
mkdir -m 700 -- "$work/reference"
tar -xf "$XGW_INPUT_DIR/reference.tar" -C "$work/reference"
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
sha256sum --strict -c - <<'FILES'
875355ed6b7ac3cc7fabbb09f42b566418d20e9fe71a4866fef5cd71d65ba0c0  tests/release_selective_loopback.py
39036839a4a79d391b9bb99749ea28e7d3534877875c38671f7b199319d1af57  src/xgw/generator/builder.py
c9661d270ec9d4831b7131424715a9a3d8b043fabf4420a18f75ea749cfd31f5  src/xgw/zapret2.py
FILES
(cd "$work/reference" && sha256sum --strict -c - <<'FILES'
7bec2135fa465a6fe5725904af83b73ec96b6163832f858f0181814ae435454c  src/xgw/generator/builder.py
ad30182951661a54cd5eda8eda968b5d501d4ec13135f4cedb42f1e8c4c0c25f  src/xgw/zapret2.py
FILES
)
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-before.txt"
cmp -- "$work/environment-before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
mkdir -m 700 -- "$work/xray"
printf '%s  %s\n' b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82 "$XGW_INPUT_DIR/Xray-linux-64.zip" | sha256sum --strict -c -
/usr/bin/python3 -I -B - "$XGW_INPUT_DIR/Xray-linux-64.zip" "$work/xray" <<'PY'
import sys
import zipfile
from pathlib import Path
with zipfile.ZipFile(sys.argv[1]) as archive:
    for name in ("xray", "geoip.dat", "geosite.dat"):
        destination = Path(sys.argv[2]) / name
        destination.write_bytes(archive.read(name))
        destination.chmod(0o700 if name == "xray" else 0o400)
PY
printf '%s  %s\n' e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d "$work/xray/xray" | sha256sum --strict -c -
"$work/xray/xray" version
target=tests/release_selective_loopback.py
test ! -e "$work/reference/$target"
install -m 0400 -- "$target" "$work/reference/$target"
cmp -- "$target" "$work/reference/$target"
~~~

## C. Три независимых прогона и сверка меток

Используйте тот же Bash в госте. При ошибке одного сценария сохраните его первый результат и дайте завершиться другим. Без повторов и параллельного запуска. Код принятого архива распаковывается в рабочее дерево гостя только для чтения в тестах. Тестовые модули и помощники копируются отдельно от `src`. Сравнение источников и проверка путей импорта обязательны.

~~~bash
set -euo pipefail
run_routes() {
    local label=$1 tree=$2 rc=0
    (
        cd "$tree" || exit 1
        cmp -- "$work/src/$target" "$tree/$target" || exit 1
        env -i HOME="$work/home" TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" \
            XGW_ROOT="$work/root-$label" XGW_ROUTE_SET="${label,,}" \
            XGW_XRAY_BIN="$work/xray/xray" XRAY_LOCATION_ASSET="$work/xray" \
            PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
            timeout -k 10s 10m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
            -v -s --tb=short --junitxml="$work/$label.xml" "$target"
    ) >"$work/$label.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$label" "$rc" | tee -a "$work/rc.log"
}
run_routes REFERENCE "$work/reference"
run_routes CANDIDATE "$work/src"
if [[ -f "$XGW_INPUT_DIR/upgrade.tar.gz" ]]; then
    printf '%s  %s\n' efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03 "$XGW_INPUT_DIR/upgrade.tar.gz" | sha256sum --strict -c -
    mkdir "$work/unpacked" "$work/packed"
    /usr/bin/python3 -I -B - "$XGW_INPUT_DIR/upgrade.tar.gz" "$work/unpacked" <<'PY'
import sys
import tarfile
from pathlib import Path
assert Path(sys.argv[1]).stat().st_size == 2214124
with tarfile.open(sys.argv[1], "r:gz") as payload:
    payload.extractall(sys.argv[2], filter="data")
PY
    cp -a -- "$work/unpacked/xgw/src" "$work/packed/src"
    cp -a -- "$work/src/tests" "$work/packed/tests"
    mkdir "$work/packed/docs"
    cp -a -- "$work/src/docs/helpers" "$work/packed/docs/helpers"
    for path in src/xgw/zapret2.py src/xgw/generator/builder.py; do
        cmp -- "$work/src/$path" "$work/packed/$path"
    done
    run_routes ARCHIVE "$work/packed"
    diff -qr -- "$work/unpacked/xgw/src" "$work/packed/src"
else
    printf 'ARCHIVE=BLOCKED\n' | tee -a "$work/rc.log"
fi
audit_rc=0
/usr/bin/python3 -I -B - "$work" <<'PY' >"$work/AUDIT.log" 2>&1 || audit_rc=$?
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
work = Path(sys.argv[1])
base, active = "V" * 11 + "D", "Y" * 4 + "V" * 7 + "D"
for label in ("REFERENCE", "CANDIDATE", "ARCHIVE"):
    assert f"{label} RC=0" in (work / "rc.log").read_text().splitlines(), label
    tests = ET.parse(work / f"{label}.xml").findall(".//testcase")
    assert len(tests) == 3 and all(not any(t.find(tag) is not None
        for tag in ("error", "failure", "skipped")) for t in tests), label
    lines = (work / f"{label}.log").read_text().splitlines()
    rows = [json.loads(line.split("POLICY ", 1)[1]) for line in lines if "POLICY {" in line]
    assert len(rows) == 3 and {r["case"] for r in rows} == {"SINGLE", "RANGE", "CONTROL"}, label
    for row in rows:
        assert row["revision"] == label.lower() and row["changes"] == 2 and row["stopped"] is True
        assert row["before"] == row["fallback"] == base
        old = label == "REFERENCE" and row["case"] != "CONTROL"
        assert row["active"] == (base if old else active)
        print(label, row["case"], row["before"], row["active"], row["fallback"])
print("AUDIT=PASS CASES=9 CONNECTIONS=324 CHANGES=18")
PY
printf 'AUDIT RC=%s\n' "$audit_rc" | tee -a "$work/rc.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$work/environment-after.txt"
cmp -- "$work/environment-after.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
[[ "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)" ]]
printf 'BOOT_ID_SAME=1\n'
~~~

Каждая группа содержит три случая. SINGLE включает порт 443, RANGE включает его внутри диапазона, CONTROL содержит другие порты. Три фазы по 12 новых соединений дают 36 наблюдений на случай, 108 на группу. Первые четыре поля соответствуют странице YouTube, видеосети, API и встроенному плееру. Следующие семь проверяют обычный домен, два похожих имени, два служебных входа и два других порта. Последнее поле проверяет явное исключение. V обозначает метку подписки, Y — выборочного выхода, D — исключения. Все ответы локальные.

| Группа | До включения и после отказа | При включении |
| --- | --- | --- |
| REFERENCE | 11 V, 1 D | SINGLE и RANGE воспроизводят прежнее перекрытие, 11 V и 1 D. В CONTROL ожидаются 4 Y, 7 V и 1 D |
| CANDIDATE и ARCHIVE | 11 V, 1 D | Во всех трёх случаях 4 Y, 7 V и 1 D |

Для PASS нужны 9/9 без пропусков, 324 ответа, 18 замен правил без перезапуска, подтверждённая остановка каждого процесса. Служебные подключения для ожидания портов в 324 не входят. Сохраните все RC и фактические последовательности меток, включая первый отказ. При отсутствии архива отметьте ARCHIVE и AUDIT как BLOCKED при успешных независимых фазах. Не трактуйте отсутствие входа как ошибку маршрутизации.

## D. Выключение и один отчёт

Сохраните JUnit, JSON, логи и коды отдельно. Проверьте отсутствие остатков процессов, временных файлов и установки XGW в госте. Сохраните сведения об очистке и совпадении boot_id без самого значения. Выключите гостя при любом исходе. Из гостя один раз выполните `sudo -n systemctl poweroff`, дождитесь завершения QEMU до 480 секунд. На хосте подставьте фактические `QEMU_RC` и `XGW_SERIAL_LOG` после остановки VM.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ && "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
sha256sum -- "$XGW_SERIAL_LOG" >"$pin/serial.sha256"
image_rc=0
qemu-img check -f qcow2 "$pin/guest/trial.qcow2" 2>&1 | tee "$pin/IMAGE-CHECK.log" || image_rc=$?
shutdown_rc=0
/usr/bin/python3 -I -B "$pin/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin/SHUTDOWN.json" || shutdown_rc=$?
sha256sum --strict -c "$pin/accepted-image.sha256"
(cd "$pin/input" && sha256sum --strict -c -- sources.sha256)
(cd "$XGW_QT_CACHE" && sha256sum --strict -c "$pin/cache.sha256")
sha256sum --strict -c "$pin/serial.sha256"
printf 'SHUTDOWN RC=%s\n' "$shutdown_rc"
[[ "$QEMU_RC" = 0 && "$image_rc" = 0 && "$shutdown_rc" = 0 ]]
~~~

При любом исходе опубликуйте в `docs/thinkcentre-updates` одну обезличенную пару `docs/reports/p2-youtube-xray-loopback-2026-12-22-28e9c8ce.json` и `docs/reports/p2-youtube-xray-loopback-2026-12-22-28e9c8ce.md` одним коммитом. Сохраните [структуру JSON](https://github.com/1521572-lang/xgw/blob/5622049bdcef4370cc90bc400ca8fd3630f04ee4/docs/reports/p1-stable-health-pair-2026-12-22-d125812f.json) с `schema=1`. Для общего PASS нужны PIN, TREE, XRAY, три группы по 3/3, AUDIT, успешная изоляция, очистка и выключение. Недоступные входы при отсутствии ошибок дают BLOCKED.

Укажите `job_id=p2-youtube-xray-loopback-2026-12-22-28e9c8ce`, `candidate`, `parent`, `reference=16c0e437e02f275a1e04410e9df90b36e2a19cf6`, `task_sha` (коммит этой карточки и бандла), `bundle_sha256`, `prior_report_sha=5622049bdcef4370cc90bc400ca8fd3630f04ee4`, `prior_task_sha=7f3fcd97d1b092af45c1febbb4eaa3d2fc4813d7`, `archive_report_sha=3d82b624c58a83b994be010b698f3876e45f0f11`, `xray_sha256` (ELF), `xray_archive_sha256` (ZIP), `upgrade_sha256`, `status`, `overall`, модель, версию обвязки, `outcomes` и `phases` с фактическими RC и длительностями. При недоступности материалов укажите null для отсутствующих данных.

В Markdown нужны SHA задания, кандидата, родителя и отчётов, полные SHA-256 бандла, candidate.tar, parent.tar, reference.tar, архива XGW, Xray ZIP и ELF, образа, кеша, JUnit, журналов групп, AUDIT и последовательного журнала. Укажите PIN, TREE, TARGET_HEADS, IMAGE, PACKAGES, OFFLINE_GUEST, ENVIRONMENT, XRAY, REFERENCE, CANDIDATE, ARCHIVE, AUDIT, CLEANUP, SHUTDOWN. В JSON укажите для трёх тестовых групп `total`, `passed`, `failed`, `errors` и `skipped`. Укажите HOST_SUDO, PRIORITY_CHANGE, UNIT_QT_RERUN, HOST_READY, HOST_RELOAD, LIVE_MEDIA и APPLY, ожидается SKIPPED. Журналы, XML, пути и конфигурации остаются локально. Удалите только временные материалы этого задания. План и следующее ТЗ обновит разработчик.

Для нового отчёта запишите `started_at_utc`, `qemu_exit_at_utc` и `finished_at_utc` с хоста в формате `YYYY-MM-DDTHH:MM:SSZ`. После выхода QEMU и завершения всех проверок, перед коммитом в корне клона проверьте новую пару. При отсутствии запуска VM значение `qemu_exit_at_utc` равно null. Исправляйте ошибки переноса, не меняйте фактические результаты.

~~~bash
/usr/bin/python3 -I -B - "$task" <<'PY'
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

path = Path("docs/reports/p2-youtube-xray-loopback-2026-12-22-28e9c8ce.json")
row = json.loads(path.read_bytes())
md = path.with_suffix(".md").read_text(encoding="utf-8")
assert row["task_sha"] == sys.argv[1] and row["candidate"] == "28e9c8ceeb6d73323e13b2194ebe0562a65430fb"
assert row["parent"] == "d125812f5eb152d766bef93c77b419a6deaaf77f" and row["prior_report_sha"] == "5622049bdcef4370cc90bc400ca8fd3630f04ee4"
assert row["bundle_sha256"] == "d135e437aa0c875519c4571a0a4e65f042c9bb46dae35f4c2483a7dad3d33e45"
assert row["prior_task_sha"] == "7f3fcd97d1b092af45c1febbb4eaa3d2fc4813d7" and row["archive_report_sha"] == "3d82b624c58a83b994be010b698f3876e45f0f11"
assert row["reference"] == "16c0e437e02f275a1e04410e9df90b36e2a19cf6"
if row["overall"] == "PASS":
    for label in ("REFERENCE", "CANDIDATE", "ARCHIVE"):
        phase = row["phases"][label]
        assert phase["rc"] == 0 and phase["total"] == phase["passed"] == 3
        assert phase["failed"] == phase["errors"] == phase["skipped"] == 0
for key, expected in (("xray_sha256", "e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d"),
                      ("xray_archive_sha256", "b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82"),
                      ("upgrade_sha256", "efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03")):
    if row[key] is not None or row["overall"] == "PASS":
        assert row[key] == expected and row[key] in md
def utc(key):
    return datetime.strptime(row[key], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
start, end = utc("started_at_utc"), utc("finished_at_utc")
assert start <= end <= datetime.now(timezone.utc)
if row["qemu_exit_at_utc"] is not None or row["overall"] == "PASS":
    assert start <= utc("qemu_exit_at_utc") <= end
print("PUBLIC_FIELDS=PASS")
PY
~~~
