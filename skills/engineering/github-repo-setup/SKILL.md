---
name: github-repo-setup
description: Use when creating or formalizing a GitHub repository (scaffold, README badges, LICENSE, CHANGELOG, CI, labels, branch protection) or writing/reviewing repository documentation in any language: README, design docs (RFC/ADR), runbooks, reference/API docs, troubleshooting guides. Covers evidence levels, templates, quality checks, docs-as-code maintenance, and multilingual docs (Chinese/English/other); local release process delegates to release-skills. 用于新建或规范 GitHub 仓库（骨架、README 徽章、许可证、变更日志、CI、标签、分支保护），以及用任意语言撰写或审查仓库文档：README、设计文档（RFC/ADR）、运行手册、参考/API 文档、故障排查文档；涵盖取证分级、模板、质量门禁、文档维护和多语言支持。本地发版流程交给 release-skills。触发词：github repo setup, 新建仓库, 发布到 GitHub, 配置 CI, 分支保护, Actions 发版, README, 写文档, 设计文档, RFC, ADR, 文档审查, runbook, API 文档。
---

# GitHub 新项目规范流程

按顺序走五步：
0. 预检：身份、认证、网络
1. 问清楚：仓库名、可见性、技术栈、许可证
2. 本地骨架：`scripts/scaffold.sh`
3. 远程仓库：创建、首次推送、设置、标签、分支保护
4. 日常改动：分支 → 提交 → PR → 合并 → 核对
5. 发版：判断时机，按三段式版本规则调用 `release-skills` 执行

`<skill>` 指本技能目录。本机的 `gh` 偶尔会卡住，所以每个 `gh` 调用都要加超时。超时函数定义在 `<skill>/scripts/timeout.sh`：
```bash
source <skill>/scripts/timeout.sh   # 或把 timeout.sh 的内容贴到这里
```
用法：`timeout_run 30 gh repo view`。超时会以 142 退出。超时后不要反复重试，先回第 0 步检查网络。

## 和其他规则的关系
- 本机长期规则优先：PR 标题和正文默认用中文；仓库已有其他文档语言或用户明确指定时跟随该语言。合并进主分支前必须先 commit；合并后要核对合并 SHA 和 main 上的 Actions。
- **文档写作归本技能**：README、设计文档（RFC/ADR）、运行手册、参考文档和故障排查的写法见 [references/documentation-writing.md](references/documentation-writing.md)，骨架见 [references/doc-templates.md](references/doc-templates.md)；不要默认所有仓库文档都用中文。
- `Xeubad/oh-mygo-music` 有自己的发布流程（"创建 commit"就是发布），不用本技能。
- 写 PR 正文时，如果有 `中文PR说明整理` 技能就用它；Python 项目的目录结构交给 `python-project-layout`。
- **发版（第 5 步）交给 `release-skills` 执行**；本技能负责建仓骨架、日常 PR 流程，并约定由 Agent 自主决定 `vX.Y.Z` 三段式版本号，同时把规则写入目标仓库的 `AGENTS.md`。
- 删仓库、改可见性、强推、删标签，都要先问用户。

## 第 0 步：预检
```bash
git config --global user.name; git config --global user.email
t 20 gh auth status
t 20 gh api user --jq .login
```
- 身份没配：问用户，不要自己编。
- 没登录：让用户自己运行 `gh auth login`，不要向用户要 token。
- 需要的权限：`repo` 和 `workflow`，推送 `.github/workflows/` 必须有 `workflow`。缺的话让用户运行 `gh auth refresh -s workflow`。
- 超时：先测连通性 `t 10 curl -sI https://api.github.com | head -1`。不通就问用户本机代理地址，`export HTTPS_PROXY=... HTTP_PROXY=...` 后再试一次。还不通就停下来报告，不要猜端口。

