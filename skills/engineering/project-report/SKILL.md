---
name: project-report
description: Use when turning a code project into a presentation for a report, review, defense, or demo — analyzing the repo, drawing system architecture diagrams, and delivering HTML slides (with PDF) and/or editable PPTX. 用于项目汇报、答辩、评审演示：先分析项目，再画系统架构图，产出 HTML 演示（附 PDF）或可编辑 PPTX。触发词：report, 项目汇报, 答辩, 架构图, PPTX。
---

# 项目汇报

把一个代码项目做成能直接拿去讲的演示。这个技能只管**串联**，具体活交给三个技能：

| 环节 | 交给 | 产出 |
|---|---|---|
| 系统架构图 | `baoyu-diagram` | SVG（嵌 HTML）+ PNG@2x（放 PPTX） |
| HTML 演示 | `frontend-slides` | 单文件 HTML，固定 1920×1080 |
| 可编辑 PPT | `presentations` | .pptx |
| PDF / 逐页 PNG | 本技能 `scripts/export.mjs` | .pdf + slides/NN.png |

## 第一步：先问三件事，再动手

1. **谁听、多长时间？** 决定页数。10 分钟 ≈ 8–12 页。
2. **讲着用还是读着用？** 讲着用 = 一页一个观点、大字；读着用 = 页面自带完整信息。对应 frontend-slides 的两种密度模式。
3. **交付什么格式？** 默认 HTML + PDF。对方要改稿才出 PPTX。

## 第二步：分析项目，只拿能落到证据的东西

按顺序读：README → 依赖清单（`package.json` / `go.mod` / `pyproject.toml`）→ 入口文件 → 目录结构 → `git log --oneline | head -30`。

每页汇报内容都要能指到出处（文件路径、提交号、命令输出）。**没测到的数字不写**，写"未测量"。

## 第三步：画架构图

用 `baoyu-diagram`。要和幻灯片同色时：

- 在 SVG 的 `:root` 里写幻灯片同一套颜色
- 转 PNG 时用 `--theme=svg-own`（保留 SVG 自带配色）。**不要用默认的 dark**，它会覆盖 SVG 里的颜色

```bash
bun ~/.config/magpie/library/skills/baoyu-diagram/scripts/main.ts arch.svg --theme=svg-own
```

嵌进 HTML 时直接内联 `<svg>`，宽度用 CSS 控制，别用 `<img>`（内联才能跟着主题和缩放走）。

## 第四步：做 HTML

按 `frontend-slides` 的流程走。实测踩过的坑：

- **背景变量必须设 `--slide-bg` 和 `--stage-bg`。** `viewport-base.css` 只认这两个，默认是白底。只设 `--bg-primary` 会导致浅色字写在白底上，几乎看不见
- 架构图那页给图留够宽度（1920 画布里 ≥1500px），否则中文标签挤成一团

## 第五步：导出 PDF

**用本技能的导出脚本，不用 frontend-slides 自带的 `export-pdf.sh`。** 原脚本每次都在临时目录 `npm install playwright` 再下载 Chromium，本机网络下会卡 5 分钟以上。

```bash
node ~/.config/magpie/library/skills/project-report/scripts/export.mjs deck.html 输出目录
```

- 驱动本机 Google Chrome，不下载浏览器
- 导出前关掉所有动画，截终态
- 产出 `<名>.pdf` + `slides/01.png…`，实测 2 页 5 秒
- `--scale=2` 出高清版

首次在新机器用：`cd ~/.config/magpie/library/skills/project-report/scripts && bun install`

## 第六步：要 PPTX 时

用 `presentations` 技能。架构图用第三步的 PNG@2x，不要在 PPT 里重画。两种格式共用一份 SVG 图源。

## 交付前自检

| 检查 | 怎么查 |
|---|---|
| 每页都看过 | 打开 `slides/NN.png` 逐张看，不是只看第一页 |
| 文字和背景对比够 | 截图里标题一眼能看清 |
| 架构图和代码一致 | 图里每个组件都能指到目录或依赖 |
| 数字有出处 | 每个数字能说出从哪来的 |
| 产物位置 | `~/Documents/Alma/YYYY-MM-DD/<项目>-汇报/`，报完整路径 |

## 红旗

| 你正在想 | 实际情况 |
|---|---|
| "架构图凭印象画就行" | 讲的时候被追问一个组件在哪，答不上来就露馅 |
| "导出没报错就行" | 白底浅字也不会报错。看截图 |
| "PPT 里再画一遍图" | 两份图源迟早对不上 |
| "加点动画显得高级" | PDF 里动画全丢，靠动画传达的信息会消失 |
