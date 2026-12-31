# REPO_DIGEST — технический паспорт репозитория XGW

> **Срез:** локальный клон `C:\Users\user\Downloads\xgw`, ветка `main`, HEAD `30bff0adb238e87b833bdc267fc7cb5741235d5e` (2026-12-20), remote `https://github.com/1521572-lang/xgw.git`. На момент снятия снимка рабочее дерево чистое; сам этот файл создан после снятия снимка и является единственным новым неотслеживаемым файлом.  
> **Методика:** статическое чтение исходников, конфигурации, тестов и документации этого среза; Git-команды только на чтение. Живые сетевые/systemd/nftables-эксперименты не запускались. Машинный полный манифест всех 2123 отслеживаемых файлов — в [приложении A](#приложение-a-полный-манифест-отслеживаемых-git-файлов). Точные ссылки даны в формате `путь:начало-конец`; если не сказано иное, путь относителен корня репозитория.
>
> **Охват чтения.** Полностью и последовательно разобраны все собственные исходники `src/xgw` — 187 текстовых файлов, 76 746 строк. Также разобраны интерфейсы и встроенные приложения: `vpn_ui` (37 текстовых файлов, 7 936 строк), `android` (33 текстовых файла, 4 070), `packaging` (16, 1 131), `.github` (4, 270), корневые `pyproject.toml` и `config.example.toml`; просмотрены все 259 файлов `tests/` (100 692 строки; структура, тест-функции, фейки и полный реестр). Для `docs/` выполнен полный инвентарь 1 107 файлов (245 828 строк текста) и прочитаны ключевые ROADMAP/STATUS/NEXT_STEP/README/ASSUMPTIONS/ADR; исторические отчёты не перечитывались построчно. Сторонний `third_party/zapret2` (72 файла, 33 946 строк) проверен по манифесту/хэшам и списку файлов, не переписывался в отчёт построчно. Бинарные ассеты (PNG/SVG/APK/JAR/шрифты) не декодировались.

## 1. Паспорт проекта и сборка

### 1.1 Фактическое назначение (по коду)

XGW — это **не один бинарник-прокси, а система эксплуатации VPN-шлюза на Linux-хосте**: Python-демон от root управляет сетевым перехватом трафика LAN и самого хоста, подписками, двумя VPN-ядрами, обходом DPI, служебными проверками, локальной веб-панелью, Qt-клиентом, треем и API для Android-приложения.

- **Сетевой шлюз и перехват:** nftables-таблицы `ip xgw`/`ip6 xgw6` и независимый выходной барьер `inet xgw_guard`; policy routing и TPROXY/TUN; LAN DHCP через отдельный `dnsmasq`; правила для Docker-мостов, IPv6, Tailscale и FreePool (`src/xgw/net/nft.py`, `src/xgw/net/capture.py`, `src/xgw/net/iprule.py`, `src/xgw/net/dnsmasq.py`; сводка правил — `README.md:843-912`).
- **VPN-ядро:** основной Xray-core (генерируемый JSON, управление через CLI `xray api`, Unix-сокет API, метрики и, опционально, gRPC traffic RPC) и второе ядро sing-box для протоколов hysteria2/TUIC/AnyTLS/WireGuard/Shadowsocks и обходных профилей; поколения sing-box поднимаются/переключаются без общего простоя (`src/xgw/xraycore/`, `src/xgw/generator/`, `src/xgw/apply/`, `src/xgw/sbcore/`).
- **Данные подписок:** собственные парсеры share-link (`vless`, `vmess`, `trojan`, `ss`, `hysteria2`, `tuic`, `anytls`, `wireguard`), JSON-подписок sing-box и Xray; генерация Xray/sing-box JSON; проверка установленным ядром; применение изменений горячо через API либо перезапуском/окном рестарта (`src/xgw/parsers/`, `src/xgw/generator/`, `src/xgw/apply/applier.py`, `src/xgw/engine.py`).
- **Watchdog и автоматика:** демон в одном главном потоке собирает метрики/сквозные пробы/проверки провайдера и утечки, ведёт машину состояний `HEALTHY/DEGRADED/ALL_DEAD/WAN_DOWN/XRAY_DOWN/LEAK/RESERVE/PROBE_TARGET_UNREACHABLE`, сканирует запасные, меняет мёртвых, выбирает основной сервер и закрепляет его через API, ведёт рейтинг/приоритеты/ручной pin, бюджеты проверок и события (`src/xgw/daemon.py`, `src/xgw/watch/states.py`, `src/xgw/engine.py`, `src/xgw/apply/rotation.py`).
- **Управление обходом DPI/ТСПУ:** режимы zapret2 (выборочные HTTPS-домены через NFQUEUE и универсальный L3/L4-движок nfqws2), Flowseal-импорт, профили фрагментации ClientHello, телеметрия/эксперименты desync, кэш наблюдений и суточный монитор (`src/xgw/zapret2.py`, `src/xgw/nfqws2.py`, `src/xgw/desync/`, `third_party/zapret2/`).
- **Бесплатный пул:** альтернативный источник серверов из VPN Gate/VPNBook/публичных списков, пробы через Xray/sing-box/SSTP-туннель, admission/регионы/политики, трафик устройств, дневник и квоты — со статусом частично включённой/наблюдаемой подсистемы (`src/xgw/freepool/`, `src/xgw/config.py:179-214`, `src/xgw/freepool/traffic.py:203-237`).
- **Интерфейсы:** встроенная веб-панель на `127.0.0.1:8781` (`src/xgw/watch/panel.py`, `src/xgw/ui/`), readonly-страница статуса LAN на `:8780` (`src/xgw/watch/status_page.py`), локальный API Android на `127.0.0.1:8782` через Tailscale Funnel (`src/xgw/watch/appapi.py`, `src/xgw/phones.py`), встроенное Qt-окно на PyQt6 и Proton-совместимое окно `vpn_ui` (`src/xgw/gui/`, `vpn_ui/`), трей (`src/xgw/tray.py`, `src/xgw/trayapp.py`), Android-приложение с собственным VPN и пультом (`android/`).
- **Эксплуатация:** установщик/удаление с журналом и откатом, systemd-юниты, NetworkManager/sysctl/ufw/sleep, диагностика, экспорт обезличенных логов, обновление/откат ядер и поставка воспроизводимого Linux-архива с nfqws2 (`src/xgw/install.py`, `src/xgw/uninstall.py`, `packaging/`, `src/xgw/cores.py`, `src/xgw/diag.py`).

### 1.2 Языки, платформы, внешние зависимости

| Аспект | Факт и ссылка |
|---|---|
| Основной язык | Python `requires-python >= 3.11`, `pyproject.toml:5-12`; `from __future__ import annotations`, dataclass’ы, `tomllib`, `sqlite3`, `http.client`, `ssl`, `socket`, `threading`; в `src/xgw` 188 файлов (187 текстовых, 76 746 строк), ядро написано на stdlib-подмножестве (`src/xgw/fetch.py:1-6`, `pyproject.toml:12`). |
| Целевая ОС | **Ubuntu 24.04 LTS amd64** как рабочая платформа и цель поставки (`README.md:3-8`, `README.md:257-282`, `packaging/README.md:7-11`); в коде/тестах встречаются упоминания Ubuntu 26.04/Noble как исторических стендов. Linux-специфичны nftables, `ip`, `nmcli`, `systemctl`, `dnsmasq`, `/proc`, `/sys`, `/run`, Unix-сокеты. |
| Другие платформы | Windows: только 32 теста `PORTABLE_TESTS` (`tests/conftest.py:16-35`) и неотслеживаемый локальный `build/windows/` (117 файлов, 152,2 МБ) + `tools/pyembed`/`tools/xray*`; продуктовый Linux-код не предназначен для Windows. macOS не поддерживается. Android-приложение: `minSdk=30`, `targetSdk=36`, `compileSdk=36`, NDK `28.2.13676358`, Java 17, Gradle 9.6.1/AGP 9.3.1/Kotlin 2.2.10 (`android/app/build.gradle.kts:150-155`, `android/build.gradle.kts`, `android/gradle/wrapper/gradle-wrapper.properties`). |
| Обязательные системные программы | `nft`, `ip`, `nmcli`, `systemctl`, `dnsmasq` (пакет `dnsmasq-base`), Xray; для полного комплекта — `sstpc`/`pppd`/`sstp-pppd-plugin.so` и `/dev/ppp` для FreePool, `tailscale`, `ufw`, `ethtool`, `journalctl`, `loginctl`, `notify-send`, `pkexec`, `curl` в отдельных helper-сценариях (`src/xgw/net/cmd.py`, `src/xgw/freepool/backend.py:101-134`, `src/xgw/freepool/agent.py:364-377`, `src/xgw/install.py`). Внешние вызовы идут argv-списками; `shell=True`/`os.system` в `src/`, `vpn_ui/`, `android/` не найдены (статический скан всех 599 файлов этих групп). |
| Python-зависимости | Runtime `dependencies=[]` (`pyproject.toml:12`); extras: `dev=["pytest>=8","ruff>=0.6"]`, `xray-grpc=["grpcio>=1.86.1,<2","protobuf>=7.37,<8"]` (`pyproject.toml:14-16`). PyQt6 (`python3-pyqt6`, `python3-pyqt6.qtsvg`) — системные пакеты для GUI/трея, не pip-зависимости; `vpn_ui` импортирует PySide6 с откатом на PyQt6 (`vpn_ui/qt.py:1-26`), но боевой `xgw gui` принудительно ставит PyQt6 (`src/xgw/gui/app.py:247-269`, `src/xgw/install.py:1635`). Опциональный gRPC-путь трафика использует `grpcio`/`protobuf` (`src/xgw/xraycore/traffic_rpc.py`). |
| Зафиксированные версии ядер/движка | В **коде** `XRAY_VERSION="26.11.9"` и `SINGBOX_VERSION="1.14.7"` (`src/xgw/config.py:515-518`, `535-540`), `zapret2_bundle.VERSION="1.0.9"`, commit `7ed891086e276c9b749825d4d4b4e23180a593` (`src/xgw/zapret2_bundle.py:14-15`), Xray-архивы Android `26.11.9` (`android/app/build.gradle.kts:12-19`). В `README.md:264-274,775,2313` остались устаревшие 26.10.21/1.14.3/1.0.7 — это расхождение документации, а не кода. |
| Лицензия | Ядро MIT, Proton-ассеты GUI под GPLv3, «combined distribution subject to GNU GPL v3» (`pyproject.toml:11`); отдельного корневого `LICENSE` нет, тексты — `vpn_ui/assets/LICENSE.txt`, `vpn_ui/assets/NOTICE.md`, `src/xgw/ui/zapret2.LICENSE.txt`. |
| Прочее | JavaScript/CSS/HTML без фреймворка для панели и Android WebView; Kotlin/Java + JNI C (`xgwrun.c`) для Android; shell; встроенный язык nftables, Lua-скрипты zapret2; protobuf-парсинг geoip.dat в `src/xgw/geodat.py`. |

### 1.3 Сборка, артефакты, запуск

- **Python-пакет:** setuptools (`setuptools>=68`, backend `setuptools.build_meta`), имя `xgw`, версия `0.2.0`; точка входа `xgw = xgw.cli:main` (`pyproject.toml:1-26`, `src/xgw/__init__.py:3`, `src/xgw/cli.py:45-435`). `include-package-data=false`, package-data: `src/xgw/py.typed`, `src/xgw/ui/*`, `src/xgw/gui/proton-files.txt`, `vpn_ui` README/assets (`pyproject.toml:21-32`). CLI также запускается `python -m xgw` (`src/xgw/__main__.py:1-4`).
- **Установка в систему:** `packaging/install.sh:1-10` только выставляет `PYTHONPATH=.../src` и запускает `python3 -P -m xgw install "$@"`; основная логика — `src/xgw/install.py` (`xgw install [--yes] [--force]`, `src/xgw/cli.py:1195-1243`), удаление — `src/xgw/uninstall.py` (`xgw uninstall [--yes] [--purge]`, `src/xgw/cli.py:1246-1260`). Установщик ставит apt-пакеты, создаёт пользователей/файлы, systemd-юниты, NetworkManager/dnsmasq/sysctl/ufw, запускает первичную сборку (`README.md:284-360`).
- **Linux-релиз:** `python3 packaging/build_release.py --output dist` (только Linux, Ubuntu 24.04 amd64; `packaging/README.md:7-18`). Требуются `make`, gcc, pkg-config, `liblua5.4-dev`, `libnetfilter-queue-dev`, `libnfnetlink-dev`, `libmnl-dev`, `libcap-dev`, `zlib1g-dev`. Собирает nfqws2 1.0.9 из 70 закреплённых SHA-256 файлов `third_party/zapret2` с `LUA_JIT=0 LUA_VER=5.4`, нормализует tar/gzip/права/время, пишет `bundle.json`, проверяет manifest, упаковывает `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` + `.sha256`, атомарно публикует пару (`packaging/build_release.py:1-292`, `packaging/README.md:13-51`).
- **Выходные артефакты:** Linux-архив с Python-кодом XGW, `vpn_ui` (431 файл по `src/xgw/gui/proton-files.txt`), nfqws2/Lua/лицензиями и полным `third_party/zapret2` (72 файла); тесты, `docs`, `android`, `tools` в поставку не входят (`packaging/release-files.txt:1-209`, `packaging/build_release.py:97-131`). SHA-256 и опциональная SLSA-аттестация GitHub (`actions/attest`) в `.github/workflows/linux-release-provenance.yml:1-153`; публикации GitHub Release и подписи файла как отдельного артефакта нет.
- **Android-сборка:** Gradle (`android/gradlew`, `android/app/build.gradle.kts`): Xray-архивы `arm64-v8a` и `x86_64` с pinned SHA-256 распаковываются в `libxray.so` + geo-файлы; release только `arm64-v8a`; release-подпись обязательна через env `XGW_ANDROID_*`, проверка SHA-256 сертификата, `--no-configuration-cache`; default `versionName=0.1.18`, `versionCode=8` (`android/app/build.gradle.kts:12-182,217`, `android/RELEASE-SIGNING.md`). В `android/apk/XGW-android-8.apk` лежит исторический APK, подписанный **debug-сертификатом** (`CN=Android Debug`), см. `android/RELEASE-SIGNING.md:48-66`.
- **Тестовая сборка/запуск:** `pytest` через `tests/run_unit_ci.sh`; dev-инструменты `ruff`; стенды `tests/stand/` (root/netns/systemd-nspawn, вне CI); `python3 -m xgw.desync.client --help` — локальный CLI desync (`README.md:2303-2311`). Каталоги `build/` (локальные 117 файлов 152,2 МБ), `tools/` (51 файл 158,8 МБ), `.venv/`, `.pytest_cache/`, `.ruff_cache/`, `__pycache__/` игнорируются `.gitignore:1-10`; `tools/` не содержит `.py/.sh` — только `e2e-config.json/.toml`, обёртки Xray и вендорные `pyembed`/`xray`/`xray-26.10.10`.
- **Запуск в бою:** `sudo ufw …` нет; демон — `xgw run` (юнит `xgw.service`, `ExecStart=/usr/local/bin/xgw run`), Xray — `xgw-xray.service`, sing-box — `xgw-singbox.service`, сеть — `xgw-net.service`, DHCP — `xgw-dhcp.service`, обновление ядер — `xgw-core.service`, агенты пула — `xgw-fp@.service`, read-only IPC — `xgw-panel-read.service/.socket` (`packaging/xgw*.service`, `packaging/xgw-panel-read.*`, разбор параметров — §5).

## 2. Полный реестр файлов проекта

### 2.0. Сводка инвентаризации

- **Отслеживается Git:** 2 123 файла; из них **1 724 текстовых** (481 893 строки) и **399 бинарных** (20 778 173 байт). Полный построчный манифест всех 2 123 путей — [приложение A](#приложение-a-полный-манифест-отслеживаемых-git-файлов).
- **Не отслеживается и игнорируется** (`.gitignore:1-10`): `.venv/` (1 865 файлов, 49,6 МБ), `build/windows/` (117 файлов, 152,2 МБ, локальная Windows-сборка/бинарь), `tools/` (51 файл, 158,8 МБ: `pyembed`, два комплекта Xray, два e2e-конфига, `.py/.sh` нет), `.pytest_cache/`, `.ruff_cache/`, `__pycache__/`. В репозиторий они не входят и ниже не считаются исходниками; их наличие зафиксировано как локальные артефакты разработческой машины.
- **Собственный исходный код и конфигурация (таблица 2.1):** 277 текстовых файлов в `src/`, `vpn_ui/`, `android/`, `packaging/`, `.github/` (включая встроенные JS/CSS/HTML, systemd-юниты, Gradle, манифесты, лицензии/ресурсы, кроме бинарных ассетов). Таблица содержит **каждый** такой файл с числом строк, ролью и ключевыми символами; диапазоны в последнем столбце — номера строк внутри этого файла.
- **Тестовая обвязка (таблица 2.2):** все 259 файлов `tests/` (100 692 строки), включая фикстуры, стенды и JS-тесты; число тестовых функций посчитано по AST (`test_*` верхнего уровня).
- **Документация (`docs/`):** 1 107 файлов (1 105 текстовых + 2 изображения), 245 828 строк текста, 17,36 МБ: корень — 438 файлов (183 `TEST-PLAN-*`, 220 `TEST-REPORT-*`, 19 `REVIEW-*`, 4 `ADR-*`, 12 тематических), `docs/handoff/` — 288, `docs/helpers/` — 192 (166 `.py`, 17 `.sh`, 2 `.json`, 1 `.lua`, 1 `.patch`, 1 `.js`; 89 модулей импортируются тестами), `docs/reports/` — 182, `docs/plans/` — 6, `docs/archive/INDEX.md` — 1. Полный перечень и строки — в приложении A (там же 2 бинарных `docs/panel.jpg` и `docs/handoff/images/gui-home-dark.png`). Ключевые документы: `README.md` (2 317), `ASSUMPTIONS.md` (6 821), `AUDIT_INDEX.md` (142), `VPN_IMPROVEMENT_PLAN.md` (847), `ANDROID_APP_PLAN.md` (180), `TAILSCALE_MINIAPP_PLAN.md` (362), `docs/plans/ROADMAP.md` (1 430), `STATUS-INDEX.md` (1 070), `docs/handoff/NEXT_STEP.md` (1 263).
- **Сторонний код (`third_party/zapret2/`):** 72 текстовых файла, 33 946 строк: `nfq2/` (C-исходники/заголовки nfqws2), `lua/zapret-{antidpi,auto,lib}.lua`, `docs/LICENSE.txt`, `README.xgw.md`, `UPSTREAM.json` (70 закреплённых файлов, commit `7ed891086e276c9b749825d4d4b4d4e23180a593`, версия 1.0.9, `source_date_epoch=1797168838`). В таблицу 2.1 не включён как сторонний; его происхождение/хэши проверяются `packaging/build_release.py` и workflow `zapret2-source.yml`.

### 2.1. Исполняемый код, ресурсы, скрипты сборки и конфигурация

| Путь | Строк | Роль | Ключевые типы / функции / точки входа |
|---|---:|---|---|
| `.github/workflows/linux-release-provenance.yml` | 153 | CI: две сборки Linux-архива, сравнение и SLSA-аттестация GitHub | — |
| `.github/workflows/singbox-provenance.yml` | 39 | CI: проверка GitHub attestations бинарника sing-box (amd64/arm64) | — |
| `.github/workflows/unit.yml` | 41 | CI: unit+Qt на Ubuntu 24.04, coverage/JUnit-артефакты | — |
| `.github/workflows/zapret2-source.yml` | 37 | CI: сверка закреплённого тега/коммита/блобов исходников bol-van/zapret2 | — |
| `android/.gitignore` | 6 | Игнор локальных Android/Gradle-артефактов | — |
| `android/RELEASE-SIGNING.md` | 68 | Инструкция подписи Android-релиза | — |
| `android/app/build.gradle.kts` | 218 | Gradle-сборка Android-приложения | 33: private fun archiveFile(name: String) = File(root.get(), "$name/$name.zip") |
| `android/app/src/debug/res/values/strings.xml` | 4 | Android debug-строки | — |
| `android/app/src/debug/res/xml/network_security_config.xml` | 13 | Сетевые разрешения Android (debug) | — |
| `android/app/src/main/AndroidManifest.xml` | 56 | Манифест Android: VPN-сервис, разрешения, компоненты | — |
| `android/app/src/main/assets/app.css` | 345 | Android WebView UI: стили | — |
| `android/app/src/main/assets/app.js` | 1397 | Android WebView UI: JS-мост и экраны | 9: const POLL_MS = 6000; // API шлюза принимает до 60 запросов в минуту с телефона; 10: const STALE_S = 90;; 11: const VPN_MS = 1500; // состояние VPN телефона — из самого приложения, без сети; 12: const FRESH_MS = 3600 * 1000; // список серверов старше часа — обновить при открытии; 13: const RETRY_MS = 60 * 1000; // список старого вида при включённом VPN — пробовать раз в ми; 14: const MANUAL = "manual";; 15: const RECORD_SECONDS = 300; // запись трафика устройства — 5 минут, остановить можно раньш; 18: const STATES = {; 28: const VERDICTS = {; 36: const SKIPS = {; 43: const KINDS = {; 55: const ICONS = { |
| `android/app/src/main/assets/index.html` | 224 | Android WebView UI: разметка | — |
| `android/app/src/main/cpp/CMakeLists.txt` | 6 | Сборка нативного JNI-модуля | — |
| `android/app/src/main/cpp/xgwrun.c` | 132 | JNI/нативный запуск xray-процесса (C) | 82: struct rlimit limit; |
| `android/app/src/main/java/net/xgw/android/Gateway.kt` | 193 | Android HTTP-клиент к Funnel API: HMAC-подпись, TLS, разбор ответов | 26: class LinkError(message: String) : Exception(message); 79: class Reply(val status: Int, val body: String, val error: String = ""); 81: class Gateway(private val url: String) {; 125: private fun send(method: String, path: String, body: ByteArray, headers: Map<String, Strin; 142: private fun remember(reply: Reply, how: String) {; 146: private fun attempt(proxy: Proxy?, method: String, path: String, body: ByteArray, headers:; 182: private fun noteDate(header: String?) { |
| `android/app/src/main/java/net/xgw/android/Keys.kt` | 61 | Android Keystore: генерация/хранение HMAC-ключа, SharedPreferences | 16: class Keys(context: Context) {; 26: private fun store(): KeyStore = KeyStore.getInstance(PROVIDER).apply { load(null) } |
| `android/app/src/main/java/net/xgw/android/MainActivity.kt` | 406 | Android Activity + WebView + @JavascriptInterface Bridge (call/pair/download/vpn/paste) | 39: class MainActivity : Activity() {; 133: private fun back() {; 139: private fun lightBars() {; 145: private fun takeLink(intent: Intent?) {; 150: private fun deviceName(): String =; 155: private fun startVpn(id: Int) {; 161: private fun askVpn(id: Int) {; 173: private fun shouldAskNotes(): Boolean {; 180: private fun notesAllowed(): Boolean = Build.VERSION.SDK_INT < 33 \|\|; 194: private fun fetchConfig(): JSONObject {; 211: private fun saveRecord(name: String): JSONObject {; 238: private fun done(id: Int, result: JSONObject) { |
| `android/app/src/main/java/net/xgw/android/Native.kt` | 17 | Android JNI-обёртка Native.start/waitFor/stop | 4: object Native { |
| `android/app/src/main/java/net/xgw/android/PhoneXray.kt` | 118 | Android-ядро Xray: конфиг, geo, run -test, запуск VPN-процесса | 14: class PhoneXray(private val context: Context) {; 82: private fun hasPult(text: String): Boolean {; 88: private fun test(file: File): String { |
| `android/app/src/main/java/net/xgw/android/XgwVpn.kt` | 255 | Android VpnService: TUN fd 3, жизненный цикл Xray, уведомления, рестарты | 24: class XgwVpn : VpnService() {; 53: private fun mark(value: String, text: String = "") {; 119: private fun establish(): String {; 136: private fun loop() {; 173: private fun reload() {; 180: private fun fail(text: String) {; 184: private fun shutdown(value: String, text: String) {; 207: private fun screen(): PendingIntent = PendingIntent.getActivity(; 211: private fun channel(): NotificationManager {; 221: private fun note(text: String, ongoing: Boolean): Notification {; 238: private fun foreground(text: String) {; 242: private fun notifyOn() { |
| `android/app/src/main/res/drawable/ic_launcher_background.xml` | 4 | Android drawable: фон адаптивной иконки | — |
| `android/app/src/main/res/drawable/ic_launcher_foreground.xml` | 16 | Android drawable: передний план иконки | — |
| `android/app/src/main/res/drawable/ic_vpn.xml` | 11 | Android drawable: иконка VPN-уведомления | — |
| `android/app/src/main/res/mipmap-anydpi/ic_launcher.xml` | 6 | Android adaptive icon launcher | — |
| `android/app/src/main/res/values-night/themes.xml` | 10 | Android ночная тема | — |
| `android/app/src/main/res/values/strings.xml` | 4 | Android строковые ресурсы | — |
| `android/app/src/main/res/values/themes.xml` | 10 | Android светлая тема | — |
| `android/app/src/main/res/xml/data_extraction_rules.xml` | 15 | Android правила backup/data extraction (исключения) | — |
| `android/app/src/main/res/xml/network_security_config.xml` | 10 | Сетевые разрешения Android (release) | — |
| `android/build.gradle.kts` | 18 | Корневая Gradle-конфигурация | — |
| `android/gradle.properties` | 6 | Gradle properties | — |
| `android/gradle/wrapper/gradle-wrapper.properties` | 5 | Gradle wrapper: distributionUrl 9.6.1 (без sha256) | — |
| `android/gradlew` | 248 | Gradle wrapper (sh) | — |
| `android/gradlew.bat` | 82 | Gradle wrapper (bat) | — |
| `android/settings.gradle.kts` | 2 | Gradle settings | — |
| `android/verify_apk_update.py` | 104 | Проверка подписи/обновляемости APK | class Apk (21–24); _read() (27–35); inspect() (38–62); main() (65–100) |
| `packaging/README.md` | 97 | Документация сборки/установки релиза | — |
| `packaging/build_release.py` | 292 | Сборка воспроизводимого Linux-архива и вложенных комплектов | run() (33–34); source_file() (37–45); read_upstream() (48–53); verify_upstream_sources() (56–94); stage_sources() (97–131); compile_bundle() (134–190); archive_metadata() (193–197); write_archive() (200–206); check_archive_runtime() (209–235); publish_archive() (238–260); build() (263–275) |
| `packaging/install.sh` | 10 | Точка входа установщика: PYTHONPATH + python3 -m xgw install | — |
| `packaging/panel-read-hardening.conf` | 22 |  hardening-конфиг отдельного read-only прокси | — |
| `packaging/release-files.txt` | 209 | Закрытый список файлов Linux-релиза | — |
| `packaging/verify_release.py` | 73 | Проверка релизного архива | verify() (18–46); main() (49–69) |
| `packaging/xgw-core-recover@.service` | 21 | systemd-юнит/шаблон: xgw-core-recover@.service | — |
| `packaging/xgw-core.service` | 28 | systemd-юнит/шаблон: xgw-core.service | — |
| `packaging/xgw-dhcp.service` | 52 | systemd-юнит/шаблон: xgw-dhcp.service | — |
| `packaging/xgw-fp@.service` | 55 | systemd-юнит/шаблон: xgw-fp@.service | — |
| `packaging/xgw-net.service` | 57 | systemd-юнит/шаблон: xgw-net.service | — |
| `packaging/xgw-panel-read.service` | 33 | systemd-юнит/шаблон: xgw-panel-read.service | — |
| `packaging/xgw-panel-read.socket` | 10 | systemd-юнит/шаблон: xgw-panel-read.socket | — |
| `packaging/xgw-singbox.service` | 53 | systemd-юнит/шаблон: xgw-singbox.service | — |
| `packaging/xgw-xray.service` | 59 | systemd-юнит/шаблон: xgw-xray.service | — |
| `packaging/xgw.service` | 60 | systemd-юнит/шаблон: xgw.service | — |
| `src/xgw/__init__.py` | 3 | XGW — шлюз на Xray-core для Ubuntu 24.04 LTS с автопереключением VPN-серверов. | — |
| `src/xgw/__main__.py` | 4 | python -m xgw → xgw.cli.main | — |
| `src/xgw/actions.py` | 601 | Действия, общие для команд CLI и панели управления. | class Outcome (34–43; методов 1); root_problem() (46–52); open_store() (56–61); scope() (64–68); enable() (74–116); enable_checked() (119–128); disable() (131–143); apply_network() (149–180); _rollback_dhcp() (183–194); pin() (200–256); unpin() (259–275); class _PoolAdmissionRequired (295–296); set_pool_mode() (299–355); set_pool_background() (358–367); request_pool_refresh() (370–387); request_pool_test() (390–419); … |
| `src/xgw/apply/__init__.py` | 1 | Пакет применения изменений к работающему Xray. | — |
| `src/xgw/apply/applier.py` | 407 | Применение нового конфига Xray без разрыва соединений (раздел 6.7). | class ApplySource (56–66); class ApplyOutcome (70–74); in_restart_window() (77–91); class Applier (94–407; методов 18) |
| `src/xgw/apply/rotation.py` | 219 | Замена «мёртвых» участников балансировщика запасными (раздел 6.7). | class RotationDecision (45–60); diversity() (63–67); diversity_text() (70–81); class Rotation (85–87); plan_rotation() (90–167); class PendingPromotion (171–186; методов 1); plan_promotion() (189–209); preferred_members() (212–219) |
| `src/xgw/apply/singbox.py` | 320 | Применение конфига sing-box и слежение за ним (generator/singbox.py). | class SingboxService (47–51; методов 1); class SystemdSingboxService (54–59; методов 2); class PidfileSingboxService (62–69; методов 1); make_service() (72–81); class SingboxOutcome (85–88); class SingboxCore (94–312; методов 14); _listening() (315–320) |
| `src/xgw/apply/singbox_generation.py` | 604 | Подготовка sing-box в фоне, затем API-переключение в шаге; максимум два процесса. | digest() (23–24); class Prepared (28–37); _by_tag() (43–44); changed_parts() (47–66); _paths() (69–76); changed_fields() (79–92); served() (95–102); composition() (108–140); describe_composition() (143–150); resume_needed() (153–155); needed() (158–162); available() (165–168); remap() (171–196); class BridgeCheck (205–211; методов 1); _carries_traffic() (214–217); _has_wireguard() (220–223); … |
| `src/xgw/apply/singbox_probe.py` | 197 | Bounded HTTPS verification through an existing sing-box listener. | _direct_inbound() (19–40); _xray_inbound() (43–74); _downlink() (77–83); _bridge_problem() (86–92); probe() (95–197) |
| `src/xgw/apply/singbox_process.py` | 312 | Два процесса sing-box; transient units исчезают при reboot, обычный unit читает current. | owner_start() (23–24); unit() (27–30); state_path() (33–34); marker_path() (37–38); read() (41–50); write() (53–54); resume_requested() (57–58); config_path() (61–63); config_write() (66–70); start() (73–113); main_pid() (120–126); generation_run() (129–139); identity() (142–183); ports() (186–187); stop() (190–191); stopped() (194–200); … |
| `src/xgw/cli.py` | 1738 | CLI xgw. | main() (45–435); _fail() (438–440); _require_xray() (443–447); _cmd_singbox() (453–517); _cmd_generate() (520–559); _cmd_apply() (562–600); _sync_network() (603–614); _store() (618–623); _active_pin() (626–632); _restore_pin() (635–648); _daemon_down() (657–669); _snapshot() (672–721); _cmd_status() (724–735); _cmd_probe() (741–784); _emit() (790–800); _cmd_pin() (803–804); … |
| `src/xgw/config.py` | 1599 | Чтение /etc/xgw/config.toml (tomllib). У всех полей есть значения по | class ConfigError (19–20); class Network (70–102; методов 2); class Capture (106–141; методов 2); class TailscaleConf (145–154); class TrayConf (158–161); class FreePoolConf (179–214); class Subscription (218–227); class Manual (231–232); class Filters (236–248); class Probe (252–266); class Speed (286–340); class Fragment (344–371); class Routing (375–393); class Zapret2 (397–431; методов 2); class Media (435–456); class Dns (492–512; методов 2); … |
| `src/xgw/cores.py` | 1364 | Обновление ядер Xray и sing-box из панели: проверка выпусков на GitHub, обновление с | class JobError (71–72); class ReleaseCheckBusy (75–76); class CoreUpdateBusy (79–80); version_text() (86–87); parse() (90–97); baseline() (100–102); core_dir() (105–106); core_bin() (109–110); prev_dir() (113–116); _pending_update() (119–121); pending_updates() (124–125); boot_unit() (128–129); read_version() (132–137); _read() (143–144); load_state() (147–148); save_state() (151–152); … |
| `src/xgw/cost.py` | 127 | Стоимость серверов: безлимитные и лимитированные подписки, множители расхода. | class Klass (35–39); _compile_multiplier() (43–44); multiplier() (47–60); limited_sources() (63–70); cost_of() (73–78); costs() (81–92); klass() (95–97); best() (100–105); label() (108–111); describe() (114–116); class_name() (119–127) |
| `src/xgw/daemon.py` | 8402 | Демон XGW (xgw.service): watchdog, подписки, сканы запасных, замена участников. | class ProfileTrial (324–336); class ProfileWish (340–349); _transport() (355–364); _ipv4() (367–371); _over_tcp() (374–385); _server_text() (388–392); _keep_text() (395–409); _fail_text() (412–424); checks_interval() (427–429); jitter() (432–434); stranded_action() (437–443); stranded_note() (446–456); class Lifecycle (459–467); class _PoolCancel (476–485; методов 2); class _FetchCancel (488–506; методов 3); class _Fetch (510–522); … |
| `src/xgw/desktop.py` | 134 | Рабочий стол Ubuntu: браузер и уведомления в сеансе человека, когда XGW работает | class DesktopError (32–33); class User (37–39); is_root() (42–43); invoking_user() (46–58); _target() (61–62); session_vars() (65–76); graphical() (79–82); _run_as() (85–90); open_url() (93–101); notify() (104–115); as_admin() (118–134) |
| `src/xgw/desync/__init__.py` | 1 | Portable contracts for XGW's packet processing; no OS actions on import. | — |
| `src/xgw/desync/cache.py` | 259 | Persist verified direct playback observations for T07/T08 shadow decisions. | _timestamp() (29–30); validate_measurement() (33–44); validate_rows() (47–62); _read() (65–71); read_history() (74–76); read_exclusions() (79–88); _clean_orphans() (91–94); update_exclusions() (97–111); _recent() (114–115); _window() (118–127); build() (130–140); lookup() (143–169); compare() (172–204); main() (207–255) |
| `src/xgw/desync/client.py` | 562 | Local authenticated control and bounded acceptance monitoring; never opens a WAN port. | class _HTTPFailure (29–32; методов 1); class _MonitorAdmissionError (35–36); class Client (39–71; методов 2); _observed_cdn_deadline() (74–84); observation() (87–132); _monitor_sample() (135–139); _require_selective_sample() (142–155); monitor() (158–186); analyze() (189–255); matrix_report() (258–347); _matrix_outcome() (350–377); _prefix_score() (380–401); matrix_replay() (404–461); main() (464–557) |
| `src/xgw/desync/event_socket.py` | 283 | Local, read-only cursor protocol for the zapret2 worker journal. | event_details() (43–50); _integer() (53–54); _epoch() (57–58); parse_request() (61–70); _response() (73–74); _valid_event() (77–100); cursor_response() (103–131); read_status() (134–142); _set_deadline() (145–149); _read_frame() (152–164); _handle() (167–189); _dispatch() (192–217); serve() (220–237); request() (240–249); main() (252–279) |
| `src/xgw/desync/experiment.py` | 416 | Bounded, opt-in media experiments; never changes routes, workers or policy. | digest() (43–45); validate_spec() (48–71); contexts() (74–81); context_keys() (84–92); curl_config() (95–113); classify() (116–162); analyze_early_pauses() (165–218); private_path() (221–226); sample_curl() (229–261); run_probe() (264–302); select_candidates() (305–338); main() (341–412) |
| `src/xgw/desync/flowseal.py` | 233 | Import a reviewed Flowseal configuration into a private nfqws2 test plan. | load_catalog() (36–50); _verified_asset() (53–69); valid_exclusions() (72–79); valid_live_scope() (82–87); _profile_plan() (90–118); _arguments() (121–127); live_arguments() (130–153); prepare() (156–200); main() (203–229) |
| `src/xgw/desync/h05.py` | 54 | The matched static/clone pair for the pinned zapret2 Lua runtime. | arguments() (50–54) |
| `src/xgw/desync/jobs.py` | 364 | Bounded policy trials through the existing controller, with durable CAS rollback. | class Conflict (27–28); class Cancelled (31–32); class AdmissionBlocked (35–36); class TrialTimeout (39–42; методов 1); class Jobs (45–364; методов 15) |
| `src/xgw/desync/lan_control.py` | 118 | Attribute one ordinary HTTPS request from a LAN client to XGW's TPROXY route. | _lan_address() (20–26); _client_route() (29–44); analyze() (47–66); _read() (69–75); main() (78–114) |
| `src/xgw/desync/monitor_budget.py` | 83 | Conservative accounting evidence from the bounded observation journal. | _snapshot() (14–29); _comparable() (32–36); budget_summary() (39–83) |
| `src/xgw/desync/monitor_expiry.py` | 59 | Visibility of signed CDN deadline crossings in status samples. | valid_cdn_deadline() (10–11); cdn_expiry_summary() (14–59) |
| `src/xgw/desync/monitor_policy.py` | 63 | Observe applied policy boundaries without recording their contents or actor. | policy_label() (8–12); policy_changes() (15–63) |
| `src/xgw/desync/monitor_probes.py` | 106 | Aggregate the probe evidence actually seen by the status sampler. | matched_policy() (10–14); _timestamp() (17–18); exact_range_verified() (21–24); _probe_outcome() (27–31); _vpn_records() (34–55); vpn_probe_attempts() (58–63); _record() (66–72); probe_summary() (75–106) |
| `src/xgw/desync/monitor_queue.py` | 113 | Summarize kernel queue depths and loss counters from monitor observations. | queue_strategy() (11–23); _delivery_summary() (26–28); queue_losses() (31–113) |
| `src/xgw/desync/monitor_recovery.py` | 65 | Count observable returns to an active Selected route from monitor samples. | valid_status_time() (11–12); _retry_stage() (15–20); recovery_summary() (23–65) |
| `src/xgw/desync/preflight.py` | 130 | Check nfqws2 files and Lua before either XGW worker takes the queue. | trusted_file() (36–48); _digest() (51–53); _managed() (56–57); _verify_managed_binary() (60–83); prepare() (86–119); check() (122–130) |
| `src/xgw/desync/route_evidence.py` | 228 | Read per-outbound Xray byte counters for controlled gateway experiments. | class EvidenceError (25–40; методов 2); _unique_object() (43–49); _semantic_hash() (52–54); _config_identity() (57–62); _section_hashes() (65–69); _changed_sections() (72–77); counters() (80–99); deltas() (102–143); _xray_epoch() (146–154); _read_config() (157–162); snapshot() (165–187); _read_snapshot() (190–196); main() (199–224) |
| `src/xgw/desync/schema.py` | 281 | Versioned, lossless policy migration. Parsing never activates a route or worker. | class PolicyError (68–69); _require() (72–74); valid_youtube_domains() (77–78); valid_youtube_cdn_host() (81–82); persistent_youtube_probe() (85–91); youtube_cdn_expiry() (94–108); valid_youtube_transport() (111–128); validate_patch() (131–175); migrate() (178–211); validate_policy() (214–217); flatten() (220–222); resolve() (225–235); project() (238–275); fingerprint() (278–281) |
| `src/xgw/desync/shadow.py` | 190 | T07 playback watchdog over recorded browser telemetry. | _number() (23–24); load_samples() (27–31); parse_samples() (34–47); _context() (50–55); _state() (58–93); _pending() (96–107); evaluate() (110–171); main() (174–186) |
| `src/xgw/desync/tournament.py` | 215 | Plan and replay the T09 six-cell YouTube strategy experiment. | validate_observation() (36–45); validate_ledger() (48–77); next_trial() (80–95); _score() (98–105); _replay() (108–127); _compare() (130–139); summarize() (142–153); _load() (156–162); _record() (165–170); main() (173–211) |
| `src/xgw/desync/vpn_access.py` | 104 | Attribute a bounded TCP session to one accepted Xray connection. | class Connection (17–24); _journal_rows() (27–33); match() (36–89); routes() (92–104) |
| `src/xgw/desync/vpn_control.py` | 201 | Check fresh HTTPS sessions on the already-applied VPN configuration. | class _Target (28–32); _targets() (35–75); _availability() (78–91); _exit_address() (94–102); _probe() (105–121); _counter_activity() (124–130); observe() (133–177); main() (180–197) |
| `src/xgw/desync/worker.py` | 391 | One NFQUEUE worker slot shared by XGW's two runtime adapters. | class Lease (40–43); class QueueOwner (47–50); class WorkerSlot (53–211; методов 11); runtime_stalled() (214–216); policy_revision() (219–223); read_fault() (226–247); current_queue_counters() (250–278); monitor_queue_sample() (281–297); startup_duration() (300–319); occupied() (322–328); require_stopped() (331–334); _proc_uint32() (337–342); _queue_owner() (345–353); owner_sample() (356–387); verify_owner() (390–391) |
| `src/xgw/diag.py` | 1855 | `xgw diag` — проверки машины с вердиктом OK, WARN или FAIL и советом (раздел 6.9). | class Check (64–68); render() (71–80); can_bind() (83–91); class Diag (94–1791; методов 53); _ago_text() (1794–1798); _local_url() (1802–1811); _first_line() (1813–1815); _user_exists() (1818–1827); _chrony_uses_nts() (1830–1845); _domain_to_resolve() (1848–1855) |
| `src/xgw/engine.py` | 1422 | Общий конвейер XGW: подписки → узлы → конфиг Xray → применение. | class EngineError (63–64); class Inventory (68–77); class SingboxChange (81–87); class Assembly (91–103); bypass_mark() (106–115); healthy_http_in() (118–125); has_sources() (128–130); sources_key() (133–139); singbox_available() (142–144); inventory_file() (147–148); save_inventory() (151–186); _read_inventory_rows() (189–193); _read_inventory_cached() (197–199); _inventory_rows() (202–211); load_inventory() (214–216); _inventory_core() (219–231); … |
| `src/xgw/fetch.py` | 1127 | HTTP- и DoH-клиент XGW на сокетах с SO_MARK. | _ca_bundle_stamp() (53–63); default_tls_context() (66–79); encrypted() (99–101); is_bogon() (104–110); disallowed_address() (113–127); resolver_order() (130–138); resolver_failed() (141–144); resolver_answered() (147–149); class FetchError (152–153); class Cancelled (156–157); wait_io() (160–179); wait_connect() (182–208); class ProxyError (211–216; методов 1); class ProxyConnectTimeout (219–220); class ResolveError (223–224); class NoSuchDomain (227–232); … |
| `src/xgw/freepool/__init__.py` | 19 | Бесплатный пул (Free Pool): альтернативный режим работы XGW — бесплатные серверы VPN вместо | — |
| `src/xgw/freepool/agent.py` | 1165 | Агент бесплатного сервера SSTP (веха М2в; до неё — OpenVPN, М2а): процесс службы | class AgentError (187–192; методов 1); class Manifest (196–209); peer_address() (212–221); host_address() (224–225); inner_address() (228–229); host_link() (232–233); inner_link() (236–237); run_dir() (240–241); manifest_path() (244–245); state_path() (248–249); load_manifest() (252–301); guard_rules() (304–355); ppp_options() (358–361); sstpc_argv() (364–377); socks_config() (380–405); parse_addr() (408–414); … |
| `src/xgw/freepool/backend.py` | 340 | Туннельный бэкенд бесплатного пула со стороны демона (веха М2а; с М2в туннель — SSTP вместо | class BackendError (53–58; методов 1); class Lease (62–80; методов 2); peers_file() (83–84); peer_elements() (87–98); unavailable() (101–134); _getpwnam() (137–140); class Backend (143–340; методов 13) |
| `src/xgw/freepool/diary_collect.py` | 78 | Stream read-only snapshots of the FreePool diary and route as JSON Lines. | _row() (21–34); collect() (37–56); main() (59–74) |
| `src/xgw/freepool/diary_window.py` | 182 | Summarize saved M3 diary snapshots and check observation coverage. | _number() (23–24); _snapshot() (27–49); _has_complete_speed() (52–57); _accumulate() (60–82); summarize() (85–161); main() (164–178) |
| `src/xgw/freepool/models.py` | 105 | Модели бесплатного пула (ТЗ R07–R08, R19): вариант сервера и итог опроса источника. | class Status (19–29); class Access (32–35); class Backend (38–43); class Variant (47–90; методов 3); class ProviderResult (94–105) |
| `src/xgw/freepool/pool.py` | 1036 | Бесплатный пул в режиме наблюдения (веха М1): сбор каталогов через несущий канал, проверки | _regular_check_at() (63–73); _geo_record() (76–98); class PoolError (101–102); _due() (105–106); _listed() (109–111); _recovery() (114–124); class _ExplorationCancel (127–136; методов 2); class FreePool (139–830; методов 35); source_rows() (833–864); sources() (867–877); server_rows() (880–927); render_sources() (945–968); _quota_text() (971–976); render() (979–1032); run_dir() (1035–1036) |
| `src/xgw/freepool/probe.py` | 439 | Проверки бесплатного пула в режиме наблюдения (веха М1): рабочий Xray и трафик не меняются. | class Outcome (63–85); class _Port (89–91); _free_port() (94–97); _server_names() (100–107); server_hosts() (110–142); _probe() (145–171); _trace_evidence() (174–188); _run_probe() (191–232); _core_tail() (235–243); _can_report_certificate_time() (246–249); _with_certificate_time() (252–257); _certificate_failure() (260–263); core_failure() (266–268); check_xray() (271–302); singbox_config() (305–334); check_singbox() (337–350); … |
| `src/xgw/freepool/providers.py` | 497 | Разбор ответов источников бесплатного пула (ТЗ §3, R07–R09). Здесь — только чистые функции | _host() (93–95); _ipv4() (98–100); _cell_lines() (106–111); _number() (114–117); _sstp_endpoint() (120–136); parse_vpngate() (139–206); _flight() (212–221); parse_vpnbook_outline() (224–262); flag_country() (268–274); _clean_name() (277–280); _list_text() (283–294); _ss2022_key_ok() (317–324); xray_problem() (327–386); _list_variant() (389–426); parse_link_list() (429–497) |
| `src/xgw/freepool/regions.py` | 51 | Группы стран бесплатного пула (ТЗ R14): EU — страны Евросоюза, US — только США, ASIA — Азия | regions_of() (40–43); allowed() (46–51) |
| `src/xgw/freepool/selection.py` | 51 | Политика выбора активного выхода балансировщика FreePool. | class ExitChoice (9–12); choose_exit() (15–51) |
| `src/xgw/freepool/stats.py` | 338 | Дневник бесплатного пула (веха М3, сутки наблюдения): сколько времени трафик шёл через пул и | day_of() (59–60); load() (63–74); class Diary (77–146; методов 7); report() (149–152); _report() (155–170); read_report() (173–181); snapshot() (184–196); read_snapshot() (199–201); read_status() (204–208); _transport_problem() (211–219); readiness() (222–252); pilot_readiness() (255–275); duration() (278–283); times() (286–290); average_speed() (293–303); text() (306–338) |
| `src/xgw/freepool/store.py` | 460 | Хранилище бесплатного пула: /var/lib/xgw/freepool (0700, root). | root() (42–43); _read() (46–57); _snapshot_sha256() (60–66); _decode_snapshot() (69–75); _read_snapshot() (78–82); _write_snapshot() (85–90); variant_to_dict() (93–98); variant_from_dict() (101–120); _timestamp() (123–124); catalog_retrieved_at() (127–129); catalog_fresh() (132–133); _variant_dates() (136–141); class PoolStore (144–460; методов 28) |
| `src/xgw/freepool/traffic.py` | 691 | Трафик устройств через бесплатный пул (веха М2б.1): кого из проверенных серверов пула | class TrafficServer (52–59); pool_devices() (62–64); whole_house() (67–70); pool_active() (73–75); wanted_regions() (78–82); policy_identity() (85–95); _node() (98–117); class Admission (120–135); class AdmissionSnapshot (139–143); country_code() (151–153); geo_source() (156–157); evidence_time() (160–167); check_time() (170–172); geo_checked_at() (175–180); egress_evidence() (183–196); credentials_match() (199–200); … |
| `src/xgw/freepool/wan_epoch.py` | 126 | Идентичность WAN и сохранённое поколение контекста замеров FreePool. | public_identity() (25–53); route_identity() (56–85); class Epoch (88–126; методов 3) |
| `src/xgw/generator/__init__.py` | 1 | Пакет генератора конфига Xray. | — |
| `src/xgw/generator/builder.py` | 1436 | Генератор конфига Xray: участники, запасные, probe-inbounds, правила, | class BuildError (56–57); class NodeInfo (61–69); class Selection (73–87); class BuildResult (91–98); is_junk() (101–108); _is_ipv6() (111–115); skip_reason() (118–156); reserve_price() (159–163); select_nodes() (166–297); _dialer() (300–304); pool_outbound_keys() (307–386); _referenced_chains() (389–401); class MediaPlan (405–409); applied_media() (412–420); applied_media_domains() (423–431); media_problems() (434–466); … |
| `src/xgw/generator/diff.py` | 170 | Сравнение конфигов Xray: что применяется через API, что требует перезапуск. | class ApiPlan (32–53; методов 1); class DiffResult (57–62); _by_tag() (65–66); _dns_without_hosts() (69–73); _dns_hosts() (76–78); diff_configs() (81–137); apply_plan() (140–170) |
| `src/xgw/generator/fragment.py` | 253 | Дробление ClientHello — обход DPI, который блокирует соединение по имени сайта (SNI). | _stream() (47–49); _sockopt_dialer() (52–54); dialer() (57–58); alpn() (61–69); xhttp_h3() (72–79); over_udp() (82–85); _leg_eligible() (88–97); eligible() (100–102); download_legs() (105–122); loopback_address() (125–132); _set_dialer() (135–139); download_targets() (142–148); used() (151–153); split_used() (156–158); enable() (161–169); outbound() (172–187); … |
| `src/xgw/generator/phone.py` | 165 | Конфиг Xray для телефона (А1 `ANDROID_APP_PLAN.md`): тот же набор серверов, что работает | class PhoneConfigError (43–44); _bridge() (47–57); _dialer() (60–62); _strip_mark() (65–84); build() (87–159); servers() (162–165) |
| `src/xgw/generator/profiles.py` | 268 | Профили обхода блокировок: каким ядром и как шлюз ведёт сервер. | nfq_tag() (72–73); params_key() (128–130); fresh() (133–136); remembered() (139–152); core_of() (155–156); label() (159–160); _pin() (163–167); pin_of() (170–172); core_settings() (175–177); pin_unchanged() (180–185); available() (188–212); base() (215–225); resolve() (228–247); ladder() (250–268) |
| `src/xgw/generator/singbox.py` | 450 | Второе ядро — sing-box: конфиг, мост к Xray и проверка. | class Plan (53–64; методов 2); tag_in() (67–68); tag_out() (71–72); _tls_blocks() (78–84); fragmentable() (87–95); mux_capable() (98–106); variant_letters() (109–115); _variant() (118–142); bridge_ports() (148–160); bridge_password() (163–172); clash_secret() (175–179); clash_port() (182–188); bridge_target() (191–211); bridge_variant() (214–217); bridge_outbound() (220–228); _reserved_ports() (234–235); … |
| `src/xgw/generator/validate.py` | 224 | Проверка конфига установленным Xray: xray run -test. | find_xray() (28–43); _for_test() (46–67); _run_test() (70–72); _test_once() (75–98); validate_config() (101–123); narrow() (126–159); binary_id() (169–174); rejected_key() (177–182); known_rejection() (185–186); remember_rejection() (189–192); find_invalid_outbounds() (195–224) |
| `src/xgw/geodat.py` | 231 | Локальная база geoip.dat Xray: сети для Ф6 и страна публичного IP сервера. | class GeoError (21–22); cidrs() (25–51); _cidr() (54–58); _packed_cidr() (61–68); class Countries (71–92; методов 2); _country_source() (102–107); _cached_countries() (110–112); countries() (115–128); countries_if_ready() (131–148); country() (151–152); ui_asset() (155–158); _build_countries() (161–192); _fields() (195–216); _varint() (219–231) |
| `src/xgw/gui/__init__.py` | 11 | Нативное окно XGW для Ubuntu 24.04 (PyQt6, Qt Widgets) — клиент локальной панели. | — |
| `src/xgw/gui/app.py` | 303 | `xgw gui`: окно XGW от имени человека, в его графическом сеансе. | server_name() (28–29); code_stamp() (37–46); _pump() (49–59); class SingleInstance (62–199; методов 7); _watch_exit() (205–220); main() (223–303) |
| `src/xgw/gui/bundle.py` | 53 | Install the pinned Proton UI next to the XGW modules in the same staged release. | source_files() (13–34); copy_to_stage() (37–42); import_root() (45–53) |
| `src/xgw/gui/client.py` | 298 | Клиент панели XGW для окна: асинхронные запросы QNetworkAccessManager к 127.0.0.1. | _request() (25–36); _status() (39–41); class ApiClient (44–298; методов 19) |
| `src/xgw/gui/devices.py` | 215 | Устройства локальной сети в нативном окне. Действия выполняет панель XGW. | _plain() (13–16); _action_label() (19–22); class DeviceCard (25–120; методов 6); class DevicesPage (123–215; методов 4) |
| `src/xgw/gui/listing.py` | 838 | Модели нативного окна без Qt. Отображают состояние и отчёты локальной панели XGW. | _dict() (61–62); _list() (65–66); _num() (69–70); stamp() (73–80); ago() (83–95); gigabytes() (98–100); source_name() (103–104); multiplier_text() (107–108); class ServerItem (115–135); class Group (139–145); _same() (148–153); _tone() (156–162); _delay() (165–179); _speed_note() (182–187); _extra() (190–208); _note() (211–229); … |
| `src/xgw/gui/login.py` | 100 | Вход окна в панель: pkexec спрашивает пароль администратора окном Ubuntu и запускает от root | login_command() (21–33); class LoginFlow (36–100; методов 6) |
| `src/xgw/gui/model.py` | 674 | Логика окна XGW без Qt: смысл состояний шлюза, форматы чисел, расписание опроса, защита от | _dict() (64–65); _list() (68–69); is_stale() (72–79); pool_house() (82–84); pool_flow() (87–89); standalone_route() (92–101); health() (104–128); scope_text() (131–142); class Power (146–154); power() (157–212); shield() (215–234); lifecycle() (237–261); class MainServer (265–277); country_of() (280–283); _number() (286–287); main_server() (290–314); … |
| `src/xgw/gui/operations.py` | 509 | Нативные разделы «Диагностика» и «Ещё». Все действия выполняет API панели. | plain() (18–21); class Control (25–28); class Item (31–71; методов 3); class Rows (74–100; методов 3); class QrCode (103–134; методов 2); class Page (137–198; методов 6); class DiagnosticsPage (201–247; методов 3); class ExtraPage (259–509; методов 8) |
| `src/xgw/gui/pages.py` | 1072 | Разделы окна XGW «Серверы» и «Подписки» (этап 3, docs/GUI-NATIVE.md). | _scroll() (45–52); _card() (55–61); _button() (64–70); confirm() (73–82); class Tags (85–106; методов 2); class Row (109–159; методов 2); class ServerCard (162–232; методов 4); class Group (235–284; методов 3); class PoolCard (287–306; методов 2); class PoolGroup (309–372; методов 3); class ServersPage (375–726; методов 24); class EditDialog (734–768; методов 2); class SubscriptionsPage (771–1072; методов 9) |
| `src/xgw/gui/proton-files.txt` | 431 | Список файлов Proton-комплекта для сборки GUI | — |
| `src/xgw/gui/theme.py` | 276 | Темы окна XGW (тёмная и светлая): палитра Qt и одна таблица стилей (QSS) по токенам цвета. | mix() (37–42); tokens() (45–47); current() (50–54); palette() (57–71); _tones() (74–89); stylesheet() (92–266); apply() (269–276) |
| `src/xgw/gui/traffic.py` | 167 | Расход трафика из отдельного запроса к локальной панели. | class TrafficPage (28–167; методов 10) |
| `src/xgw/gui/widgets.py` | 610 | Виджеты окна XGW, которые рисуются сами: значки разделов, навигация, большой знак защиты, | label() (42–50); tone() (53–58); set_text() (61–63); tip() (66–70); server_details() (73–94); class Elided (97–116; методов 2); _shield() (122–132); draw() (135–208); class Switch (211–240; методов 2); icon() (243–256); class NavRail (262–329; методов 6); class ShieldOrb (365–452; методов 5); emoji_flags() (460–462); class Badge (465–479; методов 2); class Metric (482–506; методов 3); class ServerRowWidget (509–585; методов 4); … |
| `src/xgw/gui/window.py` | 687 | Главное окно XGW: навигация слева и страницы. «Обзор» следует компоновке Proton VPN: | _marked() (64–65); _scroll() (68–75); class Card (78–86; методов 1); _centered() (89–101); class LoginPage (104–142; методов 3); class OverviewPage (145–453; методов 9); _busy() (456–460); class MainWindow (463–687; методов 22) |
| `src/xgw/gui/zapret2.py` | 343 | Управление дополнительным путём zapret2 через API панели. | expiry_text() (37–47); summary() (50–59); class SettingsDialog (62–158; методов 3); class Zapret2Page (161–343; методов 5) |
| `src/xgw/install.py` | 1765 | Установка XGW на машину: `sudo xgw install` (раздел 6.9). | class InstallError (123–124); class Journal (127–165; методов 8); default_ask() (168–173); lan_candidates() (176–188); choose_lan() (191–221); set_lan_if() (224–237); class Facts (241–255); class _RestartOnReload (258–280; методов 6); _has_qt() (283–286); _lock_down() (289–295); _remove_staged_path() (298–302); _sync_code_asset() (305–312); class Installer (315–1765; методов 55) |
| `src/xgw/local_ipc.py` | 11 | Linux credentials for local Unix-socket peers. | peer_uid() (9–11) |
| `src/xgw/log.py` | 97 | Логирование в stderr (journald подхватывает само). | syslog_priority() (30–40); journal_stream() (43–54); class MaskingFormatter (57–69; методов 2); setup() (72–83); add_secrets() (86–93); get_logger() (96–97) |
| `src/xgw/logs.py` | 341 | `xgw logs` — журнал служб XGW; `--export` — архив для разбора без секретов. | journal_args() (44–50); show() (53–61); shutdown_journal_args() (64–76); _valid_seconds() (79–81); _shutdown_record() (84–116); show_shutdown() (119–171); known_secrets() (174–188); sudo_owner() (191–200); export() (203–292); _mask_secret_fields() (295–306); write_archive() (309–341) |
| `src/xgw/managed.py` | 1150 | Подписки, ссылки, устройства и Tailscale, добавленные из панели: /etc/xgw/panel.json. | _route_ok() (55–56); class ManagedError (66–67); class ServerSelectionChanged (70–71); class PoolRoutesInUse (74–75); path_for() (78–79); lock_path() (82–86); _update() (89–107); load() (110–205); set_desync() (208–226); _hidden() (232–237); hide_subscription() (240–257); class PoolModeState (264–266); set_free_pool_mode() (269–297); _pool_selection() (300–306); set_free_pool_selection() (309–328); set_free_pool_pin() (331–344); … |
| `src/xgw/marknet.py` | 88 | Сокеты с SO_MARK. | is_mark_supported() (23–24); mark_usable() (27–38); class MarkUnavailable (41–42); is_loopback() (45–49); connect_marked() (52–74); marked_udp() (77–88) |
| `src/xgw/masking.py` | 133 | Единственная точка маскирования секретов. | mask_uuid() (50–51); mask_secret() (54–55); mask_url() (58–63); mask_text() (66–77); _mask_url_match() (80–81); mask_obj() (84–92); collect_secrets() (95–100); _remember_secret() (103–108); _finalmask_secrets() (111–119); _walk_secrets() (122–133) |
| `src/xgw/model.py` | 302 | Модель сервера из подписки: отпечаток, страна, исходный outbound. | country_from_name() (35–47); make_fingerprint() (50–54); class ServerNode (72–94; методов 1); raw_to_node() (97–116); xray_hysteria2() (119–121); variant_key() (124–180); _variant_digest() (183–184); _variant_fingerprint() (187–188); needs_hysteria_migration() (191–197); remember_applied_hysteria() (200–224); split_variants() (227–302) |
| `src/xgw/net/__init__.py` | 1 | Сеть шлюза: nftables (TPROXY), маршрутизация по меткам, dnsmasq, sysctl. | — |
| `src/xgw/net/capture.py` | 1251 | Перехват трафика целиком: правила nftables, маршрутизация по меткам, форвардинг. | class CaptureError (62–63); capture_inbounds() (79–97); capture_for() (100–102); _conncheck() (105–109); _fp_peers() (112–116); class Capture (119–1251; методов 62) |
| `src/xgw/net/cmd.py` | 41 | Запуск внешних программ (nft, ip) с таймаутом и понятной ошибкой. | class CommandError (15–16); run() (19–41) |
| `src/xgw/net/conncheck.py` | 124 | Проверка связности NetworkManager мимо барьера (значок «ограниченное подключение»). | path() (32–33); parse_uri() (36–48); nm_target() (51–61); _public4() (64–73); read() (76–86); lookup() (89–100); refresh() (103–106); store() (109–124) |
| `src/xgw/net/dnsmasq.py` | 240 | DHCP на LAN-интерфейсе (раздел 6.4): свой экземпляр dnsmasq — служба xgw-dhcp. | conf_path() (38–39); legacy_conf_path() (42–44); leases_path() (47–48); legacy_leases_path() (51–53); write_conf() (56–74); class ConfSnapshot (78–84); snapshot_conf() (87–95); restore_conf() (98–105); migrate_leases() (108–116); restore_system() (119–133); read_leases() (136–164); _range() (167–181); render() (184–240) |
| `src/xgw/net/iprule.py` | 418 | Маршрутизация по меткам: пакеты с меткой mark_proxy попадают в Xray. | _ip() (74–75); _number() (78–86); _listing() (89–96); _rules() (99–108); _routes() (111–126); _default() (129–130); _is_local() (133–134); _throws() (137–139); _is_blackhole() (142–143); _is_tun() (146–150); _unexpected() (153–155); _del_route() (158–169); _del_rules() (172–182); _plain() (185–193); _exact() (196–200); _ensure_rule() (203–221); … |
| `src/xgw/net/lan.py` | 307 | Данные о LAN из конфига: интерфейс, адрес шлюза, статические аренды, обход. | class Lease (26–29); valid_interface() (32–34); container_links() (41–48); valid_hostname() (51–53); normalize_mac() (56–58); lan_interface() (61–64); wan_interface() (67–70); _default_routes() (73–79); default_route_interface() (82–84); read_default_route_interface() (87–99); default_route_interfaces() (102–113); effective_wan() (116–118); gateway() (121–126); class Conflict (130–135); occupied_networks() (138–180); subnet_conflicts() (183–203); … |
| `src/xgw/net/nft.py` | 1726 | Правила nftables: собственная таблица `ip xgw` (и `ip6 xgw6`), раздел 6.3 ТЗ. | class Rules (136–249; методов 9); time_service_uids() (252–265); singbox_user_uid() (268–275); _singbox_skip() (278–279); _singbox_output4() (282–296); _nfq_generated_skip() (299–304); _approve() (307–310); build_rules() (313–459); kernel_direct_reason() (462–467); kernel_direct_blocker() (470–478); direct_networks() (481–492); _direct_networks() (496–532); direct_digest() (535–540); has_set() (543–545); containers_wanted() (548–550); _dns_direct() (553–569); … |
| `src/xgw/net/nm.py` | 339 | Профили NetworkManager (раздел 6.2): LAN-профиль xgw-lan и IPv6 на WAN. | class Device (29–33); class Profile (37–42); split_terse() (45–63); class Nm (66–132; методов 11); lan_settings() (135–148); bound_profiles() (151–162); setup_lan() (165–215); _backup_keyfile() (218–227); restore_lan() (230–255); netplan_defined() (258–270); wan_ipv6_off() (273–316); restore_wan() (319–339) |
| `src/xgw/net/sleep.py` | 53 | Сон машины (раздел 6.2): уснувший шлюз оставляет без интернета весь дом. | wanted() (23–26); is_masked() (29–35); unmasked() (38–39); mask() (42–47); unmask() (50–53) |
| `src/xgw/net/sysctl.py` | 221 | sysctl шлюза (раздел 6.2): форвардинг IPv4 включён, IPv6 — выключен. | wan_ipv6_key() (48–49); wanted() (52–58); _ours() (61–63); _path() (66–67); file_text() (70–76); read() (79–83); conntrack_accounting() (86–87); write() (90–91); quic_buffer_size() (94–99); _save_quic_buffers() (102–106); quic_buffers() (109–158); ipv6_usable() (161–168); install() (171–207); put_back() (210–215); restore() (218–221) |
| `src/xgw/net/tun.py` | 118 | TUN-интерфейс для capture.method = "tun". | inbound_name() (36–44); info() (47–60); is_tun() (63–65); present() (68–71); ready() (74–96); ensure() (99–111); remove() (114–118) |
| `src/xgw/net/ufw.py` | 189 | ufw (раздел 6.3): его политика по умолчанию запрещает входящие и форвардинг. | before_rules() (34–35); status() (38–39); active() (42–48); wanted() (51–60); add() (63–70); _delete_args() (73–77); remove() (80–88); tproxy_rule() (94–96); _without_block() (99–112); has_tproxy_rule() (115–120); _write_and_reload() (123–139); add_tproxy_rule() (142–168); remove_tproxy_rule() (171–182); _mode() (185–189) |
| `src/xgw/netcheck.py` | 508 | Проверка сети по кнопке (Ф3 `VPN_IMPROVEMENT_PLAN.md`, §2.4а; ASSUMPTIONS п. 242). | stun_request() (58–61); is_stun_reply() (64–66); _wait_reply() (69–80); _recv_exact() (83–90); _socks_address() (93–100); _socks_payload() (103–116); socks_udp_stun() (119–145); class Net (148–241; методов 8); main_server() (247–262); quic_servers() (265–273); class Netcheck (276–433; методов 10); summary() (439–445); dumps() (448–450); loads() (453–488); read_saved_from_store() (491–495); read_saved() (498–508) |
| `src/xgw/nfqws2.py` | 600 | Универсальный L3/L4-движок nfqws2, отдельный от selective-режима zapret2. | class Installation (46–49); validate() (52–68); enabled() (71–72); xray_user_uid() (75–82); selected_profiles() (85–87); _is_file() (90–94); find_binary() (97–111); find_installation() (114–134); _ports() (137–138); stun_ports() (141–147); arguments() (150–195); launch_key() (198–202); class OffloadError (205–206); class OffloadFlag (210–212); class Offload (215–385; методов 13); class Runtime (388–496; методов 8); … |
| `src/xgw/parsers/__init__.py` | 1 | Пакет парсеров ссылок и подписок. | — |
| `src/xgw/parsers/anytls.py` | 29 | anytls:// — AnyTLS, сервер ведёт sing-box (в Xray 26.10.10 AnyTLS нет: «unknown config id»). | parse() (9–29) |
| `src/xgw/parsers/common.py` | 442 | Общий код парсеров: ошибки, base64, адреса, построение streamSettings, | class ParseError (14–15); class UnsupportedLink (18–19); class SingboxSpec (23–33); class RawServer (37–52); b64_decode() (55–64); split_host_port() (67–76); split_link() (79–93); normalize_pin() (96–108); single() (111–115); _truthy() (118–119); _reject_json_constant() (122–123); build_stream() (143–282); parse_link() (288–319); _parse_socks() (322–343); parse_body() (352–365); _try_b64_text() (368–375); … |
| `src/xgw/parsers/convert.py` | 455 | Перевод сервера из описания Xray в описание sing-box и обратно. | class Unsupported (44–45); xray_flat_outbound() (48–82); to_singbox() (88–95); _entry() (98–108); _xray_to_singbox() (111–183); _transport_to_singbox() (186–228); _split_early_data() (231–239); _security_to_singbox() (242–288); to_xray() (294–301); _singbox_to_xray() (304–367); _no_unknown_encoding() (370–372); _transport_to_xray() (375–408); _security_to_xray() (411–449); copy_spec() (452–455) |
| `src/xgw/parsers/hysteria2.py` | 89 | hysteria2:// и hy2:// — сервер, который ведёт sing-box. | _hop_duration() (22–35); parse() (38–89) |
| `src/xgw/parsers/sbjson.py` | 179 | JSON-подписки в формате sing-box: конфиг (объект или массив) с outbounds/endpoints либо один | is_singbox_item() (42–43); looks_like_singbox() (46–51); parse_config() (54–85); _port_ranges() (91–108); _server() (111–167); _drop_insecure() (170–179) |
| `src/xgw/parsers/sblink.py` | 179 | Общее для ссылок серверов, которые ведёт только sing-box: hysteria2://, tuic://, anytls://, | truthy() (28–29); split_link() (32–45); host_ports() (48–85); port_ranges() (88–102); duration_ns() (105–122); is_ip() (125–130); tls_block() (133–169); spec() (172–173); mbps() (176–179) |
| `src/xgw/parsers/ss.py` | 129 | ss:// — SIP002 (userinfo в base64) и старый формат (всё в base64). | parse() (17–69); _with_plugin() (76–115); _decode_userinfo() (118–124); _split_userinfo() (127–129) |
| `src/xgw/parsers/trojan.py` | 50 | trojan:// — пароль в userinfo, остальные параметры как у vless. | parse() (16–50) |
| `src/xgw/parsers/tuic.py` | 57 | tuic:// — TUIC v5, сервер ведёт sing-box. | parse() (17–57) |
| `src/xgw/parsers/vless.py` | 52 | vless:// — параметры по стандарту share-link XTLS; спорные случаи как в v2rayN. | parse() (16–52) |
| `src/xgw/parsers/vmess.py` | 73 | vmess:// — base64(JSON) по формату v2rayN. | parse() (10–73) |
| `src/xgw/parsers/wireguard.py` | 85 | wireguard:// (и wg://) — WireGuard, сервер ведёт sing-box как endpoint. | _key() (24–28); parse() (31–85) |
| `src/xgw/parsers/xray_json.py` | 195 | JSON-подписки: полные конфиги Xray (объект или массив). | parse_outbounds() (28–134); _reachable_chains() (137–151); _strip_tag() (154–155); _content_hash() (158–160); _dialer_tag() (163–167); _endpoint() (170–195) |
| `src/xgw/paths.py` | 447 | Пути файловой системы XGW, атомарная запись и файловая блокировка. | class LockTimeout (25–26); class Paths (30–249; методов 44); secret_tempdir() (252–263); atomic_write_bytes() (266–303); sync_directory() (306–312); atomic_write_text() (315–318); atomic_write_json() (321–325); _process_exited() (328–335); cleanup_apply_temps() (338–373); _try_lock() (376–377); _unlock() (380–381); class InstanceLock (384–412; методов 3); file_lock() (416–447) |
| `src/xgw/phones.py` | 293 | Телефоны, привязанные к шлюзу (А1 `ANDROID_APP_PLAN.md`): приложение XGW для Android | class PhoneBusy (46–47); class NonceStoreError (50–56; методов 1); class PhoneError (59–60); store_file() (63–64); clean_name() (67–70); signed_text() (73–76); sign() (79–83); _signature_headers() (86–96); class Phone (100–104); class Phones (107–293; методов 13) |
| `src/xgw/pin.py` | 70 | Ручной выбор сервера — как в клиентах VPN: весь трафик через выбранный сервер, пока | parse() (30–40); active() (43–45); read() (48–51); same_server() (54–56); resolve() (59–66); dumps() (69–70) |
| `src/xgw/priority.py` | 39 | Приоритет серверов: высокий, средний (по умолчанию) и низкий. | level_of() (21–23); rank() (26–28); level_name() (31–33); best() (36–39) |
| `src/xgw/py.typed` | 0 | PEP 561 marker файла пакета (пустой) | — |
| `src/xgw/qr.py` | 297 | QR-код для ссылки: карточка «Tailscale» показывает ссылку входа и квадратом, чтобы её | class TooLong (18–19); _raw_modules() (22–29); _data_codewords() (32–33); _multiply() (36–42); _divisor() (45–54); _remainder() (57–64); _codewords() (67–113); class _Matrix (116–278; методов 11); encode() (281–297) |
| `src/xgw/rating.py` | 125 | Рейтинг сервера (0.2.0, issue #2, раздел 3 рекомендаций к аудиту 0.1.18). | class Facts (56–65); speed_factor() (68–70); latency_factor() (73–75); health_factor() (78–79); cost_factor() (82–94); priority_factor() (97–98); score() (101–108); static() (111–114); quota_low() (117–125) |
| `src/xgw/reality.py` | 393 | Постоянные SNI и short_id REALITY между опросами подписки (отчёт tspu-audit 06.11.2026). | reality_file() (64–65); _settings() (68–80); pair() (83–94); _put() (97–101); _apply() (104–111); _key() (114–115); dead_fingerprints() (118–128); class Outcome (132–145); _stable() (148–164); _shape() (167–170); _pairs() (173–184); _fingerprints() (187–192); _places() (195–203); _gone() (206–222); _choose() (225–277); _copies() (280–299); … |
| `src/xgw/sbcore/__init__.py` | 1 | Второе ядро — sing-box: загрузка бинарника и обновление (`xgw update-singbox`). | — |
| `src/xgw/sbcore/binary.py` | 180 | Загрузка официального sing-box с GitHub (SagerNet/sing-box) со сверкой SHA-256. | class Release (47–49); parse_version() (52–56); asset_name() (59–61); get_release() (64–90); release_from_api() (93–103); expected_sha256() (106–118); download_release() (121–162); _extract_binary() (165–180) |
| `src/xgw/sbcore/update.py` | 151 | `xgw update-singbox` — установка/обновление sing-box до проверенной версии. | _version_text() (26–27); update_singbox() (30–44); _update_singbox() (47–141); restart_and_check() (144–151) |
| `src/xgw/store.py` | 761 | Состояние XGW: SQLite (известные узлы, события, мета) и кэш подписок. | class _ScanBody (76–82); _scan_charge() (85–98); _insert_scan_body() (101–103); _sqlite_busy() (106–108); _valid_pending_scan() (111–119); class Store (122–513; методов 32); class CachedSubscription (517–520); subscription_expired() (526–529); class HostCache (545–630; методов 6); class ServerHostAnswer (634–641; методов 1); class ServerHostCache (644–698; методов 5); class SubscriptionCache (701–761; методов 6) |
| `src/xgw/tailscale.py` | 486 | Tailscale рядом с XGW (`TAILSCALE_MINIAPP_PLAN.md`): что о нём знать правилам и diag (Т1) | socket_path() (57–58); present() (61–70); class Peer (74–80); class Status (84–97); _text() (100–101); _online() (104–107); _addresses() (110–121); parse_status() (124–151); _peers() (154–169); status() (172–178); class Netcheck (182–185); parse_netcheck() (192–211); netcheck() (214–218); parse_derp_hosts() (221–241); derp_hosts() (244–252); default_route_dns() (255–259); … |
| `src/xgw/tray.py` | 647 | Значок XGW в трее рабочего стола (0.1.18, ТЗ R9): всё, кроме самого окна Qt (trayapp.py). | token_file() (84–85); read_token() (88–91); ensure_token() (94–100); check() (103–105); user_file() (108–109); write_user_file() (112–120); read_user_file() (123–138); class TrayError (144–145); kind() (162–167); tooltip() (170–188); _mbps() (191–192); menu() (206–218); about() (221–227); class Client (233–267; методов 4); supervise() (273–300); main() (303–346); … |
| `src/xgw/trayapp.py` | 364 | Значок XGW в трее — окно Qt (0.1.18, ТЗ R9). Логика — в tray.py, здесь только Qt. | _qt() (28–38); _enum() (41–44); icon() (47–82); _rpc_signals() (85–89); class TrayApp (92–343; методов 17); run() (346–364) |
| `src/xgw/ui/app.css` | 845 | Веб-панель: CSS | — |
| `src/xgw/ui/app.js` | 2712 | Веб-панель: клиентский JS (запросы API, рендер, действия) | 6: const POLL_MS = 3000;; 7: const STALE_S = 90;; 8: const MANUAL = "manual";; 11: const STATES = {; 23: const VERDICTS = {; 32: const SKIPS = {; 39: const KINDS = {; 52: const ICONS = {; 60: const RECORD_SECONDS = 300; // запись трафика устройства — 5 минут, остановить можно раньш; 62: let state = null;; 63: let acting = false;; 64: let timer = 0; |
| `src/xgw/ui/index.html` | 341 | Веб-панель: HTML-каркас | — |
| `src/xgw/ui/login.html` | 24 | Страница входа панели | — |
| `src/xgw/ui/zapret2.NOTICE.txt` | 12 | Notice/атрибуция для zapret2 UI | — |
| `src/xgw/ui/zapret2.css` | 172 | CSS страницы zapret2 | — |
| `src/xgw/ui/zapret2.html` | 160 | HTML страницы zapret2 | — |
| `src/xgw/ui/zapret2.js` | 564 | Клиентский контроллер zapret2/desync | 3: const modes = {; 7: const phases = {; 13: const workerFaults = {; 19: const units = {"xgw-zapret2.service": "Выбранные домены", "xgw-nfqws2.service": "Общий обр; 20: const vpnChecks = {pass: "Прошла", fail: "Не прошла", not_run: "Не запускалась"};; 21: const probePhases = {connect: "туннель", tls: "TLS", request: "запрос",; 23: const probeFailures = {http: "ответ HTTP", range: "диапазон не подтверждён",; 27: const probePageKinds = {terms: "Страница условий", watch: "Страница просмотра", other: "Др; 28: const jobStates = {idle: "Проверка не запускалась", queued: "Ожидает запуска",; 33: const number = new Intl.NumberFormat("ru");; 34: const date = new Intl.DateTimeFormat("ru", {dateStyle: "short", timeStyle: "medium"});; 35: const mebibytes = new Intl.NumberFormat("ru", {maximumFractionDigits: 2}); |
| `src/xgw/uninstall.py` | 367 | Удаление XGW: `sudo xgw uninstall` (раздел 6.9). | class Uninstaller (34–367; методов 19) |
| `src/xgw/usage.py` | 485 | Учёт расхода трафика по устройствам и подпискам (0.2.0, пожелание заказчика 31.10.2026). | render() (62–94); remove() (97–99); _nft_bytes() (102–106); parse() (109–137); outbound_counters() (140–148); today() (151–152); class Meter (155–334; методов 10); _load_metadata() (337–342); _quota_number() (345–354); _report_quota() (357–374); summary() (377–418); report() (421–443); size() (446–455); text() (458–485) |
| `src/xgw/watch/__init__.py` | 1 | Пакет наблюдения: проверки, машина состояний, скан запасных, уведомления. | — |
| `src/xgw/watch/appapi.py` | 403 | API приложения XGW для Android: http://127.0.0.1:8782/, наружу — через Tailscale Funnel | class _Done (90–91); class _Reply (94–98; методов 1); phone_state() (101–107); class AppApi (110–403; методов 18) |
| `src/xgw/watch/checks.py` | 677 | Сквозные проверки watchdog: загрузка с детектором «тишины», провайдер, утечка. | class TLSWait (37–45); _tcp_byte_counts() (48–60); _tcp_byte_delta() (63–68); class DownloadResult (72–102; методов 1); http_get_via_proxy() (105–294); _head_rtt() (297–316); _host_header() (319–321); pick_agent() (346–353); _request() (356–366); class _Silence (369–370); class _Deadline (373–374); _recv() (377–388); _read_response() (391–527); _exact_content_range() (530–536); _parse_head() (539–556); _header() (559–565); … |
| `src/xgw/watch/events.py` | 319 | События сети, сна и правил, которые будят демон раньше очередного шага (Ф2). | parse_net() (62–81); parse_sleep() (84–97); parse_rules() (100–111); class NetEvents (114–319; методов 9) |
| `src/xgw/watch/guard.py` | 228 | Контроль скорости участников (0.1.18, ТЗ R5–R8). | class Passive (54–56); class Guard (60–228; методов 17) |
| `src/xgw/watch/hosts.py` | 225 | Проверочные хосты (0.1.18, ТЗ R3): probe.url и probe.urls по кругу. | host_of() (32–33); all_urls() (36–38); class HostState (42–47); class ProbeHosts (51–177; методов 9); host_specific() (180–185); _active_host() (188–195); mark_active_host() (198–204); describe() (207–225) |
| `src/xgw/watch/httpbound.py` | 89 | Ограниченный HTTP-сервер панели и API приложения (пятый аудит, A1/A2). | class BoundedServer (19–56; методов 4); class DeadlineHandler (59–82; методов 4); request_read() (85–89) |
| `src/xgw/watch/notify.py` | 169 | События и уведомления демона. | title() (54–55); find_desktop_user() (58–91); desktop_sink() (94–113); build_sinks() (116–120); class Notifier (123–169; методов 3) |
| `src/xgw/watch/panel.py` | 2642 | Панель управления: http://127.0.0.1:8781/ — графический интерфейс XGW в браузере. | require_ui_files() (152–160); token_file() (163–164); read_token() (167–170); ensure_token() (173–179); address() (182–183); login_dir() (186–187); _login_digest() (190–191); new_login() (194–209); use_login() (212–225); login_address() (228–229); tailnet_address() (232–234); wait_ready() (237–247); _shared() (250–274); class Refused (277–282; методов 1); class Panel (285–2642; методов 79) |
| `src/xgw/watch/panel_ipc.py` | 274 | Versioned read-only overview for a local panel client on Linux. | class ProtocolError (37–38); class StatusTickets (41–69; методов 3); _unique_fields() (72–76); project() (79–88); reply() (91–123); _send() (126–128); _set_deadline() (131–135); _serve_client() (138–151); _same_bound_socket() (154–159); _dispatch() (162–188); _clear_stale() (191–212); serve() (215–240); read_overview() (243–274) |
| `src/xgw/watch/panel_netcheck.py` | 119 | Фоновая проверка сети и сохранённая диагностика панели. | class PanelNetcheck (21–119; методов 6) |
| `src/xgw/watch/panel_pool.py` | 47 | Чтение локального списка FreePool для панели без очереди и сохранения результатов. | class PanelPool (17–47; методов 2) |
| `src/xgw/watch/panel_read_http.py` | 221 | Standalone loopback HTTP process for the five-field zapret2 status. | class _UnixServer (27–33; методов 1); class _RelayConnection (36–52; методов 2); relay_status() (55–74); create_server() (77–170); activated_listener() (173–188); main() (191–217) |
| `src/xgw/watch/panel_server_requests.py` | 113 | Передача демону заявок на обновление подписок, проверку запасных и замер скорости. | class ServerRequestTarget (16–20; методов 4); class SpeedTarget (23–25); request() (28–113) |
| `src/xgw/watch/panel_status_runtime.py` | 93 | Lifetime of the trusted status backend owned by the running panel. | class StatusRuntime (23–93; методов 6) |
| `src/xgw/watch/panel_traffic.py` | 32 | Чтение отчётов панели. Сессией владеет Panel, снимок базы собирает usage.report. | class PanelTraffic (14–32; методов 2) |
| `src/xgw/watch/record.py` | 312 | Запись трафика устройства сети в файл pcap — кнопка «Записать трафик» в строке устройства | class Busy (49–50); download_slot() (54–61); send_file() (64–78); class RecordError (88–89); mac_filter() (92–107); _attach() (110–115); open_socket() (118–127); pcap_header() (130–131); pcap_record() (134–136); class Recorder (139–300; методов 8); _free_bytes() (303–306); _size() (309–312) |
| `src/xgw/watch/resolvers.py` | 121 | Монитор bootstrap-DNS (0.1.18, ТЗ R4a). | name_to_check() (30–38); label() (41–49); check_all() (52–79); verdict() (82–89); event_text() (92–107); dumps() (110–111); loads() (114–121) |
| `src/xgw/watch/scan.py` | 272 | Скан запасных серверов: probe.url через probe-inbound каждого spare-*. | planned_spares() (54–73); merge_queue() (76–83); watchdog_slot_limited() (86–102); class ScanPacing (105–143; методов 3); cheap_url() (146–148); class ScanResult (152–166); classify() (169–184); scan_node() (187–238); body_cap() (241–244); range_size() (247–253); scan_spares() (256–272) |
| `src/xgw/watch/server_geo.py` | 92 | Страна адреса сервера из применённых конфигов, без DNS и запросов наружу. | _country() (13–20); _xray_endpoints() (23–26); _singbox_peers() (29–43); _config() (46–51); _read_config() (55–56); applied_countries() (59–92) |
| `src/xgw/watch/shadow.py` | 205 | Теневая проба профиля (0.2.0, ДОП-3 рекомендаций к аудиту 0.1.18). | class ShadowError (45–46); class _Probe (50–54); outbound_for() (57–68); _free_port() (71–74); _wait_port() (77–86); _systemd() (89–97); _isolated_core() (101–140); _direct_core() (144–163); probe() (166–205) |
| `src/xgw/watch/speed.py` | 240 | Замер скорости серверов и выбор основного сервера (0.1.9; все серверы — 0.1.18). | class SpeedResult (48–52); size_mb() (55–65); every_hours() (68–77); due_factor() (80–86); _measurement_settings() (89–91); measurement_key() (94–97); measure() (100–131); class Candidate (135–148); best() (151–160); best_like() (163–173); choose_main() (176–187); faster() (190–202); faster_replacement() (205–221); mbps_text() (224–230); describe() (233–240) |
| `src/xgw/watch/standalone.py` | 179 | Standalone lifecycle: local Xray for routing and one selected NFQUEUE worker. | tick() (15–75); _local_xray() (78–93); _stop_bridges() (96–130); _stop_selected() (133–138); _return_to_vpn() (141–165); _publish() (168–179) |
| `src/xgw/watch/states.py` | 111 | Машина состояний watchdog (раздел 6.8). Переключением серверов не управляет | class State (26–34); class Signals (38–51); class StateDecision (55–57); action_text() (76–78); class StateMachine (81–111; методов 2) |
| `src/xgw/watch/status.py` | 1343 | Статус XGW: /run/xgw/status.json, вывод `xgw status` / `xgw servers`, | class Budget (50–78; методов 2); remember_probe_size() (81–85); measured_probe_size() (88–94); checks_bytes() (100–103); scan_minutes() (106–125); scan_room() (128–133); spare_scan_schedule() (136–155); ledger_minutes() (158–169); ledger_parts() (175–179); probe_budget() (182–216); class Plan (220–227); scan_plan() (230–245); node_entries() (248–263); speed_note() (266–292); speed_entry_mb() (295–302); speed_daily_mb() (305–309); … |
| `src/xgw/watch/status_page.py` | 488 | Страница статуса для домашней сети: http://<lan_address>:8780/ (раздел 6.8). | token_for() (54–60); ensure_token() (63–69); _esc() (86–87); _core() (90–96); _clock() (99–102); _table() (105–110); _lan_device_routes() (113–127); render_page() (130–304); class _Server (310–315; методов 1); class StatusPage (318–488; методов 11) |
| `src/xgw/watch/status_snapshot.py` | 344 | Чтение, проверка и атомарная запись снимка демона XGW. | load_json_object() (14–19); write_status() (22–23); set_watchdog_failure() (26–37); _displayable_timestamp() (40–49); displayable_events() (52–64); _valid_snapshot_quota() (67–78); _valid_snapshot_subscription() (81–88); _finite_status_number() (98–104); _valid_budget_amounts() (107–110); _valid_snapshot_ledger() (113–124); _valid_snapshot_forecast() (127–136); _snapshot_budget() (139–150); _discard_invalid_measurement_numbers() (153–157); _valid_nonnegative_measurement() (160–165); _valid_probe_host() (168–178); _valid_resolver_result() (181–188); … |
| `src/xgw/watch/target.py` | 394 | Недоступен сам адрес пробы (probe.url), а не серверы. | class Diagnosis (66–78; методов 1); signature() (81–96); failure() (99–106); failure_text() (109–111); dominant() (114–120); sample() (123–136); class Cutoff (139–158; методов 3); diagnosis_order() (161–169); probe_sample() (172–200); base_ping() (210–257); direct_signature() (260–271); diagnose() (274–303); _fallback_file() (309–310); fallback_target() (313–320); _usable() (323–327); _fallback_state() (330–335); … |
| `src/xgw/watch/youtube.py` | 301 | Проверка YouTube через сервер (М3, отчёт freepool-recovery2, решение заказчика 31.10.2026: | class Verdict (74–78); sign_key() (81–83); sign_sample() (86–94); check_sign() (97–118); google() (121–126); reached() (129–131); measurement_key() (134–138); check() (141–186); _speed_file() (189–223); _host_label() (226–230); media_candidates() (233–259); media_plan() (262–273); problem() (276–289); summary() (292–301) |
| `src/xgw/watch/zapret2_control.py` | 489 | Read-only compatibility card for both legacy controllers. No OS calls or probes. | _record() (90–91); _number() (94–95); _probe_metrics() (101–114); probe_tls_wait() (117–133); _range_verified() (136–141); _vpn_attempts() (144–170); transport_probes() (173–200); transport_failure_detail() (203–221); _queue_sample() (224–236); read_probe_budget() (239–246); card() (249–489) |
| `src/xgw/watch/zapret2_management.py` | 207 | Selected-policy commands. No processes, probes or routing changes in HTTP threads. | can_replace_cdn_probe() (22–23); candidate() (26–59); reasons() (62–83); reply() (86–87); admission() (90–94); command() (97–207) |
| `src/xgw/xraycore/__init__.py` | 1 | Пакет работы с Xray-core: бинарник, API, метрики, служба. | — |
| `src/xgw/xraycore/access.py` | 58 | Read accepted TCP destinations and route tags from Xray access records. | class Accepted (15–19); parse_accepted() (22–26); endpoint() (29–38); destination() (41–51); journal_identity() (54–58) |
| `src/xgw/xraycore/api.py` | 329 | Клиент Xray API через официальный CLI `xray api` (без gRPC-зависимостей). | class ApiError (27–28); class BalancerInfo (32–34); parse_balancer_info() (40–67); _parse_balancer_json() (70–82); server_address() (85–87); config_listen() (90–93); listen_path_error() (96–104); applied_listen() (107–113); bounded_run() (122–168); class ApiClient (171–329; методов 16) |
| `src/xgw/xraycore/binary.py` | 363 | Загрузка официального Xray-core с GitHub и проверка установленной версии. | class BinaryError (55–56); class Release (60–63); parse_version() (66–76); require_release_version() (79–84); version_ok() (87–91); min_version_text() (94–95); installed_version() (98–119); has_string() (122–131); _contains_string() (134–143); _requires_flat_settings() (147–148); requires_flat_settings() (151–161); platform_pair() (164–174); pick_asset() (177–183); get_release() (186–216); release_assets() (219–232); release_from_api() (235–244); … |
| `src/xgw/xraycore/metrics.py` | 211 | Метрики Xray: GET /debug/vars → observatory и счётчики. | socket_listen() (32–39); applied_endpoint() (42–59); fetch_applied() (62–66); _read_socket() (69–84); fetch_metrics() (87–102); count_members() (105–113); parse_duration() (116–136); parse_observatory() (139–161); outbound_stats() (164–168); byte_counter() (171–175); proxy_traffic() (178–186); outbound_totals() (189–199); outbound_downlinks() (202–211) |
| `src/xgw/xraycore/service.py` | 602 | Управление процессом/службой Xray. | class XrayServiceError (39–40); class RuntimeIdentity (44–48); _checked_listen() (51–55); class XrayService (58–83; методов 7); _binary_stamp() (86–87); _binary_sha256() (91–108); _binary_fingerprint() (111–119); measurement_generation() (122–149); class SystemdXrayService (152–232; методов 8); class ProcessXrayService (235–301; методов 7); pid_alive() (304–314); _is_zombie() (317–328); class ProcessIdentity (332–338); class IdentityUnknown (341–342); _process_start_ticks() (345–349); _matching_argv0_start() (352–364); … |
| `src/xgw/xraycore/traffic_rpc.py` | 128 | Optional read-only traffic RPC on the applied Xray Unix socket. | _message_types() (19–37); class _StatsClient (40–73; методов 3); class FreshTraffic (76–128; методов 5) |
| `src/xgw/xraycore/update.py` | 343 | `xgw update-xray` — обновление Xray-core с проверкой SHA-256 и `xray run -test`. | _version_text() (39–40); update_xray() (43–58); _update_xray() (61–151); check_new() (154–167); _stamp() (170–175); _preflight_verdict() (178–188); _transition_paths() (191–193); class ConfigChange (197–208; методов 1); _preflight_file() (211–243); preflight_transition() (246–248); prepare_transition() (251–258); _inspect_transition() (261–289); apply_transition() (292–297); restore_transition() (300–327); restart_and_wait() (330–343) |
| `src/xgw/zapret2.py` | 1200 | Выбранные HTTPS-домены через nfqws2; отказ возвращает новые соединения в VPN. | matches() (83–88); validate() (91–161); configured() (164–175); youtube_probe_page_kind() (178–185); probe_expiry() (188–191); probe_lease() (194–199); class _CdnExpiry (203–218; методов 2); _redirect_target() (221–238); class _CdnRedirect (242–245); class _VpnControl (249–253); class ProbeBudget (257–272; методов 2); read_probe_budget() (275–291); probe_charge() (294–298); probe_admission() (301–307); active() (310–312); standalone() (315–316); … |
| `src/xgw/zapret2_bundle.py` | 97 | Проверка и установка готового nfqws2 из дистрибутива, без загрузок и запуска служб. | validate() (20–61); check_install_target() (64–75); install() (78–97) |
| `src/xgw/zapret2_trace.py` | 171 | Обезличенные свидетельства обработки служебного раунда nfqws2 v1.0.7. | parse() (97–116); class Evidence (119–171; методов 5) |
| `vpn_ui/README.md` | 143 | Описание PySide6/PyQt6-комплекта vpn_ui | — |
| `vpn_ui/__init__.py` | 6 | Окно VPN-клиента на Qt6: вёрстка, тема и мост для подключения своего бэкенда. | — |
| `vpn_ui/assets/map_points.json` | 1 | Координаты точек карты (Proton assets) | — |
| `vpn_ui/components/__init__.py` | 1 | Переиспользуемые виджеты, которые рисуют себя сами (QPainter). | — |
| `vpn_ui/components/custom_titlebar.py` | 156 | Шапка окна высотой 38: меню, значок и название слева, кнопки окна справа. | class CaptionButton (14–60; методов 4); class IconLabel (63–81; методов 3); class CustomTitleBar (84–156; методов 5) |
| `vpn_ui/components/feature_tile.py` | 124 | Плитка быстрой функции в правой панели: иллюстрация 28 px и подпись в одну-две строки. | class FeatureTile (12–124; методов 13) |
| `vpn_ui/components/status_badge.py` | 141 | Строка статуса защиты («Защищено» / «Не защищено»), кольцо ожидания и плашка протокола. | status_color() (18–23); class ProgressRing (26–57; методов 5); class StatusIcon (60–79; методов 3); class StatusBadge (82–132; методов 5); class ProtocolPill (135–141; методов 1) |
| `vpn_ui/components/toggle_switch.py` | 92 | Переключатель по эталону: дорожка 40×20, кружок плавно переезжает за 120 мс. | class ToggleSwitch (9–92; методов 9) |
| `vpn_ui/components/traffic_graph.py` | 118 | График скорости: две сглаженные кривые (приём и отдача) с заливкой и сеткой. | nice_ceiling() (17–24); class TrafficGraphWidget (27–118; методов 7) |
| `vpn_ui/core/__init__.py` | 1 | Состояния окна и мост к бэкенду (без вёрстки). | — |
| `vpn_ui/core/bridge.py` | 126 | Единственный контракт между окном и бэкендом. | class VpnUiBridge (24–126; методов 14) |
| `vpn_ui/core/state.py` | 135 | Состояния, которыми бэкенд описывает окну происходящее. Qt здесь не нужен. | class ConnectionState (17–21); class ServerNode (25–41); class TrafficStats (45–51); class FeaturesState (55–69; методов 2); class LocationInfo (73–79); class ConnectionSnapshot (83–88); class UiSettings (92–106; методов 1); format_speed() (109–117); format_bytes() (120–127); best_node() (130–135) |
| `vpn_ui/main_demo.py` | 187 | Запуск окна с имитацией бэкенда: всё можно прокликать без сети и без прав. | demo_servers() (49–76); class MockBackendController (79–155; методов 6); main() (158–183) |
| `vpn_ui/main_xgw.py` | 94 | Рабочее окно из checkout: python3 vpn_ui/main_xgw.py [--theme light]. | _instance_stamp() (11–37); main() (40–85) |
| `vpn_ui/qt.py` | 26 | Единая точка импорта Qt. | — |
| `vpn_ui/theme/__init__.py` | 59 | Текущая тема окна: палитра, шрифты и оповещение виджетов о смене. | class ThemeManager (9–31; методов 3); manager() (34–41); palette() (44–45); qcolor() (48–49); font() (52–56) |
| `vpn_ui/theme/qss_builder.py` | 163 | Глобальный QSS из токенов темы: фоны, кнопки, поля, полосы прокрутки и типографика. | _font() (22–23); combo_controls() (26–33); build() (36–163) |
| `vpn_ui/theme/svg_loader.py` | 112 | Иконки, флаги и иллюстрации: SVG перекрашивается под тему и рисуется чётко при любом масштабе. | clear_cache() (17–18); device_ratio() (21–24); _text() (27–30); icon_file() (33–39); render_svg() (42–57); icon_pixmap() (60–67); load_svg_icon() (70–78); flag_pixmap() (81–91); illustration() (94–105); world_map_svg() (108–112) |
| `vpn_ui/theme/tokens.py` | 217 | Цвета, шрифты и размеры из DESIGN_TOKENS.json (обе темы). Qt здесь не нужен. | class Color (15–30; методов 3); rgb() (33–35); class Palette (39–84); class TextStyle (147–150); class Metrics (165–217) |
| `vpn_ui/verify_layout.py` | 244 | Авторендер четырёх состояний окна и сверка вёрстки с эталонными размерами. | _expect() (44–49); main() (52–227); _ancestors() (230–234); _title() (237–240) |
| `vpn_ui/views/__init__.py` | 1 | Крупные панели окна: левая, карта, карточка подключения, настройки и само окно. | — |
| `vpn_ui/views/connection_card_view.py` | 424 | Центр окна: карточка подключения сверху и сведения о сеансе снизу. | class CardBadge (24–56; методов 4); class FlagStrip (59–82; методов 3); class ConnectionCardView (85–213; методов 4); class DetailRow (216–284; методов 7); class SpeedPanel (287–319; методов 2); class SessionDetailsView (322–424; методов 6) |
| `vpn_ui/views/main_window.py` | 437 | Главное окно: шапка, левая панель, карта с карточкой, правая панель функций и настройки. | prepare_application() (37–42); class WidgetBar (45–84; методов 4); class Backdrop (87–99; методов 2); class SizeGrip (102–114; методов 2); class MainWindow (117–437; методов 29) |
| `vpn_ui/views/map_canvas_view.py` | 288 | Подложка окна: карта мира, отметки стран, свечение по состоянию и затухание к низу. | load_points() (18–20); class MapCanvasView (23–288; методов 24) |
| `vpn_ui/views/settings_drawer_view.py` | 233 | Выдвижная панель настроек: протокол, защита, маршрутизация и оформление. | class SettingsCard (30–55; методов 1); class SettingsDrawerView (58–233; методов 13) |
| `vpn_ui/views/sidebar_view.py` | 611 | Левая панель: поиск, разделы (Страны / Профили / Шлюзы), фильтры и дерево серверов. | class NavButton (32–84; методов 5); class PivotTab (87–130; методов 5); class ServerRow (133–272; методов 10); class SearchBox (275–307; методов 3); class NoticeCard (310–338; методов 2); class SidebarView (341–611; методов 16) |
| `vpn_ui/xgw/__init__.py` | 1 | Рабочее окно XGW: реальные данные локальной панели, без MockBackend. | — |
| `vpn_ui/xgw/backend.py` | 303 | Один ApiClient: аутентификация, свежесть и намерения, подтверждаемые демоном. | class GuardedApiClient (16–30; методов 1); class XgwBridge (33–303; методов 21) |
| `vpn_ui/xgw/catalog.py` | 127 | Отображение каталога XGW без Qt и без собственных правил выбора VPN. | class Source (14–18); class Entry (22–36); _country() (39–43); _number() (46–49); catalog() (52–101); filtered() (104–127) |
| `vpn_ui/xgw/locations.py` | 164 | Country groups and recent connections in the existing XGW catalog. | short_name() (14–21); class Locations (24–164; методов 6) |
| `vpn_ui/xgw/overview.py` | 185 | Сводка главного экрана из подтверждённого API; без сетевых действий и Qt. | class Status (19–22); zapret_status() (25–50); guard_status() (53–67); class WanSample (71–101; методов 2); class Overview (105–116); _member_probe_summary() (119–133); overview() (136–185) |
| `vpn_ui/xgw/panels.py` | 587 | Карточки с действительным состоянием шлюза в стиле Proton VPN для Windows. | class Card (20–124; методов 5); plain_label() (127–133); class Metric (136–195; методов 8); class Details (198–347; методов 6); class WidgetBar (350–459; методов 5); class Settings (462–587; методов 5) |
| `vpn_ui/xgw/sidebar.py` | 861 | Подписки над серверами. Просмотр и выбор маршрута — разные действия. | country_name() (31–48); class ServerDetails (51–128; методов 4); rating_text() (131–132); class Sidebar (135–861; методов 32) |
| `vpn_ui/xgw/tools_window.py` | 372 | Разделы управления XGW, встроенные в главное окно в стиле WinUI 3 NavigationView. | class ToolsWindow (32–372; методов 17) |
| `vpn_ui/xgw/window.py` | 502 | Оформление Proton с каталогом, встроенными разделами и семантикой XGW. | class XgwWindow (17–502; методов 36) |

### 2.2. Тесты и тестовая обвязка

| Путь | Строк | Роль / что проверяет | Тестовые функции (кол-во; примеры) |
|---|---:|---|---|
| `tests/conftest.py` | 232 | ; helpers: qapp, close_qt, pytest_addoption, _forbidden, pytest_configure, _portable_guard, _isolate_xgw_logging, _no_github | — |
| `tests/fake_tailscale.py` | 218 | CLI `tailscale` для панели — в памяти: что печатают `status --json`, `debug prefs`, | — |
| `tests/fakenet.py` | 352 | Подмена ядра для тестов сети: понимает те команды nft и ip, которыми пользуется XGW. | — |
| `tests/fakesys.py` | 322 | Подмена системы для тестов установки: nmcli, systemctl, ufw, apt, useradd и; helpers: terse | — |
| `tests/fakexray.py` | 41 | Применённый конфиг Xray для тестов — тот, с которым ядро запущено.; helpers: applied_config, write | — |
| `tests/fixtures/freepool/igareck-black-all.txt` | 13 | Фикстуры/эталонные данные | — |
| `tests/fixtures/freepool/igareck-black-vless.txt` | 12 | Фикстуры/эталонные данные | — |
| `tests/fixtures/freepool/mahdibland-eternity.txt` | 5 | Фикстуры/эталонные данные | — |
| `tests/fixtures/freepool/vpnbook-outline.html` | 1 | Фикстуры/эталонные данные | — |
| `tests/fixtures/freepool/vpngate.html` | 73 | Фикстуры/эталонные данные | — |
| `tests/fixtures/golden/full_config.json` | 447 | Фикстуры/эталонные данные | — |
| `tests/fixtures/golden/vless_reality.outbound.json` | 28 | Фикстуры/эталонные данные | — |
| `tests/fixtures/gui/pool-work.json` | 5 | Фикстуры/эталонные данные | — |
| `tests/fixtures/gui/state-cores.json` | 896 | Фикстуры/эталонные данные | — |
| `tests/fixtures/gui/state-empty.json` | 212 | Фикстуры/эталонные данные | — |
| `tests/fixtures/gui/state-reserve.json` | 685 | Фикстуры/эталонные данные | — |
| `tests/fixtures/gui/state-stranded.json` | 888 | Фикстуры/эталонные данные | — |
| `tests/fixtures/gui/state-trouble.json` | 882 | Фикстуры/эталонные данные | — |
| `tests/fixtures/gui/state-tspu.json` | 975 | Фикстуры/эталонные данные | — |
| `tests/fixtures/gui/state-work.json` | 888 | Фикстуры/эталонные данные | — |
| `tests/fixtures/gui/traffic-work.json` | 20 | Фикстуры/эталонные данные | — |
| `tests/fixtures/qr_golden.json` | 1 | Фикстуры/эталонные данные | — |
| `tests/links.py` | 123 | Фейковые ссылки с адресами 203.0.113.0/24 и *.example.com (данные только тестовые).; helpers: _fake_pbk, _vmess_link, _ss_userinfo, _ss_old | — |
| `tests/panel_demo.py` | 812 | Панель XGW на выдуманных данных — чтобы посмотреть на неё без шлюза и без root.; helpers: _servers, _tspu_fields, snapshot, _tspu_status, app_forwarder, build, phone_gateway, demo_netcheck | — |
| `tests/panel_server_tabs_browser.py` | 516 | Verify server tab keyboard behavior in a real browser against the loopback demo.; helpers: open_demo, check_baseline, check_served_assets, check_candidate, check_action_tooltips, check_pool_status, check_pool_focus_refresh, check_subscription_focus_refresh | — |
| `tests/phone_client.py` | 171 | Клиент API приложения XGW — то, что будет делать приложение для Android: привязка по; helpers: signed_text, _load, main | — |
| `tests/pins.py` | 33 | Хеш открытого ключа сертификата — так sing-box закрепляет сертификат сервера (pks).; helpers: _tlv, spki_pin | — |
| `tests/ports.py` | 42 | Свободный порт для тестов.; helpers: _free, free_port | — |
| `tests/requirements-ci.txt` | 2 | Зависимости CI | — |
| `tests/run_archive_gui.sh` | 74 | Скрипт запуска тестового контура | — |
| `tests/run_daemon_contracts.sh` | 77 | Скрипт запуска тестового контура | — |
| `tests/run_unit_ci.sh` | 150 | Скрипт запуска тестового контура | — |
| `tests/stand/doh_origin.py` | 58 | HTTPS-резолвер изолированного стенда с ответом только для VPN-выхода.; helpers: main | — |
| `tests/stand/download.py` | 54 | Клиент стенда: загрузка через http-прокси Xray (http-in или probe-inbound).; helpers: main | — |
| `tests/stand/fake_tailscale_cli.py` | 62 | CLI `tailscale` для стенда — без tailscaled: состояние узла в файле XGW_FAKE_TAILSCALE; helpers: main | — |
| `tests/stand/freepool_sstp.py` | 118 | Штатные sstpc и pppd Ubuntu: путь учётных данных до парсера PPP на loopback.; helpers: run_isolated, check_packages | — |
| `tests/stand/freeze_relay.py` | 317 | «Замораживающее» реле — модель ТСПУ перед VPN-сервером.; helpers: _starts_small_hello, _has_records, _tiny_hello, _hello_name, _close, _address, main | — |
| `tests/stand/lan_client.py` | 254 | Клиент стенда — «устройство в Wi-Fi»: то, что на настоящей машине делают; helpers: _dns_query, _dns_addresses, resolve, do_dns, do_get, _dhcp_options, do_dhcp, main | — |
| `tests/stand/machine.py` | 486 | Одноразовая «машина» для проверки установки: контейнер systemd-nspawn.; helpers: _remove, xgw_profile_files, scrub_host_xgw, mask_host_services, unavailable, _run, copy_core_files, offline_core_version | — |
| `tests/stand/netns.py` | 108 | Сетевые пространства имён стенда (Linux, root).; helpers: available | — |
| `tests/stand/origin.py` | 203 | «Интернет» стенда: HTTP-origin и DNS-заглушка в одном процессе.; helpers: dns_answer, serve_dns, main | — |
| `tests/stand/panel_client.py` | 79 | Клиент панели XGW для стенда. Системный ключ используется локально; helpers: request, session_cookie, main | — |
| `tests/stand/stand.py` | 784 | Стенд XGW: «интернет» с замораживающим провайдером и шлюз на настоящем Xray.; helpers: free_block, wait_for | — |
| `tests/stand/test_machine.py` | 1842 | Этап 4 на «одноразовой машине»: установка, работа после перезагрузки, удаление.; helpers: _snapshot, gw, _xgw, _state, _exit_ip, _active, _xray_main_pid, _assert_xray_service | 29 — test_first_run_creates_the_config_and_changes_nothing_else(), test_install_without_a_subscription_holds_traffic(), test_panel_is_reachable_only_from_the_machine_itself_and_with_a_session(), test_local_admin_access_survives_reboot_before_the_first_subscription(), test_sign_in_again_opens_a_one_time_link_in_the_users_browser() … |
| `tests/stand/test_stand.py` | 529 | Проверки стенда (раздел 9 ТЗ), этап 2: переключение с «замороженного» узла,; helpers: stand, _members, _up, _make_fastest, priced_stand | 9 — test_frozen_node_is_dropped_within_two_cycles(), test_head_probe_keeps_frozen_node(), test_subscription_change_applies_without_dropping_connections(), test_priority_levels_go_down_when_the_top_is_dead_and_come_back(), test_limited_servers_take_over_while_the_unlimited_are_dead_and_give_back() … |
| `tests/stand/test_stand_dns_route.py` | 113 | Observe protected and explicitly direct DNS at the peer of an isolated gateway. | 1 — test_dns_route_survives_wan_change_and_is_fail_closed() |
| `tests/stand/test_stand_docker.py` | 274 | Контейнеры Docker за шлюзом (F4 отчёта о живой машине 14.10): их трафик — через VPN.; helpers: _ip, stand | 5 — test_container_goes_through_vpn_and_its_published_port_still_answers(), test_docker_installed_after_xgw_is_picked_up_by_the_daemon(), test_after_a_reboot_the_tun_of_the_containers_has_its_address(), test_containers_can_be_left_outside_the_vpn(), test_containers_do_not_leak_in_blocked_mode() |
| `tests/stand/test_stand_ipv6.py` | 233 | Проверки стенда: IPv6 самой машины через Xray (network.ipv6 = "proxy", этап 5).; helpers: _stand, gateway, _capture, _table6, _v6_rules | 7 — test_gateway_ipv6_goes_through_vpn_and_dns_is_answered_by_xray(), test_ipv6_is_not_captured_but_closed_when_it_is_not_proxied(), test_ipv6_follows_enable_disable_and_net_down(), test_ipv6_is_fail_closed(), test_gateway_ipv6_loopback_is_not_reachable_through_direct() … |
| `tests/stand/test_stand_lan.py` | 875 | Проверки стенда из LAN (раздел 9 ТЗ), этап 3: перехват TPROXY, DNS через Xray,; helpers: gateway, _run_bridge_as_service_user, _capture, _bridge_udp_recaptured, _bridge_dials, _pinned_bridge_https, watched, _rules_back | 18 — test_lan_device_goes_through_vpn_and_dns_is_answered_by_xray(), test_lan_survives_src_valid_mark(), test_lan_https_attributes_real_tproxy_socket(), test_bypass_host_goes_direct(), test_gateway_own_traffic_is_captured() … |
| `tests/stand/test_stand_parts.py` | 390 | Части стенда сами по себе — без Xray и без root: реле, origin, DNS-заглушка.; helpers: _spawn, upstream, relay, _read, _read_all | 16 — test_gateway_rejects_long_api_socket_path_before_start(), test_gateway_stops_after_setup_failure(), test_relay_pass(), test_relay_passes_server_close_to_client(), test_relay_passes_client_close_to_server() … |
| `tests/stand/test_stand_server_dns.py` | 125 | Холодный и тёплый старт с настоящими TLS-резолвером и VPN-выходом стенда.; helpers: _config, _hosts | 1 — test_vpn_server_dns_refreshes_over_tls_and_survives_warm_restart() |
| `tests/stand/test_stand_singbox.py` | 424 | Второе ядро (0.1.12) на живых Xray 26.10.10 и sing-box 1.14.3.; helpers: stand, _config, _entry, _pin_and_fetch, _pin_and_fetch_cli, _events | 9 — test_servers_that_only_singbox_can_run_carry_the_traffic(), test_blocked_singbox_server_is_moved_to_the_fragmenting_profile(), test_dual_server_is_pinned_to_singbox_and_back_without_restarts(), test_daemon_restarts_singbox_when_it_dies(), test_lan_device_goes_through_a_singbox_server_with_capture_on() … |
| `tests/stand/test_stand_tailscale.py` | 581 | Проверки стенда: Tailscale рядом с XGW (Т1 `TAILSCALE_MINIAPP_PLAN.md`, раздел 2.5).; helpers: _ip, _tailscale, _stand, _magic_dns, _tailnet, _route, _panel, _service_sandbox | 8 — test_tailscaled_goes_direct_and_magic_dns_is_not_captured(), test_blocked_keeps_tailscale(), test_ipv6_off_closes_ipv6_but_not_the_tailnet(), test_route_vpn_follows_xray(), test_panel_answers_the_tailnet_host_only_while_serve_is_on() … |
| `tests/stand/test_stand_tun.py` | 321 | Проверки стенда: трафик самой машины через TUN-интерфейс (capture.method = "tun").; helpers: _stand, gateway, _capture, _link, _routes, _rules, _watch_switch | 8 — test_gateway_traffic_goes_through_tun_and_lan_stays_on_tproxy(), test_tun_is_fail_closed_and_recovers_when_xray_returns(), test_tun_follows_enable_disable_and_net_down(), test_method_can_be_switched_both_ways(), test_ipv6_of_the_machine_goes_through_the_same_tun() … |
| `tests/stand/wave3_enable_probe.py` | 631 | Один enable и автономные безопасные агрегаты внутри независимого окна25с.; helpers: read_json, timeout, consume, fetch, probe, baseline, permit, observe | — |
| `tests/stand/wave3_safety.py` | 398 | Локальная страховка только для согласованного короткого теста wave3j.; helpers: atomic, save, call, prepare, restore, watch, window, launch | — |
| `tests/stand/wave3_smoke.py` | 193 | Small Linux-only gate. Must run via unshare -n; no host routes/rules/users changed.; helpers: run | — |
| `tests/test_acceptance_gate.py` | 126 | Acceptance must not classify a different assertion as an old failure.; helpers: junit | 8 — test_identical_failure_accepts_only_checkout_prefix_difference(), test_new_or_changed_failure_blocks(), test_missing_case_or_new_skip_cannot_waive_a_test(), test_empty_or_ambiguous_junit_is_rejected(), test_incomplete_junit_counters_are_rejected() … |
| `tests/test_align_main_helper.py` | 119 | Форматы продукта и замер без прежнего отсечения loaded через восемь секунд.; helpers: saved | 6 — test_health_uses_product_json_not_state_name(), test_guard_product_nft_format_and_previous_public_counts(), test_source_inventory_rejects_extra_installed_file(), test_loaded_records_nine_seconds_without_rejecting(), test_snapshot_keeps_guard_when_diag_json_is_invalid() … |
| `tests/test_api_integration.py` | 656 | Интеграционный тест Xray API на живом процессе.; helpers: _outbound, runtime | 10 — test_xray_intercepted_dns_rejects_non_address_queries_locally(), test_xray_dns_query_strategy_on_loopback(), test_balancer_info(), test_freepool_pin_generation_with_real_xray_restart(), test_socks_bridge_matches_uses_real_handler_settings() … |
| `tests/test_api_socket.py` | 123 | API Xray — Unix-сокет, а не порт на 127.0.0.1 (четвёртый аудит 0.2.0, ASSUMPTIONS п. 253): | 6 — test_config_api_listens_on_the_socket_by_default_and_on_the_given_path(), test_api_address_follows_the_applied_config(), test_xray_api_is_called_with_the_socket_address(), test_process_service_makes_the_socket_dir_and_drops_a_stale_socket(), test_process_service_rejects_long_api_path_before_start_or_stop() … |
| `tests/test_appapi.py` | 954 | API приложения XGW для Android (А1 `ANDROID_APP_PLAN.md`): привязка телефона по QR,; helpers: book, _headers, api, _pair, card_rig, _act, _phones | 50 — test_signed_request_is_not_accepted_twice_even_after_restart(), test_pairing_code_works_once_and_for_ten_minutes(), test_wrong_codes_do_not_kill_the_qr(), test_signature_time_replay_and_revoke(), test_client_signs_the_same_text_as_the_gateway() … |
| `tests/test_applier.py` | 697 | Тесты Applier: путь API, отложенный перезапуск, срочный, откат last-good.; helpers: _valid, _no_host_sysctl, env, _applier, _on_disk, _with_extra_outbound, _needs_restart, _with_routing_change | 33 — test_api_path_promotes_files(), test_api_only_changes_routing_without_restart(), test_api_only_refuses_what_would_need_a_restart(), test_api_only_refuses_a_stale_base_and_a_dirty_core(), test_api_only_api_error_restores_routing_without_restart() … |
| `tests/test_apply_live.py` | 322 | Применение конфига на живом Xray: генератор → Applier → `xray api`.; helpers: _live_config, live | 7 — test_xray_accepts_subscription_finalmask_and_mldsa65_verify_key(), test_installed_version_and_validation(), test_standalone_sniffing_routes_by_sni_preserving_original_ip(), test_core_facts_the_code_relies_on(), test_apply_through_api_then_restart() … |
| `tests/test_audit_host_observe.py` | 134 | The audit uses only wake timings observed inside the sampling window.; helpers: observer | 3 — test_watchdog_audit_counts_each_generation_and_sequence_once(), test_watchdog_audit_distinguishes_absent_wake_data(), test_watchdog_audit_counts_completions_from_tick_records() |
| `tests/test_background_build_helper.py` | 422 | Узкая проверка возврата двух файлов. Никаких команд машины.; helpers: load, use_fixture_owner, prepare_fixture, timing_fixture | 24 — test_atomic_write_retains_target_and_allows_retry(), test_partial_copy_restores_both_files(), test_changed_settings_or_transport_refuse_acceptance(), test_failed_baseline_leaves_no_directory_then_degraded_prepares(), test_failed_prepare_copy_cleans_only_its_temporary_directory() … |
| `tests/test_binary.py` | 277 | Тесты загрузчика Xray: версии, выбор файла релиза, SHA-256 (без сети). | 11 — test_parse_version(), test_version_ok(), test_pick_asset_case_insensitive(), test_verify_sha256(), test_verify_sha256_reads_only_the_sha256_line() … |
| `tests/test_build_release.py` | 383 | Check the Linux archive's input contract without requiring a native C toolchain.; helpers: checkout, release_builder | 12 — test_release_archive_contains_only_declared_sources(), test_vendor_sources_are_verified_against_pinned_git_objects(), test_missing_gui_resource_stops_staging(), test_release_manifest_requires_runtime_files(), test_new_python_source_must_be_declared_in_release() … |
| `tests/test_cdn_queue_observation.py` | 73 | ; helpers: boundary | 3 — test_only_counters_bracketing_the_direct_probe_are_reported(), test_queue_snapshot_rejects_ambiguous_windows(), test_snapshot_checks_selected_owner_against_daemon_journal() |
| `tests/test_cdn_tcp_observation.py` | 377 | Evidence from only the new marked socket owned by the sampled Xray process.; helpers: listing, socket_row | 16 — test_last_established_sample_distinguishes_ack_retransmit_and_data(), test_tcp_observation_requires_owner_unique_socket_and_late_coverage(), test_tcp_timing_only_uses_samples_taken_in_the_transfer_window(), test_duplicate_rows_in_one_poll_do_not_supply_multiple_tcp_observations(), test_tcp_coverage_distinguishes_syn_sent_from_established_without_tcp_info() … |
| `tests/test_checks.py` | 808 | Детектор «тишины» и классификация сканов — на локальных фейковых серверах.; helpers: serve, unbuffered_loopback, _get, tls_files, _cancel_after, _read | 43 — test_full_download_ok(), test_headers_split_between_packets(), test_freeze_detected_as_stall(), test_silence_after_headers_is_stall_before_body(), test_silence_before_headers_is_stall_before_body() … |
| `tests/test_cli.py` | 166 | Сквозные тесты xgw generate без сети: manual-ссылки и подписки из файла.; helpers: root, _write_config, _manual, _subscription, _generate | 10 — test_generate_manual_only(), test_generate_no_servers_fails(), test_generate_does_not_touch_applied_config(), test_broken_subscription_falls_back_to_cache(), test_subscription_failure_without_cache_fails() … |
| `tests/test_cli_commands.py` | 1154 | Команды этапа 2: apply, status, servers, probe, pin/unpin, run — на подменённом ядре.; helpers: gateway, _alive, _fake_scans, network | 62 — test_priority_is_set_by_tag_fingerprint_or_name(), test_apply_reports_api_path(), test_apply_now_forces_restart(), test_apply_deferred_explains_how_to_force(), test_apply_failure_exit_code() … |
| `tests/test_config.py` | 584 | Тесты загрузки config.toml: значения по умолчанию, неизвестные ключи, типы.; helpers: _load_text, _media | 40 — test_singbox_api_requires_an_unprivileged_port(), test_singbox_api_accepts_unprivileged_port_boundaries(), test_fragment_and_bbr_defaults_and_bad_values(), test_quic_buffer_tuning_requires_an_explicit_boolean(), test_minimal_file_gives_defaults() … |
| `tests/test_conncheck.py` | 146 | Адрес проверки связности NetworkManager для исключения в барьере (net/conncheck.py).; helpers: _run, _missing, _scheduler, _wait | 6 — test_uri_from_busctl_and_plain_text(), test_refresh_writes_public_ipv4_only_and_removes_when_check_is_off(), test_daemon_writes_file_and_reloads_rules_in_one_step(), test_slow_lookup_is_not_doubled(), test_old_generation_is_not_published() … |
| `tests/test_convert.py` | 410 | Один сервер — два ядра (0.1.12): перевод Xray ↔ sing-box и ссылки серверов, которые умеет только; helpers: _capability, _body | 32 — test_vless_with_websocket_and_tls_is_translated(), test_reality_with_vision_keeps_flow_and_keys(), test_json_finalmask_stays_with_xray_and_keeps_its_transport_settings(), test_default_fingerprint_is_chrome_like_in_xray(), test_transports_that_sing_box_lacks_stay_with_xray() … |
| `tests/test_cores.py` | 2327 | Обновление ядер из панели (cores.py, ASSUMPTIONS п. 234): выпуски на GitHub, задание службе; helpers: _xray_release, _singbox_release, _events, github, _paths, gw, xray_format_upgrade, _assert_boot_sandbox | 89 — test_xray_offer_includes_prereleases_and_needs_a_dgst_file(), test_singbox_offer_is_stable_only_and_needs_a_hash(), test_the_pinned_singbox_hash_belongs_to_its_own_version_only(), test_check_finds_a_new_release_and_tells_about_it_once(), test_core_check_ignores_damaged_assets_and_keeps_valid_releases() … |
| `tests/test_cost.py` | 111 | Стоимость серверов: лимит подписки, множитель расхода в имени, классы (cost.py).; helpers: _node | 7 — test_multiplier_is_read_from_the_server_name(), test_multiplier_pattern_is_configurable_and_can_be_switched_off(), test_limited_subscriptions_are_those_with_a_traffic_total(), test_costs_zero_for_unlimited_and_the_multiplier_for_limited(), test_classes_put_priority_before_cost() … |
| `tests/test_cpu_snapshot_helper.py` | 91 | Формат Linux stat, маскирование трёх источников и суточные единицы бюджета. | 5 — test_stat_parser_handles_spaces_parentheses_and_reuse_identity(), test_names_are_loaded_from_inventory_status_and_readonly_database(), test_budget_keeps_daily_quota_and_monthly_share_without_names(), test_helpers_have_no_invisible_format_characters_or_bom(), test_cpu_units_keep_machine_and_single_core_separate() |
| `tests/test_daemon.py` | 5251 | Демон: шаг watchdog на подменённых сигналах — состояния, обновление подписки,; helpers: _inventory, daemon, _started, _finish_queued_rotation, _fingerprint, _by_level, _stranded_events, _mixed_inventory | 194 — test_first_tick_builds_and_starts(), test_healthy_tick_scans_spares_and_writes_status(), test_scan_does_not_block_watchdog(), test_dead_member_is_replaced_after_rotate_after_min(), test_dead_member_with_a_spare_of_its_class_keeps_the_usual_text() … |
| `tests/test_daemon_main.py` | 1215 | Основной сервер (0.1.9): демон выбирает самый быстрый из серверов в работе, закрепляет; helpers: _free_inventory, _config, _make, paths, daemon, _start, _step, _settle | 43 — test_main_is_the_fastest_and_every_live_server_is_measured_hourly(), test_main_is_not_changed_for_a_small_gain_or_before_the_hold(), test_dead_main_is_replaced_at_once_and_not_taken_back(), test_failed_download_moves_the_main_and_a_second_failure_hands_back_to_the_core(), test_manual_pin_wins_and_the_main_returns_after_it() … |
| `tests/test_desktop.py` | 91 | Рабочий стол Ubuntu: кто запустил команду от root, браузер в его сеансе, окно пароля. | 6 — test_invoking_user_comes_from_pkexec_first_then_sudo(), test_invoking_user_is_unknown_for_root_and_plain_runs(), test_graphical_session_is_seen_in_the_user_manager(), test_browser_opens_in_the_users_session_and_the_code_stays_out_of_errors(), test_notify_goes_to_the_users_session_from_root() … |
| `tests/test_desync_cache.py` | 227 | ; helpers: trial, capture | 11 — test_lookup_expires_at_older_pass_and_rejects_changed_history_or_clock(), test_rebuild_uses_only_exact_ip_and_latest_independent_wins(), test_held_out_scopes_measure_false_hits_and_do_not_look_ahead(), test_rejects_a_duplicate_recording(), test_history_excludes_pre_fix_measurements() … |
| `tests/test_desync_event_socket.py` | 175 | ; helpers: journal | 7 — test_event_socket_serves_cursor_after_clean_restart(), test_cursor_replay_gap_restart_and_future_cursor_are_distinct(), test_transport_filters_unknown_fields_and_rejects_stale_and_corrupt_journals(), test_queue_drop_events_and_sampling_remain_bounded_and_backward_compatible(), test_worker_fault_exports_only_allowlisted_reason() … |
| `tests/test_desync_experiment.py` | 238 | Portable contracts only. Real packet/media acceptance is in the handoff.; helpers: spec, measurement, early_record, record, installation | 15 — test_context_isolation_and_prefix_is_only_a_grouping_hint(), test_private_url_stays_in_config_and_ipv6_resolve_is_bracketed(), test_invalid_experiment_rejected(), test_sustained_requires_time_bytes_protocol_media_and_progress(), test_early_pauses_distinguish_recovery_and_end_without_progress() … |
| `tests/test_desync_flowseal.py` | 322 | ; helpers: _run_generator | 14 — test_reviewed_profiles_reference_pinned_files_and_keep_http_tls_separate(), test_catalog_sections_preserve_order_exclusions_split_positions_and_ip_id(), test_alt9_branch_order_and_tls_auto_literals_are_stable(), test_generator_checks_frozen_files_and_rejects_unverified_bat(), test_generator_rejects_cutoff_in_a_translated_section() … |
| `tests/test_desync_jobs.py` | 700 | Durable job transitions. Real flock runs on Ubuntu; Windows checks policy logic only.; helpers: job_store, start | 25 — test_matrix_report_validates_one_job_and_two_distinct_https_rounds(), test_matrix_replay_ranks_from_round_one_and_measures_cost_in_round_two(), test_matrix_replay_does_not_guess_expiry_or_transport_failure_without_evidence(), test_matrix_counts_only_separate_verified_ranges_in_a_restored_job(), test_complete_matrix_restores_policy_and_preserves_unrelated_fields() … |
| `tests/test_desync_lan_control.py` | 141 | ; helpers: log_entry | 6 — test_lan_https_matches_original_peer_or_sniffed_hostname(), test_lan_https_requires_client_next_hop_and_usable_socket(), test_lan_https_can_report_route_with_incomplete_http_and_rejects_ambiguous_logs(), test_lan_https_sample_uses_one_bounded_unproxied_request_and_checks_next_hop(), test_require_vpn_checks_https_and_route_without_changing_default() … |
| `tests/test_desync_monitor_budget.py` | 105 | Accounting evidence distinguishes archived status from observed new charges.; helpers: sample | 6 — test_monitor_budget_confirms_rollover_and_separate_daily_charges(), test_monitor_budget_distinguishes_zero_charge_from_unavailable_snapshots(), test_monitor_budget_rejects_inconsistent_or_non_integer_counters(), test_monitor_budget_does_not_bridge_gaps_or_policy_and_limit_changes(), test_monitor_budget_does_not_bridge_errors_or_recount_clock_and_counter_backtracks() … |
| `tests/test_desync_monitor_expiry.py` | 103 | ; helpers: sample | 7 — test_monitor_cdn_expiry_waits_for_daemon_reaction_without_double_counting(), test_monitor_cdn_expiry_requires_bounded_matching_adjacent_samples(), test_monitor_cdn_expiry_distinguishes_boundary_from_fresh_daemon_status(), test_monitor_cdn_expiry_stops_waiting_after_an_api_gap(), test_monitor_cdn_expiry_distinguishes_blocked_and_unknown_reactions() … |
| `tests/test_desync_monitor_policy.py` | 71 | ; helpers: sample, pending, run | 4 — test_counts_applied_policy_changes_without_exposing_fingerprints(), test_legacy_engine_setting_remains_unknown(), test_clears_policy_chain_on_gap_or_inconsistent_confirmation(), test_conflicting_pending_revisions_and_overlong_pending_interval_are_not_counted() |
| `tests/test_desync_monitor_queue.py` | 235 | ; helpers: sample, row, summarize | 13 — test_monitor_uses_kernel_sample_time_and_exports_only_aggregate_drops(), test_monitor_does_not_add_drops_across_discontinuities(), test_monitor_distinguishes_measured_zero_from_unavailable_counters(), test_monitor_reports_observed_peak_pending_separately_from_loss(), test_monitor_whitelists_the_effective_strategy() … |
| `tests/test_desync_monitor_recovery.py` | 98 | ; helpers: sample, summarize | 6 — test_monitor_counts_sampled_returns_once_and_aggregates_allowlisted_fields(), test_monitor_requires_a_new_matching_daemon_status_in_a_bounded_window(), test_monitor_does_not_infer_a_transition_across_an_intervening_sample(), test_monitor_counts_retry_stages_and_repeated_preparing_snapshot(), test_monitor_requires_a_contiguous_ordered_retry_within_one_window() … |
| `tests/test_desync_route_evidence.py` | 922 | ; helpers: snapshot | 25 — test_delta_separates_direct_and_both_vpn_cores_and_does_not_assume_missing_zero(), test_rejects_restart_config_change_and_counter_reset(), test_cdn_access_match_uses_socket_window_and_xray_epoch(), test_xray_reload_trial_matches_only_the_current_connect(), test_live_snapshots_compare_reformatted_config_and_reject_routing_order_changes() … |
| `tests/test_desync_schema.py` | 354 | Windows-safe policy tests; local files only, Linux locks explicitly mocked.; helpers: installer | 22 — test_lossless_idempotent_branch_roundtrip(), test_config_defaults_match_legacy_defaults(), test_legacy_compare_strategy_preserved_but_requires_supported_trace(), test_dormant_strategy_loads_losslessly_and_confirms_off(), test_dormant_strategy_with_no_trace_cannot_be_enabled_in_compare() … |
| `tests/test_desync_shadow.py` | 86 | ; helpers: sample | 5 — test_alerts_follow_progress_and_each_threshold_fires_once(), test_excludes_non_starvation_even_for_long_intervals(), test_does_not_merge_two_short_windows(), test_idle_or_missing_cdp_metrics_do_not_attribute_the_cause(), test_reads_both_recording_formats_and_rejects_a_repeated_clock() |
| `tests/test_desync_standalone.py` | 112 | ; helpers: _standalone | 6 — test_build_without_servers_is_closed_until_queue_is_ready(), test_standalone_cannot_silently_fall_through_to_engine(), test_standalone_config_loads_with_no_probe_urls(), test_fresh_assembly_skips_subscriptions(), test_standalone_waits_before_open_and_closes_after_worker_failure() … |
| `tests/test_desync_tournament.py` | 107 | ; helpers: results | 6 — test_matrix_adds_only_matching_geometry_to_existing_fakes(), test_stops_on_cancel_and_budget_and_mirrors_the_window_order(), test_replay_detects_a_hidden_winner_and_displays_true_saved_cost(), test_failed_bases_fall_back_to_full_and_missing_or_changed_context_stays_unknown(), test_rejects_invalid_trial_order_duplicate_recording_and_overlap() … |
| `tests/test_desync_vpn_control.py` | 200 | ; helpers: applied_config, rig, record | 9 — test_vpn_control_only_uses_unambiguous_pinned_listeners(), test_vpn_control_distinguishes_absent_members_from_missing_probe_listeners(), test_vpn_control_requires_one_public_address(), test_vpn_control_preview_sends_no_requests(), test_vpn_control_runs_bounded_separate_requests_and_redacts_results() … |
| `tests/test_desync_worker.py` | 595 | ; helpers: stall_runtime | 19 — test_systemd_main_pid_and_netlink_port_id_are_distinct(), test_failed_selected_start_retains_slot_until_its_stop_is_confirmed(), test_active_peer_unit_is_not_taken_over_after_daemon_restart(), test_clients_record_only_owner_transitions_for_their_lease(), test_worker_start_is_first_verification_within_each_reservation() … |
| `tests/test_diag.py` | 1095 | `xgw diag` на подставной системе: вердикты и советы.; helpers: box, _by_name, _journal_box, _singbox | 52 — test_render_counts_levels_and_shows_advice(), test_diag_reads_quic_buffers_and_wan_qdiscs_without_writing(), test_diag_marks_absent_or_invalid_buffer_and_unreadable_qdisc(), test_diag_reads_gro_on_routing_interfaces_without_writing(), test_gro_unknown_or_unfavorable_flags_warn() … |
| `tests/test_diag_limit.py` | 136 | Волна 1б (ASSUMPTIONS п. 332): проверка адреса проб — не больше двух запросов сразу, общий; helpers: daemon, _nodes, _probe | 5 — test_probe_sample_runs_two_at_a_time(), test_deadline_and_stop_leave_probes_unstarted(), test_expired_deadline_is_neither_target_ok_nor_dead_servers(), test_one_answer_settles_an_incomplete_check(), test_incomplete_check_holds_scans_and_replacements() |
| `tests/test_diff.py` | 185 | Тесты сравнения конфигов: путь API против полного перезапуска (ТЗ 6.7/9).; helpers: _current, json_copy | 12 — test_identical_configs_unchanged(), test_new_outbound_and_probe_go_through_api(), test_removed_outbound_is_rmo(), test_dns_change_requires_restart(), test_server_dns_expiry_alone_does_not_require_restart() … |
| `tests/test_dualcore.py` | 1080 | Два ядра (0.1.12): сборка конфигов Xray и sing-box вместе, профили обхода, лестница при; helpers: _inventory, dual, _start, _jam, _rescan, _walk, _has, _restart | 41 — test_ephemeral_singbox_probe_keeps_mark_while_main_service_uses_uid_bypass(), test_servers_only_singbox_can_run_get_a_bridge_and_the_rest_stay_on_xray(), test_without_singbox_those_servers_are_left_out_and_counted(), test_mode_xray_keeps_singbox_out_even_when_it_is_installed(), test_dual_servers_get_all_their_variants_in_advance() … |
| `tests/test_engine.py` | 748 | Сборка конфига: карантин доменов, которых нет в DNS, и сводка разбора подписок.; helpers: _vless, _inventory, paths, dns, _assemble, _subscription_body, _stub_fetch, _load_subscription | 30 — test_vpn_server_dns_warm_and_cold_start(), test_vpn_server_dns_cache_never_overrides_direct_answer_or_nxdomain(), test_server_with_a_dead_domain_is_set_aside_and_not_asked_again(), test_server_dns_refreshes_through_tunnel_when_direct_dns_fails(), test_server_dns_does_not_repin_undated_applied_address_after_restart() … |
| `tests/test_events.py` | 494 | События сети, сна и правил (watch/events.py): разбор строк, debounce, перезапуск; helpers: _events, _wait, _root_tools | 17 — test_parse_net_picks_events_worth_a_step(), test_parse_rules_reacts_to_removals_from_xgw_tables(), test_parse_sleep_tells_resume_from_suspend(), test_one_burst_wakes_once(), test_second_burst_within_the_window_wakes_at_its_end() … |
| `tests/test_exit_node.py` | 232 | Шлюз — выходной узел tailnet (ASSUMPTIONS п. 230): интернет устройств tailnet через Xray; helpers: _set, gateway, rig, _card | 9 — test_tailnet_internet_goes_through_xray_and_direct_devices_around_it(), test_exit_node_works_without_lan_and_without_capturing_the_machine(), test_exit_node_without_capture(), test_set_elements_reads_the_real_listing(), test_exit_rules_and_throw_follow_tailscaled_and_the_direct_list() … |
| `tests/test_fetch.py` | 1108 | Тесты fetch: file://, повторы, коды ответа, CONNECT-туннель, DNS (без внешней сети).; helpers: _response, no_sleep, _answer, _cancel_after, tls_files, trust, wire | 58 — test_fetch_file(), test_fetch_file_missing(), test_fetch_body_limit_applies_to_file_and_http(), test_fetch_chunked_body_preserves_bytes_and_checks_limit(), test_parse_userinfo() … |
| `tests/test_fq_codel_default_capture.py` | 122 | ; helpers: machine, queue | 4 — test_capture_queries_only_root_and_filters_and_ignores_counters(), test_capture_rejects_changes_and_unsupported_config(), test_restore_verification_reports_mismatched_evidence(), test_bad_initial_state_is_rejected_before_running_tc() |
| `tests/test_fq_codel_guarded_rollback.py` | 110 | ; helpers: scenario | 3 — test_restores_only_reserved_cake_then_checks_default(), test_refuses_to_delete_when_guard_conditions_are_stale(), test_saved_snapshot_refuses_public_files_and_symlinks() |
| `tests/test_fq_codel_restore.py` | 133 | ; helpers: baseline | 8 — test_explicit_queue_preserves_handle_units_and_disabled_ecn(), test_exact_tick_and_zero_ce_threshold_need_no_adjustment(), test_unrepresentable_time_blocks_plan(), test_default_queue_requires_matching_kernel_default(), test_unrestorable_metadata_is_rejected() … |
| `tests/test_fragment.py` | 647 | Дробление ClientHello (0.1.11): сборка конфига, применение через API и решения демона.; helpers: _nodes, _build, _by_name, _outbound, dpi, _rescan, _xhttp_with_download_legs | 24 — test_chosen_servers_dial_through_the_fragment_outbound(), test_without_fragmented_servers_there_is_no_fragment_outbound(), test_mode_always_fragments_every_tls_server_and_off_none(), test_eligibility(), test_xray_accepts_the_config_with_fragmenting() … |
| `tests/test_freepool.py` | 717 | Бесплатный пул (docs/FREEPOOL-PLAN.md): регионы, разбор ответов источников по очищенным; helpers: _fixture, _pool, _pages, _list_pages, replace_singbox | 29 — test_regions_follow_the_eu_list_and_un_m49(), test_vpngate_page_gives_sstp_servers_with_hints(), test_vpngate_page_with_crlf_lines_like_the_real_one(), test_vpngate_schema_drift_and_truncation_are_told_apart(), test_vpngate_rows_without_name_or_address_are_rejected() … |
| `tests/test_freepool_backend.py` | 1174 | Туннельный бэкенд бесплатного пула (вехи М2а и М2в, docs/FREEPOOL-PLAN.md): агент поколения; helpers: _wait, _data, _manifest, _agent, _start, _backend, _prepare, _forward_rules | 38 — test_manifest_is_checked_field_by_field(), test_sstpc_and_pppd_get_only_what_the_tunnel_needs(), test_guard_opens_only_the_server_and_the_tunnel(), test_socks_worker_listens_on_veth_with_a_password(), test_tunnel_addresses_come_from_the_ppp_interface() … |
| `tests/test_freepool_background.py` | 126 | Фоновая пауза R50, расписание и здоровье действующих участников. | 5 — test_pause_and_resume_commands_preserve_mode_and_assignments(), test_summary_uses_one_candidate_snapshot_for_all_counters(), test_paused_refresh_keeps_provider_deadlines(), test_pause_allows_member_health_and_defers_new_candidates(), test_exploration_cancellation_stays_latched_through_resume() |
| `tests/test_freepool_cancel.py` | 156 | Отмена проверки FreePool и сохранение предыдущей оценки кандидата. | 4 — test_outbound_certificate_time_requires_failed_probe_and_explicit_evidence(), test_cancelled_check_preserves_health_and_counts_bytes(), test_cancelled_core_start_cleans_process_and_files(), test_cancelled_download_stops_real_loopback_socket() |
| `tests/test_freepool_candidates.py` | 521 | Контракт R50 для объяснения допуска по сохранённой проверке выхода.; helpers: cache | 12 — test_candidates_explain_uses_cached_egress_and_strict_region(), test_candidates_distinguishes_empty_and_unreadable_cache(), test_horizons_count_only_currently_eligible_candidates_and_explain_losses(), test_invalid_check_time_does_not_block_recovery_or_drop_a_pin(), test_device_pilot_distinguishes_cached_eligibility_from_an_active_route() … |
| `tests/test_freepool_diary_collect.py` | 135 | ; helpers: write_ready | 6 — test_collect_keeps_day_and_route_evidence_separate(), test_require_ready_reports_incomplete_baseline_and_does_not_create_db(), test_collector_keeps_diary_and_recovers_after_status_decoder_failure(), test_collector_skips_overdue_ticks_and_takes_deadline_sample(), test_collector_schedules_after_slow_read() … |
| `tests/test_freepool_diary_window.py` | 149 | ; helpers: sample | 10 — test_complete_window_sums_local_days_and_excludes_unknown_fields(), test_cli_sums_large_traffic_integers_across_midnight(), test_window_still_rejects_invalid_counters(), test_window_keeps_traffic_and_time_when_speed_is_incomplete(), test_window_checks_the_speed_average() … |
| `tests/test_freepool_exit_selection.py` | 35 | Контракты выбора активного выхода FreePool без состояния демона. | 1 — test_choose_freepool_exit() |
| `tests/test_freepool_refresh.py` | 134 | R50: очередь опроса, сроки источника и сохранение принятого каталога. | 4 — test_refresh_command_coalesces_and_reports_a_single_source(), test_requested_poll_respects_schedule_pause_and_rate_limit(), test_request_remains_queued_if_result_cannot_be_saved(), test_corrupt_request_does_not_disable_scheduled_polling() |
| `tests/test_freepool_selection.py` | 149 | R50: региональная настройка, предпроверка и сборка пула.; helpers: selection_root | 5 — test_select_and_reset_report_saved_policy(), test_active_pool_preflight_and_strict_region_excludes_old_member(), test_incomplete_region_pair_is_rejected(), test_rollback_check_reads_saved_policy_without_changes(), test_rollback_check_rejects_unreadable_settings() |
| `tests/test_freepool_sources.py` | 486 | Контракт чтения каталогов FreePool для R50. | 12 — test_sources_keeps_last_good_catalog_after_failed_refresh(), test_catalog_lease_follows_each_variant_when_an_update_is_incomplete(), test_list_scheduler_skips_expired_exploration_and_probes_priority_variants(), test_withdrawal_requires_two_distinct_complete_catalogs(), test_failed_catalog_write_keeps_current_snapshot() … |
| `tests/test_freepool_stats.py` | 534 | Дневник бесплатного пула (М3): счётчики по дням, время через пул и закрытого, средняя; helpers: store | 21 — test_diary_counts_time_speed_and_switches(), test_diary_keeps_a_month(), test_diary_retention_uses_local_dates_across_dst(), test_diary_rechecks_retention_after_save_failure(), test_diary_resumes_saving_after_the_wall_clock_moves_back() … |
| `tests/test_freepool_targeted.py` | 206 | R50: одна целевая проверка в штатной очереди FreePool.; helpers: catalog | 7 — test_bounded_cli_validates_and_deduplicates_the_request(), test_worker_keeps_member_priority_and_candidate_interval(), test_manual_probe_respects_routine_budget_and_counts_cancelled_slot(), test_recovery_waits_survives_restart_and_returns_after_a_fresh_check(), test_recovery_does_not_retry_unrelated_failures_early() … |
| `tests/test_freepool_traffic.py` | 2228 | Веха М2б.1: устройство через бесплатный пул — допуск серверов пула, балансировщик «pool» в; helpers: _link, paths, _cfg, _pool, _selection, _daemon, _pool_probe_routes, _youtube | 64 — test_admitted_are_fresh_working_servers_of_the_region_with_an_address(), test_panel_rows_tell_why_a_pool_server_is_not_admitted(), test_panel_rows_keep_servers_with_invalid_measurements(), test_pool_member_keeps_its_place_with_an_old_check(), test_catalog_lease_blocks_new_exits_until_catalog_is_accepted() … |
| `tests/test_freepool_wan_epoch.py` | 179 | Тесты: freepool wan epoch | 7 — test_route_identity_follows_ipv4_uplink_and_ignores_route_metadata(), test_route_identity_rejects_uncertain_or_non_wan_routes(), test_failed_route_lookup_reports_unknown(), test_public_identity_uses_marked_bounded_https(), test_public_identity_rejects_unusable_responses() … |
| `tests/test_generator.py` | 819 | Тесты генератора: golden-конфиг и инварианты из раздела 6.6/9 ТЗ.; helpers: _build, _node, _ports, _priced, _v6_build, _tags, _media_build | 43 — test_full_config_golden(), test_device_with_its_own_server_falls_back_to_the_main_balancer(), test_invariants(), test_tags_stable_when_input_shuffled(), test_tag_collision_uses_more_hex() … |
| `tests/test_geodat.py` | 105 | Читатель geoip.dat Xray (Ф6): сети страны для разгрузки прямого трафика в ядро.; helpers: _varint, _field, write_geoip | 3 — test_country_networks_are_read_from_geoip_dat(), test_endpoint_country_uses_specific_public_network_and_updated_file(), test_panel_index_build_is_shared_and_published_for_the_current_file() |
| `tests/test_guard.py` | 309 | Контроль скорости участников (0.1.18, ТЗ R5–R8; watch/guard.py).; helpers: _guard, _config, daemon, _step, _settle, _ready, _guard_events, _throttle | 11 — test_passive_estimate_counts_only_the_clients_traffic(), test_three_slow_windows_trigger_only_a_confirmation(), test_three_low_totals_in_ten_minutes_mean_throttled(), test_hysteresis_cooldown_and_budget(), test_a_test_is_summed_with_the_clients_traffic_through_the_same_server() … |
| `tests/test_gui_dashboard_prefix.py` | 138 | Bound the temporary installation and validate the WAN acceptance checks. | 7 — test_reading_bounds_and_direction(), test_both_probes_run_before_restoring(), test_interrupted_upgrade_restores_prefix(), test_status_fixture_failure_still_restores_prefix(), test_drift_after_restore_fails_even_without_tray() … |
| `tests/test_gui_home_install.py` | 104 | Transaction boundary for deploying the accepted desktop map files.; helpers: prepare, trial | 4 — test_map_install_and_rollback_restore_bytes_and_permissions(), test_map_install_refuses_a_partial_baseline_and_timer_leaves_it_alone(), test_map_timer_can_finish_rollback_after_a_partial_write_error(), test_pin_refresh_modifies_only_the_sidebar_and_can_restore_it() |
| `tests/test_gui_listing.py` | 167 | Окно XGW, этап 3 (xgw.gui.listing): разделы «Серверы» и «Подписки» без Qt — на настоящих; helpers: _state | 8 — test_devices_keep_fixed_exclusions_and_unavailable_routes_visible(), test_traffic_report_uses_backend_totals_and_distinguishes_quota_from_bytes(), test_diagnostics_formats_checks_and_events_and_validates_links_and_qr(), test_servers_are_grouped_by_subscription_and_speak_like_the_web_panel(), test_manual_choice_marks_the_server_and_explains_auto() … |
| `tests/test_gui_map_https.py` | 52 | Exercise the deployment HTTPS check without accessing the network or installing files. | 1 — test_map_deploy_https_uses_final_success_and_reports_failures() |
| `tests/test_gui_model.py` | 210 | Окно XGW (xgw.gui.model): логика без Qt на настоящих ответах панели (tests/fixtures/gui —; helpers: _state | 18 — test_health_matches_the_web_panel_on_real_states(), test_unknown_and_missing_fields_do_not_break_the_window(), test_server_notes_show_the_scan_wait_only_while_busy(), test_stale_state_is_not_shown_as_current(), test_power_follows_capture_and_what_the_panel_allows() … |
| `tests/test_gui_poll.py` | 195 | Qt scheduler regression tests for state requests across refresh and visibility changes. | 4 — test_explicit_updates_coalesce_while_state_request_is_pending(), test_refresh_requested_by_state_signal_precedes_the_regular_timer(), test_state_poll_omits_wan_sample_from_previous_visibility(), test_401_invalidates_current_session_replies() |
| `tests/test_gui_qt.py` | 1698 | Окно XGW на Qt (offscreen): клиент и окно против настоящей панели демо-сцены; helpers: _free_port, wait, demo, _close_clients, _client, _window, proton_launch_stamp | 49 — test_alt9_settings_dialog_preserves_saved_exclusions_and_sends_intentional_clear(), test_tray_quick_access_reuses_guarded_actions(), test_tray_quick_primary_matches_disabled_controls(), test_tray_quick_stays_on_screen_when_job_status_changes(), test_tray_qt_keeps_events_and_disregards_an_older_poll() … |
| `tests/test_gui_server_data.py` | 88 | Read-only endpoint geography and numeric list order, without Qt or Linux calls.; helpers: entry | 5 — test_numeric_sort_both_directions_unknown_last(), test_country_is_never_guessed_from_subscription_name(), test_country_requires_resolved_consistent_endpoint_ips(), test_applied_country_uses_host_pins_and_never_exposes_address(), test_applied_country_uses_remote_peer_from_flat_singbox_bridge() |
| `tests/test_hotpath_optimizations.py` | 332 | Контракты оптимизаций горячих путей и совместимости плоского settings Xray.; helpers: _fail_first_read | 8 — test_default_tls_context_reuses_cached_context_and_reloads_on_ca_change(), test_store_creates_and_uses_hot_indexes_for_new_and_legacy_v1_databases(), test_cost_multiplier_caches_regex_and_preserves_set_membership(), test_engine_save_and_load_inventory_caches_by_stat_and_isolates_mutations(), test_pool_store_background_paused_caches_stat_and_tracks_updates() … |
| `tests/test_hysteria_identity.py` | 212 | M2: local profiles only. No external servers, binaries or user configuration.; helpers: _outbound, _body, _nodes, _build, _accounts | 8 — test_two_accounts_survive_selection_and_build(), test_cold_order_real_duplicates_and_non_secret_keys(), test_collect_restart_pin_and_inventory(), test_pre_upgrade_tag_follows_applied_account_not_input_order(), test_an_unknown_replacement_cannot_claim_a_pin() … |
| `tests/test_install.py` | 2267 | Установка и удаление на подставной системе: что меняется, что запоминается в; helpers: box, durability_box, _netplan_wan, _gateway_works, _ask_lan, _ufw_reload, _before | 98 — test_proton_update_uses_manifest_and_keeps_previous_code_on_error(), test_journal_keeps_the_original_state(), test_plan_is_shown_and_nothing_changes_when_declined(), test_incomplete_update_stops_before_any_system_changes(), test_install_does_not_start_on_a_blocking_problem() … |
| `tests/test_install_code_live.py` | 117 | Тесты: install code live | 4 — test_update_gates_and_rolls_back_on_failed_start_check(), test_baseline_code_step_does_not_pass_a_callback(), test_disk_checks_selected_layout(), test_selective_tls_layout_matches_exact_changed_paths() |
| `tests/test_install_code_readiness.py` | 153 | ; helpers: _write | 5 — test_readiness_distinguishes_complete_mixed_and_interrupted_prefixes(), test_readiness_accepts_exact_layouts_with_added_and_removed_files(), test_registered_units_distinguish_modified_and_missing_files(), test_registered_unit_differences_compare_both_package_versions(), test_registered_units_rejects_nonmanaged_or_ambiguous_names() |
| `tests/test_install_code_runtime.py` | 408 | ; helpers: _write, _units, _gui_status | 18 — test_runtime_accepts_only_a_consistent_stable_generation(), test_runtime_rejects_partial_or_contradictory_state(), test_gui_snapshot_reports_partial_gateway_failure_without_server_identity(), test_snapshot_cli_reads_clock_after_loading_status(), test_gui_snapshot_rejects_stale_future_or_unknown_age() … |
| `tests/test_leak_incident.py` | 62 | The incident summary retains order and exports only fixed event labels.; helpers: helper | 2 — test_incident_keeps_legacy_uncertainty_and_redacts_details(), test_incident_requires_explicit_offsets_before_opening_database() |
| `tests/test_log.py` | 113 | Журнал: секреты маскируются в каждой записи, от какого бы логгера она ни пришла.; helpers: journal, _record | 7 — test_child_logger_records_are_masked(), test_registered_short_secret_is_masked(), test_secrets_are_replaced_not_changed_in_place(), test_exception_text_is_masked(), test_setup_is_idempotent() … |
| `tests/test_m4a_cake_bench.py` | 35 | Тесты: m4a cake bench | 2 — test_calibration_selects_the_first_stable_profile(), test_calibration_rejects_all_unstable_profiles() |
| `tests/test_m4a_cake_compare.py` | 89 | ; helpers: trial, payload | 7 — test_comparison_uses_pairs_and_reports_latency_throughput_and_loss(), test_control_drift_prevents_pooled_result(), test_accepts_existing_fifteen_percent_boundary(), test_total_ping_loss_cannot_look_like_a_latency_improvement(), test_unpaired_input_cannot_be_compared() … |
| `tests/test_m4a_sqm_session.py` | 64 | ; helpers: write, trial, readings | 4 — test_compares_session_with_three_verified_rollbacks(), test_one_missing_or_failed_rollback_blocks_session(), test_requires_calibration_with_fq_codel(), test_preserves_baseline_drift_result() |
| `tests/test_m4a_wan_trial.py` | 118 | Тесты: m4a wan trial | 5 — test_accepts_only_numeric_unicast_peer(), test_preflight_observes_route_and_queue(), test_measurement_emits_analyzer_data_only_for_unchanged_route(), test_control_socket_alone_does_not_start_ping(), test_single_bounded_tcp_stream_and_loaded_ping() |
| `tests/test_managed.py` | 582 | panel.json — то, что добавлено из панели: подписки, ссылки, отключённые и; helpers: conf, _save, _nodes | 30 — test_no_file_means_nothing_added(), test_config_is_extended_by_the_panel_file(), test_broken_file_cannot_silently_replace_managed_network_policy(), test_junk_inside_the_file_is_ignored(), test_priority_is_kept_per_fingerprint_and_medium_is_not_stored() … |
| `tests/test_marknet.py` | 81 | Сокеты с SO_MARK: метка ставится всем, кроме loopback (ASSUMPTIONS, п. 119).; helpers: recording | 5 — test_loopback_detection(), test_marked_connection_to_internet_carries_the_mark(), test_loopback_connection_goes_without_the_mark(), test_no_mark_requested_means_no_mark(), test_mark_is_refused_outside_linux() |
| `tests/test_masking.py` | 104 | Тесты маскирования секретов (раздел 6.9: одна функция на всё). | 9 — test_mask_uuid_keeps_last4(), test_mask_url_leaves_domain_only(), test_mask_text_secrets_and_urls(), test_mask_text_uuids_and_long_tokens(), test_mask_obj_nested() … |
| `tests/test_metrics.py` | 203 | Разбор /debug/vars: observatory alive/delay по outbound-тегам. | 14 — test_real_shape_alive_and_delay(), test_delay_from_average_when_missing(), test_string_encoded_section_tolerated(), test_missing_section(), test_parse_duration_units() … |
| `tests/test_model.py` | 148 | Тесты модели: отпечатки, страна, дедупликация.; helpers: _variants | 8 — test_fingerprint_deterministic_and_sensitive(), test_country_from_flags_and_codes(), test_raw_to_node_carries_fields(), test_raw_to_node_trims_the_name(), test_variants_of_one_server_are_not_duplicates() … |
| `tests/test_net.py` | 1900 | Сеть шлюза без ядра: ip rule, sysctl, dnsmasq и управление перехватом (Capture).; helpers: _lan_cfg, gateway, _state, gateway_tun, gateway6, _ip_runner, _subnet_cfg, _flush_table | 104 — test_iprule_ensure_is_idempotent(), test_iprule_ensure_removes_duplicates_and_ignores_foreign_rules(), test_iprule_remove(), test_iprule_ipv6_uses_its_own_rule_and_route(), test_cmd_run_reports_missing_program_and_failure() … |
| `tests/test_netcheck.py` | 769 | Проверка сети (Ф3 `VPN_IMPROVEMENT_PLAN.md`, ASSUMPTIONS п. 242): вердикты каждой проверки на; helpers: _paths, _check, _one, _stun_server, rig | 26 — test_pmtu_full_path_short_path_and_closed_ping(), test_pmtu_without_ping_main_or_servers(), test_udp_direct_counts_hysteria_and_tuic_when_blocked(), test_udp_through_vpn(), test_dns_leak() … |
| `tests/test_new_hold.py` | 77 | Новые серверы подписки — в работу пачкой (filters.new_hold_hours, отчёт group-hold).; helpers: gateway, _fps, _refresh, _new_one | 3 — test_new_server_waits_for_the_batch_and_comes_in_after_the_hold(), test_batch_comes_in_at_once_when_servers_go_or_on_the_button(), test_zero_hours_lets_new_servers_in_at_once() |
| `tests/test_nfq_lab.py` | 89 | ; helpers: settings, incoming | 7 — test_runtime_preflight_remains_non_intercepting_and_tls_only(), test_inline_init_is_discarded_only_for_the_pinned_recipe(), test_passthrough_distinguishes_reassembly_from_lua_transformations(), test_unexpected_runtime_options_are_rejected(), test_settings_cannot_inject_command_options_or_arbitrary_lua() … |
| `tests/test_nfq_video_trace.py` | 52 | Trace evidence is scoped to one media connection and its queue.; helpers: packet, verdict | 3 — test_same_tuple_queue_verdict_counts_once(), test_background_traffic_and_non_queue_events_cannot_pass(), test_ipv6_with_expanded_spelling_is_matched() |
| `tests/test_nfqws2.py` | 851 | Тесты: nfqws2 | — |
| `tests/test_nft.py` | 1255 | Правила nftables: генерация текста и проверка `nft -c -f` (без root — пропуск).; helpers: _without_system_singbox_user, _cfg, _render, _chain, _proxy6, _tun, _blocked, _variants | 63 — test_singbox_output_rule_matches_the_exact_uid_before_the_capture_mark(), test_singbox_output_rule_unreadable_is_unknown(), test_gateway_with_lan_and_local_capture(), test_containers_go_through_xray_but_their_published_ports_answer_directly(), test_loopback_guard_refuses_marked_packets_to_loopback() … |
| `tests/test_nm.py` | 176 | Профили NetworkManager: разбор вывода nmcli, профиль xgw-lan, IPv6 на WAN.; helpers: system, _cfg | 14 — test_split_terse_unescapes_colons_and_backslashes(), test_profiles_and_devices_are_parsed(), test_setup_lan_creates_profile_and_disables_only_bound_ones(), test_setup_lan_twice_updates_the_profile_and_keeps_original_records(), test_setup_lan_without_carrier_only_warns() … |
| `tests/test_noble_browser_image.py` | 73 | ; helpers: disks | 3 — test_seals_independent_image_and_creates_distinct_trials(), test_rejects_unaccepted_preparation_before_creating_cache(), test_rejects_tampered_cache_before_creating_trial() |
| `tests/test_noble_qt_image.py` | 89 | ; helpers: disks | 3 — test_seals_qt_environment_and_creates_distinct_pinned_trials(), test_seal_rejects_mismatched_environment_before_creating_cache(), test_overlay_rejects_changed_or_unpinned_qt_inputs() |
| `tests/test_noble_stand_cleanup.py` | 57 | Тесты: noble stand cleanup | 3 — test_scope_and_other_stand_resources_are_observed(), test_wait_records_transient_scope_and_only_passes_after_it_stops(), test_cli_keeps_busy_and_unconfirmed_separate_from_success() |
| `tests/test_noble_vm_shutdown.py` | 49 | Check that disk errors remain visible even after the guest's power-down line. | 4 — test_clean_guest_power_down(), test_disk_errors_before_and_after_power_down(), test_host_exit_codes_do_not_replace_guest_evidence(), test_cli_reports_missing_log_and_disk_error() |
| `tests/test_noble_xray_inventory.py` | 128 | ; helpers: _cases, _junit | 2 — test_native_inventory_requires_each_previous_skip_to_pass(), test_native_profiles_partition_all_original_skips() |
| `tests/test_notify_page.py` | 547 | Уведомления на рабочий стол и страница статуса для домашней сети.; helpers: desktop, served, _request | 29 — test_desktop_user_is_the_graphical_session_owner(), test_text_and_remote_sessions_get_no_desktop_notification(), test_no_session_bus_or_no_loginctl_means_nobody_to_notify(), test_desktop_sink_runs_notify_send_as_the_session_user(), test_desktop_sink_is_silent_when_nobody_is_logged_in() … |
| `tests/test_ops.py` | 1341 | Обслуживание: `xgw logs --export`, `xgw update-xray`, конфиг DHCP и команды CLI этапа 4.; helpers: _members, updater, _lan_cfg, root, _write_gateway_config, _free_port, _panel_answers, _apply_dhcp | 57 — test_log_export_contains_no_secrets(), test_log_export_survives_missing_pieces(), test_journal_command_covers_all_units(), test_logs_shutdown_json_validates_normalizes_and_omits_raw_messages(), test_logs_shutdown_distinguishes_no_matches_from_journal_errors() … |
| `tests/test_panel.py` | 3847 | Панель управления: вход по одноразовому коду, защита запросов и что; helpers: _snapshot, rig, user, _bypass_set, _server_request_body, _server_request_key, server_action | 155 — test_wan_sample_uses_known_interface_and_rejects_bad_counters(), test_state_uses_one_daemon_for_wan_and_busy_during_reload(), test_without_session_there_is_only_the_login_page(), test_traffic_read_legacy_period_and_authentication(), test_traffic_read_limits_concurrency_and_releases_slots() … |
| `tests/test_panel_demo.py` | 34 | Тесты: panel demo | 1 — test_demo_status_worker_stops_and_restarts() |
| `tests/test_panel_installed_trial.py` | 92 | Restore an installed-panel overlay after a partial apply.; helpers: trial | 2 — test_partial_apply_restores_files_before_restarting_xgw(), test_rollback_detects_an_unexpected_edit_before_stopping_xgw() |
| `tests/test_panel_ipc.py` | 292 | Wire contract and local Unix-socket lifecycle for the panel overview.; helpers: status_runtime, running_ipc | 11 — test_bad_request_does_not_reach_the_backend(), test_overview_projects_the_public_fields_and_validates_values(), test_scoped_ipc_consumes_valid_tickets_and_denies_legacy_requests(), test_scoped_tickets_expire_and_are_revoked_when_request_finishes(), test_recovery_keeps_an_active_listener_and_foreign_files() … |
| `tests/test_panel_read_http.py` | 56 | Read-only loopback HTTP boundary for the standalone panel process. | 1 — test_only_authenticated_status_reaches_ipc_and_backend_failure_is_bounded() |
| `tests/test_panel_reads_web.cjs` | 1117 | Тесты: panel reads web.cjs | — |
| `tests/test_parsers.py` | 505 | Тесты парсеров ссылок и тел подписок (все данные фейковые).; helpers: _vless_json | 44 — test_vless_reality_tcp(), test_current_xray_share_link_fields_are_preserved(), test_malformed_finalmask_does_not_break_subscription_or_log_input(), test_vless_ws_tls(), test_vless_grpc() … |
| `tests/test_path_diversity.py` | 136 | Волна 3 (ASSUMPTIONS п. 341): замена с другим адресом и TCP/UDP при сопоставимом качестве,; helpers: daemon, _node, _info, _rotate | 5 — test_other_address_wins_among_comparable_and_names_are_not_paths(), test_quality_and_region_stay_ahead_of_diversity(), test_routes_use_applied_addresses_without_guessing(), test_selection_status_explains_an_empty_or_duplicate_reserve(), test_replacement_says_why_in_status_and_events_without_addresses() |
| `tests/test_paths.py` | 168 | Атомарная запись и файловая блокировка. | 10 — test_atomic_write_replaces_and_leaves_no_temp(), test_atomic_write_sets_mode(), test_atomic_write_fsyncs_the_directory(), test_threads_writing_one_file_do_not_share_a_temp_file(), test_file_lock_creates_the_file_with_the_given_mode() … |
| `tests/test_profile_memory.py` | 105 | Волна 2 (ASSUMPTIONS п. 336): память профилей — удачный профиль первым, не помогший; helpers: daemon | 4 — test_success_first_and_failure_last_cut_the_attempts(), test_new_params_expiry_and_clock_jump_do_not_bind(), test_daemon_records_success_and_failure_per_params(), test_restart_keeps_memory_and_drops_bad_or_future_records() |
| `tests/test_proton_code_backup.py` | 123 | Capture only the verified installed code and unit into a private rollback archive.; helpers: installed | 5 — test_capture_writes_a_private_archive_and_recorded_checksum(), test_capture_refuses_an_unexpected_installed_baseline(), test_capture_discards_archive_if_code_changes_during_verification(), test_capture_separately_pins_an_installed_historical_unit(), test_capture_rejects_archive_bytes_that_differ_from_the_original_snapshot() |
| `tests/test_proton_code_live.py` | 379 | ; helpers: _exercise_install | 25 — test_handover_candidate_pins_the_accepted_archive(), test_keyboard_candidate_pins_the_accepted_archive(), test_f1_wan_candidate_pins_the_accepted_archive(), test_traffic_auth_candidate_pins_the_accepted_archive(), test_rotation_budget_candidate_pins_the_accepted_archive() … |
| `tests/test_reality.py` | 264 | Постоянные SNI и short_id REALITY между опросами подписки (xgw.reality, отчёт tspu-audit).; helpers: paths, _link, _node, _both, _group | 13 — test_changed_pair_is_held_in_xray_and_singbox(), test_pair_expires_after_a_day_and_then_is_held_again(), test_dead_server_takes_the_fresh_pair_sooner(), test_unchecked_spare_is_not_dead(), test_group_of_one_entry_point_holds_its_pairs_by_place() … |
| `tests/test_record.py` | 233 | Запись трафика устройства в pcap (watch/record.py) и её кнопки в панели (ASSUMPTIONS п. 228).; helpers: _records, _download, _finish, rig | 9 — test_mac_filter_is_tcpdump_ether_host(), test_recording_writes_a_pcap_until_the_time_is_up(), test_recording_stops_on_request_and_on_the_size_limit(), test_only_the_last_records_are_kept_and_names_are_checked(), test_start_is_refused_with_a_reason() … |
| `tests/test_release_archive_gui.py` | 243 | Тесты: release archive gui | 3 — test_server_focus_rehearsal_runs_from_installed_prefix(), test_asset_handover_rehearsal_runs_from_installed_prefix(), test_gui_rehearsals_check_installed_modules() |
| `tests/test_release_archive_rollback.py` | 31 | Check the real installer entry points used by the rollback rehearsal. | 1 — test_rehearsal_compiles_staged_code_before_simulated_systemd() |
| `tests/test_release_archive_web.py` | 95 | ; helpers: noble_guest | 6 — test_uses_cached_browser_path_and_reports_boot_id(), test_rejects_host_without_vm(), test_rejects_attached_network(), test_rejects_python_outside_cache(), test_rejects_wrong_playwright_version() … |
| `tests/test_release_archive_window_readiness.py` | 406 | ; helpers: _unit_paths | 10 — test_release_window_observations_are_read_only(), test_desktop_entrypoints_check_system_files_without_using_them(), test_session_desktop_entrypoint_resolves_id_in_precedence_order(), test_session_data_dirs_uses_xdg_precedence(), test_systemd_registration_checks_fragments_and_effective_overrides() … |
| `tests/test_release_ci_summary.py` | 78 | Verify that the full release comparison enforces the previous test inventory.; helpers: _suite, _write_reports | 1 — test_release_summary_enforces_previous_cases() |
| `tests/test_release_integration_preflight.py` | 82 | ; helpers: _git, _write, _commit, release_repo | 3 — test_integration_accepts_identical_delivery_with_diagnostic_changes(), test_integration_reports_input_drift_and_target_only_commits(), test_integration_rejects_invalid_manifests() |
| `tests/test_release_provenance.py` | 104 | Exercise the release verifier's policy without contacting GitHub. | 4 — test_pins_workflow_source_and_offline_material(), test_rejects_missing_or_different_repository_identifier(), test_invalid_inputs_fail_before_calling_gh(), test_cli_returns_failure_when_the_attestation_is_rejected() |
| `tests/test_rotation.py` | 200 | Замена участников: мёртвый дольше rotate_after_min → лучший запасной.; helpers: _node, _info | 9 — test_plan_promotion_keeps_the_main_and_prefers_the_weakest(), test_plan_promotion_requires_a_known_spare_and_a_replaceable_member(), test_no_rotation_when_alive(), test_dead_too_recently_not_rotated(), test_rotation_picks_ok_before_slow() … |
| `tests/test_rotation_journal.py` | 346 | ; helpers: _row, _rotation_error | 17 — test_counts_only_current_assembly_and_rotation_without_copying_messages(), test_ignores_nested_status_words_and_reports_no_observed_span(), test_related_changes_separate_proposals_outcomes_and_failure_driven_rotation(), test_journal_cli_related_changes_opt_in(), test_prepare_failures_report_fixed_categories_without_details() … |
| `tests/test_runtime.py` | 1295 | Мелкие части этапа 2: разбор `xray api bi`, служба с pid-файлом, события,; helpers: fake_xray, stranger, signals, _with_pid | 59 — test_parse_balancer_info(), test_balancer_state_reads_structured_result(), test_balancer_state_refuses_invalid_structured_result(), test_balancer_state_reads_text_when_older_cli_has_no_json_flag(), test_balancer_state_reads_fresh_text_and_retries_json_on_binary_replace() … |
| `tests/test_scan_pacing.py` | 380 | Волна 1 (ASSUMPTIONS п. 330): плановые сканы запасных — с паузой внутри бюджета шага,; helpers: daemon, _spares, _fresh_pace, _step | 16 — test_planned_spares_ranks_and_filters_candidates(), test_merge_queue_preserves_pending_order_and_avoids_existing_duplicates(), test_watchdog_slot_requires_less_than_the_minimum_window(), test_spare_scan_schedule_reserves_budget_for_members_and_devices(), test_daemon_scan_period_uses_ledger_or_keeps_forecast() … |
| `tests/test_selective_admission.py` | 185 | Contract checks for the Selective acceptance helper. No live requests.; helpers: active | 8 — test_two_checks_require_distinct_fresh_range_results(), test_late_recovery_after_fallback_does_not_qualify_original_trial(), test_base_observes_only_one_watchdog_recovery(), test_admit_posts_once_and_records_the_policy_revision(), test_off_never_posts_against_changed_policy() … |
| `tests/test_selective_https_latency.py` | 630 | ; helpers: run | 21 — test_schedule_uses_same_bounded_alternation_for_each_target(), test_collect_selective_checks_admission_before_starting_https(), test_schedule_stops_instead_of_catching_up_after_long_request(), test_collect_records_request_and_timeout_windows_with_a_common_epoch(), test_fetch_verifies_actual_peer_status_and_body() … |
| `tests/test_selective_off_release.py` | 47 | ; helpers: active_card | 3 — test_off_request_uses_current_revision_and_brackets_panel_response(), test_inactive_or_different_profile_is_not_changed(), test_stale_write_does_not_retry() |
| `tests/test_selective_probe_watch.py` | 512 | ; helpers: media_sample, socket_rows | 20 — test_queue_only_duration_limit_applies_to_the_read_interval(), test_queue_reading_reports_absence_and_bad_rows_separately(), test_queue_read_denial_is_not_no_listener(), test_socket_stats_distinguishes_received_data_from_missing_tcp_info(), test_ss_counters_are_observable_without_an_integer_rto() … |
| `tests/test_selective_tls_egress.py` | 52 | ; helpers: sock, poll, classify | 3 — test_new_marked_socket_adds_only_in_window_tcp_evidence(), test_multiple_candidates_across_page_addresses_are_ambiguous(), test_missing_baseline_and_denied_reads_are_distinct() |
| `tests/test_selective_tls_evidence.py` | 58 | ; helpers: sample | 3 — test_current_attempt_only_and_zero_tcp_is_preserved(), test_missing_tls_wait_and_multiple_attempts_remain_distinct(), test_cdn_timestamp_must_follow_current_page() |
| `tests/test_selective_tls_queue.py` | 337 | ; helpers: snapshot, rapid | 21 — test_counts_only_in_range_without_bridging_missing_samples(), test_changed_generation_reset_or_clock_order_is_uncomparable(), test_timeout_release_or_slow_samples_leave_no_comparable_interval(), test_fast_kernel_reads_retain_short_listener_and_do_not_bridge_release(), test_denial_and_successful_empty_reads_are_distinct() … |
| `tests/test_selective_vpn_range.py` | 71 | Check the VPN-only range benchmark without making network requests. | 5 — test_range_verdict_requires_the_exact_span_and_body(), test_range_uses_loopback_and_keeps_signed_url_in_stdin(), test_both_arms_cover_the_same_offsets(), test_profile_excludes_incomplete_bins_and_includes_a_full_stall(), test_profile_checks_body_and_metrics_from_separate_streams() |
| `tests/test_shadow.py` | 196 | Контракты теневой пробы и проверки отдельного Xray на loopback.; helpers: origin | 3 — test_shadow_xray_answers_a_scan_and_stops(), test_root_probe_uses_an_isolated_unit_and_cleans_credentials(), test_live_shadow_systemd_identity_and_packet_mark() |
| `tests/test_shutdown_invocation_acceptance.py` | 87 | ; helpers: journal_row | 3 — test_fixture_waits_for_journal_while_unit_is_alive(), test_fixture_reports_journal_query_errors_without_raw_details(), test_fixture_distinguishes_current_and_previous_record() |
| `tests/test_singbox.py` | 667 | Второе ядро (0.1.12): конфиг sing-box, мост к Xray, применение, загрузка и обновление.; helpers: _nodes, _by_name, core, _config, _archive, _release | 33 — test_variants_depend_on_what_the_server_can_do(), test_fragment_variant_cuts_the_hello_and_waits_less_than_the_default(), test_config_has_a_bridge_per_variant_and_nothing_else(), test_hosts_of_domain_servers_are_predefined(), test_ports_password_and_secret_survive_a_rebuild() … |
| `tests/test_singbox_attestation.py` | 157 | Validate the release preflight policy without network access or GitHub CLI. | 5 — test_both_signed_proofs_are_required(), test_wrong_archive_or_missing_cli_cannot_pass(), test_pinned_singbox_is_in_the_preflight(), test_reviewed_release_checks_its_archive_before_both_attestations(), test_reviewed_archives_require_every_download_and_signature() |
| `tests/test_singbox_generation_helper.py` | 34 | Форматы и конечные размеры помощника G1; без сети и запуска служб. | 1 — test_real_machine_helper_keeps_query_and_public_types() |
| `tests/test_singbox_generation_stream.py` | 152 | Последний повтор G1: реальные форматы HTTP, без сети, ядер и служб.; helpers: helper, response | 4 — test_206_preserves_numeric_reason_without_header_text(), test_full_200_and_status_rejection(), test_single_connection_body_accounting_and_cleanup(), test_existing_alternative_and_no_retry_after_summary() |
| `tests/test_singbox_generations.py` | 1310 | Ровно путь G1: без VM-сети и запуска процессов, с настоящим API-планировщиком.; helpers: gateway, probe_gateway, xray_probe_gateway, _three_bridges, _spare_bridges_and_free_server, _fake_proc | 56 — test_preview_cli_plans_a_rotation_without_writing(), test_prepare_reports_restart_sections_before_starting_candidate(), test_preview_reports_blockers_without_reaping(), test_preview_cli_reports_only_inventory_counts_when_no_bridge_is_routed(), test_preview_matches_members_to_direct_bridges_without_exposing_inventory() … |
| `tests/test_singbox_go_inventory.py` | 111 | Exercise the offline metadata reader without vendor binaries or a Go installation.; helpers: reviewed_archive | 4 — test_december_bulletin_status(), test_reader_checks_archive_and_invokes_only_go(), test_reader_rejects_changed_archive_before_starting_go(), test_reader_rejects_inconsistent_metadata() |
| `tests/test_singbox_live.py` | 388 | Второе ядро на живых Xray и базовом sing-box: конфиг, который строит XGW, принимает; helpers: _nodes, _wait_for_listener, _start_origin, lab, _xray_server, _cert, _through_sing_box | 9 — test_the_config_xgw_builds_is_accepted_by_sing_box_check(), test_one_server_that_sing_box_refuses_does_not_spoil_the_rest(), test_wireguard_only_config_is_accepted_by_sing_box(), test_vless_over_tcp_goes_through_sing_box(), test_vmess_with_websocket_goes_through_sing_box() … |
| `tests/test_speed.py` | 330 | Замер скорости (watch/speed.py) и загрузка с пределом по объёму и времени — на локальных; helpers: origin, _cfg, _candidate | 21 — test_download_stops_at_max_bytes_and_counts_as_ok(), test_download_stops_at_max_body_seconds(), test_full_download_reports_body_time(), test_measure_counts_body_throughput(), test_measure_distinguishes_a_timed_body_from_a_short_file() … |
| `tests/test_standalone_cdn_compare.py` | 301 | Тесты: standalone cdn compare | 12 — test_sample_reuses_the_url_and_requested_ipv4_after_a_tls_timeout(), test_timeout_phase(), test_control_retries_only_one_redirect_on_the_original_peer(), test_page_observation_keeps_only_tls_event_counts(), test_curl_reads_exact_range_and_keeps_redirect_separate() … |
| `tests/test_standalone_exit_evidence.py` | 30 | Тесты: standalone exit evidence | 2 — test_off_snapshot_separates_worker_stop_from_pending_vpn_config(), test_off_snapshot_handles_stale_legacy_and_unrecognized_fields() |
| `tests/test_standalone_topology.py` | 100 | Тесты: standalone topology | 4 — test_managed_topology_accepts_an_obsolete_resume_flag(), test_legacy_return_and_pause_require_a_resume_request(), test_managed_observation_reports_the_previous_slot_and_drain_phase(), test_stable_takes_final_sample_at_the_deadline() |
| `tests/test_state_db_live_audit.py` | 60 | Portable SQLite backups from an open source, with bounded output. | 2 — test_backup_keeps_committed_data_and_has_no_journal_sidecars(), test_aborted_backup_emits_no_partial_database() |
| `tests/test_states.py` | 101 | Машина состояний watchdog на синтетических данных (раздел 9 ТЗ). | 11 — test_healthy_when_all_good(), test_degraded_when_part_dead(), test_all_dead_when_no_alive_members(), test_all_dead_after_e2e_fail_streak(), test_wan_down_wins_over_dead_members() … |
| `tests/test_store.py` | 399 | Тесты хранилища состояния (SQLite). | 21 — test_set_meta_rolls_back_after_blocked_commit(), test_store_roundtrip(), test_replace_nodes_drops_vanished_servers(), test_subscription_cache_roundtrip(), test_subscription_cache_is_private() … |
| `tests/test_subscription_reasons.py` | 190 | Волна 4 (ASSUMPTIONS п. 342): пустой ответ, страница HTML, заглушка и сбой сети не затирают; helpers: daemon, _loader | 10 — test_bad_answers_keep_the_set_and_say_why(), test_blocked_http_keeps_cached_subscription(), test_first_bad_answer_without_a_set_gives_nothing(), test_good_answers_are_not_mistaken_for_a_page(), test_status_shows_last_success_age_and_reason() … |
| `tests/test_t11_panel_login_check.py` | 86 | Check that panel startup retries happen before using a login code.; helpers: clock | 5 — test_waits_for_guest_api_after_connection_errors(), test_guest_http_contract_failure_is_immediate(), test_startup_wait_is_bounded_and_reports_sanitized_error(), test_transport_error_during_code_exchange_is_not_retried(), test_cold_state_uses_one_bounded_request_and_records_wait() |
| `tests/test_tailscale.py` | 604 | Tailscale рядом с XGW (Т1 `TAILSCALE_MINIAPP_PLAN.md`, раздел 2.5): исключения К1–К4 в; helpers: _cfg, _rules, _chain, _set, gateway, _start_tailscaled, _ipv6, _status | 34 — test_without_tailscaled_the_rules_have_no_exceptions(), test_tailscaled_and_tailscale0_skip_the_capture(), test_route_vpn_keeps_tailscaled_in_xray_only_while_xray_answers(), test_blocked_lets_tailscale_through_always(), test_v6_guard_lets_the_tailnet_and_tailscaled_through() … |
| `tests/test_tailscale_t2.py` | 490 | Удалённый доступ к шлюзу через Tailscale (Т2 `TAILSCALE_MINIAPP_PLAN.md`, раздел 3.4):; helpers: ts_rig, _card, _ts_act, _uninstaller, _cli_runs | 28 — test_status_of_a_running_node_needs_login_and_stopped(), test_status_without_the_cli_is_unknown_not_a_failure(), test_prefs_are_read_carefully(), test_serve_status_finds_only_our_handler(), test_card_commands() … |
| `tests/test_target.py` | 312 | «Не отвечает сам probe.url» против «не работают серверы» (watch/target.py).; helpers: _result, _never | 17 — test_signature_names_the_class_of_the_failure(), test_failure_is_the_most_common_error_unless_someone_got_the_file(), test_dominant_failure_for_probe_all(), test_sample_takes_all_members_and_a_few_spares_that_passed_the_scan(), test_same_http_error_directly_confirms_at_once() … |
| `tests/test_thinkcentre_acceptance_plan.py` | 78 | ; helpers: job | 4 — test_two_plans_share_one_recipe_with_fixed_argv(), test_unsupported_steps_and_scopes_are_rejected(), test_runner_keeps_first_exit_and_private_logs_separate(), test_archive_gui_has_fixed_runner_and_private_evidence() |
| `tests/test_tray.py` | 572 | Значок XGW в трее (0.1.18, ТЗ R9): модель и меню без демона, сторож, вход панели для трея,; helpers: _proc, rig, box | 26 — test_icon_follows_the_gateway_state(), test_tooltip_tells_state_cores_and_the_chosen_server(), test_window_opens_and_browser_is_the_fallback(), test_window_that_cannot_be_started_falls_back_to_the_browser(), test_second_quick_click_does_not_start_a_second_window() … |
| `tests/test_tspu.py` | 872 | Устойчивость к ТСПУ (0.1.18, docs/SPEC-0.1.18-TSPU-SPEED-TRAY-2026-10-24.md): R1 — сервер в; helpers: paths, tspu, _member, _entry, hosted, _broken | 30 — test_a_frozen_member_climbs_the_xray_steps_in_place_and_keeps_the_one_that_answers(), test_a_member_dead_on_every_xray_step_is_replaced(), test_escalations_are_limited_and_an_unstable_server_is_not_chosen(), test_a_calm_member_goes_back_to_plain_xray(), test_probe_hosts_go_round_and_a_failed_one_rests() … |
| `tests/test_tspu_audit.py` | 52 | Аудит противодействия ТСПУ 05.11.2026: отпечаток TLS у Xray, браузерные UA проб, разброс; helpers: _outbound | 3 — test_xray_tls_gets_a_stable_browser_fingerprint_unless_the_link_has_one(), test_probe_user_agent_comes_from_a_browser_pool_unless_set(), test_speed_due_factor_spreads_servers_and_is_stable_per_measurement() |
| `tests/test_tun.py` | 133 | TUN-интерфейс (capture.method = "tun"): модуль net/tun.py и таблица маршрутов в него. | 8 — test_inbound_name_is_taken_from_the_tun_inbound_only(), test_ensure_creates_a_persistent_interface_with_an_address(), test_ensure_refuses_a_foreign_interface_with_that_name(), test_remove_deletes_only_our_tun_and_its_routes(), test_info_distinguishes_absent_from_other_errors() … |
| `tests/test_usage.py` | 806 | Учёт расхода трафика (usage.py): таблица учёта nftables и разбор её счётчиков, разницы; helpers: paths, _node, _nft_json | 22 — test_accounting_table_counts_devices_and_wan(), test_meter_keeps_nft_baseline_after_an_unavailable_listing(), test_meter_reinstalls_a_missing_nft_accounting_table(), test_meter_keeps_wan_accounting_when_route_read_fails(), test_meter_updates_accounting_after_a_confirmed_wan_route_change() … |
| `tests/test_validate.py` | 198 | Проверка конфига установленным Xray: версия, xray run -test, поиск плохих outbounds.; helpers: _fake_xray, _runs | 11 — test_no_binary_means_not_verified(), test_xray_socket_length_is_checked_in_bytes_before_starting_validation(), test_old_xray_is_refused_before_test(), test_valid_and_invalid_config(), test_temp_config_is_removed() … |
| `tests/test_verify_apk_update.py` | 83 | Validate the offline XGW APK update gate with deterministic SDK tool outputs. | 1 — test_apk_update_decision() |
| `tests/test_vpn_ui_dashboard.py` | 1294 | Windows-style home screen, using the offline XGW gateway fixture only.; helpers: gateway_state, dashboard, action_bridge, open_pool, pool_catalog, _check_tab_cycle | 40 — test_preview_renders_zapret2_on_open_and_refresh(), test_degraded_gateway_exposes_member_probe_counts(), test_map_opens_country_and_recents_only_record_confirmed_servers(), test_map_markers_follow_visible_recent_servers(), test_degraded_gateway_keeps_confirmed_vpn_details() … |
| `tests/test_vpn_ui_map_visibility.py` | 56 | A minimized map follows new state while leaving its animations stopped. | 1 — test_map_snaps_to_latest_country_and_stays_idle_when_minimized() |
| `tests/test_vpn_ui_sidebar.py` | 730 | Ряды с одинаковой страной сохраняют идентичность при живом обновлении списка. | 17 — test_preview_is_anchored_and_refresh_keeps_scroll_and_selection(), test_server_action_focus_after_refresh(), test_empty_search_result_focus_after_refresh(), test_header_clicks_sort_without_selecting_server(), test_map_pulses_only_for_visible_known_active_country() … |
| `tests/test_vpn_ui_window.py` | 344 | The complete Proton window renders confirmed gateway state. | 9 — test_theme_belongs_to_current_qapplication(), test_qt_cleanup_removes_closed_windows_and_owned_objects(), test_standalone_status_tracks_the_confirmed_route(), test_map_tracks_a_pin_change_and_restoration_from_gateway_state(), test_embedded_sections_open_inside_main_window_and_sync_theme() … |
| `tests/test_wan_sqm_snapshot.py` | 116 | ; helpers: link | 5 — test_reads_qdisc_layers_and_supported_gro_without_leaking_identity(), test_discards_reading_when_wan_changes(), test_unreadable_qdisc_does_not_invent_baseline(), test_refuses_to_measure_configured_lan(), test_samples_default_wan_when_gro_is_unavailable() |
| `tests/test_watchdog_progress_gate.py` | 96 | The installer waits for a completed step from the current process.; helpers: gate, write_progress | 3 — test_wait_progress_ignores_old_step_and_waits_for_new_completion(), test_wait_progress_stops_at_deadline_when_first_step_is_busy(), test_progress_gate_rejects_bad_current_snapshot() |
| `tests/test_wave3_close.py` | 300 | Только парсер счётчиков и конечное восстановление; сеть/службы не вызываются.; helpers: helper, snapshot, fake_baseline | 13 — test_guard_requires_postrouting_and_counts_only_denials(), test_reset_is_not_reported_as_zero_growth(), test_timeout_and_counter_growth_prove_only_local_barrier(), test_reset_is_not_a_postrouting_drop_proof(), test_fallback_runs_without_another_model_command() … |
| `tests/test_wave3_enable_probe.py` | 314 | Только новые границы диагностики enable: без служб и сетевых запросов.; helpers: sampler | 16 — test_failed_body_keeps_bytes_from_previous_reads(), test_invalid_baseline_cannot_reach_enable(), test_manual_sampler_run_outside_tracked_job_cannot_enable(), test_missing_or_untyped_loaded_is_explicit_unknown(), test_loaded_deadline_keeps_fast_facts_without_claiming_false() … |
| `tests/test_wave3_recovery.py` | 198 | Узкие регрессии по реальному отчёту wave3, без изменения сети и служб.; helpers: safety | 12 — test_install_stops_controller_before_code_and_starts_without_second_sigterm(), test_failed_install_resumes_only_paused_controller(), test_existing_implicit_on_does_not_become_off_on_failed_first_apply(), test_install_cannot_return_success_for_missing_requested_policy(), test_daemon_unit_preserves_child_transaction_on_sigterm() … |
| `tests/test_wave3_wan.py` | 55 | Обновление сохраняет действующий WAN; проверка без настоящей сети. | 3 — test_existing_unit_preserves_current_wan_even_after_partial_install(), test_preserved_wan_boot_key_is_not_written_back_to_current_interface(), test_update_does_not_move_active_wan_profile_named_xgw_lan() |
| `tests/test_xray_outbound_layout.py` | 176 | Xray outbound formats and optional real-core checks.; helpers: nested | 8 — test_flat_outbound_formats_preserve_settings_and_transport(), test_flat_settings_reject_ambiguous_or_unmapped_data(), test_flat_settings_reject_removed_vmess_and_trojan_fields(), test_already_flat_and_unrelated_outbounds_are_preserved(), test_flat_settings_detection_follows_binary_replacement() … |
| `tests/test_xray_poll_baseline.py` | 143 | Reproduce the Xray calls and the watchdog verdict for one signal poll. | 1 — test_xray_signal_poll() |
| `tests/test_xray_restart_sections.py` | 947 | ; helpers: _runtime, _legacy, _legacy_sniffing, rotation_configs, _write_rotation_configs, rehearsal_pair | 44 — test_projection_reports_only_fixed_changes_and_observatory_field_names(), test_projection_matches_unchanged_sections(), test_projection_stops_if_applied_configuration_changes(), test_reconcile_stages_metrics_and_existing_builtin_without_moving_bridges(), test_reconcile_detects_remaining_capture_drift_and_preserves_its_inbound() … |
| `tests/test_xray_traffic_rpc.py` | 162 | Fresh Xray traffic reads with an optional Unix gRPC channel.; helpers: paths, endpoint | 6 — test_grpc_requires_an_explicit_toml_setting(), test_reuses_channel_but_not_across_socket_replacement(), test_failure_falls_back_and_recovers_after_cooldown(), test_never_connects_to_legacy_or_unconfirmed_api(), test_discards_counter_sample_during_apply() … |
| `tests/test_xray_transition.py` | 148 | Read-only preflight for a version change across Xray outbound formats.; helpers: checkout | 6 — test_preflight_cli_checks_all_configs_without_writing_them(), test_preflight_stops_if_rollback_kernel_cannot_read_shared_form(), test_preflight_rejects_configuration_changed_during_check(), test_preflight_stops_while_a_transition_is_unsettled(), test_preflight_requires_a_valid_applied_configuration() … |
| `tests/test_youtube.py` | 235 | Проверка YouTube через сервер (М3, watch/youtube.py): доступность сайта и видеосети, скорость; helpers: _fake, _info, _good, _pick | 12 — test_sign_reads_bounded_page_through_authenticated_probe(), test_youtube_is_blocked_when_the_video_network_does_not_answer(), test_youtube_redirect_is_an_answer_and_the_speed_decides(), test_youtube_speed_file_failures(), test_youtube_settings_are_checked() … |
| `tests/test_youtube_telemetry.py` | 423 | Portable measurement regressions. Actual browser/CDP acceptance belongs on Ubuntu.; helpers: sample, changed, trial_row | 23 — test_acceptance_requires_seconds_and_fresh_media_not_sample_counts(), test_headless_playback_counts_elapsed_progress_and_cache_stalls(), test_headless_replay_separates_short_buffer_from_playback_result(), test_headless_strict_acceptance_counts_frozen_wall_clock_time(), test_headless_strict_acceptance_rejects_sampling_gaps_and_caps_window() … |
| `tests/test_zapret2.py` | 1105 | Границы нового выхода и возврат на VPN при отказах; без скачивания nfqws2.; helpers: setup | 43 — test_off_is_original_config_without_starting_anything(), test_selected_route_scope_and_priorities(), test_build_reserves_probe_port_and_starts_without_direct_rule(), test_bad_probe_never_enables_direct(), test_toml_validation_and_separate_marks() … |
| `tests/test_zapret2_bundle.py` | 310 | ; helpers: make_bundle | 15 — test_release_bundle_status_matches_installer_without_writing(), test_release_bundle_status_skips_target_for_invalid_source(), test_managed_lua_pins_match_the_build_inputs(), test_install_keeps_the_previous_version_at_its_original_path(), test_install_is_idempotent_and_wont_replace_different_bundle() … |
| `tests/test_zapret2_expiry_transport.py` | 196 | The Selective controller's real CONNECT and TLS path over loopback.; helpers: read_headers, cert_files, tunnel, media_url | 3 — test_selective_requires_exact_video_range_over_loopback(), test_selective_cdn_expiry_over_loopback(), test_vpn_redirect_respects_shorter_cdn_expiry_over_loopback() |
| `tests/test_zapret2_management.py` | 464 | Policy commands. Windows mocks only flock; Ubuntu exercises the real lock.; helpers: store, key, send, import_alt9 | 20 — test_atomic_edit_preserves_unrelated_engine_and_toml(), test_noop_and_stale_never_rewrite(), test_invalid_edit_is_private_and_never_writes(), test_probes_are_write_only_preserved_when_omitted_and_explicitly_cleared(), test_modes_require_prerequisites_and_do_not_change_engine() … |
| `tests/test_zapret2_management_linux.py` | 53 | ThinkCentre-only check: independent processes contend on the actual flock.; helpers: _writer | 1 — test_processes_compare_revision_inside_file_lock() |
| `tests/test_zapret2_panel.py` | 728 | Batch-1 status contract; no worker, Linux command, socket, or Qt is started.; helpers: fixture, view | 33 — test_selective_budget_blocker_works_before_enabling_the_mode(), test_imported_alt9_is_retained_but_not_offered_as_an_ordinary_choice(), test_alt9_view_exposes_saved_exclusions_with_edit_capability_only_while_off(), test_youtube_transport_is_never_reported_as_playback(), test_cdn_range_proof_is_explicit_and_revision_bound() … |
| `tests/test_zapret2_redirect.py` | 211 | Тесты: zapret2 redirect | 8 — test_redirect_resolves_on_vpn_and_direct_uses_same_final_url(), test_disallowed_redirect_is_never_requested(), test_loop_and_hop_limit_are_bounded(), test_redirects_share_one_time_budget(), test_fifth_redirect_can_load_body_and_is_shared_with_direct() … |
| `tests/test_zapret2_status_reader.py` | 82 | Status reader parity and the public CLI command. | 3 — test_compact_status_matches_card_without_database_or_events(), test_cli_status_selects_endpoint_and_returns_the_expected_fields(), test_cli_summary_reports_unavailable_reader_without_retrying_overview() |
| `tests/test_zapret2_trace.py` | 143 | Свидетельства обработки не подменяют доставку; ошибки не раскрывают журнал. | 9 — test_only_compare_observes_and_keeps_the_strategy_arguments(), test_private_messages_are_not_returned_and_partial_sends_are_visible(), test_missing_truncated_or_inconsistent_journal_is_incomplete(), test_scope_is_one_worker_invocation_and_queue_delta(), test_failed_diagnostics_never_publish_raw_errors() … |
| `tests/test_zapret2_web_refresh.cjs` | 360 | Тесты: zapret2 web refresh.cjs | — |

## 3. Архитектура, структуры данных и потоки выполнения

### 3.1. Точки входа и маршрутизация CLI

- **Единственный Python-исполняемый вход:** `xgw = xgw.cli:main` (`pyproject.toml:18-19`), `python -m xgw` (`src/xgw/__main__.py:1-4`), парсер argparse — `src/xgw/cli.py:45-435`. `main()` рано, до загрузки конфига, обрабатывает `tray`, `gui`, `logs --shutdown`, `preflight-xray`-подобные служебные ветви, затем `Paths.from_env()` → `config.load` → `log.setup/add_secrets` → диспетчеризацию (`src/xgw/cli.py:389-430`).
- **Команды верхнего уровня** (обработчики в `src/xgw/cli.py`, полный состав — в таблице 2.1): `generate` (`_cmd_generate`, 520-559), `apply` (`_cmd_apply`, 562-600), `status` (`_snapshot`/`_cmd_status`, 672-735), `servers`, `probe` (741-784), `pin`/`unpin`/`priority`, `enable`/`disable` (856-867), `net show|up|down|tun` (870-914), `run` (`_cmd_run`, 972-1132), `diag` (1178-1192), `install`/`uninstall` (1195-1260), `update-xray`/`update-singbox`/`cores`/`core` (1263-1384), `pool` (1387-1579), `panel` (1667-1694), `traffic`, `logs` (1697-1734), `singbox` (453-517), `gui`/`tray`. Скрытые служебные подкоманды, помеченные `argparse.SUPPRESS`: `cores run-job` (`src/xgw/cli.py:189`), `pool agent` (`:267`), `tray --run` (`:308`).
- **Системные точки входа:** `packaging/install.sh` → `python3 -m xgw install`; systemd-юниты вызывают `/usr/local/bin/xgw run|net up|cores run-job|pool agent|tray --run` (`packaging/xgw*.service`); Android `net.xgw.android.MainActivity`/`XgwVpn` (Kotlin) + JNI `Native.start/waitFor/stop` (`android/app/src/main/java/net/xgw/android/MainActivity.kt`, `XgwVpn.kt`, `Native.kt`, `android/app/src/main/cpp/xgwrun.c:57-132`).
- **UI-точки:** `xgw gui` (`src/xgw/gui/app.py:223-303`) запускает Proton-окно по умолчанию (`vpn_ui/main_xgw.py:40-85`) либо builtin Qt (`--builtin`); веб-панель стартует только внутри демона (`Panel` из `xgw run`, не отдельный процесс — `src/xgw/watch/panel.py:365-425`, `src/xgw/cli.py:948-969`); API Android — отдельный HTTP-сервер там же (`src/xgw/watch/appapi.py:122-160`), доступ снаружи только через Tailscale Funnel.

### 3.2. Жизненный цикл: загрузка ОС → демон → остановка

1. **До сети:** `xgw-net.service` (`Before=network-pre.target`, root, `CAP_NET_ADMIN+CAP_NET_RAW`) запускает `xgw net up` → `Capture.up()`/`_load`: TUN (если `capture.method="tun"`), policy routes/rules (`iprule`), nftables `ip xgw`/`ip6 xgw6` одной транзакцией и независимый выходной барьер `inet xgw_guard`; порядок/fallback разобран в `src/xgw/net/capture.py:479-618,643-702`, `src/xgw/net/nft.py:1145-1178`, `src/xgw/net/iprule.py:291-360`. При отсутствии применяемого inbound'а действует `capture.hold` (`block` по умолчанию) — трафик не выпускается мимо VPN (`README.md:866-894`, `src/xgw/config.py:106-141`).
2. **Ядра:** `xgw-xray.service` стартует Xray от пользователя `xray` с `CAP_NET_ADMIN CAP_BIND_SERVICE`, `ExecStartPre=xray run -test`, после запуска root выполняет `xgw net tun` (TUN/маршруты); `xgw-singbox.service` — только если существует `/etc/xgw/sing-box/config.json`, без capabilities, перед стартом `sing-box check`; сервис `xgw-core-recover@<core>` при pending-конфиге восстанавливает согласованные каталоги до запуска ядра (`packaging/xgw-xray.service`, `packaging/xgw-singbox.service`, `packaging/xgw-core-recover@.service`, `src/xgw/cores.py:914-935,1113-1186`).
3. **Демон:** `xgw.service` (`Restart=always`, `TimeoutStopSec=90`, `KillMode=mixed`, `ProtectSystem=strict`, `CAP_NET_ADMIN NET_RAW SETUID SETGID`, группы `xray xgw-panel-read`, `UMask=0077`) запускает `xgw run`. `_cmd_run` (`src/xgw/cli.py:972-1132`): root-проверка, `paths.ensure`, SIGTERM/SIGINT → `ShutdownTiming.request`; разовые миграции (`drop_telegram`, `split_kernel_direct`, `house_after_boot`), создание `Jobs`, `NetEvents` (мониторы `ip`, `busctl/systemd-logind`, `nft`), `StatusPage`, `Panel`; цикл перечитывает `config.toml`/`panel.json` по mtime и пересоздаёт `Daemon` с передачей состояния `adopt(previous)`; `--once` вызывает один `tick()` без панели/событий.
4. **Daemon.run** (`src/xgw/daemon.py:1129-1236`): шаги `tick()` в главном потоке; каждые `watchdog.interval_s ±20 %` (не реже 5/15 с при фоне, 1 с при ручном скане, 60 с в WAN_DOWN; `run`:1171-1204). `tick()` (`1842-2209`) — последовательность: забрать `_resumed/_net_event` (`_after_sleep` — сдвиг таймеров, `capture.up`; `_restore_tun`), sync capture/guard и `self.capture_info`, usage-учёт, ранний уход при `stopping`, free_pool-шаг, сигналы и StateMachine, обработка `XRAY_DOWN/WAN_DOWN/LEAK/probe.url`, `_scan_step`, ротация, профили/desync/zapret2/nfqws2, основной/pin/скорость, пул/YouTube/media, sing-box/ядра/netmon, запись статуса.
5. **Потоки:** тяжёлые операции вне главного шага — демон-потоки `xgw-freepool`, `xgw-conncheck`, `xgw-wan-dns`, `xgw-subscriptions`, `xgw-config-build`, `xgw-singbox-prepare`, `xgw-cores`, `xgw-netmon`, пул `ThreadPoolExecutor` для диагностики probe.url (конкретные запуски — `src/xgw/daemon.py:1491-1492,2417-2418,2600-2609,3247-3260,3461-3471,3556-3571,6566,6722-6728,2823-2826`; структуры job’ов — `476-686`). Многие фоновые job’ы ожидаются с ограничением (`refresh_wait=2 с`, `build_wait=0.1 с` в отдельных местах, общий `BACKGROUND_STOP_GRACE=3 с`).
6. **Штатная остановка:** SIGTERM → `stop`; `run` дожидается конца текущего шага (внутри `tick` проверки `stopping`), завершает `_drain_background_on_stop` (потоки/джобы до 3 с), `close_traffic_metrics`, `close_desync(keep_engine=False)`, `diary.flush(force=True)`, `meter.flush(store)`, `store.close`; CLI затем `jobs.stop`, `events.stop`, `panel.stop`, `shutdown.report` (`src/xgw/daemon.py:1208-1235`, `src/xgw/cli.py:1113-1132`). **Аварийное завершение** — systemd убивает процесс; сетевой fail-closed обеспечивают оставшиеся nft/ip rule/blackhole-guard, повторный `net up`/watchdog-восстановление; независимого crash-recovery daemon-состояния, кроме SQLite/файлов и `xgw-core-recover`, нет.

### 3.3. Данные, конфигурация, хранилища

- **`Config`** — dataclass-дерево из 24 секций (`Network`, `Capture`, `TailscaleConf`, `TrayConf`, `FreePoolConf`, `Subscription`, `Manual`, `Filters`, `Probe`, `Speed`, `Fragment`, `Routing`, `Zapret2`, `Media`, `Dns`, `XraySection`, `CoreSection`, `Apply`, `Watchdog`, `StatusConf`, `Notify`, `PanelConf`, `Managed`, `Config`; `src/xgw/config.py:70-673`). Загрузка: `tomllib` → дефолты → `_merge_managed` (данные панели из `/etc/xgw/panel.json`, `src/xgw/config.py:746-815`) → `_validate`/`retire_obsolete`/`_modernize_dns` (`901-1599`); ошибка типов/неизвестные ключи в основном WARN, часть значений исправляется. Ключевые дефолты/лимиты см. §3.6 и `config.example.toml:1-504`; версии ядер — `src/xgw/config.py:515-518,535-540`; сеть/ports: `xray.metrics_port=10086`, `socks_port=10808`, `http_port=10809`, `probe_port_base=20001`, etc. (`config.py` dataclasses).
- **Состояние:** `/var/lib/xgw/state.db` SQLite (`SCHEMA_VERSION=1`, `src/xgw/store.py:25,122-513`): таблицы/ключи meta (pin, main, speed, rating, budget, trials, …), `scans`, `usage`, узлы/события/квоты; несколько read-only/writable соединений, `busy_timeout`, при BUSY fallback чтения (риск R6 в §7). Кэши подписок — `/var/lib/xgw/cache/` (body 0600 + `.json` metadata, `src/xgw/store.py:700-761`); атомарные JSON-снимки — `status.json`, `last-good.json`, `inventory.json`, `cores.json`, `devices-down.json` (`src/xgw/paths.py:65-227`). `/var/lib/xgw` 0700, config/panel 0600, конфиги ядер 0640 root:xray (`src/xgw/install.py:1113-1151`).
- **`panel.json`** — управляемые из панели/CLI подписки, отдельные ссылки, устройства, приоритеты, Tailscale, free_pool selection/policy, desync policy; сериализация под `file_lock`, допустимые URL прошли `check_url` (`src/xgw/managed.py:1-205,905-952`).
- **Форматы:** TOML конфиг; JSON Xray/sing-box, JSON-подписки и base64/plain share-link тексты; SQLite; JSONL-журналы desync; nftables DSL; dnsmasq conf; systemd unit/env; Android SharedPreferences + JSON конфиг Xray.
- **Криптография/аутентификация:** системный TLS (`ssl.create_default_context`) для HTTPS/DoH/DoT с проверкой сертификата; pin сертификата Reality/`pcs` — на уровне ядра; пароль телефона/HMAC-SHA256 (`src/xgw/phones.py:73-96`, заголовки `X-XGW-Phone/-Time/-Nonce/-Signature`), Android Keystore; cookie панели = HMAC-SHA256(token, "xgw-panel") и `hmac.compare_digest`, токены `secrets.token_urlsafe`; собственных крипто-примитивов, кроме HMAC/QR/парсеров, нет (`src/xgw/fetch.py:53-79`, `src/xgw/watch/panel.py:2298-2324`, `src/xgw/phones.py`, `src/xgw/qr.py`). Аутентификация Xray API — Unix-сокет `/run/xgw-xray/api.sock`, права 0750/UMask 0007 (`packaging/xgw-xray.service:32-34`), sing-box без capabilities.

### 3.4. Сквозной поток подписка → конфиг → применение

1. `engine.collect` (`src/xgw/engine.py:392-472`) читает источники из конфига/panel, для каждого `_load_subscription` (`568-677`): `fetch_subscription` с таймаутом 15 с/3 повторами, HTTPS обязателен если не `allow_http`, строгий DNS только шифрованные резолверы, guard «никаких служебных адресов» для прямого/проксированного запроса, редиректы максимум 5 с запретом HTTPS→HTTP и удалением Authorization/Cookie при смене origin (`src/xgw/fetch.py:250-386,444-508,534-654,698-840`). Тело до 128 MiB (`src/xgw/fetch.py:33`).
2. `parse_body` (`src/xgw/parsers/common.py:352-442`) различает base64/plain links, Xray JSON и sing-box JSON, Clash YAML отклоняет. Каждая ссылка → `RawServer` (`src/xgw/parsers/common.py:37-52`) с Xray-outbound и/или `SingboxSpec` (`src/xgw/parsers/common.py:23-34`), конвертация `convert.to_xray/to_singbox` (`src/xgw/parsers/convert.py:48-455`). `engine` превращает в `ServerNode` (`src/xgw/model.py:72-116`), варианты/отпечатки/история Hysteria2 — `split_variants` (`src/xgw/model.py:124-302`), устойчивая идентичность REALITY — `src/xgw/reality.py:206-393`.
3. `engine.assemble` (`src/xgw/engine.py:718-937`): выбор узлов `builder.select_nodes` (мёртвые/служебные/дубликаты/лимиты), рейтинг/стоимость (`rating.py`, `cost.py`), `builder.build` (`src/xgw/generator/builder.py:957-1436`) строит Xray JSON: outbounds/proxies с цепочками `dialerProxy`, теги/порты probe-inbounds, балансировщики `auto`/`pool`/`youtube`, `burstObservatory` с GET (заморозка), DNS/DoH Яндекса, sniffing, routing RU-direct/bypass/blocked, TPROXY/TUN inbounds, fragment/split/finalmask/NFQ/sing-box outbounds, API на Unix-сокете, metrics; `src/xgw/generator/diff.py:81-170` вычисляет API-план либо restart-причины (dns, policy, API, inbounds, основные outbounds; `API_OUTBOUND_PREFIXES` — `fragment`, но **не** `nfqws2-`).
4. `generator/validate.py` запускает `xray run -test` (поиск битых outbounds, min версия, кэш rejected); `generator/singbox.py` — `sing-box check` и конфиг sing-box с локальными SOCKS-мостами к Xray; `apply.applier.Applier.apply` (`src/xgw/apply/applier.py:97-315`) под `paths.lock_file`: diff → если нужен restart — `validate`, `_restart_and_wait` (systemd/pidfile/process, до 15 с), иначе API-команды (`xray api ado/rmo/adi/rmi/adrules/bi` через subprocess, `xraycore/api.py`), `api_dirty` при неподтверждённом API; rollback на `last-good.json`; `persist` инвентаря/кэшей (`src/xgw/engine.py:1264-1311`).
5. **Два ядра:** `engine.apply_all` (`src/xgw/engine.py:1369-1404`) сначала sing-box, затем Xray. Для управляемых поколений `singbox_generation.prepare` поднимает кандидата blue/green через `systemd-run` (два поколения одновременно, 300 с drain), `finish` переключает Xray-мосты API и retire; `recover` чинит `uncertain` (`apply/singbox_generation.py`, `singbox_process.py`). Ограничения/гонки — §7.
6. **Daemon-режим:** `Daemon._refresh` запускает `engine.collect` в фоне; `_rebuild`/`_start_build` собирает `engine.assemble` над снимком; `_finish_build` проверяет актуальность по `job.cfg is self.cfg`, `inputs`, штампу и `quarantine_revision`, применяет `_apply`/`engine.apply_all`, пишет событие/инвентарь; устаревшие сборки отбрасываются (`src/xgw/daemon.py:3214-3722`, `src/xgw/daemon.py:3369-3608`). Демон имеет приоритетные/обычные запросы сборки `_BuildRequest` с коалесценцией.

### 3.5. Watchdog, состояния и переключение

- `src/xgw/watch/states.py:State` (приоритет `XRAY_DOWN > WAN_DOWN > LEAK > PROBE_TARGET_UNREACHABLE > ALL_DEAD > RESERVE > DEGRADED > HEALTHY`), `Signals`, `StateMachine.update` (`src/xgw/watch/states.py:26-111`).
- `Daemon._signals` (`src/xgw/daemon.py:2210-2309`): `observatory` Xray (`metrics.fetch_applied` — GET `/debug/vars` по Unix-сокету/HTTP), API-balancer, число мёртвых/живых, провайдер (TCP/DNS, `_check_provider`), e2e GET через HTTP-in, leak (trace_location), `probe_target`; поправки «под нагрузкой» (`_dead_but_busy`, `_late_under_load`, `_late_under_load`), unknown members; `StateMachine` результат — вход в `_handle_xray_down`, `_handle_leak`, `_rotate`, `_scan_step`, `_reserve_step`, `_main_step`.
- **Ротация:** `apply/rotation.py` `plan_rotation`/`plan_promotion` (`src/xgw/apply/rotation.py:80-219`) — отсев по свежести/качеству, пороговые 0.7/0.85, учёт `filters.rotate_after_min`, числа запасных, приоритетов; демон `_rotate` (`src/xgw/daemon.py:4207-4322`) → `_rebuild(prefer=...)`, `complete`-callback пишет событие/метки. Сканы запасных — `src/xgw/watch/scan.py:scan_node` через probe-inbound, `ScanResult.OK/SLOW/FROZEN/BODY_RESET/STALL_BEFORE_BODY/CONNECT_FAIL/TIMEOUT` (`src/xgw/watch/scan.py:1-11,54-272`), бюджет `SCAN_BUDGET=8 с`, `scan_minutes`, `watchdog`/`probe_budget`, случайный размер тела (`SCAN_CAP_BYTES`, `RANDOM_MIN`).
- **Скорость/основной сервер:** `src/xgw/watch/speed.py:measure` через probe-inbound, `best/choose_main/faster`, `Daemon._main_step` (`src/xgw/daemon.py:7194-7269`) и `_pin_main/_hold_pin` (API `bo`), `pin`/`manual` — отдельная ручная ветвь (`_manual_step`, `7077-7147`), `actions.pin/unpin` (`src/xgw/actions.py:200-275`). Состояние `main/pin/speed/rating` → SQLite.
- **События:** `src/xgw/watch/events.py:NetEvents` без библиотек читает `ip monitor`, `busctl monitor`, `nft monitor` (подпроцессы, перезапуск с backoff, очередь 256, debounce 2 с/burst 0.25), `Daemon.wake` просыпает `_sleep`; `rules` — немедленный `_guard_now` (`capture.loaded/restore_guard`), `net` — `_restore_tun`, `sleep` — `_after_sleep` (`src/xgw/watch/events.py:114-319`, `src/xgw/daemon.py:1333-1435`).
- **Hello/health и проверки:** `src/xgw/watch/checks.py:http_get_via_proxy` (CONNECT/HTTP, TLS, chunked, Range, silence/max_total, TCP_INFO, UA pool, trace_location), `watch/guard.py` passive traffic guard, `watch/shadow.py` отдельный Xray/systemd-run для теневой пробы, `watch/target.py` диагностика недоступного probe.url/альтернативные hosts, `watch/youtube.py` проверка YouTube/медиа, `watch/resolvers.py`, `watch/hosts.py`, `watch/notify.py`, `watch/record.py` (AF_PACKET pcap 10–300 с, ≤50 МиБ, кольцо 3), `watch/status.py` сборка JSON статуса, `watch/status_snapshot.py` строгая валидация/атомарная запись. Интерфейсы, auth и детали статуса — §3.7; точные символы/строки — таблица 2.1.

### 3.6. Сеть, nftables, TPROXY/TUN, zapret2/nfqws2 и FreePool

- **nftables:** `src/xgw/net/nft.py` — собственные таблицы `ip xgw`, `ip6 xgw6` и независимый барьер `inet xgw_guard` (`GUARD_CT=0x20000000`, `SINGBOX_CLOSE_CT=0x04000000`, `TS_SET="ts_direct"`, `TS_EXIT_SET="ts_exit_direct"`, `DIRECT_MAX=1<<30`, `FP_NET="10.250.0.0/16"`, `NTS_KE_PORT=4460`, `QUIC_MATCH` — `src/xgw/net/nft.py:88-133,587-590,659-660`). `render*` строит детерминированный текст; `apply` загружает через stdin `nft -f -` (без shell) одной транзакцией; `delete`; `listing`/`generation` для сверки; `Capture` (`src/xgw/net/capture.py:479-618,643-702,970-1104`) оркестрирует routes→nft→settle, baseline, guard; `iprule.py` — правила приоритета 90/95/100, blackhole metric 4096, TUN/containers (`src/xgw/net/iprule.py:291-360,380-418`); `tun.py` — `tuntap`/адрес `169.254.10.1/32`/rp_filter/MTU; `sysctl.py`, `nm.py`, `dnsmasq.py`, `ufw.py`, `sleep.py`, `lan.py`, `conncheck.py` — системные обвязки; `src/xgw/net/cmd.py:19-41` — единый `subprocess.run(argv, timeout=15)` без shell.
- **Пакетный путь (упрощённо):** LAN/lo TCP/UDP → nft prerouting/output → TPROXY/NAT на локальный Xray (`tproxy-in`, порт `tproxy_port` по умолчанию 12345) или TUN-интерфейс (`tun-in`), метки `mark_proxy`/`mark_containers` → policy routing; Xray outbound с `mark_bypass` идёт мимо; sing-box-мосты/сокеты — direct; DNS :53 → Xray dns-out; `loopback_guard` не даёт помеченным пакетам ходить к службам хоста; `v6_guard`/`capture6` для IPv6; `bypass_hosts`/ICMP/частные сети/`exclude_cidrs` исключены. Fail-closed при отсутствии inbound: `blocked`; fail-open только `fail_mode="open"`/`hold="direct"`. Точные цепочки/исключения — `src/xgw/net/nft.py:679-909` (IPv4) и `:1045-1194` (guard/engine/selected), `README.md:843-912`.
- **zapret2/NFQUEUE:** `src/xgw/zapret2.py` (1200) — режимы `off/compare/selective/standalone` (`src/xgw/config.py:397-431`), `Runtime.gate`/`Controller` state machine, TTL/бюджет/пробы, `MARK=0x10000000`, `FAKE_BIT=0x40000000` (`src/xgw/zapret2.py:35-80`); `src/xgw/nfqws2.py` (600) — универсальный L3/L4-движок, профили/аргументы/offload `ethtool`, `Runtime/Controller`; `zapret2_bundle.py` — проверка/установка managed-комплекта 1.0.9 (`validate`, `install`), `zapret2_trace.py` — трассировка. `desync/` — большой слой (24 файла) офлайн-экспериментов/доказательств (cache, experiment, shadow, tournament, flowseal, jobs, worker, event_socket, vpn_access/control, route_evidence, monitor_*), runtime worker с NFQUEUE lease/owner/stall через `/proc` и systemd-run (`src/xgw/desync/worker.py:73-153,356-387`).
- **FreePool:** `src/xgw/freepool/` (15 файлов): `models.Variant`/`variant_id=sha256(provider|host|port|transport|outbound|singbox)[:32]` (`src/xgw/freepool/models.py:46-90`), `providers.py` парсит VPN Gate/VPNBook/igareck/mahdibland (`src/xgw/freepool/providers.py:49-65,139-206,224-262,429-497`), `store.PoolStore` (`/var/lib/xgw/freepool`, snapshots/candidates 0600, leases/credential history, `src/xgw/store.py:1-15,144-460`), `pool.FreePool` (расписания, бюджеты, `check_some`, summary, `src/xgw/freepool/pool.py:43-58,143-170,232-346,512-707,738-819,880-927`), `probe.py` (Xray/sing-box/SSTP-проба, `src/xgw/freepool/probe.py:191-439`), `backend.py` + `agent.py` (SSTP через sstpc/pppd в netns, veth `fpv/fpi`, systemd `xgw-fp@`, `/var/lib/xgw/freepool`), `traffic.py` (admission/egress evidence/regions/pin), `stats.py`/`diary_*`/`wan_epoch.py`. **Ключевое ограничение:** SSTP-туннели и серверы с hostname не допускаются к трафику устройств (`Admission.BACKEND`/`ADDRESS`, `src/xgw/freepool/traffic.py:203-237,240-256`), в трафик идут только Xray/sing-box с публичным IPv4-литералом; так что FreePool в основном передан в «наблюдение/частично».

### 3.7. Интерфейсы и HTTP-безопасность

- **Панель (`src/xgw/watch/panel.py:144-147,2302-2410,2443-2642`, `src/xgw/ui/app.js`)**: `127.0.0.1:<panel.port>` (8781 default), cookie `xgw_panel=HMAC(token,"xgw-panel")`, HttpOnly/SameSite=Strict/Max-Age=1 год, Secure на tailnet; одноразовый login-код (SHA-256 в `/run/xgw/panel-login`, TTL 60 с, `new_login/use_login`), `?token=` больше не аутентифицирует; POST требует `X-XGW-Panel: 1`, Origin/Sec-Fetch-Site/Host allowlist (127.0.0.1/localhost/tailnet serve), JSON-тело ≤64 КиБ; CSP `default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; ...`, nosniff, DENY, no-store. JS строит DOM через `textContent/createElement` (нет `innerHTML/eval`), статические ресурсы отдаются без cookie. Endpoints: `GET /api/state`, `/api/pool`, `/api/traffic?days=1|7|30`, `/api/zapret2/overview|status`, `/records/<name>`, POST `/api/<action>` (список действий — `src/xgw/watch/panel.py:2553-2586`, `app.js`, `src/xgw/watch/appapi.py:72-78`); zapret2-страница — отдельные `/api/zapret2/*`.
- **Android API (`watch/appapi.py`)**: отдельный HTTP-сервер `127.0.0.1:8782`, снаружи только Tailscale Funnel (Host проверяется), `/api/hello`, `/api/pair` без подписи, остальные HMAC-SHA256 телефона (time ±60 с, nonce в `/run`, rate 60/мин на телефон, 10 неудач/мин на шлюз → 429 на минуту, тело ≤65536, gzip >2 KiB, whitelist 24 действий; `/api/phone-config` отдаёт конфиг с секретами только подписанному телефону). Ключи — `phones.py`, `/var/lib/xgw/phones.json` 0600; pairing-код/QR — `qr.py`.
- **Страница статуса LAN (`watch/status_page.py`)**: `:8780` на адресе шлюза, токен/cookie HMAC, readonly `/`, `/status.json`, POST `/login`; рендер HTML с `html.escape`, CSP без script; Host-check отсутствует (слушает LAN, не WAN), compare_digest без rate-limit.
- **GUI:** builtin Qt (`src/xgw/gui/`) — `xgw gui --builtin`, session file `~/.config/xgw/gui.json` 0600 (cookie HMAC, не токен), API `http://127.0.0.1:<panel.port>`, `X-XGW-Panel: 1`, опрос 3 с/15 с, 7 разделов (`window.SECTIONS`: overview/servers/subscriptions/devices/traffic/diagnostics/extra), вход через `pkexec xgw panel --gui-login` → одноразовый код; `zapret2.py` в builtin не подключён; тёмная тема `theme.py` есть, но `src/xgw/gui/app.py:283` всегда ставит light. `vpn_ui/` — Proton-совместимое PySide6/PyQt6-окно (в бою PyQt6), реальный `XgwBridge` подтверждает действия по следующему состоянию (30 с), guard только 4 действия в standalone; демо-модули не в рабочем окне. Трей `src/xgw/tray.py`/`trayapp.py` — отдельный токен `X-XGW-Tray`, сторож с backoff, `--replace` по `/proc`-эвристике; KWin-подъём окна. Android WebView-страница — `android/app/src/main/assets/{index.html,app.js,app.css}` (1397/345 строк), мост `window.XGW`/`window.xgwDone`, локальный `file://`, CSP, без сети.
- **Android VPN:** `XgwVpn` (VpnService, TUN fd 3) → `Native.start` (`android/app/src/main/cpp/xgwrun.c:57-110`: fork, `prctl(PR_SET_PDEATHSIG)`, dup2 fd 3, log, execve libxray.so) → `PhoneXray` (конфиг `filesDir/xray/config.json`, `xray run -test`, geo-файлы, `XRAY_TUN_FD=3`); `MainActivity` WebView + `@JavascriptInterface Bridge` (call/pair/download/vpn/paste/settings).

### 3.8. Модель памяти, конкурентности, ввода-вывода и криптографии

- **Python-процессы:** демон — один главный поток (tick) + daemon-потоки выше; блокировки `threading.Lock` для пользовательских запросов/логов/сокетов, `threading.Event` для пробуждения/отмены, `file_lock` (`fcntl.flock`) для конфигов/apply/cores/managed, SQLite соединения с таймаутами. Потоки-демоны не джойнятся при перечитывании конфига (состояние переносится `adopt`); на остановке ждём ≤3 с, остальное умирает с процессом. Многие «общие» поля меняются только главным потоком, фоновые job’ы возвращают результат через поля под GIL; это источник гонок, перечисленных в §7.
- **Память:** Python-куча; крупные тела подписок до 128 MiB, кэш профилей/инвентарь, LRU fingerprint/geo; в C-части Android — argv/env строки JNI, fork без лишних аллокаций. Утечки ФД/процессов: см. риски (PidfileXray/ProcessXray, sing-box stop, temporary files, event sockets).
- **I/O:** сеть — stdlib sockets/TLS (`fetch.py`), HTTP-серверы `BaseHTTPRequestHandler`/`ThreadingHTTPServer` с ограничением соединений/дедлайнов (`src/xgw/watch/httpbound.py:19-56`, limits 32/16/16/8, body limits), subprocess argv без shell, файлы через `os.open`/`atomic_write`/fsync (не strict для некоторых), SQLite, `/proc`, `/sys`, nft stdin. TLS-контекст кэшируется по CA bundle stamp; `strict_dns`/защита от SSRF реализована в `fetch.py` (public IPv4, запрет bogon/embedded IPv6/NAT64, DoH/DoT, проверка pin не отключает сертификат).
- **Криптография:** стандартные HMAC/SHA-256/secrets/ssl; Android Keystore; никаких самописных шифров (кроме QR-кодера и парсинга). В `reality.py` — только эвристика сохранения идентификаторов, не крипто.

## 4. Реальная готовность («Документация vs Код»)

### 4.1. Подсистемы, реализованные полностью (по коду и покрытию)

| Подсистема | Состояние и подтверждение кодом |
|---|---|
| CLI/конфиг/данные | argparse-диспетчер всех команд, `Config` со всеми секциями/валидацией, атомарные записи, SQLite-схема/миграции, шифрование/маскирование секретов, `status`/`servers`/`traffic`/`logs --export` — реализованы (`src/xgw/cli.py`, `config.py`, `store.py`, `paths.py`, `watch/status.py`, `logs.py`). Есть только краевые дефекты §7. |
| Подписки → конфиг → применение Xray | Полный конвейер: парсеры 8 протоколов + Xray/sing-box JSON, конвертеры, генератор Xray (TPROXY/TUN/DNS/routing/fragment/NFQ/sing-box-мосты/балансировщики/API/metrics), `xray run -test`, diff API/restart, apply/rollback/last-good/окно рестарта (`src/xgw/parsers/`, `generator/`, `apply/applier.py`, `engine.py`). |
| Демон-watchdog и автоматика | Полный цикл `Daemon.run/tick`, `StateMachine`, метрики/API/e2e/provider/leak/probe.url, сканы, ротация, профили, pin/main/speed/guard, YouTube/media, sing-box-поколения, ядра, netmon, события, уведомления, recorder (`src/xgw/daemon.py` 8402 строки, `src/xgw/watch/`, `src/xgw/apply/rotation.py`). |
| Установка/службы/удаление | Установщик с diag, журналом `/var/lib/xgw/backup/install.json`, системными юнитами, NM/sysctl/ufw/dnsmasq, первичным сбором; удаление по журналу; 10 systemd-юнит/сокетов (`src/xgw/install.py`, `uninstall.py`, `packaging/`). |
| Веб-панель/трей/GUI/Android | Панель + 50+ действий, WebSocket-free polling, CSP/CSRF/cookie, отдельный API Android, LAN-страница статуса, Qt builtin, Proton `vpn_ui`, трей, Android VPN-клиент/WebView-мост/подпись/обновление конфига — код присутствует и связан. Ограничения перечислены в 4.2. |
| Zapret2/NFQUEUE/desync | Реальный NFQUEUE-контроллер, preflight, managed-комплект 1.0.9, flowseal/H05-стратегии, systemd-run, lease/owner/stall, event socket, jobs, офлайн-эксперименты. Часть desync — инструментарий доказательств, не автоматический планировщик (4.2). |
| Обновление ядер | `cores.Job`: GitHub release check, pinned/API SHA-256, скачивание, precheck, `renameat2(RENAME_EXCHANGE)`, systemd-служба `xgw-core`, pending/recovery/rollback, 24-часовой watchdog (`src/xgw/cores.py`, `xraycore/update.py`, `sbcore/update.py`). |

### 4.2. Частично реализованное, ограниченное, отключённое, захардкоженное

- **FreePool — опытный/частично включённый режим.** SSTP-туннели проверяются, но **не допускаются к трафику устройств**: `traffic._admission` возвращает `BACKEND` для не-Xray/sing-box и `ADDRESS` для hostname-серверов (`src/xgw/freepool/traffic.py:203-237,240-256`); в трафик идут только Xray/sing-box с публичным IPv4-литералом. `NOT_MODIFIED` в enum есть, но ни один парсер/поллер его не возвращает (`src/xgw/freepool/models.py:19-29`, `providers.py`); реальные туннели и живые пробы — вне CI (`tests/stand/freepool_sstp.py` — не тест-файл, только helper). `pool.agent`/`xgw-fp@` — полностью написанный SSTP-агент, но его допуск к production-трафику — следующий шаг (`src/xgw/freepool/traffic.py:98`, `:243`).
- **Desync: часть — офлайн-исследования/доказательства, а не автоматика:** `experiment.py` ставит `path_verified: False`, `playback: "NOT_RUN"`, `shortlist` → `apply:false` (`src/xgw/desync/experiment.py:264-302,388-407`); `cache.py` — только сохранение/поиск исключений; `shadow.py` — только оценка starvation; `tournament.py` — plan/replay, `apply:false`; `flowseal.prepare` — `state:"prepared"`, `apply:false` (живой production-путь — отдельный `flowseal.live_arguments`); `route_evidence/vpn_access/vpn_control/lan_control` — read-only атрибуция. `zapret2_control.card` всегда отдаёт `"playback": "not_tested"` и пустой `probes` (`src/xgw/watch/zapret2_control.py:1-489`).
- **Zapret2/NFQ:** `zapret2.mode` по умолчанию `off`; сравнение/селектив/standalone — режимы с явными gate/budget/TTL; `zapret2.probe_enabled` + `capture.mode()=="on"` обязательны для шага (`src/xgw/daemon.py:2153-2167`). `nfqws2` универсальный движок использует `queue ... bypass` (`src/xgw/net/nft.py:1148`), т.е. при недоступном слушателе пакеты очереди могут пройти — не fail-closed (см. §7). В `desync.preflight` закреплена версия 1.0.7 (`src/xgw/desync/preflight.py:27`) при актуальном managed-комплекте 1.0.9 (`src/xgw/zapret2_bundle.py:14`) — проверка совместимости внешнего набора/маршрут для старой версии, а не managed 1.0.9.
- **gRPC-трафик:** опционален; без `grpcio/protobuf` или при ошибке — fallback на HTTP `/debug/vars` (`watchdog.traffic_metrics_grpc`, `xraycore/traffic_rpc.py`); `requirements` extras не устанавливаются установщиком.
- **Qt builtin:** страница `src/xgw/gui/zapret2.py` не подключена в `window.SECTIONS`/builtin-окно (только через Proton `vpn_ui/xgw/tools_window.py`); тёмная тема `theme.py` поддерживается, но `src/xgw/gui/app.py:283` всегда применяет `light`; `QSettings("XGW","gui")` создаётся и не читается (`src/xgw/gui/window.py:469`). `vpn_ui` демо-компоненты (`views/sidebar_view.py`, `views/settings_drawer_view.py`, `components/feature_tile.py`, `components/toggle_switch.py`, `components/status_badge.py`, `core/state.py`) в боевом `XgwWindow` не подключены; `request_feature/request_protocol/request_settings` у `XgwBridge` ни к чему не привязаны.
- **Android:** release только `arm64-v8a`, debug — `arm64-v8a` + `x86_64`; sing-box в APK нет, только Xray; из пульта убраны `freepool/*`, `netcheck`, `cores/*`, `tailscale/login|serve|funnel|ssh`, часть device/tailscale-действий (`src/xgw/watch/appapi.py:72-78`, Android `assets/app.js`); `versionName=0.1.18` при ядре 0.2.0, default `versionCode=8`, исторический APK в репо подписан CN=Android Debug (`android/app/build.gradle.kts:143-157`, `android/RELEASE-SIGNING.md:48-66`); `xrayDir` по умолчанию — Windows-путь `C:/toolchain/xray/26.11.9` (`android/app/build.gradle.kts:14`), Xray-архивы в репо не лежат. `Gateway.hello()` не вызывается; `Gateway.path/directError/skewMs` — статические глобалы; часть UI использует deprecated `startActivityForResult/onBackPressed`.
- **Ряд функций/флагов жёстко зашит:** версии `XRAY_VERSION="26.11.9"`, `SINGBOX_VERSION="1.14.7"` (`src/xgw/config.py:518,537`); URL GitHub/pinned SHA (`src/xgw/xraycore/binary.py:31,36-47`, `src/xgw/sbcore/binary.py:26-41`, `REVIEWED_SHA256`); `install.LAUNCHER=/usr/bin/python3 -I` (`src/xgw/install.py:77-85`), `UNITS/UNIT_FILES/FP_USERS` (`:46-75`), port 8780 в `_summary` (`:1755-1762`); лимиты `src/xgw/daemon.py:81-320` (десятки таймаутов/бюджетов — перечислены в разборе `daemon` и таблице 2.1); `MANAGED` `HAPP_AGENT="Happ/3.13.0"`, `DEFAULT_REFRESH=60` (`src/xgw/managed.py:955-958`); `cores` `JOB_STALE=30 мин`, `E2E_WAIT=45 с`, `CHECK_EVERY=24 ч` (`src/xgw/cores.py:55-68`); `fetch.MAX_BODY=128 MiB`, `DEFAULT_TIMEOUT=15`, retries (2,4,8) (`src/xgw/fetch.py:30-34`); nft marks/limits (`src/xgw/net/nft.py:88-133`), iprule preference 90/95/100/blackhole 4096 (`src/xgw/net/iprule.py:59-62`), `src/xgw/net/tun.py:31-33`, zapret2 marks/ports/budget (`src/xgw/zapret2.py:35-80`), nfqws2 profiles/timings (`src/xgw/nfqws2.py:23-42,150-195`), desync budgets (`src/xgw/desync/schema.py:42-54`, `event_socket.py`, `jobs.py`), Android versions/SDK/Xray SHA (`android/app/build.gradle.kts:12-19,150-155`).
- **Отключено/условно:** `core.mode="xray"` отключает установку sing-box (`src/xgw/install.py:1078`); `singbox`-поколения несовместимы с WireGuard при существующем применённом конфиге (`src/xgw/apply/singbox_generation.py:387-391`); `capture.method="tun"` опционален; `free_pool.mode="off"` по умолчанию; `speed.youtube`/`media.youtube_mode` управляют медиа-подсистемой; `watchdog.traffic_metrics_grpc`; `zapret2.mode`/`probe_enabled`; `cfg.capture.local` (без него нет проверки утечки/защиты машины — `src/xgw/daemon.py:708-716`); `notify.desktop`; `status.lan_page`; `core.mode`.
- **Документация отстаёт от HEAD:** `README.md:264-274,775,2313` — Xray 26.10.21 / sing-box 1.14.3 / nfqws2 1.0.7 / ветка `integration/zapret2-batch1` / «панель на настоящей машине не открывалась», тогда как код и ROADMAP фиксируют 26.11.9/1.14.7/1.0.9/`integration/proton-ui-20261211`; `ROADMAP`/`STATUS-INDEX`/`NEXT_STEP` описывают состояние на `2ecf02f5`, а HEAD `30bff0ad` на 5 коммитов новее (CI-изменения release), тегов 0, веток `integration/*` локально нет; `AUDIT_INDEX.md` — снимок 8 ноября `b31f0dc2` с устаревшими строками. См. §5.2/§6.
- **Первый запуск:** `xgw install` без `config.toml` создаёт пример и завершается кодом 1 с требованием повторного запуска (`src/xgw/cli.py:1204-1225`); `xgw generate` не проверяет `inventory.complete`, в отличие от `apply` (`src/xgw/cli.py:520-536` vs `568-571`); `inventory.json` пишет только демон, поэтому `xgw priority/core` без демона могут видеть пустой/устаревший список (`src/xgw/engine.py:151-186`, `src/xgw/cli.py:814`, `src/xgw/actions.py:549`). `xgw apply` при `restart_deferred` не восстанавливает pin и не персистит (`src/xgw/cli.py:589-599`).

### 4.3. TODO / FIXME / XXX / HACK / заглушки (полный поиск)

- Во **всём собственном коде и тестах** (`src/`, `vpn_ui/`, `android/`, `tests/`, `packaging/`, `.github/`) маркеров `TODO|FIXME|XXX|HACK|TBD|WIP` — **0 фактических**. Единственные совпадения по всему репозиторию — в сторонних исходниках:
  - `third_party/zapret2/nfq2/darkmagic.c:1845` — `// HACK HACK ...`;
  - `third_party/zapret2/nfq2/protocol.c:1055` — `/* TODO: ... use 100 as a number for V2 ... */`.
  - В `src/xgw/daemon.py:2819,2824` слово `todo` — локальная переменная `_diagnose_target`, не маркер.
- **Абстрактные `NotImplementedError` (не заглушки, есть реализации):** `src/xgw/cores.py:639,642,646,650,654,658,662` (`cores.Adapter` — 7 методов, `XrayAdapter`/`SingboxAdapter` реализуют, `src/xgw/cores.py:665-792`); `src/xgw/apply/singbox.py:51` (`SingboxService.reload`, реализации `SystemdSingboxService.reload`:58-59 и `PidfileSingboxService.reload`:65-69). Других `NotImplementedError/...` в `src/`, `vpn_ui/`, `android/` нет.
- **`pass`/empty stubs:** все `pass` в `src/xgw` — тела исключений/`except ...: pass`, а не незавершённые функции (полный перечень по группам — в таблице 2.1; примеры: `src/xgw/daemon.py:2617,6575`, `src/xgw/marknet.py:41-42`, `src/xgw/paths.py:258-263,327-335`, `src/xgw/store.py:93-97,749-754`, `src/xgw/config.py:750-754` недостижимая ветка `warnings=[error]`).
- **`zapret2_control.card`: `playback="not_tested"`, `probes=[]`; `netcheck.PanelNetcheck._run` при исключении даёт WARN; `standalone._publish` ставит `HEALTHY/DEGRADED` только по `view.state=="active"` — намеренные упрощения/диагностические заглушки**, не обещания полной проверки (`watch/zapret2_control.py`, `panel_netcheck.py`, `watch/standalone.py`).
- **Мёртвый/неиспользуемый код и API только для тестов:**
  - `src/xgw/paths.py:384-412` — `InstanceLock` не вызывается ни в `src`, ни в тестах (используется `file_lock`, другой API);
  - `src/xgw/logs.py:35` — `TAIL_BYTES` нигде не используется; `src/xgw/cost.py:32` — `MANUAL` не используется; `src/xgw/masking.py:54-55` — `mask_secret` не вызывается в `src` (только определение);
  - `src/xgw/managed.py:208-226` `set_desync` и `src/xgw/managed.py:1088-1099` `update_subscription` — вызовы только в тестах (панель использует `edit_subscription`); `src/xgw/parsers/convert.py:452-455` `copy_spec` — не вызывается;
  - `src/xgw/desync/worker.py:390-391` `verify_owner` и `src/xgw/net/conncheck.py:103-106` `refresh` — вне файла вызовов нет; `src/xgw/daemon.py:6930` устаревший комментарий `unchanged, deferred` при уже обработанном `deferred`;
  - только тестами вызываются: `store.upsert_nodes` (`src/xgw/store.py:222-232`), `store.last_event_time` (`267-271`), `store.add_usage` (`419-421`), `geodat.country` (`src/xgw/geodat.py:151-152`), `cost.cost_of/klass/best` (`src/xgw/cost.py:73-78,95-105`); `actions.policy is not None` assert (`src/xgw/actions.py:437`) избыточен, т.к. `managed.set_free_pool_selection` валидирует раньше;
  - в UI: `gui/zapret2.py` не подключён в builtin; `QSettings("XGW","gui")` мёртв (`src/xgw/gui/window.py:469`); демо-модули `vpn_ui` (`views/sidebar_view.py`, `views/settings_drawer_view.py`, `components/feature_tile.py`, `components/toggle_switch.py`, `components/status_badge.py`, `core/state.py`) не подключены в рабочем `XgwWindow`; `Gateway.hello()` Android не вызывается;
  - `src/xgw/watch/panel.py:148` `_LINK_SCHEMES` не принимает `tuic://`, `anytls://`, `socks://`, хотя парсеры/провайдеры их знают — функциональный пробел, не TODO.
- **Расхождения комментариев с кодом:** `src/xgw/logs.py:3-5` обещает маскирование всего архива, но три ветки исключений пишут raw `exc` (`src/xgw/logs.py:247,274,289`); `src/xgw/log.py:87-89` говорит «набор заменяется», фактически union (`91-93`); `src/xgw/phones.py:219-222` умалчивает гашение кода при лимите/ошибке (`232-242`); `src/xgw/config.py:1154` «опасные значения исправляет» — часть веток только WARN (`1197-1211,1219-1222,1269-1272,1292-1294`); `src/xgw/uninstall.py:122-123` «демон первым», а `reversed(UNIT_FILES)` останавливает не его первым (`src/xgw/uninstall.py:118-139`, `src/xgw/install.py:55-58`); `src/xgw/model.py:89-94` свойство `core` возвращает `"singbox"` и при пустом outbound, и при `singbox=None`.

## 5. Тесты, проверка качества и инфраструктура

### 5.1. Состав тестового контура

- **`tests/`:** 259 файлов, 100 692 строки. `236 .py` (200 модулей `test_*.py` верхнего уровня, 11 helper/Harness-модулей верхнего уровня, 25 `.py` в `tests/stand`), 2 `.cjs`, 3 `.sh`, 17 фикстур (`tests/fixtures/`, 12 JSON, 3 TXT, 2 HTML), `tests/requirements-ci.txt` (pytest 8.4.2, coverage 7.10.7). Полный реестр каждого файла — таблица 2.2. По AST: **3 519 тест-функций в 211 модулях** (например, `tests/test_daemon.py` — 5 251 строка, 194 теста; `tests/test_panel.py` — 3 847 строк, 155 тестов; `tests/test_cores.py` — 2 327 строк; `tests/test_install.py` — 2 267; `tests/test_freepool_traffic.py` — 2 228; `tests/test_net.py` — 1 900; `tests/test_ops.py` — 1 341; `tests/test_singbox_generations.py` — 1 310; `tests/test_runtime.py` — 1 295; `tests/test_gui_qt.py` — 1 698). 
- **Фейки/стенд:** `tests/conftest.py` (32 Windows-portable теста, Linux-only skip, маркеры/фикстуры), `fakenet.py` (`FakeKernel`: nft/ip), `fakesys.py` (`FakeSystem`: systemd/nmcli/ufw/apt/loginctl), `fakexray.py`, `fakenet.py`, `fake_tailscale.py`, `phone_client.py`, `links.py`/`ports.py`/`pins.py`; `tests/stand/` — реальные netns/маршруты/nft/dnsmasq/systemd-nspawn/Docker/TUN/IPv6/Tailscale/Xray/sing-box/FreePool SSTP стенды и VM (`tests/stand/stand.py`, `netns.py`, `machine.py`, `origin.py`, `freeze_relay.py`, `download.py`, `lan_client.py`, `panel_client.py`, `test_stand*.py`, `test_machine.py`, `fake_tailscale_cli.py`, `wave3_*.py`).
- **JS-тесты панели:** `tests/test_panel_reads_web.cjs` (1 033 строки, фейковый DOM → `src/xgw/ui/app.js`), `tests/test_zapret2_web_refresh.cjs` (340 строк); они **не запускаются ни одним workflow**.
- **Покрытие по темам (выборочно; полный список — 2.2):** CLI/конфиг/модель/парсеры/генератор/validate/diff (`test_cli*`, `test_config`, `test_parsers`, `test_convert`, `test_generator`, `test_validate`, `test_fragment`, `test_diff`, `test_model`); применение/ротация/ядра (`test_apply_live`, `test_applier`, `test_rotation`, `test_cores`, `test_xray_transition`, `test_fragment`, `test_singbox*`); сеть/nft/iprule/ufw/nm/dnsmasq/tun/tailscale (`test_net`, `test_nft`, `test_nm`, `test_tun`, `test_tailscale*`, `test_conncheck`); демон/статус/безопасность (`test_daemon`, `test_panel`, `test_appapi`, `test_events`, `test_guard`, `test_ops`, `test_runtime`, `test_store`, `test_log`, `test_masking`; телефоны проверяются через `test_appapi` и серверные модули `phones` в `test_panel`); FreePool (`test_freepool*.py`, 15+ файлов); desync/zapret2 (`test_desync_*`, `test_zapret2*`, `test_nfq*`, `test_youtube*`, `test_tspu*`); GUI/UI (`test_gui_*`, `test_vpn_ui_*`, `test_panel_demo`, `test_panel_reads_web.cjs`); release/provenance (`test_build_release`, `test_release_*`, `test_acceptance_gate`, `test_wave3*`, `test_noble_*`, `test_verify_apk_update`). 
- **Проверки качества:** `pyproject.toml:34-46` Ruff (E,F,W,I,UP,B,SIM,RUF; line-length 100; Python 3.11; игнорируются RUF001–003, SIM905); pytest config `testpaths=["tests"]`, `addopts="-q"`. **Ruff в CI не запускается** (workflow только устанавливает pytest/coverage). Нет mypy/pyright/bandit/semgrep/fuzzers/ASan/UBSan/TSan; C-часть Android/NFQ собирается без sanitizers в CI; `pytest-cov` используется только для отчёта, **порога покрытия нет** (`tests/run_unit_ci.sh` печатает `LINE_COVERAGE`/`BRANCH_COVERAGE`, но не проверяет минимум; `pyproject` без `--cov-fail-under`).

### 5.2. CI и что реально проверяется

- **`.github/workflows/unit.yml` (41 строка):** триггеры `push` с исключением `docs/handoff/**`, `docs/reports/**`, `docs/plans/**`; `pull_request`; `workflow_dispatch`; `permissions: contents: read`; job Ubuntu 24.04, timeout 55 мин. Ставит `python3-venv`, `python3-pyqt6`, `python3-pyqt6.qtsvg`, `openssl`, `iproute2`, ставит pinned `tests/requirements-ci.txt`; запускает `bash tests/run_unit_ci.sh <python> <results-dir>`; выкладывает `junit*.xml`, `coverage.xml` на 14 дней (`.github/workflows/unit.yml:3-41`). Actions закреплены по SHA (`checkout`, `upload-artifact`).
- **`tests/run_unit_ci.sh`:** требует non-root, ровно 2 аргумента, `umask 077`, проверяет Python 3.12/SQLite/pytest/coverage/PyQt6; запускает `env -i` с `PYTHONPATH=.:src:tests`, `QT_QPA_PLATFORM=offscreen`; **6 Qt-групп** (`test_gui_poll`, `test_gui_qt`, `test_vpn_ui_map_visibility`, `test_vpn_ui_sidebar`, `test_vpn_ui_window`, `test_vpn_ui_dashboard`) отдельными интерпретаторами с timeout 8 мин; затем основной `pytest --ignore=tests/stand --ignore` этих шести; coverage `--branch --source=src/xgw,vpn_ui`; сохраняет отдельные JUnit, проверяет, что у каждой Qt-группы есть passed-тесты; артефакты: `junit.xml`, `coverage.xml`, печать `GUI_PASS`, `LINE_COVERAGE`, `BRANCH_COVERAGE` (`tests/run_unit_ci.sh:6-143`). **CI не устанавливает Xray/sing-box/nft/dnsmasq/qemu, не задаёт `XGW_XRAY_BIN`, не запускает `tests/stand`, Ruff и `.cjs`-тесты** — соответственно live-тесты ядер/API, root/nft/транспорт, VM и Android вне CI. В unit-окружении 87 `skip/skipif/importorskip` конструкций в 47 файлах (`xfail` нет) — это основные пропуски (по документации полный прогон Unit+Qt на ThinkCentre: 5 504 успешных, 96 штатных skip, покрытие строк 88,73 %, ветвей 83,10 % на `2ecf02f5` — `docs/plans/STATUS-INDEX.md:17`; в CI порог отсутствует).
- **Другие workflow:** `linux-release-provenance.yml` (153 строки) — на push тегов `v*`/веток `test/xgw-release-provenance-*`, только repo `1521572-lang/xgw`; закрепляет GCC 13.3.0-6ubuntu2~24.04.2 и glibc 2.39-0ubuntu8.13, но остальные apt-пакеты/раннер/pip без версий/хешей; дважды собирает `packaging/build_release.py`, сравнивает архивы побайтно, загружает unsigned артефакт, затем job `attest` с `id-token: write`/`attestations: write` подписывает `actions/attest` (SLSA provenance) и выкладывает архив+sha256+provenance; GitHub Release не публикуется. `packaging/verify_release.py:1-73` проверяет аттестацию через `gh attestation verify`, source repo id, commit/ref, но `.sha256` сам не проверяет. `singbox-provenance.yml` (39 строк) — matrix amd64/arm64, вызывает `docs/helpers/verify_singbox_attestation.py --reviewed`; `zapret2-source.yml` (37 строк) — `git fetch` тега v1.0.9 из `bol-van/zapret2` в bare-репо и `build_release.py --check-upstream` (сверка commit/blob SHA-256). Все `uses:` закреплены SHA; `zapret2-source`/`singbox-provenance` имеют сеть, но не собирают артефакты.
- **Android:** Gradle wrapper 9.6.1, AGP 9.3.1, Kotlin 2.2.10; `distributionSha256Sum` у wrapper **отсутствует**; сборка/подпись APK — только вручную (`android/RELEASE-SIGNING.md`), в CI workflow для Android нет; `android/verify_apk_update.py` — офлайн-проверка `apksigner/apkanalyzer` (требует, чтобы оба инструмента были доверенными; сравнивает SHA-256 сертификата с прежним APK/`--expected-cert-sha256` и versionCode `(major<<32)|version`, отклоняет split APK); единственный тест — `tests/test_verify_apk_update.py` с подменёнными выводами SDK. Исторический APK в репо — `CN=Android Debug`, SHA-256 `85ad9431...fa75`, `versionCode=8`.
- **Сборка Linux-поставки:** `packaging/build_release.py` проверяет 70 SHA-256 `third_party/zapret2`, компилирует `nfqws2` 1.0.9 с `LUA_JIT=0 LUA_VER=5.4`, `CFLAGS=-ffile-prefix-map=...`, `SOURCE_DATE_EPOCH` из закреплённого коммита, нормализует tar/gzip/uid/gid/mtime, запускает `nfqws2 --version`/dry-run, пишет `bundle.json` и проверяет его `zapret2_bundle.validate`, затем публикует `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` + `.sha256` под flock. Воспроизводимость проверяется только двумя сборками в одном job; apt/launcher/pip-версии вне gcc/glibc не закреплены.
- **Живые/ручные стенды и приёмка:** `docs/helpers` — 192 helper-файла (166 `.py`, 17 `.sh`, и др.), из них 89 импортируются тестами; `tests/stand` — 25 файлов, запускаются вручную/на ThinkCentre, требуют root/netns/nft/systemd-nspawn/qemu; `tests/run_daemon_contracts.sh`, `tests/run_archive_gui.sh` — локальные контрактные прогоны. Они не входят в GitHub CI и зависят от реальной машины. `docs/reports/` 182 отчёта и `ROADMAP/STATUS-INDEX` фиксируют приёмочные прогоны на ThinkCentre (включая 5 504 unit+Qt, 710/710 входов поставки, реальные nft/Xray/sing-box/веб/GUI), но это внешние ручные доказательства, а не воспроизводимый CI.

### 5.3. Критичные подсистемы без автоматического покрытия (или только фейками)

- **nftables/ip rule/TProxy/TUN/Docker/dnsmasq в реальном ядре:** только `tests/stand` (вне CI); unit-тесты проверяют `FakeKernel` и рендер текста правил, а не фактическое поведение netfilter/маршрутизации; реальные nfqws2/ethtool/offload/YouTube/DPI — только ручные ThinkCentre-прогоны.
- **Живые Xray/sing-box/API/gRPC:** без `XGW_XRAY_BIN`/`XGW_SINGBOX_BIN` соответствующие тесты skip; приложение не проверяет реальное прохождение трафика в CI. `tests/stand` и `test_apply_live.py`, `test_singbox_live.py`, `test_shadow.py`, `test_fragment.py` (live), `test_xray_restart_sections.py`, `test_xray_transition.py`, `test_xray_traffic_rpc.py`, live-части `test_cores.py`/`test_appapi.py` — вне CI-покрытия.
- **Android:** Kotlin/Java/C-JNI, реальный VPNService/TUN/Keystore/WebView, Gradle сборка и подпись не тестируются; `test_appapi.py` проверяет только серверную сторону, `test_verify_apk_update.py` — логику проверки APK; `PhoneXray.test`/`XgwVpn`/`MainActivity` — 0 тестов.
- **FreePool:** реальный SSTP/pppd/sstpc не поднимается pytest; `test_freepool_backend.py` использует фейковый раннер; `tests/stand/freepool_sstp.py` — ручной helper; живые источники/лимиты/провайдеры не воспроизводятся.
- **UI:** PyQt6-группы идут offscreen в CI, но без X11/реального шлюза/реального API (mock/fake state); `.cjs` тесты веб-панели не запускаются workflow; реальный браузер/Firefox/CSP/CORS/CSRF-браузерные сценарии — только ручные.
- **Сеть/безопасность:** нет фаззинга парсеров (JSON/ссылки/base64), нет тестов на вредоносные сертификаты/SSRF/DoS, нет проверки воспроизводимости relay/TLS в CI; `tools/` (Xray, pyembed) не отслеживаются.
- **Документация:** не является тестируемым артефактом; README/ROADMAP/ASSUMPTIONS расходятся (см. §4.2), дублируют друг друга и требуют сверки с кодом/датой.

## 6. Динамика разработки (по Git)

- **Снимок:** `main` = `30bff0adb238e87b833bdc267fc7cb5741235d5e`, дата 2026-12-20, remote `origin https://github.com/1521572-lang/xgw.git`. Всего в истории 2 595 коммитов; авторы: `1521572-lang` — 1750, `Codex` — 919, `XGW 0.1.4 test run` — 3, `Claude` — 2, `XGW 0.1.5 test run` — 1, `XGW test agent` — 1. **Тегов — 0.** Локальных веток 35, remote-tracking 32; ветки: `android-a1,a2,a3, anti-tspu-ua, audit4, audit5, bot-stop, cores-update, direct-f6, f2-events, fix-0.1.10, fix-0.1.11, freepool, gui-light, install-d1d2, issue1-lan-speed, ladder-0.1.13, main, netcheck-f3, panel-cpu, release-0.2.0, reserve-0.1.8, select-robust, singbox-0.1.12, speed-rows, split-f4, sticky-0.1.9, t01-xhttp, tailscale-t0,t1,t2, trial-0.1.14, tspu-speed-tray, tspu2, xray-26.10.21`. Веток `integration/*` локально нет (документация ссылается на `integration/proton-ui-20261211`, `integration/zapret2-batch1` как на внешние).
- **Рабочее дерево до создания этого отчёта:** чистое, `git status --porcelain` пуст. После записи `REPO_DIGEST.md` единственное изменение — неотслеживаемый `?? REPO_DIGEST.md`; исходники/тесты не правились.
- **Последние 30 коммитов** (сводка по `git log -n 30 --stat`; полная таблица с путями — ниже). Преобладают docs-коммиты, обновляющие `docs/plans/ROADMAP.md`, `STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md` (обычно 3 файла, пометка `[skip ci]`) и релизно-диагностические изменения. **Продуктовый код за последние 30 коммитов** менялся только в `vpn_ui/xgw/sidebar.py` (коммит `2530402b`); также изменялись тесты (`tests/test_daemon.py`, `tests/test_vpn_ui_dashboard.py`, `tests/test_vpn_ui_sidebar.py`, `tests/test_release_integration_preflight.py`, `tests/test_install_code_runtime.py`, `tests/test_rotation_journal.py`, `tests/test_release_archive_gui.py`), release-workflow `.github/workflows/linux-release-provenance.yml` и helper-скрипты `docs/helpers/{release_integration_preflight.py,rotation_journal.py,install_code_runtime.py,noble_vm_baseline.sh,panel_sqlite_profile.py,noble_final_native_inventory.py,noble_xray_inventory.py,core_boot_native_vm.py,release_archive_gui.py}` (см. таблицу). Исходники `src/xgw/*` в этих 30 коммитах не менялись — последние изменения ядра были ранее и вошли в более широкий срез ниже.
- **Более широкий срез (последние ~90 коммитов):** наиболее часто менялись `src/xgw/watch/panel.py` (19), `vpn_ui/xgw/window.py` (13), `src/xgw/ui/app.js` (12), `vpn_ui/xgw/sidebar.py` (10), `src/xgw/engine.py` (6), `vpn_ui/xgw/panels.py` (6), `packaging/release-files.txt` (5), `src/xgw/ui/index.html` (5), `src/xgw/apply/singbox_generation.py`/`src/xgw/cli.py`/`src/xgw/daemon.py` (по 4), `src/xgw/generator/builder.py` (3) и др. В декабре 2026 активно переписывались/проверялись: доступность и фокус Qt/веб-панели (поиск, списки, диалоги, устройство/записи, FreePool), Xray flat-settings совместимость/переходы/транспортный RPC, кэши hot-path/SQLite, release provenance и воспроизводимость Linux-архива, ротационная диагностика/journal. Это указывает на **зрелую, но всё ещё активно полируемую** кодовую базу; крупные свежие изменения сосредоточены в GUI/панели и релизной инфраструктуре, а не в базовом сетевом ядре.
- **Незавершённость/рефакторинг:** недописанных веток-заглушек в `main` не видно; незакоммиченных правок пользователя нет. Документация фиксирует «интеграция завершена» на `2ecf02f5`, но HEAD уже на 5 коммитов впереди (docs + CI release workflow); релиз/тег не создавались. `AUDIT_INDEX.md` явно помечен историческим снимком 8 ноября; тематические хвосты — Android release-подпись/versionName, FreePool SSTP traffic, офлайн desync/YouTube-эксперименты — остаются частично реализованными (см. §4).

### 6.1. Последние 30 коммитов (SHA, дата, сообщение, объём)

| # | SHA | Дата | Строка | Файлов | +/− | Основные пути |
|---:|---|---|---|---:|---:|---|
| 1 | `30bff0ad` | 2026-12-20 | ci(release): build with the accepted GCC and glibc versions | 1 | +28/−3 | `.github/workflows/linux-release-provenance.yml` |
| 2 | `01eedbbf` | 2026-12-20 | ci(release): verify reproducibility before attesting the Linux archive | 1 | +34/−4 | `.github/workflows/linux-release-provenance.yml` |
| 3 | `82d9d88c` | 2026-12-20 | docs: record fast-forward of accepted integration candidate [skip ci] | 3 | +8/−8 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 4 | `0e31bb7e` | 2026-12-20 | docs: accept integration preflight and record owner decision point [skip ci] | 3 | +11/−5 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 5 | `8c002572` | 2026-12-20 | docs: record initial integration preflight and queue rerun [skip ci] | 3 | +10/−4 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 6 | `2ecf02f5` | 2026-12-20 | test(daemon): wait for home-exit rotation assembly [skip ci] | 1 | +4/−1 | `tests/test_daemon.py` |
| 7 | `89a11751` | 2026-12-20 | docs: accept rotation evidence and queue release integration preflight [skip ci] | 3 | +12/−5 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 8 | `7db4d121` | 2026-12-20 | feat(release): verify pinned integration history and delivery inputs [skip ci] | 2 | +210/−0 | `docs/helpers/release_integration_preflight.py`, `tests/test_release_integration_preflight.py` |
| 9 | `1a2f0b75` | 2026-12-20 | docs: accept offline guest preparation and queue rotation journal checks [skip ci] | 3 | +12/−5 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 10 | `5613e603` | 2026-12-20 | feat(diagnostics): distinguish rated rotations and profile applies in journal evidence [skip ci] | 4 | +125/−6 | `docs/helpers/install_code_runtime.py`, `tests/test_install_code_runtime.py`, `docs/helpers/rotation_journal.py` … |
| 11 | `eb76195b` | 2026-12-20 | docs: accept SQLite profiling and queue offline guest readiness [skip ci] | 3 | +12/−5 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 12 | `326fd90f` | 2026-12-20 | test(vm): quiesce apt before offline Noble acceptance runs [skip ci] | 1 | +100/−1 | `docs/helpers/noble_vm_baseline.sh` |
| 13 | `2066275c` | 2026-12-20 | docs: queue isolated SQLite reader reuse profile [skip ci] | 3 | +11/−4 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 14 | `79329166` | 2026-12-20 | test(panel): compare bounded SQLite reader reuse on private fixtures [skip ci] | 1 | +171/−24 | `docs/helpers/panel_sqlite_profile.py` |
| 15 | `9b33ebeb` | 2026-12-20 | docs: record owner acceptance of the ThinkCentre installation [skip ci] | 3 | +8/−8 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 16 | `16bd282f` | 2026-12-20 | docs: record working gateway installation and verified rollback copy [skip ci] | 3 | +17/−5 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 17 | `d49478c4` | 2026-12-20 | docs: accept stable gateway health and resume working update [skip ci] | 3 | +13/−7 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 18 | `1a7bd3d5` | 2026-12-20 | docs: accept Xray reconciliation and record remaining unstable health [skip ci] | 3 | +13/−6 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 19 | `2a13e5cd` | 2026-12-20 | docs: queue approved Xray recovery and watchdog observation [skip ci] | 3 | +4/−4 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 20 | `df7583ef` | 2026-12-20 | docs: accept Xray recovery rehearsal and await approved window [skip ci] | 3 | +10/−4 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 21 | `fc7da72d` | 2026-12-20 | docs: record working gateway health blocker and recovery handoff [skip ci] | 3 | +12/−5 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 22 | `7c278ee2` | 2026-12-20 | docs: accept system rollback rehearsal and queue working gateway update [skip ci] | 3 | +12/−5 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 23 | `31036c7b` | 2026-12-19 | docs: accept final Qt archive and queue install rollback rehearsal [skip ci] | 3 | +12/−5 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 24 | `85d5f72c` | 2026-12-19 | docs: accept Qt search return focus and prioritize rollout archive [skip ci] | 3 | +12/−5 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 25 | `b5cbbdeb` | 2026-12-19 | test(release): cover search return focus in installed Qt archive [skip ci] | 2 | +63/−33 | `docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py` |
| 26 | `a8707111` | 2026-12-19 | docs: accept complete original skip inventory and queue Qt search focus return [skip ci] | 3 | +12/−5 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 27 | `2530402b` | 2026-12-19 | fix(ui): return from search results to query at the top or after an empty refresh [skip ci] | 3 | +147/−11 | `tests/test_vpn_ui_dashboard.py`, `tests/test_vpn_ui_sidebar.py`, `vpn_ui/xgw/sidebar.py` |
| 28 | `1b8e40cf` | 2026-12-19 | docs: accept native platform coverage and queue final skip inventory [skip ci] | 3 | +12/−5 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |
| 29 | `162c42d3` | 2026-12-19 | test(release): verify final native cases and complete original skip partition [skip ci] | 4 | +119/−15 | `docs/helpers/noble_final_native_inventory.py`, `docs/helpers/noble_xray_inventory.py`, `docs/helpers/core_boot_native_vm.py` … |
| 30 | `9cc61a2c` | 2026-12-19 | docs: accept native Xray coverage and queue native platform acceptance [skip ci] | 3 | +12/−5 | `docs/plans/STATUS-INDEX.md`, `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md` |

## 7. Факты риска и подозрительные места («красные флаги»)

Ниже — только конкретные факты из кода (не доказанные эксплуатацией дефекты, если не указано иное). Ссылки — на текущий HEAD `30bff0ad`.

### 7.1. Логика/данные: подтверждённые или очень вероятные дефекты

1. **Один узел JSON может уронить разбор всей подписки.** `src/xgw/parsers/common.py:411-415` ловит только `json.JSONDecodeError`; `src/xgw/parsers/sbjson.py:81-84,150`, `src/xgw/parsers/xray_json.py:124`, `src/xgw/parsers/convert.py:150-154,326-334,383-388` бросают `ValueError` на `alter_id:"abc"`/`early`, а глубокий JSON — `RecursionError`; `engine._load_subscription` (`src/xgw/engine.py:618`) ловит только `FetchError/ParseError`. В результате неверный тип/вложенность в одном ответе подписки выходит из штатной обработки источника (подтверждено локальными read-only-пробами разбора).
2. **Недоверенный outbound попадает в конфиг ядра без фильтра внутренних адресов.** `src/xgw/generator/builder.py:101-108` `is_junk` отклоняет только unspecified/loopback; `10.0.0.1` и `169.254.169.254` проходят; `src/xgw/engine.py:1231-1233` не резолвит литеральные IP. `src/xgw/parsers/xray_json.py:81-127` копирует произвольный outbound (кроме 4 протоколов), `src/xgw/parsers/common.py:184-198,273-281` переносит произвольные XHTTP `extra`/`fm`; `src/xgw/parsers/sbjson.py:29-34,111-127` сохраняет остальные поля sing-box. JSON-экранирование есть, семантической политики нет — только `xray run -test`/`sing-box check`, которые не являются sandbox-границей (SSRF-подобная поверхность для сторонних подписок).
3. **Телефонный конфиг оставляет висячие `balancerTag`.** `src/xgw/generator/phone.py:96-98,116-137` экспортирует только `auto`, но копирует правила с `outboundTag`-фильтром, не проверяя `balancerTag`; в применённом конфиге есть `youtube`/`pool` (`src/xgw/generator/builder.py:1249-1262,1273-1279,1346-1363`). Синтетическая проверка дала балансировщики `['auto']` при правилах `['auto','youtube','pool','auto']`: Android отвергнет такой конфиг при включённых media/pool-правилах.
4. **`diff.API_OUTBOUND_PREFIXES` не содержит `nfqws2-`** (`src/xgw/generator/diff.py:27,99-102`; тег формируется в `src/xgw/generator/profiles.py:72-73`, outbound — `src/xgw/generator/builder.py:1097-1099`). Любое добавление/удаление NFQ-профиля вызывает перезапуск Xray (разрыв соединений/ожидание окна) вместо API-плана.
5. **Изменение `dns.hosts` не имеет автоматического плана перезапуска.** `src/xgw/generator/diff.py:8-11,86-87,131-137` помечает hosts как deferred, но не как restart-причину; `Applier._apply_locked` может применить API-план, promote конфиг и вернуть deferred (`src/xgw/apply/applier.py:229-240`). Новый доменный сервер с привязкой только в hosts будет использовать старые DNS до случайного рестарта.
6. **Ошибка API в обычном `apply` оставляет Xray «грязным» до окна/следующего события.** `src/xgw/apply/applier.py:230-254`: после `_mark_dirty` неудачный `apply_plan` только добавляет причину, затем пишет pending/возвращает `restart_deferred`; восстановление `_restore_api` есть только в `api_only` (`:196-205`), в обычном apply частичный API-план не откатывается. Это осознанная стратегия, но состояние может долго ждать `restart_window`/ручного `apply --now`.
7. **`SingboxCore` игнорирует ошибку остановки и допускает `None`-вердикт валидатора.** `src/xgw/apply/singbox.py:140-149`: `validator is False` — только явный False; `None` (нет sing-box/таймаут) допускает установку, в отличие от Xray `Applier` (`not ok` — отказ). `:240-245`: `with suppress(XrayServiceError): self.service.stop()` без проверки результата, затем конфиг удаляется; процесс может остаться с удалённым/новым конфигом. `_wait_ready` (`:221-238`) проверяет лишь TCP-подключение к порту (возможен процесс-чужак), аутентификация/трафик не проверяются.
8. **Поколения sing-box: небезопасное восстановление и залипания.** `src/xgw/apply/singbox_generation.py:537-547` при `phase=="uncertain"` может promote конфиг слота по sha256 Xray и отсутствию dirty, не проверяя `generation_run`, identity и готовность кандидата; `:358-360` считает достаточным успех хотя бы одного моста; `:387-391` запрещает любые управляемые поколения при WireGuard в old/new; `src/xgw/apply/singbox_process.py:190-191` `systemctl stop --no-block` без проверки кода → `stopped` может остаться false, `draining` не очищается, новые поколения блокируются; `identity` (`:142-183`) не проверяет хэш бинарника/аргументы конфигурации.
9. **Обновление sing-box: rollback без защиты и доверие digest для непроверенных версий.** `src/xgw/sbcore/update.py:101-141`, `:128-133` — `os.replace` в rollback не обёрнуты в try; `:92-99` при отсутствии/нечитаемом applied-конфиге проверка пропускается, при `ok is None` обновление продолжается; `src/xgw/sbcore/binary.py:106-118` для версий вне `REVIEWED_SHA256` берёт digest из GitHub API без локального pin; `rmtree(..., ignore_errors=True)` скрывает очистку. У `xraycore.binary.expected_sha256` (`src/xgw/xraycore/binary.py:247-260`) возможен пустой pin для нового выпуска — тогда якорь только `.dgst` из того же релиза (`:302-318`), а `cores._downloadable` такой релиз считает пригодным (`src/xgw/cores.py:405-423`).
10. **Конфиг: неограниченный `max_members` и необработанные `urlsplit`.** `src/xgw/config.py:1163-1165,1307-1310` строит `range(max_members+8)` при проверке портов; значение из TOML без верхней границы → большая работа/память на каждом `load`; `_validate_speed`/`_validate_hosts` (`:1423-1436,1554-1560`) вызывают `urlsplit` без try → `ValueError` мимо `ConfigError`; ряд невалидных enum/полей только WARN и не нормализуется (`:1197-1211,1219-1222,1269-1272,1292-1294`). `src/xgw/config.py:750-754` — недостижимая ветка `warnings=[error]` после `raise`.
11. **`logs.export` может утечь секреты в исключениях.** Три ветки формируют tar с `{exc}` без `masking` (`src/xgw/logs.py:246-247,273-274,288-289`), вопреки инварианту `src/xgw/logs.py:3-5`; `export` открывает Store read-write (`:268`), мигрируя БД ради дампа. `src/xgw/log.py:74-76` не ставит форматер при уже готовых handlers; `known_secrets`/`mask_text` отбрасывают секреты короче 4 символов (`src/xgw/logs.py:188`, `src/xgw/masking.py:69-71`, `src/xgw/log.py:91`); `mask_obj` не маскирует ключи (`src/xgw/masking.py:84-92`) и знает только `_SECRET_KEYS` (`:34-47`).
12. **`pin`/`unpin` неатомарны относительно Xray API и SQLite.** `src/xgw/actions.py:225-238,264-269`: несколько отдельных `set_meta`/`add_event` с Xray `pin/unpin` между ними; сбой посередине оставляет ядро и metadata рассинхронизированными (хотя `store.set_meta_with_event` уже есть — `src/xgw/store.py:204-209`).
13. **Файловые кэши/состояние без межпроцессной блокировки.** `src/xgw/store.py:604-630,684-698,712-723` — `HostCache`/`ServerHostCache`/`SubscriptionCache` пишут JSON без lock; `SubscriptionCache` пишет `.body` и `.json` раздельно (`:718-723`) → lost update/неатомарная пара; при BUSY квота читается из второго соединения, при неудаче сохраняется NULL (`src/xgw/store.py:289-309,387-391,85-98`) — байты учтены, лимит/множитель потерян навсегда. `HostCache._fresh_ips` принимает будущие `seen` (`:570-585`), `ServerHostAnswer.fresh` — нет (`633-641`).
14. **Повреждённый/невалидный `phones.json` и гонки привязки.** `src/xgw/phones.py:137-141` `_load` не ловит `ValueError` от `float()`; pairing-код гасится до проверки `MAX_PHONES` и при ошибке `_save` (`:232-235,232-242`), вопреки docstring `:219-222`; защита только `threading.Lock` (`:111`), нет межпроцессного lock при записи two-file состояния; `commit()` в Android Keystore не проверяется (`android/app/src/main/java/net/xgw/android/Keys.kt:36-45,57-60`). В `src/xgw/actions.py:400-403` `request_pool_test` создаёт `PoolStore`/читает paused вне try; `apply_network` не ловит ошибки `write_conf` (`src/xgw/actions.py:171-179`).
15. **Учёт трафика привязан к IP, а владелец — к текущей DHCP-аренде.** `src/xgw/usage.py:264-282,219-234`: смена аренды переносит дельту на новый MAC, исчезнувшие счётчики теряют последний интервал; таблица/набор счётчиков ограничены (`src/xgw/usage.py:50-51,69-74`); `SET_SIZE=4096`. Нет транзакции между снятием счётчика Xray/nft и записью usage.
16. **32-битные fingerprint и неограниченная история вариантов.** `src/xgw/model.py:50-54,187-188` (8 hex), соль только в истории (`:287-298`), `split_variants` не чистит историю (`:262-301`) → коллизии/рост; `src/xgw/reality.py:331,376-377,381-386` persisted JSON валидируется поверхностно; `src/xgw/geodat.py:115-128,161-192` синхронная сборка индекса под lock читает файл целиком, битый файл даёт пустой индекс, а `cidrs` — `GeoError` (`:25-51`). `src/xgw/cost.py:56-60` пропускает `inf` в множителе; `src/xgw/rating.py:78-79,101-108,117-125` не проверяет конечность/домен `fail_rate/tspu` и не ограничивает `health_factor` сверху.
17. **Пути/блокировки:** `paths.atomic_write_bytes` без strict_sync подавляет ошибки fsync каталога (`src/xgw/paths.py:299-303`); `InstanceLock.acquire` любую OSError считает занятостью (`:398-402`); lock-файл открывается без `O_NOFOLLOW` (`:426`); `InstanceLock` сам не используется (`:384-412`). `marknet.marked_udp` ставит SO_MARK даже на loopback, тогда как `connect_marked` loopback пропускает (`src/xgw/marknet.py:56-62,77-84`) — возможное расхождение контракта.

### 7.2. Демон, конкурентность, производительность

18. **Поток без try/except может навсегда оставить `_fetch`/`_build` занятыми.** `src/xgw/daemon.py:3260` (`_start_fetch`), `:3471` (`_start_build`): при `RuntimeError` от `Thread.start` (нет ресурсов) `self._fetch`/`self._build` уже установлены и `done` никогда не будет выставлен → `_refresh`/`_finish_build` вечно видят занятость, подписки/сборка конфига перестают работать до перезапуска; аналогично `:1492,6569,6728` для пула/ядер/netmon (там хотя бы не залипают поля, но исключение может оборвать tick). `_start_build`/`_start_fetch` не используют общий try/finally.
19. **Главный watchdog-поток блокируется на десятки секунд.** Синхронные вызовы в `tick()`: `xray api` subprocess’ы до 10–15 с каждый (`src/xgw/daemon.py:2634-2649,7173-7193,8201-8230` → `src/xgw/xraycore/api.py:198-232`); `_check_e2e` без `cancel` до 30 с×2 (`src/xgw/daemon.py:2457-2511`); `_check_provider` DNS без cancel до 15 с/резолвер + TCP 5 с (`2521-2564`); `_shadow_verdict` запускает отдельный Xray и скан без лимита числа за шаг (`6190-6215`, `_member_profiles` `6150-6189`); `_scan_step` бюджет только на старт проб (`SCAN_BUDGET=8 с`), отдельная проба до 60 с (`src/xgw/watch/scan.py:210-224`); `_measure_speed` до `max_seconds+20`×2 URL (`src/xgw/watch/speed.py:100-117`); `systemctl` до 30 с (`src/xgw/daemon.py:2887-2903`), `notify-send` до 10 с (`src/xgw/watch/notify.py:56-113`). SIGTERM ждёт окончания текущего шага; при `TICK_SLOW=60` лишь warning (`src/xgw/daemon.py:1166-1170`, `TimeoutStopSec=90`).
20. **Гонки при перечитывании конфигурации (`adopt`) и фоновых задачах.** `src/xgw/daemon.py:1500-1584` переносит ~130 полей и живой поток `xgw-freepool`, `:1706-1711` вызывает `freepool.reconfigure`; `FreePool.refresh_due/check_some` читают `cfg/members` без общей блокировки (`src/xgw/freepool/pool.py:300-346,512-592,711-722`) — старый опрос может доработать с новым конфигом; `_netmon` старый поток продолжает работать со старым замыканием/конфигом (`src/xgw/daemon.py:6653-6668`). При перечитывании `run` не джойнит перенесённые/старые потоки (`:1219` vs только stop); `_conncheck`/`xgw-wan-dns` отменяются, но не джойнятся. При остановке ждём фоновые job’ы всего 3 с (`BACKGROUND_STOP_GRACE=3`, `:1241-1272`), build-поток не отменяется.
21. **Сборка/применение могут терять запросы и рассогласовывать ядра.** При ошибке `generations.finish` (`src/xgw/daemon.py:3578-3602`) `_build` уже очищен (`:3486`), запрос не повторяется до нового повода; при исключении `engine.collect` (`:3273-3274`) не выставляются `SUBSCRIPTION_RETRY`/`sub_errors`; `_apply` сначала применяет sing-box, затем Xray (`:3704-3722`), при отказе Xray откат sing-box не предусмотрен; `_apply_pending` при битом pending молча удаляет файл (`:3190-3193`); `_check_provider` при пустом списке целей возвращает True (`:2525-2526`) — маскирует опечатку конфигурации. `_signals` считает `xray_ok` по метрикам, API проверяется только при отказе метрик (`:2214-2228`) → ядро может быть «живо» в статусе, но неуправляемо (pin/API падают).
22. **Подозрение на ложный `ALL_DEAD` при рабочем альтернативном хосте.** `src/xgw/daemon.py:2701-2715` в ветке «альтернативный хост открывается» возвращает `alive=0, unknown=total`, но не сбрасывает `e2e_ok/e2e_fail_streak`; `src/xgw/watch/states.py:103-106` при накопленном streak даёт ALL_DEAD, несмотря на комментарий `src/xgw/daemon.py:2709-2711` (логический дефект по коду, тестом не подтверждён). `_selected()` делает новый API-вызов при каждом использовании (`src/xgw/daemon.py:2634-2649`) — TOCTOU между сигналами/решениями одного шага.
23. **Производительность горячего шага.** `daemon._speeds()` каждый раз читает/парсит meta `speed` (`src/xgw/daemon.py:8165-8170`), `_mbps` вызывается из `_score` массово (`3836-3848`); `_fresh_scans()` каждый раз полный `SELECT * FROM scans` (`5570-5580`, `src/xgw/store.py:415-417`); `_node()` — линейный поиск (`7328-7333`), `_write_status` дважды за шаг + `_guard_now`, внутри — `_selection_status`/`_routes`/`_singbox_status`/`_pool_summary` (`8313-8402`, вызовы `2003,2204,1403`); `_routes` читает файл конфига 2 раза/шаг (`3745-3763`); `_check_status` читает файлы подписок (`3668-3675`); `runtime_generation()` делает `systemctl show` каждый шаг при пуле (`4491`, `src/xgw/xraycore/service.py:190-219`). На политном парке серверов это N×SQLite/JSON на тик (60 с) и заметный CPU.
24. **Долгие файловые/блокирующие ожидания вне tick:** `Applier.apply` ждёт `paths.lock_file` без ограничения (`src/xgw/apply/applier.py:122-138`); `xraycore.update` держит lock во время restart/wait до 15 с (`src/xgw/xraycore/update.py:107-143`); `daemon._drain...`/CLI cleanup — общие ожидания; `http_get_via_proxy`/scan/speed не имеют общего с tick дедлайна для ручных/срочных проб. `FreshTraffic` закрывается только в `run`/`--once` (`src/xgw/daemon.py:1214-1216`, `src/xgw/cli.py:1060-1061`) — вызов `tick()` напрямую без close оставит дескриптор.
25. **`_write_status` и `_lifecycle_changed` имеют побочные эффекты** (`src/xgw/daemon.py:8313-8402`, `8282-8296`) — запись статуса меняет `self.action`/`self.lifecycle`, эмитит события; статус вызывается из `_guard_now` (`1403`) и дважды в шаге, что затрудняет инварианты и может повторять уведомления/события.

### 7.3. Сеть/nftables/сервисные риски

26. **Nft-DSL-инъекция через значения, не прошедшие валидаторы, при прямом вызове API.** `src/xgw/net/nft.py:686,707,720,881,1045-1058,1194,1236-1237` собирают правила f-строками без локального экранирования; штатные значения валидируются в `config.py`/`src/xgw/net/lan.py:20-34,50-53`, `src/xgw/net/nft.py:353-379`, `fp_peers` (`src/xgw/freepool/backend.py:95-97`), но публичные `nft.Rules`/`build_rules`/`render` не перепроверяют `tun_name`, `managed.tailscale_direct`, `mark_*`, `tproxy_port`, `time_uids`, `ts_exit_direct`. `dnsmasq.render` вставляет `leasefile` без экранирования (`src/xgw/net/dnsmasq.py:62,71,184,214`). Shell-инъекций нет: `src/xgw/net/cmd.py:19-41` — argv-список, `nft.apply` передаёт текст через stdin (`src/xgw/net/nft.py:1290-1291`).
27. **TOCTOU при проверке внешнего nfqws2/Lua.** `src/xgw/desync/preflight.py:36-48,86-130` проверяет владельца/режимы/хэши до `systemd-run` (`src/xgw/zapret2.py:513-528`, `src/xgw/nfqws2.py:451-470`), но не закрепляет inode/fd; `nfqws2.find_binary` (`src/xgw/nfqws2.py:97-111`) принимает root-owned бинарник из PATH/`/usr/sbin` без сверки версии/managed-манифеста, только после preflight. `flowseal._verified_asset` (`src/xgw/desync/flowseal.py:20-25,53-69,90-118`) полагается на hash каталога, не проверяет `..`/абсолютные имена.
28. **Гонка nft-транзакций zapret2 и capture.** `zapret2.Runtime.gate` меняет `zapret2_live` под process-local `Capture.rules_update`, но без файлового `net.lock` (`src/xgw/zapret2.py:484-492` против `src/xgw/net/capture.py:267-268`); между `flush set` и `add element` временно закрыто разрешение (fail-closed по замыслу), но межпроцессные (CLI+демон) транзакции могут перемежаться; baseline/generation ловят расхождение и перегружают.
29. **Часть ошибок межсетевой настройки подавляется и может дать ложное «всё хорошо».** `ufw.active()` при любой ошибке считает ufw выключенным (`src/xgw/net/ufw.py:42-48`), `add_tproxy_rule` подавляет ошибку backup (`:156-161`); `dnsmasq.restore_system` игнорирует коды systemctl (`src/xgw/net/dnsmasq.py:119-133`); `tun.ensure` подавляет ошибку rp_filter (`src/xgw/net/tun.py:109-110`); `sysctl.install`/`put_back` подавляют OSError (`src/xgw/net/sysctl.py:203-206,213-215`); `Capture.tun_problem` глотает CommandError и возвращает `""`, `lan_path` при JSONDecodeError — `""` (`src/xgw/net/capture.py:471-477,1181-1182`) — пустая строка означает «всё хорошо», а не «не удалось проверить»; `Capture.rules` предупреждения только логируются (`src/xgw/net/capture.py:259-262`).
30. **Атомарность сетевых изменений отсутствует между подсистемами.** `Capture._load` сначала routes, затем nft, затем лишние routes (`src/xgw/net/capture.py:503-524`); при сбое на середине `cleanup_pending` не выставляется, повторный watchdog должен заметить `loaded()==False`; baseline переприменяет nft до 3 раз (`:528-537`), при постоянных чужих изменениях mismatch сохраняется; `down` сначала удаляет таблицы/guard, затем routes/TUN/sysctl (`:882-898`); `iprule.ensure*` не транзакционны (`src/xgw/net/iprule.py:300-309,356-360,403-408`); `Capture.open()` ставит маркер до `_load` (`src/xgw/net/capture.py:845-850`); `tailscale_direct/fallback` меняют маркер/набор частично вне lock (`src/xgw/net/capture.py:757-764,790-792`). `iprule`/`nft.listing` зависит от английских строк ошибок (`NO_TABLE`, `table_missing` — `src/xgw/net/iprule.py:66,114-119`, `src/xgw/net/nft.py:1328-1330,1350-1351`).
31. **NFQUEUE engine допускает fail-open.** Универсальный движок использует `queue num ... bypass` (`src/xgw/net/nft.py:1148`), значит при недоступном слушателе пакеты очереди могут пройти; у выбранного (selected) очереди `bypass` нет (`src/xgw/zapret2.py:402`) — он fail-closed. Общий `xgw_guard` не держит verdict очереди. Между смертью воркера и следующим шагом/снятием nft пакеты engine-очереди могут пройти с bypass. `worker.read_fault` возвращает None при любой ошибке/читает последние 8 строк (`src/xgw/desync/worker.py:226-247`), `occupied()` при отсутствии `/proc/net/netfilter/nfnetlink_queue` возвращает False (`:322-328`); `nfqws2.Controller._stop`/`Runtime.stop` при OffloadError могут оставить lease/unit занятым (`src/xgw/nfqws2.py:482-496`).
32. **PidfileXrayService: гонка старта и права по umask.** `src/xgw/xraycore/service.py:508-545` — нет file lock вокруг проверки `_running`→spawn, два одновременных `start` могут запустить два процесса/перезаписать pid; pid/log создаются с umask, без явного chmod 0600 (identity 0644); `_expr`/owner checks при старом pid сверяют exe, не start ticks (`:450-466`), возможет PID reuse; `is_active` при `IdentityUnknown` возвращает False (`:477-481`); `measurement_generation` глотает OSError (`:122-149`). `ProcessXrayService` держит err-pipe до следующего start (`:256-258`). `xraycore.update` использует `rmtree(ignore_errors=True)` (`src/xgw/xraycore/update.py:93,97,103,111,126,132,139,142`), скрывая ошибки очистки/места.
33. **Системные файлы/права:** `nm._backup_keyfile` копирует файл, затем chmod 0600 (`src/xgw/net/nm.py:218-227`) — короткое окно с более широкими правами для профиля с 802.1X-секретами; `flowseal.prepare` проверяет `lexists(output)` и затем `os.rename` (`src/xgw/desync/flowseal.py:163-165,185-199`) — TOCTOU с другим процессом. `dnsmasq.render`/`ufw` вставляют текст в системные конфиги; backup/rollback есть, но ошибки reload/backup частично подавляются.

### 7.4. Установка, обновление ядер, удаление, файловая целостность

34. **`uninstall --purge` удаляет журнал `/var/lib/xgw` раньше `/opt/xgw`/launcher** (`src/xgw/uninstall.py:319-342,331-337`); при сбое на позднем шаге повтор невозможен, хотя сообщение предлагает повторить. `_files` рекурсивно `shutil.rmtree` по корневым путям, зависит от `XGW_ROOT` (`src/xgw/paths.py:34-37`); `_stop_units` останавливает не демон первым, вопреки комментарию (`src/xgw/uninstall.py:118-139`, список `src/xgw/install.py:55-58`); `_files` вызывается только при `not failed` (`src/xgw/uninstall.py:95-97`), уже выполненные шаги не откатываются.
35. **Обновление/откат ядер — сложная транзакция с raw `renameat2`.** `src/xgw/cores.py:832-1356,803-829`: сырой `ctypes.renameat2(RENAME_EXCHANGE)` обменивает каталоги `.new/.prev/current` без проверки типов/принадлежности, pending/prev/new, `_finish_update` делает `pending.unlink()` без `missing_ok` (`:1108`) и sync; `cores.forget` делает `rmtree(ignore_errors=True)` даже без записи состояния (`:185-193`); update/rollback держат lock на restart/wait (до 45/15 с); при ошибке проверки/rollback возможен промежуточный комплект. `cores._save`/`_event` подавляют ошибки состояния (`:1342-1356`). Служба `xgw-core.service` root с `CAP_NET_ADMIN` и правом записи `/opt/xgw` (`packaging/xgw-core.service:22-26`).
36. **Установщик оставляет систему в промежуточном состоянии при частичных ошибках.** `src/xgw/install.py:631-745,874-1055,1153-1185,1192-1254,1441-1520`: многофазная транзакция без общего журнала для всех изменений (pending-код, unit-файлы, zapret2, миграция sing-box, capture), пауза демона `_daemon_paused=True` ставится до успешной остановки (`:779-788`), восстановление только для перечисленных типов исключений (`:713-726`) — непредвиденное исключение оставит демон остановленным; `install.Journal` молча пустеет при битом JSON/OSError (`:130-136`); `_packages` apt update check=False (`:811-819`), `_dnsmasq`/`_daemon`/трей-ошибки только warning (`:1406-1410,1262-1271,1628-1689`); `_tidy_config` переписывает config.toml без backup (`:1096-1111`); `useradd` journal-флаги ставятся после создания (`:835,842,851,860`) — при аварии пользователь не будет удалён; `cli._cmd_install` copyfile создаёт файл с umask до chmod 0600 (`src/xgw/cli.py:1207-1211`); `install --force` обходит diag FAIL и проверки примера подписки/отсутствия источников (кроме subnet conflict).
37. **Опасные команды в CLI/установке.** Shell-инъекций нет (все argv-списки: `src/xgw/net/cmd.py:19-41`, `src/xgw/install.py:807-810,1000-1001,1437-1438`, `src/xgw/uninstall.py:126-136`, `src/xgw/desktop.py:85-90,130`). Но `src/xgw/uninstall.py:251` — `pkill -f f"{paths.launcher} tray"` без якорей убьёт любой процесс с подстрокой; `src/xgw/uninstall.py:287-290` передаёт имена из `journal["fp_users_created"]` в `userdel` без проверки формата/защиты от ведущего `-`; `uninstall._unit_files` удаляет все UNIT_FILES безусловно (`:212-222`); `_tailscale` выполняет `tailscale ... off` по флагам из panel.json без проверки формата имён (`:254-285`).
38. **Параллельные `xgw apply`/демон/cores могут перезаписать более свежий конфиг.** `cli._cmd_apply` выполняет `collect`+`assemble` вне `paths.lock_file` (`src/xgw/cli.py:562-578`), lock берётся только в `Applier.apply` (`src/xgw/apply/applier.py:128-138`); демон может применить свой более свежий конфиг, затем CLI применит ранее собранный снапшот (last-writer-wins; сверка base есть только в `api_only`, `src/xgw/apply/applier.py:140-151`). `xgw generate/apply` не проверяют `cores.job_active`, в отличие от демона; `install` держит `cores.core_changes` только в `_system`, `_network`/`_first_apply` — без lock (`src/xgw/install.py:695-719`).
39. **`XGW_ROOT`/окружение:** `_system_root_problem` возвращает None при `paths.root != "/"` (`src/xgw/cli.py:1138-1140`) — команды ядер/пула/panel/update работают без root при произвольном префиксе; `desktop.invoking_user` доверяет `PKEXEC_UID`/`SUDO_UID` (`src/xgw/desktop.py:46-58`), `cli._panel_login_hop` запускает `paths.launcher` через `pkexec` (`src/xgw/cli.py:1598-1613`), `desktop.open_url` не валидирует URL (`src/xgw/desktop.py:93-101`). `managed.load` не нормализует `name/url/user_agent/headers` так же строго, как запись (`src/xgw/managed.py:110-205,927-952`), и один битый `free_pool_selection`/desync-policy в panel.json роняет `config.load` для всех читателей (`src/xgw/config.py:749-753`); `managed.split_kernel_direct`/`drop_telegram` читают файл вне lock и затем перезаписывают (`src/xgw/managed.py:632-654,883-893`) — потеря параллельной правки.
40. **Сеть/целостность загрузок:** Xray download проверяет `.dgst` и при наличии SHA-256 (`src/xgw/xraycore/binary.py:302-318`), но для нового выпуска без API digest/`REVIEWED_SHA256` остаётся только `.dgst` того же релиза (`:247-260`); sing-box — pinned или GitHub digest (`src/xgw/sbcore/binary.py:106-118,142-150`). `validate.find_xray`/`singbox.find_binary` (`src/xgw/generator/validate.py:28-43`, `src/xgw/generator/singbox.py:334-349`) проверяют лишь `.exists()`; env `XGW_XRAY_BIN`/PATH имеют приоритет над штатными путями; для root-демона это поверхность подмены при контроле окружения. `validate._REJECTED` (512 записей) не потокобезопасен и ключуется path+mtime_ns+size (`src/xgw/generator/validate.py:165-192`); проверка min-версии Xray пропускается, если версия не распознана (`:114-123`).

### 7.5. Интерфейсы, Android, приватность

41. **Android WebView + `@JavascriptInterface` даёт странице подписанные запросы ключом Keystore.** `android/app/src/main/java/net/xgw/android/MainActivity.kt:56-92` (`addJavascriptInterface(Bridge(),"XGW")` at 77, JS enabled 63, `loadUrl("file:///android_asset/index.html")` 92); мост `Bridge.call` (`:325-338`) не имеет allowlist путей, `pair`/`download`/буфер доступны JS; CSP/локальные ассеты — единственная граница. `allowFileAccess=false`, `allowContentAccess=false`, но явно не отключены `setAllowFileAccessFromFileURLs(false)`/`setAllowUniversalAccessFromFileURLs(false)` (`:62-67`); загрузка с `file://`, а не WebViewAssetLoader/https — отсутствует defense-in-depth. При XSS/подмене ассета — полный контроль над привязанным телефоном и ключом.
42. **`PhoneXray.test` может зависнуть навсегда.** `android/app/src/main/java/net/xgw/android/PhoneXray.kt:88-101`: `process.inputStream.bufferedReader().use { it.readText() }` (93) читает stdout до EOF **до** `waitFor(30, SECONDS)` (94); зависший `xray -test` без EOF блокирует worker-поток навсегда, `waitFor(30)` недостижим; `vpnFetch`/`vpnStart` не завершаются.
43. **Блокировка UI-потока при остановке VPN и отсутствие kill-switch на рестарте Xray.** `android/app/src/main/java/net/xgw/android/XgwVpn.kt:180-205`: `fail()` постит `shutdown` в main looper (`:181`), а `shutdown` делает `thread.join(3000)` (`:189`); `onDestroy` (`:114-117`) и `onRevoke` (`:107-112`) тоже вызывают shutdown в main — до 3 с ANR-подобной заморозки, `Native.stop/join/killProcess` в UI. `android/app/src/main/java/net/xgw/android/XgwVpn.kt:136-170`: TUN остаётся открытым при перезапусках Xray (паузы 2/4/6 с, до 4-й попытки) → трафик в чёрную дыру; при окончательном отказе VPN закрывается, трафик идёт напрямую (осознанный компромисс, без уведомления).
44. **Экспортированная Activity и deep link `xgw://pair`.** `android/app/src/main/AndroidManifest.xml:21-39`, `android/app/src/main/java/net/xgw/android/MainActivity.kt:145-148`, `android/app/src/main/assets/app.js:281-331`: любое приложение/браузер может открыть экран подтверждения привязки к произвольному `https://<...>.ts.net`; `android/app/src/main/java/net/xgw/android/Gateway.kt:48-67` проверяет лишь суффикс/метки `.ts.net`, не конкретный шлюз → фишинговая привязка к чужому Funnel-хосту возможна после сканирования чужого QR/подтверждения. Защита — только явное нажатие «Привязать».
45. **Android release/подпись/сборка (риск поставки, не рантайм).** В репо `android/apk/XGW-android-8.apk` (19,35 МБ, package `net.xgw.android`, versionCode 8) подписан **`CN=Android Debug`**, SHA-256 `85ad9431...fa75` (`android/RELEASE-SIGNING.md:48-66`, проверено `apksigner`); release-сборка подпишется другим ключом → обновление in-place невозможно без потери данных/Keystore; default `versionCode=8` (`android/app/build.gradle.kts:143-145`) совпадает с историческим APK, `verify_apk_update.py` требует строго большего; `versionName=0.1.18` при 0.2.0 (`:157`); `xrayDir` по умолчанию Windows-путь `C:/toolchain/xray/26.11.9` (`:14`), архивы Xray в репо отсутствуют; Gradle wrapper 9.6.1 без `distributionSha256Sum`; CI Android не собирает/не подписывает; `android/verify_apk_update.py:38-62` доверяет `apksigner/apkanalyzer` из PATH и проверяет только одного signer #1; без `--expected-cert-sha256` сравнивает только с прежним APK (TOFU).
46. **`Keys.save/forget` без проверки результата `commit()`** (`android/app/src/main/java/net/xgw/android/Keys.kt:36-45,57-60`); ключ в software Keystore без user-auth/StrongBox (`:39`); SharedPreferences хранит URL/id телефона открыто (приватный каталог, backup/transfer исключены манифестом). `MainActivity.Bridge.download` regex имени pcap (`android/app/src/main/java/net/xgw/android/MainActivity.kt:53,213`) и запись в общие «Загрузки» даёт pcap с чужим трафиком по одному нажатию (UI предупреждает).
47. **GUI: сокет singleton в `/tmp` без проверки peer.** `src/xgw/gui/app.py:114-160` — имя `xgw-gui-<uid>` в `QDir.tempPath()`, `claim/listen` не проверяют peer; другой локальный пользователь может заранее занять имя → DoS окна; lock-файл в runtime-каталоге, но сокет в общем `/tmp`. `pkexec`-вход (`src/xgw/gui/login.py:21-33`) берёт исполняемый файл из `Paths.from_env().launcher`/`shutil.which("xgw")`; при подменённом PATH пароль администратора уйдёт подменённому `xgw` (нужен уже контроль окружения пользователя). Qt-tooltips `src/xgw/gui/widgets.py:66-70,112-116`/`pages.py` интерпретируют строки из подписок как rich text (не все через `html.escape`; возможен локальный `img src=file://` в tooltip) — низкий риск, defense-in-depth. Трей `src/xgw/tray.py:381-419`: `replace()` убивает по эвристике `/proc` любой процесс того же uid с `tray`+`xgw` в argv (`--open/--window/systemd-run` исключены) — возможны ложные срабатывания; `open_panel`/KWin-скрипт (`src/xgw/tray.py:450-490`) пишут JS в runtime 0600, но поднимают любое окно с caption `^XGW( [-–—] .+)?$`.
48. **Панель/API: остаточные риски при хорошей базовой защите.** Браузерный JS строит DOM только через `textContent/createElement`, `innerHTML/eval` в `src/xgw/ui` и Android-ассетах не найдены; CSP/Host/Origin/Sec-Fetch-Site/X-XGW-Panel/HttpOnly/SameSite=Strict — есть (`src/xgw/watch/panel.py:144-147,2302-2410,2526-2642`). Остаточные факты: статика `/app.js`/CSS отдаётся без cookie (`src/xgw/watch/panel.py:2371-2374`) — это норма для JS, но раскрывает версию клиента; `POST` без таймаута для большинства действий в `src/xgw/ui/app.js:291-330` (AbortController 15 с только refresh/scan), глобальный `acting` блокирует кнопки при зависшем запросе; `Transfer-Encoding` в панели не отвергается явно (в отличие от appapi), лимит body проверяется по Content-Length (`src/xgw/watch/panel.py:2526-2551`); cookie панели живёт год и отзывается только сменой токена (`src/xgw/watch/panel.py:2389-2394`); страница статуса LAN не проверяет Host и не имеет rate-limit на токен/логин (`src/xgw/watch/status_page.py:405-470`). Android API — rate-limit 10 неудач/мин на `_fail`, подписанные запросы nonce; ошибки nonce GET/изменяющих различаются (503, `src/xgw/watch/appapi.py:219-228`). В `panel._LINK_SCHEMES` нет `tuic/anytls/socks` (`src/xgw/watch/panel.py:148`) — функциональный пробел.
49. **Proton-UI guard не покрывает встроенные XGW-страницы.** `vpn_ui/xgw/backend.py:22-30,73-115,175-299` ограничивает в standalone только 4 действия (`pin/unpin/freepool/pin/sticky`), а `vpn_ui/xgw/tools_window.py:317-330` лишь выключает страницу при stale/busy; в режиме `zapret2.standalone` через встроенные страницы остаются доступны `add`, `servers`, `priority`, `core`, `subscription/*`, `device`, `record/*`, `netcheck`, `tailscale/*` — поведенческая дыра в семантике «без VPN выбор сервера недоступен». `vpn_ui`/Qt builtin не проверяет подлинность ответов API отдельно от cookie-сессии; это локальный HTTP loopback.
50. **Уведомления/секреты:** `notify.desktop_sink` формирует `runuser ... notify-send` с user/title/text из событий/конфига (`src/xgw/watch/notify.py:56-120`), маскирует текст (`:123-169`), но заголовок/kind задаются кодом; `masking.collect_secrets` ограничен `_SECRET_KEYS` (`src/xgw/masking.py:34-47,122-133`), произвольные headers/поля вне списка могут попасть в status/archive; `logging` проходит через `MaskingFormatter` только если `log.setup` установил handler (`src/xgw/log.py:74-76`); `logs.export` raw-ветки — §7.1 п.11. В Android `MainActivity.Bridge` возвращает JS результат `call`, скачивание/буфер доступны без отдельного подтверждения (см. п.41).
51. **CI/поставка (сводно):** GitHub CI выполняет только unit+Qt; `tests/stand`, live Xray/sing-box, root/nft/dnsmasq/VM, Android, `.cjs` и Ruff не запускаются (`tests/run_unit_ci.sh:86`, `.github/workflows/unit.yml:24-31`); порога покрытия нет; apt/pip (часть) и runner не закреплены, Gradle wrapper без checksum, `gh` CLI в `verify_release.py` не пинится; Actions закреплены SHA. `verify_release.py` проверяет SLSA-аттестацию, но не `.sha256` сам (`packaging/verify_release.py:1-73`, README требует отдельный `sha256sum -c`). Локальные `tools/xray*`/`tools/pyembed` (158,8 МБ) и `build/windows` не отслеживаются и не имеют манифеста/хешей; локальный `build_release.py` не получает GitHub-аттестацию (`packaging/README.md:89-90`). `tools/e2e-config.json/.toml` не используются тестами.
52. **Документационные/статусные красные флаги:** README/ASSUMPTIONS/ROADMAP/STATUS/NEXT_STEP — разные срезы одной истории с дублированием и устаревшими версиями/ветками (§4.2, §6); «готово» в README опирается на ручные отчёты и местами имеет оговорки «на настоящем провайдере не проверялось», «панель на настоящей машине не открывалась»; Android `versionName 0.1.18`/default versionCode 8/debug APK; `AUDIT_INDEX` исторический; `xgw install` требует двух запусков; `xgw generate` не проверяет complete. Эти факты важнее для оценки «документация vs код», чем отсутствие маркеров TODO.
53. **Watch/панель: аутентификация и ресурсы HTTP.** Cookie панели живёт год без серверного logout, отзыв — только смена токена (`src/xgw/watch/panel.py:2390-2394,2298-2324`); после `mask_obj` в состояние добавляются незамаскированные `tailscale`/`phones` (pairing code/QR) (`src/xgw/watch/panel.py:866-880`), а GET `/api/state` при расхождении имени в tailnet сам пишет `managed.set_tailscale_funnel/serve` и будит демон (`src/xgw/watch/panel.py:1136-1147`) — GET имеет побочный эффект. `/api/state` — тяжёлый синхронный обработчик в HTTP-потоке: status.json, несколько SQLite-соединений, `engine.load_inventory`, Xray API, `Capture.describe`, Tailscale CLI (до 3×10 с при промахе кэша), геоданные, маскирование (`src/xgw/watch/panel.py:493-507,659-891,1050-1157`); действия выполняются под глобальным `self._lock`, включая сеть/nft/DHCP и ожидание Tailscale CLI до 10 с (`src/xgw/watch/panel.py:1909-1965`); `/api/pool` и `/api/traffic` — тяжёлые чтения с семафором 2 без таймаута/кэша (`src/xgw/watch/panel_pool.py:26-47`, `src/xgw/watch/panel_traffic.py:22-32`); скачивание pcap — 2×50 МиБ с дедлайном 600 с (`src/xgw/watch/record.py:32-41,64-78`). `/api/pair` и неподписанные запросы Funnel: 10 неудач/мин на весь шлюз → минутная блокировка привязки/неподписанных запросов (подписанные телефоны работают), каждый `_fail` спит 0.5 с в потоке (`src/xgw/watch/appapi.py:45-52,289-327`). Один привязанный телефон с HMAC получает все `ACTIONS`, полный Xray-конфиг с секретами и любые pcap (`src/xgw/watch/appapi.py:72-78,343-386`); разделения прав между телефонами нет. Страница статуса LAN работает по HTTP без TLS/Host-check/rate-limit (`src/xgw/watch/status_page.py:330-377,405-470`); `tailscale-*.log` в `/run/xgw` открываются без явного chmod, полагаясь на `UMask=0077` службы (`src/xgw/tailscale.py:455-463`, `packaging/xgw.service:27`). `collect_status` глотает любые ошибки БД (`src/xgw/watch/status.py:550-551`), `panel.configure`/`_wake` меняют `cfg/daemon` без блокировки (`src/xgw/watch/panel.py:365-368,1471-1478`); `json.loads` в панели/AppApi без ограничения глубины (`panel.py`, `appapi.py`).
54. **FreePool: root-пробы без sandbox и гонки состояния.** Пробы Xray/sing-box из недоверенных GitHub-списков/VPNBook запускаются от root обычным `Popen` без смены UID/systemd-run/seccomp (`src/xgw/freepool/probe.py:191-232,271-302,337-350,396-439`), в отличие от изолированного `src/xgw/watch/shadow.py:101-127`; агент SSTP `xgw-fp@` — root в netns с CAP_NET_ADMIN/SETUID/SETGID/CHOWN/KILL (`src/xgw/freepool/agent.py:1-55`, manifest проверяется `:252-301`, `sstpc_bin`/`xray_bin` — доверенные пути манифеста). `PoolStore.candidates()`/`save_candidates()` — read-modify-write без общего file_lock (`src/xgw/freepool/store.py:454-460`); `_note_handshake`/`_record`/`_prune_candidates` читают весь файл, меняют, пишут (`src/xgw/freepool/pool.py:348-356,501-504,635-707`) — возможны потерянные обновления. `FreePool.next_refresh/failures/members/urgent` меняются без локов; `_probe` trace после OK/SLOW идёт без `max_bytes` (канал/CPU заняты до 60 с), списки-проверки не ограничены суточным бюджетом (`src/xgw/freepool/probe.py:160-165`, `src/xgw/freepool/pool.py:516-518,594-605`); `Netcheck._ipv6` при `ipv6_proxy=true` возвращает OK без проверки утечки (`netcheck.py`), `diag` печатает `udp://`/`tls://` bootstrap entry целиком без маскирования (`src/xgw/watch/resolvers.py:41-49`).

## 8. Топ-10 горячих точек для чтения крупной моделью

1. **`src/xgw/daemon.py:1129-1236` + `:1842-2209` (`Daemon.run`/`tick`) + `:3396-3722` (сборка/применение) + `:1500-1738` (`adopt`/`_resume`).** Единственный главный цикл и 290 методов-оркестраторов: именно здесь сходятся состояния, фоновые job’ы, подписки, ротация, pin/main, пул, медиа, ядра и status; без чтения целиком нельзя понять, почему решение не применилось/почему состояние разошлось с конфигом. Риски: зависшие `_fetch/_build` при отказе `Thread.start` (`:3260,3471`), потеря запроса при ошибке `generations.finish` (`:3578-3602`), отсутствие отката sing-box при ошибке Xray (`:3704-3722`), блокировки до десятков секунд.
2. **`src/xgw/net/capture.py:479-618,643-702,970-1104` + `src/xgw/net/nft.py:679-909,1045-1258` + `src/xgw/net/iprule.py:291-418`.** Ядро безопасности сети: TPROXY/TUN, независимый `xgw_guard`, blackhole/fail-closed, порядок routes→nft→routes и сверка baseline. Ошибка в порядке цепочек/исключений/меток = утечка трафика мимо VPN или потеря связи у всего дома; здесь же незакрытые гонки signal/cleanup и nft-DSL без локального экранирования.
3. **`src/xgw/cores.py:832-1356` + `:803-829` (`Job`, `renameat2(RENAME_EXCHANGE)`, pending/recover).** Самая рискованная транзакция на диске: скачивание/проверка/обмен каталогов ядер/перезапуск/rollback/восстановление после падения; ошибка оставляет неработающее ядро или невосстановимый `.pending` при root-правах и записи в `/opt/xgw`.
4. **`src/xgw/install.py:631-745,874-1055,1153-1254,1441-1520` + `src/xgw/uninstall.py:67-110,319-367` + `src/xgw/cli.py:562-600,972-1132`.** Многофазная установка/миграция сети/кода/юнитов и деструктивное удаление (`rmtree`, журнал удаляется раньше части файлов), плюс конкуренция CLI `apply`/демона/cores из-за узкой области `paths.lock_file`; цена ошибки — поломанная сеть/недоудалённая система/потеря журнала отката.
5. **`src/xgw/generator/builder.py:957-1436` + `src/xgw/parsers/common.py:352-442` + `src/xgw/parsers/convert.py:111-183,304-367` + `src/xgw/generator/diff.py:81-170`.** Граница доверия к подписке и генерация всего Xray-конфига: unhandled `ValueError/RecursionError` в JSON-парсерах, `is_junk` пропускает private/link-local, произвольные outbound-поля/`fm`/`extra`; здесь же `phone.build` с висячими `balancerTag`, NFQ вне API-префиксов, `dns.hosts` deferred.
6. **`src/xgw/apply/applier.py:97-315` + `src/xgw/generator/validate.py:74-224` + `src/xgw/xraycore/service.py:508-602`.** Применение без разрыва/rollback/`api_dirty`, валидация `xray run -test`, Pidfile/Systemd-жизненный цикл Xray: частичный API-план может оставить dirty-состояние до окна рестарта; Pidfile-путь без lock/с umask-правами; неверный процесс/сигнал ломает VPN.
7. **`src/xgw/apply/singbox_generation.py:368-604` + `src/xgw/apply/singbox_process.py:73-312` + `src/xgw/sbcore/update.py:47-141`.** Blue/green-поколения sing-box через `systemd-run`, recover `uncertain` без проверки процесса, успех по одному мосту, запрет WireGuard, drain-залипание, rollback без try и доверие digest вне pinned-версий; любая ошибка — неработающий мост/осиротевший процесс/несовместимый Xray-конфиг.
8. **`src/xgw/watch/panel.py:679-891,1909-2217,2298-2642` + `src/xgw/watch/status.py:468-782` + `src/xgw/watch/appapi.py:193-386` + `src/xgw/phones.py`.** Весь публичный контур: панель, Android API через Funnel, токены/cookie/HMAC/CSRF/Host-check, тяжёлый `state()` и действия под глобальным lock, выдача секретов/конфига/pcap привязанному телефону, rate-limit, одноразовые коды. Здесь цена ошибки — root-управление шлюзом из браузера/интернета; читать вместе с `watch/httpbound.py` и `watch/status_page.py`.
9. **`src/xgw/zapret2.py:381-451,908-1186` + `src/xgw/nfqws2.py:215-385,388-600` + `src/xgw/desync/worker.py:73-153,356-387` + `src/xgw/desync/schema.py` + `src/xgw/net/nft.py:1148`.** State machine Selective/Standalone/engine, NFQUEUE, offload/ethtool, lease/owner/stall, TTL/бюджет/fallback и gate без общего `net.lock`; engine-очередь с `bypass` допускает fail-open, ошибки stop/offload оставляют залипшие lease, а `prepare` Flowseal/эксперименты — лишь `apply:false`.
10. **`android/app/src/main/java/net/xgw/android/MainActivity.kt:55-405` + `android/app/src/main/java/net/xgw/android/PhoneXray.kt:44-110` + `android/app/src/main/java/net/xgw/android/XgwVpn.kt:72-205` + `android/app/src/main/cpp/xgwrun.c:57-132` + `android/app/src/main/assets/app.js:82-96,281-389`.** Мобильный VPN и пульт: `addJavascriptInterface` + `file://` без allowlist путей, deep link `xgw://pair` на любой `*.ts.net`, `PhoneXray.test` читает stdout до EOF до `waitFor(30)` (вечный хэнг), `shutdown.join(3000)` в main-потоке, TUN без обработчика при рестартах Xray, debug-подписанный исторический APK и default versionCode 8; любая ошибка здесь = зависшее приложение/утечка трафика/невозможность обновления.

## Приложение A. Полный манифест отслеживаемых Git файлов

Снято с `git ls-files` на `30bff0adb238e87b833bdc267fc7cb5741235d5e`. Строки посчитаны по декодированному UTF-8 тексту; «бинарный» — файл с NUL-байтом в первых 8 КиБ или двоичным расширением. `REPO_DIGEST.md` в манифест не входит (создан после снятия снимка).

Всего: **2123** файлов; текстовых **1724**, бинарных **399**.

### A.1. Исходный код, скрипты, конфигурация и документация (текст)

| Путь | Строк | Байт |
|---|---:|---:|
| `.gitattributes` | 20 | 426 |
| `.github/workflows/linux-release-provenance.yml` | 153 | 6140 |
| `.github/workflows/singbox-provenance.yml` | 39 | 1148 |
| `.github/workflows/unit.yml` | 41 | 1418 |
| `.github/workflows/zapret2-source.yml` | 37 | 1272 |
| `.gitignore` | 10 | 100 |
| `AGENTS.md` | 21 | 4111 |
| `ANDROID_APP_PLAN.md` | 180 | 20636 |
| `ASSUMPTIONS.md` | 6821 | 889117 |
| `AUDIT_INDEX.md` | 142 | 26720 |
| `README.md` | 2317 | 283972 |
| `TAILSCALE_MINIAPP_PLAN.md` | 362 | 28542 |
| `VPN_IMPROVEMENT_PLAN.md` | 847 | 83185 |
| `android/.gitignore` | 6 | 59 |
| `android/RELEASE-SIGNING.md` | 68 | 7521 |
| `android/app/build.gradle.kts` | 218 | 9841 |
| `android/app/src/debug/res/values/strings.xml` | 4 | 109 |
| `android/app/src/debug/res/xml/network_security_config.xml` | 13 | 669 |
| `android/app/src/main/AndroidManifest.xml` | 56 | 3070 |
| `android/app/src/main/assets/app.css` | 345 | 16732 |
| `android/app/src/main/assets/app.js` | 1397 | 80795 |
| `android/app/src/main/assets/index.html` | 224 | 12468 |
| `android/app/src/main/cpp/CMakeLists.txt` | 6 | 249 |
| `android/app/src/main/cpp/xgwrun.c` | 132 | 5305 |
| `android/app/src/main/java/net/xgw/android/Gateway.kt` | 193 | 9910 |
| `android/app/src/main/java/net/xgw/android/Keys.kt` | 61 | 2447 |
| `android/app/src/main/java/net/xgw/android/MainActivity.kt` | 406 | 19631 |
| `android/app/src/main/java/net/xgw/android/Native.kt` | 17 | 772 |
| `android/app/src/main/java/net/xgw/android/PhoneXray.kt` | 118 | 6029 |
| `android/app/src/main/java/net/xgw/android/XgwVpn.kt` | 255 | 10282 |
| `android/app/src/main/res/drawable/ic_launcher_background.xml` | 4 | 179 |
| `android/app/src/main/res/drawable/ic_launcher_foreground.xml` | 16 | 665 |
| `android/app/src/main/res/drawable/ic_vpn.xml` | 11 | 438 |
| `android/app/src/main/res/mipmap-anydpi/ic_launcher.xml` | 6 | 344 |
| `android/app/src/main/res/values-night/themes.xml` | 10 | 474 |
| `android/app/src/main/res/values/strings.xml` | 4 | 105 |
| `android/app/src/main/res/values/themes.xml` | 10 | 480 |
| `android/app/src/main/res/xml/data_extraction_rules.xml` | 15 | 464 |
| `android/app/src/main/res/xml/network_security_config.xml` | 10 | 473 |
| `android/build.gradle.kts` | 18 | 422 |
| `android/gradle.properties` | 6 | 296 |
| `android/gradle/wrapper/gradle-wrapper.properties` | 5 | 202 |
| `android/gradlew` | 248 | 8656 |
| `android/gradlew.bat` | 82 | 2848 |
| `android/settings.gradle.kts` | 2 | 49 |
| `android/verify_apk_update.py` | 104 | 5065 |
| `config.example.toml` | 504 | 39591 |
| `docs/ADR-BACKGROUND-CONFIG.md` | 75 | 8964 |
| `docs/ADR-HOST-GUARD-POSTROUTING.md` | 24 | 2121 |
| `docs/ADR-SINGBOX-GENERATIONS.md` | 72 | 8505 |
| `docs/ADR-WAN-LAN-TAILSCALE.md` | 26 | 2455 |
| `docs/DIAG-DEGRADED-NO-ROTATION-2026-10-24.md` | 100 | 11905 |
| `docs/FLOWSEAL-YOUTUBE-CATALOG-2026-11-14.md` | 121 | 14806 |
| `docs/FREEPOOL-PLAN.md` | 779 | 87738 |
| `docs/GUI-NATIVE.md` | 139 | 12683 |
| `docs/HANDOVER-2026-11-10.md` | 197 | 21092 |
| `docs/HWID-SUBSCRIPTIONS.md` | 70 | 4270 |
| `docs/IMPLEMENTATION-WAVE3-LOCAL.md` | 60 | 5599 |
| `docs/NEXT-STEPS-2026-11-05.md` | 75 | 8891 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-g1-fix1-cpu.md` | 51 | 5411 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-wave3h.md` | 66 | 6297 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-wave3i.md` | 71 | 5918 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-wave3j.md` | 83 | 9201 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-wave3k.md` | 62 | 6464 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-wave3l.md` | 66 | 7521 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-wave3m.md` | 57 | 5624 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-wave3n.md` | 66 | 6715 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-wave3o.md` | 68 | 6935 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-wave3p.md` | 70 | 6952 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-wave3q.md` | 64 | 6624 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-wave3r.md` | 72 | 7372 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-wave3s.md` | 67 | 6936 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-wave3t.md` | 85 | 8670 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-wave3u.md` | 117 | 12496 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-wave3v.md` | 92 | 9537 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-wave3w.md` | 82 | 7110 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-wave3x.md` | 90 | 7556 |
| `docs/REVIEW-REAL-MACHINE-0.2.0-wave3y.md` | 74 | 6715 |
| `docs/SELECT-ROBUST-2026-11-07.md` | 56 | 10080 |
| `docs/SPEC-0.1.18-TSPU-SPEED-TRAY-2026-10-24.md` | 179 | 16978 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.10.md` | 386 | 32989 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.11.md` | 380 | 20154 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.12.md` | 371 | 21330 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.13.md` | 451 | 27551 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.14-speed.md` | 1084 | 75117 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.14.md` | 518 | 32976 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.15-bot-stop.md` | 244 | 14964 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.15-f1.md` | 760 | 47625 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.15-sub-stop.md` | 359 | 21749 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.16-f2.md` | 435 | 27265 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.17-a3.1-pult.md` | 614 | 36467 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.17-a3.1.md` | 941 | 54783 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.17-a3.2-fix.md` | 743 | 41001 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.17-a3.2.md` | 946 | 59392 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.17-android-a1.md` | 889 | 56541 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.17-android-a2.md` | 763 | 42817 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.17-android-a3.md` | 849 | 48713 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.17-cores.md` | 648 | 46959 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.17-issue1.md` | 685 | 39487 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.17-rotation-diag.md` | 890 | 46522 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.17-stranded.md` | 323 | 21523 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.17-tailscale-t1.md` | 927 | 56135 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.17-tailscale-t2.md` | 854 | 56647 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.17-xray-26.10.21.md` | 286 | 20740 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.18-f4.md` | 358 | 24974 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.18-f6.md` | 288 | 19968 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.18-f6b.md` | 411 | 29669 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.18-netcheck.md` | 280 | 15088 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.18-open.md` | 241 | 17520 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.18-retest.md` | 378 | 25884 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.18-tray-icon.md` | 234 | 17629 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.18-tray-one.md` | 179 | 12271 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.18-tray-relogin.md` | 213 | 15648 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.18-tspu-speed-tray.md` | 831 | 59290 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.4.md` | 364 | 32813 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.5.md` | 172 | 16015 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.7.md` | 374 | 32424 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.8.md` | 371 | 36273 |
| `docs/TEST-PLAN-REAL-MACHINE-0.1.9.md` | 276 | 25831 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-align-main.md` | 171 | 14850 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-android-subs-r2.md` | 77 | 4350 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-android-subs.md` | 105 | 6902 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-audit-fixes.md` | 138 | 10197 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-audit.md` | 347 | 23699 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-audit4.md` | 837 | 51248 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-audit5.md` | 762 | 48968 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-audit6.md` | 648 | 45689 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-audit6b.md` | 595 | 40728 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-audit6c.md` | 583 | 39638 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-background-build-acceptance.md` | 160 | 16935 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-background-build-journal.md` | 64 | 6473 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-background-build.md` | 138 | 13635 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-bgfetch.md` | 571 | 39215 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-bridge-any.md` | 129 | 9149 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-bridge-order-r2.md` | 144 | 11081 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-bridge-order.md` | 140 | 10610 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-bridges-cause.md` | 69 | 4699 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-c05-scan-bytes.md` | 140 | 10098 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-c07-udp-path.md` | 99 | 6040 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-conncheck-generations.md` | 139 | 9023 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-cpu-readonly.md` | 103 | 9404 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-desync-nfqws2-r2.md` | 162 | 15680 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-desync-nfqws2-r3.md` | 159 | 15444 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-desync-nfqws2-r4.md` | 163 | 14618 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-desync-nfqws2-r5.md` | 90 | 8430 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-desync-nfqws2.md` | 523 | 42593 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-diag-limit-r2.md` | 90 | 6443 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-diag-limit.md` | 165 | 13420 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-flowseal-youtube.md` | 550 | 56207 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-diary.md` | 781 | 54467 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-m1.md` | 598 | 43278 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-m2a.md` | 1062 | 77516 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-m2a1.md` | 1214 | 88543 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-m2a2.md` | 1288 | 96718 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-m2a3.md` | 1364 | 104696 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-m2a4.md` | 1463 | 113314 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-m2b1.md` | 1474 | 105189 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-m2b2.md` | 774 | 61188 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-m2b2fix.md` | 560 | 39948 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-m2b2fix2.md` | 635 | 45217 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-m2b2fix3.md` | 1011 | 77633 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-m2v1.md` | 1556 | 118092 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-m2v2.md` | 1570 | 119936 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-pin.md` | 741 | 54450 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-recovery.md` | 959 | 65033 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-recovery2.md` | 1131 | 79751 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-speed.md` | 923 | 65295 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-freepool-tab.md` | 611 | 49122 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-fresh-status.md` | 158 | 16477 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-g1-c06.md` | 135 | 9439 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-group-hold.md` | 160 | 9414 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-guard-recovery.md` | 126 | 9868 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-gui-devices.md` | 60 | 4382 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-gui-launch.md` | 152 | 10885 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-gui-light.md` | 166 | 11346 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-gui-look.md` | 186 | 13150 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-gui-look2.md` | 159 | 10376 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-gui-operations.md` | 77 | 4547 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-gui-s12.md` | 190 | 11435 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-gui-s3.md` | 166 | 13226 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-gui-s3b.md` | 124 | 9347 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-gui-traffic.md` | 78 | 4645 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-happ-preset.md` | 150 | 11397 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-hold-bootstrap.md` | 144 | 10925 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-home-exit.md` | 145 | 10500 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-leak-cause.md` | 65 | 5260 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-new-batch.md` | 143 | 8619 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-nfqws2-youtube-live-r2.md` | 182 | 18301 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-nfqws2-youtube-live-r3.md` | 697 | 70933 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-nfqws2-youtube-live.md` | 176 | 17336 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-panel.md` | 595 | 39014 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-path-choice.md` | 152 | 11297 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-profile-memory.md` | 158 | 11999 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-reality-pin-r2.md` | 165 | 9323 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-reality-pin-r3.md` | 170 | 10067 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-reality-pin.md` | 163 | 9344 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-retest.md` | 395 | 25015 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-sb-composition.md` | 163 | 9387 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-scan-pacing.md` | 160 | 12012 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-scout.md` | 605 | 34286 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-singbox-generations-fix1.md` | 185 | 17075 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-singbox-generations-fix2.md` | 160 | 13539 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-singbox-generations.md` | 180 | 15583 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-singbox-handover-observe.md` | 74 | 6141 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-slow-channel.md` | 146 | 11317 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-speed-off.md` | 127 | 7640 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-sub-expiry.md` | 156 | 11451 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-sub-remove.md` | 153 | 12326 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-sub-status.md` | 149 | 10768 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-t01-xhttp.md` | 151 | 9531 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-tspu-audit.md` | 145 | 8834 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-tspu2.md` | 513 | 34873 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-usage.md` | 945 | 71835 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-watchdog-schedule.md` | 145 | 14805 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave2.md` | 596 | 42787 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3-close-readonly.md` | 90 | 7923 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3-close.md` | 154 | 12087 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3.md` | 838 | 54145 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3b.md` | 233 | 20356 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3c.md` | 143 | 11212 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3d.md` | 172 | 13244 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3e.md` | 695 | 46578 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3f.md` | 840 | 61502 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3g.md` | 1016 | 72965 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3h.md` | 868 | 65687 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3i.md` | 944 | 73453 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3j.md` | 1129 | 84358 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3k.md` | 395 | 26293 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3l.md` | 401 | 27874 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3m.md` | 382 | 25747 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3n.md` | 382 | 26342 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3o.md` | 383 | 26320 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3p.md` | 429 | 30908 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3q.md` | 403 | 27647 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3r.md` | 409 | 28429 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3s.md` | 405 | 27017 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3t.md` | 488 | 36037 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3u.md` | 518 | 37890 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3v.md` | 550 | 39872 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3w.md` | 430 | 26420 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3x.md` | 514 | 34906 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-wave3y.md` | 535 | 36486 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-youtube-acceptance.md` | 76 | 6147 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-youtube-best.md` | 157 | 10574 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-youtube-direct.md` | 173 | 11764 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-youtube-exit.md` | 148 | 10033 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-youtube-journal.md` | 64 | 3837 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-youtube-media.md` | 144 | 9502 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-youtube-refusal.md` | 63 | 3931 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-youtube-route.md` | 164 | 11430 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-youtube-sign.md` | 121 | 10422 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-youtube-wan.md` | 107 | 9327 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-youtube-watch.md` | 100 | 7754 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-youtube.md` | 1175 | 87303 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-youtube2.md` | 1125 | 80407 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-youtube3.md` | 1146 | 83556 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-zapret2-bundle.md` | 83 | 6815 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-zapret2-compare.md` | 90 | 7390 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-zapret2-redirect.md` | 91 | 6926 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-zapret2-redirect5.md` | 93 | 7262 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-zapret2-trace.md` | 118 | 10113 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0-zapret2.md` | 156 | 13169 |
| `docs/TEST-PLAN-REAL-MACHINE-0.2.0.md` | 589 | 41142 |
| `docs/TEST-REPORT-2026-10-14.md` | 284 | 31830 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.10-2026-10-17.md` | 190 | 18200 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.11-2026-10-17.md` | 184 | 11895 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.12-2026-10-18.md` | 118 | 10800 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.13-2026-10-18.md` | 154 | 14283 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.14-2026-10-18.md` | 170 | 15524 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.14-speed-2026-10-19.md` | 213 | 20994 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.15-bot-stop-2026-10-19.md` | 88 | 7705 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.15-d1d2-2026-10-19.md` | 159 | 13150 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.15-f1-2026-10-19.md` | 146 | 18725 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.15-sub-stop-2026-10-19.md` | 100 | 10621 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.16-f2-2026-10-20.md` | 111 | 9688 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.16-tailscale-t0-2026-10-20.md` | 821 | 61191 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.17-a3.1-2026-10-22.md` | 153 | 15467 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.17-a3.1-pult-2026-10-23.md` | 91 | 8170 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.17-a3.2-2026-10-24.md` | 167 | 18736 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.17-a3.2-fix-2026-10-24.md` | 97 | 8735 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.17-android-a1-2026-10-20.md` | 145 | 11541 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.17-android-a2-2026-10-21.md` | 160 | 14067 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.17-android-a3-2026-10-21.md` | 157 | 15947 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.17-cores-2026-10-24.md` | 168 | 15540 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.17-issue1-2026-10-21.md` | 174 | 12452 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.17-rotation-diag-2026-10-24.md` | 337 | 27609 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.17-stranded-2026-10-25.md` | 143 | 11035 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.17-tailscale-t1-2026-10-20.md` | 97 | 6828 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.17-tailscale-t2-2026-10-20.md` | 123 | 9733 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.17-xray-26.10.21-2026-10-21.md` | 117 | 11177 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.18-f6-2026-10-25.md` | 81 | 7305 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.18-f6b-2026-10-26.md` | 96 | 9787 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.18-netcheck-2026-10-25.md` | 70 | 5432 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.18-retest-2026-10-25.md` | 184 | 17356 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.18-tray-icon-2026-10-25.md` | 67 | 5857 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.18-tray-one-2026-10-25.md` | 59 | 5256 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.18-tray-relogin-2026-10-25.md` | 64 | 5142 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.18-tspu-speed-tray-2026-10-25.md` | 195 | 20188 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.4-2026-10-15.md` | 862 | 79263 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.5-2026-10-15.md` | 351 | 29320 |
| `docs/TEST-REPORT-REAL-MACHINE-0.1.9-2026-10-17.md` | 121 | 20003 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-2026-10-26.md` | 150 | 16459 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-align-main-2026-11-05.md` | 12 | 2502 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-android-subs-2026-11-08.md` | 12 | 3338 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-android-subs-r2-2026-11-08.md` | 9 | 1458 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-audit-2026-10-26.md` | 75 | 6677 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-audit-fixes-2026-11-09.md` | 32 | 3668 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-audit4-2026-10-27.md` | 139 | 14276 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-audit5-2026-10-28.md` | 167 | 14680 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-audit6-2026-11-01.md` | 80 | 13831 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-audit6b-2026-11-01.md` | 111 | 16517 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-audit6c-2026-11-01.md` | 72 | 11072 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-background-build-2026-11-04.md` | 26 | 1656 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-background-build-TEMPLATE.md` | 15 | 1226 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-background-build-acceptance-2026-11-04.md` | 38 | 2948 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-background-build-acceptance-TEMPLATE.md` | 17 | 1483 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-background-build-journal-2026-11-04.md` | 13 | 761 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-background-build-timing-2026-11-04.md` | 28 | 2202 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-bgfetch-2026-11-01.md` | 71 | 10492 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-bridge-any-2026-11-09.md` | 21 | 2436 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-bridge-any-r2-2026-11-09.md` | 33 | 3369 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-bridge-order-2026-11-08.md` | 12 | 5151 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-bridge-order-r2-2026-11-08.md` | 12 | 4761 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-bridges-cause-2026-11-09.md` | 41 | 3055 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-c05-scan-bytes-2026-11-05.md` | 8 | 2794 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-c07-udp-path-2026-11-05.md` | 7 | 2036 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-conncheck-generations-2026-11-05.md` | 8 | 2773 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-conncheck-generations-r2-2026-11-05.md` | 8 | 3478 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-cpu-readonly-2026-11-05.md` | 19 | 1969 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-desync-nfqws2-2026-11-14.md` | 124 | 11580 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-desync-nfqws2-r2-2026-11-14.md` | 159 | 15112 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-desync-nfqws2-r3-2026-11-14.md` | 94 | 8912 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-desync-nfqws2-r4-2026-11-14.md` | 84 | 8138 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-desync-nfqws2-r5-2026-11-14.md` | 57 | 4967 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-diag-limit-2026-11-07.md` | 11 | 5407 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-diag-limit-r2-2026-11-07.md` | 10 | 4823 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-flowseal-youtube-2026-11-15.md` | 111 | 11337 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-diary-2026-10-31.md` | 83 | 11892 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-m1-2026-10-28.md` | 167 | 17873 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-m2a-2026-10-28.md` | 165 | 21020 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-m2a1-2026-10-28.md` | 359 | 36033 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-m2a2-2026-10-29.md` | 275 | 29714 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-m2a3-2026-10-29.md` | 298 | 32868 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-m2a4-2026-10-29.md` | 268 | 27752 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-m2b1-2026-10-29.md` | 180 | 21897 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-m2b2-2026-10-30.md` | 94 | 19717 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-m2b2fix-2026-10-30.md` | 124 | 16569 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-m2b2fix2-2026-10-30.md` | 121 | 17922 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-m2b2fix3-2026-10-30.md` | 119 | 19284 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-m2v1-2026-10-30.md` | 127 | 21291 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-m2v2-2026-10-30.md` | 113 | 19248 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-pin-2026-10-31.md` | 84 | 13723 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-recovery-2026-10-31.md` | 112 | 17026 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-recovery2-2026-10-31.md` | 117 | 19095 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-speed-2026-10-31.md` | 88 | 14536 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-freepool-tab-2026-10-30.md` | 92 | 15966 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-fresh-status-2026-11-04.md` | 37 | 3045 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-fresh-status-TEMPLATE.md` | 15 | 1283 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-g1-c06-2026-11-05.md` | 9 | 5353 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-group-hold-2026-11-07.md` | 11 | 4690 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-guard-recovery-2026-11-05.md` | 7 | 2304 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-gui-devices-2026-11-10.md` | 28 | 3164 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-gui-launch-2026-11-08.md` | 11 | 3747 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-gui-look-2026-11-07.md` | 13 | 8729 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-gui-look2-2026-11-07.md` | 14 | 6117 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-gui-operations-2026-11-10.md` | 31 | 3730 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-gui-s12-2026-11-07.md` | 12 | 7457 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-gui-s3-2026-11-07.md` | 12 | 8819 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-gui-s3b-check-2026-11-08.md` | 16 | 5081 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-gui-traffic-2026-11-10.md` | 25 | 2837 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-happ-preset-2026-11-08.md` | 12 | 3434 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-hold-bootstrap-2026-11-05.md` | 7 | 3037 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-home-exit-2026-11-08.md` | 10 | 3226 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-leak-cause-2026-11-08.md` | 17 | 2840 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-new-batch-2026-11-07.md` | 10 | 4538 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-nfqws2-youtube-live-2026-11-14.md` | 80 | 7750 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-nfqws2-youtube-live-r2-2026-11-14.md` | 89 | 9335 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-nfqws2-youtube-live-r3-2026-11-14.md` | 83 | 10079 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-panel-2026-10-27.md` | 109 | 10693 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-path-choice-2026-11-08.md` | 11 | 3649 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-profile-memory-2026-11-07.md` | 11 | 4555 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-reality-pin-2026-11-06.md` | 10 | 4161 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-reality-pin-r2-2026-11-06.md` | 10 | 4924 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-reality-pin-r3-2026-11-06.md` | 10 | 4007 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-retest-2026-10-26.md` | 93 | 8513 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-sb-composition-2026-11-06.md` | 10 | 4922 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-scan-pacing-2026-11-07.md` | 10 | 2516 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-scout-2026-11-05.md` | 38 | 6500 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-singbox-generations-2026-11-05.md` | 10 | 3306 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-singbox-generations-fix1-2026-11-05.md` | 10 | 3256 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-singbox-generations-fix2-2026-11-05.md` | 10 | 3882 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-singbox-handover-observe-2026-11-05.md` | 7 | 2359 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-singbox-handover-observe-run-2026-11-05.md` | 7 | 3333 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-singbox-handover-observe-run2-2026-11-05.md` | 7 | 3626 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-slow-channel-2026-11-06.md` | 7 | 3205 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-speed-off-2026-11-07.md` | 10 | 4164 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-sub-expiry-2026-11-08.md` | 11 | 3806 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-sub-remove-2026-11-08.md` | 21 | 10593 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-sub-status-2026-11-08.md` | 11 | 3647 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-t01-xhttp-2026-11-05.md` | 8 | 3109 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-tspu-audit-2026-11-06.md` | 10 | 4468 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-tspu2-2026-10-28.md` | 149 | 13915 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-usage-2026-10-31.md` | 96 | 15037 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-watchdog-schedule-2026-11-04.md` | 34 | 2722 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-watchdog-schedule-TEMPLATE.md` | 15 | 1247 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave2-2026-11-01.md` | 78 | 12831 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3-2026-11-01.md` | 172 | 19415 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3-TEMPLATE.md` | 145 | 10802 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3-close-TEMPLATE.md` | 17 | 1486 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3-close-readonly-2026-11-04.md` | 12 | 998 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3-close-readonly-TEMPLATE.md` | 16 | 1053 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3b-2026-11-02.md` | 89 | 9463 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3b-TEMPLATE.md` | 49 | 3528 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3c-2026-11-02.md` | 43 | 4980 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3c-TEMPLATE.md` | 27 | 1754 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3d-2026-11-02.md` | 96 | 10836 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3d-TEMPLATE.md` | 31 | 2516 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3e-2026-11-02.md` | 131 | 11205 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3e-TEMPLATE.md` | 130 | 8667 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3f-2026-11-02.md` | 184 | 17362 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3f-TEMPLATE.md` | 161 | 11323 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3g-2026-11-02.md` | 193 | 18276 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3g-TEMPLATE.md` | 167 | 11986 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3h-2026-11-02.md` | 197 | 18883 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3h-TEMPLATE.md` | 165 | 11868 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3i-2026-11-02.md` | 262 | 22698 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3i-TEMPLATE.md` | 191 | 13376 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3j-2026-11-02.md` | 292 | 24633 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3j-TEMPLATE.md` | 202 | 14315 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3k-2026-11-02.md` | 65 | 6456 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3k-TEMPLATE.md` | 35 | 2368 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3l-2026-11-02.md` | 81 | 7810 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3l-TEMPLATE.md` | 34 | 2674 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3m-2026-11-02.md` | 68 | 6677 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3m-TEMPLATE.md` | 30 | 2271 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3n-2026-11-02.md` | 74 | 6828 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3n-TEMPLATE.md` | 29 | 2295 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3o-2026-11-02.md` | 76 | 7934 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3o-TEMPLATE.md` | 31 | 2347 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3p-2026-11-02.md` | 93 | 8409 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3p-TEMPLATE.md` | 44 | 2796 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3q-2026-11-02.md` | 120 | 10620 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3q-TEMPLATE.md` | 38 | 2444 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3r-2026-11-02.md` | 118 | 11181 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3r-TEMPLATE.md` | 40 | 2550 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3s-2026-11-02.md` | 109 | 10081 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3s-TEMPLATE.md` | 33 | 2246 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3t-2026-11-02.md` | 135 | 16935 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3t-TEMPLATE.md` | 48 | 2843 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3u-2026-11-03.md` | 109 | 16476 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3u-TEMPLATE.md` | 38 | 2887 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3v-2026-11-03.md` | 87 | 12201 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3v-TEMPLATE.md` | 33 | 3117 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3w-2026-11-03.md` | 100 | 8328 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3w-TEMPLATE.md` | 34 | 2695 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3x-2026-11-03.md` | 81 | 8340 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3x-TEMPLATE.md` | 33 | 2812 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3y-2026-11-03.md` | 70 | 8147 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-wave3y-TEMPLATE.md` | 33 | 2878 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-youtube-2026-11-01.md` | 156 | 22477 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-youtube-acceptance-2026-11-10.md` | 41 | 4117 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-youtube-best-2026-11-09.md` | 22 | 2452 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-youtube-direct-2026-11-09.md` | 34 | 3914 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-youtube-exit-2026-11-09.md` | 49 | 5339 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-youtube-journal-2026-11-09.md` | 61 | 3117 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-youtube-media-2026-11-09.md` | 27 | 2962 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-youtube-refusal-2026-11-10.md` | 32 | 2903 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-youtube-route-2026-11-09.md` | 37 | 4735 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-youtube-route-r2-2026-11-09.md` | 36 | 4308 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-youtube-sign-2026-11-10.md` | 55 | 3919 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-youtube-wan-2026-11-10.md` | 48 | 3552 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-youtube-wan-r2-2026-11-10.md` | 60 | 4342 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-youtube-watch-2026-11-09.md` | 43 | 2743 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-youtube-watch-r2-2026-11-09.md` | 42 | 2767 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-youtube2-2026-11-01.md` | 169 | 25489 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-youtube3-2026-11-01.md` | 156 | 24454 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-zapret2-2026-11-10.md` | 41 | 5014 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-zapret2-bundle-2026-11-10.md` | 28 | 3232 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-zapret2-compare-2026-11-10.md` | 39 | 3792 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-zapret2-redirect-2026-11-10.md` | 41 | 4018 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-zapret2-redirect5-2026-11-10.md` | 43 | 4462 |
| `docs/TEST-REPORT-REAL-MACHINE-0.2.0-zapret2-trace-2026-11-10.md` | 54 | 4993 |
| `docs/TEST-REPORT-REAL-MACHINE-2026-10-14.md` | 667 | 52412 |
| `docs/ZAPRET2.md` | 111 | 10531 |
| `docs/archive/INDEX.md` | 502 | 50177 |
| `docs/handoff/ARCHIVE-DESYNC-BATCH1-r2.md` | 308 | 22971 |
| `docs/handoff/ARCHIVE-GUI-SORT-INDICATORS.md` | 136 | 8457 |
| `docs/handoff/AUDIT-ENGINE-CLOSE-2026-11-19.md` | 158 | 16268 |
| `docs/handoff/AUDIT-RECON-2026-11-19.md` | 274 | 27548 |
| `docs/handoff/AUDIT-STATE-DB-BASELINE-2026-11-29.md` | 272 | 18535 |
| `docs/handoff/AUDIT-UNIT-BASELINE-R2-2026-11-29.md` | 227 | 15133 |
| `docs/handoff/AUDIT-XGW-2026-11-19.md` | 64 | 32690 |
| `docs/handoff/CDN-PEER-2026-11-20.md` | 381 | 20512 |
| `docs/handoff/CDN-UPDATE-2026-11-20-R2.md` | 136 | 10524 |
| `docs/handoff/CDN-UPDATE-2026-11-20.md` | 239 | 15766 |
| `docs/handoff/COMBINED-ACCEPTANCE-2026-11-18.md` | 668 | 54040 |
| `docs/handoff/COMBINED-ADMISSION-2026-11-19.md` | 567 | 36875 |
| `docs/handoff/DESYNC-CONTRACT-v1.md` | 164 | 14614 |
| `docs/handoff/DESYNC-EXPERIMENTS-r1.md` | 387 | 31772 |
| `docs/handoff/DESYNC-ROADMAP.md` | 813 | 137196 |
| `docs/handoff/DUALCORE-REGRESSION-MATRIX-2026-11-27.md` | 133 | 9291 |
| `docs/handoff/EARLY-MEDIA-PAUSES-2026-11-23.md` | 181 | 9000 |
| `docs/handoff/FLOWSEAL-CATALOG-A7-2026-11-23.md` | 218 | 10771 |
| `docs/handoff/FLOWSEAL-LIST-RELOAD-2026-11-23.md` | 150 | 8982 |
| `docs/handoff/FLOWSEAL-POLICY-SCOPE-2026-11-24.md` | 175 | 9110 |
| `docs/handoff/FLOWSEAL-TLS-MATCH-2026-11-24.md` | 95 | 5850 |
| `docs/handoff/FLOWSEAL-UI-2026-11-24.md` | 86 | 4928 |
| `docs/handoff/FREEPOOL-F13-CATALOG-LEASE-2026-11-26.md` | 194 | 9494 |
| `docs/handoff/FREEPOOL-F13-CREDENTIAL-EXPIRY-2026-11-26.md` | 223 | 10630 |
| `docs/handoff/FREEPOOL-F13-PARTIAL-CATALOG-2026-11-26.md` | 198 | 9427 |
| `docs/handoff/FREEPOOL-F13-SCHEDULER-LEASE-2026-11-28.md` | 264 | 14077 |
| `docs/handoff/FREEPOOL-F13-WITHDRAWAL-2026-11-26.md` | 211 | 10255 |
| `docs/handoff/FREEPOOL-F16-R39-2026-11-26.md` | 198 | 9983 |
| `docs/handoff/FREEPOOL-F16-ROLLBACK-2026-11-26.md` | 246 | 10421 |
| `docs/handoff/FREEPOOL-M3-DEVICE-PILOT-2026-11-28.md` | 217 | 15990 |
| `docs/handoff/FREEPOOL-M3-DIARY-2026-11-26.md` | 262 | 14036 |
| `docs/handoff/FREEPOOL-M3-DIARY-READINESS-2026-11-28.md` | 199 | 11391 |
| `docs/handoff/FREEPOOL-M3-DIARY-WINDOW-2026-11-28.md` | 220 | 12173 |
| `docs/handoff/FREEPOOL-M3-LAN-PROOF-2026-11-28.md` | 173 | 13968 |
| `docs/handoff/FREEPOOL-M3-MONITOR-SYSTEMD-2026-11-28.md` | 340 | 18187 |
| `docs/handoff/FREEPOOL-M3-RUNTIME-2026-11-26.md` | 161 | 10866 |
| `docs/handoff/FREEPOOL-R13-SNAPSHOT-INTEGRITY-2026-11-26.md` | 317 | 15481 |
| `docs/handoff/FREEPOOL-R16-CLOSURE-STATUS-2026-11-27.md` | 229 | 12169 |
| `docs/handoff/FREEPOOL-R16-REGION-EVIDENCE-2026-11-27.md` | 276 | 14498 |
| `docs/handoff/FREEPOOL-R16-ROUTE-DEADLINE-2026-11-27.md` | 200 | 10984 |
| `docs/handoff/FREEPOOL-R39-BRIDGE-ID-2026-11-26.md` | 127 | 6708 |
| `docs/handoff/FREEPOOL-R39-BRIDGE-RECHECK-2026-11-27.md` | 515 | 23011 |
| `docs/handoff/FREEPOOL-R39-CORE-FINGERPRINT-2026-11-27.md` | 337 | 15098 |
| `docs/handoff/FREEPOOL-R39-EXECSTART-RELOAD-2026-11-27.md` | 665 | 28670 |
| `docs/handoff/FREEPOOL-R39-LOADED-IMAGE-2026-11-27.md` | 476 | 21301 |
| `docs/handoff/FREEPOOL-R39-OUTBOUND-CONTEXT-2026-11-26.md` | 136 | 7421 |
| `docs/handoff/FREEPOOL-R39-POLICY-EPOCH-2026-11-27.md` | 368 | 16773 |
| `docs/handoff/FREEPOOL-R39-PROBE-PARAMETERS-2026-11-26.md` | 87 | 5140 |
| `docs/handoff/FREEPOOL-R39-PROBE-ROUTE-2026-11-27.md` | 818 | 35073 |
| `docs/handoff/FREEPOOL-R39-PUBLIC-WAN-2026-11-26.md` | 126 | 6557 |
| `docs/handoff/FREEPOOL-R39-RECOVERY-2026-11-26.md` | 195 | 9277 |
| `docs/handoff/FREEPOOL-R39-SINGBOX-CONTEXT-2026-11-26.md` | 224 | 10365 |
| `docs/handoff/FREEPOOL-R39-SYSTEMD-EXECSTART-2026-11-27.md` | 628 | 27350 |
| `docs/handoff/FREEPOOL-R39-XRAY-GENERATION-2026-11-26.md` | 155 | 7311 |
| `docs/handoff/FREEPOOL-R39-YOUTUBE-CONTEXT-2026-11-27.md` | 373 | 17639 |
| `docs/handoff/FREEPOOL-R50-ADMISSION-HORIZONS-2026-11-29.md` | 270 | 15813 |
| `docs/handoff/FREEPOOL-R50-BACKEND-COVERAGE-2026-11-28.md` | 229 | 13065 |
| `docs/handoff/FREEPOOL-R50-BACKGROUND-2026-11-26.md` | 119 | 6760 |
| `docs/handoff/FREEPOOL-R50-CANDIDATES-2026-11-26.md` | 129 | 7935 |
| `docs/handoff/FREEPOOL-R50-CATALOG-TCP-2026-11-28.md` | 213 | 13485 |
| `docs/handoff/FREEPOOL-R50-CHECK-FAILURES-2026-11-26.md` | 140 | 8341 |
| `docs/handoff/FREEPOOL-R50-CHECK-ORDER-2026-11-28.md` | 242 | 13554 |
| `docs/handoff/FREEPOOL-R50-ENDPOINT-COVERAGE-2026-11-28.md` | 341 | 19541 |
| `docs/handoff/FREEPOOL-R50-INSTALL-PREFLIGHT-2026-11-28.md` | 308 | 15414 |
| `docs/handoff/FREEPOOL-R50-LIVE-TLS-WINDOW-2026-11-28.md` | 301 | 15660 |
| `docs/handoff/FREEPOOL-R50-PAIRED-TCP-2026-11-28.md` | 209 | 12773 |
| `docs/handoff/FREEPOOL-R50-PHASE-SAMPLE-2026-11-28.md` | 206 | 12286 |
| `docs/handoff/FREEPOOL-R50-PROBE-CANCEL-2026-11-26.md` | 118 | 6626 |
| `docs/handoff/FREEPOOL-R50-SELECTION-2026-11-26.md` | 129 | 7479 |
| `docs/handoff/FREEPOOL-R50-SOURCE-LEASES-2026-11-28.md` | 250 | 13043 |
| `docs/handoff/FREEPOOL-R50-SOURCE-REFRESH-2026-11-26.md` | 115 | 6411 |
| `docs/handoff/FREEPOOL-R50-SOURCES-2026-11-26.md` | 104 | 5920 |
| `docs/handoff/FREEPOOL-R50-TARGETED-2026-11-26.md` | 149 | 7949 |
| `docs/handoff/FREEPOOL-R50-TCP-MATRIX-2026-11-28.md` | 211 | 13437 |
| `docs/handoff/FREEPOOL-R50-TIMEOUT-WINDOW-2026-11-28.md` | 221 | 12768 |
| `docs/handoff/FREEPOOL-R50-TLS-EGRESS-TCP-2026-11-28.md` | 210 | 12644 |
| `docs/handoff/FREEPOOL-R50-TLS-TCP-IO-2026-11-28.md` | 209 | 12048 |
| `docs/handoff/FREEPOOL-R50-TLS-TIMING-2026-11-28.md` | 210 | 12000 |
| `docs/handoff/FREEPOOL-R50-WRITER-ACCEPTANCE-2026-11-28.md` | 263 | 14136 |
| `docs/handoff/GUI-HOME-PROTON.md` | 125 | 12146 |
| `docs/handoff/GUI-MAP-DEPLOY-2026-11-22.md` | 135 | 9583 |
| `docs/handoff/GUI-MAP-SWITCH-2026-11-22.md` | 175 | 10481 |
| `docs/handoff/GUI-MAP-VISIBILITY-2026-11-22.md` | 140 | 7762 |
| `docs/handoff/GUI-SELECTIVE-STATUS.md` | 233 | 14209 |
| `docs/handoff/GUI-SERVER-PIN-2026-11-22.md` | 151 | 8961 |
| `docs/handoff/GUI-SERVER-PIN-DEPLOY-2026-11-22.md` | 114 | 6994 |
| `docs/handoff/GUI-T12-ACCEPTANCE.md` | 287 | 24694 |
| `docs/handoff/HEADLESS-2026-11-20.md` | 395 | 20411 |
| `docs/handoff/HOME-EXIT-INCIDENT-2026-11-22.md` | 155 | 9169 |
| `docs/handoff/INSTALL-CODE-INTERRUPTION-2026-11-28.md` | 315 | 15608 |
| `docs/handoff/INSTALL-CODE-LIVE-PREFLIGHT-2026-11-28.md` | 237 | 13697 |
| `docs/handoff/INSTALL-CODE-LIVE-PREFLIGHT-R2-2026-11-28.md` | 222 | 13234 |
| `docs/handoff/INSTALL-CODE-LIVE-WINDOW-2026-11-28.md` | 188 | 12603 |
| `docs/handoff/INSTALL-CODE-ROLLBACK-2026-11-28.md` | 320 | 15536 |
| `docs/handoff/INSTALL-DAEMON-PAUSE-2026-11-28.md` | 205 | 11878 |
| `docs/handoff/MEDIA-COUNTERS-2026-11-20.md` | 171 | 8767 |
| `docs/handoff/MEDIA-FLOW-2026-11-20.md` | 133 | 9195 |
| `docs/handoff/MEDIA-PROOF-2026-11-20-R2.md` | 596 | 28540 |
| `docs/handoff/MEDIA-PROOF-2026-11-20.md` | 345 | 18811 |
| `docs/handoff/NEXT_STEP.md` | 1263 | 418398 |
| `docs/handoff/NFT-RULES-GATE-2026-11-21.md` | 172 | 8354 |
| `docs/handoff/P0-CI-COVERAGE-EVIDENCE-THINKCENTRE-2026-11-30.md` | 124 | 8328 |
| `docs/handoff/P0-LAN-OUTAGE-BARRIER-2026-11-29.md` | 230 | 12812 |
| `docs/handoff/P0-ROUTING-DIAGNOSTICS-2026-11-29.md` | 202 | 11457 |
| `docs/handoff/P0-ROUTING-FIB-THINKCENTRE-2026-11-30.md` | 94 | 6274 |
| `docs/handoff/P1-ANDROID-SIGNING-2026-11-29.md` | 213 | 13278 |
| `docs/handoff/P1-ANDROID-UPDATE-PREFLIGHT-2026-11-30.md` | 262 | 14715 |
| `docs/handoff/P1-CORE-ATOMIC-UPDATE-2026-11-29.md` | 256 | 14574 |
| `docs/handoff/P1-CORE-BOOT-RECOVERY-2026-11-29.md` | 352 | 18409 |
| `docs/handoff/P1-CORE-RELEASE-INTEGRITY-2026-11-29.md` | 199 | 12443 |
| `docs/handoff/P1-CORE-ROLLBACK-EXCHANGE-2026-11-29.md` | 210 | 12287 |
| `docs/handoff/P1-CORE-UPDATE-DURABILITY-2026-11-29.md` | 402 | 20531 |
| `docs/handoff/P1-CORE-UPDATE-RECOVERY-2026-11-29.md` | 358 | 18249 |
| `docs/handoff/P1-DAEMON-BACKGROUND-STOP-2026-11-29.md` | 183 | 11839 |
| `docs/handoff/P1-DAEMON-CONTRACT-EVIDENCE-2026-11-30.md` | 98 | 7118 |
| `docs/handoff/P1-DAEMON-SHUTDOWN-FAILURES-2026-11-30.md` | 310 | 15808 |
| `docs/handoff/P1-DAEMON-SHUTDOWN-INVOCATION-2026-11-30.md` | 135 | 10601 |
| `docs/handoff/P1-DAEMON-SHUTDOWN-LOGS-2026-11-30.md` | 261 | 13588 |
| `docs/handoff/P1-DAEMON-SHUTDOWN-LOGS-R2-2026-11-30.md` | 268 | 16211 |
| `docs/handoff/P1-DAEMON-SHUTDOWN-TIMING-2026-11-30.md` | 275 | 14618 |
| `docs/handoff/P1-FREEPOOL-SUMMARY-RELOAD-2026-11-29.md` | 183 | 11912 |
| `docs/handoff/P1-PANEL-PRIVATE-NETWORK-2026-11-29.md` | 94 | 9120 |
| `docs/handoff/P1-RELEASE-ARCHIVE-GUI-LIFECYCLE-THINKCENTRE-2026-11-30.md` | 141 | 8958 |
| `docs/handoff/P1-RELEASE-ARTIFACT-PUBLICATION-THINKCENTRE-2026-11-30.md` | 120 | 7903 |
| `docs/handoff/P1-RELEASE-INTEGRATION-2026-11-29.md` | 202 | 11627 |
| `docs/handoff/P1-RELEASE-INTEGRATION-REFRESH-THINKCENTRE-2026-11-30.md` | 177 | 12282 |
| `docs/handoff/P1-RELEASE-REPRODUCIBLE-2026-11-29.md` | 202 | 11873 |
| `docs/handoff/P1-SINGBOX-ATTESTATION-2026-11-29.md` | 181 | 10742 |
| `docs/handoff/P1-SINGBOX-PROVENANCE-CI-2026-11-29.md` | 209 | 12017 |
| `docs/handoff/P1-SINGBOX-PROVENANCE-RETRY-2026-11-29.md` | 254 | 13950 |
| `docs/handoff/P1-THINKCENTRE-QUEUE-TIMER-DIAGNOSTICS-2026-11-30.md` | 63 | 13149 |
| `docs/handoff/P1-THINKCENTRE-QUEUE-TIMER-EVIDENCE-2026-11-30.md` | 25 | 5640 |
| `docs/handoff/P1-UPSTREAM-PINS-2026-11-30.md` | 218 | 12568 |
| `docs/handoff/P1-WATCHDOG-FAILURE-STATUS-2026-11-29.md` | 183 | 11973 |
| `docs/handoff/PANEL-LOGIN-INSTALLED-TRIAL-2026-11-21.md` | 191 | 13947 |
| `docs/handoff/PANEL-ONE-TIME-LOGIN-2026-11-21.md` | 266 | 11892 |
| `docs/handoff/PANEL-QT-RESUME-2026-11-21.md` | 112 | 8224 |
| `docs/handoff/PANEL-READ-HTTP-2026-11-21.md` | 98 | 7136 |
| `docs/handoff/PANEL-READ-INSTALLED-2026-11-21.md` | 116 | 9298 |
| `docs/handoff/PANEL-READ-IPC-2026-11-21.md` | 216 | 10623 |
| `docs/handoff/PANEL-READ-PARALLEL-2026-11-21.md` | 93 | 6715 |
| `docs/handoff/PANEL-READ-SANDBOX-2026-11-21.md` | 100 | 7063 |
| `docs/handoff/PANEL-READ-SERVICE-2026-11-21.md` | 112 | 8645 |
| `docs/handoff/PANEL-READ-SESSION-2026-11-21.md` | 102 | 7755 |
| `docs/handoff/PANEL-READ-SUMMARY-2026-11-21.md` | 98 | 7113 |
| `docs/handoff/PANEL-WEB-RESUME-2026-11-21.md` | 137 | 7665 |
| `docs/handoff/PANEL-WEB-RETRY-2026-11-21.md` | 153 | 8310 |
| `docs/handoff/PIN-AUDIT-INSTALL-2026-11-22.md` | 123 | 7807 |
| `docs/handoff/PLAYBACK-2026-11-20.md` | 442 | 25258 |
| `docs/handoff/PLAYBACK-METRICS-AND-MARKS-2026-11-21.md` | 224 | 11118 |
| `docs/handoff/PROTON-UI-FOLLOWUP-2026-11-26.md` | 69 | 9080 |
| `docs/handoff/PROTON-UI-MANIFEST-2026-11-26.md` | 67 | 8257 |
| `docs/handoff/PROTON-UI-SERVER-CHANGE-2026-11-26.md` | 56 | 7264 |
| `docs/handoff/RELEASE-SYSTEM-ACCEPTANCE-2026-11-26.md` | 87 | 7330 |
| `docs/handoff/RELEASE-SYSTEM-NEWER-CORES-2026-11-26.md` | 96 | 8620 |
| `docs/handoff/RELEASE-SYSTEM-SINGBOX-LAN-2026-11-26.md` | 98 | 8567 |
| `docs/handoff/SELECTIVE-DAILY-2026-11-20.md` | 227 | 48824 |
| `docs/handoff/SELECTIVE-DIRECT-PREFLIGHT-2026-11-21.md` | 261 | 14394 |
| `docs/handoff/SELECTIVE-REPLAY-VPN-RANGE-2026-11-21.md` | 210 | 11148 |
| `docs/handoff/SELECTIVE-ROUTE-STATUS-2026-11-21.md` | 218 | 14342 |
| `docs/handoff/SELECTIVE-VPN-CONTROL.md` | 201 | 11034 |
| `docs/handoff/SELECTIVE-VPN-PLAYBACK-900-2026-11-21.md` | 187 | 9425 |
| `docs/handoff/SELECTIVE-VPN-PROFILE-2026-11-21.md` | 164 | 8419 |
| `docs/handoff/SELECTIVE-VPN-SEEK-300-2026-11-21.md` | 130 | 10013 |
| `docs/handoff/SINGBOX-BRIDGE-ADMISSION-2026-11-28.md` | 159 | 10560 |
| `docs/handoff/SINGBOX-BRIDGE-CANDIDATES-2026-11-28.md` | 220 | 14208 |
| `docs/handoff/SINGBOX-BRIDGE-HANDLER-STABILITY-2026-11-28.md` | 157 | 11485 |
| `docs/handoff/SINGBOX-BRIDGE-HTTPS-2026-11-28.md` | 174 | 10994 |
| `docs/handoff/SINGBOX-BRIDGE-HTTPS-ISOLATED-2026-11-28.md` | 148 | 9962 |
| `docs/handoff/SINGBOX-BRIDGE-WINDOW-2026-11-28.md` | 396 | 21243 |
| `docs/handoff/SINGBOX-CHECKED-RUN-2026-11-27.md` | 267 | 14207 |
| `docs/handoff/SINGBOX-DRAIN-DEADLINE-STATUS-2026-11-27.md` | 161 | 10974 |
| `docs/handoff/SINGBOX-DRAIN-DIAGNOSTICS-2026-11-27.md` | 196 | 12168 |
| `docs/handoff/SINGBOX-FULL-DRAIN-2026-11-27.md` | 142 | 11299 |
| `docs/handoff/SINGBOX-REAL-API-HANDOFF-2026-11-27.md` | 142 | 10355 |
| `docs/handoff/SINGBOX-ROTATION-PREVIEW-2026-11-28.md` | 157 | 9695 |
| `docs/handoff/SINGBOX-SYSTEMD-AUTORESTART-2026-11-28.md` | 150 | 10339 |
| `docs/handoff/SINGBOX-SYSTEMD-HANDOFF-2026-11-28.md` | 165 | 12374 |
| `docs/handoff/SINGBOX-SYSTEMD-HANDOFF-R2-2026-11-28.md` | 141 | 10484 |
| `docs/handoff/SINGBOX-SYSTEMD-HANDOFF-R3-2026-11-28.md` | 142 | 10172 |
| `docs/handoff/SINGBOX-SYSTEMD-IDENTITY-2026-11-28.md` | 154 | 10573 |
| `docs/handoff/STANDALONE-CDN-COMPARISON-2026-11-24.md` | 121 | 8912 |
| `docs/handoff/STANDALONE-CDN-TLS-2026-11-24.md` | 113 | 8015 |
| `docs/handoff/STANDALONE-MANAGED-LIVE-2026-11-23.md` | 133 | 8832 |
| `docs/handoff/STANDALONE-MANAGED-RETURN-2026-11-23.md` | 202 | 10275 |
| `docs/handoff/STANDALONE-PENDING-RESUME-2026-11-24.md` | 103 | 6494 |
| `docs/handoff/T04-CDN-DIRECT-RETRY-2026-11-25.md` | 136 | 6705 |
| `docs/handoff/T04-CDN-EXPIRY-2026-11-24.md` | 150 | 8705 |
| `docs/handoff/T04-CDN-PAIR-2026-11-24.md` | 143 | 8344 |
| `docs/handoff/T04-CDN-RANGE-STATUS-2026-11-24.md` | 157 | 8336 |
| `docs/handoff/T04-CDN-RELOAD-XRAY-2026-11-24.md` | 158 | 8309 |
| `docs/handoff/T04-CDN-STANDALONE-EXIT-2026-11-25.md` | 151 | 7105 |
| `docs/handoff/T04-CDN-TCP-2026-11-24.md` | 204 | 10213 |
| `docs/handoff/T04-CDN-TCP-QUEUE-2026-11-25.md` | 140 | 7189 |
| `docs/handoff/T04-CDN-TCP-TIMING-2026-11-25.md` | 190 | 8362 |
| `docs/handoff/T04-EXACT-CDN-RANGE-2026-11-24.md` | 150 | 8004 |
| `docs/handoff/T04-KERNEL-CDN-GATE-2026-11-24.md` | 164 | 9189 |
| `docs/handoff/T04-SELECTIVE-YOUTUBE.md` | 221 | 14586 |
| `docs/handoff/T04-STANDALONE-RESUME-FLAG-2026-11-25.md` | 134 | 6419 |
| `docs/handoff/T04-T12-LIVE-MEDIA-PAIR-2026-11-27.md` | 160 | 19788 |
| `docs/handoff/T04-TCP-CONNECT-PHASE-2026-11-25.md` | 209 | 8894 |
| `docs/handoff/T04-TCP-INFO-COVERAGE-2026-11-25.md` | 216 | 9108 |
| `docs/handoff/T04-XRAY-ACCESS-2026-11-24.md` | 190 | 9544 |
| `docs/handoff/T04-YOUTUBE-TRANSPORT.md` | 192 | 13230 |
| `docs/handoff/T05-REPLIES-AUTOTTL.md` | 132 | 11489 |
| `docs/handoff/T05-SYNACK.md` | 213 | 14099 |
| `docs/handoff/T06-H05.md` | 129 | 10668 |
| `docs/handoff/T06-PREFLIGHT.md` | 140 | 10677 |
| `docs/handoff/T07-SHADOW.md` | 178 | 13518 |
| `docs/handoff/T07-T08-CACHE.md` | 226 | 15056 |
| `docs/handoff/T08-CACHE-CONTROL-2026-11-24.md` | 168 | 8536 |
| `docs/handoff/T08-EVENT-SOCKET.md` | 267 | 13108 |
| `docs/handoff/T08-WORKER-EVENTS.md` | 144 | 10939 |
| `docs/handoff/T09-CDN-REPLAY.md` | 183 | 11638 |
| `docs/handoff/T09-LIVE-WORKER-TIMING-2026-11-23.md` | 151 | 10642 |
| `docs/handoff/T09-MATRIX-RANGE-2026-11-24.md` | 173 | 8927 |
| `docs/handoff/T09-MATRIX-REPLAY-2026-11-23.md` | 181 | 9832 |
| `docs/handoff/T09-MATRIX-TIMING-2026-11-23.md` | 171 | 8703 |
| `docs/handoff/T09-TOURNAMENT.md` | 204 | 14680 |
| `docs/handoff/T09-WORKER-START-2026-11-23.md` | 183 | 9237 |
| `docs/handoff/T10-FLOWSEAL-IMPORT.md` | 178 | 12680 |
| `docs/handoff/T10-FLOWSEAL-LIVE.md` | 241 | 15090 |
| `docs/handoff/T11-ZAPRET-MANAGER-SOURCES.md` | 25 | 2064 |
| `docs/handoff/T11-ZAPRET-MANAGER-UI.md` | 150 | 17288 |
| `docs/handoff/T11-ZAPRET2-MANAGEMENT-R2.md` | 343 | 25563 |
| `docs/handoff/T11-ZAPRET2-MANAGEMENT.md` | 133 | 13568 |
| `docs/handoff/T11-ZAPRET2-SELECTIVE-R3.md` | 234 | 16222 |
| `docs/handoff/T11-ZAPRET2-WEB-ACCEPTANCE.md` | 120 | 8515 |
| `docs/handoff/T12-LAN-HTTPS-2026-11-25.md` | 212 | 10514 |
| `docs/handoff/T12-LAN-HTTPS-R2-2026-11-26.md` | 179 | 11420 |
| `docs/handoff/T12-LAN-KERNEL-2026-11-25.md` | 165 | 8680 |
| `docs/handoff/T12-LAN-SINGBOX-2026-11-25.md` | 180 | 9673 |
| `docs/handoff/T12-MONITOR-ACCOUNTING-2026-11-25.md` | 177 | 9619 |
| `docs/handoff/T12-MONITOR-CDN-EXPIRY-2026-11-25.md` | 181 | 9165 |
| `docs/handoff/T12-MONITOR-POLICY-2026-11-25.md` | 177 | 8452 |
| `docs/handoff/T12-MONITOR-RECOVERY-2026-11-25.md` | 192 | 9550 |
| `docs/handoff/T12-QUEUE-DELIVERY-RATE-2026-11-25.md` | 143 | 7003 |
| `docs/handoff/T12-QUEUE-MONITOR-2026-11-25.md` | 174 | 8487 |
| `docs/handoff/T12-QUEUE-NETLINK-2026-11-25.md` | 146 | 7059 |
| `docs/handoff/T12-SELECTIVE-BUDGET.md` | 293 | 20506 |
| `docs/handoff/T12-SELECTIVE-CDN-RETRY.md` | 255 | 18980 |
| `docs/handoff/T12-SELECTIVE-DAY-2026-11-25.md` | 208 | 10230 |
| `docs/handoff/T12-SELECTIVE-MEDIA-PAIRS.md` | 175 | 11498 |
| `docs/handoff/T12-SELECTIVE-PROBE-WATCH.md` | 232 | 16415 |
| `docs/handoff/T12-SELECTIVE-RECHECK.md` | 215 | 13753 |
| `docs/handoff/T12-SELECTIVE-ROUTE-EVIDENCE.md` | 207 | 14014 |
| `docs/handoff/T12-SELECTIVE-TCP-EVIDENCE.md` | 204 | 14482 |
| `docs/handoff/T12-SELECTIVE-TLS-PAIR.md` | 245 | 14815 |
| `docs/handoff/T12-SELECTIVE-TLS.md` | 204 | 12757 |
| `docs/handoff/T12-SELECTIVE-WAN-CONTROL.md` | 194 | 12623 |
| `docs/handoff/T12-SINGBOX-DIAG-2026-11-25.md` | 178 | 8639 |
| `docs/handoff/T12-UTC-RECOVERY-2026-11-25.md` | 185 | 8915 |
| `docs/handoff/T12-VPN-CONTROL-2026-11-25.md` | 159 | 8925 |
| `docs/handoff/T12-VPN-ROUTE-2026-11-25.md` | 155 | 7834 |
| `docs/handoff/TCP-CLOSE-AB-2026-11-19.md` | 193 | 17548 |
| `docs/handoff/THINKCENTRE-DAEMON-LIVE-RELEASE-PREFLIGHT-2026-11-30.md` | 88 | 8038 |
| `docs/handoff/THINKCENTRE-DAEMON-LIVE-SHUTDOWN-2026-11-30.md` | 41 | 7568 |
| `docs/handoff/THINKCENTRE-DAEMON-POST-INSTALL-AUDIT-2026-11-30.md` | 173 | 11810 |
| `docs/handoff/THINKCENTRE-QUEUE-JOURNAL-AFTER-MANAGER-RESTART-2026-11-30.md` | 17 | 3739 |
| `docs/handoff/THINKCENTRE-QUEUE-JOURNAL-READY-2026-11-30.md` | 19 | 3927 |
| `docs/handoff/THINKCENTRE-QUEUE-JOURNAL-SYSTEMD-2026-11-30.md` | 25 | 4475 |
| `docs/handoff/THINKCENTRE-QUEUE-PLAN-V1-2026-11-30.md` | 41 | 8145 |
| `docs/handoff/THINKCENTRE-STATE-DB-LIVE-AUDIT-2026-11-30.md` | 110 | 8640 |
| `docs/handoff/THINKCENTRE-STATE-DB-REPORT-RECONCILIATION-2026-11-30.md` | 20 | 3956 |
| `docs/handoff/UNIT-CI-UBUNTU2404-2026-11-29.md` | 183 | 11582 |
| `docs/handoff/UNIT-CI-UBUNTU2404-R2-2026-11-29.md` | 183 | 11857 |
| `docs/handoff/WATCHDOG-CONNCHECK-ISOLATION-2026-11-27.md` | 282 | 14197 |
| `docs/handoff/WATCHDOG-FIB-BASELINE-2026-11-22.md` | 189 | 11501 |
| `docs/handoff/WATCHDOG-ROTATION-COMMIT-2026-11-27.md` | 213 | 11554 |
| `docs/handoff/WATCHDOG-SCAN-DEADLINE-2026-11-23.md` | 250 | 15300 |
| `docs/handoff/WATCHDOG-WAKE-INSTALL-2026-11-22.md` | 226 | 14062 |
| `docs/handoff/WATCHDOG-WAN-DNS-2026-11-22.md` | 241 | 15097 |
| `docs/handoff/WORKER-FAULT-DIAGNOSTICS-2026-11-23.md` | 186 | 9869 |
| `docs/handoff/WORKER-QUEUE-DIAGNOSTICS-2026-11-23.md` | 159 | 8291 |
| `docs/handoff/WORKER-QUEUE-PANEL-2026-11-23.md` | 178 | 9521 |
| `docs/handoff/XRAY-API-ROLLBACK-2026-11-27.md` | 161 | 11715 |
| `docs/handoff/XRAY-APPLY-RECOVERY-2026-11-27.md` | 156 | 11202 |
| `docs/handoff/XRAY-CONFIG-WRITES-2026-11-20.md` | 317 | 18354 |
| `docs/handoff/YOUTUBE-TELEMETRY.md` | 262 | 20937 |
| `docs/handoff/flash-pair/FLASH-A.md` | 28 | 2277 |
| `docs/handoff/flash-pair/FLASH-B.md` | 28 | 2277 |
| `docs/handoff/flash-pair/PROTOCOL.md` | 61 | 10594 |
| `docs/handoff/flash-pair/ROUND-2-A.md` | 30 | 2842 |
| `docs/handoff/flash-pair/ROUND-2-B.md` | 30 | 2806 |
| `docs/handoff/flash-pair/SCORECARD.md` | 29 | 7925 |
| `docs/handoff/flash-pair/ranges.py` | 66 | 2567 |
| `docs/handoff/flash-pair/run.sh` | 129 | 5664 |
| `docs/helpers/acceptance_playback_check.py` | 141 | 6859 |
| `docs/helpers/acceptance_test_gate.py` | 132 | 5580 |
| `docs/helpers/align_main.py` | 239 | 9378 |
| `docs/helpers/android_subs_check.py` | 244 | 9334 |
| `docs/helpers/arm64_core_smoke.py` | 143 | 6341 |
| `docs/helpers/audit_fixes_check.py` | 265 | 12140 |
| `docs/helpers/audit_host_observe.py` | 367 | 18415 |
| `docs/helpers/audit_kernel_lab.py` | 664 | 31814 |
| `docs/helpers/background_build.py` | 648 | 30819 |
| `docs/helpers/bridge_any_check.py` | 227 | 9808 |
| `docs/helpers/bridge_order_check.py` | 261 | 12197 |
| `docs/helpers/bridges_cause_check.py` | 296 | 15279 |
| `docs/helpers/cdn_gate_check.py` | 92 | 3166 |
| `docs/helpers/cdn_queue_observation.py` | 92 | 4289 |
| `docs/helpers/cdn_reload_xray_check.py` | 152 | 6312 |
| `docs/helpers/cdn_tcp_observation.py` | 194 | 7528 |
| `docs/helpers/conncheck_generations_check.py` | 94 | 4085 |
| `docs/helpers/core_boot_native_vm.py` | 197 | 8341 |
| `docs/helpers/cpu_snapshot.py` | 230 | 10183 |
| `docs/helpers/desync_batch1_install.py` | 450 | 21305 |
| `docs/helpers/desync_lab_capture.py` | 67 | 2660 |
| `docs/helpers/desync_playback_observation.py` | 169 | 7804 |
| `docs/helpers/desync_t05_ttl.lua` | 15 | 682 |
| `docs/helpers/desync_t05_ttl_lab.sh` | 254 | 8005 |
| `docs/helpers/diag_limit_check.py` | 304 | 13941 |
| `docs/helpers/early_media_pause_check.py` | 145 | 5836 |
| `docs/helpers/fetch_memory_baseline.py` | 151 | 5556 |
| `docs/helpers/flowseal-translation.json` | 3640 | 147514 |
| `docs/helpers/flowseal-youtube-source.json` | 13779 | 309601 |
| `docs/helpers/flowseal_lab.py` | 10707 | 219757 |
| `docs/helpers/flowseal_policy_check.py` | 136 | 6334 |
| `docs/helpers/flowseal_policy_match.py` | 176 | 6973 |
| `docs/helpers/flowseal_policy_trial.sh` | 93 | 3544 |
| `docs/helpers/flowseal_reload_check.py` | 274 | 10460 |
| `docs/helpers/flowseal_ui_firefox.py` | 148 | 6105 |
| `docs/helpers/flowseal_ui_trial.sh` | 95 | 3488 |
| `docs/helpers/fq_codel_default_capture.py` | 93 | 3713 |
| `docs/helpers/fq_codel_guarded_rollback.py` | 112 | 4553 |
| `docs/helpers/fq_codel_restore.py` | 155 | 6354 |
| `docs/helpers/freepool_diary_fixture.py` | 72 | 2703 |
| `docs/helpers/freepool_lifecycle.py` | 469 | 19825 |
| `docs/helpers/freepool_r50_phase_sample.py` | 395 | 17560 |
| `docs/helpers/g1_c06_check.py` | 249 | 10784 |
| `docs/helpers/guard_recovery_check.py` | 225 | 8725 |
| `docs/helpers/gui_catalog_install.py` | 207 | 8091 |
| `docs/helpers/gui_dashboard_demo.py` | 100 | 3822 |
| `docs/helpers/gui_dashboard_prefix.py` | 121 | 5295 |
| `docs/helpers/gui_dashboard_session.py` | 325 | 12480 |
| `docs/helpers/gui_devices_check.py` | 78 | 3036 |
| `docs/helpers/gui_home_install.py` | 115 | 4801 |
| `docs/helpers/gui_launch_check.py` | 250 | 10604 |
| `docs/helpers/gui_map_switch.py` | 292 | 11468 |
| `docs/helpers/gui_map_visibility.py` | 125 | 4636 |
| `docs/helpers/gui_pin_installed.py` | 53 | 1885 |
| `docs/helpers/happ_preset_check.py` | 245 | 11088 |
| `docs/helpers/headless_playback.py` | 444 | 21233 |
| `docs/helpers/hold_bootstrap_check.py` | 232 | 9231 |
| `docs/helpers/home_exit_check.py` | 211 | 9148 |
| `docs/helpers/install_code_live.py` | 277 | 11481 |
| `docs/helpers/install_code_readiness.py` | 210 | 8186 |
| `docs/helpers/install_code_recovery_systemd.py` | 138 | 5941 |
| `docs/helpers/install_code_reset_vm.py` | 127 | 5369 |
| `docs/helpers/install_code_runtime.py` | 379 | 17244 |
| `docs/helpers/lan_https_sample.py` | 41 | 1664 |
| `docs/helpers/leak_cause_check.py` | 206 | 9075 |
| `docs/helpers/m1_hysteria2_gro_vm.py` | 160 | 6868 |
| `docs/helpers/m1_udp_gro_vm.py` | 188 | 7484 |
| `docs/helpers/m3_xray_transport_vm.py` | 241 | 10413 |
| `docs/helpers/m4a_cake_bench.py` | 236 | 10309 |
| `docs/helpers/m4a_cake_compare.py` | 150 | 5600 |
| `docs/helpers/m4a_quic_vm.py` | 147 | 5671 |
| `docs/helpers/m4a_sqm_session.py` | 60 | 2346 |
| `docs/helpers/m4a_wan_trial.py` | 178 | 6964 |
| `docs/helpers/make_flowseal.py` | 663 | 30005 |
| `docs/helpers/native_nft_preflight_vm.py` | 106 | 4439 |
| `docs/helpers/nfq_http_fixture.py` | 103 | 3248 |
| `docs/helpers/nfq_lab.py` | 175 | 7433 |
| `docs/helpers/nfq_video_trace.py` | 80 | 2908 |
| `docs/helpers/nft_rules_fixture.py` | 58 | 2069 |
| `docs/helpers/noble_browser_image.py` | 82 | 3598 |
| `docs/helpers/noble_final_native_inventory.py` | 23 | 1028 |
| `docs/helpers/noble_image_cache.py` | 64 | 2484 |
| `docs/helpers/noble_platform_inventory.py` | 13 | 364 |
| `docs/helpers/noble_qt_environment.sh` | 34 | 1199 |
| `docs/helpers/noble_qt_image.py` | 90 | 4019 |
| `docs/helpers/noble_stand_cleanup.py` | 79 | 3296 |
| `docs/helpers/noble_vm_baseline.sh` | 200 | 6914 |
| `docs/helpers/noble_vm_shutdown.py` | 67 | 2213 |
| `docs/helpers/noble_xray_inventory.py` | 134 | 5962 |
| `docs/helpers/panel_installed_check.py` | 156 | 6771 |
| `docs/helpers/panel_installed_trial.py` | 256 | 10059 |
| `docs/helpers/panel_ipc_lab.py` | 533 | 24440 |
| `docs/helpers/panel_qt_resume.py` | 76 | 2575 |
| `docs/helpers/panel_service_lab.py` | 188 | 8112 |
| `docs/helpers/panel_sqlite_profile.py` | 415 | 17931 |
| `docs/helpers/panel_web_resume.py` | 162 | 6426 |
| `docs/helpers/panel_web_retry_firefox.py` | 220 | 8618 |
| `docs/helpers/path_choice_check.py` | 223 | 9832 |
| `docs/helpers/playback_extension/capture.js` | 28 | 920 |
| `docs/helpers/playback_extension/manifest.json` | 10 | 229 |
| `docs/helpers/playback_extension/popup.html` | 14 | 494 |
| `docs/helpers/playback_extension/popup.js` | 43 | 1807 |
| `docs/helpers/playback_netlog.py` | 89 | 3866 |
| `docs/helpers/playback_trial.py` | 121 | 6079 |
| `docs/helpers/profile_memory_check.py` | 300 | 14762 |
| `docs/helpers/proton_code_backup.py` | 110 | 4607 |
| `docs/helpers/proton_code_live.py` | 272 | 12067 |
| `docs/helpers/proton_code_rehearsal.py` | 160 | 6195 |
| `docs/helpers/proton_installed_check.py` | 137 | 5094 |
| `docs/helpers/proton_tray_session.py` | 106 | 3951 |
| `docs/helpers/r20_metrics_socket_vm.py` | 158 | 6189 |
| `docs/helpers/reality_pin_check.py` | 246 | 11688 |
| `docs/helpers/release_archive_asset_session.py` | 85 | 3511 |
| `docs/helpers/release_archive_gui.py` | 361 | 19063 |
| `docs/helpers/release_archive_rollback.py` | 171 | 7487 |
| `docs/helpers/release_archive_web.py` | 143 | 6400 |
| `docs/helpers/release_archive_window_readiness.py` | 385 | 17413 |
| `docs/helpers/release_ci_summary.py` | 107 | 4368 |
| `docs/helpers/release_integration_preflight.py` | 128 | 5266 |
| `docs/helpers/rotation_journal.py` | 278 | 13289 |
| `docs/helpers/routing_fib_acceptance.py` | 80 | 2828 |
| `docs/helpers/run_gui_map_refresh.sh` | 199 | 6686 |
| `docs/helpers/run_panel_installed_trial.sh` | 267 | 8986 |
| `docs/helpers/run_panel_read_http_lab.sh` | 147 | 5526 |
| `docs/helpers/run_pin_audit_install.sh` | 379 | 14966 |
| `docs/helpers/scan_body_acceptance.py` | 85 | 3860 |
| `docs/helpers/scan_pacing_check.py` | 213 | 8907 |
| `docs/helpers/selective_admission.py` | 266 | 10810 |
| `docs/helpers/selective_flow_evidence.py` | 167 | 7177 |
| `docs/helpers/selective_https_latency.py` | 551 | 24153 |
| `docs/helpers/selective_media_evidence.py` | 197 | 8392 |
| `docs/helpers/selective_off_release.py` | 22 | 1044 |
| `docs/helpers/selective_probe_watch.py` | 394 | 17185 |
| `docs/helpers/selective_route_status_watch.py` | 115 | 4994 |
| `docs/helpers/selective_tls_egress.py` | 45 | 1920 |
| `docs/helpers/selective_tls_evidence.py` | 75 | 2953 |
| `docs/helpers/selective_tls_queue.py` | 478 | 21923 |
| `docs/helpers/selective_vpn_range.py` | 185 | 8106 |
| `docs/helpers/selective_vpn_seek.sh` | 188 | 6323 |
| `docs/helpers/selective_wan_control.py` | 163 | 7046 |
| `docs/helpers/shutdown_invocation_acceptance.py` | 162 | 6202 |
| `docs/helpers/singbox_generation_check.py` | 302 | 14629 |
| `docs/helpers/singbox_go_inventory.py` | 127 | 5245 |
| `docs/helpers/singbox_handover_observe.py` | 297 | 12689 |
| `docs/helpers/singbox_loopback_handoff.py` | 572 | 27233 |
| `docs/helpers/singbox_systemd_handoff.py` | 360 | 16475 |
| `docs/helpers/slow_channel_check.py` | 206 | 7839 |
| `docs/helpers/speed_off_check.py` | 115 | 5279 |
| `docs/helpers/standalone_cdn_compare.py` | 446 | 20037 |
| `docs/helpers/standalone_exit_evidence.py` | 61 | 2527 |
| `docs/helpers/standalone_return_live.sh` | 428 | 16881 |
| `docs/helpers/standalone_return_preflight.sh` | 103 | 3921 |
| `docs/helpers/standalone_topology.py` | 86 | 3354 |
| `docs/helpers/state_db_live_audit.py` | 108 | 4511 |
| `docs/helpers/sub_expiry_check.py` | 234 | 10710 |
| `docs/helpers/sub_remove_check.py` | 209 | 8867 |
| `docs/helpers/sub_status_check.py` | 225 | 9863 |
| `docs/helpers/t09-worker-start-card.patch` | 24 | 1357 |
| `docs/helpers/t09_live_worker_timing.sh` | 335 | 12539 |
| `docs/helpers/t11_management_install.sh` | 62 | 3142 |
| `docs/helpers/t11_management_restore.sh` | 28 | 836 |
| `docs/helpers/t11_panel_login_check.py` | 186 | 8447 |
| `docs/helpers/t11_panel_login_trial.sh` | 199 | 7566 |
| `docs/helpers/thinkcentre_acceptance_plan.py` | 139 | 6257 |
| `docs/helpers/tspu_audit_check.py` | 172 | 7532 |
| `docs/helpers/udp_path_check.py` | 88 | 3716 |
| `docs/helpers/verify_singbox_attestation.py` | 136 | 6340 |
| `docs/helpers/wan_sqm_snapshot.py` | 133 | 4612 |
| `docs/helpers/watchdog_progress_gate.py` | 125 | 5664 |
| `docs/helpers/wave3_close.py` | 814 | 31537 |
| `docs/helpers/worker_fault_check.py` | 83 | 3841 |
| `docs/helpers/worker_queue_check.py` | 666 | 30816 |
| `docs/helpers/xhttp_fragment_check.py` | 253 | 10424 |
| `docs/helpers/xray_config_writes.py` | 668 | 32442 |
| `docs/helpers/xray_metrics_profile.py` | 244 | 11021 |
| `docs/helpers/xray_restart_sections.py` | 620 | 30425 |
| `docs/helpers/xray_writer_observe.py` | 138 | 4962 |
| `docs/helpers/xray_writer_window.sh` | 79 | 3323 |
| `docs/helpers/youtube_acceptance_check.py` | 69 | 2688 |
| `docs/helpers/youtube_best_check.py` | 300 | 12951 |
| `docs/helpers/youtube_exit_check.py` | 298 | 12420 |
| `docs/helpers/youtube_journal_check.py` | 131 | 7435 |
| `docs/helpers/youtube_media_check.py` | 283 | 11043 |
| `docs/helpers/youtube_refusal_check.py` | 184 | 8084 |
| `docs/helpers/youtube_sign_check.py` | 149 | 7209 |
| `docs/helpers/youtube_telemetry.js` | 71 | 3747 |
| `docs/helpers/youtube_telemetry.py` | 520 | 25416 |
| `docs/helpers/youtube_wan_check.py` | 300 | 13612 |
| `docs/helpers/youtube_watch_check.py` | 300 | 12840 |
| `docs/helpers/zapret2_bundle_check.py` | 88 | 3488 |
| `docs/helpers/zapret2_bundle_evidence.py` | 78 | 2781 |
| `docs/helpers/zapret2_check.py` | 214 | 9803 |
| `docs/plans/CORE-PROVENANCE.md` | 47 | 10268 |
| `docs/plans/MECHANISMS-2026-12-12.md` | 81 | 30995 |
| `docs/plans/MECHANISMS-2026-12-16.md` | 39 | 14327 |
| `docs/plans/RELEASE-INTEGRATION-2026-11-29.md` | 67 | 16679 |
| `docs/plans/ROADMAP.md` | 1430 | 580326 |
| `docs/plans/STATUS-INDEX.md` | 1070 | 487510 |
| `docs/reports/2026-11-15_desync-batch1-r2-windows.md` | 43 | 3913 |
| `docs/reports/2026-11-15_desync-batch1-r2.md` | 88 | 12536 |
| `docs/reports/2026-11-15_desync-batch1-windows.md` | 45 | 3506 |
| `docs/reports/2026-11-15_desync-batch1.md` | 116 | 15141 |
| `docs/reports/2026-11-15_desync-hypotheses-r1.md` | 163 | 17004 |
| `docs/reports/2026-11-15_desync-hypotheses-windows.md` | 55 | 5193 |
| `docs/reports/2026-11-15_desync-t03.md` | 68 | 8462 |
| `docs/reports/2026-11-15_desync-t04.md` | 136 | 13175 |
| `docs/reports/2026-11-15_gui-catalog-map-windows.md` | 53 | 5463 |
| `docs/reports/2026-11-15_gui-catalog-map.md` | 71 | 12023 |
| `docs/reports/2026-11-15_gui-sort-indicators.md` | 84 | 10803 |
| `docs/reports/2026-11-16_desync-selective-vpn-control.md` | 110 | 10382 |
| `docs/reports/2026-11-16_desync-t04-telemetry-compare.md` | 101 | 9108 |
| `docs/reports/2026-11-16_desync-t05-replies-autottl.md` | 121 | 11798 |
| `docs/reports/2026-11-16_desync-t05-synack.md` | 127 | 12068 |
| `docs/reports/2026-11-16_desync-t06-h05.md` | 98 | 10021 |
| `docs/reports/2026-11-16_desync-t06-preflight.md` | 123 | 12264 |
| `docs/reports/2026-11-16_desync-t07-shadow.md` | 96 | 9484 |
| `docs/reports/2026-11-16_desync-t08-cache.md` | 87 | 8732 |
| `docs/reports/2026-11-16_desync-t08-event-socket.md` | 127 | 12916 |
| `docs/reports/2026-11-16_desync-t08-worker-events.md` | 82 | 8363 |
| `docs/reports/2026-11-17_desync-selective-youtube-transport.md` | 119 | 12600 |
| `docs/reports/2026-11-17_desync-selective-youtube.md` | 116 | 12088 |
| `docs/reports/2026-11-17_desync-t09-cdn-replay.md` | 114 | 11381 |
| `docs/reports/2026-11-17_desync-t09-tournament.md` | 131 | 13278 |
| `docs/reports/2026-11-17_desync-t10-flowseal-import.md` | 145 | 14325 |
| `docs/reports/2026-11-17_desync-t10-flowseal-live.md` | 125 | 12598 |
| `docs/reports/2026-11-17_desync-t12-selective-cdn-retry.md` | 27 | 3055 |
| `docs/reports/2026-11-17_desync-t12-selective-recheck.md` | 103 | 9192 |
| `docs/reports/2026-11-17_desync-t12-selective-route-evidence.md` | 106 | 9136 |
| `docs/reports/2026-11-17_desync-t12-selective-tls.md` | 75 | 6943 |
| `docs/reports/2026-11-17_desync-zapret2-management-development.md` | 58 | 5150 |
| `docs/reports/2026-11-17_desync-zapret2-management-r2.md` | 159 | 16371 |
| `docs/reports/2026-11-17_desync-zapret2-management.md` | 58 | 5533 |
| `docs/reports/2026-11-17_desync-zapret2-selective-r3.md` | 94 | 8731 |
| `docs/reports/2026-11-17_desync-zapret2-web.md` | 117 | 11343 |
| `docs/reports/2026-11-18_combined-open-blocks.md` | 51 | 4680 |
| `docs/reports/2026-11-18_desync-t12-selective-cdn-retry-r2.md` | 88 | 8950 |
| `docs/reports/2026-11-18_desync-t12-selective-media-pairs.md` | 82 | 7926 |
| `docs/reports/2026-11-18_desync-t12-selective-probe-watch.md` | 90 | 8971 |
| `docs/reports/2026-11-18_desync-t12-selective-tcp-evidence.md` | 94 | 9256 |
| `docs/reports/2026-11-18_desync-t12-selective-wan-control.md` | 90 | 9647 |
| `docs/reports/2026-11-18_gui-home-proton.md` | 88 | 10633 |
| `docs/reports/2026-11-18_gui-selective-status.md` | 77 | 7825 |
| `docs/reports/2026-11-18_gui-t12-acceptance.md` | 118 | 11282 |
| `docs/reports/2026-11-18_selective-budget.md` | 66 | 7813 |
| `docs/reports/2026-11-19T140219Z_audit-engine-close.md` | 121 | 8321 |
| `docs/reports/2026-11-19T160130Z_tcp-close-ab-r2.md` | 74 | 6006 |
| `docs/reports/2026-11-19T191500Z_tcp-close-ab.md` | 68 | 5064 |
| `docs/reports/2026-11-19_admission-matrix.md` | 127 | 10423 |
| `docs/reports/2026-11-19_audit-recon.md` | 146 | 11325 |
| `docs/reports/2026-11-19_combined-open-blocks.md` | 93 | 12125 |
| `docs/reports/2026-11-20T004500Z_playback-passive.md` | 114 | 10424 |
| `docs/reports/2026-11-20T010300Z_playback-verification.md` | 66 | 5601 |
| `docs/reports/2026-11-20T043221Z_headless-playback.md` | 101 | 7818 |
| `docs/reports/2026-11-20T060738Z_selective-cdn-peer.md` | 122 | 10052 |
| `docs/reports/2026-11-20T092746Z_media-proof-tz-audit.md` | 91 | 9371 |
| `docs/reports/2026-11-20T103848Z_selective-media-proof-r2.md` | 126 | 10603 |
| `docs/reports/2026-11-20T105122Z_selective-counter-replay.md` | 76 | 5691 |
| `docs/reports/2026-11-20T111437Z_selective-flow-evidence.md` | 76 | 5979 |
| `docs/reports/2026-11-20T120641Z_selective-cdn-update.md` | 108 | 9368 |
| `docs/reports/2026-11-20T124752Z_selective-cdn-update-r2.md` | 115 | 9641 |
| `docs/reports/2026-11-20T133210Z_xray-config-writes.md` | 78 | 6188 |
| `docs/reports/2026-11-20T160055Z_xray-config-writes-r2.md` | 89 | 6291 |
| `docs/reports/2026-11-20T181622Z_xray-config-writes-r3.md` | 82 | 6587 |
| `docs/reports/2026-11-20T182412Z_xray-writer-readonly.md` | 64 | 5447 |
| `docs/reports/2026-11-20T224355Z_selective-route-status.md` | 75 | 5650 |
| `docs/reports/2026-11-20T231435Z_selective-route-status-r2.md` | 74 | 5443 |
| `docs/reports/2026-11-20T235343Z_selective-route-status-r3.md` | 81 | 6042 |
| `docs/reports/2026-11-21T003445Z_selective-route-status-r4.md` | 130 | 10729 |
| `docs/reports/2026-11-21T062220Z_selective-direct-preflight.md` | 81 | 6334 |
| `docs/reports/2026-11-21T082230Z_selective-recovery-replay.md` | 105 | 8119 |
| `docs/reports/2026-11-21T092740Z_selective-replay-vpn-range.md` | 117 | 8968 |
| `docs/reports/2026-11-21T095638Z_selective-vpn-profile.md` | 74 | 6048 |
| `docs/reports/2026-11-21T105249Z_selective-vpn-playback-900.md` | 90 | 6962 |
| `docs/reports/2026-11-21T111107Z_selective-vpn-seek-300.md` | 67 | 5145 |
| `docs/reports/2026-11-21T112442Z_selective-vpn-seek-300.md` | 89 | 6144 |
| `docs/reports/2026-11-21T114622Z_playback-metrics-and-marks.md` | 102 | 6949 |
| `docs/reports/2026-11-21T115710Z_nft-rules-gate.md` | 72 | 5218 |
| `docs/reports/2026-11-21T122428Z_panel-one-time-login.md` | 99 | 8070 |
| `docs/reports/2026-11-21T123845Z_panel-login-installed-trial.md` | 75 | 5347 |
| `docs/reports/2026-11-21T130826Z_panel-login-installed-trial.md` | 99 | 6955 |
| `docs/reports/2026-11-21T132112Z_panel-login-installed-trial-r3.md` | 98 | 7504 |
| `docs/reports/2026-11-21T133451Z_panel-login-installed-trial-r4.md` | 87 | 5803 |
| `docs/reports/2026-11-21T135851Z_panel-login-installed-trial-r5.md` | 71 | 5025 |
| `docs/reports/2026-11-21T141753Z_panel-read-ipc.md` | 62 | 4790 |
| `docs/reports/2026-11-21T143147Z_panel-read-http.md` | 73 | 5157 |
| `docs/reports/2026-11-21T145213Z_panel-read-sandbox.md` | 89 | 6626 |
| `docs/reports/2026-11-21T162144Z_panel-read-session.md` | 83 | 6464 |
| `docs/reports/2026-11-21T164610Z_panel-read-service.md` | 113 | 8753 |
| `docs/reports/2026-11-21T170120Z_panel-read-service-r2.md` | 83 | 6932 |
| `docs/reports/2026-11-21T172641Z_panel-read-installed.md` | 75 | 5855 |
| `docs/reports/2026-11-21T173731Z_panel-read-installed-r2.md` | 90 | 8481 |
| `docs/reports/2026-11-21T175259Z_panel-read-summary.md` | 75 | 5471 |
| `docs/reports/2026-11-21T180208Z_panel-read-summary-r2.md` | 86 | 7543 |
| `docs/reports/2026-11-21T182623Z_panel-read-parallel.md` | 75 | 6423 |
| `docs/reports/2026-11-21T193701Z_panel-qt-resume.md` | 84 | 8216 |
| `docs/reports/2026-11-21T200621Z_panel-web-resume.md` | 86 | 7094 |
| `docs/reports/2026-11-21T204722Z_panel-web-resume.md` | 99 | 8343 |
| `docs/reports/2026-11-21T205918Z_panel-web-retry.md` | 69 | 6554 |
| `docs/reports/2026-11-21T211825Z_gui-map-visibility.md` | 83 | 7186 |
| `docs/reports/2026-11-21T215719Z_gui-map-switch.md` | 82 | 6989 |
| `docs/reports/2026-11-21T221346Z_gui-map-switch-r3.md` | 71 | 6573 |
| `docs/reports/2026-11-21T223654Z_gui-map-deploy.md` | 78 | 6561 |
| `docs/reports/2026-11-21T224914Z_gui-map-deploy-r2.md` | 100 | 9107 |
| `docs/reports/2026-11-21T230207Z_gui-server-pin.md` | 90 | 8493 |
| `docs/reports/2026-11-21T234507Z_gui-server-pin-deploy.md` | 101 | 9290 |
| `docs/reports/2026-11-22T115700Z_home-exit-incident.md` | 113 | 11052 |
| `docs/reports/2026-11-22T121135Z_home-exit-incident-r2.md` | 88 | 7248 |
| `docs/reports/2026-11-22T123006Z_pin-audit-install.md` | 68 | 6323 |
| `docs/reports/2026-11-22T125715Z_watchdog-fib-baseline.md` | 106 | 7518 |
| `docs/reports/2026-11-22T132531Z_watchdog-wake-install.md` | 98 | 8246 |
| `docs/reports/2026-11-22T134500Z_watchdog-step-attribution.md` | 77 | 6859 |
| `docs/reports/2026-11-22T145235Z_watchdog-step-attribution-r3.md` | 99 | 8168 |
| `docs/reports/2026-11-22T154911Z_watchdog-scan-budget.md` | 114 | 8940 |
| `docs/reports/2026-11-22T164641Z_watchdog-wan-check.md` | 131 | 10598 |
| `docs/reports/2026-11-22T181135Z_watchdog-scan-slot.md` | 122 | 10644 |
| `docs/reports/2026-11-22T212525Z_watchdog-wan-dns.md` | 110 | 8529 |
| `docs/reports/2026-11-22T221358Z_watchdog-scan-deadline.md` | 119 | 9634 |
| `docs/reports/2026-11-22T223005Z_flowseal-a7-catalog.md` | 77 | 5876 |
| `docs/reports/2026-11-22T224742Z_early-media-pauses.md` | 87 | 6657 |
| `docs/reports/2026-11-22T231433Z_flowseal-list-reload.md` | 64 | 6516 |
| `docs/reports/2026-11-22T232844Z_worker-queue-diagnostics.md` | 70 | 5418 |
| `docs/reports/2026-11-22T235429Z_worker-queue-panel.md` | 79 | 7100 |
| `docs/reports/2026-11-23T000601Z_worker-fault-diagnostics.md` | 88 | 6833 |
| `docs/reports/2026-11-23T001918Z_t09-matrix-replay.md` | 113 | 8434 |
| `docs/reports/2026-11-23T002922Z_t09-matrix-timing.md` | 91 | 6571 |
| `docs/reports/2026-11-23T061345Z_worker-startup.md` | 88 | 7572 |
| `docs/reports/2026-11-23T063407Z_t09-live-worker-timing.md` | 76 | 6457 |
| `docs/reports/2026-11-23T110026Z_t09-live-worker-timing.md` | 216 | 21200 |
| `docs/reports/2026-11-23T115805Z_standalone-managed-return.md` | 107 | 8165 |
| `docs/reports/2026-11-23T124447Z_standalone-managed-return.md` | 101 | 8758 |
| `docs/reports/2026-11-24T115803Z_standalone-managed-live.md` | 104 | 9668 |
| `docs/reports/2026-11-24T120015Z_standalone-managed-live.md` | 51 | 4502 |
| `docs/reports/2026-11-24T162825Z_standalone-pending-resume.md` | 89 | 7421 |
| `docs/reports/2026-11-24T170246Z_standalone-cdn-comparison.md` | 107 | 8067 |
| `docs/reports/2026-11-24T172518Z_standalone-cdn-tls.md` | 95 | 7000 |
| `docs/reports/2026-11-24T174429Z_flowseal-policy-scope.md` | 62 | 5011 |
| `docs/reports/2026-11-24T180802Z_flowseal-tls-match.md` | 111 | 8878 |
| `docs/reports/2026-11-24T183129Z_flowseal-ui.md` | 116 | 9869 |
| `docs/reports/2026-11-24T185617Z_t08-cache-control.md` | 92 | 7212 |
| `docs/reports/2026-11-24T191234Z_t04-cdn-expiry.md` | 92 | 7586 |
| `docs/reports/2026-11-24T192639Z_t04-cdn-kernel-gate.md` | 89 | 7726 |
| `docs/reports/2026-11-24T194402Z_t04-cdn-reload-xray.md` | 104 | 8865 |
| `docs/reports/2026-11-24T195604Z_t04-xray-access.md` | 88 | 6981 |
| `docs/reports/2026-11-24T201221Z_t04-cdn-pair.md` | 93 | 7513 |
| `docs/reports/2026-11-24T202842Z_t04-cdn-tcp.md` | 105 | 7693 |
| `docs/reports/2026-11-24T204150Z_t04-exact-cdn-range.md` | 78 | 6288 |
| `docs/reports/2026-11-24T205348Z_t04-cdn-range-status.md` | 82 | 7106 |
| `docs/reports/2026-11-24T210643Z_t09-matrix-range.md` | 81 | 6990 |
| `docs/reports/2026-11-24T212113Z_t12-monitor-accounting.md` | 94 | 8156 |
| `docs/reports/2026-11-24T212942Z_t12-monitor-cdn-expiry.md` | 76 | 6125 |
| `docs/reports/2026-11-24T214447Z_t12-vpn-control.md` | 83 | 6329 |
| `docs/reports/2026-11-24T215502Z_t12-vpn-route.md` | 73 | 5648 |
| `docs/reports/2026-11-24T220450Z_t12-lan-https.md` | 61 | 4943 |
| `docs/reports/2026-11-24T221550Z_t12-lan-kernel.md` | 83 | 7029 |
| `docs/reports/2026-11-24T225151Z_t12-lan-kernel-r2.md` | 71 | 5388 |
| `docs/reports/2026-11-24T233700Z_t12-lan-singbox.md` | 96 | 7666 |
| `docs/reports/2026-11-25T001317Z_t12-lan-singbox-r2.md` | 89 | 6717 |
| `docs/reports/2026-11-25T005145Z_t12-lan-singbox-r3.md` | 77 | 5169 |
| `docs/reports/2026-11-25T013151Z_t12-singbox-diag.md` | 79 | 5741 |
| `docs/reports/2026-11-25T021333Z_t12-monitor-recovery.md` | 74 | 6122 |
| `docs/reports/2026-11-25T031222Z_t12-utc-recovery.md` | 75 | 5845 |
| `docs/reports/2026-11-25T035208Z_t12-monitor-policy.md` | 78 | 6018 |
| `docs/reports/2026-11-25T043645Z_t12-selective-day.md` | 88 | 6532 |
| `docs/reports/2026-11-25T044745Z_t12-queue-monitor.md` | 80 | 7362 |
| `docs/reports/2026-11-25T051744Z_t12-queue-netlink.md` | 78 | 6835 |
| `docs/reports/2026-11-25T052552Z_t12-queue-delivery-rate.md` | 75 | 6709 |
| `docs/reports/2026-11-25T063139Z_t04-cdn-tcp-timing.md` | 77 | 6870 |
| `docs/reports/2026-11-25T081338Z_t04-cdn-tcp-queue.md` | 103 | 8921 |
| `docs/reports/2026-11-25T092146Z_t04-cdn-standalone-exit.md` | 110 | 8891 |
| `docs/reports/2026-11-25T110618Z_t04-standalone-resume-flag.md` | 69 | 5408 |
| `docs/reports/2026-11-25T112725Z_t04-cdn-direct-retry.md` | 80 | 6464 |
| `docs/reports/2026-11-25T115428Z_t04-tcp-info-coverage.md` | 91 | 7303 |
| `docs/reports/2026-11-25T171831Z_t04-tcp-connect-phase.md` | 86 | 6882 |
| `docs/reports/2026-11-26T052503Z_flowseal-policy-scope.md` | 69 | 6560 |
| `docs/reports/2026-11-26T052638Z_flowseal-policy-scope.md` | 69 | 6560 |
| `docs/reports/2026-11-27_flash-pair-final-review.md` | 20 | 5812 |
| `docs/reports/2026-11-27_flash-pair-r1-review.md` | 22 | 6285 |
| `docs/reports/TEMPLATE_desync-batch1.md` | 47 | 2000 |
| `docs/reports/TEMPLATE_desync-hypotheses.md` | 68 | 4635 |
| `docs/reports/TEMPLATE_gui-catalog-map.md` | 36 | 2105 |
| `packaging/README.md` | 97 | 9995 |
| `packaging/build_release.py` | 292 | 13647 |
| `packaging/install.sh` | 10 | 448 |
| `packaging/panel-read-hardening.conf` | 22 | 677 |
| `packaging/release-files.txt` | 209 | 5196 |
| `packaging/verify_release.py` | 73 | 3826 |
| `packaging/xgw-core-recover@.service` | 21 | 1016 |
| `packaging/xgw-core.service` | 28 | 1745 |
| `packaging/xgw-dhcp.service` | 52 | 2859 |
| `packaging/xgw-fp@.service` | 55 | 3058 |
| `packaging/xgw-net.service` | 57 | 2890 |
| `packaging/xgw-panel-read.service` | 33 | 995 |
| `packaging/xgw-panel-read.socket` | 10 | 207 |
| `packaging/xgw-singbox.service` | 53 | 2923 |
| `packaging/xgw-xray.service` | 59 | 3424 |
| `packaging/xgw.service` | 60 | 3801 |
| `pyproject.toml` | 50 | 1771 |
| `src/xgw/__init__.py` | 3 | 145 |
| `src/xgw/__main__.py` | 4 | 79 |
| `src/xgw/actions.py` | 601 | 32266 |
| `src/xgw/apply/__init__.py` | 1 | 89 |
| `src/xgw/apply/applier.py` | 407 | 20484 |
| `src/xgw/apply/rotation.py` | 219 | 11629 |
| `src/xgw/apply/singbox.py` | 320 | 14181 |
| `src/xgw/apply/singbox_generation.py` | 604 | 32469 |
| `src/xgw/apply/singbox_probe.py` | 197 | 8917 |
| `src/xgw/apply/singbox_process.py` | 312 | 13086 |
| `src/xgw/cli.py` | 1738 | 89445 |
| `src/xgw/config.py` | 1599 | 88313 |
| `src/xgw/cores.py` | 1364 | 65159 |
| `src/xgw/cost.py` | 127 | 6833 |
| `src/xgw/daemon.py` | 8402 | 516077 |
| `src/xgw/desktop.py` | 134 | 6397 |
| `src/xgw/desync/__init__.py` | 1 | 79 |
| `src/xgw/desync/cache.py` | 259 | 11688 |
| `src/xgw/desync/client.py` | 562 | 27071 |
| `src/xgw/desync/event_socket.py` | 283 | 11385 |
| `src/xgw/desync/experiment.py` | 416 | 19351 |
| `src/xgw/desync/flowseal.py` | 233 | 9970 |
| `src/xgw/desync/h05.py` | 54 | 2214 |
| `src/xgw/desync/jobs.py` | 364 | 18862 |
| `src/xgw/desync/lan_control.py` | 118 | 5192 |
| `src/xgw/desync/monitor_budget.py` | 83 | 3853 |
| `src/xgw/desync/monitor_expiry.py` | 59 | 2634 |
| `src/xgw/desync/monitor_policy.py` | 63 | 2769 |
| `src/xgw/desync/monitor_probes.py` | 106 | 4574 |
| `src/xgw/desync/monitor_queue.py` | 113 | 5688 |
| `src/xgw/desync/monitor_recovery.py` | 65 | 2978 |
| `src/xgw/desync/preflight.py` | 130 | 5468 |
| `src/xgw/desync/route_evidence.py` | 228 | 9457 |
| `src/xgw/desync/schema.py` | 281 | 13164 |
| `src/xgw/desync/shadow.py` | 190 | 7461 |
| `src/xgw/desync/tournament.py` | 215 | 9321 |
| `src/xgw/desync/vpn_access.py` | 104 | 4414 |
| `src/xgw/desync/vpn_control.py` | 201 | 8706 |
| `src/xgw/desync/worker.py` | 391 | 16913 |
| `src/xgw/diag.py` | 1855 | 106312 |
| `src/xgw/engine.py` | 1422 | 72908 |
| `src/xgw/fetch.py` | 1127 | 53897 |
| `src/xgw/freepool/__init__.py` | 19 | 1613 |
| `src/xgw/freepool/agent.py` | 1165 | 65092 |
| `src/xgw/freepool/backend.py` | 340 | 18050 |
| `src/xgw/freepool/diary_collect.py` | 78 | 2843 |
| `src/xgw/freepool/diary_window.py` | 182 | 7326 |
| `src/xgw/freepool/models.py` | 105 | 4612 |
| `src/xgw/freepool/pool.py` | 1036 | 58379 |
| `src/xgw/freepool/probe.py` | 439 | 22627 |
| `src/xgw/freepool/providers.py` | 497 | 25824 |
| `src/xgw/freepool/regions.py` | 51 | 2669 |
| `src/xgw/freepool/selection.py` | 51 | 1947 |
| `src/xgw/freepool/stats.py` | 338 | 17417 |
| `src/xgw/freepool/store.py` | 460 | 22536 |
| `src/xgw/freepool/traffic.py` | 691 | 36851 |
| `src/xgw/freepool/wan_epoch.py` | 126 | 5341 |
| `src/xgw/generator/__init__.py` | 1 | 59 |
| `src/xgw/generator/builder.py` | 1436 | 75009 |
| `src/xgw/generator/diff.py` | 170 | 8635 |
| `src/xgw/generator/fragment.py` | 253 | 11929 |
| `src/xgw/generator/phone.py` | 165 | 8308 |
| `src/xgw/generator/profiles.py` | 268 | 16200 |
| `src/xgw/generator/singbox.py` | 450 | 20158 |
| `src/xgw/generator/validate.py` | 224 | 10346 |
| `src/xgw/geodat.py` | 231 | 9715 |
| `src/xgw/gui/__init__.py` | 11 | 1042 |
| `src/xgw/gui/app.py` | 303 | 13109 |
| `src/xgw/gui/bundle.py` | 53 | 2351 |
| `src/xgw/gui/client.py` | 298 | 14252 |
| `src/xgw/gui/devices.py` | 215 | 10484 |
| `src/xgw/gui/listing.py` | 838 | 40360 |
| `src/xgw/gui/login.py` | 100 | 4575 |
| `src/xgw/gui/model.py` | 674 | 31153 |
| `src/xgw/gui/operations.py` | 509 | 25364 |
| `src/xgw/gui/pages.py` | 1072 | 50542 |
| `src/xgw/gui/proton-files.txt` | 431 | 10469 |
| `src/xgw/gui/theme.py` | 276 | 14197 |
| `src/xgw/gui/traffic.py` | 167 | 6994 |
| `src/xgw/gui/widgets.py` | 610 | 25201 |
| `src/xgw/gui/window.py` | 687 | 30922 |
| `src/xgw/gui/zapret2.py` | 343 | 22615 |
| `src/xgw/install.py` | 1765 | 97253 |
| `src/xgw/local_ipc.py` | 11 | 296 |
| `src/xgw/log.py` | 97 | 4627 |
| `src/xgw/logs.py` | 341 | 15963 |
| `src/xgw/managed.py` | 1150 | 52393 |
| `src/xgw/marknet.py` | 88 | 3197 |
| `src/xgw/masking.py` | 133 | 5634 |
| `src/xgw/model.py` | 302 | 15871 |
| `src/xgw/net/__init__.py` | 1 | 109 |
| `src/xgw/net/capture.py` | 1251 | 73103 |
| `src/xgw/net/cmd.py` | 41 | 1849 |
| `src/xgw/net/conncheck.py` | 124 | 5532 |
| `src/xgw/net/dnsmasq.py` | 240 | 10963 |
| `src/xgw/net/iprule.py` | 418 | 22879 |
| `src/xgw/net/lan.py` | 307 | 14209 |
| `src/xgw/net/nft.py` | 1726 | 96838 |
| `src/xgw/net/nm.py` | 339 | 15688 |
| `src/xgw/net/sleep.py` | 53 | 2393 |
| `src/xgw/net/sysctl.py` | 221 | 11146 |
| `src/xgw/net/tun.py` | 118 | 6343 |
| `src/xgw/net/ufw.py` | 189 | 8454 |
| `src/xgw/netcheck.py` | 508 | 24649 |
| `src/xgw/nfqws2.py` | 600 | 27098 |
| `src/xgw/parsers/__init__.py` | 1 | 68 |
| `src/xgw/parsers/anytls.py` | 29 | 996 |
| `src/xgw/parsers/common.py` | 442 | 18618 |
| `src/xgw/parsers/convert.py` | 455 | 21020 |
| `src/xgw/parsers/hysteria2.py` | 89 | 3951 |
| `src/xgw/parsers/sbjson.py` | 179 | 8658 |
| `src/xgw/parsers/sblink.py` | 179 | 7936 |
| `src/xgw/parsers/ss.py` | 129 | 5347 |
| `src/xgw/parsers/trojan.py` | 50 | 1868 |
| `src/xgw/parsers/tuic.py` | 57 | 2030 |
| `src/xgw/parsers/vless.py` | 52 | 1832 |
| `src/xgw/parsers/vmess.py` | 73 | 2334 |
| `src/xgw/parsers/wireguard.py` | 85 | 3596 |
| `src/xgw/parsers/xray_json.py` | 195 | 9019 |
| `src/xgw/paths.py` | 447 | 17632 |
| `src/xgw/phones.py` | 293 | 14204 |
| `src/xgw/pin.py` | 70 | 3525 |
| `src/xgw/priority.py` | 39 | 2069 |
| `src/xgw/py.typed` | 0 | 0 |
| `src/xgw/qr.py` | 297 | 11325 |
| `src/xgw/rating.py` | 125 | 6990 |
| `src/xgw/reality.py` | 393 | 21755 |
| `src/xgw/sbcore/__init__.py` | 1 | 126 |
| `src/xgw/sbcore/binary.py` | 180 | 8472 |
| `src/xgw/sbcore/update.py` | 151 | 6496 |
| `src/xgw/store.py` | 761 | 34759 |
| `src/xgw/tailscale.py` | 486 | 22269 |
| `src/xgw/tray.py` | 647 | 32440 |
| `src/xgw/trayapp.py` | 364 | 16901 |
| `src/xgw/ui/app.css` | 845 | 28810 |
| `src/xgw/ui/app.js` | 2712 | 169568 |
| `src/xgw/ui/index.html` | 341 | 18418 |
| `src/xgw/ui/login.html` | 24 | 1162 |
| `src/xgw/ui/zapret2.LICENSE.txt` | 201 | 11356 |
| `src/xgw/ui/zapret2.NOTICE.txt` | 12 | 426 |
| `src/xgw/ui/zapret2.css` | 172 | 5263 |
| `src/xgw/ui/zapret2.html` | 160 | 9543 |
| `src/xgw/ui/zapret2.js` | 564 | 26617 |
| `src/xgw/uninstall.py` | 367 | 18149 |
| `src/xgw/usage.py` | 485 | 26443 |
| `src/xgw/watch/__init__.py` | 1 | 141 |
| `src/xgw/watch/appapi.py` | 403 | 22237 |
| `src/xgw/watch/checks.py` | 677 | 35722 |
| `src/xgw/watch/events.py` | 319 | 17001 |
| `src/xgw/watch/guard.py` | 228 | 13333 |
| `src/xgw/watch/hosts.py` | 225 | 11000 |
| `src/xgw/watch/httpbound.py` | 89 | 3937 |
| `src/xgw/watch/notify.py` | 169 | 7106 |
| `src/xgw/watch/panel.py` | 2642 | 150163 |
| `src/xgw/watch/panel_ipc.py` | 274 | 10609 |
| `src/xgw/watch/panel_netcheck.py` | 119 | 5138 |
| `src/xgw/watch/panel_pool.py` | 47 | 2019 |
| `src/xgw/watch/panel_read_http.py` | 221 | 8875 |
| `src/xgw/watch/panel_server_requests.py` | 113 | 5401 |
| `src/xgw/watch/panel_status_runtime.py` | 93 | 3850 |
| `src/xgw/watch/panel_traffic.py` | 32 | 1276 |
| `src/xgw/watch/record.py` | 312 | 14665 |
| `src/xgw/watch/resolvers.py` | 121 | 5763 |
| `src/xgw/watch/scan.py` | 272 | 13193 |
| `src/xgw/watch/server_geo.py` | 92 | 3729 |
| `src/xgw/watch/shadow.py` | 205 | 9141 |
| `src/xgw/watch/speed.py` | 240 | 13845 |
| `src/xgw/watch/standalone.py` | 179 | 8014 |
| `src/xgw/watch/states.py` | 111 | 6418 |
| `src/xgw/watch/status.py` | 1343 | 74093 |
| `src/xgw/watch/status_page.py` | 488 | 23311 |
| `src/xgw/watch/status_snapshot.py` | 344 | 12748 |
| `src/xgw/watch/target.py` | 394 | 22133 |
| `src/xgw/watch/youtube.py` | 301 | 18697 |
| `src/xgw/watch/zapret2_control.py` | 489 | 29395 |
| `src/xgw/watch/zapret2_management.py` | 207 | 12479 |
| `src/xgw/xraycore/__init__.py` | 1 | 97 |
| `src/xgw/xraycore/access.py` | 58 | 1981 |
| `src/xgw/xraycore/api.py` | 329 | 14256 |
| `src/xgw/xraycore/binary.py` | 363 | 15660 |
| `src/xgw/xraycore/metrics.py` | 211 | 9869 |
| `src/xgw/xraycore/service.py` | 602 | 26653 |
| `src/xgw/xraycore/traffic_rpc.py` | 128 | 5660 |
| `src/xgw/xraycore/update.py` | 343 | 15859 |
| `src/xgw/zapret2.py` | 1200 | 60315 |
| `src/xgw/zapret2_bundle.py` | 97 | 4781 |
| `src/xgw/zapret2_trace.py` | 171 | 7830 |
| `tests/conftest.py` | 232 | 9599 |
| `tests/fake_tailscale.py` | 218 | 10999 |
| `tests/fakenet.py` | 352 | 18179 |
| `tests/fakesys.py` | 322 | 15379 |
| `tests/fakexray.py` | 41 | 1873 |
| `tests/fixtures/freepool/igareck-black-all.txt` | 13 | 1312 |
| `tests/fixtures/freepool/igareck-black-vless.txt` | 12 | 1445 |
| `tests/fixtures/freepool/mahdibland-eternity.txt` | 5 | 724 |
| `tests/fixtures/freepool/vpnbook-outline.html` | 1 | 1023 |
| `tests/fixtures/freepool/vpngate.html` | 73 | 15125 |
| `tests/fixtures/golden/full_config.json` | 447 | 9194 |
| `tests/fixtures/golden/vless_reality.outbound.json` | 28 | 623 |
| `tests/fixtures/gui/pool-work.json` | 5 | 51 |
| `tests/fixtures/gui/state-cores.json` | 896 | 20588 |
| `tests/fixtures/gui/state-empty.json` | 212 | 3793 |
| `tests/fixtures/gui/state-reserve.json` | 685 | 15482 |
| `tests/fixtures/gui/state-stranded.json` | 888 | 21597 |
| `tests/fixtures/gui/state-trouble.json` | 882 | 20383 |
| `tests/fixtures/gui/state-tspu.json` | 975 | 22178 |
| `tests/fixtures/gui/state-work.json` | 888 | 20377 |
| `tests/fixtures/gui/traffic-work.json` | 20 | 233 |
| `tests/fixtures/qr_golden.json` | 1 | 5502 |
| `tests/links.py` | 123 | 3934 |
| `tests/panel_demo.py` | 812 | 45613 |
| `tests/panel_server_tabs_browser.py` | 516 | 23902 |
| `tests/phone_client.py` | 171 | 8225 |
| `tests/pins.py` | 33 | 1539 |
| `tests/ports.py` | 42 | 1779 |
| `tests/requirements-ci.txt` | 2 | 31 |
| `tests/run_archive_gui.sh` | 74 | 2767 |
| `tests/run_daemon_contracts.sh` | 77 | 2815 |
| `tests/run_unit_ci.sh` | 150 | 5586 |
| `tests/stand/doh_origin.py` | 58 | 2104 |
| `tests/stand/download.py` | 54 | 1700 |
| `tests/stand/fake_tailscale_cli.py` | 62 | 2589 |
| `tests/stand/freepool_sstp.py` | 118 | 6061 |
| `tests/stand/freeze_relay.py` | 317 | 15820 |
| `tests/stand/lan_client.py` | 254 | 10660 |
| `tests/stand/machine.py` | 486 | 26270 |
| `tests/stand/netns.py` | 108 | 6102 |
| `tests/stand/origin.py` | 203 | 8869 |
| `tests/stand/panel_client.py` | 79 | 3204 |
| `tests/stand/stand.py` | 784 | 38140 |
| `tests/stand/test_machine.py` | 1842 | 95553 |
| `tests/stand/test_stand.py` | 529 | 27807 |
| `tests/stand/test_stand_dns_route.py` | 113 | 5449 |
| `tests/stand/test_stand_docker.py` | 274 | 14163 |
| `tests/stand/test_stand_ipv6.py` | 233 | 11898 |
| `tests/stand/test_stand_lan.py` | 875 | 47078 |
| `tests/stand/test_stand_parts.py` | 390 | 17389 |
| `tests/stand/test_stand_server_dns.py` | 125 | 5562 |
| `tests/stand/test_stand_singbox.py` | 424 | 24276 |
| `tests/stand/test_stand_tailscale.py` | 581 | 29011 |
| `tests/stand/test_stand_tun.py` | 321 | 18807 |
| `tests/stand/wave3_enable_probe.py` | 631 | 29883 |
| `tests/stand/wave3_safety.py` | 398 | 19980 |
| `tests/stand/wave3_smoke.py` | 193 | 7071 |
| `tests/test_acceptance_gate.py` | 126 | 5092 |
| `tests/test_align_main_helper.py` | 119 | 4825 |
| `tests/test_api_integration.py` | 656 | 28798 |
| `tests/test_api_socket.py` | 123 | 5910 |
| `tests/test_appapi.py` | 954 | 46935 |
| `tests/test_applier.py` | 697 | 27415 |
| `tests/test_apply_live.py` | 322 | 15206 |
| `tests/test_audit_host_observe.py` | 134 | 5822 |
| `tests/test_background_build_helper.py` | 422 | 18708 |
| `tests/test_binary.py` | 277 | 11804 |
| `tests/test_build_release.py` | 383 | 16310 |
| `tests/test_cdn_queue_observation.py` | 73 | 3370 |
| `tests/test_cdn_tcp_observation.py` | 377 | 16971 |
| `tests/test_checks.py` | 808 | 34945 |
| `tests/test_cli.py` | 166 | 7413 |
| `tests/test_cli_commands.py` | 1154 | 54940 |
| `tests/test_config.py` | 584 | 27671 |
| `tests/test_conncheck.py` | 146 | 5878 |
| `tests/test_convert.py` | 410 | 20222 |
| `tests/test_cores.py` | 2327 | 104980 |
| `tests/test_cost.py` | 111 | 5064 |
| `tests/test_cpu_snapshot_helper.py` | 91 | 4576 |
| `tests/test_daemon.py` | 5251 | 237690 |
| `tests/test_daemon_main.py` | 1215 | 54251 |
| `tests/test_desktop.py` | 91 | 4106 |
| `tests/test_desync_cache.py` | 227 | 10861 |
| `tests/test_desync_event_socket.py` | 175 | 8313 |
| `tests/test_desync_experiment.py` | 238 | 11510 |
| `tests/test_desync_flowseal.py` | 322 | 16874 |
| `tests/test_desync_jobs.py` | 700 | 32605 |
| `tests/test_desync_lan_control.py` | 141 | 6770 |
| `tests/test_desync_monitor_budget.py` | 105 | 4570 |
| `tests/test_desync_monitor_expiry.py` | 103 | 3995 |
| `tests/test_desync_monitor_policy.py` | 71 | 2977 |
| `tests/test_desync_monitor_queue.py` | 235 | 11229 |
| `tests/test_desync_monitor_recovery.py` | 98 | 4375 |
| `tests/test_desync_route_evidence.py` | 922 | 46046 |
| `tests/test_desync_schema.py` | 354 | 16066 |
| `tests/test_desync_shadow.py` | 86 | 3209 |
| `tests/test_desync_standalone.py` | 112 | 4777 |
| `tests/test_desync_tournament.py` | 107 | 4911 |
| `tests/test_desync_vpn_control.py` | 200 | 9885 |
| `tests/test_desync_worker.py` | 595 | 25996 |
| `tests/test_diag.py` | 1095 | 54911 |
| `tests/test_diag_limit.py` | 136 | 5434 |
| `tests/test_diff.py` | 185 | 6578 |
| `tests/test_dualcore.py` | 1080 | 56432 |
| `tests/test_engine.py` | 748 | 33013 |
| `tests/test_events.py` | 494 | 20885 |
| `tests/test_exit_node.py` | 232 | 10802 |
| `tests/test_fetch.py` | 1108 | 49332 |
| `tests/test_fq_codel_default_capture.py` | 122 | 4289 |
| `tests/test_fq_codel_guarded_rollback.py` | 110 | 3887 |
| `tests/test_fq_codel_restore.py` | 133 | 4968 |
| `tests/test_fragment.py` | 647 | 31967 |
| `tests/test_freepool.py` | 717 | 40331 |
| `tests/test_freepool_backend.py` | 1174 | 66079 |
| `tests/test_freepool_background.py` | 126 | 5129 |
| `tests/test_freepool_cancel.py` | 156 | 6192 |
| `tests/test_freepool_candidates.py` | 521 | 24930 |
| `tests/test_freepool_diary_collect.py` | 135 | 4835 |
| `tests/test_freepool_diary_window.py` | 149 | 6923 |
| `tests/test_freepool_exit_selection.py` | 35 | 1913 |
| `tests/test_freepool_refresh.py` | 134 | 5861 |
| `tests/test_freepool_selection.py` | 149 | 6589 |
| `tests/test_freepool_sources.py` | 486 | 23201 |
| `tests/test_freepool_stats.py` | 534 | 23397 |
| `tests/test_freepool_targeted.py` | 206 | 9959 |
| `tests/test_freepool_traffic.py` | 2228 | 112867 |
| `tests/test_freepool_wan_epoch.py` | 179 | 7426 |
| `tests/test_generator.py` | 819 | 42583 |
| `tests/test_geodat.py` | 105 | 4086 |
| `tests/test_guard.py` | 309 | 13742 |
| `tests/test_gui_dashboard_prefix.py` | 138 | 6005 |
| `tests/test_gui_home_install.py` | 104 | 4192 |
| `tests/test_gui_listing.py` | 167 | 10036 |
| `tests/test_gui_map_https.py` | 52 | 1875 |
| `tests/test_gui_model.py` | 210 | 10511 |
| `tests/test_gui_poll.py` | 195 | 7287 |
| `tests/test_gui_qt.py` | 1698 | 67178 |
| `tests/test_gui_server_data.py` | 88 | 3883 |
| `tests/test_hotpath_optimizations.py` | 332 | 11852 |
| `tests/test_hysteria_identity.py` | 212 | 8972 |
| `tests/test_install.py` | 2267 | 109960 |
| `tests/test_install_code_live.py` | 117 | 5199 |
| `tests/test_install_code_readiness.py` | 153 | 6888 |
| `tests/test_install_code_runtime.py` | 408 | 19968 |
| `tests/test_leak_incident.py` | 62 | 3114 |
| `tests/test_log.py` | 113 | 5126 |
| `tests/test_m4a_cake_bench.py` | 35 | 1318 |
| `tests/test_m4a_cake_compare.py` | 89 | 3324 |
| `tests/test_m4a_sqm_session.py` | 64 | 2181 |
| `tests/test_m4a_wan_trial.py` | 118 | 4810 |
| `tests/test_managed.py` | 582 | 29615 |
| `tests/test_marknet.py` | 81 | 2887 |
| `tests/test_masking.py` | 104 | 4306 |
| `tests/test_metrics.py` | 203 | 7705 |
| `tests/test_model.py` | 148 | 7532 |
| `tests/test_net.py` | 1900 | 93870 |
| `tests/test_netcheck.py` | 769 | 34020 |
| `tests/test_new_hold.py` | 77 | 2276 |
| `tests/test_nfq_lab.py` | 89 | 3886 |
| `tests/test_nfq_video_trace.py` | 52 | 1883 |
| `tests/test_nfqws2.py` | 851 | 42432 |
| `tests/test_nft.py` | 1255 | 64926 |
| `tests/test_nm.py` | 176 | 9072 |
| `tests/test_noble_browser_image.py` | 73 | 2894 |
| `tests/test_noble_qt_image.py` | 89 | 3851 |
| `tests/test_noble_stand_cleanup.py` | 57 | 2433 |
| `tests/test_noble_vm_shutdown.py` | 49 | 1993 |
| `tests/test_noble_xray_inventory.py` | 128 | 5810 |
| `tests/test_notify_page.py` | 547 | 26983 |
| `tests/test_ops.py` | 1341 | 61157 |
| `tests/test_panel.py` | 3847 | 178740 |
| `tests/test_panel_demo.py` | 34 | 990 |
| `tests/test_panel_installed_trial.py` | 92 | 3822 |
| `tests/test_panel_ipc.py` | 292 | 10814 |
| `tests/test_panel_read_http.py` | 56 | 2306 |
| `tests/test_panel_reads_web.cjs` | 1117 | 47465 |
| `tests/test_parsers.py` | 505 | 21145 |
| `tests/test_path_diversity.py` | 136 | 7149 |
| `tests/test_paths.py` | 168 | 6473 |
| `tests/test_profile_memory.py` | 105 | 5450 |
| `tests/test_proton_code_backup.py` | 123 | 5257 |
| `tests/test_proton_code_live.py` | 379 | 16264 |
| `tests/test_reality.py` | 264 | 12498 |
| `tests/test_record.py` | 233 | 11042 |
| `tests/test_release_archive_gui.py` | 243 | 11499 |
| `tests/test_release_archive_rollback.py` | 31 | 1138 |
| `tests/test_release_archive_web.py` | 95 | 4089 |
| `tests/test_release_archive_window_readiness.py` | 406 | 20020 |
| `tests/test_release_ci_summary.py` | 78 | 3230 |
| `tests/test_release_integration_preflight.py` | 82 | 3271 |
| `tests/test_release_provenance.py` | 104 | 4040 |
| `tests/test_rotation.py` | 200 | 8972 |
| `tests/test_rotation_journal.py` | 346 | 17571 |
| `tests/test_runtime.py` | 1295 | 64265 |
| `tests/test_scan_pacing.py` | 380 | 15657 |
| `tests/test_selective_admission.py` | 185 | 8463 |
| `tests/test_selective_https_latency.py` | 630 | 27891 |
| `tests/test_selective_off_release.py` | 47 | 1767 |
| `tests/test_selective_probe_watch.py` | 512 | 21628 |
| `tests/test_selective_tls_egress.py` | 52 | 1895 |
| `tests/test_selective_tls_evidence.py` | 58 | 2438 |
| `tests/test_selective_tls_queue.py` | 337 | 14794 |
| `tests/test_selective_vpn_range.py` | 71 | 2961 |
| `tests/test_shadow.py` | 196 | 8316 |
| `tests/test_shutdown_invocation_acceptance.py` | 87 | 3650 |
| `tests/test_singbox.py` | 667 | 30909 |
| `tests/test_singbox_attestation.py` | 157 | 7152 |
| `tests/test_singbox_generation_helper.py` | 34 | 1669 |
| `tests/test_singbox_generation_stream.py` | 152 | 7453 |
| `tests/test_singbox_generations.py` | 1310 | 63118 |
| `tests/test_singbox_go_inventory.py` | 111 | 4288 |
| `tests/test_singbox_live.py` | 388 | 18071 |
| `tests/test_speed.py` | 330 | 14386 |
| `tests/test_standalone_cdn_compare.py` | 301 | 15480 |
| `tests/test_standalone_exit_evidence.py` | 30 | 1735 |
| `tests/test_standalone_topology.py` | 100 | 4509 |
| `tests/test_state_db_live_audit.py` | 60 | 2547 |
| `tests/test_states.py` | 101 | 4013 |
| `tests/test_store.py` | 399 | 19457 |
| `tests/test_subscription_reasons.py` | 190 | 8822 |
| `tests/test_t11_panel_login_check.py` | 86 | 2921 |
| `tests/test_tailscale.py` | 604 | 29383 |
| `tests/test_tailscale_t2.py` | 490 | 22529 |
| `tests/test_target.py` | 312 | 17365 |
| `tests/test_thinkcentre_acceptance_plan.py` | 78 | 3683 |
| `tests/test_tray.py` | 572 | 27937 |
| `tests/test_tspu.py` | 872 | 41968 |
| `tests/test_tspu_audit.py` | 52 | 2756 |
| `tests/test_tun.py` | 133 | 6706 |
| `tests/test_usage.py` | 806 | 37598 |
| `tests/test_validate.py` | 198 | 9194 |
| `tests/test_verify_apk_update.py` | 83 | 3742 |
| `tests/test_vpn_ui_dashboard.py` | 1294 | 53759 |
| `tests/test_vpn_ui_map_visibility.py` | 56 | 1796 |
| `tests/test_vpn_ui_sidebar.py` | 730 | 29048 |
| `tests/test_vpn_ui_window.py` | 344 | 14171 |
| `tests/test_wan_sqm_snapshot.py` | 116 | 4258 |
| `tests/test_watchdog_progress_gate.py` | 96 | 4587 |
| `tests/test_wave3_close.py` | 300 | 10942 |
| `tests/test_wave3_enable_probe.py` | 314 | 13309 |
| `tests/test_wave3_recovery.py` | 198 | 8275 |
| `tests/test_wave3_wan.py` | 55 | 2500 |
| `tests/test_xray_outbound_layout.py` | 176 | 7103 |
| `tests/test_xray_poll_baseline.py` | 143 | 5376 |
| `tests/test_xray_restart_sections.py` | 947 | 42482 |
| `tests/test_xray_traffic_rpc.py` | 162 | 6439 |
| `tests/test_xray_transition.py` | 148 | 6736 |
| `tests/test_youtube.py` | 235 | 12797 |
| `tests/test_youtube_telemetry.py` | 423 | 19595 |
| `tests/test_zapret2.py` | 1105 | 45598 |
| `tests/test_zapret2_bundle.py` | 310 | 13386 |
| `tests/test_zapret2_expiry_transport.py` | 196 | 7789 |
| `tests/test_zapret2_management.py` | 464 | 20672 |
| `tests/test_zapret2_management_linux.py` | 53 | 1912 |
| `tests/test_zapret2_panel.py` | 728 | 36114 |
| `tests/test_zapret2_redirect.py` | 211 | 9118 |
| `tests/test_zapret2_status_reader.py` | 82 | 3558 |
| `tests/test_zapret2_trace.py` | 143 | 6137 |
| `tests/test_zapret2_web_refresh.cjs` | 360 | 14969 |
| `third_party/zapret2/README.xgw.md` | 24 | 2555 |
| `third_party/zapret2/UPSTREAM.json` | 78 | 6635 |
| `third_party/zapret2/docs/LICENSE.txt` | 21 | 1069 |
| `third_party/zapret2/lua/zapret-antidpi.lua` | 1348 | 55907 |
| `third_party/zapret2/lua/zapret-auto.lua` | 622 | 23098 |
| `third_party/zapret2/lua/zapret-lib.lua` | 2818 | 96738 |
| `third_party/zapret2/nfq2/Makefile` | 174 | 5247 |
| `third_party/zapret2/nfq2/andr/getifaddrs.c` | 216 | 6153 |
| `third_party/zapret2/nfq2/andr/ifaddrs.h` | 8 | 139 |
| `third_party/zapret2/nfq2/andr/netlink.c` | 54 | 1366 |
| `third_party/zapret2/nfq2/andr/netlink.h` | 94 | 2288 |
| `third_party/zapret2/nfq2/applist.c` | 689 | 18369 |
| `third_party/zapret2/nfq2/applist.h` | 39 | 1103 |
| `third_party/zapret2/nfq2/checksum.c` | 179 | 5048 |
| `third_party/zapret2/nfq2/checksum.h` | 41 | 1522 |
| `third_party/zapret2/nfq2/conntrack.c` | 444 | 13938 |
| `third_party/zapret2/nfq2/conntrack.h` | 122 | 4228 |
| `third_party/zapret2/nfq2/conntrack_base.h` | 43 | 1237 |
| `third_party/zapret2/nfq2/crypto/aes-ctr.c` | 77 | 1931 |
| `third_party/zapret2/nfq2/crypto/aes-ctr.h` | 8 | 339 |
| `third_party/zapret2/nfq2/crypto/aes-gcm.c` | 17 | 535 |
| `third_party/zapret2/nfq2/crypto/aes-gcm.h` | 6 | 312 |
| `third_party/zapret2/nfq2/crypto/aes.c` | 483 | 16399 |
| `third_party/zapret2/nfq2/crypto/aes.h` | 78 | 3385 |
| `third_party/zapret2/nfq2/crypto/gcm.c` | 521 | 19962 |
| `third_party/zapret2/nfq2/crypto/gcm.h` | 182 | 8345 |
| `third_party/zapret2/nfq2/crypto/hkdf.c` | 329 | 9936 |
| `third_party/zapret2/nfq2/crypto/hmac.c` | 243 | 6935 |
| `third_party/zapret2/nfq2/crypto/sha-private.h` | 25 | 824 |
| `third_party/zapret2/nfq2/crypto/sha.h` | 278 | 10614 |
| `third_party/zapret2/nfq2/crypto/sha224-256.c` | 581 | 18067 |
| `third_party/zapret2/nfq2/crypto/usha.c` | 191 | 4593 |
| `third_party/zapret2/nfq2/darkmagic.c` | 2551 | 69501 |
| `third_party/zapret2/nfq2/darkmagic.h` | 248 | 8251 |
| `third_party/zapret2/nfq2/desync.c` | 2375 | 76367 |
| `third_party/zapret2/nfq2/desync.h` | 22 | 540 |
| `third_party/zapret2/nfq2/filter.c` | 237 | 4802 |
| `third_party/zapret2/nfq2/filter.h` | 64 | 1689 |
| `third_party/zapret2/nfq2/gzip.c` | 108 | 1769 |
| `third_party/zapret2/nfq2/gzip.h` | 8 | 167 |
| `third_party/zapret2/nfq2/helpers.c` | 772 | 16347 |
| `third_party/zapret2/nfq2/helpers.h` | 130 | 4331 |
| `third_party/zapret2/nfq2/hostlist.c` | 395 | 10642 |
| `third_party/zapret2/nfq2/hostlist.h` | 17 | 766 |
| `third_party/zapret2/nfq2/ipset.c` | 378 | 9313 |
| `third_party/zapret2/nfq2/ipset.h` | 17 | 526 |
| `third_party/zapret2/nfq2/kavl.h` | 414 | 13752 |
| `third_party/zapret2/nfq2/lua.c` | 4756 | 119013 |
| `third_party/zapret2/nfq2/lua.h` | 130 | 6069 |
| `third_party/zapret2/nfq2/nfqws.c` | 3577 | 98865 |
| `third_party/zapret2/nfq2/nfqws.h` | 18 | 389 |
| `third_party/zapret2/nfq2/packet_queue.c` | 101 | 2044 |
| `third_party/zapret2/nfq2/packet_queue.h` | 38 | 1242 |
| `third_party/zapret2/nfq2/params.c` | 666 | 19465 |
| `third_party/zapret2/nfq2/params.h` | 251 | 7749 |
| `third_party/zapret2/nfq2/pools.c` | 1210 | 29365 |
| `third_party/zapret2/nfq2/pools.h` | 312 | 10731 |
| `third_party/zapret2/nfq2/protocol.c` | 1538 | 45482 |
| `third_party/zapret2/nfq2/protocol.h` | 187 | 7290 |
| `third_party/zapret2/nfq2/random.c` | 36 | 626 |
| `third_party/zapret2/nfq2/random.h` | 31 | 469 |
| `third_party/zapret2/nfq2/sec.c` | 479 | 9377 |
| `third_party/zapret2/nfq2/sec.h` | 119 | 2416 |
| `third_party/zapret2/nfq2/timer.c` | 164 | 3858 |
| `third_party/zapret2/nfq2/timer.h` | 25 | 742 |
| `third_party/zapret2/nfq2/uthash.h` | 1137 | 73749 |
| `third_party/zapret2/nfq2/win.c` | 74 | 1814 |
| `third_party/zapret2/nfq2/win.h` | 9 | 105 |
| `third_party/zapret2/nfq2/windows/netinet/icmp6.h` | 347 | 11597 |
| `third_party/zapret2/nfq2/windows/netinet/ip_icmp.h` | 298 | 10892 |
| `third_party/zapret2/nfq2/windows/nthacks.h` | 44 | 1350 |
| `third_party/zapret2/nfq2/windows/windivert/windivert.h` | 630 | 20041 |
| `vpn_ui/README.md` | 143 | 14302 |
| `vpn_ui/__init__.py` | 6 | 300 |
| `vpn_ui/assets/LICENSE.txt` | 674 | 35149 |
| `vpn_ui/assets/NOTICE.md` | 20 | 1876 |
| `vpn_ui/assets/map_points.json` | 1 | 3472 |
| `vpn_ui/components/__init__.py` | 1 | 113 |
| `vpn_ui/components/custom_titlebar.py` | 156 | 6982 |
| `vpn_ui/components/feature_tile.py` | 124 | 5659 |
| `vpn_ui/components/status_badge.py` | 141 | 6281 |
| `vpn_ui/components/toggle_switch.py` | 92 | 3983 |
| `vpn_ui/components/traffic_graph.py` | 118 | 5634 |
| `vpn_ui/core/__init__.py` | 1 | 89 |
| `vpn_ui/core/bridge.py` | 126 | 5744 |
| `vpn_ui/core/state.py` | 135 | 4390 |
| `vpn_ui/main_demo.py` | 187 | 9346 |
| `vpn_ui/main_xgw.py` | 94 | 3959 |
| `vpn_ui/qt.py` | 26 | 1003 |
| `vpn_ui/theme/__init__.py` | 59 | 2076 |
| `vpn_ui/theme/qss_builder.py` | 163 | 9192 |
| `vpn_ui/theme/svg_loader.py` | 112 | 5215 |
| `vpn_ui/theme/tokens.py` | 217 | 8505 |
| `vpn_ui/verify_layout.py` | 244 | 11012 |
| `vpn_ui/views/__init__.py` | 1 | 150 |
| `vpn_ui/views/connection_card_view.py` | 424 | 19738 |
| `vpn_ui/views/main_window.py` | 437 | 19663 |
| `vpn_ui/views/map_canvas_view.py` | 288 | 12984 |
| `vpn_ui/views/settings_drawer_view.py` | 233 | 11740 |
| `vpn_ui/views/sidebar_view.py` | 611 | 29619 |
| `vpn_ui/xgw/__init__.py` | 1 | 118 |
| `vpn_ui/xgw/backend.py` | 303 | 13087 |
| `vpn_ui/xgw/catalog.py` | 127 | 6221 |
| `vpn_ui/xgw/locations.py` | 164 | 8124 |
| `vpn_ui/xgw/overview.py` | 185 | 10215 |
| `vpn_ui/xgw/panels.py` | 587 | 27600 |
| `vpn_ui/xgw/sidebar.py` | 861 | 43742 |
| `vpn_ui/xgw/tools_window.py` | 372 | 14330 |
| `vpn_ui/xgw/window.py` | 502 | 23035 |
### A.2. Бинарные ресурсы и артефакты

| Путь | Строк | Байт |
|---|---:|---:|
| `android/apk/XGW-android-8.apk` | — | 19353142 |
| `android/gradle/wrapper/gradle-wrapper.jar` | — | 48462 |
| `docs/handoff/images/gui-home-dark.png` | — | 221250 |
| `docs/panel.jpg` | — | 58996 |
| `src/xgw/ui/icon.svg` | — | 1253 |
| `vpn_ui/assets/flags/AD.svg` | — | 2064 |
| `vpn_ui/assets/flags/AE.svg` | — | 601 |
| `vpn_ui/assets/flags/AF.svg` | — | 1981 |
| `vpn_ui/assets/flags/AG.svg` | — | 1148 |
| `vpn_ui/assets/flags/AI.svg` | — | 2841 |
| `vpn_ui/assets/flags/AL.svg` | — | 1945 |
| `vpn_ui/assets/flags/AM.svg` | — | 512 |
| `vpn_ui/assets/flags/AO.svg` | — | 2092 |
| `vpn_ui/assets/flags/AQ.svg` | — | 6375 |
| `vpn_ui/assets/flags/AR.svg` | — | 861 |
| `vpn_ui/assets/flags/AS.svg` | — | 1367 |
| `vpn_ui/assets/flags/AT.svg` | — | 474 |
| `vpn_ui/assets/flags/AU.svg` | — | 2821 |
| `vpn_ui/assets/flags/AW.svg` | — | 820 |
| `vpn_ui/assets/flags/AX.svg` | — | 607 |
| `vpn_ui/assets/flags/AZ.svg` | — | 1578 |
| `vpn_ui/assets/flags/BA.svg` | — | 2763 |
| `vpn_ui/assets/flags/BB.svg` | — | 979 |
| `vpn_ui/assets/flags/BD.svg` | — | 991 |
| `vpn_ui/assets/flags/BE.svg` | — | 546 |
| `vpn_ui/assets/flags/BF.svg` | — | 650 |
| `vpn_ui/assets/flags/BG.svg` | — | 516 |
| `vpn_ui/assets/flags/BH.svg` | — | 658 |
| `vpn_ui/assets/flags/BI.svg` | — | 1794 |
| `vpn_ui/assets/flags/BJ.svg` | — | 536 |
| `vpn_ui/assets/flags/BL.svg` | — | 1948 |
| `vpn_ui/assets/flags/BM.svg` | — | 2422 |
| `vpn_ui/assets/flags/BN.svg` | — | 2269 |
| `vpn_ui/assets/flags/BO.svg` | — | 3276 |
| `vpn_ui/assets/flags/BQ.svg` | — | 1854 |
| `vpn_ui/assets/flags/BR.svg` | — | 1799 |
| `vpn_ui/assets/flags/BS.svg` | — | 559 |
| `vpn_ui/assets/flags/BT.svg` | — | 1616 |
| `vpn_ui/assets/flags/BV.svg` | — | 607 |
| `vpn_ui/assets/flags/BW.svg` | — | 554 |
| `vpn_ui/assets/flags/BY.svg` | — | 1227 |
| `vpn_ui/assets/flags/BZ.svg` | — | 2393 |
| `vpn_ui/assets/flags/CA.svg` | — | 729 |
| `vpn_ui/assets/flags/CC.svg` | — | 11285 |
| `vpn_ui/assets/flags/CD.svg` | — | 789 |
| `vpn_ui/assets/flags/CF.svg` | — | 945 |
| `vpn_ui/assets/flags/CG.svg` | — | 583 |
| `vpn_ui/assets/flags/CH.svg` | — | 521 |
| `vpn_ui/assets/flags/CI.svg` | — | 532 |
| `vpn_ui/assets/flags/CK.svg` | — | 2627 |
| `vpn_ui/assets/flags/CL.svg` | — | 690 |
| `vpn_ui/assets/flags/CM.svg` | — | 717 |
| `vpn_ui/assets/flags/CN.svg` | — | 1220 |
| `vpn_ui/assets/flags/CO.svg` | — | 489 |
| `vpn_ui/assets/flags/CR.svg` | — | 556 |
| `vpn_ui/assets/flags/CU.svg` | — | 811 |
| `vpn_ui/assets/flags/CV.svg` | — | 2251 |
| `vpn_ui/assets/flags/CW.svg` | — | 783 |
| `vpn_ui/assets/flags/CX.svg` | — | 7438 |
| `vpn_ui/assets/flags/CY.svg` | — | 1683 |
| `vpn_ui/assets/flags/CZ.svg` | — | 520 |
| `vpn_ui/assets/flags/DE.svg` | — | 510 |
| `vpn_ui/assets/flags/DJ.svg` | — | 745 |
| `vpn_ui/assets/flags/DK.svg` | — | 480 |
| `vpn_ui/assets/flags/DM.svg` | — | 3982 |
| `vpn_ui/assets/flags/DO.svg` | — | 1541 |
| `vpn_ui/assets/flags/DZ.svg` | — | 1396 |
| `vpn_ui/assets/flags/EC.svg` | — | 2624 |
| `vpn_ui/assets/flags/EE.svg` | — | 514 |
| `vpn_ui/assets/flags/EG.svg` | — | 1281 |
| `vpn_ui/assets/flags/EH.svg` | — | 1357 |
| `vpn_ui/assets/flags/ER.svg` | — | 1813 |
| `vpn_ui/assets/flags/ES.svg` | — | 2196 |
| `vpn_ui/assets/flags/ET.svg` | — | 1615 |
| `vpn_ui/assets/flags/FI.svg` | — | 493 |
| `vpn_ui/assets/flags/FJ.svg` | — | 1778 |
| `vpn_ui/assets/flags/FK.svg` | — | 2688 |
| `vpn_ui/assets/flags/FM.svg` | — | 989 |
| `vpn_ui/assets/flags/FO.svg` | — | 636 |
| `vpn_ui/assets/flags/FR.svg` | — | 548 |
| `vpn_ui/assets/flags/GA.svg` | — | 512 |
| `vpn_ui/assets/flags/GD.svg` | — | 3226 |
| `vpn_ui/assets/flags/GE.svg` | — | 989 |
| `vpn_ui/assets/flags/GF.svg` | — | 570 |
| `vpn_ui/assets/flags/GG.svg` | — | 774 |
| `vpn_ui/assets/flags/GH.svg` | — | 733 |
| `vpn_ui/assets/flags/GI.svg` | — | 1825 |
| `vpn_ui/assets/flags/GL.svg` | — | 1508 |
| `vpn_ui/assets/flags/GM.svg` | — | 598 |
| `vpn_ui/assets/flags/GN.svg` | — | 529 |
| `vpn_ui/assets/flags/GP.svg` | — | 9694 |
| `vpn_ui/assets/flags/GQ.svg` | — | 2062 |
| `vpn_ui/assets/flags/GR.svg` | — | 773 |
| `vpn_ui/assets/flags/GS.svg` | — | 59037 |
| `vpn_ui/assets/flags/GT.svg` | — | 1622 |
| `vpn_ui/assets/flags/GU.svg` | — | 1482 |
| `vpn_ui/assets/flags/GW.svg` | — | 714 |
| `vpn_ui/assets/flags/GY.svg` | — | 705 |
| `vpn_ui/assets/flags/HK.svg` | — | 2283 |
| `vpn_ui/assets/flags/HM.svg` | — | 2781 |
| `vpn_ui/assets/flags/HN.svg` | — | 1119 |
| `vpn_ui/assets/flags/HR.svg` | — | 2281 |
| `vpn_ui/assets/flags/HT.svg` | — | 1720 |
| `vpn_ui/assets/flags/HU.svg` | — | 508 |
| `vpn_ui/assets/flags/ID.svg` | — | 434 |
| `vpn_ui/assets/flags/IE.svg` | — | 545 |
| `vpn_ui/assets/flags/IL.svg` | — | 935 |
| `vpn_ui/assets/flags/IM.svg` | — | 750 |
| `vpn_ui/assets/flags/IN.svg` | — | 1659 |
| `vpn_ui/assets/flags/IO.svg` | — | 14679 |
| `vpn_ui/assets/flags/IQ.svg` | — | 1190 |
| `vpn_ui/assets/flags/IR.svg` | — | 2033 |
| `vpn_ui/assets/flags/IS.svg` | — | 624 |
| `vpn_ui/assets/flags/IT.svg` | — | 559 |
| `vpn_ui/assets/flags/JE.svg` | — | 966 |
| `vpn_ui/assets/flags/JM.svg` | — | 893 |
| `vpn_ui/assets/flags/JO.svg` | — | 856 |
| `vpn_ui/assets/flags/JP.svg` | — | 729 |
| `vpn_ui/assets/flags/KE.svg` | — | 1605 |
| `vpn_ui/assets/flags/KG.svg` | — | 2253 |
| `vpn_ui/assets/flags/KH.svg` | — | 736 |
| `vpn_ui/assets/flags/KI.svg` | — | 8010 |
| `vpn_ui/assets/flags/KM.svg` | — | 1870 |
| `vpn_ui/assets/flags/KN.svg` | — | 1047 |
| `vpn_ui/assets/flags/KP.svg` | — | 1260 |
| `vpn_ui/assets/flags/KR.svg` | — | 2560 |
| `vpn_ui/assets/flags/KW.svg` | — | 600 |
| `vpn_ui/assets/flags/KY.svg` | — | 3007 |
| `vpn_ui/assets/flags/KZ.svg` | — | 5986 |
| `vpn_ui/assets/flags/LA.svg` | — | 896 |
| `vpn_ui/assets/flags/LB.svg` | — | 580 |
| `vpn_ui/assets/flags/LC.svg` | — | 646 |
| `vpn_ui/assets/flags/LI.svg` | — | 1199 |
| `vpn_ui/assets/flags/LK.svg` | — | 1874 |
| `vpn_ui/assets/flags/LR.svg` | — | 1004 |
| `vpn_ui/assets/flags/LS.svg` | — | 812 |
| `vpn_ui/assets/flags/LT.svg` | — | 508 |
| `vpn_ui/assets/flags/LU.svg` | — | 508 |
| `vpn_ui/assets/flags/LV.svg` | — | 492 |
| `vpn_ui/assets/flags/LY.svg` | — | 1555 |
| `vpn_ui/assets/flags/MA.svg` | — | 907 |
| `vpn_ui/assets/flags/MC.svg` | — | 446 |
| `vpn_ui/assets/flags/MD.svg` | — | 1720 |
| `vpn_ui/assets/flags/ME.svg` | — | 2073 |
| `vpn_ui/assets/flags/MF.svg` | — | 545 |
| `vpn_ui/assets/flags/MG.svg` | — | 517 |
| `vpn_ui/assets/flags/MH.svg` | — | 835 |
| `vpn_ui/assets/flags/MK.svg` | — | 2092 |
| `vpn_ui/assets/flags/ML.svg` | — | 545 |
| `vpn_ui/assets/flags/MM.svg` | — | 678 |
| `vpn_ui/assets/flags/MN.svg` | — | 1636 |
| `vpn_ui/assets/flags/MO.svg` | — | 2496 |
| `vpn_ui/assets/flags/MP.svg` | — | 7915 |
| `vpn_ui/assets/flags/MQ.svg` | — | 472 |
| `vpn_ui/assets/flags/MR.svg` | — | 1175 |
| `vpn_ui/assets/flags/MS.svg` | — | 1892 |
| `vpn_ui/assets/flags/MT.svg` | — | 576 |
| `vpn_ui/assets/flags/MU.svg` | — | 579 |
| `vpn_ui/assets/flags/MV.svg` | — | 1216 |
| `vpn_ui/assets/flags/MW.svg` | — | 744 |
| `vpn_ui/assets/flags/MX.svg` | — | 1498 |
| `vpn_ui/assets/flags/MY.svg` | — | 1860 |
| `vpn_ui/assets/flags/MZ.svg` | — | 1198 |
| `vpn_ui/assets/flags/NA.svg` | — | 1016 |
| `vpn_ui/assets/flags/NC.svg` | — | 2512 |
| `vpn_ui/assets/flags/NE.svg` | — | 874 |
| `vpn_ui/assets/flags/NF.svg` | — | 560 |
| `vpn_ui/assets/flags/NG.svg` | — | 493 |
| `vpn_ui/assets/flags/NI.svg` | — | 1748 |
| `vpn_ui/assets/flags/NL.svg` | — | 508 |
| `vpn_ui/assets/flags/NO.svg` | — | 624 |
| `vpn_ui/assets/flags/NP.svg` | — | 1348 |
| `vpn_ui/assets/flags/NR.svg` | — | 786 |
| `vpn_ui/assets/flags/NU.svg` | — | 2909 |
| `vpn_ui/assets/flags/NZ.svg` | — | 2177 |
| `vpn_ui/assets/flags/OM.svg` | — | 799 |
| `vpn_ui/assets/flags/PA.svg` | — | 900 |
| `vpn_ui/assets/flags/PE.svg` | — | 493 |
| `vpn_ui/assets/flags/PF.svg` | — | 1555 |
| `vpn_ui/assets/flags/PG.svg` | — | 2817 |
| `vpn_ui/assets/flags/PH.svg` | — | 1434 |
| `vpn_ui/assets/flags/PK.svg` | — | 1672 |
| `vpn_ui/assets/flags/PL.svg` | — | 497 |
| `vpn_ui/assets/flags/PM.svg` | — | 8898 |
| `vpn_ui/assets/flags/PN.svg` | — | 129102 |
| `vpn_ui/assets/flags/PR.svg` | — | 782 |
| `vpn_ui/assets/flags/PS.svg` | — | 581 |
| `vpn_ui/assets/flags/PT.svg` | — | 1363 |
| `vpn_ui/assets/flags/PW.svg` | — | 991 |
| `vpn_ui/assets/flags/PY.svg` | — | 1759 |
| `vpn_ui/assets/flags/Placeholder.svg` | — | 1537 |
| `vpn_ui/assets/flags/QA.svg` | — | 658 |
| `vpn_ui/assets/flags/RE.svg` | — | 671 |
| `vpn_ui/assets/flags/RO.svg` | — | 545 |
| `vpn_ui/assets/flags/RS.svg` | — | 2125 |
| `vpn_ui/assets/flags/RU.svg` | — | 593 |
| `vpn_ui/assets/flags/RW.svg` | — | 863 |
| `vpn_ui/assets/flags/SA.svg` | — | 2815 |
| `vpn_ui/assets/flags/SB.svg` | — | 1242 |
| `vpn_ui/assets/flags/SC.svg` | — | 718 |
| `vpn_ui/assets/flags/SD.svg` | — | 589 |
| `vpn_ui/assets/flags/SE.svg` | — | 463 |
| `vpn_ui/assets/flags/SG.svg` | — | 1950 |
| `vpn_ui/assets/flags/SH.svg` | — | 1807 |
| `vpn_ui/assets/flags/SI.svg` | — | 1065 |
| `vpn_ui/assets/flags/SJ.svg` | — | 603 |
| `vpn_ui/assets/flags/SK.svg` | — | 1697 |
| `vpn_ui/assets/flags/SL.svg` | — | 508 |
| `vpn_ui/assets/flags/SM.svg` | — | 2709 |
| `vpn_ui/assets/flags/SN.svg` | — | 662 |
| `vpn_ui/assets/flags/SO.svg` | — | 520 |
| `vpn_ui/assets/flags/SR.svg` | — | 766 |
| `vpn_ui/assets/flags/SS.svg` | — | 894 |
| `vpn_ui/assets/flags/ST.svg` | — | 919 |
| `vpn_ui/assets/flags/SV.svg` | — | 1531 |
| `vpn_ui/assets/flags/SX.svg` | — | 1705 |
| `vpn_ui/assets/flags/SY.svg` | — | 741 |
| `vpn_ui/assets/flags/SZ.svg` | — | 1050 |
| `vpn_ui/assets/flags/TC.svg` | — | 2798 |
| `vpn_ui/assets/flags/TD.svg` | — | 545 |
| `vpn_ui/assets/flags/TF.svg` | — | 1517 |
| `vpn_ui/assets/flags/TG.svg` | — | 798 |
| `vpn_ui/assets/flags/TH.svg` | — | 544 |
| `vpn_ui/assets/flags/TJ.svg` | — | 1839 |
| `vpn_ui/assets/flags/TK.svg` | — | 1637 |
| `vpn_ui/assets/flags/TL.svg` | — | 743 |
| `vpn_ui/assets/flags/TM.svg` | — | 4329 |
| `vpn_ui/assets/flags/TN.svg` | — | 1713 |
| `vpn_ui/assets/flags/TO.svg` | — | 564 |
| `vpn_ui/assets/flags/TR.svg` | — | 1436 |
| `vpn_ui/assets/flags/TT.svg` | — | 627 |
| `vpn_ui/assets/flags/TV.svg` | — | 3458 |
| `vpn_ui/assets/flags/TW.svg` | — | 1891 |
| `vpn_ui/assets/flags/TZ.svg` | — | 635 |
| `vpn_ui/assets/flags/UA.svg` | — | 434 |
| `vpn_ui/assets/flags/UG.svg` | — | 2094 |
| `vpn_ui/assets/flags/UK.svg` | — | 1790 |
| `vpn_ui/assets/flags/UM.svg` | — | 2833 |
| `vpn_ui/assets/flags/US.svg` | — | 2586 |
| `vpn_ui/assets/flags/UY.svg` | — | 917 |
| `vpn_ui/assets/flags/UZ.svg` | — | 3458 |
| `vpn_ui/assets/flags/VA.svg` | — | 2798 |
| `vpn_ui/assets/flags/VC.svg` | — | 862 |
| `vpn_ui/assets/flags/VE.svg` | — | 2038 |
| `vpn_ui/assets/flags/VG.svg` | — | 2635 |
| `vpn_ui/assets/flags/VI.svg` | — | 2066 |
| `vpn_ui/assets/flags/VN.svg` | — | 532 |
| `vpn_ui/assets/flags/VU.svg` | — | 2042 |
| `vpn_ui/assets/flags/WF.svg` | — | 786 |
| `vpn_ui/assets/flags/WS.svg` | — | 1321 |
| `vpn_ui/assets/flags/XK.svg` | — | 1716 |
| `vpn_ui/assets/flags/YE.svg` | — | 509 |
| `vpn_ui/assets/flags/YT.svg` | — | 8643 |
| `vpn_ui/assets/flags/ZA.svg` | — | 998 |
| `vpn_ui/assets/flags/ZM.svg` | — | 1463 |
| `vpn_ui/assets/flags/ZW.svg` | — | 1769 |
| `vpn_ui/assets/icons/ArrowDownLine_16.svg` | — | 344 |
| `vpn_ui/assets/icons/ArrowDownLine_20.svg` | — | 388 |
| `vpn_ui/assets/icons/ArrowDownLine_24.svg` | — | 368 |
| `vpn_ui/assets/icons/ArrowDownLine_32.svg` | — | 333 |
| `vpn_ui/assets/icons/ArrowUpLine_16.svg` | — | 343 |
| `vpn_ui/assets/icons/ArrowUpLine_20.svg` | — | 396 |
| `vpn_ui/assets/icons/ArrowUpLine_24.svg` | — | 371 |
| `vpn_ui/assets/icons/ArrowUpLine_32.svg` | — | 334 |
| `vpn_ui/assets/icons/ArrowsSwitch_16.svg` | — | 501 |
| `vpn_ui/assets/icons/ArrowsSwitch_20.svg` | — | 575 |
| `vpn_ui/assets/icons/ArrowsSwitch_24.svg` | — | 565 |
| `vpn_ui/assets/icons/ArrowsSwitch_32.svg` | — | 487 |
| `vpn_ui/assets/icons/BoltFilled_16.svg` | — | 275 |
| `vpn_ui/assets/icons/Bolt_16.svg` | — | 388 |
| `vpn_ui/assets/icons/Bolt_24.svg` | — | 916 |
| `vpn_ui/assets/icons/Checkmark_16.svg` | — | 313 |
| `vpn_ui/assets/icons/Checkmark_20.svg` | — | 315 |
| `vpn_ui/assets/icons/Checkmark_24.svg` | — | 323 |
| `vpn_ui/assets/icons/Checkmark_32.svg` | — | 326 |
| `vpn_ui/assets/icons/ChevronDownFilled_16.svg` | — | 260 |
| `vpn_ui/assets/icons/ChevronDownFilled_20.svg` | — | 259 |
| `vpn_ui/assets/icons/ChevronDownFilled_24.svg` | — | 266 |
| `vpn_ui/assets/icons/ChevronDown_16.svg` | — | 269 |
| `vpn_ui/assets/icons/ChevronDown_20.svg` | — | 297 |
| `vpn_ui/assets/icons/ChevronDown_24.svg` | — | 287 |
| `vpn_ui/assets/icons/ChevronDown_32.svg` | — | 275 |
| `vpn_ui/assets/icons/ChevronLeft_16.svg` | — | 272 |
| `vpn_ui/assets/icons/ChevronLeft_20.svg` | — | 297 |
| `vpn_ui/assets/icons/ChevronLeft_24.svg` | — | 287 |
| `vpn_ui/assets/icons/ChevronLeft_32.svg` | — | 275 |
| `vpn_ui/assets/icons/ChevronRight_16.svg` | — | 270 |
| `vpn_ui/assets/icons/ChevronRight_20.svg` | — | 298 |
| `vpn_ui/assets/icons/ChevronRight_24.svg` | — | 287 |
| `vpn_ui/assets/icons/ChevronRight_32.svg` | — | 275 |
| `vpn_ui/assets/icons/ChevronUpFilled_16.svg` | — | 259 |
| `vpn_ui/assets/icons/ChevronUpFilled_20.svg` | — | 258 |
| `vpn_ui/assets/icons/ChevronUpFilled_24.svg` | — | 268 |
| `vpn_ui/assets/icons/CircleFilled_16.svg` | — | 181 |
| `vpn_ui/assets/icons/CircleFilled_20.svg` | — | 202 |
| `vpn_ui/assets/icons/CircleFilled_24.svg` | — | 193 |
| `vpn_ui/assets/icons/CircleFilled_32.svg` | — | 219 |
| `vpn_ui/assets/icons/Clock_16.svg` | — | 342 |
| `vpn_ui/assets/icons/Clock_20.svg` | — | 360 |
| `vpn_ui/assets/icons/Clock_24.svg` | — | 372 |
| `vpn_ui/assets/icons/Clock_32.svg` | — | 375 |
| `vpn_ui/assets/icons/Code_16.svg` | — | 539 |
| `vpn_ui/assets/icons/Code_20.svg` | — | 570 |
| `vpn_ui/assets/icons/Code_24.svg` | — | 584 |
| `vpn_ui/assets/icons/Code_32.svg` | — | 584 |
| `vpn_ui/assets/icons/CogWheel_16.svg` | — | 1803 |
| `vpn_ui/assets/icons/CogWheel_20.svg` | — | 1862 |
| `vpn_ui/assets/icons/CogWheel_24.svg` | — | 1915 |
| `vpn_ui/assets/icons/CogWheel_32.svg` | — | 1933 |
| `vpn_ui/assets/icons/Cross_16.svg` | — | 337 |
| `vpn_ui/assets/icons/Cross_20.svg` | — | 363 |
| `vpn_ui/assets/icons/Cross_24.svg` | — | 343 |
| `vpn_ui/assets/icons/Earth_16.svg` | — | 1229 |
| `vpn_ui/assets/icons/Earth_20.svg` | — | 1355 |
| `vpn_ui/assets/icons/Earth_24.svg` | — | 1394 |
| `vpn_ui/assets/icons/Earth_32.svg` | — | 1380 |
| `vpn_ui/assets/icons/ExclamationCircleFilled_16.svg` | — | 313 |
| `vpn_ui/assets/icons/ExclamationCircleFilled_20.svg` | — | 354 |
| `vpn_ui/assets/icons/ExclamationCircleFilled_24.svg` | — | 392 |
| `vpn_ui/assets/icons/ExclamationCircleFilled_32.svg` | — | 367 |
| `vpn_ui/assets/icons/Globe_16.svg` | — | 930 |
| `vpn_ui/assets/icons/Globe_20.svg` | — | 1042 |
| `vpn_ui/assets/icons/Globe_24.svg` | — | 1115 |
| `vpn_ui/assets/icons/Globe_32.svg` | — | 1117 |
| `vpn_ui/assets/icons/Hamburger_16.svg` | — | 315 |
| `vpn_ui/assets/icons/Hamburger_20.svg` | — | 395 |
| `vpn_ui/assets/icons/Hamburger_24.svg` | — | 355 |
| `vpn_ui/assets/icons/Hamburger_32.svg` | — | 289 |
| `vpn_ui/assets/icons/InfoCircle_16.svg` | — | 372 |
| `vpn_ui/assets/icons/InfoCircle_20.svg` | — | 473 |
| `vpn_ui/assets/icons/InfoCircle_24.svg` | — | 513 |
| `vpn_ui/assets/icons/InfoCircle_32.svg` | — | 442 |
| `vpn_ui/assets/icons/LockFilled_16.svg` | — | 588 |
| `vpn_ui/assets/icons/LockFilled_20.svg` | — | 660 |
| `vpn_ui/assets/icons/LockFilled_24.svg` | — | 636 |
| `vpn_ui/assets/icons/LockFilled_32.svg` | — | 622 |
| `vpn_ui/assets/icons/LockOpenFilled2_16.svg` | — | 1038 |
| `vpn_ui/assets/icons/LockOpenFilled2_20.svg` | — | 1154 |
| `vpn_ui/assets/icons/LockOpenFilled2_24.svg` | — | 1107 |
| `vpn_ui/assets/icons/LockOpenFilled2_32.svg` | — | 1054 |
| `vpn_ui/assets/icons/Lock_16.svg` | — | 1098 |
| `vpn_ui/assets/icons/Lock_20.svg` | — | 1225 |
| `vpn_ui/assets/icons/Lock_24.svg` | — | 1213 |
| `vpn_ui/assets/icons/Lock_32.svg` | — | 1161 |
| `vpn_ui/assets/icons/Magnifier_16.svg` | — | 271 |
| `vpn_ui/assets/icons/Magnifier_20.svg` | — | 301 |
| `vpn_ui/assets/icons/Magnifier_24.svg` | — | 285 |
| `vpn_ui/assets/icons/Magnifier_32.svg` | — | 350 |
| `vpn_ui/assets/icons/PowerOff_16.svg` | — | 318 |
| `vpn_ui/assets/icons/PowerOff_20.svg` | — | 371 |
| `vpn_ui/assets/icons/PowerOff_24.svg` | — | 518 |
| `vpn_ui/assets/icons/PowerOff_32.svg` | — | 463 |
| `vpn_ui/assets/icons/Rocket_16.svg` | — | 619 |
| `vpn_ui/assets/icons/Rocket_20.svg` | — | 766 |
| `vpn_ui/assets/icons/Rocket_24.svg` | — | 706 |
| `vpn_ui/assets/icons/Rocket_32.svg` | — | 630 |
| `vpn_ui/assets/icons/Servers_16.svg` | — | 583 |
| `vpn_ui/assets/icons/Servers_20.svg` | — | 864 |
| `vpn_ui/assets/icons/Servers_24.svg` | — | 712 |
| `vpn_ui/assets/icons/Servers_32.svg` | — | 568 |
| `vpn_ui/assets/icons/ShieldFilled_16.svg` | — | 682 |
| `vpn_ui/assets/icons/ShieldFilled_20.svg` | — | 691 |
| `vpn_ui/assets/icons/ShieldFilled_24.svg` | — | 704 |
| `vpn_ui/assets/icons/ShieldFilled_32.svg` | — | 692 |
| `vpn_ui/assets/icons/Shield_16.svg` | — | 501 |
| `vpn_ui/assets/icons/Shield_20.svg` | — | 499 |
| `vpn_ui/assets/icons/Shield_24.svg` | — | 514 |
| `vpn_ui/assets/icons/Shield_32.svg` | — | 514 |
| `vpn_ui/assets/icons/Sliders_16.svg` | — | 1792 |
| `vpn_ui/assets/icons/Sliders_20.svg` | — | 2094 |
| `vpn_ui/assets/icons/Sliders_24.svg` | — | 1964 |
| `vpn_ui/assets/icons/Sliders_32.svg` | — | 1760 |
| `vpn_ui/assets/icons/ThreeDotsVertical_16.svg` | — | 246 |
| `vpn_ui/assets/icons/ThreeDotsVertical_20.svg` | — | 300 |
| `vpn_ui/assets/icons/ThreeDotsVertical_24.svg` | — | 274 |
| `vpn_ui/assets/icons/ThreeDotsVertical_32.svg` | — | 249 |
| `vpn_ui/assets/icons/WindowTerminal_16.svg` | — | 474 |
| `vpn_ui/assets/icons/WindowTerminal_20.svg` | — | 637 |
| `vpn_ui/assets/icons/WindowTerminal_24.svg` | — | 548 |
| `vpn_ui/assets/icons/WindowTerminal_32.svg` | — | 488 |
| `vpn_ui/assets/illustrations/dark/kill-switch-off.png` | — | 15057 |
| `vpn_ui/assets/illustrations/dark/kill-switch-on-standard.png` | — | 17567 |
| `vpn_ui/assets/illustrations/dark/netshield-off.png` | — | 8936 |
| `vpn_ui/assets/illustrations/dark/netshield-on-level-1.png` | — | 12611 |
| `vpn_ui/assets/illustrations/dark/port-forwarding-off.png` | — | 9045 |
| `vpn_ui/assets/illustrations/dark/port-forwarding-on.png` | — | 10004 |
| `vpn_ui/assets/illustrations/dark/settings.png` | — | 11063 |
| `vpn_ui/assets/illustrations/dark/split-tunneling-off.png` | — | 9905 |
| `vpn_ui/assets/illustrations/dark/split-tunneling-standard.png` | — | 13662 |
| `vpn_ui/assets/illustrations/light/kill-switch-off.png` | — | 15932 |
| `vpn_ui/assets/illustrations/light/kill-switch-on-standard.png` | — | 19000 |
| `vpn_ui/assets/illustrations/light/netshield-off.png` | — | 10193 |
| `vpn_ui/assets/illustrations/light/netshield-on-level-1.png` | — | 12563 |
| `vpn_ui/assets/illustrations/light/port-forwarding-off.png` | — | 10905 |
| `vpn_ui/assets/illustrations/light/port-forwarding-on.png` | — | 13942 |
| `vpn_ui/assets/illustrations/light/settings.png` | — | 13512 |
| `vpn_ui/assets/illustrations/light/split-tunneling-off.png` | — | 11411 |
| `vpn_ui/assets/illustrations/light/split-tunneling-standard.png` | — | 15047 |
| `vpn_ui/assets/world-map.svg` | — | 200745 |
