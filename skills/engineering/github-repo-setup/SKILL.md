---
name: github-repo-setup
description: Use when creating a new GitHub repository from scratch, publishing an existing project to GitHub, or setting up repo standards (README badges, LICENSE, CHANGELOG, CI, branch protection). Covers initial scaffold → remote setup → PR-based workflow. Release process delegates to release-skills. 用于新建 GitHub 仓库、发布已有项目到 GitHub、配置仓库规范（徽章、许可证、变更日志、CI、分支保护），涵盖骨架生成 → 远程设置 → PR 工作流。发版流程交给 release-skills。触发词：github repo setup, 新建仓库, 发布到 GitHub, 配置 CI, 分支保护。
---

# GitHub 新项目规范流程

按顺序走五步：
0. 预检：身份、认证、网络
1. 问清楚：仓库名、可见性、技术栈、许可证
2. 本地骨架：`scripts/scaffold.sh`
3. 远程仓库：创建、首次推送、设置、标签、分支保护
4. 日常改动：分支 → 提交 → PR → 合并 → 核对
5. 发版：判断时机，调用 `release-skills` 执行

`<skill>` 指本技能目录。本机的 `gh` 偶尔会卡住，所以每个 `gh` 调用都要加超时。超时函数定义在 `<skill>/scripts/timeout.sh`：
```bash
source <skill>/scripts/timeout.sh   # 或把 timeout.sh 的内容贴到这里
```
用法：`timeout_run 30 gh repo view`。超时会以 142 退出。超时后不要反复重试，先回第 0 步检查网络。

## 和其他规则的关系
- 本机长期规则优先：PR 标题和正文用中文；合并进主分支前必须先 commit；合并后要核对合并 SHA 和 main 上的 Actions。
- `Xeubad/oh-mygo-music` 有自己的发布流程（"创建 commit"就是发布），不用本技能。
- 写 PR 正文时，如果有 `中文PR说明整理` 技能就用它；Python 项目的目录结构交给 `python-project-layout`。
- **发版（第 5 步）交给 `release-skills` 执行**，本技能只管建仓骨架和日常 PR 流程。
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
| 技术栈 | 从文件推断 | python / node / go / generic，决定 CI 和 .gitignore |
| 许可证 | MIT | 私有仓库可以不放，问一句 |
| topics | 按技术栈推断 3–6 个 | 小写 |

公开仓库推送前必须扫一次密钥（第 2 步第 3 条）。

## 第 2 步：本地骨架
确认或进入目标目录，不要乱动已有的 `.git`，然后按技术栈生成骨架。用 `<skill>/scripts/scaffold.sh <仓库名> <技术栈> <许可证> "<简介>"`，或手动逐项：

### 2.1 仓库默认文件
一次创建（不要分步问确认）：
1. `.gitignore`：用 `gh api gitignore/templates/<Python|Node|Go>` 拿官方模板，补上 `.scratch/`、`*.local.*`、`.env.local`
2. `LICENSE`：MIT / Apache-2.0 / 私有仓库可选，拿官方模板，年份和作者从 git 配置里读
3. `README.md`：按下面的结构写，徽章要全，表格要平整
4. `CONTRIBUTING.md`：Conventional Commits（见后）、PR 要过 CI、鼓励先开 Issue
5. `SECURITY.md`：已知漏洞列表默认无、报告安全问题的联系方式（Email / 私有 Issue）、响应时间承诺（可选）
6. `CHANGELOG.md`：标准 Keep a Changelog 格式，第一个版本号 `[Unreleased]`，之后每次发版前手动填
7. `CODE_OF_CONDUCT.md`：Contributor Covenant 2.1

