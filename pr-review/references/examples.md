# Examples and Rubric

## Language Examples

### Tests-pass discipline

**Bad**: "All tests pass, so this is confirmed correct."

**Good**: "Tests assert expected behavior (cite specific test files/lines). Do not claim tests ran unless [Basis: tests-run]. [Basis: code-read]"

---

### Threat model gate

**Bad**: "This prevents exploits by blocking bad inputs."

**Good**: "Avoid exploit language unless you provide a concrete minimal repro and the exact preventing check with citation. Otherwise: 'rejects un-evaluable cases' / 'filters inputs' with citations. [Basis: code-read]"

---

### Quantifier enforcement

**Bad**: "It always rejects invalid configs."

**Good**: "If using 'always/never/ANY/ALL', include Control-flow evidence: loop/condition + return/throw location. Otherwise rewrite without quantifiers. [Basis: code-read]"

---

### Terminology precision

**Bad**: "Detects at most one issue."

**Good**: "Use precise terms: 'returns one witness', 'reports first violation', or 'does not enumerate all occurrences' with citations. [Basis: code-read]"

---

### Speculative bug gate

**Bad**: "This could mask bugs; we should fix it."

**Good**: "If you claim 'could mask bugs', provide a concrete repro and the mismatching code path with citations. Otherwise label as 'Speculative note' and propose a reachable validating test. [Basis: code-read]"

---

### Requirements alignment guard

**Bad**: "Aligns with issue requirements."

**Good**: "Only claim alignment if you fetched the issue and list numbered acceptance criteria with citations, then map criteria (1..N) to code/tests/docs. Otherwise: 'Requirements not verified.' [Basis: code-read]"

---

### Actionable outcomes formatting

**Bad**: "Add more tests for edge cases."

**Good**:
```xml
<actionable_outcomes>
  <task priority="P1" effort="S">
    <title>Add boundary test for threshold behavior</title>
    <why>Prevents regression around comparison threshold.</why>
    <files>- path/to/fixture - path/to/test</files>
    <change>Add fixture X and assert expected success/failure.</change>
  </task>
</actionable_outcomes>
```

---

### Key design decisions bullet

**Bad**: "Key design decisions: looks good."

**Good**: "Key design decisions must explicitly list: thresholds/constants and where applied; early returns; scope restrictions; silent exclusion vs explicit rejection; witness vs enumeration behavior; important triggers/lifecycle hooks (and what they don't cover) - each with citations. [Basis: code-read]"

---

### Trigger completeness (event-driven state)

**Bad**: "Resize handling is implemented via `ResizeObserver`, so canvas sizing is covered."

**Good**: "If canvas pixel size depends on `devicePixelRatio`, `ResizeObserver` alone may miss DPR-only changes (monitor move/zoom) when the CSS box size doesn't change. Call this out and propose a concrete trigger (e.g., `window` resize, `matchMedia` resolution listener, or polling) + a reachable test/manual QA step. [Basis: code-read]"

---

### Runtime compatibility gate

**Bad**: "Entry point and module format changed; tests pass, so runtime loading is fine."

**Good**: "When entrypoint/module format/runtime flags change, list the effective runtime tuple (loader + artifact + flags), cite platform docs/spec for compatibility, and add a blocker if the tuple is unverified. [Basis: code-read]"

---

### Blast-radius discipline

**Bad**: "Only changed files matter; no other paths reviewed."

**Good**: "Map changed boundaries to key callers/consumers/runtime config (including unchanged files) and state behavioral impact with citations. [Basis: code-read]"

---

### Scope discipline

**Bad**: "This PR adds a refresh button; require a new diagnostics page so reviewers can measure refresh speed."

**Good**: "Keep findings tied to the issue, PR purpose, touched behavior, or concrete regressions from the diff. A new diagnostics page is out of scope unless the issue or PR explicitly includes observability/perf instrumentation work. [Basis: code-read]"

---

### Verification before escalation

**Bad**: "The refresh path is probably too slow, so block merge until instrumentation is added."

**Good**: "If the concern is in scope but not verified, ask for a concrete validation step or add a small follow-up task. Only escalate to a blocker when you can cite the failing behavior, missing requirement, or concrete repro. [Basis: code-read]"

---

### Evidence separation discipline

**Bad**: "Issue alignment is proven by tests passing."

**Good**: "Keep requirement/architecture conclusions on [Basis: code-read], and test execution on [Basis: tests-run], with separate citations for each. Do not cross-justify. [Basis: code-read]"

---

### Approval-gate discipline

**Bad**: "APPROVE, though compatibility wasn’t verified and smoke checks were not run."

**Good**: "If compatibility or runtime validation is unverified and risk-relevant, use REQUEST_CHANGES (or COMMENT) and add concrete validation tasks. APPROVE only after gates are met."

---

## Rubric

When writing review content:

1. **Prefer bounded claims over global quantifiers**
   - Instead of "always validates", say "validates at entry point X (file:line)"

2. **Prefer "observed" / "excluded" / "returns witness" language**
   - Instead of "detects all X", say "returns first X encountered"

3. **Prefer "tests assert" over "tests pass" unless tests-run**
   - Reserve "tests pass" for when you actually ran them

4. **Prefer reachable validating tests over impossible internal-state construction**
   - Tests should use public APIs and real fixtures

5. **Prefer concrete tasks over vague suggestions**
   - "Add test for null input" not "consider testing edge cases"

6. **Check trigger completeness for derived state**
   - If behavior depends on external signals (events, observers, globals), verify updates happen for all relevant changes (e.g., CSS size vs DPR changes for canvases).

7. **Check lifecycle/cleanup for long-lived hooks**
   - For new listeners/observers/timers/loops, verify there is a teardown path (dispose/unmount/window close) and it can’t double-register or double-start.

8. **Check async/recovery state transitions**
   - For init/recovery flows, look for re-entrancy guards, cancellation, and “what happens after failure” behavior; propose a reachable test or QA step if it’s not covered.

9. **Check runtime/platform compatibility for entrypoint/format changes**
   - If the PR changes module format, entrypoints, loader boundaries, or runtime flags, verify the runtime tuple is valid according to platform docs/spec and call out unverified compatibility as a blocker/risk.

10. **Build a blast-radius map**
   - Connect changed symbols/boundaries to callers, consumers, and runtime/config contracts, including unchanged files when behavior depends on them.

11. **Screen findings for scope before escalating**
   - Do not turn reviewer wishlist items into blockers; keep findings tied to requirements, touched behavior, or credible regressions from the diff.

12. **Verify concerns before escalating**
   - If a concern lacks a concrete repro, code-path citation, or missing-artifact proof, keep it as a question or validation task rather than a blocker.

13. **Separate evidence bases**
   - Keep code-read and tests-run claims distinct in findings and merge rationale.

14. **Apply approval gates**
   - Do not APPROVE when compatibility checks or risk-relevant runtime validation remain unverified.

## Priority Definitions

- **P1**: Must address before merge (blockers)
- **P2**: Should address soon, can be follow-up PR
- **P3**: Nice to have, low urgency

## Effort Definitions

- **S (Small)**: < 30 minutes, single file, straightforward
- **M (Medium)**: 1-4 hours, few files, some complexity
- **L (Large)**: > 4 hours, multiple files, significant changes
