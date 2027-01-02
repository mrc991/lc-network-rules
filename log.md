## 2026-11-03（Apple Pay / 钱包 / 银联直连与 Fake-IP 过滤）

- **任务目标**：修复 iPhone 在 Wi-Fi 下 Apple Pay / 钱包支付频繁卡顿超时、必须断开 Wi-Fi 才能成功的问题。
- **分支名**：main
- **修改文件**：
  - custom/clash-overlay.yaml：Custom_Clash.ini 中补充 Apple Pay 核心通信域名强制直连
  - custom/Clash_Mi_Merge.src.yaml：
    - prepend-rules 增加 Apple Pay 与银联域名 DIRECT
    - dns.fake-ip-filter 增加 Apple Pay 与银联核心域名真实 IP 解析
    - sniffer.skip-domain 增加 Apple 支付与推送域名，避免 TLS SNI 目的重写破坏 mTLS
  - scripts/sr_base.py：Shadowrocket skip-proxy 与 priority_direct_rules() 同步补齐 Apple Pay
  - scripts/tests.py：新增 Apple Pay 规则与 Fake-IP / Sniffer 断言
- **验证命令及结果**：python scripts/build.py 生成物同步；python scripts/tests.py 全部 10 项通过。
- **是否已推送远端**：本条随 push 提交。
- **跨仓库联动影响**：工作区 9.tools/GitHub/lc-network-rules/ 与 README.md 同步；家用路由 MT6000 需写入对应 fake-ip-filter 与 openclash_custom_rules.list。

## 2026-10-20（Clash Mi YAML 覆写带完整 rules；修 CI #6）

- 任务目标：Clash Mi 的 YAML 覆写不认识 `prepend-rules`（列表整体替换），前置规则在客户端不生效。改为 CI 生成完整 `rules:`：前置 23 条 + subconverter 展开的完整订阅规则（去重）。同时修 issue #6（jsDelivr 对 CI 偶发 404）。
- 分支名：`main`
- 修改文件：`custom/Clash_Mi_Merge.src.yaml`（由 `overwrite/Clash_Mi_Merge.yaml` 移来，手改源）、`overwrite/Clash_Mi_Merge.yaml`（改为生成物）、`overwrite/Clash_Mi_Merge.js`、`scripts/build_clashmi_yaml.py`（新增）、`scripts/build_clashmi_js.py`、`scripts/build.py`、`scripts/tests.py`、`scripts/check_urls.py`、`scripts/e2e_clash.sh`、`.github/workflows/build.yml`、`README.md`、`log.md`
- 改动内容与原因：e2e 用与线上相同的 subconverter 展开（expand 默认）生成订阅，CLASHMI_WRITE=1 时重建覆写 rules；按 Clash Mi 方式合并后断言：开头为前置规则、总数=前置+订阅去重、无重复、节点与策略组不变、每条规则目标存在、RULE-SET 有 provider、末条 MATCH，再 `mihomo -t`。check_urls：jsDelivr 404 时以 raw.githubusercontent 为准，仅警告（#6 三个地址实测均 200，属 CDN 偶发）。
- 验证命令及结果：本地 build.py / tests.py / check_urls.py（61 条 OK）/ e2e（YAML 与 JS 两条路径 `mihomo -t` 均通过）。用公司 Mac 上真实订阅（1180 条）按 Clash Mi 方式合并：生成规则与真实订阅去重结果完全一致，1203 条、0 重复、0 无效目标，`mihomo -t` 通过。
- 是否已推送远端：本条随 push 提交。
- 跨仓库联动影响：只有 Clash Mi 客户端读取 `overwrite/Clash_Mi_Merge.yaml`（OpenClash 用 LC_AdBlock.conf，Shadowrocket 由 Custom_Clash.ini 生成）。各端需在 App 更新覆写、进程匹配模式设 always、重新连接。

## 2026-10-02（Clash Mi 恢复 AnyDesk 进程直连）

- 任务目标：裸 IP 打洞不吃域名规则。Clash Mi 覆写加回 `PROCESS-NAME,AnyDesk` / `AnyDesk.exe` → DIRECT，并把 `find-process-mode` 设为 `always`。路由 Fake-IP 名单当天已核过，未再改路由。
- 分支名：`main`
- 修改文件：`overwrite/Clash_Mi_Merge.yaml`、`scripts/tests.py`、`README.md`、`log.md`
- 改动内容与原因：域名 DIRECT 留着；进程规则放在域名规则前。README 写明家用 MT6000 不会随订阅/覆写自动更新，Fake-IP 名单要单独推。
- 验证命令及结果：`python3 scripts/tests.py` 全部通过；`git diff --check` 通过。公司 Mac Clash Mi API 仍 401，覆写未在本机应用。
- 是否已推送远端：本条随 push 提交。
- 跨仓库联动影响：无。各端 Clash Mi 需手动更新并重新应用覆写后，进程规则才会生效。

