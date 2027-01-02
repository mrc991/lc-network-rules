# -*- coding: utf-8 -*-
"""产物不变量检查。迁移自 mrc991/ShadowRocket-rules scripts/test_invariants.py，去掉 sing-box，补 Clash ini 与覆写检查。

用法：先跑 build.py，再跑本脚本；任一断言失败即非零退出。
"""
from __future__ import annotations

import ipaddress
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
import build_clash  # noqa: E402
import build_shadowrocket as merge  # noqa: E402
import sr_base as base  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
INI = ROOT / "clash" / "Custom_Clash.ini"
SR = ROOT / "shadowrocket" / "Custom_Shadowrocket_whitelist_ad.conf"

FIXTURE_INI = """
[custom]
ruleset=🎥 AppleTV+,[]GEOSITE,apple-tvplus
ruleset=🍎 App Store,[]DOMAIN-SUFFIX,apps.apple.com
ruleset=🍎 App Store,[]DOMAIN-SUFFIX,itunes.apple.com
ruleset=🍎 苹果中国,[]GEOSITE,apple-cn
ruleset=🎯 全球直连,[]DOMAIN-SUFFIX,unionpay.com
ruleset=🎯 全球直连,[]DOMAIN-SUFFIX,95516.com
ruleset=🐟 漏网之鱼,[]FINAL
custom_proxy_group=🎯 全球直连`select`[]DIRECT
custom_proxy_group=🎥 AppleTV+`select`[]🇭🇰 香港节点`[]🎯 全球直连
custom_proxy_group=🍎 App Store`select`[]🇺🇸 美国节点`[]🎯 全球直连
custom_proxy_group=🍎 苹果中国`select`[]🎯 全球直连`[]🚀 手动选择
custom_proxy_group=🇭🇰 香港节点`url-test`(港)`https://cp.cloudflare.com/generate_204`300,,50
custom_proxy_group=🇺🇸 美国节点`url-test`(美)`https://cp.cloudflare.com/generate_204`300,,50
custom_proxy_group=🐟 漏网之鱼`select`[]🚀 手动选择`[]🎯 全球直连
"""


def _fail(msg: str) -> None:
    raise AssertionError(msg)


# ---------- Clash 分流 ----------

def test_overlay_anchor_guard() -> None:
    """锚点不存在或重复时必须失败，不能静默插错位置。"""
    lines = ["[custom]", "a", "b", "b"]
    for bad in ({"after": "zzz", "lines": "x"}, {"after": "b", "lines": "x"}):
        try:
            build_clash.apply_ops(lines, [bad])
        except build_clash.BuildError:
            continue
        _fail(f"apply_ops should reject {bad}")
    out = build_clash.apply_ops(lines, [{"after": "a", "lines": "x\ny"}])
    if out != ["[custom]", "a", "x", "y", "b", "b"]:
        _fail(f"apply_ops after wrong: {out}")


