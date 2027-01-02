#!/usr/bin/env bash
# Запуск пользовательских команд XGW с кэшем и временными файлами на Data.
# ~/.config/xgw/project-volume содержит UUID и абсолютный путь на отдельных строках.
set -eu

fail() {
    printf 'XGW: %s\n' "$1" >&2
    exit 78
}

[[ $EUID != 0 ]] || fail 'Используйте обычную учётную запись проекта.'
settings="${XDG_CONFIG_HOME:-$HOME/.config}/xgw/project-volume"
[[ -r $settings ]] || fail 'Задайте диск Data в файле xgw/project-volume.'
mapfile -t volume <"$settings"
[[ ${#volume[@]} == 2 && ${volume[0]} =~ ^[[:xdigit:]-]+$ && ${volume[1]} == /* ]] ||
    fail 'В project-volume нужны UUID и абсолютный путь.'
root=${volume[1]}
[[ -d $root && -O $root && ! -L $root && -w $root && -x $root && $(realpath -e -- "$root") == "$root" ]] ||
    fail 'Закрытый каталог проекта на Data недоступен.'
[[ $(findmnt -rn -o UUID -T "$root") == "${volume[0]}" ]] ||
    fail 'Сверьте UUID подключённого диска Data.'
device=$(stat -c '%d' "$root")
[[ $device != "$(stat -c '%d' /)" && $(stat -c '%a' "$root") == 700 ]] ||
    fail 'Требуется отдельный диск и доступ к каталогу только для владельца (0700).'

for part in cache tmp work input-cache logs cache/xgw tmp/xgw cache/xgw/project; do
    dir="$root/$part"
    [[ ! -L $dir ]] || fail "Каталог $part указывает в другое место."
    mkdir -p -m 700 -- "$dir" || fail "Не удалось создать $part на Data."
    [[ -O $dir && -w $dir && -x $dir && $(stat -c '%d' "$dir") == "$device" ]] ||
        fail "Каталог $part недоступен на Data."
done

export XGW_DATA_ROOT="$root" XGW_WORK_ROOT="$root/work" XGW_INPUT_CACHE="$root/input-cache"
export XGW_CACHE_DIR="$root/cache" XGW_TMP_ROOT="$root/tmp" XGW_LOGS_DIR="$root/logs"
export XGW_VM_ARCHIVE="$root/vm-archive" XGW_BASE_IMG="$root/vm-base/unit-qt-base.qcow2"
export TMPDIR="$root/tmp/xgw" TMP="$root/tmp/xgw" TEMP="$root/tmp/xgw"
export XDG_CACHE_HOME="$root/cache"
project="$XDG_CACHE_HOME/xgw/project"
export PYTHONPYCACHEPREFIX="$project/pycache" PIP_CACHE_DIR="$XDG_CACHE_HOME/pip"
export UV_CACHE_DIR="$XDG_CACHE_HOME/uv" npm_config_cache="$XDG_CACHE_HOME/npm"
export GOCACHE="$XDG_CACHE_HOME/go-build" GOMODCACHE="$XDG_CACHE_HOME/go-mod"
export RUFF_CACHE_DIR="$project/ruff" MYPY_CACHE_DIR="$project/mypy"
export PYTEST_ADDOPTS="${PYTEST_ADDOPTS:+$PYTEST_ADDOPTS }-o cache_dir=\"$project/pytest\""

if [[ $# == 0 || $1 == --paths ]]; then
    printf 'XGW_DATA_ROOT=%s\nXGW_WORK_ROOT=%s\nXDG_CACHE_HOME=%s\nTMPDIR=%s\n' \
        "$XGW_DATA_ROOT" "$XGW_WORK_ROOT" "$XDG_CACHE_HOME" "$TMPDIR"
    exit 0
fi
if [[ $1 == --new-work ]]; then
    [[ $# == 2 && $2 =~ ^[[:alnum:]][[:alnum:]_.-]*$ ]] ||
        fail 'Нужно одно имя задания без разделителей пути.'
    mkdir -m 700 -- "$XGW_WORK_ROOT/$2" || fail 'Используйте свободное имя задания.'
    printf '%s\n' "$XGW_WORK_ROOT/$2"
    exit 0
fi
exec "$@"
