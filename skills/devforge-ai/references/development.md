# Development

## Clarify an idea
Clarify the goal, success criteria, non-goals and hard constraints. Ask only questions whose answer changes the solution; otherwise state the assumption and proceed. When it helps, compare two or three approaches by complexity, maintainability, UX and risk, and recommend one. Turn the result into testable acceptance criteria. Skip this for obvious small tasks.

## Plan a multi-step change
Inspect conventions, entry points, dependencies and affected interfaces first. List deliverables, acceptance criteria, risks and small verifiable steps, with dependencies before their consumers. Include migration and rollback only when they apply. No speculative rewrites or unrelated refactors. Update the plan when the evidence changes.

## Test first
When a suitable test harness exists, write a focused test of the public behavior that fails for the intended reason, make the minimal correct change, run it again, and refactor only with green tests. Cover important boundary and failure cases. Do not add a heavy harness for a small fix. If tests cannot run, say so instead of marking them passed.

## Debug
- Record expected and actual behavior, environment, minimal reproduction and the exact error.
- Reproduce before guessing. Read the closest relevant stack frame, trace inputs across boundaries, and check recent diffs and config.
- Form a falsifiable hypothesis and test one variable at a time. After several failed attempts, question the assumptions instead of stacking patches.
- Fix the root cause with the smallest coherent change and add a regression test when feasible.
- Rerun the reproduction and the relevant broader tests. Never silently suppress an error; keep the evidence if it stays unresolved.

## Review changes
Review against the requested behavior and the actual diff. Correctness, data loss, authorization, error handling, concurrency, compatibility and regressions come before style. Inspect the call sites of high-risk changes. Lead with findings: severity, file and line, concrete failure scenario, fix. Do not invent issues, and separate observed defects from risks.
