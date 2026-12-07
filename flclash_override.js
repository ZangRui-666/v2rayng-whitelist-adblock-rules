// FlClash Override Script (Mihomo / Clash Meta)
// Applies hi-vic-vic/Shadowrocket-ADBlock-Rules-Forever whitelist + adblock rules
// onto any existing subscription while keeping your proxies and proxy-groups intact.

const REPO_RAW =
  "https://raw.githubusercontent.com/ZangRui-666/v2rayng-whitelist-adblock-rules/main/flclash";
const UPSTREAM_AD_DOMAIN =
  "https://raw.githubusercontent.com/hi-vic-vic/Shadowrocket-ADBlock-Rules-Forever/release/dist/ad-domain.list";
const AWAVENUE_AD_DOMAIN =
  "https://raw.githubusercontent.com/TG-Twilight/AWAvenue-Ads-Rule/main/Filters/AWAvenue-Ads-Rule-Clash.yaml";

function detectProxyGroup(config) {
  const groups = config["proxy-groups"] || [];
  const preferredNames = ["PROXY", "Proxy", "节点选择", "手动切换", "选择节点"];
  for (const name of preferredNames) {
    if (groups.some((g) => g && g.name === name)) {
      return name;
    }
  }
  const selectGroup = groups.find((g) => g && g.type === "select" && g.name);
  if (selectGroup) {
    return selectGroup.name;
  }
  if (groups.length > 0 && groups[0] && groups[0].name) {
    return groups[0].name;
  }
  return "PROXY";
}

function main(config) {
  const proxyGroup = detectProxyGroup(config);

  config["rule-providers"] = Object.assign({}, config["rule-providers"], {
    "sr-ad-domain": {
      type: "http",
      behavior: "domain",
      format: "text",
      url: UPSTREAM_AD_DOMAIN,
      path: "./ruleset/sr-ad-domain.txt",
      interval: 86400,
    },
    "awavenue-ads": {
      type: "http",
      behavior: "domain",
      format: "yaml",
      url: AWAVENUE_AD_DOMAIN,
      path: "./ruleset/awavenue-ads.yaml",
      interval: 86400,
    },
    "sr-ad-ip": {
      type: "http",
      behavior: "ipcidr",
      format: "text",
      url: `${REPO_RAW}/ad-ip.txt`,
      path: "./ruleset/sr-ad-ip.txt",
      interval: 86400,
    },
    "sr-manual-direct": {
      type: "http",
      behavior: "domain",
      format: "text",
      url: `${REPO_RAW}/manual-direct.txt`,
      path: "./ruleset/sr-manual-direct.txt",
      interval: 86400,
    },
    "sr-manual-proxy-domain": {
      type: "http",
      behavior: "domain",
      format: "text",
      url: `${REPO_RAW}/manual-proxy-domain.txt`,
      path: "./ruleset/sr-manual-proxy-domain.txt",
      interval: 86400,
    },
    "sr-manual-proxy-ip": {
      type: "http",
      behavior: "ipcidr",
      format: "text",
      url: `${REPO_RAW}/manual-proxy-ip.txt`,
      path: "./ruleset/sr-manual-proxy-ip.txt",
      interval: 86400,
    },
    "sr-top500-direct": {
      type: "http",
      behavior: "domain",
      format: "text",
      url: `${REPO_RAW}/top500-direct.txt`,
      path: "./ruleset/sr-top500-direct.txt",
      interval: 86400,
    },
  });

  config.rules = [
    // 1. AdBlock (blackmatrix7 Advertising + anti-AD + Bilibili ad/telemetry hosts)
    "DOMAIN-SUFFIX,cm.bilibili.com,REJECT",
    "DOMAIN-SUFFIX,ad.bilibili.com,REJECT",
    "DOMAIN-SUFFIX,data.bilibili.com,REJECT",
    "DOMAIN-SUFFIX,dataflow.bilibili.com,REJECT",
    "DOMAIN-SUFFIX,cm.track.biligame.bilibili.com,REJECT",
    "RULE-SET,sr-ad-domain,REJECT",
    "RULE-SET,awavenue-ads,REJECT",
    "RULE-SET,sr-ad-ip,REJECT,no-resolve",

    // 2. Manual Direct
    "RULE-SET,sr-manual-direct,DIRECT",

    // 3. Manual Proxy (higher priority than Top500 Direct)
    "RULE-SET,sr-manual-proxy-domain," + proxyGroup,
    "DOMAIN-KEYWORD,amazon," + proxyGroup,
    "DOMAIN-KEYWORD,aws," + proxyGroup,
    "RULE-SET,sr-manual-proxy-ip," + proxyGroup + ",no-resolve",

    // 4. Top500 Direct
    "RULE-SET,sr-top500-direct,DIRECT",

    // 5. Private / LAN & China Direct
    "GEOIP,PRIVATE,DIRECT,no-resolve",
    "DOMAIN-SUFFIX,local,DIRECT",
    "DOMAIN-SUFFIX,lan,DIRECT",
    "DOMAIN-SUFFIX,internal,DIRECT",
    "DOMAIN-SUFFIX,cn,DIRECT",
    "GEOIP,CN,DIRECT",

    // 6. Whitelist fallback: proxy everything else
    "MATCH," + proxyGroup,
  ];

  return config;
}
