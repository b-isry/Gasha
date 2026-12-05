"""Link and phone-number checks for messages she received. Pages are never rendered.

- Up to 3 links are taken from the text.
- Redirects are followed safely: http/https on ports 80/443 only; every hop's host is
  resolved and refused if any address is private, loopback, link-local, multicast or
  reserved; the connection is pinned to the checked address (no DNS rebinding); at most
  3 redirects; 3 s in total; a fresh client per hop (no cookies); the body is never read.
- Lookalike check against Telebirr, CBE and Ethio Telecom (punycode and look-alike
  characters such as 0/o, 1/l and Cyrillic letters).
- Domain age from RDAP (only the domain name is sent, never the message).
- A local phishing list loaded from disk (scripts/update_feeds.py downloads it).
- Number check is format / sender type only: it cannot tell who owns a number.

Nothing here logs text, links or numbers.
"""

import asyncio
import ipaddress
import re
import socket
import unicodedata
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import httpx

from app.config import ROOT_DIR, settings

MAX_LINKS = 3
MAX_REDIRECTS = 3
TIMEOUT_SECONDS = 3.0
NEW_DOMAIN_DAYS = 30
USER_AGENT = "GashaLinkCheck/1.0"
ALLOWED_PORTS = {80, 443}
REDIRECT_CODES = {301, 302, 303, 307, 308}
DEMO_LIST_PATH = ROOT_DIR / "data" / "phishing_demo.txt"

# Official domains (a link on one of these, or a subdomain, is the real brand).
# VERIFY with each organisation before the demo. A brand name anywhere else is red.
OFFICIAL_DOMAINS = {
    "telebirr": ("ethiotelecom.et", "telebirr.et"),
    "ethiotelecom": ("ethiotelecom.et",),
    "combanketh": ("combanketh.et",),
    "cbe": ("combanketh.et",),
}
SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.ly", "cutt.ly", "is.gd", "rb.gy", "shorturl.at",
    "tiny.cc", "ow.ly", "goo.gl", "s.id", "rebrand.ly", "t.co",
}  # fmt: skip

RED_REASONS = ("on_phishing_list", "brand_lookalike")
YELLOW_REASONS = (
    "private_address",
    "credentials_in_link",
    "punycode",
    "ip_address",
    "new_domain",
    "redirect_other_domain",
    "shortener",
)
INFO_REASONS = ("official_domain", "could_not_open", "no_links")

# --- extraction -----------------------------------------------------------------------

_URL = re.compile(
    r"(?i)\b(?:https?://\S+|www\.\S+|[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|net|org|et|info|"
    r"xyz|top|online|site|click|link|app|io|me|ly|co|biz|live|shop|gd|at|cc|id)\b(?:/\S*)?)"
)
_TRAILING = ".,;:!?)]}'\"»”’"


def extract_urls(text: str) -> list[str]:
    """Links in the text, normalised to absolute http(s) URLs, de-duplicated."""
    seen: list[str] = []
    for match in _URL.finditer(text):
        url = match.group(0).rstrip(_TRAILING)
        if "@" in url.split("/")[0] and "://" not in url:
            continue  # an email address, not a link
        if not re.match(r"(?i)https?://", url):
            url = "http://" + url
        try:
            if not urlsplit(url).hostname:
                continue
        except ValueError:
            continue
        if url not in seen:
            seen.append(url)
    return seen


# --- SSRF guard --------------------------------------------------------------------------

_NAT64 = ipaddress.ip_network("64:ff9b::/96")


def is_blocked_ip(ip: str) -> bool:
    """True for anything that is not a plain public address."""
    try:
        addr = ipaddress.ip_address(ip)
    except ValueError:
        return True  # unparsable, or an IPv6 zone id
    if isinstance(addr, ipaddress.IPv6Address):
        if addr in _NAT64 or addr.teredo:
            return True
        addr = addr.ipv4_mapped or addr.sixtofour or addr
    return (
        not addr.is_global
        or addr.is_private
        or addr.is_loopback
        or addr.is_link_local
        or addr.is_multicast
        or addr.is_reserved
        or addr.is_unspecified
    )


