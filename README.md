# EasyTier LuCI 一键安装

在 OpenWrt 或 iStoreOS 上安装 EasyTier 和中文 LuCI 界面。脚本会按你的系统架构选包，不会自动加入组网。

## 快速开始

从局域网 SSH 登录路由器，用 root 复制执行下面这一条命令。它会安装或更新管理入口，**然后直接打开菜单**，不会自动安装 EasyTier：

```sh
wget -O /root/.et-setup.sh \
  https://raw.githubusercontent.com/slobys/easytier-luci-one-click/main/easytier.sh \
  && test -s /root/.et-setup.sh \
  && sh /root/.et-setup.sh setup \
  && /usr/bin/et
```

第一次在菜单里选 **1** 安装，装好后到路由器后台的 **VPN → EasyTier** 配置。以后输入 **`et`** 就能打开同一个菜单，无需重新下载。

## 菜单怎么选

| 菜单 | 用途 |
| --- | --- |
| **1** | 完整安装或升级（LuCI、中文语言包和 EasyTier 核心） |
| **2** | 只装 LuCI 和中文语言包 |
| **3** | 检查当前架构是否有可用的安装包 |
| **4** | 查看安装和服务状态 |
| **5** | 手动备份配置 |
| **6** | 卸载，保留现用配置 |
| **7** | 完整安装，但不装核心自带的 Web 控制台；仍保留 LuCI 界面 |
| **8** | 彻底卸载，清掉旧节点和实例，重装从默认配置开始 |

选 **6** 或 **8** 后立即执行，不用输入确认词。两种方式都保留 `/root/easytier-backups/` 里的历史备份。请从局域网 SSH 卸载，不要走 EasyTier 隧道。

## 常见问题

旧版卸载后卡在重装？更新 `et` 后，先选 **6** 归档旧临时备份，再选 **1** 安装。如果想从空白配置开始，卸载时选 **8**。

想更新菜单本身？重新执行上面那条命令即可。

[更新记录](CHANGELOG.md) · [兼容性验证](docs/validation.md)
