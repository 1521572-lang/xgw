# ThinkCentre · P1 · Рабочее обновление ThinkCentre с проверкой состояния и откатом

Владелец 19 декабря поручил подготовить рабочее обновление после приёмки GUI. Архив b5cbbdeb собран дважды побайтно одинаково, прошёл 125 проверок из временной установки, системную установку/обновление/откат в отдельной VM (SYSTEM 1/1, пять отказов неполного архива, 20 HTTP и 60 Qt сверок) и файловую репетицию (FILES=PASS, SETTINGS=MATCH, DB=OK). Получен новый отпечаток GUI 567839ff1b755248. Фактическая установленная база ThinkCentre подтверждена по 631 файлу.

**Текущий допуск: WORKING_UPDATE=BLOCKED.** В отчёте 20:37 UTC снимок свежий (3,7 с), шлюз DEGRADED, отвечают 2 из 5 участников, три отказа продолжаются около 68,2 ч. Единственный блокировщик XGW_GATEWAY_NOT_HEALTHY. Дерево базы, пять эффективных юнитов, системная команда и ярлык текущего графического сеанса совпали. Выполните A и B независимо от состояния. Рабочее применение начинается только при свежем HEALTHY и согласованном владельцем окне с местной консолью и возможным перезапуском служб, включая возврат и при необходимости перезагрузку. При сохраняющемся блокировщике завершите отчёт со статусом APPLY=SKIPPED, диагностикой и результатом доступных чтений.