async def _resolve(host: str, port: int) -> list[str]:
    loop = asyncio.get_running_loop()
    infos = await loop.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    return sorted({info[4][0] for info in infos})


@dataclass
class FollowResult:
    hosts: list[str] = field(default_factory=list)  # every host visited, in order
    hops: int = 0
    blocked: bool = False  # a hop pointed at an internal address or a strange port
    error: bool = False  # timeout, unreachable, bad URL or too many redirects


async def _request_pinned(parts, host: str, ip: str, port: int) -> tuple[int, str | None]:
    """One GET to the checked IP, with the real Host and TLS name. Body never read."""
    ascii_host = host.encode("idna").decode("ascii")
    ip_host = f"[{ip}]" if ":" in ip else ip
    target = f"{parts.scheme}://{ip_host}:{port}{parts.path or '/'}"
    if parts.query:
        target += "?" + parts.query
    extensions = {"sni_hostname": ascii_host} if parts.scheme == "https" else {}
    async with httpx.AsyncClient(
        follow_redirects=False, timeout=TIMEOUT_SECONDS, trust_env=False
    ) as client:
        async with client.stream(
            "GET",
            target,
            headers={"Host": ascii_host, "User-Agent": USER_AGENT, "Accept": "*/*"},
            extensions=extensions,
        ) as resp:
            return resp.status_code, resp.headers.get("location")


async def _follow(url: str, result: FollowResult) -> None:
    for hop in range(MAX_REDIRECTS + 1):
        parts = urlsplit(url)
        host = (parts.hostname or "").rstrip(".")
        if parts.scheme not in ("http", "https") or not host:
            result.error = True
            return
        result.hosts.append(host)
        port = parts.port or (443 if parts.scheme == "https" else 80)
        if port not in ALLOWED_PORTS:
            result.blocked = True
            return
        ips = await _resolve(host, port)
        if not ips or any(is_blocked_ip(ip) for ip in ips):
            result.blocked = True
            return
        status, location = await _request_pinned(parts, host, ips[0], port)
        if status not in REDIRECT_CODES or not location:
            return
        if hop == MAX_REDIRECTS:
            result.error = True  # too many redirects
            return
        url = urljoin(url, location)
        result.hops += 1


async def follow_redirects(url: str) -> FollowResult:
    result = FollowResult()
    try:
        await asyncio.wait_for(_follow(url, result), TIMEOUT_SECONDS)
    except (TimeoutError, httpx.HTTPError, OSError, ValueError, UnicodeError):
        result.error = True
    return result


# --- lookalikes -----------------------------------------------------------------------

_CONFUSABLES = str.maketrans(
    {
        "0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "7": "t", "8": "b",
        "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x",
        "і": "i", "ј": "j", "ԁ": "d", "ɡ": "g", "ο": "o", "ν": "v", "α": "a",
        "ε": "e", "ι": "i", "κ": "k", "ρ": "p", "τ": "t", "ı": "i",
    }
)  # fmt: skip
_SECOND_LEVEL = {"com", "net", "org", "gov", "edu", "co", "ac"}


def registrable_domain(host: str) -> str:
    labels = host.split(".")
    if len(labels) >= 3 and labels[-2] in _SECOND_LEVEL and len(labels[-1]) == 2:
        return ".".join(labels[-3:])
    return ".".join(labels[-2:])


def _decode_label(label: str) -> str:
    if label.startswith("xn--"):
        try:
            return label[4:].encode("ascii").decode("punycode")
        except UnicodeError:
            return label
    return label


def _skeleton(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).lower().replace("rn", "m").replace("vv", "w")
    return re.sub(r"[^a-z0-9]", "", text.translate(_CONFUSABLES))


