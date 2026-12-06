# ThinkCentre · M4a · Буферы QUIC и очереди WAN

`xgw diag` показывает пределы системных UDP-буферов и дисциплины
очередей WAN. `network.quic_buffer_tuning = true` разрешает `xgw net up`
поднять доступные `net.core.rmem_max` и `net.core.wmem_max` до 8 МиБ.
При загрузке это делает xgw-net после системного sysctl.d. `xgw net down`,
удаление и выключение опции возвращают значения из журнала текущей
загрузки для ключей, которые по-прежнему равны установленному порогу.
[Рекомендации quic-go](https://quic-go.net/docs/quic/optimizations/) · [tc-cake(8)](https://man7.org/linux/man-pages/man8/tc-cake.8.html)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-wave-m4-quic-buffers-2026-12-06-43a3c422 |
| Кандидат | 43a3c422c5cb00cbb5b26cecdc79d495e9362014 |
| Родитель · принятый M3 | 6fd45c4f59f0f58a1626d565fb05b749f9f2a57d |
| Отчёт M3 | 2ed0321ad61543a77bfd39963801ae6c45681f9d |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/wave-m4-quic-buffers-20261206 |
| SHA-256 бандла | c6b6fc194fdfc241c361d75c6a023e756fa5419fccb643feea1cd09e6dbbe217 |

[Бандл](artifacts/xgw-wave-m4-quic-buffers.bundle)

## A. Закрепление

Начните из полного клона на Ubuntu 24.04 amd64 от обычного
пользователя. Укажите `TASK_SHA` из постоянной ссылки на ТЗ и
`TEST_PY` как абсолютный путь к Python 3.12 с pytest и зависимостями XGW.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
repo=$(git rev-parse --show-toplevel)
remote=https://github.com/1521572-lang/xgw.git
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
parent=6fd45c4f59f0f58a1626d565fb05b749f9f2a57d
candidate=43a3c422c5cb00cbb5b26cecdc79d495e9362014
ref=refs/heads/test/wave-m4-quic-buffers-20261206
card=docs/handoff/M4-QUIC-BUFFERS-THINKCENTRE-2026-12-06.md
work=$(mktemp -d /tmp/xgw-m4.XXXXXXXX)
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
task=${TASK_SHA:-$(git -C "$repo" log -1 --format=%H FETCH_HEAD -- "$card")}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" merge-base --is-ancestor "$task" FETCH_HEAD
git -C "$repo" show "$task:$card" >/dev/null
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-wave-m4-quic-buffers.bundle" >"$work/code.bundle"
printf '%s  %s\n' c6b6fc194fdfc241c361d75c6a023e756fa5419fccb643feea1cd09e6dbbe217 \
    "$work/code.bundle" | sha256sum --strict -c -
if ! git -C "$repo" cat-file -e "$base^{commit}"; then
    git -C "$repo" fetch --no-tags "$remote" "$base"
fi
git clone --quiet --shared --no-checkout "$repo" "$work/src"
git -C "$work/src" bundle verify "$work/code.bundle"
git -C "$work/src" fetch --no-tags "$work/code.bundle" "$ref"
test "$(git -C "$work/src" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/src" rev-parse "$candidate^")" = "$parent"
git -C "$work/src" switch --detach "$candidate"
export XGW_ROOT="$work/root"
export PYTHONPATH="$work/src/src:$work/src"
printf 'TASK_SHA=%s\nCANDIDATE_SHA=%s\nWORK=%s\n' "$task" "$candidate" "$work"
~~~

## B. Контракты и регрессия в изоляции

~~~bash
cd "$work/src"
contracts_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 3s 240s "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -v -rs --tb=short --basetemp "$work/pt" --junitxml "$work/contracts.xml" \
    tests/test_config.py tests/test_net.py tests/test_diag.py tests/test_install.py || contracts_rc=$?
printf 'CONTRACTS_EXIT=%s\n' "$contracts_rc"
~~~

| Фаза | Критерий |
|---|---|
| `CONFIG` | Умолчание и неверный тип оставляют настройку выключенной. Явное `true` загружается. |
| `SYSCTL` | В имитации `/proc/sys` низкий лимит повышается до 8 388 608. Изначально равный или более высокий сохраняется. Отсутствие одного ключа и отказ записи не мешают второму ключу или сети. |
| `RESTORE` | Повторный запуск сохраняет исходное значение. После opt-out, `net down` и удаления восстанавливаются ключи XGW, более высокое значение администратора остаётся. Повтор `net down` после отказа завершает восстановление. |
| `DIAG` | При низком или недоступном лимите выводится `WARN`, при 8 МиБ и выше — `OK`. Из `tc -j qdisc show dev` читаются виды очередей WAN. Ошибка чтения либо отсутствие `tc` дают `WARN`. |
| `REGRESSION` | Смежные контракты настройки сети, диагностики, установки и удаления проходят. |

## C. Чтение на ThinkCentre

Эта фаза вызывает только две новые проверки и отдельно считывает
те же данные ядра. Сверьте число байт и список видов очередей.
`WARN` при недоступном ключе, WAN либо `tc` допустим, если независимое
чтение даёт тот же исход. Уберите имя интерфейса из отчёта.

~~~bash
cd "$work/src"
for key in net.core.rmem_max net.core.wmem_max; do
    sysctl "$key" || true
done
wan=$(ip -j route show default | "$TEST_PY" -B -c \
    'import json, sys; print(next((r["dev"] for r in json.load(sys.stdin) if r.get("dev")), ""))')
if [[ -n "$wan" ]] && command -v tc >/dev/null; then
    tc -j qdisc show dev "$wan" || true
fi
"$TEST_PY" -B - <<'PYTHON'
from xgw.config import Config
from xgw.diag import Diag, render
from xgw.paths import Paths

checker = Diag(Config(), Paths.from_env(), net=False)
print(render(checker._quic_buffers() + checker._wan_sqm()))
PYTHON
~~~

## D. Отдельная VM и сравнение CAKE

`VM_KERNEL`. При наличии отдельной Ubuntu VM со снимком проверьте
загрузку xgw-net при одном лимите ниже 8 МиБ и другом выше,
перезапуск службы, повтор после перезагрузки и откат при `net down`.
В VM настройте исходные лимиты обычным системным файлом sysctl.d.
Зафиксируйте значения до xgw-net, после старта и после отката.
При отсутствии VM отметьте `VM_KERNEL=BLOCKED`.

`BENCH_CAKE`. На выделенном WAN-стенде с известной скоростью узкого
места сравните исходную очередность и CAKE `diffserv4 nat` с полосой
чуть ниже измеренного ограничения. Используйте только синтетический
трафик и фиксированные условия. Снимите минимум три чередующиеся пары
и запишите полосу, RTT без нагрузки и под нагрузкой, p95 задержки,
потери и CPU. Верните исходную дисциплину и подтвердите её снимком.
При отсутствии стенда отметьте `BENCH_CAKE=BLOCKED`. Все записи sysctl
и изменения очередей в этой фазе относятся к выделенному стенду.

## Отчёт

Опубликуйте `docs/reports/<UTC>_wave-m4-quic-buffers.md` в
`docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата и
родителя, SHA-256 бандла, ОС, ядро и итоги `PIN`, `CONFIG`,
`SYSCTL`, `RESTORE`, `DIAG`, `REGRESSION`, `HOST_READ`,
`VM_KERNEL`, `BENCH_CAKE`. Укажите число тестов, пропуски,
первую обезличенную ошибку и блокеры. JUnit, полный вывод `tc` и
сырые замеры остаются в закрытом каталоге ThinkCentre.
