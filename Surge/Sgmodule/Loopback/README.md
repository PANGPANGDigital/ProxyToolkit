# Loopback（Surge）

为需要通过 `10.7.0.1` 环回访问设备本机 Apple 开发者服务的应用提供 Surge 配置，例如 SideStore、WrapPin。

> **⚠️ 版本兼容性提示**：Surge 官方已在 **iOS 6.2.0+** 与 **macOS 6.13.0+** 中移除了 `[IP Rewrite]` 的 `reflect` 动作（配置中保留 `10.7.0.1 = reflect` 不会报错，但已不再生效）。本模块仅适用于 **Surge iOS `5.23.0` ~ `6.1.x`（`< 6.2.0`）** 及 **Surge macOS `6.10.0` ~ `6.12.x`（`< 6.13.0`）**。

## 安装

在 Surge 的「模块」中添加：

```text
https://raw.githubusercontent.com/PANGPANGDigital/ProxyToolkit/main/Surge/Sgmodule/Loopback/Loopback.sgmodule
```

启用模块，并确保 Surge 使用 VIF 接管流量（iOS 默认模式，或 macOS 下的增强模式 / 网关模式）。使用本模块前请先关闭其他 VPN。

## 应用注解

- **SideStore**：启用本模块后，可由 Surge 直接接管 `10.7.0.1` 本机回环通道，替代 `LocalDevVPN` / `WireGuard` / `StosVPN`，实现在不关闭 Surge 的情况下进行应用安装与 7 天签名续期。（首次安装仍需通过电脑生成配对文件，且刷新时设备需保持 Wi-Fi 连接。）
- **WrapPin**：[WrapPin](https://github.com/suversal/WrapPin)（标准版）同样需要通过 `10.7.0.1` 通道访问本机开发者定位服务。启用本模块后，可在 WrapPin 的「设置 → 隧道跳转应用」中选择 **Surge**（无需切换到 `LocalDevVPN`），WrapPin 会通过 `surge:///start` 拉起 Surge 并检测设备连接；若蜂窝网络下连接检测失败，建议改用 Wi-Fi 验证。

## 配置说明

- 将 `10.7.0.1/32` 加入 Surge VIF 路由，避免该地址因本地或排除路由而绕过 Surge。
- 对进入 Surge VIF、目标为 `10.7.0.1` 的数据包执行 `reflect`，将数据包环回到发送端。
- 关闭 IPv6 VIF。Surge 官方开发者服务示例采用此设置；如果其他配置依赖 IPv6 VIF，启用模块期间会受影响。
- `%INSERT%` 会保留已有的 `tun-included-routes` 条目。

此功能仅适用于仍支持 `[IP Rewrite]` `reflect` 的 Surge 版本：**iOS `5.23.0` ~ `< 6.2.0`** 或 **macOS `6.10.0` ~ `< 6.13.0`**（iOS `6.2.0+` / macOS `6.13.0+` 已移除 `reflect`）。

## 参考

- [WrapPin 仓库](https://github.com/suversal/WrapPin)
- [WrapPin Surge iOS 配置说明](https://github.com/suversal/WrapPin/blob/main/Documentation/SurgeIntegration.zh-CN.md)
- [Surge IP Rewrite](https://manual.nssurge.com/features/ip-rewrite.html)
