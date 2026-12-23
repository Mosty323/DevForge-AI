# Installation im Detail

## Was `setup --apply` macht

1. Prüft Git, Node.js, npm und die ausgewählten Agents.
2. Lädt die sechs Skill-Quellen in der festgelegten Version in einen temporären Ordner.
3. Kopiert die Skills nach `~/.agents/skills` (Codex) und `~/.claude/skills` (Claude Code). Was es installiert hat, steht in `~/.devforge-ai/skills.json`. Bei späteren Läufen aktualisiert es nur diese Skills und nur, wenn du sie nicht verändert hast.
4. Installiert `agent-browser` und `context-mode` über npm und lädt den Testbrowser.
5. Zeigt den Plan von Context Mode, startet dessen eigenes Setup und danach dessen Prüfung. Läuft Context Mode in Claude Code schon als Plugin, wird es dort übersprungen.

`--skills-only` endet nach Schritt 3 und braucht nur Git. `--yes` überspringt die Frage von DevForge, nicht die von Context Mode.

Alle Versionen stehen in [`devforge/sources.json`](../devforge/sources.json). DevForge meldet dich nirgendwo an und schließt keine Abos ab.

## Wenn etwas nicht klappt

- **Überblick:** `devforge check` zeigt Programme, Versionen und den Zustand der Hooks.
- **Abbruch mittendrin:** Fertige Schritte bleiben bestehen. Behebe die Meldung und starte denselben Befehl noch einmal.
- **„Kept your own versions“:** Dort liegt schon ein anderer Skill mit diesem Namen. Verschiebe ihn und starte erneut, wenn du ihn ersetzen willst.
- **npm darf nicht schreiben (macOS, Linux):** Richte npm nach dessen Anleitung für einen Ordner in deinem Benutzerverzeichnis ein. DevForge verwendet kein `sudo`.
- **Agent Browser startet unter Linux nicht:** Möglicherweise fehlen Systembibliotheken, siehe die Anleitung von Agent Browser.
- **Blender wird nicht gefunden:** Setze die Umgebungsvariable `BLENDER_EXE` auf die Blender-Datei.
- **Context Mode prüfen:** `context-mode doctor --agents codex,claude-code`, in Codex zusätzlich `codex mcp list`.

## Entfernen

`devforge remove --apply` löscht unveränderte Skills von DevForge und die Gedächtnis-Hooks. Die Programme entfernst du getrennt:

```sh
context-mode setup --remove --agents codex,claude-code
npm uninstall -g context-mode agent-browser
```

## Aufbau des Projekts

| Pfad | Inhalt |
|---|---|
| `devforge/` | Programm: Befehle, Installer, Gedächtnis, Versionen |
| `skills/` | Die eigenen Skills `devforge-ai` und `unity-development` |
| `tests/` | Tests, Start mit `python -m unittest discover -s tests` |
| `plugin.json`, `.claude-plugin/` | Plugin-Beschreibungen für die eigenen Skills |

`devforge/memory.py` muss eine eigenständige Datei bleiben: Die Einrichtung kopiert sie nach `~/.devforge-ai/memory/`, und die Hooks starten diese Kopie.

## Originalquellen und Lizenzen

- [Superpowers](https://github.com/obra/superpowers)
- [Anthropic Skills](https://github.com/anthropics/skills)
- [Vercel Agent Skills](https://github.com/vercel-labs/agent-skills)
- [Agent Browser](https://github.com/vercel-labs/agent-browser)
- [Skills CLI](https://github.com/vercel-labs/skills)
- [EL4CTEO Blender Skills](https://github.com/EL4CTEO/blender-skills)
- [Context Mode](https://github.com/mksglu/context-mode) (Elastic License 2.0)

Programme und Skills gehören ihren jeweiligen Rechteinhabern. DevForge lädt sie direkt von dort und lässt ihre Lizenzhinweise unverändert. Context Mode speichert Ergebnisse in einem lokalen Index; lies dafür dessen Datenschutzhinweise.
