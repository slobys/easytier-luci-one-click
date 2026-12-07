#!/usr/bin/env python3
"""Check that the sole README command opens the menu only after setup."""
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]


class ReadmeEntrypoints(unittest.TestCase):
    def test_download_setup_and_menu(self):
        commands = re.findall(r'```sh\n(.*?)\n```', (PROJECT / 'README.md').read_text(), re.S)
        self.assertEqual(len(commands), 1)
        command, = commands
        for mode in ('success', 'failure', 'empty', 'invalid-shell', 'setup-error'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                downloader = root / 'wget'
                downloader.write_text(r'''#!/bin/sh
[ "$1" = -O ] || exit 2
case "$ET_TRANSPORT_MODE" in
    failure) echo partial > "$2"; exit 22;;
    empty) : > "$2";;
    invalid-shell) printf 'if (\n' > "$2";;
    setup-error) printf '#!/bin/sh\nexit 1\n' > "$2";;
    success) printf '#!/bin/sh\nprintf "%%s" "$*" > "$ET_EXECUTED"\n' > "$2";;
esac
''')
                downloader.chmod(0o755)
                menu = root / 'et'
                menu.write_text('''#!/bin/sh
[ "$#" -eq 0 ] && [ "$(cat "$ET_EXECUTED")" = setup ] || exit 3
touch "$ET_MENU_OPENED"
''')
                menu.chmod(0o755)
                rewritten = command.replace('/root/.et-setup.sh', str(root / 'source.sh'))
                rewritten = rewritten.replace('/usr/bin/et', str(menu))
                marker, opened = root / 'executed', root / 'menu-opened'
                env = dict(os.environ, PATH=f"{root}:" + os.environ['PATH'],
                           ET_EXECUTED=str(marker), ET_MENU_OPENED=str(opened), ET_TRANSPORT_MODE=mode)
                result = subprocess.run(['/bin/sh', '-c', rewritten], env=env,
                                        capture_output=True, timeout=10)
                if mode == 'success':
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(marker.read_text(), 'setup')
                    self.assertTrue(opened.exists())
                else:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertFalse(marker.exists())
                    self.assertFalse(opened.exists())


if __name__ == '__main__':
    unittest.main(verbosity=2)
