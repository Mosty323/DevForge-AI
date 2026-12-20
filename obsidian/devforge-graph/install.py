"""Install DevForge Graph into an existing Obsidian vault (no network access)."""
import argparse
import datetime
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import zipfile

BASE = Path(__file__).resolve().parent
FILES = ("main.js", "manifest.json", "styles.css", "THREE-LICENSE.txt", "main.js.LEGAL.txt")
PLUGIN = "devforge-graph"
ARCHIVE = "DevForge-Graph.zip"


def registry_paths():
    home = Path.home()
    if sys.platform == "win32":
        return [Path(os.environ.get("APPDATA") or home / "AppData" / "Roaming") / "obsidian" / "obsidian.json"]
    if sys.platform == "darwin":
        return [home / "Library" / "Application Support" / "obsidian" / "obsidian.json"]
    return [
        Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config") / "obsidian" / "obsidian.json",
        home / ".var" / "app" / "md.obsidian.Obsidian" / "config" / "obsidian" / "obsidian.json",
    ]


def valid_vault(text):
    vault = Path(text.strip().strip('"')).expanduser().resolve()
    config = vault / ".obsidian"
    if not vault.is_dir() or not config.is_dir() or config.is_symlink():
        raise ValueError(f"Kein vorhandener Obsidian-Vault mit .obsidian: {vault}")
    return vault


def discover_vaults():
    found = {}
    for registry in registry_paths():
        if not registry.is_file():
            continue
        try:
            records = json.loads(registry.read_text(encoding="utf-8-sig")).get("vaults", {})
            if not isinstance(records, dict):
                continue
            for record in records.values():
                if not isinstance(record, dict) or not isinstance(record.get("path"), str):
                    continue
                try:
                    path = valid_vault(record["path"])
                except (OSError, ValueError):
                    continue
                found[path] = found.get(path, False) or record.get("open") is True
        except (OSError, ValueError, AttributeError) as error:
            print(f"Vault-Liste konnte nicht gelesen werden: {registry}: {error}")
    return found


def choose_vault(explicit, *, yes=False):
    if explicit:
        return valid_vault(explicit)
    vaults = discover_vaults()
    opened = [path for path, is_open in vaults.items() if is_open]
    if len(opened) == 1:
        return opened[0]
    if len(vaults) == 1:
        return next(iter(vaults))
    if yes:
        raise ValueError("Kein eindeutiger Vault erkannt. Bitte --vault PFAD angeben.")
    if vaults:
        print("Gefundene Obsidian-Vaults:")
        for i, (path, is_open) in enumerate(vaults.items(), 1):
            print(f"  {i}. {path}" + (" (zuletzt offen)" if is_open else ""))
        print("  0. Anderen Vault-Pfad eingeben")
        selection = input("Nummer: ").strip()
        if selection != "0":
            if not selection.isdecimal() or not 1 <= int(selection) <= len(vaults):
                raise ValueError("Ungueltige Auswahl; bitte Installer neu starten.")
            return list(vaults)[int(selection) - 1]
    text = input("Vollstaendiger Pfad des vorhandenen Vaults: ").strip()
    if not text:
        raise ValueError("Kein Vault angegeben.")
    return valid_vault(text)


def load_payload(base):
    """Support the extracted installation bundle AND the GitHub source folder."""
    source = base / PLUGIN
    if all((source / name).is_file() for name in FILES):
        payload = {name: (source / name).read_bytes() for name in FILES}
    elif (base / ARCHIVE).is_file():
        try:
            with zipfile.ZipFile(base / ARCHIVE) as archive:
                payload = {name: archive.read(f"{PLUGIN}/{name}") for name in FILES}
        except (zipfile.BadZipFile, KeyError) as error:
            raise ValueError(f"Unvollstaendige Installations-ZIP: {error}") from error
    else:
        raise ValueError("Installationsdateien fehlen. Entpacke die ganze DevForge-Graph.zip oder lade den GitHub-Branch als ZIP herunter.")
    if not all(payload.values()) or json.loads(payload["manifest.json"]).get("id") != PLUGIN:
        raise ValueError("Ungueltiges Plugin-Paket.")
    return payload


