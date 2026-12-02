# ThinkCentre · P1-SEC-08 · предел распаковки архивов Xray

Проверить, что XGW отклоняет ZIP с посторонними записями или суммарным распакованным размером свыше 128 МиБ. Повторить извлечение и запуск официальных выпусков Xray в отдельном временном префиксе. Для текущей версии чистой установки `26.10.21` и проверяемой `26.11.9` сравнить четыре архива Linux по закреплённому SHA-256 и `.dgst`. Для amd64 проверить конфигурацию с ссылками на GeoIP и GeoSite. Для arm64 сверить состав и архитектуру ELF. Проверки отказа используют прежние файлы и подставные службы. [Предыдущая приёмка архивов Xray](https://github.com/1521572-lang/xgw/blob/865f3a2c4c18eb2028ca1996c30bb0d2bf8ed219/docs/reports/2026-12-02T142800Z_p1-xray-release-files.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `34da65d81211a85d62ceb1acaba839b43332febf` |
| Родитель | `4ea16d0861e722750a1f1b6763020265d59bd14a` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/xray-archive-limits-20261202` |
| SHA-256 бандла | `8cd6f7e46cb827ea174a227c61a497ea0421fa91cbee68f0ef6bee8e642fa641` |

[Бандл кандидата](artifacts/xgw-p1-xray-archive-limits.bundle)

DeepSeek Harness выполняет один ручной прогон на ThinkCentre с Ubuntu 24.04 LTS amd64. Привилегии не требуются. Кандидат использует временные префиксы и файлы выпуска XTLS. Рабочие службы используются для контрольного чтения. Для автозапуска нужна регистрация фазы проверки архивов и соответствующих групп pytest на ThinkCentre.

## 1. Закрепить дерево кандидата

Запустить в Bash из имеющегося полного клона XGW. При отказе PIN опубликовать причину, остальные фазы отметить `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-xray-files.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-XRAY-ARCHIVE-LIMITS-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-xray-archive-limits.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 8cd6f7e46cb827ea174a227c61a497ea0421fa91cbee68f0ef6bee8e642fa641 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/xray-archive-limits-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = 34da65d81211a85d62ceb1acaba839b43332febf
test "$PARENT" = 4ea16d0861e722750a1f1b6763020265d59bd14a
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## 2. Прогнать фазы

Укажи абсолютный путь к Python 3.12 с pytest в `XGW_TEST_PYTHON`. При ошибке отдельной фазы выполни доступные фазы и сохрани их коды.

~~~bash
PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
snapshot() {
    local slots
    slots=$(systemctl list-units --plain --no-legend --state=active 'xgw-singbox*.service' |
            awk '{print $1}' | sort) || return 1
    systemctl show -p Id -p LoadState -p ActiveState -p SubState -p InvocationID \
        -p ExecMainStartTimestampMonotonic -p NRestarts \
        xgw.service xgw-xray.service $slots
}
host_before=0
snapshot >"$D/before" || host_before=$?
cd "$TREE"
mkdir "$D/home" "$D/tmp"
export HOME="$D/home" TMPDIR="$D/tmp" LC_ALL=C.UTF-8
export PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
phase() {
    local label=$1 rc=0
    shift
    timeout -k 10s 5m "$@" >"$D/$label.log" 2>&1 || rc=$?
    printf '%s_RC=%d\n' "$label" "$rc"
}
pytest_run=( "$PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q -rs )
phase CONTRACTS "${pytest_run[@]}" --junitxml="$D/contracts.xml" tests/test_binary.py tests/test_config.py
phase ROLLBACK "${pytest_run[@]}" --junitxml="$D/rollback.xml" tests/test_install.py tests/test_cores.py \
    -k 'test_xray_counts_as_replaced_only_over_an_installed_one or test_new_core_that_fails_its_checks_is_replaced_by_the_old_one or test_rollback_refuses_an_old_core_that_does_not_accept_the_config'
cat >"$D/check-release.py" <<'PYTHON'
import os
import sys
from pathlib import Path
from unittest.mock import patch

from xgw import fetch
from xgw.generator.validate import validate_config
from xgw.xraycore import binary

version, arch, zip_path, digest_path, destination = sys.argv[1:]
asset, machine, elf_machine = {
    "amd64": ("Xray-linux-64.zip", "x86_64", 62),
    "arm64": ("Xray-linux-arm64-v8a.zip", "aarch64", 183),
}[arch]
origin = f"https://github.com/XTLS/Xray-core/releases/download/v{version}/{asset}"
contents = {origin: Path(zip_path).read_bytes(), origin + ".dgst": Path(digest_path).read_bytes()}

def pinned_asset(url, **kwargs):
    return fetch.FetchResult(status=200, headers={}, body=contents[url], url=url)

with patch.object(binary, "platform_pair", return_value=("linux", machine)), \
     patch.object(fetch, "fetch_url", pinned_asset):
    release = binary.Release(f"v{version}", {asset: origin, asset + ".dgst": origin + ".dgst"})
    tag, xray = binary.download_release(Path(destination), version, release=release)

assert tag == f"v{version}"
assert {item.name for item in xray.parent.iterdir()} == {
    "xray", "geoip.dat", "geosite.dat", "LICENSE", "README.md",
}
with xray.open("rb") as stream:
    header = stream.read(20)
assert header[:6] == b"\x7fELF\x02\x01" and int.from_bytes(header[18:20], "little") == elf_machine
print(f"ARCHIVE={version}/{arch} PASS", flush=True)

if arch == "amd64":
    assert binary.installed_version(xray) == binary.parse_version(version)
    os.environ["XRAY_LOCATION_ASSET"] = str(xray.parent)
    config = {
        "inbounds": [],
        "outbounds": [{"protocol": "freedom", "tag": "direct"},
                      {"protocol": "blackhole", "tag": "blocked"}],
        "routing": {"rules": [
            {"type": "field", "ip": ["geoip:private"], "outboundTag": "direct"},
            {"type": "field", "domain": ["geosite:category-ads-all"], "outboundTag": "blocked"},
        ]},
    }
    verdict, output = validate_config(config, xray)
    assert verdict is True, output
    print(f"CONFIG={version}/{arch} PASS", flush=True)
PYTHON
release() {
    local version=$1 arch=$2 asset=$3 path url rc=0
    path="$D/$version-$asset"
    url="https://github.com/XTLS/Xray-core/releases/download/v$version/$asset"
    if ! command -v curl >/dev/null; then
        printf 'ASSETS=%s/%s BLOCKED_DEPENDENCY\n' "$version" "$arch"
        return
    fi
    if ! curl --fail --location --silent --show-error --retry 1 --max-time 120 \
            "$url" --output "$path" >>"$D/download.log" 2>&1 ||
       ! curl --fail --location --silent --show-error --retry 1 --max-time 30 \
            "$url.dgst" --output "$path.dgst" >>"$D/download.log" 2>&1; then
        printf 'ASSETS=%s/%s BLOCKED_ACCESS\n' "$version" "$arch"
        return
    fi
    timeout -k 10s 2m "$PY" -B -P "$D/check-release.py" "$version" "$arch" "$path" \
        "$path.dgst" "$D/install-$version-$arch" >>"$D/releases.log" 2>&1 || rc=$?
    printf 'ASSETS_RC=%s/%s %d\n' "$version" "$arch" "$rc"
}
for version in 26.10.21 26.11.9; do
    release "$version" amd64 Xray-linux-64.zip
    release "$version" arm64 Xray-linux-arm64-v8a.zip
done
if test -f "$D/releases.log"; then
    grep -E '^(ARCHIVE|CONFIG)=' "$D/releases.log" || true
fi
host_after=0
snapshot >"$D/after" || host_after=$?
if (( host_before || host_after )) || ! grep -q '^LoadState=loaded$' "$D/before" ||
   grep -q '^LoadState=not-found$' "$D/before" "$D/after"; then
    echo HOST_FIELDS=UNAVAILABLE
elif cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DIFFER
fi
~~~

| Фаза | Критерий PASS |
| --- | --- |
| CONTRACTS | Все 75 тестов загрузчика и конфигурации прошли без пропусков. Посторонний файл, вложенный путь, имя с другим регистром, ссылка, запись каталога, дубликат, неполный или нечитаемый архив и превышение суммарного лимита отклоняются. Во всех сценариях отказа прежние файлы сохраняются побайтно. Версия чистой установки в этом кандидате 26.10.21. |
| ROLLBACK | Все шесть выбранных сценариев прошли. Сверить сохранение прежнего ядра при отказе проверок, отказ рабочей конфигурации и различие между установкой и заменой. |
| ASSETS | Четыре маркера `ARCHIVE` и два `CONFIG` с кодами 0. Для каждого архива сверены SHA-256, `.dgst`, пять файлов и архитектура ELF. Обе amd64 версии вернули ожидаемую версию и успешно выполнили `xray run -test` с GeoIP и GeoSite. |
| HOST_FIELDS | `MATCH` по снимкам до и после. При `DIFFER` указать службы, названия отличающихся полей и установленную причину. При недоступных полях указать `UNAVAILABLE`. |

## 3. Опубликовать результат

При любом исходе опубликовать обезличенный Markdown `docs/reports/<UTC>_p1-xray-archive-limits.md` в `docs/thinkcentre-updates`. Указать ID `P1-XRAY-ARCHIVE-LIMITS-THINKCENTRE-2026-12-02`, SHA задания, кандидата, родителя и SHA-256 бандла, ОС, окно UTC, исход каждой фазы и первое расхождение. Привести числа успешных и пропущенных проверок и маркеры архивов и конфигурации. При недоступной записи или сети указать `BLOCKED_ACCESS`, при отсутствии зависимости `BLOCKED_DEPENDENCY`. Рабочие журналы, JUnit и значения полей юнитов оставить в приватном каталоге. Вернуть ссылку и SHA отчёта.