def test_clash_ini() -> None:
    text = INI.read_text(encoding="utf-8")
    lines = text.splitlines()
    must = [
        "ruleset=🎯 全球直连,[]GEOIP,cn,no-resolve",
        "ruleset=🀄️ 优选地址,[]DOMAIN-SUFFIX,tailscale.com",
        "ruleset=🎯 全球直连,[]IP-CIDR,45.62.118.67/32,no-resolve",
        "ruleset=🚀 手动选择,[]DOMAIN-SUFFIX,jsdelivr.net",
        "ruleset=🚀 手动选择,[]DOMAIN-SUFFIX,drleao.cn",
        "ruleset=🚀 手动选择,[]DOMAIN-SUFFIX,hzjvlo.cn",
        "ruleset=🎯 全球直连,[]GEOSITE,Tencent",
        "ruleset=🍎 App Store,[]DOMAIN-SUFFIX,apps.apple.com",
        "ruleset=🎯 全球直连,[]DOMAIN-SUFFIX,95516.com",
        "ruleset=🎯 全球直连,[]DOMAIN-SUFFIX,synology.com",
        "ruleset=🎯 全球直连,[]DOMAIN,c.ha.zdz.plus",
        "ruleset=🎯 全球直连,[]DOMAIN,homebistro.bigrich.cc",
        "ruleset=🎯 全球直连,[]DOMAIN,bsc-rpc.publicnode.com",
        "ruleset=🎯 全球直连,[]DOMAIN,api.gopluslabs.io",
        "ruleset=📈 Crypto,[]DOMAIN-SUFFIX,awswaf.com",
        "ruleset=🎯 全球直连,[]DOMAIN-SUFFIX,usemagpie.ai",
        "ruleset=💻 开发与下载,[]GEOSITE,github",
        "ruleset=💻 开发与下载,[]DOMAIN-SUFFIX,synologydownload.com",
        "ruleset=💻 开发与下载,[]DOMAIN-SUFFIX,pypi.org",
        "ruleset=🀄️ 优选地址,[]DOMAIN-SUFFIX,bitwarden.com",
        "ruleset=🤖 AI服务,[]GEOSITE,openai",
        "ruleset=🇬 谷歌服务,[]GEOSITE,googlefcm",
        "ruleset=🎮 游戏平台,[]GEOSITE,steam",
        "ruleset=🍎 苹果中国,[]DOMAIN-SUFFIX,ls.apple.com",
        "ruleset=🍎 苹果中国,[]DOMAIN-SUFFIX,gdmf.apple.com",
        "ruleset=🚀 手动选择,[]DOMAIN-SUFFIX,bigrich.cc",
        "ruleset=🐟 漏网之鱼,[]FINAL",
        "enable_rule_generator=true",
        "overwrite_original_rules=true",
    ]
    for m in must:
        if m not in lines:
            _fail(f"Custom_Clash.ini missing: {m}")
    if "ruleset=🎯 全球直连,[]GEOIP,cn\n" in text + "\n":
        _fail("GEOIP,cn without no-resolve")
    for name in ("🇭🇰 香港节点", "🇺🇸 美国节点"):
        grp = next(ln for ln in lines if ln.startswith(f"custom_proxy_group={name}`"))
        if not grp.startswith(f"custom_proxy_group={name}`select`") or "`url-test`" in grp:
            _fail(f"{name} group must be select: {grp[:120]}")
    # 顺序：个人前置规则在上游直连表之前；App Store 在苹果中国之前
    def pos(s: str) -> int:  # 只看 ruleset 行，注释里出现同名字符串不算
        return next(i for i, ln in enumerate(lines) if ln.startswith("ruleset=") and s in ln)
    if not pos("DOMAIN,bsc-rpc.publicnode.com") < pos("DOMAIN,api.gopluslabs.io") < pos("category-cryptocurrency"):
        _fail("BSC RPC / GoPlus DIRECT must precede category-cryptocurrency")
    for gone in ("api.dexscreener.com", "api.mainnet-beta.solana.com"):
        if gone in text:
            _fail(f"Custom_Clash.ini must not contain removed domain {gone}")
    if not pos("DOMAIN-SUFFIX,jsdelivr.net") < pos("Custom_Direct_Domain"):
        _fail("jsdelivr proxy must precede Custom_Direct_Domain")
    if not pos("45.62.118.67/32") < pos("Custom_Port_Direct"):
        _fail("DERP direct must precede non-standard ports")
    if not pos("GEOSITE,Tencent") < pos("category-communication"):
        _fail("Tencent direct must precede category-communication")
    if not pos("apple-tvplus") < pos("🍎 App Store,[]DOMAIN-SUFFIX,apps.apple.com") < pos("apple-cn"):
        _fail("order must be AppleTV+ < App Store < 苹果中国")
    if "🍎 苹果服务" in text or "Ⓜ️ 微软服务" in text:
        _fail("upstream 苹果服务/微软服务 must be replaced")
    for retired in ("🤖 ChatGPT", "🚀 GitHub", "🎮 Steam", "📢 谷歌FCM",
                    "🎥 DisneyPlus", "🎥 HBO", "🎥 PrimeVideo", "🎥 Emby", "🎻 Spotify", "📺 Bahamut"):
        if retired in text:
            _fail(f"Custom_Clash.ini still contains retired/merged group: {retired}")
    # 分组引用校验再跑一遍（与构建期相同逻辑）
    build_clash.validate(text, [])


# ---------- Shadowrocket ----------

