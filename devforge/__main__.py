"""DevForge AI: skills, tools and Obsidian memory for Codex and Claude Code."""
import argparse
import subprocess
import sys

import installer
import memory


def guided():
    """Double-click or no arguments: the whole setup, every part asks before it changes anything."""
    failed = False
    for title, step in (("1/2 Skills and tools", ["setup", "--apply"]),
                        ("2/2 Obsidian memory", ["memory", "setup", "--apply"])):
        print(f"\n=== {title} ===")
        failed |= run(step) != 0
    print("\nDone." if not failed else "\nNot everything was set up; see the messages above.")
    return int(failed)


def main(argv):
    if not argv:
        return guided()
    if argv[0] == "memory":
        memory.main(argv[1:])
        return 0
    parser = argparse.ArgumentParser(prog="devforge", description=__doc__ + " Without arguments: guided setup.")
    parser.add_argument("--version", action="version", version=installer.VERSION)
    sub = parser.add_subparsers(dest="action", required=True)
    p = sub.add_parser("setup", help="Install or update skills and tools; preview without --apply")
    p.add_argument("--agents", choices=("auto", "both", *installer.AGENTS), default="auto",
                   help="auto selects the agents found on this PC")
    p.add_argument("--skills-only", action="store_true", help="Skill folders only, no npm tools or hooks")
    p.add_argument("--apply", action="store_true", help="Make the changes")
    p.add_argument("--yes", action="store_true", help="Skip the DevForge question; Context Mode still asks")
    p = sub.add_parser("remove", help="Delete the installed skills and memory hooks; notes and changed skills stay")
    p.add_argument("--apply", action="store_true", help="Make the changes")
    p.add_argument("--yes", action="store_true", help="Do not ask")
    sub.add_parser("check", help="Show programs, versions and memory state; changes nothing")
    sub.add_parser("memory", help="Obsidian memory: setup, status, recall, remember, remove")
    args = parser.parse_args(argv)
    if args.action == "setup":
        installer.setup(args)
    elif args.action == "remove":
        if installer.remove(args):
            memory.main(["remove"] + ["--apply"] * args.apply)
    else:
        missing = installer.check(installer.detected_agents())
        print("Missing for a full setup:", ", ".join(missing) or "nothing")
        print()
        memory.main(["status"])
    return 0


def run(argv):
    try:
        return main(argv)
    except (RuntimeError, ValueError, OSError, EOFError, subprocess.CalledProcessError) as exc:
        print(f"DevForge stopped: {exc}\nCompleted steps remain; review the output.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
