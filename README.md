# 帝江 (DiJiang)

> 浑敦无面目，是识歌舞。——《山海经·西山经》

融合 [mattpocock/skills](https://github.com/mattpocock/skills)、[ponytail](https://github.com/DietrichGebert/ponytail)、[Waza](https://github.com/tw93/Waza) 三大 skill 库的工程工作流。

## 定位

DiJiang 是一套纯 skill 集合，提供 AI 辅助开发的工作流能力。无需编译，无需运行时，不绑定特定 agent。

- **`dj-*` skills**：提供需求对齐、实现、排查、质量检查、审计、文档等原子工作能力。
- **`dijiang-*` skills**：提供 session 管理（启动、继续、收尾）。
- **`dj-memory`**：项目记忆管理，其他 skill 可调用。
- **`dj-setup`**：项目初始化和旧版迁移。

## 安装

```bash
# 1. 复制 skills/ 整个目录到你的项目（保持内部结构——共读参考随技能走）
cp -r skills/ /path/to/your-project/

# 2. 在 agent 中运行 dj-setup 初始化
# Call the Skill tool with "dj-setup"
```

> 只装 skills 即完备：技能引用的纪律文档（反模式/证据门/决策阶梯等）在各技能 `references/` 内，随 `skills/` 整体迁移；`docs/` 是本仓库开发面文档（ADR/架构/发版），使用方无需复制。

新项目会创建 `.dijiang/` 目录（tasks/ + memory/ + spec/ + config.toml）。

## Skill 清单

完整技能索引（每个技能的触发方式与调用模式）见 `AGENTS.md` 的「Skill 路由」一节。

## Canonical Workflow

```
none
  └─ dj-setup（初始化）或 dj-ask（新任务分流）
planning
  └─ dj-grill（对齐），必要时 dj-output → dj-split
in_progress
  ├─ dj-implement / dj-tdd / dj-hunt / dj-design / dj-script
  ├─ dj-regression-guard（改码三明治护送）
  └─ dj-check（质量门禁）
completed
  └─ dijiang-finish-work（验证 + 提交 + 归档）
archived
  └─ 只读；如需继续则重新创建任务
paused
  └─ dijiang-continue（恢复）
```

## 全局约束：Git 安全工作流（Worktree-First）

1. 主工作区永远干净，只做同步，严禁在主目录上直接写代码。
2. 每个功能一个独立 worktree，所有开发均在 worktree 中进行。
3. 合并需用户确认。
4. 回滚必须备份 + 确认。
5. 禁止自动执行破坏性操作。
6. 提交信息遵循 Conventional Commits，使用中文编写。

## 项目结构

```
DiJiang/
├── skills/
│   ├── engineering/
│   │   ├── dj-grill/SKILL.md
│   │   ├── dj-implement/SKILL.md
│   │   ├── dj-tdd/SKILL.md
│   │   ├── ...
│   │   ├── dj-setup/SKILL.md       (初始化)
│   │   ├── dj-memory/SKILL.md      (记忆管理)
│   │   ├── dijiang-start/SKILL.md
│   │   ├── dijiang-continue/SKILL.md
│   │   └── dijiang-finish-work/SKILL.md
│   └── productivity/
│       └── dj-write/SKILL.md
├── docs/
│   ├── adr/               # 架构决策记录
│   ├── references/        # 跨技能参考文档
│   └── guide/             # 使用指南
├── CONTEXT.md             # 领域术语表
├── AGENTS.md              # Agent 路由索引（唯一入口文档）
├── CHANGELOG.md           # 变更日志
└── .gitignore
```

## 设计原则

1. **Predictability** — 每次运行走相同流程。
2. **YAGNI** — 不需要的不写，stdlib 能做的不引入依赖。
3. **Fail-safe** — 破坏性操作必须确认，回滚必须备份。
4. **Composable** — skill 之间可串联，也可单独使用。
5. **Runtime-neutral** — 不绑定特定 agent，纯 skill 无运行时依赖。

## 参考

- [mattpocock/skills](https://github.com/mattpocock/skills) — 纯 skill 设计思路来源
- [ponytail](https://github.com/DietrichGebert/ponytail) — 极简工程纪律
- [Waza](https://github.com/tw93/Waza) — skill 库参考
