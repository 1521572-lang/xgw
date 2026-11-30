# ThinkCentre · предпроверка комплекта zapret2 в установщике

На шлюзе выбран комплект v1.0.7 из каталога-ссылки без `bundle.json`. Бинарник совпал с файлом релиза издателя для Linux amd64, оба Lua-файла совпали с архивом XGW. Полная установка нового комплекта могла обнаружить конфликт этого каталога после остановки демона. Кандидат переносит проверку назначения перед чтением системных параметров, установкой зависимостей и остановкой демона. [Исходный отчёт](https://github.com/1521572-lang/xgw/blob/69c3f1db8260b432c11a952e8ff5ce6431bca946/docs/reports/2026-11-30T231854Z_p1-zapret2-native-evidence.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `bd98d30bea93e901ccde2fd11a1be30ad1b19e8c` |
| Предыдущий кандидат | `3375180227b4ac0d7ab26da69961eb0a46a4f5df` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref бандла | `refs/heads/test/zapret2-install-preflight-20261201` |
| SHA-256 бандла | `bdc1c78288a001e9f4c829262ce968adde0ce1bf3aa19aa7b97948553071a235` |

[Бандл проверки](artifacts/xgw-zapret2-install-preflight.bundle) · [Ветка базы](https://github.com/1521572-lang/xgw/tree/test/xgw-hosted-ci-node24-20261130)

DeepSeek Harness сам проводит проверку на ThinkCentre с Ubuntu 24.04 LTS от обычной учётной записи в приватном временном каталоге. Процедура использует тестовые деревья и подменённый системный слой. Рабочие службы используются только для чтения. Запуск рабочего установщика и перенос действующего комплекта требуют согласованного окна.

1. Из клона с зафиксированной базой сверь полный SHA-256 бандла, выполни `git bundle verify` и импортируй указанный ref. Проверь полный SHA кандидата. Извлеки дерево через `git archive` в приватный каталог. Запиши исход `CANDIDATE`.
2. Сними контрольные поля `xgw`, `xgw-xray` и `xgw-singbox` через `systemctl show` до и после. Сравни `ActiveState`, `SubState`, `InvocationID`, `ExecMainStartTimestampMonotonic` и `NRestarts`. Публикуй только `HOST_FIELDS=MATCH`, `DIFFER` или `UNAVAILABLE` и краткую причину.
3. В извлечённом дереве задай `PRIVATE_STATE` как новый абсолютный путь к приватному каталогу, `PRIVATE_PYTHON` как абсолютный путь к интерпретатору из проверенного окружения pytest. Выполни один прогон командой ниже и запиши `INSTALL_CONTRACTS`, количество прошедших и пропущенных, длительность и код выхода.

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
    tests/test_install_code_runtime.py
~~~

Критерий `PREFLIGHT=PASS` требует исполнения всех трёх параметров `test_installer_rejects_bundle_conflict_before_system_changes`. Ссылка на прежний каталог, каталог с другим валидным манифестом и обычный файл на месте родительского каталога должны вернуть код 1 до `Installer.facts()` даже при `force=True`. Сверь сохранность ссылки и байтов содержимого по проверкам фикстур. Штатные сценарии первой установки, повторной установки одного комплекта и сохранения конфигурации должны пройти в том же прогоне. Отметь каждую группу отдельно, если приёмка частичная.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p0-zapret2-install-preflight.md`. Укажи полный SHA коммита ТЗ, полный SHA кандидата и SHA-256 бандла. Отрази `CANDIDATE`, `INSTALL_CONTRACTS`, `PREFLIGHT` и `HOST_FIELDS`. При сбое укажи фазу, обезличенную причину и какие фазы пропущены. JUnit, логи и снимки службы хранятся приватно.

`xgw-acceptance-v1` на ThinkCentre не содержит группы контрактов установщика. Формат этой ручной проверки допускает один Markdown. Автоматический запуск такой группы зависит от регистрации соответствующей фазы на ThinkCentre.
