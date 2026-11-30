# ThinkCentre · типы файлов в комплекте zapret2

Предпроверка назначения на `bd98d30b` прошла 156 контрактов. Кандидат уточняет проверку входного комплекта и установленного каталога. Манифест должен быть обычным файлом, а дерево комплекта может содержать обычные файлы и каталоги. Типы проверяются до копирования и системных изменений. [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/2bf4ba4fa543e9dccaff83fcf7e19772354556ec/docs/reports/2026-11-30T233335Z_p0-zapret2-install-preflight.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `affb5990d70cc68c2c8f139ef1f8f7ac5545a912` |
| Предыдущий кандидат | `bd98d30bea93e901ccde2fd11a1be30ad1b19e8c` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref бандла | `refs/heads/test/zapret2-install-filetypes-20261201` |
| SHA-256 бандла | `0f154e7e88f450a76002c7f6e3ab23d58130024d482a7afb7d61518d7f15f5fc` |

[Бандл проверки](artifacts/xgw-zapret2-install-filetypes.bundle) · [Ветка базы](https://github.com/1521572-lang/xgw/tree/test/xgw-hosted-ci-node24-20261130)

DeepSeek Harness выполняет один изолированный прогон на ThinkCentre с Ubuntu 24.04 LTS от обычной учётной записи в приватном временном каталоге. В тестах установщика используется подменённый системный слой. Службы шлюза используются только для чтения. Рабочая установка и перенос действующего комплекта требуют согласованного окна.

1. Из клона с зафиксированной базой сверь полный SHA-256 бандла, выполни `git bundle verify` и импортируй указанный ref. Проверь полный SHA кандидата. Извлеки дерево через `git archive` и запиши `CANDIDATE`.
2. Прочитай `ActiveState`, `SubState`, `InvocationID`, `ExecMainStartTimestampMonotonic` и `NRestarts` для `xgw`, `xgw-xray` и `xgw-singbox` через `systemctl show` до и после прогона. Запиши только агрегат `HOST_FIELDS=MATCH`, `DIFFER` или `UNAVAILABLE`.
3. В извлечённом дереве задай `PRIVATE_STATE` как абсолютный путь к новому приватному каталогу, `PRIVATE_PYTHON` как абсолютный путь к проверенному интерпретатору с pytest. Выполни один прогон команды и запиши `CONTRACTS`, число прошедших и пропущенных, длительность и код выхода.

~~~bash
umask 077
mkdir -p "$PRIVATE_STATE/home" "$PRIVATE_STATE/tmp" "$PRIVATE_STATE/runtime"
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$PRIVATE_STATE/home" \
    TMPDIR="$PRIVATE_STATE/tmp" XDG_RUNTIME_DIR="$PRIVATE_STATE/runtime" \
    XGW_ROOT="$PRIVATE_STATE/xgw" PYTHONPATH=.:src:tests \
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    "$PRIVATE_PYTHON" -B -P -m pytest -o addopts= -p no:cacheprovider \
    -q -rfEs --tb=short --basetemp="$PRIVATE_STATE/pytest" \
    --junitxml="$PRIVATE_STATE/junit.xml" \
    tests/test_zapret2_bundle.py tests/test_install.py \
    tests/test_install_code_live.py tests/test_install_code_readiness.py \
    tests/test_install_code_runtime.py tests/test_build_release.py
~~~

`FILE_TYPES=PASS` требует исполнения всех трёх параметров `test_install_rejects_nonregular_entries_before_system_changes`. Фикстуры моделируют неподдерживаемый тип у `bundle.json`, ожидаемого файла и дополнительной записи через метаданные обычных файлов. Каждый случай должен завершиться кодом 1 до `Installer.facts()` даже при `force=True`. Сверь исходы по JUnit. Для `CONTRACTS=PASS` должны пройти также ранний отказ для трёх конфликтов назначения, свежая установка, повтор, сохранение конфигурации и тесты состава архива. Отрази точные причины пропусков тестов сборки, если среда их не выполнила.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p0-zapret2-install-filetypes.md`. Укажи полный SHA коммита ТЗ, полный SHA кандидата и SHA-256 бандла. Отдельно укажи `CANDIDATE`, `CONTRACTS`, `FILE_TYPES` и `HOST_FIELDS`. При сбое зафиксируй причину и итог доступных фаз. Приватные пути, JUnit и снимки служб остаются на машине.

`xgw-acceptance-v1` на ThinkCentre не содержит группы контрактов установщика и сборки. Один Markdown допустим для этого ручного прогона. Для автоматического запуска нужна регистрация этой группы на ThinkCentre.
