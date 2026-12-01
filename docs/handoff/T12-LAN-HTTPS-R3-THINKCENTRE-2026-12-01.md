# ThinkCentre · HTTPS с физического LAN-клиента на установленном XGW

На ThinkCentre установлен кандидат `affb5990d70cc68c2c8f139ef1f8f7ac5545a912`. В рабочем окне подтверждены файлы поставки, конфигурация и HTTP 200 панели. Этот результат оставляет открытым HTTPS с отдельного физического устройства. Предыдущий прогон T12 завершился без клиентского запроса из-за отсутствия авторизованного доступа. [Отчёт рабочего окна](https://github.com/1521572-lang/xgw/blob/7d58c40c0cbf5e2177f81318edb2a5def4d62f0a/docs/reports/2026-12-01T000022Z_p0-zapret2-install-window.md) · [Предыдущий отчёт T12](https://github.com/1521572-lang/xgw/blob/74f3d3a500aed47f5c00747a3f5eacf575245031/docs/reports/2026-11-26T102226Z_t12-lan-https-r2.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат и установленная ревизия | `affb5990d70cc68c2c8f139ef1f8f7ac5545a912` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref бандла | `refs/heads/test/zapret2-install-filetypes-20261201` |
| SHA-256 бандла | `0f154e7e88f450a76002c7f6e3ab23d58130024d482a7afb7d61518d7f15f5fc` |

Используется уже опубликованный [бандл кандидата](https://github.com/1521572-lang/xgw/blob/30f73b14f5f352b6ff0d65c3644e3686d5c4e853/docs/handoff/artifacts/xgw-zapret2-install-filetypes.bundle). Он содержит процедуры и тесты T12 в точном дереве установленной ревизии. DeepSeek Harness запускает проверку вручную на ThinkCentre с Ubuntu 24.04 LTS от обычной учётной записи в приватном клоне. Команды на шлюзе читают штатный статус, поля служб, настройки, метрики и журнал. Единственный внешний запрос выполняется с предоставленного владельцем физического клиента при рабочем LAN и доступных исходных метриках. Любые изменения шлюза требуют согласованного окна.

## Доступ к клиенту

Используй только заранее авторизованное физическое LAN-устройство. Для штатного SSH задай `XGW_T12_LAN_SSH` как предоставленный владельцем алиас с уже доверенным ключом хоста. Для двух терминалов задай `XGW_T12_LAN_TERMINAL=1` и скопируй на авторизованный Linux-клиент `docs/helpers/lan_https_sample.py` из дерева кандидата после проверки бандла. Для клиента нужны Python 3, curl и ip. При нескольких адресах LAN задай `XGW_T12_LAN_GATEWAY` по штатной настройке клиента. При отсутствии авторизованного устройства оставь оба способа незаданными. Тогда выполни подготовку, контракты и чтение доступных полей шлюза.

В режиме двух терминалов запусти на клиенте команду один раз после `LAN_WINDOW_READY`. Передай JSON по приватному каналу в путь, указанный исполнителем в терминале шлюза, с правами 0600.

~~~bash
umask 077
sample=$(mktemp)
python3 -B ./lan_https_sample.py >"$sample"
printf 'Private sample: %s\n' "$sample"
~~~

## Запуск на ThinkCentre

Из приватного клона запусти блок ниже. `XGW_TEST_PYTHON` может указывать на проверенное окружение pytest. Скрипт использует ограниченные по времени команды. Приватные файлы сохраняются в каталоге прогона. Для конкретного чтения с недостаточными правами укажи блокер фазы.

~~~bash
bash <<'BASH'
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 ]]
CODE=affb5990d70cc68c2c8f139ef1f8f7ac5545a912
REPO=$(git rev-parse --show-toplevel)
PY=/usr/bin/python3
TEST_PY=${XGW_TEST_PYTHON:-$PY}
D=$(mktemp -d "$HOME/xgw-t12-lan-r3.XXXXXXXX")
HANDOFF=30f73b14f5f352b6ff0d65c3644e3686d5c4e853
git -C "$REPO" fetch --no-tags origin "$HANDOFF"
git -C "$REPO" show "$HANDOFF:docs/handoff/artifacts/xgw-zapret2-install-filetypes.bundle" >"$D/lan.bundle"
printf '%s  %s\n' '0f154e7e88f450a76002c7f6e3ab23d58130024d482a7afb7d61518d7f15f5fc' "$D/lan.bundle" | sha256sum --check -
git -C "$REPO" cat-file -e "ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}" ||
  git -C "$REPO" fetch --no-tags origin ef0ef9da5ce458479697fcce419c212f8d4854b0
