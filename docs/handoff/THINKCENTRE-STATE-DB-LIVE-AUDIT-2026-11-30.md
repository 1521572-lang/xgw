# ThinkCentre · схема рабочей базы XGW после установки

Рабочая ревизия `cb3a23785c8312582641643d6c24d79b4a5e7629` установлена. Приняты 627 файлов, 10 управляемых юнитов и `quick_check` рабочей базы. Подтверди оставшийся критерий P0: рабочая база имеет текущую версию схемы, а согласованный снимок выглядит корректно при открытии штатным `Store`. Миграция копии схемы 0 → 1 уже проверена на 31 128 строках. [Полная сверка установки](https://github.com/1521572-lang/xgw/blob/fc19bb70b2f447c4075bbf4788274f77032d63f4/docs/reports/2026-11-30T101953Z_daemon-post-install-audit.md) · [Отчёт о миграции копии](https://github.com/1521572-lang/xgw/blob/2f3c3ccd1e95141aca16b08aea97d130350f7f34/docs/reports/2026-11-29T010054Z_audit-state-db-baseline.md)

DeepSeek сам запускает проверки на Ubuntu 24.04 LTS amd64, запрашивает доступ к терминалу при необходимости и публикует результат при любом исходе. Штатные службы и файлы доступны для чтения. SQLite создаёт согласованный снимок через Backup API с учётом журнала транзакций. Проверка схемы, контракты и временные файлы находятся в приватном каталоге. Текущая рецептура очереди поддерживает другое множество фаз и не имеет доступа к рабочей базе. Выполни это ТЗ в сеансе исполнителя. Для автоматизации этого шага нужна отдельная зарегистрированная фаза чтения снимка.

## A · Связать исходники с установленным Store

Выполни блоки последовательно в одной оболочке Bash из клона XGW. Если предварительная подготовка завершилась ошибкой, зафиксируй причину и опубликуй результат доступных чтений.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-state-audit.XXXXXXXX)
ART=5a9a4539ffc0bcef57b59c9ad0dbc72300449246
HELPER=7566cac5257cb05e58a0bfddd1ce2f863d0793f9
BUNDLE_HEAD=6d64537c76cde464486fbfbe9e962141d3d125d5
APP=cb3a23785c8312582641643d6c24d79b4a5e7629
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
git -C "$REPO" fetch --no-tags origin "$ART" "$HELPER"
git -C "$REPO" show "$HELPER:docs/helpers/state_db_live_audit.py" >"$D/db-audit.py"
printf '%s  %s\n' '4d7f56864473d385f6c6b076cb0770c1fdf89548e67d138d1216ac40d47d41a6' "$D/db-audit.py" | sha256sum -c -
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-daemon-post-install-audit.bundle" >"$D/code.bundle"
printf '%s  %s\n' '301f3f20506c386be422ee208defa4ab3f218a8ee56589c3223ba10da79810a3' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$BUNDLE_HEAD" ]]
git -C "$REPO" merge-base --is-ancestor "$APP" "$BUNDLE_HEAD"
mkdir "$D/tree" "$D/tmp"
git -C "$REPO" archive "$APP" src tests pyproject.toml | tar -xf - -C "$D/tree"
printf 'PREP=PASS\nPRIVATE_ARTIFACTS=%s\n' "$D"

fields() {
    local unit result
    for unit in xgw.service xgw-xray.service xgw-singbox.service xgw-singbox-blue.service xgw-singbox-green.service; do
        result=$(timeout 5s systemctl show "$unit" -p LoadState -p ActiveState -p MainPID) ||
            [[ $result == *LoadState=not-found* ]] || return 1
        [[ $result == *LoadState=* && $result == *ActiveState=* && $result == *MainPID=* ]] || return 1
        printf '%s\n%s\n' "$unit" "$result"
    done
}

before=0
fields >"$D/units-before" || before=$?
set +e
cmp -s "$D/tree/src/xgw/store.py" /opt/xgw/lib/xgw/store.py
printf 'INSTALLED_STORE_RC=%s\n' "$?"
~~~

