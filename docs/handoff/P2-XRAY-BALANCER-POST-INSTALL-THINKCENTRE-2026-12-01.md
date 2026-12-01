# ThinkCentre · сверка JSON балансировщика после установки

Установленный `b508a1b8` совпал с кандидатом по 627 файлам и 10 юнитам. После обновления шлюз был `HEALTHY`, штатный локальный прокси вернул HTTP 200 и 57 620 байт. Рабочее окно прошло с полным установщиком и без замера HTTPS до обновления. Эта проверка подтверждает фактический ответ `api bi -json` и работу установленного Python-модуля на текущем Xray. [Отчёт рабочего окна](https://github.com/1521572-lang/xgw/blob/d27e88e5609f2cbef780c2619bec829881856375/docs/reports/2026-12-01T022905Z_p2-xray-balancer-window.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат и установленная ревизия | `b508a1b8e255a9af0d0515879bf337a3f8db9f2d` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/xray-balancer-json-20261201` |
| SHA-256 бандла | `9ddc873e39c3a1a44e21fdb95c163b7068194d3ceff1fed26ca0ca0b7af8e137` |

[Бандл кандидата](https://github.com/1521572-lang/xgw/blob/7905510837e647d3908f6d7851a169b829a9c1cd/docs/handoff/artifacts/xgw-xray-balancer-json.bundle)

DeepSeek Harness выполняет доступные фазы самостоятельно на ThinkCentre с Ubuntu 24.04 LTS. Прогон читает установленный файл, локальный API Xray и поля служб. Повторять установку и перезапуск не требуется. Запросы к физическому Wi-Fi-клиенту остаются в T12.

1. Из приватного клона сверь SHA-256 бандла и `git bundle verify`. Импортируй закреплённый ref, проверь полный SHA кандидата. Извлеки ожидаемый SHA-256 исходника `src/xgw/xraycore/api.py` по команде ниже.
2. Приватно сними `ActiveState`, `SubState`, `InvocationID`, `ExecMainStartTimestampMonotonic` и `NRestarts` для `xgw`, `xgw-xray` и sing-box по действующему слоту до и после. Приложи только итог `HOST_FIELDS=MATCH`, `DIFFER` или `UNAVAILABLE`.
3. Дай `D` абсолютный путь к новому приватному каталогу с правами 0700. Убедись, что `api.listen` в применённой конфигурации указывает на локальный сокет или loopback. Выполни проверку в обычной сессии. Если доступ к конфигурации или сокету ограничен, используй разрешённый владельцем способ чтения или запиши `BLOCKED_ACCESS`.

~~~bash
(
set -euo pipefail
umask 077
candidate=b508a1b8e255a9af0d0515879bf337a3f8db9f2d
expected=$(git show "$candidate:src/xgw/xraycore/api.py" | sha256sum)
cat >"$D/balancer-observe.py" <<'PY'
from pathlib import Path
import hashlib
import subprocess
import sys

library, binary, config = map(Path, sys.argv[1:4])
expected = sys.argv[4]
sys.path.insert(0, str(library))

from xgw.generator.builder import BALANCER_TAG
from xgw.xraycore import api

try:
    module = Path(api.__file__).resolve()
    if (module != (library / "xgw/xraycore/api.py").resolve()
            or hashlib.sha256(module.read_bytes()).hexdigest() != expected):
        print("INSTALLED_MODULE=MISMATCH")
        raise SystemExit(1)
    print("INSTALLED_MODULE=MATCH")
    config_before = config.read_bytes()
    if not api.applied_listen(config):
        print("BALANCER_API=BLOCKED_NO_ADDRESS")
        raise SystemExit(3)
    client = api.ApiClient(binary, config_file=config, timeout=4)
    text_before = client.balancer_info(BALANCER_TAG)
    raw = client._run("bi", BALANCER_TAG, flags=["-json"], raw_stdout=True)
    try:
        structured = api._parse_balancer_json(raw)
    except api.ApiError:
        print("BALANCER_API=FAIL_SCHEMA")
        raise SystemExit(1) from None
    installed = client.balancer_state(BALANCER_TAG)
    text_after = client.balancer_info(BALANCER_TAG)
    baseline, final = map(api.parse_balancer_info, (text_before, text_after))
except PermissionError:
    print("BALANCER_API=BLOCKED_ACCESS")
    raise SystemExit(3) from None
except (OSError, ValueError, api.ApiError, subprocess.SubprocessError):
    print("BALANCER_API=BLOCKED_READ")
    raise SystemExit(3) from None

if any("- Selects:" not in text for text in (text_before, text_after)):
    print("BALANCER_API=INCONCLUSIVE_TEXT_FORMAT")
    raise SystemExit(3)
try:
    same_config = config.read_bytes() == config_before
except OSError:
    print("BALANCER_API=BLOCKED_READ")
    raise SystemExit(3) from None
if baseline != final or not same_config:
    print("BALANCER_API=INCONCLUSIVE_STATE_CHANGED")
    raise SystemExit(3)
if baseline != structured or structured != installed:
    print("BALANCER_API=FAIL")
    raise SystemExit(1)
print("BALANCER_API=PASS")
PY
/usr/bin/timeout -k 2s 45s /usr/bin/python3 -I -B "$D/balancer-observe.py" \
    /opt/xgw/lib /opt/xgw/xray/xray /etc/xgw/xray/config.json "${expected%% *}"
)
~~~

Для `BALANCER_API=PASS` нужны совпадение хеша модуля, успешный JSON, совпадение его с текстом и методом `balancer_state()` и стабильные результаты текстовых чтений. При смене конфигурации или выбранных узлов в интервале можно повторить чтение один раз. Если сменился идентификатор активации ядра, для этого прохода укажи `INCONCLUSIVE`. Для недоступного локального API укажи причину и отдельно сохрани результат сверки модуля.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p2-xray-balancer-post-install.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла и итоги `PIN`, `INSTALLED_MODULE`, `BALANCER_API`, `HOST_FIELDS`. Публикуй только агрегаты и обезличенные причины. Теги узлов, конфигурация, адреса и поля процессов остаются приватными.

`xgw-acceptance-v1` покрывает изолированные проверки. Для этой проверки рабочего сокета требуется ручной запуск. Автоматический запуск зависит от регистрации отдельной процедуры чтения на ThinkCentre.
