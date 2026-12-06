# ThinkCentre · M1 · диагностика UDP GRO

`xgw diag` показывает фактические флаги UDP GRO на заданном WAN,
интерфейсах маршрутов по умолчанию IPv4 и IPv6 и LAN при включённом
перехвате LAN. Для результата `OK` ожидаются
`rx-udp-gro-forwarding=on`, `rx-gro-list=off` и общий GRO в состоянии
`on`. Диагностика читает настройки через `ethtool -k` и отмечает
наличие снимка Offload Engine для этого интерфейса. Решение об
автоприменении остаётся открытым до стендовых замеров.
[Рекомендации Tailscale по производительности](https://tailscale.com/docs/reference/best-practices/performance) · [План второй волны](https://github.com/1521572-lang/xgw/blob/74fbe1006e5bf48890b6be7c7f81ff2d428d2656/docs/handoff/AUDIT-WAVE-S-IMPROVEMENTS-2026-12-06.md#2-подготовленная-очередь-второй-волны-m1m4)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-wave-m1-udp-gro-diag-2026-12-06-472740a0 |
| Кандидат | 472740a00c4c44c58519b5fc5829c87f6b7ff200 |
| Родитель · принятый S4 | 0d0c59d5a5300b3135c26c4aceca171693736e43 |
| Отчёт S4 | 9829f74eede1f53115e78d5b20d278bfa8f7aa17 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/wave-m1-udp-gro-diag-20261206 |
| SHA-256 бандла | 4f332f534b0824079f29642e97e04b589f1e5b3e8566b9ad9eff8eb3a3124f70 |

[Бандл](artifacts/xgw-wave-m1-udp-gro-diag.bundle)

## A. Закрепление

Начните из полного клона на Ubuntu 24.04 amd64. Укажите `TASK_SHA`
из постоянной ссылки на ТЗ и `TEST_PY` как абсолютный путь к
Python 3.12 с pytest и зависимостями XGW. Фазы A–C выполняет обычный
пользователь.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
repo=$(git rev-parse --show-toplevel)
remote=https://github.com/1521572-lang/xgw.git
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
parent=0d0c59d5a5300b3135c26c4aceca171693736e43
candidate=472740a00c4c44c58519b5fc5829c87f6b7ff200
ref=refs/heads/test/wave-m1-udp-gro-diag-20261206
card=docs/handoff/M1-UDP-GRO-DIAG-THINKCENTRE-2026-12-06.md
work=$(mktemp -d /tmp/xgw-m1.XXXXXXXX)
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
task=${TASK_SHA:-$(git -C "$repo" log -1 --format=%H FETCH_HEAD -- "$card")}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" merge-base --is-ancestor "$task" FETCH_HEAD
git -C "$repo" show "$task:$card" >/dev/null
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-wave-m1-udp-gro-diag.bundle" >"$work/code.bundle"
printf '%s  %s\n' 4f332f534b0824079f29642e97e04b589f1e5b3e8566b9ad9eff8eb3a3124f70 \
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

## B. Контракты диагностики и Engine

~~~bash
cd "$work/src"
contracts_rc=0
env -u XGW_XRAY_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 3s 180s "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -v -rs --tb=short --basetemp "$work/pt" --junitxml "$work/contracts.xml" \
    tests/test_diag.py tests/test_nfqws2.py \
    tests/test_ops.py::test_wan_is_the_default_route_interface_unless_configured \
    || contracts_rc=$?
printf 'CONTRACTS_EXIT=%s\n' "$contracts_rc"
~~~

| Фаза | Критерий |
|---|---|
| `ROUTES` | Заданный WAN, маршруты IPv4 и IPv6 и ветви multipath читаются один раз на интерфейс. Loopback, TUN XGW и `tailscale0` исключены. |
| `FLAGS` | Ровно по текущим значениям формируется `OK` или `WARN`. `[requested …]` не подменяет фактическое состояние. Фиксированный флаг виден, отсутствующий остаётся неизвестным. |
| `ENGINE` | Изменение, откат и журнал существующих флагов Engine проходят регрессию. Снимок в новом контракте прочитан без изменений. Диагностический путь вызывает только `ethtool -k`. |

## C. Чтение флагов реального ядра

Временный конфиг проверяет обычную точку входа без доступа к
рабочему конфигу и без сетевых проб. В закрытом каталоге сравните
выбранные интерфейсы и значения с `ip` и `ethtool -k`. В отчёт
переносите условные имена интерфейсов, уровни и три флага.

~~~bash
cd "$work/src"
printf '[capture]\nlan = false\nlocal = false\n' >"$work/diag.toml"
ip -j route show default >"$work/routes4.json"
ip -j -6 route show default >"$work/routes6.json"
diag_rc=0
env -u XGW_XRAY_BIN "$TEST_PY" -B -m xgw diag \
    --config "$work/diag.toml" --no-net --json >"$work/diag.json" || diag_rc=$?
printf 'DIAG_EXIT=%s\n' "$diag_rc"
"$TEST_PY" -B - "$work/diag.json" <<'PY'
import json
import sys
from pathlib import Path

checks = json.loads(Path(sys.argv[1]).read_text())
gro = [check for check in checks if check["name"].startswith("UDP GRO")]
assert gro and all(check["level"] in ("OK", "WARN") for check in gro)
print(json.dumps(gro, ensure_ascii=False))
PY
~~~

Итоговый код `xgw diag` включает результаты всех групп. Для
`DIAG_HOST` оценивайте строки UDP GRO и сверку с ядром. Отсутствие
инструмента или подходящего интерфейса отметьте как блокер нативной
сверки после подтверждения корректного `WARN`.

## D. Замер на отдельном стенде

Выполните сравнение на выделенном маршрутизаторе и двух стендовых
узлах. Трафик и смена флагов остаются в стендовой сети. Для каждого
пути укажите версию ядра, тип интерфейса, режим, MTU, направление,
версию инструмента, размер датаграммы, заданную скорость и время.

1. Снимите текущие флаги при включённом общем GRO. Проверьте,
   что за тестовый интерфейс не отвечает Engine и нет ожидающего
   восстановления Offload.
2. Для исходного профиля и пары `rx-udp-gro-forwarding=on`,
   `rx-gro-list=off` снимите по три сопоставимых прогона, чередуя
   профили. После каждого переключения сверьте фактические флаги и
   восстановите исходный профиль в конце. Если драйвер уже в
   целевом профиле, используйте отдельное контролируемое состояние
   `off/off` как исходное и укажите это в отчёте.
3. Измерьте принимаемую скорость, потери UDP и загрузку CPU
   маршрутизатора при одинаковой нагрузке. Используйте `iperf3 -u`
   или штатные инструменты стенда. Отдельно укажите исходы для
   обычной маршрутизации, Tailscale и Hysteria 2. Для каждого пути
   нужны его собственные данные. Если туннель, стенд или смена
   флагов недоступны, укажите блокер соответствующей серии.

## Отчёт

Опубликуйте `docs/reports/<UTC>_wave-m1-udp-gro-diag.md` в
`docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата и
родителя, SHA-256 бандла, ОС, ядро и результаты `PIN`, `ROUTES`,
`FLAGS`, `ENGINE`, `DIAG_HOST`, `BENCH_UDP`,
`BENCH_TAILSCALE`, `BENCH_HYSTERIA2`. Укажите количество
проверок, пропуски и первую обезличенную ошибку. Для серий добавьте
медиану и разброс CPU, скорости и потерь, а также сверку исходных
флагов после прогона. JUnit и сырые данные сохраните локально.
