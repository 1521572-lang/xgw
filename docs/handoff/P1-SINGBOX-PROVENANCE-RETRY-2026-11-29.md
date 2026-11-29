# ThinkCentre · P1 · повтор загрузки подписанных архивов sing-box

Проверить `ba2e52a296f702d49edc036e1b05e59cc887ee41` на ThinkCentre с Ubuntu 24.04 LTS amd64. Один проход охватывает контракты, контролируемый таймаут после части загрузки, постоянный отказ HTTP 404 и две команды CI на всех четырёх официальных архивах. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/f75bb16625e1ecf3b5ebc5dee71f16135b6c328f/docs/handoff/artifacts/xgw-p1-singbox-provenance-retry.bundle) · [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/84663ba5e034005fbce05dc81d5a2458ac2e6dcd/docs/reports/2026-11-29T203844Z_p1-singbox-provenance-ci.md)

Flash сама выполняет все доступные фазы, запрашивает терминал или доступ к чтению GitHub при необходимости и публикует один обезличенный отчёт при любом исходе. Использовать обычную учётную запись и приватный каталог. Локальная HTTPS-проверка слушает только 127.0.0.1 на порту, выданном ОС. Настройки и службы рабочего шлюза входят только в контрольный снимок.

## Подготовка и контракты

Выполнять в Bash из полного клона XGW, обычной учётной записью. Если pytest имеется в другой среде, задать XGW_TEST_PYTHON абсолютным путём к её Python.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-prov-retry.XXXXXXXX)
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=ba2e52a296f702d49edc036e1b05e59cc887ee41
ART=f75bb16625e1ecf3b5ebc5dee71f16135b6c328f
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
PY=/usr/bin/python3
TEST_PY=${XGW_TEST_PYTHON:-$PY}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-singbox-provenance-retry.bundle" >"$D/code.bundle"
printf '%s  %s\n' '19edc788564bf25dc634569b31da5e8f14a36e93a3d49e6195158df57b6cd4c1' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
mkdir -p "$D"/{tree,home,downloads,tampered}
git -C "$REPO" archive "$CODE" | tar -xf - -C "$D/tree"
cd "$D/tree"

host_fields() {
    local unit info
    for unit in xgw.service xgw-xray.service xgw-singbox.service xgw-singbox-blue.service xgw-singbox-green.service; do
        info=$(timeout 5 systemctl show "$unit" -p LoadState -p ActiveState -p MainPID) ||
            [[ $info == *LoadState=not-found* ]] || return 1
        [[ $info == *LoadState=* && $info == *ActiveState=* && $info == *MainPID=* ]] || return 1
        printf '%s\n%s\n' "$unit" "$info"
    done
}
before=0
host_fields >"$D/before" && before=1

contracts=0
env HOME="$D/home" XGW_ROOT="$D/test-root" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 12m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    -q -rfEs --tb=short --junitxml="$D/contracts.xml" \
    tests/test_singbox_attestation.py tests/test_binary.py tests/test_cores.py tests/test_singbox.py tests/test_paths.py tests/test_build_release.py \
    >"$D/contracts.log" 2>&1 || contracts=$?
printf 'CONTRACTS_RC=%s\n' "$contracts"
tail -n 14 "$D/contracts.log"
~~~

## Контролируемая ошибка загрузки

Сценарий вызывает штатный загрузчик и заменяет адрес только внутри стендового процесса. Он сокращает лимит одной попытки с 180 до двух секунд. Сервер разово отдаёт часть файла и задерживает ответ, разово отвечает 503, а третий путь всегда отвечает 404. Для таймаута и 503 требуется ровно две попытки и точное содержимое файла. Для 404 требуется одна попытка и код curl 22.

~~~bash
retry_lab=0
if command -v openssl >/dev/null && command -v curl >/dev/null; then
    timeout -k 3s 40s "$PY" -I -B - "$D" >"$D/local-retry.log" 2>&1 <<'PYTHON' || retry_lab=$?
import http.server
import runpy
import ssl
import subprocess
import sys
import threading
import time
from collections import Counter
from pathlib import Path

directory = Path(sys.argv[1]) / "retry-lab"
directory.mkdir()
key, cert = directory / "key.pem", directory / "cert.pem"
subprocess.run([
    "openssl", "req", "-x509", "-newkey", "rsa:2048", "-noenc", "-days", "1",
    "-subj", "/CN=localhost", "-addext", "subjectAltName=IP:127.0.0.1",
    "-keyout", str(key), "-out", str(cert),
], check=True, timeout=15, capture_output=True)
data = b"second-attempt-data" * 256
counts = Counter()

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        counts[self.path] += 1
        if self.path == "/missing":
            self.send_error(404)
            return
        if self.path == "/busy" and counts[self.path] == 1:
            self.send_error(503)
            return
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if self.path == "/slow" and counts[self.path] == 1:
            self.wfile.write(b"partial")
            self.wfile.flush()
            time.sleep(3)
            return
        self.wfile.write(data)

