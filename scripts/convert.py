#!/usr/bin/env python3
"""Convert hi-vic-vic/Shadowrocket-ADBlock-Rules-Forever whitelist rules to v2rayNG JSON."""

from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

UPSTREAM_BASE = (
    "https://raw.githubusercontent.com/hi-vic-vic/"
    "Shadowrocket-ADBlock-Rules-Forever/release"
)
CONF_URL = f"{UPSTREAM_BASE}/sr_top500_whitelist_ad.conf"
AD_RULES_URL = f"{UPSTREAM_BASE}/dist/ad-rules.list"


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "v2rayng-rule-sync/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8")


def dedup_append(items: list[str], value: str) -> None:
    if value not in items:
        items.append(value)


def convert(conf_text: str, ad_rules_text: str) -> list[dict]:
    ad_ips: list[str] = []
    seen_ips: set[str] = set()
    for raw in ad_rules_text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split(",")]
        if parts[0] in ("IP-CIDR", "IP-CIDR6") and len(parts) >= 2:
            if parts[1] not in seen_ips:
                seen_ips.add(parts[1])
                ad_ips.append(parts[1])

    in_rule = False
    section: str | None = None
    manual_direct_domains: list[str] = []
    manual_proxy_domains: list[str] = []
    manual_proxy_ips: list[str] = []
    top500_direct_domains: list[str] = []

    for raw in conf_text.splitlines():
        line = raw.strip()
        if line.startswith("["):
            in_rule = line == "[Rule]"
            continue
        if not in_rule:
            continue
        if line.startswith("#"):
            if "手工定义的 Direct 列表" in line:
                section = "manual_direct"
            elif "手工定义的 Proxy 列表" in line:
                section = "manual_proxy"
            elif "top500 direct list" in line:
                section = "top500_direct"
            continue
        if not line:
            continue

        parts = [p.strip() for p in line.split(",")]
        rtype = parts[0]
        if rtype in ("DOMAIN-SET", "RULE-SET", "FINAL", "GEOIP") or len(parts) < 3:
            continue
        val, policy = parts[1], parts[2].lower()

        if section == "manual_direct" and policy == "direct":
            if rtype == "DOMAIN-SUFFIX":
                dedup_append(manual_direct_domains, f"domain:{val}")
            elif rtype == "DOMAIN-KEYWORD":
                dedup_append(manual_direct_domains, val)
        elif section == "manual_proxy" and policy == "proxy":
            if rtype == "DOMAIN-SUFFIX":
                dedup_append(manual_proxy_domains, f"domain:{val}")
            elif rtype == "DOMAIN-KEYWORD":
                dedup_append(manual_proxy_domains, val)
            elif rtype in ("IP-CIDR", "IP-CIDR6"):
                dedup_append(manual_proxy_ips, val)
        elif section == "top500_direct" and policy == "direct":
            if rtype == "DOMAIN-SUFFIX" and val != "cn":
                dedup_append(top500_direct_domains, f"domain:{val}")

    return [
        {
            "remarks": "AdBlock - Domains (geosite equivalent of ad-domain.list)",
            "outboundTag": "block",
            "domain": ["geosite:category-ads-all"],
            "enabled": True,
        },
        {
            "remarks": "AdBlock - IPs (from dist/ad-rules.list)",
            "outboundTag": "block",
            "ip": ad_ips,
            "enabled": True,
        },
        {
            "remarks": "Direct - DoH DNS Servers",
            "outboundTag": "direct",
            "domain": ["domain:alidns.com", "domain:doh.pub"],
            "enabled": True,
        },
        {
            "remarks": "Direct - Manual Direct Domains",
            "outboundTag": "direct",
            "domain": manual_direct_domains,
            "enabled": True,
        },
        {
            "remarks": "Proxy - Manual Proxy Domains",
            "outboundTag": "proxy",
            "domain": manual_proxy_domains,
            "enabled": True,
        },
        {
            "remarks": "Proxy - Manual Proxy IPs (Telegram/WhatsApp/Google Voice)",
            "outboundTag": "proxy",
            "ip": manual_proxy_ips,
            "enabled": True,
        },
        {
            "remarks": "Direct - Top500 Direct Domains",
            "outboundTag": "direct",
            "domain": top500_direct_domains,
            "enabled": True,
        },
        {
            "remarks": "Direct - Private/LAN Domains",
            "outboundTag": "direct",
            "domain": [
                "geosite:private",
                "domain:local",
                "domain:lan",
                "domain:internal",
            ],
            "enabled": True,
        },
        {
            "remarks": "Direct - Private/LAN IPs",
            "outboundTag": "direct",
            "ip": ["geoip:private"],
            "enabled": True,
        },
        {
            "remarks": "Direct - China Domains",
            "outboundTag": "direct",
            "domain": ["domain:cn", "geosite:cn"],
            "enabled": True,
        },
        {
            "remarks": "Direct - China IPs",
            "outboundTag": "direct",
            "ip": ["geoip:cn"],
            "enabled": True,
        },
    ]


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    out_path = repo_root / "v2rayng_whitelist_ad_rules.json"

    conf_text = fetch_text(CONF_URL)
    ad_rules_text = fetch_text(AD_RULES_URL)
    rules = convert(conf_text, ad_rules_text)

    out_path.write_text(json.dumps(rules, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} ({len(rules)} rule groups, {out_path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
