# ThinkCentre · S1 · политика перехваченных DNS-запросов

DeepSeek Harness выполняет один непривилегированный проход на Ubuntu 24.04 LTS с Xray 26.11.9. Проверка использует временный конфиг и loopback-резолвер. Кандидат содержит изменения S1 поверх принятого S2. Для перехваченного DNS выбран локальный ответ REFUSED на типы кроме A/AAAA: штатный DNS-модуль Xray разрешает только адресные записи, а исходные пакеты остальных типов больше не пересылаются напрямую. Параметр `suppress_doh_discovery` управляет отдельным правилом для двух имён обнаружения. [Инженерное ТЗ волны S](https://github.com/1521572-lang/xgw/blob/74fbe1006e5bf48890b6be7c7f81ff2d428d2656/docs/handoff/AUDIT-WAVE-S-IMPROVEMENTS-2026-12-06.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p1-wave-s1-xray-dns-2026-12-06-3d0bb09d` |
| Кандидат | `3d0bb09d8d430eefe1e30a3014ec13e93a5c1974` |
| Родитель | `07fe2c46d3eff29f3665d6b38917d534c3a26127` |
| Ветка бандла | `refs/heads/test/wave-s1-xray-dns-20261206` |
| SHA-256 бандла | `6d5da9a4afcf417c571549308daa7cdcc20d00931e1f2fca00ccde7a140e9c6f` |

[Бандл кандидата](./artifacts/xgw-wave-s1-xray-dns.bundle)

## Закрепление

Начните из полного клона с предком `ef0ef9da5ce458479697fcce419c212f8d4854b0`. Укажите `TASK_SHA` из опубликованной ссылки на ТЗ, `TEST_PY` как абсолютный путь к Python с pytest и `XGW_XRAY_BIN` как абсолютный путь к проверенному Xray 26.11.9.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-s1.XXXXXXXX)
git -C "$repo" fetch --no-tags origin "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-wave-s1-xray-dns.bundle" >"$work/code.bundle"
printf '%s  %s\n' 6d5da9a4afcf417c571549308daa7cdcc20d00931e1f2fca00ccde7a140e9c6f \
    "$work/code.bundle" | sha256sum -c -
git -C "$repo" bundle verify "$work/code.bundle"
git clone -q --bare --no-local "$repo" "$work/git"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/wave-s1-xray-dns-20261206
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = 3d0bb09d8d430eefe1e30a3014ec13e93a5c1974
test "$(git -C "$work/git" rev-parse "$sha^")" = 07fe2c46d3eff29f3665d6b38917d534c3a26127
mkdir "$work/source"
git -C "$work/git" archive "$sha" | tar -xf - -C "$work/source"
~~~

## Приёмка

~~~bash
cd "$work/source"
export XGW_XRAY_BIN="${XGW_XRAY_BIN:?Укажите абсолютный путь к Xray 26.11.9}"
[[ "$XGW_XRAY_BIN" = /* ]]
test -x "$XGW_XRAY_BIN"
version=$("$XGW_XRAY_BIN" version)
test "$(awk 'NR == 1 {print $2}' <<<"$version")" = 26.11.9
PYTHONPATH="$work/source/src:$work/source/tests" "$TEST_PY" -B - <<'PYTHON'
import os
from pathlib import Path
from test_generator import _build
from xgw.generator.builder import build
from xgw.generator.validate import validate_config

_, cfg, selection = _build()
binary = Path(os.environ["XGW_XRAY_BIN"])
for label, mode, pool_all in (
    ("vpn", "off", False), ("pool_all", "off", True), ("standalone", "standalone", False),
):
    cfg.zapret2.mode = mode
    for suppress in (True, False):
        cfg.dns.suppress_doh_discovery = suppress
        result = build(cfg, selection, hosts={}, pool_all=pool_all)
        ok, message = validate_config(result.config, binary)
        assert ok is True, (label, suppress, message)
        print(f"XRAY_CONFIG {label} suppress={suppress}: PASS")
PYTHON
PYTHONPATH="$work/source/src" "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -v -rs --tb=short --basetemp "$work/pt" --junitxml "$work/results.xml" \
    tests/test_config.py tests/test_generator.py tests/test_tailscale.py tests/test_tailscale_t2.py \
    tests/test_api_integration.py::test_xray_intercepted_dns_rejects_non_address_queries_locally \
    tests/test_api_integration.py::test_xray_dns_query_strategy_on_loopback \
    tests/test_apply_live.py::test_installed_version_and_validation
~~~

| Фаза | Критерий |
|---|---|
| `CONFIG` | Булев параметр читается с умолчанием `true`. Неверный тип даёт предупреждение и возврат к умолчанию. |
| `XRAY_CONFIG` | `xray run -test` принимает все шесть сочетаний VPN, `pool_all`, Standalone и параметра обнаружения. |
| `DISCOVERY` | Для двух точных имён обнаружения A/AAAA возвращают NXDOMAIN при включённом параметре, в том числе для AAAA при стратегии UseIPv4. При выключении действуют обычные правила семейства. |
| `NON_IP` | SVCB, HTTPS, TXT, MX, SRV и PTR получают REFUSED при обоих значениях параметра. Контрольный UDP-сокет не получает исходные пакеты. |
| `REGRESSION` | Контракты конфигурации, генератора, Tailscale и существующие проверки стратегии A/AAAA проходят. |

Если Xray 26.11.9 недоступен, выполните тесты конфигурации, генератора и Tailscale отдельно и отметьте зависимые фазы как `BLOCKED`. При любом исходе опубликуйте один обезличенный Markdown `<UTC>_wave-s1-xray-dns.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ и кандидата, SHA-256 бандла, ОС, версию Xray, исходы `PIN` и остальных фаз, число тестов, пропуски и первую обезличенную ошибку. Полный JUnit сохраните на ThinkCentre.

Для автоматического запуска требуется зарегистрировать на ThinkCentre рецептуру проверки политики DNS с локальным Xray.
