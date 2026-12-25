# fuckAds

[Hey-sayiwanna/Surge-Modules](https://github.com/Hey-sayiwanna/Surge-Modules) 的**小火箭（Shadowrocket）自动转换版**。

上游 Surge 模块更新后，本仓库的 GitHub Action（每 6 小时）会自动重新转换并提交，小火箭端按订阅 URL 自动更新即可，无需手动操作。

## 订阅地址

在小火箭「配置 → 模块 → 右上角 ➕」粘贴以下 URL 下载：

| 模块 | URL |
|---|---|
| 微博去广告与极致精简 | `https://raw.githubusercontent.com/cs50Mu/fuckAds/main/Shadowrocket/WeiboPure.srmodule` |
| 京东去广告与界面极致精简 | `https://raw.githubusercontent.com/cs50Mu/fuckAds/main/Shadowrocket/JDPure.srmodule` |
| 拼多多去广告与界面极致精简 | `https://raw.githubusercontent.com/cs50Mu/fuckAds/main/Shadowrocket/PDDPure.srmodule` |
| 淘宝闪购去广告与界面精简 | `https://raw.githubusercontent.com/cs50Mu/fuckAds/main/Shadowrocket/TaobaoFlashPure.srmodule` |
| 腾讯视频去广告（iPhone） | `https://raw.githubusercontent.com/cs50Mu/fuckAds/main/Shadowrocket/TencentVideoAdBlock.srmodule` |
| 腾讯视频 HD 去广告（iPad） | `https://raw.githubusercontent.com/cs50Mu/fuckAds/main/Shadowrocket/TencentVideoHD-iPad.srmodule` |
| 苹果直连 + 广告秒断 | `https://raw.githubusercontent.com/cs50Mu/fuckAds/main/Shadowrocket/AppleDirect.srmodule` |
| 高德地图去广告与精简 | `https://raw.githubusercontent.com/cs50Mu/fuckAds/main/Shadowrocket/AmapPure.srmodule` |
| 闲鱼去广告 | `https://raw.githubusercontent.com/cs50Mu/fuckAds/main/Shadowrocket/XianyuPure.srmodule` |
| 淘宝 Global 去广告 | `https://raw.githubusercontent.com/cs50Mu/fuckAds/main/Shadowrocket/TaobaoGlobal.srmodule` |
| 小蚕霸王餐去广告 | `https://raw.githubusercontent.com/cs50Mu/fuckAds/main/Shadowrocket/XiaocanPure.srmodule` |
| 公考雷达去广告 | `https://raw.githubusercontent.com/cs50Mu/fuckAds/main/Shadowrocket/GongkaoleidaPure.srmodule` |
| Apple News 去广告 + 正文双语 | `https://raw.githubusercontent.com/cs50Mu/fuckAds/main/Shadowrocket/AppleNewsBilingual.srmodule` |

> 国内网络若 `raw.githubusercontent.com` 拉不动，可把域名换成镜像 `cdn.jsdelivr.net/gh/cs50Mu/fuckAds@main/...`（有几小时缓存延迟）。

## 自研模块（local/ 目录，手动维护）

以下模块是自己开发的，不在上游转换链路内（CI 不会覆盖），有问题直接改这个仓库：

| 模块 | URL | 说明 |
|---|---|---|
| 支付宝小程序去广告 | `https://raw.githubusercontent.com/cs50Mu/fuckAds/main/local/AlipayMiniAdBlock.srmodule` | 拦截小程序内广告联盟 SDK（穿山甲/优量汇/快手等）与支付宝广告下发网关 `adgw`。2026-12-25 抓包实测：广告链路 = `adgw.alipay.com` 下发 → 穿山甲素材 → 秒针曝光上报，三段全拦。纯域名拦截、零 MITM，不碰支付/风控链路 |

## 使用前提

1. 小火箭 **HTTPS 解密**已开启，CA 证书已安装并在「设置 → 通用 → 关于本机 → 证书信任设置」中**完全信任**（脚本/Map Local 依赖 MITM）
2. 「全局路由」设为**「配置」**
3. iOS「设置 → 通用 → 后台 App 刷新」对小火箭开启（模块自动更新的前提）
3a. **添加/启用新模块后，必须对当前配置点「使用配置 / 编译配置」再断开重连**，否则模块的 MITM 主机名和规则不会合并进当前配置（模块不生效的最常见原因）
4. 首次启用微博/京东/腾讯视频/淘宝闪购模块时，**卸载并重装对应 App**（清除本地缓存的广告资源，上游作者要求）
5. **非必要不更新上述 App**，接口变了脚本会失效，等上游适配（各模块标注了适配版本，如高德地图 17.06.0、闲鱼 7.29.60、淘宝 10.69.16、小蚕霸王餐 3.23.8、公考雷达 6.8.0）
6. 淘宝 Global 需先在淘宝「我的淘宝 → 设置 → 国家与地区/语言/货币」把地区改为**「全球」**再启用

## 转换说明

小火箭模块格式与 Surge 同源，`REJECT-NO-DROP`、`pre-matching`、`extended-matching`、`[Map Local]`、`binary-body-mode`、`engine=`、`#!arguments` 参数均原生支持。`convert.py` 仅做三处适配：

| 原 Surge 写法 | 小火箭写法 | 原因 |
|---|---|---|
| `DEST-PORT` | `DST-PORT` | 小火箭逻辑规则子类型名为 `DST-PORT` |
| `{{arg}}` | `{{{arg}}}` | 小火箭 `#!arguments` 参数替换用三花括号（上游腾讯视频 iPhone 模块混用了 Loon 风格双花括号） |
| `#!category=Surge去广告` | `#!category=小火箭去广告` | 标识 |

参数（模块 → 编辑参数）与上游一致，如微博的「默认进关注」「屏蔽投票微博」等 12 项开关。

## 自动更新原理

```
Hey-sayiwanna/Surge-Modules 更新
        │ (最多 6 小时)
        ▼
GitHub Action: checkout 上游 → convert.py 转换 → 有 diff 则 commit+push
        │ (模块默认 1~7 天)
        ▼
小火箭按订阅 URL 拉取新版 .srmodule（需开启后台 App 刷新）
```

Action 由 `GITHUB_TOKEN` 推送，不会循环触发自身。手动触发：仓库 Actions 页 → Sync upstream modules → Run workflow。

## 免责声明

转换产物仅供个人学习研究，规则与脚本版权归原作者 [Hey-sayiwanna](https://github.com/Hey-sayiwanna/Surge-Modules) 所有，详见上游 README 的免责声明。
