---
name: how
description: Use when someone asks how a subsystem, feature, or flow works in a codebase, or wants an architectural critique of an area — explores in parallel and produces a senior-engineer-level explanation. 用于解释代码库里某个子系统、功能或流程怎么运作，或对某块架构做批判性评审。触发词：how, 代码讲解, 架构评审, 读懂代码。
---

# how — 讲清代码库里的某块是怎么运作的

回答「X 是怎么工作的？」：探索代码，产出一份资深工程师接手该区域时能看懂的解释。可选：解释之后再做一轮架构批判。

## 适用与不适用

| 场景 | 用不用 |
|---|---|
| 问某个子系统、功能或流程怎么运作（「消息虚拟化怎么实现」） | 用 |
| 接手一块陌生代码，先建立心智模型 | 用 |
| 想听架构问题 / 设计批评 | 用，走 Critique 模式 |
| 审一个 diff、PR 或 AI 生成的改动 | 不用，用 `review-ai-code` |
| 设计新架构、重构分层、写 ADR | 不用，用 `dev-architecture` |
| 把项目做成汇报演示 | 不用，用 `project-report` |

## 两种模式

1. **Explain**（默认）— 探索代码并解释
2. **Critique** — 先解释，再派多个独立 critic 找架构问题

用户问「有什么问题 / 怎么改进 / 设计得怎么样」→ Critique；只问怎么运作 → Explain。

## 主流程（Explain）

### 第 1 步：理解问题并判断复杂度

先明确用户在问什么：一个子系统、一条功能流程、一个架构全貌，还是一次运行时的追踪。含糊时按最合理的理解直接开干，开头写明你的理解，让用户纠正，不要反问。

判断复杂度：
- **简单**（单个模块、小工具、「函数 X 怎么工作」）→ 跳过 explorer，直接走第 2b 步
- **复杂**（跨多个文件/服务的子系统、横切功能、整体架构）→ 走第 2a 步，先并行探索再综合

拿不准时先走简单路径：explainer 卡住了再补 explorer。

### 第 2a 步：并行探索（仅复杂问题）

把问题拆成 2–4 个互不重叠的探索角度，一次消息里并行派出所有 explorer 子代理。每个 explorer：

- 用 `references/explorer-prompt.md` 当基础 prompt，加上它负责的探索角度
- 只读：不写文件、不改代码
- 返回结构化发现：找到的组件、追踪到的流程、读过的文件、边界、非显而易见的东西、未解问题

角度示例（「消息虚拟化怎么工作」）：数据模型与状态管理 / 渲染管线与 DOM / 滚动与测量基础设施。窄问题 2 个 explorer 就够，宽子系统最多 4 个。

### 第 2b 步：直接解释（仅简单问题）

派一个只读子代理（或自己）探索并解释，一遍完成，按 `references/explainer-prompt.md` 的沟通风格与输出格式。

### 第 3 步：综合（仅复杂问题）

explorer 全部返回后，派一个只读 explainer 子代理，把各角度的发现合成一份连贯解释：合并重叠、按代码裁决矛盾、补缺口。prompt 用 `references/explainer-prompt.md`。

### 第 4 步：呈现

把 explainer 的输出交给用户。可以轻微润色或补充对话上下文，但不要大改——explainer 的表达就是产品。

### 输出结构（按问题裁剪，不是每节都要）

- **Overview** — 1–2 段：这是什么、做什么、为什么存在
- **Key Concepts** — 理解后文需要的类型、服务、抽象，简短定义
- **How It Works** — 核心：触发 → 步骤 → 数据流向 → 决策点；用散文，不用伪代码；引用具体文件与函数；流程跨组件或分阶段时配 mermaid 或 ASCII 图
- **Where Things Live** — 相关文件/目录的简图
- **Gotchas** — 非显而易见、反直觉、历史包袱、坑

## Critique 模式

### 第 1 步：先解释

跑完上面的 Explain 流程（第 1–4 步）。不理解架构就没法批评。

### 第 2 步：派 critic

解释完成后，一次消息并行派 2–3 个 critic 子代理。每个 critic 拿到：

1. 第 1 步的解释（免得它重新探索）
2. 相关文件路径
3. `references/critique-rubric.md` 的评审维度
4. `references/critic-prompt.md` 的 prompt 模板

宿主能选模型时，给不同 critic 分不同模型做跨模型互评；不能选就用同一模型跑 2–3 个独立 critic，彼此不共享上下文。

### 第 3 步：主管判断

不是聚合器，是主管。把发现分四类：

- **Act on** — 值得现在修的架构问题
- **Consider** — 真问题，但成本/收益不确定
- **Noted** — 有效观察，低优先级
- **Dismissed** — 错的、缺上下文、或纯风格偏好

先呈现解释，再给批判结论——只想搞懂系统的人不该被迫读批判。

## 子代理工具

用当前宿主提供的子代理 / Task 工具（Alma 的 Task、Claude Code 的 Agent 等），子代理设为只读或探索型。

没有子代理工具时：自己在当前会话按 `references/explorer-prompt.md` 逐个角度探索（串行），再按 `references/explainer-prompt.md` 综合；Critique 模式自己按 `references/critique-rubric.md` 逐条审。

## 完成标准

- 解释覆盖从触发到结果的完整链路，没有含糊带过的步骤
- 引用具体文件路径、函数/类型名，读者能按图索骥
- 非显而易见的坑写进 Gotchas；没东西可写就省略这一节
- 追不下来的地方如实写「没能确定 X 与 Y 怎么连」，不编
- Critique 模式下，每条发现都有 severity（`structural` / `concern` / `observation`）、证据和影响

## 参考

- `references/explorer-prompt.md` — explorer 子代理 prompt 模板
- `references/explainer-prompt.md` — explainer 子代理 prompt 模板与输出格式
- `references/critic-prompt.md` — critic 子代理 prompt 模板
- `references/critique-rubric.md` — 架构批判 rubric

改编自 [poteto/how](https://github.com/poteto/how)（MIT，Lauren Tan），原许可见 `references/LICENSE.txt`。
