import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from pathlib import Path
spec = importlib.util.spec_from_file_location("installer", Path(__file__).parents[1] / "devforge" / "installer.py")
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
            record = root / "skills.json"
            self.assertEqual(install.materialize([s], targets, record), 1)
            for t in targets:
                self.assertEqual(install.fingerprint(s), install.fingerprint(t / "demo"))
            self.assertEqual(install.materialize([s], targets, record), 1)

    def test_update_untouched_skill_only(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            s = self.make_skill(root / "source")
            targets, record = [root / "a", root / "b"], root / "skills.json"
            install.materialize([s], targets, record)
            (targets[1] / "demo" / "tool.py").write_text("my work", encoding="utf-8")
            (s / "tool.py").write_text("version 2", encoding="utf-8")
            install.materialize([s], targets, record)
            self.assertEqual((targets[0] / "demo" / "tool.py").read_text(), "version 2")
            self.assertEqual((targets[1] / "demo" / "tool.py").read_text(), "my work")

    def test_line_endings_are_not_a_change(self):
        with tempfile.TemporaryDirectory() as work:
            s = self.make_skill(Path(work))
            before = install.fingerprint(s)
            (s / "SKILL.md").write_bytes((s / "SKILL.md").read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
            self.assertEqual(install.fingerprint(s), before)

    def test_batch_launcher_in_folder_with_spaces(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work) / "Program Files"
            folder.mkdir()
            tool = folder / ("tool.cmd" if os.name == "nt" else "tool")
            tool.write_text("@echo ok %1" if os.name == "nt" else "#!/bin/sh\necho ok $1\n")
            tool.chmod(0o755)
            with patch.dict(os.environ, PATH=str(folder) + os.pathsep + os.environ["PATH"]):
                self.assertEqual(install.invoke(["tool", "arg"], capture=True).strip(), "ok arg")

    def test_context_mode_plugin_is_not_set_up_twice(self):
        with tempfile.TemporaryDirectory() as work, patch.dict(os.environ, CLAUDE_CONFIG_DIR=work):
            self.assertEqual(install.context_mode_agents(install.AGENTS), ["codex", "claude-code"])
            (Path(work) / "settings.json").write_text(json.dumps({"enabledPlugins": {"context-mode@context-mode": True}}))
            self.assertEqual(install.context_mode_agents(install.AGENTS), ["codex"])

    def test_conflict_no_overwrite(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            s = self.make_skill(root / "source")
            existing = self.make_skill(root / "target")
            (existing / "tool.py").write_text("my work", encoding="utf-8")
            install.materialize([s], [root / "other", root / "target"], root / "skills.json")
            self.assertEqual((existing / "tool.py").read_text(), "my work")
            self.assertTrue((root / "other" / "demo").is_dir())

    def test_remove_keeps_changed_skills(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            record = root / "skills.json"
            targets = [root / "a" / "skills", root / "b" / "skills"]
            install.materialize([self.make_skill(root / "source")], targets, record)
            (targets[1] / "demo" / "tool.py").write_text("my work", encoding="utf-8")
            with patch.object(install, "record_path", return_value=record):
                self.assertTrue(install.remove(SimpleNamespace(apply=False, yes=True)))
                with patch.object(install, "confirm", return_value=False):
                    self.assertFalse(install.remove(SimpleNamespace(apply=True, yes=False)))
                self.assertTrue((targets[0] / "demo").is_dir())
                install.remove(SimpleNamespace(apply=True, yes=True))
            self.assertFalse((targets[0] / "demo").exists())
            self.assertEqual((targets[1] / "demo" / "tool.py").read_text(), "my work")

    def test_versions_match(self):
        for name in (".claude-plugin/plugin.json", "plugin.json"):
            manifest = json.loads((install.ROOT / name).read_text(encoding="utf-8"))
            self.assertEqual(manifest["version"], install.VERSION)
        self.assertIn(f"## {install.VERSION}\n", (install.ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))

    def test_skill_links_exist(self):
        skill = install.ROOT / "skills" / "devforge-ai"
        links = set(re.findall(r"\((references/[^)]+)\)", (skill / "SKILL.md").read_text(encoding="utf-8")))
        self.assertEqual(links, {"references/" + p.name for p in (skill / "references").iterdir()})

    def test_own_skills_are_valid(self):
        own = sorted((install.ROOT / "skills").iterdir())
        self.assertEqual([install.skill_name(p) for p in own], [p.name for p in own])

    def test_command_line(self):
        def run(*args):
            return subprocess.run([sys.executable, str(install.ROOT / "devforge"), *args], capture_output=True,
                                  encoding="utf-8", stdin=subprocess.DEVNULL)
        self.assertIn("Preview only", run("setup", "--skills-only").stdout)
        self.assertEqual(run("memory", "status").returncode, 0)
        self.assertEqual(run("nonsense").returncode, 2)

    def test_version(self):
        self.assertEqual(install.version_tuple("v24.15.0"), (24,15,0))

    def test_manifest(self):
        self.assertEqual(len(install.MANIFEST["sources"]), 6)
        for src in install.MANIFEST["sources"]:
            self.assertEqual(len(src["revision"]), 40)

if __name__ == "__main__":
    unittest.main()
