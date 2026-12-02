---
name: dev-architecture
description: Use when designing a new service or module, deciding layer boundaries, refactoring tangled code into clean/hexagonal/DDD structure, unifying messy domain terminology, or recording a hard-to-reverse technical decision. 用于架构设计、分层与边界、Clean/Hexagonal/DDD、统一术语与领域模型、写架构决策记录 ADR。触发词：architecture, 架构设计, 分层边界, DDD, ADR。
---

# 架构与领域

三件事：**边界怎么划、术语怎么统一、决策怎么留证**。

## 场景路由

| 处境 | 读这个 |
|---|---|
| 设计新服务/新模块，要定分层和依赖方向 | `references/architecture-patterns/index.md` |
| 现有代码业务逻辑和 ORM/HTTP 缠在一起，要拆 | 同上，看 Clean / Hexagonal 章节 |
| 术语混乱：一个东西三个叫法 | `references/domain-modeling/index.md` → 产出 `CONTEXT.md` |
| 做了一个**难反转**的技术选择，要留证据 | `references/architecture-decision-records/index.md` |
| 想给每个决策都写 ADR | 别写。看下面的判定 |
| 架构定了要落地：分层目录、配置、错误处理、鉴权、缓存、实时、上线加固 | `references/fullstack-dev/index.md`（1037 行，含 9 份专题：API 设计 / 鉴权 / 数据表 / 环境 / 发布清单 / 选型 / 测试策略 / Django） |

## 分层只记一条

**依赖只能指向内层。** 业务逻辑不许 import 框架、ORM、HTTP、UI、具体数据库客户端。

判据很硬：**核心逻辑能不能在不启动数据库、不发请求的情况下被单元测试？** 不能，就是依赖方向错了，别争论设计风格。

## 领域模型只记一条

`CONTEXT.md` 是**术语表，不是设计文档**。
- 一个概念一个名字，两句以内，写"它是什么"不写"它做什么"
- 有争议的词选一个当正条，其它叫法列进 `_Avoid_`
- 通用编程词（超时、重试、错误码）不收

## ADR 什么时候写

三个条件**全部**满足才写，缺一个就跳过：

1. 难反转 —— 改回来代价很大
2. 不反直觉就会让人问"当初为什么这么干"
3. 有真实备选方案，你是权衡后选的

写成一段话就够。**"我们用了 PostgreSQL" 不是 ADR；"我们放弃读写分离，因为峰值 QPS 只有 40，多一套主从运维成本高于收益" 才是。**

## 红旗

| 你正在想 | 实际情况 |
|---|---|
| "架构以后再说，先跑通" | 以后不会再说。它就是长出来的，而且改不动 |
| "先按 MVC 分，反正都一样" | 分层的意义是依赖方向，不是目录名字 |
| "这个决策很明显，不用记" | 明显的决策三个月后也没人记得为什么 |
| "每个技术选型都写个 ADR" | 记录会变成日志，没人读。只写那三条都满足的 |
| "术语差不多就行" | 一个词两种含义，是最贵的 bug 来源 |

## 与其他技能

- 主干流程（架构是 G3 硬门禁）：`project-pipeline`
- 架构定完怎么拆任务：`dev-planning`
- 画架构图 / 流程图：`drawio`
