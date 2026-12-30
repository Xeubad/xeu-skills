# AGENTS.md — xeu-skills

本文件写给在 xeu-skills 仓库里工作的 agent。用户当前指令优先于本文件。

## 先读什么

- 选技能或调用前：读 [README.md](README.md) 的“技能地图”，只加载命中技能的 `SKILL.md`。
- 新增、重构或审查技能：读 [SKILL-DEVELOPMENT.md](SKILL-DEVELOPMENT.md)。
- 只按 `SKILL.md` 的指针读取 `references/`、`scripts/`、`templates/`；不要一次读完整个仓库。

## 仓库边界

- 本仓库只维护自研技能：`skills/dev-gates/`、`skills/engineering/`。
- 外部技能独立安装和管理：`release-skills`（来自 JimLiu/baoyu-skills）、`project-report` 调用的 `baoyu-diagram` / `frontend-slides` / `presentations`、fable 五件、Alma 中文流程类技能；不要复制进本仓库或擅自改写。
- `references/` 下可包含上游资料或改编内容；保留原来源与许可文件。更新时核对来源，不把参考资料当成本仓库原创规则。
- `skills/engineering/github-repo-setup` 负责建仓库、README/社区文件、标签、分支保护与仓库文档；本地发版步骤调用外部 `release-skills`，不要在 `github-repo-setup` 内重写版本发布逻辑。

## 技能约定

- 新建技能放 `skills/<dev-gates|engineering>/<kebab-case>/SKILL.md`；新分组先确认必要性。
- frontmatter 的 `name` 必须等于目录名；`description` 用英文开头 `Use when ...`，加中文触发词，写清具体场景和输出，不用空泛形容词。
- `SKILL.md` 包含：适用与不适用、主流程、判断点、命令/路径、完成标准、按需指针；不要塞入大段背景资料。
- 长内容放 `references/`（可直接平铺，按主题分子目录），模板放 `templates/`，可执行脚本放 `scripts/`；同一事实只保留一处。
- 引用外部技能时写明技能名和缺失时的回退方案；脚本必须可直接运行并给出真实命令。
- 技能正文以中文为主，命令、标识符、协议名和上游原文保持原样。
- 不提交 `.DS_Store`、`node_modules`、`.env`、日志或生成缓存；`.alma-snapshots/` 仅供本地快照，不要编辑或提交。

## 修改与验证

1. 先确认已有技能能否扩展，避免重复造技能；从最新 main 建分支。
2. 改技能入口或脚本后跑对应验证：JSON 配置用 `python3 -m json.tool`，shell 用 `bash -n <file>`，Python 用 `python3 -m py_compile <file>`，并跑技能自带脚本/测试；改文档时检查本地链接并用 `github-repo-setup/scripts/lint_doc.py`（中文文档 `--lang zh`）。
3. 用真实场景验证触发词和主要流程；结果和剩余风险写进 PR。
4. 新增或删除技能时同步更新 `.claude-plugin/plugin.json` 与 `README.md` 技能地图。
5. 未经用户明确要求，不提交、不推送、不创建 PR 或 Release。提交用 Conventional Commits；PR 正文用中文，写清改动、验证、文档影响和风险。
6. 合并后提醒用户用 magpie 同步已安装技能；不要手动建软链接。