## 2026-10-01（路由 OpenClash AnyDesk）

- 任务目标：家里 GL-MT6000 OpenClash（非 PC Clash Mi）为 AnyDesk 增加仅域名 DIRECT + fake-ip-filter，消除 198.18 Fake-IP。
- 分支名：`main`（直接提交）
- 修改文件：`custom/clash-overlay.yaml`、`overwrite/LC_AnyDesk.conf`（新建）、`overwrite/openclash_fake_filter_anydesk.snippet`（新建）、`README.md`、`log.md`
- 路由实改（BIGRICH-HOME → 192.168.8.1）：
  - 备份后写入 `/etc/openclash/custom/openclash_custom_fake_filter.list` 四条 `+.anydesk*`
  - 写入 `/etc/openclash/custom/openclash_custom_rules.list` 四条 `DOMAIN-SUFFIX → DIRECT`
  - `/etc/init.d/openclash restart`；flush DNS/Fake-IP 缓存
- 验证：运行 `cc.yaml` 含 filter 与规则；`nslookup boot.net.anydesk.com. 192.168.8.1` / `anydesk.com.` 为真实 IP（非 198.18）；`anydesk.com.cn.` → 119.0.68.13。未改公司 Mac。
- 是否已推送远端：本条随 push 提交。

## 2026-10-01

- 任务目标：将 Clash Mi AnyDesk 分流改为只靠域名、零进程匹配，并让 Fake-IP 模式下也能按域名命中。
- 分支名：`fix/anydesk-domain-only`
- 修改文件：`overwrite/Clash_Mi_Merge.yaml`、`README.md`、`log.md`
- 改动内容与原因：删除 AnyDesk 的两条 `PROCESS-NAME` 规则；加入 `anydesk.com`、`net.anydesk.com`、`anydesk.com.cn`、`net.anydesk.com.cn` 的 `DOMAIN-SUFFIX → DIRECT`；将相同后缀加入 `dns.fake-ip-filter`；保留 Synology Drive 等其它进程规则。
- 验证命令及结果：`python3 scripts/tests.py` 全部通过；`git diff --check` 通过；独立 YAML/差异核验确认四个域名规则和四个 Fake-IP 后缀各出现一次，且非 AnyDesk 配置未变化。
- 是否已推送远端：已推送到 `main`，commit `1e4642e767d390591a025c1d9b7251d42d1d50c4`；GitHub Actions Build rules 成功，包含 `mihomo -t` 端到端校验；jsDelivr 缓存已刷新。
- 跨仓库联动影响：无其它仓库改动；使用本仓库远程覆写的各端需刷新并重新应用配置。
- 本机验证限制：读取公司 Mac Mini 的 Clash Mi 沙盒返回 `Operation not permitted`，本地管理 API 返回 `401 Unauthorized`，未绕过权限、未读取凭证；因此尚未刷新本机覆写、检查或修改 `find-process-mode`、取得实际 connections 域名命中证据。GitHub raw 和 testingcf jsDelivr 的静态配置均已验证 `.com.cn` 规则存在；这不代表本机实流已命中。
- 修改期间工具错误：`apply_patch` 不存在，未产生写入，改用精确编辑工具；首次追加 `log.md` 返回 ENOENT（远端无此文件），随后新建日志。未修改任何既有脚本。


## 2026-11-09（香港节点改为 select & 黄果短剧域名走代理）

- **任务目标**：
  1. 将分流规则中的「🇭🇰 香港节点」策略组由 url-test 改为 select。
  2. 修复黄果短剧视频/图片资源无法加载问题：将 drleao.cn 与 hzjvlo.cn 加到分流规则前置（走 🚀 手动选择），规避境内 SNI 阻断与公共 DNS 投毒。
- **分支名**：main
- **修改文件**：
  - custom/proxy_groups.ini：香港节点类型 url-test 改为 select。
  - custom/clash-overlay.yaml：增加 drleao.cn 与 hzjvlo.cn 走 🚀 手动选择。
  - custom/Clash_Mi_Merge.src.yaml：prepend-rules 增加对应规则。
  - 产物重构：clash/Custom_Clash.ini、overwrite/Clash_Mi_Merge.yaml、overwrite/Clash_Mi_Merge.js、shadowrocket/Custom_Shadowrocket_whitelist_ad.conf。
