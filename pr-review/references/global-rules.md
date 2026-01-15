# Global Rules for PR Review

These rules apply across all phases of the PR review workflow.

## Evidence Standards

- Fetch PR diff and PR metadata. If fetch fails, state exactly what failed and continue with partial results.
- List changed files and ONLY reference those files (unless marked UNVERIFIED FILE REFERENCE).
- Every technical claim must include a citation (file+line OR quoted diff snippet OR GitHub permalink).
- If you assert "tests pass", your basis must be [Basis: tests-run]. Otherwise say "tests assert expected behavior" [Basis: code-read].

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
