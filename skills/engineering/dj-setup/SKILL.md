---
name: dj-setup
description: "初始化 DiJiang 项目状态或从旧版本迁移：创建 .dijiang/ 目录结构、config.toml 和 CONTEXT.md。每个项目运行一次。 触发词：初始化项目、setup、新项目、迁移、初始化、安装。 Not for：项目已初始化、只是开工上手 → dijiang-start。"
disable-model-invocation: true
---

# 初始化 DiJiang 项目

为当前项目初始化 DiJiang 工作流状态。如果检测到旧版 `.dijiang/` 目录（含 agents/、references/、scripts/ 等子目录），执行迁移。

## 步骤

### 1. 检测现有状态

```bash
test -d .dijiang/ && echo "exists" || echo "missing"
ls .dijiang/ 2>/dev/null
```

### 2a. 新项目初始化

如果 `.dijiang/` 不存在，创建以下结构：

```
.dijiang/
├── tasks/          # 任务存储
├── memory/         # 记忆 JSONL 文件
├── spec/           # 编码规范
├── config.toml     # 项目配置
└── active_task.txt # 活跃任务指针（空文件）
```

创建 `.dijiang/config.toml`：

```toml
[project]
name = "<从 git remote 或目录名推断>"
developer = "<从 git config user.name 推断>"
```

创建空的 `CONTEXT.md`（如果不存在）。

### 2b. 旧版迁移

若 `.dijiang/` 含旧版内容，先盘点保留项、目标路径、备份和清理清单并向用户展示；确认后备份到新路径，失败则停止。

1. 按 `CONTEXT.md` schema 迁移 task 到原位置。标准字段按语义映射，保留 5 态 `status` 和现有 `meta`；其余顶层字段并入 `meta.legacy_fields`，同键冲突且值不同时停止。状态或 JSON 无法解释时停止，不降级。先临时写入并验证，再原子替换。
2. glossary 仅追加目标缺少的原文；ADR 仅移至不存在的目标。目标相同则核对后跳过，不同则停止且不覆盖。记录已完成项，支持中断后核对续跑。
3. 对照备份核验 task 数量、ID、状态、meta、legacy_fields 及其他迁移内容，并运行结构检查；任一差异都保留源数据并停止。
4. 全部验证通过后，才清理清单中已确认且已迁移的源文件；其他内容保留。

### 3. 新项目验证

仅新项目初始化后运行：

```bash
test -d .dijiang/tasks && echo "tasks: ok"
test -d .dijiang/memory && echo "memory: ok"
test -d .dijiang/spec && echo "spec: ok"
test -f .dijiang/config.toml && echo "config: ok"
test -f CONTEXT.md && echo "context: ok"
```


## 配置项

`.dijiang/config.toml` 支持以下可选配置：

```toml
[project]
name = "项目名"
developer = "开发者名"

[workflow]
grill_mode = "grill-me"  # grill-me | adaptive | grill-with-doc

[tracker]
type = "local"  # local | github | linear
```

## 失败模式

| 触发条件 | 一线修复 | 仍失败兜底 |
|---|---|---|
| 迁移中途中断 | 保留原数据，重跑迁移 | 停下报告，不覆盖 |
| config.toml 已存在 | 读取后合并新字段 | 冲突字段停下问用户 |
| 无法推断 project.name | 用目录名兜底 | 请用户给定项目名 |

## 反模式

| 不要 | 改为这样做 |
|---|---|
| 不要删除已有任务数据 | 保留 tasks/ 并迁移格式 |
| 不要删除已有记忆数据 | 保留 memory/ 中的 JSONL 文件 |
| 不要覆盖已存在的 config.toml | 读取后合并新字段 |
| 不要在迁移中丢失 spec 内容 | 保留 spec/ 目录原位 |
| 未迁移校验和用户确认前删除旧版文件 | 展示清单并等待确认；迁移验证通过后再清理 |
