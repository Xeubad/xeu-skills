#!/usr/bin/env python3
"""Validate .claude-plugin/plugin.json and its declared skill paths."""

from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
MANIFEST = ROOT / ".claude-plugin" / "plugin.json"


def main() -> int:
    try:
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"missing manifest: {MANIFEST.relative_to(ROOT)}")
        return 1
    except json.JSONDecodeError as exc:
        print(f"invalid JSON in {MANIFEST.relative_to(ROOT)}: {exc}")
        return 1

    if not isinstance(data, dict):
        print("plugin.json root must be a JSON object")
        return 1

    skills = data.get("skills")
    if not isinstance(skills, list) or not skills:
        print("plugin.json must contain a non-empty skills array")
        return 1

    errors: list[str] = []
    seen: set[pathlib.Path] = set()
    for entry in skills:
        if not isinstance(entry, str) or not entry.strip():
            errors.append(f"invalid skill path: {entry!r}")
            continue
        skill_dir = (ROOT / entry).resolve()
        if skill_dir in seen:
            errors.append(f"duplicate skill path: {entry}")
            continue
        seen.add(skill_dir)
        if not skill_dir.is_dir():
            errors.append(f"skill directory does not exist: {entry}")
        elif not (skill_dir / "SKILL.md").is_file():
            errors.append(f"skill directory has no SKILL.md: {entry}")

    if errors:
        print("\n".join(errors))
        return 1

    print(f"plugin.json OK: {len(skills)} skills")
    return 0


if __name__ == "__main__":
    sys.exit(main())
