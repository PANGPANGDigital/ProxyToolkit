# Surge Ponte 内网路由

适用于 Surge 5（iOS / macOS）的轻量脱敏参数化模块。用于在**多设备共用同一份主配置**的前提下，仅为外出客户端设备向 Surge TUN/VIF 注入需要通过 Surge Ponte 穿透回家的内网 IP 路由，避免家里常驻的 Ponte 服务端主机误接管自身或同网段内网流量。

## 安装与启用

在外出设备（如 iPhone、随身 MacBook）上打开 [Surge 安装链接](surge:///install-module?url=https%3A%2F%2Fraw.githubusercontent.com%2FPANGPANGDigital%2FProxyToolkit%2Fmain%2FSurge%2FSgmodule%2FPonte-LAN-Routes%2FPonte-LAN-Routes.sgmodule)，或在 Surge 的「模块」页面通过 URL 添加模块：

```text
https://raw.githubusercontent.com/PANGPANGDigital/ProxyToolkit/main/Surge/Sgmodule/Ponte-LAN-Routes/Ponte-LAN-Routes.sgmodule
```

> **重要提醒**：Surge 模块的启用状态不会随 iCloud 跨设备同步。导入后，**仅在外出客户端设备上启用本模块**；**家里作为 Surge Ponte 服务端的常驻主机（如 Mac mini）请保持关闭**，否则服务端主机将自身 IP 写进 `tun-included-routes` 后，经 Ponte 连回本机端口时会出现绑定物理网卡握手超时。

## 参数配置

安装或启用模块后，点击模块参数，将 `Routes` 的示例占位值 `192.0.2.1/32` 替换为你需要穿透访问的家里内网设备（CIDR 格式，多个地址用英文逗号分隔）：

- 示例：`192.168.1.2/32, 192.168.1.6/32, 192.168.1.10/32`

## 配合主配置使用说明

1. **移除主配置 `[General]` 中的同名项**：请删除主配置里的 `tun-included-routes = ...`，统一交由本模块按设备单独控制。
2. **配合 `[Rule]` 规则**：主配置 `[Rule]` 中继续保留在家走 `DIRECT`、在外走 `DEVICE:<服务端设备名>` 的对应规则即可。

## 行为说明

- `[General]`：`tun-included-routes = %INSERT% {{{Routes}}}` 将参数中填写的内网 IP/网段插入到已启用设备的 Surge 虚拟网卡路由中，使原本被默认跳过的 `192.168.0.0/16` 等私网目标能够进入 Surge 规则匹配并走 Ponte 回家。
- **未启用设备（如家用 Ponte 服务端）**：不注入这些路由，本机 IP 与局域网设备保持原生直连路径。

## 参考

- [Surge 模块手册](https://manual.nssurge.com/profile/module.html)
- [Surge Ponte 官方文档](https://manual.nssurge.com/others/ponte.html)
- [Surge 通用配置：TUN 路由选项](https://manual.nssurge.com/others/general.html)
