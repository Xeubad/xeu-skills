#!/usr/bin/env bash
# scaffold.sh — 为 project-pipeline 建立文档骨架
# 用法: bash scaffold.sh <目标目录> "<项目名>"
# 已有文件不覆盖。

set -euo pipefail

TARGET="${1:-}"
NAME="${2:-}"

if [ -z "$TARGET" ] || [ -z "$NAME" ]; then
  echo "用法: bash scaffold.sh <目标目录> \"<项目名>\"" >&2
  echo "例:   bash scaffold.sh ~/Documents/Alma/2026-11-17/myproj \"我的项目\"" >&2
  exit 1
fi

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TPL="$SKILL_DIR/templates"

if [ ! -d "$TPL" ]; then
  echo "找不到模板目录: $TPL" >&2
  exit 1
fi

mkdir -p "$TARGET/docs/diagrams" "$TARGET/docs/adr"

TODAY="$(date +%Y-%m-%d)"

copy_tpl() {
  src="$1"; dst="$2"
  if [ -e "$dst" ]; then
    echo "  跳过（已存在）: ${dst#$TARGET/}"
  else
    # 把标题里的占位符换成项目名
    sed "s/<项目\/功能名>/$NAME/g; s/<项目名>/$NAME/g" "$src" > "$dst"
    echo "  已建: ${dst#$TARGET/}"
  fi
}

echo "建立文档骨架: $TARGET  ($TODAY · $NAME)"
copy_tpl "$TPL/requirement-card.md"     "$TARGET/docs/01-需求卡.md"
copy_tpl "$TPL/architecture.md"          "$TARGET/docs/03-架构.md"
copy_tpl "$TPL/api-contract.md"          "$TARGET/docs/05-接口契约.md"
copy_tpl "$TPL/verification-matrix.md"   "$TARGET/docs/07-验收对照表.md"

if [ ! -e "$TARGET/CONTEXT.md" ]; then
  cat > "$TARGET/CONTEXT.md" <<'EOF'
# 领域语言

> 规则：一个概念只有一个名字，一个定义，两句话以内，不是"它做什么"是"它是什么"。
> 只收这个项目特有的概念；通用编程词（超时、重试、错误码）不收。
> 出现争议词时，选出最好的一个写进正条，其它叫法列在 `_Avoid_`。

## Language

**示例术语**：
一句话定义。
_Avoid_: 同一个东西的其它叫法

EOF
  echo "  已建: CONTEXT.md"
else
  echo "  跳过（已存在）: CONTEXT.md"
fi

if [ ! -e "$TARGET/docs/06-计划.md" ]; then
  cat > "$TARGET/docs/06-计划.md" <<EOF
# $NAME 实施计划

> 由 \`writing-plans\` 技能产出。每个任务必须：独立可验证 · 一次会话内做完 · 验收来自需求卡判据 · 写明不碰什么。
> 来源: docs/01-需求卡.md · docs/03-架构.md · docs/05-接口契约.md

**目标**：（一句话）

**架构**：（2-3 句）

**技术栈**：

## 全局约束

（版本下限、依赖限制、命名规则、平台要求，一条一行，值写死）

## 任务

### 任务 1: <组件名>

**文件**：
- 新建: \`exact/path\`
- 修改: \`exact/path:行号\`
**验收**：（对应需求卡第几条判据）
**不碰**：

- [ ] 步骤 1：
- [ ] 步骤 2：
EOF
  echo "  已建: docs/06-计划.md"
else
  echo "  跳过（已存在）: docs/06-计划.md"
fi

if [ ! -e "$TARGET/docs/08-讲清楚.md" ]; then
  cat > "$TARGET/docs/08-讲清楚.md" <<EOF
# $NAME · 讲清楚

> 每题 3–5 句，不许超。答不出来的那题，就是还没做完的部分。

## 1. 谁在用，用来干什么

## 2. 为什么这么设计，被否掉的方案是什么

## 3. 它坏的时候你怎么知道

## 一页纸总结

**问题**：
**方案**：
**关键决策**：
**结果**（带数字）：
**我还能改进的地方**：
EOF
  echo "  已建: docs/08-讲清楚.md"
else
  echo "  跳过（已存在）: docs/08-讲清楚.md"
fi

echo ""
echo "完成。骨架："
echo "  $TARGET/"
echo "    CONTEXT.md"
echo "    docs/01-需求卡.md      ← G1 硬门禁"
echo "    docs/03-架构.md        ← G3 硬门禁（八问）"
echo "    docs/diagrams/         ← 放 drawio 产物（.drawio + .svg）"
echo "    docs/05-接口契约.md"
echo "    docs/06-计划.md        ← G6 硬门禁"
echo "    docs/07-验收对照表.md  ← G7"
echo "    docs/08-讲清楚.md      ← G8"
echo ""
echo "下一步：填 docs/01-需求卡.md。填不出的槽位就是还没想清楚的地方。"