def test_dns_helpers() -> None:
    assert "223.5.5.5" in base.PRIMARY_DNS and "1.12.12.12" in base.PRIMARY_DNS
    assert "#proxy" not in base.PRIMARY_DNS and "dns.google" not in base.PRIMARY_DNS
    assert "1.1.1.1" not in base.PRIMARY_DNS + base.FALLBACK_DNS
    assert "8.8.8.8" not in base.FALLBACK_DNS and "223.5.5.5" in base.FALLBACK_DNS


def test_priority_us_appstore_and_unionpay() -> None:
    rules = base.priority_direct_rules()
    text = "\n".join(rules)
    if "95516.com" not in text or "unionpay.com" not in text:
        _fail("priority rules missing UnionPay domains")
    if "smp-device.apple.com" not in text or "apple-pay-gateway.apple.com" not in text:
        _fail("priority rules missing Apple Pay domains")
    if "PROCESS-NAME,AppStore,🍎 App Store" not in text:
        _fail("AppStore process must go to 🍎 App Store")
    if any("AppStore,🎯 全球直连" in x for x in rules):
        _fail("AppStore must not be DIRECT for US Apple ID")
    if any(x.startswith(("DOMAIN-SUFFIX,apple.com,", "DOMAIN-SUFFIX,itunes.apple.com,")) for x in rules):
        _fail("apple.com / itunes.apple.com must not be prepended")


def test_overlay_order_appletv_then_appstore() -> None:
    rules = base.parse_ini_rules(FIXTURE_INI)
    tv = next(i for i, r in enumerate(rules) if "AppleTV" in r)
    store = next(i for i, r in enumerate(rules) if r.startswith("DOMAIN-SUFFIX,itunes.apple.com,"))
    if not tv < store:
        _fail("AppleTV must precede itunes.apple.com")
    if any("Apple/Apple.list" in r for r in rules):
        _fail("Apple.list (17.0.0.0/8) must not be used")
    groups = base.parse_ini_groups(FIXTURE_INI)
    line = next((g for g in groups if g.startswith("🍎 App Store =")), "")
    if not line.startswith("🍎 App Store = select,🇺🇸 美国节点"):
        _fail(f"App Store group must default to US: {line}")


def test_list_name_mapping() -> None:
    ini = "\n".join(
        f"ruleset=🎯 全球直连,clash-{k}:https://x/rule/{f},28800"
        for k, f in [("domain", "Custom_Direct_Domain.yaml"), ("classic", "Custom_Direct_Classical_IP.yaml"),
                     ("domain", "Steam_CDN_Domain.mrs"), ("classic", "Steam_CDN_Classical_IP.yaml")]
    )
    rules = base.parse_ini_rules(ini)
    urls = [r.split(",")[1].rsplit("/", 1)[-1] for r in rules]
    if urls != ["Custom_Direct.list", "Steam_CDN.list"]:
        _fail(f"list mapping/dedupe wrong: {urls}")


def test_rewrite_general_doh() -> None:
    out = "\n".join(merge.rewrite_general([
        "ipv6 = false",
        "skip-proxy = localhost, captive.apple.com",
        "dns-server = https://dns.alidns.com/dns-query, https://doh.pub/dns-query",
    ]))
    if "https://223.5.5.5/dns-query" not in out or "fallback-dns-server" not in out or "95516.com" not in out:
        _fail("rewrite_general incomplete")
    if any(x in out for x in ("dns.google", "1.1.1.1", "dns.alidns.com", "doh.pub")):
        _fail("rewrite_general still has upstream/overseas DNS")


