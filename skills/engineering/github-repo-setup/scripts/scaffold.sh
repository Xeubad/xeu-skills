#!/bin/bash
# 用法: scaffold.sh <仓库名> <技术栈> <许可证> "<简介>"
# 例: scaffold.sh my-tool python MIT "我的命令行工具"
# 技术栈: python | node | go | generic
# 许可证: MIT | Apache-2.0 | GPL-3.0 | BSD-3-Clause
# 在当前目录生成仓库骨架；已存在的文件会跳过，不覆盖。
set -euo pipefail

if [ "$#" -lt 4 ]; then
  echo "用法: $(basename "$0") <仓库名> <技术栈> <许可证> \"<简介>\"" >&2
  echo "技术栈: python | node | go | generic" >&2
  echo "许可证: MIT | Apache-2.0 | GPL-3.0 | BSD-3-Clause" >&2
  exit 1
fi

python3 - "$@" <<'PY'
import os
import re
import subprocess
import sys
import textwrap
import urllib.request
from datetime import date
from pathlib import Path

args = sys.argv[1:]
if len(args) < 4:
    sys.exit("参数不足")
repo = args[0].strip()
stack = args[1].strip().lower()
license_id = args[2].strip()
description = " ".join(args[3:]).strip()

STACKS = ("python", "node", "go", "generic")
LICENSE_KEYS = {
    "MIT": "mit",
    "Apache-2.0": "apache-2.0",
    "GPL-3.0": "gpl-3.0",
    "BSD-3-Clause": "bsd-3-clause",
}
if stack not in STACKS:
    sys.exit(f"不支持的技术栈: {stack}（可选: {', '.join(STACKS)}）")
if license_id not in LICENSE_KEYS:
    sys.exit(f"不支持的许可证: {license_id}（可选: {', '.join(LICENSE_KEYS)}）")
if not repo:
    sys.exit("仓库名不能为空")
if not description:
    sys.exit("简介不能为空")


def run_quiet(cmd, timeout=15):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if p.returncode == 0:
            return p.stdout.strip()
    except Exception:
        pass
    return ""


def detect_owner():
    env_owner = os.environ.get("GITHUB_OWNER", "").strip()
    if env_owner:
        return env_owner
    login = run_quiet(["gh", "api", "user", "--jq", ".login"])
    if login:
        return login
    remote = run_quiet(["git", "remote", "get-url", "origin"])
    m = re.search(r"github\.com[:/]([^/]+)/", remote)
    if m:
        return m.group(1)
    return "OWNER"


def fetch(url, timeout=25):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "github-repo-setup-scaffold",
            "Accept": "application/vnd.github+json,text/plain;q=0.9,*/*;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8")


def strip_frontmatter(text):
    if text.startswith("---\n"):
        parts = text.split("---\n", 2)
        if len(parts) == 3:
            return parts[2].lstrip("\n")
    return text


def fill(text, values):
    for key, value in values.items():
        text = text.replace(f"@@{key}@@", str(value))
    if not text.endswith("\n"):
        text += "\n"
    return text


owner = detect_owner()
author = run_quiet(["git", "config", "user.name"]) or "TODO: 维护者姓名"
email = run_quiet(["git", "config", "user.email"]) or "TODO: 维护者邮箱"
year = str(date.today().year)
contact = email if not email.startswith("TODO") else "请通过仓库 Issues 联系维护者"

# ---- 外部模板：许可证与行为准则 ----
try:
    raw_license = fetch(
        f"https://raw.githubusercontent.com/github/choosealicense.com/gh-pages/_licenses/{LICENSE_KEYS[license_id]}.txt"
    )
except Exception as exc:
    sys.exit(f"无法下载 {license_id} 许可证文本: {exc}\n请联网后重试，或手动创建 LICENSE。")
license_text = strip_frontmatter(raw_license)
for token in ("[fullname]", "[name of copyright owner]"):
    license_text = license_text.replace(token, author)