Для `INSTALLED_STORE=PASS` нужен код 0. При расхождении или ограничении доступа укажи отдельный исход. Контракты запускай в любом случае.

## B · Снимок, версия схемы и чтение Store

Перед запуском проверь, что в приватном каталоге доступно не менее 128 МиБ. Если для указанной команды `sudo -n` требует пароль, исполнитель запрашивает доступ и повторяет эту фазу. Если доступ не получен, зафиксируй `SNAPSHOT=BLOCKED` и перейди к C.

~~~bash
(
    copy=$(mktemp "$D/snapshot.XXXXXXXX") || exit 2
    trap 'rm -f -- "$copy" "$copy-journal" "$copy-wal" "$copy-shm"' EXIT
    snap=0
    sudo -n timeout -k 2s 40s /usr/bin/python3 -I -B "$D/db-audit.py" snapshot \
        >"$copy" 2>"$D/snapshot.err" || snap=$?
    printf 'SNAPSHOT_RC=%s\n' "$snap"
    if [[ $snap != 0 || ! -s "$copy" ]]; then
        printf 'SCHEMA=NOT_RUN\n'
        exit 1
    fi

    export PYTHONPATH="$D/tree/src"
    timeout -k 2s 60s /usr/bin/python3 -B -P "$D/db-audit.py" inspect "$copy" \
        >"$D/schema.log" 2>"$D/schema.err"
    rc=$?
    printf 'SCHEMA_RC=%s\n' "$rc"
    if [[ $rc == 0 ]]; then cat "$D/schema.log"; fi
)
~~~

Ожидаются `SNAPSHOT=PASS` и `SCHEMA=PASS VERSION=1 TABLES=6 QUICK_CHECK=OK SCAN_PURPOSE=OK`. Ограничение размера, времени снимка или прав укажи как `BLOCKED`. Ошибку целостности или версии укажи как `FAIL`. Снимок удаляется при выходе из фазы. Содержимое базы приватно. Проверка удостоверяет текущую схему. Если версия 0, сообщи расхождение и оставь рабочую базу в исходном состоянии.

## C · Контракты миграции и состав служб

~~~bash
(
    cd "$D/tree" || exit 2
    env PYTHONPATH=src:tests XGW_ROOT="$D/test-root" TMPDIR="$D/tmp" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 3s 180s "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
        -q --tb=short tests/test_store.py
) >"$D/contracts.log" 2>&1
printf 'CONTRACTS_RC=%s\n' "$?"
after=0
fields >"$D/units-after" || after=$?
if [[ $before != 0 || $after != 0 ]]; then
    printf 'HOST_FIELDS=BLOCKED\n'
elif cmp -s "$D/units-before" "$D/units-after"; then
    printf 'HOST_FIELDS=MATCH\n'
else
    printf 'HOST_FIELDS=DIFF\n'
fi
~~~

В контрактах важны отказ на будущей версии, сериализация двух писателей, откат ошибки миграции с успешным повтором и сохранение прежних значений `purpose`. Укажи число тестов и время. Если выбранный Python без pytest, укажи `BLOCKED_ENV`, если готовая тестовая среда недоступна. При изменении полей служб зафиксируй только имя и поле, без публикации PID.

## Публикация

При любом исходе опубликуй один Markdown `docs/reports/<UTC>_state-db-live-audit.md` в ветке `docs/thinkcentre-updates`. Укажи SHA этой карточки, приложения и помощника, ОС и версию SQLite, итоги `PREP`, `INSTALLED_STORE`, `SNAPSHOT`, `SCHEMA`, `CONTRACTS`, `HOST_FIELDS`. Для общего `PASS` нужны успешные фазы и `HOST_FIELDS=MATCH`. Для пропуска или блокировки укажи точную обезличенную причину, сохрани результаты остальных фаз и проверь доступность отчёта по SHA публикации.
