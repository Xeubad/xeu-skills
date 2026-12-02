---
name: dev-quality
description: Use when writing or changing code, fixing a bug, a test fails, deciding whether work is actually finished, or before merging/committing — routes to TDD, systematic debugging, completion verification, and code review. 用于写代码、改 bug、测试失败、判断是否真的做完、提交前自检、代码评审。触发词：quality, TDD, 调试, 完成验证, 代码评审。
---

# 开发质量（四道纪律）

写代码前后的四件事：**测试先行、定位根因、验完再说完了、评审当输入**。
每条都是硬纪律，不是建议。

## 先选一条路

| 你现在的处境 | 读这个 |
|---|---|
| 要加功能 / 修 bug / 改行为，还没动手 | `references/test-driven-development/index.md` |
| 觉得"这次先不写测试，回头补" | 同上，看 `The Iron Law` |
| 代码是一坨，想加测试却下不去手 | `references/tdd/index.md`（横切反模式） |
| 有东西报错 / 行为不对 / 性能掉了 | `references/systematic-debugging/index.md` |
| 想说"做完了 / 修好了 / 通过了" | `references/verification-before-completion/index.md` |
| 要提交、合并、或者让别人看 | `references/requesting-code-review/index.md` |
| 收到评审意见，正在想要不要改 | `references/receiving-code-review/index.md` |
| 动手之前，想先稳一下判断 | `references/karpathy-guidelines/index.md` |

## 四条铁律

1. **没有失败的测试，不许写实现代码。**
   先写测试 → 跑 → 看它失败 → 写最小实现 → 跑到通过。跳过"看它失败"这一步，等于没验证测试本身有效。

2. **没有定位根因，不许改代码。**
   "我猜是这里" 不是根因。复现 → 缩小范围 → 找到具体那一行 → 才动手。改完现象消失但没解释清楚，就是没修好。

3. **没有跑过验证，不许说完成。**
   "应该没问题"、"逻辑上对"、"编译过了" 都不是证据。判据是：跑起来、真数据、边界输入、失败路径，四样有输出。

4. **评审意见是输入，不是命令。**
   对的就改，错的就说清为什么不改。但**不许**用"这个不重要"当理由跳过——要么改，要么给出具体理由。

## 红旗：出现这些就停下

| 你正在想 | 实际情况 |
|---|---|
| "先写实现，测试后补" | 后补的测试只会迁就实现，测不出错 |
| "这个改动太小，不用测试" | 小改动是唯一值得测的那类，它成本最低 |
| "我先加个 try-catch 看看" | 止住了症状，根因还在，下次换个地方爆 |
| "日志里看起来没问题" | 没复现过的问题不算定位 |
| "跑过一次了" | 跑的是 happy path 吧 |
| "评审的人不懂这个模块" | 他不懂还能挑出来，说明真有问题 |
| "时间不够，先合了再说" | 合进去的债，利息比现在的时间贵 |

## 改完自检三问

1. 这条改动的**测试**是什么？它先失败过吗？
2. 根因是**哪一行**，不是"哪个模块"？
3. 如果现在回滚，我怎么知道它真的坏了？——答不出，说明验证不足。

## 与其他技能

- 主干流程（门禁、产物、评分卡）：`project-pipeline`
- 任务怎么拆、怎么排：`dev-planning`
- 分层与边界怎么定：`dev-architecture`
