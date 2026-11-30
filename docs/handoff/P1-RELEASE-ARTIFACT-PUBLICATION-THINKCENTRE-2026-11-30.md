# ThinkCentre · P1 · сохранность файлов сборки дистрибутива

Кандидат `f123ae62f44479412dde69d073faba35cddc3fed` готовит tar.gz и SHA-256 во временном каталоге назначения, затем меняет итоговые файлы под блокировкой. При сбое упаковки прежняя пара должна сохраниться. При сбое замены файла SHA-256 контрольная сумма прежнего архива должна быть удалена, чтобы проверка завершилась отказом. Повтор сборки восстанавливает проверяемую пару. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/5a9853bdfae4aeb87a56980bc4f217268abca7ef/docs/handoff/artifacts/xgw-release-artifact-publication.bundle) · [Прежнее ТЗ воспроизводимости](https://github.com/1521572-lang/xgw/blob/bcfabb7da0351b174ba0bbc6f9ea5c88577ac690/docs/handoff/P1-RELEASE-REPRODUCIBLE-2026-11-29.md)

DeepSeek запускает фазы на ThinkCentre с Ubuntu 24.04 LTS amd64 и запрашивает доступ к терминалу при необходимости. Компиляция и выходные файлы находятся в приватном каталоге. Для запуска из очереди нужна отдельная регистрация фазы Linux-сборки. Используй сеанс исполнителя.

## Подготовка

Выполняй блоки последовательно в одной оболочке Bash. При отсутствии штатно доступного компилятора или зависимостей выполни контракты. Рабочие службы доступны для чтения. Системные пакеты, установка XGW и GitHub Releases в этом прогоне не изменяются.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $(dpkg --print-architecture) == amd64 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-release-outputs.XXXXXXXX)
CODE=f123ae62f44479412dde69d073faba35cddc3fed
ART=5a9853bdfae4aeb87a56980bc4f217268abca7ef
STAGE=5a9a4539ffc0bcef57b59c9ad0dbc72300449246
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
APP=cb3a23785c8312582641643d6c24d79b4a5e7629
ref=refs/heads/feat/reproducible-proton-ui-and-manifest
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
git -C "$REPO" fetch --no-tags origin "$ART" "$STAGE"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-release-artifact-publication.bundle" >"$D/release.bundle"
printf '%s  %s\n' '8eda8d2137e6aeb81c2e286ee8e30dfebab19462a4963eb166b26ea312c40cc6' "$D/release.bundle" | sha256sum -c -
if ! git -C "$REPO" cat-file -e "$APP^{commit}"; then
    git -C "$REPO" show "$STAGE:docs/handoff/artifacts/xgw-daemon-post-install-audit.bundle" >"$D/base.bundle"
    printf '%s  %s\n' '301f3f20506c386be422ee208defa4ab3f218a8ee56589c3223ba10da79810a3' \
        "$D/base.bundle" | sha256sum -c -
    git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
    git -C "$REPO" bundle verify "$D/base.bundle"
    git -C "$REPO" fetch --no-tags "$D/base.bundle" "$ref"
    [[ $(git -C "$REPO" rev-parse FETCH_HEAD) == 6d64537c76cde464486fbfbe9e962141d3d125d5 ]]
fi
git -C "$REPO" bundle verify "$D/release.bundle"
git -C "$REPO" fetch --no-tags "$D/release.bundle" "$ref"
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
mkdir "$D/tree" "$D/home" "$D/tmp-a" "$D/tmp-b" "$D/tmp-c"
git -C "$REPO" archive "$CODE" | tar -xf - -C "$D/tree"
printf 'PREP=PASS\nPRIVATE_ARTIFACTS=%s\n' "$D"

snapshot() {
    timeout 5s systemctl show xgw.service xgw-xray.service -p Id -p LoadState -p ActiveState -p MainPID
}
before=0
snapshot >"$D/before" || before=$?
set +e
~~~

