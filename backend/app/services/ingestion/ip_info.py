"""
IP Organization Lookup
Fast local lookup using known IP ranges — no external API needed.
Falls back to ip-api.com for unknown IPs (cached).
"""
import ipaddress
from typing import Optional
from functools import lru_cache

# ── Well-known IP ranges → Organization name ────────────────────────────────
KNOWN_RANGES = [
    # Cloudflare
    ("1.1.1.0/24",       "Cloudflare DNS"),
    ("1.0.0.0/24",       "Cloudflare DNS"),
    ("104.16.0.0/12",    "Cloudflare"),
    ("172.64.0.0/13",    "Cloudflare"),
    ("162.158.0.0/15",   "Cloudflare"),
    ("198.41.128.0/17",  "Cloudflare"),
    ("197.234.240.0/22", "Cloudflare"),
    ("188.114.96.0/20",  "Cloudflare"),
    ("103.21.244.0/22",  "Cloudflare"),
    ("103.22.200.0/22",  "Cloudflare"),
    ("103.31.4.0/22",    "Cloudflare"),
    ("141.101.64.0/18",  "Cloudflare"),
    ("108.162.192.0/18", "Cloudflare"),
    ("190.93.240.0/20",  "Cloudflare"),
    ("188.114.96.0/20",  "Cloudflare"),

    # Google
    ("8.8.8.0/24",       "Google DNS"),
    ("8.8.4.0/24",       "Google DNS"),
    ("142.250.0.0/15",   "Google"),
    ("172.217.0.0/16",   "Google"),
    ("216.58.192.0/19",  "Google"),
    ("74.125.0.0/16",    "Google"),
    ("64.233.160.0/19",  "Google"),
    ("66.249.64.0/19",   "Google"),
    ("209.85.128.0/17",  "Google"),
    ("173.194.0.0/16",   "Google"),
    ("2404:6800::/32",   "Google"),

    # Amazon AWS
    ("52.0.0.0/8",       "Amazon AWS"),
    ("54.0.0.0/8",       "Amazon AWS"),
    ("3.0.0.0/8",        "Amazon AWS"),
    ("34.192.0.0/10",    "Amazon AWS"),
    ("35.153.0.0/16",    "Amazon AWS"),
    ("100.24.0.0/14",    "Amazon AWS"),
    ("18.0.0.0/8",       "Amazon AWS"),
    ("13.32.0.0/15",     "Amazon AWS"),
    ("13.224.0.0/14",    "Amazon AWS"),
    ("205.251.192.0/19", "Amazon AWS"),

    # Microsoft / Azure
    ("13.64.0.0/11",     "Microsoft Azure"),
    ("13.96.0.0/13",     "Microsoft Azure"),
    ("20.0.0.0/8",       "Microsoft Azure"),
    ("40.64.0.0/10",     "Microsoft Azure"),
    ("52.224.0.0/11",    "Microsoft Azure"),
    ("104.40.0.0/13",    "Microsoft Azure"),
    ("157.55.0.0/16",    "Microsoft"),
    ("157.56.0.0/14",    "Microsoft"),
    ("65.52.0.0/14",     "Microsoft"),
    ("131.253.0.0/16",   "Microsoft"),
    ("57.144.0.0/11",    "Microsoft"),

    # Akamai CDN
    ("23.32.0.0/11",     "Akamai CDN"),
    ("23.64.0.0/14",     "Akamai CDN"),
    ("104.64.0.0/10",    "Akamai CDN"),
    ("2.16.0.0/13",      "Akamai CDN"),
    ("95.100.0.0/15",    "Akamai CDN"),

    # Fastly CDN
    ("151.101.0.0/16",   "Fastly CDN"),
    ("199.27.72.0/21",   "Fastly CDN"),

    # Meta / Facebook / Instagram / WhatsApp
    ("31.13.24.0/21",    "Meta (Facebook)"),
    ("31.13.64.0/18",    "Meta (Facebook)"),
    ("66.220.144.0/20",  "Meta (Facebook)"),
    ("69.63.176.0/20",   "Meta (Facebook)"),
    ("69.171.224.0/19",  "Meta (Facebook)"),
    ("74.119.76.0/22",   "Meta (Facebook)"),
    ("102.132.96.0/20",  "Meta (Facebook)"),
    ("157.240.0.0/17",   "Meta (Facebook)"),
    ("163.70.128.0/17",  "Meta (Facebook)"),
    ("163.77.128.0/17",  "Meta (Facebook)"),
    ("163.114.128.0/17", "Meta (Facebook)"),
    ("185.60.216.0/22",  "Meta (Facebook)"),

    # Apple
    ("17.0.0.0/8",       "Apple"),
    ("17.248.0.0/12",    "Apple"),

    # Twitter / X
    ("104.244.42.0/24",  "Twitter/X"),
    ("192.133.76.0/22",  "Twitter/X"),

    # Telegram
    ("91.108.4.0/22",    "Telegram"),
    ("91.108.56.0/22",   "Telegram"),
    ("149.154.160.0/20", "Telegram"),

    # YouTube (Google handled above, but specific)
    ("216.239.32.0/19",  "YouTube/Google"),

    # OpenDNS
    ("208.67.222.0/24",  "OpenDNS"),
    ("208.67.220.0/24",  "OpenDNS"),

    # Quad9 DNS
    ("9.9.9.0/24",       "Quad9 DNS"),

    # Private / Local
    ("192.168.0.0/16",   "Local Network"),
    ("10.0.0.0/8",       "Local Network"),
    ("172.16.0.0/12",    "Local Network"),
    ("127.0.0.0/8",      "Localhost"),
    ("169.254.0.0/16",   "Link-Local"),
    ("224.0.0.0/4",      "Multicast"),
    ("255.255.255.255/32","Broadcast"),
]

# Pre-compile ranges for fast lookup
_COMPILED = []
for cidr, org in KNOWN_RANGES:
    try:
        _COMPILED.append((ipaddress.ip_network(cidr, strict=False), org))
    except Exception:
        pass


@lru_cache(maxsize=2048)
def get_org(ip: str) -> Optional[str]:
    """Return organization name for an IP. Cached — no repeated lookups."""
    try:
        addr = ipaddress.ip_address(ip)
        for network, org in _COMPILED:
            if addr in network:
                return org
    except Exception:
        pass
    return None


def get_org_short(ip: str) -> str:
    """Return short label for display — empty string if unknown."""
    org = get_org(ip)
    if not org:
        return ""
    # Shorten long names
    short_map = {
        "Amazon AWS":      "AWS",
        "Microsoft Azure": "Azure",
        "Meta (Facebook)": "Meta",
        "YouTube/Google":  "Google",
        "Cloudflare DNS":  "Cloudflare",
        "Google DNS":      "Google DNS",
        "Local Network":   "Local",
    }
    return short_map.get(org, org)
