"""Тесты загрузки config.toml: значения по умолчанию, неизвестные ключи, типы."""

from pathlib import Path

import pytest

from xgw.config import (
    XRAY_VERSION,
    Config,
    Media,
    _validate_media,
    load,
    probe_bytes,
    retire_obsolete,
)

EXAMPLE = Path(__file__).resolve().parents[1] / "config.example.toml"


@pytest.mark.parametrize("port", [1, 80, 1023, 65536])
def test_singbox_api_requires_an_unprivileged_port(tmp_path, port):
    path = tmp_path / "config.toml"
    path.write_text(f"[core]\napi_port = {port}\n", encoding="utf-8")
    cfg, warnings = load(path)
    assert cfg.core.api_port == Config().core.api_port
    assert any("core.api_port" in warning and "1024–65535" in warning for warning in warnings)


@pytest.mark.parametrize("port", [1024, 65535])
def test_singbox_api_accepts_unprivileged_port_boundaries(tmp_path, port):
    path = tmp_path / "config.toml"
    path.write_text(f"[core]\napi_port = {port}\n", encoding="utf-8")
    cfg, warnings = load(path)
    assert cfg.core.api_port == port
    assert not any("core.api_port" in warning for warning in warnings)


def test_fragment_and_bbr_defaults_and_bad_values(tmp_path):
    """0.1.11: дробление ClientHello — auto, значения полей freedom.fragment проверены на
    Xray 26.10.21; BBR включён. Неверное — значение по умолчанию с предупреждением."""
    cfg = Config()
    assert (cfg.fragment.mode, cfg.fragment.packets, cfg.fragment.length,
            cfg.fragment.interval) == ("auto", "tlshello", "5-20", "5-15")
    assert cfg.network.tcp_bbr is True
    path = tmp_path / "config.toml"
    path.write_text('[fragment]\nmode = "Always"\npackets = "1-3"\nlength = "50"\n'
                    'interval = "0-5"\n', encoding="utf-8")
    cfg, warnings = load(path)
    assert (cfg.fragment.mode, cfg.fragment.packets, cfg.fragment.length,
            cfg.fragment.interval) == ("always", "1-3", "50", "0-5")
    assert not [warning for warning in warnings if "fragment" in warning]
    path.write_text('[fragment]\nmode = "maybe"\npackets = "hello"\nlength = "0-10"\n'
                    'interval = "20-10"\n\n[network]\ntcp_bbr = false\n', encoding="utf-8")
    cfg, warnings = load(path)
    assert (cfg.fragment.mode, cfg.fragment.packets, cfg.fragment.length,
            cfg.fragment.interval) == ("auto", "tlshello", "5-20", "5-15")
    assert len([warning for warning in warnings if "fragment." in warning]) == 4
    assert cfg.network.tcp_bbr is False


@pytest.mark.parametrize("setting,expected,warn", [
    ("", False, False), ("false", False, False), ("true", True, False), ('"true"', False, True),
])
def test_quic_buffer_tuning_requires_an_explicit_boolean(tmp_path, setting, expected, warn):
    path = tmp_path / "config.toml"
    body = f"quic_buffer_tuning = {setting}\n" if setting else ""
    path.write_text(f"[network]\n{body}", encoding="utf-8")
    cfg, warnings = load(path)
    assert cfg.network.quic_buffer_tuning is expected
    assert any("network.quic_buffer_tuning" in warning for warning in warnings) is warn


def test_minimal_file_gives_defaults(tmp_path):
    path = tmp_path / "config.toml"
    path.write_text("[network]\n", encoding="utf-8")
    cfg, warnings = load(path)
    assert warnings == []
    assert cfg.capture.tproxy_port == 12345
    assert cfg.probe.interval == "30s"
    assert cfg.routing.direct_ips == ["geoip:ru"]
    assert cfg.filters.max_members == 5
    assert cfg.dns.bootstrap[0] == "https://1.1.1.1/dns-query"


