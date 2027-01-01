"""Чтение /etc/xgw/config.toml (tomllib). У всех полей есть значения по
умолчанию; неизвестный ключ или неверный тип — предупреждение в лог, не падение."""

from __future__ import annotations

import ipaddress
import re
import tomllib
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from . import cost
from . import managed as managed_file
from .desync import schema as desync_schema
from .freepool import regions as pool_regions


class ConfigError(Exception):
    """Конфиг не читается или это битый TOML."""


# Файл пробы по умолчанию — неизменяемая версия пакета на CDN jsDelivr, 57 620 байт.
# Выбран шрифт WOFF, а не текст: проба самого Xray (burstObservatory) отправляет
# `Accept-Encoding: gzip`, и текстовый файл того же размера пришёл бы сжатым втрое
# (проверено: moment.min.js — 58 103 байта без сжатия и 18 514 со сжатием). Тело
# короче ~20 КБ «заморозку» не ловит: соединение замирает как раз после 8–20 КБ.
# Прежний адрес (speed.cloudflare.com/__down) отдавал 403 запросам без браузерного
# User-Agent — проверено на живой машине, отчёт docs/TEST-REPORT-2026-10-14.md.
DEFAULT_PROBE_URL = (
    "https://cdn.jsdelivr.net/npm/material-design-icons@3.0.1/iconfont/MaterialIcons-Regular.woff"
)
DEFAULT_PROBE_SIZE = 57_620
# Ещё три проверочных хоста (0.1.18, ТЗ R3): разные домены и разные CDN — Fastly, Akamai,
# Google; probe.url (jsDelivr, через Cloudflare или Fastly) остаётся первым. Файлы 45–70 КБ,
# неизменяемые (версия в пути), отдаются без входа; ответ 200 и размер проверены 24.10.2026.
# ТСПУ, «придушивающий» соединение после 16–32 КБ, на них заметен так же, как на 57 КБ.
DEFAULT_PROBE_HOSTS = (
    "https://code.jquery.com/jquery-3.7.1.slim.min.js",
    "https://ajax.aspnetcdn.com/ajax/bootstrap/3.4.1/fonts/glyphicons-halflings-regular.ttf",
    "https://ajax.googleapis.com/ajax/libs/jquery/3.7.1/jquery.slim.min.js",
)
# Известные размеры файлов проверок: без них размер узнаёт сквозная проверка.
KNOWN_PROBE_SIZES = {
    DEFAULT_PROBE_URL: DEFAULT_PROBE_SIZE,
    DEFAULT_PROBE_HOSTS[0]: 70_264,
    DEFAULT_PROBE_HOSTS[1]: 45_404,
    DEFAULT_PROBE_HOSTS[2]: 70_264,
}
# User-Agent собственных проб XGW (скан, сквозная проверка, diag). Браузерный: часть
# CDN и WAF отвечает 403 всему, что на браузер не похоже. Пробы самого Xray и так
# ходят с заголовками Chrome — на них эта настройка не влияет.
DEFAULT_PROBE_UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)


DEFAULT_RESERVED_CIDRS = (
    "10.0.0.0/8", "100.64.0.0/10", "127.0.0.0/8", "169.254.0.0/16",
    "172.16.0.0/12", "192.0.0.0/24", "192.168.0.0/16", "224.0.0.0/4",
    "240.0.0.0/4", "255.255.255.255/32",
    "::/128", "::1/128", "fc00::/7", "fe80::/10", "ff00::/8",
)
DEFAULT_STUN_SERVERS = ("stun.l.google.com:19302", "stun.cloudflare.com:3478")
DEFAULT_SNIFFING_EXCLUDE = ("courier.push.apple.com", "push.apple.com", "mtalk.google.com")


@dataclass
class Network:
    wan_if: str = ""
    lan_if: str = ""
    lan_address: str = "192.168.50.1/24"
    router_mode: str = "ap"
    dhcp_range: str = "192.168.50.100,192.168.50.200,12h"
    router_mac: str = ""
    static_leases: list[str] = field(default_factory=list)
    bypass_hosts: list[str] = field(default_factory=list)
    ipv6: str = "off"
    disable_sleep: bool = True
    tcp_bbr: bool = True
    block_quic: bool = True
    # Пусто — старое поведение block_quic; явный режим имеет приоритет над ним.
    quic_mode: str = ""
    quic_buffer_tuning: bool = False
    noise_count: int = 3
    noise_packet: str = "64-1200"
    noise_delay: str = "5-15"
    stun_servers: list[str] = field(default_factory=lambda: list(DEFAULT_STUN_SERVERS))

    @property
    def ipv6_proxy(self) -> bool:
        """IPv6 самой машины идёт через Xray. Любое значение, кроме «proxy», — «off»:
        неизвестное слово не должно молча включать IPv6 мимо перехвата."""
        return self.ipv6.strip().lower() == "proxy"

    @property
    def effective_quic_mode(self) -> str:
        explicit = self.quic_mode.strip().lower()
        if explicit in ("reject", "noise", "proxy"):
            return explicit
        return "reject" if self.block_quic else "proxy"


@dataclass
class Capture:
    lan: bool = True
    local: bool = True
    fail_mode: str = "closed"
    # Что делать, пока в применённом конфиге Xray нет inbound'а перехвата (настройки ещё
    # не применены, откат): "block" — мимо VPN не уходит ничего; "direct" — сеть напрямую.
    hold: str = "block"
    forward_icmp: bool = True
    sniffing_route_only: bool = True
    sniffing_exclude_domains: list[str] = field(
        default_factory=lambda: list(DEFAULT_SNIFFING_EXCLUDE),
    )
    exclude_cidrs: list[str] = field(default_factory=list)
    reserved_cidrs: list[str] = field(default_factory=lambda: list(DEFAULT_RESERVED_CIDRS))
    tproxy_port: int = 12345
    mark_proxy: int = 1
    mark_bypass: int = 2
    route_table: int = 100
    # Как трафик самой машины попадает в Xray: tproxy | tun.
    method: str = "tproxy"
    tun_name: str = "xgwtun0"
    tun_route_table: int = 101  # своя таблица маршрутов в TUN (route_table занят TPROXY LAN)
    # Трафик контейнеров Docker (мосты docker0 и br-*) — тоже через Xray: по метке
    # mark_containers он уходит в TUN-интерфейс tun_name (см. net/nft.py).
    containers: bool = True
    mark_containers: int = 3

    @property
    def tun(self) -> bool:
        """Трафик самой машины идёт в Xray через TUN. Неизвестное слово — tproxy."""
        return self.method.strip().lower() == "tun"

    @property
    def hold_blocks(self) -> bool:
        """Без inbound'а перехвата трафик закрыт (hold = "block"). При fail_mode = "open"
        человек выбрал связь важнее VPN — тогда всегда напрямую. Неизвестное слово — block:
        опечатка не должна молча пускать трафик мимо VPN."""
        return self.fail_mode != "open" and self.hold.strip().lower() != "direct"


@dataclass
class TailscaleConf:
    # Как ходят соединения самого tailscaled (WireGuard, DERP, управление), если он стоит
    # на машине: "direct" — напрямую, мимо Xray, всегда; "vpn" — через Xray, пока он
    # отвечает, а когда не отвечает или правила в режиме blocked — напрямую.
    route: str = "direct"
    # При route = "direct": сервер DERP напрямую не отвечает derp_fails проверок подряд —
    # tailscaled временно идёт через VPN (как при "vpn"), а когда DERP снова отвечает
    # напрямую — обратно (0.1.18, ТЗ R4b). false — не переключать.
    derp_fallback: bool = True
    derp_fails: int = 3


@dataclass
class TrayConf:
    # Значок XGW в трее рабочего стола (0.1.18, ТЗ R9): ставится установкой и запускается при
    # входе в сеанс. false — установка его не ставит (и убирает поставленный).
    enabled: bool = True


# Бесплатный пул (docs/FREEPOOL-PLAN.md): off — режим подписок; observe — пул собирается и
# проверяется, трафик идёт через подписку (веха М1); on — трафик через бесплатные серверы
# (веха М2; до неё ведёт себя как observe). Подписка в любом режиме — несущий канал для
# каталогов: сайты со списками доступны только через VPN.
FREE_POOL_MODES = ("off", "observe", "on")
FREE_POOL_REGIONS = pool_regions.REGIONS
FREE_POOL_POLICIES = pool_regions.POLICIES
# igareck и mahdibland — списки серверов на GitHub (28.10.2026, после отчёта вехи М2а).
FREE_POOL_PROVIDERS = ("vpngate", "vpnbook", "igareck", "mahdibland")
# Источники, убранные из пула: VPNJantit — 28.10.2026 по отчёту вехи М1 (учётку выдаёт форма
# сайта на 7 дней, без неё ни одного рабочего сервера).
RETIRED_POOL_PROVIDERS = ("vpnjantit",)


@dataclass
class FreePoolConf:
    mode: str = "off"
    # Дополнительная фоновая проба публичного IPv4 через probe.trace_url.
    wan_public_identity: bool = False
    # После истечения каталога сохранять уже применённые выходы со свежей проверкой.
    retain_active_on_catalog_stale: bool = True
    # Регион выхода: EU (страны ЕС), US, ASIA (M49) или auto — любой из них (ТЗ R14–R17).
    # strict — только этот регион; preferred — ещё fallback_regions, по порядку.
    region: str = "EU"
    region_policy: str = "strict"
    fallback_regions: list[str] = field(default_factory=list)
    geo_ttl_seconds: int = 6 * 3600
    providers: list[str] = field(default_factory=lambda: list(FREE_POOL_PROVIDERS))
    # Как часто опрашивать источники, минут (ТЗ R12: стартовые значения, не квоты сервисов).
    vpngate_refresh_min: int = 15
    vpnbook_refresh_min: int = 60
    lists_refresh_min: int = 120  # списки GitHub: обновляются раз в 2–4 часа
    # Проверок кандидатов за шаг демона (наблюдение): по одной теневой пробе или TCP-проверке.
    checks_per_step: int = 2
    # Проверок серверов списков GitHub за шаг — сверх checks_per_step и без бюджета трафика
    # (решение заказчика 28.10.2026: экономия трафика для них не нужна); 0 — не проверять.
    list_checks_per_step: int = 4
    # Бюджет трафика проверок пула за сутки, МБ (ТЗ R28): routine, из него защищённый резерв
    # проверок здоровья, плюс аварийный.
    budget_mb: int = 512
    health_reserved_mb: int = 128
    emergency_mb: int = 64
    max_instances: int = 4  # туннелей сразу (веха М2)
    # Новых подключений туннелей (рукопожатий; с вехи М2в — SSTP, до неё — OpenVPN) — не
    # больше (ТЗ R29: защита серверов от нагрузки и от перебора, не их квоты): в час всего, в
    # сутки всего и в час на один источник. В сутки — 96, а не 60 из R29 (решение заказчика
    # 29.10.2026, ASSUMPTIONS п. 261): 60 останавливали наблюдение на 9 часов в сутки; с М2в
    # туннели — один источник (VPN Gate), и суточный предел не срабатывает раньше часового.
    handshakes_per_hour: int = 12
    handshakes_per_day: int = 96
    provider_handshakes_per_hour: int = 2


