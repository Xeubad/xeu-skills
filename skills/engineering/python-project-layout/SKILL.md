---
name: python-project-layout
description: Use when planning or refactoring Python project file structure, before starting a new Python project, or when files are scattered (utils dumping ground, reverse dependencies, missing tests). Generates layout skeleton & placement rules upfront, or audits existing projects and delivers step-by-step migration plan. 用于规划或整理 Python 项目文件结构、新项目开工前规划目录、或现有项目文件乱放（utils 垃圾堆、反向依赖、缺测试）。开工前生成目录骨架与存放规则，或扫描已有项目并给出分步迁移计划。触发词：Python 项目结构, 目录规划, 文件乱放, src layout, layout audit。
---

# Python 项目文件存放规划

目标只有一个：**任何一个新文件，都能从规则里直接查到它该放哪，不用现场想。** 规则写下来，再用工具检查，人和 agent 都按同一份规则来。

## 第 0 步：判断模式

先看当前目录：

- 没有 `.py` 文件，或者只有一两个 → **模式 A：开工前规划**
- 已经有一堆 `.py` 文件 → **模式 B：现有项目体检和迁移**
- 用户明确说"项目做完了，帮我整理"也走模式 B

不确定时，先跑一次体检脚本，看结果再定：

```bash
python3 <本技能目录>/scripts/audit_layout.py <项目根目录>
```

两种模式最后都产出同样两份东西：`docs/layout.md`（结构规划）和 `AGENTS.md` 里的"新代码放哪"小节。

---

## 模式 A：开工前规划

### A1. 问清楚 3 个问题（一次问完，能从上下文推断的就别问）

1. **项目类型**：CLI 工具 / 可复用的库 / Web API / 数据处理脚本 / 爬虫或自动化 / AI agent 应用
2. **规模预期**：一次性小工具（<10 个文件）还是会长期维护
3. **有哪些外部依赖**：数据库、HTTP API、文件、LLM、消息队列……

### A2. 选骨架

**规模决定分法：**
- 小工具（<10 个文件）→ 用"平铺"骨架，不切分层，别过度设计
- 会长期维护 → 用"分层"骨架；功能模块超过 3 个时，改成"按功能分 + 每个功能内分层"

**平铺骨架（小工具）**
```
mytool/
├── pyproject.toml
├── src/mytool/
│   ├── __init__.py
│   ├── __main__.py      # python -m mytool 入口
│   ├── cli.py           # 参数解析
│   └── core.py          # 主要逻辑（超过 300 行就拆）
└── tests/
```

**分层骨架（长期项目）**
```
myproject/
├── pyproject.toml
├── AGENTS.md
├── docs/layout.md
├── src/myproject/
│   ├── domain/          # 纯业务：数据模型、规则、计算。不碰 IO、不 import 框架
│   ├── services/        # 用例：把 domain 和 adapters 串起来完成一件事
│   ├── adapters/        # 外部世界：db/、http/、llm/、files/，每类一个子包
│   ├── entrypoints/     # cli.py、api/（路由）、jobs/（定时任务），只解析参数并调用 services
│   └── config.py        # 读环境变量和配置，全项目唯一入口
├── tests/
│   ├── unit/            # 镜像 src 结构：src/x/domain/a.py → tests/unit/domain/test_a.py
│   └── integration/
├── scripts/             # 一次性运维脚本，可以 import src，src 不能 import 它
├── notebooks/           # 数据探索（如果有）
└── .scratch/            # 草稿实验，进 .gitignore
```

**按功能分（功能模块 >3 个）**
```
src/myproject/
├── users/   {models.py, service.py, repo.py, api.py}
├── orders/  {models.py, service.py, repo.py, api.py}
├── shared/  # 只放 2 个以上功能真的都在用的东西，不准当垃圾堆
└── config.py
```

**按项目类型的调整：**

| 类型 | 调整 |
|---|---|
| 库 | 没有 entrypoints；公开 API 只从 `__init__.py` 导出，内部模块加 `_` 前缀 |
| Web API | `entrypoints/api/` 按资源分文件；schema（请求/响应模型）放 entrypoints，不放 domain |
| 数据处理 | 加 `pipelines/`（每个流程一个文件）和 `data/`（raw/、processed/，进 .gitignore） |
| 爬虫/自动化 | `adapters/` 下每个站点一个文件；解析逻辑放 domain，方便用保存下来的 HTML 做测试 |
| AI agent | `adapters/llm/` 隔离模型调用；prompt 放 `prompts/` 目录，用文件存，不写在代码里 |

### A3. 写规则（直接写进 docs/layout.md）

每个项目都适用的硬规则：

1. **根目录不能有 `.py` 文件。** 临时脚本放 `scripts/`，实验代码放 `.scratch/`
2. **依赖只能单向**：`entrypoints → services → domain`，`adapters` 实现 domain 定义的接口，domain 不能反过来 import 它们
3. **不准建 `utils.py` / `helpers.py` / `common.py` / `misc.py`。** 函数服务于谁就放在谁旁边；真的通用，就按用途命名（`text.py`、`timeparse.py`）
4. **单文件超过 400 行就拆**，按职责拆，不按行数平分
5. **测试镜像源码**：每个 `src` 模块在 `tests/` 下都有同路径的 `test_*.py`
6. **配置只有一个入口**：`os.environ` 只能在 `config.py` 里出现
7. **新建目录要写进 docs/layout.md**，写不清它放什么就别建