git -C "$REPO" bundle verify "$D/lan.bundle"
git -C "$REPO" fetch --no-tags "$D/lan.bundle" refs/heads/test/zapret2-install-filetypes-20261201
test "$(git -C "$REPO" rev-parse FETCH_HEAD)" = "$CODE"
mkdir "$D/tree"
git -C "$REPO" archive "$CODE" src tests docs/helpers vpn_ui pyproject.toml | tar -x -C "$D/tree"
printf 'OS %s\nPINNED %s\nPRIVATE_ARTIFACTS %s\n' "$PRETTY_NAME" "$CODE" "$D"
uname -r
export PYTHONPATH="$D/tree:$D/tree/src:$D/tree/tests"
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTEST_ADDOPTS=
cd "$D/tree"

snapshot() {
  sudo -n timeout -k 3 60 "$PY" -I -B - snapshot <docs/helpers/audit_host_observe.py &&
    sudo -n sha256sum /etc/xgw/config.toml /etc/xgw/panel.json
}

xray_snapshot() {
  sudo -n timeout -k 2 8 /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin \
    "PYTHONPATH=$D/tree/src" "$PY" -B -P -m xgw.desync.route_evidence snapshot
}

run_phase() {
  local label=$1 code=0
  shift
  "$@" >"$D/$label.log" 2>&1 || code=$?
  printf '%s_EXIT %s\n' "$label" "$code"
  return "$code"
}

capture_admission() {
  sudo -n timeout -k 2 15 xgw status --json >"$D/status.private.json" \
    2>"$D/status.private.err" || { printf 'LAN_STATUS_UNAVAILABLE\n'; return 3; }
  "$PY" -B -P - "$D/status.private.json" "${XGW_T12_LAN_GATEWAY:-}" >"$D/gateway" <<'PYTHON' || return 3
import json
import subprocess
import sys
from pathlib import Path

from xgw.desync.lan_control import _lan_address


def gateway():
    capture = json.loads(Path(sys.argv[1]).read_bytes())["capture"]
    interface = capture.get("lan_if")
    if (capture.get("mode") != "on" or capture.get("lan") is not True
            or capture.get("loaded") is not True or capture.get("blocked") or not interface):
        return None
    data = subprocess.check_output(["ip", "-j", "-4", "address", "show", "dev", interface],
                                   stderr=subprocess.DEVNULL, timeout=3)
    addresses = set()
    for link in json.loads(data):
        for row in link.get("addr_info", []):
            try:
                addresses.add(str(_lan_address(row.get("local"))))
            except ValueError:
                continue
    selected = sys.argv[2]
    if selected:
        return selected if selected in addresses else None
    return next(iter(addresses)) if len(addresses) == 1 else None


try:
    address = gateway()
except (OSError, ValueError, KeyError, subprocess.SubprocessError):
    address = None
if not address:
    raise SystemExit(3)
print(address)
PYTHON
}

