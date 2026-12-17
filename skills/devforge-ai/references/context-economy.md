# Context economy
Goal: spend fewer tokens on irrelevant material without sacrificing correctness.

## Optional Context Mode MCP
When the host exposes Context Mode tools, apply [the integration workflow](context-mode.md). Never simulate tool availability or claim the plugin is installed just because this reference is present. If unavailable, use the selective loading below.

## Selective loading
- Start with a file listing or symbol search scoped to the task. Exclude dependency/cache/build directories and large generated or binary content.
- Read file ranges around matches; expand only when understanding requires it. Follow the call chain rather than loading unrelated files. Reuse earlier facts unless there is evidence of change.
- Prefer concise command outputs: counts, filenames, representative errors, and targeted diff hunks. For long logs save full output locally when allowed, then show bounded excerpts (head/tail or matching error context). Preserve exit codes; never treat truncated output as success.
- Avoid repeating complete source files in replies when a patch or path is sufficient. Batch related operations where supported; don't spawn agents or repeatedly invoke tools solely to appear thorough.
- Choose relevant modules and tools on demand; don't load full reference trees or broad external documentation without a reason.

## Long sessions and handoff
When nearing context limits or switching tasks, create a concise project-local handoff only if useful and allowed. Suggested structure (roughly 200–500 words, expand if essential):
- Goal + acceptance criteria
- Constraints and decisions (including user preferences)
- Relevant files/symbols and current changes
- Commands/tests and observed outcomes
- Outstanding failures, unknowns, and next action
Do not include secrets, large logs, raw chat transcripts or unrelated personal data. Keep evidence paths and exact key errors; do not fabricate conclusions. Update stale summaries instead of accumulating duplicates. If the host supports context compaction, use documented controls only when available and appropriate, and preserve the original requirements and unfinished work. Never claim to change the model's real context window, billing, token accounting or hidden prompts. This workflow reduces avoidable input/output; savings depend on task and host.

## Quality guard
Do not skip safety checks, permission checks, necessary documentation, tests, or material caveats to save tokens. If a smaller context causes ambiguity or a failed attempt, read more relevant evidence. Explain limitations honestly. Answer in the user's preferred language and default to concise, actionable outputs.
