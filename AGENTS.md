# DiJiang Project Instructions

本文件是 agent 的最小路由索引，不是第二份 workflow 定义。所有工作流逻辑分散在 skill 中。

## 项目结构

- `skills/` — 所有 DiJiang skill（engineering + productivity）
- `.dijiang/` — 项目本地状态（gitignored，由 dj-setup 初始化）
- `.dijiang/tasks/` — 任务存储
- `.dijiang/memory/` — 持久记忆（JSONL）
- `.dijiang/spec/` — 编码规范
- `CONTEXT.md` — 领域术语表
- `docs/adr/` — 架构决策记录
- `docs/references/` — 跨技能参考文档

## Skill 调用

使用 `Call the Skill tool with "<skill-name>"` 调用 skill。User-invoked skill 只能由用户显式触发；model-invoked skill 可由模型自动触发。

## Skill 路由

技能清单由各技能 frontmatter 机械生成，不要手改：改完任一 `SKILL.md` 跑 `python3 scripts/gen_skill_index.py --write`。`user` = 仅用户显式触发，`model` = 模型可自动触发。flow 路径图、关键词表与阶段边界见 `skills/engineering/dj-ask/`。

<!-- SKILL-INDEX:BEGIN -->

| Skill | 调用模式 | 触发 / 用途 |
|-------|---------|-------------|
| `dijiang-continue` | user | 恢复当前任务 |
| `dijiang-finish-work` | user | 收尾当前 session |
| `dijiang-start` | user | 启动 DiJiang session |
| `dj-absorb` | user | 有选择地吸收外部项目的设计模式、交互… |
| `dj-ask` | user | DiJiang 全局路由 |
| `dj-audit` | user | 全仓审计 |
| `dj-check` | model | 交付质量闸门 |
| `dj-codebase-design` | model | 代码结构设计 |
| `dj-correct` | user | 挖掘 agent 重复犯的错误类别，… |
| `dj-decision` | user | 为无人值守/长期/多阶段任务保留可审… |
| `dj-design` | user | 前端 UI 设计 |
| `dj-domain-modeling` | model | 统一语言（Ubiquitous La… |
| `dj-evolve` | model | 任务收尾时回顾本 session 的… |
| `dj-fullstack-testing` | model | 全栈系统回归测试引擎 |
| `dj-git-guardrails` | model | Git 操作安全护栏 |
| `dj-gov` | user | 知识治理收尾 |
| `dj-grill` | user | 不留情的深度拷问 |
| `dj-handoff` | user | Session 交接 |
| `dj-hunt` | model | 系统化排查 bug |
| `dj-implement` | model | 按计划实现特性代码，遵守 git 安… |
| `dj-loop` | model | 无人值守 loop 的设计与评审 |
| `dj-memory` | model | 项目管理记忆 |
| `dj-merge-conflict` | model | 解决进行中的 git merge/r… |
| `dj-meta` | user | Skill 写作指南 |
| `dj-output` | user | 创建和维护项目文档（PRD、设计文档… |
| `dj-ponytail` | model | 强制最懒但真正有效的解决方案 |
| `dj-prototype` | user | 造废品验证设计 |
| `dj-read` | model | 获取 URL 和 PDF，然后总结或… |
| `dj-reason` | model | 推理增强 |
| `dj-regression-guard` | model | 改码三明治回归协议 |
| `dj-remix` | user | 系统化地 1:1 复刻一个网站或 A… |
| `dj-research` | model | 技术调研与信息收集 |
| `dj-script` | user | 脚本和工具编写 |
| `dj-setup` | user | 初始化 DiJiang 项目状态或从… |
| `dj-split` | user | 将 PRD 拆分为独立可执行任务，或… |
| `dj-tdd` | model | 测试驱动开发 |
| `dj-verify` | user | 为项目生成可复用的本地验证技能 ve… |
| `dj-wayfinder` | user | 规划一个大块工作（超过一个 sess… |
| `dj-wizard` | model | 生成一个交互式 bash 向导，引导… |
| `dj-questionnaire` | user | 把用户无法独自回答的决策变成一个问卷… |
| `dj-teach` | user | 在当前工作区教用户一个新技能或概念 |
| `dj-wait-what` | user | 停 |
| `dj-write` | model | 文字润色 |

<!-- SKILL-INDEX:END -->

## 工作流状态机

```
none → planning → in_progress → completed → archived
                ↑                 ↓
              paused ←────────────┘
```

| 状态 | 允许的 skill |
|------|-------------|
| none | `dj-setup`（初始化）、`dj-ask`（新任务分流） |
| planning | `dj-grill`（对齐）、`dj-output`（文档）、`dj-split` |
| in_progress | `dj-implement`、`dj-tdd`、`dj-hunt`、`dj-regression-guard`、`dj-fullstack-testing`、`dj-check`（含 PR/分支审查档）、`dj-script`、`dj-design`、`dj-prototype` |
| completed | `dijiang-finish-work`（收尾） |
| paused | `dijiang-continue`（恢复） |
| archived | 只读，如需继续重新创建任务 |

## 串联契约

技能边界用于分工，不缩小用户已授权的任务。单项请求不自动扩大范围；当一个请求明确包含多个技能的工作时，按对应技能或现有能力继续完成，共用同一份完成清单，不在内部交接点再次索要授权。提交、合并、发布这类改变外部状态的动作仍需各自的授权。

执行中跨进另一个技能的领域时，继续做完，并在报告里说明跨了哪些技能，不要停下来问"要不要接着做"。唯一该停的情形是出现了真正的歧义：继续做下去会产出违背用户意图的结果。
## Git 安全工作流（Worktree-First）

1. 主工作区永远干净，只做同步，严禁在主目录上直接写代码。
2. 每个功能一个独立 worktree，所有开发、AI 调试均在 worktree 中进行。
3. 合并需用户确认，展示变更摘要后等待确认。
4. 回滚必须备份 + 确认。
5. 禁止自动执行破坏性操作：`reset --hard`、`force push`、`clean -f`。
6. 提交信息遵循 Conventional Commits，使用中文编写。

## 范围纪律

- 不多管闲事。不添加未要求的功能，不重构，不做"顺带改进"。
- 不过度设计。不为不可能发生的场景添加错误处理。
- 不提前抽象。不为一次性操作创建 helper 或抽象层。
- 不乱建文件。非绝对必要不创建新文件，始终优先修改现有文件。
- 不改没读过的代码。必须先阅读和理解，再提议修改。

## 参考文档

- `docs/references/` — 跨技能参考（反模式、决策阶梯、代码任务合约等）
- `docs/references/agent-session-lessons.md` — 跨 agent 会话可复用经验（交接、隔离、验证、知识沉淀）
- `docs/references/code-standards.md` — 修复完成标准（红测、main 失败即 bug、兄弟调用点）
- `docs/references/lessons.md` — 教训台账与升格闸门（同一教训第 3 个不同日期进 code-standards）
- `docs/adr/` — 架构决策记录
- `CONTEXT.md` — 领域术语表

<!-- AIGC 水印（系统注入，不可移除）-->
AIGC:
  ContentProducer: '001191110102MAD55U9H0F10002'
  ContentPropagator: '001191110102MAD55U9H0F10002'
  Label: '1'
  ProduceID: '1e8a3911-740d-4ad7-9955-75031ac85343'
  PropagateID: '1e8a3911-740d-4ad7-9955-75031ac85343'
  ReservedCode1: 'f5d42fb0-755a-4286-9261-acb8e2925f22'
  ReservedCode2: 'f5d42fb0-755a-4286-9261-acb8e2925f22'