## 第 1 步：问清楚（一次问完，能推断的不问）
| 项 | 默认 | 说明 |
|---|---|---|
| 仓库名 | 当前目录名 | 小写，用连字符 |
| 归属 | 当前登录用户 | 组织仓库要写组织名 |
| 可见性 | **必须问** | 公开后，已经被看到的内容收不回来 |
| 简介 | 从 README 或需求推断 | 一句话，显示在仓库首页 |
| 文档语言 | 从仓库现有文档推断；新仓库没有信号时中文 | 中文、英文或其他语言；用户指定优先，不要写死中文 |
| 技术栈 | 从文件推断 | python / node / go / generic，决定 CI 和 .gitignore |
| 许可证 | MIT | 私有仓库可以不放，问一句 |
| topics | 按技术栈推断 3–6 个 | 小写 |

公开仓库推送前必须扫一次密钥（第 2 步第 3 条）。

## 第 2 步：本地骨架
确认或进入目标目录，不要乱动已有的 `.git`，然后按技术栈生成骨架。用 `<skill>/scripts/scaffold.sh <仓库名> <技术栈> <许可证> "<简介>" [zh|en]`（第 5 个参数是文档语言，可选，默认 `zh`；生成 2.1–2.3 的默认文件，已存在文件会跳过且不覆盖；2.4 预提交钩子按需另加），或手动逐项：

### 2.1 仓库默认文件
一次创建（不要分步问确认）：
1. `.gitignore`：用 `gh api gitignore/templates/<Python|Node|Go>` 拿官方模板，补上 `.scratch/`、`*.local.*`、`.env.local`
2. `LICENSE`：MIT / Apache-2.0 / 私有仓库可选，拿官方模板，年份和作者从 git 配置里读
3. `README.md`：先确定文档语言（见第 1 步），按 `references/doc-templates.md` 的 README 模板写；结论先行，徽章、安装、命令和链接必须可验证，不能留未填占位符
4. `CONTRIBUTING.md`：Conventional Commits（见后）、PR 要过 CI、鼓励先开 Issue；语言跟随仓库文档语言
5. `SECURITY.md`：已知漏洞列表默认无、报告安全问题的联系方式（Email / 私有 Issue）、响应时间承诺（可选）
6. `CHANGELOG.md`：标准 Keep a Changelog 格式，第一个版本号 `[Unreleased]`；版本号采用 `vX.Y.Z` 三段式，不带前导零，之后每次发版前整理
7. `CODE_OF_CONDUCT.md`：Contributor Covenant 2.1
8. `AGENTS.md`：记录常用命令、PR/CI 流程和版本规则，必须写明：
   - Git 标签和 GitHub Release 使用 `vX.Y.Z`，包内版本使用 `X.Y.Z`，三段都不能省略；三段均为非负整数且不带前导零，`Z` 不补零、不设 `999` 上限；
   - 仓库此前没有任何版本 tag 时，首个正式版本默认 `v0.1.0`（不因已有代码或已合并 PR 跳到更高版本）；
   - 日常 AI 迭代不递增版本号、不自动发版，改动先累积在 `[Unreleased]`；仅在用户要求发版或明确授权发布时，由 Agent 自主决定版本增量：Breaking Change 递增 `X` 并归零 `Y`、`Z`，新增兼容功能递增 `Y` 并归零 `Z`，修复/文档/CI/依赖/重构递增 `Z`；
   - 发版前跑测试和构建，同步包版本、README 版本徽章和 CHANGELOG，使用 annotated tag 和 GitHub Release；已推送的 tag 不重写、不删除；
   - 不要未经用户要求自行发版或递增版本号
   - 文档语言：记录第 1 步选定的语言；README、设计文档、PR 模板和发布说明跟随该语言，用户另行指定时以用户为准

