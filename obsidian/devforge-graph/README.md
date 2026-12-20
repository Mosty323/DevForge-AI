# DevForge Graph
Eine eigenständige 3D-Graphansicht für Obsidian. Ein eigenstaendiger Amboss aus leuchtenden Sternpunkten steht im Zentrum eines dunklen Sternfelds. Notizen leuchten als Sterne in geneigten, nach Ordnern gruppierten Bahnen. Jede Kante stellt einen bestehenden Link im Vault dar. Keine Notiz wird verändert. Kein Netzwerkzugriff durch die Erweiterung.

## Installation unter Windows (empfohlen)

**DevForge Graph ist eine lokale Erweiterung, keine Erweiterung aus dem Obsidian-Online-Katalog.** Die Suche nach DevForge Graph im Katalog findet sie deshalb nicht.

1. Lade [DevForge-Graph.zip](https://github.com/Mosty323/DevForge-AI/raw/devforge-graph/obsidian/devforge-graph/DevForge-Graph.zip) herunter.
2. Rechtsklick auf die ZIP-Datei → **Alle extrahieren**. Öffne den entpackten Ordner (nicht die ZIP-Ansicht im Explorer).
3. Öffne deinen gewünschten Vault in Obsidian, zum Beispiel `DevForge-Vault`.
4. Doppelklick auf `install.cmd`. Python 3.9 oder neuer muss bereits installiert sein.
5. Der Installer liest die lokale Obsidian-Vault-Liste. Bei einem eindeutigen geöffneten Vault wird dessen Pfad direkt angezeigt. Bei mehreren möglichen Vaults wähle den richtigen aus; falls keiner erkannt wird, gib den Ordnerpfad ein.
6. Kontrolliere den angezeigten Vault und bestätige mit **J**. Warte auf die Meldung **ERFOLG**. Die Dateien werden automatisch nach `<Vault>/.obsidian/plugins/devforge-graph/` kopiert und überprüft. Vorhandene Plugin-Dateien werden gesichert.
7. Schließe Obsidian vollständig und starte denselben Vault erneut.
8. Öffne **Einstellungen → Externe Erweiterungen**. Schließe ggf. das separate Fenster des Online-Katalogs. Scrolle zur Liste der **installierten** Erweiterungen. Aktiviere **DevForge Graph** dort. Wenn der eingeschränkte Modus aktiv ist, musst du selbst entscheiden, ob du externe Erweiterungen erlaubst; der Installer ändert deine Sicherheitseinstellungen nicht.
9. Klicke links auf das Amboss-Symbol oder drücke **Strg+P** und wähle **DevForge Graph: Open graph**.

Die Erweiterung öffnet eine eigene 3D-Ansicht; sie ersetzt nicht Obsidian's eingebaute Graphansicht. Sie ändert keine Notizen und aktiviert keine anderen Erweiterungen.

### Alternative Installation und Fehlerhilfe

Wenn du stattdessen den gesamten GitHub-Branch heruntergeladen hast, kannst du `obsidian/devforge-graph/install.cmd` direkt starten. Der Installer entnimmt die Plugin-Dateien der beiliegenden ZIP.

macOS/Linux: im entpackten Ordner `python3 install.py` ausführen. Für einen bestimmten Vault oder eine Vorschau:

```sh
python3 install.py --vault "/Pfad/zum/Vault" --dry-run
python3 install.py --vault "/Pfad/zum/Vault"
```

Unter Windows funktioniert auch `install.cmd --vault "C:\Pfad\DevForge-Vault"`.

Wenn DevForge Graph nicht unter den installierten Erweiterungen erscheint:

- Prüfe, ob der angezeigte Installationspfad zum gerade geöffneten Vault gehört. Der Ordner muss direkt `main.js`, `manifest.json` und `styles.css` enthalten, nicht nochmals einen verschachtelten Plugin-Ordner.
- Schließe Obsidian vollständig und starte es erneut. Suche nicht im Online-Katalog.
- Für abweichende Obsidian-Konfigurationsordner: kopiere den Ordner `devforge-graph` aus der entpackten ZIP manuell in den tatsächlichen Konfigurationsordner unter `plugins/` und aktiviere die Erweiterung wie oben.
- Wenn der Installer einen Fehler meldet, kopiere die genaue Fehlermeldung. Bei einem Update liegen vorherige Plugin-Dateien unter `<Vault>/.obsidian/devforge-backups/`.

## Benutzung
- Linke Maustaste ziehen: drehen. Scrollen: zoom. Rechte Maustaste ziehen: verschieben.
- Einzelnen Stern anklicken: zugehörige Notiz öffnen.
- Ordnerbeschriftung anklicken: zum Stern-Cluster fokussieren.
- Suche und Ordnerfilter für große Vaults.
- Reset setzt die Ansicht zurück; Orbit ist optional und standardmäßig aus.
- Bei fehlendem WebGL ist eine anklickbare Notizliste verfügbar.

## Performance
Das Rendering ist ereignisgesteuert und ruht bei unveränderter Ansicht oder verborgenem Tab. Keine physikalische Simulation, keine permanenten Partikeleffekte, keine Schatten und kein Bloom-Postprocessing. Sterne werden als GPU-Punkte und Links mit einer gemeinsamen LineSegments-Geometrie gerendert. Optionale Glow-Punkte sind ein einzelner GPU-Pass. Metadatenänderungen lösen gebündelte Neuerstellung aus. Wird der Knoten- oder Link-Grenzwert erreicht, erscheint ein Hinweis; Suche und Ordnerfilter machen weitere Notizen zugänglich.

| Qualität | Notizen | Verbindungen | Max. Pixelverhältnis |
|---|---:|---:|---:|
| Fast | 1.200 | 3.200 | 1 |
| Balanced | 3.000 | 8.500 | 1,35 |
| High | 6.000 | 16.000 | 1,75 |

Die Einstellungen reduzieren die Last, garantieren aber keine bestimmte Bildrate auf jedem Gerät. Auch Fast erhaelt die Stern-Lichtkerne. High aktiviert Kantenglättung beim Erstellen des Renderers (ggf. die Ansicht erneut öffnen). Die Darstellung berücksichtigt die Systemeinstellung für reduzierte Bewegung.

## Entwickler
`npm ci`, `npm test`, `npm run build`. Der Build erzeugt `main.js` und die Browser-Demo in `demo/`. Tests decken Filter, deterministisches Layout, doppelte Verbindungen und Auswahlgrenzen eines synthetischen Vaults mit 25.000 Notizen ab. Browser-Smoke-Test mit Software-WebGL prüfte Renderstart, Suche, Ordnerfilter, Rotation, Reset und den Note-Open-Callback. Ein nativer Obsidian-Test auf deinem Gerät steht noch aus.

Die Gestaltung ist eine eigenständige Umsetzung, inspiriert von der allgemeinen Idee eines interaktiven 3D-Vault-Graphs. Kein CurseForge-Logo und keine Nebula-Code- oder Asset-Kopie. Three.js wird unter MIT-Lizenz verwendet; Lizenzhinweise liegen der Installation bei.

## Version 1.1
Rechts oben in der Graphansicht befindet sich der Button „Amboss zentrieren“. Das linke Obsidian-Ribbon-Icon bleibt ebenfalls erhalten. Die Sternenform ist eigenstaendig gestaltet. Die vier Graph-Tests und der Build wurden ausgefuehrt; eine visuelle Abnahme in nativem Obsidian steht aus.

## Version 1.1.1: Installation pruefen

Nach dem Entpacken kannst du mit folgendem Befehl vorhandene Plugin-Dateien und die konfigurierte Aktivierung pruefen, ohne etwas zu aendern:

```bat
install.cmd --check --vault "C:\Pfad\zum\Vault"
```

Die Pruefung erkennt fehlende Dateien, eine falsche Manifest-ID und eine leere main.js. Sie zeigt die Version und den Eintrag in community-plugins.json an. Sie bestaetigt nicht, dass die Erweiterung in Obsidian erfolgreich gestartet ist. Ein eingeschraenkter Modus oder ein Laufzeitfehler muss weiterhin in Obsidian untersucht werden.

Bei einem abgebrochenen Update stellt der Installer bereits ersetzte Dateien aus dem Backup wieder her; bei einer fehlgeschlagenen Erstinstallation entfernt er die teilweise kopierten Dateien. Ist auch die Wiederherstellung durch das Betriebssystem blockiert, bleibt das Backup unter .obsidian/devforge-backups fuer eine manuelle Wiederherstellung erhalten. Obsidian vor Updates am besten vollstaendig schliessen.

Die Kamera passt beim Zuruecksetzen den Abstand an Graphgroesse und Seitenverhaeltnis an. Viele Ordner werden innerhalb eines begrenzten Raums verteilt. Verifiziert: 11 Python-Installer-Tests, 5 Graph-Tests und erfolgreicher Build. Native Windows- und Obsidian-Pruefung bleiben offen.
