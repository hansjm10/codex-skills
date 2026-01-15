# Phase Definitions

## Phase 0: Resolve PR & Issues

**Goal**: Resolve URLs and linked issues.

**Actions**:
1. Parse PR reference (owner/repo#number or full URL)
2. Fetch PR metadata via `gh pr view`
3. Fetch PR diff via `gh pr diff`
4. Identify and fetch linked issues

**Output**:
```xml
<retrieval_plan>
  <pr_url>https://github.com/owner/repo/pull/123</pr_url>
  <issue_url_used>https://github.com/owner/repo/issues/456</issue_url_used>
  <opened_resources>
    - PR metadata
    - PR diff (N files changed)
    - Issue #456
  </opened_resources>
</retrieval_plan>
```

---

## Phase 1: Extract PR Evidence (facts only)

**Goal**: Build a facts-only evidence pack from the PR diff.

**Actions**:
1. List all changed files with change types (added/modified/deleted)
2. Extract key code changes with file:line citations
3. Identify design decisions from the code (not inferred intent)
4. List test changes
5. List documentation changes
6. Note any constants, thresholds, or magic numbers

**Output**:
```xml
<evidence_pack>
  <changed_files>
    - path/to/file.ts (modified, +50/-20)
    - path/to/test.ts (modified, +30/-5)
  </changed_files>
  <key_code_changes>
    - file.ts:42-60: Added function X that does Y
    - file.ts:100: Changed threshold from A to B
  </key_code_changes>
  <key_design_decisions_observed>
    - Uses pattern X (observed at file.ts:42)
    - Early return on condition Y (file.ts:55)
  </key_design_decisions_observed>
  <tests_changed>
    - test.ts: Added test for scenario X
    - test.ts: Modified fixture Y
  </tests_changed>
  <docs_changed>
    - README.md: Updated section on X
  </docs_changed>
  <notable_constants_and_thresholds>
    - EPSILON = 1e-8 (file.ts:10)
    - MAX_RETRIES = 3 (file.ts:15)
  </notable_constants_and_thresholds>
</evidence_pack>
```

---

## Phase 2: Extract Requirements

**Goal**: Extract acceptance criteria from linked issue.

**Actions**:
1. Fetch issue content if URL provided
2. Parse acceptance criteria (look for checkboxes, numbered lists, "must", "should")
3. Identify constraints and non-goals
4. Note any ambiguities

**Output** (if issue exists):
```xml
<requirements_pack>
  <acceptance_criteria>
    1. [Criterion from issue] (cited from issue body)
    2. [Another criterion]
  </acceptance_criteria>
  <constraints_and_non_goals>
    - Does not address X (stated in issue)
    - Must maintain backward compatibility
  </constraints_and_non_goals>
  <ambiguities>
    - Issue does not specify behavior for edge case X
  </ambiguities>
</requirements_pack>
```

**Output** (if no issue):
```xml
<requirements_pack>
  <error>No linked issue found</error>
</requirements_pack>
```

---

## Phase 3: Draft Technical Review

**Goal**: Evidence-bound review using outputs from Phase 1 and Phase 2.

**Input References**:
- `<evidence_pack>` from Phase 1
- `<requirements_pack>` from Phase 2

**Output**:
```xml
<draft_review>
  <changed_files_ref>[List from evidence_pack]</changed_files_ref>
  <requirements_ref>[List from requirements_pack or "Requirements not verified"]</requirements_ref>

  <summary>
    - [5-8 bullets describing what the PR does]
    - Key design decisions: [MUST include this bullet]
      - Decision 1 with citation
      - Decision 2 with citation
  </summary>

  <blockers>
    [Issues that must be fixed before merge, with citations and repros]
  </blockers>

  <non_blocking_suggestions>
    [Improvements that don't block merge]
  </non_blocking_suggestions>

  <test_gaps>
    [Missing test coverage with specific scenarios]
  </test_gaps>

  <documentation_gaps>
    [Missing or outdated docs]
  </documentation_gaps>

  <actionable_outcomes>
    <task priority="P1" effort="S">
      <title>Short title</title>
      <why>Reason this matters</why>
      <files>Affected files</files>
      <change>Exact change to make</change>
    </task>
    [3-8 tasks total]
  </actionable_outcomes>

  <questions_for_author>
    [Clarifying questions]
  </questions_for_author>

  <merge_recommendation>
    [APPROVE | REQUEST_CHANGES | COMMENT with rationale]
  </merge_recommendation>
</draft_review>
```

---

## Phase 4: Self-Audit

**Goal**: Remove false positives and overreach from draft review.

**Actions**:
1. Check each claim against global rules
2. Flag language violations
3. Identify missing citations
4. Flag speculation presented as fact
5. Check quantifier usage
6. Verify terminology precision
7. Check test suggestions are realistic
8. Identify any missing critical findings

**Output**:
```xml
<audit_report>
  <audit_summary>
    [2-3 sentences on overall review quality]
  </audit_summary>

  <language_violations>
    - [Claim]: Uses "correctly" without [Basis: tests-run]
  </language_violations>

  <missing_citations>
    - [Claim]: No file:line reference
  </missing_citations>

  <speculation_flags>
    - [Claim]: Presented as fact but is speculation
  </speculation_flags>

  <quantifier_violations>
    - [Claim]: Uses "always" without control-flow evidence
  </quantifier_violations>

  <terminology_violations>
    - [Claim]: Says "detects" but code only "returns first witness"
  </terminology_violations>

  <test_realism_violations>
    - [Suggestion]: Not implementable with current fixtures
  </test_realism_violations>

  <missing_critical_findings>
    - [Finding that should have been in draft]
  </missing_critical_findings>

  <required_edits>
    1. Rewrite X to Y
    2. Add citation for Z
    3. Remove speculative claim W
  </required_edits>
</audit_report>
```

---

## Phase 5: Finalize Review

**Goal**: Produce publishable review by applying audit findings.

**Input References**:
- `<draft_review>` from Phase 3
- `<audit_report>` from Phase 4

**Actions**:
1. Apply all required edits from audit
2. Ensure all claims have citations
3. Ensure language controls are satisfied
4. Verify actionable_outcomes is present and concrete

**Output**:
```xml
<final_review>
  [Same structure as draft_review, but cleaned per audit_report]
  [MUST include <actionable_outcomes> with concrete tasks]
</final_review>
```

---

## Phase 6: Publish Comment

**Goal**: Post a human-readable Markdown comment to the PR using `<final_review>`.

**Actions**:
1. Use the `<final_review>` output from Phase 5
2. Convert it to Markdown with `post_comment.py`
3. Post the comment via `gh pr comment`

**Command**:
```bash
python /codex/skills/pr-review-comment/scripts/post_comment.py --pr owner/repo#123 <<'XML'
<final_review>
  ...
</final_review>
XML
```

**Output**:
```xml
<comment_posted>
  <pr_ref>owner/repo#123</pr_ref>
  <status>posted</status>
</comment_posted>
```

**Output** (skipped):
```xml
<comment_posted>
  <status>skipped</status>
</comment_posted>
```

**Output** (failure):
```xml
<comment_posted>
  <pr_ref>owner/repo#123</pr_ref>
  <status>failed</status>
  <error>gh pr comment failed</error>
</comment_posted>
```