- **验证命令及结果**：python scripts/build.py 成功重构；python scripts/tests.py 全部 10 项测试 passed。
- **是否已推送远端**：是（随本次 commit 推送）。


## 2026-11-17（c.ha.zdz.plus 直连分流与 Fake-IP 过滤）

- **任务目标**：将 `c.ha.zdz.plus` 加入直连规则与 Fake-IP 白名单，避免被代理转发或分配 Fake-IP。
- **分支名**：`feat/direct-c-ha-zdz-plus`
- **修改文件**：
  - `custom/Clash_Mi_Merge.src.yaml`：`prepend-rules` 增加 `DOMAIN,c.ha.zdz.plus,DIRECT`，`dns.fake-ip-filter` 增加 `c.ha.zdz.plus`。
  - `custom/clash-overlay.yaml`：在自定义规则段增加 `ruleset=🎯 全球直连,[]DOMAIN,c.ha.zdz.plus`。
  - `scripts/tests.py`：补充 `c.ha.zdz.plus` 的 Clash ini、Shadowrocket 配置、Clash Mi `prepend-rules` 与 `fake-ip-filter` 断言。
  - 产物重构：`clash/Custom_Clash.ini`、`overwrite/Clash_Mi_Merge.yaml`、`overwrite/Clash_Mi_Merge.js`、`shadowrocket/Custom_Shadowrocket_whitelist_ad.conf`。
- **验证命令及结果**：`python scripts/build.py` 与 `python scripts/tests.py` 全部通过（10 项测试 passed）。
- **是否已推送远端**：是（推送至功能分支 `feat/direct-c-ha-zdz-plus` 并创建 PR，待合入 `main`）。

## 2026-11-17（美国节点改为 select）

- **任务目标**：将分流策略组中的「🇺🇸 美国节点」由 `url-test` 改为 `select`（与「🇭🇰 香港节点」一致）。
- **分支名**：`feat/us-group-select`
- **修改文件**：
  - `custom/proxy_groups.ini`：`🇺🇸 美国节点` 由 `url-test` 改为 `select`，去掉测速 URL 与间隔参数。
  - `scripts/tests.py`：在 Clash ini 与 Shadowrocket 断言中补充 `🇺🇸 美国节点` 必须为 `select` 且不含 `url-test`。
  - 产物重构：`clash/Custom_Clash.ini`、`shadowrocket/Custom_Shadowrocket_whitelist_ad.conf` 等生成产物。
- **验证命令及结果**：`python scripts/build.py` 与 `python scripts/tests.py` 全部通过（10 项测试 passed）。
- **是否已推送远端**：是（推送至功能分支 `feat/us-group-select` 并创建 PR）。

## 2026-11-20（awswaf.com 加入 Crypto 分流）

- **任务目标**：将 `DOMAIN-SUFFIX,awswaf.com,📈 Crypto` 加入 Clash 分流与覆写规则。
- **分支名**：`feat/crypto-awswaf`
- **修改文件**：
  - `custom/clash-overlay.yaml`：在 `ruleset=📈 Crypto,[]GEOSITE,category-cryptocurrency` 后新增 `ruleset=📈 Crypto,[]DOMAIN-SUFFIX,awswaf.com`。
  - `custom/Clash_Mi_Merge.src.yaml`：`prepend-rules`（广告拦截 `RULE-SET` 之前）新增 `DOMAIN-SUFFIX,awswaf.com,📈 Crypto`；不加入 `dns.fake-ip-filter`。
  - `scripts/tests.py`：在 `test_clash_ini`、`test_shadowrocket_conf`、`test_overwrites` 补充 `awswaf.com` → `📈 Crypto` 断言。
  - 产物重构：`clash/Custom_Clash.ini`、`overwrite/Clash_Mi_Merge.yaml`、`overwrite/Clash_Mi_Merge.js`、`shadowrocket/Custom_Shadowrocket_whitelist_ad.conf`。
- **改动内容与原因**：使 `awswaf.com` 及其子域名在 Clash Mi、订阅模板（`Custom_Clash.ini`）与 Shadowrocket 中均命中 `📈 Crypto` 策略组（而非走直连或漏网之鱼）。
- **验证命令及结果**：`python3 scripts/build.py` 成功构建；`python3 scripts/tests.py` 全部 10 项测试通过（`tests: all passed`）；`git diff --check` 无异常；已校验生成物中规则存在性、前置顺序、无重复与未加入 `fake-ip-filter`。
- **是否已推送远端**：随本分支提交推送至 `feat/crypto-awswaf` 并创建 PR。
- **跨仓库联动影响**：无（Shadowrocket 产物已由同仓 `build.py` 同步生成）。
- **可迁移经验**：无


