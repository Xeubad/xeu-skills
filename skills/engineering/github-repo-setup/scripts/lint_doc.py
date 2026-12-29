#!/usr/bin/env python3
"""Mechanical checks for repository documentation.

Standard library only. Returns exit code 1 when there are critical findings
(or when --strict is set and there are warnings).
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

doc_types = ("auto", "readme", "concept", "task", "reference", "troubleshooting", "design")
html_tags = {
    "a", "abbr", "b", "blockquote", "br", "code", "dd", "details", "div", "dl", "dt",
    "em", "h1", "h2", "h3", "h4", "h5", "h6", "hr", "i", "iframe", "img", "input",
    "kbd", "label", "li", "link", "meta", "ol", "p", "picture", "pre", "script",
    "source", "span", "strong", "style", "sub", "summary", "sup", "svg", "table",
    "tbody", "td", "tfoot", "th", "thead", "tr", "ul", "video",
}
allowed_status = {"draft", "active", "needs-update", "deprecated"}
allowed_decision_status = {"proposed", "accepted", "rejected", "superseded"}
allowed_cadence = {"monthly", "quarterly", "biannually", "annually"}
cjk_re = re.compile(r"[\u3400-\u9fff]")
inline_code_re = re.compile(r"(`+)(.+?)\1")
link_re = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+[\"'][^)]*[\"'])?\)")
ref_link_re = re.compile(r"^\s*\[[^\]]+\]:\s*(\S+)")
heading_re = re.compile(r"^ {0,3}(#{1,6})\s*(.*?)\s*$")
fence_re = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
todo_re = re.compile(r"\b(?:TODO|TBD|FIXME)\b", re.IGNORECASE)
angle_placeholder_re = re.compile(r"(?<![A-Za-z0-9_`])<([A-Za-z][A-Za-z0-9 _./-]{0,40})>(?![A-Za-z0-9_`])")
pangu_re = re.compile(r"([\u3400-\u9fff])([A-Za-z0-9])|([A-Za-z0-9])([\u3400-\u9fff])")
table_sep_re = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$")
ref_field_re = re.compile(r"field|parameter|name|字段|参数|名称", re.IGNORECASE)
ref_required_groups = (
    ("Type/类型", re.compile(r"type|类型", re.IGNORECASE)),
    ("Required/必填", re.compile(r"required|必填", re.IGNORECASE)),
    ("Default/默认", re.compile(r"default|默认", re.IGNORECASE)),
    ("Description/说明", re.compile(r"description|说明|描述", re.IGNORECASE)),
)


class Finding:
    def __init__(self, file: str, line: int, severity: str, check: str, message: str):
        self.file = file
        self.line = line
        self.severity = severity
        self.check = check
        self.message = message

    def as_dict(self) -> dict:
        return {
            "file": self.file,
            "line": self.line,
            "severity": self.severity,
            "check": self.check,
            "message": self.message,
        }

    def __str__(self) -> str:
        return f"{self.file}:{self.line}: {self.severity}: {self.check}: {self.message}"


def strip_inline_code(line: str) -> str:
    return inline_code_re.sub("", line)


def strip_for_pangu(line: str) -> str:
    text = strip_inline_code(line)
    text = link_re.sub("", text)
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"<https?://[^>]+>", "", text)
    text = re.sub(r"<[^>]+>", "", text)
    return text


def split_table_row(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]


def scan_fences(lines: list[str], rel: str, findings: list[Finding]) -> set[int]:
    """Return 1-based line numbers that belong to fenced code blocks."""
    code_lines: set[int] = set()
    open_fence = None  # (char, length, open_line)
    for i, line in enumerate(lines, 1):
        m = fence_re.match(line)
        if open_fence is not None:
            code_lines.add(i)
            if m:
                marker, info = m.groups()
                if (
                    marker[0] == open_fence[0]
                    and len(marker) >= open_fence[1]
                    and info.strip() == ""
                ):
                    open_fence = None
            continue
        if m:
            marker, info = m.groups()
            open_fence = (marker[0], len(marker), i)
            code_lines.add(i)
            if info.strip() == "":
                findings.append(
                    Finding(rel, i, "warning", "code-fence-lang", "代码块缺少语言标注")
                )
    if open_fence is not None:
        findings.append(
            Finding(
                rel,
                open_fence[2],
                "critical",
                "fence-unclosed",
                "代码围栏没有闭合",
            )
        )
    return code_lines


def check_frontmatter(lines: list[str], rel: str, findings: list[Finding]) -> None:
    if not lines or lines[0].strip() != "---":
        return
    end = None
    for idx in range(1, min(len(lines), 60)):
        if lines[idx].strip() == "---":
            end = idx
            break
    if end is None:
        findings.append(
            Finding(rel, 1, "warning", "frontmatter", "frontmatter 缺少结束的 ---")
        )
        return
    for idx in range(1, end):
        line = lines[idx].strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip().strip("\"'")
        if not value:
            continue
        lineno = idx + 1
        if key == "status" and value not in allowed_status:
            findings.append(
                Finding(rel, lineno, "warning", "frontmatter", f"未知的 status: {value}")
            )
        elif key == "decision_status" and value not in allowed_decision_status:
            findings.append(
                Finding(
                    rel, lineno, "warning", "frontmatter",
                    f"未知的 decision_status: {value}",
                )
            )
        elif key == "review_cadence" and value not in allowed_cadence:
            findings.append(
                Finding(
                    rel, lineno, "warning", "frontmatter",
                    f"未知的 review_cadence: {value}",
                )
            )
        elif key == "last_updated":
            try:
                _dt.date.fromisoformat(value)
            except ValueError:
                findings.append(
                    Finding(
                        rel, lineno, "warning", "frontmatter",
                        "last_updated 不是 YYYY-MM-DD 日期",
                    )
                )


def check_links(
    lines: list[str], code_lines: set[int], base: Path, rel: str, findings: list[Finding]
) -> None:
    for i, line in enumerate(lines, 1):
        if i in code_lines:
            continue
        text = strip_inline_code(line)
        targets = [m.group(1) for m in link_re.finditer(text)]
        ref = ref_link_re.match(text)
        if ref:
            targets.append(ref.group(1))
        for raw_target in targets:
            target = raw_target.strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1].strip()
            if not target or target.startswith(("#", "/", "//")):
                continue
            if re.match(r"^(?:https?|mailto|tel|javascript|data):", target, re.I):
                continue
            if "<" in target or ">" in target or "{" in target or "}" in target:
                continue
            path_part = unquote(target.split("#", 1)[0].split("?", 1)[0])
            if not path_part:
                continue
            candidate = (base / path_part).resolve()
            if not candidate.exists():
                findings.append(
                    Finding(
                        rel, i, "warning", "broken-link",
                        f"本地链接指向不存在的文件: {target}",
                    )
                )


def check_headings_and_placeholders(
    lines: list[str], code_lines: set[int], rel: str, findings: list[Finding]
) -> list[tuple[int, str]]:
    headings: list[tuple[int, str]] = []
    h1_count = 0
    for i, line in enumerate(lines, 1):
        if i in code_lines:
            continue
        text = strip_inline_code(line)
        heading = heading_re.match(text)
        if heading:
            level = len(heading.group(1))
            title = heading.group(2).strip().rstrip("#").strip()
            headings.append((level, title))
            if level == 1:
                h1_count += 1
            if not title:
                findings.append(
                    Finding(rel, i, "warning", "heading-empty", "标题内容为空")
                )

        for match in todo_re.finditer(text):
            findings.append(
                Finding(
                    rel, i, "critical", "placeholder",
                    f"存在未填的占位词: {match.group(0)}",
                )
            )
            break

        for match in angle_placeholder_re.finditer(text):
            token = match.group(1).strip()
            if token.lower() in html_tags:
                continue
            if "@" in token or "://" in token:
                continue
            findings.append(
                Finding(
                    rel, i, "critical", "placeholder",
                    f"存在未填的占位符: <{token}>",
                )
            )
            break

    if h1_count == 0:
        findings.append(Finding(rel, 1, "warning", "heading-h1", "没有找到 H1 标题"))
    elif h1_count > 1:
        findings.append(
            Finding(rel, 1, "warning", "heading-h1", f"找到 {h1_count} 个 H1，建议只保留一个")
        )
    return headings


def check_pangu(
    lines: list[str], code_lines: set[int], lang: str, rel: str, findings: list[Finding]
) -> None:
    if lang in ("en", "other"):
        return
    if lang == "auto":
        full_text = "\n".join(line for i, line in enumerate(lines, 1) if i not in code_lines)
        if not cjk_re.search(full_text):
            return
    for i, line in enumerate(lines, 1):
        if i in code_lines:
            continue
        if table_sep_re.match(line):
            continue
        text = strip_for_pangu(line)
        if pangu_re.search(text):
            findings.append(
                Finding(
                    rel, i, "warning", "pangu-spacing",
                    "中文与英文/数字之间缺少空格",
                )
            )


def check_tables(
    lines: list[str], code_lines: set[int], doc_type: str, rel: str, findings: list[Finding]
) -> None:
    i = 0
    ref_tables = 0
    n = len(lines)
    while i < n:
        lineno = i + 1
        if lineno in code_lines or "|" not in lines[i] or i + 1 >= n:
            i += 1
            continue
        if table_sep_re.match(lines[i + 1]) is None:
            i += 1
            continue
        header = split_table_row(lines[i])
        if any(cell == "" for cell in header):
            findings.append(
                Finding(rel, lineno, "warning", "table-cells", "表头存在空单元格")
            )
        if doc_type == "reference" and ref_field_re.search(" ".join(header)):
            ref_tables += 1
            header_text = " ".join(header)
            missing = [
                label
                for label, pattern in ref_required_groups
                if not pattern.search(header_text)
            ]
            if missing:
                findings.append(
                    Finding(
                        rel, lineno, "warning", "reference-columns",
                        "参数表缺少列: " + "、".join(missing),
                    )
                )
        j = i + 2
        while j < n and j + 1 not in code_lines and "|" in lines[j] and lines[j].strip():
            cells = split_table_row(lines[j])
            row_line = j + 1
            if len(cells) != len(header):
                findings.append(
                    Finding(
                        rel, row_line, "warning", "table-columns",
                        f"表格列数不一致: 表头 {len(header)} 列，本行 {len(cells)} 列",
                    )
                )
            if any(cell == "" for cell in cells):
                findings.append(
                    Finding(rel, row_line, "warning", "table-cells", "表格存在空单元格")
                )
            j += 1
        i = j
    if doc_type == "reference" and ref_tables == 0:
        findings.append(
            Finding(
                rel, 1, "warning", "reference-table",
                "参考文档未找到参数表（字段/参数列）",
            )
        )


def check_design_sections(
    headings: list[tuple[int, str]], rel: str, findings: list[Finding]
) -> None:
    joined = "\n".join(title for _, title in headings)
    if not re.search(r"alternativ|备选|方案对比|方案比较|options considered", joined, re.I):
        findings.append(
            Finding(rel, 1, "warning", "design-sections", "设计文档缺少备选方案小节")
        )
    if not re.search(r"\bdecision\b|决策|决定", joined, re.I):
        findings.append(
            Finding(rel, 1, "warning", "design-sections", "设计文档缺少决策小节")
        )


def lint_file(path: Path, display: str, doc_type: str, lang: str) -> list[Finding]:
    findings: list[Finding] = []
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        findings.append(Finding(display, 1, "critical", "read", f"无法读取文件: {exc}"))
        return findings
    if not raw.strip():
        findings.append(Finding(display, 1, "critical", "empty-file", "文档为空"))
        return findings
    lines = raw.splitlines()
    code_lines = scan_fences(lines, display, findings)
    check_frontmatter(lines, display, findings)
    check_links(lines, code_lines, path.parent, display, findings)
    headings = check_headings_and_placeholders(lines, code_lines, display, findings)
    check_pangu(lines, code_lines, lang, display, findings)
    check_tables(lines, code_lines, doc_type, display, findings)
    if doc_type == "design":
        check_design_sections(headings, display, findings)
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="检查仓库文档的机械质量门禁")
    parser.add_argument("files", nargs="+", help="要检查的 Markdown 文件")
    parser.add_argument("--type", choices=doc_types, default="auto", help="文档类型")
    parser.add_argument(
        "--lang", choices=("auto", "zh", "en", "other"), default="auto",
        help="文档语言（other 跳过中文排版检查）",
    )
    parser.add_argument("--strict", action="store_true", help="警告也作为失败")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args(argv)

    all_findings: list[Finding] = []
    for raw_path in args.files:
        path = Path(raw_path)
        findings = lint_file(path, raw_path, args.type, args.lang)
        findings.sort(key=lambda f: (f.line, f.severity, f.check))
        all_findings.extend(findings)

    critical = sum(1 for f in all_findings if f.severity == "critical")
    warning = sum(1 for f in all_findings if f.severity == "warning")
    failed = critical > 0 or (args.strict and warning > 0)

    if args.json:
        payload = {
            "files": args.files,
            "findings": [f.as_dict() for f in all_findings],
            "critical": critical,
            "warning": warning,
            "passed": not failed,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for finding in all_findings:
            print(finding)
        if all_findings:
            print()
        status = "FAIL" if failed else "PASS"
        print(f"{status}: {critical} critical, {warning} warning")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
