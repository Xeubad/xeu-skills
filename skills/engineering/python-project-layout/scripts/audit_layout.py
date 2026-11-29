#!/usr/bin/env python3
"""Python 项目结构体检。

用法:
    python3 audit_layout.py [项目根目录] [--strict] [--max-lines 400] [--max-dir-files 15]

--strict: 出现"违规"级问题时返回 1（适合放进 pre-commit / CI）。
只用标准库，Python 3.8+ 可运行。
"""
import argparse
import ast
import sys
from collections import Counter
from pathlib import Path

SKIP_DIRS = {
    ".git", ".venv", "venv", "env", "__pycache__", ".mypy_cache", ".pytest_cache",
    ".ruff_cache", "node_modules", "build", "dist", ".scratch", ".tox", ".nox",
    "site-packages", ".idea", ".vscode", ".eggs",
}
UTIL_NAMES = {"utils", "util", "helpers", "helper", "common", "misc", "tools", "stuff", "functions"}
ROOT_ALLOWED = {"setup.py", "conftest.py", "noxfile.py", "manage.py"}
NON_SRC_DIRS = {"tests", "test", "scripts", "notebooks", "docs", "examples"}
LAYERS = {"domain", "services", "adapters", "entrypoints"}
# 每一层不允许 import 的层
FORBIDDEN = {
    "domain": {"services", "adapters", "entrypoints"},
    "services": {"entrypoints"},
    "adapters": {"services", "entrypoints"},
}


def iter_py(root):
    for p in sorted(root.rglob("*.py")):
        rel = p.relative_to(root)
        if any(part in SKIP_DIRS or part.endswith(".egg-info") for part in rel.parts[:-1]):
            continue
        yield p, rel


def module_parts(rel_to_src):
    parts = list(rel_to_src.with_suffix("").parts)
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return parts


def layer_of(parts):
    for p in parts[1:]:
        if p in LAYERS:
            return p
    return None


def import_targets(tree, mod_parts, is_init):
    """返回 [(行号, 被导入模块的 parts)]，相对导入会被解析成绝对路径。"""
    out = []
    pkg = mod_parts if is_init else mod_parts[:-1]
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                out.append((node.lineno, a.name.split(".")))
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = pkg[: len(pkg) - (node.level - 1)] if node.level > 1 else list(pkg)
            else:
                base = []
            target = base + (node.module.split(".") if node.module else [])
            out.append((node.lineno, target))
            for a in node.names:
                if a.name != "*":
                    out.append((node.lineno, target + [a.name]))
    return out


def env_uses(tree):
    lines = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr in {"environ", "getenv"}:
            if isinstance(node.value, ast.Name) and node.value.id == "os":
                lines.append(node.lineno)
        elif isinstance(node, ast.ImportFrom) and node.module == "os":
            if any(a.name in {"environ", "getenv"} for a in node.names):
                lines.append(node.lineno)
    return sorted(set(lines))