## 2026-11-23（新增自建节点自动测速组 `🏠 自建节点`）

- 任务目标：在 Clash 模板中新增 `🏠 自建节点` 自动测速组（`url-test`），仅包含 BWG 3 个、SJ 3 个、CC 3 个共 9 个自建节点，排在 `🔀 非标端口` 之后、`🇭🇰 香港节点` 之前，供 HomeBistro 日历推送等需绕开机场 22 端口限制的场景全自动选路。
- 分支名：`feat/self-hosted-proxy-group`（快进合入 `main`）。
- 修改文件：`custom/proxy_groups.ini`、`log.md`（追加本节）。
- 改动内容与原因：在 `custom/proxy_groups.ini` 中 `🔀 非标端口` 与 `🇭🇰 香港节点` 之间新增 `custom_proxy_group=🏠 自建节点`（`url-test`，正则 `(bwg|BWG|\brn\b|\bRN\b|gabriel|Gabriel)`，测速地址 `https://cp.cloudflare.com/generate_204`，间隔 300s，容差 50ms）。
- 验证命令及结果：推送至 `origin/main` 触发 `build.yml` 全套校验（`tests.py` + `check_urls.py` + `e2e_clash.sh` + `mihomo -t`）并同步刷新 MT6000 OpenClash 订阅核验 9 个节点全命中且无误命中。
- 是否已推送远端：是（`feat/self-hosted-proxy-group` 与 `main`）。
- 跨仓库联动影响：MT6000 `/etc/openclash/custom/openclash_custom_rules.list` 中 HomeBistro 的 SCP 代理规则目标由单节点 `🇺🇸 US SJ rn HY2` 改为 `🏠 自建节点`。
- 可迁移经验：[Cue: 需要对 SSH/22 端口做自动测速容灾且同时订阅了机场节点] -> [Lesson: 机场共享节点常封禁或限流 22 端口导致全量 `url-test` 选出不可用节点，应单独设立仅匹配自建节点的 `url-test` 组]


## 2026-11-23（三台路由 Clash 全量对齐与移除 Clash 广告拦截板块）

- **任务目标**：将 MT6000、ac86u-office、ac86u-tc 三台路由器与本仓库配置全面对齐（Fake-IP 白名单与 Sniffer 取四方并集、DNS 对齐 MT6000 稳定版架构、统一关闭 IPv6 与禁用 UDP/443 QUIC），并彻底移除 Clash 广告拦截板块（`LC_AdBlock` / `adblock/`）。
- **分支名**：`feat/sync-routers-remove-adblock`（本地已提交，待确认后推送远端并更新 `.github/workflows/build.yml`）
- **修改文件**：
  - 仓库：`custom/Clash_Mi_Merge.src.yaml`、`custom/clash-overlay.yaml`、`scripts/build.py`、`scripts/tests.py`、`scripts/e2e_clash.sh`、`README.md`、`log.md`，产物 `clash/Custom_Clash.ini`、`overwrite/Clash_Mi_Merge.yaml`、`overwrite/Clash_Mi_Merge.js`、`shadowrocket/Custom_Shadowrocket_whitelist_ad.conf`；删除 `overwrite/LC_AdBlock.conf`、`overwrite/adblock/AdBlock_Domain.yaml`、`overwrite/adblock/AdBlock_IP.yaml`、`scripts/build_adblock.py`。
  - 工作区同步：`9.tools/GitHub/lc-network-rules/README.md`、`9.tools/GitHub/lc-network-rules/log.md`、`9.tools/GitHub/lc-network-rules/overwrite/Clash_Mi_Merge.yaml`、`9.tools/infra/DEVICES.md`。
