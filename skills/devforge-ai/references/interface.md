# Interface

## Design
1. Establish audience, primary task, brand constraints and target devices. Use the existing design system when there is one; otherwise choose one coherent visual direction.
2. Settle layout hierarchy and interaction states before polishing. Choose type, grid, spacing, colors and imagery intentionally; avoid generic hero copy, gratuitous gradients and repeated cards.
3. Build real functionality first: responsive navigation, empty, loading, error and success states, keyboard behavior, meaningful copy.
4. Use licensed or user-owned assets and do not clone proprietary UI. Inspect desktop and mobile renders and fix spacing, clipping, typography and hierarchy.

## UX and accessibility
Check hierarchy, contrast, keyboard focus, semantics, labels, accessible names, form errors, target sizes, motion preferences, text resizing, long labels and narrow screens. Prefer native elements and avoid dark patterns. Automated checks are supporting evidence, not proof; go through the core flows by hand. Rank issues by user impact.

## React and Next.js
Follow the installed framework version and the existing patterns. Prefer server-side work where supported and keep client boundaries small. Avoid effect-driven duplicate state, unstable keys, fetch waterfalls and oversized imports. Make async errors and loading states explicit. Profile before adding memoization. Validate with the project's lint, typecheck, tests and build, and check the official docs for version-sensitive APIs.

## Browser QA
Use the browser automation that is actually available (the agent's own browser, Playwright or agent-browser). Start the dev server with the documented command and use test data and a disposable profile. Check the primary flows, breakpoints, keyboard navigation, error, empty and loading states, and console and network errors. Use semantic locators and specific assertions, not fixed sleeps. No real transactions, account changes or external submissions without explicit permission. Report browser, viewport, scenarios and pass or fail evidence.