def _near(a: str, b: str) -> bool:
    """Edit distance <= 1 (one letter added, removed or changed)."""
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b, strict=True)) <= 1
    short, long_ = sorted((a, b), key=len)
    return any(long_[:i] + long_[i + 1 :] == short for i in range(len(long_)))


def is_official(host: str) -> bool:
    return any(host == d or host.endswith("." + d) for ds in OFFICIAL_DOMAINS.values() for d in ds)


def brand_lookalike(host: str) -> bool:
    """A brand name (or a near copy) in a host that is not the brand's own domain."""
    if is_official(host):
        return False
    labels = [_decode_label(x) for x in host.split(".")[:-1]]  # drop the TLD
    tokens = [_skeleton(t) for label in labels for t in re.split(r"[-_]", label)]
    joined = "".join(_skeleton(x) for x in labels)
    for brand in OFFICIAL_DOMAINS:
        if len(brand) < 5:  # short names ("cbe"): whole token, prefix or suffix only
            if any(t.startswith(brand) or t.endswith(brand) for t in tokens):
                return True
        elif brand in joined or any(_near(t, brand) for t in tokens if len(t) >= 5):
            return True
    return False


# --- phishing list ----------------------------------------------------------------------

_list_cache: dict[tuple[str, float], frozenset[str]] = {}


def _load_list(path: Path) -> frozenset[str]:
    try:
        key = (str(path), path.stat().st_mtime)
    except OSError:
        return frozenset()
    if key not in _list_cache:
        hosts = set()
        with path.open(encoding="utf-8", errors="ignore") as fh:
            for line in fh:
                line = line.strip().lower()
                if not line or line.startswith("#"):
                    continue
                host = urlsplit(line).hostname if "://" in line else line.split("/")[0]
                if host:
                    hosts.add(host.rstrip("."))
        _list_cache.clear()  # keep only the newest version of each file in memory
        _list_cache[key] = frozenset(hosts)
    return _list_cache[key]


def phishing_hosts() -> frozenset[str]:
    return _load_list(Path(settings.phishing_list_path)) | _load_list(DEMO_LIST_PATH)


def on_phishing_list(host: str, hosts: frozenset[str] | None = None) -> bool:
    hosts = phishing_hosts() if hosts is None else hosts
    labels = host.split(".")
    return any(".".join(labels[i:]) in hosts for i in range(len(labels) - 1))


# --- domain age -----------------------------------------------------------------------


async def domain_age_days(domain: str) -> int | None:
    """Days since registration from RDAP, or None if unknown (e.g. many .et domains)."""
    try:
        async with httpx.AsyncClient(
            timeout=TIMEOUT_SECONDS, follow_redirects=True, trust_env=False
        ) as client:
            resp = await client.get(
                f"https://rdap.org/domain/{domain.encode('idna').decode('ascii')}",
                headers={"Accept": "application/rdap+json", "User-Agent": USER_AGENT},
            )
        if resp.status_code != 200:
            return None
        for event in resp.json().get("events", []):
            if event.get("eventAction") == "registration":
                created = datetime.fromisoformat(event["eventDate"].replace("Z", "+00:00"))
                return max(0, (datetime.now(UTC) - created).days)
    except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError, UnicodeError):
        return None
    return None


# --- verdicts -------------------------------------------------------------------------


def host_reasons(host: str, hosts: frozenset[str] | None = None) -> set[str]:
    """Offline checks for one host."""
    reasons: set[str] = set()
    try:
        ipaddress.ip_address(host.strip("[]"))
        reasons.add("ip_address")
    except ValueError:
        pass
    if on_phishing_list(host, hosts):
        reasons.add("on_phishing_list")
    if is_official(host):
        reasons.add("official_domain")
    elif brand_lookalike(host):
        reasons.add("brand_lookalike")
    if "xn--" in host or not host.isascii():
        reasons.add("punycode")
    return reasons