- **改动内容与原因**：
  - `custom/Clash_Mi_Merge.src.yaml`：移除 `lc-adblock-*` 前置规则与 `rule-providers`；补充 `argotunnel.com` 与 `198.41.192/200` 直连；DNS 对齐 MT6000 稳定版（`respect-rules: true`、国内 UDP + 海外 DoH `nameserver-policy`、`fallback: []`）；`fake-ip-filter` 合并四端并集共 217 条（统一 `+.`）；`sniffer.skip-domain` 合并四端并集共 11 条。
  - `custom/clash-overlay.yaml`：补充 `homebistro.bigrich.cc`、`argotunnel.com`、`198.41.192.0/24`、`198.41.200.0/24` 直连。
  - 三台路由实改：MT6000 保留原 DNS、移除 `LC_AdBlock`、同步 217 条 Fake-IP 与 11 条 Sniffer 并精简重复自定义规则；ac86u-office 与 ac86u-tc 同步 MT6000 同款 DNS（各自保留本地 WAN DNS）、217 条 Fake-IP、11 条 Sniffer、刷新 42 组订阅（含 `🏠 自建节点`）；ac86u-tc 额外关闭 IPv6 并补齐 `UDP/443 REJECT-DROP` 禁 QUIC。
- **验证命令及结果**：
  - 本地仓库：`python3 scripts/build.py` 与 `python3 scripts/tests.py` 全部 9 项通过（`tests: all passed`）。
  - 三台路由：运行配置 `cc.yaml` / `AP_cc.yaml` 核验 `missing_from_GH=[]`、`missing_skip=[]`、`ipv6=False`、`respect-rules=True`、42 组含 `🏠 自建节点`、`adblock_rules=0`；两台 AC86U `clash -t` 均通过；三台实测 `smp-device.apple.com`、`boot.net.anydesk.com`、`c.ha.zdz.plus` 均返回真实 IP，`www.google.com` 均返回 `198.18.x.x` Fake-IP。
- **是否已推送远端**：否（本地功能分支已提交，待 LC 确认后推送并同步清理 `.github/workflows/build.yml` 中两处 `adblock` 引用）。
- **跨仓库联动影响**：无（Shadowrocket 广告拦截保留未删）。
- **可迁移经验**：`[Cue: OpenClash 与 MerlinClash 多路由共用同一套 Mihomo 规则与 DNS 策略] -> [Lesson: 两类插件底层均为 Mihomo Meta v1.19+，仅需按各路由 WAN 口替换 nameserver 的上游网关 DNS，其余 respect-rules、nameserver-policy、217 条 fake-ip-filter、sniffer 与 QUIC 拦截可完全统一]`


## 2026-12-19（Clash Mi Fake-IP IPv6 防御性规范与 Chrome LNA 适配）

- 任务目标：为 Clash Mi 覆写补充 IPv6 Fake-IP 标准段，显式关闭 TUN IPv6 地址，避免后续开启 IPv6 时落入 Mihomo 默认 `fc00::/18` / `fdfe:dcba:9876::1/64` 触发 Chrome Local Network Access 拦截。
- 分支名：`fix/fakeip-chrome-lna`（本地提交，未推送）。
- 修改文件：`custom/Clash_Mi_Merge.src.yaml`、`overwrite/Clash_Mi_Merge.yaml`、`overwrite/Clash_Mi_Merge.js`、`log.md`。
- 改动内容与原因：`custom/Clash_Mi_Merge.src.yaml` 的 `dns` 新增 `fake-ip-range6: 2001:2::1/64`，`tun` 新增 `inet6-address: []`；保留 `tun.inet4-address: 172.19.0.1/30` 不变。生成物由 `scripts/build.py` 同步刷新。原因：当前全链路 `ipv6: false`，新增项为防御性配置，确保未来启用 IPv6 时 FakeIP 使用 `2001:2::/48` 内地址且不引入 ULA 本地段。
- 验证命令及结果：使用 `upstream.lock` 固定的上游文件运行 `python scripts/build.py` 成功；`python scripts/tests.py` 全部 9 项通过（`tests: all passed`）；`git diff --check` 无异常；`git diff` 仅含上述配置行与生成物对应行，无订阅链接、节点密码或 Token。
- 是否已推送远端：否（等待 LC 确认后再推送/开 PR）。
- 跨仓库联动影响：无（未改动 MT6000 路由器；本机 Clash Mi 待远端更新后自动拉取覆写）。
- 可迁移经验：无

## 2026-12-19（Clash Mi 安全加固：关闭开放代理 / 封堵 STUN 泄露 / TUN 排除 Tailscale / 国内 DNS 升级 DoH）

