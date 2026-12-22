#!/usr/bin/env python3
"""Report draft markers, noindex, and placeholder links in served HTML.

Scans ``*.html`` under the repo root and skips ``_shots/``. Exit status:

* ``0`` — nothing matched
* ``1`` — at least one match

``404.html`` is allowed to carry ``noindex``: that page must stay out of
search results. The same marker on any other served HTML page is a finding.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import tempfile
from pathlib import Path

SKIP_DIR_NAMES = {"_shots", ".git", "node_modules"}

_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)

# Visible draft markers: searched after HTML comments are blanked out.
_DRAFT = (
    ("class=tbd", re.compile(r"""class\s*=\s*(["'])[^"']*\btbd\b[^"']*\1""", re.IGNORECASE)),
    ("[уточнити", re.compile(r"\[уточнити", re.IGNORECASE)),
    ("заглушка", re.compile(r"заглушка", re.IGNORECASE)),
    # Stem, so відмінки count: чернетка, чернетки, чернетку, …
    ("чернетка", re.compile(r"чернетк", re.IGNORECASE)),
    ("не публікувати", re.compile(r"не публікувати", re.IGNORECASE)),
)

# Matched in the raw file, including comments: the bytes are still served.
_NOINDEX = re.compile(r"noindex", re.IGNORECASE)
_HREF_HASH = re.compile(r"""href\s*=\s*(["'])#\1""", re.IGNORECASE)
# GitHub Pages serves this file for unknown URLs; it must stay noindex.
_NOINDEX_ALLOWED = {"404.html"}


def mask_comments(text: str) -> str:
    """Replace comment contents with spaces, keeping length and newlines."""

    def repl(match: re.Match[str]) -> str:
        return re.sub(r"[^\n]", " ", match.group(0))

    return _COMMENT.sub(repl, text)


def line_of(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def snippet(text: str, index: int) -> str:
    line = text[text.rfind("\n", 0, index) + 1 : text.find("\n", index)]
    line = " ".join(line.split())
    if len(line) > 160:
        line = line[:157] + "..."
    return line


class Finding:
    def __init__(self, path: Path, line: int, kind: str, text: str) -> None:
        self.path = path
        self.line = line
        self.kind = kind
        self.text = text


def scan_text(path: Path, raw: str) -> list[Finding]:
    visible = mask_comments(raw)
    found: list[Finding] = []
    for kind, pattern in _DRAFT:
        for match in pattern.finditer(visible):
            found.append(Finding(path, line_of(raw, match.start()), kind, snippet(raw, match.start())))
    for kind, pattern in (("noindex", _NOINDEX), ('href="#"', _HREF_HASH)):
        if kind == "noindex" and path.name in _NOINDEX_ALLOWED:
            continue
        for match in pattern.finditer(raw):
            found.append(Finding(path, line_of(raw, match.start()), kind, snippet(raw, match.start())))
    found.sort(key=lambda item: (item.line, item.kind))
    return found


def iter_html(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(root.rglob("*.html")):
        rel_parts = path.relative_to(root).parts
        if any(part in SKIP_DIR_NAMES or part.startswith(".") for part in rel_parts):
            continue
        files.append(path)
    return files


def scan_tree(root: Path) -> list[Finding]:
    found: list[Finding] = []
    for path in iter_html(root):
        raw = path.read_text(encoding="utf-8")
        found.extend(scan_text(path, raw))
    return found


def gh_escape(value: str) -> str:
    return value.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def rel(root: Path, path: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def emit_report(root: Path, findings: list[Finding]) -> None:
    if not findings:
        print("content-guard: no draft markers, unexpected noindex, or href=\"#\" in served HTML.")
        summary = os.environ.get("GITHUB_STEP_SUMMARY")
        if summary:
            with open(summary, "a", encoding="utf-8") as handle:
                handle.write("### content-guard\n\nNo issues in served HTML.\n")
        return

    print(f"content-guard: {len(findings)} issue(s) in served HTML")
    rows = []
    for item in findings:
        path = rel(root, item.path)
        print(f"{path}:{item.line}: {item.kind}: {item.text}")
        rows.append((path, item.line, item.kind, item.text))
        message = gh_escape(f"{item.kind}: {item.text}")
        print(f"::error file={path},line={item.line}::{message}")

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as handle:
            handle.write(f"### content-guard\n\n{len(findings)} issue(s). ")
            handle.write("This job reports only while `continue-on-error` is `true`.\n\n")
            handle.write("| File | Line | Marker |\n|---|---:|---|\n")
            for path, line, kind, text in rows:
                safe = text.replace("|", "\\|")
                handle.write(f"| `{path}` | {line} | `{kind}` {safe} |\n")


def self_test() -> int:
    failures: list[str] = []

    def check(name: str, cond: bool) -> None:
        if not cond:
            failures.append(name)

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        clean = root / "clean.html"
        clean.write_text(
            """<!doctype html>
<html lang="uk"><head><title>Ok</title></head>
<body>
<a href="#top">top</a>
<a href="index.html#faq">faq</a>
<span class="btn">уточнити деталі без дужки</span>
<!-- <span class="tbd">[уточнити] заглушка чернетка не публікувати</span> -->
<p id="top">ok</p>
</body></html>
""",
            encoding="utf-8",
        )
        commented = root / "commented.html"
        commented.write_text(
            """<!doctype html>
<!-- robots: noindex -->
<!-- <a href="#">still in the file</a> -->
<!-- <span class="tbd">[уточнити] заглушка чернетка не публікувати</span> -->
<p>visible copy</p>
""",
            encoding="utf-8",
        )
        dirty = root / "dirty.html"
        dirty.write_text(
            """<!doctype html>
<meta name="robots" content="NOINDEX">
<span class="note tbd">[Уточнити]</span>
<p>Відео-заглушка</p>
<small>Кроки — чернетки</small>
<p>не публікувати припущень</p>
<a href="#">x</a>
<a href='#top'>kept</a>
<a class="tbdx" href="#faq">not the class token</a>
""",
            encoding="utf-8",
        )
        shots = root / "_shots" / "ignore.html"
        shots.parent.mkdir()
        shots.write_text(
            '<span class="tbd">[уточнити] заглушка чернетка не публікувати</span><a href="#">x</a>noindex',
            encoding="utf-8",
        )
        hidden = root / ".git" / "hidden.html"
        hidden.parent.mkdir()
        hidden.write_text('<span class="tbd">[уточнити]</span>', encoding="utf-8")
        not_found = root / "404.html"
        not_found.write_text(
            '<meta name="robots" content="noindex">\n<p>missing</p>\n',
            encoding="utf-8",
        )
        dirty_404 = root / "nested"
        dirty_404.mkdir()
        nested_404 = dirty_404 / "404.html"
        nested_404.write_text(
            '<meta name="robots" content="noindex">\n<span class="tbd">[уточнити]</span>\n',
            encoding="utf-8",
        )

        clean_findings = scan_text(clean, clean.read_text(encoding="utf-8"))
        check("comments and near-misses stay clean", clean_findings == [])
        check(
            "intentional noindex on 404.html is allowed",
            scan_text(not_found, not_found.read_text(encoding="utf-8")) == [],
        )
        nested_kinds = [item.kind for item in scan_text(nested_404, nested_404.read_text(encoding="utf-8"))]
        check("404.html still reports draft markers", "class=tbd" in nested_kinds)
        check("404.html noindex stays allowed even with other findings", "noindex" not in nested_kinds)

        commented_kinds = [item.kind for item in scan_text(commented, commented.read_text(encoding="utf-8"))]
        check("noindex inside a comment still fails", "noindex" in commented_kinds)
        check('href="#" inside a comment still fails', 'href="#"' in commented_kinds)
        check("draft markers inside a comment do not fail", not any(kind != "noindex" and kind != 'href="#"' for kind in commented_kinds))

        dirty_findings = scan_text(dirty, dirty.read_text(encoding="utf-8"))
        kinds = [item.kind for item in dirty_findings]
        for expected in ("noindex", "class=tbd", "[уточнити", "заглушка", "чернетка", "не публікувати", 'href="#"'):
            check(f"dirty contains {expected}", expected in kinds)
        check("href='#top' is not a placeholder", not any("#top" in item.text and item.kind == 'href="#"' for item in dirty_findings))
        check("class tbdx is not class tbd", not any("tbdx" in item.text and item.kind == "class=tbd" for item in dirty_findings))

        tree = scan_tree(root)
        paths = {item.path.name for item in tree}
        check("tree includes dirty.html", "dirty.html" in paths)
        check("tree skips _shots", "ignore.html" not in paths)
        check("tree skips .git", "hidden.html" not in paths)
        check(
            "tree allows noindex on 404.html",
            not any(item.path.name == "404.html" and item.kind == "noindex" for item in tree),
        )

    if failures:
        print("content-guard self-test failed:")
        for name in failures:
            print(f"  - {name}")
        return 1
    print("content-guard self-test passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    root = args.root.resolve()
    findings = scan_tree(root)
    emit_report(root, findings)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