def badge_for(reasons: set[str]) -> str:
    if reasons & set(RED_REASONS):
        return "red"
    if reasons & set(YELLOW_REASONS):
        return "yellow"
    return "green"


def _ordered(reasons: set[str]) -> list[str]:
    return [r for r in (*RED_REASONS, *YELLOW_REASONS, *INFO_REASONS) if r in reasons]


async def check_url(url: str, *, network: bool) -> dict:
    parts = urlsplit(url)
    host = (parts.hostname or "").rstrip(".")
    hosts_list = phishing_hosts()
    reasons = host_reasons(host, hosts_list)
    if parts.username or parts.password:
        reasons.add("credentials_in_link")  # e.g. https://telebirr.et@evil.example
    unexpanded_shortener = registrable_domain(host) in SHORTENERS
    if network:
        follow = await follow_redirects(url)
        for visited in follow.hosts[1:]:
            reasons |= host_reasons(visited, hosts_list) - {"official_domain"}
        if follow.blocked:
            reasons.add("private_address")
        if follow.error:
            reasons.add("could_not_open")
        final = follow.hosts[-1] if follow.hosts else host
        if registrable_domain(final) != registrable_domain(host):
            reasons.add("redirect_other_domain")
            unexpanded_shortener = False
        domains = {registrable_domain(h) for h in {host, final}}
        domains = {d for d in domains if not is_official(d) and "ip_address" not in reasons}
        ages = await asyncio.gather(*(domain_age_days(d) for d in domains))
        if any(a is not None and a < NEW_DOMAIN_DAYS for a in ages):
            reasons.add("new_domain")
    if unexpanded_shortener:
        reasons.add("shortener")
    if badge_for(reasons) != "green":
        reasons.discard("official_domain")
    return {"domain": host, "badge": badge_for(reasons), "reasons": _ordered(reasons)}


async def check_links(text: str, *, network: bool | None = None) -> dict:
    network = settings.link_lookups if network is None else network
    urls = extract_urls(text)[:MAX_LINKS]
    if not urls:
        return {"badge": "green", "reasons": ["no_links"], "links": []}
    links = await asyncio.gather(*(check_url(u, network=network) for u in urls))
    reasons = set().union(*(set(link["reasons"]) for link in links))
    return {"badge": badge_for(reasons), "reasons": _ordered(reasons), "links": list(links)}


# --- phone numbers (format only) --------------------------------------------------------

_PHONE = re.compile(r"(?<!\w)(?:\+|00)?\d[\d\s-]{7,16}\d(?!\w)")


def number_type(raw: str) -> str:
    """Sender type from the format only. It cannot say who owns the number."""
    raw = raw.strip()
    digits = re.sub(r"\D", "", raw)
    intl = raw.startswith(("+", "00"))
    if raw.startswith("00"):
        digits = digits[2:]
    if digits.startswith("251") and (intl or len(digits) == 12):
        national = "0" + digits[3:]
    elif intl:
        return "international"
    else:
        national = digits
    if re.fullmatch(r"09\d{8}", national):
        return "et_mobile_ethio_telecom"
    if re.fullmatch(r"07\d{8}", national):
        return "et_mobile_safaricom"
    if re.fullmatch(r"0[1-5]\d{8}", national):
        return "et_landline"
    if re.fullmatch(r"\d{3,6}", national):
        return "short_code"
    return "unknown_format"


def is_bare_number(text: str) -> bool:
    return bool(re.fullmatch(r"\s*(?:\+|00)?\d[\d\s-]{1,18}\d\s*", text))


def check_numbers(text: str) -> list[dict]:
    """Phone numbers in a text (or the text itself if it is one number). Max 3."""
    found = [text] if is_bare_number(text) else [m.group(0) for m in _PHONE.finditer(text)]
    types: list[str] = []
    for raw in found:
        kind = number_type(raw)
        if kind not in types:
            types.append(kind)
    return [{"type": kind, "note": "cannot_verify_owner"} for kind in types[:3]]
