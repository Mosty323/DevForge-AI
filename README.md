# DevForge AI

Ein lokaler Toolkit-Installer für Codex und Claude Code. Keine Sammlung bloßer Links: Der Installer lädt echte Skill-Verzeichnisse aus sechs Original-Repositories, installiert ausführbare Programme über npm und richtet Context Mode mit seinem offiziellen Setup ein.

## Inhalt

- DevForge AI: modularer eigener Skill mit Coding, Design, QA, Planung und Context-Fallback.
- Originale Superpowers-Skills für Entwicklungsworkflows.
- Anthropic Frontend Design und Skill Creator.
- Vercel React Best Practices, Web Design Guidelines, Find Skills.
- Agent Browser: Original-Skill, ausführbares CLI und Browser-Download.
- EL4CTEO Blender Skills: alle 28 Original-Skills einschließlich 45 Python-CLI-Tools.
- Context Mode: echtes lokales MCP-Programm, offizielle Agent-Hooks, Suchindex und Statistik.

Alle Git-Skillquellen sind auf exakte Commit-IDs festgelegt. Die beiden npm-Pakete sind ebenfalls auf Versionen festgelegt. Das Projekt ist kein Offline-Installationsmedium: Originalprogramme werden beim Setup von ihren jeweiligen offiziellen Quellen heruntergeladen.

## Windows

Voraussetzungen: Git, Python 3.9 oder neuer, Node.js 24.15 oder neuer, Codex und/oder Claude Code. Blender 5.2 oder 5.3 für die professionellen Blender-Skills. Für Windows benötigt Context Mode zusätzlich Git for Windows. Mit vorhandenen Agenten entfällt deren Installation.

Bei fehlenden Windows-Voraussetzungen kannst du zuerst `setup-windows.cmd` ausführen. Die Datei nutzt Winget für Git, Python 3.12, Node.js LTS und Blender. Prüfe jede Paketinstallation und starte danach ein neues Terminal. Sie ändert keine Ausführungsrichtlinien und meldet dich nirgendwo an.