def test_xray_finalmask_and_xhttp_xmux_require_explicit_settings(tmp_path):
    defaults = Config()
    assert not defaults.fragment.finalmask and defaults.xray.xhttp_xmux == {}
    path = tmp_path / "config.toml"
    path.write_text(
        '[fragment]\nfinalmask = true\n\n[xray.xhttp_xmux]\n'
        'maxConcurrency = " 2-4 "\ncMaxReuseTimes = "0"\n'
        'hMaxRequestTimes = "200-100"\nhMaxReusableSecs = "2147483648"\n'
        'invalid = "9"\n',
        encoding="utf-8",
    )
    cfg, warnings = load(path)
    assert cfg.fragment.finalmask and cfg.xray.xhttp_xmux == {
        "maxConcurrency": "2-4", "cMaxReuseTimes": "0",
    }
    assert len([warning for warning in warnings if "xray.xhttp_xmux" in warning]) == 3


@pytest.mark.parametrize("value, expected", [(None, "off"), ("off", "off"), ("auto", "auto")])
def test_nfqws2_requires_explicit_enable(tmp_path, value, expected):
    path = tmp_path / "config.toml"
    path.write_text("[zapret2]\n" + (f'engine = "{value}"\n' if value else ""), encoding="utf-8")
    cfg, warnings = load(path)
    assert cfg.zapret2.engine == expected
    assert warnings == []
    example, _warnings = load(EXAMPLE)
    assert example.zapret2.engine == "off"


def test_unknown_keys_and_sections_warn(tmp_path):
    path = tmp_path / "config.toml"
    path.write_text(
        '[network]\nwan_if = "eth0"\nfoo = 1\n\n[nope]\nx = 1\n', encoding="utf-8"
    )
    cfg, warnings = load(path)
    assert cfg.network.wan_if == "eth0"
    assert any("network.foo" in warning for warning in warnings)
    assert any("nope" in warning for warning in warnings)


def test_wrong_type_falls_back_to_default(tmp_path):
    path = tmp_path / "config.toml"
    path.write_text("[capture]\ntproxy_port = \"много\"\n", encoding="utf-8")
    cfg, warnings = load(path)
    assert cfg.capture.tproxy_port == 12345
    assert any("tproxy_port" in warning for warning in warnings)


def test_validation_warnings(tmp_path):
    path = tmp_path / "config.toml"
    path.write_text(
        "[capture]\nmark_proxy = 2\nmark_bypass = 2\n\n[probe]\ninterval = \"сразу\"\n",
        encoding="utf-8",
    )
    _cfg, warnings = load(path)
    assert any("mark_proxy" in warning for warning in warnings)
    assert any("interval" in warning for warning in warnings)


def test_config_uses_pinned_xray_version(tmp_path):
    """Поле версии в конфиге сохраняет совместимость с прежними настройками."""
    path = tmp_path / "config.toml"
    for value, warns in ((XRAY_VERSION, False), (f"v{XRAY_VERSION}", False), ("latest", False),
                         ("26.10.21", True), ("26.10.10", True), ("27.1.1", True),
                         ("свежая", True)):
        path.write_text(f'[xray]\nversion = "{value}"\n', encoding="utf-8")
        cfg, warnings = load(path)
        assert cfg.xray.version.lstrip("v") == XRAY_VERSION
        found = [warning for warning in warnings if "xray.version" in warning]
        assert bool(found) is warns, (value, warnings)
        if warns:
            assert f"только с Xray {XRAY_VERSION}" in found[0]


@pytest.mark.parametrize(("setting", "allowed"), [
    ("", False), ("allow_http = true", True), ('allow_http = "true"', False),
])
def test_config_subscription_http_consent(tmp_path, setting, allowed):
    path = tmp_path / "config.toml"
    path.write_text(
        f'[[subscriptions]]\nurl = "http://example.org/PRIVATE_TOKEN"\n{setting}\n',
        encoding="utf-8",
    )
    cfg, warnings = load(path)
    assert cfg.subscriptions[0].allow_http is allowed
    assert any("укажите HTTPS" in warning for warning in warnings) is not allowed
    assert not any("PRIVATE_TOKEN" in warning for warning in warnings)