README 结构（徽章全放在标题下面一行）：
```markdown
# <仓库名>

![License](https://img.shields.io/github/license/<owner>/<repo>) ![Last Commit](https://img.shields.io/github/last-commit/<owner>/<repo>) ![Issues](https://img.shields.io/github/issues/<owner>/<repo>) ![Pull Requests](https://img.shields.io/github/issues-pr/<owner>/<repo>) ![Stars](https://img.shields.io/github/stars/<owner>/<repo>)

<简介>

## ✨ Features
- ...

## 🚀 Getting Started
...

## 📖 Documentation
...

## 🤝 Contributing
...

## 📄 License
...
```
### 2.2 GitHub 配置文件（`.github/`）
一次创建：
- `ISSUE_TEMPLATE/bug_report.md`、`ISSUE_TEMPLATE/feature_request.md`、`ISSUE_TEMPLATE/config.yml`（官方例子）
- `PULL_REQUEST_TEMPLATE.md`：**中文**（本机长期规则），改动内容 / 测试说明 / Breaking Changes / 相关 Issue，标题最后一段写："提交时标题写成 Conventional Commits，正文和测试说明写进这里"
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
- **Node**：矩阵换成 `node-version: [20, 22, 24]`，步骤为 `actions/setup-node@v4`（`cache: npm`）→ `npm ci` → `npm run lint --if-present` → `npm test`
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
t 60 gh api repos/<owner>/<repo>/branches/main/protection -X PUT --input - <<'EOF'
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
t 20 gh api repos/<owner>/<repo>/branches/main/protection --jq '.url' && echo "分支保护已生效"
```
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
`--fill` 会从最近一次提交抽标题和正文，标题符合 Conventional Commits 就不用改；正文用中文补齐测试说明和相关 Issue。检查 PR：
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

**交给 `release-skills` 执行。** 本技能只负责判断"什么时候该发版"，具体怎么推断版本号、写 CHANGELOG、打标签、发 GitHub Release，全部调用 `release-skills`（它是通用发布工作流，支持 Node.js / Python / Rust / Claude Plugin / 通用项目，还能回填历史 Release）。

触发时机（满足任一条件）：
1. 功能完整、CI 通过，准备公开发布
2. 有 Breaking Change，需要 bump major version
3. 用户明确说"发版 / release / 打标签 / 推送新版本"

调用方式：直接用 `Skill` 工具调用 `release-skills`，让它接管版本推断、CHANGELOG 整理、打标签、创建 GitHub Release 的全过程。

**降级方案**（`release-skills` 不可用时的最小闭环）：
```bash
# 1. 更新 CHANGELOG.md：把 [Unreleased] 整理成 [x.y.z] - YYYY-MM-DD
git commit -am "chore: 准备 vx.y.z 发布"

# 2. 打附注标签并推送
git tag -a vx.y.z -m "Release vx.y.z"
git push origin vx.y.z

# 3. 创建 GitHub Release（notes 从 CHANGELOG 对应版本段落抽取）
timeout_run 60 gh release create vx.y.z --title "vx.y.z" --notes-file /tmp/notes.txt --verify-tag
timeout_run 20 gh release view vx.y.z --json tagName,createdAt,url
```
SemVer 规则：`fix` → Patch，`feat` → Minor，Breaking Change → Major，0.x 版本不保证兼容。

## 检查清单
交付前逐条确认：
- [ ] `git status` 干净，`git log` 符合 Conventional Commits
- [ ] `gh repo view` 能看到仓库，可见性、简介、Topics 正确
- [ ] README 徽章都能加载，链接没 404
- [ ] `.github/workflows/` 至少有一个 CI，并且推送后触发成功
- [ ] 分支保护开启，`gh api repos/<owner>/<repo>/branches/main/protection` 返回非 404
- [ ] 本地有 `.secrets.baseline` 或 gitleaks 记录，公开仓库扫描通过
- [ ] PR 模板是中文，提交信息至少有一条是 Conventional Commits 格式
- [ ] 如果是 Python 项目，`python-project-layout` 技能的体检脚本没有违规

## 故障排查
| 现象 | 可能原因 | 解决 |
|---|---|---|
| `gh` 命令超时 | 网络 / 代理 / API rate limit | 测 `curl -I https://api.github.com`，问用户代理地址，`gh api rate_limit` |
| workflow 没触发 | 文件没推上去 / 语法错误 / 权限不足 | `git ls-remote` 检查，yamllint 语法，`gh auth refresh -s workflow` |
| PR 一直 Waiting for status | 分支保护的 `contexts` 写错 | 检查 workflow 里的 `jobs.<id>`，改分支保护规则 |
| 合并后 Actions 没跑 | 分支保护触发条件不包含 push | 检查 workflow `on: [push, pull_request]`，确认 main 在里面 |
| 推送被拒绝 | 分支保护、权限、force push | 检查 `gh api repos/.../branches/main/protection`，`git push` 不加 `-f` |
| 徽章显示 404 | owner/repo 写错、仓库私有 | shields.io 徽章只支持公开仓库，私有仓库只能用 GitHub 自带 badge |

