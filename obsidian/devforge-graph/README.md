# DevForge Graph
Eine eigenständige 3D-Graphansicht für Obsidian. Ein originaler, stilisierter Amboss aus polygonalem Metall steht im Zentrum. Notizen sind individuelle Erzkristalle, die nach obersten Ordnern gruppiert sind. Jede Kante stellt einen bestehenden Link im Vault dar. Keine Notiz wird verändert. Kein Netzwerkzugriff durch die Erweiterung.

## Installation
Die fertige Installations-ZIP enthält den Ordner `devforge-graph` mit `main.js`, `manifest.json`, `styles.css` und Lizenzhinweisen. Entweder:
- Windows: ZIP entpacken, `install.cmd` starten, tatsächlichen Obsidian-Vault eingeben und bestätigen.
- Manuell: den Ordner `devforge-graph` aus der entpackten ZIP nach `<Vault>/.obsidian/plugins/` kopieren.

Obsidian anschließend neu laden. Unter Einstellungen → Community-Erweiterungen DevForge Graph bewusst aktivieren. Dann das Amboss-Symbol in der Seitenleiste oder den Befehl „DevForge Graph: Open graph“ verwenden. Für eine abweichende Obsidian-Konfiguration den manuellen Kopierweg verwenden.

## Benutzung
- Linke Maustaste ziehen: drehen. Scrollen: zoom. Rechte Maustaste ziehen: verschieben.
- Einzelnen Erzkristall anklicken: zugehörige Notiz öffnen.
- Ordnerbeschriftung anklicken: zum Erz-Cluster fokussieren.
- Suche und Ordnerfilter für große Vaults.
- Reset setzt die Ansicht zurück; Orbit ist optional und standardmäßig aus.
- Bei fehlendem WebGL ist eine anklickbare Notizliste verfügbar.

## Performance
Das Rendering ist ereignisgesteuert und ruht bei unveränderter Ansicht oder verborgenem Tab. Keine physikalische Simulation, keine permanenten Partikeleffekte, keine Schatten und kein Bloom-Postprocessing. Kristalle werden mit einem einzigen InstancedMesh und Links mit einer gemeinsamen LineSegments-Geometrie gerendert. Optionale Glow-Punkte sind ein einzelner GPU-Pass. Metadatenänderungen lösen gebündelte Neuerstellung aus. Wird der Knoten- oder Link-Grenzwert erreicht, erscheint ein Hinweis; Suche und Ordnerfilter machen weitere Notizen zugänglich.

| Qualität | Notizen | Verbindungen | Max. Pixelverhältnis |
|---|---:|---:|---:|
| Fast | 1.200 | 3.200 | 1 |
| Balanced | 3.000 | 8.500 | 1,35 |
| High | 6.000 | 16.000 | 1,75 |

Die Einstellungen reduzieren die Last, garantieren aber keine bestimmte Bildrate auf jedem Gerät. Fast schaltet Glow aus. High aktiviert Kantenglättung beim Erstellen des Renderers (ggf. die Ansicht erneut öffnen). Die Darstellung berücksichtigt die Systemeinstellung für reduzierte Bewegung.

## Entwickler
`npm ci`, `npm test`, `npm run build`. Der Build erzeugt `main.js` und die Browser-Demo in `demo/`. Tests decken Filter, deterministisches Layout, doppelte Verbindungen und Auswahlgrenzen eines synthetischen Vaults mit 25.000 Notizen ab. Browser-Smoke-Test mit Software-WebGL prüfte Renderstart, Suche, Ordnerfilter, Rotation, Reset und den Note-Open-Callback. Ein nativer Obsidian-Test auf deinem Gerät steht noch aus.

Die Gestaltung ist eine eigenständige Umsetzung, inspiriert von der allgemeinen Idee eines interaktiven 3D-Vault-Graphs. Kein CurseForge-Logo und keine Nebula-Code- oder Asset-Kopie. Three.js wird unter MIT-Lizenz verwendet; Lizenzhinweise liegen der Installation bei.
