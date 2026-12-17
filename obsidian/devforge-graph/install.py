"""Install DevForge Graph into a chosen existing Obsidian vault."""
import argparse
from pathlib import Path
import shutil
import sys
import tempfile
import datetime

BASE=Path(__file__).resolve().parent
FILES=("main.js","manifest.json","styles.css","THREE-LICENSE.txt","main.js.LEGAL.txt")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault")
    parser.add_argument("--yes",action="store_true")
    args=parser.parse_args()
    text=args.vault or input("Enter the full path of your existing Obsidian vault: ").strip().strip('"')
    if not text:
        raise ValueError("No vault specified")
    vault=Path(text).expanduser().resolve()
    config=vault/".obsidian"
    if not vault.is_dir() or not config.is_dir() or config.is_symlink():
        raise ValueError("No standard .obsidian folder found. Choose an existing vault or install by hand.")
    source=BASE/"devforge-graph"
    if not all((source/f).is_file() for f in FILES):
        raise ValueError("Extract the entire installation ZIP first.")
    dest=config/"plugins"/"devforge-graph"
    if dest.is_symlink() or dest.parent.is_symlink():
        raise ValueError("Refusing symlinked destination")
    print("Install destination:",dest)
    if not args.yes and input("Install the plugin? [y/N] ").strip().lower() not in ("y","yes"):
        print("Cancelled.");return
    dest.mkdir(parents=True,exist_ok=True)
    backup_root=config/"devforge-backups"
    if backup_root.is_symlink(): raise ValueError("Refusing symlinked backup directory")
    backup=backup_root/("devforge-graph-backup-"+datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    existed=[f for f in FILES if (dest/f).exists()]
    if any((dest/f).is_symlink() for f in FILES):
        raise ValueError("Refusing symlinked plugin file")
    if existed:
        backup.mkdir(parents=True)
        for f in existed: shutil.copy2(dest/f,backup/f)
        print("Backup:",backup)
    for f in FILES:
        with tempfile.TemporaryDirectory(dir=dest) as tmp:
            staging=Path(tmp)/f;shutil.copy2(source/f,staging);staging.replace(dest/f)
    print("Installed. Reload Obsidian and enable DevForge Graph in Community Plugins.")
if __name__=="__main__":
    try: main()
    except (OSError,ValueError,EOFError) as e:
        print("Installation stopped:", e,file=sys.stderr);sys.exit(1)
