# ThinkCentre · A1 · полнота Python-поставки и запуск из архива

Один непривилегированный прогон на Ubuntu 24.04 LTS. Сборка сверяет манифест со всеми Python-файлами под src/xgw. Сборщик открывает временный архив, импортирует демон и выводит справку CLI из распаковки перед заменой архива и SHA-256. Кандидат основан на принятом R-32, поэтому эту проверку можно выполнить независимо от повторной приёмки R-04. [Изменение кода](https://github.com/1521572-lang/xgw/commit/e6b83a5e56f5aabdc108a6390db3a8c16b08982f)

| Поле | Закреплённое значение |
|---|---|
| ID | p0-a1-release-runtime-2026-12-05-e6b83a5e |
| Кандидат | e6b83a5e56f5aabdc108a6390db3a8c16b08982f |
| Принятый родитель R-32 | 718ac29df1d8f1e6fa343e48c4f54daed55e33c9 |
| Известный предок бандла | ef0ef9da5ce458479697fcce419c212f8d4854b0 |
| Ветка внутри бандла | refs/heads/test/a1-release-runtime-20261205 |
| SHA-256 бандла | be11f08c2a926107de0f4f7ce14c0ac303ebd46e0d18f492432a6f3b8a0dfcc3 |

[Бандл](./artifacts/xgw-a1-release-runtime.bundle)

## A. Закрепление

Задайте TASK_SHA из ссылки на это ТЗ и TEST_PY как абсолютный путь к Python с pytest. Запускайте команды от обычного пользователя.

~~~bash
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test -x "${TEST_PY:?Укажите абсолютный путь к Python с pytest}"
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d /tmp/xgw-a1.XXXXXXXX)
task=${TASK_SHA:?Укажите SHA коммита публикации ТЗ}
git -C "$repo" show "$task:docs/handoff/artifacts/xgw-a1-release-runtime.bundle" >"$work/code.bundle"
printf '%s  %s\n' be11f08c2a926107de0f4f7ce14c0ac303ebd46e0d18f492432a6f3b8a0dfcc3 \
    "$work/code.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$repo" "$work/git"
git -C "$work/git" bundle verify "$work/code.bundle"
git -C "$work/git" fetch --no-tags "$work/code.bundle" refs/heads/test/a1-release-runtime-20261205
sha=$(git -C "$work/git" rev-parse FETCH_HEAD)
test "$sha" = e6b83a5e56f5aabdc108a6390db3a8c16b08982f
test "$(git -C "$work/git" rev-parse "$sha^")" = 718ac29df1d8f1e6fa343e48c4f54daed55e33c9
mkdir "$work/source"
git -C "$work/git" archive "$sha" | tar -xf - -C "$work/source"
~~~

## B. Контракты сборки

~~~bash
cd "$work/source"
"$TEST_PY" -m pytest --junitxml="$work/contracts.xml" tests/test_build_release.py
~~~

Проверьте в JUnit результаты сценариев удаления произвольного пакета из манифеста, добавления нового Python-файла и потери модуля daemon при записи архива. В последнем случае прежние архив и контрольная сумма остаются побайтно прежними даже с доступной копией исходников через PYTHONPATH.

## C. Штатный Linux-архив

При наличии системных зависимостей сборки выполните обе сборки. Если компилятор или обязательные библиотеки отсутствуют, укажите NATIVE=BLOCKED_TOOLCHAIN и сохраните фазы A и B. [Зависимости сборки](https://github.com/1521572-lang/xgw/blob/e6b83a5e56f5aabdc108a6390db3a8c16b08982f/packaging/README.md)

~~~bash
cd "$work/source"
pkg-config --exists lua5.4 libnetfilter_queue libnfnetlink libmnl zlib
(umask 077; /usr/bin/python3 -I -B packaging/build_release.py --output "$work/dist-077")
(umask 022; /usr/bin/python3 -I -B packaging/build_release.py --output "$work/dist-022")
shopt -s nullglob
archives=("$work/dist-077/"*.tar.gz)
test "${#archives[@]}" -eq 1
archive=${archives[0]}
name=${archive##*/}
(cd "$work/dist-077"; sha256sum -c -- "$name.sha256")
(cd "$work/dist-022"; sha256sum -c -- "$name.sha256")
cmp "$archive" "$work/dist-022/$name"
cmp "$archive.sha256" "$work/dist-022/$name.sha256"
mkdir "$work/unpacked"
tar -xzf "$archive" -C "$work/unpacked"
cd "$work/unpacked"
LC_ALL=C PYTHONPATH="$work/source/src" /usr/bin/python3 -I -S -B - \
    "$work/unpacked/xgw" >"$work/archive-runtime.txt" <<'PY'
from pathlib import Path
import sys

unpacked = Path(sys.argv[1])
manifest = set((unpacked / "packaging/release-files.txt").read_text().splitlines())
expected = {path for path in manifest if path.startswith("src/xgw/") and path.endswith(".py")}
actual = {path.relative_to(unpacked).as_posix()
          for path in (unpacked / "src/xgw").rglob("*.py") if path.is_file()}
assert actual == expected and "src/xgw/daemon.py" in actual
print(f"PYTHON_PAYLOAD=PASS modules={len(actual)}")
sys.path.insert(0, str(unpacked / "src"))
import xgw.daemon
from xgw.cli import main
assert Path(xgw.daemon.__file__).is_relative_to(unpacked / "src")
print("DAEMON_IMPORT=PASS")
raise SystemExit(main(["--help"]))
PY
grep -q '^PYTHON_PAYLOAD=PASS ' "$work/archive-runtime.txt"
grep -q '^DAEMON_IMPORT=PASS$' "$work/archive-runtime.txt"
grep -qi '^usage:.*xgw' "$work/archive-runtime.txt"
~~~

## D. Отчёт

Опубликуйте один обезличенный файл вида <UTC>_a1-release-runtime.md в docs/reports/ на docs/thinkcentre-updates. Укажите SHA ТЗ, SHA кандидата, версию ОС и Python, результаты PIN, CONTRACTS, NATIVE, PYTHON_PAYLOAD, DAEMON_IMPORT и CLI_HELP. Для NATIVE запишите итог сверки двух архивов и их контрольных сумм. Для CONTRACTS укажите счётчики и первую ошибку либо причину пропуска. Полные логи, архивы и JUnit сохраните локально.