@dataclass
class Subscription:
    name: str = "main"
    url: str = ""
    user_agent: str = ""
    # Только в config.toml: запрашивать с этого адреса, хотя он в частной сети (п. 347). На
    # перенаправление с него не распространяется.
    allow_private: bool = False
    headers: dict[str, str] = field(default_factory=dict)
    refresh_minutes: int = 60
    allow_http: bool = False


@dataclass
class Manual:
    links: list[str] = field(default_factory=list)


@dataclass
class Filters:
    include_regex: str = ""
    exclude_regex: str = "(?i)(истека|осталось|трафик|expire)"
    max_members: int = 5
    rotate_after_min: int = 15
    # Множитель расхода трафика в имени сервера («x10 Германия»): первая группа — число.
    # Пусто — множители не ищутся, все серверы x1 (cost.py).
    multiplier_regex: str = cost.DEFAULT_MULTIPLIER_REGEX
    # Новые серверы подписки — в работу пачкой, не чаще раза в столько часов (отчёт
    # group-hold 07.11.2026: смены поколения sing-box шли от притока по 1–2 новых сервера
    # почти в каждом опросе). Сразу — когда подписка убрала серверы, шлюз не в порядке или
    # подписку обновили кнопкой. 0 — новые сразу, как до 0.2.0.
    new_hold_hours: int = 6


@dataclass
class Probe:
    url: str = DEFAULT_PROBE_URL
    user_agent: str = DEFAULT_PROBE_UA
    url_fallback: str = ""
    # Ещё проверочные хосты (0.1.18, ТЗ R3): собственные пробы шлюза ходят по кругу —
    # probe.url, затем эти. Хост, который не ответил, когда другой ответил, пропускается
    # host_pause_minutes; «не отвечает адрес проверки» — только когда не отвечают все.
    urls: list[str] = field(default_factory=lambda: list(DEFAULT_PROBE_HOSTS))
    host_pause_minutes: int = 30
    trace_url: str = "https://www.cloudflare.com/cdn-cgi/trace"
    interval: str = "30s"
    sampling: int = 2
    timeout: str = "8s"
    scan_spares_minutes: int = 60
    max_daily_probe_mb: int = 1024


# Замер скорости (watch/speed.py). Тестовый адрес Cloudflare отдаёт ровно столько байт,
# сколько запрошено, без сжатия; запасной — неизменяемый файл на jsDelivr (тот же CDN,
# что у probe.url), 9 020 995 байт: на случай, если Cloudflare откажет выходу сервера.
# Оба проверены 16.10.2026 тем же стеком, что у проб XGW (Python ssl, браузерный
# User-Agent, без Accept-Encoding): ответ 200, тело целиком (ASSUMPTIONS, п. 185).
DEFAULT_SPEED_URL = "https://speed.cloudflare.com/__down?bytes=10000000"
DEFAULT_SPEED_FALLBACK = "https://cdn.jsdelivr.net/npm/typescript@5.3.3/lib/typescript.js"
# Проверка YouTube (watch/youtube.py): сайт и видеосеть отвечают 204 без тела; файл для скорости —
# неизменяемый архив на dl.google.com (68 972 532 байта, Range понимает). Проверены 31.10.2026.
DEFAULT_YOUTUBE_URLS = (
    "https://www.youtube.com/generate_204",
    "https://redirector.googlevideo.com/generate_204",
)
DEFAULT_YOUTUBE_SPEED_URL = "https://dl.google.com/go/go1.22.5.linux-amd64.tar.gz"


@dataclass
class Speed:
    # Основной сервер: весь трафик — через один сервер в работе, самый быстрый по замеру;
    # остальные наготове. false — как до 0.1.9: ядро само берёт сервер с наименьшей
    # задержкой и меняет выбор после каждой пробы, если задержки близки.
    sticky: bool = True
    url: str = DEFAULT_SPEED_URL
    url_fallback: str = DEFAULT_SPEED_FALLBACK
    max_mb: int = 10  # замер качает не больше…
    max_seconds: int = 8  # …и не дольше
    # Как часто замерять фоном каждый живой сервер (ASSUMPTIONS п. 224; с 0.1.18 — реже, решение
    # заказчика 24.10.2026): безлимитные — раз в unlimited_hours, лимитированные — раз в
    # limited_hours (меньшей загрузкой, speed.size_mb); запасные — не чаще раза в spare_hours
    # (0 — как серверы в работе). 0 в unlimited_hours и limited_hours — не замерять (основной
    # выбирается по задержке). Основной между замерами оценивается по своему трафику, а при его
    # падении или «придушивании» замеряются кандидаты на замену (watch/guard.py).
    unlimited_hours: int = 6
    limited_hours: int = 6
    spare_hours: int = 24
    spare_mb: int = 3  # запасные качают не больше: их десятки
    # Прежний ключ (до 0.1.18), один срок для серверов в работе: 0 по-прежнему выключает
    # замеры, другие значения не действуют (-1 — ключа нет).
    every_hours: int = -1
    gain_pct: int = 30  # сменить основной, только если другой быстрее на столько процентов
    hold_minutes: int = 60  # и основной продержался не меньше
    # Контроль скорости участников (0.1.18, ТЗ R5–R8; watch/guard.py). Раз в passive_seconds
    # демон считает скорость реального трафика каждого участника по счётчикам Xray; не меньше
    # passive_mbps — участник исправен, активный замер не нужен.
    guard: bool = True
    passive_seconds: int = 90
    passive_mbps: int = 10
    # «Придушен»: low_count суммарных оценок подряд (замер плюс трафик клиентов через тот же
    # сервер) ниже low_mbps за low_minutes минут.
    low_mbps: int = 10
    low_count: int = 3
    low_minutes: int = 10
    # Уход с придушенного: до candidates кандидатов по одному; первый не медленнее switch_mbps —
    # сразу, иначе лучший, если он быстрее на gain_pct и не медленнее min_mbps. Не лучше никто —
    # «глобальная просадка», новых поисков cooldown_minutes. На поиск — не больше episode_mb,
    # на все поиски за сутки — не больше guard_daily_mb.
    candidates: int = 5
    switch_mbps: int = 25
    min_mbps: int = 12
    cooldown_minutes: int = 40
    episode_mb: int = 15
    guard_daily_mb: int = 300
    # YouTube через сервер, который несёт трафик (М3, watch/youtube.py): основной сервер подписки
    # и сервер бесплатного пула раз в youtube_minutes, остальные живые — реже. Не ответили
    # youtube_urls или скорость с серверов Google (youtube_speed_url, 4 МБ) вместе с трафиком
    # клиентов ниже youtube_mbps — дважды подряд — сервер сменяется, если есть другой живой.
    # youtube_mbps = 0 — только доступность; youtube = false — не проверять.
    youtube: bool = True
    youtube_urls: list[str] = field(default_factory=lambda: list(DEFAULT_YOUTUBE_URLS))
    youtube_speed_url: str = DEFAULT_YOUTUBE_SPEED_URL
    youtube_mbps: int = 5
    youtube_minutes: int = 30


@dataclass
class Fragment:
    # Дробление ClientHello (generator/fragment.py): первая TLS-запись соединения с сервером
    # уходит частями, и DPI, который ищет имя сайта (SNI) в одной записи, его не видит.
    # auto — демон включает дробление серверу, который без него не отвечает, а с ним
    # отвечает; always — всем серверам с TLS и REALITY; off — никогда.
    mode: str = "auto"
    # Поля freedom.fragment Xray: что дробить, длина кусков (байт) и пауза между ними (мс).
    # Длина и пауза — диапазоны: Xray берёт случайное значение для каждого куска.
    packets: str = "tlshello"
    length: str = "5-20"
    interval: str = "5-15"
    # Вторая ступень дробления в Xray (0.1.18, ТЗ R1): первые TCP-пакеты соединения режутся на
    # сегменты случайной длины (а не на записи TLS) — если ТСПУ собирает ClientHello из записей,
    # из сегментов он может его и не собрать. split = false — без этой ступени.
    split: bool = True
    split_packets: str = "1-3"
    split_length: str = "10-30"
    split_interval: str = "5-10"
    # Дополнительный профиль Xray FinalMask для TCP.
    finalmask: bool = False
    # Сервер на дроблении, который calm_probes проверок подряд отвечает и пробыл на нём не
    # меньше calm_hours, пробуется без дробления (до 0.1.18 — раз в сутки).
    calm_probes: int = 20
    calm_hours: int = 12
    # Больше escalations переводов на тяжёлый профиль за escalation_hours — сервер
    # «нестабилен по ТСПУ»: в работу его шлюз сам не ставит, пока эти часы не пройдут.
    escalations: int = 2
    escalation_hours: int = 6