README 按 `references/doc-templates.md` 的 README 模板写，标题和正文使用所选语言。骨架至少包含：一句话简介、徽章（放标题下方）、功能特性、快速开始（前置条件/安装/最小示例）、用法/配置（按需）、开发/测试、贡献、许可证。命令和链接必须可验证，模板里的 `<...>` 和 `TODO` 交付前必须替换或删除。
### 2.2 GitHub 配置文件（`.github/`）
一次创建：
- `ISSUE_TEMPLATE/bug_report.md`、`ISSUE_TEMPLATE/feature_request.md`、`ISSUE_TEMPLATE/config.yml`（官方例子）
- `PULL_REQUEST_TEMPLATE.md`：语言跟随仓库文档语言（用户指定优先；中文仓库用中文，英文/其他语言仓库用对应语言），包含改动内容、测试说明、文档影响（无需更新文档 / 已更新 README、设计文档或 CHANGELOG）、Breaking Changes、相关 Issue；最后一句写："提交时标题写成 Conventional Commits，正文和测试说明写进这里"（按语言翻译）
- `FUNDING.yml`（可选）：支持捐赠平台
- `dependabot.yml`：按技术栈配（Python、npm、GitHub Actions），每周检查依赖

### 2.3 CI 工作流（`.github/workflows/`）
按技术栈生成 1–2 个文件：

所有技术栈共用同样的触发器和汇总 job，只换 `test` 的步骤。版本矩阵只放仍在维护的版本，生成前用 `endoflife.date` 核对一次。

```yaml
name: CI
on:
  push:
    branches: [main]
  pull_request:
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.11", "3.12", "3.13"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "${{ matrix.python-version }}" }
      - run: pip install -e ".[dev]"     # dev extras 里要有 pytest 和 ruff
      - run: ruff check . && ruff format --check .
      - run: pytest
  ci:                                    # 分支保护只认这一个检查名
    if: always()
    needs: [test]
    runs-on: ubuntu-latest
    steps:
      - run: test "${{ needs.test.result }}" = success
```
- **Node**：矩阵按 `endoflife.date` 核对后只放仍在维护的版本（例如 `node-version: [22, 24]`），步骤为 `actions/checkout@v7` + `actions/setup-node@v7`（`cache: npm`）→ `npm ci` → `npm run lint --if-present` → `npm test`；pnpm 项目在 setup-node 前加 `pnpm/action-setup@v6`
- **Go**：不用矩阵，`actions/setup-go@v5`（`go-version-file: go.mod`）→ `go vet ./...` → `go test ./...` → `go build ./...`
- **generic**：`test` 只跑 `actions/checkout` 加一个文件检查（例如 markdownlint），保证 `ci` 检查存在

不要用 release-drafter。Release 说明交给 `release-skills`（见第 5 步）。

### 2.4 预提交钩子（可选，不问直接生成）
用 `pre-commit` 或 `husky`（根据技术栈选），配置：
- 格式化（Prettier / Black）
- Linting（ruff / ESLint）
- Conventional Commits 检查（`commitlint`）
- 密钥扫描（`detect-secrets` / `gitleaks`）

Python 用 `.pre-commit-config.yaml`：
```yaml
repos:
  - repo: https://github.com/psf/black
    rev: 24.10.0
    hooks: [{ id: black }]
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.8.0
    hooks: [{ id: ruff }]
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v5.0.0
    hooks: [{ id: trailing-whitespace }, { id: end-of-file-fixer }, { id: check-yaml }, { id: check-json }]
  - repo: https://github.com/Yelp/detect-secrets
    rev: v1.5.0
    hooks: [{ id: detect-secrets, args: [--baseline, .secrets.baseline] }]
```
Node 用 `husky` + `lint-staged` + `commitlint`。

### 2.5 密钥扫描（公开仓库必做）
```bash
python3 -m detect_secrets scan --all-files > .secrets.baseline  # Python，装过 detect-secrets
# 或
npx --yes gitleaks@latest detect -v         # Node 或任意项目，gitleaks 不用预装
```
检测到了就停下来问用户，别推。

