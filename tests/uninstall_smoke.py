#!/usr/bin/env python3
"""Exercise real install/uninstall/reinstall in disposable OpenWrt containers."""
import argparse
import errno
import os
import pty
import select
import subprocess
import time
from pathlib import Path

INSTALLER = Path(__file__).resolve().parents[1] / 'easytier.sh'


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--image', required=True, choices=['easytier-smoke:ipk', 'easytier-smoke:apk'])
    ap.add_argument('--log', type=Path, required=True)
    args = ap.parse_args()
    master, slave = pty.openpty()
    command = '''set -eu
mkdir -p /var/lock /var/run
installer=/easytier-under-test.sh
installed() {
    if command -v opkg >/dev/null; then
        opkg list-installed | grep -q "^$1 "
    else
        apk info -e "$1"
    fi
}
absent() { [ ! -e "$1" ] && [ ! -L "$1" ]; }
sh "$installer" --luci-only
uci set easytier.@easytier[0].instance_name=uninstall-marker
uci commit easytier
echo '# uninstall-marker' >> /etc/easytier/config.toml
sha256sum /etc/config/easytier /etc/easytier/config.toml > /tmp/before.sha256
sh "$installer" --uninstall
sha256sum -c /tmp/before.sha256
for package in luci-app-easytier luci-i18n-easytier-zh-cn; do
    if installed "$package"; then exit 1; fi
done

# No manual cleanup between the actual package transactions.
sh "$installer" --luci-only
sha256sum -c /tmp/before.sha256
installed luci-app-easytier
installed luci-i18n-easytier-zh-cn
absent /tmp/easytier_backup
absent /tmp/et_config_backup
set -- /root/easytier-backups/*/upstream-uninstall
[ "$#" -eq 1 ]
[ -f "$1/../config.tar.gz" ]
cmp "$1/easytier_backup" /etc/config/easytier
cmp "$1/et_config_backup/config.toml" /etc/easytier/config.toml

reject_unknown() {
    if sh "$installer" --luci-only >/tmp/blocked.log 2>&1; then
        echo 'Unexpected success with an unknown upstream backup'; exit 1
    fi
    cat /tmp/blocked.log
    grep -q '存在上游遗留配置备份' /tmp/blocked.log
    sha256sum -c /tmp/before.sha256
}
printf '%s\\n' 'unknown UCI backup' > /tmp/easytier_backup
reject_unknown
[ "$(cat /tmp/easytier_backup)" = 'unknown UCI backup' ]
mv /tmp/easytier_backup /tmp/held-unknown-file
mkdir /tmp/et_config_backup
printf '%s\\n' 'unknown directory backup' > /tmp/et_config_backup/config.toml
reject_unknown
[ "$(cat /tmp/et_config_backup/config.toml)" = 'unknown directory backup' ]
mv /tmp/et_config_backup /tmp/held-unknown-dir
ln -s /tmp/nonexistent-easytier-target /tmp/et_config_backup
reject_unknown
[ "$(readlink /tmp/et_config_backup)" = /tmp/nonexistent-easytier-target ]
absent /tmp/nonexistent-easytier-target
# Explicit uninstall isolates both existing paths without letting hooks use them.
mv /tmp/held-unknown-file /tmp/easytier_backup
sh "$installer" --uninstall
absent /tmp/easytier_backup
absent /tmp/et_config_backup
set -- /root/easytier-backups/upstream-legacy.*
[ "$#" -eq 1 ]
[ "$(cat "$1/easytier_backup")" = 'unknown UCI backup' ]
[ "$(readlink "$1/et_config_backup")" = /tmp/nonexistent-easytier-target ]
absent /tmp/nonexistent-easytier-target
for package in luci-app-easytier luci-i18n-easytier-zh-cn; do
    if installed "$package"; then exit 1; fi
done
sha256sum -c /tmp/before.sha256
sh "$installer" --luci-only
sh "$installer" --purge
absent /etc/config/easytier
absent /etc/easytier
set -- /root/easytier-backups/*/removed-config
[ "$#" -eq 1 ]
grep -q uninstall-marker "$1/config/easytier"
grep -q uninstall-marker "$1/easytier/config.toml"
sh "$installer" --luci-only
if grep -q uninstall-marker /etc/config/easytier /etc/easytier/config.toml; then exit 1; fi
echo UNINSTALL_PASSED
'''
    proc = subprocess.Popen(['docker', 'run', '--rm', '-it', '--name',
                             args.image.replace(':', '-') + '-uninstall',
                             '--tmpfs', '/tmp:rw,exec,mode=1777',
                             '-v', f'{INSTALLER}:/easytier-under-test.sh:ro',
                             '--entrypoint', '/bin/ash', args.image, '-c', command],
                            stdin=slave, stdout=slave, stderr=slave, close_fds=True)
    os.close(slave)
    output = bytearray()
    prompt = '输入 REMOVE 确认：'.encode()
    sent = 0
    purge_sent = False
    deadline = time.monotonic() + 600
    try:
        while time.monotonic() < deadline:
            ready, _, _ = select.select([master], [], [], 1)
            if ready:
                try:
                    chunk = os.read(master, 65536)
                except OSError as exc:
                    if exc.errno == errno.EIO:
                        break
                    raise
                if not chunk:
                    break
                output.extend(chunk)
                if sent < output.count(prompt):
                    os.write(master, b'REMOVE\n')
                    sent += 1
                if not purge_sent and '输入 PURGE 确认：'.encode() in output:
                    os.write(master, b'PURGE\n')
                    purge_sent = True
            elif proc.poll() is not None:
                break
        else:
            proc.terminate()
            raise TimeoutError('Uninstall smoke test timed out')
        code = proc.wait(timeout=10)
    finally:
        os.close(master)
        args.log.write_bytes(output)
    if code or sent != 2 or not purge_sent or b'UNINSTALL_PASSED' not in output:
        raise SystemExit(1)
    print(args.image, 'UNINSTALL_PASSED')


if __name__ == '__main__':
    main()
