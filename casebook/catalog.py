"""Metadata loading and repository integrity checks."""

import ast
from dataclasses import dataclass
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
DIFFICULTIES = {"Foundational", "Intermediate"}
REQUIRED_SECTIONS = ("Problem", "Reasoning", "Correctness", "Complexity",
                     "Verification", "Interview practice")
LINK = re.compile(r"\[[^\]\n]+\]\(([^\s)]+)\)")
HEADING = re.compile(r"^#{1,6} (.+)$", re.MULTILINE)


@dataclass(frozen=True)
class Case:
    case_id: str
    title: str
    pattern: str
    difficulty: str

    @property
    def paths(self):
        return (
            f"cases/{self.case_id}.md",
            f"casebook/solutions/{self.case_id}.py",
            f"tests/test_{self.case_id}.py",
        )


def _unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Duplicate JSON fields in catalog")
    return fields


def load_catalog(root=ROOT):
    """Load case metadata without importing or executing a solution."""
    data = json.loads((root / "catalog.json").read_text(encoding="utf-8"),
                      object_pairs_hook=_unique_fields)
    if not isinstance(data, list) or not data:
        raise ValueError("Catalog must be a nonempty array")
    cases = {}
    for row in data:
        if not isinstance(row, dict) or row.keys() != Case.__dataclass_fields__.keys():
            raise ValueError("Invalid catalog row fields")
        if any(not isinstance(value, str) or not value.strip() for value in row.values()):
            raise ValueError("Catalog values must be nonempty strings")
        case = Case(**row)
        if not re.fullmatch(r"[a-z][a-z0-9]*(?:_[a-z0-9]+)*", case.case_id):
            raise ValueError(f"Invalid case ID: {case.case_id}")
        if case.case_id in cases:
            raise ValueError(f"Duplicate case ID: {case.case_id}")
        if case.difficulty not in DIFFICULTIES:
            raise ValueError(f"Invalid difficulty: {case.difficulty}")
        cases[case.case_id] = case
    return cases


def _sections(markdown):
    headings = list(re.finditer(r"^## (.+)$", markdown, re.MULTILINE))
    sections = {}
    for index, heading in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(markdown)
        name = heading[1]
        if name in sections:
            raise ValueError(f"Duplicate section: {name}")
        sections[name] = markdown[heading.end():end].strip()
    return sections


def _anchored(path, fragment):
    seen = {}
    text = path.read_text(encoding="utf-8")
    for heading in HEADING.findall(text):
        slug = re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-")
        occurrence = seen.get(slug, 0)
        seen[slug] = occurrence + 1
        if fragment == (f"{slug}-{occurrence}" if occurrence else slug):
            return True
    return False


def _links(root, documents):
    count = 0
    for path in documents:
        markdown = path.read_text(encoding="utf-8")
        for href in LINK.findall(markdown):
            target = urlsplit(href)
            if target.scheme in {"http", "https"} and target.netloc:
                continue
            if target.scheme or target.netloc or target.path.startswith("/"):
                raise ValueError(f"Unsupported link in {path.relative_to(root)}: {href}")
            destination = (path.parent / unquote(target.path)).resolve() if target.path else path
            if not destination.is_relative_to(root) or not destination.exists():
                raise ValueError(f"Broken local link in {path.relative_to(root)}: {href}")
            if target.fragment and (destination.suffix != ".md" or
                                    not _anchored(destination, unquote(target.fragment))):
                raise ValueError(f"Broken anchor in {path.relative_to(root)}: {href}")
            count += 1
    return count


def validate(root=ROOT):
    """Check tracked conventions, required case content and local navigation."""
    root = root.resolve()
    cases = load_catalog(root)
    index = (root / "docs/CASEBOOK_INDEX.md").read_text(encoding="utf-8")
    defense = (root / "docs/ENGINEERING_DEFENSE.md").read_text(encoding="utf-8")
    for required in ("PRACTICE_PROTOCOL.md", "ASSESSMENT_RUBRIC.md"):
        if not (root / "docs" / required).read_text(encoding="utf-8").strip():
            raise ValueError(f"Empty practice document: {required}")
    expected_cases = set()
    for case in cases.values():
        markdown_path, solution_path, test_path = case.paths
        expected_cases.add(markdown_path)
        paths = [root / relative for relative in case.paths]
        if not all(path.is_file() for path in paths):
            raise ValueError(f"Missing documentation, source or tests for {case.case_id}")
        markdown = paths[0].read_text(encoding="utf-8")
        if not markdown.startswith(f"# {case.title}\n"):
            raise ValueError(f"Case title mismatch: {case.case_id}")
        sections = _sections(markdown)
        if any(not sections.get(section) for section in REQUIRED_SECTIONS):
            raise ValueError(f"Missing case section: {case.case_id}")
        links = set(LINK.findall(markdown))
        if not {f"../{solution_path}", f"../{test_path}"} <= links:
            raise ValueError(f"Missing case source or test link: {case.case_id}")
        if f"../{markdown_path}" not in LINK.findall(index) or case.case_id not in defense:
            raise ValueError(f"Missing index or defense worksheet entry: {case.case_id}")
        tree = ast.parse(paths[1].read_text(encoding="utf-8"), filename=solution_path)
        functions = {node.name for node in tree.body if isinstance(node, ast.FunctionDef)}
        if not {"baseline", "optimized"} <= functions:
            raise ValueError(f"Missing solution entry point: {case.case_id}")
    actual_cases = {path.relative_to(root).as_posix() for path in (root / "cases").glob("*.md")}
    if actual_cases != expected_cases:
        raise ValueError("Case files and catalog inventory differ")
    documents = sorted([*root.glob("*.md"), *(root / "cases").glob("*.md"),
                        *(root / "docs").rglob("*.md")])
    return len(cases), _links(root, documents)
