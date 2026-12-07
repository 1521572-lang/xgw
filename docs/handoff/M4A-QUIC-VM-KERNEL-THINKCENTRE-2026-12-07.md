# ThinkCentre · M4a · буферы QUIC на ядре выделенной VM

Контракты и установка M4a приняты на `43a3c422` по 364 тестам. Этот прогон проверяет реальные записи лимитов через тестовый юнит на основе штатного `xgw-net.service`, перезапуск, повторную загрузку после перезагрузки и откат `xgw net down`. Системные записи относятся к отдельной одноразовой VM Ubuntu 24.04 amd64 с KVM, systemd и чистым снимком без XGW. [Исходное ТЗ](https://github.com/1521572-lang/xgw/blob/80c7ca15c8393af8742b770f32701ed8dc93a48d/docs/handoff/M4-QUIC-BUFFERS-THINKCENTRE-2026-12-06.md) · [Отчёт повторной регрессии](https://github.com/1521572-lang/xgw/blob/d87f48cf5acecad61fa00619fe736b65302d57a9/docs/reports/2026-12-06T0950Z_wave-m4a-regression-budget.md)

| Поле | Закреплённое значение |
|---|---|
| ID | `p1-wave-m4a-quic-vm-kernel-2026-12-07-0041a0c1` |
| Кандидат | `0041a0c1e6d56b4a19575803e37d77af15d61291` |
| Родитель и предок бандла | `279a275dc0929816d7e6a3baa6a82f50d4920c91` |
| Ветка бандла | `refs/heads/test/m4a-quic-vm-kernel-20261207` |
| SHA-256 бандла | `a8d9ebf0586c2745bf9e3cc669217a27f674c6a0953f5f52a9b5858c772aa6c9` |

## Закрепление, контракты и первый запуск

В VM укажите `TASK_SHA` как полный SHA из ссылки на карточку, `TEST_PY` как абсолютный путь к Python с pytest. Сохраните путь из строки `SOURCE`, который понадобится после перезагрузки гостя. Помощник устанавливает исходные лимиты 4 и 16 МиБ, запускает временный юнит и проверяет 8 и 16 МиБ при первом и повторном запуске. В журнале должна сохраниться только исходная величина 4 МиБ.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
test "$ID" = ubuntu
test "$VERSION_ID" = 24.04
test "$(uname -m)" = x86_64
systemd-detect-virt --vm --quiet
test -d /run/systemd/system
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
[[ "$TEST_PY" = /* ]]
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
parent=279a275dc0929816d7e6a3baa6a82f50d4920c91
candidate=0041a0c1e6d56b4a19575803e37d77af15d61291
card=docs/handoff/M4A-QUIC-VM-KERNEL-THINKCENTRE-2026-12-07.md
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d "$HOME/xgw-m4a-quic.XXXXXXXX")
git -C "$repo" fetch --no-tags origin "$task"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-m4a-quic-vm-kernel.bundle" >"$work/code.bundle"
printf '%s  %s\n' a8d9ebf0586c2745bf9e3cc669217a27f674c6a0953f5f52a9b5858c772aa6c9 \
    "$work/code.bundle" | sha256sum --strict -c -
git init --quiet --bare "$work/git"
origin=$(git -C "$repo" remote get-url origin)
git -C "$work/git" fetch --no-tags "$origin" "$parent"
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$parent"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/m4a-quic-vm-kernel-20261207
test "$(git -C "$work/git" rev-parse FETCH_HEAD)" = "$candidate"
test "$(git -C "$work/git" rev-parse "$candidate^")" = "$parent"
mkdir "$work/source"
git -C "$work/git" archive "$candidate" | tar -xf - -C "$work/source"
cd "$work/source"
contracts_rc=0
env -u XGW_XRAY_BIN -u XGW_SINGBOX_BIN PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="$PWD/src" \
    "$TEST_PY" -B -m pytest -o addopts= -p no:cacheprovider -q --tb=short \
    --basetemp "$work/contracts-pytest" --junitxml "$work/contracts.xml" \
    tests/test_net.py tests/test_install.py -k 'quic_buffer' || contracts_rc=$?
printf 'QUIC_CONTRACTS RC=%s\n' "$contracts_rc"
printf 'SOURCE=%s\n' "$PWD"
sudo -n /usr/bin/python3 docs/helpers/m4a_quic_vm.py prepare
~~~

## Перезагрузка, откат и очистка

После `READY_FOR_REBOOT=1` перезагрузите гостевую VM. Подключитесь снова, перейдите в каталог из строки `SOURCE` и проверьте, что при новом идентификаторе загрузки юнит снова применил 8 и 16 МиБ. Помощник затем вызывает `xgw net down` и проверяет возврат к 4 и 16 МиБ и удаление журнала.

~~~bash
sudo -n /usr/bin/python3 docs/helpers/m4a_quic_vm.py after-reboot
~~~

Завершите очистку отдельной командой, в том числе при отказе после создания файлов текущего прогона. Помощник снимает временный юнит и файл sysctl.d и восстанавливает записанные исходные значения ядра. При конфликте с файлами предыдущего прогона сначала разберите этот конфликт.

~~~bash
sudo -n /usr/bin/python3 docs/helpers/m4a_quic_vm.py cleanup
~~~

`BENCH_CAKE` остаётся отдельной фазой исходного ТЗ с измеряемым ограничением WAN. При недоступном WAN-стенде укажите `BLOCKED`.

Опубликуйте `<UTC>_wave-m4a-quic-vm-kernel.md` в `docs/reports/` ветки `docs/thinkcentre-updates`. Запишите SHA ТЗ, кандидата, родителя и бандла, исходы `PIN`, `QUIC_CONTRACTS`, `VM_KERNEL`, `CLEANUP`, статус `BENCH_CAKE`, наблюдения `BASELINE`, `START`, `RESTART`, `BOOT`, `NET_DOWN`, `RESTORED` и первую ошибку. Журналы и JUnit оставьте в закрытом каталоге VM.