for token in ("[year]", "[yyyy]"):
    license_text = license_text.replace(token, year)

try:
    raw_coc = fetch(
        "https://raw.githubusercontent.com/ContributorCovenant/contributor_covenant/master/content/version/2/1/code_of_conduct.md"
    )
except Exception as exc:
    sys.exit(f"无法下载 Contributor Covenant 2.1: {exc}\n请联网后重试，或手动创建 CODE_OF_CONDUCT.md。")
coc_text = strip_frontmatter(raw_coc).replace("[INSERT CONTACT METHOD]", contact)

STACK_INFO = {
    "python": {
        "env": "- Python 3.11+\n- Git",
        "install": 'python3 -m venv .venv\nsource .venv/bin/activate\npip install -e ".[dev]"',
        "dev": "- 运行测试：`pytest`\n- 静态检查：`ruff check . && ruff format --check .`",
        "agents_commands": "- 安装依赖：`pip install -e \".[dev]\"`\n- 运行测试：`pytest`\n- 静态检查：`ruff check . && ruff format --check .`",
        "dependabot": "  - package-ecosystem: pip\n    directory: /\n    schedule:\n      interval: weekly\n    open-pull-requests-limit: 5\n",
    },
    "node": {
        "env": "- Node.js 22+\n- npm（或按项目实际使用 pnpm）",
        "install": "npm install",
        "dev": "- 运行测试：`npm test`\n- 构建：`npm run build`",
        "agents_commands": "- 安装依赖：`npm ci`\n- 运行测试：`npm test`\n- 构建：`npm run build`",
        "dependabot": "  - package-ecosystem: npm\n    directory: /\n    schedule:\n      interval: weekly\n    open-pull-requests-limit: 5\n",
    },
    "go": {
        "env": "- Go（版本见 `go.mod`）",
        "install": "go mod download",
        "dev": "- 运行测试：`go test ./...`\n- 静态检查：`go vet ./...`\n- 构建：`go build ./...`",
        "agents_commands": "- 安装依赖：`go mod download`\n- 运行测试：`go test ./...`\n- 静态检查：`go vet ./...`\n- 构建：`go build ./...`",
        "dependabot": "  - package-ecosystem: gomod\n    directory: /\n    schedule:\n      interval: weekly\n    open-pull-requests-limit: 5\n",
    },
    "generic": {
        "env": "- TODO",
        "install": "TODO",
        "dev": "- TODO",
        "agents_commands": "- TODO：补充安装、测试和构建命令",
        "dependabot": "",
    },
}
info = STACK_INFO[stack]

values = {
    "OWNER": owner,
    "REPO": repo,
    "DESC": description,
    "AUTHOR": author,
    "EMAIL": email,
    "YEAR": year,
    "LICENSE": license_id,
    "ENV_REQ": info["env"],
    "INSTALL": info["install"],
    "DEV": info["dev"],
    "AGENTS_COMMANDS": info["agents_commands"],
    "DEPENDABOT_ECOSYSTEMS": info["dependabot"],
}

GITIGNORE = {
    "python": """\
__pycache__/
*.py[cod]
*.egg-info/
.venv/
venv/
.env
.env.*
!.env.example
.pytest_cache/
.ruff_cache/
.coverage
htmlcov/
build/
dist/
.scratch/
*.local.*
.env.local
""",
    "node": """\
node_modules/
dist/
build/
coverage/
.env
.env.*
!.env.example
.scratch/
*.local.*
.env.local
""",
    "go": """\
*.exe
*.test
*.out
dist/
bin/
.env
.env.*
!.env.example
.scratch/
*.local.*
.env.local
""",
    "generic": """\
.DS_Store
.env
.env.*
!.env.example
.scratch/
*.local.*
.env.local
""",
}[stack]