### 2.6 本地 Git 初始化
```bash
git init -b main                      # 或 --initial-branch=main
git add .
git commit -m "chore: 初始化项目骨架"
```
提交信息**必须符合 Conventional Commits**（见后）。检查 `git log -1 --oneline` 确认提交成功。

### 2.7 文档写作与设计文档
适用：README、设计文档（RFC/ADR）、运行手册、参考/API 文档、故障排查文档、概念说明。初始化只生成骨架；需要写或改这些文档时按下面执行。

1. **定语言**：用户指定 > 仓库已有文档主语言 > 新仓库默认中文。支持中文、英文和其他语言；正文只使用一种语言，代码、命令、API 和标识符保持原文。
2. **定读者和类型**：按 `references/documentation-writing.md` 的表格选类型；混合场景用主目的规则，拆篇或交叉链接。
3. **先取证**：命令、配置、API、默认值不能编造；按 V1 executed / V2 sourced / V3 unverified 标注，V2 写 `文件:行号`；缺失信息集中问一次，不能问时标注假设，内容不足只交骨架和待办，不假装验证过。
4. **模板和结构**：结论先行。设计文档必须写背景与问题、目标/非目标、备选方案与淘汰原因、决策、详细设计、风险、发布迁移回滚、待定问题；README 先给快速开始；runbook 必须有前置条件、验证、回滚；参考文档参数表不能有空格子。模板见 `references/doc-templates.md`。
5. **质量门禁**：运行 `python3 <skill>/scripts/lint_doc.py <file.md> --type <readme|design|task|reference|troubleshooting|concept> --lang auto`。Critical（未闭合围栏、未填占位词或占位符）必须修复；Warning（坏链、H1、代码块语言、中文空格、表格、设计文档缺少备选方案或决策小节）要么修复，要么在交付说明里解释。再按 `references/documentation-writing.md` 的人工检查清单过一遍。
6. **维护**：长期文档按仓库约定写 `owner`、`status`、`last_updated`、`review_cadence`、`applicable_versions`（设计文档另加 `decision_status`）；命令、配置、API 或行为变化时同步更新文档；PR 中记录文档影响。

## 第 3 步：创建远程仓库并配置
```bash
t 60 gh repo create <owner>/<repo> --<public|private> --description "<简介>" --source . --push
```
注意：
- `--source .` 和 `--push` 一起用，才会建好仓库后自动推上去。
- `--enable-issues --enable-wiki` 默认开启，不用写。
- 创建成功后马上验证：`t 20 gh repo view <owner>/<repo> --json url,visibility -q '"\(.url) \(.visibility)"'`
- 超时或失败要检查：API rate limit（`t 20 gh api rate_limit`）、网络、权限。

推送后等 5 秒让 GitHub 处理，再设置：

### 3.1 仓库设置
```bash
t 30 gh api repos/<owner>/<repo> -X PATCH -f has_issues=true -f has_wiki=false -f allow_squash_merge=false -f allow_merge_commit=true -f allow_rebase_merge=false -f delete_branch_on_merge=true
```
解释：Issues 开，Wiki 通常不用，Squash/Rebase 关掉**只留 Merge Commit**（方便回溯），PR 合并后自动删分支。

### 3.2 Topics
```bash
t 30 gh api repos/<owner>/<repo>/topics -X PUT -f names[]=python -f names[]=cli ...
```
topics 要小写，3–6 个，从技术栈、用途、领域里选。

### 3.3 Labels（一次性创建）
```bash
for x in bug:d73a4a enhancement:a2eeef documentation:0075ca question:d876e3 wontfix:ffffff "good first issue:7057ff"; do
  IFS=: read -r name color <<< "$x"
  timeout_run 30 gh api repos/<owner>/<repo>/labels -X POST -f name="$name" -f color="$color" 2>&1 | grep -v "already_exists"
done
```
如果某个标签已存在，接口会返回 422 "already_exists"，不用管。

