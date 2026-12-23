# DevForge AI

Rüstet Codex und Claude Code mit einem Befehl aus: rund 50 geprüfte Skills, Browser-Steuerung, Context Mode und ein automatisches Projektgedächtnis in Obsidian.

## Was du bekommst

| Teil | Wofür |
|---|---|
| **DevForge AI** | Eigener Skill, der für jede Aufgabe den passenden Ablauf auswählt |
| **Unity Development** | Eigener Skill für Unity 6: Builds, Tests, Screenshots und bekannte Fallen |
| **DevForge Memory** | Merkt sich Entscheidungen, Fehler und den Stand deiner Projekte in Obsidian |
| **Superpowers** | Planen, Testen, Debuggen, Code-Review |
| **Frontend Design, Skill Creator** | Oberflächen gestalten, eigene Skills bauen |
| **Vercel-Skills** | React, Web-Design-Regeln, Skills finden |
| **Agent Browser** | Browser-Steuerung für die KI |
| **Blender Skills** | 28 Skills für Modellierung, Animation, Rendering und Export |
| **Context Mode** | Hält lange Ausgaben aus dem Chat heraus |

Die Skills kommen direkt aus den [Original-Repositories](docs/details.md#originalquellen-und-lizenzen), jeweils in einer fest eingetragenen Version.

## Installation

Du brauchst Python 3.9+, Git, Node.js 24.15+ und [Codex](https://github.com/openai/codex) oder [Claude Code](https://code.claude.com/docs/en/overview). Für die Blender-Skills zusätzlich [Blender](https://www.blender.org/download/) 5.2 oder 5.3, für den Unity-Skill Unity 6.

**Windows:** Fehlt etwas davon, starte zuerst `setup-windows.cmd` (installiert Git, Python, Node.js und Blender, soweit nicht vorhanden). Starte danach `devforge.cmd` per Doppelklick. Es richtet erst Skills und Programme und dann das Gedächtnis ein und fragt vor jedem Teil nach.

**macOS und Linux:**

```sh
python3 devforge
```

Starte danach Codex oder Claude Code neu und bestätige die neuen Hooks, wenn du gefragt wirst.

## Befehle

Unter Windows `.\devforge.cmd`, sonst `python3 devforge`. Ohne `--apply` zeigen `setup`, `memory setup` und `remove` nur eine Vorschau.

| Befehl | Wirkung |
|---|---|
| `devforge` | Geführte Einrichtung |
| `devforge setup --apply` | Skills und Programme installieren oder aktualisieren |
| `devforge setup --skills-only --apply` | Nur die Skills, keine Programme und Hooks |
| `devforge memory setup --apply` | Gedächtnis einrichten oder aktualisieren |
| `devforge check` | Programme, Versionen und Gedächtnis prüfen, ändert nichts |
| `devforge remove --apply` | Skills und Gedächtnis-Hooks entfernen, Notizen bleiben |

Mit `--agents codex` oder `--agents claude-code` richtest du nur einen Agent ein. Skills, die du selbst geändert hast, werden nie überschrieben oder gelöscht.

## Benutzung

Die Skills werden bei passenden Aufgaben automatisch geladen. Du kannst sie auch direkt ansprechen:

```text
Nutze devforge-ai, erstelle ein Game Asset in Blender und prüfe den GLB-Export.
Was haben wir beim letzten Mal zum Login entschieden?
```

## Nur die eigenen Skills als Plugin

In Claude Code geht das auch ohne Installer, dann ohne die übrigen Skills, Programme und das Gedächtnis. Nimm entweder das Plugin oder den Installer, sonst sind die Skills doppelt da.

```text
/plugin marketplace add Mosty323/DevForge-AI
/plugin install devforge-ai@devforge
```

## Mehr

- [Gedächtnis: Funktionen, Befehle, Datenschutz](docs/memory.md)
- [Ablauf der Installation, Fehlerhilfe, Quellen und Lizenzen](docs/details.md)
- [Änderungen und Umstieg von 1.x](CHANGELOG.md)
