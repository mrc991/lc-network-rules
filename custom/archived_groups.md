# 已精简 / 合并策略组留档备份

记录 `2026-12-26` 基于近 30 天（`2026-11-26 ~ 2026-12-26`）Neko Master 实测流量精简或合并的策略组原始定义。日后如需恢复任一分组，可将对应条目拷回 `custom/proxy_groups.ini`、`custom/clash-overlay.yaml` 与 `scripts/build_singbox.py`。

## 一、已删除的 6 个零流量分组

近 30 天流量与连接数均为 `0`：

### `custom/proxy_groups.ini` 原始定义

```ini
custom_proxy_group=🎥 DisneyPlus`select`[]🇭🇰 香港节点`[]🚀 手动选择`[]🀄️ 优选地址`[]📁 文件传输`[]🇺🇸 美国节点`[]🇯🇵 日本节点`[]🇸🇬 新加坡节点`[]🇼🇸 台湾节点`[]🇰🇷 韩国节点`[]🌐 其他地区`[]♻️ 自动选择`[]🎯 全球直连
custom_proxy_group=🎥 HBO`select`[]🇭🇰 香港节点`[]🚀 手动选择`[]🀄️ 优选地址`[]📁 文件传输`[]🇺🇸 美国节点`[]🇯🇵 日本节点`[]🇸🇬 新加坡节点`[]🇼🇸 台湾节点`[]🇰🇷 韩国节点`[]🌐 其他地区`[]♻️ 自动选择`[]🎯 全球直连
custom_proxy_group=🎥 PrimeVideo`select`[]🇭🇰 香港节点`[]🚀 手动选择`[]🀄️ 优选地址`[]📁 文件传输`[]🇺🇸 美国节点`[]🇯🇵 日本节点`[]🇸🇬 新加坡节点`[]🇼🇸 台湾节点`[]🇰🇷 韩国节点`[]🌐 其他地区`[]♻️ 自动选择`[]🎯 全球直连
custom_proxy_group=🎥 Emby`select`[]🇭🇰 香港节点`[]🚀 手动选择`[]🀄️ 优选地址`[]📁 文件传输`[]🇺🇸 美国节点`[]🇯🇵 日本节点`[]🇸🇬 新加坡节点`[]🇼🇸 台湾节点`[]🇰🇷 韩国节点`[]🌐 其他地区`[]♻️ 自动选择`[]🎯 全球直连
custom_proxy_group=🎻 Spotify`select`[]🇭🇰 香港节点`[]🚀 手动选择`[]🀄️ 优选地址`[]📁 文件传输`[]🇺🇸 美国节点`[]🇯🇵 日本节点`[]🇸🇬 新加坡节点`[]🇼🇸 台湾节点`[]🇰🇷 韩国节点`[]🌐 其他地区`[]♻️ 自动选择`[]🎯 全球直连
custom_proxy_group=📺 Bahamut`select`[]🇼🇸 台湾节点`[]🚀 手动选择`[]🎯 全球直连
```

### 上游 `Custom_Clash.ini` 原始 ruleset 与 sing-box `.srs` 映射

| 分组 | 上游 Clash ruleset | sing-box `.srs` 名称（`MetaCubeX/meta-rules-dat@sing`） |
|---|---|---|
| `🎥 DisneyPlus` | `ruleset=🎥 DisneyPlus,[]GEOSITE,disney` | `geosite/disney.srs` |
| `🎥 HBO` | `ruleset=🎥 HBO,[]GEOSITE,hbo` | `geosite/hbo.srs` |
| `🎥 PrimeVideo` | `ruleset=🎥 PrimeVideo,[]GEOSITE,primevideo` | `geosite/primevideo.srs` |
| `🎥 Emby` | `ruleset=🎥 Emby,[]GEOSITE,category-emby` | `geosite/category-emby.srs` |
| `🎻 Spotify` | `ruleset=🎻 Spotify,[]GEOSITE,spotify` | `geosite/spotify.srs` |
| `📺 Bahamut` | `ruleset=📺 Bahamut,[]GEOSITE,bahamut` | `geosite/bahamut.srs` |

## 二、已合并或改名的 4 个分组

规则本身**未删除**，仅合并到目标分组或改名：

- `🤖 ChatGPT`（`geosite:openai`） → 并入 **`🤖 AI服务`**
- `📢 谷歌FCM`（`geosite:googlefcm`） → 并入 **`🇬 谷歌服务`**
- `🎮 Steam`（`geosite:steam`） → 并入 **`🎮 游戏平台`**
- `🚀 GitHub`（`geosite:github`） → 改名为 **`💻 开发与下载`**（并扩充 `usemagpie.ai`、`synologydownload.com`、`pypi.org`、`pythonhosted.org`、`download.nvidia.com`、`ota-downloads.nvidia.com`、`mywhoosh.com`）

### 原始 `custom/proxy_groups.ini` 定义

```ini
custom_proxy_group=🚀 GitHub`select`[]📁 文件传输`[]🚀 手动选择`[]🀄️ 优选地址`[]🇺🇸 美国节点`[]🇭🇰 香港节点`[]🇯🇵 日本节点`[]🇸🇬 新加坡节点`[]🇼🇸 台湾节点`[]🇰🇷 韩国节点`[]🌐 其他地区`[]♻️ 自动选择`[]🎯 全球直连
custom_proxy_group=🤖 ChatGPT`select`[]🀄️ 优选地址`[]📁 文件传输`[]🚀 手动选择`[]🇺🇸 美国节点`[]🇭🇰 香港节点`[]🇯🇵 日本节点`[]🇸🇬 新加坡节点`[]🇼🇸 台湾节点`[]🇰🇷 韩国节点`[]🌐 其他地区`[]♻️ 自动选择`[]🎯 全球直连
custom_proxy_group=📢 谷歌FCM`select`[]🀄️ 优选地址`[]📁 文件传输`[]🚀 手动选择`[]🇺🇸 美国节点`[]🇭🇰 香港节点`[]🇯🇵 日本节点`[]🇸🇬 新加坡节点`[]🇼🇸 台湾节点`[]🇰🇷 韩国节点`[]🌐 其他地区`[]♻️ 自动选择`[]🎯 全球直连
custom_proxy_group=🎮 Steam`select`[]🎯 全球直连`[]🚀 手动选择`[]🀄️ 优选地址`[]📁 文件传输`[]🇭🇰 香港节点`[]🇺🇸 美国节点`[]🇯🇵 日本节点`[]🇸🇬 新加坡节点`[]🇼🇸 台湾节点`[]🇰🇷 韩国节点`[]🌐 其他地区`[]♻️ 自动选择`.*
```
