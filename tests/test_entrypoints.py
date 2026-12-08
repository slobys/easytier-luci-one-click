#!/usr/bin/env python3
"""Check the single README command and both stages of the menu bootstrap."""
import os
import pty
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]


class ReadmeEntrypoints(unittest.TestCase):
    def test_download_setup_and_menu(self):
        command, = re.findall(r'```sh\n(.*?)\n```', (PROJECT / 'README.md').read_text(), re.S)
        for mode in ('success', 'outer-failure', 'outer-empty', 'outer-truncated', 'inner-failure',
                     'inner-empty', 'invalid-shell', 'wrong-content', 'setup-error'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                (root / 'bootstrap').write_text(
                    (PROJECT / 'et.sh').read_text().replace('/usr/bin/et', str(root / 'menu'))
                    .replace('/tmp/et-setup.', str(root / 'scratch.')))
                (root / 'installer').write_text('''#!/bin/sh
# EasyTier one-click managed command
[ "$1" = setup ] || exit 3
[ "$MODE" != setup-error ] || exit 1
touch "$FIXTURE/setup"
''')
                def executable(name, content):
                    path = root / name
                    path.write_text(content)
                    path.chmod(0o755)
                executable('id', '#!/bin/sh\necho 0\n')
                executable('curl', r'''#!/bin/sh
[ "$1" = -fsSL ] && [ "${2##*/}" = et.sh ] || exit 2
case "$MODE" in
    outer-failure) printf 'curl: transfer failed\n' >&2; exit 22;;
    outer-empty) exit 0;;
    outer-truncated) sed '$d' "$FIXTURE/bootstrap"; exit 18;;
    *) cat "$FIXTURE/bootstrap";;
esac
''')
                executable('wget', r'''#!/bin/sh
[ "$1" = -O ] || exit 2
case "$3" in
    */et.sh) stage=outer; file=bootstrap;;
    */easytier.sh) stage=inner; file=installer;;
    *) exit 2;;
esac
case "$MODE" in
    "$stage-failure") cp "$FIXTURE/$file" "$2"; exit 22;;
    "$stage-empty") : > "$2";;
    invalid-shell) if [ "$stage" = inner ]; then printf 'if (\n' > "$2"; else cp "$FIXTURE/$file" "$2"; fi;;
    wrong-content) if [ "$stage" = inner ]; then echo 'exit 0' > "$2"; else cp "$FIXTURE/$file" "$2"; fi;;
    *) cp "$FIXTURE/$file" "$2";;
esac
''')
                executable('menu', '#!/bin/sh\n[ "$#" -eq 0 ] && [ -f "$FIXTURE/setup" ] || exit 3\ntouch "$FIXTURE/opened"\n')
                env = dict(os.environ, PATH=f"{root}:" + os.environ['PATH'], FIXTURE=str(root), MODE=mode)
                master, slave = pty.openpty()
                try:
                    result = subprocess.run(['/bin/bash', '-c', command],
                                            stdin=slave, env=env, capture_output=True, timeout=10)
                finally:
                    os.close(slave)
                    os.close(master)
                if mode not in ('outer-failure', 'outer-empty'):
                    self.assertEqual(result.returncode == 0, mode == 'success', result.stderr)
                if mode == 'outer-failure':
                    self.assertIn(b'curl: transfer failed', result.stderr)
                self.assertEqual((root / 'opened').exists(), mode == 'success')
                self.assertFalse(list(root.glob('scratch.*')))


if __name__ == '__main__':
    unittest.main(verbosity=2)
