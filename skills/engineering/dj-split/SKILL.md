---
name: dj-split
description: "将 PRD 拆分为独立可执行任务，或把零散 issue/bug 报告分诊为 agent-ready 工单（原 dj-triage 职责已融合入本技能）；产出可路由任务列表并同步 issue 跟踪器。 触发词：拆分任务、分任务、切成 task、work breakdown、任务拆解、分诊、triage、issue 处理、新 issue、问题分类、工单流转。 Not for：把某张工单实际做出来 → dj-implement；工作大到超过一个会话 → dj-wayfinder。"
disable-model-invocation: true
---

# Split: PRD/Issue → 可执行任务

两种输入同一使命——把输入变成 agent-ready 的可派发工作：

- **PRD 档**：成形 PRD/功能描述 → 按依赖拆子任务（主流程）
- **分诊档**：零散 issue / bug 报告 / 外部 PR → 先分诊再归位（原 dj-triage 融合，见下）

Issue 跟踪器同步的完整机制、task/bug/feat 三类 issue 模板、结题评论模板、关闭正规流程（三重证据+checklist 勾选）与平台陷阱 → `references/issue-sync.md`。

## 输入

- PRD 档：`.dijiang/prd/` 下的 PRD，或用户提供的 PRD / 功能描述
- 分诊档：`.dijiang/tasks/` 内未分诊任务，或跟踪器新到的 issue / bug 报告 / 外部 PR

## issue 分诊档（零散输入先分诊再派发）

1. **类别先行**：`bug`（某处坏了）/ `enhancement`（新功能/改进），恰取其一
2. **双检查**：(a) 冗余——按领域概念搜代码库是否已实现；(b) 先前拒绝——读 `.out-of-scope/` 与拒绝史看相似请求
3. **验证主张**：bug 按报告步骤先复现再分诊；复现不了回问报告者（needs-info），不臆断根因
4. **归类落地**：可直接做 → 转入 PRD 档拆分；需补信息 → needs-info 两段笔记（已确认/仍需你提供）；需人工 → ready-for-human 注明原因；不该做 → wontfix 按因关闭
5. **快速覆盖**：维护者明说「把 xxx 移到 ready-for-agent」时信任直用不拷问，只确认是否写 brief

bug/feat 正文骨架与类型映射表 → `references/issue-sync.md`。

## 拆分原则

- **独立可发布** — 任务完成时系统仍可用（不破坏已有功能）
- **独立可验证** — 每个任务有自己的验收标准
- **合理颗粒度** — 通常半天内可交付；上限是「在**全新会话**里能稳定完成」，不是「读不读得下」
- **前后不依赖** — B 不因 A 未完成而无法开始（明确依赖的标 blocking）
- **可并行时给入口** — 票 ≥4 且互不阻塞时走 `references/task-graph.md` 的 frontier 并行，不串行空等

## 工作流

### 1. 分析 PRD

提取：User Stories/功能点列表、依赖关系、数据模型变化（如需）、接口变化（如需）。

### 2. 生成任务列表

按优先级和依赖排序输出。每个任务格式：

```markdown
## Task: <任务名>

**目标**：一句话说清楚这个任务做什么

**PRD 引用**：<PRD 中的对应 User Story 或章节>

**验收标准**：
- [ ] <可验证的条件 1>
- [ ] <可验证的条件 2>

**建议 skill**：dj-implement / dj-tdd

**依赖**：<无 / 依赖 Task X>
```

### 3. 建议执行顺序

列出推荐顺序（先做/可并行），如：Phase 1 基础能力（A、B 可并行）→ Phase 2 核心功能（C 依赖 A+B）→ Phase 3 增强（D、E 可并行，依赖 C）。

### 4. 输出

任务列表用于 dj-ask 路由；保存到 `.dijiang/tasks/` 或输出到对话中。

## 同步到 issue 跟踪器（可选）

若项目在本地任务外有真实跟踪器（Forgejo/Gitea/GitHub 等），每个任务**镜像**为一条 issue，本地任务为唯一权威源，不得只更新一侧：任务 → 创建 issue（目标/验收标准/依赖）并本地记录 issue 编号；状态变化/完成 → 补评论并关闭；依赖优先用跟踪器原生 blocking，否则正文标「Blocked by」。

🔴 **跟踪器写操作（创建/关闭 issue）前**：展示将创建/关闭的条目清单，经确认再执行。
**硬规则：双同步，禁单向推送**——本地任务与跟踪器 issue **双向记录**（本地记 issue 编号、issue 尾注本地任务路径）；只推一侧不回写另一侧 = 漏同步，视为违规。

**格式统一（必须）**：标题使用 `references/issue-sync.md` 规定的类型标记和优先级格式，正文固定骨架 + 尾注本地任务路径，不得自创格式。**类型必标**：缺陷修复另挂 `bug`、需求实现另挂 `enhancement`；**标签必挂**（只用仓库已有标签，缺的先建，P 级约定色见 references）。**关闭正规流程**：三重证据核实（跟踪器状态+本地提交+代码实证，不信推测）→ 结题评论 → 同步勾选正文验收 checklist → PATCH closed → GET 复核 → 本地同步 completed。模板全文与 API/平台细节（假 404 陷阱、Windows curl 临时文件、token 同命令内使用）见 `references/issue-sync.md`。
**下一步**：工单就绪后，建议下一步逐张调用 `dj-implement`（每张工单从全新上下文启动；有 Forgejo 镜像时按 issue-sync 正规流程关闭）。

## 失败模式

| 触发条件 | 一线修复 | 仍失败兜底 |
|---|---|---|
| 依赖成环（A↔B） | 拆出共享前置任务 | 停下报告环 |
| PRD 有遗漏无法拆 | 报告遗漏，不改 PRD | 交 `dj-output` 补 |
| 跟踪器创建 issue 失败 | 按 `references/issue-sync.md` 排查 | 本地任务为准，标待同步 |

## 边界

- 不实现任务——那是 `dj-implement` / `dj-tdd` 的事
- 不估计工时——只做功能拆解
- 不修改 PRD——发现遗漏报告而不是改

## 反例

| ❌ 不要做 | ✅ 正确做法 |
|---|---|
| 任务粒度过大 | 通常拆到半天内可交付，并以全新会话稳定完成为上限 |
| 任务互相依赖无法独立 | 重新划分边界使其独立 |
| 跳过 PRD 直接拆分 | 先确认需求文档化再拆 |
| 每个任务都给 dj-tdd | 简单的给 dj-implement，复杂行为给 dj-tdd |
**下一步**：工单就绪后，建议下一步逐张调用 `dj-implement`（每张工单从全新上下文启动；有 Forgejo 镜像时按 issue-sync 正规流程关闭）。