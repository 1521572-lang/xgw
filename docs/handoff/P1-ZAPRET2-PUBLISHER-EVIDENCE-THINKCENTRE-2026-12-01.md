# ThinkCentre · свидетельства издателя для zapret2 v1.0.7

На ThinkCentre принята сборка XGW `affb5990` из закреплённых исходников. T12 подтвердил готовность LAN, клиентский HTTPS ожидает авторизованного устройства. Пока его нет, проверь наличие криптографического свидетельства для отдельного архива издателя v1.0.7. [Установка](https://github.com/1521572-lang/xgw/blob/7d58c40c0cbf5e2177f81318edb2a5def4d62f0a/docs/reports/2026-12-01T000022Z_p0-zapret2-install-window.md) · [Результат T12](https://github.com/1521572-lang/xgw/blob/afb0d94ffbe7fa4222530c57ca715279c59a1fa5/docs/reports/2026-12-01T002640Z_t12-lan-https-r3.md)

DeepSeek Harness самостоятельно выполняет проверку на ThinkCentre с Ubuntu 24.04 LTS от обычной учётной записи в приватном клоне. Работа с релизом ограничена чтением Git, метаданных и файлов. Бинарник из архива не запускается. Системные службы и конфигурация шлюза используются только для чтения.

## Закрепление

| Поле | Значение |
| --- | --- |
| Кандидат XGW | `affb5990d70cc68c2c8f139ef1f8f7ac5545a912` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/zapret2-install-filetypes-20261201` |
| SHA-256 бандла | `0f154e7e88f450a76002c7f6e3ab23d58130024d482a7afb7d61518d7f15f5fc` |
| Исходный тег | `refs/tags/v1.0.7` → `038c97e5819df10f8e8c22a2f1fffe57f2f7379b` |
| SHA-256 архива издателя | `547a5dce3f4820721a425680ea3f7f3971b7e9c772b8c795dd2d623148da0928` |
| SHA-256 `sha256sum.txt` | `cb5dee44baa75b0b0095782b8daa2ca341f1005bad2458ff043b1d2ef1a09cbd` |

[Бандл кандидата](https://github.com/1521572-lang/xgw/blob/30f73b14f5f352b6ff0d65c3644e3686d5c4e853/docs/handoff/artifacts/xgw-zapret2-install-filetypes.bundle) · [Релиз издателя](https://github.com/bol-van/zapret2/releases/tag/v1.0.7)

Из приватного клона сверь SHA-256 бандла, `git bundle verify` и SHA импортированного кандидата. Извлеки его дерево через `git archive`. Сравни `ActiveState`, `SubState`, `InvocationID`, `ExecMainStartTimestampMonotonic` и `NRestarts` для `xgw`, `xgw-xray` и `xgw-singbox` до и после. Публикуй только агрегат `HOST_FIELDS`.

В следующих блоках `D` — абсолютный путь к новому приватному каталогу, `TREE` — путь к извлечённому дереву. Выполни доступные блоки по отдельности и сохрани частичные исходы.

## Метаданные выпуска

Полученные `archive_digest` и `checksum_file_digest` сравни с пинами. Запиши тип и объект тега, `commit_verified`, `immutable`, имена файлов выпуска и HTTP-код поиска аттестаций именно по закреплённому SHA-256.

~~~bash
python3 -I -B - <<'PY'
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import json

root = "https://api.github.com/repos/bol-van/zapret2"
sha = "547a5dce3f4820721a425680ea3f7f3971b7e9c772b8c795dd2d623148da0928"
commit = "038c97e5819df10f8e8c22a2f1fffe57f2f7379b"

def read(path):
    try:
        request = Request(root + path, headers={"Accept": "application/vnd.github+json",
                          "User-Agent": "XGW-release-evidence"})
        with urlopen(request, timeout=15) as result:
            return result.status, json.loads(result.read(1048576))
    except HTTPError as exc:
        return exc.code, {}
    except (OSError, ValueError):
        return None, {}

release_code, release = read("/releases/tags/v1.0.7")
tag_code, tag = read("/git/ref/tags/v1.0.7")
commit_code, obj = read("/git/commits/" + commit)
attest_code, attest = read("/attestations/sha256:" + sha)
assets = {asset["name"]: asset.get("digest") for asset in release.get("assets", [])}
print(json.dumps({
    "release_http": release_code, "immutable": release.get("immutable"),
    "assets": sorted(assets), "archive_digest": assets.get("zapret2-v1.0.7.tar.gz"),
    "checksum_file_digest": assets.get("sha256sum.txt"),
    "tag_http": tag_code, "tag_type": tag.get("object", {}).get("type"),
    "tag_object": tag.get("object", {}).get("sha"),
    "commit_http": commit_code, "commit_verified": obj.get("verification", {}).get("verified"),
    "commit_reason": obj.get("verification", {}).get("reason"),
    "attest_http": attest_code,
    "attestations": len(attest["attestations"]) if isinstance(attest.get("attestations"), list) else None,
}, sort_keys=True))
PY
~~~

## Байты архива и исходников

Скачай архив и контрольный список в приватный каталог. Проверь оба закреплённых SHA-256 и запись для бинарника Linux amd64 в контрольном списке. Затем прочитай этот член архива без распаковки на диск.

~~~bash
(
set -e
umask 077
url=https://github.com/bol-van/zapret2/releases/download/v1.0.7
for name in zapret2-v1.0.7.tar.gz sha256sum.txt; do
    curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
        --max-time 40 --max-filesize 20000000 --output "$D/$name" "$url/$name"
done
python3 -I -B - "$D" <<'PY'
from pathlib import Path
import hashlib
import re
import sys
import tarfile

directory = Path(sys.argv[1])
archive = directory / "zapret2-v1.0.7.tar.gz"
checksums = directory / "sha256sum.txt"
expected = "547a5dce3f4820721a425680ea3f7f3971b7e9c772b8c795dd2d623148da0928"
with archive.open("rb") as stream:
    assert hashlib.file_digest(stream, "sha256").hexdigest() == expected
assert hashlib.sha256(checksums.read_bytes()).hexdigest() == (
    "cb5dee44baa75b0b0095782b8daa2ca341f1005bad2458ff043b1d2ef1a09cbd"
)
member_name = "zapret2-v1.0.7/binaries/linux-x86_64/nfqws2"
binary_digest = "4bb2634f0266bcc3cbe5988f4fc8c5e824649dd11edc418e71a415096c2505b0"
record = re.compile(r"([a-f0-9]{64}) [ *]" + re.escape(member_name))
entries = [match[1] for line in checksums.read_text(encoding="utf-8").splitlines()
           if (match := record.fullmatch(line))]
assert entries == [binary_digest], "publisher checksum record missing or different"
with tarfile.open(archive, "r:gz") as payload:
    members = [member for member in payload.getmembers() if member.name == member_name]
    assert len(members) == 1 and members[0].isfile()
    with payload.extractfile(members[0]) as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == binary_digest
print("ARCHIVE=PASS")
PY
)
~~~

В отдельном временном Git-репозитории сверь тег и 68 включённых файлов с Git-объектами издателя.

~~~bash
(
set -e
git init --bare --quiet "$D/zapret2.git"
timeout 60s git -C "$D/zapret2.git" fetch --depth=1 --no-tags \
    https://github.com/bol-van/zapret2.git refs/tags/v1.0.7:refs/tags/v1.0.7
test "$(git -C "$D/zapret2.git" rev-parse 'refs/tags/v1.0.7^{commit}')" = \
    038c97e5819df10f8e8c22a2f1fffe57f2f7379b
python3 -I -B "$TREE/packaging/build_release.py" --check-upstream "$D/zapret2.git"
)
~~~

## Итог о подписи

При `immutable=true` проверь связь файла с выпуском через доверенный `gh release verify-asset`. При наличии аттестации сборки проверь подпись и привязку к репозиторию, тегу и коммиту. Итоги двух типов аттестаций укажи отдельно.

~~~bash
gh release verify-asset v1.0.7 "$D/zapret2-v1.0.7.tar.gz" --repo bol-van/zapret2
gh attestation verify "$D/zapret2-v1.0.7.tar.gz" --repo bol-van/zapret2 \
    --signer-repo bol-van/zapret2 --source-ref refs/tags/v1.0.7 \
    --source-digest 038c97e5819df10f8e8c22a2f1fffe57f2f7379b
~~~

Если `immutable=false`, поиск по SHA-256 возвращает HTTP 404 или пустую коллекцию, а среди доступных файлов выпуска отсутствует применимая подпись, укажи `PUBLISHER_SIGNATURE=UNAVAILABLE` с наблюдаемыми признаками. Ошибка сети, ограничения API или отсутствующий верификатор дают `BLOCKED` для затронутой проверки. Ошибка проверки обнаруженной подписи даёт `FAIL`. Отдельную подпись архива можно принять только после проверки по заранее доверенному ключу. Тег, хеши и совпадение исходников отражаются своими фазами.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p1-zapret2-publisher-evidence.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ, SHA кандидата, SHA-256 бандла и фазы `PIN`, `METADATA`, `ARCHIVE`, `UPSTREAM_SOURCE`, `PUBLISHER_SIGNATURE`, `HOST_FIELDS`. Для этапов, которые выполнить не удалось, укажи краткую причину. Приватные файлы и необезличенный вывод остаются у исполнителя.

`xgw-acceptance-v1` не содержит этой проверки издателя. Для автоматического запуска нужна регистрация фазы на ThinkCentre. Один Markdown допустим для текущего ручного прогона.
