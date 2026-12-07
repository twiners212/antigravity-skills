#!/usr/bin/env python3
"""Validate skill frontmatter, local relative links, and README registration."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Iterable

import yaml

SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
FENCED_BLOCK_RE = re.compile(r"(?ms)^(`{3,}|~{3,})[^\n]*\n.*?^\1[ \t]*$")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\n]+)\)")
BACKTICK_REF_RE = re.compile(r"`(references/[^`\n]+)`")
PLACEHOLDER_CHARS = ("<", ">", "*", "{", "}", "...")


def extract_frontmatter(text: str, rel_skill_md: str) -> tuple[dict | None, str, list[str]]:
    """Parse YAML frontmatter from SKILL.md and return (data, body, errors)."""
    errors: list[str] = []
    normalized = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    lines = normalized.split("\n")

    if not lines or lines[0].strip() != "---":
        errors.append(f"{rel_skill_md}: missing opening '---' YAML frontmatter delimiter")
        return None, normalized, errors

    closing_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            closing_idx = idx
            break

    if closing_idx is None:
        errors.append(f"{rel_skill_md}: missing closing '---' YAML frontmatter delimiter")
        return None, normalized, errors

    yaml_block = "\n".join(lines[1:closing_idx])
    body = "\n".join(lines[closing_idx + 1 :])

    try:
        parsed = yaml.safe_load(yaml_block)
    except yaml.YAMLError as exc:
        errors.append(f"{rel_skill_md}: invalid YAML frontmatter: {exc}")
        return None, body, errors

    if not isinstance(parsed, dict):
        errors.append(f"{rel_skill_md}: YAML frontmatter must be a mapping")
        return None, body, errors

    return parsed, body, errors


def strip_fenced_blocks(markdown_body: str) -> str:
    """Remove fenced code blocks so example snippets are not checked as links."""
    return FENCED_BLOCK_RE.sub("", markdown_body)


def normalize_link_target(raw_target: str) -> str | None:
    """Extract and normalize a markdown link target; return None if non-local or placeholder."""
    target = raw_target.strip()
    if not target:
        return None

    if target.startswith("<"):
        end_idx = target.find(">")
        if end_idx != -1:
            target = target[1:end_idx].strip()
    else:
        # Strip optional markdown link title: path "title" or path 'title'
        parts = target.split(maxsplit=1)
        if len(parts) == 2 and parts[1].startswith(('"', "'")):
            target = parts[0]

    if not target or target.startswith("#") or target.startswith("//"):
        return None
    if SCHEME_RE.match(target):
        return None

    # Strip fragment and query parameters
    target = target.split("#", 1)[0].split("?", 1)[0].strip()
    if not target:
        return None

    if any(token in target for token in PLACEHOLDER_CHARS) or any(ch.isspace() for ch in target):
        return None

    return target


def iter_local_link_targets(body: str) -> Iterable[str]:
    """Yield unique local relative file targets referenced in SKILL.md body."""
    cleaned = strip_fenced_blocks(body)
    seen: set[str] = set()

    for match in MD_LINK_RE.finditer(cleaned):
        target = normalize_link_target(match.group(1))
        if target and target not in seen:
            seen.add(target)
            yield target

    for match in BACKTICK_REF_RE.finditer(cleaned):
        raw_ref = match.group(1).strip()
        if raw_ref == "references/" or raw_ref.endswith("/"):
            continue
        target = normalize_link_target(raw_ref)
        if target and target not in seen:
            seen.add(target)
            yield target


def validate_skill_dir(skill_dir: Path, repo_root: Path) -> list[str]:
    """Validate a single skill directory and return a list of error strings."""
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    rel_skill_md = skill_md.relative_to(repo_root).as_posix()

    if not skill_md.is_file():
        errors.append(f"{skill_dir.relative_to(repo_root).as_posix()}: missing SKILL.md")
        return errors

    text = skill_md.read_text(encoding="utf-8")
    data, body, fm_errors = extract_frontmatter(text, rel_skill_md)
    errors.extend(fm_errors)

    if data is not None:
        name = data.get("name")
        description = data.get("description")

        if not isinstance(name, str) or not name.strip():
            errors.append(f"{rel_skill_md}: frontmatter 'name' must be a non-empty string")
        elif name.strip() != skill_dir.name:
            errors.append(
                f"{rel_skill_md}: frontmatter 'name' ({name.strip()!r}) "
                f"does not match folder name ({skill_dir.name!r})"
            )

        if not isinstance(description, str) or not description.strip():
            errors.append(f"{rel_skill_md}: frontmatter 'description' must be a non-empty string")

    for target in iter_local_link_targets(body):
        resolved = (skill_dir / target).resolve()
        if not resolved.exists():
            errors.append(f"{rel_skill_md}: broken relative link '{target}'")

    return errors


def validate_readme_coverage(skill_dirs: list[Path], readme_path: Path) -> list[str]:
    """Verify every skill directory under skills/ is listed in root README.md."""
    if not readme_path.is_file():
        return [f"{readme_path.name}: root README.md not found"]

    readme_text = readme_path.read_text(encoding="utf-8")
    errors: list[str] = []
    for skill_dir in skill_dirs:
        expected_link = f"skills/{skill_dir.name}"
        pattern = re.compile(rf"(?<![\w-]){re.escape(expected_link)}(?![\w-])")
        if not pattern.search(readme_text):
            errors.append(
                f"README.md: skill '{skill_dir.name}' is not listed (expected reference to '{expected_link}')"
            )
    return errors


def validate_repo(repo_root: Path) -> tuple[int, list[str]]:
    """Run all skill validations across repo_root and return (skill_count, errors)."""
    skills_root = repo_root / "skills"
    if not skills_root.is_dir():
        return 0, [f"skills directory not found at {skills_root}"]

    skill_dirs = sorted(
        p for p in skills_root.iterdir() if p.is_dir() and not p.name.startswith(".")
    )
    if not skill_dirs:
        return 0, ["No skill directories found under skills/"]

    errors: list[str] = []
    for skill_dir in skill_dirs:
        errors.extend(validate_skill_dir(skill_dir, repo_root))

    errors.extend(validate_readme_coverage(skill_dirs, repo_root / "README.md"))
    return len(skill_dirs), errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Antigravity skills repository.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[2],
        help="Repository root path (defaults to two levels above this script).",
    )
    args = parser.parse_args()

    repo_root = args.root.resolve()
    skill_count, errors = validate_repo(repo_root)

    if errors:
        print(f"Skill validation FAILED ({len(errors)} error(s) across {skill_count} skill(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"Skill validation PASSED ({skill_count} skill(s) checked).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