helper = runpy.run_path("docs/helpers/verify_singbox_attestation.py")
production_run = subprocess.run
with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(cert, key)
    server.socket = tls.wrap_socket(server.socket, server_side=True)
    loop = threading.Thread(target=server.serve_forever, daemon=True)
    loop.start()
    try:
        for case in ("slow", "busy", "missing"):
            path = directory / case

            def local_run(argv, *, check, timeout):
                modified = argv.copy()
                assert check and timeout == 370
                assert modified[modified.index("--max-time") + 1] == "180"
                assert modified[modified.index("--retry") + 1] == "1"
                modified[modified.index("--max-time") + 1] = "2"
                modified[modified.index("--retry-max-time") + 1] = "8"
                url = f"https://127.0.0.1:{server.server_port}/{case}"
                return production_run(
                    [*modified[:-1], "--cacert", str(cert), "--noproxy", "*", url],
                    check=check, timeout=10,
                )

            subprocess.run = local_run
            code = 0
            try:
                helper["_download_archive"]("1.14.3", path)
            except subprocess.CalledProcessError as error:
                code = error.returncode
            finally:
                subprocess.run = production_run
            print(f"LOCAL {case} requests={counts['/' + case]} curl_rc={code}", flush=True)
            if case == "missing":
                assert code == 22 and counts["/missing"] == 1
            else:
                assert code == 0 and counts["/" + case] == 2
                assert path.read_bytes() == data
    finally:
        server.shutdown()
        loop.join()
print("LOCAL_RETRY=PASS", flush=True)
PYTHON
    printf 'LOCAL_RETRY_RC=%s\n' "$retry_lab"
    tail -n 10 "$D/local-retry.log"
else
    echo LOCAL_RETRY=NOT_RUN
fi
~~~

## Отдельный запуск для amd64 и arm64

Использовать доверенный gh с командами release verify-asset и attestation verify. Если нужно, добавить в PATH приватный бинарник, уже проверенный на ThinkCentre. Сохранить логи авторизации в приватном каталоге. При отсутствии доступа отметить OFFICIAL=BLOCKED и закончить локальную фазу. Исполнить обе команды даже при отказе первой.

~~~bash
if command -v gh >/dev/null &&
    GH_HOST=github.com gh release verify-asset --help >/dev/null 2>&1 &&
    GH_HOST=github.com gh attestation verify --help >/dev/null 2>&1 &&
    GH_HOST=github.com gh auth status --hostname github.com >"$D/gh-auth.log" 2>&1; then
    gh --version | sed -n '1p'
    grep -Fx '      fail-fast: false' .github/workflows/singbox-provenance.yml
    grep -Fx '        arch: [amd64, arm64]' .github/workflows/singbox-provenance.yml
    for arch in amd64 arm64; do
        rc=0
        mkdir "$D/verify-$arch"
        TMPDIR="$D/verify-$arch" timeout -k 5s 23m "$PY" -I -B \
            docs/helpers/verify_singbox_attestation.py --reviewed --arch "$arch" \
            >"$D/$arch.reviewed.log" 2>&1 || rc=$?
        printf '%s_VERIFY_RC=%s\n' "$arch" "$rc"
        grep -E '^(ARCHIVE(_PASS|_FAIL)? |RELEASE_TAG=PASS|BUILD_PROVENANCE=PASS|ATTESTATIONS=|curl:|Warning:)' \
            "$D/$arch.reviewed.log" || true
        if (( rc == 0 )) && [[ $(grep -c "^ARCHIVE_PASS .* $arch$" "$D/$arch.reviewed.log") == 2 ]] &&
            [[ $(grep -c '^BUILD_PROVENANCE=PASS$' "$D/$arch.reviewed.log") == 2 ]] &&
            [[ $(grep -c '^RELEASE_TAG=PASS$' "$D/$arch.reviewed.log") == 2 ]] &&
            [[ -z $(ls -A "$D/verify-$arch") ]]; then
            printf '%s_OFFICIAL=PASS\n' "$arch"
        else
            printf '%s_OFFICIAL=FAIL\n' "$arch"
        fi
    done
else
    echo OFFICIAL=BLOCKED_CLI_OR_AUTH
fi
if host_fields >"$D/after" && (( before )) && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

| Фаза | Что включить в отчёт |
|---|---|
| PREP | SHA коммита с бандлом, кандидата, SHA-256 бандла, Ubuntu, Python, pytest, curl и gh. |
| CONTRACTS | Код выхода, время и passed/failed/skipped. Подтвердить выбор архитектуры, ограниченный повтор загрузки и прежние отказы обеих проверок. |
| LOCAL_RETRY | Число запросов и коды curl для таймаута, 503 и 404. Подтвердить совпадение файла после повторного скачивания. |
| OFFICIAL | По каждой архитектуре и версии зафиксировать обе подписи, сетевую ошибку или повтор при их наличии и очистку временного каталога. |
| HOST_FIELDS | Совпадение контрольных полей и первая обезличенная причина расхождения, если оно есть. |

Первый запуск GitHub-hosted остаётся отдельным критерием. Выполнять задание из бандла и публиковать только отчёт. Сырые логи и данные авторизации оставить в приватном каталоге.

## Публикация

Flash публикует один обезличенный отчёт при любом исходе. Включить SHA карточки и кандидата, UTC, версии Ubuntu, Python, pytest и GitHub CLI, исходы фаз и агрегаты. Задать абсолютный путь к подготовленному Markdown в `REPORT_SRC`. Выполнить из полного клона XGW. При недостатке прав записи запросить доступ и повторить с тем же отчётом.

~~~bash
(
    set -euo pipefail
    umask 077
    [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
    ref=refs/heads/docs/thinkcentre-updates
    repo=$(git rev-parse --show-toplevel)
    pub=$(mktemp -d)
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p1-singbox-provenance-retry.md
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
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P1 sing-box provenance retry')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
