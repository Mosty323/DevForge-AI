import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).parents[1] / "memory" / "devforge_memory.py"
spec = importlib.util.spec_from_file_location("devforge_memory", SCRIPT)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.vault = self.root / "vault"
        self.project = self.root / "projects" / "alpha"
        self.project.mkdir(parents=True)
        self.vault.mkdir()
        self.home = self.root / "home"
        self.home.mkdir()
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                        CODEX_HOME=str(self.home / ".codex"))
        self.pa = patch.dict(os.environ, self.env, clear=True)
        self.pa.start()
        self.cfg = {"vault": str(self.vault), "projects": [str(self.project)], "roots": []}

    def tearDown(self):
        self.pa.stop()
        self.temp.cleanup()

    def test_scoped_read_and_note(self):
        self.assertIsNone(m.project_for(self.root, self.cfg))
        self.assertEqual(m.project_for(self.project, self.cfg), self.project)
        folder = m.project_notes(self.project, self.cfg)
        note = m.save_note(folder, "bug", "Login fix", "Login cache issue fixed. password=VerySecret123")
        self.assertIn("[redacted]", note.read_text())
        result = m.query_notes(folder, "login cache")
        self.assertIn("Login fix", result)
        self.assertNotIn("VerySecret123", result)
        self.assertTrue(len(result) <= m.LIMIT)

    def test_lookup_and_stop_once(self):
        start = {"cwd": str(self.project), "session_id": "test", "hook_event_name": "SessionStart"}
        with patch.object(m, "snapshot", return_value="before"):
            self.assertIn("additionalContext", m.hook(start, self.cfg)["hookSpecificOutput"])
        stop = dict(start, hook_event_name="Stop")
        with patch.object(m, "snapshot", return_value="after"):
            self.assertEqual(m.hook(stop, self.cfg)["decision"], "block")
            self.assertEqual(m.hook(stop, self.cfg), {})
        self.assertEqual(m.hook(dict(start, cwd=str(self.root)), self.cfg), {})
        self.assertEqual(m.hook(dict(start, permission_mode="plan"), self.cfg), {})

    def test_automatic_structured_note_no_raw_message(self):
        start = {"cwd": str(self.project), "session_id": "auto", "hook_event_name": "UserPromptSubmit", "prompt": "fix cache"}
        m.hook(start, self.cfg)
        text = "Private chat not saved\n\n" + "`"*3 + "devforge-memory\n" + json.dumps(
            {"category":"bug", "title":"Cache fix", "text":"Verified cache fix."}
        ) + "\n" + "`"*3
        stop = dict(start, hook_event_name="Stop", last_assistant_message=text)
        self.assertEqual(m.hook(stop, self.cfg), {})
        self.assertEqual(m.hook(stop, self.cfg), {})
        notes = list(self.vault.rglob("*Cache-fix*.md"))
        self.assertEqual(len(notes), 1)
        self.assertIn("Verified cache fix.", notes[0].read_text())
        self.assertNotIn("Private chat", notes[0].read_text())

    def test_setup_merge_hooks_and_remove(self):
        old = {"hooks": {"Stop": [{"hooks": [{"type":"command","command":"other-hook"}]}]},
               "permissions": {"deny": ["Bash(example)"]}}
        claude = self.home / ".claude" / "settings.json"
        claude.parent.mkdir()
        claude.write_text(json.dumps(old))
        args = [sys.executable, str(SCRIPT), "setup", "--vault", str(self.vault),
                "--project", str(self.project), "--apply", "--yes"]
        subprocess.run(args, check=True, env=self.env, stdout=subprocess.PIPE)
        subprocess.run(args, check=True, env=self.env, stdout=subprocess.PIPE)
        config = json.loads(claude.read_text())
        self.assertEqual(config["permissions"], old["permissions"])
        self.assertEqual(len(config["hooks"]["Stop"]), 2)
        codex = json.loads((self.home / ".codex" / "hooks.json").read_text())
        self.assertEqual(set(codex["hooks"]), set(m.EVENTS))
        actual = self.home / ".devforge-ai" / "memory" / "devforge_memory.py"
        payload = json.dumps({"cwd": str(self.project), "session_id":"smoke", "hook_event_name":"SessionStart"})
        proc = subprocess.run([sys.executable,str(actual),"hook"], input=payload, text=True, capture_output=True,
                              check=True, env=self.env, cwd=self.project)
        self.assertIn("additionalContext", json.loads(proc.stdout)["hookSpecificOutput"])
        subprocess.run([sys.executable,str(actual),"remember","--category","status","--title","Handoff",
                        "--text","Tests passed."], check=True, env=self.env, cwd=self.project,
                       stdout=subprocess.PIPE)
        subprocess.run([sys.executable,str(actual),"remove","--apply"], check=True, env=self.env,
                       stdout=subprocess.PIPE)
        self.assertEqual(json.loads(claude.read_text()), old)
        self.assertTrue(list(self.vault.rglob("*Handoff*.md")))

if __name__ == "__main__":
    unittest.main()