@dataclass
class Routing:
    direct_domains: list[str] = field(
        default_factory=lambda: ["domain:ru", "domain:su", "domain:xn--p1ai"]
    )
    direct_ips: list[str] = field(default_factory=lambda: ["geoip:ru"])
    proxy_domains: list[str] = field(default_factory=list)
    # Адреса из direct_ips (geoip:ru и сети) — напрямую ядром, мимо Xray (Ф6, net/nft.py): у
    # самой машины и контейнеров; устройства сети включаются по одному в панели
    # (managed.kernel_devices). При непустом proxy_domains не действует: домен с российским
    # адресом ушёл бы мимо VPN.
    kernel_direct: bool = False
    # Только в Selective. Прямой выход у стандартных портов RustDesk требует согласия.
    rustdesk_direct: bool = False
    conn_idle_s: int = 120
    home_country: str = "RU"
    cloudflare_tcp_ports: list[str] = field(
        default_factory=lambda: ["2053", "2083", "2087", "2096", "8443"]
    )
    discord_udp_ports: list[str] = field(
        default_factory=lambda: ["19294-19344", "50000-50100"]
    )


@dataclass
class Zapret2:
    """Дополнительный прямой путь для выбранных HTTPS-доменов; сначала проверка."""

    mode: str = "off"
    domains: list[str] = field(default_factory=lambda: [
        "domain:youtube.com", "domain:googlevideo.com", "domain:youtubei.googleapis.com",
        "domain:youtube-nocookie.com",
    ])
    binary: str = desync_schema.DEFAULTS["binary"]
    lua_dir: str = desync_schema.DEFAULTS["lua_dir"]
    strategy: str = "multisplit"
    queue_num: int = 200
    probe_port: int = 19999
    # Адреса задаёт владелец: страница и файл видеосети. Пусто — остаётся VPN.
    probe_urls: list[str] = field(default_factory=list)
    youtube_transport_probe: bool = False
    flowseal_exclude_domains: list[str] = field(default_factory=list)
    check_seconds: int = 180
    retry_seconds: int = 300
    daily_probe_mb: int = 256
    observe_synack: bool = False
    observe_reply_packets: int = 0
    engine: str = "off"
    engine_profile: str = "seqovl"
    engine_queue: int = 200
    engine_offload: bool = True
    blob_dir: str = ""

    @property
    def probe_enabled(self) -> bool:
        return self.mode in ("selective", "compare")

    @property
    def selected_enabled(self) -> bool:
        return self.probe_enabled or self.mode == "standalone"


@dataclass
class Media:
    """Отдельный выход для видео YouTube (п. 348). off — как раньше. best — новые соединения к
    youtube_domains идут через сервер с лучшим свежим замером, остальной трафик не меняется.
    Один поток TLS не делится между серверами, видео на шлюзе не кэшируется. Страница и видео
    идут через один выход: ссылку на видео YouTube выдаёт для адреса, с которого открыта страница
    (п. 354)."""

    youtube_mode: str = "off"
    youtube_domains: list[str] = field(default_factory=lambda: [
        "domain:googlevideo.com", "domain:youtube.com", "domain:youtubei.googleapis.com",
        "domain:youtube-nocookie.com",
    ])
    # Замер старше этого не даёт права быть выходом видео. Запасные участники проверяются раз в
    # 6 ч (daemon.YOUTUBE_OTHERS), поэтому меньше 12 ч срок не бывает: иначе почти все были бы
    # без свежего замера.
    youtube_sample_ttl_minutes: int = 720
    youtube_hold_minutes: int = 10  # плановая смена выхода — не чаще
    # Дополнительные проверки кандидатов в режиме best (п. 353): как часто и сколько МБ трафика
    # в сутки на них можно потратить; 0 — только обычные проверки [speed].
    youtube_check_minutes: int = 60
    youtube_daily_probe_mb: int = 256
    youtube_sign_url: str = ""  # HTTPS-страница ролика для проверки допуска в best


# Ещё шифрованные резолверы для bootstrap-DNS (0.1.18, ТЗ R4a; 0.2.0): другие операторы и
# адреса. Яндекс и Quad9 — по DNS-over-TLS (tls://, порт 853): по IP их DoH отвечает только по
# HTTP/2, а клиент XGW (стандартная библиотека) говорит HTTP/1.1 — проверено 26.10.2026, как и
# сертификаты по IP у всех четырёх. Яндекс здесь и в bootstrap: у конфига со своим списком
# bootstrap (из прежнего примера, с udp://77.88.8.8) шифрованный российский резолвер тоже есть.
DEFAULT_PROXY_DNS = (
    "https://1.1.1.1/dns-query",
    "https://8.8.8.8/dns-query",
)
DEFAULT_BOOTSTRAP = (*DEFAULT_PROXY_DNS, "tls://77.88.8.8")
DEFAULT_BOOTSTRAP_EXTRA = (
    "tls://77.88.8.8",
    "https://94.140.14.140/dns-query",
    "https://185.222.222.222/dns-query",
    "tls://9.9.9.11",
)
# Прежние умолчания (до 0.2.0): такой список в конфиге — копия примера, а не выбор человека, и
# заменяется нынешним умолчанием (_modernize_dns). Обычный UDP к 77.88.8.8 провайдер
# перехватывает и подменяет ответ на имя из реестра блокировок.
OLD_DEFAULT_BOOTSTRAP = ["https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query", "udp://77.88.8.8"]
OLD_DEFAULT_BOOTSTRAP_EXTRA = [
    "https://94.140.14.140/dns-query",
    "https://185.222.222.222/dns-query",
    "https://9.9.9.9:5053/dns-query",
]
# DNS для direct_domains в конфиге Xray: DoH Яндекса по IP — запрос идёт выходом direct, как
# и обычный UDP раньше, но провайдер его не подменит (Xray говорит DoH по HTTP/2; проверено
# на Xray 26.10.21). До 0.2.0 — обычный UDP к тому же адресу.
DEFAULT_DIRECT_DNS = "https://77.88.8.8/dns-query"
OLD_DEFAULT_DIRECT_SERVERS = ["77.88.8.8"]


@dataclass
class Dns:
    proxy_servers: list[str] = field(default_factory=lambda: list(DEFAULT_PROXY_DNS))
    direct_servers: list[str] = field(default_factory=lambda: [DEFAULT_DIRECT_DNS])
    bootstrap: list[str] = field(default_factory=lambda: list(DEFAULT_BOOTSTRAP))
    # Дополнительные резолверы — после bootstrap; монитор проверяет все раз в
    # bootstrap_check_minutes (итог — в diag и событиях), а отказавшие резолвер пробует
    # последними.
    bootstrap_extra: list[str] = field(default_factory=lambda: list(DEFAULT_BOOTSTRAP_EXTRA))
    bootstrap_check_minutes: int = 30
    query_strategy: str = "auto"
    suppress_doh_discovery: bool = True
    protection: str = "auto"

    @property
    def xray_query_strategy(self) -> str:
        # Legacy values used Xray's default dual-stack strategy.
        return "UseIP" if self.query_strategy in ("PreferIPv4", "AsIs") else self.query_strategy

    @property
    def resolvers(self) -> list[str]:
        """bootstrap и bootstrap_extra без повторов — все резолверы, по порядку."""
        return list(dict.fromkeys([*self.bootstrap, *self.bootstrap_extra]))


# Базовый стабильный выпуск Xray-core для Linux. Установщик и `xgw update-xray`
# используют этот тег. `xgw diag` также принимает выпуск, проверенный шлюзом
# штатным обновлением. Контрольные суммы Linux-архивов в xraycore/binary.py.
XRAY_VERSION = "26.11.9"


XHTTP_XMUX_FIELDS = ("maxConcurrency", "cMaxReuseTimes", "hMaxRequestTimes", "hMaxReusableSecs")


@dataclass
class XraySection:
    version: str = XRAY_VERSION
    metrics_port: int = 10086
    socks_port: int = 10808
    http_port: int = 10809
    probe_port_base: int = 20001
    xhttp_xmux: dict[str, str] = field(default_factory=dict)


# Единственная версия sing-box, с которой работает XGW (ASSUMPTIONS, п. 197): её ставят
# установка и `xgw update-singbox`, другую `xgw diag` считает ошибкой. Поля конфига проверены
# на этом выпуске.
SINGBOX_VERSION = "1.14.7"
CORE_MODES = ("auto", "xray", "sing-box")


@dataclass
class CoreSection:
    # Второе ядро — sing-box (generator/singbox.py): Xray остаётся точкой входа всего трафика,
    # а серверы, которые ведёт sing-box, подключены к Xray через его локальные входы.
    # auto — ядро и профиль обхода выбираются сами (generator/profiles.py); xray — только Xray
    # (серверы, которые умеет только sing-box, пропускаются); sing-box — sing-box для всех
    # серверов, которые он умеет.
    mode: str = "auto"
    # Пробовать мультиплексирование с паддингом (multiplex h2mux) серверу, который «замерзает».
    mux_padding: bool = True
    # Первый порт локальных входов sing-box на 127.0.0.1 — по одному на вариант сервера.
    port_base: int = 22001
    # Начальный порт Clash API; поколения получают свободный соседний порт и свой пароль.
    api_port: int = 10087


@dataclass
class Apply:
    restart_window: str = "04:00-05:00"


@dataclass
class Watchdog:
    interval_s: int = 20
    fail_threshold: int = 3
    wan_check: str = "ya.ru:443"
    # Ещё адреса проверки провайдера (0.1.18, ТЗ R3): «нет провайдера» (WAN_DOWN) — только
    # когда не отвечает ни один из wan_check и этих.
    wan_checks: list[str] = field(default_factory=lambda: ["vk.com:443", "mail.ru:443"])
    # Проверка с учётом трафика: сквозная проба не прошла, а через выбранный сервер за
    # busy_window_s пришло не меньше busy_bytes — проба опоздала в очереди забитого канала,
    # провал не засчитывается (VPN_IMPROVEMENT_PLAN §2.3).
    busy_window_s: int = 10
    busy_bytes: int = 1048576
    traffic_metrics_grpc: bool = False


@dataclass
class StatusConf:
    lan_page: bool = False
    token: str = ""


@dataclass
class Notify:
    desktop: bool = True
    min_interval_min: int = 10


@dataclass
class PanelConf:
    enabled: bool = True
    port: int = 8781
    # API приложения XGW для Android (watch/appapi.py): на 127.0.0.1, наружу — через Funnel.
    app_port: int = 8782


