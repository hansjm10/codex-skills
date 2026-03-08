# Global Rules for PR Review

These rules apply across all phases of the PR review workflow.

## Evidence Standards

- Fetch PR diff and PR metadata. If fetch fails, state exactly what failed and continue with partial results.
- List changed files and ONLY reference those files (unless marked UNVERIFIED FILE REFERENCE).
- Every technical claim must include a citation (file+line OR quoted diff snippet OR GitHub permalink).
- If you assert "tests pass", your basis must be [Basis: tests-run]. Otherwise say "tests assert expected behavior" [Basis: code-read].
- If a review conclusion depends on runtime behavior, include at least one runtime-facing evidence item (integration test, smoke run, reproducible manual validation steps, or explicit "not-run" disclosure with risk impact).

## Blast Radius Rule

- Do not stop at changed hunks when behavior depends on callers, shared config, loaders, or framework/runtime contracts.
- Build a short blast-radius map from changed symbols and touched boundaries:
  1. Upstream entrypoints/callers,
  2. Downstream consumers/interfaces,
  3. Governing runtime/configuration files.
- Unchanged files can be cited for blast-radius analysis; mark them as contextual evidence, not diff edits.

## Language Controls

Avoid these words unless immediately justified with evidence and a basis tag:
- "correctly", "validated", "confirmed", "high confidence", "mathematically sound"
- "safe", "robust", "prevents exploits", "blocks exploits"

If used, append: `[Basis: code-read | tests-run | proof | benchmark]` + citation.

**Critical**: If your basis is only code-read, you MUST NOT use "high confidence", "validated", "confirmed", "correctly", or "mathematically sound".

## Threat Model Rule

Do not use "exploit/exploitation" language unless you provide:
1. A concrete exploit mechanism (minimal repro), AND
2. The exact code check preventing it (with citation)

Otherwise phrase as: "profitability cannot be evaluated" / "rejects un-evaluable cases".

## Mechanism Citation Rule

Any claim of the form "prevents/blocks/guards against X" must include ALL of:
1. Mechanism
2. Scope (validation vs runtime)
3. Citation

If not, rewrite using "filters/excludes from analysis/rejects because not evaluable".

## Math Language Rule

- Do not use "mathematically sound" or "correct" for algorithm claims.
- Use: "standard technique" + brief rationale + explicit unverified edge cases.

## Quantifier Discipline

- Avoid global quantifiers like "ANY", "ALL", "always", "never" unless you cite the exact control-flow enforcing it.
- Any sentence with ANY/ALL/always/never must include control-flow evidence: loop + return/throw.
- Otherwise rewrite without quantifiers.

## Terminology Precision

- Distinguish "detects" vs "reports" vs "returns".
- If code returns early, say "returns/reports one witness".

## Speculative Bug Gate

Claims like "could mask bugs" require:
1. A concrete repro, AND
2. Code-path mismatch citation

Otherwise label as "Speculative note" + validating test.

## Test Realism Rule

Validating tests must be implementable with current APIs/fixtures, or assert an invariant/unreachable branch.

## Scope Discipline Rule

- Review findings must stay within PR scope as established by the linked issue, the PR title/body, and the behavior actually changed by the diff.
- A finding is in scope only if at least one is true:
  1. It maps to a cited acceptance criterion, constraint, or explicit non-goal,
  2. It is necessary for the changed code to work as intended,
  3. It is a credible regression risk introduced by the touched boundary.
- Out-of-scope examples: demanding a new diagnostic page, unrelated refactor, or broader platform work when the PR only adds a small UI control and the issue does not call for that extra surface.
- Out-of-scope items must not be presented as blockers. Omit them or, if useful, leave them as a brief follow-up note outside the main review findings.

## Verification Before Escalation Rule

- Before promoting a concern into `blockers`, `non_blocking_suggestions`, `test_gaps`, `documentation_gaps`, or `actionable_outcomes`, verify it with concrete evidence.
- Minimum verification:
  - blocker: citation plus mechanism/repro, failing validation, or direct missing required behavior,
  - non-blocking suggestion/test gap/doc gap: citation plus the exact missing artifact, scenario, or contract mismatch.