### 3.4 分支保护
```bash
GH_TOKEN=$(gh auth token)
curl --fail-with-body --max-time 30 -sS -X PUT \
  -H "Authorization: Bearer $GH_TOKEN" \
  -H "Accept: application/vnd.github+json" \
  -H "X-GitHub-Api-Version: 2022-11-28" \
  "https://api.github.com/repos/<owner>/<repo>/branches/main/protection" \
  --data @- <<'EOF'
{
  "required_status_checks": {
    "strict": true,
    "contexts": ["ci"]
  },
  "enforce_admins": false,
  "required_pull_request_reviews": null,
  "restrictions": null,
  "required_linear_history": false,
  "allow_force_pushes": false,
  "allow_deletions": false
}
EOF
gh api repos/<owner>/<repo>/branches/main/protection --jq '.url' && echo "分支保护已生效"
```
注意：本机 `gh api ... --input -` 在传入上面的 JSON 时可能返回 422 `Invalid request.\n\nFor 'links/0/schema', nil is not an object.`；用上面的 curl 原始 API 调用更稳。

解释：
- `required_status_checks.contexts`：填 CI 里汇总 job 的名字 `ci`。矩阵 job 的检查名会变成 `test (3.12)` 这种，写 `test` 的话 PR 会一直卡在 "Waiting for status to be reported"。所以 CI 模板最后都有一个 `ci` 汇总 job。
- `required_linear_history` 必须是 `false`：本流程用 Merge Commit 合并，开了线性历史，PR 就永远合并不了。
- **私有仓库 + 个人免费账号不支持分支保护**，接口会返回 403 "Upgrade to GitHub Pro"。遇到这种情况，跳过这一步并告诉用户，靠第 4 步的流程自觉遵守。
- `enforce_admins: false`：owner 自己可以绕过保护（方便紧急修复），协作项目改 true。
- `required_pull_request_reviews: null`：私有项目暂时不要求 Review，公开项目或团队项目可以设成 `{"required_approving_review_count": 1}`。

## 第 4 步：日常改动流程
任何改动都走这套：

### 4.1 创建分支
```bash
git checkout -b feat/add-feature  # 或 fix/fix-bug, docs/update-readme, chore/deps
```
分支名前缀和 Conventional Commits 类型对应：`feat/`、`fix/`、`docs/`、`chore/`、`refactor/`、`test/`、`ci/`、`perf/`。

### 4.2 Conventional Commits 提交
格式：
```
<type>(<scope>): <subject>

<body>

<footer>
```
- `type`：`feat` / `fix` / `docs` / `style` / `refactor` / `test` / `chore` / `perf` / `ci` / `build` / `revert`
- `scope`（可选）：模块、文件、组件名
- `subject`：一句话，不超过 50 字符，动词开头，不加句号
- `body`（可选）：详细改动，每行 72 字符换行
- `footer`（可选）：Breaking Changes、关闭的 Issue（`Closes #123`）

例子：
```
feat(cli): 新增 --verbose 参数支持详细输出

在 CLI 增加 -v / --verbose 参数，打印调试日志到 stderr。

Closes #42
```
Breaking Changes：
```
feat(api)!: 移除已废弃的 /v1/users 端点

BREAKING CHANGE: /v1/users 端点已移除，请使用 /v2/users。
```
提交前本地检查：
```bash
git diff --cached          # 确认 staging area 是你想提交的
# 检查格式（如果配了 pre-commit，钩子会自动跑，不用手动）
```

### 4.3 推送并创建 PR
```bash
git push -u origin <分支名>
t 60 gh pr create --fill --base main
```
`--fill` 会从最近一次提交抽标题和正文，标题符合 Conventional Commits 就不用改；正文语言跟随仓库文档语言或用户指定（中文仓库用中文），补齐测试说明、文档影响和相关 Issue。检查 PR：
```bash
t 20 gh pr view --json number,url,state,statusCheckRollup
```
`statusCheckRollup` 显示所有 CI 状态。如果一直是空，说明 CI 没触发，检查：
- workflow 文件有没有推上去：`timeout_run 20 gh api repos/<owner>/<repo>/contents/.github/workflows/ci.yml --jq .path`
- workflow 语法有没有问题：本地跑 `python3 -m yaml < .github/workflows/ci.yml` 或从 GitHub Actions 页面看错误
- 分支保护里的 `contexts` 有没有写对

