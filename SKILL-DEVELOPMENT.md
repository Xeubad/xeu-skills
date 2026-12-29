# 新技能开发规划

从发现需要一个技能，到它能稳定运行，需要走五步。

## 1. 判定值得做（5 分钟）

问三个问题：

1. **这个技能解决什么问题？** 一句话，给一个具体场景。
   - 好："审阅 AI 生成的代码改动，检查需求漂移、吞掉的错误、假测试和幻觉依赖"
   - 不好："提升代码质量"

2. **谁会用它？** Agent 自己判断触发，还是你主动喊一声才用？
   - Agent 用：description 要写清场景关键词，让 agent 能匹配上
   - 你用：触发词要好记，中英文都能命中

3. **已有技能能不能凑合用？** 如果已有技能覆盖 80%，只是流程差一点，别新建——改已有的，或在已有技能里加一节。

**不值得做的信号**：
- "我想要一个……的技能"，但说不出具体要它干什么
- 只用一次的流程（写进项目的 `docs/` 或 `scripts/`，不用做成技能）
- 本质是配置，不是流程（例如"切换 Python 版本"，直接用 `pyenv` 命令，不用包成技能）

通过这关，再往下走。

## 2. 写 description（10 分钟）

格式：**英文场景（agent 看）+ 中文触发词（你看）**

```markdown
---
name: skill-name
description: Use when <场景 1>, <场景 2>, or <场景 3> — <输出产物 1>, <输出产物 2>. 用于<中文场景>、<中文场景>。触发词：<关键词>, <关键词>, <关键词>。
---
```

**写 description 的四个原则**：

1. **场景比能力重要**。写"Use when fixing a bug"，不写"Use for debugging capabilities"。
2. **动词开头，名词收尾**。场景用动词短语（designing, refactoring, writing），产物用名词（task plan, architecture diagrams）。
3. **英文写给 agent 判断，中文写给你回忆**。英文要覆盖 agent 能匹配的关键词，中文要你三个月后还能认出来。
4. **触发词最多 5 个**，中英混合，直接命中就行，不要写句子。

**bad 例子**：
```markdown
description: A comprehensive toolset for improving code quality and maintainability across the entire development lifecycle.
```
问题：没场景、全形容词、agent 不知道什么时候用。

**good 例子**：
```markdown
description: Use when writing or changing code, fixing a bug, a test fails, deciding whether work is actually finished, or before merging/committing — routes to TDD, systematic debugging, completion verification, and code review. 用于写代码、改 bug、测试失败、判断是否真的做完、提交前自检、代码评审。触发词：quality, TDD, 调试, 完成验证, 代码评审。
```

## 3. 写正文（1–3 小时）

技能正文是**流程 + 判断点 + 参考资料**，不是知识库。

### 结构模板

```markdown
# <技能名>

<一句话说清楚这个技能干什么，解决什么问题>

## 什么时候用

| 你现在的处境 | 做什么 |
|---|---|
| <场景 1> | <对应的章节或步骤> |
| <场景 2> | <对应的章节或步骤> |
| <场景 3> | <对应的章节或步骤> |

## 流程

### 步骤 1：<动词短语>

<具体怎么做，能直接贴命令就贴命令，能给例子就给例子>

**判断点**：<什么情况停下来，什么情况继续>

### 步骤 2：<动词短语>

...

## 参考资料

- `references/<子目录>/index.md`：<说明这份资料什么时候读>
```

### 写正文的五个原则

1. **流程优先，知识其次**。技能的核心是"怎么做"，不是"这是什么"。知识性内容放 `references/`，正文只放路标。
2. **判断点要明确**。每个步骤结束后，agent 要能判断：继续、停下来问、还是跳到另一个步骤。
3. **命令要能直接跑**。如果要跑命令，就把命令写全，包括错误处理。不要写"运行相关命令"这种糊话。
4. **例子要真实**。别编"假设有一个 `app.py`"，直接拿一个真实项目的片段当例子。
5. **参考资料要分层**。`references/` 下按主题建子目录，每个子目录有 `index.md` 做目录，详细内容分文件放。agent 按需读取，不要一股脑塞进 SKILL.md。