## Контракты и нативная сборка

~~~bash
(
    cd "$D/tree" || exit 2
    env HOME="$D/home" XGW_ROOT="$D/test-root" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 5s 6m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
        -q --tb=short --junitxml="$D/contracts.xml" tests/test_build_release.py tests/test_zapret2_bundle.py
) >"$D/contracts.log" 2>&1
printf 'CONTRACTS_RC=%s\n' "$?"

build_one() (
    cd "$D/tree" || exit 2
    env PATH=/usr/bin:/bin LC_ALL=C HOME="$D/home" TMPDIR="$1" TZ="$2" \
        timeout -k 10s 8m /usr/bin/python3 -I -B packaging/build_release.py --output "$3"
)
if command -v cc >/dev/null && command -v make >/dev/null &&
   pkg-config --exists lua5.4 libnetfilter_queue libnfnetlink libmnl zlib; then
    a=0
    build_one "$D/tmp-a" UTC "$D/out-reference" >"$D/build-a.log" 2>&1 || a=$?
    printf 'BUILD_A_RC=%s\n' "$a"
    if [[ $a == 0 ]]; then
        build_one "$D/tmp-b" UTC "$D/out-shared" >"$D/build-b.log" 2>&1 &
        worker_b=$!
        build_one "$D/tmp-c" Pacific/Honolulu "$D/out-shared" >"$D/build-c.log" 2>&1 &
        worker_c=$!
        b=0
        c=0
        wait "$worker_b" || b=$?
        wait "$worker_c" || c=$?
        printf 'BUILD_B_RC=%s\nBUILD_C_RC=%s\n' "$b" "$c"
    fi
else
    printf 'BUILD=BLOCKED_TOOLCHAIN\n'
fi

archive=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
if [[ ${a:-1} == 0 && ${b:-1} == 0 && ${c:-1} == 0 ]]; then
    (
        set -e
        cd "$D/out-reference"
        sha256sum -c "$archive.sha256"
        cd "$D/out-shared"
        sha256sum -c "$archive.sha256"
        cmp -s "$D/out-reference/$archive" "$archive"
        cmp -s "$D/out-reference/$archive.sha256" "$archive.sha256"
        tar -tzf "$archive" >"$D/archive-files"
        [[ -z $(find . -mindepth 1 -maxdepth 1 -name '.xgw-release-*' -print -quit) ]]
    ) && printf 'PAIR=PASS\n' || printf 'PAIR=FAIL\n'
else
    printf 'PAIR=NOT_RUN\n'
fi

after=0
snapshot >"$D/after" || after=$?
if [[ $before != 0 || $after != 0 ]]; then
    printf 'HOST_FIELDS=BLOCKED\n'
elif cmp -s "$D/before" "$D/after"; then
    printf 'HOST_FIELDS=MATCH\n'
else
    printf 'HOST_FIELDS=DIFF\n'
fi
~~~

## Критерии и публикация

В отчёте выдели два отказа из контрактов и результат повтора. При частичной записи архива прежние файлы должны совпасть побайтно. При отказе второй замены новый архив должен остаться полным, а устаревшая сумма должна отсутствовать. После повтора `sha256sum -c` проходит. В реальном прогоне ожидаются три успешных сборки, совпадение пары из общего каталога с эталонной, проверка `tar -tzf` и отсутствие временных каталогов после нормального завершения.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_release-artifact-publication.md` в ветке `docs/thinkcentre-updates`. Укажи закреплённый коммит ТЗ, SHA кандидата и бандла, версии Ubuntu, Python, pytest и компилятора, итоги `PREP / CONTRACTS / BUILD_A / BUILD_B / BUILD_C / PAIR / HOST_FIELDS`, число тестов и агрегированные результаты двух отказов. При блокировке опубликуй доступные фазы с конкретной причиной. Архив и журналы оставь в приватном каталоге. Установка на шлюз, релиз и тег требуют отдельного решения.
