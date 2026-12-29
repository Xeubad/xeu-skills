# 文档模板集

模板里的标题用英文表示语义。写中文、英文或其他语言时，翻译标题和正文，保持全文只用一种正文语言；代码、命令、路径、API 名和配置键不翻译。仓库已有模板或标题风格时优先沿用仓库的。

常用标题对照：

| English | 中文 |
|---|---|
| Overview / Summary | 概述 / 摘要 |
| Features | 功能特性 |
| Getting Started | 快速开始 |
| Prerequisites | 前置条件 |
| Installation | 安装 |
| Usage | 用法 |
| Configuration | 配置 |
| Development | 开发 |
| Contributing | 贡献 |
| License | 许可证 |
| Background and Problem | 背景与问题 |
| Goals / Non-Goals | 目标 / 非目标 |
| Alternatives Considered | 备选方案 |
| Decision | 决策 |
| Detailed Design | 详细设计 |
| Risks and Mitigations | 风险与缓解 |
| Rollout, Migration and Rollback | 发布、迁移与回滚 |
| Open Questions | 待定问题 |
| Verification / Rollback | 验证 / 回滚 |
| Troubleshooting | 故障排查 |

写之前先读 [documentation-writing.md](documentation-writing.md)，交付前用 `scripts/lint_doc.py` 检查。运行 `python3 scripts/lint_doc.py <files> --type <type> --lang zh|en|other`；非中英文文档用 `--lang other` 跳过中文排版检查，仍检查结构、占位符和链接。

## README

适用：项目的对外入口。先让读者跑起来，再给细节；较长内容链接到 `docs/`。

````markdown
# <repo-name>

![CI](https://github.com/<owner>/<repo>/actions/workflows/ci.yml/badge.svg)
![License](https://github.com/<owner>/<repo>/blob/main/LICENSE)

一句话说明这个项目是什么、给谁用、解决什么问题。

## Features

- <可核验的功能点，写明具体能力或限制>
- <可核验的功能点>

## Getting Started

### Prerequisites

- <语言/运行时版本，带来源>
- <系统依赖或外部服务>

### Installation

```bash
<安装命令>
```

### Minimal Example

```bash
<最小可运行命令>
```

预期结果：<关键输出或可观察结果>。

## Usage

<常见任务，每个任务一段或一个命令>

## Configuration

| Option | Type | Default | Description |
|---|---|---|---|
| `<option>` | `<type>` | `<default>` | <作用、约束、是否必填> |

## Development

```bash
<安装开发依赖>
<运行测试 / 构建 / lint 的命令>
```

## Contributing

见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## License

见 [LICENSE](LICENSE)。
````

## Design Document (RFC)

适用：需要评审、影响接口/数据/部署方式或难以回滚的设计。ADR 可保留 Decision、Context、Consequences、Status 四节，其余按需精简。

````markdown
---
title: <Verb + object>
owner: <person or team>
status: draft | active | needs-update | deprecated
decision_status: proposed | accepted | rejected | superseded
last_updated: YYYY-MM-DD
review_cadence: quarterly
applicable_versions: <版本范围，若适用>
---

# RFC-NNN: <Verb + object>

## Summary

<结论、影响范围和评审状态，先写结果。>

## Background and Problem

<现状、约束、触发问题；给出证据或文件:行号。>

## Goals

- <本次要达成的结果>

## Non-Goals

- <明确不做的事情及原因>

## Alternatives Considered

| Alternative | Pros | Cons / Cost | Why rejected |
|---|---|---|---|
| <方案 A> | <优点> | <代价> | <淘汰原因> |
| <方案 B> | <优点> | <代价> | <淘汰原因> |

## Decision

<选择了什么，为什么，关键约束是什么。>

## Detailed Design

<接口、数据模型、流程、兼容性和边界情况；Mermaid 图不超过 15 个节点。>

## Risks and Mitigations

| Risk | Impact | Mitigation | Trigger |
|---|---|---|---|
| <风险> | <影响> | <缓解> | <何时触发> |

## Rollout, Migration and Rollback

- 发布步骤：<命令/开关/灰度>
- 数据迁移：<步骤或“不涉及”>
- 回滚触发：<条件>
- 回滚步骤：<命令或操作>

## Open Questions

| Question | Owner | Deadline |
|---|---|---|
| <待定问题> | <负责人> | <日期> |
````

## Runbook

适用：发布、恢复、迁移、值班操作。必须让另一个值班人照着做能完成并验证。

````markdown
---
title: <Operation name>
owner: <person or team>
status: active
last_updated: YYYY-MM-DD
review_cadence: monthly
applicable_versions: <版本或服务范围>
---

# <Operation name>

## Summary

<什么时候用这份手册；目标结果是什么。>

## Prerequisites

- 权限：<角色/凭据来源>
- 环境：<系统、版本、网络>
- 前置检查：<命令及预期结果>

## Procedure

### 1. <Step name>

```bash
<command>
```

预期输出：<关键输出>。证据级别：V1/V2/V3。

### 2. <Step name>

```bash
<command>
```

预期输出：<关键输出>。证据级别：V1/V2/V3。

## Verification

<验证命令/控制台/指标，以及健康标准。>

## Rollback

- 触发条件：<条件>
- 步骤：

```bash
<rollback command>
```

## Troubleshooting

| Symptom | Checks | Action |
|---|---|---|
| <现象> | <检查项> | <操作> |

## Maintenance

<何时需要更新，例如版本升级、路由变化或操作失败后。>
````

## Reference / API

适用：查字段、参数、返回值和错误码。参数表不能留空单元格。

````markdown
# <API or module name>

## Overview

<提供什么能力，适用与不适用范围。>

## Parameters

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `<name>` | `<type>` | Yes/No | `<default>` | <含义、取值范围、约束> |

## Example

```bash
<request>
```

预期响应：

```json
{"example": "success response"}
```

## Errors

| Code | Meaning | Action |
|---|---|---|
| `<code>` | <触发条件> | <处理建议> |

## Compatibility

<最低版本、废弃字段、迁移说明。>
````

## Troubleshooting

适用：已经出现故障，需要定位根因并修复。

````markdown
# Troubleshooting: <symptom>

## Summary

<影响范围、典型症状和根因。>

## Evidence

- 日志/指标/告警：<可核验的证据或文件:行号>
- 受影响版本：<版本范围>

## Diagnosis

1. <检查项>
2. <检查项>

## Resolution

1. <修复步骤，含命令和作用范围>
2. <验证方法>

## Prevention

<监控阈值、告警、配置约束或回归测试。>

## Related

<相关 runbook、设计文档或 issue。>
````

## Concept

适用：解释一个概念、约定或架构决策的背景，帮助读者建立正确理解。

````markdown
# <Concept name>

## Definition

<一句话定义；首次出现的缩写给全称。>

## Why It Exists

<它解决什么问题，不解决什么问题。>

## How It Works

<最少必要的机制说明、边界和约束。>

## When to Use

- <适用的场景>

## When Not to Use

- <不适用的场景>

## Example

<可核验的最小示例或具体场景。>

## Misconceptions

- <常见误解及纠正>
````

## 使用提醒

- 模板是起点，不是交付标准：删掉不适用的小节；保留必需小节（例如 runbook 的前置条件、验证、回滚，设计文档的备选方案和决策），不适用时明确写“不涉及”。
- 模板里的 `<...>` 必须替换为真实值；没有核实的内容标注 `<!-- UNVERIFIED: ... -->`，不能把占位符或猜测留在交付文档里。
- 一份文档只选一个主模板；需要另一类内容时用链接衔接，不要把 README、RFC、runbook 混成一篇。
