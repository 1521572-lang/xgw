# ThinkCentre · M2 · импорт Hysteria 2

Проверьте импорт интервалов смены порта и профилей Gecko и
Salamander в `hysteria2://` и `hy2://`. Для списка портов без
явного интервала берётся диапазон 10–30 с. Один явно заданный
минимум задаёт фиксированный интервал. При одном максимуме минимум
равен 10 с или самому максимуму, если он меньше 10 с. Нижняя
граница 5 с проверяется при импорте, как в закреплённом sing-quic.
[Схема URI Hysteria 2](https://hysteria.network/docs/developers/URI-Scheme/) · [Выход Hysteria 2 в sing-box 1.14.7](https://github.com/SagerNet/sing-box/blob/36c518d82febfc36a2ce65ab5557ab14948e9afa/docs/configuration/outbound/hysteria2.md) · [Проверка интервала в sing-quic](https://github.com/SagerNet/sing-quic/blob/ffca1ff8aeb0/hysteria/hop.go#L39-L58)

| Поле | Закреплённое значение |
|---|---|
| ID | p1-wave-m2-hysteria2-import-2026-12-06-823c8c10 |
| Кандидат | 823c8c1094d97478d99701cb0c28ecf03b939c96 |
| Родитель · диагностика M1 | 472740a00c4c44c58519b5fc5829c87f6b7ff200 |
| Отчёт M1 | 07e094be3ef04874aeb829481e57133785a9611e |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка бандла | refs/heads/test/wave-m2-hysteria2-import-20261206 |
| SHA-256 бандла | 2b88c4c6d06ed59eeaa48ed6ca47eb2b43d45b187f903726402fa613e02a60d7 |

[Бандл](artifacts/xgw-wave-m2-hysteria2-import.bundle)

## A. Закрепление

Прогон на Ubuntu 24.04 amd64 от обычного пользователя. Начните
из полного клона, задайте `TASK_SHA` из постоянной ссылки на ТЗ
и `TEST_PY` как абсолютный путь к Python 3.12 с pytest и
зависимостями XGW. Для фазы C нужен проверенный sing-box 1.14.7.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
repo=$(git rev-parse --show-toplevel)
remote=https://github.com/1521572-lang/xgw.git
base=ef0ef9da5ce458479697fcce419c212f8d4854b0
parent=472740a00c4c44c58519b5fc5829c87f6b7ff200
candidate=823c8c1094d97478d99701cb0c28ecf03b939c96
ref=refs/heads/test/wave-m2-hysteria2-import-20261206
card=docs/handoff/M2-HYSTERIA2-IMPORT-THINKCENTRE-2026-12-06.md
work=$(mktemp -d /tmp/xgw-m2.XXXXXXXX)
git -C "$repo" fetch --no-tags "$remote" refs/heads/docs/thinkcentre-updates
task=${TASK_SHA:-$(git -C "$repo" log -1 --format=%H FETCH_HEAD -- "$card")}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
git -C "$repo" merge-base --is-ancestor "$task" FETCH_HEAD
git -C "$repo" show "$task:$card" >/dev/null
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-wave-m2-hysteria2-import.bundle" >"$work/code.bundle"
printf '%s  %s\n' 2b88c4c6d06ed59eeaa48ed6ca47eb2b43d45b187f903726402fa613e02a60d7 \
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

## B. Импорт и регрессия

~~~bash
cd "$work/src"
contracts_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_ADDOPTS= PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 3s 180s "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider \
    -v -rs --tb=short --basetemp "$work/pt" --junitxml "$work/contracts.xml" \
    tests/test_convert.py tests/test_parsers.py tests/test_model.py tests/test_engine.py \
    tests/test_singbox.py tests/test_masking.py || contracts_rc=$?
printf 'CONTRACTS_EXIT=%s\n' "$contracts_rc"
~~~

| Фаза | Критерий |
|---|---|
| `PORTS` | В списке сохраняются заданные одиночные порты и диапазоны. Повтор из `mport` убирается. Прежняя ссылка с одним портом остаётся обычным выходом без смены портов. |
| `INTERVALS` | Формы с дефисом и подчёркиванием принимаются. Эквивалентные значения согласуются, конфликт и обратный диапазон отклоняются. Проверьте умолчание, фиксированный интервал, обе границы и один максимум. |
| `OBFS` | Gecko и Salamander остаются в sing-box, требуют пароль при явно заданном типе и сохраняют проверку TLS. Варианты Gecko различимы, прежний идентификатор может перейти к одному варианту. |
| `INPUT_ERRORS` | Ошибка нового параметра пропускает отдельную ссылку, сохраняет следующую и даёт объяснение без исходного значения. |
| `REGRESSION` | Проходят смежные тесты подписок, сборки, идентификаторов и маскирования. |

## C. Принятие конфигурации sing-box 1.14.7

Запустите `sing-box check` через штатный валидатор XGW.
Конфигурации синтетические и создаются во временном каталоге.
При отсутствии проверенной версии ядра отметьте `CORE_CONFIG`
как `BLOCKED` после выполнения B.

~~~bash
cd "$work/src"
export XGW_SINGBOX_BIN="${XGW_SINGBOX_BIN:?Укажите абсолютный путь к sing-box 1.14.7}"
[[ "$XGW_SINGBOX_BIN" = /* ]]
test -x "$XGW_SINGBOX_BIN"
version=$("$XGW_SINGBOX_BIN" version)
test "$(awk 'NR == 1 {print $3}' <<<"$version")" = 1.14.7
"$TEST_PY" -B - <<'PY'
import os
from pathlib import Path

from xgw.config import Config
from xgw.generator import singbox
from xgw.model import raw_to_node
from xgw.parsers.common import parse_link

bin_path = Path(os.environ["XGW_SINGBOX_BIN"])
base = "hy2://fixture-token@192.0.2.10"
for case, suffix in (
    ("single_port", ":443?sni=hy.example.com"),
    ("default_range", ":443,8443,9000-9003?sni=hy.example.com"),
    ("fixed_salamander", ":443,8443?hop-interval=15&sni=hy.example.com"
                         "&obfs=salamander&obfs-password=fixture-salamander"),
    ("gecko_range", ":443?mport=9000-9003&sni=hy.example.com&hop_interval=5.5"
                    "&hop_interval_max=45s&obfs=gecko&obfs-password=fixture-gecko"),
    ("max_only", ":443,8443?hop_interval_max=7s&sni=hy.example.com"),
):
    raw = parse_link(base + suffix)
    assert not raw.warnings and not raw.outbound, case
    plan = singbox.build(Config(), [raw_to_node(raw, "fixture")], {})
    assert plan is not None, case
    verdict, output = singbox.validate_config(plan.config, bin_path)
    assert verdict is True, (case, output)
    print(f"CORE_CONFIG {case}: PASS")
PY
~~~

## Отчёт

Опубликуйте `docs/reports/<UTC>_wave-m2-hysteria2-import.md` в
`docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата и
родителя, SHA-256 бандла, ОС, версию sing-box и результаты
`PIN`, `PORTS`, `INTERVALS`, `OBFS`, `INPUT_ERRORS`,
`REGRESSION`, `CORE_CONFIG`. Укажите число проверок, причины
пропусков и первую обезличенную ошибку. Публикуйте названия
сценариев и исходы. Ссылки, пароли и полный конфиг остаются
в закрытом каталоге ThinkCentre.
