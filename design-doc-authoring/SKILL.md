---
name: design-doc-authoring
description: Draft or retrofit formal engineering design documents from a standardized template. Use when Codex needs to turn an initiative, issue, feature request, migration, or architecture change into a reviewable design doc with explicit goals, current state, proposed solution, issue breakdown, agent guidance, risks, rollout, and references.
---

# Design Doc Authoring

Use this skill to produce a complete design document from a rough initiative, GitHub issue, or partially formed proposal.

## Workflow

1. Open `assets/design-document-template.md` and treat it as the canonical structure source.
2. If the user provides a GitHub issue number or URL, fetch the issue body and comments with `gh api` and treat that issue as the primary source of truth for scope:
   - `gh api repos/<owner>/<repo>/issues/<number>`
   - `gh api repos/<owner>/<repo>/issues/<number>/comments --paginate`
3. Treat the user request or primary issue/initiative as the authoritative design focus. Restate that focus in the document summary and thread it through every section.
4. Gather only the context required to draft the document well:
   - problem statement
   - affected packages, services, or files
   - goals and non-goals
   - constraints, success criteria, and rollout expectations
5. Ask concise follow-up questions only when missing information would materially weaken the design. If the missing detail is non-blocking, continue and record a `TODO` with an owner in the relevant section.
6. Follow the template exactly:
   - preserve numbered sections, subsections, tables, and appendices
   - populate every section with concrete project-specific content
   - mark truly inapplicable sections explicitly instead of deleting them
7. If the user wants the design doc implemented in the repo, isolate that work on a dedicated branch so the documentation change can be reviewed and merged separately from implementation work.
8. After committing and pushing the doc branch, open a pull request for review against the repository default branch unless the user explicitly asks not to.
9. Keep the document formal and directive. Prefer bullets and tables over dense prose.
10. End with the design document only. Do not append commentary outside the document unless the user explicitly asks for analysis instead of the finished draft.

## Authoring Rules

- Adapt template wording to the target repository or product.
- Do not keep `Idle Engine` references unless the work is actually for that codebase.
- When an issue is provided, use the issue title, description, and comments to infer the problem statement, constraints, and acceptance shape before asking follow-up questions.
- Reference existing code, docs, and tests using repo-relative paths with line numbers when available.
- When a supporting reference does not exist, state that explicitly and capture it as follow-up work.
- In `Work Breakdown & Delivery Plan`, produce GitHub-ready slices with clear dependencies and acceptance criteria.
- In `Agent Guidance & Guardrails`, capture the prompts, commands, repositories, scripts, and safety constraints that downstream agents must follow.
- Prefer measurable goals, explicit non-goals, and concrete risks over generic planning language.

## Branching And Issue Linking

- If the request is "make a design doc for issue 412", first look up issue `#412`, then draft the document from that issue context.
- When the user wants the design doc landed in the repo, create a dedicated branch for the doc work, for example `codex/issue-412-design-doc`.
- Keep the branch scoped to documentation and supporting references only unless the user explicitly asks for implementation in the same branch.
- Reference the source issue in commits and PRs with `Refs #412` or equivalent non-closing language.
- After pushing the branch, create a PR that targets the default branch and is clearly framed as design-doc review, not implementation delivery.
- Prefer a PR title like `docs: design doc for issue #412` and include `Refs #412` in the PR body.
- Use a draft PR only when the document is intentionally incomplete; otherwise create a normal review PR.
- Do not use `Closes #412` for a design-doc-only branch unless the design document itself fully resolves the issue.

## Minimum Inputs

If the user provides only a terse request, try to recover these inputs from the repo, issue tracker, or nearby docs before asking:

- initiative title
- current problem or gap
- affected surfaces
- desired outcome
- delivery constraints

Ask follow-up questions only for the gaps that cannot be inferred responsibly.

## Output Standard

- Produce valid Markdown.
- Keep the template section order unchanged.
- Fill every section or mark it `N/A` with a short reason.
- Use tables where the template expects tables.
- Make the issue map actionable enough to create GitHub issues directly.

## Resource

- `assets/design-document-template.md`: bundled static copy of the Idle Game Engine design template. Use it as the baseline structure, then adapt project naming and references to the current repo.