README = textwrap.dedent("""\
    # @@REPO@@

    [![License](https://img.shields.io/github/license/@@OWNER@@/@@REPO@@?style=flat-square)](LICENSE)
    [![CI](https://github.com/@@OWNER@@/@@REPO@@/actions/workflows/ci.yml/badge.svg)](https://github.com/@@OWNER@@/@@REPO@@/actions/workflows/ci.yml)
    [![Last Commit](https://img.shields.io/github/last-commit/@@OWNER@@/@@REPO@@?style=flat-square)](https://github.com/@@OWNER@@/@@REPO@@/commits/main)
    [![Issues](https://img.shields.io/github/issues/@@OWNER@@/@@REPO@@?style=flat-square)](https://github.com/@@OWNER@@/@@REPO@@/issues)
    [![Pull Requests](https://img.shields.io/github/issues-pr/@@OWNER@@/@@REPO@@?style=flat-square)](https://github.com/@@OWNER@@/@@REPO@@/pulls)
    [![Stars](https://img.shields.io/github/stars/@@OWNER@@/@@REPO@@?style=flat-square)](https://github.com/@@OWNER@@/@@REPO@@/stargazers)

    @@DESC@@

    ## 功能特性

    - TODO

    ## 快速开始

    ### 环境要求

    @@ENV_REQ@@

    ### 安装

    ```bash
    @@INSTALL@@
    ```

    ## 开发

    @@DEV@@

    ## 贡献

    见 [CONTRIBUTING.md](CONTRIBUTING.md) 和 [AGENTS.md](AGENTS.md)。

    ## 许可证

    @@LICENSE@@，见 [LICENSE](LICENSE)。
""")

CONTRIBUTING = textwrap.dedent("""\
    # 贡献指南

    感谢参与本项目。提交前请先阅读 [AGENTS.md](AGENTS.md)。

    ## 开发流程

    1. 从 `main` 创建分支：`feat/...`、`fix/...`、`docs/...`、`chore/...`
    2. 使用 Conventional Commits 提交，提交前确认本地测试和构建通过
    3. 推送分支并创建 PR，标题和正文使用中文，写清改动内容、测试说明和 Breaking Changes
    4. 等待 CI 全绿后再合并；使用 Merge Commit

    ## 本地检查

    @@DEV@@

    ## 报告问题

    使用仓库的 Issue 模板；安全问题请按 [SECURITY.md](SECURITY.md) 私下报告。
""")

SECURITY = textwrap.dedent("""\
    # 安全策略

    ## 支持的版本

    | 版本 | 是否支持 |
    |------|----------|
    | 最新版本 | 是 |
    | 更早版本 | 否 |

    ## 报告漏洞

    请不要通过公开 Issue 报告安全问题。请发送邮件至 @@EMAIL@@，或通过仓库的
    Security → Report a vulnerability 私下提交。

    报告时请尽量包含：影响范围、复现步骤、受影响的版本，以及可能的修复建议。
    我们会尽快确认收到，并在修复后公开致谢（如你愿意）。
""")

CHANGELOG = textwrap.dedent("""\
    # Changelog

    本文件记录项目的显著改动，格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，
    版本号遵循 [Semantic Versioning](https://semver.org/lang/zh-CN/)。Git 标签与 GitHub Release
    使用三段式 `vX.Y.Z`（不带前导零），首次正式发版默认 `v0.1.0`，具体增量由 Agent 按
    `AGENTS.md` 规则决定。

    ## [Unreleased]
""")

