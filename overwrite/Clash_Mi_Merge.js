// Clash Mi JS 覆写（自动生成，请勿手改；源文件 custom/Clash_Mi_Merge.src.yaml，生成脚本 scripts/build_clashmi_js.py）
// 用法：Clash Mi「覆写」里新增 URL 覆写，类型选 js，地址填
//   https://testingcf.jsdelivr.net/gh/mrc991/lc-network-rules@main/overwrite/Clash_Mi_Merge.js
// 备用方案：默认的 YAML 覆写 overwrite/Clash_Mi_Merge.yaml 已带完整 rules（前置规则在最前），一般不需要本 JS。
// 语义：与 YAML 覆写一致（字典深合并，列表/标量整体替换），另把 LC_PREPEND_RULES 插到 rules 最前。
var LC_PATCH = {
  "ipv6": false,
  "allow-lan": false,
  "bind-address": "127.0.0.1",
  "find-process-mode": "always",
  "external-ui-url": "",
  "global-client-fingerprint": "chrome",
  "keep-alive-idle": 30,
  "keep-alive-interval": 30,
  "dns": {
    "enable": true,
    "prefer-h3": false,
    "ipv6": false,
    "ipv6-timeout": 300,
    "enhanced-mode": "fake-ip",
    "fake-ip-range": "198.18.0.1/16",
    "fake-ip-range6": "2001:2::1/64",
    "fake-ip-filter-mode": "blacklist",
    "cache-algorithm": "arc",
    "default-nameserver": [
      "114.114.114.114",
      "119.29.29.29",
      "223.5.5.5"
    ],
    "nameserver": [
      "https://223.5.5.5/dns-query",
      "https://1.12.12.12/dns-query"
    ],
    "fallback": [],
    "respect-rules": true,
    "nameserver-policy": {
      "geosite:cn": [
        "https://223.5.5.5/dns-query",
        "https://1.12.12.12/dns-query"
      ],
      "geosite:geolocation-!cn": [
        "https://1.1.1.1/dns-query",
        "https://dns.google/dns-query"
      ]
    },
    "proxy-server-nameserver": [
      "https://223.5.5.5/dns-query",
      "https://1.12.12.12/dns-query"
    ],
    "fake-ip-filter": [
      "+.qpic.cn",
      "+.qlogo.cn",
      "+.wechatos.net",
      "+.weixin.qq.com",
      "+.wechat.com",
      "+.weixin.com",
      "+.servicewechat.com",
      "+.tenpay.com",
      "+.gtimg.cn",
      "+.idqqimg.com",
      "+.tencent-cloud.net",
      "+.qq.com",
      "+.tencent.com",
      "localhost.ptlogin2.qq.com",
      "localhost.sec.qq.com",
      "localhost.*.weixin.qq.com",
      "+.tailscale.com",
      "+.tailscale.io",
      "+.ts.net",
      "+.heiyu.space",
      "+.lazycat.cloud",
      "+.bigrich.cc",
      "+.quickconnect.to",
      "+.quickconnect.cn",
      "+.synology.com",
      "+.synology.cn",
      "+.synology.me",
      "BigRichNAS",
      "BigRichNAS.local",
      "+.anydesk.com",
      "+.net.anydesk.com",
      "+.anydesk.com.cn",
      "+.net.anydesk.com.cn",
      "c.ha.zdz.plus",
      "localhost",
      "WORKGROUP",
      "+.lan",
      "+.local",
      "+.localdomain",
      "+.home.arpa",
      "+.direct",
      "+.example",
      "+.invalid",
      "+.test",
      "time.*.com",
      "time.*.gov",
      "time.*.edu.cn",
      "time.*.apple.com",
      "time-ios.apple.com",
      "time1.*.com",
      "time2.*.com",
      "time3.*.com",
      "time4.*.com",
      "time5.*.com",
      "time6.*.com",
      "time7.*.com",
      "ntp.*.com",
      "ntp1.*.com",
      "ntp2.*.com",
      "ntp3.*.com",
      "ntp4.*.com",
      "ntp5.*.com",
      "ntp6.*.com",
      "ntp7.*.com",
      "+.time.edu.cn",
      "+.ntp.org.cn",
      "+.pool.ntp.org",
      "time1.cloud.tencent.com",
      "+.music.163.com",
      "music.163.com",
      "+.126.net",
      "+.y.qq.com",
      "y.qq.com",
      "streamoc.music.tc.qq.com",
      "mobileoc.music.tc.qq.com",
      "isure.stream.qqmusic.qq.com",
      "dl.stream.qqmusic.qq.com",
      "aqqmusic.tc.qq.com",
      "amobile.music.tc.qq.com",
      "+.kuwo.cn",
      "songsearch.kugou.com",
      "trackercdn.kugou.com",
      "musicapi.taihe.com",
      "music.taihe.com",
      "+.xiami.com",
      "+.music.migu.cn",
      "music.migu.cn",
      "api.joox.com",
      "joox.com",
      "api-jooxtt.sanook.com",
      "+.srv.nintendo.net",
      "+.cdn.nintendo.net",
      "+.stun.playstation.net",
      "stun.qq.com",
      "stun.miwifi.com",
      "stun.syncthing.net",
      "xbox.*.*.microsoft.com",
      "xbox.*.microsoft.com",
      "+.xboxlive.com",
      "xnotify.xboxlive.com",
      "+.battle.net",
      "+.battlenet.com.cn",
      "+.wotgame.cn",
      "+.wggames.cn",
      "+.wowsgame.cn",
      "+.wargaming.net",
      "+.square-enix.com",
      "+.finalfantasyxiv.com",
      "+.ffxiv.com",
      "+.ff14.sdo.com",
      "ff.dorado.sdo.com",
      "+.blzstatic.cn",
      "+.apple-pay.com",
      "+.applepay.com",
      "+.applewallet.com",
      "+.smp-device.apple.com",
      "+.smp-device-content.apple.com",
      "+.smp-payment.apple.com",
      "+.apple-pay-gateway.apple.com",
      "pass.id.apple.com",
      "wallet.apple.com",
      "smoot.apple.com",
      "+.unionpay.com",
      "+.unionpay.cn",
      "+.unionpaysecure.com",
      "+.unionpayintl.com",
      "+.95516.com",
      "+.95516.cn",
      "+.cup.com.cn",
      "+.chinaunionpay.com",
      "+.cloudpay.com.cn",
      "+.services.googleapis.cn",
      "lens.l.google.com",
      "na.b.g-tun.com",
      "+.push.apple.com",
      "mesu.apple.com",
      "swscan.apple.com",
      "swquery.apple.com",
      "swdownload.apple.com",
      "swcdn.apple.com",
      "swdist.apple.com",
      "+.msftncsi.com",
      "+.msftconnecttest.com",
      "+.market.xiaomi.com",
      "Mijia Cloud",
      "+.adguard.org",
      "local.adguard.org",
      "+.cmbchina.com",
      "+.cmbimg.com",
      "+.pingan.com.cn",
      "+.cmpassport.com",
      "id6.me",
      "open.e.189.cn",
      "opencloud.wostore.cn",
      "id.mail.wo.cn",
      "hmrz.wo.cn",
      "nishub1.10010.com",
      "+.wosms.cn",
      "+.jegotrip.com.cn",
      "+.nflxvideo.net",
      "+.media.dssott.com",
      "+.sandai.net",
      "+.n0808.com",
      "+.uu.163.com",
      "ps.res.netease.com",
      "+.pub.3gppnetwork.org",
      "proxy.golang.org",
      "router.asus.com",
      "+.linksys.com",
      "+.linksyssmartwifi.com",
      "PDC._msDCS.*.*",
      "DC._msDCS.*.*",
      "GC._msDCS.*.*",
      "network-test.debian.org",
      "detectportal.firefox.com",
      "geosite:category-games",
      "geosite:apple-cn",
      "+.localhost",
      "cable.auth.com",
      "resolver1.opendns.com",
      "global.turn.twilio.com",
      "app.yinxiang.com",
      "injections.adguard.org",
      "shark007.net",
      "+.n.n.srv.nintendo.net",
      "+.nintendowifi.net",
      "*.*.xboxlive.com",
      "+.router.asus.com",
      "heartbeat.belkin.com",
      "+.mcdn.bilivideo.cn",
      "+.bilibili.com",
      "+.bilicdn.com",
      "+.bilivideo.com",
      "mdn.open.wo.cn",
      "enrichgw.10010.com",
      "+.icitymobile.mobi",
      "+.10099.com.cn",
      "+.microdone.cn",
      "+.hacs.xyz",
      "+.home-assistant.io",
      "+.met.no",
      "+.unionpay.net",
      "+.unionpayintl.cn",
      "+.chinaunionpay.com.cn",
      "+.chinaunionpay.net",
      "+.cup62.cn",
      "+.chinaums.com",
      "+.chinapay.com",
      "+.chinapay.cn",
      "+.airepay.net",
      "+.chinapayhongkong.com",
      "+.argotunnel.com"
    ]
  },
  "tun": {
    "enable": true,
    "stack": "system",
    "inet4-address": [
      "172.19.0.1/30"
    ],
    "inet6-address": [],
    "dns-hijack": [
      "any:53"
    ],
    "strict-route": false,
    "auto-detect-interface": true,
    "disable-icmp-forwarding": false,
    "auto-route": true,
    "mtu": 1420,
    "route-exclude-address": [
      "100.64.0.0/10",
      "fd7a:115c:a1e0::/48",
      "192.168.0.0/16",
      "10.0.0.0/8",
      "172.16.0.0/12"
    ]
  },
  "sniffer": {
    "enable": true,
    "override-destination": true,
    "force-dns-mapping": true,
    "parse-pure-ip": true,
    "skip-domain": [
      "Mijia Cloud",
      "dlg.io.mi.com",
      "+.push.apple.com",
      "+.apple.com",
      "+.apple-pay.com",
      "+.applepay.com",
      "+.applewallet.com",
      "+.unionpay.com",
      "+.95516.com",
      "+.oray.com",
      "+.sunlogin.net"
    ],
    "sniff": {
      "TLS": {
        "ports": [
          443,
          8443
        ]
      },
      "HTTP": {
        "ports": [
          80,
          "8080-8880"
        ],
        "override-destination": true
      },
      "QUIC": {
        "ports": [
          443
        ]
      }
    }
  }
};
var LC_PREPEND_RULES = [
  "AND,((NETWORK,udp),(DST-PORT,443)),REJECT",
  "DOMAIN,bsc-rpc.publicnode.com,DIRECT",
  "DOMAIN,api.dexscreener.com,DIRECT",
  "DOMAIN,api.gopluslabs.io,DIRECT",
  "DOMAIN,api.mainnet-beta.solana.com,DIRECT",
  "DOMAIN,stun.qq.com,DIRECT",
  "DOMAIN,stun.miwifi.com,DIRECT",
  "DOMAIN,stun.syncthing.net,DIRECT",
  "DOMAIN-REGEX,^(stun[0-9]*|turn[0-9]*)\\.,REJECT",
  "DOMAIN-SUFFIX,stunserver.org,REJECT",
  "PROCESS-NAME,cloud-drive-daemon,DIRECT",
  "PROCESS-NAME,cloud-drive-connect,DIRECT",
  "PROCESS-NAME,cloud-drive-ui,DIRECT",
  "PROCESS-NAME,cloud-drive-eventd,DIRECT",
  "PROCESS-NAME,SynologyDrive,DIRECT",
  "PROCESS-NAME,SynologyDriveClient,DIRECT",
  "DOMAIN-SUFFIX,quickconnect.to,DIRECT",
  "DOMAIN-SUFFIX,quickconnect.cn,DIRECT",
  "DOMAIN-SUFFIX,synology.com,DIRECT",
  "DOMAIN-SUFFIX,synology.cn,DIRECT",
  "DOMAIN-SUFFIX,synology.me,DIRECT",
  "DOMAIN,BigRichNAS,DIRECT",
  "DOMAIN-SUFFIX,BigRichNAS.local,DIRECT",
  "IP-CIDR,192.168.8.8/32,DIRECT,no-resolve",
  "PROCESS-NAME,AnyDesk,DIRECT",
  "PROCESS-NAME,AnyDesk.exe,DIRECT",
  "DOMAIN-SUFFIX,anydesk.com,DIRECT",
  "DOMAIN-SUFFIX,net.anydesk.com,DIRECT",
  "DOMAIN-SUFFIX,anydesk.com.cn,DIRECT",
  "DOMAIN-SUFFIX,net.anydesk.com.cn,DIRECT",
  "DOMAIN,homebistro.bigrich.cc,DIRECT",
  "DOMAIN-SUFFIX,argotunnel.com,DIRECT",
  "IP-CIDR,198.41.192.0/24,DIRECT,no-resolve",
  "IP-CIDR,198.41.200.0/24,DIRECT,no-resolve",
  "DOMAIN,c.ha.zdz.plus,DIRECT",
  "DOMAIN-SUFFIX,drleao.cn,🚀 手动选择",
  "DOMAIN-SUFFIX,hzjvlo.cn,🚀 手动选择",
  "DOMAIN-SUFFIX,awswaf.com,📈 Crypto",
  "DOMAIN-SUFFIX,apple-pay.com,DIRECT",
  "DOMAIN-SUFFIX,applepay.com,DIRECT",
  "DOMAIN-SUFFIX,applepaycash.cn,DIRECT",
  "DOMAIN-SUFFIX,applepaysupplies.cn,DIRECT",
  "DOMAIN-SUFFIX,applewallet.com,DIRECT",
  "DOMAIN-SUFFIX,smp-device.apple.com,DIRECT",
  "DOMAIN-SUFFIX,smp-device-content.apple.com,DIRECT",
  "DOMAIN-SUFFIX,smp-payment.apple.com,DIRECT",
  "DOMAIN-SUFFIX,apple-pay-gateway.apple.com,DIRECT",
  "DOMAIN-SUFFIX,pass.id.apple.com,DIRECT",
  "DOMAIN-SUFFIX,wallet.apple.com,DIRECT",
  "DOMAIN-SUFFIX,api.apple-pay.com,DIRECT",
  "DOMAIN-SUFFIX,c-apple-pay.apple.com,DIRECT",
  "DOMAIN-SUFFIX,smoot.apple.com,DIRECT",
  "DOMAIN-KEYWORD,apple-pay,DIRECT",
  "DOMAIN-SUFFIX,unionpay.com,DIRECT",
  "DOMAIN-SUFFIX,unionpay.cn,DIRECT",
  "DOMAIN-SUFFIX,unionpaysecure.com,DIRECT",
  "DOMAIN-SUFFIX,unionpayintl.com,DIRECT",
  "DOMAIN-SUFFIX,unionpayintl.cn,DIRECT",
  "DOMAIN-SUFFIX,95516.com,DIRECT",
  "DOMAIN-SUFFIX,95516.cn,DIRECT",
  "DOMAIN-SUFFIX,95516.net,DIRECT",
  "DOMAIN-SUFFIX,chinaums.com,DIRECT",
  "DOMAIN-SUFFIX,chinapay.com,DIRECT",
  "DOMAIN-SUFFIX,chinapay.cn,DIRECT",
  "DOMAIN-SUFFIX,chinaunionpay.com,DIRECT",
  "DOMAIN-SUFFIX,chinaunionpay.com.cn,DIRECT",
  "DOMAIN-SUFFIX,chinaunionpay.net,DIRECT",
  "DOMAIN-SUFFIX,cup.com.cn,DIRECT",
  "DOMAIN-SUFFIX,cup62.cn,DIRECT",
  "DOMAIN-SUFFIX,cloudpay.com.cn,DIRECT",
  "DOMAIN-SUFFIX,airepay.net,DIRECT",
  "DOMAIN-SUFFIX,chinapayhongkong.com,DIRECT"
];

function lcIsMap(v) {
  return v !== null && typeof v === "object" && !Array.isArray(v);
}

function lcMerge(dst, src) {
  for (var k in src) {
    if (!Object.prototype.hasOwnProperty.call(src, k)) continue;
    if (lcIsMap(dst[k]) && lcIsMap(src[k])) {
      lcMerge(dst[k], src[k]);
    } else {
      dst[k] = JSON.parse(JSON.stringify(src[k]));
    }
  }
  return dst;
}

function main(config) {
  if (!lcIsMap(config)) config = {};
  lcMerge(config, LC_PATCH);
  var old = Array.isArray(config.rules) ? config.rules : [];
  var seen = {};
  var rules = [];
  var i;
  for (i = 0; i < LC_PREPEND_RULES.length; i++) {
    seen[LC_PREPEND_RULES[i]] = true;
    rules.push(LC_PREPEND_RULES[i]);
  }
  for (i = 0; i < old.length; i++) {
    if (!seen[old[i]]) rules.push(old[i]);
  }
  config.rules = rules;
  return config;
}
