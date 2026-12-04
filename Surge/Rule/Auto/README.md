# Surge 自动同步规则集（MetaCubeX 同源）

本目录中的规则由 GitHub Actions 每天定时从 [MetaCubeX/meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat)（`meta` 分支）拉取并转换为 Surge 原生 **`RULE-SET`** 格式，用于：

- 与路由器 Mihomo（`.mrs`）保持**完全同源**的分流结果；
- 统一托管在 GitHub `raw.githubusercontent.com`，避免频繁拉取 `*.pages.dev` 触发 Cloudflare 限流；
- 仅在规则条目实际发生变化时自动提交更新，不产生空提交。

---

## 规则清单

| 规则文件 | 上游数据源（`MetaCubeX/meta-rules-dat@meta`） | 转换说明 |
| --- | --- | --- |
| `Microsoft.list` | `geo/geosite/microsoft.list` | 微软生态域名（含 GitHub 与 npm） |
| `AdobeActivation.list` | `geo/geosite/adobe-activation.list` | Adobe 激活验证相关域名 |
| `Speedtest.list` | `geo/geosite/ookla-speedtest.list` | Speedtest 测速域名 |
| `Steam.list` | `geo/geosite/steam.list` | Steam 平台域名 |
| `OpenAI.list` | `geo/geosite/openai.list` | OpenAI / ChatGPT 域名 |
| `YouTube.list` | `geo/geosite/youtube.list` | YouTube 域名 |
| `Spotify.list` | `geo/geosite/spotify.list` | Spotify 域名 |
| `PayPal.list` | `geo/geosite/paypal.list` | PayPal 域名 |
| `Telegram.list` | `geo/geosite/telegram.list` + `geo/geoip/telegram.list` | 合并域名与 IPv4/IPv6 段（附 `no-resolve`） |
| `BiliBili.list` | `geo/geosite/bilibili.list` | Bilibili 域名 |
| `Instagram.list` | `geo/geosite/instagram.list` | Instagram 域名 |
| `Apple.list` | `geo/geosite/apple.list` | 全量苹果域名并追加 `IP-CIDR,17.0.0.0/8,no-resolve` |
| `China.list` | `geo/geosite/cn.list` | 中国大陆常用域名（配合 `GEOIP,CN,China` 使用） |
| `Global.list` | `geo/geosite/geolocation-!cn.list` | 非中国大陆常见域名 |

---

## Surge 配置引用示例

直接替换主配置 `[Rule]` 中的远程规则段：

```ini
# > Microsoft
RULE-SET,https://raw.githubusercontent.com/PANGPANGDigital/ProxyToolkit/main/Surge/Rule/Auto/Microsoft.list,Microsoft,"update-interval=86400"
# > Adobe 激活验证
RULE-SET,https://raw.githubusercontent.com/PANGPANGDigital/ProxyToolkit/main/Surge/Rule/Auto/AdobeActivation.list,Adobe,"update-interval=86400"
# > Streaming Media
RULE-SET,https://raw.githubusercontent.com/PANGPANGDigital/ProxyToolkit/main/Surge/Rule/Auto/Speedtest.list,Speedtest,"update-interval=86400"
RULE-SET,https://raw.githubusercontent.com/PANGPANGDigital/ProxyToolkit/main/Surge/Rule/Auto/Steam.list,Steam,"update-interval=86400"
RULE-SET,https://raw.githubusercontent.com/PANGPANGDigital/ProxyToolkit/main/Surge/Rule/Auto/OpenAI.list,OpenAI,"update-interval=86400"
RULE-SET,https://raw.githubusercontent.com/PANGPANGDigital/ProxyToolkit/main/Surge/Rule/Auto/YouTube.list,YouTube,"update-interval=86400"
RULE-SET,https://raw.githubusercontent.com/PANGPANGDigital/ProxyToolkit/main/Surge/Rule/Auto/Spotify.list,Spotify,"update-interval=86400"
RULE-SET,https://raw.githubusercontent.com/PANGPANGDigital/ProxyToolkit/main/Surge/Rule/Auto/PayPal.list,PayPal,"update-interval=86400"
RULE-SET,https://raw.githubusercontent.com/PANGPANGDigital/ProxyToolkit/main/Surge/Rule/Auto/Telegram.list,Telegram,"update-interval=86400"
RULE-SET,https://raw.githubusercontent.com/PANGPANGDigital/ProxyToolkit/main/Surge/Rule/Auto/BiliBili.list,BiliBili,"update-interval=86400"
RULE-SET,https://raw.githubusercontent.com/PANGPANGDigital/ProxyToolkit/main/Surge/Rule/Auto/Instagram.list,Instagram,"update-interval=86400"
# > Apple
RULE-SET,https://raw.githubusercontent.com/PANGPANGDigital/ProxyToolkit/main/Surge/Rule/Auto/Apple.list,Apple,"update-interval=86400"
# > China
RULE-SET,https://raw.githubusercontent.com/PANGPANGDigital/ProxyToolkit/main/Surge/Rule/Auto/China.list,China,"update-interval=86400"
# > Global
RULE-SET,https://raw.githubusercontent.com/PANGPANGDigital/ProxyToolkit/main/Surge/Rule/Auto/Global.list,Global,"update-interval=86400"
# > Final
GEOIP,LAN,DIRECT
GEOIP,CN,China
FINAL,漏网之鱼
```

---

## 自动同步说明

- **工作流**：`.github/workflows/sync-surge-rules.yml`（每日 UTC `03:23` / 北京时间 `11:23` 自动执行一次，亦可在 GitHub Actions 页面手动触发 `workflow_dispatch`）。
- **转换脚本**：`.github/scripts/sync_surge_rules.py`（拉取失败、返回 HTML 错误页或语法校验不通过时会中止写入，保留原有可用规则）。