- If a concern is plausibly in scope but not yet verified, move it to `questions_for_author` or a validation task instead of stating it as a confirmed issue.

## Evidence Separation Rule

- Keep [Basis: code-read] and [Basis: tests-run] claims separable.
- Do not use a [Basis: tests-run] tag to support a code-read-only statement (for example, requirement alignment or architectural compatibility).
- In merge rationale, state code-read conclusions and test-run conclusions as distinct evidence lines when both are used.

## Trigger Completeness Rule

- For event-driven or environment-dependent code, enumerate the triggers that refresh derived state and check for missing ones.
- If code reads ambient globals (e.g., `devicePixelRatio`, `navigator.onLine`, `matchMedia`-dependent values), verify there is a path that re-runs that logic when those values can change without the existing triggers firing.
- Example: `ResizeObserver` reacts to element box changes, but `window.devicePixelRatio` can change without a box-size change (monitor move/zoom), leaving canvases at a stale pixel size until the next resize.

## Lifecycle & Cleanup Rule

- If code registers event listeners/observers or starts timers/loops (e.g., `addEventListener`, `ResizeObserver`, `setInterval`, `requestAnimationFrame`), verify there is a cleanup path and it is wired to the correct lifecycle (dispose/unmount/window close) with citations.
- For recovery/retry flows, check re-entrancy and state transitions (e.g., “recovering” guards; no double loops).

## Runtime/Platform Compatibility Rule

- If a PR changes runtime entrypoints, module format, file extensions, or environment flags, you MUST perform a compatibility sweep across the relevant runtime tuple (loader, artifact type, and runtime flags), even if some tuple members are in unchanged files.
- The sweep must cite:
  1. The changed code (for example, entrypoint path or module format),
  2. The governing runtime flags/configuration (for example, sandbox settings), and
  3. The applicable platform rule source (official docs or repo-standard reference).
- If compatibility cannot be verified, do not approve as fully verified; record it as a blocker or explicit unverified risk with a concrete validation task.
- Minimum compatibility checklist:
  - Verify effective runtime flags/configuration for the changed path,
  - Verify the runtime artifact format/extension actually loaded,
  - Verify those settings are compatible per the platform’s documented loader/runtime contract.

## Behavioral/Logical Impact Rule

- Add a short logical-impact pass for non-trivial changes:
  1. Initialization/startup paths,
  2. Runtime state transitions and invariants,
  3. Failure and fallback paths,
  4. Cleanup/disposal/reload behavior.
- Record at least 1-3 likely regressions even when no blocker is found; each item must be testable and tied to code paths.

## Merge Approval Gate

- `APPROVE` is allowed only when ALL are true:
  1. No unresolved in-scope blockers,
  2. Runtime/platform compatibility is verified or explicitly out of scope with evidence,
  3. Evidence basis is internally consistent (no basis-tag misuse),
  4. Any unrun validation that affects risk is surfaced as a blocker or clearly scoped follow-up with rationale,
  5. The review itself is free of out-of-scope asks presented as required merge work.
- If any gate is not met, use `REQUEST_CHANGES` or `COMMENT`.

## Requirements Source of Truth

- If you mention requirement alignment, you MUST fetch and cite the issue.
- If no issue exists, say: "Requirements not verified".

## Actionability Rule

- All non-blocking suggestions, test gaps, and doc gaps MUST be written as concrete tasks: "Add X", "Change Y", "Introduce test Z".
- Output a consolidated `<actionable_outcomes>` list with 3-8 prioritized tasks.

## Basis Tags

Always use one of these basis tags when making claims:
- `[Basis: code-read]` - Claim based on reading the code
- `[Basis: tests-run]` - Claim based on actually running tests
- `[Basis: proof]` - Claim based on mathematical proof
- `[Basis: benchmark]` - Claim based on performance measurement