@dataclass
class Managed:
    """Что пришло не из config.toml, а из panel.json (добавлено кнопкой в панели)."""

    subscriptions: list[str] = field(default_factory=list)  # имена подписок
    links: list[str] = field(default_factory=list)
    # Отпечатки серверов, которые в конфиг Xray не попадают: отключённые остаются
    # в списке панели, убранные из него исчезают.
    disabled: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    # Подписки config.toml, убранные в панели или окне (п. 337): в subscriptions их нет,
    # запись в config.toml цела — «Вернуть» снимает отметку. Имя → адрес (для маски в панели).
    hidden: dict[str, str] = field(default_factory=dict)
    # MAC устройств, пущенных мимо VPN в панели: аренда и bypass_hosts добавлены
    # из panel.json. Устройства, заданные в config.toml, сюда не попадают.
    devices: list[str] = field(default_factory=list)
    # Устройства со своим сервером (Ф4): адрес IPv4 → отпечаток сервера. Аренда добавлена из
    # panel.json; остальные устройства — через основной сервер.
    routes: dict[str, str] = field(default_factory=dict)
    # Устройства, чьи соединения с российскими адресами идут ядром мимо Xray (Ф6): адреса
    # IPv4, аренда добавлена из panel.json.
    kernel_devices: list[str] = field(default_factory=list)
    # Приоритет серверов: отпечаток → "high" или "low"; остальные — средние (priority.py).
    priority: dict[str, str] = field(default_factory=dict)
    # Ядро, закреплённое за сервером: отпечаток → "xray" или "sing-box"; остальные — auto.
    core: dict[str, str] = field(default_factory=dict)
    # Основной сервер включён или выключен в панели (speed.sticky); None — как в config.toml.
    sticky: bool | None = None
    mobile_lists: bool = False
    # Российские адреса мимо Xray у самой машины и контейнеров включены или выключены в панели
    # (routing.kernel_direct); None — как в config.toml.
    kernel_direct: bool | None = None
    # Бесплатный пул из панели: режим (None — как в config.toml) и сервер, выбранный вручную
    # (id варианта, 32 hex; пусто — выбирает шлюз).
    free_pool_mode: str | None = None
    free_pool_pin: str = ""
    free_pool_selection: dict[str, str] | None = None
    # Имя шлюза в tailnet, для которого панель включила Serve (панель по tailnet, Т2);
    # пусто — не включала. Только тогда панель принимает Host «имя:8443».
    tailscale_serve: str = ""
    # Маршрут Tailscale выбран в панели (tailscale.route); None — как в config.toml.
    tailscale_route: str | None = None
    # Имя шлюза, для которого панель включила Funnel (API приложения, А1); пусто — нет.
    tailscale_funnel: str = ""
    # Устройства tailnet (адреса 100.x), что выходят в интернет через шлюз напрямую, мимо
    # Xray (выходной узел, ASSUMPTIONS п. 230); остальные — через Xray.
    tailscale_direct: list[str] = field(default_factory=list)


@dataclass
class Config:
    network: Network = field(default_factory=Network)
    capture: Capture = field(default_factory=Capture)
    subscriptions: list[Subscription] = field(default_factory=list)
    manual: Manual = field(default_factory=Manual)
    filters: Filters = field(default_factory=Filters)
    probe: Probe = field(default_factory=Probe)
    speed: Speed = field(default_factory=Speed)
    fragment: Fragment = field(default_factory=Fragment)
    routing: Routing = field(default_factory=Routing)
    media: Media = field(default_factory=Media)
    zapret2: Zapret2 = field(default_factory=Zapret2)
    # Canonical policy is resolved once, before runtime validation. It is never serialized
    # into public state (probe URLs can contain credentials).
    desync: dict = field(default_factory=dict, init=False, repr=False)
    dns: Dns = field(default_factory=Dns)
    xray: XraySection = field(default_factory=XraySection)
    core: CoreSection = field(default_factory=CoreSection)
    apply: Apply = field(default_factory=Apply)
    watchdog: Watchdog = field(default_factory=Watchdog)
    status: StatusConf = field(default_factory=StatusConf)
    notify: Notify = field(default_factory=Notify)
    panel: PanelConf = field(default_factory=PanelConf)
    tailscale: TailscaleConf = field(default_factory=TailscaleConf)
    tray: TrayConf = field(default_factory=TrayConf)
    free_pool: FreePoolConf = field(default_factory=FreePoolConf)
    managed: Managed = field(default_factory=Managed)


_SECTIONS = {
    "network": Network,
    "capture": Capture,
    "manual": Manual,
    "filters": Filters,
    "probe": Probe,
    "speed": Speed,
    "fragment": Fragment,
    "routing": Routing,
    "media": Media,
    "zapret2": Zapret2,
    "dns": Dns,
    "xray": XraySection,
    "core": CoreSection,
    "apply": Apply,
    "watchdog": Watchdog,
    "status": StatusConf,
    "notify": Notify,
    "panel": PanelConf,
    "tailscale": TailscaleConf,
    "tray": TrayConf,
    "free_pool": FreePoolConf,
}


def load(path: Path | str, *, ignore_pool_selection: bool = False) -> tuple[Config, list[str]]:
    path = Path(path)
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ConfigError(f"конфиг не найден: {path}") from exc
    except PermissionError as exc:
        # В конфиге подписка, поэтому его права — 0600 root.
        raise ConfigError(f"нет доступа к {path} — запустите команду через sudo") from exc
    except OSError as exc:
        raise ConfigError(f"конфиг не читается: {path}: {exc}") from exc
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
        raise ConfigError(f"ошибка чтения TOML: {path}: {exc}") from exc

    warnings: list[str] = []
    kwargs: dict[str, object] = {}
    for key, value in data.items():
        if key in ("zapret2", "desync"):
            continue  # strict versioned policy; do not silently discard unknown fields
        if key == "subscriptions":
            subs: list[Subscription] = []
            if isinstance(value, list):
                for item in value:
                    subs.append(_build_section(Subscription, item, "subscriptions", warnings))
            else:
                warnings.append("subscriptions должен быть массивом таблиц [[subscriptions]]")
            kwargs["subscriptions"] = subs
        elif key in _SECTIONS:
            kwargs[key] = _build_section(_SECTIONS[key], value, key, warnings)
        else:
            warnings.append(f"неизвестная секция [{key}] проигнорирована")
    config = Config(**kwargs)  # type: ignore[arg-type]
    warnings.extend(_merge_managed(config, managed_file.path_for(path),
                                   legacy_zapret=data.get("zapret2", {}),
                                   desync=data.get("desync"),
                                   ignore_pool_selection=ignore_pool_selection))
    requested_zapret = asdict(config.zapret2)
    warnings.extend(_validate(config))
    if asdict(config.zapret2) != requested_zapret:
        # Disabling selective here could implicitly enable engine=auto on the same queue.
        # A migrated policy must be accepted as a whole, never silently substituted.
        raise ConfigError("desync: runtime rejected policy; check zapret2 network prerequisites")
    return config, warnings


def _merge_managed(cfg: Config, path: Path, *, legacy_zapret: dict | None = None,
                   desync: dict | None = None, ignore_pool_selection: bool = False) -> list[str]:
    """Дополняет конфиг тем, что добавлено из панели (panel.json рядом с config.toml)."""
    data, error = managed_file.load(path)
    # panel.json now contains routing policy. An unreadable file cannot safely fall back
    # to TOML: that could enable a different mode. Preserve the running configuration.
    if error:
        raise ConfigError(error)
    warnings = [error] if error else []
    names = {sub.name for sub in cfg.subscriptions}
    # Убранные в панели подписки config.toml: имя остаётся занятым (панель не добавит другую
    # с тем же именем), серверов и запросов у неё нет, пока её не вернут.
    hidden = set(data["hidden_subscriptions"])
    cfg.managed.hidden = {sub.name: sub.url for sub in cfg.subscriptions if sub.name in hidden}
    cfg.subscriptions = [sub for sub in cfg.subscriptions if sub.name not in hidden]
    for item in data["subscriptions"]:
        if item["name"] in names:
            warnings.append(
                f"подписка «{item['name']}» из панели пропущена: такое имя уже есть в config.toml"
            )
            continue
        names.add(item["name"])
        cfg.subscriptions.append(Subscription(
            name=item["name"], url=item["url"], user_agent=item["user_agent"],
            headers=item.get("headers") or {},
            refresh_minutes=item["refresh_minutes"], allow_http=item["allow_http"],
        ))
        cfg.managed.subscriptions.append(item["name"])
    for link in data["links"]:
        if link not in cfg.manual.links:
            cfg.manual.links.append(link)
            cfg.managed.links.append(link)
    cfg.managed.disabled = list(data["disabled"])
    cfg.managed.removed = list(data["removed"])
    cfg.managed.mobile_lists = data.get("mobile_lists") is True
    cfg.managed.priority = dict(data["priority"])
    cfg.managed.core = dict(data["core"])
    if data["sticky"] is not None:
        cfg.speed.sticky = cfg.managed.sticky = data["sticky"]
    if data["kernel_direct"] is not None:
        cfg.routing.kernel_direct = cfg.managed.kernel_direct = data["kernel_direct"]
    if data["free_pool_mode"] is not None:
        cfg.free_pool.mode = cfg.managed.free_pool_mode = data["free_pool_mode"]
    selection = cfg.managed.free_pool_selection = data["free_pool_selection"]
    if selection is not None and not ignore_pool_selection:
        cfg.free_pool.region, cfg.free_pool.region_policy = selection["region"], selection["policy"]
    cfg.managed.free_pool_pin = data["free_pool_pin"]
    cfg.managed.tailscale_serve = data["tailscale"]["serve"]
    cfg.managed.tailscale_funnel = data["tailscale"]["funnel"]
    cfg.managed.tailscale_direct = [item["ip"] for item in data["tailscale"]["direct"]]
    if data["tailscale"]["route"] is not None:
        cfg.tailscale.route = cfg.managed.tailscale_route = data["tailscale"]["route"]
    warnings.extend(_merge_devices(cfg, data["devices"]))
    warnings.extend(_merge_devices(cfg, data["routes"], routes=True))
    warnings.extend(_merge_devices(cfg, data["kernel_devices"], kernel=True))
    try:
        legacy = desync_schema.validate_patch(
            asdict(cfg.zapret2) if legacy_zapret is None else legacy_zapret)
        base_policy = desync_schema.resolve(legacy, desync)
        if data["desync"] is not None:
            # A complete panel policy deliberately overrides the lower-priority TOML.
            # Conflicts within one document are rejected by managed.load()/resolve().
            cfg.desync = desync_schema.resolve(data["zapret2"], data["desync"])
        else:
            combined = desync_schema.flatten(base_policy)
            combined.update(data["zapret2"])
            cfg.desync = desync_schema.migrate(combined)
        cfg.zapret2 = Zapret2(**desync_schema.project(cfg.desync))
    except desync_schema.PolicyError as exc:
        raise ConfigError(str(exc)) from exc
    return warnings


