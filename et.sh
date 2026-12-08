#!/bin/sh
# Parse the complete bootstrap before acting on a streamed download.
(
set -eu
umask 077

[ -t 0 ] || { echo '请在路由器 SSH 终端运行此命令。' >&2; exit 1; }
[ "$(id -u)" = 0 ] || { echo '请以 root 运行此命令。' >&2; exit 1; }

work=$(mktemp -d /tmp/et-setup.XXXXXX)
trap 'rm -f "$work/easytier.sh"; rmdir "$work"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

url=https://raw.githubusercontent.com/slobys/easytier-luci-one-click/main/easytier.sh
if ! wget -O "$work/easytier.sh" "$url" || [ ! -s "$work/easytier.sh" ]; then
    echo 'EasyTier 菜单下载失败，请检查网络后重试。' >&2
    exit 1
fi
if ! sh -n "$work/easytier.sh" || ! grep -Fqx '# EasyTier one-click managed command' "$work/easytier.sh"; then
    echo '下载内容不是有效的 EasyTier 安装脚本。' >&2
    exit 1
fi
sh "$work/easytier.sh" setup
/usr/bin/et
)
