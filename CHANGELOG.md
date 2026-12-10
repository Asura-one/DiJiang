# 变更日志

## [未发布]

### agent 面文本清理（item 135）

- 技能索引收敛成单一事实源：`AGENTS.md` 的技能表改由 `skills/*/*/SKILL.md` frontmatter 机械生成（`scripts/gen_skill_index.py --write`），覆盖 43/43；删除 `dj-ask/references/skill-catalog.md`、README 技能表两份重复清单，唯一不重复的「阶段边界五选项」迁进 `routing-table.md`。
- `verify_skills.py` 新增三条守卫：`skill-index`（生成块必须与 frontmatter 一致）、`skill-counts`（生成块之外禁止手写技能数）、`version`（`version-management.md` 的当前版本必须等于 CHANGELOG 最新版本标题）。
- 修掉存量漂移：`docs/architecture.md` 手写技能树、`docs/design.md` bucket 计数、`docs/guide/context-diet-runbook.md` 实测口径里的手写技能数，`version-management.md` 当前版本 2.4.1 → 2.6.1。
- 19 个 `test-prompts.json` 从零消费者接进 pytest（结构、技能名解析、必填字段），用例 115 → 154。
- 删除 `docs/references/fusion-scan-archive-2026-11-18.md`（历史归档，结论速览保留在 `docs/guide/fusion-scan-2026-11-18.md`）。

- `dj-research` 增验收度量回路：问题清单先行、`research/score.tsv` 逐问记分（`qid/answered/sources/primary/contradict`）、反证检索留痕、停止条件为「目标 + 迭代下限」。新增 `scripts/measure_research.py` 输出 `METRIC`，权重按「只靠断言拿不到及格分」设计（单来源无反证上限 0.2）。
- 38 个技能 `description` 补 `Not for` 排除段，消解相邻技能误触发；`dj-channel` 顺带删除两处与反例表、生命周期表重复的表格行以腾出余量。
- `dj-correct` 增「新增检查准入」三问（抓住哪个真实旧错 / 在该错上跑出失败 / 证据写进提交说明）与「lint 报错必须写出修法」。
- `dj-check` 增形式模型门（并发、重试、状态机改动须回放历史 bug 并跑进 CI）、验收申报制（逐项 verified / not run / inconclusive，缺验收命令时问用户）与每步一个独立可验证 PR。
- `dj-regression-guard` 增 S1.5 灵敏度证明：改码前注入已知退步确认基线变红，否则不得开始修改。`dj-evolve` 增 `Seen N×` 升格闸门：同一教训跨 ≥3 个独立会话才可提候选。
- `dj-memory` 的 recall 段指向 `docs/references/durable-context-preflight.md`（此前该文档全仓零引用，不会被加载），该文档补「当前状态压过记忆」。
- `AGENTS.md` 增「串联契约」：技能边界用于分工，不缩小用户已授权的任务。
- 行为契约接入门禁：`tests/behavior-cases.json` 从 4 例扩到 16 例，新增 `tests/test_behavior_cases.py` 与 `tests/test_measure_research.py`；同时修正 `measure_research.py` 权重，单来源调研不再能拿到 0.4 分。

- 修正 `dj-split` 任务颗粒度与 issue 标题规范冲突，并去除重复的下一步指引。
- 调整 `dj-check` 验收命令推导顺序与问题分级依据；修正 `dj-implement` 截断文件恢复规则，避免覆盖未提交改动。
- 加固 `dj-setup` 旧版迁移的备份、字段保留、冲突处理、续跑与删除确认；补充迁移评测检查。
- 移除 `dj-reason` 与硬规则/反例重复的 Gotchas，保留分析深度与推荐要求。
- 口径（`git ls-tree -r -l`，基线 `e35b3e0` → 本批，含本条目自身）：`.md` 803,711 → 776,144 B（-27,567，-3.4%）、`.py` 166,092 → 187,029 B（+20,937，守卫、生成器与测试）、全仓 1,130,244 → 1,123,614 B（-6,630）。结论是「把复述文本换成可执行检查」，不是净减字节。

## [2.6.1] — 2026-11-20

工作流一致性修复批（技能体系评估产出，6 项 + 红线体检）：dj-ask 主流程与各 SKILL.md 递归守卫/衔接语义的对账修复。