def _merge_devices(
    cfg: Config, devices: list[dict], *, routes: bool = False, kernel: bool = False,
) -> list[str]:
    """Устройства из панели: статическая аренда и запись в bypass_hosts (мимо VPN), в
    managed.routes (routes — свой сервер) либо в managed.kernel_devices (kernel — российские
    адреса мимо Xray). Устройству мимо VPN ни то, ни другое не нужно: в Xray оно не попадает.

    То, что уже есть в config.toml, главнее: совпадающую аренду не дублируем, а
    конфликтующую (тот же MAC с другим адресом или тот же адрес у другого MAC)
    пропускаем с предупреждением.
    """
    warnings: list[str] = []
    lease_ip: dict[str, str] = {}
    for entry in cfg.network.static_leases:
        parts = [part.strip() for part in entry.split(",")]
        if len(parts) > 1:
            lease_ip[parts[0].lower().replace("-", ":")] = parts[1]
    listed = {host.strip().lower().replace("-", ":") for host in cfg.network.bypass_hosts}
    for device in devices:
        mac, ip, name = device["mac"], device["ip"], device["name"]
        if mac in listed or ((routes or kernel) and ip in listed):
            continue  # уже мимо VPN (MAC или адрес в bypass_hosts) — в Xray не попадает
        if lease_ip.get(mac, ip) != ip or any(
            other != mac and taken == ip for other, taken in lease_ip.items()
        ):
            warnings.append(
                f"устройство {mac} из панели пропущено: MAC или адрес {ip} уже заняты "
                "в network.static_leases"
            )
            continue
        if mac not in lease_ip:
            cfg.network.static_leases.append(f"{mac},{ip}" + (f",{name}" if name else ""))
            lease_ip[mac] = ip
        if routes:
            cfg.managed.routes[ip] = device["server"]
            continue
        if kernel:
            cfg.managed.kernel_devices.append(ip)
            continue
        cfg.network.bypass_hosts.append(mac)
        listed.add(mac)
        cfg.managed.devices.append(mac)
    return warnings


def probe_bytes(url: str) -> int | None:
    """Размер пробы в байтах, если он известен заранее: записан в URL (…?bytes=65536)
    либо это файл по умолчанию. Для прочих адресов размер узнаёт сквозная проверка."""
    if url in KNOWN_PROBE_SIZES:
        return KNOWN_PROBE_SIZES[url]
    values = parse_qs(urlsplit(url).query).get("bytes")
    if not values:
        return None
    try:
        return int(values[0])
    except ValueError:
        return None


# Ключи прежних версий, которые больше ничего не значат: в config.toml у заказчика они
# остаются, предупреждение объясняет почему, а не называет их «неизвестными». Установка
# выключает такие строки сама (retire_obsolete).
_DROPPED: dict[str, dict[str, str]] = {
    "notify": dict.fromkeys(
        ("telegram_bot_token", "telegram_chat_id", "commands", "telegram_api"),
        "Telegram в XGW больше нет",
    ),
    # Четвёртый аудит 0.2.0 (ASSUMPTIONS п. 253): API Xray — сокет, к порту мог подключиться
    # любой процесс машины.
    "xray": {"api_port": "API Xray слушает сокет /run/xgw-xray/api.sock, а не порт"},
    "free_pool": {"vpnjantit_refresh_min": "VPNJantit из бесплатного пула убран"},
}
_TABLE = re.compile(r"^[ \t]*\[[ \t]*([A-Za-z0-9_.-]+)[ \t]*\][ \t]*(#.*)?$")
_ARRAY_TABLE = re.compile(r"^[ \t]*\[\[")
_BARE_KEY = re.compile(r"^[ \t]*([A-Za-z0-9_-]+)[ \t]*=")


def _version_ignored(value: str) -> bool:
    """xray.version, о котором предупреждает _validate: «не учитывается»."""
    return value.strip().lstrip("vV") != XRAY_VERSION and value.strip() not in ("", "latest")


def retire_obsolete(text: str) -> tuple[str, list[str]]:
    """Выключает (комментирует) в тексте config.toml строки, о которых XGW предупреждает при
    каждом запуске, хотя они ничего не значат: Telegram и xray.api_port (_DROPPED) и
    xray.version другой версии. Заказчик файлы не правит, а предупреждения в каждом
    `xgw status` мешают (отчёт перепроверки 0.2.0, наблюдение 3). Значения остаются в
    комментарии — ничего не теряется.

    Возвращает новый текст и имена выключенных ключей. Трогаются только строки `ключ = …` в
    своей таблице; итог проверяется разбором TOML — он должен совпасть с прежним без этих
    ключей. Не совпал (значение в несколько строк, ключ в кавычках, таблица в строку) — текст
    остаётся как был, предупреждение — тоже."""
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError:
        return text, []
    wanted: set[tuple[str, str]] = set()
    for section, names in _DROPPED.items():
        table = data.get(section)
        if isinstance(table, dict):
            wanted.update((section, name) for name in names if name in table)
    xray = data.get("xray")
    if isinstance(xray, dict) and isinstance(xray.get("version"), str) and _version_ignored(
            xray["version"]):
        wanted.add(("xray", "version"))
    if not wanted:
        return text, []
    section: str | None = ""
    retired: list[tuple[str, str]] = []
    lines: list[str] = []
    for line in text.splitlines(keepends=True):
        header = _TABLE.match(line.rstrip("\r\n"))
        if _ARRAY_TABLE.match(line):
            section = None
        elif header:
            section = header.group(1)
        else:
            key = _BARE_KEY.match(line)
            if key and section is not None and (section, key.group(1)) in wanted:
                stripped = line.lstrip(" \t")
                indent = line[:len(line) - len(stripped)]
                lines.append(f"{indent}# не используется: {stripped}")
                retired.append((section, key.group(1)))
                continue
        lines.append(line)
    changed = "".join(lines)
    expected = {name: dict(value) if isinstance(value, dict) else value
                for name, value in data.items()}
    for section_name, name in retired:
        expected[section_name].pop(name, None)
    try:
        if tomllib.loads(changed) != expected or len(retired) != len(wanted):
            return text, []
    except tomllib.TOMLDecodeError:
        return text, []
    return changed, [f"{section_name}.{name}" for section_name, name in retired]


def _build_section(cls, data: object, section: str, warnings: list[str]):
    if not isinstance(data, dict):
        warnings.append(f"секция [{section}] не является таблицей — значения по умолчанию")
        return cls()
    defaults = cls()
    known = {f.name for f in fields(cls)}
    values: dict[str, object] = {}
    for name, value in data.items():
        if section == "dns" and name == "protection" and value not in ("auto", "strict", "manual"):
            raise ConfigError("dns.protection: ожидается auto, strict или manual")
        if name in _DROPPED.get(section, ()):
            reason = _DROPPED[section][name]
            warnings.append(f"{section}.{name}: {reason} — строку можно удалить")
            continue
        if name not in known:
            warnings.append(f"неизвестный ключ {section}.{name} проигнорирован")
            continue
        if _type_ok(value, getattr(defaults, name)):
            values[name] = value
        elif section == "dns" and data.get("protection") == "strict":
            raise ConfigError(f"dns.{name}: неверный тип в режиме strict")
        else:
            warnings.append(f"{section}.{name}: неверный тип — оставлено значение по умолчанию")
    return cls(**values)


def _type_ok(value: object, default: object) -> bool:
    if isinstance(default, bool):
        return isinstance(value, bool)
    if isinstance(default, int):
        return isinstance(value, int) and not isinstance(value, bool)
    if isinstance(default, str):
        return isinstance(value, str)
    if isinstance(default, list):  # все списки в конфиге — списки строк
        return isinstance(value, list) and all(isinstance(item, str) for item in value)
    if isinstance(default, dict):  # headers: строка → строка
        return isinstance(value, dict) and all(isinstance(item, str) for item in value.values())
    return True


def parse_seconds(value: str) -> int | None:
    """«30s», «10m», «1h» → секунды; None — не разобрать."""
    match = re.fullmatch(r"(\d+)([smh])", value)
    if not match:
        return None
    return int(match.group(1)) * {"s": 1, "m": 60, "h": 3600}[match.group(2)]


def _validate_core(core: CoreSection) -> list[str]:
    """[core]: неизвестный режим — auto; порты — в своих пределах (иначе по умолчанию)."""
    warnings: list[str] = []
    defaults = CoreSection()
    mode = core.mode.strip().lower()
    if mode not in CORE_MODES:
        warnings.append(
            f'core.mode = "{core.mode}": ожидается auto, xray или sing-box — используется auto'
        )
        mode = defaults.mode
    core.mode = mode
    if not 1024 <= core.port_base <= 60000:
        warnings.append(
            f"core.port_base={core.port_base}: ожидается 1024–60000 — используется "
            f"{defaults.port_base}"
        )
        core.port_base = defaults.port_base
    if not 1024 <= core.api_port <= 65535:
        warnings.append(
            f"core.api_port={core.api_port}: ожидается 1024–65535 — используется "
            f"{defaults.api_port}"
        )
        core.api_port = defaults.api_port
    return warnings


def _port_list(values: list[str]) -> list[str]:
    result = []
    for value in values:
        match = re.fullmatch(r"(\d+)(?:-(\d+))?", value.strip())
        if not match:
            continue
        low, high = int(match.group(1)), int(match.group(2) or match.group(1))
        if 1 <= low <= high <= 65535:
            result.append(f"{low}-{high}" if low != high else str(low))
    return result


