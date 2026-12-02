# ThinkCentre · P3-UFW-15 · сохранность правил владельца

Проверить повторное применение и удаление правил XGW с UFW в локалях `C` и `ru_RU.UTF-8`. Исходное правило для LAN и отдельное правило владельца должны сохраниться. Правила, добавленные XGW, и блок TPROXY должны удаляться. Отдельно проверить возврат `before.rules` при отказе reload. [Предыдущая приёмка DNS](https://github.com/1521572-lang/xgw/blob/f3ae3c75a948402372c8df7d7f3ccc7b0341af5c/docs/reports/2026-12-02T135515Z_p2-dns-wan-route.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `08825f68fe61ceee9ed217606812e5488d70ee3c` |
| Родитель | `cfaf24b960a99cc3a0613fd36bfef1c229b2cd8d` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/ufw-ownership-20261202` |
| SHA-256 бандла | `7ee363d99233e047c0b564935a2eac70207bfb9048d4532185d854f7b76fd9f2` |

[Бандл кандидата](artifacts/xgw-p3-ufw-rule-ownership.bundle)

DeepSeek Harness выполняет один ручной прогон на ThinkCentre с Ubuntu 24.04 LTS amd64. Фаза CONTRACTS использует временный корень и подставные системные команды. Фаза UFW_REAL запускает штатный бинарник UFW с чистыми пакетными шаблонами в новых сетевом пространстве и пространстве монтирования. Работающий XGW используется для чтения снимков. Для автозапуска нужна регистрация этой рецептуры на ThinkCentre.

## 1. Закрепить дерево кандидата

Запустить в Bash из имеющегося полного клона XGW. При отказе PIN опубликовать причину, остальные фазы отметить `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgwufw.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P3-UFW-RULE-OWNERSHIP-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p3-ufw-rule-ownership.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 7ee363d99233e047c0b564935a2eac70207bfb9048d4532185d854f7b76fd9f2 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/ufw-ownership-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = 08825f68fe61ceee9ed217606812e5488d70ee3c
test "$PARENT" = cfaf24b960a99cc3a0613fd36bfef1c229b2cd8d
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## 2. Прогнать фазы

Укажи абсолютный путь к Python 3.12 с pytest в `XGW_TEST_PYTHON`. Команды выполняются в той же оболочке. Скрипт проверяет изоляцию до вызова UFW. При запрете `sudo -n` отметить `BLOCKED_ACCESS`. Для привилегированного повторного запуска допускается запрос пароля в окне. При отсутствии UFW, локали или шаблонов отметить `BLOCKED_DEPENDENCY`. При любом отказе отдельной фазы снять доступный итог остальных.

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
contracts=0
(
    cd "$TREE"
    mkdir -p "$D"/{contract-home,contract-tmp}
    env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 HOME="$D/contract-home" \
        TMPDIR="$D/contract-tmp" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 10s 5m "$PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q -rs \
        --junitxml="$D/contracts.xml" tests/test_install.py tests/test_diag.py -k ufw
) >"$D/contracts.log" 2>&1 || contracts=$?
printf 'CONTRACTS_RC=%d\n' "$contracts"

cat >"$D/isolated.sh" <<'BASH'
set -euo pipefail
D=$1 TREE=$2 PY=$3
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
test "$(readlink /proc/self/ns/net)" != "$4"
test "$(readlink /proc/self/ns/mnt)" != "$5"
mount --make-rprivate /
template=/usr/share/ufw
install -d "$D/ufw" "$D/ufw/applications.d" "$D/tmp" "$D/locale"
install -m 0640 "$template"/iptables/*.rules "$D/ufw/"
install -m 0640 "$template/ufw.conf" "$D/ufw/"
cat >"$D/ufw-default" <<'DEFAULTS'
IPV6=yes
DEFAULT_INPUT_POLICY=DROP
DEFAULT_OUTPUT_POLICY=ACCEPT
DEFAULT_FORWARD_POLICY=DROP
DEFAULT_APPLICATION_POLICY=SKIP
MANAGE_BUILTINS=no
IPT_SYSCTL=/dev/null
IPT_MODULES=""
DEFAULTS
mount --bind "$D/ufw" /etc/ufw
mount --bind "$D/ufw-default" /etc/default/ufw
mount -t tmpfs -o mode=0755,nosuid,nodev tmpfs /run
ip link set lo up
ip link add lan0 type dummy
ip link add wan0 type dummy
ip link set lan0 up
ip link set wan0 up
if ! LC_ALL=ru_RU.UTF-8 locale charmap 2>/dev/null | grep -Fxq UTF-8 ||
   ! locale -a | grep -Eiq '^ru_RU\.utf-?8$'; then
    if ! localedef --no-archive -i ru_RU -f UTF-8 "$D/locale/ru_RU.UTF-8"; then
        echo UFW_REAL=BLOCKED_DEPENDENCY
        exit 1
    fi
    export LOCPATH="$D/locale"
fi
export LC_ALL=C LANGUAGE=C HOME="$D" TMPDIR="$D/tmp"
ufw --version
ufw --force enable
cd "$TREE"
export PYTHONPATH=src
"$PY" -B -P - <<'PYTHON'
import os
from pathlib import Path

from xgw.net import cmd, ufw

before = Path('/etc/ufw/before.rules')
original = before.read_bytes()
wanted = ufw.wanted('lan0', 'wan0')
cmd.run(['ufw', *wanted[0]])
cmd.run(['ufw', 'allow', '22222/tcp'])
baseline = ufw.status()
assert 'on lan0' in baseline and '22222/tcp' in baseline, baseline
assert 'ALLOW FWD' not in baseline, baseline

for locale, language in [('C', 'C'), ('ru_RU.UTF-8', 'ru')]:
    os.environ.update(LC_ALL=locale, LANGUAGE=language)
    raw_status = cmd.run(['ufw', 'status'])
    if language == 'ru' and raw_status.startswith('Status: active'):
        print('UFW_REAL=BLOCKED_DEPENDENCY', flush=True)
        raise SystemExit('Русский каталог UFW не применился')
    assert ufw.active() and ufw.status() == baseline
    owned = ufw.add(wanted)
    assert owned == wanted[1:], owned
    assert ufw.add(wanted) == []
    assert ufw.status().count('ALLOW FWD') == 4
    backup = Path(os.environ['TMPDIR']) / language
    ufw.add_tproxy_rule(before, 'lan0', 1, backup)
    ufw.add_tproxy_rule(before, 'lan0', 1, backup)
    assert before.read_text().count(ufw.MARKER) == 1
    assert ufw.remove(owned) == []
    assert ufw.remove_tproxy_rule(before)
    assert ufw.status() == baseline and before.read_bytes() == original
    print(f'UFW_REAL_LOCALE={locale} PASS', flush=True)

reloads = []
def fail_first_reload(argv, **kwargs):
    if argv == ['ufw', 'reload']:
        reloads.append(argv)
        if len(reloads) == 1:
            raise cmd.CommandError('injected reload failure')
    return cmd.run(argv, **kwargs)

try:
    ufw.add_tproxy_rule(before, 'lan0', 1, backup, fail_first_reload)
except cmd.CommandError as error:
    assert 'injected reload failure' in str(error), error
else:
    raise AssertionError('the reload error was lost')
assert len(reloads) == 2 and before.read_bytes() == original
assert ufw.status() == baseline
print('UFW_REAL_ROLLBACK=PASS', flush=True)
PYTHON
BASH

run_ufw() {
    local rc=0
    if ! command -v ufw >/dev/null || ! command -v iptables >/dev/null ||
       ! command -v ip6tables >/dev/null || ! command -v ip >/dev/null ||
       ! command -v unshare >/dev/null || ! command -v sudo >/dev/null ||
       ! test -r /usr/share/ufw/iptables/user6.rules ||
       ! test -d /etc/ufw || ! test -f /etc/default/ufw; then
        echo UFW_REAL=BLOCKED_DEPENDENCY
        return
    fi
    LC_ALL=C sudo -n -- /usr/bin/timeout -k 10s 4m /usr/bin/unshare \
        --mount --net --propagation private /usr/bin/bash "$D/isolated.sh" "$D" "$TREE" "$PY" \
        "$(readlink /proc/self/ns/net)" "$(readlink /proc/self/ns/mnt)" \
        >"$D/ufw-real.log" 2>&1 || rc=$?
    if grep -Eq '^sudo: .*password is required|^sudo: .*not allowed|^sudo: .*not in the sudoers|^unshare: .*Operation not permitted' \
            "$D/ufw-real.log"; then
        echo UFW_REAL=BLOCKED_ACCESS
    elif grep -Fxq 'UFW_REAL=BLOCKED_DEPENDENCY' "$D/ufw-real.log"; then
        echo UFW_REAL=BLOCKED_DEPENDENCY
    elif (( rc == 0 )) && grep -Fxq 'UFW_REAL_LOCALE=C PASS' "$D/ufw-real.log" &&
         grep -Fxq 'UFW_REAL_LOCALE=ru_RU.UTF-8 PASS' "$D/ufw-real.log" &&
         grep -Fxq 'UFW_REAL_ROLLBACK=PASS' "$D/ufw-real.log"; then
        echo UFW_REAL=PASS
    else
        printf 'UFW_REAL=FAIL\nUFW_REAL_RC=%d\n' "$rc"
    fi
}
run_ufw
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
| CONTRACTS | Все 11 целевых проверок прошли без пропусков. Подтверждены отдельный учёт правил, повторная установка, удаление, диагностика и восстановление прежнего файла при отказе reload. |
| UFW_REAL | Два маркера локалей и маркер отката получены с кодом 0. Существующее идентичное правило и контрольное правило сохранены. Повтор добавления вернул пустой список. Управляемые правила IPv4 и IPv6 появились и удалились, `before.rules` восстановлен побайтно. |
| HOST_FIELDS | `MATCH` по снимкам до и после. При `DIFFER` указать службы, названия полей и установленную причину. При недоступных полях указать `UNAVAILABLE`. |

## 3. Опубликовать результат

При любом исходе опубликовать один обезличенный Markdown `docs/reports/<UTC>_p3-ufw-rule-ownership.md` в `docs/thinkcentre-updates`. Указать ID задания `P3-UFW-RULE-OWNERSHIP-THINKCENTRE-2026-12-02`, SHA задания, кандидата, родителя и SHA-256 бандла, ОС, версию UFW, окно UTC, исходы всех фаз и первое расхождение. Привести числа успешных и пропущенных проверок. Рабочие журналы, JUnit и значения полей юнитов оставить в приватном каталоге. Вернуть ссылку и SHA отчёта.
