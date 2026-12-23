# DevForge Memory

Ein lokales Gedächtnis für Codex und Claude Code. Es speichert wichtige technische Ergebnisse als Markdown-Notizen in deinem Obsidian-Vault und holt sie bei passenden Aufgaben wieder hervor. Beide Agents nutzen dieselben Notizen.

## Einrichten

`devforge memory setup --apply` fragt nach dem Vault und dem Ordner mit deinen Projekten. Du kannst beides auch direkt angeben:

```bat
.\devforge.cmd memory setup --vault "C:\SecondBrain" --projects-root "C:\CodingProjects" --apply
.\devforge.cmd memory setup --vault "C:\SecondBrain" --project "C:\CodingProjects\MeineApp" --apply
```

- `--projects-root` gibt alle direkten Unterordner frei, `--project` genau ein Projekt. Der ganze Benutzerordner oder ein ganzes Laufwerk ist nicht erlaubt.
- Vorhandene Hooks und Berechtigungen bleiben erhalten.
- Öffne danach denselben Vault in Obsidian, starte die Agents neu und bestätige die neuen Hooks.
- Nach einem Update von DevForge genügt `devforge memory setup --apply` ohne weitere Angaben. Vault, Projekte und Notizen bleiben.

## Was automatisch passiert

- **Start der Sitzung:** Das Projekt wird am Arbeitsordner erkannt und der letzte Stand geladen, ebenso nach einer Komprimierung des Kontexts.
- **Jede Aufgabe:** Höchstens zwei passende Notizen kommen dazu, und nur solche, die in dieser Sitzung noch nicht gezeigt wurden.
- **Ende einer Antwort:** Die KI markiert wichtige Ergebnisse als kleinen Memory-Block. Der Hook speichert nur diese Blöcke. Wurde das Projekt geändert, aber nichts notiert, fragt er höchstens einmal nach.
- **In Obsidian:** Neue Notizen bekommen Eigenschaften, Tags wie `#devforge/bug` und Links zu verwandten Notizen. `Project.md` enthält ein Inhaltsverzeichnis; dein eigener Text darin bleibt unverändert.
- **Gleicher Titel:** Entscheidungen, Bugs und Wissen werden in derselben Notiz aktualisiert, der alte Stand bleibt darunter stehen. Übergaben bleiben ein Verlauf.

Die Notizen liegen im Vault unter `DevForge/<Projekt>/` in den Ordnern Sessions, Decisions, Bugs und Knowledge.

## Selbst nachsehen und speichern

`recall` und `remember` gelten für das Projekt, in dessen Ordner du sie startest. Unter Windows `python` statt `python3`.

```sh
python3 ~/.devforge-ai/memory/devforge_memory.py status
python3 ~/.devforge-ai/memory/devforge_memory.py recall "login cache"
python3 ~/.devforge-ai/memory/devforge_memory.py remember --category bug --title "Cache-Fix" --text "Ursache und geprüfte Lösung."
```

Kategorien: `decision`, `bug`, `knowledge`, `status`. Nur das Gedächtnis abschalten: `devforge memory remove --apply`. Die Notizen bleiben.

## Datenschutz und Grenzen

- Es wird kein Chat-Protokoll gespeichert, sondern nur die markierten Blöcke. Alles bleibt auf deinem PC.
- Häufige Muster von Passwörtern und Schlüsseln werden geschwärzt, aber nicht jeder vertrauliche Inhalt wird erkannt.
- Gespeichert wird nur, wenn die KI einen Block schreibt und die Sitzung normal endet. Blockierte Hooks oder ein Abbruch verhindern das.
- Im Plan- oder Nur-Lesen-Modus und in Cloud-Sitzungen läuft die Automatik nicht.
