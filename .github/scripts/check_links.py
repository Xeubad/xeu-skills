#!/usr/bin/env python3
"""Check local Markdown links and heading anchors in the given files."""

from __future__ import annotations

import pathlib
import re
import sys
from urllib.parse import unquote

LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+[\"'][^)]*[\"'])?\)")
REF_LINK_RE = re.compile(r"^\s*\[([^\]]+)\]:\s*(\S+)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
CODE_FENCE_RE = re.compile(r"^\s*(```|~~~)")


def slugify(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text.strip().lower())
    text = re.sub(r"[^\w\s-]", "", text)
    return re.sub(r"\s+", "-", text)


def markdown_headings(path: pathlib.Path) -> set[str]:
    headings: set[str] = set()
    in_fence = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if CODE_FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = HEADING_RE.match(line)
        if match:
            headings.add(slugify(match.group(2).rstrip("#").strip()))
    return headings


def link_targets(line: str) -> list[str]:
    line = re.sub(r"`[^`]*`", "", line)
    targets = [m.group(1) for m in LINK_RE.finditer(line)]
    ref = REF_LINK_RE.match(line)
    if ref and not ref.group(1).startswith("^"):
        targets.append(ref.group(2))
    return targets


def check_file(path: pathlib.Path) -> list[str]:
    errors: list[str] = []
    headings: set[str] | None = None
    heading_cache: dict[pathlib.Path, set[str]] = {}
    in_fence = False

    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if CODE_FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        for raw_target in link_targets(line):
            target = raw_target.strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1].strip()
            if not target or re.match(r"^(?:[a-z][a-z0-9+.-]*:|//)", target, re.I):
                continue

            path_part, _, fragment = target.partition("#")
            path_part = unquote(path_part.split("?", 1)[0])
            fragment = unquote(fragment)

            if not path_part:
                if fragment:
                    if headings is None:
                        headings = markdown_headings(path)
                    if slugify(fragment) not in headings:
                        errors.append(f"{path}:{lineno}: missing anchor #{fragment}")
                continue

            resolved = (path.parent / path_part).resolve()
            if not resolved.exists():
                errors.append(f"{path}:{lineno}: missing file {target}")
                continue
            if fragment and resolved.suffix.lower() in {".md", ".markdown"}:
                if resolved not in heading_cache:
                    heading_cache[resolved] = markdown_headings(resolved)
                if slugify(fragment) not in heading_cache[resolved]:
                    errors.append(f"{path}:{lineno}: missing anchor {target}")

    return errors


def main(argv: list[str]) -> int:
    if not argv:
        print("usage: check_links.py FILE [FILE ...]", file=sys.stderr)
        return 2

    errors: list[str] = []
    for name in argv:
        path = pathlib.Path(name)
        if not path.is_file():
            errors.append(f"{path}: file does not exist")
            continue
        errors.extend(check_file(path))

    if errors:
        print("\n".join(errors))
        return 1

    print(f"links OK: {len(argv)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