AGENTS = textwrap.dedent("""\
    # AGENTS.md — @@REPO@@ 仓库规则

    本文件供在此仓库工作的 AI Agent 阅读。用户未明确指定的细节，按这里的约定执行。

    ## 项目命令

    @@AGENTS_COMMANDS@@

    ## 日常改动流程

    - 不直接向 `main` 推送；改动走分支 → Conventional Commits 提交 → PR → CI 全绿 → Merge Commit。
    - PR 标题和正文使用中文；分支保护要求 `ci` 汇总检查通过。
    - 合并后核对合并 SHA，以及 `main` 上最新 GitHub Actions 是否成功。
    - 修改用户行为、公开接口或配置项时，同步更新 README 和测试。
    - 公开仓库不提交密钥、token、真实业务数据或本地私有配置。

    ## 版本号规则（Agent 自主决定）

    正式版本统一使用三段式 SemVer：Git 标签和 GitHub Release 使用 `vX.Y.Z`，包内版本文件（如
    `package.json`、`pyproject.toml`、扩展清单等）使用 `X.Y.Z`；三个版本段都不能省略。`X`、`Y`、`Z`
    都是非负整数，**不带前导零**；`Z` 不补零（例如 `0.2.2`、`0.2.10`、`0.2.100`），不设 `999`
    上限，超过后自然增长为四位。

    **首次发版**：仓库此前没有任何版本 tag（包括新仓库，或代码已完成但尚未发版）时，首个正式版本默认
    `v0.1.0` / `0.1.0`，不因已有代码数量或已合并 PR 数量跳到更高版本。

    日常 AI 迭代不递增版本号，也不自动发版；改动先累积在 `CHANGELOG.md` 的 `[Unreleased]` 中。
    只有用户要求发版或明确授权发布时，才由 Agent 根据上一个版本以来的变更自行决定 `X.Y.Z`，
    不需要再询问用户选择具体数字：

    - 破坏性变更或不兼容改动：递增 `X`，并将 `Y`、`Z` 归零；
    - 新增向后兼容的功能：递增 `Y`，并将 `Z` 归零；
    - 修复、文档、CI、依赖升级、重构等：递增 `Z`。

    发版时必须同步更新所有版本面：

    1. 包版本文件
    2. README 顶部的版本徽章（如项目有）
    3. `CHANGELOG.md`：将 `[Unreleased]` 整理为 `[X.Y.Z] - YYYY-MM-DD`

    发版前必须运行测试和构建。版本提交使用 `chore: release vX.Y.Z`，并在通过 CI 的发布提交上创建
    annotated tag `vX.Y.Z`；推送 tag 后，用 `CHANGELOG.md` 中对应版本段落创建 GitHub Release，标题为 `vX.Y.Z`。

    已推送的 tag 和版本提交不重写、不移动、不删除（除非用户明确要求）。不要未经用户要求自行创建 release 或递增版本号。
""")

BUG_REPORT = textwrap.dedent("""\
    ---
    name: Bug report
    about: 报告一个 Bug
    title: "[Bug] "
    labels: bug
    ---

    ### 问题描述

    <!-- 清楚描述遇到的问题 -->

    ### 复现步骤

    1.
    2.

    ### 期望行为

    <!-- 你预期会发生什么 -->

    ### 实际行为

    <!-- 实际发生了什么；有报错请贴日志 -->

    ### 环境

    - 版本：
    - 操作系统：
""")

FEATURE_REQUEST = textwrap.dedent("""\
    ---
    name: Feature request
    about: 提出新功能或改进建议
    title: "[Feature] "
    labels: enhancement
    ---

    ### 使用场景

    <!-- 这个功能解决什么问题 -->

    ### 期望方案

    <!-- 你希望如何实现 -->

    ### 备选方案

    <!-- 是否有其他可行方案 -->
""")

ISSUE_CONFIG = textwrap.dedent("""\
    blank_issues_enabled: false
    contact_links:
      - name: 报告安全问题
        url: https://github.com/@@OWNER@@/@@REPO@@/security/advisories/new
        about: 请通过 GitHub 私密漏洞报告提交安全问题，不要公开 Issue。
""")

PR_TEMPLATE = textwrap.dedent("""\
    ## 改动内容

    -

    ## 测试说明

    - [ ] 已运行测试
    - [ ] 已补充或确认测试覆盖

    ## Breaking Changes

    - 无 / 说明

    ## 相关 Issue

    Closes #

    <!-- 提交时标题写成 Conventional Commits，正文和测试说明写进这里 -->
""")

DEPENDABOT = textwrap.dedent("""\
    version: 2
    updates:
      - package-ecosystem: github-actions
        directory: /
        schedule:
          interval: weekly
        open-pull-requests-limit: 5
    @@DEPENDABOT_ECOSYSTEMS@@
""")

