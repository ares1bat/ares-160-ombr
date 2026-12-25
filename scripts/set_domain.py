#!/usr/bin/env python3
"""Switch the static site from the GitHub Pages project URL to a custom domain.

Current production URLs stay on the GitHub Pages project site until this
script is run for real. Typical cut-over:

    python3 scripts/set_domain.py --dry-run example.com.ua
    python3 scripts/set_domain.py example.com.ua

The real run:

* updates ``SITE`` in ``scripts/build_vacancies.py`` and rebuilds
  ``vakansii.html`` plus ``vacancies.json``;
* rewrites root-relative project-path prefixes in ``404.html`` to ``/...``;
* replaces the GitHub Pages origin in the published HTML/text files;
* writes a root ``CNAME`` with the bare domain;
* fails if any leftover project-path URL remains.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Built from parts so this file itself does not contain the leftover strings
# that the post-run scan looks for.
_OLD_HOST = "ares1bat.github.io"
_OLD_PROJECT = "ares-160-ombr"
OLD_ORIGIN = "https://" + _OLD_HOST + "/" + _OLD_PROJECT
OLD_ORIGIN_BARE = _OLD_HOST + "/" + _OLD_PROJECT
OLD_ROOT = "/" + _OLD_PROJECT + "/"

SITE_FILES = (
    "index.html",
    "vakansii.html",
    "news.html",
    "szch.html",
    "abroad.html",
    "privacy.html",
    "404.html",
    "news/index.json",
    "news/2026-12-24.html",
    "sitemap.xml",
    "robots.txt",
    "llms.txt",
    "README.md",
    "vacancies.json",
)

BUILD_SCRIPT = ROOT / "scripts" / "build_vacancies.py"
NOT_FOUND = ROOT / "404.html"
CNAME = ROOT / "CNAME"

_DOMAIN = re.compile(
    r"^(?=.{1,253}$)(?!-)[a-z0-9-]{1,63}(?<!-)(?:\.(?!-)[a-z0-9-]{1,63}(?<!-))+$"
)
_SKIP_SCAN_NAMES = {".git"}
_SKIP_SCAN_FILES: set[Path] = set()


def normalize_domain(raw: str) -> str:
    value = raw.strip().lower()
    value = re.sub(r"^https?://", "", value)
    value = value.split("/", 1)[0]
    value = value.rstrip(".")
    if value.startswith("www."):
        # Keep www if the operator passed it; GitHub Pages CNAME may use either.
        pass
    if not _DOMAIN.fullmatch(value):
        raise SystemExit(f"invalid domain: {raw!r}")
    if value == _OLD_HOST or value.endswith("." + _OLD_HOST):
        raise SystemExit("refusing to set the GitHub Pages host as the custom domain")
    return value


def new_origin(domain: str) -> str:
    return "https://" + domain


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def replace_origins(text: str, domain: str) -> str:
    origin = new_origin(domain)
    text = text.replace(OLD_ORIGIN, origin)
    text = text.replace(OLD_ORIGIN_BARE, domain)
    # Project Pages serves the site under the repository path; a custom
    # domain serves the same files from the domain root.
    text = text.replace(OLD_ROOT, "/")
    return text


def rewrite_404_paths(text: str) -> str:
    return text.replace(OLD_ROOT, "/")


def update_site_constant(text: str, domain: str) -> str:
    pattern = re.compile(r'^SITE = ".*"$', re.MULTILINE)
    updated, count = pattern.subn(f'SITE = "{new_origin(domain)}"', text, count=1)
    if count != 1:
        raise SystemExit("could not find SITE constant in scripts/build_vacancies.py")
    return updated


def planned_files(domain: str) -> dict[Path, str]:
    planned: dict[Path, str] = {}
    planned[BUILD_SCRIPT] = update_site_constant(read(BUILD_SCRIPT), domain)
    for name in SITE_FILES:
        path = ROOT / name
        planned[path] = replace_origins(read(path), domain)
        if path == NOT_FOUND:
            planned[path] = rewrite_404_paths(planned[path])
    planned[CNAME] = domain + "\n"
    return planned


def iter_scan_files() -> list[Path]:
    files: list[Path] = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        if any(part in _SKIP_SCAN_NAMES for part in path.relative_to(ROOT).parts):
            continue
        if path.resolve() in _SKIP_SCAN_FILES:
            continue
        files.append(path)
    return files


_TEXT_SUFFIXES = {
    ".html",
    ".css",
    ".js",
    ".json",
    ".txt",
    ".xml",
    ".md",
    ".py",
    ".yml",
    ".yaml",
    ".toml",
    ".webmanifest",
    ".svg",
}


def leftover_hits(contents: dict[Path, str] | None = None) -> list[str]:
    hits: list[str] = []
    files = iter_scan_files()
    for path in files:
        if contents is not None and path in contents:
            text = contents[path]
        else:
            if path.suffix.lower() not in _TEXT_SUFFIXES and path.name not in {
                "CNAME",
                "robots.txt",
                "llms.txt",
            }:
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
        rel = path.relative_to(ROOT).as_posix()
        if OLD_ORIGIN_BARE in text:
            hits.append(f"{rel}: leftover {OLD_ORIGIN_BARE}")
        if OLD_ROOT in text:
            hits.append(f"{rel}: leftover {OLD_ROOT}")
    if contents is not None and CNAME in contents:
        cname_text = contents[CNAME]
        if OLD_ORIGIN_BARE in cname_text or OLD_ROOT in cname_text:
            hits.append("CNAME: leftover project URL")
    return hits


def report_plan(domain: str, planned: dict[Path, str]) -> None:
    print(f"domain: {domain}")
    print(f"origin: {new_origin(domain)}")
    print(f"SITE -> {new_origin(domain)}")
    print("rebuild: scripts/build_vacancies.py --rewrite-json")
    path_count = read(NOT_FOUND).count(OLD_ROOT)
    print(f"404.html root paths to rewrite: {path_count}")
    for path, new in planned.items():
        rel = path.relative_to(ROOT).as_posix() if path != CNAME else "CNAME"
        if path == CNAME:
            print(f"write {rel}: {new.strip()}")
            continue
        old = read(path)
        if old == new:
            print(f"unchanged {rel}")
        else:
            print(f"update {rel}")


def apply(domain: str, planned: dict[Path, str]) -> None:
    BUILD_SCRIPT.write_text(planned[BUILD_SCRIPT], encoding="utf-8")
    subprocess.run(
        [sys.executable, str(BUILD_SCRIPT), "--rewrite-json"],
        cwd=ROOT,
        check=True,
    )
    # Rebuild writes vakansii.html / vacancies.json from SITE. Re-apply origin
    # replacements afterwards so every listed file is consistent even if a
    # generated URL used a slightly different form.
    for name in SITE_FILES:
        path = ROOT / name
        text = replace_origins(read(path), domain)
        if path == NOT_FOUND:
            text = rewrite_404_paths(text)
        path.write_text(text, encoding="utf-8")
    CNAME.write_text(domain + "\n", encoding="utf-8")


def simulate(domain: str, planned: dict[Path, str]) -> dict[Path, str]:
    """Return the file map as it would look after a real run, without writing."""

    simulated = {path: planned[path] for path in planned}
    # After SITE changes, the generator rewrites these two files from constants.
    # Approximate that rewrite by applying the same origin replacement to the
    # current generated outputs; a real run regenerates them from SITE.
    for name in ("vakansii.html", "vacancies.json"):
        path = ROOT / name
        simulated[path] = replace_origins(read(path), domain)
    return simulated


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("domain", help="custom domain, for example example.com.ua")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print the planned changes and leftover scan without writing files",
    )
    args = parser.parse_args(argv)
    domain = normalize_domain(args.domain)
    planned = planned_files(domain)

    if args.dry_run:
        report_plan(domain, planned)
        hits = leftover_hits(simulate(domain, planned))
        if hits:
            print("dry-run leftover check failed:")
            for hit in hits:
                print(f"  {hit}")
            return 1
        print("dry-run leftover check passed: no GitHub Pages project URL remains.")
        return 0

    apply(domain, planned)
    hits = leftover_hits()
    if hits:
        print("leftover check failed:")
        for hit in hits:
            print(f"  {hit}")
        return 1
    print(f"set domain to {domain}")
    print("leftover check passed: no GitHub Pages project URL remains.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