### 参考资料的组织

```
skills/<技能名>/
├── SKILL.md                  # 入口，流程主线
├── references/
│   ├── <主题 1>/
│   │   ├── index.md          # 主题导航
│   │   ├── <具体文档 1>.md
│   │   └── <具体文档 2>.md
│   └── <主题 2>/
│       └── index.md
├── templates/                # 模板文件（可选）
└── scripts/                  # 辅助脚本（可选）
```

**什么时候把内容单独放 `references/`**：
- 超过 150 行的理论说明
- 多个场景共用的检查清单
- 示例代码或配置模板
- 需要分版本维护的内容（例如 Python 3.11 vs 3.12）

## 4. 验证能用（30 分钟）

写完不等于能用。按这个清单验证：

### 4.1 agent 能触发
用 Alma 或 Claude 测试，看 agent 在什么情况下会主动调这个技能。

```
# 测试场景
你：<描述一个应该触发这个技能的场景>
agent：<看它是否调用了这个技能>
```

如果 agent 没触发，回第 2 步改 description，补上缺的关键词。

### 4.2 流程能走通
拿一个真实项目试一遍，看每个步骤是否：
- 命令能跑
- 判断点能判
- 输出是你要的

卡住的地方记下来，回第 3 步补。

### 4.3 参考资料能找到
试着从 SKILL.md 跳到 `references/`，再从 `references/` 找到具体文档。如果中间断了，补路标。

### 4.4 边界清楚
这个技能**不做什么**？和其他技能的分界线在哪？在 SKILL.md 开头或"注意事项"一节写清楚。

例如：
> 本技能只管**串联**汇报流程，不管具体内容生成：
> - 画架构图：交给 `baoyu-diagram`
> - 做 HTML 演示：交给 `frontend-slides`（不可用时用本技能内置模板兜底）
> - 做可编辑 PPT：交给 `presentations`
> - 分析项目：用 `project-pipeline` 的完整度评分

## 5. 长期维护（按需）

技能不是写完就不动了，遇到这三种情况要更新：

1. **流程卡住**：agent 跑到某一步反复失败，或输出不符合预期 → 回第 3 步补判断点或命令
2. **场景覆盖不全**：你发现一个新场景应该用这个技能，但 description 没覆盖 → 回第 2 步补关键词
3. **依赖变了**：工具升级、API 改了、平台规则变了 → 更新命令和参考资料

每次改动记在技能文件的 `## 更新记录` 里（可选），格式：
```markdown
## 更新记录

- 2026-11-29：初始版本
- 2026-12-10：补充 Python 3.13 支持，更新 `references/layout-patterns/index.md`
```

---

## 技能分类指南

根据用途，技能分三类：

| 类别 | 放哪 | 举例 |
|---|---|---|
| 开发门禁 | `skills/dev-gates/` | dev-architecture, dev-quality, dev-planning |
| 工程工具 | `skills/engineering/` | review-ai-code, python-project-layout, github-repo-setup |
| 领域专用 | `skills/<领域>/` | 未来可能有 ml-training, infra-deploy 等 |

**怎么判断放哪**：
- 开发门禁：写代码之前、之中、之后必须过的关卡，通用于所有项目
- 工程工具：解决特定工程问题的流程，可能只在某些项目用到
- 领域专用：绑定特定技术栈或业务领域

## 新建技能的检查清单

提交前过一遍：

- [ ] `SKILL.md` frontmatter 包含 `name` 和 `description`
- [ ] description 格式符合"英文场景 + 中文触发词"
- [ ] 正文有清晰的流程步骤，每步有判断点
- [ ] 参考资料放在 `references/` 下，有 `index.md` 导航
- [ ] 命令能直接跑，错误处理写清楚
- [ ] 和其他技能的边界说清楚
- [ ] 用真实项目验证过至少一次
- [ ] 更新 `.claude-plugin/plugin.json` 的 `skills` 列表
- [ ] README.md 的技能一览表补上这一行