- **B1** `dj-ask` 主流程 tdd 措辞 → 「dj-implement/dj-tdd 并行入口、主会话选择」，消除与 dj-implement Recursion Guard「不得派发 dj-tdd」的自相矛盾（三处证据 vs 一处异类）
- **B2** `dj-check` Outcome Output 拼写修正 `dijjiang`→`dijiang-finish-work`
- **B3** `dj-output` 双编号序列去重：主流程统一 1-5（核对代码一致性升为步骤 4），删重复「对抗式审查/保存」段，「设计文档模板」升二级节
- **B4** `dj-ask/references/routing-table.md` 补 8 个 skill 触发词行（dj-read/dj-absorb/dj-gov/dj-memory/dj-channel/dj-wizard/dj-wait-what/dj-questionnaire），兑现「完整关键词表」声明
- **B5** 拷问门禁校验落地：`dijiang-continue`（in_progress→实现类推荐前读 `meta.grilling`）+ `dj-implement`（准备段 🔴 门禁条 + Hard Rule 9），补上「grill 写入证据但无人读」的 enforcement 缺口
- **B6** 回归护送语义统一：dj-implement/dj-hunt 统一为「协议内联执行、非派发；全量档由主会话转交 dj-fullstack-testing」
- 附带：dj-implement 瘦身至 2958 字符（3000 红线合规）

## [2.6.0] — 2026-11-18

参考项目融合批（A/B/C 三批 + 遗留瘦身批）：输入 referens/ 六项目更新、校样台对比报告（26 阶段 × Addy/Matt/Pstack）与琅嬛 11-09 后增量；经 5 只读子代理并行拆解 + 回源码四态重验，只收机制级可迁移点。全档案已清理删除，速览见 `docs/guide/fusion-scan-2026-11-18.md`。

### 批 A：门禁与验证强化（门禁自身不被削弱）

- `dj-regression-guard/references/quality-contract.md` + `scripts/floor_guard.py` — CONSTRAINTS 四列表 + ratchet + 五类「最便宜变绿」diff 检测（阈值下调/测试变易/检查器被禁/未完成 stub/例外表增行）+ 契约缺命令行检测；exit 2 绝不读作 0；`tests/test_floor_guard.py` 8 类突变自测（Adapted from Addy Osmani agent-skills constraint-driven-development，MIT）
- `dj-meta/references/trigger-testing.md` — 触发层测试：结构/触发/行为三层、fire/stays-quiet 配对案例、版本钉死；附 44 技能结构体检基线（触发词 44/44、负向边界仅 2 处）；dj-evolve 验证步接入「动到 description 就跑结构四查」
- `dj-check/references/review-dual-axis.md` — 发现反驳复核（直读即溶解降级/契约误读先修契约/3 轮上限/doubt theater 信号）+ 严重度四档（阻塞/应改/Nit/FYI）+ 结构处方 + 突变式审测试
- `dj-check/references/delivery-risk.md` — 风险主张 L1–L5 证据阶梯 + 单一安全事实
- `dj-implement/references/code-task-contract.md` — 版本敏感 API 的 DETECT/FETCH/CONFLICT/CITE 与 `UNVERIFIED` 标记
- `dj-meta/scripts/check_moved_lines.py` + context-diet 步骤 11/12 — 瘦身行守恒机械列举与已提交事后审计（Adapted from Waza 3.42 health，MIT）；`tests/test_check_moved_lines.py` 4 用例
- `dj-meta/references/anti-patterns.md` #33 分发态坍塌（每分发层单独取证）

### 批 B：多 agent 与无人值守治理

- `dj-channel/references/worker-contract.md` — WORKER.md 开工契约注入协议、委托产出验收（SHA/方法记录缺失重派一次、二次 gap 不算通过、worker 骗门禁→加固判据、门禁错→单独修不绕过）、模型路由三护栏（不超顶/slug 拒绝记忆/昂贵模型例外门）
- `dj-decision` 第 5 步「回来播报」— 假定用户只记得最后一条消息；白话进展 + 可当场拍板的待决清单（影响/证据/风险/推荐），不凑数不缩水
- `dj-split/references/task-graph.md` — frontier 并行 / 集成分支 / 独立 merger；串行仍是默认，票 ≥4 且互不阻塞才开并行
- `dijiang-finish-work` 步骤 6.5 + `references/merge-request.md` — 放行申请三段式：Summary / Evidence（Before-After 成对）/ Merge Danger（Door + Blast Radius）；申请不等于授权

### 批 C：微增量（11 项单行/小段）

