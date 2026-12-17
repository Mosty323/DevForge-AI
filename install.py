#!/usr/bin/env python3
"""DevForge AI local installer. Run with no arguments to preview; --apply changes the selected PC."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
MANIFEST = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
AGENTS = ("codex", "claude-code")
VERSIONS = MANIFEST["runtime"]
NAME = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")


def invoke(args, *, cwd=None, capture=False):
    """Fixed argv, no shell interpolation. Windows npm launchers are .cmd files."""
    argv = [str(x) for x in args]
    executable = shutil.which(argv[0])
    if not executable:
        raise RuntimeError(f"Program not on PATH: {argv[0]}")
    argv[0] = executable
    if os.name == "nt" and Path(executable).suffix.lower() in (".cmd", ".bat"):
        # Only pass controlled manifest/program arguments to batch launchers.
        if any(re.search(r'[&|<>^%!"\r\n]', v) for v in argv):
            raise RuntimeError("Unsafe character in batch argument")
        argv = [os.environ.get("COMSPEC", "cmd.exe"), "/d", "/s", "/c",
                '"' + subprocess.list2cmdline(argv) + '"']
    print("+", subprocess.list2cmdline([str(x) for x in args]), flush=True)
    return subprocess.run(argv, cwd=cwd, check=True, text=True,
                          capture_output=capture).stdout if capture else subprocess.run(
                              argv, cwd=cwd, check=True).returncode


def version_tuple(text):
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", text)
    if not m:
        raise RuntimeError(f"Unknown version: {text!r}")
    return tuple(map(int, m.groups()))


def locations(home):
    return {"codex": home / ".agents" / "skills",
            "claude-code": home / ".claude" / "skills"}


CODEX_DEFAULTS_HEADING = "## DevForge AI defaults"
CODEX_DEFAULTS = CODEX_DEFAULTS_HEADING + """

- For substantial coding, debugging, testing, code review, design, or Blender work, load the installed devforge-ai skill automatically and follow its relevant workflow.
- When the user asks whether newly installed tools or skills work, include DevForge AI in the check. Report skill discovery, runtime checks, and any unverified components based on what was actually tested in the current session.
- Use DevForge Memory only when the current project is approved by the local DevForge Memory setup (its configured project paths or project roots) and only in its configured Obsidian vault. If no project is approved, do not use DevForge Memory.
"""


def codex_agents_path():
    """Follow Codex's global AGENTS.md discovery precedence."""
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
    override = home / "AGENTS.override.md"
    if override.is_file() and override.read_text(encoding="utf-8-sig").strip():
        return override
    return home / "AGENTS.md"


def install_codex_defaults(path):
    """Append once, retaining the user's existing instructions byte for byte."""
    if path.is_symlink():
        raise RuntimeError(f"Existing symlink not modified: {path}")
    original = path.read_bytes() if path.exists() else b""
    text = original.decode("utf-8-sig")
    if any(line.strip() == CODEX_DEFAULTS_HEADING for line in text.splitlines()):
        print(f"DevForge AI defaults already present: {path}")
        return
    newline = b"\r\n" if b"\r\n" in original else b"\n"
    separator = b"" if not text else (newline if original.endswith(newline) else newline * 2)
    if original.endswith(newline * 2):
        separator = b""
    block = CODEX_DEFAULTS.encode("utf-8").replace(b"\n", newline)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("ab") as out:
        out.write(separator + block)
    print(f"Installed DevForge AI defaults: {path}")


def skill_name(folder):
    text = (folder / "SKILL.md").read_text(encoding="utf-8")
    top = text.split("---", 2)
    if len(top) != 3 or top[0].strip():
        raise RuntimeError(f"Invalid skill frontmatter: {folder}")
    match = re.search(r"^name:\s*['\"]?([a-z0-9-]+)['\"]?\s*$", top[1], re.M)
    if not match or not NAME.fullmatch(match[1]):
        raise RuntimeError(f"Invalid skill name: {folder}")
    return match[1]