### 4.4 合并 PR（本机长期规则）
1. 等 CI 全绿。失败了就在分支上修、再推、再等。
2. **你自己的 PR 由你自己合并**（如果你是 owner）。用 Merge Commit，不用 Squash：
   ```bash
   timeout_run 60 gh pr merge <PR号> --merge --delete-branch
   ```
3. 验证合并 SHA 和 Actions：
   ```bash
   git fetch origin main
   SHA=$(git rev-parse origin/main)
   timeout_run 20 gh api repos/<owner>/<repo>/commits/$SHA --jq '.commit.message' | head -1
   timeout_run 30 gh run list --branch main --limit 5 --json conclusion,event,headSha --jq ".[] | select(.headSha==\"$SHA\" and .event==\"push\") | .conclusion" | grep -q success && echo "Actions 通过" || echo "Actions 失败或未触发"
   ```
   第一条确认合并信息，第二条确认那次 push 触发的 workflow 成功。如果没触发或失败，继续排查，不能只看 PR 页面显示 Merged 就算完成。
4. 本地快进：
   ```bash
   git checkout main
   git pull --ff-only
   git branch -d <分支名>
   ```

## 第 5 步：发版

**交给 `release-skills` 执行，但版本号由 Agent 按以下规则自行决定，不要让用户再选数字。**

### 版本号规则（同时写入每个仓库的 `AGENTS.md`）

- 统一使用三段式 SemVer：Git 标签和 GitHub Release 为 `vX.Y.Z`，`package.json` / `pyproject.toml` / 扩展清单等包内版本为 `X.Y.Z`；三个版本段都不能省略。
- `X`、`Y`、`Z` 都是非负整数，**不带前导零**；`Z` 不补零（如 `0.2.2`、`0.2.10`、`0.2.100`），不设 `999` 上限，超过后自然增长为四位。
- **首次发版**：仓库此前没有任何版本 tag（包括新仓库，或代码已完成但尚未发版）时，首个正式版本默认 `v0.1.0` / `0.1.0`，不因代码数量或已合并 PR 数量跳到更高版本。
- 日常 AI 迭代不递增版本号、不自动发版；改动先累积在 `CHANGELOG.md` 的 `[Unreleased]`。只有用户要求发版或明确授权发布时，Agent 才根据上一个版本以来的变更自行决定 `X.Y.Z`：
  - 破坏性变更或不兼容改动：递增 `X`，并将 `Y`、`Z` 归零
  - 新增向后兼容功能：递增 `Y`，并将 `Z` 归零
  - 修复、文档、CI、依赖升级、重构等：递增 `Z`
- 无需为了数字单独询问用户；在 PR 或 Release 说明中写清判定理由。0.x 版本也保持三段式。
- 同步更新所有版本面：包版本、README 版本徽章、CHANGELOG（把 `[Unreleased]` 整理成 `[X.Y.Z] - YYYY-MM-DD`）。
- 发版前运行测试和构建；发布提交用 `chore: release vX.Y.Z`，通过 CI 后创建 annotated tag `vX.Y.Z`，再创建 GitHub Release。
- 已推送的 tag 不重写、不移动、不删除（除非用户明确要求）。

触发时机（满足任一条件）：
1. 用户明确说“发版 / release / 打标签 / 推送新版本”
2. 用户明确授权发布某个里程碑或首次公开发布

日常 AI 迭代不触发发版；功能完成后先累积到 `[Unreleased]`，等待用户发版指令或授权。

调用方式：直接用 `Skill` 工具调用 `release-skills`，让它接管版本推断、CHANGELOG 整理、打标签、创建 GitHub Release 的全过程。由于用户通常已经授权发版，Agent 自行定好版本号后直接完成闭环，不再二次询问。