dj-grill 把握度与委托识别、dj-tdd seam 注记、dj-hunt 突变落盘 diff 证明、dj-teach 答案位置轮换、dj-wayfinder 标签独占与真实编号、dj-ponytail ultra 质疑需求、dj-domain-modeling 词汇纪律（_Avoid_/通用概念排除/多上下文）、dj-memory 断言时间锚与 superseded、dj-ask/dj-split 上下文预算岔路与切片上限、dj-check 性能数字七问（measurement-review.md）、dj-verify 形式化验证两轻量机制、dj-loop 刹车词汇与防双跑、dj-evolve 口径冻结与逐 case 归因、anti-patterns #34 建议与命令分层。

### 批 D：遗留瘦身（红线清零）

- 44 技能 SKILL.md 超 3000 字符红线 **15 → 0**；只搬不删，整块原文外溢本技能 references（新增 evidence-artifacts/phase-details/final-selfcheck/report-template 等），正文留带条件指针
- 行守恒审计：`check_moved_lines.py` 报 70 条缺失行，逐条语义复核 0 条丢失（均为指针替换枚举、表格式重组、双份冗余去重）
- 报告文档拆分：速览 ≤2000 字 + 归档全文，历史词误报清除

### 验收证据

- `verify_skills.py`：**PASS 142 / WARN 13 / FAIL 0**（红线聚合条目清零；较基线 PASS 141/WARN 25）
- 门禁突变测试 9/9；floor_guard 8/8；check_moved_lines 4/4
- 触发层真实火率 not run（平台路由快照冻结、无可信评测入口，runbook 已声明「不测就别报数字」）

## [2.5.2] — 2026-11-18

测试脚本资产批：从三个开源 QA 技能库（anthropics/skills webapp-testing、fishzjp/qa-skills、petrkindlmann/qa-skills）吸收通用脚本，补上「纯 skill 库无脚本」的结构性缺口。落点定为技能内 `scripts/`（随 rsync 整目录投放 live），非仓库根 `scripts/`（不随技能走，单独安装即断链）。

### 批 A 新增

- `dj-fullstack-testing/scripts/with_server.py` — 多服务编排：端口+HTTP 双探活、日志落盘 `.temp/with-server/`、进程组级清理不留孤儿、退出码透传（Adapted from anthropics/skills webapp-testing，Apache-2.0；改造点见文件头）
- `dj-fullstack-testing/scripts/webapp_probe.py` — 页面探测三合一：`discover` 元素发现（喂步骤 1 枚举清单）/ `console` 控制台+网络失败监听（`--click` 触发 + `--fail-on-error`）/ `shot` 截图（Apache-2.0）
- `dj-fullstack-testing/scripts/enum_count.py` — 枚举交叉校验闸门：代码 grep 计数 vs checklist 条数，数差即 FAIL（Adapted from fishzjp/qa-skills `scan_signals.py` 确定性扫描思路，MIT）
- `dj-fullstack-testing/scripts/case_lint.py` — 用例红线闸门：编号规范/重复/模块号/占位符/不可判定预期（「不报错」红线）/异步时限/P0 占比（Adapted from fishzjp `case_lint.py`，MIT）
- `dj-fullstack-testing/references/test-artifacts.md` — 用例格式与报告机读摘要段契约（case_lint 的权威定义；§2 报告摘要是 report_lint 的校验对象）

### 批 A 变更

- `scripts/verify_skills.py` 幽灵脚本守卫改双解析：技能内文档先解析 `<技能目录>/scripts/`、再回退仓库根——技能内脚本随技能投放 live 后引用不断链
- `dj-fullstack-testing` SKILL.md / execution-detail.md 三处最小指针（交叉校验走 enum_count、编排走 with_server、用例契约读 test-artifacts）

### 验收证据（批 A）

- with_server：就绪探测→命令→清理（`lsof` 0 LISTEN）；失败路径打印日志尾部 exit 1
- webapp_probe：discover 抓全 4 按钮/2 链接/3 控件；console 点击触发 404+pageerror → `--fail-on-error` exit 1；shot 移动端整页落盘
- enum_count：fixture 3≤3 PASS / 4>3 FAIL exit 1；表头行正确剔除
- case_lint：违规夹具 5 错全抓（E1/E2/E4/E5/E6 + W4），干净夹具 0E0W，附录豁免
- `verify_skills.py --strict`：137 PASS / 0 FAIL（幽灵负例临时注入验证后已清理）

### 批 B 新增

