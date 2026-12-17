---
name: devforge-ai
description: Modular software and creative development workflows for coding, app design, architecture, debugging, tests, code review, browser QA, React, Blender 3D modeling, animation, rendering and export, skill discovery, and token/context optimization with optional Context Mode MCP. Use for explicit DevForge AI or former AI Dev Power Pack requests, substantial coding or design work, Blender tasks, or requests to save tokens, reduce context, or hand off long sessions.
---

# DevForge AI

Start with the user's deliverable and constraints. Use the smallest relevant workflow; do not activate every module by default. Existing project conventions, user instructions, permissions and safety constraints take precedence. For simple questions, respond directly.

## Context budget (always apply when activated)
- Inspect targeted files, symbols and errors; avoid dumping whole repositories, generated assets, dependency folders or conversation transcripts.
- Prefer narrow searches, bounded excerpts and focused diffs. Expand evidence when needed for correctness; never omit crucial requirements, security constraints or test failures.
- Use only the modules below that materially improve the task. Avoid repeating instructions in plans or status updates.
- For long sessions, large logs, handoffs or explicit token-saving requests, read [context economy](references/context-economy.md). When Context Mode MCP tools are actually available, use [Context Mode integration](references/context-mode.md) for heavy permitted reads, indexed search, and compact analysis; otherwise keep the built-in context workflow.

## Module selector

| Task | Read |
|---|---|
| Distinctive interface, visual polish | [Frontend design](references/frontend-design.md) |
| Unexpected failures, regression, crashes | [Systematic debugging](references/debugging.md) |
| Ambiguous idea, product choices | [Brainstorming](references/brainstorming.md) |
| Multi-step feature, migration, architecture | [Implementation planning](references/planning.md) |
| Review changes, quality gates | [Code review](references/code-review.md) |
| UI interaction, screenshots, end-to-end QA | [Browser QA](references/browser-qa.md) |
| React/Next.js performance and structure | [React engineering](references/react.md) |
| Behavior change, regression tests | [Test-driven development](references/tdd.md) |
| UX, accessibility, responsive quality | [Web UX audit](references/web-ux.md) |
| Discover or evaluate external skills | [Skill discovery](references/skill-discovery.md) |
| Blender specialist workflows or EL4CTEO Blender Skills | [Blender Skills integration](references/blender-upstream.md) |
| Blender meshes, modifiers, geometry, materials | [Blender modeling](references/blender-modeling.md) |
| Blender scene, camera, lighting, animation, renders, exports | [Blender production](references/blender-production.md) |
| Long tasks, token limits, context pressure | [Context economy](references/context-economy.md) |
| Context Mode MCP, indexed tool output, session recovery | [Context Mode integration](references/context-mode.md) |

For Blender tasks, first consult the Blender Skills integration for version checks and specialist routing; use the built-in modeling and production modules as fallback and for quick tasks. The installed original 28 specialists load only on demand.

Combine only relevant modules (e.g. frontend + web UX + browser QA, or Blender modeling + production). Use native tools already available; inspect and obtain authorization before installing new integrations. Do not equate instructions with installed programs or plugins.

## Delivery gate
Validate the actual output with the most relevant available test, render, or review. Distinguish observed results from assumptions and unverified checks. Preserve user work and report changed files, limitations, and next steps concisely.