client_window() {
  local host=${XGW_T12_LAN_SSH:-} terminal=${XGW_T12_LAN_TERMINAL:-0} gateway start end
  if [[ $terminal == 1 ]]; then
    [[ -z $host ]] || { printf 'LAN_CHOOSE_ONE_CLIENT_METHOD\n'; return 3; }
    exec 3<>/dev/tty || { printf 'LAN_TERMINAL_UNAVAILABLE\n'; return 3; }
  elif [[ -z $host ]]; then
    printf 'LAN_NOT_RUN_NO_AUTHORIZED_CLIENT\n'
    return 3
  fi
  [[ $host != -* && $host != *[[:space:]]* ]] || return 3
  [[ -s "$D/gateway" ]] || { printf 'LAN_ADMISSION_INCOMPLETE\n'; return 3; }
  gateway=$(<"$D/gateway")

  if [[ $terminal == 1 ]]; then
    printf 'Prepare the LAN terminal. Press Enter on this terminal when ready.\n' >&3
    read -r -t 60 -u 3 || { printf 'LAN_NOT_RUN_TERMINAL_NOT_READY\n'; return 3; }
  fi
  start=$(date +%s) || return
  xray_snapshot >"$D/xray.before.json" || { printf 'LAN_XRAY_BEFORE_UNAVAILABLE\n'; return 3; }
  if [[ $terminal == 1 ]]; then
    printf 'LAN_WINDOW_READY · Run one LAN sample now. Window: 20 seconds.\n' >&3
    sleep 20
  else
    timeout -k 2 20 ssh -T -o BatchMode=yes -o StrictHostKeyChecking=yes -o ClearAllForwardings=yes -o ConnectTimeout=4 \
      -- "$host" 'python3 -B -' <docs/helpers/lan_https_sample.py \
      >"$D/client.json" 2>"$D/client.private.err" \
      || { printf 'LAN_CLIENT_SAMPLE_UNAVAILABLE\n'; return 3; }
  fi
  xray_snapshot >"$D/xray.after.json" || { printf 'LAN_XRAY_AFTER_UNAVAILABLE\n'; return 3; }
  end=$(date +%s) || return
  end=$((end + 1))
  sudo -n timeout -k 2 8 journalctl -q --no-pager -b -u xgw-xray.service \
    --since "@$start" --until "@$end" -n 512 -o json --output-fields=MESSAGE,_PID,_BOOT_ID,_SYSTEMD_UNIT \
    >"$D/xray.private.jsonl" 2>"$D/xray.private.err" \
    || { printf 'LAN_JOURNAL_UNAVAILABLE\n'; return 3; }
  if [[ $terminal == 1 ]]; then
    printf 'Save the private JSON as %s/client.json, chmod 600, then press Enter.\n' "$D" >&3
    read -r -t 120 -u 3 || { printf 'LAN_CLIENT_SAMPLE_UNAVAILABLE\n'; return 3; }
    [[ -f $D/client.json && ! -L $D/client.json ]] || return 3
  fi
  "$PY" -B -P -m xgw.desync.lan_control --require-vpn --gateway "$gateway" "$D/client.json" \
    "$D/xray.before.json" "$D/xray.after.json" "$D/xray.private.jsonl"
}

before=0
snapshot >"$D/state.before" 2>"$D/snapshot.before.err" || before=$?
run_phase CONTRACTS timeout -k 3 120 "$TEST_PY" -B -P -m pytest \
  -o addopts= -p no:cacheprovider --color=no -v -rs --tb=short --portable \
  --basetemp "$D/pytest" --junitxml "$D/contracts.junit.xml" tests/test_desync_lan_control.py tests/test_desync_vpn_control.py \
  tests/test_desync_route_evidence.py tests/test_selective_probe_watch.py || true
run_phase ADMISSION capture_admission || true
run_phase LAN client_window || true
after=0
snapshot >"$D/state.after" 2>"$D/snapshot.after.err" || after=$?
if [[ $before == 0 && $after == 0 ]]; then
  if cmp -s "$D/state.before" "$D/state.after"; then
    printf 'T12_GATEWAY_UNCHANGED\n'
  else
    printf 'T12_GATEWAY_SNAPSHOT_DIFF\n'
  fi
else
  printf 'T12_GATEWAY_SNAPSHOT_NOT_AVAILABLE %s %s\n' "$before" "$after"
fi
BASH
~~~

## Итоги

- `PIN` подтверждает проверку SHA-256 и импорт точного кандидата. `CONTRACTS` включает число прошедших и пропущенных тестов и код выхода.
- `ADMISSION` подтверждает доступ к статусу, включённый LAN и однозначно выбранный адрес шлюза. Если запрос выполнить невозможно, укажи конкретную причину в `LAN=NOT_RUN`. Для завершённого HTTPS с `accepted_route.state=observed` зафиксируй код, число байтов и категорию маршрута. При недостающих свидетельствах укажи `LAN=INCONCLUSIVE`.
- `BRIDGE=PASS` требует группы `sing-box` у этого запроса. При группе `xray` укажи результат LAN и `BRIDGE=NOT_RUN`. Поля состояния до и после оцениваются отдельно как `HOST_FIELDS=MATCH`, `DIFFER` или `UNAVAILABLE`.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_t12-lan-https-r3.md` в ветке `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, метод доступа и итоги фаз. Публикуй только агрегаты и обезличенные причины. Адреса, имена устройств, журналы, приватные пути и конфигурация остаются у исполнителя.

Рецептура `xgw-acceptance-v1` поддерживает изолированные проверки. Этот прогон требует доступа к рабочему шлюзу и участия авторизованного физического клиента. Используется ручное выполнение и один Markdown.
