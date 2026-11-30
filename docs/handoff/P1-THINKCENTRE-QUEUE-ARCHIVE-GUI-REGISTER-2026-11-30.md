# ThinkCentre · подключение автоматической проверки Qt из архива

После перенастройки очередь ThinkCentre читает подписанные задания каждые 10 минут. Два естественных тика пришлись на 17:20:01 и 17:30:01 UTC. Наблюдатель проверяет карточки каждые 10 минут, публикатор отправляет отчёты раз в 5 минут. Диагностическая проба была взята по календарю, исполнена и опубликована один раз. Проверку Qt из архива на `5619ad13` DeepSeek уже выполнил в сеансе. Теперь требуется зарегистрировать фиксированную фазу `archive-gui` для будущих подписанных заданий. [Подтверждение новых интервалов](https://github.com/1521572-lang/xgw/blob/6de2bb32c41500b7a5a88ce0b91171d9c6f872a6/docs/reports/2026-11-30T173156Z_p1-queue-timer-diagnostics.md) · [Исходная диагностика](https://github.com/1521572-lang/xgw/blob/49a48c4098dfec7d61f7e76ed00c2b67ddeb5cf8/docs/reports/2026-11-30T171251Z_p1-queue-timer-diagnostics.md) · [Ручная приёмка Qt](https://github.com/1521572-lang/xgw/blob/d93af729be34ab5e78fd45b2ec306e875c794bb2/docs/reports/2026-11-30T170947Z_p1-release-archive-gui-lifecycle.md)

DeepSeek выполняет разовую регистрацию на Ubuntu 24.04 LTS amd64 в сеансе ThinkCentre. При необходимости запроси доступ к терминалу или к администратору конфигурации очереди. Тестовый процесс использует штатную непривилегированную учётную запись и приватные каталоги. План `{"type":"archive-gui"}` вызывает один фиксированный скрипт кандидата с лимитом 360 с. Он собирает архив штатным сборщиком, проверяет SHA-256, распаковывает в приватный каталог и запускает четыре набора Qt в offscreen. Для успеха каждый набор должен пройти без пропусков. [Обновление адаптера](https://github.com/1521572-lang/xgw/blob/856a67a28ff8ffeee0103809fd2c1bdefe810625/docs/handoff/artifacts/thinkcentre_acceptance_plan_archive_gui.py) · [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/856a67a28ff8ffeee0103809fd2c1bdefe810625/docs/handoff/artifacts/xgw-queue-archive-gui.bundle)

## Проверка комплекта

Загрузи артефакты в приватный каталог и проверь точные SHA-256.

~~~bash
set -euo pipefail
umask 077
repo=$(git rev-parse --show-toplevel)
d=$(mktemp -d /var/tmp/xgw-archive-gui-register.XXXXXXXX)
art=856a67a28ff8ffeee0103809fd2c1bdefe810625
candidate=ad43b040caf27f54b57a68ce8034c7f809a29c36
base=5619ad13fb0b17a823abe797756641dce153fc13
git -C "$repo" fetch --no-tags origin "$art"
git -C "$repo" show "$art:docs/handoff/artifacts/thinkcentre_acceptance_plan_archive_gui.py" >"$d/adapter.py"
git -C "$repo" show "$art:docs/handoff/artifacts/xgw-queue-archive-gui.bundle" >"$d/candidate.bundle"
printf '%s  %s\n' '7ea2423214f97ffb8a5f3c42bd995393d85bac8253419bbca065a36b22deb2a5' "$d/adapter.py" \
    '23a665565de83918c835cacc4088b86ae252418215e15acb3f6dfa54a628795e' "$d/candidate.bundle" | sha256sum -c -
git -C "$repo" cat-file -e "$base^{commit}"
git -C "$repo" bundle verify "$d/candidate.bundle"
git -C "$repo" fetch --no-tags "$d/candidate.bundle" refs/heads/test/thinkcentre-archive-gui-queue-20261130
[[ $(git -C "$repo" rev-parse FETCH_HEAD) == "$candidate" ]]
cmp "$d/adapter.py" <(git -C "$repo" show "$candidate:docs/helpers/thinkcentre_acceptance_plan.py")
mkdir "$d/tree"
git -C "$repo" archive "$candidate" | tar -xf - -C "$d/tree"
~~~

Если база ещё недоступна в этом клоне, импортируй три закреплённых бандла по разделу «Подготовка» выполненного ТЗ Qt, затем продолжи со строки `git bundle verify`. [Подготовка 5619ad13](https://github.com/1521572-lang/xgw/blob/f8c3f41b2cc5f97eb99b6ba6f19aaa61b55bcd80/docs/handoff/P1-RELEASE-ARCHIVE-GUI-LIFECYCLE-THINKCENTRE-2026-11-30.md#подготовка)

## Регистрация и отчёт

1. Под учёткой очереди проверь фактически используемый тестовый Python, импорт `pytest`, `PyQt6.QtWidgets`, `QtTest` и `QtSvg`, доступность `cc`, `make` и `pkg-config --exists lua5.4 libnetfilter_queue libnfnetlink libmnl zlib`. Нужны существующие права и пакеты. При блокировке укажи конкретную зависимость и заверши остальные доступные проверки.
2. В распакованном кандидате запусти `tests/test_thinkcentre_acceptance_plan.py` тем же Python. Ожидаются 11 пройденных тестов, включая фиксированные аргументы фазы и отклонение произвольного `argv`. Проверь `bash -n tests/run_archive_gui.sh`.
3. Найди активный путь адаптера `xgw-acceptance-v1`. Сохрани его резервную копию. После проверок замени адаптер подготовленными байтами только по существующему пути администратора. Если у диспетчера есть дополнительный список фаз, разреши ровно `archive-gui` без параметров. Сверь SHA-256 активного файла и сохранение правил подписи, проверки бандла и допуска `mode=isolated`. Если прав на замену нет, верни `REGISTER=BLOCKED` с точным недостающим действием. Штатные бинарники и конфиг шлюза используются только для контрольных чтений.
4. Подтверди готовность очереди на следующем естественном тике. На следующем тике проверь UTC и эффективные интервалы очереди, наблюдателя и публикатора (10, 10 и 5 минут). Сверь поля служб до и после и сохрани путь восстановления адаптера в приватных материалах. Отдельно отметь готовность Qt и компилятора. После подтверждения регистрации Codex выдаст новый подписанный ID для реального автопрогона.
5. Самостоятельно опубликуй один обезличенный Markdown `docs/reports/<UTC>_p1-queue-archive-gui-registration.md` в ветке `docs/thinkcentre-updates` при любом исходе. Укажи SHA этого ТЗ, кандидата, бандла и адаптера, исходы `VERIFY / DEPS / CONTRACTS / REGISTER / TICK / HOST_FIELDS`. Нужна ссылка на опубликованный коммит. Результат сборки и Qt из будущей подписанной пробы учитывается отдельно.