def test_ipv6_values(tmp_path):
    path = tmp_path / "config.toml"
    for value, proxied, warns in (("off", False, False), ("proxy", True, False),
                                  ("PROXY", True, False), ("auto", False, True)):
        path.write_text(f'[network]\nipv6 = "{value}"\n', encoding="utf-8")
        cfg, warnings = load(path)
        assert cfg.network.ipv6_proxy is proxied
        assert any("network.ipv6" in warning for warning in warnings) is warns
    path.write_text('[network]\nipv6 = "proxy"\n[capture]\nlocal = false\n', encoding="utf-8")
    assert any("capture.local" in warning for warning in load(path)[1])


@pytest.mark.parametrize(
    ("text", "route_only", "domains", "invalid"),
    [
        ("", True, None, False),
        ("sniffing_route_only = false\nsniffing_exclude_domains = []", False, [], False),
        ('sniffing_exclude_domains = ["full:example.test"]', True, ["full:example.test"], False),
        ('sniffing_route_only = "false"\nsniffing_exclude_domains = [false]', True, None, True),
        ('sniffing_exclude_domains = ["   "]', True, None, True),
        (r'sniffing_exclude_domains = ["bad\u007F.test"]', True, None, True),
    ],
)
def test_capture_sniffing_settings(tmp_path, text, route_only, domains, invalid):
    path = tmp_path / "config.toml"
    path.write_text(f"[capture]\n{text}\n", encoding="utf-8")
    cfg, warnings = load(path)
    if domains is None:
        domains = ["courier.push.apple.com", "push.apple.com", "mtalk.google.com"]
    assert cfg.capture.sniffing_route_only is route_only
    assert cfg.capture.sniffing_exclude_domains == domains
    assert any("capture.sniffing_" in warning for warning in warnings) is invalid


def test_capture_method_and_tun_values(tmp_path):
    path = tmp_path / "config.toml"

    def check(text: str):
        path.write_text(text, encoding="utf-8")
        return load(path)

    cfg, warnings = check('[capture]\nmethod = "tun"\n')
    assert cfg.capture.tun and cfg.capture.tun_name == "xgwtun0" and warnings == []
    cfg, warnings = check('[capture]\nmethod = "TUN"\n')
    assert cfg.capture.tun and warnings == []
    cfg, warnings = check('[capture]\nmethod = "wireguard"\n')
    assert not cfg.capture.tun and any("capture.method" in warning for warning in warnings)
    cfg, warnings = check('[capture]\nmethod = "tun"\nlocal = false\n')
    assert any("capture.local" in warning for warning in warnings)
    # Имя интерфейса: своё, не карта LAN или WAN и не длиннее 15 символов.
    for name in ("wan0", "lan0", "слово", "x" * 16, ""):
        cfg, warnings = check(
            f'[network]\nlan_if = "lan0"\nwan_if = "wan0"\n[capture]\ntun_name = "{name}"\n'
        )
        assert cfg.capture.tun_name == "xgwtun0", name
        assert any("tun_name" in warning for warning in warnings), name
    cfg, warnings = check('[capture]\ntun_name = "vpn0"\n')
    assert cfg.capture.tun_name == "vpn0" and warnings == []
    # Таблица маршрутов: не системная и не та же, что у TPROXY.
    for table in (0, 253, 254, 255, 100, -4):
        cfg, warnings = check(f"[capture]\ntun_route_table = {table}\n")
        assert cfg.capture.tun_route_table == 101, table
        assert any("tun_route_table" in warning for warning in warnings), table
    cfg, warnings = check("[capture]\ntun_route_table = 150\n")
    assert cfg.capture.tun_route_table == 150 and warnings == []


def test_subscriptions_list(tmp_path):
    path = tmp_path / "config.toml"
    path.write_text(
        "[[subscriptions]]\nname = \"a\"\nurl = \"https://a.example.com/s\"\n\n"
        "[[subscriptions]]\nname = \"b\"\nurl = \"file:///tmp/b.txt\"\nuser_agent = \"v2rayN/6\"\n",
        encoding="utf-8",
    )
    cfg, warnings = load(path)
    assert warnings == []
    assert [sub.name for sub in cfg.subscriptions] == ["a", "b"]
    assert cfg.subscriptions[1].user_agent == "v2rayN/6"


def test_media_check_limits_fall_back_with_a_warning():
    media = Media(youtube_check_minutes=5, youtube_daily_probe_mb=-1)
    warnings = _validate_media(media)
    assert media.youtube_check_minutes == 60 and media.youtube_daily_probe_mb == 256
    assert any("youtube_check_minutes" in item for item in warnings)
    assert any("youtube_daily_probe_mb" in item for item in warnings)


