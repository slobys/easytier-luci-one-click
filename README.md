# EasyTier LuCI 一键安装

在 OpenWrt 或 iStoreOS 上安装 EasyTier 和中文 LuCI 界面。脚本会按你的系统架构选包，不会自动加入组网。

## 快速开始

从局域网 SSH 登录路由器，用 root 执行：

```sh
wget -O /root/.et-setup.sh https://raw.githubusercontent.com/slobys/easytier-luci-one-click/main/easytier.sh && test -s /root/.et-setup.sh && sh /root/.et-setup.sh setup
```

以后输入 **`et`** 打开菜单。第一次选 **1** 安装；装好后到路由器后台的 **VPN → EasyTier** 配置。想更新 `et` 本身，重新执行上面的命令即可。

| 命令 | 用途 |
| --- | --- |
| `et install` | 安装或升级，保留原配置 |
| `et status` | 查看安装和服务状态 |
| `et uninstall` | 卸载插件和核心，保留现用配置 |
| `et purge` | 彻底卸载，移走现用节点和实例；下次重装从默认配置开始 |

**卸载命令会立即执行，不用再输入确认词。** 历史备份保存在 `/root/easytier-backups/`，不会自动恢复，里面可能有组网密钥。不要通过 EasyTier 隧道执行卸载，否则停服务时会断开 SSH。

## 其他安装方式

**用 curl 安装短命令：**

```sh
curl -fL https://raw.githubusercontent.com/slobys/easytier-luci-one-click/main/easytier.sh -o /root/.et-setup.sh && test -s /root/.et-setup.sh && sh /root/.et-setup.sh setup
```

**不装短命令，直接安装 EasyTier：**

```sh
wget -O /root/.et-setup.sh https://raw.githubusercontent.com/slobys/easytier-luci-one-click/main/easytier.sh && test -s /root/.et-setup.sh && sh /root/.et-setup.sh --install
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

## 常见问题

- **只装 LuCI 界面：** `et --luci-only`。已有自行上传的核心不会被替换。
- **不需要自带的 Web 控制台：** `et install --no-web`。路由器里的 LuCI 界面仍然保留。
- **旧版卸载后卡在重装：** 更新 `et` 后运行 `et uninstall` 归档旧临时备份，再运行 `et install`。如果原配置已经丢失，先检查以前的备份。
- **找不到匹配的安装包：** 运行 `et --check`。脚本不强制跨架构安装，也不会替你改固件的软件源。
- **手动备份：** 运行 `et --backup`。恢复时先用 `tar -tzf` 检查对应的 `config.tar.gz`，再按需解压到 `/`；恢复会覆盖归档中的 EasyTier 配置。

[更新记录](CHANGELOG.md) · [兼容性验证](docs/validation.md)
