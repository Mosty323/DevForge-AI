import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).parents[1] / "devforge" / "memory.py"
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
        clean = {k: v for k, v in os.environ.items() if k != "CLAUDE_CONFIG_DIR"}
        self.env = dict(clean, HOME=str(self.home), USERPROFILE=str(self.home),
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

    def block(self, **record):
        return "`" * 3 + "devforge-memory\n" + json.dumps(record, ensure_ascii=False) + "\n" + "`" * 3

    def test_text_after_block_and_invalid_block(self):
        base = {"cwd": str(self.project), "session_id": "s"}
        m.hook(dict(base, hook_event_name="SessionStart"), self.cfg)
        text = self.block(category="knowledge", title="Größe prüfen", text="Geht.") + "\n\nNicht geprüft: Linux."
        self.assertEqual(m.hook(dict(base, hook_event_name="Stop", last_assistant_message=text), self.cfg), {})
        self.assertEqual(len(list(self.vault.rglob("*Größe-prüfen*.md"))), 1)
        broken = dict(base, hook_event_name="Stop", last_assistant_message=self.block(category="nope", title="x", text="y"))
        self.assertEqual(m.hook(broken, self.cfg)["decision"], "block")
        self.assertEqual(m.hook(broken, self.cfg), {})

    def test_prompts_only_get_new_matches(self):
        folder = m.project_notes(self.project, self.cfg)
        m.save_note(folder, "bug", "Login cache", "Stale login token.")
        base = {"cwd": str(self.project), "session_id": "s", "hook_event_name": "UserPromptSubmit"}
        m.hook(dict(base, hook_event_name="SessionStart"), self.cfg)
        self.assertEqual(m.hook(dict(base, prompt="mach das bitte mit der Farbe"), self.cfg), {})
        found = m.hook(dict(base, prompt="der login cache spinnt"), self.cfg)
        self.assertIn("Stale login token", found["hookSpecificOutput"]["additionalContext"])
        self.assertEqual(m.hook(dict(base, prompt="der login cache spinnt"), self.cfg), {})

    def test_obsidian_links_index_and_update_in_place(self):
        folder = m.project_notes(self.project, self.cfg)
        project = folder / "Project.md"
        project.write_text(project.read_text(encoding="utf-8") + "\nMy own line\n", encoding="utf-8")
        first = m.save_note(folder, "bug", "Login cache", "Old cause.")
        second = m.save_note(folder, "decision", "Login tokens", "Use short tokens for login.")
        self.assertIn(f"/Bugs/{first.stem}|Login cache]]", second.read_text(encoding="utf-8"))
        self.assertEqual(m.save_note(folder, "bug", "login cache", "New cause."), first)
        text = first.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nproject: \"alpha\"\ntype: bug\n"))
        self.assertLess(text.index("New cause."), text.index("Old cause."))
        page = project.read_text(encoding="utf-8")
        self.assertIn("My own line", page)
        self.assertEqual(page.count("## Bugs"), 1)
        self.assertIn(f"/Decisions/{second.stem}|Login tokens]]", page)

    def test_claude_hook_needs_no_shell(self):
        script = self.root / "with space" / "devforge_memory.py"
        handler = m.hook_handler("claude-code", script)
        self.assertEqual([handler["command"], *handler["args"]], [sys.executable, str(script), "hook"])
        # The string form that Git Bash broke in v1.1 has to be replaced, not duplicated.
        old = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "C:\\py.exe C:\\x\\devforge_memory.py hook"}]}]}}
        self.assertEqual(m.merge_hooks(old, handler)["hooks"]["Stop"], [{"hooks": [handler]}])

    def test_setup_merge_hooks_and_remove(self):
        old = {"hooks": {"Stop": [{"hooks": [{"type":"command","command":"other-hook"}]}]},
               "permissions": {"deny": ["Bash(example)"]}}
        claude = self.home / ".claude" / "settings.json"
        claude.parent.mkdir()
        claude.write_text(json.dumps(old))
        args = [sys.executable, str(SCRIPT), "setup", "--vault", str(self.vault),
                "--project", str(self.project), "--agents", "both", "--apply", "--yes"]
        subprocess.run(args, check=True, env=self.env, stdout=subprocess.PIPE)
        subprocess.run([sys.executable, str(SCRIPT), "setup", "--apply", "--yes"], check=True, env=self.env, stdout=subprocess.PIPE)
        config = json.loads(claude.read_text())
        self.assertEqual(config["permissions"], old["permissions"])
        self.assertEqual(len(config["hooks"]["Stop"]), 2)
        codex = json.loads((self.home / ".codex" / "hooks.json").read_text())
        self.assertEqual(set(codex["hooks"]), set(m.EVENTS))
        actual = self.home / ".devforge-ai" / "memory" / "devforge_memory.py"
        payload = json.dumps({"cwd": str(self.project), "session_id":"smoke", "hook_event_name":"SessionStart"})
        handler = config["hooks"]["Stop"][1]["hooks"][0]
        proc = subprocess.run([handler["command"], *handler["args"]], input=payload, text=True, capture_output=True,
                              check=True, env=self.env, cwd=self.project)
        self.assertIn("additionalContext", json.loads(proc.stdout)["hookSpecificOutput"])
        subprocess.run([sys.executable,str(actual),"remember","--category","status","--title","Handoff",
                        "--text","Tests passed."], check=True, env=self.env, cwd=self.project,
                       stdout=subprocess.PIPE)
        for command, expected in (("status", "claude-code hooks: ok"), ("recall", "Tests passed.")):
            out = subprocess.run([sys.executable, str(actual), command] + ["handoff"] * (command == "recall"), check=True,
                                 env=self.env, cwd=self.project, capture_output=True, encoding="utf-8").stdout
            self.assertIn(expected, out)
        subprocess.run([sys.executable,str(actual),"remove","--apply"], check=True, env=self.env,
                       stdout=subprocess.PIPE)
        self.assertEqual(json.loads(claude.read_text()), old)
        self.assertTrue(list(self.vault.rglob("*Handoff*.md")))

if __name__ == "__main__":
    unittest.main()
