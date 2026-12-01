# ThinkCentre · свидетельства издателя архивов Xray

Проверь четыре закреплённых архива Xray для Linux из выпусков v26.10.21 и v26.11.9, каждый для amd64 и arm64. Предыдущая проверка Xray установила состав и контрольные суммы. Эта проверка ищет свидетельства для каждого архива и отдельно фиксирует статус подписей исходных коммитов. [Проверка Xray 26.11.9](https://github.com/1521572-lang/xgw/blob/431a9a536ec6eff888e54ec4717c318749e0c0b4/docs/reports/2026-11-29T211414Z_p1-upstream-pins.md) · [Отчёт по zapret2](https://github.com/1521572-lang/xgw/blob/e5d4815696c98c164f00d0c10b8a7534109f2dff/docs/reports/2026-12-01T003410Z_p1-zapret2-publisher-evidence.md)

DeepSeek Harness выполняет доступные фазы на ThinkCentre с Ubuntu 24.04 LTS от обычной учётной записи в приватном каталоге. Блок ниже читает метаданные GitHub, скачивает отдельные архивы и сверяет SHA-256. Архивы проверяются без распаковки и запуска. Службы шлюза используются только для контрольного чтения.

| Поле | Закрепление |
| --- | --- |
| Кандидат | `affb5990d70cc68c2c8f139ef1f8f7ac5545a912` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/zapret2-install-filetypes-20261201` |
| SHA-256 бандла | `0f154e7e88f450a76002c7f6e3ab23d58130024d482a7afb7d61518d7f15f5fc` |

[Бандл кандидата](https://github.com/1521572-lang/xgw/blob/30f73b14f5f352b6ff0d65c3644e3686d5c4e853/docs/handoff/artifacts/xgw-zapret2-install-filetypes.bundle) · [Выпуск v26.10.21](https://github.com/XTLS/Xray-core/releases/tag/v26.10.21) · [Выпуск v26.11.9](https://github.com/XTLS/Xray-core/releases/tag/v26.11.9)

## Выполнение

1. Из приватного клона сверь SHA-256 бандла и `git bundle verify`. Импортируй закреплённый ref, проверь полный SHA кандидата, извлеки его дерево через `git archive`. Задай `TREE` абсолютным путём к этому дереву, `D` абсолютным путём к новому приватному каталогу с правами 0700.
2. Прочитай `ActiveState`, `SubState`, `InvocationID`, `ExecMainStartTimestampMonotonic` и `NRestarts` для `xgw`, `xgw-xray` и `xgw-singbox` до и после. Сравнение запиши как `HOST_FIELDS=MATCH`, `DIFFER` или `UNAVAILABLE`.
3. Выполни контракты `tests/test_binary.py` и `tests/test_cores.py` из дерева кандидата с `PYTHONPATH=.:src:tests`, `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, `XGW_ROOT` в приватном каталоге и параметрами `-o addopts= -p no:cacheprovider`. В этом прогоне `XGW_XRAY_BIN` оставь незаданным, чтобы pytest пропустил живой тест. Сохрани количество результатов и код выхода.
4. Выполни следующую сверку. Для каждого архива скрипт использует закреплённый в коде SHA-256, digest из метаданных GitHub и `.dgst`. Статус `commit_verified` относится к исходному коммиту. Для проверки подписи файла нужны свидетельства с SHA-256 конкретного архива.

~~~bash
umask 077
PYTHONPATH="$TREE/src" python3 -B -P - "$D" <<'PY'
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import hashlib
import json
import subprocess
import sys

from xgw.xraycore import binary

repo = "https://api.github.com/repos/XTLS/Xray-core"
download = "https://github.com/XTLS/Xray-core/releases/download"
source_pins = {
    "26.10.21": "1b1647cd9ddf0abc34b981d4611fc03bcac1ca74",
    "26.11.9": "676eaf66f8f05d4d558ee7a74b4736623d3feeb9",
}
directory = Path(sys.argv[1])


def api(path):
    try:
        req = Request(repo + path, headers={"Accept": "application/vnd.github+json",
                      "User-Agent": "XGW-release-evidence"})
        with urlopen(req, timeout=15) as result:
            return result.status, json.loads(result.read(1048576))
    except HTTPError as exc:
        return exc.code, {}
    except (OSError, ValueError):
        return None, {}


def compare_archive(version, release, arch, pin, location):
    name = binary.pick_asset(release, "linux", arch)
    if name is None or name + ".dgst" not in release.assets:
        return name, "FAIL", "missing_asset"
    try:
        if release.digests.get(name) != "sha256:" + pin:
            return name, "FAIL", "metadata_digest"
        checked_pin = binary.expected_sha256(release, name, "linux", arch)
        for filename, limit in ((name, "60000000"), (name + ".dgst", "1000000")):
            url = f"{download}/v{version}/{filename}"
            if release.assets[filename] != url:
                return name, "FAIL", "asset_url"
            subprocess.run(
                ["curl", "--fail", "--silent", "--show-error", "--location",
                 "--proto", "=https", "--proto-redir", "=https", "--max-time", "75",
                 "--max-filesize", limit, "--output", str(location / filename), url],
                check=True, capture_output=True,
            )
        payload = (location / name).read_bytes()
        dgst = (location / (name + ".dgst")).read_text(encoding="utf-8")
    except (OSError, subprocess.SubprocessError):
        return name, "BLOCKED", "download_or_local_io"
    except (ValueError, binary.BinaryError):
        return name, "FAIL", "invalid_metadata_or_checksum"
    matched = hashlib.sha256(payload).hexdigest() == checked_pin
    if not matched or not binary.verify_sha256(payload, dgst):
        return name, "FAIL", "archive_or_dgst_mismatch"
    return name, "PASS", None


for version, commit in source_pins.items():
    code, meta = api("/releases/tags/v" + version)
    tag_code, tag = api("/git/ref/tags/v" + version)
    commit_code, obj = api("/git/commits/" + commit)
    tag_object = tag.get("object", {})
    print(json.dumps({
        "version": version, "release_http": code, "immutable": meta.get("immutable"),
        "tag_http": tag_code, "tag_type": tag_object.get("type"),
        "tag_matches_pin": tag_object.get("type") == "commit" and tag_object.get("sha") == commit,
        "commit_http": commit_code, "commit_verified": obj.get("verification", {}).get("verified"),
        "signature_assets": sorted(a["name"] for a in meta.get("assets", [])
                                   if a["name"].endswith((".sig", ".asc", ".sigstore", ".bundle", ".minisig", ".intoto.jsonl"))),
    }, sort_keys=True))
    release = None
    if code == 200:
        try:
            release = binary.release_from_api(meta)
            binary.require_release_version(version, release.tag)
        except binary.BinaryError:
            release = None
    location = directory / version
    location.mkdir(exist_ok=True)
    for arch in ("x86_64", "aarch64"):
        pin = binary.REVIEWED_SHA256[version]["linux", arch]
        attest_code, attest = api("/attestations/sha256:" + pin)
        if release is not None:
            name, state, reason = compare_archive(version, release, arch, pin, location)
        else:
            name, state, reason = None, "BLOCKED" if code != 200 else "FAIL", "release_metadata"
        print(json.dumps({
            "version": version, "arch": arch, "name": name, "integrity": state, "reason": reason,
            "attest_http": attest_code,
            "attestations": len(attest["attestations"]) if isinstance(attest.get("attestations"), list) else None,
        }, sort_keys=True))
PY
~~~

Если `immutable=true`, проверь `gh release verify-asset <тег> <архив> --repo XTLS/Xray-core`. Если доступна аттестация сборки, проверь её через `gh attestation verify <архив> --repo XTLS/Xray-core --signer-repo XTLS/Xray-core --source-ref refs/tags/<тег> --source-digest <закреплённый коммит>`. Для отдельной подписи нужен заранее доверенный ключ. Записывай коды и причины отдельно для каждого архива. [Проверка выпуска](https://cli.github.com/manual/gh_release_verify-asset) · [Проверка аттестации сборки](https://cli.github.com/manual/gh_attestation_verify)

При `immutable=false`, HTTP 404 или пустой коллекции по SHA-256 и отсутствии применимой отдельной подписи отметь `SIGNATURE=UNAVAILABLE`. HTTP 401/403/429, ошибка сети и отсутствие нужной команды `gh` при наличии свидетельства дают `BLOCKED` для затронутой проверки. Отклонённая подпись или несовпадение привязки дают `FAIL`. `SIGNATURE=PASS` требует криптографической проверки для конкретного архива.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p1-xray-publisher-evidence.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ, SHA кандидата, SHA-256 бандла, `PIN`, `CONTRACTS`, `SOURCE_REFS`, `HOST_FIELDS` и результаты `INTEGRITY` и `SIGNATURE` для четырёх пар. Пути, сырые журналы и снимки служб остаются у исполнителя.

`xgw-acceptance-v1` не содержит проверки свидетельств Xray. Для автоматического запуска нужна регистрация фазы на ThinkCentre. Один Markdown допустим для текущего ручного прогона.