def test_example_config_loads_clean():
    cfg, warnings = load(EXAMPLE)
    assert warnings == []
    assert isinstance(cfg, Config)
    # Подписка в примере закомментирована: её добавляют в панели либо вписывают сами.
    assert cfg.subscriptions == [] and cfg.panel.enabled and cfg.panel.port == 8781
    assert "example.com/sub/TOKEN" in EXAMPLE.read_text(encoding="utf-8")


def test_probe_bytes():
    assert probe_bytes("https://speed.cloudflare.com/__down?bytes=65536") == 65536
    assert probe_bytes("https://example.com/x") is None


def test_missing_file_raises():
    import pytest

    from xgw.config import ConfigError

    with pytest.raises(ConfigError):
        load(Path("Z:/nonexistent-xgw/config.toml"))


def _load_text(tmp_path, text: str):
    path = tmp_path / "config.toml"
    path.write_text(text, encoding="utf-8")
    return load(path)


def test_bad_values_are_replaced_not_fatal(tmp_path):
    """Значения, с которыми генерация упала бы, заменяются на безопасные с предупреждением."""
    cfg, warnings = _load_text(
        tmp_path,
        '[filters]\ninclude_regex = "(["\nexclude_regex = "*"\nmax_members = 0\n\n'
        '[probe]\nsampling = 0\ninterval = "5s"\n\n[apply]\nrestart_window = "ночью"\n',
    )
    assert cfg.filters.include_regex == ""
    assert cfg.filters.exclude_regex == Config().filters.exclude_regex
    assert cfg.filters.max_members == 1
    assert cfg.probe.sampling == 2
    assert cfg.apply.restart_window == "04:00-05:00"
    for needle in ("include_regex", "exclude_regex", "max_members", "sampling",
                   "меньше 10s", "restart_window"):
        assert any(needle in warning for warning in warnings), needle


def test_list_and_table_items_must_be_strings(tmp_path):
    cfg, warnings = _load_text(
        tmp_path,
        '[manual]\nlinks = [1, 2]\n\n[[subscriptions]]\nname = "a"\n'
        'url = "https://a.example.com/s"\nheaders = { x-hwid = 5 }\n',
    )
    assert cfg.manual.links == []
    assert cfg.subscriptions[0].headers == {}
    assert any("manual.links" in warning for warning in warnings)
    assert any("subscriptions.headers" in warning for warning in warnings)


def test_subscription_without_url_and_bad_ports_warn(tmp_path):
    _cfg, warnings = _load_text(
        tmp_path, '[[subscriptions]]\nname = "empty"\n\n[xray]\nmetrics_port = 70000\n'
    )
    assert any("empty" in warning and "url" in warning for warning in warnings)
    # Порт назван ключом config.toml, как его искать в файле.
    assert any("порт xray.metrics_port=70000" in warning for warning in warnings)


def test_dangerous_capture_values_are_replaced(tmp_path):
    """Метка 0 и системная таблица маршрутизации сломали бы сеть — не допускаются."""
    path = tmp_path / "config.toml"
    path.write_text(
        '[network]\nlan_if = "lan 0"\nwan_if = "eth0"\nlan_address = "шлюз"\n'
        "[capture]\nmark_proxy = 0\nmark_bypass = 2\nroute_table = 254\n",
        encoding="utf-8",
    )
    cfg, warnings = load(path)
    assert cfg.capture.mark_proxy == 1 and cfg.capture.mark_bypass == 2
    assert cfg.capture.route_table == 100  # 254 — это таблица main
    assert cfg.network.lan_address == "192.168.50.1/24"
    text = "\n".join(warnings)
    assert "capture.mark_proxy" in text and "capture.route_table=254" in text
    assert "network.lan_if='lan 0'" in text and "wan_if" not in text
    assert "network.lan_address" in text


