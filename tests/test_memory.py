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

    def test_utf8_hook_round_trip_with_windows_codepage(self):
        # Raw UTF-8 bytes must not pass through Python's cp1252 stdin decoder.
        project = self.root / "projects" / "Prüfung"
        project.mkdir()
        cfg = dict(self.cfg, projects=[str(project)])
        m.atomic_json(m.config_path(), cfg)
        env = dict(self.env, PYTHONIOENCODING="cp1252", PYTHONUTF8="0")
        def send(payload):
            result = subprocess.run([sys.executable, str(SCRIPT), "hook"],
                input=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                capture_output=True, check=True, env=env)
            self.assertNotIn(b"skipped", result.stderr)
            return json.loads(result.stdout)
        start = {"cwd": str(project), "session_id": "unicode", "hook_event_name": "SessionStart"}
        self.assertIn("additionalContext", send(start)["hookSpecificOutput"])
        record = {"category": "knowledge", "title": "Umlautprüfung", "text": "Größe, Grüße und Straße: Amboss 417."}
        message = "```devforge-memory\n" + json.dumps(record, ensure_ascii=False) + "\n```"
        self.assertEqual(send(dict(start, hook_event_name="Stop", last_assistant_message=message)), {})
        notes = list(self.vault.rglob("Knowledge/*.md"))
        self.assertEqual(len(notes), 1)
        self.assertIn(record["text"], notes[0].read_text(encoding="utf-8"))
        context = send(dict(start, hook_event_name="UserPromptSubmit", prompt="Umlautprüfung Grüße"))
        self.assertIn(record["text"], context["hookSpecificOutput"]["additionalContext"])

    def test_hook_accepts_utf8_bom_and_invalid_bytes_fail_open(self):
        m.atomic_json(m.config_path(), self.cfg)
        payload = json.dumps({"cwd": str(self.project), "session_id": "bom",
                              "hook_event_name": "SessionStart"}).encode("utf-8")
        proc = subprocess.run([sys.executable, str(SCRIPT), "hook"], input=b"\xef\xbb\xbf" + payload,
                              capture_output=True, check=True, env=self.env)
        self.assertIn("additionalContext", json.loads(proc.stdout)["hookSpecificOutput"])
        proc = subprocess.run([sys.executable, str(SCRIPT), "hook"], input=b"\xff",
                              capture_output=True, check=True, env=self.env)
        self.assertEqual(json.loads(proc.stdout), {})
        self.assertIn(b"UnicodeDecodeError", proc.stderr)
        self.assertFalse(list(self.vault.rglob("Knowledge/*.md")))

    def test_setup_reuses_saved_vault_and_scope_without_prompt(self):
        m.atomic_json(m.config_path(), self.cfg)
        with patch("sys.argv", [str(SCRIPT), "setup", "--apply", "--yes"]), patch(
                "builtins.input", side_effect=AssertionError("Unexpected setup prompt")):
            m.main()
        cfg = m.configured()
        self.assertEqual(cfg["vault"], str(self.vault))
        self.assertEqual(cfg["projects"], [str(self.project)])
        self.assertEqual(cfg["roots"], [])
        self.assertTrue((m.runtime() / "devforge_memory.py").is_file())

    def test_context_distinguishes_vault_from_working_project(self):
        start = {"cwd": str(self.project), "session_id": "paths", "hook_event_name": "SessionStart"}
        context = m.hook(start, self.cfg)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("Obsidian vault: " + str(self.vault), context)
        self.assertIn("Approved working project: " + str(self.project), context)
        self.assertIn("not another Obsidian vault", context)

    def test_remember_pipe_preserves_utf8_under_cp1252(self):
        m.atomic_json(m.config_path(), self.cfg)
        text = "Größe, Grüße, Straße: äöü ÄÖÜ ß"
        result = subprocess.run([sys.executable, str(SCRIPT), "remember", "--category", "knowledge",
                                 "--title", "Pipe test"], input=text.encode("utf-8"),
                                capture_output=True, env=dict(self.env, PYTHONIOENCODING="cp1252", PYTHONUTF8="0"),
                                cwd=self.project)
        self.assertEqual(result.returncode, 0, result.stderr)
        notes = list(self.vault.rglob("Knowledge/*.md"))
        self.assertEqual(len(notes), 1)
        self.assertIn(text, notes[0].read_text(encoding="utf-8"))
        self.assertNotIn("GrÃ", notes[0].read_text(encoding="utf-8"))

    def test_remember_nonrepresentable_path_reports_success_after_save(self):
        vault = self.root / "Gedächtnis-工具-🛠"
        vault.mkdir()
        m.atomic_json(m.config_path(), dict(self.cfg, vault=str(vault)))
        result = subprocess.run([sys.executable, str(SCRIPT), "remember", "--category", "knowledge",
                                 "--title", "Path test", "--text", "Saved once."], capture_output=True,
                                env=dict(self.env, PYTHONIOENCODING="cp1252", PYTHONUTF8="0"), cwd=self.project)
        notes = list(vault.rglob("Knowledge/*.md"))
        self.assertEqual(len(notes), 1)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b"")
        # Escaped output is lossless and encodable even in a legacy console.
        expected = str(notes[0]).encode("cp1252", errors="backslashreplace")
        self.assertIn(expected, result.stdout)

    def test_snapshot_detects_edits_inside_untracked_directories(self):
        subprocess.run(["git", "init", "-q", str(self.project)], check=True)
        folder = self.project / "new-folder"
        folder.mkdir()
        file = folder / "note.txt"
        file.write_text("one")
        before = m.snapshot(self.project)
        file.write_text("two")
        stat = file.stat()
        os.utime(file, ns=(stat.st_atime_ns, stat.st_mtime_ns + 1000000000))
        after = m.snapshot(self.project)
        self.assertIsNotNone(before)
        self.assertNotEqual(before, after)

    def test_snapshot_scopes_and_tracks_nested_project(self):
        repo = self.project.parent
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        file = self.project / "note.txt"
        file.write_text("one")
        before = m.snapshot(self.project)
        file.write_text("two")
        stat = file.stat()
        os.utime(file, ns=(stat.st_atime_ns, stat.st_mtime_ns + 1000000000))
        after = m.snapshot(self.project)
        self.assertNotEqual(before, after)
        (repo / "outside.txt").write_text("Unrelated project")
        self.assertEqual(after, m.snapshot(self.project))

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