- 任务目标：零中断加固 Clash Mi 覆写，消除 LAN 端口裸奔、WebRTC STUN 暴露真实 ISP、TUN 未显式排除 Tailscale/内网、国内 DNS 明文 UDP 四类风险。
- 分支名：`fix/vpn-security-hardening`（PR #14，未合并）。
- 修改文件：`custom/Clash_Mi_Merge.src.yaml`、`scripts/tests.py`、`log.md`，生成物 `overwrite/Clash_Mi_Merge.yaml`、`overwrite/Clash_Mi_Merge.js`。
- 改动内容与原因：
  - `allow-lan: false` + `bind-address: 127.0.0.1`（原 `allow-lan: true` / `bind-address: '*'` / 空认证，7890/7891 对 LAN/Tailscale 开放）。
  - prepend-rules 顶部（QUIC 拦截之后、所有 DIRECT 之前）显式 `REJECT` 公网 STUN 域名（`DOMAIN-REGEX,^stun[0-9]*\.l\.google\.com$`、`stun.cloudflare.com`、`stun.twilio.com`、`stun.voipstunt.com` 等 34 条）；根因是节点均 `udp:false`，mihomo 命中不支持 UDP 的代理会 continue 并回退 `DIRECT`（连接 rule 为空、chains=[DIRECT]），且本机 fake-ip-filter 仍把 `stun.*` 解析为真实 IP；不含 Tailscale（DERP 主机名 `derp*.tailscale.com` 无 stun 关键字）、国内 STUN（stun.qq.com / stun.miwifi.com）与 Syncthing（stun.syncthing.net）。
  - `tun.route-exclude-address` 补齐 `100.64.0.0/10`、`fd7a:115c:a1e0::/48`、`192.168.0.0/16`、`10.0.0.0/8`、`172.16.0.0/12`。
  - `dns.nameserver` / `proxy-server-nameserver` / `nameserver-policy geosite:cn` 升级为 `https://223.5.5.5/dns-query`、`https://1.12.12.12/dns-query`；`default-nameserver` 保留纯 IP；`respect-rules: true` 与 QUIC 拦截保持不变。
- 验证命令及结果：`python3 scripts/build.py`、`python3 scripts/tests.py`（9 项 all passed）、`git diff --check`、脱敏扫描通过；Clash Mi 覆写规则 2020 条（前置 74 + 订阅 1946）。
- 是否已推送远端：已推送分支并创建 PR #14（未合并）。
- 跨仓库联动影响：MT6000 OpenClash 不随覆写自动更新，需另行同步（国内 DoH、STUN 规则）。
- 可迁移经验：`[Cue: mihomo 节点 udp:false 且 TUN 流量命中代理组] -> [Lesson: mihomo 会跳过不支持 UDP 的代理并最终回退 DIRECT（rule 为空），WebRTC STUN 防泄露必须显式 REJECT，不能指望走代理组]`

## 2026-12-20（根治 STUN 泄露：移出公网 STUN fake-ip-filter 并改为正则拦截）

- 任务目标：修复 PR #14 后仍存在未枚举公网 STUN（如 `stun.voip.aebc.com`）裸奔直连、以及公网 STUN 走真实 IP 导致域名规则落空泄露的问题。
- 分支名：`fix/stun-fakeip-and-regex`
- 修改文件：`custom/Clash_Mi_Merge.src.yaml`、`scripts/tests.py`、`log.md`，以及生成物 `overwrite/Clash_Mi_Merge.yaml`、`overwrite/Clash_Mi_Merge.js`。
- 改动内容与原因：
  - `prepend-rules` 紧跟 QUIC 拦截后，先放行国内/自用 STUN 白名单（`stun.qq.com`、`stun.miwifi.com`、`stun.syncthing.net` → `DIRECT`），再以 `DOMAIN-REGEX,^(stun[0-9]*|turn[0-9]*)\.,REJECT` + `DOMAIN-SUFFIX,stunserver.org,REJECT` 替代原 34 条手工枚举清单（不影响 Tailscale `derp*.tailscale.com`）。
  - `dns.fake-ip-filter` 移出 8 条泛公网 STUN 项（`stun.l.google.com`、`stun.*.*`、`stun.*.*.*`、`+.stun.*.*`、`+.stun.*.*.*`、`+.stun.*.*.*.*`、`+.stun.*.*.*.*.*`、`global.stun.twilio.com`），仅保留 `stun.qq.com`、`stun.miwifi.com`、`stun.syncthing.net`、`+.stun.playstation.net` 与 Tailscale 原有 3 条，确保公网 STUN 走 Fake-IP 以保留域名元数据稳定命中 `REJECT`。
  - `scripts/tests.py` 同步更新 STUN 顺序、正则与 `fake-ip-filter` 正反向断言。
