# xeu-skills

Xeu 的自研技能集合：开发门禁、工程审查、项目流水线。

## 结构

```
xeu-skills/
├── .claude-plugin/plugin.json
├── skills/
│   ├── engineering/
│   │   ├── review-ai-code/
│   │   ├── python-project-layout/
│   │   ├── project-report/
│   │   └── github-repo-setup/
│   └── dev-gates/
│       ├── dev-architecture/
│       ├── dev-frontend/
│       ├── dev-planning/
│       ├── dev-quality/
│       └── project-pipeline/
├── README.md
└── LICENSE
```

## 安装与更新

由 magpie 从本仓库拉取并分发到各 agent，不需要手动建软链接。

## 不在这里的技能

- fable 五件：从 Claude fable 模型提取，留在 magpie library。
- 中文流程类（`中文PR说明整理` 等 6 个）：Alma 自动总结生成，留在 `~/.config/alma/skills`。

## 许可

MIT