def _validate_desync(cfg: Config) -> list[str]:
    warnings = []
    network = cfg.network
    if network.quic_mode and network.effective_quic_mode != network.quic_mode.strip().lower():
        warnings.append("network.quic_mode: ожидается reject, noise или proxy — block_quic")
        network.quic_mode = ""
    if not 2 <= network.noise_count <= 4:
        warnings.append("network.noise_count: ожидается 2–4 — 3")
        network.noise_count = 3
    for name, low, high in (("noise_packet", 64, 1200), ("noise_delay", 5, 15)):
        value = getattr(network, name)
        match = re.fullmatch(r"(\d+)(?:-(\d+))?", value)
        valid = bool(
            match and low <= int(match.group(1)) <= int(match.group(2) or match.group(1)) <= high
        )
        if not valid:
            default = getattr(Network(), name)
            warnings.append(f"network.{name}: ожидается диапазон {low}–{high} — {default}")
            setattr(network, name, default)
    endpoints = []
    for endpoint in network.stun_servers:
        try:
            parsed = urlsplit("//" + endpoint)
            valid = (bool(parsed.hostname) and parsed.port is not None
                     and not parsed.path and not parsed.query and not parsed.fragment)
        except ValueError:
            valid = False
        if valid:
            endpoints.append(endpoint)
        else:
            warnings.append(f"network.stun_servers: «{endpoint}» пропущен")
    network.stun_servers = endpoints or list(DEFAULT_STUN_SERVERS)
    networks = []
    for value in cfg.capture.reserved_cidrs:
        try:
            networks.append(str(ipaddress.ip_network(value.strip(), strict=False)))
        except ValueError:
            warnings.append(f"capture.reserved_cidrs: «{value}» — не сеть; пропущено")
    cfg.capture.reserved_cidrs = networks or list(DEFAULT_RESERVED_CIDRS)
    for name in ("cloudflare_tcp_ports", "discord_udp_ports"):
        values = _port_list(getattr(cfg.routing, name))
        if len(values) != len(getattr(cfg.routing, name)):
            warnings.append(f"routing.{name}: недопустимые порты пропущены")
        setattr(cfg.routing, name, values)
    if cfg.dns.xray_query_strategy not in ("auto", "UseIPv4", "UseIP"):
        warnings.append("dns.query_strategy: ожидается auto, UseIPv4 или UseIP — auto")
        cfg.dns.query_strategy = "auto"
    return warnings


def service_ports(cfg: Config) -> dict[str, int]:
    """Порты на 127.0.0.1, которые слушают сам XGW и его ядра (кроме проверок Xray и мостов
    sing-box — они раздаются по порядку). Их не занимают ни probe-inbounds Xray, ни входы
    sing-box: иначе ядро не запустилось бы с «address already in use» (аудит, F-04)."""
    return {
        "capture.tproxy_port": cfg.capture.tproxy_port,
        "xray.metrics_port": cfg.xray.metrics_port,
        "xray.socks_port": cfg.xray.socks_port,
        "xray.http_port": cfg.xray.http_port,
        "panel.port": cfg.panel.port,
        "panel.app_port": cfg.panel.app_port,
        "core.api_port": cfg.core.api_port,
        **({"zapret2.probe_port": cfg.zapret2.probe_port}
           if cfg.zapret2.probe_enabled else {}),
    }


def _validate_free_pool(pool: FreePoolConf) -> list[str]:
    warnings: list[str] = []
    defaults = FreePoolConf()
    if pool.mode not in FREE_POOL_MODES:
        warnings.append(f"free_pool.mode={pool.mode}: ожидается off, observe или on — off")
        pool.mode = defaults.mode
    if pool.region not in FREE_POOL_REGIONS:
        warnings.append(f"free_pool.region={pool.region}: ожидается EU, US, ASIA или auto — EU")
        pool.region = defaults.region
    if pool.region_policy not in FREE_POOL_POLICIES:
        warnings.append("free_pool.region_policy: ожидается strict или preferred — strict")
        pool.region_policy = defaults.region_policy
    if pool.geo_ttl_seconds <= 0:
        warnings.append("free_pool.geo_ttl_seconds: ожидается положительный срок — 21600")
        pool.geo_ttl_seconds = defaults.geo_ttl_seconds
    bad = [item for item in pool.fallback_regions if item not in FREE_POOL_REGIONS[:3]]
    if bad:
        warnings.append(f"free_pool.fallback_regions: {', '.join(bad)} пропущены")
        pool.fallback_regions = [item for item in pool.fallback_regions if item not in bad]
    retired = [item for item in pool.providers if item in RETIRED_POOL_PROVIDERS]
    if retired:
        warnings.append("free_pool.providers: VPNJantit из бесплатного пула убран — "
                        "из списка его можно удалить")
    unknown = [item for item in pool.providers
               if item not in FREE_POOL_PROVIDERS and item not in RETIRED_POOL_PROVIDERS]
    if unknown:
        warnings.append(f"free_pool.providers: неизвестные {', '.join(unknown)} пропущены")
    pool.providers = [item for item in pool.providers if item in FREE_POOL_PROVIDERS]
    for name, low, high in (
        ("vpngate_refresh_min", 5, 1440), ("vpnbook_refresh_min", 15, 1440),
        ("lists_refresh_min", 30, 1440), ("checks_per_step", 1, 8),
        ("list_checks_per_step", 0, 16),
        ("budget_mb", 64, 10240), ("health_reserved_mb", 16, 10240), ("emergency_mb", 0, 1024),
        ("max_instances", 1, 8), ("handshakes_per_hour", 0, 60), ("handshakes_per_day", 0, 500),
        ("provider_handshakes_per_hour", 0, 30),
    ):
        value = getattr(pool, name)
        if not low <= value <= high:
            warnings.append(f"free_pool.{name}={value}: ожидается {low}–{high} — "
                            f"{getattr(defaults, name)}")
            setattr(pool, name, getattr(defaults, name))
    if pool.health_reserved_mb > pool.budget_mb:
        warnings.append("free_pool.health_reserved_mb больше budget_mb — резерв = budget_mb")
        pool.health_reserved_mb = pool.budget_mb
    return warnings