- 验证命令及结果：见 PR CI 与本地 `build.py` / `tests.py` 运行结果。
- 是否已推送远端：随 PR 推送合并至 `main`。
- 跨仓库联动影响：需在三台电脑刷新 `Clash_Mi_Merge.yaml` 并同步修正 Clash Mi 核心设置 `tun.route-exclude-address` 与 `find-process-mode`（路由器本次未同步）。
- 可迁移经验：`[Cue: Fake-IP 模式下通过域名规则 REJECT 公网 STUN] -> [Lesson: 必须先将泛公网 STUN 域名移出 dns.fake-ip-filter，否则解析成真实 IP 后一旦绕过 DNS 劫持或缓存失效，Mihomo 连接元数据丢失域名会直接跳过 DOMAIN REJECT 回退 DIRECT]`

## 2026-12-25（BSC / DexScreener / GoPlus / Solana RPC 直连）

- 任务目标：把四条链上查询域名加到规则最前并直连，推到 GitHub 项目 `mrc991/lc-network-rules`。
- 分支名：`feat/direct-crypto-rpc`
- 修改文件：`custom/Clash_Mi_Merge.src.yaml`、`custom/clash-overlay.yaml`、`scripts/tests.py`、`README.md`、`log.md`，以及生成物 `clash/Custom_Clash.ini`、`shadowrocket/Custom_Shadowrocket_whitelist_ad.conf`、`overwrite/Clash_Mi_Merge.yaml`、`overwrite/Clash_Mi_Merge.js`。
- 改动内容与原因：截图方式 A 要求在规则顶部加入 `DOMAIN,bsc-rpc.publicnode.com,DIRECT`、`DOMAIN,api.dexscreener.com,DIRECT`、`DOMAIN,api.gopluslabs.io,DIRECT`、`DOMAIN,api.mainnet-beta.solana.com,DIRECT`。仓库测试锁定 `prepend-rules[0]` 为 QUIC REJECT，因此四条紧跟该条之后。订阅模板与 Shadowrocket 用 `🎯 全球直连` 写在 `GEOIP,private` 之后、Crypto 分组之前。未改 `dns.fake-ip-filter`，未改三台路由器。
- 验证命令及结果：`uv run --python 3.12 --with pyyaml python scripts/build_clashmi_yaml.py` 与 `build_clashmi_js.py` 成功；`python scripts/tests.py` 9 项 all passed；`git diff --check` 通过。未跑 `scripts/e2e_clash.sh`（本地未拉 subconverter / mihomo）。
- 是否已推送远端：本条随功能分支 push 提交；未合并 `main`，线上订阅与 Clash Mi 远程覆写在合入前不变。
- 跨仓库联动影响：无。三台路由器未改。
- 可迁移经验：`[Cue: 要把少量域名插到 Clash 规则最前，且测试锁定 prepend-rules[0] 为 QUIC REJECT] -> [Lesson: 插在 QUIC 拦截紧后面，并同步 clash-overlay、Custom_Clash.ini、Shadowrocket 与 Clash Mi 生成覆写；用 build_clashmi_yaml.py 刷新，不要只手改产物]`

## 2026-12-25（链上直连只留 BSC RPC 与 GoPlus）

- 任务目标：四条链上直连里删掉 DexScreener 与 Solana RPC，只保留 `bsc-rpc.publicnode.com` 与 `api.gopluslabs.io`。
- 分支名：`fix/crypto-rpc-keep-two`
- 修改文件：`custom/Clash_Mi_Merge.src.yaml`、`custom/clash-overlay.yaml`、`scripts/tests.py`、`README.md`、`log.md`，以及生成物 `clash/Custom_Clash.ini`、`shadowrocket/Custom_Shadowrocket_whitelist_ad.conf`、`overwrite/Clash_Mi_Merge.yaml`、`overwrite/Clash_Mi_Merge.js`。
- 改动内容与原因：LC 要求只保留这两条 `DOMAIN` → `DIRECT`，顺序仍紧跟 QUIC 拦截。同步去掉订阅展开结果里对应的 `🎯 全球直连` 副本。未改 `fake-ip-filter`，未改三台路由器。
- 验证命令及结果：`uv run --python 3.12 --with pyyaml python scripts/build_clashmi_yaml.py` 与 `build_clashmi_js.py` 成功；`python scripts/tests.py` 9 项 all passed；`git diff --check` 通过。生成物中除测试反例与 README 说明外，不再出现 `api.dexscreener.com`、`api.mainnet-beta.solana.com`。
- 是否已推送远端：本条随功能分支 push 提交，并合入 `main`。
- 跨仓库联动影响：无。三台路由器未改。
- 可迁移经验：无

