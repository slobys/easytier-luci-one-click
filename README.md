# EasyTier LuCI 一键安装

在 OpenWrt 或 iStoreOS 上安装 EasyTier 和中文 LuCI 界面。脚本会按你的系统架构选包，不会自动加入组网。

## 快速开始

从局域网 SSH 登录路由器，用 root 执行：

```sh
wget -O /root/.et-setup.sh https://raw.githubusercontent.com/slobys/easytier-luci-one-click/main/easytier.sh && test -s /root/.et-setup.sh && sh /root/.et-setup.sh setup
```

以后输入 **`et`** 打开菜单。第一次选 **1** 安装；装好后到路由器后台的 **VPN → EasyTier** 配置。想更新 `et` 本身，重新执行上面的命令即可。

| 菜单 | 用途 |
| --- | --- |
| **1 / 2 / 7** | 完整安装 / 只装 LuCI / 不装核心自带的 Web 控制台 |
| **3 / 4 / 5** | 检查架构支持 / 查看状态 / 备份配置 |
| **6** | 卸载，保留现用配置 |
| **8** | 彻底卸载，清掉旧节点和实例，重装从默认配置开始 |

选 **6** 或 **8** 后立即执行，不用输入确认词。两种方式都保留 `/root/easytier-backups/` 里的历史备份。请从局域网 SSH 卸载，不要走 EasyTier 隧道。

## 其他安装方式

**用 curl 安装短命令：**

```sh
curl -fL https://raw.githubusercontent.com/slobys/easytier-luci-one-click/main/easytier.sh -o /root/.et-setup.sh && test -s /root/.et-setup.sh && sh /root/.et-setup.sh setup
```

**Gitee 下载入口：**

```sh
wget -O /root/.et-setup.sh https://gitee.com/naiyou88/easytier-luci-one-click/raw/main/easytier.sh && test -s /root/.et-setup.sh && sh /root/.et-setup.sh setup
```

Gitee 只镜像脚本；安装包仍从 EasyTier 官方 GitHub 下载。若 Gitee 下载失败，请使用 GitHub 入口。

**克隆项目后打开菜单：**

```sh
git clone https://github.com/slobys/easytier-luci-one-click.git && cd easytier-luci-one-click && sh easytier.sh
```

旧版卸载后卡在重装？更新 `et` 后，先选 **6** 归档旧临时备份，再选 **1** 安装。如果想从空白配置开始，卸载时选 **8**。

[更新记录](CHANGELOG.md) · [兼容性验证](docs/validation.md)