def fingerprint(folder):
    h = hashlib.sha256()
    for item in sorted(folder.rglob("*")):
        if item.is_symlink():
            raise RuntimeError(f"Unexpected symlink in skill: {item}")
        if item.is_file() and "__pycache__" not in item.parts and item.suffix != ".pyc":
            h.update(item.relative_to(folder).as_posix().encode() + b"\0")
            h.update(hashlib.sha256(item.read_bytes()).digest())
    return h.hexdigest()


def acquire(source, parent):
    repo, rev = source["repo"], source["revision"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo) or not re.fullmatch(r"[0-9a-f]{40}", rev):
        raise RuntimeError("Invalid source manifest")
    path = parent / repo.replace("/", "_")
    path.mkdir()
    invoke(["git", "init", "-q"], cwd=path)
    invoke(["git", "remote", "add", "origin", f"https://github.com/{repo}.git"], cwd=path)
    invoke(["git", "sparse-checkout", "init", "--cone"], cwd=path)
    invoke(["git", "sparse-checkout", "set", "skills"], cwd=path)
    invoke(["git", "fetch", "--depth", "1", "--filter=blob:none", "origin", rev], cwd=path)
    invoke(["git", "checkout", "--detach", "FETCH_HEAD"], cwd=path)
    actual = invoke(["git", "rev-parse", "HEAD"], cwd=path, capture=True).strip()
    if actual != rev:
        raise RuntimeError(f"Unexpected revision for {repo}")
    found = {f.name: f for f in (path / "skills").iterdir()
             if f.is_dir() and (f / "SKILL.md").is_file()}
    select = source["select"]
    if select == ["*"]:
        selected = sorted(found.values())
    else:
        missing = set(select) - set(found)
        if missing:
            raise RuntimeError(f"Missing upstream skills in {repo}: {sorted(missing)}")
        selected = [found[n] for n in select]
    if not selected:
        raise RuntimeError(f"No skills found in {repo}")
    # Preserve the source license next to each installed skill when available.
    license_file = next((path / n for n in ("LICENSE", "LICENSE.md", "LICENSE.txt")
                         if (path / n).is_file()), None)
    if license_file:
        for folder in selected:
            notice = folder / "UPSTREAM-LICENSE.txt"
            if not notice.exists():
                shutil.copyfile(license_file, notice)
    return selected


def materialize(sources, targets):
    """Plan all conflicts first; never overwrite existing user skills."""
    desired = {}
    for folder in sources:
        name = skill_name(folder)
        if name in desired:
            raise RuntimeError(f"Duplicate skill name: {name}")
        desired[name] = (folder, fingerprint(folder))
    todo = []
    for target in targets:
        for name, (folder, sha) in desired.items():
            dest = target / name
            if dest.is_symlink():
                raise RuntimeError(f"Existing symlink not modified: {dest}")
            if dest.exists():
                if not dest.is_dir() or fingerprint(dest) != sha:
                    raise RuntimeError(f"Existing skill differs; move or back it up manually: {dest}")
                continue
            todo.append((folder, dest))
    made = []
    try:
        for folder, dest in todo:
            dest.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(prefix=".devforge-", dir=dest.parent) as temp:
                staging = Path(temp) / "skill"
                shutil.copytree(folder, staging)
                if dest.exists() or dest.is_symlink():
                    raise RuntimeError(f"Destination unexpectedly appeared: {dest}")
                staging.rename(dest)
                made.append(dest)
    except Exception:
        for dest in reversed(made):
            shutil.rmtree(dest)
        raise
    print(f"Installed {len(made)} new skill folders; {len(desired)} skills per selected agent.")
    return len(desired)


