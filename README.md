# xeu-skills

Xeu 的自研 agent 技能集合，覆盖三件事：开发门禁（写代码前后的纪律）、工程工具（审查、目录规划、汇报、建仓库）、项目流水线（从立项到交付）。

## 技能一览

### 开发门禁 `skills/dev-gates/`

| 技能 | 用途 |
|---|---|
| `dev-architecture` | 架构设计、分层边界、Clean / Hexagonal / DDD，统一领域术语，写架构决策记录（ADR） |
| `dev-frontend` | 前端界面设计、交互与动效、React / Next 性能、Ant Design，把"AI 味"界面改成有设计感的界面 |
| `dev-planning` | 把需求拆成实施计划，按任务执行，并行派发子任务，用 worktree 隔离，收尾合并分支 |
| `dev-quality` | 测试先行、系统化调试、完成前验证、代码评审收发 |
| `project-pipeline` | 立项到交付的完整流程：需求 → 领域语言 → 架构 → 流程图 → 接口契约 → 任务 → 验证 → 交接，附完整度评分表 |

### 工程工具 `skills/engineering/`

| 技能 | 用途 |
|---|---|
| `review-ai-code` | 审阅 AI 生成的改动，检查需求漂移、吞掉的错误、假测试和幻觉依赖 |
| `python-project-layout` | 规划 Python 项目的文件存放结构，扫描散落文件、utils 垃圾堆和反向依赖，给出分步迁移计划 |
| `project-report` | 把代码项目做成汇报材料：分析仓库、画系统架构图，产出 HTML 演示（附 PDF）或可编辑 PPTX |
| `github-repo-setup` | 新建 GitHub 仓库的规范流程：骨架文件、远程设置与分支保护，之后按"分支 → 提交 → PR → 合并"发布。发版流程交给 `release-skills` |

## 目录结构

```
xeu-skills/
├── .claude-plugin/
│   └── plugin.json              # 插件清单，声明 9 个技能路径
├── skills/
│   ├── dev-gates/
│   │   ├── dev-architecture/
│   │   ├── dev-frontend/
│   │   ├── dev-planning/
│   │   ├── dev-quality/
│   │   └── project-pipeline/
│   └── engineering/
│       ├── github-repo-setup/
│       ├── project-report/
│       ├── python-project-layout/
│       └── review-ai-code/
├── LICENSE
└── README.md
```

每个技能目录的入口是 `SKILL.md`，参考资料放在同目录的 `references/`、`templates/` 或 `scripts/` 下，按需读取。

## 安装与更新

由 magpie 从本仓库拉取并分发到各 agent，不需要手动建软链接。

## 不在这里的技能

- fable 五件：从 Claude fable 模型提取，留在 magpie library。
- 中文流程类（`中文PR说明整理` 等 6 个）：由 Alma 自动总结生成，留在 `~/.config/alma/skills`。

## 修改流程

功能分支提交 → 创建中文 PR → 检查通过后合并到 `main`。

## 许可

[MIT](LICENSE)