[Приёмка GUI](https://github.com/1521572-lang/xgw/blob/0a81f11b09582d566077bb5b045b89553f352be0/docs/reports/2026-12-19T1918Z_p2-gui-search-return-focus.md) · [Архив и проверка состава](https://github.com/1521572-lang/xgw/blob/a9b64caa7be2a783b111f69039359c5defdc095f/docs/reports/2026-12-19T1954Z_p1-gui-search-return-focus-release.md) · [Установка и откат, свежая сверка](https://github.com/1521572-lang/xgw/blob/6ada71900e5d6c33074da1773fb65b4da0d981d4/docs/reports/2026-12-19T2037Z_p1-gui-search-return-focus-system.md)

| Поле | Закреплённое значение |
| --- | --- |
| ID | p1-working-gateway-update-2026-12-19-b5cbbdeb |
| Последний отчёт очереди, системная приёмка | 6ada71900e5d6c33074da1773fb65b4da0d981d4 |
| ТЗ системной приёмки | 29d81ddf12f65433924038f50962ab813d2921bc |
| Кандидат Linux-архива | b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1 |
| Коммит публикации бандла и ТЗ архива | e6354572d3b12fba65f04a06ce677dc3c7a7c077 |
| Родитель и предок бандла | a8707111e85e10563d321334800dc7eb2947bec3 |
| Ветка бандла | refs/heads/codex/gui-search-return-focus-release-20261219 |
| SHA-256 бандла | 3124264fd19c0473135ffcf088c5c81412089556e5864ba2ea82eb834562189d |
| SHA-256 candidate.tar | b8d568615f35d10a5385f07016b0958239af33e20267af8d8923611cca0bbd53 |
| SHA-256 списка изменённых путей | d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a |
| Linux-архив | xgw-0.2.0-linux-x86_64-zapret2.tar.gz, 2210773 байта |
| SHA-256 Linux-архива | ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 |
| Рабочая базовая ревизия | 1914cda32d140b71616a1557dafd83abffc46d3e |
| SHA-256 baseline.tar | f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d |
| Принятый помощник готовности | b3f7f908a9753828bc440336496f5bba5505994b |
| Принятый системный тест | 28afcdc3c8d21d4d6f7b172627e3c2f85bd4a896 |
| SHA-256 sidebar.py нового выпуска | 6f1968240d226666e2f3ee85b5cadd55466729eb252d69f80fb9e776dc9c9f10 |
| Отпечаток GUI нового выпуска | 567839ff1b755248 |
| Состав приложения | 631 файл рабочей базы, 636 после установки |
| Юниты | 10 зарегистрированных; к замене по свежей сверке: xgw-core-recover@.service, xgw-core.service, xgw-net.service, xgw.service |

## A. Закрепление комплекта и базы (обычный пользователь)

Укажите TASK_SHA из NEXT_STEP и абсолютный PACKED_ARCHIVE точного локально сохранённого Linux-архива. Если сохранённый архив потерян, восстановите его из b5cbbdeb по ТЗ приёмки архива e6354572 и примите только при совпадении полного SHA-256. Сохраните все рабочие файлы приватно.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
archive=${PACKED_ARCHIVE:?Укажите принятый Linux-архив}
[[ "$EUID" != 0 && "$task" =~ ^[0-9a-f]{40}$ && "$archive" = /* && -f "$archive" ]]
code=b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1
baseline=1914cda32d140b71616a1557dafd83abffc46d3e
parent=a8707111e85e10563d321334800dc7eb2947bec3
report=6ada71900e5d6c33074da1773fb65b4da0d981d4
system_task=29d81ddf12f65433924038f50962ab813d2921bc
source_task=e6354572d3b12fba65f04a06ce677dc3c7a7c077
ref=refs/heads/codex/gui-search-return-focus-release-20261219
card=docs/handoff/P1-WORKING-GATEWAY-B5CBBDEB-UPDATE-THINKCENTRE-2026-12-19.md
artifact=docs/handoff/artifacts/xgw-p1-gui-search-return-focus-release.bundle
pin_dir=$(mktemp -d /var/tmp/xgw-working-update.XXXXXXXX)
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task"
for revision in "$parent" "$baseline" b3f7f908a9753828bc440336496f5bba5505994b; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
for revision in "$report" "$system_task" "$source_task"; do
    git merge-base --is-ancestor "$revision" "$task"
done
test "$(git log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git log -1 --format=%H "$source_task" -- "$artifact")" = "$source_task"
git show "$source_task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 3124264fd19c0473135ffcf088c5c81412089556e5864ba2ea82eb834562189d "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' d396eb0edd8211db01cd50ad7c9f38a07380453bc66d434fc0101265b37a7b2a "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git diff --exit-code b3f7f908a9753828bc440336496f5bba5505994b "$code" -- docs/helpers/release_archive_window_readiness.py \
    docs/helpers/install_code_runtime.py docs/helpers/install_code_readiness.py
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline"
install -m 0400 -- "$archive" "$pin_dir/release.tar.gz"
test "$(stat -c '%s' "$pin_dir/release.tar.gz")" = 2210773
printf '%s  %s\n' b8d568615f35d10a5385f07016b0958239af33e20267af8d8923611cca0bbd53 candidate.tar \
    f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d baseline.tar \
    ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 release.tar.gz >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$pin_dir/candidate" "$pin_dir/baseline"
tar -xf "$pin_dir/candidate.tar" -C "$pin_dir/candidate"
tar -xf "$pin_dir/baseline.tar" -C "$pin_dir/baseline"
printf 'PIN=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Свежий допуск, состояние и диагностика отказа

Выполните из реального графического сеанса пользователя, которому нужен GUI. Используйте тот же помощник, что в системной приёмке, и только чтение до согласования. Сохраните JSON локально. При неготовности шлюза получить причину из снимка и журнала без перезапуска, обновления подписок, смены закреплённого выхода, изменения правил или принудительной ротации. При недоступном графическом сеансе выполните чтения без `--session-desktop-entrypoint` и отметьте SESSION_DESKTOP=BLOCKED.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 ]]
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
export PYTHONPATH="$pin_dir/candidate:$pin_dir/candidate/src"
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$HOME" \
    XDG_DATA_HOME="${XDG_DATA_HOME-}" XDG_DATA_DIRS="${XDG_DATA_DIRS-}" PYTHONPATH="$PYTHONPATH" \
    /usr/bin/python3 -B -P -m docs.helpers.release_archive_window_readiness \
    --archive "$pin_dir/release.tar.gz" --sha256 ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 \
    --baseline "$pin_dir/baseline" --root / --systemd --unit-directives --desktop-entrypoints \
    --session-desktop-entrypoint >"$pin_dir/READINESS.json" 2>"$pin_dir/READINESS.log"
ready_rc=0
/usr/bin/python3 -I -B - "$pin_dir/READINESS.json" <<'PY' || ready_rc=$?
import json
import sys
from pathlib import Path

data = json.loads(Path(sys.argv[1]).read_text())
installed = data["installed"]
snapshot = data["snapshot"]
print("HOST", installed["state"], snapshot["state"], snapshot["members"],
      "BLOCKED_BY", data["blocked_by"])
if not (installed["state"] == "BASELINE" and installed["expected"] == 631
        and installed["matched_baseline"] == 631 and not data["blocked_by"]
        and snapshot["ready"] and snapshot["snapshot_time_state"] == "fresh"
        and snapshot["state"] == "HEALTHY"):
    raise SystemExit(1)
print("HOST_READY=PASS")
PY
if (( ready_rc != 0 )); then
    rotation_rc=0
    invocation=$(systemctl show xgw.service -p InvocationID --value)
    if [[ "$invocation" =~ ^[a-f0-9]{32}$ ]]; then
        sudo -n journalctl -u xgw.service "_SYSTEMD_INVOCATION_ID=$invocation" \
            --since '24 hours ago' -o json --no-pager |
            /usr/bin/python3 -B -P -m docs.helpers.install_code_runtime rotation-evidence \
                --invocation "$invocation" --window-seconds 86400 \
                >"$pin_dir/ROTATION.json" 2>"$pin_dir/ROTATION.log" || rotation_rc=$?
    fi
    printf 'HOST_READY=BLOCKED ROTATION_RC=%s APPLY=SKIPPED\n' "$rotation_rc"
else
    printf 'HOST_READY=PASS\n'
fi
~~~

Для текущего DEGRADED укажите фактические alive/dead/unmeasured, длительность отказов, пригодный резерв, фазу watchdog, наличие решения ротации, статус и результат применения, агрегаты журнала текущего InvocationID. Если журнал подтверждает конкретный дефект или отсутствие условий замены, опишите его с доказательством и необходимым следующим действием; при недостаточности данных зафиксируйте эту причину. Для восстановления здоровья применяется отдельная согласованная операция, а не установка архива на деградировавший шлюз. До согласования разрешены только чтения.

При свежем HEALTHY подтвердите также стабильное поколение sing-box, отсутствие pending restart Xray и незавершённых core/update/install-транзакций, idle сборки, активные обязательные службы и фактическую доступность сети. Проверьте текущий LAN/DHCP (при настроенном LAN), режим и реальное состояние перехвата, WAN, обычный HTTPS и HTTPS через штатный прокси, панель и SQLite. Сопоставьте активные версии/хеши бинарников ядер с принятыми для рабочей базы. Не включайте обновление ядер или пакетов в это окно. Если пакет запуска 1.0.9 или Qt отсутствует, подготовьте зависимость отдельной согласованной операцией и повторите преддопуск. Контрольные URL, порт прокси и сведения о маршруте сохраните приватно; те же критерии повторите после установки. Используйте действующий принятый контроль HTTPS через `docs.helpers.install_code_live.https` (порт из конфигурации) и проверенный контроль обычного клиентского пути с атрибуцией маршрута. Один HTTP 200 без атрибуции недостаточен.

## C. Приватная резервная копия и проверка отката

Далее переходите только после свежего HOST_READY=PASS, явного согласования владельцем окна с доступом к местной консоли и повторения проверок B. В согласовании учитывается возможный перезапуск XGW, сетевых служб и ядер при штатной полной установке и возможность перезагрузки при откате локальных unit-файлов. Код обновления содержит новые версии четырёх unit-файлов и комплект zapret2, поэтому применяется штатный полный установщик, уже принятый в системном стенде. Устаревший помощник code-only для другого архива не применим к дельте этого выпуска.

Задайте APPROVED_WINDOW=working-b5cbbdeb только после согласования. Создайте закрытый root-owned каталог на /var/backups, проверьте свободное место и доступность копии с местной консоли. Пакет, baseline и candidate переносите из A в root-owned каталог и вновь проверяйте хеши от root; сохраните графический HOME обычного пользователя. Следующий блок создаёт резервную копию без перезапуска служб.

~~~bash
set -euo pipefail
[[ "${APPROVED_WINDOW:-}" == working-b5cbbdeb && "$EUID" != 0 ]]
test "$ready_rc" -eq 0
stage=$(sudo -n mktemp -d /var/backups/xgw-working-b5cbbdeb.XXXXXXXX)
sudo -n chmod 0700 "$stage"
sudo -n install -m 0600 -- "$pin_dir/candidate.tar" "$pin_dir/baseline.tar" \
    "$pin_dir/release.tar.gz" "$pin_dir/sources.sha256" "$stage/"
sudo -n /bin/bash -se -- "$stage" "$HOME" <<'ROOT'
set -euo pipefail
umask 077
stage=$1
gui_home=$2
[[ "$stage" == /var/backups/xgw-working-b5cbbdeb.* && "$gui_home" = /* ]]
cd "$stage"
sha256sum --strict -c -- sources.sha256
mkdir -m 700 -- candidate baseline unpacked saved
tar -xf candidate.tar -C candidate
tar -xf baseline.tar -C baseline
tar -xzf release.tar.gz -C unpacked
test -f unpacked/xgw/packaging/install.sh
export PYTHONPATH="$stage/candidate:$stage/candidate/src"
# Проверить версии, зависимости и отсутствие уже начатой операции обновления.
python3 -B -P - "$stage/unpacked/xgw" <<'PY'
import sys
import hashlib
import json
import time
from pathlib import Path
from xgw import config, cores
from xgw.install import Installer
from xgw.paths import Paths
from docs.helpers.install_code_readiness import PENDING
from docs.helpers import install_code_runtime as runtime, install_code_live as live
from docs.helpers.release_archive_window_readiness import daemon_identity

paths = Paths(Path("/"))
cfg, _ = config.load(paths.config_file)
installer = Installer(cfg, paths, source_root=Path(sys.argv[1]))
facts = installer.facts()
assert not facts.packages, "missing runtime packages"
assert installer._xray_fits(facts.xray_version) and installer._singbox_fits(facts.singbox_version)
assert not cores.pending_updates(paths)
assert not any((paths.root / path).exists() or (paths.root / path).is_symlink()
               for path in PENDING)
assert not cfg.panel.enabled or installer.has_qt()
identity = daemon_identity()
assert identity is not None
snapshot = runtime.read_snapshot(paths.root)
assert runtime.snapshot_time_state(snapshot.get("updated"), time.time(),
                                   not_before=identity.started) == "fresh"
assert not runtime.snapshot_reasons(snapshot, fresh=True)
slot, port = runtime.runtime(paths.root, time.time())
live.https(port)
settings = runtime.settings(paths.root)
with paths.xray_bin.open("rb") as stream:
    xray_sha = hashlib.file_digest(stream, "sha256").hexdigest()
with paths.singbox_bin.open("rb") as stream:
    singbox_sha = hashlib.file_digest(stream, "sha256").hexdigest()
assert daemon_identity() == identity
Path("runtime-before.json").write_text(json.dumps({
    "invocation": identity.invocation, "slot": slot, "port": port,
    "settings": settings, "xray_sha256": xray_sha, "singbox_sha256": singbox_sha,
}))
print("INSTALL_PREREQUISITES=PASS")
PY
# Файлы всех десяти юнитов, в том числе локально отличающиеся.
python3 -B -P - <<'PY' >unit-paths.txt
from xgw.install import UNIT_FILES
for unit in UNIT_FILES:
    print("etc/systemd/system/" + unit)
PY
mapfile -t units <unit-paths.txt
paths=(opt/xgw etc/xgw usr/local/bin/xgw usr/local/share/applications/xgw-panel.desktop
       var/lib/xgw/backup "${units[@]}")
for relative in "${paths[@]}"; do test -e "/$relative"; done
optional=(etc/sysctl.d/90-xgw.conf etc/dnsmasq.d/xgw.conf etc/xdg/autostart/xgw-tray.desktop
          var/lib/xgw/cores.json var/lib/xgw/last-good.json var/lib/xgw/panel-token
          var/lib/xgw/status-token "${gui_home#/}/.config/xgw/tray.json")
for relative in "${optional[@]}"; do
    if [[ -e "/$relative" || -L "/$relative" ]]; then
        paths+=("$relative")
    else
        printf '%s\n' "$relative" >>absent-before.txt
    fi
done
if [[ ! -e /opt/xgw/zapret2/1.0.9 && ! -L /opt/xgw/zapret2/1.0.9 ]]; then
    printf '%s\n' opt/xgw/zapret2/1.0.9 >>absent-before.txt
fi
# Отдельные сетевые резервные копии для восстановления только затронутых настроек.
network=()
for relative in etc/NetworkManager/system-connections etc/ufw; do
    if [[ -d "/$relative" ]]; then network+=("$relative"); fi
done
if (( ${#network[@]} )); then
    tar --create --acls --xattrs --numeric-owner --file network.tar --directory=/ -- "${network[@]}"
    tar --compare --acls --xattrs --numeric-owner --file network.tar --directory=/
fi
printf '%s\n' "${paths[@]}" >payload-paths.txt
du -sh -- /opt/xgw /etc/xgw /var/lib/xgw
df -h -- "$stage" /opt/xgw /var/lib/xgw
tar --create --format=pax --acls --xattrs --numeric-owner --file payload.tar --directory=/ -- "${paths[@]}"
tar --compare --acls --xattrs --numeric-owner --file payload.tar --directory=/
tar --extract --acls --xattrs --numeric-owner --same-owner --same-permissions \
    --delay-directory-restore --file payload.tar --directory saved
tar --compare --acls --xattrs --numeric-owner --file payload.tar --directory saved
# SQLite Online Backup API: отдельная согласованная копия, без копирования WAL/SHM.
timeout -k 5s 120s /usr/bin/python3 -I -B - <<'PY'
import json
import os
import sqlite3
import stat
from contextlib import closing
from pathlib import Path

source = Path("/var/lib/xgw/state.db")
target = Path("state.db.backup")
assert not target.exists()
with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True, timeout=5)) as db:
    assert db.execute("PRAGMA quick_check").fetchall() == [("ok",)]
    version = db.execute("PRAGMA user_version").fetchone()[0]
    with closing(sqlite3.connect(target)) as backup:
        db.backup(backup)
        assert backup.execute("PRAGMA quick_check").fetchall() == [("ok",)]
        assert backup.execute("PRAGMA user_version").fetchone()[0] == version
metadata = source.stat()
Path("db-metadata.json").write_text(json.dumps({
    "uid": metadata.st_uid, "gid": metadata.st_gid,
    "mode": stat.S_IMODE(metadata.st_mode), "version": version,
}))
os.chmod(target, 0o600)
print("DATABASE_BACKUP=PASS")
PY
sha256sum -- payload.tar state.db.backup db-metadata.json unit-paths.txt payload-paths.txt \
    runtime-before.json >backup.sha256
for optional_file in network.tar absent-before.txt; do
    if [[ -f "$optional_file" ]]; then sha256sum -- "$optional_file" >>backup.sha256; fi
done
sha256sum --strict -c -- backup.sha256
sync
printf 'BACKUP=PASS\n'
ROOT
printf 'PRIVATE_BACKUP=%s\n' "$stage"
~~~

До установки обязательно сохраните закрытую запись состояния: `systemctl show` и `is-enabled` для всех десяти юнитов и существующих поколений sing-box, хеши фактических config.toml/panel.json, бинарников ядер, конфигураций и состояния поколения, установленного комплекта и локальных фрагментов; `ip route`, `ip rule`, состояние LAN/WAN и NM, DHCP, структуру nftables без сравнения растущих счётчиков, UFW и параметры sysctl, текущий список пакетов. Зафиксируйте фактическое наличие версии zapret2 1.0.9 и статус обработчика до окна. Сохраните эти данные под stage с закрытыми правами. Если резервная копия не совпала с диском, SQLite повреждена, места недостаточно, возникла ротация/обновление или выявлен иной дрейф, остановитесь до установки. Проверка копии выполняется повторно перед UPDATE. Сохраните копию исходного состояния пользователя и сверенную базу для ручного восстановления, даже если UPDATE успешен.

## D. Штатное обновление и проверка

Повторите B непосредственно перед установкой. Убедитесь, что все управляемые unit-файлы, code tree, настройки и состояния соответствуют сохранённым данным; снимок свежий HEALTHY, ядра/ротация стабильны, резервная копия проверена, консоль доступна. При любом изменении преддопуска выполните новую сверку и при необходимости новую копию.

Запускайте принятое действие из локальной консоли обычного графического пользователя через sudo (с сохранением SUDO_UID/SUDO_USER для штатного ярлыка и трея). Используйте распакованный root-owned архив из C. Запрещены параллельные обновления, `--force`, uninstall и disable. Время работы установщика контролируйте с консоли и журналом; при неожиданном зависании не убивайте процесс вслепую, проверьте состояние транзакции и приступайте к восстановлению по E. Команды запуска и вывода ниже выполняются только после состоявшегося согласования и успешной повторной сверки B.

~~~bash
set -euo pipefail
[[ "${APPROVED_WINDOW:-}" == working-b5cbbdeb && "$EUID" != 0 ]]
test "$ready_rc" -eq 0
sudo -n /bin/bash -ec 'cd "$1"; sha256sum --strict -c -- sources.sha256 backup.sha256
    tar --compare --acls --xattrs --numeric-owner --file payload.tar --directory=/' bash "$stage"
sudo -n /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$stage/candidate:$stage/candidate/src" \
    /usr/bin/python3 -B -P - "$stage" <<'PY'
import json
import sys
import time
from pathlib import Path
from docs.helpers import install_code_runtime as runtime
from docs.helpers.release_archive_window_readiness import daemon_identity

root = Path("/")
before = json.loads((Path(sys.argv[1]) / "runtime-before.json").read_text())
identity = daemon_identity()
assert identity is not None and identity.invocation == before["invocation"]
snapshot = runtime.read_snapshot(root)
assert runtime.snapshot_time_state(snapshot.get("updated"), time.time(),
                                   not_before=identity.started) == "fresh"
assert not runtime.snapshot_reasons(snapshot, fresh=True)
assert runtime.runtime(root, time.time()) == (before["slot"], before["port"])
assert runtime.settings(root) == before["settings"]
assert daemon_identity() == identity
print("FINAL_HOST_READY=PASS")
PY
apply_rc=0
sudo -n /usr/bin/sh "$stage/unpacked/xgw/packaging/install.sh" --yes \
    >"$pin_dir/INSTALL.log" 2>&1 || apply_rc=$?
printf 'INSTALL RC=%s\n' "$apply_rc"
~~~

При RC=0 выполните проверки после установки из локальной консоли. Следующий блок проверяет точный состав, локальные юниты, снимок нового демона, состояние защиты, исходный слот, версии файлов ядер и настройки, доступность прокси и целостность SQLite. Дождитесь свежего HEALTHY в пределах 180 секунд. Остальные проверки сети и GUI выполняются отдельно ниже.

~~~bash
set -euo pipefail
test "$apply_rc" -eq 0
post_rc=0
sudo -n /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$stage/candidate:$stage/candidate/src" \
    /usr/bin/python3 -B -P - "$stage" <<'PY' >"$pin_dir/POST.log" 2>&1 || post_rc=$?
import hashlib
import json
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path

from xgw.install import UNIT_FILES
from xgw.paths import Paths
from docs.helpers import install_code_readiness as files
from docs.helpers import install_code_runtime as runtime, install_code_live as live
from docs.helpers.release_archive_window_readiness import daemon_identity, systemd_registration

stage = Path(sys.argv[1])
before = json.loads((stage / "runtime-before.json").read_text())
paths = Paths(Path("/"))
source = stage / "unpacked/xgw"
installed = files.readiness(stage / "baseline", source, paths.root)
assert installed["state"] == "CANDIDATE" and installed["expected"] == 636
assert installed["matched_candidate"] == 636 and not any(
    installed[key] for key in ("missing", "extra", "drift")
)
units = files.registered_units(source, paths.root, list(UNIT_FILES))
assert units["matched"] == 10 and not units["missing"] and not units["modified"]
bundle = files.release_bundle_status(source, paths.root)
assert bundle == {"source": "VALID", "target": "MATCH", "version": "1.0.9"}
registration = systemd_registration()
assert registration["checked"] == registration["confirmed"] == 5
deadline = time.monotonic() + 180
while True:
    identity = daemon_identity()
    try:
        snapshot = runtime.read_snapshot(paths.root)
        if (identity is None or identity.invocation == before["invocation"]
                or runtime.snapshot_time_state(snapshot.get("updated"), time.time(),
                                               not_before=identity.started) != "fresh"
                or runtime.snapshot_reasons(snapshot, fresh=True)):
            raise runtime.StateError("post-update snapshot unready")
        slot, port = runtime.runtime(paths.root, time.time())
        if daemon_identity() != identity:
            raise runtime.StateError("daemon changed during verification")
    except (OSError, ValueError, KeyError, TypeError) as error:
        if time.monotonic() >= deadline:
            raise RuntimeError("no fresh healthy daemon after update") from error
        time.sleep(2)
    else:
        break
assert slot == before["slot"] and port == before["port"]
settings = runtime.settings(paths.root)
for key in ("etc/xgw/config.toml", "etc/xgw/panel.json"):
    assert settings[key] == before["settings"][key], key
for core, path in (("xray", paths.xray_bin), ("singbox", paths.singbox_bin)):
    with path.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == before[core + "_sha256"]
metadata = json.loads((stage / "db-metadata.json").read_text())
with closing(sqlite3.connect(paths.db_file.as_uri() + "?mode=ro", uri=True, timeout=5)) as db:
    assert db.execute("PRAGMA quick_check").fetchall() == [("ok",)]
    assert db.execute("PRAGMA user_version").fetchone()[0] == metadata["version"]
live.https(port)
assert daemon_identity() == identity
assert runtime.gui_snapshot(paths.root)["ready"]
print("POST_FILES=PASS FILES=636 UNITS=10 BUNDLE=1.0.9")
print("POST_RUNTIME=PASS CORES=MATCH SETTINGS=MATCH DB=OK")
PY
printf 'POST RC=%s\n' "$post_rc"
~~~

Для итоговой приёмки нужны также следующие результаты.

- Прочитайте `install_code_readiness` из закреплённого кандидата с параметрами `baseline`, `unpacked/xgw`, `--root / --release-bundle` (путь к распакованному архиву должен быть доступен чтению). Установленное состояние CANDIDATE, expected=636, matched_candidate=636, missing/extra/drift=0, десять совпадающих зарегистрированных файлов, каталог 1.0.9 VALID/MATCH. Проверка `release_archive_window_readiness` рассчитана на BASELINE до установки, поэтому для постпроверки используйте указанную сверку дерева и отдельно runtime/эффективные юниты.
- Активны все службы, необходимые по фактической конфигурации, `xgw.service`, Xray и активное поколение sing-box. Эффективные фрагменты совпадают с установленными, нет reload pending и неожиданных drop-in/неработающих обязательных юнитов. Перезапуски при штатной установке допускаются; сверяйте завершившийся запуск, устойчивость служб, прежние версии/байты бинарников, отсутствие незавершённого обновления/поколения и состояние защиты.
- Повторите `gui-snapshot` и `runtime` из `docs.helpers.install_code_runtime`, сравните capture mode/lifecycle, LAN/DHCP, WAN, маршруты, правила, контроль HTTPS обычного клиента и HTTPS через штатный прокси. Убедитесь в отсутствии незапланированного переключения на прямой путь. Наблюдайте здоровье не меньше двух последовательных свежих снимков, до завершения контрольных запросов.
- Сверьте хеши config.toml и panel.json с копией до установки. SQLite `PRAGMA quick_check=ok`, исходный user_version и доступность пользовательских данных. Сравните записи принятой конфигурации и версии ядер. Не требуется побайтное совпадение рабочей SQLite, поскольку нормальная работа демона обновляет события и статистику. Отдельно укажите изменение, если оно реально произошло.
- В текущем X11/KDE-сеансе запустите штатный GUI и обновите веб-панель. Отпечаток установленного Qt `567839ff1b755248`, `sidebar.py` SHA-256 `6f1968240d226666e2f3ee85b5cadd55466729eb252d69f80fb9e776dc9c9f10`, штатные пути импорта launcher/window/locations и манифеста. Проверить окно и трей, семь разделов, обе темы с возвратом прежней, Ctrl+F/↓/↑/Esc и сохранение запроса/активного сервера, появление метрик WAN, единственный экземпляр GUI. Открыть / и /zapret2; ответы /api/state с действующей авторизацией, 401 в чистой сессии, /login штатно; сверить отдаваемые app.js и index.html с принятыми файлами. Одноразовые ссылки и cookies хранить только локально. Проверки интерфейса выполняйте без изменения сервера, подписок, перехвата или настроек.
- При успешных проверках зафиксируйте UPDATE=PASS, сохраните приватную копию и отметьте ROLLBACK=AVAILABLE (фактический откат в рабочем окне не требуется при успешной установке). При неуспехе — UPDATE=FAILED, сохранить первую причину и перейти к E; отрицательный или неизвестный результат любой обязательной проверки не считается принятой установкой.

## E. Возврат рабочей базы при отказе

Возврат выполняется в том же согласованном окне с местной консолью, по проверенной процедуре SYSTEM и FILES. До действий сохраните журнал ошибки и состояние после отказа. Если отказ случился до замены, первичная сверка доказывает неизменность 631 файла базы, штатного состояния служб и VPN; лишний повторный перезапуск не нужен.

Если файлы уже заменены:

1. Завершите текущую транзакцию установщика или сначала восстановите её штатным механизмом восстановления файлов. При наличии `/opt/xgw/.install-code-pending.json` и временных файлов используйте принятый `recover_pending` из `proton_code_live.py` с распакованным закреплённым кандидатом, который под блокировкой вызывает `Installer._recover_code_files()`. Перед этим остановите только `xgw.service`, убедитесь, что процесс установки завершён. Если состояние транзакции не подтверждено, сохраните файлы и не запускайте параллельный установщик.
2. Сверьте SHA-256 резервной копии и архивов от root. Восстановите изменённые config.toml/panel.json из сохранённого архива с их исходными владельцами и правами до возврата предыдущего выпуска. Возврат остальных пользовательских и сетевых файлов делайте по фактическому журналу изменений и точечно. Если база данных требует возврата (несовместимая миграция, повреждение), сначала подтвердите остановку **всех** её писателей, сохраните отклонённую БД и связанные -wal/-shm/-journal в закрытом каталоге, затем восстановите проверенную SQLite Online Backup копию атомарной заменой и исходными UID/GID/mode из db-metadata.json. При исправной совместимой БД сохраните актуальные данные и статистику.
3. Установите предыдущий выпуск **из exact baseline.tar `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d`**, тем же штатным установщиком, что был принят в SYSTEM. Используйте сохранённую root-owned распаковку. Не используйте uninstall для возврата к предыдущему выпуску. Затем восстановите все десять фактических локальных unit-файлов из `payload.tar` с метаданными, восстановите исходное enablement по записи, перечитайте systemd. В системной репетиции подтверждён окончательный возврат локальных фрагментов после перезагрузки; в рабочем окне перезапустите необходимые службы с актуальной политикой или выполните согласованную перезагрузку с местной консоли, чтобы стали эффективными и локальные фрагменты. Архив до отката должен был подтвердить отсутствие 1.0.9; после успешного возврата базового кода и проверки, что комплект 1.0.9 не используется активным обработчиком или настройками, перенесите добавленный каталог в закрытый каталог отклонённых файлов, сохранив прежние версии.
4. Сверьте фактическую копию кода/launcher, локальные юниты, GUI/веб-файлы, settings, конфигурацию и журнал установки, прежние версии ядер, SQLite quick_check, режим/правила защиты и LAN/DHCP/WAN. При доказанном изменении бинарника ядра используйте точную копию его каталога из сохранённого payload.tar после остановки соответствующей службы в согласованном окне; затем восстановите исходную конфигурацию и поколение, запустите службу штатно и сверьте хеши. Проверьте новый свежий снимок, сервисы, обычный и проксированный HTTPS по тем же критериям, панель и исходный GUI. Восстановите исходные пользовательские файлы/ярлыки и журнал установки при подтверждённом изменении, затем повторите контроль.

Команды для штатного возврата базы и точного восстановления локальных unit-файлов после выполнения пунктов 1–2 (выполнять только в ветке отката):

~~~bash
set -euo pipefail
sudo -n /bin/bash -ec 'cd "$1"; sha256sum --strict -c -- sources.sha256 backup.sha256' bash "$stage"
restore_rc=0
sudo -n /usr/bin/sh "$stage/baseline/packaging/install.sh" --yes \
    >"$pin_dir/ROLLBACK-INSTALL.log" 2>&1 || restore_rc=$?
printf 'ROLLBACK_INSTALL RC=%s\n' "$restore_rc"
if (( restore_rc == 0 )); then
    sudo -n /bin/bash -ec 'cd "$1"
        tar --extract --acls --xattrs --numeric-owner --same-owner --same-permissions \
            --file payload.tar --directory=/ --files-from unit-paths.txt
        tar --compare --acls --xattrs --numeric-owner --file payload.tar \
            --directory=/ --files-from unit-paths.txt
        systemctl daemon-reload' bash "$stage"
fi
~~~

Если возврат штатным установщиком не завершается, с местной консоли и сохранённой проверенной распаковкой `saved` используйте проверенный файловый механизм `restore_code` (CODE_PATHS и фактические unit-файлы, без каталогов данных), после остановки демона и завершения pending-транзакции. Для него нужны сохранённые файлы и staging на тех же файловых системах, что целевые пути; проверяйте права и SHA-256 перед заменой. Отклонённое дерево сохраняйте отдельно. Восстановите исходные сетевые артефакты только при доказанном изменении и точно по записи, без массовой замены NetworkManager или nftables на работающем шлюзе. Не проводите повторное применение нового архива без разбора первой ошибки. Если ручной возврат нельзя подтвердить или устройство не восстанавливает VPN, сохраните резервную копию, журналы и состояние с локальной консоли, сообщите владельцу ROLLBACK=FAILED или PARTIAL и фактическое состояние. ROLLBACK=PASS требует совпадения исходной базы 631/631, фактических локальных юнитов и пользовательских настроек, валидной БД и восстановленного штатного сетевого пути с проверкой свежего статуса. Если внешний VPN стал недоступен независимо от возврата файлов, укажите отдельно причину и фактическое состояние.

## F. Отчёт и передача результата

Опубликуйте один обезличенный docs/reports/<UTC>_p1-working-gateway-b5cbbdeb-update.md при любом исходе. Укажите SHA ТЗ, кандидата, бандла, исходников и фактической базы, SHA-256 архива, результаты PIN, HOST_READINESS, ROTATION_DIAG (если блокирован), WINDOW, BACKUP, DB_BACKUP, APPLY, POST_FILES, SERVICES, VPN, LAN/WAN, DATABASE, GUI, WEB и ROLLBACK. Для блокировки укажите точный blocker, агрегаты свежего снимка, причину длительной DEGRADED при наличии доказательств и недостающие условия допуска. При успешном применении приведите итоговые 636 файлов, 10 юнитов, версии ядер, контрольный HTTPS, отметку SQLite, новый отпечаток GUI и подтверждение доступности панели. При возврате — исходные 631 файл, фактические local units, состояние БД, VPN и сетевые проверки. Полные хеши локальных приватных резервных копий, содержимое конфигов, адреса, токены, PID и логи оставьте только на ThinkCentre. Храните проверенную резервную копию до подтверждения владельцем результата. Изменять рабочую систему можно только при выполнении условий C–D.