def doctor(agents, *, runtime=True):
    missing = []
    for cmd in ("git", "node", "npm"):
        available = shutil.which(cmd)
        print(f"{cmd}: {available or 'missing'}")
        if not available:
            missing.append(cmd)
    if shutil.which("node"):
        version = version_tuple(invoke(["node", "--version"], capture=True))
        if version < (24, 15, 0):
            missing.append("Node >= 24.15")
    for agent in agents:
        cmd = "claude" if agent == "claude-code" else "codex"
        print(f"{agent}: {shutil.which(cmd) or 'not installed'}")
        if not shutil.which(cmd):
            missing.append(cmd)
    blender = os.environ.get("BLENDER_EXE") or shutil.which("blender")
    if blender:
        v = invoke([blender, "--version"], capture=True)
        print(v.splitlines()[0])
        if version_tuple(v) < (5, 2, 0):
            print("Blender 5.2+ recommended for original Blender tools.")
    else:
        print("Blender missing or not on PATH. Set BLENDER_EXE to its executable or install Blender 5.2+.")
    if runtime:
        for cmd in VERSIONS:
            print(f"{cmd}: {shutil.which(cmd) or 'not installed'}")
    return missing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agents", choices=("both", *AGENTS), default="both")
    parser.add_argument("--apply", action="store_true", help="Download and install after explicit confirmation")
    parser.add_argument("--yes", action="store_true", help="Skip DevForge confirmation only; Context Mode still asks")
    parser.add_argument("--skills-only", action="store_true", help="Install skill folders only, without npm tools or hooks")
    parser.add_argument("--doctor", action="store_true", help="Check programs only; do not install")
    args = parser.parse_args()
    agents = AGENTS if args.agents == "both" else (args.agents,)
    targets = [locations(Path.home())[a] for a in agents]
    print("DevForge AI 1.0 |", ", ".join(agents))
    print("Skill directories:", *targets, sep="\n  ")
    if "codex" in agents:
        print("Codex global instructions:", codex_agents_path())
    print("Pinned source repositories:", *[s["repo"] + "@" + s["revision"][:8] for s in MANIFEST["sources"]], sep="\n  ")
    if not args.skills_only:
        print("Global npm tools:", ", ".join(f"{n}@{v}" for n, v in VERSIONS.items()))
        print("Agent Browser downloads Chrome for Testing. Context Mode will preview and set up hooks/MCP for selected agents.")
    if args.doctor or not args.apply:
        doctor(agents, runtime=not args.skills_only)
        print("No changes made. Run with --apply to install.")
        return 0
    if not args.yes:
        if input("Apply the listed installation and configuration changes? [y/N] ").strip().lower() not in ("y", "yes"):
            print("No changes made.")
            return 0
    if not shutil.which("git"):
        raise RuntimeError("Install Git first: https://git-scm.com/downloads")
    if not args.skills_only:
        missing = doctor(agents, runtime=False)
        if missing:
            raise RuntimeError("Install these prerequisites first: " + ", ".join(missing))
    with tempfile.TemporaryDirectory(prefix="devforge-sources-") as work:
        sources = [ROOT / "skills" / "devforge-ai"]
        for source in MANIFEST["sources"]:
            sources.extend(acquire(source, Path(work)))
        materialize(sources, targets)
        if "codex" in agents:
            install_codex_defaults(codex_agents_path())
    if not args.skills_only:
        # Official published npm packages. No permission relaxation or sudo.
        invoke(["npm", "install", "-g", *[f"{name}@{v}" for name, v in VERSIONS.items()]])
        invoke(["agent-browser", "install"])
        selected = ",".join(agents)
        invoke(["context-mode", "setup", "--agents", selected, "--dry-run"])
        invoke(["context-mode", "setup", "--agents", selected])
        invoke(["context-mode", "doctor", "--agents", selected])
    print("Completed requested installation. Reopen the selected agents and run their diagnostics.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, subprocess.CalledProcessError, OSError, EOFError) as e:
        print(f"DevForge stopped: {e}\nPreviously completed steps may remain; review the output.", file=sys.stderr)
        sys.exit(1)
