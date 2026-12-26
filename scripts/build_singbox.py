# -*- coding: utf-8 -*-
"""构建 iOS sing-box (SFI, 1.12–1.14 通用新语法) 零密钥规则模板与分组过滤表。

读取仓库单一事实源：
  - custom/Clash_Mi_Merge.src.yaml（dns.fake-ip-filter）
  - custom/proxy_groups.ini（策略组正则）

产出（不含任何节点凭证与 Tailscale auth_key）：
  - singbox/ios_singbox_template.json  纯合法 sing-box JSON 模板（__NODE_PLACEHOLDER__ 占位，自身即可通过 sing-box check）
  - singbox/group_filters.json         供 CF-Workers-SUB 等订阅后端动态填入节点与地区分组的过滤规则
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
SRC_CLASHMI = ROOT / "custom" / "Clash_Mi_Merge.src.yaml"
SRC_GROUPS = ROOT / "custom" / "proxy_groups.ini"
OUT_DIR = ROOT / "singbox"
OUT_TEMPLATE = OUT_DIR / "ios_singbox_template.json"
OUT_FILTERS = OUT_DIR / "group_filters.json"

NODE_PLACEHOLDER = "__NODE_PLACEHOLDER__"
SRS_BASE = "https://testingcf.jsdelivr.net/gh/MetaCubeX/meta-rules-dat@sing/geo"

REGION_GROUPS = [
    "🇭🇰 香港节点",
    "🇺🇸 美国节点",
    "🇯🇵 日本节点",
    "🇸🇬 新加坡节点",
    "🇼🇸 台湾节点",
    "🇰🇷 韩国节点",
]

REGEX_GROUP_ORDER = ["🏠 自建节点"] + REGION_GROUPS

ALL_NODE_GROUPS = [
    "🚀 手动选择",
    "🀄️ 优选地址",
    "📁 文件传输",
    "♻️ 自动选择",
]

GEOSITE_SETS: list[str] = [
    "private",
    "category-games@cn",
    "category-game-platforms-download",
    "category-public-tracker",
    "tencent",
    "category-communication",
    "openai",
    "category-ai-!cn",
    "category-social-media-!cn",
    "github",
    "category-speedtest",
    "steam",
    "youtube",
    "apple-tvplus",
    "apple-cn",
    "category-games",
    "microsoft@cn",
    "category-cryptocurrency",
    "googlefcm",
    "google",
    "tiktok",
    "netflix",
    "disney",
    "hbo",
    "primevideo",
    "category-emby",
    "spotify",
    "bahamut",
    "category-entertainment",
    "category-ecommerce",
    "gfw",
    "cn",
]

GEOIP_SETS: list[str] = [
    "private",
    "telegram",
    "twitter",
    "facebook",
    "google",
    "netflix",
    "cn",
]


def _parse_proxy_group_regexes() -> dict[str, str]:
    """从 custom/proxy_groups.ini 提取自建与六大地区分组的正则。"""
    regexes: dict[str, str] = {}
    for raw in SRC_GROUPS.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line.startswith("custom_proxy_group="):
            continue
        body = line[len("custom_proxy_group="):]
        parts = body.split("`")
        if len(parts) < 3:
            continue
        name, _, expr = parts[0], parts[1], parts[2]
        if name in REGEX_GROUP_ORDER:
            regexes[name] = expr
    missing = [g for g in REGEX_GROUP_ORDER if g not in regexes]
    if missing:
        raise ValueError(f"proxy_groups.ini missing regex groups: {missing}")
    return {g: regexes[g] for g in REGEX_GROUP_ORDER}


def _convert_fakeip_filter() -> tuple[list[str], list[str], list[str]]:
    """将 custom/Clash_Mi_Merge.src.yaml 的 dns.fake-ip-filter 转为 sing-box domain / domain_suffix / domain_regex。"""
    mi = yaml.safe_load(SRC_CLASHMI.read_text(encoding="utf-8"))
    raw_list: list[str] = (mi.get("dns") or {}).get("fake-ip-filter") or []

    domains: list[str] = []
    suffixes: list[str] = []
    regexes: list[str] = []
    seen_d: set[str] = set()
    seen_s: set[str] = set()
    seen_r: set[str] = set()

    def add_d(v: str) -> None:
        if v and v not in seen_d:
            seen_d.add(v)
            domains.append(v)

    def add_s(v: str) -> None:
        if v and v not in seen_s:
            seen_s.add(v)
            suffixes.append(v)

    def add_r(v: str) -> None:
        if v and v not in seen_r:
            seen_r.add(v)
            regexes.append(v)

    for item in raw_list:
        s = str(item).strip()
        if not s or s.startswith("geosite:") or s in ("+.ts.net", "ts.net"):
            # geosite 由 rule_set 承接；*.ts.net 由 dns_ts 独立承接
            continue
        if s.startswith("+."):
            rest = s[2:]
            if "*" in rest:
                pat = "^(.+\\.)?" + re.escape(rest).replace(r"\*", "[^.]+") + "$"
                add_r(pat)
            else:
                add_s(rest)
        elif "*" in s:
            pat = "^" + re.escape(s).replace(r"\*", "[^.]+") + "$"
            add_r(pat)
        else:
            add_d(s)

    # 补充前置直连高优先级单域名，保证走真实 IP 解析
    for extra in ("homebistro.bigrich.cc", "bsc-rpc.publicnode.com", "api.gopluslabs.io"):
        add_d(extra)

    return domains, suffixes, regexes


def _selector(tag: str, outbounds: list[str], default: str | None = None) -> dict[str, Any]:
    obj: dict[str, Any] = {
        "type": "selector",
        "tag": tag,
        "outbounds": outbounds,
    }
    if default and default in outbounds:
        obj["default"] = default
    elif outbounds:
        obj["default"] = outbounds[0]
    return obj


def _urltest(tag: str, outbounds: list[str]) -> dict[str, Any]:
    return {
        "type": "urltest",
        "tag": tag,
        "outbounds": outbounds,
        "url": "https://cp.cloudflare.com/generate_204",
        "interval": "5m",
        "tolerance": 50,
    }


def _build_groups() -> list[dict[str, Any]]:
    ph = [NODE_PLACEHOLDER]
    common_tail = [
        "🇺🇸 美国节点",
        "🇭🇰 香港节点",
        "🇯🇵 日本节点",
        "🇸🇬 新加坡节点",
        "🇼🇸 台湾节点",
        "🇰🇷 韩国节点",
        "🌐 其他地区",
        "♻️ 自动选择",
        "🎯 全球直连",
    ]
    return [
        _selector("🚀 手动选择", ph),
        _selector("🔗 Tailscale 内网", ["ts-ep", "🎯 全球直连"], default="ts-ep"),
        _selector("🀄️ 优选地址", ph),
        _selector("📁 文件传输", ph),
        _urltest("♻️ 自动选择", ph),
        _selector("💬 即时通讯", ["🚀 手动选择", "🀄️ 优选地址", "📁 文件传输"] + common_tail),
        _selector("🌐 社交媒体", ["🚀 手动选择", "🀄️ 优选地址", "📁 文件传输"] + common_tail),
        _selector("🚀 GitHub", ["📁 文件传输", "🚀 手动选择", "🀄️ 优选地址"] + common_tail),
        _selector("🤖 ChatGPT", ["🀄️ 优选地址", "📁 文件传输", "🚀 手动选择"] + common_tail),
        _selector("🤖 AI服务", ["🀄️ 优选地址", "📁 文件传输", "🚀 手动选择"] + common_tail),
        _selector(
            "📈 Crypto",
            ["🇭🇰 香港节点", "🚀 手动选择", "🀄️ 优选地址", "📁 文件传输"]
            + [x for x in common_tail if x != "🇭🇰 香港节点"],
        ),
        _selector("🎶 TikTok", ["🚀 手动选择", "🀄️ 优选地址", "📁 文件传输"] + common_tail),
        _selector("📹 YouTube", ["🚀 手动选择", "🀄️ 优选地址", "📁 文件传输"] + common_tail),
        _selector(
            "🎥 TV Box",
            ["🎯 全球直连", "🚀 手动选择", "🀄️ 优选地址", "📁 文件传输"]
            + [x for x in common_tail if x != "🎯 全球直连"],
        ),
        _selector(
            "🎥 Netflix",
            ["🇭🇰 香港节点", "🚀 手动选择", "🀄️ 优选地址", "📁 文件传输"]
            + [x for x in common_tail if x != "🇭🇰 香港节点"],
        ),
        _selector(
            "🎥 DisneyPlus",
            ["🇭🇰 香港节点", "🚀 手动选择", "🀄️ 优选地址", "📁 文件传输"]
            + [x for x in common_tail if x != "🇭🇰 香港节点"],
        ),
        _selector(
            "🎥 HBO",
            ["🇭🇰 香港节点", "🚀 手动选择", "🀄️ 优选地址", "📁 文件传输"]
            + [x for x in common_tail if x != "🇭🇰 香港节点"],
        ),
        _selector(
            "🎥 PrimeVideo",
            ["🇭🇰 香港节点", "🚀 手动选择", "🀄️ 优选地址", "📁 文件传输"]
            + [x for x in common_tail if x != "🇭🇰 香港节点"],
        ),
        _selector(
            "🎥 AppleTV+",
            ["🇭🇰 香港节点", "🚀 手动选择", "🀄️ 优选地址", "📁 文件传输"]
            + [x for x in common_tail if x != "🇭🇰 香港节点"],
        ),
        _selector(
            "🍎 App Store",
            ["🇺🇸 美国节点", "🇭🇰 香港节点", "🚀 手动选择", "🀄️ 优选地址", "📁 文件传输"]
            + [x for x in common_tail if x not in ("🇺🇸 美国节点", "🇭🇰 香港节点")],
        ),
        _selector(
            "🎥 Emby",
            ["🇭🇰 香港节点", "🚀 手动选择", "🀄️ 优选地址", "📁 文件传输"]
            + [x for x in common_tail if x != "🇭🇰 香港节点"],
        ),
        _selector(
            "🎻 Spotify",
            ["🇭🇰 香港节点", "🚀 手动选择", "🀄️ 优选地址", "📁 文件传输"]
            + [x for x in common_tail if x != "🇭🇰 香港节点"],
        ),
        _selector("📺 Bahamut", ["🇼🇸 台湾节点", "🚀 手动选择", "🎯 全球直连"]),
        _selector(
            "🌎 国外媒体",
            ["🇺🇸 美国节点", "🚀 手动选择", "🀄️ 优选地址", "📁 文件传输"]
            + [x for x in common_tail if x != "🇺🇸 美国节点"],
        ),
        _selector(
            "🛒 国外电商",
            ["🇺🇸 美国节点", "🚀 手动选择", "🀄️ 优选地址", "📁 文件传输"]
            + [x for x in common_tail if x != "🇺🇸 美国节点"],
        ),
        _selector("📢 谷歌FCM", ["🀄️ 优选地址", "📁 文件传输", "🚀 手动选择"] + common_tail),
        _selector("🇬 谷歌服务", ["🀄️ 优选地址", "📁 文件传输", "🚀 手动选择"] + common_tail),
        _selector(
            "🍎 苹果中国",
            ["🎯 全球直连", "🚀 手动选择", "🀄️ 优选地址", "📁 文件传输", "🇭🇰 香港节点", "🇺🇸 美国节点"]
            + [x for x in common_tail if x not in ("🎯 全球直连", "🇭🇰 香港节点", "🇺🇸 美国节点")],
        ),
        _selector(
            "Ⓜ️ 微软中国",
            ["🎯 全球直连", "🚀 手动选择", "🀄️ 优选地址", "📁 文件传输", "🇭🇰 香港节点", "🇺🇸 美国节点"]
            + [x for x in common_tail if x not in ("🎯 全球直连", "🇭🇰 香港节点", "🇺🇸 美国节点")],
        ),
        _selector(
            "🎮 游戏平台",
            ["🎯 全球直连", "🚀 手动选择", "🀄️ 优选地址", "📁 文件传输", "🇭🇰 香港节点", "🇺🇸 美国节点"]
            + [x for x in common_tail if x not in ("🎯 全球直连", "🇭🇰 香港节点", "🇺🇸 美国节点")],
        ),
        _selector(
            "🎮 Steam",
            ["🎯 全球直连", "🚀 手动选择", "🀄️ 优选地址", "📁 文件传输", "🇭🇰 香港节点", "🇺🇸 美国节点"]
            + [x for x in common_tail if x not in ("🎯 全球直连", "🇭🇰 香港节点", "🇺🇸 美国节点")],
        ),
        _selector(
            "🚀 测速工具",
            ["🎯 全球直连", "🚀 手动选择", "🀄️ 优选地址", "📁 文件传输", "🇭🇰 香港节点", "🇺🇸 美国节点"]
            + [x for x in common_tail if x not in ("🎯 全球直连", "🇭🇰 香港节点", "🇺🇸 美国节点")],
        ),
        _selector("🐟 漏网之鱼", ["🚀 手动选择", "🀄️ 优选地址", "📁 文件传输"] + common_tail),
        _urltest("🏠 自建节点", ph),
        _selector("🇭🇰 香港节点", ph),
        _selector("🇺🇸 美国节点", ph),
        _urltest("🇯🇵 日本节点", ph),
        _urltest("🇸🇬 新加坡节点", ph),
        _urltest("🇼🇸 台湾节点", ph),
        _urltest("🇰🇷 韩国节点", ph),
        _urltest("🌐 其他地区", ph),
        _selector("🎯 全球直连", ["direct"], default="direct"),
    ]


def _build_rule_sets() -> list[dict[str, Any]]:
    rsets: list[dict[str, Any]] = []
    for name in GEOSITE_SETS:
        rsets.append(
            {
                "tag": f"geosite-{name}",
                "type": "remote",
                "format": "binary",
                "url": f"{SRS_BASE}/geosite/{name}.srs",
                "http_client": "proxy-http",
                "update_interval": "1d",
            }
        )
    for name in GEOIP_SETS:
        rsets.append(
            {
                "tag": f"geoip-{name}",
                "type": "remote",
                "format": "binary",
                "url": f"{SRS_BASE}/geoip/{name}.srs",
                "http_client": "proxy-http",
                "update_interval": "1d",
            }
        )
    return rsets


def render_template() -> dict[str, Any]:
    bypass_d, bypass_s, bypass_r = _convert_fakeip_filter()
    dns_rules: list[dict[str, Any]] = [
        {"domain_suffix": ["ts.net"], "server": "dns_ts"},
        {"query_type": ["AAAA"], "action": "reject"},
        {"domain": ["stun.qq.com", "stun.miwifi.com", "stun.syncthing.net"], "server": "dns_direct"},
        {"domain_regex": [r"^(stun[0-9]*|turn[0-9]*)\."], "action": "reject"},
        {"domain_suffix": ["stunserver.org"], "action": "reject"},
        {"domain": bypass_d, "server": "dns_direct"},
        {"domain_suffix": bypass_s, "server": "dns_direct"},
    ]
    if bypass_r:
        dns_rules.append({"domain_regex": bypass_r, "server": "dns_direct"})
    dns_rules.extend(
        [
            {
                "rule_set": [
                    "geosite-private",
                    "geosite-cn",
                    "geosite-apple-cn",
                    "geosite-microsoft@cn",
                    "geosite-tencent",
                    "geosite-category-games@cn",
                ],
                "server": "dns_direct",
            },
            {"query_type": ["A"], "server": "dns_fakeip"},
        ]
    )

    return {
        "log": {"level": "info", "timestamp": True},
        "dns": {
            "servers": [
                {"type": "https", "tag": "dns_direct", "server": "223.5.5.5", "path": "/dns-query"},
                {"type": "https", "tag": "dns_remote", "server": "1.1.1.1", "path": "/dns-query", "detour": "🚀 手动选择"},
                {"type": "fakeip", "tag": "dns_fakeip", "inet4_range": "198.18.0.0/15"},
                {"type": "tailscale", "tag": "dns_ts", "endpoint": "ts-ep", "accept_default_resolvers": False},
            ],
            "rules": dns_rules,
            "final": "dns_remote",
            "reverse_mapping": True,
        },
        "http_clients": [
            {
                "tag": "proxy-http",
                "detour": "🚀 手动选择",
            }
        ],
        "endpoints": [
            {
                "type": "tailscale",
                "tag": "ts-ep",
                "state_directory": "tailscale",
                "hostname": "iphone-singbox",
                "accept_routes": True,
            }
        ],
        "inbounds": [
            {
                "type": "tun",
                "tag": "tun-in",
                "address": ["172.19.0.1/30"],
                "mtu": 1420,
                "auto_route": True,
                "strict_route": True,
            }
        ],
        "outbounds": _build_groups()
        + [
            {"type": "direct", "tag": NODE_PLACEHOLDER},
            {"type": "direct", "tag": "direct"},
        ],
        "route": {
            "rules": [
                {"action": "sniff"},
                {"protocol": "dns", "action": "hijack-dns"},
                {"ip_cidr": ["100.64.0.0/10", "fd7a:115c:a1e0::/48"], "outbound": "ts-ep"},
                {"domain_suffix": ["ts.net"], "outbound": "ts-ep"},
                {"ip_cidr": ["192.168.8.0/24", "192.168.66.0/24", "192.168.100.0/24"], "outbound": "🔗 Tailscale 内网"},
                {"network": "udp", "port": 443, "action": "reject"},
                {
                    "domain": [
                        "bsc-rpc.publicnode.com",
                        "api.gopluslabs.io",
                        "stun.qq.com",
                        "stun.miwifi.com",
                        "stun.syncthing.net",
                        "homebistro.bigrich.cc",
                        "c.ha.zdz.plus",
                        "BigRichNAS",
                    ],
                    "outbound": "🎯 全球直连",
                },
                {"domain_regex": [r"^(stun[0-9]*|turn[0-9]*)\."], "action": "reject"},
                {"domain_suffix": ["stunserver.org"], "action": "reject"},
                {
                    "ip_cidr": [
                        "45.62.118.67/32",
                        "192.210.136.225/32",
                        "198.41.192.0/24",
                        "198.41.200.0/24",
                    ],
                    "outbound": "🎯 全球直连",
                },
                {"rule_set": ["geosite-private", "geoip-private"], "outbound": "🎯 全球直连"},
                {"domain_suffix": ["tailscale.com", "tailscale.io"], "outbound": "🀄️ 优选地址"},
                {
                    "domain_suffix": [
                        "jimxtc.com",
                        "cqkpx.com",
                        "dytt-tvs.com",
                        "dytt-tupian.com",
                        "dyttzyapi.com",
                    ],
                    "outbound": "🎥 TV Box",
                },
                {
                    "domain_suffix": ["jsdelivr.net", "jsdelivr.com", "drleao.cn", "hzjvlo.cn"],
                    "outbound": "🚀 手动选择",
                },
                {
                    "domain_suffix": [
                        "quickconnect.to",
                        "quickconnect.cn",
                        "synology.com",
                        "synology.cn",
                        "synology.me",
                        "BigRichNAS.local",
                        "heiyu.space",
                        "lazycat.cloud",
                        "anydesk.com",
                        "net.anydesk.com",
                        "anydesk.com.cn",
                        "net.anydesk.com.cn",
                    ],
                    "outbound": "🎯 全球直连",
                },
                {"domain_keyword": ["blueair"], "outbound": "🎯 全球直连"},
                {
                    "domain_suffix": [
                        "apple-pay.com",
                        "applepay.com",
                        "applepaycash.cn",
                        "applepaysupplies.cn",
                        "applewallet.com",
                        "smp-device.apple.com",
                        "smp-device-content.apple.com",
                        "smp-payment.apple.com",
                        "apple-pay-gateway.apple.com",
                        "pass.id.apple.com",
                        "wallet.apple.com",
                        "api.apple-pay.com",
                        "c-apple-pay.apple.com",
                        "smoot.apple.com",
                        "unionpay.com",
                        "unionpay.cn",
                        "unionpay.net",
                        "unionpaysecure.com",
                        "unionpayintl.com",
                        "unionpayintl.cn",
                        "95516.com",
                        "95516.cn",
                        "95516.net",
                        "chinaums.com",
                        "chinapay.com",
                        "chinapay.cn",
                        "chinaunionpay.com",
                        "chinaunionpay.com.cn",
                        "chinaunionpay.net",
                        "cup.com.cn",
                        "cup62.cn",
                        "cloudpay.com.cn",
                        "airepay.net",
                        "chinapayhongkong.com",
                    ],
                    "outbound": "🎯 全球直连",
                },
                {"domain_keyword": ["apple-pay"], "outbound": "🎯 全球直连"},
                {
                    "rule_set": [
                        "geosite-category-games@cn",
                        "geosite-category-game-platforms-download",
                        "geosite-category-public-tracker",
                        "geosite-tencent",
                    ],
                    "outbound": "🎯 全球直连",
                },
                {
                    "domain_suffix": [
                        "servicewechat.com",
                        "weixin.qq.com",
                        "wechat.com",
                        "weixin.com",
                        "qpic.cn",
                        "qlogo.cn",
                        "tenpay.com",
                        "tencent-cloud.net",
                        "tdnsv6.com",
                        "tdnsvod1.cn",
                    ],
                    "outbound": "🎯 全球直连",
                },
                {"rule_set": ["geosite-category-communication"], "outbound": "💬 即时通讯"},
                {"rule_set": ["geosite-openai"], "outbound": "🤖 ChatGPT"},
                {"rule_set": ["geosite-category-ai-!cn"], "outbound": "🤖 AI服务"},
                {"rule_set": ["geosite-category-social-media-!cn"], "outbound": "🌐 社交媒体"},
                {"rule_set": ["geosite-github"], "outbound": "🚀 GitHub"},
                {"rule_set": ["geosite-category-speedtest"], "outbound": "🚀 测速工具"},
                {"rule_set": ["geosite-steam"], "outbound": "🎮 Steam"},
                {"rule_set": ["geosite-youtube"], "outbound": "📹 YouTube"},
                {"rule_set": ["geosite-apple-tvplus"], "outbound": "🎥 AppleTV+"},
                {
                    "domain_suffix": ["apps.apple.com", "itunes.apple.com", "appsto.re", "mzstatic.com"],
                    "outbound": "🍎 App Store",
                },
                {"rule_set": ["geosite-apple-cn"], "outbound": "🍎 苹果中国"},
                {
                    "domain_suffix": [
                        "icloud.com",
                        "icloud-content.com",
                        "cdn-apple.com",
                        "icloud.com.cn",
                        "apple.com.cn",
                    ],
                    "outbound": "🍎 苹果中国",
                },
                {"rule_set": ["geosite-category-games"], "outbound": "🎮 游戏平台"},
                {"rule_set": ["geosite-microsoft@cn"], "outbound": "Ⓜ️ 微软中国"},
                {"domain_keyword": ["filen", "googledrive"], "outbound": "📁 文件传输"},
                {
                    "domain_suffix": [
                        "drive.google.com",
                        "googledrive.com",
                        "docs.google.com",
                        "drivefrontend-pa.googleapis.com",
                        "signaler-pa.googleapis.com",
                        "signaler-pa.clients6.google.com",
                    ],
                    "outbound": "📁 文件传输",
                },
                {"domain_suffix": ["bigrich.cc"], "outbound": "🚀 手动选择"},
                {"domain_keyword": ["qzymetc"], "outbound": "🇭🇰 香港节点"},
                {"rule_set": ["geosite-category-cryptocurrency"], "outbound": "📈 Crypto"},
                {"domain_suffix": ["awswaf.com"], "outbound": "📈 Crypto"},
                {
                    "domain_suffix": [
                        "taobao.com",
                        "tmall.com",
                        "alicdn.com",
                        "alibabadns.com",
                        "tbcache.com",
                        "umeng.com",
                    ],
                    "outbound": "🎯 全球直连",
                },
                {"ip_cidr": ["47.246.0.0/16", "47.251.0.0/16", "47.88.0.0/17"], "outbound": "🎯 全球直连"},
                {"rule_set": ["geosite-googlefcm"], "outbound": "📢 谷歌FCM"},
                {"rule_set": ["geosite-google"], "outbound": "🇬 谷歌服务"},
                {"rule_set": ["geosite-tiktok"], "outbound": "🎶 TikTok"},
                {"rule_set": ["geosite-netflix"], "outbound": "🎥 Netflix"},
                {"rule_set": ["geosite-disney"], "outbound": "🎥 DisneyPlus"},
                {"rule_set": ["geosite-hbo"], "outbound": "🎥 HBO"},
                {"rule_set": ["geosite-primevideo"], "outbound": "🎥 PrimeVideo"},
                {"rule_set": ["geosite-category-emby"], "outbound": "🎥 Emby"},
                {"rule_set": ["geosite-spotify"], "outbound": "🎻 Spotify"},
                {"rule_set": ["geosite-bahamut"], "outbound": "📺 Bahamut"},
                {"rule_set": ["geosite-category-entertainment"], "outbound": "🌎 国外媒体"},
                {"rule_set": ["geosite-category-ecommerce"], "outbound": "🛒 国外电商"},
                {"rule_set": ["geosite-gfw"], "outbound": "🚀 手动选择"},
                {"rule_set": ["geoip-telegram"], "outbound": "💬 即时通讯"},
                {"rule_set": ["geoip-twitter", "geoip-facebook"], "outbound": "🌐 社交媒体"},
                {"rule_set": ["geoip-google"], "outbound": "🇬 谷歌服务"},
                {"rule_set": ["geoip-netflix"], "outbound": "🎥 Netflix"},
                {"rule_set": ["geosite-cn", "geoip-cn"], "outbound": "🎯 全球直连"},
            ],
            "rule_set": _build_rule_sets(),
            "final": "🐟 漏网之鱼",
            "auto_detect_interface": True,
            "default_domain_resolver": "dns_direct",
        },
        "experimental": {
            "cache_file": {
                "enabled": True,
                "store_fakeip": True,
                "store_dns": True,
            }
        },
    }


def render_filters() -> dict[str, Any]:
    return {
        "placeholder_tag": NODE_PLACEHOLDER,
        "all_node_groups": ALL_NODE_GROUPS,
        "regex_groups": _parse_proxy_group_regexes(),
        "other_region_group": "🌐 其他地区",
        "region_union_groups": REGION_GROUPS,
        "fallback_outbound": "🚀 手动选择",
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_TEMPLATE.write_text(
        json.dumps(render_template(), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    OUT_FILTERS.write_text(
        json.dumps(render_filters(), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[build_singbox] wrote {OUT_TEMPLATE.relative_to(ROOT)} & {OUT_FILTERS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