def test_shadowrocket_conf() -> None:
    text = SR.read_text(encoding="utf-8")
    dns_line = next((ln for ln in text.splitlines() if re.match(r"^\s*dns-server\s*=", ln, re.I)), "")
    if "https://223.5.5.5/dns-query" not in dns_line or "#proxy" in dns_line or "dns.google" in dns_line:
        _fail(f"DNS not aligned with Clash Mi: {dns_line}")
    if "GEOIP,CN,🎯 全球直连,no-resolve" not in text or "ipv6 = false" not in text:
        _fail("GEOIP,CN no-resolve / ipv6=false missing")
    for ln in text.splitlines():
        head = ln.split(",", 1)[0].strip().upper()
        if head in ("GEOIP", "IP-CIDR", "IP-CIDR6", "IP-ASN") and "no-resolve" not in ln.lower():
            _fail(f"IP rule without no-resolve (DNS leak): {ln}")
    for m in ("DOMAIN-SUFFIX,95516.com,🎯 全球直连", "PROCESS-NAME,AppStore,🍎 App Store",
              "🍎 App Store = select,🇺🇸 美国节点", "DOMAIN-SUFFIX,itunes.apple.com,🍎 App Store",
              "DOMAIN-SUFFIX,jsdelivr.net,🚀 手动选择", "DOMAIN-SUFFIX,jsdelivr.com,🚀 手动选择",
              "DOMAIN-SUFFIX,drleao.cn,🚀 手动选择", "DOMAIN-SUFFIX,hzjvlo.cn,🚀 手动选择",
              "DOMAIN,c.ha.zdz.plus,🎯 全球直连", "DOMAIN-SUFFIX,awswaf.com,📈 Crypto",
              "DOMAIN,bsc-rpc.publicnode.com,🎯 全球直连",
              "DOMAIN,api.gopluslabs.io,🎯 全球直连"):
        if m not in text:
            _fail(f"shadowrocket conf missing: {m}")
    for name in ("🇭🇰 香港节点", "🇺🇸 美国节点"):
        if f"{name} = select," not in text or f"{name} = url-test" in text:
            _fail(f"shadowrocket {name} group must be select")
    for gone in ("api.dexscreener.com", "api.mainnet-beta.solana.com"):
        if gone in text:
            _fail(f"shadowrocket conf must not contain removed domain {gone}")
    for bad in ("PROCESS-NAME,AppStore,🎯 全球直连", "DOMAIN-SUFFIX,apple.com,🍎 苹果中国",
                "Apple/Apple.list,🍎 苹果中国", "DOMAIN-SUFFIX,jsdelivr.net,🎯 全球直连"):
        if bad in text:
            _fail(f"shadowrocket conf must not contain: {bad}")
    if not 0 <= text.find("AppleTV/AppleTV.list") < text.find("DOMAIN-SUFFIX,itunes.apple.com,🍎 App Store"):
        _fail("AppleTV list must appear before itunes.apple.com")
    if not 0 <= text.find("DOMAIN-SUFFIX,jsdelivr.net,🚀 手动选择") < text.find("Custom_Direct.list"):
        _fail("jsdelivr proxy must appear before Custom_Direct.list")
    if "mrc991/Custom_OpenClash_Rules" in text or "mrc991/ShadowRocket-rules" in text:
        _fail("shadowrocket conf still references retired repos")
    if not text.strip().endswith("FINAL,🐟 漏网之鱼") and "\nFINAL,🐟 漏网之鱼\n" not in text:
        _fail("missing FINAL 漏网之鱼")
    # 策略组：规则里用到的分组必须在 [Proxy Group] 定义
    groups = {ln.split(" = ", 1)[0] for ln in text.split("[Proxy Group]", 1)[1].split("[Rule]", 1)[0].splitlines() if " = " in ln}
    rule_part = text.split("[Rule]", 1)[1].split("\n[", 1)[0]
    for ln in rule_part.splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        parts = [p.strip() for p in s.split(",")]
        pol = parts[1] if parts[0] == "FINAL" else (parts[2] if len(parts) > 2 else "")
        if pol and pol.upper() not in ("DIRECT", "REJECT", "PROXY", "REJECT-DICT", "REJECT-TINYGIF", "REJECT-ARRAY") \
                and pol not in groups and not pol.startswith("("):
            _fail(f"rule references undefined policy {pol!r}: {s[:100]}")


# ---------- 覆写 ----------