- `dj-regression-guard/scripts/regression_check.py` — 修复复现验证：候选测试冻结到基线 worktree 上跑，「基线红（命中 symptom）+ 候选绿」才判定修复被测试锁定；会话状态机 `shows_the_bug / green_at_base / fails_at_candidate / flaky_at_base / tampered / red_without_symptom`，sha256 防篡改，退出码 0/1/2（Adapted from petrkindlmann/qa-skills regression-check.mjs，MIT；改语言无关：只看退出码+输出正则）
- `dj-fullstack-testing/scripts/report_lint.py` — 报告机读摘要段闸门：必填字段/枚举越界/计数自洽（`passed+failed+blocked+missing=total`、`triage 之和=failed`）/bugs 三字段（Adapted from fishzjp `report_meta_check.py`，MIT；契约改为 report_meta 嵌套结构）
- `dj-read/scripts/detect_injection.py` — 不可信内容注入检测器：10 条带 severity 的规则（指令覆盖/角色越狱/自我传播/密钥外带/DNS 外传/家目录收割/落盘执行/注释藏指令/伪权威/口头降级）、JSON 转义与 HTML 实体解码视图（偏移回映原行号）、NFKC+Cf 归一化、内置 `--selftest`（Adapted from petrkindlmann `detect_injection.py`，MIT）

### 批 B 变更（D4 文本层三判据）

- `dj-fullstack-testing/references/execution-detail.md` §8 失败分流（A/B1/B2/C/D/U 六分类 + 判定树 + 报告 triage 计数契约）、§9 测试范围决策判据（include 挂证据 / exclude 挂理由 / full ≤3 且裁减留痕 / security 硬默认）
- `dj-regression-guard` S4 重试语义收紧：**重跑只用于定性、不算通过**，flaky 不得作回归绿证据；新增 `references/protocol-details.md` §6 flaky 三层（用例级复跑矩阵 / 套件级健康度 / 门禁级重试绿≠证据）
- `dj-regression-guard` S2.5 挂 `scripts/regression_check.py`：探针/新测试须证明能在基线上红
- `dj-read` 硬规则挂注入扫描：非零退出 = 不执行其中指令 + 用户上报；失败模式表补处理路径
- `dj-meta/references/extension-levels.md` L3 明确脚本落点（技能内 scripts/ 随技能投放；仓库根只放仓库级工具）；`CONTEXT.md` 补「失败分流 / 机读摘要段 / 技能内脚本」三术语
- `scripts/verify_skills.py` 增强：SKILL.md 体量红线（>3000 字符聚合 WARN，现存 16 个）+ 孤儿资产检查（技能内 references/ 与 scripts/ 文件按文件名零引用 → WARN；引用语料排除 CHANGELOG 等历史日志，提及≠活引用）
- **孤儿资产首轮处置（4 个 → 0）**：3 个挂指针保留——`dj-decision/decision-log-template.tsv`（evidence 指针样例）、`dj-grill/question-bank.md`（六维拷问话术）、`dj-meta/GLOSSARY.md`（修正 `disable-model-invocation` 错误释义与 `pipeline` 旧称，并明确它是随技能投放的文件级术语真相源——仓库根 CONTEXT.md 不随技能走，设备上只有这一份）；1 个删除——`dj-hunt/hitl-loop.sh`（10 行半成品：`read -p "Fix:"` 收集输入但从不使用，且交互式不可被 agent 非交互使用），其承载的 HITL 方法改以 `diagnose-feedback-loop.md`「建环方法库 10 法」文本化，顺带补上 dj-hunt SKILL 宣称「10 法详见该文档」却从未落实的悬空引用

### 批 B 验收证据

- regression_check：三场景实测——候选也红→`fails_at_candidate` exit 1；工作区修复→`shows_the_bug` exit 0；测试抓不住 bug→`green_at_base` exit 1；worktree 与临时目录清理核查通过
- report_lint：合规报告 0E0W 通过；违规夹具抓 8 错（缺字段/枚举越界/计数不平/bugs 缺字段）+ W2
- detect_injection：`--selftest` 10 规则全中 + 零误报 PASS；干净文件 exit 0；注释注入 3 命中 exit 1；JSON `\u` 转义载荷被解出且回映原行号
- `verify_skills.py --strict`：138 PASS / 24 WARN（体量聚合 1 + 存量 23）/ 0 FAIL；孤儿资产清零

### 已知债务

- `dj-fullstack-testing` SKILL.md 3808→4004 字符（存量超 3000 红线，本批仅加 3 句指针；瘦身单独成批，不做静默压缩混提交）

## 历史索引：2.5.1 及更早（已折叠）

2.5.1 及更早的逐条记录折成一行摘要，只保留版本号、日期与一句话主题。完整条目在 git 历史里：`git log --follow -- CHANGELOG.md` 或 `git show <commit>:CHANGELOG.md`。新增版本仍按上文格式完整书写。

