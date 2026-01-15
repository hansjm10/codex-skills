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

**Good**: "Key design decisions must explicitly list: thresholds/constants and where applied; early returns; scope restrictions; silent exclusion vs explicit rejection; witness vs enumeration behavior - each with citations. [Basis: code-read]"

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

## Priority Definitions

- **P1**: Must address before merge (blockers)
- **P2**: Should address soon, can be follow-up PR
- **P3**: Nice to have, low urgency

## Effort Definitions

- **S (Small)**: < 30 minutes, single file, straightforward
- **M (Medium)**: 1-4 hours, few files, some complexity
- **L (Large)**: > 4 hours, multiple files, significant changes
