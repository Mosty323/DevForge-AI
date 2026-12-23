---
name: devforge-ai
description: Modular software and creative development workflows for coding, app design, architecture, debugging, tests, code review, browser QA, React, Blender 3D modeling, animation, rendering and export, Unity projects, skill discovery, and token/context optimization with optional Context Mode MCP. Use for explicit DevForge AI or former AI Dev Power Pack requests, substantial coding or design work, Blender tasks, requests to save tokens, reduce context, or hand off long sessions, and requests to remember something or look it up in the project's Obsidian notes.
---

# DevForge AI

Start with the user's deliverable and constraints and use the smallest workflow that fits. Answer simple questions directly. User instructions, project conventions, permissions and safety rules take precedence.

## Choose the workflow

Load the installed specialist skill when there is one. Read the reference only when it is missing, never both.

| Task | Specialist skill | Reference |
|---|---|---|
| Unclear idea, product choices | `brainstorming` | [Development](references/development.md) |
| Multi-step feature, migration, architecture | `writing-plans` | [Development](references/development.md) |
| Behavior change, regression tests | `test-driven-development` | [Development](references/development.md) |
| Failure, regression, crash | `systematic-debugging` | [Development](references/development.md) |
| Review of changes | `requesting-code-review` | [Development](references/development.md) |
| New or reworked interface | `frontend-design` | [Interface](references/interface.md) |
| UX, accessibility, responsive quality | `web-design-guidelines` | [Interface](references/interface.md) |
| React or Next.js | `vercel-react-best-practices` | [Interface](references/interface.md) |
| Browser interaction, screenshots, end-to-end checks | `agent-browser` | [Interface](references/interface.md) |
| Blender modeling, animation, rendering, export | `blender-core`, then one `blender-*` | [Blender](references/blender.md) |
| Unity code, builds, tests, screenshots | `unity-development` | none |
| Find or evaluate a skill | `find-skills` | [Skill discovery](references/skill-discovery.md) |
| Remember, look up or correct project knowledge | none | [Obsidian memory](references/obsidian-memory.md) |
| Long session, large logs, token limits, handoff | none | [Context](references/context.md) |

Combine only what the task needs, for example interface design plus browser checks. A skill or reference that mentions a program does not mean the program is installed: check first, and ask before installing anything.

## Work in the host agent
- Use the agent's own tools, plan mode, task list and subagent policy. Do not add a second plan or progress list next to them.
- Claude Code: prefer Read, Grep, Glob and Edit over shell equivalents and run independent lookups in parallel. Project rules live in `CLAUDE.md`. Codex: project rules live in `AGENTS.md`.
- Search narrowly and read bounded excerpts instead of whole repositories, generated files or dependency folders. Read more when correctness needs it.

## Before you finish
Check the actual result with the most relevant test, render or review. Separate what you observed from what you assume. Preserve the user's work and report changed files, limits and next steps briefly.