| 版本 | 日期 | 主题 |
| --- | --- | --- |
| 2.5.1 | 2026-11-09 | 平台进化回灌：dj-absorb 融合形式终局规则 + Hard Rule 9 拷问；live-sync 加第 0 步「同步前对账」；新增 `docs/guide/pstack-fusion-usage.md` |
| 2.5.0 | 2026-11-09 | pstack 融合批：新增 dj-decision / dj-correct / dj-verify；dj-ask 路由三件套挂载；新增 `principles-glossary.md` |
| 2.4.1 | 2026-11-05 | finish-work 第 11 步「Live 副本同步」：repo→live 单向，永不反向 |
| 2.4.0 | 2026-11-05 | dj-ask 路由图对齐 2.0–2.3 变动：入口匝道 3→5，补收尾闭环 |
| 2.3.0 | 2026-11-05 | ADR-009 只装 skills 场景：13 份共读参考迁进消费者技能的 references，引用按安装面改写 |
| 2.2.0 | 2026-11-05 | 新增 `release-verification.md`（发版验证协议）；anti-patterns #31/#32 |
| 2.1.0 | 2026-11-05 | dj-audit 第四档 profile `pattern`：重复结构与抽象机会扫描 |
| 2.0.0 | 2026-11-05 | 全库健康审计：退役 dj-pattern / dj-teach，dj-triage 并入 dj-split，技能 43→40 |
| 1.4.1 | 2026-11-05 | 幽灵命令审计：修技能引用的不存在 CLI，补 audit-inventory.sh / wizard-template.sh 与 phantom-scripts 门禁 |
| 1.4.0 | 2026-11-05 | 琅嬛知识库吸收：新增 dj-loop、6 份跨技能参考、ADR-008 |
| 1.4.0 | 2026-09-20 | 归档 `.pi`/`.claude`/`.codex` 等本地目录与 9 份历史文档；重写 architecture / design / guide |
| 1.3.0 | 2026-09-20 | 归档 dj-debt / dj-health（并入 dj-audit），技能 43→41 |
| 1.2.0 | 2026-09-20 | 新增 dj-ask 全局 flow 路由图 |
| 1.1.0 | 2026-09-20 | 新增 dj-regression-guard 与 dj-fullstack-testing（ADR-006） |
| 1.0.0 | 2026-09-17 | Rust CLI 运行时迁移到纯 skill 架构；新增 dj-setup / dj-memory |
| 未发布 | 2026-10-28 | 退役 dj-spec-bootstrap；dj-dispatch 并入 dj-ask，技能 44→42 |
| 0.14.2 | 2026-08-11 | `skills --validate`（frontmatter schema）与 `make ci` 扩展 |
| 0.14.1 | 2026-08-11 | 明确 scope boundary；task 引用与远程 template 路径校验 |
| 0.14.0 | 2026-08-10 | Unicode 字符预算、managed artifact inventory、compaction 后 dialogue 恢复 |
| 0.13.7 | 2026-07-27 | provisioned worktree 链接项目 `.pi` runtime |
| 0.13.6 | 2026-07-23 | finish-work 版本门禁与版本权威读取顺序 |
| 0.13.5 | 2026-07-23 | crate 版本统一到 Cargo workspace |
| 0.13.0 | 2026-07-20 | 粗粒度回填：CLI/task/workflow 迭代至 0.13 线 |
| 0.12.0 | 2026-07-16 | 粗粒度回填：中间次要版本区间 |
| 0.11.0 | 2026-07-13 | 粗粒度回填：0.10.0 之后功能与修复区间 |
| 0.10.0 | 2026-07-11 | Python 脚本辅助层、workflow-state 面包屑、任务层级、会话识别、记忆检索 |
| 0.9.0 | 2026-07-08 | Python 脚本导入路径与 spec 注册表初始结构 |
| 0.6.2 | 2026-07-03 | CLI 自动化批：finish-work / doc-sync / spec-sync、Route Gate / Git Gate、mem 五层、channel |
| 0.6.1 | 2026-06-30 | `dijiang update`（hash 比较 + GitHub 下载）与 workflow 状态注入 |
| 0.6.0 | 2026-06-29 | Rust CLI 初始实现：多平台 configurator、五层记忆、channel、4 个 crate |
| Pre-0.6 | 2026-06-22→28 | 初始 skill 文件开发：dispatch 双层分类器、MUSE 记忆架构、证据-结论绑定 |