**先检查仓库有没有接管发版的工作流。** 已有工作流时，按仓库约定核对触发条件和公开步骤，避免手动创建同一 tag 的 Release。设计 GitHub Actions 发版流程，或排查未触发、草稿未公开、平台资产未到齐时，读 [GitHub Actions 发版形态](references/github-actions-release-patterns.md)。

```bash
# 版本号示例：首次发版（仓库尚无 tag）→ v0.1.0
# 版本号示例：上一版 v0.2.1，只有文档/CI/依赖变更 → v0.2.2
# 发版前确认
pnpm test && pnpm build
# 同步 package.json、manifest、README 徽章和 CHANGELOG 后：
git commit -m "chore: release v0.2.2"
```

**降级方案**（`release-skills` 不可用时的最小闭环）：
```bash
# 1. 更新所有版本面和 CHANGELOG.md：把 [Unreleased] 整理成 [X.Y.Z] - YYYY-MM-DD
git commit -am "chore: release vX.Y.Z"

# 2. 通过 CI 后打附注标签并推送
git tag -a vX.Y.Z -F /tmp/notes.txt
git push origin vX.Y.Z

# 3. 创建 GitHub Release（notes 从 CHANGELOG 对应版本段落抽取）
timeout_run 60 gh release create vX.Y.Z --title "vX.Y.Z" --notes-file /tmp/notes.txt --verify-tag
timeout_run 20 gh release view vX.Y.Z --json tagName,createdAt,url
```

SemVer 口径：首次发版（仓库尚无任何版本 tag）→ `v0.1.0`；之后 `fix/docs/ci/chore/refactor/perf` → Patch，`feat` → Minor，Breaking Change → Major；0.x 版本同样使用三段式，且版本段不带前导零。

## 检查清单
交付前逐条确认：
- [ ] `git status` 干净，`git log` 符合 Conventional Commits
- [ ] `gh repo view` 能看到仓库，可见性、简介、Topics 正确
- [ ] README 徽章都能加载，链接没 404
- [ ] `.github/workflows/` 至少有一个 CI，并且推送后触发成功
- [ ] 分支保护开启，`gh api repos/<owner>/<repo>/branches/main/protection` 返回非 404
- [ ] 本地有 `.secrets.baseline` 或 gitleaks 记录，公开仓库扫描通过
- [ ] PR 模板语言与仓库一致并包含文档影响项，提交信息至少有一条是 Conventional Commits 格式
- [ ] README / 设计文档等已过 `lint_doc.py`，Critical 已修复，无未填占位符和坏链
- [ ] 如果是 Python 项目，`python-project-layout` 技能的体检脚本没有违规
- [ ] 如需发版，版本号、tag 与 Release 符合三段式规则，Release 对应 `main` 的 CI 已通过

## 故障排查
| 现象 | 可能原因 | 解决 |
|---|---|---|
| `gh` 命令超时 | 网络 / 代理 / API rate limit | 测 `curl -I https://api.github.com`，问用户代理地址，`gh api rate_limit` |
| workflow 没触发 | 文件没推上去 / 语法错误 / 权限不足 | `git ls-remote` 检查，yamllint 语法，`gh auth refresh -s workflow` |
| PR 一直 Waiting for status | 分支保护的 `contexts` 写错 | 检查 workflow 里的 `jobs.<id>`，改分支保护规则 |
| 合并后 Actions 没跑 | 分支保护触发条件不包含 push | 检查 workflow `on: [push, pull_request]`，确认 main 在里面 |
| 推送被拒绝 | 分支保护、权限、force push | 检查 `gh api repos/.../branches/main/protection`，`git push` 不加 `-f` |
| 徽章显示 404 | owner/repo 写错、仓库私有 | shields.io 徽章只支持公开仓库，私有仓库只能用 GitHub 自带 badge |

