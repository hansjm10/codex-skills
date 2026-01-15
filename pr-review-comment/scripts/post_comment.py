#!/usr/bin/env python3
import argparse
import re
import subprocess
import sys
import textwrap
import xml.etree.ElementTree as ET


SECTION_MAP = [
    ("Changed Files", "changed_files_ref"),
    ("Requirements", "requirements_ref"),
    ("Summary", "summary"),
    ("Blockers", "blockers"),
    ("Non-blocking Suggestions", "non_blocking_suggestions"),
    ("Test Gaps", "test_gaps"),
    ("Documentation Gaps", "documentation_gaps"),
    ("Actionable Outcomes", "actionable_outcomes"),
    ("Questions for Author", "questions_for_author"),
    ("Merge Recommendation", "merge_recommendation"),
]


def extract_final_review(xml_text: str) -> str:
    if "<final_review" not in xml_text:
        return xml_text
    start = xml_text.index("<final_review")
    end = xml_text.rindex("</final_review>") + len("</final_review>")
    return xml_text[start:end]


def normalize_block(text: str) -> str:
    text = text.replace("\r\n", "\n")
    text = textwrap.dedent(text)
    lines = [line.rstrip() for line in text.split("\n")]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines).strip()


def text_content(elem: ET.Element | None) -> str:
    if elem is None:
        return ""
    return normalize_block("".join(elem.itertext()))


def format_actionable_outcomes(elem: ET.Element) -> str:
    tasks = elem.findall("task")
    if not tasks:
        return ""
    lines = []
    for task in tasks:
        priority = task.attrib.get("priority", "").strip()
        effort = task.attrib.get("effort", "").strip()
        title = text_content(task.find("title"))
        why = text_content(task.find("why"))
        files = text_content(task.find("files"))
        change = text_content(task.find("change"))

        if priority or effort:
            heading = f"- **{priority} / {effort}**: {title}" if title else f"- **{priority} / {effort}**"
        else:
            heading = f"- {title}" if title else "- (untitled task)"
        lines.append(heading)
        if why:
            lines.append(f"  - Why: {why}")
        if files:
            lines.append(f"  - Files: {files}")
        if change:
            lines.append(f"  - Change: {change}")
    return "\n".join(lines).rstrip()


def render_markdown(root: ET.Element) -> str:
    sections = ["## PR Review"]
    for title, tag in SECTION_MAP:
        elem = root.find(tag)
        if elem is None:
            continue
        if tag == "actionable_outcomes":
            body = format_actionable_outcomes(elem)
        else:
            body = text_content(elem)
        if not body:
            continue
        sections.append(f"### {title}\n{body}")
    if len(sections) == 1:
        raise ValueError("No non-empty sections found in <final_review>.")
    return "\n\n".join(sections).strip() + "\n"


def parse_pr_ref(pr_ref: str, repo_override: str | None) -> tuple[str, str | None]:
    parsed_repo = None
    parsed_pr = None

    url_match = re.search(r"github\.com/([^/]+/[^/]+)/pull/(\d+)", pr_ref)
    if url_match:
        parsed_repo = url_match.group(1)
        parsed_pr = url_match.group(2)
    elif "#" in pr_ref:
        repo_part, pr_part = pr_ref.rsplit("#", 1)
        if pr_part.isdigit():
            parsed_pr = pr_part
            if "/" in repo_part:
                parsed_repo = repo_part
    elif pr_ref.isdigit():
        parsed_pr = pr_ref

    repo = parsed_repo or repo_override
    if repo_override and parsed_repo and repo_override != parsed_repo:
        raise ValueError("--repo does not match the repo in --pr reference.")

    if parsed_pr is None:
        raise ValueError("Unsupported --pr format. Use a PR number, URL, or owner/repo#number.")

    return parsed_pr, repo


def run_gh_comment(pr_number: str, repo: str | None, body: str) -> None:
    cmd = ["gh", "pr", "comment", pr_number, "-F", "-"]
    if repo:
        cmd.extend(["--repo", repo])
    result = subprocess.run(cmd, input=body, text=True)
    if result.returncode != 0:
        raise RuntimeError("gh pr comment failed.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Post a human-readable PR review comment from <final_review> XML.",
    )
    parser.add_argument(
        "--pr",
        required=True,
        help="PR number, PR URL, or owner/repo#number.",
    )
    parser.add_argument(
        "--repo",
        help="Optional repo override in owner/repo format.",
    )
    parser.add_argument(
        "--print-only",
        action="store_true",
        help="Print the Markdown comment instead of posting to GitHub.",
    )
    args = parser.parse_args()

    xml_text = sys.stdin.read()
    if not xml_text.strip():
        raise ValueError("No XML provided on stdin.")

    xml_text = extract_final_review(xml_text)
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        raise ValueError(f"Invalid XML: {exc}") from exc

    if root.tag != "final_review":
        raise ValueError("Root element must be <final_review>.")

    markdown = render_markdown(root)
    if args.print_only:
        sys.stdout.write(markdown)
        return 0

    pr_number, repo = parse_pr_ref(args.pr, args.repo)
    run_gh_comment(pr_number, repo, markdown)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        sys.stderr.write(f"Error: {exc}\n")
        raise SystemExit(1)