def _validate(cfg: Config) -> list[str]:
    """Проверяет значения; опасные для работы исправляет на значения по умолчанию."""
    warnings: list[str] = _validate_free_pool(cfg.free_pool)
    for name in ("include_regex", "exclude_regex", "multiplier_regex"):
        try:
            re.compile(getattr(cfg.filters, name))
        except re.error as exc:
            default = getattr(Filters(), name)
            warnings.append(f"filters.{name}: неверное регулярное выражение ({exc}) — сброшено")
            setattr(cfg.filters, name, default)
    if cfg.filters.max_members < 1:
        warnings.append("filters.max_members должен быть не меньше 1 — используется 1")
        cfg.filters.max_members = 1
    if not 0 <= cfg.filters.new_hold_hours <= 48:
        warnings.append(f"filters.new_hold_hours={cfg.filters.new_hold_hours}: ожидается "
                        "0–48 — используется 6")
        cfg.filters.new_hold_hours = 6
    if cfg.watchdog.busy_window_s < 1:
        warnings.append("watchdog.busy_window_s должен быть не меньше 1 — используется 10")
        cfg.watchdog.busy_window_s = Watchdog().busy_window_s
    if cfg.watchdog.busy_bytes < 1:
        warnings.append("watchdog.busy_bytes должен быть не меньше 1 — используется 1048576")
        cfg.watchdog.busy_bytes = Watchdog().busy_bytes
    if cfg.probe.sampling < 1:
        warnings.append("probe.sampling должен быть не меньше 1 — используется 2")
        cfg.probe.sampling = Probe().sampling
    interval = parse_seconds(cfg.probe.interval)
    if interval is not None and interval < 10:
        warnings.append("probe.interval меньше 10s — Xray не принимает интервал короче")
    if not re.fullmatch(
        r"\s*([01]\d|2[0-3]):[0-5]\d\s*-\s*([01]\d|2[0-3]):[0-5]\d\s*", cfg.apply.restart_window
    ):
        warnings.append(
            f"apply.restart_window={cfg.apply.restart_window}: ожидается ЧЧ:ММ-ЧЧ:ММ — "
            f"используется {Apply().restart_window}"
        )
        cfg.apply.restart_window = Apply().restart_window
    for sub in cfg.subscriptions:
        if not sub.url:
            warnings.append(f"подписка «{sub.name}»: не задан url")
        elif sub.url.lstrip().lower().startswith("http:") and not sub.allow_http:
            warnings.append(
                f"подписка «{sub.name}»: укажите HTTPS или разрешите HTTP для этого адреса"
            )
    if cfg.network.router_mode not in ("ap", "router"):
        warnings.append(f"network.router_mode={cfg.network.router_mode}: допустимо ap или router")
    if cfg.network.ipv6.strip().lower() not in ("off", "proxy"):
        warnings.append(f'network.ipv6={cfg.network.ipv6!r}: допустимо off или proxy; принято off')
    elif cfg.network.ipv6_proxy and not cfg.capture.local:
        warnings.append(
            "network.ipv6 = proxy действует только при capture.local = true: "
            "IPv6 устройств в Wi-Fi шлюз не выдаёт и не пропускает"
        )
    if cfg.capture.fail_mode not in ("closed", "open"):
        warnings.append(f"capture.fail_mode={cfg.capture.fail_mode}: допустимо closed или open")
    if cfg.capture.hold.strip().lower() not in ("block", "direct"):
        warnings.append(
            f"capture.hold={cfg.capture.hold!r}: допустимо block или direct; принято block"
        )
    route = cfg.tailscale.route.strip().lower()
    if route not in ("direct", "vpn"):
        warnings.append(
            f"tailscale.route={cfg.tailscale.route!r}: допустимо direct или vpn; принято direct"
        )
        route = TailscaleConf().route
    cfg.tailscale.route = route
    for name in ("lan_if", "wan_if"):
        value = getattr(cfg.network, name)
        if value and not re.fullmatch(r"[A-Za-z0-9_.-]{1,15}", value):
            warnings.append(f"network.{name}={value!r}: недопустимое имя интерфейса")
    try:
        ipaddress.IPv4Interface(cfg.network.lan_address)
    except ValueError:
        warnings.append(
            f"network.lan_address={cfg.network.lan_address}: ожидается адрес/префикс — "
            f"используется {Network().lan_address}"
        )
        cfg.network.lan_address = Network().lan_address
    if any(not entry.strip() or re.search(r"[\x00-\x1f\x7f-\x9f]", entry)
           for entry in cfg.capture.sniffing_exclude_domains):
        warnings.append("capture.sniffing_exclude_domains: нужны непустые строки без управляющих "
                        "символов — оставлено значение по умолчанию")
        cfg.capture.sniffing_exclude_domains = list(DEFAULT_SNIFFING_EXCLUDE)
    for name in ("mark_proxy", "mark_bypass", "mark_containers"):
        # Метка 0 — это «без метки»: правила перехвата с ней не работают.
        if not 1 <= getattr(cfg.capture, name) <= 0xFFFFFFFF:
            default = getattr(Capture(), name)
            warnings.append(
                f"capture.{name} должен быть от 1 до 4294967295 — используется {default}"
            )
            setattr(cfg.capture, name, default)
    # 253–255 — системные таблицы default, main и local: маршрут перехвата в main
    # оставил бы машину без сети.
    if not 1 <= cfg.capture.route_table <= 0x7FFFFFFF or cfg.capture.route_table in (253, 254, 255):
        warnings.append(
            f"capture.route_table={cfg.capture.route_table}: нужен номер своей таблицы, "
            f"не 253–255 — используется {Capture().route_table}"
        )
        cfg.capture.route_table = Capture().route_table
    if cfg.capture.mark_proxy == cfg.capture.mark_bypass:
        warnings.append("capture.mark_proxy и capture.mark_bypass совпадают")
    if cfg.capture.mark_containers in (cfg.capture.mark_proxy, cfg.capture.mark_bypass):
        warnings.append(
            "capture.mark_containers совпадает с mark_proxy или mark_bypass — используется "
            f"{Capture().mark_containers}"
        )
        cfg.capture.mark_containers = Capture().mark_containers
    if (
        not 1 <= cfg.capture.tun_route_table <= 0x7FFFFFFF
        or cfg.capture.tun_route_table in (253, 254, 255, cfg.capture.route_table)
    ):
        warnings.append(
            f"capture.tun_route_table={cfg.capture.tun_route_table}: нужен номер своей таблицы, "
            f"не 253–255 и не route_table — используется {Capture().tun_route_table}"
        )
        cfg.capture.tun_route_table = Capture().tun_route_table
    if cfg.capture.method.strip().lower() not in ("tproxy", "tun"):
        warnings.append(
            f"capture.method={cfg.capture.method!r}: допустимо tproxy или tun; принято tproxy"
        )
    elif cfg.capture.tun and not cfg.capture.local:
        warnings.append(
            "capture.method = tun относится к трафику самой машины: при capture.local = false "
            "он ни на что не влияет (сеть Wi-Fi всегда перехватывается через TPROXY)"
        )
    others = {cfg.network.lan_if.strip(), cfg.network.wan_if.strip()} - {""}
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,15}", cfg.capture.tun_name) or (
        cfg.capture.tun_name in others
    ):
        warnings.append(
            f"capture.tun_name={cfg.capture.tun_name!r}: нужно своё имя интерфейса (до 15 "
            f"символов, не карта LAN или WAN) — используется {Capture().tun_name}"
        )
        cfg.capture.tun_name = Capture().tun_name
    if not cfg.probe.user_agent.strip() or not cfg.probe.user_agent.isprintable():
        if cfg.probe.user_agent.strip():
            warnings.append("probe.user_agent: недопустимые символы — используется значение "
                            "по умолчанию")
        cfg.probe.user_agent = DEFAULT_PROBE_UA
    for name in ("interval", "timeout"):
        if not re.fullmatch(r"\d+[smh]", getattr(cfg.probe, name)):
            warnings.append(f"probe.{name}={getattr(cfg.probe, name)}: ожидается, например, 30s")
    warnings.extend(_validate_speed(cfg.speed))
    warnings.extend(_validate_media(cfg.media))
    from .nfqws2 import validate as validate_nfqws2
    from .zapret2 import validate as validate_zapret2

    warnings.extend(_validate_desync(cfg))
    warnings.extend(validate_nfqws2(cfg))
    warnings.extend(validate_zapret2(cfg))
    warnings.extend(_validate_fragment(cfg.fragment))
    warnings.extend(_validate_xhttp_xmux(cfg.xray))
    warnings.extend(_validate_core(cfg.core))
    warnings.extend(_validate_hosts(cfg))
    listening = service_ports(cfg)
    ports = list(listening.values()) + [
        cfg.xray.probe_port_base + i for i in range(cfg.filters.max_members + 8)
    ]
    if len(set(ports)) != len(ports):
        warnings.append("служебные порты и probe-порты пересекаются — проверьте [xray] и [capture]")
    for name, port in {**listening, "probe_port_base": cfg.xray.probe_port_base}.items():
        if not 1 <= port <= 65535:
            warnings.append(f"порт {name}={port} вне диапазона 1–65535")
    if cfg.xray.version.strip().lstrip("vV") != XRAY_VERSION:
        # "latest" стоял в прежнем примере конфига: это не выбор версии, предупреждать не о чем.
        if cfg.xray.version.strip() not in ("", "latest"):
            warnings.append(
                f'xray.version = "{cfg.xray.version}" не учитывается: XGW работает только с '
                f"Xray {XRAY_VERSION}"
            )
        cfg.xray.version = XRAY_VERSION
    return warnings


# Пределы настроек замера скорости: (наименьшее, наибольшее).
_SPEED_LIMITS = {
    "max_mb": (1, 100),
    "max_seconds": (2, 30),
    "unlimited_hours": (0, 168),
    "limited_hours": (0, 168),
    "spare_hours": (0, 168),
    "spare_mb": (1, 100),
    "gain_pct": (0, 1000),
    "hold_minutes": (0, 1440),
    "passive_seconds": (30, 600),
    "passive_mbps": (1, 1000),
    "low_mbps": (1, 1000),
    "low_count": (1, 10),
    "low_minutes": (1, 120),
    "candidates": (1, 20),
    "switch_mbps": (1, 1000),
    "min_mbps": (1, 1000),
    "cooldown_minutes": (1, 1440),
    "episode_mb": (1, 200),
    "guard_daily_mb": (0, 10000),
    "youtube_mbps": (0, 1000),
    "youtube_minutes": (5, 1440),
}


_MEDIA_DOMAIN = re.compile(r"(domain|full):[a-z0-9]([a-z0-9.-]*[a-z0-9])?")


def _validate_media(media: Media) -> list[str]:
    """Сбой настройки не должен ломать VPN: что не подошло — выключается с предупреждением."""
    warnings: list[str] = []
    if media.youtube_mode == "spread":
        warnings.append('media.youtube_mode = "spread" не поддерживается: ссылка на видео выдаётся '
                        "для одного адреса выхода — выключено")
        media.youtube_mode = "off"
    elif media.youtube_mode not in ("off", "best"):
        warnings.append(f"media.youtube_mode={media.youtube_mode!r}: ожидается off или best — "
                        "выключено")
        media.youtube_mode = "off"
    wrong = [item for item in media.youtube_domains if not _MEDIA_DOMAIN.fullmatch(item)]
    if wrong:
        warnings.append("media.youtube_domains: пропущены записи не вида domain:имя или full:имя: "
                        + ", ".join(wrong))
        media.youtube_domains = [item for item in media.youtube_domains if item not in wrong]
    if media.youtube_mode != "off" and not media.youtube_domains:
        warnings.append("media.youtube_domains пуст — выключено")
        media.youtube_mode = "off"
    if (media.youtube_mode != "off" and "domain:googlevideo.com" in media.youtube_domains
            and "domain:youtube.com" not in media.youtube_domains):
        warnings.append("media.youtube_domains: есть видео, но нет youtube.com — страница и видео "
                        "пойдут через разные выходы, YouTube может отказать в видео")
    if not 720 <= media.youtube_sample_ttl_minutes <= 1440:
        warnings.append(f"media.youtube_sample_ttl_minutes={media.youtube_sample_ttl_minutes}: "
                        "ожидается 720–1440 — используется 720")
        media.youtube_sample_ttl_minutes = 720
    if not 1 <= media.youtube_hold_minutes <= 120:
        warnings.append(f"media.youtube_hold_minutes={media.youtube_hold_minutes}: ожидается "
                        "1–120 — используется 10")
        media.youtube_hold_minutes = 10
    if not 15 <= media.youtube_check_minutes <= 360:
        warnings.append(f"media.youtube_check_minutes={media.youtube_check_minutes}: ожидается "
                        "15–360 — используется 60")
        media.youtube_check_minutes = 60
    if not 0 <= media.youtube_daily_probe_mb <= 10000:
        warnings.append(f"media.youtube_daily_probe_mb={media.youtube_daily_probe_mb}: ожидается "
                        "0–10000 — используется 256")
        media.youtube_daily_probe_mb = 256
    url = media.youtube_sign_url
    if url:
        try:
            parts = urlsplit(url)
            valid = (url.isascii() and all(32 < ord(char) < 127 for char in url)
                     and not any(char in url for char in "#\\")
                     and parts.scheme == "https" and parts.netloc.lower() in (
                         "www.youtube.com", "www.youtube.com:443", "youtube.com", "youtube.com:443")
                     and parts.path == "/watch" and bool(parse_qs(parts.query).get("v")))
        except ValueError:
            valid = False
        if not valid:
            warnings.append("media.youtube_sign_url: нужна HTTPS-страница ролика YouTube "
                            "с параметром v — проверка допуска выключена")
            media.youtube_sign_url = ""
    return warnings