def test_overwrites() -> None:
    mi = yaml.safe_load((ROOT / "custom" / "Clash_Mi_Merge.src.yaml").read_text(encoding="utf-8"))
    if mi["tun"]["strict-route"] is not False or mi["tun"]["stack"] != "system":
        _fail("Clash Mi tun must be strict-route=false, stack=system")
    if mi.get("ipv6") is not False or mi["dns"].get("ipv6") is not False:
        _fail("Clash Mi ipv6 must be false")
    if mi["dns"].get("fallback"):
        _fail("Clash Mi dns.fallback must be empty")
    if mi.get("find-process-mode") != "always":
        _fail("Clash Mi find-process-mode must be always so PROCESS-NAME rules hit")
    # 安全加固：关闭局域网开放代理、TUN 排除 Tailscale/内网、STUN 前置 REJECT、国内 DoH
    if mi.get("allow-lan") is not False:
        _fail("Clash Mi allow-lan must be false (no LAN-open proxy)")
    if mi.get("bind-address") != "127.0.0.1":
        _fail("Clash Mi bind-address must be 127.0.0.1")
    excl = mi["tun"].get("route-exclude-address") or []
    for cidr in ("100.64.0.0/10", "fd7a:115c:a1e0::/48", "192.168.0.0/16", "10.0.0.0/8", "172.16.0.0/12"):
        if cidr not in excl:
            _fail(f"Clash Mi tun.route-exclude-address missing {cidr}")
    dns = mi["dns"]
    for key in ("nameserver", "proxy-server-nameserver"):
        for ns in dns.get(key) or []:
            if not str(ns).startswith("https://"):
                _fail(f"Clash Mi dns.{key} must use DoH: {ns}")
    for ns in (dns.get("nameserver-policy") or {}).get("geosite:cn", []):
        if not str(ns).startswith("https://"):
            _fail(f"Clash Mi dns.nameserver-policy geosite:cn must use DoH: {ns}")
    for ns in dns.get("default-nameserver") or []:
        if str(ns).startswith("https://"):
            _fail(f"Clash Mi dns.default-nameserver must stay plain IP: {ns}")
    if dns.get("respect-rules") is not True:
        _fail("Clash Mi dns.respect-rules must be true")
    if "rule-providers" in mi:
        _fail("Clash Mi must not carry AdBlock rule-providers")
    if "global-client-fingerprint" in mi:
        _fail("Clash Mi must not carry deprecated global-client-fingerprint")
    rules = mi.get("prepend-rules") or []
    if rules[0] != "AND,((NETWORK,udp),(DST-PORT,443)),REJECT":
        _fail("Clash Mi prepend-rules[0] must be QUIC REJECT")
    crypto_rpc = (
        "DOMAIN,bsc-rpc.publicnode.com,DIRECT",
        "DOMAIN,api.gopluslabs.io,DIRECT",
    )
    if rules[1:3] != list(crypto_rpc):
        _fail("BSC RPC / GoPlus DIRECT must sit immediately after QUIC REJECT")
    for gone in ("api.dexscreener.com", "api.mainnet-beta.solana.com"):
        if any(gone in r for r in rules):
            _fail(f"Clash Mi prepend-rules must not contain removed domain {gone}")
    if any(r.split(",")[0] == "DOMAIN-KEYWORD" and "stun" in r.lower() for r in rules):
        _fail("Clash Mi prepend-rules must not use broad DOMAIN-KEYWORD stun")
    whitelist = ("DOMAIN,stun.qq.com,DIRECT", "DOMAIN,stun.miwifi.com,DIRECT", "DOMAIN,stun.syncthing.net,DIRECT")
    block_rules = ("DOMAIN-REGEX,^(stun[0-9]*|turn[0-9]*)\\.,REJECT", "DOMAIN-SUFFIX,stunserver.org,REJECT")
    for r in whitelist + block_rules:
        if r not in rules:
            _fail(f"Clash Mi prepend-rules missing {r}")
    drive_idx = rules.index("PROCESS-NAME,cloud-drive-daemon,DIRECT")
    max_wl = max(rules.index(r) for r in whitelist)
    min_blk = min(rules.index(r) for r in block_rules)
    max_blk = max(rules.index(r) for r in block_rules)
    if not (0 < max_wl < min_blk <= max_blk < drive_idx):
        _fail("STUN whitelist must precede STUN REJECT rules, and all must sit before Synology Drive DIRECT rules")
    if any("tailscale" in r.lower() and "stun" in r.lower() for r in rules):
        _fail("STUN REJECT rules must not touch Tailscale")
    for bad in ("RULE-SET,lc-adblock-domain,REJECT", "RULE-SET,lc-adblock-ip,REJECT,no-resolve"):
        if bad in rules:
            _fail(f"Clash Mi prepend-rules must not carry removed AdBlock rule {bad}")
    for r in ("AND,((NETWORK,udp),(DST-PORT,443)),REJECT",
              "PROCESS-NAME,AnyDesk,DIRECT", "PROCESS-NAME,AnyDesk.exe,DIRECT",
              "DOMAIN-SUFFIX,anydesk.com,DIRECT", "DOMAIN-SUFFIX,net.anydesk.com,DIRECT",
              "DOMAIN-SUFFIX,anydesk.com.cn,DIRECT", "DOMAIN-SUFFIX,net.anydesk.com.cn,DIRECT",
              "DOMAIN,homebistro.bigrich.cc,DIRECT", "DOMAIN-SUFFIX,argotunnel.com,DIRECT",
              "DOMAIN,c.ha.zdz.plus,DIRECT",
              "DOMAIN,bsc-rpc.publicnode.com,DIRECT",
              "DOMAIN,api.gopluslabs.io,DIRECT",
              "DOMAIN-SUFFIX,drleao.cn,🚀 手动选择", "DOMAIN-SUFFIX,hzjvlo.cn,🚀 手动选择",
              "DOMAIN-SUFFIX,awswaf.com,📈 Crypto"):
        if r not in rules:
            _fail(f"Clash Mi prepend-rules missing {r}")
    import build_clashmi_yaml
    out = yaml.safe_load((ROOT / "overwrite" / "Clash_Mi_Merge.yaml").read_text(encoding="utf-8"))
    if "prepend-rules" in out:
        _fail("overwrite/Clash_Mi_Merge.yaml must not carry prepend-rules (Clash Mi ignores it)")
    src_rest = {k: v for k, v in mi.items() if k != "prepend-rules"}
    if {k: v for k, v in out.items() if k != "rules"} != src_rest:
        _fail("overwrite/Clash_Mi_Merge.yaml non-rules part out of sync with custom/Clash_Mi_Merge.src.yaml")
    out_rules = out.get("rules") or []
    if out_rules[:len(rules)] != rules:
        _fail("overwrite/Clash_Mi_Merge.yaml rules must start with prepend-rules")
    for gone in ("api.dexscreener.com", "api.mainnet-beta.solana.com"):
        if any(gone in r for r in out_rules):
            _fail(f"overwrite/Clash_Mi_Merge.yaml must not contain removed domain {gone}")
    if len(out_rules) != len(set(out_rules)) or len(out_rules) < 500 or not out_rules[-1].startswith("MATCH,"):
        _fail("overwrite/Clash_Mi_Merge.yaml rules: duplicates / too few / last not MATCH")
    if build_clashmi_yaml.render(build_clashmi_yaml.current_sub_rules()) != (ROOT / "overwrite" / "Clash_Mi_Merge.yaml").read_text(encoding="utf-8"):
        _fail("overwrite/Clash_Mi_Merge.yaml is stale; run scripts/build_clashmi_yaml.py")
    import build_clashmi_js
    js = (ROOT / "overwrite" / "Clash_Mi_Merge.js").read_text(encoding="utf-8")
    if js != build_clashmi_js.render():
        _fail("overwrite/Clash_Mi_Merge.js is stale; run scripts/build_clashmi_js.py")
    # 前置规则同时出现在展开订阅里时，文件头必须按去重后的条数计，render 才能还原同一文件。
    # 被前置 DIRECT 遮蔽的同 (type, value) 下游规则应被剔除，避免不可达死规则
    shadow_test = build_clashmi_yaml.merge_rules(
        ["DOMAIN-SUFFIX,unionpay.com,DIRECT"],
        ["DOMAIN-SUFFIX,unionpay.com,🎯 全球直连", "DOMAIN-SUFFIX,example.test,🚀 手动选择"],
    )
    if shadow_test != ["DOMAIN-SUFFIX,unionpay.com,DIRECT", "DOMAIN-SUFFIX,example.test,🚀 手动选择"]:
        _fail(f"merge_rules must drop shadowed rule: {shadow_test}")
    overlapped = list(rules[:2]) + ["DOMAIN-SUFFIX,example.test,🚀 手动选择", rules[0]]
    rendered = build_clashmi_yaml.render(overlapped)
    pre_n = int(re.search(r"前置：(\d+) 条", rendered).group(1))
    again = build_clashmi_yaml.render((yaml.safe_load(rendered).get("rules") or [])[pre_n:])
    if again != rendered:
        _fail("Clash Mi YAML render is not idempotent when subscription repeats prepend rules")
    counts = [int(n) for n in re.findall(r"(\d+) 条", next(ln for ln in rendered.splitlines() if ln.startswith("# 订阅：")))]
    if counts[0] + counts[1] != counts[2]:
        _fail(f"Clash Mi YAML header counts must add up: {counts}")
    filt = mi.get("dns", {}).get("fake-ip-filter") or []
    for r in ("+.anydesk.com", "+.net.anydesk.com", "+.anydesk.com.cn", "+.net.anydesk.com.cn", "c.ha.zdz.plus",
              "+.smp-device.apple.com", "+.unionpay.com", "+.argotunnel.com", "+.quickconnect.to",
              "stun.qq.com", "stun.miwifi.com", "stun.syncthing.net", "+.stun.playstation.net"):
        if r not in filt:
            _fail(f"Clash Mi fake-ip-filter missing {r}")
    for bad_stun in ("stun.l.google.com", "stun.*.*", "stun.*.*.*", "+.stun.*.*", "+.stun.*.*.*",
                     "+.stun.*.*.*.*", "+.stun.*.*.*.*.*", "global.stun.twilio.com"):
        if bad_stun in filt:
            _fail(f"Clash Mi fake-ip-filter must not bypass public STUN: {bad_stun}")
    sniff_skip = mi.get("sniffer", {}).get("skip-domain") or []
    for s in ("+.apple.com", "+.push.apple.com", "+.unionpay.com", "+.oray.com", "+.sunlogin.net"):
        if s not in sniff_skip:
            _fail(f"Clash Mi sniffer skip-domain missing {s}")
    if (ROOT / "overwrite" / "LC_AdBlock.conf").exists() or (ROOT / "overwrite" / "adblock").exists():
        _fail("AdBlock files must be removed")


