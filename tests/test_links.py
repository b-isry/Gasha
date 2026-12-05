"""M9: SSRF blocklist, redaction, link verdicts and 429. No real network is used."""

import asyncio

import pytest
from fastapi.testclient import TestClient

from app import link_tools
from app.ai.redact import redact
from app.main import app
from app.web import routes

client = TestClient(app)


def run(coro):
    return asyncio.run(coro)


# --- SSRF blocklist ------------------------------------------------------------------------


@pytest.mark.parametrize(
    "ip",
    [
        "127.0.0.1",
        "10.1.2.3",
        "172.16.0.1",
        "192.168.1.1",
        "169.254.169.254",  # cloud metadata
        "100.64.0.1",  # carrier-grade NAT
        "0.0.0.0",
        "224.0.0.1",
        "::1",
        "fe80::1",
        "fc00::1",
        "::ffff:127.0.0.1",  # IPv4-mapped loopback
        "64:ff9b::7f00:1",  # NAT64 loopback
        "not-an-ip",
    ],
)
def test_blocked_ips(ip):
    assert link_tools.is_blocked_ip(ip)


@pytest.mark.parametrize("ip", ["8.8.8.8", "196.188.1.1", "2001:4860:4860::8888"])
def test_public_ips_allowed(ip):
    assert not link_tools.is_blocked_ip(ip)


def _fake_net(monkeypatch, dns: dict[str, str], replies: dict[str, tuple[int, str | None]]):
    requested = []

    async def resolve(host, port):
        return [dns[host]]

    async def request(parts, host, ip, port):
        requested.append(host)
        return replies[host]

    monkeypatch.setattr(link_tools, "_resolve", resolve)
    monkeypatch.setattr(link_tools, "_request_pinned", request)
    return requested


def test_follow_refuses_private_host_without_connecting(monkeypatch):
    requested = _fake_net(monkeypatch, {"evil.example": "127.0.0.1"}, {})
    result = run(link_tools.follow_redirects("http://evil.example/x"))
    assert result.blocked and requested == []


def test_follow_refuses_redirect_into_private_network(monkeypatch):
    requested = _fake_net(
        monkeypatch,
        {"short.example": "93.184.216.34", "metadata.internal": "169.254.169.254"},
        {"short.example": (302, "http://metadata.internal/latest")},
    )
    result = run(link_tools.follow_redirects("https://short.example/a"))
    assert result.blocked and requested == ["short.example"]


def test_follow_refuses_odd_ports_and_caps_redirects(monkeypatch):
    assert run(link_tools.follow_redirects("http://site.example:8080/")).blocked

    _fake_net(monkeypatch, {"loop.example": "93.184.216.34"}, {"loop.example": (302, "/again")})
    result = run(link_tools.follow_redirects("http://loop.example/"))
    assert result.error and result.hops == link_tools.MAX_REDIRECTS


# --- redaction --------------------------------------------------------------------------


def test_redaction_removes_personal_details():
    text = (
        "Pay now or I post it. Call +251 911 234 567 or 0912345678, mail hana@example.com, "
        "@hana_secret, see https://bit.ly/abc and telebirr-gift.xyz/claim. "
        "Ref TX9A8B7C6D, ID 123456789."
    )
    out = redact(text)
    for secret in (
        "911",
        "0912345678",
        "hana@example.com",
        "@hana_secret",
        "bit.ly",
        "telebirr-gift",
        "TX9A8B7C6D",
        "123456789",
    ):
        assert secret not in out
    assert "Pay now or I post it." in out
    assert {"[PHONE]", "[EMAIL]", "[HANDLE]", "[LINK]", "[CODE]"} <= set(
        out.replace(",", " ").split()
    )


# --- link verdicts (offline rules) --------------------------------------------------------


def verdict(text, network=False):
    return run(link_tools.check_links(text, network=network))


@pytest.mark.parametrize(
    "text, badge, reason",
    [
        ("Claim your gift: http://telebirr-bonus.xyz/win", "red", "brand_lookalike"),
        ("te1ebirr.com/login", "red", "brand_lookalike"),  # 1 instead of l
        ("http://xn--tlebirr-7gg.com", "red", "brand_lookalike"),  # Cyrillic е, punycode
        ("https://cbe-online.top/verify", "red", "brand_lookalike"),
        ("http://telebirr-gift.example/", "red", "on_phishing_list"),
        ("http://196.188.10.10/pay", "yellow", "ip_address"),
        ("https://www.ethiotelecom.et@login.example/", "yellow", "credentials_in_link"),
        ("https://bit.ly/3xYz", "yellow", "shortener"),
        ("https://www.ethiotelecom.et/telebirr", "green", "official_domain"),
        ("Read https://en.wikipedia.org/wiki/Ethiopia", "green", None),
        ("No links here, just words.", "green", "no_links"),
    ],
)
def test_link_verdicts(text, badge, reason):
    result = verdict(text)
    assert result["badge"] == badge
    if reason:
        assert reason in result["reasons"]


def test_network_verdict_new_domain_and_redirect(monkeypatch):
    async def follow(url):
        return link_tools.FollowResult(hosts=["bit.ly", "prize-et.example"], hops=1)

    async def age(domain):
        return 3 if domain == "prize-et.example" else 4000

    monkeypatch.setattr(link_tools, "follow_redirects", follow)
    monkeypatch.setattr(link_tools, "domain_age_days", age)
    result = verdict("https://bit.ly/x", network=True)
    assert result["badge"] == "yellow"
    assert {"new_domain", "redirect_other_domain"} <= set(result["reasons"])
    assert "shortener" not in result["reasons"]  # it was expanded


def test_number_check_is_format_only():
    kinds = [n["type"] for n in link_tools.check_numbers("From 0911234567 and +44 20 7946 0958")]
    assert kinds == ["et_mobile_ethio_telecom", "international"]
    assert link_tools.check_numbers("127") == [
        {"type": "short_code", "note": "cannot_verify_owner"}
    ]


# --- endpoint ---------------------------------------------------------------------------


def test_analyze_link_endpoint_and_429(monkeypatch):
    monkeypatch.setattr(routes.link_limiter, "limit", 2)
    routes.link_limiter.reset()
    r = client.post("/api/v1/analyze/link", json={"text": "http://telebirr-bonus.xyz 0911234567"})
    assert r.status_code == 200
    body = r.json()
    assert body["badge"] == "red" and "telebirr" not in r.text  # nothing echoed
    assert body["numbers"][0]["note"] == "cannot_verify_owner"
    assert client.post("/api/v1/analyze/link", json={"text": "x.com"}).status_code == 200
    assert client.post("/api/v1/analyze/link", json={"text": "x.com"}).status_code == 429
    routes.link_limiter.reset()
