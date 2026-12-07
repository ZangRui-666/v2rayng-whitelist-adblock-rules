# v2rayNG & FlClash Whitelist + AdBlock Rules

Android routing rulesets converted from [hi-vic-vic/Shadowrocket-ADBlock-Rules-Forever](https://github.com/hi-vic-vic/Shadowrocket-ADBlock-Rules-Forever) (`sr_top500_whitelist_ad.conf` + `dist/ad-rules.list` + `dist/ad-domain.list`).

Synced daily via GitHub Actions.

---

## FlClash (Mihomo / Clash Meta)

### Option A: Override Script (Recommended — keeps your existing subscription nodes)

Raw script URL:
```
https://raw.githubusercontent.com/ZangRui-666/v2rayng-whitelist-adblock-rules/main/flclash_override.js
```

<img src="qr/flclash_override.png" width="240" alt="FlClash Override Script QR Code">

1. In **FlClash**, open **Tools → Script** (or **Profiles → `⋮` → Override → Script**).
2. Add a new script and paste the contents of `flclash_override.js` (or import from the URL above).
3. Enable the script for your active subscription profile.
   - Automatically detects your subscription's main proxy group (`PROXY` / `Proxy` / `节点选择` / first `select` group).
   - Pulls the full ~305k upstream `ad-domain.list` directly via `rule-providers` and auto-updates every 24 hours.

### Option B: Standalone YAML Profile

Raw YAML URL:
```
https://raw.githubusercontent.com/ZangRui-666/v2rayng-whitelist-adblock-rules/main/flclash_whitelist_ad.yaml
```

<img src="qr/flclash_whitelist_ad.png" width="240" alt="FlClash Standalone YAML QR Code">

Download or copy `flclash_whitelist_ad.yaml`, replace `YOUR_SUBSCRIPTION_URL_HERE` under `proxy-providers` with your subscription URL, and import into FlClash.

---

## v2rayNG

### Raw Ruleset URL

```
https://raw.githubusercontent.com/ZangRui-666/v2rayng-whitelist-adblock-rules/main/v2rayng_whitelist_ad_rules.json
```

<img src="qr/v2rayng_whitelist_ad_rules.png" width="240" alt="v2rayNG Whitelist + AdBlock Rules QR Code">

## How to Import in v2rayNG

1. Open **v2rayNG** → `☰` → **Settings** → **Routing settings**.
2. Tap **`⋮`** (top-right) and choose either:
   - **Import ruleset from QR code** → scan the QR code above, or
   - **Import ruleset from clipboard** → after copying the Raw Ruleset URL above.
   - *(If `raw.githubusercontent.com` is blocked on your network, connect to a proxy node in v2rayNG first — v2rayNG falls back to your active proxy when downloading.)*
   - *(If you're on an older v2rayNG version that doesn't support URL import, open the Raw URL in your browser, select all, and copy the JSON text instead.)*
3. Set **Domain strategy** to **`IPIfNonMatch`**.
4. Reconnect the VPN.

## Notes

- **Ad-block domains:** Upstream `dist/ad-domain.list` (~300k domains) is mapped to `geosite:category-ads-all`. For broader ad-blocking, replace `geosite.dat` under **Settings → Geo asset files** with [Loyalsoldier/v2ray-rules-dat](https://github.com/Loyalsoldier/v2ray-rules-dat).
- **Ad-block IPs:** All `IP-CIDR` entries from `dist/ad-rules.list` are included directly as a `block` rule.
- **Unsupported Shadowrocket features:** `URL-REGEX`, `[URL Rewrite]`, and `[MITM]` are omitted because Xray/v2rayNG does not perform HTTP MITM.