def test_probe_defaults_fit_xray_and_cdn(tmp_path):
    """Файл пробы по умолчанию — несжимаемый (проба Xray просит gzip) и известного
    размера; собственные пробы ходят с браузерным User-Agent."""
    from xgw import config as module

    cfg = module.Config()
    assert cfg.probe.url == module.DEFAULT_PROBE_URL and cfg.probe.url.endswith(".woff")
    assert "speed.cloudflare.com" not in cfg.probe.url
    assert module.probe_bytes(cfg.probe.url) == module.DEFAULT_PROBE_SIZE == 57_620
    assert module.probe_bytes("https://probe.example.net/f?bytes=65536") == 65536
    assert module.probe_bytes("https://probe.example.net/file.bin") is None
    assert cfg.probe.user_agent.startswith("Mozilla/5.0 ") and "Chrome/" in cfg.probe.user_agent

    path = tmp_path / "config.toml"
    path.write_text('[probe]\nuser_agent = "MyProbe/2.0"\n', encoding="utf-8")
    loaded, warnings = module.load(path)
    assert loaded.probe.user_agent == "MyProbe/2.0" and warnings == []
    path.write_text('[probe]\nuser_agent = ""\n', encoding="utf-8")
    loaded, warnings = module.load(path)  # пусто — значение по умолчанию, без упрёка
    assert loaded.probe.user_agent == module.DEFAULT_PROBE_UA and warnings == []
    path.write_text('[probe]\nuser_agent = "Bad\\r\\nX-Injected: 1"\n', encoding="utf-8")
    loaded, warnings = module.load(path)  # перевод строки в заголовке — это уже не UA
    assert loaded.probe.user_agent == module.DEFAULT_PROBE_UA
    assert any("probe.user_agent" in warning for warning in warnings)


def test_example_config_matches_the_probe_defaults():
    """config.example.toml — то, с чего начинается установка: значения в нём те же."""
    from pathlib import Path

    from xgw import config as module

    example = Path(__file__).resolve().parents[1] / "config.example.toml"
    loaded, warnings = module.load(example)
    assert warnings == []
    assert loaded.probe.url == module.DEFAULT_PROBE_URL
    assert loaded.probe.user_agent == module.DEFAULT_PROBE_UA


def test_speed_defaults_and_limits(tmp_path):
    cfg, warnings = _load_text(tmp_path, "")
    assert cfg.speed.sticky is True and cfg.speed.max_mb == 10
    # Серверы в работе — раз в 6 часов, запасные — раз в сутки по 3 МБ (0.1.18, решение
    # заказчика 24.10.2026: основной между замерами оценивается по своему трафику).
    assert (cfg.speed.unlimited_hours, cfg.speed.limited_hours, cfg.speed.spare_mb) == (6, 6, 3)
    assert cfg.speed.spare_hours == 24
    assert cfg.speed.url.startswith("https://speed.cloudflare.com/__down?bytes=")
    assert cfg.speed.url_fallback.startswith("https://cdn.jsdelivr.net/npm/typescript@5.3.3/")
    assert not [warning for warning in warnings if "speed" in warning]
    cfg, warnings = _load_text(
        tmp_path,
        '[speed]\nsticky = false\nmax_mb = 500\nmax_seconds = 1\nunlimited_hours = 0\n'
        'gain_pct = -5\nurl = "ftp://x"\nurl_fallback = ""\n',
    )
    assert cfg.speed.sticky is False and cfg.speed.unlimited_hours == 0
    assert (cfg.speed.max_mb, cfg.speed.max_seconds, cfg.speed.gain_pct) == (10, 8, 30)
    assert cfg.speed.url.startswith("https://speed.cloudflare.com/")
    assert cfg.speed.url_fallback == ""
    assert sum("speed." in warning for warning in warnings) == 4
    # Пустой основной адрес — берётся запасной.
    cfg, _warnings = _load_text(tmp_path, '[speed]\nurl = ""\n')
    assert cfg.speed.url.startswith("https://cdn.jsdelivr.net/") and cfg.speed.url_fallback == ""