### A4. 生成"新代码放哪"对照表

根据选好的骨架，在 `AGENTS.md` 里写（项目已有 AGENTS.md / CLAUDE.md 就追加一节）：

```markdown
## 新代码放哪
| 要写的东西 | 位置 |
|---|---|
| 业务规则、数据模型 | src/<pkg>/domain/ |
| 调数据库 / 外部 API / 文件 | src/<pkg>/adapters/<类别>/ |
| 一个完整用例 | src/<pkg>/services/ |
| CLI 命令 / 路由 / 定时任务 | src/<pkg>/entrypoints/ |
| 一次性脚本 | scripts/ |
| 试验性代码 | .scratch/ |
找不到合适位置时，先停下来问，不要新建 utils.py 或在根目录放文件。
完整规则见 docs/layout.md。提交前运行：uv run pre-commit run -a
```

对照表要按项目的实际目录写，不要照抄模板。

### A5. 配自动检查

写进 `pyproject.toml`：

```toml
[tool.ruff]
src = ["src"]
[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP", "TID"]
[tool.ruff.lint.flake8-tidy-imports]
ban-relative-imports = "parents"

[tool.importlinter]
root_package = "<pkg>"

[[tool.importlinter.contracts]]
name = "分层依赖"
type = "layers"
layers = ["<pkg>.entrypoints", "<pkg>.services", "<pkg>.domain"]

[[tool.importlinter.contracts]]
name = "domain 不碰外部"
type = "forbidden"
source_modules = ["<pkg>.domain"]
forbidden_modules = ["<pkg>.adapters", "<pkg>.entrypoints"]
```

`.pre-commit-config.yaml` 里串上：ruff、ruff-format、`lint-imports`、本技能的 `audit_layout.py --strict`（有违规就返回非 0）。

平铺骨架的小工具只配 ruff 和 audit，不用 import-linter。

### A6. 落地

```bash
uv init --package <name>     # 默认就是 src layout
```

然后建目录、每个包放 `__init__.py`、写 docs/layout.md、AGENTS.md、配置文件，最后跑一次 audit，确认是干净的。

---

## 模式 B：现有项目体检和迁移

### B1. 体检

```bash
python3 <本技能目录>/scripts/audit_layout.py <项目根目录>
```

脚本会报告：根目录散落的 `.py`、utils 类文件、超长文件、没有对应测试的模块、反向 import、`os.environ` 散落位置、每个目录的文件数。

再自己补看脚本看不出来的东西：
- 打开最大的 5 个文件，看每个文件实际在做几件事
- 找出重复实现（同一个功能写了两遍）
- 找出死代码（没有任何地方 import 的模块：`grep -r "import <模块名>\|from <模块名>"`）

### B2. 给每个文件定归属

按 A2 选一个目标骨架（根据项目现在的规模选，不是按最初的想法），然后列一张迁移表：

| 当前文件 | 实际在做什么 | 目标位置 | 操作 |
|---|---|---|---|
| main.py | 参数解析 + 业务逻辑 + 写数据库 | entrypoints/cli.py + services/x.py + adapters/db.py | 拆分 |
| utils.py | 时间解析、发 HTTP、字符串处理 | 分别移到 timeparse.py、adapters/http.py、text.py | 拆分 |
| test.py | 临时试验 | .scratch/ 或删掉 | 移动/删除 |

操作只有四种：**移动、拆分、合并、删除**。

把这张表写进 `docs/layout.md` 的"迁移计划"一节，**先给用户确认再动手。**

### B3. 分步迁移（每一步都能单独提交）

1. **安全网**：没有测试的话，先给入口补一个冒烟测试（能跑起来、主流程输出不变）。项目做完了、没时间写测试的，至少记下"现在怎么运行、输出是什么"，迁移后对比
2. **配工具**：加 `pyproject.toml` 和 ruff，先修 lint，不动结构
3. **建骨架**：建好目标目录，此时还是空的
4. **一次只迁一个模块**：优先迁"被依赖最多的"（通常是数据模型），再迁调用它的。每迁一个：移动 → 修 import → 跑测试 → 提交
5. 文件移动用 `git mv`，保留历史
6. **最后才收紧**：结构稳定后再打开 import-linter 和 `audit --strict`
7. 写 AGENTS.md 对照表（A4），防止以后又乱回去

不要一次性大重构。迁移过程中一旦测试挂了，停下来修好再继续。

### B4. 项目已经完成、不再开发时

不需要上全套分层。目标是"别人（或半年后的自己）打开能看懂"：
- 根目录只留入口和 README，把脚本按用途归到几个目录里
- 删掉草稿、废弃版本（`main_old.py`、`test2.py`），删之前确认没被 import
- README 里写清楚：怎么装、怎么跑、每个目录放什么
- 跑通一次主流程，确认整理后还能运行

---

## 产出检查清单

交付前逐条确认：
- [ ] `docs/layout.md`：目录树 + 每个目录放什么 + 硬规则（模式 B 再加迁移计划）
- [ ] `AGENTS.md` 有"新代码放哪"对照表，和实际目录一致
- [ ] `audit_layout.py` 跑完没有违规（模式 B 中途可以有，但要写进计划）
- [ ] 测试 / 主流程在整理后依然通过
- [ ] 没有新建 utils.py，根目录没有 `.py`