def _validate_speed(speed: Speed) -> list[str]:
    warnings: list[str] = []
    for name, (low, high) in _SPEED_LIMITS.items():
        value = getattr(speed, name)
        if not low <= value <= high:
            default = getattr(Speed(), name)
            warnings.append(
                f"speed.{name}={value}: допустимо от {low} до {high} — используется {default}"
            )
            setattr(speed, name, default)
    for name in ("url", "url_fallback", "youtube_speed_url"):
        value = getattr(speed, name).strip()
        if value and urlsplit(value).scheme not in ("http", "https"):
            default = getattr(Speed(), name)
            warnings.append(f"speed.{name}: ожидается http(s)://адрес — используется {default}")
            value = default
        setattr(speed, name, value)
    if not speed.url:
        speed.url, speed.url_fallback = speed.url_fallback, ""
    urls = [url.strip() for url in speed.youtube_urls if url.strip()]
    wrong = [url for url in urls if urlsplit(url).scheme not in ("http", "https")]
    if wrong:
        warnings.append(f"speed.youtube_urls: не http(s)-адреса пропущены: {', '.join(wrong)}")
    speed.youtube_urls = [url for url in urls if url not in wrong]
    if speed.youtube and not speed.youtube_urls:
        warnings.append("speed.youtube_urls пуст — проверка YouTube выключена")
        speed.youtube = False
    if speed.every_hours == 0:
        speed.unlimited_hours = speed.limited_hours = 0
        warnings.append(
            "speed.every_hours = 0: замеры скорости выключены; теперь это ключи "
            "speed.unlimited_hours и speed.limited_hours"
        )
    elif speed.every_hours != -1:
        warnings.append(
            f"speed.every_hours = {speed.every_hours} больше не действует: безлимитные серверы "
            f"замеряются раз в speed.unlimited_hours ({speed.unlimited_hours} ч), "
            f"лимитированные — раз в speed.limited_hours ({speed.limited_hours} ч); строку "
            "можно удалить"
        )
    return warnings


FRAGMENT_MODES = ("auto", "off", "always")


def _span(text: str, low: int, high: int = 99999) -> bool:
    """«N» или «N-M» (N ≤ M, N ≥ low) — так Xray записывает длину кусков и паузу."""
    digits = len(str(high))
    match = re.fullmatch(rf"([0-9]{{1,{digits}}})(?:-([0-9]{{1,{digits}}}))?", text)
    if not match:
        return False
    first = int(match.group(1))
    return low <= first <= int(match.group(2) or first) <= high


def _validate_xhttp_xmux(xray: XraySection) -> list[str]:
    warnings: list[str] = []
    checked: dict[str, str] = {}
    for name in XHTTP_XMUX_FIELDS:
        value = xray.xhttp_xmux.get(name, "").strip()
        if not value:
            continue
        if not _span(value, 0, (1 << 31) - 1):
            warnings.append(f"xray.xhttp_xmux.{name}: нужен диапазон от 0 до 2147483647")
        else:
            checked[name] = value
    if xray.xhttp_xmux.keys() - set(XHTTP_XMUX_FIELDS):
        warnings.append("xray.xhttp_xmux: неизвестные поля пропущены")
    xray.xhttp_xmux = checked
    return warnings


def _validate_fragment(fragment: Fragment) -> list[str]:
    warnings: list[str] = []
    mode = fragment.mode.strip().lower()
    if mode not in FRAGMENT_MODES:
        warnings.append(
            f"fragment.mode={fragment.mode!r}: допустимо auto, off или always; принято auto"
        )
        mode = Fragment().mode
    fragment.mode = mode
    checks = {
        "packets": lambda value: value == "tlshello" or _span(value, 1),
        "length": lambda value: _span(value, 1),
        "interval": lambda value: _span(value, 0),
        "split_packets": lambda value: _span(value, 1),
        "split_length": lambda value: _span(value, 1),
        "split_interval": lambda value: _span(value, 0),
    }
    for name, valid in checks.items():
        value = getattr(fragment, name).strip()
        if not valid(value):
            default = getattr(Fragment(), name)
            warnings.append(
                f"fragment.{name}={getattr(fragment, name)!r}: ожидается, например, "
                f"{default!r} — используется {default!r}"
            )
            value = default
        setattr(fragment, name, value)
    for name, (low, high) in _FRAGMENT_LIMITS.items():
        value = getattr(fragment, name)
        if not low <= value <= high:
            default = getattr(Fragment(), name)
            warnings.append(
                f"fragment.{name}={value}: допустимо от {low} до {high} — используется {default}"
            )
            setattr(fragment, name, default)
    return warnings


_FRAGMENT_LIMITS = {
    "calm_probes": (1, 1000),
    "calm_hours": (1, 168),
    "escalations": (1, 50),
    "escalation_hours": (1, 168),
}


def _host_port(entry: str) -> bool:
    host, sep, port = entry.strip().rpartition(":")
    return bool(sep and host and port.isdigit() and 0 < int(port) < 65536)


def _modernize_dns(dns: Dns) -> None:
    """Миграция в памяти. Не угадываем URL у произвольного DNS оператора или локальной сети."""
    if dns.protection == "manual":
        return
    if [entry.strip() for entry in dns.bootstrap] == OLD_DEFAULT_BOOTSTRAP:
        dns.bootstrap = list(DEFAULT_BOOTSTRAP)
    if [entry.strip() for entry in dns.bootstrap_extra] == OLD_DEFAULT_BOOTSTRAP_EXTRA:
        dns.bootstrap_extra = list(DEFAULT_BOOTSTRAP_EXTRA)
    if [entry.strip() for entry in dns.direct_servers] == OLD_DEFAULT_DIRECT_SERVERS:
        dns.direct_servers = [DEFAULT_DIRECT_DNS]
    for name in ("proxy_servers", "direct_servers", "bootstrap", "bootstrap_extra"):
        entries = getattr(dns, name)
        prefixes = ("udp://",) if name.startswith("bootstrap") else ("", "udp://", "tcp://")
        upgrades = {
            f"{prefix}{urlsplit(url).hostname}{port}": url
            for url in DEFAULT_PROXY_DNS for prefix in prefixes for port in ("", ":53")
        }
        entries[:] = list(dict.fromkeys(upgrades.get(v.strip(), v) for v in entries))


def secure_resolver(entry: str, *, bootstrap: bool = False) -> bool:
    """DoH или bootstrap DoT по IPv4. Имя резолвера не должно требовать системного DNS."""
    if not entry.startswith(("https://", "tls://") if bootstrap else "https://"):
        return False
    if any(ord(c) <= 32 or ord(c) == 127 for c in entry) or any(c in entry for c in "?#@\\"):
        return False
    try:
        parts = urlsplit(entry)
        ipaddress.IPv4Address(parts.hostname or "")
        if parts.port == 0 or parts.netloc.endswith(":"):
            return False
    except ValueError:
        return False
    if parts.scheme == "tls":
        return parts.path in ("", "/")
    return bool(parts.path) and parts.path != "/"


def check_dns_protection(cfg: Config) -> None:
    if cfg.dns.protection != "strict":
        return
    if cfg.network.lan_if.strip() and not cfg.capture.lan:
        raise ConfigError("dns.protection=strict требует capture.lan для настроенной LAN")
    if cfg.capture.fail_mode != "closed" or not cfg.capture.hold_blocks:
        raise ConfigError("dns.protection=strict требует capture.fail_mode=closed и hold=block")
    for name in ("proxy_servers", "direct_servers", "resolvers"):
        entries = getattr(cfg.dns, name)
        bootstrap = name == "resolvers"
        if not entries or not all(secure_resolver(v, bootstrap=bootstrap) for v in entries):
            field_name = "bootstrap и dns.bootstrap_extra" if bootstrap else name
            transports = "DoH или DoT" if bootstrap else "DoH"
            raise ConfigError(
                f"dns.{field_name}: strict требует непустой список {transports} по IPv4"
            )


def _validate_hosts(cfg: Config) -> list[str]:
    """probe.urls, watchdog.wan_checks, dns.bootstrap_extra и пределы других ключей 0.1.18:
    негодная запись пропускается с предупреждением, а не ломает остальные."""
    warnings: list[str] = []
    urls: list[str] = []
    for url in cfg.probe.urls:
        url = url.strip()
        parts = urlsplit(url)
        if parts.scheme not in ("http", "https") or not parts.hostname:
            warnings.append(f"probe.urls: «{url}» — не http(s)://адрес; пропущен")
        elif url != cfg.probe.url and url not in urls:
            urls.append(url)
    cfg.probe.urls = urls
    if not 1 <= cfg.probe.host_pause_minutes <= 1440:
        warnings.append(
            f"probe.host_pause_minutes={cfg.probe.host_pause_minutes}: допустимо от 1 до 1440 "
            f"— используется {Probe().host_pause_minutes}"
        )
        cfg.probe.host_pause_minutes = Probe().host_pause_minutes
    checks: list[str] = []
    for entry in cfg.watchdog.wan_checks:
        if not _host_port(entry):
            warnings.append(f"watchdog.wan_checks: «{entry}» — ожидается хост:порт; пропущен")
        elif entry.strip() not in checks and entry.strip() != cfg.watchdog.wan_check.strip():
            checks.append(entry.strip())
    cfg.watchdog.wan_checks = checks
    _modernize_dns(cfg.dns)
    check_dns_protection(cfg)
    extra: list[str] = []
    for entry in cfg.dns.bootstrap_extra:
        entry = entry.strip()
        if not entry.startswith(("https://", "tls://", "udp://")):
            warnings.append(
                f"dns.bootstrap_extra: «{entry}» — ожидается https://…, tls://… или udp://…; "
                "пропущен"
            )
        elif entry not in extra:
            extra.append(entry)
    cfg.dns.bootstrap_extra = extra
    if not 5 <= cfg.dns.bootstrap_check_minutes <= 1440:
        warnings.append(
            f"dns.bootstrap_check_minutes={cfg.dns.bootstrap_check_minutes}: допустимо от 5 до "
            f"1440 — используется {Dns().bootstrap_check_minutes}"
        )
        cfg.dns.bootstrap_check_minutes = Dns().bootstrap_check_minutes
    if not 1 <= cfg.tailscale.derp_fails <= 100:
        warnings.append(
            f"tailscale.derp_fails={cfg.tailscale.derp_fails}: допустимо от 1 до 100 — "
            f"используется {TailscaleConf().derp_fails}"
        )
        cfg.tailscale.derp_fails = TailscaleConf().derp_fails
    return warnings
