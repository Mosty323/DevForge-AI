import importlib.util
import io
import os
from contextlib import redirect_stdout
from unittest.mock import patch
import tempfile
import unittest
from pathlib import Path
spec = importlib.util.spec_from_file_location("installer", Path(__file__).parents[1] / "install.py")
install = importlib.util.module_from_spec(spec)
spec.loader.exec_module(install)

class InstallerTests(unittest.TestCase):
    def make_skill(self, root, name="demo"):
        p = root / name
        p.mkdir(parents=True)
        (p / "SKILL.md").write_text(f"---\nname: {name}\ndescription: Test\n---\nBody", encoding="utf-8")
        (p / "tool.py").write_text("print('ok')", encoding="utf-8")
        return p

    def test_install_both_and_repeat(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            s = self.make_skill(root / "source")
            targets = [root / "codex", root / "claude"]
            self.assertEqual(install.materialize([s], targets), 1)
            for t in targets:
                self.assertEqual(install.fingerprint(s), install.fingerprint(t / "demo"))
            self.assertEqual(install.materialize([s], targets), 1)

    def test_conflict_no_overwrite(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            s = self.make_skill(root / "source")
            existing = self.make_skill(root / "target")
            (existing / "tool.py").write_text("my work", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                install.materialize([s], [root / "other", root / "target"])
            self.assertEqual((existing / "tool.py").read_text(), "my work")
            self.assertFalse((root / "other").exists())

    def test_codex_defaults_new_file_and_repeat(self):
        with tempfile.TemporaryDirectory() as work:
            home = Path(work) / "custom-codex"
            with patch.dict(os.environ, {"CODEX_HOME": str(home)}):
                path = install.codex_agents_path()
                self.assertEqual(path, home / "AGENTS.md")
                install.install_codex_defaults(path)
                first = path.read_bytes()
                self.assertIn(b"## DevForge AI defaults", first)
                self.assertIn(b"configured Obsidian vault", first)
                install.install_codex_defaults(path)
                self.assertEqual(path.read_bytes(), first)

    def test_override_precedence_and_preservation(self):
        with tempfile.TemporaryDirectory() as work:
            home = Path(work)
            normal = home / "AGENTS.md"
            override = home / "AGENTS.override.md"
            normal.write_bytes(b"# Original\r\n")
            override.write_bytes(b"# Override\r\nKeep me.")
            with patch.dict(os.environ, {"CODEX_HOME": str(home)}):
                self.assertEqual(install.codex_agents_path(), override)
                install.install_codex_defaults(override)
                self.assertTrue(override.read_bytes().startswith(b"# Override\r\nKeep me."))
                self.assertEqual(normal.read_bytes(), b"# Original\r\n")

    def test_empty_override_and_existing_section(self):
        with tempfile.TemporaryDirectory() as work:
            home = Path(work)
            normal = home / "AGENTS.md"
            override = home / "AGENTS.override.md"
            override.write_bytes(b"")
            original = b"# User rules\n\n## DevForge AI defaults\n- Custom rules\n"
            normal.write_bytes(original)
            with patch.dict(os.environ, {"CODEX_HOME": str(home)}):
                self.assertEqual(install.codex_agents_path(), normal)
                install.install_codex_defaults(normal)
                self.assertEqual(normal.read_bytes(), original)
                self.assertEqual(override.read_bytes(), b"")

    def test_default_home_when_codex_home_unset(self):
        with patch.dict(os.environ, clear=True), patch.object(Path, "home", return_value=Path("/example")):
            self.assertEqual(install.codex_agents_path(), Path("/example/.codex/AGENTS.md"))

    def test_cli_preview_and_agent_selection(self):
        with tempfile.TemporaryDirectory() as work:
            home = Path(work)
            codex_home = home / "custom"
            for agents in ("codex", "claude-code", "both"):
                with self.subTest(agents=agents), patch.dict(os.environ, {"CODEX_HOME": str(codex_home)}), patch.object(
                    Path, "home", return_value=home
                ), patch.object(install, "doctor", return_value=[]), patch(
                    "sys.argv", ["install.py", "--agents", agents, "--skills-only"]
                ), redirect_stdout(io.StringIO()) as output:
                    self.assertEqual(install.main(), 0)
                    self.assertEqual(str(codex_home / "AGENTS.md") in output.getvalue(), agents != "claude-code")
                    self.assertFalse(codex_home.exists())

    def test_cli_apply_only_for_codex(self):
        with tempfile.TemporaryDirectory() as work:
            home = Path(work)
            codex_home = home / "custom"
            for agents in ("claude-code", "codex"):
                with self.subTest(agents=agents), patch.dict(os.environ, {"CODEX_HOME": str(codex_home)}), patch.object(
                    Path, "home", return_value=home
                ), patch.object(install, "acquire", return_value=[]), patch.object(
                    install, "materialize", return_value=1
                ), patch.object(install.shutil, "which", return_value="git"), patch(
                    "sys.argv", ["install.py", "--agents", agents, "--skills-only", "--apply", "--yes"]
                ), redirect_stdout(io.StringIO()):
                    self.assertEqual(install.main(), 0)
                    self.assertEqual((codex_home / "AGENTS.md").exists(), agents == "codex")

    def test_version(self):
        self.assertEqual(install.version_tuple("v24.15.0"), (24,15,0))

    def test_manifest(self):
        self.assertEqual(len(install.MANIFEST["sources"]), 6)
        for src in install.MANIFEST["sources"]:
            self.assertEqual(len(src["revision"]), 40)

if __name__ == "__main__":
    unittest.main()
