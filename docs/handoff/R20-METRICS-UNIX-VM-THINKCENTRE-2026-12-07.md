# ThinkCentre · R-20 · права на Unix-сокет метрик Xray

Проверить на Xray 26.11.9, что вход `tunnel` может отдавать `/debug/vars` через Unix-сокет с правами `0660`. Стенд маршрутизирует только этот вход в `metrics.tag`. Результат определит, можно ли использовать сокет с правами группы при доработке XGW. [Метрики Xray](https://xtls.github.io/en/config/metrics.html) · [Настройка входа Xray](https://xtls.github.io/en/config/inbound.html)

| Поле | Закреплённое значение |
|---|---|
| ID | `p2-r20-metrics-unix-vm-2026-12-07-27a20850` |
| Кандидат | `27a208502b55514f4e6cf3a27aff08341ccc41d9` |
| Родитель и предок бандла | `b1945cf68c3d67569312f341027105e0f5e9faa0` |
| Ветка бандла | `refs/heads/test/r20-metrics-unix-vm-20261207` |
| SHA-256 бандла | `dc923e19f121748824666b4d530c6116d7f2b2b2bdea9b20222d883637a3ca6f` |

## Закрепление и локальные контракты

Выполните оба блока в одной оболочке Bash в выделенной VM Ubuntu 24.04 amd64. Откройте копию репозитория XGW с `origin` на GitHub. Укажите полный `TASK_SHA` из ссылки на карточку, абсолютный `TEST_PY` с pytest и абсолютный `XGW_XRAY_BIN` для проверенного Xray 26.11.9 (`676eaf6`) из прогона R-05.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
test "$ID" = ubuntu
test "$VERSION_ID" = 24.04
test "$(uname -m)" = x86_64
systemd-detect-virt --vm --quiet
test "$(id -u)" -ne 0
test ! -e /opt/xgw
test ! -e /usr/local/bin/xgw
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
parent=b1945cf68c3d67569312f341027105e0f5e9faa0
candidate=27a208502b55514f4e6cf3a27aff08341ccc41d9
card=docs/handoff/R20-METRICS-UNIX-VM-THINKCENTRE-2026-12-07.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-r20-metrics.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-r20-metrics-unix-vm.bundle" >"$work/code.bundle"
printf '%s  %s\n' dc923e19f121748824666b4d530c6116d7f2b2b2bdea9b20222d883637a3ca6f \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/r20-metrics-unix-vm-20261207
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
printf 'PIN=PASS\n'
contracts_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="$PWD/src" \
    "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --basetemp "$work/contracts-pytest" --junitxml "$work/contracts.xml" \
    tests/test_metrics.py || contracts_rc=$?
printf 'R20_CONTRACTS RC=%s\n' "$contracts_rc"
~~~

## Unix-сокет в VM

Для `R20_UNIX=PASS` нужны обе фазы `START=PASS` и `RESTART=PASS`. В каждой фазе стенд проверяет режим `0660`, владельца `daemon`, отсутствие TCP-слушателей в новом пространстве имён и удаление сокета после остановки. Один непривилегированный UID проверяется с дополнительной группой сокета и без неё. В первом случае ожидаются HTTP 200 и JSON с `stats` и `observatory`, во втором — `EACCES` при подключении. Итоговый `CLEANUP=PASS` означает, что временный каталог Xray удалён после обеих фаз.

~~~bash
test -x "${XGW_XRAY_BIN:?Укажите абсолютный путь к Xray в VM}"
[[ "$XGW_XRAY_BIN" = /* ]]
for tool in systemd-detect-virt ss timeout unshare; do
    command -v "$tool" >/dev/null
done
"$XGW_XRAY_BIN" version >"$work/xray-version.txt"
grep -E '^Xray 26\.11\.9 .*676eaf6' "$work/xray-version.txt"
unix_rc=0
sudo -n timeout --signal=INT --kill-after=10s 120s unshare --net -- \
    /usr/bin/python3 -I docs/helpers/r20_metrics_socket_vm.py --xray "$XGW_XRAY_BIN" \
    2>&1 | tee "$work/unix.log" || unix_rc=$?
printf 'R20_UNIX RC=%s\n' "$unix_rc"
~~~

Если предпосылка VM или бинарника недоступна, укажите `R20_UNIX=BLOCKED` и приложите исход всех доступных фаз. Если закреплённый Xray отклоняет конфигурацию или стенд падает, укажите `R20_UNIX=FAIL`, стадию и первую диагностическую строку. При сбое отдельно проверьте, остались ли процесс или каталог этого прогона в VM, и укажите исход очистки.

Опубликуйте `<UTC>_r20-metrics-unix-vm.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Укажите SHA ТЗ, кандидата, родителя и бандла, версию Xray, исходы `PIN`, `R20_CONTRACTS`, `R20_UNIX`, `CLEANUP` и наблюдения для обоих запусков. Тело метрик, журналы и JUnit оставьте в закрытом каталоге VM. Критерий этого ТЗ касается только совместимости синтетического стенда. Интеграция транспорта с генератором и клиентом XGW остаётся следующим этапом R-20.
