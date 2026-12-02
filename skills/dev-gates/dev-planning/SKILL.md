---
name: dev-planning
description: Use when a spec or requirement must become an execution plan, when implementing a plan task-by-task, when tasks are independent enough to parallelize, or when finishing/merging a branch — task decomposition, execution loops, subagent dispatch, worktree isolation. 用于拆任务、写实施计划、执行计划、并行派发子任务、收尾合并分支。触发词：planning, 拆任务, 实施计划, 并行派发, worktree。
---

# 计划与执行

从「有一份需求」到「代码合并进主干」的六种场景。**先判定场景，再读对应文件**——这几个技能各管一段，读错了会互相打脸。

## 场景路由

| 处境 | 读这个 |
|---|---|
| 有 spec/需求，要拆成可执行的任务 | `references/writing-plans/index.md` |
| 计划有了，自己在当前会话一个个做 | `references/executing-plans/index.md` |
| 计划有了，想让每个任务由**新** subagent 做、并独立评审 | `references/subagent-driven-development/index.md` |
| 手上有 2 个以上**互不依赖**的任务，想同时跑 | `references/dispatching-parallel-agents/index.md` |
| 要在不污染主工作区的地方开发 | `references/using-git-worktrees/index.md` |
| 代码写完了，要合并 / 开 PR / 清理 | `references/finishing-a-development-branch/index.md` |

## 关键判据

**任务拆得对不对**，只有一个标准：**每个任务能独立验证**。
- 拆到"改 3 个文件然后手动点一遍" → 太粗
- 拆到"改第 12 行" → 太细，没有可验证的产出
- 刚好：一个任务 = 一次能跑通的验证 + 一个能拒绝它的理由

**该串还是该并**：
- 有共享状态、有先后依赖 → 串行，别装并行
- 各自改不同文件、有独立验证 → 可以并行
- 并行派发时，每个 agent 的 prompt 必须自带上下文，**不许**写"参考上面的计划"——它看不到你的上下文

**计划文档要写什么**：文件路径（精确到行）、接口签名（精确到类型）、每步的验证命令和期望输出。**不要**写实现代码——那不是计划，是抄写。

## 红旗

| 你正在想 | 实际情况 |
|---|---|
| "计划太啰嗦，边做边想" | 边做边想的结果是返工，不是快 |
| "先做后端，再做前端" | 这不是任务，是一个阶段 |
| "这些任务差不多，一起派下去" | 差不多 ≠ 独立。耦合的任务并行会互相覆盖 |
| "先合了，测试回头补" | 主线被污染，后面每个改动都要绕着它走 |
| "计划写好了，我直接开始写代码" | 计划要先被人看一眼。自己写自己批等于没有计划 |

## 与其他技能

- 主干流程与门禁：`project-pipeline`（G6 计划是硬门禁）
- 每个任务内部的纪律：`dev-quality`
- 长任务跨会话：`plan-weave`（持久任务图，比 todo 重）