def test_old_speed_every_hours(tmp_path):
    """speed.every_hours (до 0.1.18) — один срок для серверов в работе. 0 по-прежнему
    выключает замеры; другое значение больше не действует, и предупреждение это объясняет:
    в config.toml заказчика стоит every_hours = 6 из прежнего примера."""
    cfg, warnings = _load_text(tmp_path, "[speed]\nevery_hours = 6\n")
    assert (cfg.speed.unlimited_hours, cfg.speed.limited_hours) == (6, 6)
    assert any("every_hours = 6 больше не действует" in warning for warning in warnings)
    cfg, warnings = _load_text(tmp_path, "[speed]\nevery_hours = 0\n")
    assert (cfg.speed.unlimited_hours, cfg.speed.limited_hours) == (0, 0)
    assert any("замеры скорости выключены" in warning for warning in warnings)


@pytest.mark.parametrize(("setting", "expected"), [
    ("UseIP", "UseIP"), ("UseIPv4", "UseIPv4"), ("PreferIPv4", "UseIP"), ("AsIs", "UseIP"),
])
def test_dns_query_strategy_keeps_legacy_settings(tmp_path, setting, expected):
    path = tmp_path / "config.toml"
    original = f'[dns]\nquery_strategy = "{setting}"\n'
    path.write_text(original, encoding="utf-8")
    cfg, warnings = load(path)
    assert cfg.dns.query_strategy == setting
    assert cfg.dns.xray_query_strategy == expected
    assert not any("dns.query_strategy" in warning for warning in warnings)
    assert path.read_text(encoding="utf-8") == original


@pytest.mark.parametrize(
    ("option", "enabled", "warns"),
    [("", True, False), ("false", False, False), ("true", True, False), ('"false"', True, True)],
)
def test_suppress_doh_discovery_config(tmp_path, option, enabled, warns):
    path = tmp_path / "config.toml"
    text = f"suppress_doh_discovery = {option}\n" if option else ""
    path.write_text(f"[dns]\n{text}", encoding="utf-8")
    cfg, warnings = load(path)
    assert cfg.dns.suppress_doh_discovery is enabled
    assert any("dns.suppress_doh_discovery" in warning for warning in warnings) is warns


def test_old_default_dns_lists_become_encrypted(tmp_path):
    """Списки DNS из прежнего примера конфига (с udp://77.88.8.8 и обычным 77.88.8.8 для
    direct_domains) заменяются нынешними умолчаниями; свои списки остаются как есть."""
    path = tmp_path / "config.toml"
    path.write_text(
        "[dns]\n"
        'bootstrap = ["https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query", '
        '"udp://77.88.8.8"]\n'
        'direct_servers = ["77.88.8.8"]\n',
        encoding="utf-8",
    )
    cfg, _warnings = load(path)
    assert "udp://77.88.8.8" not in cfg.dns.resolvers and "tls://77.88.8.8" in cfg.dns.resolvers
    assert cfg.dns.direct_servers == ["https://77.88.8.8/dns-query"]
    path.write_text('[dns]\nbootstrap = ["udp://192.0.2.53"]\n', encoding="utf-8")
    cfg, _warnings = load(path)
    assert cfg.dns.bootstrap == ["udp://192.0.2.53"]


OLD_CONFIG = """
[xray]
version = "26.10.10"   # из прежнего примера
api_port = 10085

[notify]
desktop = true
# Бот Telegram: токен от @BotFather и идентификатор чата.
telegram_bot_token = "123:abc"
telegram_chat_id = ""
commands = true

[[subscriptions]]
name = "main"
url = "https://sub.example.net/x"
"""


def test_lines_that_mean_nothing_are_commented_out_and_the_rest_stays(tmp_path):
    """Telegram, xray.version другой версии и xray.api_port (API Xray — сокет, четвёртый аудит
    0.2.0): предупреждения в каждом xgw status, а заказчик файлы не правит — установка
    выключает строки сама, значения остаются в комментарии."""
    changed, retired = retire_obsolete(OLD_CONFIG)
    assert retired == ["xray.version", "xray.api_port", "notify.telegram_bot_token",
                       "notify.telegram_chat_id", "notify.commands"]
    assert '# не используется: telegram_bot_token = "123:abc"' in changed
    assert '# не используется: version = "26.10.10"   # из прежнего примера' in changed
    assert "# не используется: api_port = 10085" in changed
    path = tmp_path / "config.toml"
    path.write_text(changed, encoding="utf-8")
    cfg, warnings = load(path)
    assert not [w for w in warnings if "Telegram" in w or "xray." in w], warnings
    assert cfg.xray.metrics_port == 10086 and cfg.notify.desktop is True
    assert [sub.name for sub in cfg.subscriptions] == ["main"]
    assert retire_obsolete(changed) == (changed, [])  # второй раз — нечего