CI_WORKFLOWS = {
    "python": """\
name: CI
on:
  push:
    branches: [main]
  pull_request:
permissions:
  contents: read
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
jobs:
  build:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        python-version: ["3.11", "3.12", "3.13"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
      - name: Install
        run: pip install -e ".[dev]"
      - name: Lint
        run: ruff check . && ruff format --check .
      - name: Test
        run: pytest
  ci:
    if: always()
    needs: build
    runs-on: ubuntu-latest
    steps:
      - run: test "${{ needs.build.result }}" = success
""",
    "node": """\
name: CI
on:
  push:
    branches: [main]
  pull_request:
permissions:
  contents: read
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
jobs:
  build:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        # 生成后按 endoflife.date 核对，只保留仍在维护的 Node 版本
        node-version: [22, 24]
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with:
          node-version: ${{ matrix.node-version }}
          cache: npm
      - run: npm ci
      - run: npm run lint --if-present
      - run: npm test
      - run: npm run build --if-present
  ci:
    if: always()
    needs: build
    runs-on: ubuntu-latest
    steps:
      - run: test "${{ needs.build.result }}" = success
""",
    "go": """\
name: CI
on:
  push:
    branches: [main]
  pull_request:
permissions:
  contents: read
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with:
          go-version-file: go.mod
      - run: go vet ./...
      - run: go test ./...
      - run: go build ./...
  ci:
    if: always()
    needs: build
    runs-on: ubuntu-latest
    steps:
      - run: test "${{ needs.build.result }}" = success
""",
    "generic": """\
name: CI
on:
  push:
    branches: [main]
  pull_request:
permissions:
  contents: read
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Check required files
        run: test -f README.md
  ci:
    if: always()
    needs: build
    runs-on: ubuntu-latest
    steps:
      - run: test "${{ needs.build.result }}" = success
""",
}

files = {
    ".gitignore": GITIGNORE,
    "LICENSE": license_text,
    "README.md": fill(README, values),
    "CONTRIBUTING.md": fill(CONTRIBUTING, values),
    "SECURITY.md": fill(SECURITY, values),
    "CHANGELOG.md": CHANGELOG,
    "CODE_OF_CONDUCT.md": coc_text,
    "AGENTS.md": fill(AGENTS, values),
    ".github/ISSUE_TEMPLATE/bug_report.md": BUG_REPORT,
    ".github/ISSUE_TEMPLATE/feature_request.md": FEATURE_REQUEST,
    ".github/ISSUE_TEMPLATE/config.yml": fill(ISSUE_CONFIG, values),
    ".github/PULL_REQUEST_TEMPLATE.md": PR_TEMPLATE,
    ".github/dependabot.yml": fill(DEPENDABOT, values),
    ".github/workflows/ci.yml": CI_WORKFLOWS[stack],
}

written, skipped = [], []
for rel, content in files.items():
    path = Path(rel)
    if path.exists():
        skipped.append(rel)
        continue
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content if content.endswith("\n") else content + "\n", encoding="utf-8")
    written.append(rel)

print(f"已生成 {len(written)} 个文件：")
for rel in written:
    print(f"  + {rel}")
if skipped:
    print(f"跳过已存在的 {len(skipped)} 个文件（未覆盖）：")
    for rel in skipped:
        print(f"  = {rel}")
if owner == "OWNER":
    print("提示：README 和 Issue 配置里的 OWNER 占位符需要替换为 GitHub 用户名。")
if stack == "node":
    print("提示：Node 项目需要补充 package.json 和 lockfile；若使用 pnpm，请把 CI 改为 pnpm/action-setup@v6。")
if stack in ("python", "go"):
    print(f"提示：请补充 {stack} 项目的依赖清单，以便 CI 直接运行。")
print("下一步：检查生成内容，执行密钥扫描，然后按 SKILL.md 第 3 步创建远程仓库。")
PY
