# Systematic debugging
- Record expected vs actual behavior, environment, minimal reproduction and exact error.
- Reproduce before guessing. Read the closest relevant stack frame and trace inputs across boundaries; inspect recent diffs and config.
- Form a falsifiable hypothesis; test one variable at a time. If multiple attempts fail, reassess assumptions rather than stack patches.
- Fix the root cause with the smallest coherent change; add a regression test when feasible.
- Run the reproduction and relevant broader tests. Preserve exact failure evidence if unresolved; don't silently suppress errors.
