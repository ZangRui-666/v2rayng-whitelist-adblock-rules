#!/usr/bin/env python3
"""Convert hi-vic-vic/Shadowrocket-ADBlock-Rules-Forever whitelist rules to v2rayNG & FlClash."""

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


def parse_upstream(conf_text: str, ad_rules_text: str) -> dict[str, list[str]]:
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
    manual_direct_suffixes: list[str] = []
    manual_proxy_suffixes: list[str] = []
    manual_proxy_keywords: list[str] = []
    manual_proxy_ips: list[str] = []
    top500_direct_suffixes: list[str] = []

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
                dedup_append(manual_direct_suffixes, val)
        elif section == "manual_proxy" and policy == "proxy":
            if rtype == "DOMAIN-SUFFIX":
                dedup_append(manual_proxy_suffixes, val)
            elif rtype == "DOMAIN-KEYWORD":
                dedup_append(manual_proxy_keywords, val)
            elif rtype in ("IP-CIDR", "IP-CIDR6"):
                dedup_append(manual_proxy_ips, val)
        elif section == "top500_direct" and policy == "direct":
            if rtype == "DOMAIN-SUFFIX" and val != "cn":
                dedup_append(top500_direct_suffixes, val)

    return {
        "ad_ips": ad_ips,
        "manual_direct_suffixes": manual_direct_suffixes,
        "manual_proxy_suffixes": manual_proxy_suffixes,
        "manual_proxy_keywords": manual_proxy_keywords,
        "manual_proxy_ips": manual_proxy_ips,
        "top500_direct_suffixes": top500_direct_suffixes,
    }


def build_v2rayng_rules(parsed: dict[str, list[str]]) -> list[dict]:
    manual_proxy_domains = [f"domain:{d}" for d in parsed["manual_proxy_suffixes"]]
    manual_proxy_domains.extend(parsed["manual_proxy_keywords"])

    return [
        {
            "remarks": "AdBlock - Domains (geosite + Bilibili/Dongqiudi ad/telemetry hosts)",
            "outboundTag": "block",
            "domain": [
                "geosite:category-ads-all",
                "domain:cm.bilibili.com",
                "domain:ad.bilibili.com",
                "domain:data.bilibili.com",
                "domain:dataflow.bilibili.com",
                "domain:cm.track.biligame.bilibili.com",
                "domain:ap.dongqiudi.com",
                "domain:sensors-log.dongqiudi.com",
                "domain:stat.dongqiudi.com",
            ],
            "enabled": True,
        },
        {
            "remarks": "AdBlock - IPs (from dist/ad-rules.list)",
            "outboundTag": "block",
            "ip": parsed["ad_ips"],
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
            "domain": [f"domain:{d}" for d in parsed["manual_direct_suffixes"]],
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
            "ip": parsed["manual_proxy_ips"],
            "enabled": True,
        },
        {
            "remarks": "Direct - Top500 Direct Domains",
            "outboundTag": "direct",
            "domain": [f"domain:{d}" for d in parsed["top500_direct_suffixes"]],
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


def write_flclash_lists(repo_root: Path, parsed: dict[str, list[str]]) -> None:
    flclash_dir = repo_root / "flclash"
    flclash_dir.mkdir(parents=True, exist_ok=True)

    (flclash_dir / "ad-ip.txt").write_text(
        "\n".join(parsed["ad_ips"]) + "\n", encoding="utf-8"
    )
    (flclash_dir / "manual-direct.txt").write_text(
        "\n".join(f"+.{d}" for d in parsed["manual_direct_suffixes"]) + "\n",
        encoding="utf-8",
    )
    (flclash_dir / "manual-proxy-domain.txt").write_text(
        "\n".join(f"+.{d}" for d in parsed["manual_proxy_suffixes"]) + "\n",
        encoding="utf-8",
    )
    (flclash_dir / "manual-proxy-ip.txt").write_text(
        "\n".join(parsed["manual_proxy_ips"]) + "\n", encoding="utf-8"
    )
    (flclash_dir / "top500-direct.txt").write_text(
        "\n".join(f"+.{d}" for d in parsed["top500_direct_suffixes"]) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    conf_text = fetch_text(CONF_URL)
    ad_rules_text = fetch_text(AD_RULES_URL)
    parsed = parse_upstream(conf_text, ad_rules_text)

    out_path = repo_root / "v2rayng_whitelist_ad_rules.json"
    rules = build_v2rayng_rules(parsed)
    out_path.write_text(
        json.dumps(rules, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    write_flclash_lists(repo_root, parsed)

    print(
        f"Wrote {out_path} ({len(rules)} rule groups, {out_path.stat().st_size} bytes) "
        f"and flclash/*.txt"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