def test_singbox_template() -> None:
    import json
    import build_singbox

    tpl_path = ROOT / "singbox" / "ios_singbox_template.json"
    flt_path = ROOT / "singbox" / "group_filters.json"
    tpl_txt = tpl_path.read_text(encoding="utf-8")
    flt_txt = flt_path.read_text(encoding="utf-8")
    if tpl_txt != json.dumps(build_singbox.render_template(), ensure_ascii=False, indent=2) + "\n":
        _fail("singbox/ios_singbox_template.json is stale; run scripts/build_singbox.py")
    if flt_txt != json.dumps(build_singbox.render_filters(), ensure_ascii=False, indent=2) + "\n":
        _fail("singbox/group_filters.json is stale; run scripts/build_singbox.py")

    cfg = json.loads(tpl_txt)
    flt = json.loads(flt_txt)
    # 1. 不含任何节点密钥或 Tailscale auth_key
    for forbidden in ("tskey-auth-", "cfworkerssub.bigrich.cc", "password", "uuid"):
        if forbidden in tpl_txt:
            _fail(f"singbox template must not contain sensitive token/key: {forbidden}")
    # 2. Tailscale endpoint 与 MagicDNS、内网路由
    eps = cfg.get("endpoints") or []
    if not any(e.get("type") == "tailscale" and e.get("tag") == "ts-ep" and e.get("accept_routes") is True for e in eps):
        _fail("singbox template missing tailscale endpoint ts-ep")
    dns_tags = {s["tag"] for s in cfg["dns"]["servers"]}
    if "dns_ts" not in dns_tags or "dns_fakeip" not in dns_tags:
        _fail("singbox template missing dns_ts or dns_fakeip")
    # 3. 引用闭合
    out_tags = {o["tag"] for o in cfg["outbounds"]}
    ep_tags = {e["tag"] for e in eps}
    targets = out_tags | ep_tags
    rs_tags = {r["tag"] for r in cfg["route"]["rule_set"]}
    for o in cfg["outbounds"]:
        for sub in o.get("outbounds", []):
            if sub not in targets:
                _fail(f"singbox dangling outbound ref: {o['tag']} -> {sub}")
    for r in cfg["route"]["rules"]:
        if "outbound" in r and r["outbound"] not in targets:
            _fail(f"singbox dangling route target: {r['outbound']}")
        for rs in r.get("rule_set", []):
            if rs not in rs_tags:
                _fail(f"singbox dangling rule_set: {rs}")
    # 4. 同规则多字段防误 AND（仅允许 UDP+443 QUIC 拦截）
    cond_keys = {"domain", "domain_suffix", "domain_keyword", "domain_regex", "ip_cidr", "rule_set", "network", "port", "protocol", "query_type"}
    for r in cfg["dns"]["rules"]:
        if len(set(r.keys()) & cond_keys) > 1:
            _fail(f"singbox dns rule has unintended multi-condition AND: {r}")
    for r in cfg["route"]["rules"]:
        if len(set(r.keys()) & cond_keys) > 1 and not (r.get("network") == "udp" and r.get("port") == 443):
            _fail(f"singbox route rule has unintended multi-condition AND: {r}")
    # 5. 分流关键顺序：美区 App Store 在苹果中国之前，三大内网在 geoip-private 之前
    rrules = cfg["route"]["rules"]
    idx_lan = next(i for i, r in enumerate(rrules) if r.get("outbound") == "🔗 Tailscale 内网")
    idx_priv = next(i for i, r in enumerate(rrules) if "geoip-private" in (r.get("rule_set") or []))
    if idx_lan >= idx_priv:
        _fail("singbox Tailscale LAN subnets must precede geoip-private")
    idx_store = next(i for i, r in enumerate(rrules) if r.get("outbound") == "🍎 App Store")
    idx_apcn = next(i for i, r in enumerate(rrules) if r.get("outbound") == "🍎 苹果中国")
    if idx_store >= idx_apcn:
        _fail("singbox US App Store must precede Apple CN")
    # 6. 分组过滤表覆盖所有地区正则组 & 1.14 零弃用校验
    for g in flt["regex_groups"]:
        if g not in out_tags:
            _fail(f"singbox group_filters references missing group: {g}")
    http_client_tags = {c["tag"] for c in cfg.get("http_clients") or []}
    for c in cfg.get("http_clients") or []:
        if c.get("detour") and c["detour"] not in targets:
            _fail(f"singbox http_client dangling detour: {c}")
    for rs in cfg["route"]["rule_set"]:
        if "download_detour" in rs:
            _fail(f"singbox rule_set must not use deprecated download_detour: {rs['tag']}")
        if rs.get("http_client") not in http_client_tags:
            _fail(f"singbox rule_set missing/dangling http_client: {rs['tag']}")
    cache_file = (cfg.get("experimental") or {}).get("cache_file") or {}
    if "store_rdrc" in cache_file or cache_file.get("store_dns") is not True:
        _fail("singbox cache_file must use store_dns (not deprecated store_rdrc)")
    for retired in ("🤖 ChatGPT", "🚀 GitHub", "🎮 Steam", "📢 谷歌FCM",
                    "🎥 DisneyPlus", "🎥 HBO", "🎥 PrimeVideo", "🎥 Emby", "🎻 Spotify", "📺 Bahamut"):
        if retired in out_tags:
            _fail(f"singbox template still contains retired/merged group: {retired}")
    if "💻 开发与下载" not in out_tags:
        _fail("singbox template missing 💻 开发与下载")
    # 7. clash_mode (rule / global / direct) 支持：SFI Dashboard 模式切换器，且位于 Tailscale 内网路由之后
    clash_api = (cfg.get("experimental") or {}).get("clash_api") or {}
    if clash_api.get("default_mode") != "rule" or "external_controller" in clash_api:
        _fail(f"singbox clash_api must set default_mode=rule without exposing external_controller: {clash_api}")
    idx_global = next((i for i, r in enumerate(rrules) if r.get("clash_mode") == "global" and r.get("outbound") == "🚀 手动选择"), -1)
    idx_direct = next((i for i, r in enumerate(rrules) if r.get("clash_mode") == "direct" and r.get("outbound") == "🎯 全球直连"), -1)
    if not (idx_lan < idx_global < idx_direct < idx_priv):
        _fail(f"singbox clash_mode order wrong: lan={idx_lan} global={idx_global} direct={idx_direct} priv={idx_priv}")


def main() -> None:
    for fn in (test_overlay_anchor_guard, test_clash_ini, test_dns_helpers, test_priority_us_appstore_and_unionpay,
               test_overlay_order_appletv_then_appstore, test_list_name_mapping, test_rewrite_general_doh,
               test_shadowrocket_conf, test_overwrites, test_singbox_template):
        fn()
        print(f"ok  {fn.__name__}")
    print("tests: all passed")


if __name__ == "__main__":
    main()
