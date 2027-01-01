"""Бесплатный пул (docs/FREEPOOL-PLAN.md): регионы, разбор ответов источников по очищенным
настоящим образцам (tests/fixtures/freepool: страница VPN Gate — 29.10.2026, VPNBook и списки —
28.10.2026), сбор через несущий канал, остатки OpenVPN после вехи М2в."""

import base64
import json
from dataclasses import replace
from pathlib import Path

import links
import pytest

from xgw import config, managed
from xgw.freepool import providers, regions
from xgw.freepool.models import Access, Backend, Status

FIXTURES = Path(__file__).parent / "fixtures" / "freepool"


def _fixture(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


# --- регионы ----------------------------------------------------------------------------------


def test_regions_follow_the_eu_list_and_un_m49():
    """EU — 27 стран ЕС (без Великобритании, Норвегии, Швейцарии, России, Турции); US — только
    США; ASIA — M49 и явное расширение TW. Группы пересекаются (Кипр)."""
    assert len(regions.EU) == 27
    for country in ("GB", "NO", "CH", "RU", "TR"):
        assert "EU" not in regions.regions_of(country)
    assert regions.regions_of("ca") == [] and regions.regions_of("US") == ["US"]
    assert regions.regions_of("CY") == ["EU", "ASIA"]
    assert regions.allowed("JP", "ASIA") and regions.allowed("TW", "ASIA")
    assert regions.allowed("DE", "auto") and not regions.allowed("BR", "auto")
    assert not regions.allowed("", "EU")


# --- VPN Gate ---------------------------------------------------------------------------------


def test_vpngate_page_gives_sstp_servers_with_hints():
    """Страница списка VPN Gate: таблица серверов (не таблица сессий с тем же id), строки по 10
    ячеек; берутся серверы с SSTP — имя DDNS, IPv4, порт (443 не пишется), страна по флагу;
    показатели каталога — подсказки; каталог частичный (authoritative = False)."""
    result = providers.parse_vpngate(_fixture("vpngate.html"), now=1000.0)
    assert result.status is Status.SUCCESS and result.complete_response
    assert not result.authoritative
    assert result.rejections == {"нет SSTP": 1} and len(result.variants) == 5
    first, second = result.variants[:2]
    assert (first.backend, first.protocol, first.transport) == (Backend.SSTP, "sstp", "tcp")
    assert (first.host, first.address, first.port) == ("vpn-1.opengw.example", "198.51.100.1",
                                                       443)
    assert first.country_hint == "JP" and first.access == Access.FREE
    assert dict(first.hints) == {"ping_ms": "12", "speed_mbps": "158.2", "score": "2539443",
                                 "sessions": "94", "uptime_days": "5"}
    assert first.name == "VPN Gate JP vpn-1"
    assert (second.port, second.country_hint) == (1418, "KR")
    assert [variant.country_hint for variant in result.variants] == ["JP", "KR", "RU", "DE",
                                                                    "JP"]
    assert len({variant.variant_id for variant in result.variants}) == 5
    assert all(variant.outbound is None and variant.singbox is None
               for variant in result.variants)


def test_vpngate_page_with_crlf_lines_like_the_real_one():
    """Настоящая страница — строки CRLF (образец в репозитории хранится с LF)."""
    plain = providers.parse_vpngate(_fixture("vpngate.html"), now=1.0)
    crlf = providers.parse_vpngate(_fixture("vpngate.html").replace("\n", "\r\n"), now=1.0)
    assert crlf.status is Status.SUCCESS and crlf.complete_response
    assert [item.variant_id for item in crlf.variants] == [
        item.variant_id for item in plain.variants]


def test_vpngate_schema_drift_and_truncation_are_told_apart():
    text = _fixture("vpngate.html")
    assert providers.parse_vpngate("<html>maintenance</html>", now=0).status \
        is Status.SCHEMA_CHANGED
    end = text.rindex("</table>")
    truncated = providers.parse_vpngate(text[:end], now=0)
    assert truncated.status is Status.PARTIAL and len(truncated.variants) == 5
    # Имя SSTP — не то, что у сервера: строке не доверять.
    renamed = providers.parse_vpngate(text.replace(">vpn-2.opengw.example:1418<",
                                                   ">evil.example:1418<"), now=0)
    assert renamed.rejections.get("имя SSTP не совпадает с именем сервера") == 1
    assert len(renamed.variants) == 4
    # Ячейка потерялась — строка не принимается; повтор того же имени и порта — тоже.
    row_start = text.index("<tr>", text.index("vpn-5.opengw.example") - 400)
    row = text[row_start:text.index("</tr>", row_start) + 5]
    short = row.replace("<td class='vg_table_row_0' style='text-align: center;'></td>", "", 1)
    damaged = providers.parse_vpngate(text.replace(row, short + row), now=0)
    assert damaged.rejections.get("строка не из 10 ячеек") == 1 and len(damaged.variants) == 5
    twice = providers.parse_vpngate(text.replace(row, row + row), now=0)
    assert twice.rejections.get("повтор") == 1 and len(twice.variants) == 5


def test_vpngate_rows_without_name_or_address_are_rejected():
    text = _fixture("vpngate.html").replace(
        "<span style='font-size: 10pt;'>198.51.100.4</span>",
        "<span style='font-size: 10pt;'>not-an-ip</span>")
    result = providers.parse_vpngate(text, now=0)
    assert result.rejections.get("нет имени или адреса сервера") == 1
    assert "vpn-4.opengw.example" not in {variant.host for variant in result.variants}


# --- VPNBook ----------------------------------------------------------------------------------


def test_vpnbook_outline_keys_become_xray_shadowsocks():
    result = providers.parse_vpnbook_outline(_fixture("vpnbook-outline.html"), now=0)
    assert result.status is Status.SUCCESS and len(result.variants) == 3
    assert {variant.backend for variant in result.variants} == {Backend.XRAY}
    assert {variant.outbound["protocol"] for variant in result.variants} == {"shadowsocks"}
    assert {variant.country_hint for variant in result.variants} == {"PL", "CA"}


def test_vpnbook_page_without_data_is_schema_changed():
    assert providers.parse_vpnbook_outline("<html></html>", now=0).status \
        is Status.SCHEMA_CHANGED


# --- сбор через несущий канал и сводка (pool.py) ---------------------------------------------


class _Fetcher:
    """Подставной fetch.fetch_url: адрес → (код, тело, адрес после перенаправлений)."""

    def __init__(self, pages: dict):
        self.pages = pages
        self.calls: list[tuple[str, object]] = []

    def __call__(self, url, **kwargs):
        from xgw.fetch import FetchError, FetchResult

        self.calls.append((url, kwargs.get("proxy")))
        page = self.pages.get(url)
        if page is None:
            raise FetchError("нет ответа")
        status, body, final = page if len(page) == 3 else (*page, url)
        return FetchResult(status=status, headers={}, body=body.encode("utf-8"), url=final)


def _pool(tmp_path, pages, **cfg_values):
    from xgw.config import Config
    from xgw.freepool.pool import FreePool
    from xgw.paths import Paths

    paths = Paths(root=tmp_path)
    paths.ensure()
    cfg = Config()
    cfg.free_pool.mode = "observe"
    cfg.free_pool.providers = ["vpngate", "vpnbook"]  # списки GitHub — в своих тестах
    for name, value in cfg_values.items():
        setattr(cfg.free_pool, name, value)
    fetcher = _Fetcher(pages)
    clock = [1_800_000_000.0]
    pool = FreePool(cfg, paths, fetcher=fetcher, clock=lambda: clock[0], sleep=lambda s: None)
    pool.resolve = lambda name, bootstrap, **kwargs: ["198.51.100.99"]  # не настоящий DNS
    return pool, fetcher, clock


def _pages():
    return {
        providers.VPNGATE_URL: (200, _fixture("vpngate.html")),
        providers.VPNBOOK_OUTLINE_URL: (200, _fixture("vpnbook-outline.html")),
    }


def test_catalogs_go_through_the_carrier_and_land_in_snapshots(tmp_path):
    """Каталоги — через несущий канал (http-in Xray подписки): proxy у каждого запроса; снимки
    обоих источников; у VPNBook — только страница Outline (страница OpenVPN с М2в не нужна)."""
    pool, fetcher, _clock = _pool(tmp_path, _pages())
    via = ("127.0.0.1", 10809)
    results = pool.refresh_due(via=via, mark=2)
    assert [result.status for result in results] == [Status.SUCCESS] * 2
    assert {proxy for _url, proxy in fetcher.calls} == {via}
    assert [url for url, _proxy in fetcher.calls] == [providers.VPNGATE_URL,
                                                      providers.VPNBOOK_OUTLINE_URL]
    assert {variant.backend for variant in pool.store.variants("vpngate")} == {Backend.SSTP}
    assert {variant.backend for variant in pool.store.variants("vpnbook")} == {Backend.XRAY}
    summary = pool.summary()
    assert summary["found"] == len(pool.variants()) == 8
    assert (summary["sstp"], summary["outline"]) == (5, 3)
    assert "openvpn" not in summary and "openvpn_backend" not in summary
    assert {source["status"] for source in summary["sources"]} == {"SUCCESS"}
    assert pool.refresh_due(via=via, mark=2) == []  # рано: интервал не прошёл


def test_foreign_host_or_failure_keeps_the_last_good_snapshot(tmp_path):
    """Ответ после перенаправления с чужого хоста не принимается; источник не ответил —
    прежний снимок остаётся, следующая попытка — после паузы."""
    pool, _fetcher, clock = _pool(tmp_path, _pages(), providers=["vpngate"])
    pool.refresh_due(via=None, mark=2)
    assert len(pool.store.variants("vpngate")) == 5
    clock[0] += 3600
    pool.fetcher.pages[providers.VPNGATE_URL] = (200, _fixture("vpngate.html"),
                                                 "https://evil.example/en/")
    [result] = pool.refresh_due(via=None, mark=2)
    assert result.status is Status.SCHEMA_CHANGED and "чужого хоста" in result.detail
    assert len(pool.store.variants("vpngate")) == 5
    clock[0] += 3600
    del pool.fetcher.pages[providers.VPNGATE_URL]
    [result] = pool.refresh_due(via=None, mark=2)
    assert result.status is Status.UNAVAILABLE and len(pool.store.variants("vpngate")) == 5
    assert pool.next_refresh["vpngate"] - clock[0] < 2 * 60 * 1.3  # пауза после 2-й ошибки
    assert pool.summary()["sources"][0]["status"] == "UNAVAILABLE"


def test_checks_prefer_the_wanted_region_and_respect_the_budget(tmp_path, monkeypatch):
    """Сначала варианты с подсказкой нужного региона; SSTP до бэкенда — только TCP к адресу;
    бюджет суток исчерпан — проверок нет."""
    from xgw.freepool import pool as pool_module
    from xgw.freepool.probe import Outcome

    pool, _fetcher, _clock = _pool(tmp_path, _pages(), region="ASIA", checks_per_step=3)
    pool.refresh_due(via=None, mark=2)
    first = pool.next_checks(3)
    assert all(regions.allowed(variant.country_hint, "ASIA") for variant in first)
    seen: list[str] = []
    monkeypatch.setattr(pool_module.probing, "check_tunnel_reach",
                        lambda variant, mark: seen.append(variant.variant_id)
                        or Outcome("REACHABLE", 0.1))
    monkeypatch.setattr(pool_module.probing, "check_xray",
                        lambda variant, cfg, xray_bin, run, **kwargs:
                        Outcome("OK", 0.4, 600_000, "PL"))
    assert pool.check_some(mark=2, xray_bin=Path("/opt/xgw/xray/xray")) == 3
    assert pool.summary()["reachable_tunnel"] == 3 and len(seen) == 3
    pool.cfg.free_pool.budget_mb = 64
    pool.cfg.free_pool.health_reserved_mb = 64  # на проверки ничего не остаётся
    assert pool.check_some(mark=2, xray_bin=Path("/opt/xgw/xray/xray")) == 0


def test_openvpn_leftovers_are_removed_after_m2v(tmp_path):
    """OpenVPN убран (веха М2в, 29.10.2026): учётка VPNBook, скачанные профили и итоги
    проверок туннелей OpenVPN удаляются при запуске пула; варианты OpenVPN в прежних снимках
    не читаются (Outline того же снимка — да)."""
    from xgw.freepool.models import Variant
    from xgw.freepool.pool import FreePool
    from xgw.freepool.store import root, variant_to_dict
    from xgw.paths import Paths

    paths = Paths(root=tmp_path)
    paths.ensure()
    base = root(paths)
    (base / "snapshots").mkdir(parents=True)
    (base / "profiles").mkdir()
    (base / "profiles" / "abc.ovpn").write_text("client\n", encoding="utf-8")
    (base / "secrets.json").write_text('{"shared": {"vpnbook": {"password": "x"}}}',
                                       encoding="utf-8")
    outline = Variant(provider="vpnbook", backend=Backend.XRAY, protocol="shadowsocks",
                      host="", address="198.51.100.7", port=443, transport="tcp",
                      name="VPNBook Outline", country_hint="PL",
                      outbound={"protocol": "shadowsocks"})
    legacy = {**variant_to_dict(outline), "backend": "openvpn", "protocol": "openvpn",
              "needs": "profile", "profile": None}
    (base / "snapshots" / "vpnbook.json").write_text(json.dumps(
        {"variants": [legacy, variant_to_dict(outline)]}), encoding="utf-8")
    (base / "candidates.json").write_text(json.dumps({
        "_handshakes": {"items": []}, "old": {"backend": "openvpn", "verdict": "TIMEOUT"},
        outline.variant_id: {"backend": "xray", "verdict": "OK"}}), encoding="utf-8")
    cfg = config.Config()
    cfg.free_pool.mode = "observe"
    pool = FreePool(cfg, paths)
    assert not (base / "secrets.json").exists() and not (base / "profiles").exists()
    assert set(pool.store.candidates()) == {"_handshakes", outline.variant_id}
    assert [variant.variant_id for variant in pool.store.variants("vpnbook")] == [
        outline.variant_id]


# --- режим и ссылки: config.toml, panel.json, xgw pool -----------------------------------------


def test_panel_mode_lies_over_config_toml(tmp_path):
    """Режим из панели (panel.json) сильнее config.toml; неизвестный режим не записывается;
    ссылки VPNJantit, вставленные в панель вехи М1, при загрузке отбрасываются."""
    path = tmp_path / "config.toml"
    path.write_text('[free_pool]\nmode = "off"\nregion = "US"\n', encoding="utf-8")
    store = managed.path_for(path)
    store.write_text(json.dumps({"free_pool_links": [links.TROJAN]}), encoding="utf-8")
    assert managed.set_free_pool_mode(store, "observe") is True
    assert managed.set_free_pool_mode(store, "observe") is False
    cfg, warnings = config.load(path)
    assert (cfg.free_pool.mode, cfg.free_pool.region) == ("observe", "US") and warnings == []
    assert "free_pool_links" not in json.loads(store.read_text(encoding="utf-8"))
    with pytest.raises(managed.ManagedError):
        managed.set_free_pool_mode(store, "turbo")


def test_vpnjantit_settings_are_retired(tmp_path):
    """VPNJantit убран (28.10.2026): его ключ и имя в providers — не «неизвестные», а убранные;
    снимки его списков, оставшиеся с вехи М1, удаляются с диска."""
    from xgw.freepool.pool import FreePool
    from xgw.freepool.store import root
    from xgw.paths import Paths

    path = tmp_path / "config.toml"
    path.write_text('[free_pool]\nproviders = ["vpngate", "vpnjantit"]\n'
                    "vpnjantit_refresh_min = 60\n", encoding="utf-8")
    cfg, warnings = config.load(path)
    assert cfg.free_pool.providers == ["vpngate"]
    assert len(warnings) == 2 and all("VPNJantit из бесплатного пула убран" in item
                                      for item in warnings)
    paths = Paths(root=tmp_path / "root")
    paths.ensure()
    snapshots = root(paths) / "snapshots"
    snapshots.mkdir(parents=True)
    for name in ("vpnjantit.json", "vpnjantit.1.json", "vpngate.json"):
        (snapshots / name).write_text("{}", encoding="utf-8")
    FreePool(cfg, paths)
    assert sorted(item.name for item in snapshots.iterdir()) == ["vpngate.json"]


def test_bad_free_pool_settings_fall_back_with_warnings(tmp_path):
    path = tmp_path / "config.toml"
    path.write_text(
        '[free_pool]\nmode = "on"\nregion = "MARS"\nproviders = ["vpngate", "other"]\n'
        'fallback_regions = ["US", "MOON"]\nbudget_mb = 100\nhealth_reserved_mb = 200\n'
        "checks_per_step = 50\n", encoding="utf-8")
    cfg, warnings = config.load(path)
    pool = cfg.free_pool
    assert pool.mode == "on"  # весь дом через пул — с вехи М2б.2
    assert (pool.region, pool.providers, pool.fallback_regions) == ("EU", ["vpngate"], ["US"])
    assert (pool.health_reserved_mb, pool.checks_per_step) == (100, 2)
    assert len([item for item in warnings if item.startswith("free_pool.")]) == 5
    path.write_text("", encoding="utf-8")
    assert config.load(path)[0].free_pool.mode == "off"  # без раздела — выключен


def test_pool_command_shows_the_summary_and_switches_the_mode(tmp_path, monkeypatch, capsys):
    """xgw pool status — та же сводка, что в панели; xgw pool mode — тот же panel.json."""
    from xgw.cli import main
    from xgw.paths import Paths

    monkeypatch.setenv("XGW_ROOT", str(tmp_path / "root"))
    Paths.from_env().ensure()
    path = tmp_path / "config.toml"
    path.write_text("", encoding="utf-8")
    assert main(["pool", "--config", str(path), "mode", "observe"]) == 0
    assert "Наблюдение за бесплатным пулом включено" in capsys.readouterr().out
    assert managed.load(managed.path_for(path))[0]["free_pool_mode"] == "observe"
    assert main(["pool", "--config", str(path), "status", "--json"]) == 0
    summary = json.loads(capsys.readouterr().out)
    assert (summary["mode"], summary["found"]) == ("observe", 0)
    assert [source["id"] for source in summary["sources"]] == list(config.FREE_POOL_PROVIDERS)
    assert main(["pool", "--config", str(path), "status"]) == 0
    text = capsys.readouterr().out
    assert "Бесплатный пул: наблюдение" in text and "VPN Gate: — · списка ещё нет" in text
    # Весь дом через пул (М2б.2): команда включает и без допущенных серверов, но предупреждает.
    assert main(["pool", "--config", str(path), "mode", "on"]) == 0
    assert "Допущенных бесплатных серверов сейчас нет" in capsys.readouterr().out
    assert managed.load(managed.path_for(path))[0]["free_pool_mode"] == "on"
    with pytest.raises(SystemExit):
        main(["pool", "--config", str(path), "mode", "full"])


def test_regions_count_only_the_wanted(tmp_path, monkeypatch):
    """Пригодный сервер на Кипре (EU и ASIA) в строгом EU считается только в EU."""
    from xgw.freepool import pool as pool_module
    from xgw.freepool.probe import Outcome

    pool, _fetcher, _clock = _pool(tmp_path, _pages(), checks_per_step=1, providers=["vpnbook"])
    pool.refresh_due(via=None, mark=2)
    [first] = pool.next_checks(1)
    assert first.backend == Backend.XRAY  # у VPNBook с вехи М2в — только Outline
    monkeypatch.setattr(pool_module.probing, "check_xray",
                        lambda variant, cfg, xray_bin, run, **kwargs:
                        Outcome("OK", 0.4, 600_000, "CY"))
    assert pool.check_some(mark=2, xray_bin=Path("/opt/xgw/xray/xray")) == 1
    summary = pool.summary()
    assert (summary["ready"], summary["by_region"]) == (1, {"EU": 1})
    pool.cfg.free_pool.region = "auto"
    assert pool.summary()["by_region"] == {"EU": 1, "ASIA": 1}


# --- списки GitHub (после отчёта вехи М2а) ------------------------------------------------------


def _list_pages() -> dict:
    vless, every = providers.LIST_URLS[providers.IGARECK]
    [eternity] = providers.LIST_URLS[providers.MAHDIBLAND]
    return {
        vless: (200, _fixture("igareck-black-vless.txt")),
        every: (200, _fixture("igareck-black-all.txt")),
        eternity: (200, _fixture("mahdibland-eternity.txt")),
    }


def test_vpnbook_with_an_unreadable_fragment_is_partial():
    page = _fixture("vpnbook-outline.html") + r'self.__next_f.push([1,"\q"])'
    result = providers.parse_vpnbook_outline(page, now=1.0)
    assert result.status is Status.PARTIAL and not result.complete_response
    assert len(result.variants) == 3


def test_github_lists_become_xray_and_singbox_variants():
    """Файлы igareck: строки «#» — пояснения; VLESS (Reality, ws, xhttp), Trojan, VMess,
    Shadowsocks — Xray, Hysteria2 — только sing-box; страна — по флагу; повтор, адрес LAN и
    схема socks:// не принимаются."""
    documents = [(url, _list_pages()[url][1]) for url in providers.LIST_URLS[providers.IGARECK]]
    result = providers.parse_link_list(providers.IGARECK, documents, now=5.0)
    assert result.status is Status.SUCCESS and result.authoritative
    kinds = sorted((variant.protocol, variant.backend) for variant in result.variants)
    assert kinds == [("hysteria2", Backend.SINGBOX), ("shadowsocks", Backend.XRAY),
                     ("trojan", Backend.XRAY), ("vless", Backend.XRAY), ("vless", Backend.XRAY),
                     ("vless", Backend.XRAY), ("vmess", Backend.XRAY)]
    assert result.rejections == {"повтор": 1, "адрес сервера — не публичный IPv4": 1,
                                 "схема socks:// не принимается": 1}
    first = result.variants[0]
    assert (first.country_hint, first.address, first.port) == ("FI", "198.51.100.41", 443)
    assert first.name == "igareck 🇫🇮 Finland, Helsinki | 🌐 | [BL]"
    [ws] = [variant for variant in result.variants if variant.host == "cdn.example.net"]
    assert (ws.address, ws.country_hint) == ("", "DE")
    [hy2] = [variant for variant in result.variants if variant.backend == Backend.SINGBOX]
    assert hy2.transport == "udp" and hy2.singbox["main"]["type"] == "hysteria2"
    assert hy2.outbound is None and len({v.variant_id for v in result.variants}) == 7
    # Пустой файл или подмена без ссылок — прежний снимок остаётся.
    assert providers.parse_link_list(providers.IGARECK, [("u", "# только пояснения\n")],
                                     now=5.0).status is Status.SCHEMA_CHANGED


def test_list_servers_xray_does_not_accept_are_rejected_with_a_reason():
    """Отчёты М2а.1 и М2а.3: «Xray завершился с кодом 23» у серверов списков. Чего Xray 26.10.21
    не принимает (проверено xray run -test), — в отклонённые при разборе, без значений секретов."""
    uuid = "0b6a2a3c-1d2e-4f50-8a9b-0c1d2e3f4a5b"
    pbk = "A" * 43

    def ss(method, password="sspass1234567890"):
        user = base64.urlsafe_b64encode(f"{method}:{password}".encode()).decode().rstrip("=")
        return f"ss://{user}@198.51.100.14:8388#{method}"

    def vless(query, name):
        return f"vless://{uuid}@198.51.100.10:443?{query}#{name}"

    reality = f"security=reality&sni=a.example.com&pbk={pbk}&fp=chrome&type=tcp"
    key16 = base64.b64encode(b"k" * 16).decode()
    text = "\n".join([
        ss("aes-256-gcm"), ss("AES-128-GCM"), ss("2022-blake3-aes-128-gcm", key16),
        ss("aes-256-cfb"), ss("rc4-md5"), ss("aes-192-gcm"), ss("none"),
        ss("2022-blake3-aes-256-gcm", key16),
        vless("security=tls&sni=a.example.com&type=tcp&flow=xtls-rprx-vision-udp443", "u443"),
        vless("security=tls&sni=a.example.com&type=tcp&flow=xtls-rprx-direct", "direct"),
        vless("security=tls&sni=a.example.com&type=h2&path=%2F", "h2"),
        vless("security=tls&sni=a.example.com&type=http&path=%2F", "http"),
        vless(reality + "&sid=ABCD", "sid-ok"), vless(reality + "&sid=abc", "sid-odd"),
        vless(reality + "&sid=0123456789abcdef01", "sid-long"),
        vless(f"security=reality&sni=a.example.com&pbk={pbk}=&type=tcp", "pbk-padded"),
        vless("type=tcp", "plain"), vless("security=none&type=ws&path=%2F", "plain-ws"),
        vless("encryption=mlkem768x25519plus.native.0rtt.a2V5&type=tcp", "vlessenc"),
        "trojan://trpass123456@198.51.100.12:443?security=none&type=tcp#trojan-plain",
        "trojan://trpass123456@198.51.100.12:443?sni=t.example.com&type=tcp#trojan-tls",
    ])
    result = providers.parse_link_list(providers.MAHDIBLAND, [("u", text)], now=1.0)
    assert sorted(variant.name.split()[-1] for variant in result.variants) == [
        "2022-blake3-aes-128-gcm", "AES-128-GCM", "aes-256-gcm", "sid-ok", "trojan-tls", "u443",
        "vlessenc"]
    assert result.rejections == {
        "шифр Shadowsocks aes-256-cfb — Xray его не принимает": 1,
        "шифр Shadowsocks rc4-md5 — Xray его не принимает": 1,
        "шифр Shadowsocks aes-192-gcm — Xray его не принимает": 1,
        "шифр Shadowsocks none — Xray его не принимает": 1,
        "ключ Shadowsocks 2022 не той длины": 1,
        "flow VLESS xtls-rprx-direct — убран из Xray": 1,
        "транспорт HTTP/2 (h2) — убран из Xray, заменён XHTTP": 2,
        "shortId REALITY — не пары hex до 16 знаков": 2,
        "ключ REALITY — не 43 знака base64url": 1,
        "VLESS без TLS и шифрования — Xray не пускает к публичному адресу": 2,
        "trojan без TLS — Xray не пускает к публичному адресу": 1,
    }


def test_probe_core_failure_is_told_without_secrets(tmp_path, monkeypatch):
    """Временный Xray не запустился — в причине его строка отказа (последнее звено), а ключ
    из неё скрыт; так отчёт покажет, что именно не так с сервером списка."""
    from xgw.config import Config
    from xgw.freepool import probe
    from xgw.freepool.models import Variant

    monkeypatch.setattr(probe.shadow.os, "geteuid", lambda: 1000)
    key = base64.b64encode(b"q" * 16).decode()

    class Dead:
        returncode = 23

        def poll(self):
            return 23

        def terminate(self):
            pass

        def wait(self, timeout=None):
            return 23

    def spawn(argv, **kwargs):
        kwargs["stdout"].write(
            f"Failed to start: main: failed to create server > proxy/shadowsocks_2022: invalid "
            f"key: {key} > infra/conf: unknown cipher method: {key}\n".encode())
        kwargs["stdout"].flush()
        return Dead()

    variant = Variant(provider="mahdibland", backend=Backend.XRAY, protocol="shadowsocks",
                      host="", address="198.51.100.14", port=8388, transport="tcp", name="x",
                      country_hint="",
                      outbound={"protocol": "shadowsocks", "settings": {"servers": [{
                          "address": "198.51.100.14", "port": 8388,
                          "method": "2022-blake3-aes-128-gcm", "password": key}]}})
    outcome = probe.check_xray(variant, Config(), Path("/opt/xgw/xray/xray"), tmp_path,
                               spawn=spawn)
    assert outcome.verdict == "UNTESTED"
    assert outcome.error == "Xray завершился с кодом 23: unknown cipher method: ***"
    assert not list(tmp_path.iterdir())  # временный каталог убран вместе с выводом


def test_github_list_in_base64_is_decoded():
    text = base64.b64encode(_fixture("mahdibland-eternity.txt").encode()).decode()
    result = providers.parse_link_list(providers.MAHDIBLAND, [("u", text)], now=1.0)
    assert len(result.variants) == 4 and result.rejections == {
        "схема ssr:// не принимается": 1}
    assert {variant.country_hint for variant in result.variants} == {"US", "DE", "PL", "CA"}


def test_github_lists_go_through_the_carrier_and_a_missing_file_is_partial(tmp_path):
    """Списки — через несущий канал, как каталоги; не скачался один файл — PARTIAL (снимок
    из того, что есть); интервал опроса — lists_refresh_min."""
    pages = _list_pages()
    del pages[providers.LIST_URLS[providers.IGARECK][1]]
    pool, fetcher, clock = _pool(tmp_path, pages, providers=["igareck", "mahdibland"])
    via = ("127.0.0.1", 10809)
    igareck, mahdibland = pool.refresh_due(via=via, mark=2)
    assert {proxy for _url, proxy in fetcher.calls} == {via}
    assert igareck.status is Status.PARTIAL and "файл списка не скачан" in igareck.detail
    assert len(pool.store.variants("igareck")) == 3 and mahdibland.status is Status.SUCCESS
    assert 0.8 * 7200 <= pool.next_refresh["mahdibland"] - clock[0] <= 1.2 * 7200


def test_github_servers_are_checked_without_the_budget(tmp_path, monkeypatch):
    """Серверы списков проверяются сверх checks_per_step (list_checks_per_step) и без бюджета:
    трафик — в своём учёте; бюджет каталогов исчерпан — списки всё равно проверяются.
    Hysteria2 — пробой sing-box; адрес — закреплённый публичный (dns.hosts)."""
    from xgw.freepool import pool as pool_module
    from xgw.freepool.probe import Outcome

    pool, _fetcher, _clock = _pool(tmp_path, _list_pages(), providers=["igareck"],
                                   list_checks_per_step=8, checks_per_step=1)
    pool.refresh_due(via=None, mark=2)
    seen: list[tuple[str, dict]] = []
    monkeypatch.setattr(pool_module.probing, "check_xray",
                        lambda variant, cfg, xray_bin, run, **kwargs:
                        seen.append(("xray", kwargs["hosts"]))
                        or Outcome("OK", 0.4, 3 * 1_048_576, "DE"))
    monkeypatch.setattr(pool_module.probing, "check_singbox",
                        lambda variant, cfg, singbox_bin, run, **kwargs:
                        seen.append(("sing-box", kwargs["hosts"]))
                        or Outcome("OK", 0.5, 2 * 1_048_576, "NL"))
    monkeypatch.setattr("xgw.generator.singbox.find_binary",
                        lambda explicit=None, paths=None: Path("/opt/xgw/sing-box/sing-box"))
    pool.cfg.free_pool.budget_mb = 64
    pool.cfg.free_pool.health_reserved_mb = 64  # бюджет каталогов — ноль
    assert pool.check_some(mark=2, xray_bin=Path("/opt/xgw/xray/xray")) == 7
    assert [kind for kind, _hosts in seen].count("sing-box") == 1
    assert ("xray", {"cdn.example.net": ["198.51.100.99"]}) in seen
    summary = pool.summary()
    assert summary["spent_mb"] == 0 and summary["lists_spent_mb"] == 20.0
    assert (summary["lists"], summary["lists_singbox"], summary["ready"]) == (7, 1, 7)
    assert summary["ready_by_source"] == {"igareck": 7}  # пригодность — по выходу (DE, NL)
    assert "серверы списков GitHub — 20.0 МБ (без предела)" in pool_module.render(summary, 0)


def test_list_exploration_spreads_tcp_checks_without_dropping_variants(tmp_path, monkeypatch):
    from xgw.freepool import pool as pool_module
    from xgw.freepool.models import Variant
    from xgw.freepool.probe import Outcome

    worker, _fetcher, clock = _pool(tmp_path, {}, region="EU", list_checks_per_step=2)
    first = Variant("igareck", Backend.XRAY, "vless", "", "192.0.2.10", 443, "tcp", "", "DE")
    sibling = replace(first, provider="mahdibland", protocol="vmess")
    different_port = replace(first, port=8443)
    different_address = replace(first, address="192.0.2.11")
    variants = [first, sibling, different_port, different_address]
    monkeypatch.setattr(worker, "_catalog", lambda now: [(variant, True) for variant in variants])
    monkeypatch.setattr(worker, "refresh_backend", lambda: "fixture")
    seen = []

    def check(variant, **_kwargs):
        seen.append(variant)
        return Outcome("TIMEOUT")

    monkeypatch.setattr(worker, "_check_proxy", check)
    worker.store.save_candidates({
        variant.variant_id: {"checked_at": clock[0] - pool_module.LIST_CHECK_EVERY - 10 + i,
                             "verdict": "TIMEOUT"}
        for i, variant in enumerate(variants)
    })

    assert worker.next_checks(None, spread_exploration=False) == variants
    assert worker.next_checks(None) == [first, different_port, different_address, sibling]
    assert worker.next_checks(2) == [first, different_port]
    assert worker.check_some(mark=None, xray_bin=None) == 2
    assert seen == [first, different_port]
    assert worker.check_some(mark=None, xray_bin=None) == 2
    assert seen == [first, different_port, sibling, different_address]


def test_list_exploration_keeps_priority_and_uses_remaining_slots(tmp_path, monkeypatch):
    from xgw.freepool import pool as pool_module
    from xgw.freepool.models import Variant

    worker, _fetcher, clock = _pool(tmp_path, {}, region="EU", list_checks_per_step=8)
    first = Variant("igareck", Backend.XRAY, "vless", "", "192.0.2.10", 443, "tcp", "", "DE")
    variants = [
        first, replace(first, protocol="vmess"),
        replace(first, protocol="trojan"), replace(first, protocol="shadowsocks"),
        replace(first, provider="mahdibland"),
        replace(first, provider="mahdibland", protocol="vmess"),
        replace(first, address="192.0.2.11", country_hint="US"),
    ]
    urgent, member, requested, recovery, explore, sibling, outside = variants
    monkeypatch.setattr(worker, "_catalog", lambda now: [(variant, True) for variant in variants])
    worker.urgent = frozenset({urgent.variant_id})
    worker.members = frozenset({urgent.variant_id, member.variant_id})
    records = {
        variant.variant_id: {"checked_at": clock[0] - pool_module.LIST_CHECK_EVERY - 10 + i,
                             "verdict": "TIMEOUT"}
        for i, variant in enumerate(variants)
    }
    records[recovery.variant_id]["recovery"] = {
        "failures": 1, "until": clock[0] - 1, "country": "DE",
    }
    worker.store.save_candidates(records)

    assert worker.next_checks(None, requested=requested.variant_id) == [
        urgent, member, requested, recovery, explore, sibling, outside,
    ]


def test_server_name_must_resolve_to_a_public_address(tmp_path, monkeypatch):
    """Имя сервера из списка разрешается резолверами шлюза; только служебные адреса в ответе
    (подмена, LAN) — проба не запускается."""
    from xgw.freepool import pool as pool_module

    pool, _fetcher, _clock = _pool(tmp_path, _list_pages(), providers=["igareck"],
                                   list_checks_per_step=8)
    pool.refresh_due(via=None, mark=2)
    pool.resolve = lambda name, bootstrap, **kwargs: ["192.168.1.1"]
    monkeypatch.setattr(pool_module.probing, "check_xray",
                        lambda *args, **kwargs: pytest.fail("проба к адресу LAN"))
    [ws] = [variant for variant in pool.variants() if variant.host == "cdn.example.net"]
    outcome = pool._check_proxy(ws, mark=2, xray_bin=Path("/opt/xgw/xray/xray"))
    assert (outcome.verdict, outcome.error) == ("UNTESTED", "у имени сервера нет публичного IPv4")


def test_records_of_vanished_servers_are_pruned(tmp_path):
    """Сервер пропал из списка — его итог проверки убирается из candidates.json; учёт трафика
    и подключений остаётся."""
    pool, _fetcher, clock = _pool(tmp_path, _list_pages(), providers=["mahdibland"])
    pool.refresh_due(via=None, mark=2)
    state = pool.store.candidates()
    ids = [variant.variant_id for variant in pool.variants()]
    state.update({key: {"checked_at": 1.0, "verdict": "OK"} for key in ids})
    state["gone" * 8] = {"checked_at": 1.0, "verdict": "OK"}
    state["_ledger"] = {"items": [[clock[0], 10]]}
    pool.store.save_candidates(state)
    clock[0] += 3 * 3600
    pool.refresh_due(via=None, mark=2)
    kept = pool.store.candidates()
    assert "gone" * 8 not in kept and set(ids) <= set(kept) and "_ledger" in kept


def test_singbox_probe_config_mirrors_the_bridge():
    """Временный sing-box: http-inbound с паролем, выход с routing_mark = mark_bypass, имена —
    через hosts-сервер DNS (как в основном конфиге). Проверено sing-box check (1.14.3)."""
    from xgw.config import Config
    from xgw.freepool import probe

    documents = [(url, _list_pages()[url][1]) for url in providers.LIST_URLS[providers.IGARECK]]
    [hy2] = [variant for variant in providers.parse_link_list(
        providers.IGARECK, documents, now=1.0).variants if variant.backend == Backend.SINGBOX]
    cfg = Config()
    config = probe.singbox_config(hy2, cfg, 18080, "p" * 16, {"h.example.org": ["198.51.100.9"]})
    [inbound] = config["inbounds"]
    assert (inbound["type"], inbound["listen"], inbound["listen_port"]) == (
        "http", "127.0.0.1", 18080)
    assert inbound["users"] == [{"username": "xgw-shadow", "password": "p" * 16}]
    [outbound] = config["outbounds"]
    assert (outbound["tag"], outbound["routing_mark"]) == ("pool", cfg.capture.mark_bypass)
    assert config["route"]["default_domain_resolver"] == "hosts"
    assert config["dns"]["servers"][0]["predefined"] == {"h.example.org": ["198.51.100.9"]}
    assert probe.singbox_config(replace_singbox(hy2, endpoint=True), cfg, 1, "p", {}) is None


def replace_singbox(variant, **changes):
    from dataclasses import replace

    return replace(variant, singbox={**variant.singbox, **changes})


def test_pool_command_prefers_the_daemon_summary(tmp_path, monkeypatch, capsys):
    """xgw pool status — сводка демона из status.json (как в панели), а не своя: отчёт М2а —
    своя писала «ещё не проверялся» при четырёх туннелях."""
    import time

    from xgw import cli
    from xgw.paths import Paths

    monkeypatch.setenv("XGW_ROOT", str(tmp_path / "root"))
    paths = Paths.from_env()
    paths.ensure()
    path = tmp_path / "config.toml"
    path.write_text('[free_pool]\nmode = "observe"\n', encoding="utf-8")
    daemon = {"mode": "observe", "region": "EU", "region_policy": "strict", "found": 9,
              "tunnel_backend": "", "tunnel_attempts": 6, "tunnels_up": 4, "sources": []}
    paths.status_file.write_text(json.dumps({"updated": time.time(), "free_pool": daemon}),
                                 encoding="utf-8")
    monkeypatch.setattr(cli, "_daemon_down", lambda paths: False)
    assert cli.main(["pool", "--config", str(path), "status"]) == 0
    text = capsys.readouterr().out
    assert "SSTP туннелем за сутки: попыток 6, поднялось 4" in text and "недоступна" not in text

