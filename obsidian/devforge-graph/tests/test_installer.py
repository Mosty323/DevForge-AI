import io
from contextlib import redirect_stdout
import json
import tempfile
import subprocess
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import install


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.vault = self.root / "DevForge-Vault"
        (self.vault / ".obsidian").mkdir(parents=True)
        self.other = self.root / "Other"
        (self.other / ".obsidian").mkdir(parents=True)
        self.registry = self.root / "obsidian.json"
        self.registry.write_text(json.dumps({"vaults": {
            "a": {"path": str(self.vault), "open": True},
            "b": {"path": str(self.other)}}}), encoding="utf-8")
        self.addCleanup(patch.stopall)
        patch.object(install, "registry_paths", return_value=[self.registry]).start()

    def test_detect_single_open_vault(self):
        self.assertEqual(install.choose_vault(None, yes=True), self.vault)

    def test_explicit_vault_wins(self):
        self.assertEqual(install.choose_vault(str(self.other), yes=True), self.other)

    def test_multiple_open_require_choice(self):
        self.registry.write_text(json.dumps({"vaults": {
            "a": {"path": str(self.vault), "open": True},
            "b": {"path": str(self.other), "open": True}}}), encoding="utf-8")
        with self.assertRaises(ValueError):
            install.choose_vault(None, yes=True)
        with patch("builtins.input", return_value="2"):
            self.assertEqual(install.choose_vault(None, yes=False), self.other)

    def test_invalid_manual_path(self):
        with self.assertRaises(ValueError):
            install.choose_vault(str(self.root), yes=True)

    def test_zip_payload_copy_and_preserve_config(self):
        payload = install.load_payload(Path(__file__).parents[1])
        self.assertEqual(set(payload), set(install.FILES))
        config = self.vault / ".obsidian"
        trust = config / "community-plugins.json"
        trust.write_bytes(b'["other-plugin"]')
        dest = config / "plugins" / "devforge-graph"
        install.install_plugin(self.vault, payload)
        self.assertEqual((dest / "main.js").read_bytes(), payload["main.js"])
        (dest / "data.json").write_text('{"quality":"high"}')
        install.install_plugin(self.vault, payload)
        self.assertEqual((dest / "data.json").read_text(), '{"quality":"high"}')
        self.assertEqual(trust.read_bytes(), b'["other-plugin"]')
        self.assertTrue(list((config / "devforge-backups").glob("*/main.js")))

    def test_failed_update_restores_previous_plugin(self):
        payload = install.load_payload(Path(__file__).parents[1])
        dest = install.install_plugin(self.vault, payload)
        (dest / "data.json").write_text('{"quality":"high"}')
        updated = dict(payload, **{"main.js": b"new build", "manifest.json": b"new manifest"})
        original_replace = Path.replace
        failed = False
        def fail_manifest_once(source, target):
            nonlocal failed
            if source.name == "manifest.json" and not failed:
                failed = True
                raise PermissionError("Simulated locked manifest")
            return original_replace(source, target)
        with patch.object(Path, "replace", fail_manifest_once):
            with self.assertRaises(PermissionError):
                install.install_plugin(self.vault, updated)
        for name in install.FILES:
            self.assertEqual((dest / name).read_bytes(), payload[name])
        self.assertEqual((dest / "data.json").read_text(), '{"quality":"high"}')

    def test_failed_first_install_removes_partial_files(self):
        payload = install.load_payload(Path(__file__).parents[1])
        original_replace = Path.replace
        def fail_manifest(source, target):
            if source.name == "manifest.json":
                raise PermissionError("Simulated locked manifest")
            return original_replace(source, target)
        with patch.object(Path, "replace", fail_manifest):
            with self.assertRaises(PermissionError):
                install.install_plugin(self.vault, payload)
        dest = self.vault / ".obsidian" / "plugins" / "devforge-graph"
        self.assertFalse(any((dest / name).exists() for name in install.FILES))

    def test_read_only_installation_check(self):
        with patch("sys.argv", ["install.py", "--vault", str(self.vault), "--check"]):
            self.assertEqual(install.main(), 1)
        self.assertFalse((self.vault / ".obsidian" / "plugins").exists())
        payload = install.load_payload(Path(__file__).parents[1])
        install.install_plugin(self.vault, payload)
        state = self.vault / ".obsidian" / "community-plugins.json"
        state.write_text('["devforge-graph"]')
        before = state.read_bytes()
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(install.check_installation(self.vault), 0)
        self.assertIn("konfiguriert: ja", output.getvalue())
        self.assertEqual(state.read_bytes(), before)

    def test_install_cli_handles_unicode_vault_in_legacy_console(self):
        vault = self.root / "Vault-工具-🛠"
        (vault / ".obsidian").mkdir(parents=True)
        result = subprocess.run([sys.executable, str(Path(__file__).parents[1] / "install.py"),
                                 "--vault", str(vault), "--yes"], capture_output=True,
                                env=dict(os.environ, PYTHONIOENCODING="cp1252", PYTHONUTF8="0"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(b"ERFOLG", result.stdout)
        self.assertTrue((vault / ".obsidian" / "plugins" / "devforge-graph" / "main.js").is_file())

    def test_missing_payload_fails_before_install(self):
        with self.assertRaises(ValueError):
            install.load_payload(self.root)
        self.assertFalse((self.vault / ".obsidian" / "plugins").exists())

    def test_preview_and_cancel_make_no_changes(self):
        with patch("sys.argv", ["install.py", "--vault", str(self.vault), "--dry-run"]):
            self.assertEqual(install.main(), 0)
        with patch("sys.argv", ["install.py", "--vault", str(self.vault)]), patch("builtins.input", return_value="n"):
            self.assertEqual(install.main(), 0)
        self.assertFalse((self.vault / ".obsidian" / "plugins").exists())


if __name__ == "__main__":
    unittest.main()
