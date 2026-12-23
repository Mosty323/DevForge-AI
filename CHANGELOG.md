# Änderungen

## 2.0.0

**Ein Programm statt fünf Startdateien.** Alles läuft über `devforge`:

| Bis 1.x | Ab 2.0 |
|---|---|
| `install.cmd`, `python3 install.py` | `devforge setup` |
| `memory-setup.cmd` | `devforge memory setup --apply` |
| `memory.cmd …`, `python3 memory/devforge_memory.py …` | `devforge memory …` |

**Umstieg:** Neuen Stand laden und `devforge` einmal starten. Vault, Projekte und Notizen bleiben erhalten.

### Neu
- Eigener Skill `unity-development` für Unity 6. Er ergänzt die Skills der Unity-CLI um bekannte Fallen bei Builds, Tests, Screenshots und Netcode.
- Geführte Einrichtung ohne Argumente, `devforge check` und `devforge remove`.
- Erneutes Installieren aktualisiert unveränderte Skills. Eigene Änderungen bleiben.
- Installation als Claude-Code-Plugin.
- Notizen mit Eigenschaften, Tags, Links und Inhaltsverzeichnis. Notizen mit gleichem Titel werden aktualisiert statt doppelt angelegt.
- Das Gedächtnis zeigt nur passende Notizen, die in der Sitzung noch nicht vorkamen.

### Behoben
- Die Gedächtnis-Hooks starteten in Claude Code unter Windows nicht.
- Context Mode wurde doppelt eingerichtet, wenn es in Claude Code schon als Plugin lief.
- `setup-windows.cmd` brach ab, wenn ein Programm bereits aktuell war.

### Geändert
- Der Skill wählt zuerst den installierten Spezial-Skill. Aus 15 kurzen Referenzen wurden 6.
- Skill-Quellen werden gleichzeitig geladen. Agent Browser, Skills CLI und Context Mode sind auf neuerem Stand.
