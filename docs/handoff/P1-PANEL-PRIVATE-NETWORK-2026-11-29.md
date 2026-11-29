# ThinkCentre · P1 · сетевая изоляция читателя панели

Проверить `dfb357268e9771a4072ae3bbe7907ae93045ab30` на ThinkCentre с Ubuntu 24.04 LTS amd64. В поставляемом unit читателя включён PrivateNetwork. Первый разрешённый запрос проходит через файловый Unix-сокет systemd, ответ собирается через второй файловый Unix-сокет. Прежний файл panel-read-hardening.conf относится к стенду с loopback HTTP. Действующую панель и службы не обновлять. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/c1a5b633fd68273520593440c21761a68a1db828/docs/handoff/artifacts/xgw-p1-panel-private-network.bundle) · [Предыдущая приёмка сокетной активации](https://github.com/1521572-lang/xgw/blob/11ec6abd1ee17cf0cd952f71dcd224b3ae10223f/docs/reports/2026-11-21T170120Z_panel-read-service-r2.md) · [systemd 255](https://www.freedesktop.org/software/systemd/man/255/systemd.exec.html#PrivateNetwork=)

Flash сама проводит один проход и публикует один обезличенный отчёт при любом исходе. Если терминал недоступен, запросить доступ. Сценарий использует sudo -n для конкретных команд. Если такая команда требует пароль, запросить его в окне для этой операции. Использовать только подготовленные сценарии. Пробу проводить с временным читателем под существующей системной учётной записью daemon. Изменения исходников, установки и настроек для этого ТЗ не нужны.

## Подготовка и запуск

Выполнить в Bash обычной учётной записью из полного клона. Указать XGW_TEST_PYTHON абсолютным путём к окружению с pytest, если его нет в системном Python. Для нового окружения можно взять закреплённый requirements-ci.txt из кандидата после импорта. Требуются systemd, curl и действующий VPN для контрольного HTTPS. Контрактные тесты запускаются до проверки доступности привилегий для стенда.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
cd "$REPO"
D=$(mktemp -d /var/tmp/xgw-panel-netns.XXXXXXXX)
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=dfb357268e9771a4072ae3bbe7907ae93045ab30
ART=c1a5b633fd68273520593440c21761a68a1db828
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
git fetch --no-tags origin "$ART"
git show "$ART:docs/handoff/artifacts/xgw-p1-panel-private-network.bundle" >"$D/code.bundle"
printf '%s  %s\n' 'f03dff4a08ccf1da771dea6ace124068c35d9bd4a204b156f141b84ad2aa7304' "$D/code.bundle" | sha256sum -c -
git cat-file -e "$BASE^{commit}" || git fetch --no-tags origin "$BASE"
git bundle verify "$D/code.bundle"
git fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git rev-parse FETCH_HEAD) == "$CODE" ]]
git show "$CODE:docs/helpers/run_panel_read_http_lab.sh" >"$D/run.sh"
bash -n "$D/run.sh"
LC_ALL=C bash "$D/run.sh" "$CODE" >"$D/run.log" 2>&1 || run_rc=$?
printf 'RUN_RC=%s\n' "${run_rc:-0}"
~~~

В приватном журнале сверить признаки из таблицы. Если контрактный набор упал, живая фаза всё равно выполняется при доступном исходном состоянии. Если исходное состояние шлюза отличается от off/off fresh/matched или VPN недоступен, политику не переключать. Зафиксировать живую фазу как NOT_RUN с точным условием. Контракты и публикация в таком случае выполняются по той же схеме.

| Фаза | Что должно быть в отчёте |
|---|---|
| PREP | SHA кандидата и бандла, версии Ubuntu, systemd и Python, результат синтаксической проверки. |
| CONTRACTS | Число прошедших, упавших и пропущенных тестов. Набор покрывает HTTP/IPC, панель, вход, установку, откат и два сценария смены поколения. Отдельно подтвердить тест установленного шаблона PrivateNetwork, AF_UNIX и root 0600. |
| SYSTEMD | SERVICE_FILES_VERIFIED, затем service_dormant и stale_ipc_recovered. Анонимный запрос 401 оставляет временный читатель выключенным. Авторизованный запрос активирует его и возвращает 200 с пятью полями. Записать cold_activation_ms и ISOLATED_HTTP_STATUS_MATCH. |
| ISOLATION | Для первой и повторной активации по одной отметке reader_private_network и reader_run_readonly. У обоих процессов свой netns с одним lo, /run доступен для чтения, привилегии проверены. Указать число отметок, без идентификаторов процессов и пространств имён. |
| RECOVERY | Перечитывание сохраняет IPC, имитация отказа и возврата дают 503 и 200. После остановки временного читателя новый авторизованный запрос возвращает 200 и новый PID reader. |
| CLEANUP | candidate_cleanup и TOOLS_REMOVED, контрольные PID, настройки и ограниченный статус совпали, контрольный VPN HTTPS 200 до и после. Для незапущенных фаз указать NOT_RUN. |

При любом сбое записать последний удачный этап, первую конкретную ошибку, код выхода и состояние временных юнитов после очистки. Логи, токены, пути, адреса, PID и хэши настроек оставить на машине. Публиковать только Markdown с результатами.

## Публикация

Flash публикует один обезличенный отчёт при любом исходе. Включить SHA карточки и кандидата, UTC, версии Ubuntu, systemd, Python и pytest, исходы фаз и агрегаты. Задать абсолютный путь к подготовленному Markdown в `REPORT_SRC`. Выполнить из полного клона XGW. При недостатке прав записи запросить доступ и повторить с тем же отчётом.

~~~bash
(
    set -euo pipefail
    umask 077
    [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
    ref=refs/heads/docs/thinkcentre-updates
    repo=$(git rev-parse --show-toplevel)
    pub=$(mktemp -d)
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p1-panel-private-network.md
    export GIT_INDEX_FILE="$pub/index"
    local_ref=refs/xgw-report/$(basename "$pub")
    cleanup() {
        git -C "$repo" update-ref -d "$local_ref"
        rm -f -- "$GIT_INDEX_FILE"
        rmdir -- "$pub"
    }
    trap cleanup EXIT
    blob=$(git -C "$repo" hash-object -w -- "$REPORT_SRC")
    for i in 1 2 3; do
        git -C "$repo" fetch --quiet --no-tags --no-write-fetch-head origin "$ref:$local_ref"
        tip=$(git -C "$repo" rev-parse "$local_ref")
        if prev=$(git -C "$repo" rev-parse --verify "$tip:$file" 2>/dev/null); then
            [[ $prev == "$blob" ]] || exit 1
            printf 'PUBLISHED %s %s\n' "$tip" "$file"
            exit 0
        fi
        git -C "$repo" read-tree "$tip"
        git -C "$repo" update-index --add --cacheinfo "100644,$blob,$file"
        tree=$(git -C "$repo" write-tree)
        commit=$(git -C "$repo" -c user.name='XGW acceptance' \
            -c user.email='1521572-lang@users.noreply.github.com' \
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P1 panel reader network isolation')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
