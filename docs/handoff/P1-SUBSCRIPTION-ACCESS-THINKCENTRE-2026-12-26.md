# ThinkCentre · P1 · RustDesk через VPN, фильтры подписок и репетиция обновления

**Flash, выполните одно задание на Ubuntu 24.04 amd64 и опубликуйте один обезличенный отчёт.** На хосте допускаются Git, сверка файлов, офлайн-упаковка от обычного пользователя и управление QEMU. Тесты и команды с sudo только в одноразовых гостях. Рабочий шлюз, RustDesk, хостовые сервисы, журналы, сеть, настройки и БД не трогать. Без входа в чужой сеанс, обращения к публичным серверам и проверки внешнего IP. Без установки на хост, слияния, тега или выпуска. Для sudo сначала точная команда с -n, при необходимости запросите пароль только в окне гостя.

| Поле | Значение |
| --- | --- |
| ID | `p1-subscription-access-2026-12-26-aac0ed94` |
| Кандидат | [`aac0ed94be1d7a04e25b27b52ccc55bb3e1e7412`](https://github.com/1521572-lang/xgw/commit/aac0ed94be1d7a04e25b27b52ccc55bb3e1e7412) |
| Родитель | `7104cc243666e54a9277bb701c72a22bcf1b1d50` |
| Основа инкрементального бандла | `a433622221c81fa6270696ac14428bf54b99c929` |
| Ветка | `refs/heads/codex/subscription-access-20261226` |
| Бандл | `docs/handoff/artifacts/xgw-p1-subscription-access.bundle` |
| SHA-256 бандла | `a1360b1fce7fcb309d2cf218185e7a454c4693f55338011ac0f62f0c32a56b08` |
| SHA-256 candidate.tar | `8646e9fcda693a12a4d5437a627411035aa44a4f638e867ca8fee18e643fccd1` |
| SHA-256 parent.tar | `d924df6bd7bcf72129d307c84ae5807fd99697d44ed8f8cf2970c75c1b280b60` |
| SHA-256 контрольного JUnit | `894a622dd34a66cd2f790a1d7387a87d9d7b47804414eb602c2f362a875429ec` |
| Отчёт | [`da46c4e2866b042b46c5ee045f1099a78e4e8205`](https://github.com/1521572-lang/xgw/blob/da46c4e2866b042b46c5ee045f1099a78e4e8205/docs/reports/p1-freepool-dns-ci-2026-12-26-a4336222.md) · [JSON](https://github.com/1521572-lang/xgw/blob/da46c4e2866b042b46c5ee045f1099a78e4e8205/docs/reports/p1-freepool-dns-ci-2026-12-26-a4336222.json) |
| Предыдущее ТЗ | [`fcb0871f745e6bda2f09f8a078638327d264f9a3`](https://github.com/1521572-lang/xgw/blob/fcb0871f745e6bda2f09f8a078638327d264f9a3/docs/handoff/P1-FREEPOOL-DNS-CI-THINKCENTRE-2026-12-26.md) |

В отчёте da46c4e2 приняты 6 540 исходов UNIT_QT и POOL 53/53. CI остаётся FAIL. Два самостоятельных повтора CORE превысили старый лимит 15 с, с покрытием оба прошли. Архив остановлен из-за изменения libc с .13 до .14. Этот кандидат меняет поставку. Повторите полный прогон и отдельные группы. При недоступной фазе продолжайте независимые части. Все повторы записывайте отдельно, сохраняйте первые ошибки.

### Что нужно подтвердить

1. В режиме «YouTube через zapret2 + VPN» маршруты [стандартных портов RustDesk](https://rustdesk.com/docs/en/self-host/#ports-required) TCP 21115–21119 и UDP 21116 идут через подписку, включая адреса из direct_ips. Географическая разгрузка ядра не должна выносить служебные подключения из VPN. Частные адреса, обход для выбранных устройств, собственные назначения устройств и пула сохраняют приоритет. Через zapret2 по-прежнему идут только выбранные домены по TCP 443. После сброса закрепления при замене правил возвращается только ещё действующий выбор. Параллельный выбор и отмена сохраняются.
2. Отдельная настройка `[routing] rustdesk_direct = true` разрешена исключительно в синтетическом гостевом сценарии. По умолчанию false. Это правило по портам для всех приложений. Не включайте его на ThinkCentre. Сравните источники TCP и UDP с шлюза и из LAN, включая соседний TCP 21120. Два исхода сетевого стенда подтверждают политику маршрутов. Доступность публичного ID, реле и реального сеанса на обоих устройствах остаётся непроверенной до отдельного согласованного окна с запасным локальным доступом.
3. Подписки в Proton, встроенном Qt и веб-панели открываются на «Отвечают». Живой участник требует актуального ответа ядра. Запасной требует свежего OK или SLOW. «Все» сохраняет доступ к повторной проверке, отключённым и ожидающим строкам. На штатных демонстрационных данных в госте проверьте смену вкладок и обновление списка, пустой результат и переход в бесплатный пул и обратно. При невозможности интерактивного просмотра отметьте UI_MANUAL=BLOCKED. Автоматические исходы отразите отдельно.
4. Метки «белые списки», «обход белых списков», варианты разделителей и white list скрыты и недоступны для выбора. Проверьте запрет ручного и автоматического выбора, резерва, дубля, цепочки, старого закрепления, частичной подписки и отложенного конфига. Один множитель цены x100 без запрещённой метки не служит основанием для нового запрета. Не публикуйте содержимое подписок.

## A. Сверка на хосте

В полной копии репозитория задайте TASK_SHA и TASK_SHA256 из NEXT_STEP, XGW_NOBLE_IMAGE и XGW_QT_CACHE из da46c4e2, XGW_CI_BASELINE_XML для сохранённого `unit-qt/junit.xml` из того же отчёта. Все пути абсолютные. Если XML отсутствует, сохраните результаты независимых фаз и отметьте сравнение BLOCKED. При ошибке общего PIN остановите зависимые фазы. Сверьте доступное место для архивов, гостевых дисков и журналов.

~~~bash
set -euo pipefail
umask 077
task=$TASK_SHA
code=aac0ed94be1d7a04e25b27b52ccc55bb3e1e7412
parent=7104cc243666e54a9277bb701c72a22bcf1b1d50
ref=refs/heads/codex/subscription-access-20261226
report=da46c4e2866b042b46c5ee045f1099a78e4e8205
prior=fcb0871f745e6bda2f09f8a078638327d264f9a3
pair=docs/reports/p1-freepool-dns-ci-2026-12-26-a4336222
old=a433622221c81fa6270696ac14428bf54b99c929
card=docs/handoff/P1-SUBSCRIPTION-ACCESS-THINKCENTRE-2026-12-26.md
bundle=docs/handoff/artifacts/xgw-p1-subscription-access.bundle
[[ $EUID != 0 && $task =~ ^[0-9a-f]{40}$ ]]
test "$(git rev-parse --is-shallow-repository)" = false
pool=8510bc167cd52cbfecad5e4c7f388e01c0551397
target=30bff0adb238e87b833bdc267fc7cb5741235d5e
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task" "$pool" "$target" "$old"
test "$(git rev-parse "$task^")" = "$report"
test "$(git rev-parse "$report^^")" = "$prior"
git show "$task:$card" | sha256sum | grep -Fx "$TASK_SHA256  -"
for file in "$card" "$bundle"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$report:$pair.md" | sha256sum | grep -Fx '1d5f12bb2039ad20c174681b076e559842cee8cc30a1b6db7581b06ba1a83343  -'
git show "$report:$pair.json" | sha256sum | grep -Fx '2bed42f7b2a732a3ec26fa1b9e51d431ff5717752afb16dc66af2eff4975e826  -'
git show "$prior:docs/handoff/P1-FREEPOOL-DNS-CI-THINKCENTRE-2026-12-26.md" | sha256sum | grep -Fx 'a45edb284997cfe5cabee667d64e55b046ec10c57d7ab1d605fefcc5b9747f9c  -'
git show "$prior:docs/handoff/artifacts/xgw-p1-freepool-dns-ci.bundle" | sha256sum | grep -Fx 'aeb8be4793788613e4ff01076eab72ae8910c4446b0d8c10c862a8269de0b1f0  -'
pin=$(mktemp -d /var/tmp/xgw-access.XXXXXXXX)
mkdir "$pin"/{input,tools,candidate}
git show "$task:$card" | sha256sum | tee "$pin/card.sha256"
git show "$task:$bundle" >"$pin/code.bundle"
printf '%s  %s\n' a1360b1fce7fcb309d2cf218185e7a454c4693f55338011ac0f62f0c32a56b08 "$pin/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin/code.bundle"
test "$(git bundle list-heads "$pin/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git show -s --format=%P "$code")" = "$parent"
test "$(git show -s --format=%P "$parent")" = "$old"
git diff --exit-code "$target" "$code" -- packaging third_party
git -c tar.umask=0002 archive --format=tar "$parent" | sha256sum | grep -Fx 'd924df6bd7bcf72129d307c84ae5807fd99697d44ed8f8cf2970c75c1b280b60  -'
git -c tar.umask=0002 archive --format=tar "$old" | sha256sum | grep -Fx '744b948c84257b163892eaa6184f00ea988f21888f1141cda2a4d631c75af2ea  -'
git -c tar.umask=0002 archive --format=tar "$pool" | sha256sum | grep -Fx '8cb0fc9de744022b4fc563eff23222fe122ded75b464cb2aa249f9f304aba597  -'
git -c tar.umask=0002 archive --format=tar "$target" | sha256sum | grep -Fx 'e664a2eafec9d50f5c882b43b022ee7794de881835997f8252117470da2b76a8  -'
git diff --name-only "$pool" "$code" | sha256sum | grep -Fx '82eb23803a2a81350b56c459c52e85c5e9b61d51939fd7ec0b537abfc3e62540  -'
ship=(README.md pyproject.toml config.example.toml src packaging vpn_ui third_party)
git diff --name-only "$pool" "$code" -- "${ship[@]}" >"$pin/pool-names"
git diff --name-only "$target" "$code" -- "${ship[@]}" >"$pin/names"
git diff --name-only "$old" "$code" -- "${ship[@]}" >"$pin/changed"
(cd "$pin" && sha256sum --strict -c - <<'FILES'
a9d96e10d5f83bab479150f4a7a7f256b176cb4716848c4940b5db144a8f8e6e  changed
2e7028d6d9c4953e8fa54561b15b52b3e70df3b824f4e409b84fc4386ef39764  pool-names
d184065e6badba490184d067e9fdefed5a10f826e643caa01b45102216cc02dd  names
FILES
)
git -c tar.umask=0002 archive --format=tar -o "$pin/input/candidate.tar" "$code"
printf '%s  %s\n' 8646e9fcda693a12a4d5437a627411035aa44a4f638e867ca8fee18e643fccd1 candidate.tar >"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
tar -xf "$pin/input/candidate.tar" -C "$pin/candidate"
tar -xf "$pin/input/candidate.tar" -C "$pin/tools" docs/helpers
tree_rc=0
/usr/bin/python3 -I -B "$pin/candidate/docs/helpers/release_integration_preflight.py" \
    --repo "$(git rev-parse --show-toplevel)" --accepted "$old" --candidate "$code" \
    --target "$pool" --target "$target" >"$pin/TREE.json" || tree_rc=$?
test "$tree_rc" = 2
/usr/bin/python3 -I -B - "$pin" "$code" "$old" "$pool" "$target" <<'PY'
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
code, old, pool, target = sys.argv[2:]
data = json.loads((root / "TREE.json").read_bytes())
assert data["ok"] is False and data["accepted"] == old and data["candidate"] == code
assert data["release_inputs"] == dict(accepted_count=710, candidate_count=710,
    added=[], removed=[], changed=sorted((root / "changed").read_text().splitlines()))
assert len(data["release_inputs"]["changed"]) == 18
for row, rev, ahead in zip([data["accepted_history"], *data["targets"]],
                           (old, pool, target), (2, 4, 48), strict=True):
    assert row == dict(target=rev, target_only=0, candidate_only=ahead)
print("TREE_DELTA=PASS CHANGED=18")
PY
git -c http.version=HTTP/1.1 ls-remote --heads origin \
    refs/heads/main refs/heads/integration/proton-ui-20261211 | tee "$pin/target-heads.txt"
copy_input() {
    local src=$1 name=$2 digest=$3
    if [[ -z "$src" || ! -f "$src" ]]; then
        printf '%s=BLOCKED\n' "$name" | tee -a "$pin/inputs.log"
    elif [[ "$src" = /* ]] && printf '%s  %s\n' "$digest" "$src" | sha256sum --strict -c -; then
        install -m 0400 -- "$src" "$pin/input/$name"
        printf '%s  %s\n' "$digest" "$name" >>"$pin/input/sources.sha256"
    else
        printf '%s=FAIL\n' "$name" | tee -a "$pin/inputs.log"
    fi
}
copy_input "${XGW_CI_BASELINE_XML:-}" baseline.xml 894a622dd34a66cd2f790a1d7387a87d9d7b47804414eb602c2f362a875429ec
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
printf '%s  %s\n' cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89 unit-qt-environment.txt >>"$pin/input/sources.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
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

В TREE ожидается RC=2 с `ok=false` из-за 18 известных правок поставки. Сравнение TREE_DELTA обязано подтвердить весь список и историю. Любое иное отличие означает FAIL. Обе целевые ветки должны указывать на `30bff0ad`. При смещении отметьте TARGET_HEADS=CHANGED и точные SHA. Не меняйте фиксированную базу.

## B. Воспроизводимая упаковка для репетиции

Для B укажите XGW_FREEPOOL_QT_ARCHIVE и XGW_BASELINE_ARCHIVE. Не понижайте версию libc и не меняйте компилятор. Используйте неизменённый нативный компонент проверенного v0.2.0. Сначала воспроизведите исходный v0.2.0 побайтно на его исходниках, затем дважды упакуйте кандидата в разных каталогах с разными umask. Ожидаются 766 элементов, 24 изменений к FreePool Qt и 33 к v0.2.0. Сравните сумму каждого архива и размер. Результат годится только для проверки обновления. Нативную пересборку в штатном окружении оставьте открытой. При блокировке B продолжите C.

~~~bash
(
    set -euo pipefail
    . /etc/os-release
    [[ "$EUID" != 0 && "$(uname -m)" = x86_64 && "$ID" = ubuntu && "$VERSION_ID" = 24.04 ]]
    dpkg-query -W gcc-13 libc6 libc6-dev libc-bin
    echo NATIVE_BUILD=BLOCKED REPACK_ONLY=1
    previous=${XGW_FREEPOOL_QT_ARCHIVE:?Укажите архив FreePool Qt}
    public=${XGW_BASELINE_ARCHIVE:?Укажите архив v0.2.0}
    [[ "$previous" = /* && "$public" = /* && -f "$previous" && -f "$public" ]]
    printf '%s  %s\n' 5e1b0a5889b7702b51078d724619774cc97334f4516ff6ba391446f83795daaa "$previous" \
        ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "$public" >"$pin/previous.sha256"
    sha256sum --strict -c -- "$pin/previous.sha256"
    mkdir "$pin/control"
    git -c tar.umask=0002 archive --format=tar "$target" | tar -xf - -C "$pin/control"
    install -D -m 0400 "$pin/candidate/docs/helpers/release_repack.py" \
        "$pin/control/docs/helpers/release_repack.py"
    timeout -k 10s 10m /usr/bin/python3 -I -B "$pin/control/docs/helpers/release_repack.py" \
        --baseline "$public" --output "$pin/control-dist"
    cmp "$public" "$pin/control-dist/xgw-0.2.0-linux-x86_64-zapret2.tar.gz"
    echo REPACK_CONTROL=PASS
    for pass in a b; do
        mkdir -p -- "$pin/$pass/source" "$pin/$pass/tmp"
        tar -xf "$pin/input/candidate.tar" -C "$pin/$pass/source"
        (
            cd "$pin/$pass/source"
            if [[ "$pass" == a ]]; then umask 077; else umask 022; fi
            TMPDIR="$pin/$pass/tmp" timeout -k 10s 10m /usr/bin/python3 -I -B \
                docs/helpers/release_repack.py --baseline "$public" --output "$pin/$pass/dist"
        ) 2>&1 | tee "$pin/BUILD-$pass.log"
        (
            cd "$pin/$pass/dist"
            archives=(*-zapret2.tar.gz)
            [[ "${#archives[@]}" -eq 1 && -f "${archives[0]}" ]]
            sha256sum --strict -c -- "${archives[0]}.sha256"
            printf '%s\n' "${archives[0]}" >"$pin/ARCHIVE-$pass"
        )
    done
    archive=$(cat "$pin/ARCHIVE-a")
    test "$archive" = "$(cat "$pin/ARCHIVE-b")"
    cmp -- "$pin/a/dist/$archive" "$pin/b/dist/$archive"
    sha256sum -- "$pin/a/dist/$archive" "$pin/b/dist/$archive"
    stat -c '%s %n' "$pin/a/dist/$archive" "$pin/b/dist/$archive"
    test "$archive" = xgw-0.2.0-linux-x86_64-zapret2.tar.gz
    cmp -- "$pin/a/dist/$archive.sha256" "$pin/b/dist/$archive.sha256"
    release_sha=$(sha256sum "$pin/a/dist/$archive" | cut -d' ' -f1)
    cd "$pin/candidate"
    check_release_delta() {
        local label=$1 previous_file=$2 previous_sha=$3 names_file=$4 count=$5
        local -a changed
        mapfile -t changed <"$names_file"
        PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_archive_delta \
            --previous "$previous_file" --previous-sha256 "$previous_sha" \
            --archive "$pin/a/dist/$archive" --sha256 "$release_sha" \
            --source "$pin/candidate" "${changed[@]}" | tee "$pin/DELTA-$label.log"
        grep -Fx "ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=$count" "$pin/DELTA-$label.log"
    }
    check_release_delta FREEPOOL "$previous" 5e1b0a5889b7702b51078d724619774cc97334f4516ff6ba391446f83795daaa "$pin/pool-names" 24
    check_release_delta V020 "$public" ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "$pin/names" 33
    sha256sum --strict -c -- "$pin/previous.sha256"
    install -m 0400 -- "$pin/a/dist/$archive" "$pin/upgrade.tar.gz"
    printf '%s  %s\n' "$release_sha" "$pin/upgrade.tar.gz" | sha256sum --strict -c -
    printf '%s\n' "$release_sha" >"$pin/RELEASE_SHA256"
    printf 'REPACK=PASS REPRODUCIBLE=PASS RELEASE_SHA256=%s\n' "$release_sha"
)
release_sha=$(cat "$pin/RELEASE_SHA256")
[[ "$release_sha" =~ ^[0-9a-f]{64}$ ]]
~~~

## C. Полная регрессия

Создайте оверлей командой `create_guest ci`. Загрузите `$pin/ci/trial.qcow2` с `-nic none`, без общих каталогов, с новым instance-id. Используйте KVM, 4 vCPU и 4096 МБ как в контрольном прогоне. В госте задайте абсолютные точки монтирования XGW_INPUT_DIR для входов только для чтения и XGW_RESULT_DIR для отдельного диска результатов. Внешний лимит VM должен учитывать время всех групп и выключения. В блоке C используется тот же пользователь и venv, что в da46c4e2. При любом исходе выполните E.

~~~bash
set -euo pipefail
umask 077
[[ $EUID != 0 ]]
[[ ${XGW_INPUT_DIR:?} = /* && ${XGW_RESULT_DIR:?} = /* ]]
systemd-detect-virt --vm --quiet
[[ "$(ls /sys/class/net)" = lo ]]
[[ "$(findmnt -no OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
[[ ! -e /opt/xgw && ! -e /etc/xgw && ! -e /usr/local/bin/xgw ]]
TEST_PY="$HOME/dns-env/bin/python"
test -x "$TEST_PY"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
work=$(mktemp -d /var/tmp/ci.XXXXXX)
out="$XGW_RESULT_DIR/p1-subscription-access-2026-12-26-aac0ed94"
mkdir "$out" "$work/src"
archive=candidate.tar
mkdir "$work"/{home,tmp,runtime}
tar -xf "$XGW_INPUT_DIR/$archive" -C "$work/src"
cd "$work/src"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest | tee "$out/OFFLINE.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/before.txt"
cmp "$out/before.txt" "$XGW_INPUT_DIR/unit-qt-environment.txt"
cat /proc/sys/kernel/random/boot_id >"$out/boot-id"
ip netns list >"$out/ns-before"
test ! -s "$out/ns-before"
df -h /tmp "$work" "$out"
focus() {
    local label=$1 rc=0
    shift
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" \
        XDG_RUNTIME_DIR="$work/runtime" PYTHONPATH=.:src:tests XGW_ROOT="$work/root-$label" \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 \
        timeout -k 10s 60m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
        -v --tb=short --junitxml="$out/$label.xml" "$@" >"$out/$label.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$label" "$rc" | tee -a "$out/rc.log"
}
focus ACCESS tests/test_subscription_access.py \
    tests/test_build_release.py::test_rehearsal_bundle_uses_only_pinned_inputs \
    tests/test_zapret2.py::test_rustdesk_policy_is_scoped_and_keeps_source_routes \
    tests/test_nft.py::test_rustdesk_kernel_offload_keeps_both_transports_in_capture \
    tests/test_daemon_main.py::test_rustdesk_zapret_change_preserves_only_current_vpn \
    tests/test_daemon_main.py::test_label_during_partial_refresh_retires_old_pin_and_pending_config \
    tests/test_panel.py::test_subscription_replies_require_fresh_health_and_exclude_old_labels
focus POOL tests/test_gui_pool_replies.py
focus CORE \
    tests/test_media_range_proof.py tests/test_playback_seek_flow.py tests/test_playback_seek_replay.py \
    tests/test_release_ci_evidence.py tests/test_release_measured_health.py \
    tests/test_release_pool_replies_probe.py tests/test_release_stable_health.py \
    tests/test_selective_day_evidence.py tests/test_selective_fallback_evidence.py \
    tests/test_selective_split_evidence.py tests/test_selective_vpn_return.py tests/test_selective_vpn_seek.py \
    tests/test_release_ci_summary.py tests/test_release_web_rollback.py \
    tests/test_selective_admission.py tests/test_standalone_cdn_compare.py
printf '%s  %s\n' 90f08c7de822cfcaf96e333935359524d2d2981ae74cf42d334117314f823f30 tests/run_unit_ci.sh | sha256sum --strict -c -
rc=0
start=$SECONDS
sudo -n /usr/bin/systemd-run --wait --pipe --collect --unit=xgw-subscription-access \
    --uid="$(id -u)" --gid="$(id -g)" --working-directory="$work/src" \
    --property=KillMode=control-group --property=TimeoutStopSec=30s \
    --property=RuntimeMaxSec=490min --setenv=XGW_CI_QT_TIMEOUT=30m \
    /usr/bin/timeout -k 30s 480m /usr/bin/bash tests/run_unit_ci.sh "$TEST_PY" "$out/unit-qt" \
    >"$out/UNIT_QT.log" 2>&1 || rc=$?
printf 'UNIT_QT RC=%s seconds=%s\n' "$rc" "$((SECONDS-start))" | tee -a "$out/rc.log"
args=(--require-passed "$out/ACCESS.xml" --require-passed "$out/POOL.xml" --require-passed "$out/CORE.xml")
if [[ -f "$XGW_INPUT_DIR/baseline.xml" ]]; then
    args+=(--require-added-in-focus 31 --baseline "$XGW_INPUT_DIR/baseline.xml")
else
    echo BASELINE_JUNIT=BLOCKED | tee -a "$out/rc.log"
fi
focus DNS tests/test_dns_protection.py \
    tests/test_net.py::test_strict_dns_waits_for_the_applied_generation_and_recovers
nft_rc=0
sudo -n /usr/bin/timeout -k 20s 12m /usr/bin/env \
    PATH=/usr/sbin:/usr/bin:/sbin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    "PYTHONPATH=$work/src:$work/src/src:$work/src/tests" "XGW_ROOT=$work/fake-root" \
    "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -v -ra --tb=short \
    -k 'real_nft or rustdesk' --junitxml="$work/NFT.xml" tests/test_nft.py \
    >"$out/NFT.log" 2>&1 || nft_rc=$?
if [[ -f "$work/NFT.xml" ]]; then sudo -n cat "$work/NFT.xml" >"$out/NFT.xml"; fi
printf 'NFT RC=%s\n' "$nft_rc" | tee -a "$out/rc.log"
if [[ -f "$out/DNS.xml" ]]; then args+=(--require-passed "$out/DNS.xml"); fi
summary_rc=0
PYTHONPATH=. /usr/bin/python3 -B -P -m docs.helpers.release_ci_summary "$out/unit-qt" "${args[@]}" \
    >"$out/UNIT_SUMMARY.json" || summary_rc=$?
printf 'UNIT_SUMMARY RC=%s\n' "$summary_rc" | tee -a "$out/rc.log"
if [[ -f "$XGW_INPUT_DIR/baseline.xml" && -f "$out/DNS.xml" && -f "$out/NFT.xml" ]]; then
audit_rc=0
PYTHONPATH=. /usr/bin/python3 -B -P - "$out" "$XGW_INPUT_DIR/baseline.xml" <<'PY' >"$out/AUDIT.log" 2>&1 || audit_rc=$?
import json
import sys
from collections import Counter
from pathlib import Path

from docs.helpers.acceptance_test_gate import read
from docs.helpers.release_ci_summary import SUITES
from docs.helpers.release_ci_evidence import main as evidence_main
from docs.helpers.noble_image_cache import digest

root = Path(sys.argv[1])
source = Path.cwd()
summary = json.loads((root / "UNIT_SUMMARY.json").read_bytes())
rc = (root / "rc.log").read_text().splitlines()
for label in ("ACCESS", "POOL", "CORE", "DNS", "NFT", "UNIT_QT", "UNIT_SUMMARY"):
    assert sum(line.startswith(f"{label} RC=0 ") or line == f"{label} RC=0" for line in rc) == 1, label
assert summary["ok"] and summary["focus"]["ok"]
assert summary["focus"]["cases"] == 852 and summary["focus"]["reports"] == 4
groups = {label: read(root / f"{label}.xml", source)
          for label in ("ACCESS", "POOL", "CORE", "DNS", "NFT")}
assert {k: len(v) for k,v in groups.items()} == dict(ACCESS=31, POOL=53, CORE=715, DNS=53, NFT=18)
assert groups["POOL"] == read(root / "unit-qt/junit-test_gui_pool_replies.xml", source)
assert all(row["outcome"] == "passed" for group in groups.values() for row in group.values())
assert len(groups["ACCESS"].keys() & groups["NFT"].keys()) == 1
assert all("rustdesk" in key for key in groups["ACCESS"].keys() & groups["NFT"].keys())
baseline = summary["baseline"]
assert baseline["baseline_cases"] == 6540
assert not baseline["missing_tests"] and not baseline["new_skips"]
current = read(root / "unit-qt/junit.xml", source)
original = read(Path(sys.argv[2]), source)
assert len(original) == 6540 and len(current) == 6571
assert Counter(row["outcome"] for row in original.values()) == {"passed": 6441, "skipped": 99}
assert all(current[name] == row for name, row in original.items())
assert set(baseline["added_tests"]) == current.keys() - original.keys() == groups["ACCESS"].keys()
assert all(current[name]["outcome"] == "passed" for name in groups["ACCESS"])
assert summary["total"] == {"passed": 6472, "failure": 0, "error": 0, "skipped": 99}
assert summary["suites"]["test_gui_pool_replies"]["passed"] == 53
assert set(summary["suites"]) == set(SUITES) and len(SUITES) == 8

names = [f"unit-qt/junit-{suite}.xml" for suite in SUITES] + [
    "unit-qt/junit.xml", "unit-qt/coverage.xml", "POOL.xml", "CORE.xml", "DNS.xml", "NFT.xml", "ACCESS.xml",
]
manifest = root / "JUNIT.sha256"
hashes = {name: digest(root / name) for name in names}
manifest.write_text("".join(f"{sha}  {name}\n" for name, sha in hashes.items()))
print("MANIFEST_SHA256=" + digest(manifest))
assert evidence_main([
    str(root / "unit-qt"), "--manifest", str(manifest), "--manifest-sha256", digest(manifest),
    "--focus-sha256", "ACCESS=" + hashes["ACCESS.xml"],
    "--focus-sha256", "POOL=" + hashes["POOL.xml"],
    "--focus-sha256", "CORE=" + hashes["CORE.xml"],
    "--focus-sha256", "DNS=" + hashes["DNS.xml"],
    "--focus-sha256", "NFT=" + hashes["NFT.xml"],
]) == 0
print(f"AUDIT=PASS GROUPS={len(SUITES)} FOCUS=852 FILES={len(names)}")
PY
printf 'AUDIT RC=%s\n' "$audit_rc" | tee -a "$out/rc.log"
else
    echo AUDIT=BLOCKED | tee -a "$out/rc.log"
fi
~~~

Ожидаются ACCESS 31/31, POOL 53/53, CORE 715/715, DNS 53/53, NFT 18/18. Проверьте два прежних тайм-аута `test_reject_unqualified_vpn[idle]` и `test_reject_false_success[partial]` в CORE и в полной группе. В сводном JUnit ожидаются 6 571 случай, 6 472 успешных и 99 прежних пропусков. Нужны все 6 540 исходных имён с прежними исходами и 31 новый успешный результат с теми же идентификаторами, что в ACCESS. Манифест содержит 15 записей, включая пять целевых XML. При первом несовпадении сохраните исходный результат, имена тестов и обезличенную причину. Повторный аудит разрешён по неизменным XML.

### Осмотр интерфейса в госте

При доступном графическом сеансе в изолированной VM откройте демонстрацию из `$work/src` командой `PYTHONPATH=.:src:tests XGW_ROOT="$work/demo-root" "$TEST_PY" -B tests/panel_demo.py --scene work --gui`. Локальную ссылку из терминала открывайте только в госте. Проверьте кнопки «Отвечают» и «Все», клавиатурный фокус и подсказки, отсутствие неподтверждённых записей в начальном списке и сохранение фильтра после опроса. Для пустого состояния повторите с `--scene empty`. Закройте окна и остановите каждый экземпляр перед следующим запуском. Для обоих Qt-интерфейсов проверьте также результаты их отдельных групп JUnit. Не публикуйте ссылку с кодом входа. Укажите, какие интерфейсы просмотрены вручную.

## D. Проверка новой поставки в отдельной VM

После успешной упаковки подготовьте отдельный диск входов. Используйте ранее проверенные XGW_XRAY_BIN и XGW_SINGBOX_BIN. При отсутствии одного из ядер выполните доступные проверки. Без sing-box пропустите SYSTEM. Без Xray пропустите ARCHIVE_DNS, ARCHIVE_RUSTDESK и SYSTEM. Отдельный оверлей для архива создайте командой `create_guest archive`. Для подготовки пакетов используйте только этот оверлей, без исходников, входов и общих каталогов. Если необходимые пакеты отсутствуют, установите их в подготовительном госте по [схеме репетиции FreePool Qt](https://github.com/1521572-lang/xgw/blob/8b12d1417f46ea2e72c4c91500ff2a1bad316567/docs/reports/p1-freepool-qt-archive-2026-12-22-f6e5b045.md). Сеть разрешена только при подготовке пакетов. Завершите подготовительный сеанс штатно и проверьте выход QEMU и диск. Для основного прогона используйте `-nic none` и диск `$pin/release-input` только для чтения. Подключите новый диск результатов. Сверьте точки монтирования как в C. Для архива сохраните инвентарь после подготовки пакетов и сравните его с инвентарём после прогона. Задайте RELEASE_SHA256 из B.

~~~bash
set -euo pipefail
mkdir "$pin/release-input"
install -m 0400 "$pin/input/candidate.tar" "$pin/upgrade.tar.gz" "$pin/release-input/"
release_sha=$(cat "$pin/RELEASE_SHA256")
[[ "${XGW_BASELINE_ARCHIVE:?}" = /* ]]
cat >"$pin/release-input/sources.sha256" <<'SUMS'
8646e9fcda693a12a4d5437a627411035aa44a4f638e867ca8fee18e643fccd1  candidate.tar
ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236  baseline.tar.gz
e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d  xray
82b7f19e7e5b381d317d4396c1e5d7849ac123ba2719ca4feb9cf1a627befc0f  sing-box
283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4  geoip.dat
daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7  geosite.dat
SUMS
printf '%s  %s\n' 37791d491571bfa9820740b6aab404d44f2f494a08cbb610340e9890389684c6 "$pin/release-input/sources.sha256" | sha256sum --strict -c -
printf '%s  %s\n' "$release_sha" "$pin/release-input/upgrade.tar.gz" | sha256sum --strict -c -
[[ "$EUID" != 0 && "${XGW_NOBLE_IMAGE:?}" = /* ]]
install -m 0400 -- "${XGW_BASELINE_ARCHIVE:?}" "$pin/release-input/baseline.tar.gz"
if [[ ${XGW_XRAY_BIN:-} = /* && -f "$XGW_XRAY_BIN" &&
      -f "${XGW_XRAY_BIN%/*}/geoip.dat" && -f "${XGW_XRAY_BIN%/*}/geosite.dat" ]]; then
    install -m 0400 "$XGW_XRAY_BIN" "$pin/release-input/xray"
    install -m 0400 "${XGW_XRAY_BIN%/*}/"{geoip.dat,geosite.dat} "$pin/release-input/"
else
    echo XRAY_INPUT=BLOCKED
fi
if [[ ${XGW_SINGBOX_BIN:-} = /* && -f "$XGW_SINGBOX_BIN" ]]; then
    install -m 0400 "$XGW_SINGBOX_BIN" "$pin/release-input/sing-box"
else
    echo SINGBOX_INPUT=BLOCKED
fi
(cd "$pin/release-input" && sha256sum --strict --ignore-missing -c sources.sha256)
test "$(stat -c %s "$pin/release-input/baseline.tar.gz")" = 2210773
create_guest archive
~~~

В госте исполните следующий блок. Настройте пакетное окружение в подготовительном сеансе до подключения входов. Для проверки DNS и маршрутов RustDesk копируются только тесты в распакованную поставку, после сверки её SHA-256. Пути `stand.py` и `conftest.py` должны указывать на `src` из поставки.  Сохраните результаты отдельно от CI. Если недоступен systemd-nspawn, сохраните результаты ARCHIVE_QT, ARCHIVE_DNS и ARCHIVE_RUSTDESK и отметьте SYSTEM=BLOCKED. При любом исходе выполните E.

~~~bash
set -euo pipefail
umask 077
[[ "${XGW_RESULT_DIR:?}" = /* ]]
test "$(findmnt -no TARGET --target "$XGW_RESULT_DIR")" = "$XGW_RESULT_DIR"
TEST_PY="$HOME/dns-env/bin/python"
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
boot_id=$(cat /proc/sys/kernel/random/boot_id)
[[ ! -e /opt/xgw && ! -e /usr/local/bin/xgw && ! -e /etc/xgw && ! -e /var/lib/xgw ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /var/tmp/xgw-qt-archive.XXXXXXXX)
out="$XGW_RESULT_DIR/p1-subscription-access-2026-12-26-aac0ed94-archive"
mkdir "$out"
ip netns list >"$work/ns-before"
test ! -s "$work/ns-before"
cat /proc/sys/kernel/random/boot_id >"$out/boot-id"
[[ "${RELEASE_SHA256:?Передайте результат раздела B}" =~ ^[0-9a-f]{64}$ ]]
printf '%s  %s\n' 37791d491571bfa9820740b6aab404d44f2f494a08cbb610340e9890389684c6 "$XGW_INPUT_DIR/sources.sha256" | sha256sum --strict -c -
printf '%s  %s\n' "$RELEASE_SHA256" "$XGW_INPUT_DIR/upgrade.tar.gz" | sha256sum --strict -c -
(cd "$XGW_INPUT_DIR" && sha256sum --strict --ignore-missing -c sources.sha256)
test "$(stat -c %s "$XGW_INPUT_DIR/baseline.tar.gz")" = 2210773
mkdir -m 700 -- "$work/candidate" "$work/baseline" "$work/xray" "$work/sing-box"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
tar -xzf "$XGW_INPUT_DIR/baseline.tar.gz" -C "$work/baseline"
if [[ -f "$XGW_INPUT_DIR/xray" ]]; then
    install -m 0700 "$XGW_INPUT_DIR/xray" "$work/xray/xray"
    for geo in geoip.dat geosite.dat; do
        install -m 0600 "$XGW_INPUT_DIR/$geo" "$work/xray/$geo"
        cmp "$XGW_INPUT_DIR/$geo" "$work/xray/$geo"
    done
fi
if [[ -f "$XGW_INPUT_DIR/sing-box" ]]; then
    install -m 0700 "$XGW_INPUT_DIR/sing-box" "$work/sing-box/sing-box"
fi
cd "$work/candidate"
sha256sum --strict -c - <<'FILES'
cc87af218ec213725f182bac944284cbe98b09b55bcc1116c5973f9c3e791679  docs/helpers/release_pool_replies_probe.py
bdbf02ee05e958bde55bb341b8c097bb901e21a9019d3b16e1549f2c9461918a  docs/helpers/release_web_rollback.py
005f661d7ea051a4fe20b0f4fa988ba2c04439076337bd33e3738be213ae940e  tests/stand/test_machine.py
c531bbc25af9a4b857907bdf111a00c60a4c350f7a229559e2aaa084dda21645  tests/test_release_pool_replies_probe.py
8c6de00363b7aa8207bc4217ce8ed60fd8510ebd5bcd9ee9e208ddd2cb1766e1  tests/test_release_web_rollback.py
9e28427c7f8bc8a9d783e1f8908eda4f8232e297f230021c78481bbfa8a57513  docs/helpers/release_selective_probe.py
a84beabc838952a7e40f9cbc86376d7f1c87946523617ea3f46a24c2ef8b7270  tests/test_release_selective_probe.py
f76cf7c0cf6c45b667e0297b7d05198f9dc09f5f1591afed37e3fac23d030ccd  tests/test_gui_pool_replies.py
47eb857d132c23c392cc74a28d595bdc49e2f79483d66577ab882dc16958a9d5  tests/conftest.py
c4907f42bece3da10a71f23cbfee8588f6c588d44fdb957bc01dfb18934044f8  docs/helpers/noble_vm_shutdown.py
25f3ab33312b91937d5e94fb32b0a282f6ed9d6d489aa7d1b4e55a2d32b4944c  tests/stand/test_stand_rustdesk.py
d3eb649a691113d44898494be1e1451ddbb4f8276e0f66a626b7594acd64cc3a  tests/stand/test_stand_dns_protection.py
84121f598037861f26e15310d7288f70a7522312a42bd127fb32e7ee3b0dd508  docs/helpers/release_repack.py
FILES
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/PACKAGES.log"
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/before.txt"
test_rc=0
PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 15m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra \
    --junitxml="$work/TARGET.xml" tests/test_noble_stand_cleanup.py tests/test_noble_vm_shutdown.py \
    tests/test_release_panel_snapshot.py tests/test_release_web_rollback.py \
    tests/test_release_selective_probe.py \
    tests/test_release_pool_replies_probe.py \
    2>&1 | tee "$work/TARGET.log" || test_rc=$?
printf 'TARGET RC=%s\n' "$test_rc"
qt_rc=0
mkdir -m 700 -- "$work/payload" "$work/replay" "$work/replay/tests" "$work/home" "$work/runtime"
tar -xzf "$XGW_INPUT_DIR/upgrade.tar.gz" -C "$work/payload"
for item in conftest.py test_gui_pool_replies.py; do
    install -m 0400 -- "tests/$item" "$work/replay/tests/$item"
    cmp -- "tests/$item" "$work/replay/tests/$item"
done
(
    cd "$work/replay" || exit 1
    env -i HOME="$work/home" XDG_RUNTIME_DIR="$work/runtime" PATH=/usr/bin:/bin LANG=C.UTF-8 \
        PYTHONPATH="$work/payload/xgw:$work/payload/xgw/src" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 XGW_ROOT="$work/qt-root" \
        timeout -k 10s 5m "$TEST_PY" -B -P - "$work/payload/xgw" "$work/ARCHIVE_QT.xml" <<'PY'
import sys
from pathlib import Path
import pytest
from xgw.gui import listing, pages
from vpn_ui.xgw import catalog

root = Path(sys.argv[1]).resolve()
for mod, rel in ((listing, "src/xgw/gui/listing.py"), (pages, "src/xgw/gui/pages.py"),
                 (catalog, "vpn_ui/xgw/catalog.py")):
    assert Path(mod.__file__).resolve() == root / rel
assert catalog.listing is pages.listing is listing
print("ARCHIVE_IMPORTS=PASS", flush=True)
raise SystemExit(pytest.main([
    "-o", "addopts=", "-p", "no:cacheprovider", "-v", "--tb=short",
    "--junitxml=" + sys.argv[2], "tests/test_gui_pool_replies.py",
]))
PY
) 2>&1 | tee "$work/ARCHIVE_QT.log" || qt_rc=$?
printf 'ARCHIVE_QT RC=%s\n' "$qt_rc"
rd_rc=BLOCKED
dns_rc=BLOCKED
if [[ -x "$work/xray/xray" ]]; then
dns_rc=0
payload="$work/payload/xgw"
test ! -e "$payload/tests"
mkdir "$payload/tests"
cp -R tests/stand "$payload/tests/"
install -m 0400 tests/ports.py tests/conftest.py "$payload/tests/"
cmp tests/stand/test_stand_dns_protection.py "$payload/tests/stand/test_stand_dns_protection.py"
test -f "$payload/src/xgw/__main__.py"
(
    cd "$payload" || exit 1
    sudo -n /usr/bin/timeout -k 20s 12m /usr/bin/env \
        PATH=/usr/sbin:/usr/bin:/sbin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "PYTHONPATH=$payload:$payload/src:$payload/tests" "XGW_XRAY_BIN=$work/xray/xray" \
        "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -v -s -ra --tb=short \
        --basetemp="$work/dnstmp" --junitxml="$work/ARCHIVE_DNS-raw.xml" \
        tests/stand/test_stand_dns_protection.py
) >"$work/ARCHIVE_DNS.log" 2>&1 || dns_rc=$?
if [[ -f "$work/ARCHIVE_DNS-raw.xml" ]]; then
    sudo -n cat "$work/ARCHIVE_DNS-raw.xml" >"$work/ARCHIVE_DNS.xml"
fi
grep -oE 'DNS_STAGE=[[:alpha:]]+ PLAIN_53=[0-9]+' "$work/ARCHIVE_DNS.log" \
    >"$work/stages.txt" || :
diff - "$work/stages.txt" <<'MARKERS' || dns_rc=1
DNS_STAGE=online PLAIN_53=0
DNS_STAGE=offline PLAIN_53=0
DNS_STAGE=stopped PLAIN_53=0
DNS_STAGE=disabled PLAIN_53=0
MARKERS
if [[ -f "$work/ARCHIVE_DNS.xml" ]]; then
    PYTHONPATH=. /usr/bin/python3 -B -P - "$work/ARCHIVE_DNS.xml" <<'PY' || dns_rc=1
import sys
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
cases = read(Path(sys.argv[1]), Path.cwd())
assert len(cases) == 1
name, = cases
assert name.endswith("test_stand_dns_protection::test_strict_lan_dns_uses_doh_and_never_falls_back_to_port_53")
assert cases[name]["outcome"] == "passed"
PY
else
    dns_rc=1
fi
printf 'ARCHIVE_DNS RC=%s\n' "$dns_rc"
ip netns list >"$work/dns-netns-after"
diff -u "$work/ns-before" "$work/dns-netns-after"
rd_rc=0
cmp tests/stand/test_stand_rustdesk.py "$payload/tests/stand/test_stand_rustdesk.py"
(
    cd "$payload" || exit 1
    sudo -n /usr/bin/timeout -k 20s 12m /usr/bin/env \
        PATH=/usr/sbin:/usr/bin:/sbin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "PYTHONPATH=$payload:$payload/src:$payload/tests" "XGW_XRAY_BIN=$work/xray/xray" \
        "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -v -s -ra --tb=short \
        --basetemp="$work/rdtmp" --junitxml="$work/ARCHIVE_RUSTDESK-raw.xml" \
        tests/stand/test_stand_rustdesk.py
) >"$work/ARCHIVE_RUSTDESK.log" 2>&1 || rd_rc=$?
if [[ -f "$work/ARCHIVE_RUSTDESK-raw.xml" ]]; then
    sudo -n cat "$work/ARCHIVE_RUSTDESK-raw.xml" >"$work/ARCHIVE_RUSTDESK.xml"
    PYTHONPATH=. /usr/bin/python3 -B -P - "$work/ARCHIVE_RUSTDESK.xml" <<'PY' || rd_rc=1
import sys
from pathlib import Path
from docs.helpers.acceptance_test_gate import read
cases = read(Path(sys.argv[1]), Path.cwd())
assert len(cases) == 2 and all(r["outcome"] == "passed" for r in cases.values())
assert {name.split("::")[-1] for name in cases} == {
    f"test_service_ports_and_neighbor_have_opposite_routes[{value}]" for value in (False, True)}
PY
else
    rd_rc=1
fi
fi
printf 'ARCHIVE_RUSTDESK RC=%s\n' "$rd_rc"
ip netns list >"$work/rd-netns-after"
diff -u "$work/ns-before" "$work/rd-netns-after"
system_rc=BLOCKED
cleanup_rc=BLOCKED
audit_rc=BLOCKED
if [[ -x "$work/xray/xray" && -x "$work/sing-box/sing-box" ]] && command -v systemd-nspawn; then
for package in systemd-container network-manager iproute2 nftables ufw dnsmasq-base \
    sstp-client curl dnsutils openssl liblua5.4-0 libnetfilter-queue1 libnfnetlink0 libmnl0 zlib1g; do
    test "$(dpkg-query -W -f='${db:Status-Status}' "$package")" = installed
done
for tool in systemd-nspawn machinectl nsenter ip nft nmcli ufw dnsmasq sstpc curl rg; do
    command -v "$tool"
done
machine_root="/var/lib/xgw-qt-archive.${work##*.}"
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
    XGW_TEST_RELEASE_FREEPOOL_WEB=1 XGW_TEST_RELEASE_SELECTIVE_ROUTES=1 \
    XGW_TEST_RELEASE_POOL_REPLIES=1 \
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
(cd "$XGW_INPUT_DIR" && sha256sum --strict --ignore-missing -c sources.sha256)
printf '%s  %s\n' "$RELEASE_SHA256" "$XGW_INPUT_DIR/upgrade.tar.gz" | sha256sum --strict -c -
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
    --selective-routes --pool-replies \
    --log "$work/SYSTEM.log" --inputs "$XGW_INPUT_DIR" \
    --baseline-sha256 ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 \
    --upgrade-sha256 "$RELEASE_SHA256" \
    --baseline-stamp 567839ff1b755248 --upgrade-stamp 64a09d099ac38f95 \
    2>&1 | tee "$work/AUDIT.log" || audit_rc=$?
printf 'AUDIT RC=%s\n' "$audit_rc"
fi
for output in ARCHIVE_RUSTDESK.xml ARCHIVE_RUSTDESK.log ARCHIVE_DNS.xml ARCHIVE_DNS.log stages.txt TARGET.xml ARCHIVE_QT.xml ARCHIVE_QT.log SYSTEM.xml SYSTEM.log TARGET.log AUDIT.log CLEANUP-AFTER.json; do
    if [[ -s "$work/$output" ]]; then sha256sum -- "$work/$output"; fi
done
[[ "$boot_id" = "$(cat /proc/sys/kernel/random/boot_id)" ]]
printf 'BOOT_ID_SAME=1\n'
printf 'ARCHIVE_RUSTDESK RC=%s ARCHIVE_DNS RC=%s TARGET RC=%s ARCHIVE_QT RC=%s SYSTEM RC=%s CLEANUP RC=%s AUDIT RC=%s\n' \
    "$rd_rc" "$dns_rc" "$test_rc" "$qt_rc" "$system_rc" "$cleanup_rc" "$audit_rc" | tee "$out/rc.log"
~~~

Требуются TARGET 81/81, ARCHIVE_QT 53/53, ARCHIVE_RUSTDESK 2/2 без пропусков, ARCHIVE_DNS 1/1 с четырьмя маркерами PLAIN_53=0, SYSTEM 1/1 и успешный аудит `--selective-routes --pool-replies`. Для 16 этапов проверьте состав 636 файлов, шесть HTTP-ресурсов, 17 хешей, БД, состояние служб, маршрут через подписку, исключение YouTube, фильтр Qt и сохранение состояния при 11 отказах. Для FRESH и UPGRADE нужен отпечаток Qt `64a09d099ac38f95`, для обоих откатов `567839ff1b755248`. При ошибке аудита сохраните первый результат и повторяйте только аудит оригинальных свидетельств. Сохраните журнал каждой фазы и XML до выключения.

## E. Сохранение и выключение

В каждой VM сохраните результаты, проверьте отсутствие остаточных процессов, новых netns и установки на уровне гостя. Укажите PASS_ID=ci или archive. Если в предыдущем блоке возникла ошибка, сохраните первый результат и выполните доступную часть E. При ошибке сохраните доступные результаты, выполните sync и штатно выключите гостя. Время выхода QEMU зафиксируйте отдельно для каждого запуска.

~~~bash
[[ ${PASS_ID:?} =~ ^(ci|archive)$ ]]
if [[ $PASS_ID = archive ]]; then
    for file in "$work"/*.log "$work"/*.json "$work"/*.xml "$work"/stages.txt; do
        if [[ -f "$file" && -r "$file" && ! -L "$file" ]]; then cp -- "$file" "$out/"; fi
    done
fi
ip netns list >"$out/ns-after"
if [[ $PASS_ID = ci ]]; then
    diff -u "$out/ns-before" "$out/ns-after"
else
    diff -u "$work/ns-before" "$out/ns-after"
fi
bash docs/helpers/noble_qt_environment.sh "$TEST_PY" >"$out/after.txt"
cmp "$out/before.txt" "$out/after.txt"
test "$(cat "$out/boot-id")" = "$(cat /proc/sys/kernel/random/boot_id)"
if [[ $PASS_ID = ci ]]; then
    (cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
else
    (cd "$XGW_INPUT_DIR" && sha256sum --strict --ignore-missing -c sources.sha256)
fi
(
    cd "$out"
    shopt -s nullglob
    sha256sum ./*.xml ./*.log ./*.txt ./*.json ./unit-qt/*.xml >results.sha256
    if [[ -f JUNIT.sha256 ]]; then sha256sum JUNIT.sha256 >>results.sha256; fi
    sha256sum --strict -c results.sha256
)
sync
sudo -n systemctl poweroff
~~~

На хосте в Bash из A задайте PASS_ID, QEMU_RC и XGW_SERIAL_LOG для текущего прогона. После извлечения результатов проверьте манифесты. Для CI также сверьте JUNIT.sha256. Сохраните оба набора локально и проверьте, что boot-id двух гостевых систем различны.

~~~bash
[[ $EUID != 0 && ${PASS_ID:?} =~ ^(ci|archive)$ && ${QEMU_RC:?} =~ ^[0-9]+$ ]]
[[ ${XGW_SERIAL_LOG:?} = /* && -f "$XGW_SERIAL_LOG" ]]
check_rc=0
qemu-img check -f qcow2 "$pin/$PASS_ID/trial.qcow2" || check_rc=$?
/usr/bin/python3 -I -B "$pin/tools/docs/helpers/noble_vm_shutdown.py" \
    --serial-log "$XGW_SERIAL_LOG" --qemu-exit "$QEMU_RC" --image-check-exit "$check_rc" \
    | tee "$pin/$PASS_ID/SHUTDOWN.json"
sha256sum --strict -c "$pin/image.sha256"
sha256sum --strict -c "$pin/cache.sha256"
(cd "$pin/input" && sha256sum --strict -c sources.sha256)
if [[ $PASS_ID = archive ]]; then
    (cd "$pin/release-input" && sha256sum --strict --ignore-missing -c sources.sha256)
    printf '%s  %s\n' "$(cat "$pin/RELEASE_SHA256")" "$pin/release-input/upgrade.tar.gz" | sha256sum --strict -c -
fi
~~~

## F. Публикация

Одним коммитом в `docs/thinkcentre-updates` опубликуйте `docs/reports/p1-subscription-access-2026-12-26-aac0ed94.{md,json}` при любом исходе. В schema=1 укажите job_id, candidate, parent, task_sha из NEXT_STEP, card_sha256, bundle_ref, bundle_sha256, candidate_tar_sha256, parent_tar_sha256, prior_report_sha, prior_task_sha, обе суммы предыдущего отчёта, исходные SHA-256 кеша, инвентаря и контрольного JUnit. Укажите версии, UTC начала, выключения каждой VM и завершения задания. Для пропущенного запуска укажите null вместо неизвестных значений.

Отразите фактические коды, длительности, числа и хеши для PIN, TREE, TREE_DELTA, TARGET_HEADS, CACHE, NATIVE_BUILD, REPACK_CONTROL, REPACK_A, REPACK_B, REPRODUCIBLE, DELTA_FREEPOOL, DELTA_V020, OFFLINE_GUEST, ACCESS, POOL, CORE, DNS, NFT, UI_MANUAL, UNIT_QT, UNIT_SUMMARY, AUDIT, CI_CLEANUP, CI_SHUTDOWN, PREPARE, TARGET, ARCHIVE_QT, ARCHIVE_DNS, ARCHIVE_RUSTDESK, SYSTEM, ARCHIVE_AUDIT, ARCHIVE_CLEANUP и ARCHIVE_SHUTDOWN. Укажите результаты восьми групп, покрытие, сравнение имён и исходов, SHA-256 итогового JUnit, coverage, манифестов, двух сборок и их размеры. Для архива укажите все четыре маркера DNS, результат откатов и отпечатки Qt. Отдельно зафиксируйте результаты обеих политик RustDesk для двух источников и отсутствие расхождений в контрольном порту. Сохраните входы и артефакты для следующего задания.

Сбой означает FAIL, недоступные обязательные фазы дают BLOCKED. Опубликуйте отдельный итог для CI и поставки. HOST_SUDO, PRIORITY_CHANGE, HOST_READY, HOST_RELOAD, APPLY остаются SKIPPED. LIVE_YOUTUBE и DAY_SELECTIVE остаются NOT_RUN. LIVE_RUSTDESK остаётся NOT_RUN. Оцените репетицию отдельно от NATIVE_BUILD=BLOCKED. Публикуйте только обезличенные результаты без исходных XML, журналов, путей хоста, адресов клиентов, доменов подписок, boot-id, ключей или образов.