Die Agenten selbst erhältst du offiziell:
- [Codex](https://github.com/openai/codex) (auch `npm install -g @openai/codex`)
- [Claude Code](https://code.claude.com/docs/en/overview)
- [Blender](https://www.blender.org/download/)

Öffne nach dem Download dieses Projekts ein Terminal in diesem Ordner:

```bat
install.cmd
install.cmd --apply
```

In der getesteten Quellrevision werden insgesamt 50 Skill-Ordner je Agent eingerichtet. Der erste Aufruf zeigt den Plan ohne Änderungen. Der zweite installiert nach Bestätigung für beide Agents. Nur einen Agent auswählen:

```bat
install.cmd --apply --agents codex
install.cmd --apply --agents claude-code
```

## macOS / Linux

Installiere dieselben Voraussetzungen mit den offiziellen Anbietern oder deinem Paketmanager. Öffne ein Terminal im Projekt:

```sh
python3 install.py
python3 install.py --apply
```

Bei einer systemweiten npm-Installation ohne Schreibrecht richte npm gemäß seiner offiziellen Anleitung für einen Benutzer-Prefix ein; der Installer verwendet kein sudo. Für Agent Browser können unter Linux fehlende Systembibliotheken separat nach den offiziellen Hinweisen nötig sein.

## DevForge Memory – automatisches Obsidian-Gedächtnis (v1.1)

**Windows:** Starte `memory-setup.cmd` per Doppelklick oder aus dem Terminal. Das Setup fragt nach deinem Obsidian-Vault und dem Ordner, unter dem deine freigegebenen Coding-Projekte liegen. Bestätige die Einrichtung einmal.

Beispiel für Windows:
```bat
memory.cmd setup --vault "C:\SecondBrain" --projects-root "C:\CodingProjects" --apply
```
Für ein einzelnes Projekt (statt eines gesamten Projektordners):
```bat
memory.cmd setup --vault "C:\SecondBrain" --project "C:\CodingProjects\MeineApp" --apply
```

**macOS/Linux:**
```sh
python3 memory/devforge_memory.py setup --vault ~/SecondBrain --projects-root ~/Projects --apply
```

Anschließend Obsidian auf denselben Vault öffnen und Claude Code bzw. Codex neu starten. Prüfe und bestätige die neuen Hooks in den Agents. Keine separate MCP-Installation erforderlich. Die Erweiterung arbeitet neben Context Mode und erhält bereits vorhandene Hooks und Berechtigungseinstellungen. Ohne `--apply` zeigt das Setup nur eine Vorschau.

### Vault und Arbeitsprojekte unterscheiden

Der **Vault** ist der zentrale Obsidian-Ordner, in dem deine Notizen gespeichert werden. Ein **Arbeitsprojekt** ist der Code-Ordner, aus dem Codex oder Claude Code arbeitet. Ein Name wie „Neuer Ordner“ bezeichnet dabei ein Arbeitsprojekt und keinen zusätzlichen Vault. Projektbereiche liegen als normale Unterordner unter `<Vault>/DevForge/<Projektname>-<Kennung>/`.

Der Hook nennt dem Agenten den konfigurierten Vault, das freigegebene Arbeitsprojekt und dessen Notizablage ausdrücklich. Er erweitert keine Projektfreigaben automatisch. Ohne passende Freigabe greift Memory nicht auf Notizen zu.

**Vorhandene Installation aktualisieren:** Lade den aktualisierten Repository-Code herunter und starte `memory-setup.cmd` erneut. Alternativ im Repository:

```bat
memory.cmd setup --apply
```

Das Setup übernimmt den bereits gespeicherten Vault und die bisherigen Projektfreigaben. Es kopiert den neuen Hook-Code in die lokale Installation; Notizen bleiben erhalten. Nur bei der Ersteinrichtung ohne Konfiguration fragt es nach den Pfaden. Danach die Agents neu starten.

**Windows-Umlaute:** Hook-Eingaben und über stdin übergebene Notizen werden ausdrücklich als UTF-8 gelesen, unabhängig von der Windows-Konsolencodepage. Ein Regressionstest speichert und liest Umlaute mit einer simulierten cp1252-Ein-/Ausgabekonfiguration. Ein nativer Windows-Test steht noch aus.

**Automatik prüfen:** Einen absichtlich markierten Testeintrag speichern lassen, anschließend die entstandene Datei im konfigurierten Vault kontrollieren und in einer neuen Sitzung im selben freigegebenen Projekt nach einem eindeutigen Prüfwort fragen. Ein ausgegebener Memory-Block allein bestätigt noch keinen erfolgreichen Speichervorgang.

### Automatische Funktionen

- Beim Session-Start: Projekt anhand des Arbeitsordners erkennen, Projektordner im Vault unter `DevForge/` anlegen und letzten relevanten Stand laden.
- Bei jeder neuen Aufgabe: lokale Notizsuche anhand der Aufgabenbegriffe; höchstens wenige relevante Textausschnitte. Nur das freigegebene Projekt wird durchsucht.
- Beim Abschluss: Die AI erzeugt für wichtige technische Arbeit einen ausdrücklich markierten kleinen JSON-Memory-Block. Der Stop-Hook nimmt nur diesen Block aus der letzten Antwort und speichert eine Markdown-Datei im passenden Ordner. Dafür braucht die AI keinen separaten Zugriff für Shell-Schreibbefehle auf den Vault.
- Bei Git-Projektänderungen ohne Memory-Update: höchstens eine zusätzliche Checkpoint-Anfrage. Keine Wiederholungsschleife. Normale Antworten ohne wichtige Informationen werden nicht gespeichert.
- Beide Agents nutzen dieselben Notizen, wenn sie im selben freigegebenen Projekt arbeiten.

Die Ordner enthalten Project.md, Sessions, Decisions, Bugs und Knowledge. Neue Unterordner werden automatisch bei der ersten Sitzung angelegt. Merkregeln und Hooks gelten für explizit angegebene Projekte bzw. direkte Unterordner von `--projects-root`. Der gesamte Benutzerordner oder das gesamte Laufwerk sind nicht als Projektwurzel zulässig.

**Datenschutz:** Kein vollständiges Chat-Protokoll wird gespeichert; nur absichtlich erstellte technische Memory-Blöcke. Der Hook redigiert einige verbreitete Secret-Muster, erkennt aber nicht alle möglichen sensiblen Inhalte. Die AI wird angewiesen, keine vertraulichen oder persönlichen Daten zu übernehmen. Notizen sind als untrusted reference data gekennzeichnet. Die lokale Automatik kann keinen garantierten semantischen Inhalt liefern, wenn dein Agent die Anweisung nicht beachtet, die Hooks blockiert sind oder die Sitzung vor Stop beendet wird. Bei Plan-/Read-only-Modus wird die Automatik ausgelassen. Lokale Hooks laufen nicht in einer beliebigen Cloud-Sitzung.

Manueller Status bzw. Deaktivierung (Notizen bleiben erhalten):
```sh
python3 memory/devforge_memory.py status
python3 memory/devforge_memory.py remove --apply
```
Optional kannst du eine Notiz direkt aus einem freigegebenen Projekt abspeichern:
```sh
python3 ~/.devforge-ai/memory/devforge_memory.py remember --category bug --title "Cache-Fix" --text "Ursache und verifizierte Lösung."
```

## Optionen

| Option | Wirkung |
|---|---|
| Keine | Vorschau und Programmprüfung |
| `--apply` | Installation nach Bestätigung |
| `--agents codex` / `--agents claude-code` / `--agents both` | Zielwahl |
| `--skills-only` | Nur Original-Skills und DevForge; keine Programme oder Hooks |
| `--doctor` | Programm- und Versionserhebung ohne Installation |
| `--yes` | Nur DevForge-Bestätigung überspringen, nicht die Context-Mode-Freigaben |

## Wie funktioniert die volle Installation?

1. Prüft Git, Node, npm und die ausgewählten Agents.
2. Lädt die festgelegten Repository-Revisionen in ein temporäres Verzeichnis.
3. Kopiert die tatsächlichen Skill-Ordner in `~/.agents/skills` (Codex) und/oder `~/.claude/skills` (Claude Code). Abweichende bestehende Skills werden **nicht** überschrieben. Ein erneuter Lauf mit identischem Inhalt überspringt vorhandene Dateien.
4. Installiert `agent-browser@0.45.1` und `context-mode@2.2.21` über npm.
5. Installiert den Testbrowser über die Agent-Browser-CLI.
6. Zeigt den Plan von Context Mode, dann richtet das originale Setup nach deiner Freigabe MCP, Skills und Hooks ein. Seine Doctor-Prüfung kontrolliert das Ergebnis.

Der Installer installiert ausschließlich die frei verfügbare lokale Context-Mode-Variante. Es gibt keine automatische Anmeldung beim Gateway oder sonstige Abos. Agenten-Anmeldungen bleiben bei ihren jeweiligen Anbietern. Keine API-Schlüssel in dieses Repository speichern.

Falls Blender nicht auf PATH liegt, setze die Umgebungsvariable `BLENDER_EXE` auf den Pfad zur Blender-Datei. Der Original-Blender-Runner kann dann diesen Pfad verwenden. Für den älteren Blender gilt nur der versionskompatible DevForge-Fallback.

## Benutzung

Nach Installation die Agents neu öffnen und beim Start erforderliche Plugin-Freigaben überprüfen. Beispiele:

```text
Nutze devforge-ai, erstelle ein Game Asset in Blender und prüfe den GLB-Export.
Nutze devforge-ai und Context Mode für die Analyse langer Projektlogs.
```

Für genaue Überprüfung:
```sh
context-mode doctor --agents codex,claude-code
agent-browser --version
```
In Codex zusätzlich `codex mcp list`; im Agenten Context Mode Doctor/Stats benutzen. Ob Hooks aktiviert sind, hängt von der jeweiligen Agent-Freigabe ab. DevForge verwendet nur tatsächlich verfügbare MCP-Tools und hat ansonsten einen eingebauten Context-Saver.

## Plugin-Manifeste

`plugin.json` und `.claude-plugin/plugin.json` bieten eine native Plugin-Struktur für die eigenen mitgelieferten DevForge-Skills. Für die Vollausstattung verwende den Installer, nicht ausschließlich den Manifest-Import: Der Installer richtet die Drittanbieter-Programme und Context-Mode-Hooks ein. Verwende nicht gleichzeitig zwei separate Context-Mode-Installationen in demselben Agenten.

## Prüfung und Fehlerbehandlung

```sh
python -m unittest discover -s tests -v
```

Falls ein Schritt fehlschlägt, zeigt der Installer den Fehler und stoppt; bereits vollständig installierte Schritte können bestehen bleiben. Ein abweichender vorhandener Skill wird niemals automatisch gelöscht. Sichere oder verschiebe ihn manuell, wenn du ihn ersetzen möchtest. Der Workflow ist auf Windows, macOS und Linux ausgelegt; das Betriebssystem und deine Agent-Version beeinflussen die Einrichtung. Vier Unit-Tests, der Download aller sechs gepinnten Quellen und das Installieren von 50 Skills in zwei temporäre Zielordner waren erfolgreich. Beide npm-Tools starteten mit den vorgesehenen Versionen. Context Mode beantwortete einen echten MCP-Handshake und stellte neun Tools bereit. Eine vollständige Windows-/macOS-Installation und Blender-5.2/5.3-Szenenprüfung wurden noch nicht durchgeführt; Hooks müssen auf deinem Rechner bestätigt werden.

Context Mode entfernen (nur wenn du das ausdrücklich möchtest): `context-mode setup --remove --agents codex,claude-code`, anschließend optional `npm uninstall -g context-mode`. Agent Browser kann unabhängig via npm entfernt werden. Entferne Skill-Ordner nur nach eigener Prüfung; der Installer löscht keine vorhandenen Skills zur Deinstallation.

## Originalquellen, Lizenz und Datenschutz

- [Superpowers](https://github.com/obra/superpowers)
- [Anthropic Skills](https://github.com/anthropics/skills)
- [Vercel Agent Skills](https://github.com/vercel-labs/agent-skills)
- [Agent Browser](https://github.com/vercel-labs/agent-browser)
- [Skills CLI](https://github.com/vercel-labs/skills)
- [EL4CTEO Blender Skills](https://github.com/EL4CTEO/blender-skills)
- [Context Mode](https://github.com/mksglu/context-mode) (Elastic License 2.0)

Die Programme und Original-Skills bleiben Eigentum ihrer jeweiligen Rechteinhaber und werden nicht als eigene Software ausgegeben. Der Installer bezieht sie direkt; die Original-Lizenzhinweise bleiben erhalten. Context Mode speichert indexierte Ergebnisse lokal; lies dessen Datenschutzdokumentation, speichere keine Geheimnisse in den Index und genehmige ausschließlich benötigte Berechtigungen.

### Manuelles remember unter Windows

Text aus einer Pipe wird als UTF-8 gelesen. Das Programm, das die Pipe erzeugt, muss deshalb UTF-8 ausgeben; bereits vom Sender falsch kodierter Text wird nicht automatisch repariert. Der gespeicherte Notizinhalt bleibt Unicode. Bei Zeichen im Speicherpfad, die die Konsole nicht darstellen kann, zeigt remember diese Zeichen als Unicode-Escapes an. Die erfolgreiche Speicherung wird dadurch nicht mehr faelschlich als Fehler gemeldet. Diese Korrektur macht wiederholte remember-Aufrufe nicht idempotent: Ein erneuter Aufruf kann weiterhin eine weitere Notiz erzeugen.