def main():
    ap = argparse.ArgumentParser(description="Python 项目结构体检")
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--strict", action="store_true", help="有违规时返回 1")
    ap.add_argument("--max-lines", type=int, default=400)
    ap.add_argument("--max-dir-files", type=int, default=15)
    args = ap.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"不是目录: {root}")
        return 2

    src_root = root / "src" if (root / "src").is_dir() else root
    violations, warnings, info = [], [], []

    # 项目级检查
    if not (root / "pyproject.toml").exists():
        warnings.append("缺少 pyproject.toml（依赖和工具配置没有统一入口）")
    if src_root == root:
        warnings.append("没有使用 src layout（建议源码放在 src/<包名>/）")
    if not any((root / n).exists() for n in ("AGENTS.md", "CLAUDE.md")):
        warnings.append("缺少 AGENTS.md / CLAUDE.md（agent 不知道新代码该放哪）")
    if not (root / "docs" / "layout.md").exists():
        warnings.append("缺少 docs/layout.md（结构规则没有写下来）")

    files = list(iter_py(root))
    if not files:
        print(f"{root} 下没有 .py 文件 → 建议走\"开工前规划\"模式")
        return 0

    test_stems = set()
    for p, rel in files:
        if rel.parts[0] in {"tests", "test"} or p.name.startswith("test_") or p.stem.endswith("_test"):
            s = p.stem
            test_stems.add(s[5:] if s.startswith("test_") else s[:-5] if s.endswith("_test") else s)

    dir_counts = Counter()
    untested = []
    for p, rel in files:
        dir_counts[str(rel.parent)] += 1
        top = rel.parts[0] if len(rel.parts) > 1 else None
        in_src = top is None or top not in NON_SRC_DIRS
        is_test = top in {"tests", "test"} or p.name.startswith("test_")

        # 根目录散落
        if len(rel.parts) == 1 and p.name not in ROOT_ALLOWED:
            violations.append(f"根目录散落文件: {rel}（移到 src/、scripts/ 或 .scratch/）")

        # utils 垃圾堆
        if p.stem.lower() in UTIL_NAMES and not is_test:
            violations.append(f"utils 类文件: {rel}（按用途拆分并就近放置）")

        try:
            text = p.read_text(encoding="utf-8", errors="replace")
            tree = ast.parse(text)
        except SyntaxError as e:
            warnings.append(f"语法错误，跳过分析: {rel}:{e.lineno}")
            continue

        n_lines = text.count("\n") + 1
        if n_lines > args.max_lines:
            warnings.append(f"文件过长: {rel}（{n_lines} 行 > {args.max_lines}，按职责拆分）")

        if not in_src or is_test:
            continue

        # 散落的 os.environ
        if p.stem not in {"config", "settings"}:
            env_lines = env_uses(tree)
            if env_lines:
                violations.append(
                    f"os.environ 散落: {rel} 第 {', '.join(map(str, env_lines[:5]))} 行（统一放进 config.py）"
                )

        # 缺测试
        if p.stem not in {"__init__", "__main__", "config", "settings", "conftest"} and p.stem not in test_stems:
            untested.append(str(rel))

        # 反向依赖
        try:
            rel_src = p.relative_to(src_root)
        except ValueError:
            continue
        mparts = module_parts(rel_src)
        my_layer = layer_of(mparts)
        if not my_layer or my_layer not in FORBIDDEN or not mparts:
            continue
        seen = set()
        for lineno, target in import_targets(tree, mparts, p.stem == "__init__"):
            if not target or target[0] != mparts[0]:
                continue
            t_layer = layer_of(target)
            if t_layer in FORBIDDEN[my_layer] and (lineno, t_layer) not in seen:
                seen.add((lineno, t_layer))
                violations.append(
                    f"反向依赖: {rel}:{lineno} {my_layer} → {t_layer}（{'.'.join(target)}）"
                )

    for d, c in dir_counts.items():
        if c > args.max_dir_files:
            warnings.append(f"目录过挤: {d}/ 有 {c} 个 .py（考虑按功能分子包）")

    src_files = sum(1 for p, rel in files if (len(rel.parts) == 1 or rel.parts[0] not in NON_SRC_DIRS))
    info.append(f"共 {len(files)} 个 .py，其中源码 {src_files} 个，测试 {len(test_stems)} 个")
    info.append(f"源码根: {src_root.relative_to(root) if src_root != root else '.'}")
    top_dirs = Counter(rel.parts[0] if len(rel.parts) > 1 else "." for _, rel in files)
    info.append("顶层分布: " + ", ".join(f"{k}={v}" for k, v in top_dirs.most_common()))

    print(f"== Python 结构体检: {root}\n")
    for line in info:
        print("  " + line)
    print(f"\n== 违规 ({len(violations)})")
    for v in violations:
        print("  ✗ " + v)
    print(f"\n== 警告 ({len(warnings)})")
    for w in warnings:
        print("  ! " + w)
    if untested:
        print(f"\n== 没有对应测试的模块 ({len(untested)})")
        for u in untested[:30]:
            print("  - " + u)
        if len(untested) > 30:
            print(f"  ... 还有 {len(untested) - 30} 个")

    print()
    if not violations:
        print("结论: 没有违规 ✓")
    else:
        print(f"结论: {len(violations)} 项违规，建议按 SKILL.md 模式 B 制定迁移计划")
    return 1 if (args.strict and violations) else 0


if __name__ == "__main__":
    sys.exit(main())
