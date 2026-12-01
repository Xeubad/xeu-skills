---
name: dev-frontend
description: Use when building or restyling a web UI — visual direction, interaction and motion detail, React/Next performance, React composition, Ant Design usage, modern web baseline, or when an interface looks generically AI-generated. 用于前端界面设计、交互与动效、React/Next 性能、组件组合、Ant Design、现代 Web 能力选型、把"AI 味"界面改成有设计感的界面。触发词：frontend, 前端设计, React, Ant Design, 去 AI 味。
---

# 前端界面

七种场景，先判定再读。**别一次全读**——各自的判据会打架。

## 场景路由

| 处境 | 读这个 |
|---|---|
| 从零做一个界面，要定视觉方向 | `references/frontend-design/index.md` |
| 交互细节、按钮反馈、过渡动效 | `references/interaction-design/index.md` |
| React / Next 页面慢、渲染次数多 | `references/react-best-practices/index.md` |
| React 组件 props 越加越乱、布尔值满天飞 | `references/composition-patterns/index.md` |
| 用 Ant Design，不确定组件该怎么配 | `references/antd/index.md` |
| 要不要用某个新 API / 浏览器基线怎么定 | `references/modern-web-guidance/index.md` |
| 界面「一眼 AI 做的」：居中卡片、渐变紫、圆角阴影 | `references/unslop/index.md` |
| 要定风格方向 / 配色体系，需要 20 种风格的取舍 | `references/huashu-design/index.md` |

## 判据

**视觉**：先定一个方向再写代码。没有方向的界面会自动退化成"默认样式 + 一堆卡片"，那不是设计，是没做设计。

**交互**：每个可点的东西都要有**按下、加载、成功、失败**四个状态。只有 hover 效果等于只做了一半。

**性能**：先量再改。没有 profiling 数据的"优化"通常是把代码改复杂了而已。

**组件**：布尔 props 超过 3 个，说明该拆了，不是该加枚举。

**基线**：先确认目标浏览器，再选 API。倒过来会写出跑不起来的代码。

## 红旗

| 你正在想 | 实际情况 |
|---|---|
| "先随便排一下，回头再调样式" | 回头不会调。样式债是最不值钱也最难还的 |
| "多加个 loading 状态就行" | 失败态和空态才是用户真正会遇到的 |
| "这个组件先加个 props 顶一下" | 第 4 个 props 之后，它会变成谁都不敢改的东西 |
| "用最新 API 显得现代" | 用户浏览器不认，等于没做 |
| "界面能用就行" | 能用是底线，不是你交付的标准 |

## 与其他技能

- 主干流程：`project-pipeline`
- 组件写完的纪律（测试/验证）：`dev-quality`
- 架构与接口契约：`dev-architecture`