def test_lines_stay_when_they_cannot_be_cut_cleanly():
    """Значение в несколько строк, таблица в строку, текущая версия Xray, «latest» и битый
    файл — текст не меняется."""
    for text in (
        '[notify]\ncommands = [\n  "a",\n]\n',
        'notify = { telegram_chat_id = "1" }\n',
        f'[xray]\nversion = "{XRAY_VERSION}"\n',
        '[xray]\nversion = "latest"\n',
        '[notify\ntelegram_chat_id = "1"\n',
    ):
        assert retire_obsolete(text) == (text, []), text


# --- п. 348: выход для видео -----------------------------------------------------------------


def _media(tmp_path, body):
    path = tmp_path / "config.toml"
    path.write_text(body, encoding="utf-8")
    return load(path)


def test_media_is_off_by_default_and_best_is_accepted(tmp_path):
    cfg, warnings = _media(tmp_path, "")
    assert cfg.media.youtube_mode == "off" and warnings == []
    cfg, warnings = _media(tmp_path, '[media]\nyoutube_mode = "best"\n')
    assert cfg.media.youtube_mode == "best" and warnings == []


@pytest.mark.parametrize(("url", "valid"), [
    ("https://www.youtube.com/watch?v=fixture", True),
    ("https://www.youtube.com/watch", False),
    ("https://www.youtube.com:444/watch?v=fixture", False),
    ("https://www.youtube.com@elsewhere.test/watch?v=fixture", False),
    ("http://www.youtube.com/watch?v=fixture", False),
])
def test_media_sign_url_only_accepts_https_watch_pages(url, valid):
    media = Media(youtube_sign_url=url)
    warnings = _validate_media(media)
    assert media.youtube_sign_url == (url if valid else "")
    assert bool(warnings) is not valid
    assert all(url not in warning for warning in warnings)


@pytest.mark.parametrize("mode", ["spread", "fast", ""])
def test_media_unknown_or_future_mode_is_off(tmp_path, mode):
    cfg, warnings = _media(tmp_path, f'[media]\nyoutube_mode = "{mode}"\n')
    assert cfg.media.youtube_mode == "off" and any("youtube_mode" in item for item in warnings)


def test_media_default_keeps_page_and_video_on_one_exit(tmp_path):
    cfg, warnings = _media(tmp_path, '[media]\nyoutube_mode = "best"\n')
    assert warnings == [] and {
        "domain:googlevideo.com", "domain:youtube.com", "domain:youtubei.googleapis.com",
    } <= set(cfg.media.youtube_domains)


def test_media_warns_when_page_and_video_are_split(tmp_path):
    cfg, warnings = _media(
        tmp_path, '[media]\nyoutube_mode = "best"\nyoutube_domains = ["domain:googlevideo.com"]\n')
    assert cfg.media.youtube_mode == "best" and any("разные выходы" in item for item in warnings)


def test_media_domains_accept_only_matchers(tmp_path):
    cfg, warnings = _media(tmp_path, (
        '[media]\nyoutube_mode = "best"\nyoutube_domains = ['
        '"domain:googlevideo.com", "full:a.example.org", "https://x.y/", "regexp:.*", '
        '"geosite:x"]\n'))
    assert cfg.media.youtube_domains == ["domain:googlevideo.com", "full:a.example.org"]
    assert cfg.media.youtube_mode == "best" and any("youtube_domains" in item for item in warnings)
    cfg, warnings = _media(tmp_path, '[media]\nyoutube_mode = "best"\nyoutube_domains = []\n')
    assert cfg.media.youtube_mode == "off" and warnings


def test_media_ranges_fall_back(tmp_path):
    cfg, warnings = _media(tmp_path, (
        "[media]\nyoutube_sample_ttl_minutes = 60\nyoutube_hold_minutes = 0\n"))
    assert (cfg.media.youtube_sample_ttl_minutes, cfg.media.youtube_hold_minutes) == (720, 10)
    assert len(warnings) == 2
