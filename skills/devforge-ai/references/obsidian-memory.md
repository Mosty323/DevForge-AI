# Obsidian memory

DevForge Memory is a local hook that works by itself in approved projects. When it is active, the session contains a "DevForge Memory (Obsidian) is enabled" message. Without that message, do not claim that anything was saved.

## Automatic part
- Session start and compaction: project page, latest handoff and note titles are loaded.
- Each prompt: only notes that match it and were not shown yet.
- End of a turn: the hook saves every fenced `devforge-memory` JSON block of your reply.

## Writing a good note
- One fact, decision, fix or handoff per note. State the result, the evidence and the next step.
- `decision`: what was chosen and why. `bug`: symptom, cause, verified fix. `knowledge`: a reusable fact, command or pitfall. `status`: where the work stands.
- Write in the user's language, with a specific title: "Hook needs exec form on Windows", not "Bug fixed".
- When a decision, bug or knowledge note is outdated, reuse its exact title. The hook puts the new text first and keeps the earlier version below.
- Tags, properties, links to related notes and the index in `Project.md` are added by the hook. Do not write them yourself.
- Never store credentials, personal data, transcripts or source code.

## On request
Run these from inside the project folder. Use `py -3` or `python3` when `python` is missing.

```sh
python ~/.devforge-ai/memory/devforge_memory.py recall "login cache"
python ~/.devforge-ai/memory/devforge_memory.py remember --category knowledge --title "Title" --text "Text"
python ~/.devforge-ai/memory/devforge_memory.py status
```

"Current coding project has not been approved" means the user has to add the folder with `setup --project <path> --apply`. Ask first; do not add folders on your own.
