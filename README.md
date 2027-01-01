# xeu-skills

![License](https://img.shields.io/github/license/Xeubad/xeu-skills) ![Last Commit](https://img.shields.io/github/last-commit/Xeubad/xeu-skills) ![Issues](https://img.shields.io/github/issues/Xeubad/xeu-skills) ![Pull Requests](https://img.shields.io/github/issues-pr/Xeubad/xeu-skills) ![Stars](https://img.shields.io/github/stars/Xeubad/xeu-skills)

Xeu 自研 agent 技能集合。当前包含 10 个技能，按用途分为开发门禁和工程工具，覆盖架构设计、前端、计划执行、质量验证、项目流水线、AI 代码审查、Python 项目布局、项目汇报、GitHub 仓库规范和代码库讲解。

新 agent 进入仓库先读 [AGENTS.md](AGENTS.md)；需要新增、修改或审查技能时，再读 [SKILL-DEVELOPMENT.md](SKILL-DEVELOPMENT.md)。

## ✨ Features

- **10 个独立技能**：`dev-gates` 5 个，聚焦开发流程门禁；`engineering` 5 个，聚焦工程交付工具。
- **按需加载**：每个技能以 `SKILL.md` 为入口，长资料、脚本和模板分别放进 `references/`、`scripts/`、`templates/`。
- **文档写作与检查**：`github-repo-setup` 内置多语言文档写作规范、文档模板和 `lint_doc.py` 检查脚本。
- **面向新 agent**：根目录 `AGENTS.md` 提供阅读顺序和仓库边界，插件清单 `.claude-plugin/plugin.json` 声明 10 个技能路径。
- **边界清楚**：外部技能（如 `release-skills`、`baoyu-diagram`、`frontend-slides`）不复制进本仓库，缺失时的回退方式写在对应技能中。

## 🚀 Getting Started

1. 先读 [AGENTS.md](AGENTS.md)，再按 [技能地图](#技能地图) 选择技能。一次只读命中的 `SKILL.md`，不要批量加载整个仓库的参考资料。
2. 进入对应 `skills/<分组>/<技能名>/SKILL.md`，按其中的流程、判断点和完成标准执行；需要背景资料时再顺着指针读 `references/`、`scripts/` 或 `templates/`。
3. 已安装环境中通过技能名或触发词调用；插件环境从 `.claude-plugin/plugin.json` 的 `skills` 列表发现技能；在仓库内开发时直接读取对应 `SKILL.md`。
4. 需要新增或修改技能时，按 [SKILL-DEVELOPMENT.md](SKILL-DEVELOPMENT.md) 判断是改已有技能还是新建，再改文件、注册和验证。

技能由 magpie 管理安装和分发到各 agent；本仓库是源头，不在各 agent 目录手动建软链接。修改已安装技能后，提醒用户用 magpie 同步。

## 📖 Documentation

### 技能地图

#### 开发门禁 `skills/dev-gates/`

| 技能 | 解决的问题 | 什么时候读 |
|---|---|---|
| `dev-architecture` | 架构设计、分层边界、Clean / Hexagonal / DDD、统一领域术语、记录 ADR | 新服务或模块、重构分层、术语混乱、需要写架构决策 |
| `dev-frontend` | 界面设计、交互与动效、React / Next 性能、组件组合、Ant Design、去 AI 味 | 做或改 Web 界面、界面像模板、需要前端设计判断 |
| `dev-planning` | 把需求拆成实施计划、按任务执行、并行派发、worktree 隔离、收尾合并 | 需求需要落成任务、执行多步计划、并行开发或分支收尾 |
| `dev-quality` | 测试先行、系统化调试、完成前验证、代码评审 | 写代码、修 bug、测试失败、提交或合并前自检 |
| `project-pipeline` | 从立项到交付：需求、领域语言、架构、流程图、接口契约、任务、验证、交接与完整度评分 | 新项目、新功能、大重构，或项目“能运行但讲不清” |

#### 工程工具 `skills/engineering/`

| 技能 | 解决的问题 | 什么时候读 |
|---|---|---|
| `review-ai-code` | 审阅 AI 生成的改动：需求漂移、吞掉的错误、假测试、幻觉依赖 | 合并前审 diff、PR、生成文件或分支 |
| `python-project-layout` | Python 项目的目录规划、结构审计和分步迁移 | 新建 Python 项目、文件散落、缺少边界或测试布局 |
| `project-report` | 把项目整理成汇报：分析仓库、系统架构图、HTML/PDF 演示或可编辑 PPTX | 项目汇报、答辩、评审、演示材料 |
| `github-repo-setup` | 建仓库、README、徽章、许可证、CI、标签、分支保护；撰写和审查 README、RFC/ADR、runbook、API 参考与故障排查文档；发版流程 | 新建或规范 GitHub 仓库、写或审仓库文档、设计 Actions 发版 |
| `how` | 解释代码库里某块怎么运作：并行 explorer 探索后综合成架构级讲解；可选多模型架构批判 | 问「X 是怎么工作的」、接手陌生代码、要架构批评 |

`github-repo-setup` 的文档写作规则在 [documentation-writing.md](skills/engineering/github-repo-setup/references/documentation-writing.md)，模板在 [doc-templates.md](skills/engineering/github-repo-setup/references/doc-templates.md)，文档检查脚本是 `scripts/lint_doc.py`；Actions 发版案例在 [github-actions-release-patterns.md](skills/engineering/github-repo-setup/references/github-actions-release-patterns.md)。

### 外部依赖与仓库边界

以下资源不在本仓库维护，不要为了“凑齐技能”把它们复制进来：

| 资源 | 用在哪里 | 说明 |
|---|---|---|
| `release-skills` | `github-repo-setup` 的本地发版步骤 | 来自 `JimLiu/baoyu-skills`，由 magpie 独立安装和管理 |
| `baoyu-diagram`、`frontend-slides`、`presentations` | `project-report` 的画图、HTML 演示、PPTX 环节 | 独立技能；`frontend-slides` 不可用时用 `project-report` 内置 HTML 规范与模板兜底 |
| fable 五件 | 不在本仓库技能列表中 | 从 Claude fable 模型提取，留在 magpie library |
| 中文流程类技能（如 `中文PR说明整理`） | 不在本仓库技能列表中 | 由 Alma 自动总结生成，留在 `~/.config/alma/skills` |

文档写作规范参考了 `leter/zh-tech-writing` 和 `johnqtcg/awesome-skills` 的 `tech-doc-writer`，均以 MIT 许可发布；引用内容及许可信息保留在对应参考文档中。`how` 技能改编自 [poteto/how](https://github.com/poteto/how)（MIT，Lauren Tan），上游 prompt 原文与许可保留在 `skills/engineering/how/references/`。

### 目录结构

```text
xeu-skills/
├── AGENTS.md                    # 新 agent 的仓库入口规则
├── README.md                    # 技能地图、使用方式和外部依赖
├── SKILL-DEVELOPMENT.md         # 技能开发与维护规则
├── .claude-plugin/
│   └── plugin.json              # 插件清单，声明 10 个技能路径
├── .github/
│   ├── scripts/                 # CI 辅助检查脚本
│   └── workflows/ci.yml         # 轻量 CI：清单、文档 lint、本地链接
├── skills/
│   ├── dev-gates/
│   │   └── <技能名>/
│   │       ├── SKILL.md         # 入口：流程、判断点、完成标准
│   │       ├── references/      # 按需读取的参考资料（可选）
│   │       ├── scripts/         # 辅助脚本（可选）
│   │       └── templates/       # 模板文件（可选）
│   └── engineering/
│       └── <技能名>/
└── LICENSE
```

`references/` 可以是直接放在目录下的主题文件，也可以按子主题建子目录；文件多到需要导航时再加 `index.md`。不是每个技能都需要 `scripts/` 或 `templates/`。

## 🤝 Contributing

1. 从最新 `main` 新建分支，按 [AGENTS.md](AGENTS.md) 和 [SKILL-DEVELOPMENT.md](SKILL-DEVELOPMENT.md) 修改技能或文档。
2. 改动技能入口后，跑技能自身的脚本检查，并用一个真实场景验证触发和流程；改动脚本时做语法或编译检查，改文档时检查本地链接。
3. 新增或删除技能时，同步更新 `.claude-plugin/plugin.json` 的 `skills` 列表和本文件的技能地图。
4. 提交遵循 Conventional Commits，PR 正文使用中文并写清改动内容、测试说明、文档影响和风险；合并后提醒用户用 magpie 同步。

CI 会在推送到 `main` 和提交 PR 时，在 Python 3.11–3.14 矩阵上自动运行下面的检查（汇总检查名为 `ci`）；本地也可以手动执行：

```bash
python3 .github/scripts/check_plugin.py
python3 skills/engineering/github-repo-setup/scripts/lint_doc.py README.md AGENTS.md SKILL-DEVELOPMENT.md --lang zh
python3 .github/scripts/check_links.py README.md AGENTS.md SKILL-DEVELOPMENT.md skills/*/*/SKILL.md
git diff --check
```

## 📄 License

本仓库代码和文档采用 [MIT](LICENSE) 许可。`references/` 下若包含来自其他项目的资料，其原许可和来源保留在对应目录中。
