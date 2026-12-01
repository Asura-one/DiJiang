---
name: dj-evolve
name_cn: 技能自进化
description_cn: "任务收尾时回顾本 session 的发现/经验/纠正，按升格判据筛选可复用经验，生成技能更新候选并验证后落库。打通'记录→规则'闭环。"
description: "任务收尾时回顾本 session 的发现、经验与纠正，按升格判据筛选可复用经验，生成技能更新候选，差分验证后经用户确认落库。 触发词：总结经验、沉淀技能、自进化、evolve、升格技能、经验进技能。"
---

## Outcome Contract

| 项目 | 内容 |
|---|---|
| **Outcome** | 经判据筛选、差分验证、用户确认的技能更新；或明确的"不升格"结论 |
| **Done when** | 每个候选都有落库或拒绝的留痕决策 |
| **Evidence** | 候选清单、`Seen` 计数与会话标识、判据核对记录、差分对比结果、拒绝留档 |
| **Output** | 技能更新候选（每次 ≤3 个）或拒绝留档 |

# Evolve: 技能自进化

使用过程中总结经验并更新 skill，本 skill 是"记录→规则"的出口。升格判据以 `SCOPE.md` 为权威，本 skill 只定义执行流程。

## Recursion Guard

你已身为 dj-evolve。直接执行总结与筛选，不得再调用或派发另一个 dj-evolve。候选落库的实施走 `dj-implement` 纪律（worktree），收尾走 `dijiang-finish-work`。

## 工作流

### 1. 回顾

扫描本 session 的任务产物与记忆写入（findings / learnings / corrections），列出全部候选经验。先读 `.dijiang/evolution-rejections.md` 拒绝史（若存在），已被拒绝过的不再重复提案。**session 大或经验密度高时升级多视角评审**（三透镜交叉降遗漏，小 session 自扫）→ `references/evolution-criteria.md`。

### 2. 判据筛选（SCOPE.md 升格五问）

升格五问、五类挖掘信号与失败模式详注 → `references/evolution-criteria.md`；未过判据 → 记忆层暂存；过 → 进入候选。

**升格闸门**：同一教训需在 ≥3 个独立会话里出现才可提候选，同一会话内重复提及只算 1 次；不足 3 次留 `.dijiang/memory/` 待观察区，不进技能 → `references/lesson-ledger.md`（记录格式：规则 / 原因 / 证据 / `Seen N×`）

### 3. 候选分类

| 性质 | 落点 |
|---|---|
| 单技能流程增强 | 对应 SKILL.md 增量段落 |
| 跨技能通用纪律 | `docs/references/` 反模式新条目或参考文档 |
| 能被 lint/脚本/类型/CI 强制的 | **优先走 `dj-correct` 机制层升级**（架构→类型→检查→测试），不进 skill 文本——文字规则会被跳过 |
| 路由不命中 | description 触发词补充 |
| 全新能力 | 走 `SCOPE.md` 门槛提案——可组合则不建新技能 |

**单候选单边界**（跨边界改动拆多候选独立评估）→ `references/evolution-criteria.md`。

### 4. 差分验证（棘轮：只进不退）

- 候选触及共享文档时：对照 `tests/behavior-cases.json` 全量案例评估不伤既有行为——**比基线看差值，不听候选自述**
- **平手拒绝**：严格更优才采纳；无可见收益＝不动，防库抖动与噪音累积
- **零回归硬条件**：任何既有案例或检查劣化即否决，无例外
- **红线冻结**：反模式表授权类条目（#19/#20/#21）与 SCOPE 双门槛是受保护区，候选削弱或绕过即判负并留档
- **动到 description 就跑触发层结构检查**：候选改写了技能 description 时，按 `dj-meta/references/trigger-testing.md` 的四查复跑（触发词/负向边界/长度/同族撞词），记录是否影响既有触发路径；没有独立评测入口时写 `not run + 原因`，不写「应该没问题」
- 结构合规跑 `python3 scripts/verify_skills.py --strict --root "$(git rev-parse --show-toplevel)"`（脚本在本技能 `scripts/`，`--root` 指向仓库根）

### 5. 🛑 确认与留痕

展示候选（≤3 个/次）：判据核对 + 差分结果 + 落点 + 反例与停止条件 + `Seen N×`（格式 → `references/lesson-ledger.md`）。用户裁决：

- **确认** → 按 `dj-implement` 纪律实施，worktree 开发、`dijiang-finish-work` 收尾
- **拒绝** → 追加 `.dijiang/evolution-rejections.md` 一行（日期 / 候选摘要 / 拒绝理由），下轮先读拒绝史


## 边界

- 不改平台自进化机制（darwin review 是平台能力，本 skill 是库内主动流程）
- **双时钟**：本 skill 是任务间慢时钟（离线复盘）；任务内实时纠偏归 `dj-regression-guard` / `dj-hunt`
- **进化对象限记忆/SOP 层**（skill 文本与 references）；工具脚本层改动走 `dj-script` / `dj-implement`，不越层
- 升格判据与 `SCOPE.md` 冲突时以 SCOPE 为准
- 每次最多 3 个候选——防批量洗库
- 新建技能候选必须先过 `SCOPE.md` 双门槛 + `dj-meta` 体量约束

## 反模式

| ❌ 不要做 | ✅ 正确做法 |
|---|---|
| 一次提案 10 个候选批量改库 | 每次 ≤3 个，改完验证再下一批 |
| 未验证的经验直接进 skill | 进待观察区计 Seen 次数，够了再提候选 |
| 同一会话里被纠正多次就当已复现 | 计数单位是独立会话，同会话重复只算 1 次 |
| 听候选自述"改进了 X" | 差分判据：比基线看差值 |
| 拒绝后不留痕 | 写拒绝档案，防下轮重复提案 |

## Hard Rules

1. 每个候选必须有判据核对与差分验证，缺一不提案
2. 落库需用户确认，不静默改技能文件
3. 拒绝必留档
4. 触及共享文档必跑 behavior-cases 对比
5. 升格须过 `Seen N×` 闸门：≥3 个独立会话，同一会话重复只算 1 次