def install_plugin(vault, payload):
    config = vault / ".obsidian"
    plugins = config / "plugins"
    dest = plugins / PLUGIN
    backup_root = config / "devforge-backups"
    if any(path.is_symlink() for path in (config, plugins, dest, backup_root)):
        raise ValueError("Symbolischer Link im Installationsziel; Installation gestoppt.")
    if any((dest / name).is_symlink() for name in FILES):
        raise ValueError("Symbolischer Link in Plugin-Dateien; Installation gestoppt.")
    existing = [name for name in FILES if (dest / name).exists()]
    if existing:
        backup = backup_root / ("devforge-graph-backup-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
        backup.mkdir(parents=True)
        for name in existing:
            shutil.copy2(dest / name, backup / name)
        print("Backup:", backup)
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        staging = Path(tmp)
        for name in FILES:
            (staging / name).write_bytes(payload[name])
        changed = []
        try:
            for name in FILES:
                (staging / name).replace(dest / name)
                changed.append(name)
            for name in FILES:
                if (dest / name).read_bytes() != payload[name]:
                    raise OSError(f"Dateipruefung fehlgeschlagen: {dest / name}")
        except Exception:
            for name in reversed(changed):
                if name in existing:
                    restore = staging / ("restore-" + name)
                    shutil.copy2(backup / name, restore)
                    restore.replace(dest / name)
                else:
                    (dest / name).unlink(missing_ok=True)
            raise
    return dest


def check_installation(vault):
    """Read-only package/config diagnostics; does not claim the plugin is running."""
    config = vault / ".obsidian"
    dest = config / "plugins" / PLUGIN
    print("Pruefung des installierten Plugins:", dest)
    missing = [name for name in ("main.js", "manifest.json", "styles.css") if not (dest / name).is_file()]
    if missing:
        print("FEHLT:", ", ".join(missing))
        print("Pruefe den Vault und ob ein weiterer devforge-graph-Ordner verschachtelt ist.")
        return 1
    manifest = json.loads((dest / "manifest.json").read_text(encoding="utf-8-sig"))
    if not isinstance(manifest, dict) or manifest.get("id") != PLUGIN:
        print("FEHLER: Manifest-ID passt nicht zum Plugin-Ordner.")
        return 1
    if not (dest / "main.js").stat().st_size:
        print("FEHLER: main.js ist leer.")
        return 1
    print("Plugin-Dateien vorhanden. Version:", manifest.get("version", "unbekannt"))
    enabled_path = config / "community-plugins.json"
    enabled = json.loads(enabled_path.read_text(encoding="utf-8-sig")) if enabled_path.is_file() else []
    if not isinstance(enabled, list):
        raise ValueError("community-plugins.json enthaelt keine Plugin-Liste")
    print("Aktivierung in Obsidian konfiguriert:", "ja" if PLUGIN in enabled else "nein")
    print("Diese Dateipruefung bestaetigt keinen erfolgreichen Start in Obsidian.")
    return 0


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault", help="Pfad eines bestehenden Vaults")
    parser.add_argument("--yes", action="store_true", help="Installation ohne Rueckfrage bei eindeutigem Vault")
    parser.add_argument("--dry-run", action="store_true", help="Nur Ziel anzeigen, nichts installieren")
    parser.add_argument("--check", action="store_true", help="Installierte Dateien und Aktivierung pruefen, nichts aendern")
    args = parser.parse_args()
    vault = choose_vault(args.vault, yes=args.yes)
    if args.check:
        return check_installation(vault)
    payload = load_payload(BASE)
    print("Vault:", vault)
    print("Installationsziel:", vault / ".obsidian" / "plugins" / PLUGIN)
    if args.dry_run:
        print("Vorschau: keine Dateien geaendert.")
        return 0
    if not args.yes and input("DevForge Graph in DIESEN Vault installieren? [j/N] ").strip().lower() not in ("j", "ja", "y", "yes"):
        print("Abgebrochen. Keine Dateien geaendert.")
        return 0
    dest = install_plugin(vault, payload)
    print("ERFOLG: Alle Plugin-Dateien installiert und geprueft:", dest)
    print("1. Obsidian komplett schliessen und denselben Vault erneut oeffnen.")
    print("2. Einstellungen -> Externe Erweiterungen -> Installierte Erweiterungen.")
    print("3. DevForge Graph aktivieren (NICHT im Online-Katalog suchen).")
    print("4. Links auf das Amboss-Symbol klicken oder Strg+P -> DevForge Graph: Open graph.")
    print("Obsidian-Sicherheitseinstellungen und andere Plugins wurden nicht veraendert.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, EOFError) as error:
        print("Installation gestoppt:", error, file=sys.stderr)
        sys.exit(1)
