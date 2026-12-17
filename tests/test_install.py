import importlib.util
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

    def test_version(self):
        self.assertEqual(install.version_tuple("v24.15.0"), (24,15,0))

    def test_manifest(self):
        self.assertEqual(len(install.MANIFEST["sources"]), 6)
        for src in install.MANIFEST["sources"]:
            self.assertEqual(len(src["revision"]), 40)

if __name__ == "__main__":
    unittest.main()