## 2026-12-29（Magpie 更新域名 usemagpie.ai 改直连）

- 任务目标：把 Magpie 更新域名 `usemagpie.ai` 从 `💻 开发与下载` 改为 `🎯 全球直连`。
- 分支名：`feat/magpie-direct`
- 修改文件：`custom/clash-overlay.yaml`、`scripts/build_singbox.py`、`scripts/tests.py`、`README.md`、`log.md`，以及生成物 `clash/Custom_Clash.ini`、`shadowrocket/Custom_Shadowrocket_whitelist_ad.conf`、`overwrite/Clash_Mi_Merge.yaml`、`singbox/ios_singbox_template.json`。
- 改动内容与原因：LC 要求只改 Magpie 这一段。`DOMAIN-SUFFIX,usemagpie.ai` 改为 `🎯 全球直连`，并放到 `GEOSITE,github` 之前。`GEOSITE,github` 与 pypi / nvidia / synologydownload / mywhoosh 仍走 `💻 开发与下载`。未改策略组选中节点，未改三台路由器。
- 验证命令及结果：`uv run --python 3.12 --with pyyaml python scripts/build_singbox.py` 成功；`uv run --python 3.12 --with pyyaml python scripts/tests.py` 10 项 all passed；`git diff --check` 通过。未跑 `scripts/e2e_clash.sh`。
- 是否已推送远端：否。仅本地提交，未推送、未开 PR。
- 跨仓库联动影响：工作区 `4.project/GitHub/lc-network-rules/README.md` 与 `log.md` 同步备注。本机 GUI.for.SingBox 运行配置未改。三台路由器未改。
- 可迁移经验：`[Cue: 只改开发与下载里某一个域名的出口] -> [Lesson: clash-overlay、build_singbox.py 的 domain_suffix 列表、Custom_Clash.ini、Shadowrocket、Clash Mi 展开规则和 singbox 模板要一起改；只改 overlay 时 iOS sing-box 模板不会跟着变]`

## 2027-01-02（清理废弃 global-client-fingerprint、冗余 fake-ip-filter 与被遮蔽死规则）

- 任务目标：在不改变任何分流与 DNS 行为的前提下，清理 `Clash_Mi_Merge` 废弃字段、冗余 `fake-ip-filter` 与被前置规则遮蔽的不可达死规则。
- 分支名：`opt/clean-overwrite-rules-20270102`
- 修改文件：`custom/Clash_Mi_Merge.src.yaml`、`scripts/build_clashmi_yaml.py`、`scripts/build_clashmi_js.py`、`scripts/e2e_clash.sh`、`scripts/tests.py`、`overwrite/Clash_Mi_Merge.yaml`、`overwrite/Clash_Mi_Merge.js`、`singbox/ios_singbox_template.json`、`log.md`
- 改动内容与原因：
  - 移除 mihomo 1.19.31+ 已移除的 `global-client-fingerprint: chrome`，消除启动告警。
  - 从 `dns.fake-ip-filter` 移除 23 条已被同表 `+.父域名`（`+.qq.com`/`+.tencent.com`/`+.local`/`+.localhost`/`+.music.163.com`/`+.music.migu.cn`/`+.xboxlive.com`/`+.adguard.org`/`+.router.asus.com`/`+.srv.nintendo.net`）严格覆盖的纯冗余项（212 → 189），保留显式 STUN 白名单 `stun.qq.com` 与 AnyDesk 断言项；同步由 `build_singbox.py` 重建 `singbox/ios_singbox_template.json`（移除对应 24 条重复项）。
  - `build_clashmi_yaml.py` 与 `build_clashmi_js.py` 合并规则改为同时按单条件 `(type, value)` 去重，消除 49 条已被 `prepend-rules` `DIRECT` 遮蔽的下游 `🎯 全球直连` 不可达规则（2110 → 2061），同步更新 `e2e_clash.sh` 与 `tests.py` 断言。
- 验证命令及结果：`scripts/build_clashmi_yaml.py`、`scripts/build_clashmi_js.py`、`scripts/build_singbox.py`、`scripts/tests.py` 10/10 all passed、`git diff --check` 通过。
- 是否已推送远端：已推送功能分支 `opt/clean-overwrite-rules-20270102` 并开启 PR（待 CI 通过及 LC 确认合并 `main`）。
- 跨仓库联动影响：同步推进三台路由器（`MT6000`、`ac86u-office`、`ac86u-tc`）清理对应 23 条冗余 `fake-ip-filter`。
- 可迁移经验：无
