"""Installs the pinned skills and tools, and removes them again."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
VERSION = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))["version"]
MANIFEST = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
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
        # One string: with a list, subprocess would escape the outer quotes and cmd.exe rejects that.
        argv = f'"{os.environ.get("COMSPEC", "cmd.exe")}" /d /s /c "{subprocess.list2cmdline(argv)}"'
    print("+", subprocess.list2cmdline([str(x) for x in args]), flush=True)
    return subprocess.run(argv, cwd=cwd, check=True, stdout=subprocess.PIPE if capture else None,
                          encoding="utf-8", errors="replace").stdout


def confirm(question):
    if input(question + " [y/N] ").strip().lower() in ("y", "yes", "j", "ja"):
        return True
    print("No changes made.")
    return False


def record_path():
    return Path.home() / ".devforge-ai" / "skills.json"


def version_tuple(text):
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", text)
    if not m:
        raise RuntimeError(f"Unknown version: {text!r}")
    return tuple(map(int, m.groups()))


def locations(home):
    return {"codex": home / ".agents" / "skills",
            "claude-code": Path(os.environ.get("CLAUDE_CONFIG_DIR") or home / ".claude") / "skills"}


def detected_agents():
    found = tuple(a for a, program in zip(AGENTS, ("codex", "claude")) if shutil.which(program))
    return found or AGENTS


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
            # Git may check out CRLF on Windows; that is not a changed skill.
            h.update(hashlib.sha256(item.read_bytes().replace(b"\r\n", b"\n")).digest())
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


def materialize(sources, targets, record):
    """Install skills, update untouched ones from an earlier run, and never overwrite user changes."""
    desired = {}
    for folder in sources:
        name = skill_name(folder)
        if name in desired:
            raise RuntimeError(f"Duplicate skill name: {name}")
        desired[name] = (folder, fingerprint(folder))
    installed = json.loads(record.read_text(encoding="utf-8")) if record.exists() else {}
    todo, kept = [], []
    for target in targets:
        for name, (folder, sha) in desired.items():
            dest = target / name
            if dest.is_symlink() or dest.exists():
                current = fingerprint(dest) if dest.is_dir() and not dest.is_symlink() else None
                if current == sha:
                    installed[str(dest)] = sha
                    continue
                if current is None or installed.get(str(dest)) != current:
                    kept.append(dest)
                    continue
            todo.append((folder, dest, sha))
    made = []
    try:
        for folder, dest, sha in todo:
            dest.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(prefix=".devforge-", dir=dest.parent) as temp:
                staging, previous = Path(temp) / "skill", Path(temp) / "previous"
                shutil.copytree(folder, staging)
                if dest.exists():
                    dest.rename(previous)
                try:
                    staging.rename(dest)
                except OSError:
                    if previous.exists():
                        previous.rename(dest)
                    raise
            installed[str(dest)] = sha
            made.append(dest)
    finally:
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(json.dumps(installed, indent=2) + "\n", encoding="utf-8")
    print(f"Installed or updated {len(made)} skill folders; {len(desired)} skills per selected agent.")
    if kept:
        print("Kept your own versions (move them away and run again to replace them):", *kept, sep="\n  ")
    return len(desired)


def context_mode_agents(agents):
    """Leave out Claude Code when Context Mode already runs there as a plugin; twice means duplicate hooks."""
    settings = locations(Path.home())["claude-code"].parent / "settings.json"
    try:
        plugins = json.loads(settings.read_text(encoding="utf-8-sig")).get("enabledPlugins", {})
    except (OSError, ValueError, AttributeError):
        plugins = {}
    active = any(name.startswith("context-mode@") and on for name, on in plugins.items())
    return [a for a in agents if not (a == "claude-code" and active)]


def check(agents):
    """Print the programs found on this PC and return what a full setup still needs."""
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
    for cmd in VERSIONS:
        print(f"{cmd}: {shutil.which(cmd) or 'not installed yet'}")
    return missing


def setup(args):
    agents = {"auto": detected_agents(), "both": AGENTS}.get(args.agents) or (args.agents,)
    targets = [locations(Path.home())[a] for a in agents]
    print(f"DevForge AI {VERSION} |", ", ".join(agents))
    print("Skill directories:", *targets, sep="\n  ")
    print("Pinned source repositories:", *[s["repo"] + "@" + s["revision"][:8] for s in MANIFEST["sources"]], sep="\n  ")
    if not args.skills_only:
        print("Global npm tools:", ", ".join(f"{n}@{v}" for n, v in VERSIONS.items()))
        print("Agent Browser downloads Chrome for Testing. Context Mode will preview and set up hooks/MCP for selected agents.")
    if not args.apply:
        print("Preview only. Add --apply to install.")
        return
    if not args.yes and not confirm("Install the listed third-party tools and skills?"):
        return
    if not shutil.which("git"):
        raise RuntimeError("Install Git first: https://git-scm.com/downloads")
    if not args.skills_only:
        missing = check(agents)
        if missing:
            raise RuntimeError("Install these prerequisites first: " + ", ".join(missing))
    with tempfile.TemporaryDirectory(prefix="devforge-sources-") as work, ThreadPoolExecutor() as pool:
        sources = sorted((ROOT / "skills").iterdir())
        for found in pool.map(lambda source: acquire(source, Path(work)), MANIFEST["sources"]):
            sources.extend(found)
        materialize(sources, targets, record_path())
    if not args.skills_only:
        # Official published npm packages. No permission relaxation or sudo.
        invoke(["npm", "install", "-g", *[f"{name}@{v}" for name, v in VERSIONS.items()]])
        invoke(["agent-browser", "install"])
        selected = ",".join(context_mode_agents(agents))
        if selected != ",".join(agents):
            print("Context Mode already runs as a Claude Code plugin; its setup is skipped there.")
        if selected:
            invoke(["context-mode", "setup", "--agents", selected, "--dry-run"])
            invoke(["context-mode", "setup", "--agents", selected])
            invoke(["context-mode", "doctor", "--agents", selected])
    print("Skills installed. Reopen the selected agents.")


def remove(args):
    """Delete only skill folders this installer created and nobody changed since; False if the user declines."""
    record = record_path()
    installed = json.loads(record.read_text(encoding="utf-8")) if record.exists() else {}
    ours, kept = [], []
    for name, sha in installed.items():
        folder = Path(name)
        if folder.is_dir() and not folder.is_symlink() and folder.parent.name == "skills":
            (ours if fingerprint(folder) == sha else kept).append(folder)
    print("Skill folders to delete:", *(ours or ["none"]), sep="\n  ")
    if kept:
        print("Changed by you, will be kept:", *kept, sep="\n  ")
    if not args.apply:
        print("Preview only. Add --apply to remove.")
        return True
    if not args.yes and not confirm("Delete these skill folders and the memory hooks?"):
        return False
    for folder in ours:
        shutil.rmtree(folder)
    record.unlink(missing_ok=True)
    print("Skills removed. The npm tools stay: npm uninstall -g", *VERSIONS)
    return True
