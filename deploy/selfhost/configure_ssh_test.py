# Copyright 2026 radish40
# SPDX-License-Identifier: AGPL-3.0-only

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


class ConfigureSshTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.root = Path(self.folder.name)
        self.key = self.root / "fixture"
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(self.key)], check=True)
        self.private_key = self.key.read_text()
        self.known_hosts = "132.226.127.9 " + self.key.with_suffix(".pub").read_text()
        self.target = self.root / "ssh"
        self.script = Path(__file__).with_name("configure-ssh.sh")

    def configure(self, private_key, known_hosts):
        return subprocess.run(
            ["bash", str(self.script), str(self.target)],
            env={**os.environ, "DEPLOY_KEY": private_key, "KNOWN_HOSTS": known_hosts},
            capture_output=True,
        )

    def test_accepts_unix_line_endings(self):
        result = self.configure(self.private_key, self.known_hosts)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertEqual((self.target / "chat-deploy").read_text().strip(), self.private_key.strip())

    def test_normalizes_windows_line_endings(self):
        result = self.configure(self.private_key.replace("\n", "\r\n"), self.known_hosts.replace("\n", "\r\n"))
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertNotIn(b"\r", (self.target / "chat-deploy").read_bytes())
        self.assertNotIn(b"\r", (self.target / "known_hosts").read_bytes())

    def test_rejects_empty_or_invalid_credentials(self):
        self.assertNotEqual(self.configure("", self.known_hosts).returncode, 0)
        self.assertNotEqual(self.configure("invalid private key", self.known_hosts).returncode, 0)

    def test_rejects_unpinned_host(self):
        self.assertNotEqual(self.configure(self.private_key, self.known_hosts.replace("132.226.127.9", "127.0.0.1")).returncode, 0)


if __name__ == "__main__":
    unittest.main()
