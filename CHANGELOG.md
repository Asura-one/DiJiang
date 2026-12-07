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

## [2.5.1] — 2026-11-09

平台进化回灌 + 同步护栏 + 融合批使用指南（承接 2.5.0：finish-work 的 repo→live rsync 覆盖了平台 skill-evolution 写入 live 的两轮 dj-absorb 更新，本批从 `.backup` + 会话记录回灌修复）。

### 变更

- **`dj-absorb` 平台进化回灌**：融合形式前置判定终局规则（两条合法出路：内嵌，或新建 + 同批挂 dj-ask 三处路由，缺一即死技能；『必须内嵌不可新建』是过度矫正）+ Hard Rule 9（grill 逐轮拷问，live 抢先版首次入库）+ 四 Gotchas（四态分类/单一入口不挂路由/体积红线写前预算）；新增 `references/pstack-fusion-evaluation.md`（融合任务全存档：同构判断/落地清单/摸底备忘/Phase 3 实证教训，含平台进化 × 单向同步冲突复盘）。
- **name_cn 补链**：`dj-meta`（技能写作指南）/`dj-hunt`（系统化排障）/`dj-regression-guard`（回归守卫）——修平台进化链路的结构性阻断（live 副本缺 name_cn 时 skill-evolution 无法写入）。
- **live-sync-checklist 加第 0 步「同步前对账」**：rsync 前先 diff，live 有 repo 没有的内容（平台进化/热修）先回灌再同步——根治单向同步抹掉平台工作的盲区（2026-11-09 实证）。
- **新增 `docs/guide/pstack-fusion-usage.md`**：v2.5.0 融合批实用指南（说什么/会发生什么/什么时候值得说），index.md 挂链接与新技能叶。
- **第 0 步对账实战产出——live 旧快照回灌二批**：`dj-implement` 回灌平台进化实测陷阱集（multiedit 部分落盘/CRLF 假 diff/uv 三连坑/stash 归因/go:embed/端口影子/PowerShell 判定 → `references/tooling-pitfalls.md`）+ live 独有 references 两件（`openapi-codegen.md`/`windows-wsl-toolchain.md`）；`dijiang-finish-work` 回灌 Forgejo 无 token 认证兜底（Basic Auth 取 credential store，perimeter 8 issue 实战 → `references/finish-gates.md`）。其余 live 差异经全库比对确认为版本旧漂移，rsync 覆盖处置。

### 已知债务

- dj-absorb 正文 3631B（存量 3054 + 本批净增 ~577，细则已外溢 pstack-fusion-evaluation.md，再压将损失红线表述完整性，入债）。

## [2.5.0] — 2026-11-09

pstack 融合批（P0 四项 + P1 四项，dj-absorb 五阶段全流程；融合结论固化为「内嵌，或新建+同批挂 dj-ask 三处路由」两条合法出路）。

### 新增

- **`dj-decision`**：可审计决策轨迹——无人值守/长期任务留追加式 TSV 决策日志（ts/phase/decision/why/evidence/result，evidence 指针非散文），收尾对账 transcript 诚实性 + 跨模型扫风险（来源 show-me-your-work）。默认本地，任务够大才提交。模板 `references/decision-log-template.tsv`。
- **`dj-correct`**：纠正防复发——agent 同类错第二次起，挖错误类别逐级强制到最高层（架构消除→类型→lint/CI→行为测试→文档规则），新检查须在真实历史错误上证明会失败，维护「规则↔强制者」rule table（来源 correct）。分层：dj-hunt 修单次，本 skill 灭一类，dj-evolve 是文档层兜底。
- **`dj-verify`**：项目本地验证技能生成——interview repo 五问（Surface/Run/Drive/Observe/Isolate）→ 生成 verify-<app> 五段技能 + 用户视角 feature map → 先跑通再交付（来源 create-verification-skill）。与 dj-fullstack-testing 互补（引擎 vs 资产）；feature map 维护走 dj-gov 对账。模板 `references/verify-template.md`。
- **dj-ask 路由三件套** 全部挂载：SKILL.md 入口匝道 / routing-table.md 触发行 / skill-catalog.md 详注。

### 变更

- **`dj-ask` 单请求路由加回述规则**：路由确认后用自己话回述用户目标 + 最小改动预期，回述即开工不等确认（来源 in-your-own-words）；与 dj-grill 分层写死（grill 是需求不清门禁，回述是 3 秒防跑偏）。新增「重复回归的重复成本 → dj-verify」匝道。
- **`dj-fullstack-testing`**：性能数字发布/决策前过七问（限制器/调平/极限/错误/复现/相关性/真发生），说不出限制器标 inconclusive → `references/benchmark-checklist.md`（来源 benchmark-checklist）。
- **`dj-channel`**：「独立共享」模式升级竞争择优——N 候选按先定评分规则竞争 → 跨 agent 交叉评审 → 选基 → 落选者亮点嫁接，六阶段 → `references/arena.md`（来源 arena）。
- **`dj-evolve`**：大 session 回顾升级三透镜并行评审（判断力/工具链/发散）；候选分类新增「能被 lint/脚本/类型/CI 强制的优先走 dj-correct 机制层，不进 skill 文本」。
- 新增 `docs/references/principles-glossary.md`：pstack 24 原则四档映射（已有对应 13 / 本轮落地 7 / 真缺口 7 待 evolve 判 / 不采纳 1——Never Block on the Human 与确认红线冲突）。

### 已知债务

- dj-ask 正文 5521B→6354B（存量超线，本批新增已按一句话角色压缩，细节在 catalog）；dj-fullstack-testing 7017B（存量）。
- principles-glossary 2193 字超 docs 2000 参考上限（映射表信息密度优先，入债）。

## [2.4.1] — 2026-11-05

live 副本同步机制固化（承接 live 漂移全量审计：32/37 漂移 + productivity 桶两连击误删 + dj-ask 旧路由图）。

### 新增

- **dijiang-finish-work 第 11 步「Live 副本同步」**：涉及技能增删改的批次，合并 main 后 repo→live 单向同步（方向红线：repo 权威，永不反向）；gate 模板加「Live 同步」行；纯文档批跳过。验收细节与历史教训（双向事故/forgejo 旧快照）→ `references/live-sync-checklist.md`（同步命令 + 三条验收：死引用零命中/技能在位数相等/漂移清零）。

### 已知债务

- finish-work 正文 3226B 超 3000 参考上限（基线 3000 压线，本批净增 ~370 已压缩两轮 3515→3226，再压需牺牲「永不反向」红线表述——信息价值优先，入债不硬抠）。

## [2.4.0] — 2026-11-05

dj-ask 路由图同步批：正文对齐 2.0.0–2.3.0 四批结构性变动（此前 triage 匝道改写已随 2.0.0 批完成，本批补齐其余缺口）。

### 变更

- **入口匝道 3→5 条**：补「堆熵/变糟了 → dj-audit」（四档 profile 含 2.1.0 pattern，只报告不修改）与「无人值守自动化 → dj-loop」（Fitness→Design→Review，只设计不运行——1.4.0 新能力线此前在正文零存在）；dj-hunt 匝道补失败升级阶梯口径。
- **主流程补收尾闭环**：dj-check 结论走证据三态（verified / not run / inconclusive）；交付后 finish-work 收口 → evolve 沉淀——正文此前止于「dj-check 后提交」，闭环断头。
- 体量 2723 字符（红线 3000 内）；routing-table 关键词表与匝道核对一致。

## [2.3.0] — 2026-11-05

只装 skills 场景适配批（ADR-009）：真实使用模型是 `cp -r skills/` 不带 docs/，13 份被技能消费的 docs/references 安装后断链——按消费者归家迁徙（git mv 保历史）。

### 变更

- **13 份共读参考归家技能 references**：anti-patterns→dj-meta（11 消费者）、decision-ladder→dj-ponytail（9）、code-task-contract→dj-implement（5）、evidence-gate/design-modes/output-markers/intensity-levels→dj-check（门禁面）、coverage-ledger→dj-audit、三槽位边界/loop-design/loop-runtime-checklist→dj-loop、api-doc-template→dj-output、read-pattern→dj-read。8 份开发面文档（version-management/model-invocation/reference-splitting/outcome-contract/durable-context-preflight/agent-platform-adapters/release-verification/triage-pattern）留 docs/。
- **引用规范确立**：技能内自引用相对路径（`references/X.md`）；跨技能引用仓库相对完整路径；全库 38+7 处改写，旧路径零残留。
- **README 安装节强化**：说明只装 skills 即完备，共读参考随技能整体迁移。
- **顺手修复**：dj-wait-what 引用不存在的 CONTEXT-MAP.md（pi 时代多上下文残留）已清。
- ADR-009 记录归家映射与替代方案三态（B 全搬否决/A 安装器否决/安装脚本暂缓）。
- **门禁同步**：resolve_ref 认 `skills/` 前缀完整形态；anti-patterns 承重文档路径随迁 dj-meta/references；TTL 巡检扩到 `skills/engineering/*/references`（glob 展开，覆盖 30 目录 90 文件，此前仅 docs 15 文件）；突变测试夹具路径同步（AP 表/ttl/doc-rot 三处）。安装面模拟（只带 skills/）：断链引用 0。

## [2.2.0] — 2026-11-05

### 新增

- **`docs/references/release-verification.md`**（构建发版验证协议）：从 live 目录 go-release-workflow（用户实战技能，栈特定细节留原处）提炼四段栈无关方法论——摸底先行（方案由现状决定）/拍板决策点（平台矩阵/发版模式/版本注入/命令面逐项确认）/坑表四件套（现象→根因→修复→排查手法；含烂尾脚本假绿、PATH 旧二进制、构建链静默状态污染三条通用排查纪律）/解包实测验证协议（不信文件名，解包跑 --version + file 架构 + checksum 对账）。
- **anti-patterns #31 顺手改非目标代码 / #32 孤儿清理越界**（karpathy surgical 纪律，live karpathy-guidelines 90% 已覆盖后的 3 条真增量收敛为 2 条）：每行改动可追溯到用户请求；自己改动产生的孤儿必清、既有死代码只提不删。

## [2.1.0] — 2026-11-05

### 新增

- **dj-audit 第 4 档 profile：`pattern`**（用户复核 dj-pattern 退役决策后按档案复活条件融合，落点经 evolve/audit 对比拍板）：重复结构/抽象机会扫描——判「该合的」（default 档判「该拆的」，互补镜像）。精华落地 `references/pattern-profile.md`：≥3 次判定、抽象建议五元组门禁（模式/证据/建议/成本/价值）、镜像警示（先查是否已有抽象被绕过）；历史修复聚类引用 git-archaeology、命名漂移协同 domain-modeling，不重复承载。触发词「模式、重复、重复代码、抽象机会、历史修复」并入 dj-audit description（2.0.0 批路由已指向 dj-audit，本批补齐认领）。dj-evolve 落点被否：触发场景（收尾沉淀 vs 随时扫描）、产物类型（SOP 候选 vs 代码报告）、对象域（session 经验 vs repo 结构）三不合。退役档案已补复活执行留痕。


## [2.0.0] — 2026-11-05

全库技能健康审计批（三源证据：派发记录/引用入度/边界精读；移除公开技能=major）。技能数 43→40。

### 移除

- **退役技能 `dj-pattern`**（模式识别）：三个扫描维度逐条被现有技能覆盖——重复代码≈dj-audit 过早抽象的镜像+dj-evolve 复现门槛；历史修复与 dj-audit git-archaeology（1.4.1 批吸收）完全同域；术语不一致≈dj-domain-modeling。零派发、非索引引用仅 4 处免责行。档案见 `.out-of-scope/skill-retirement-dj-pattern.md`（含复活条件：模式挖掘专项需求时作 audit pattern profile 复活）；引用全部改指 dj-audit。
- **退役技能 `dj-teach`**（跨会话教学）：零派发、零消费链、入度 3 全为索引；跨 session 教学场景在用户画像与历史会话中完全缺席（学习流实为 linux.do→LangHuan ingest）。档案见 `.out-of-scope/skill-retirement-dj-teach.md`。
- **融合退役技能 `dj-triage` 入 `dj-split`**（用户裁量「能用/可融合」→ 取融合）：双源实锤——两技能各持一份 95% 相同的 issue-sync.md（4089B/4208B）与一段近乎逐字的跟踪器同步节。dj-split 新增「issue 分诊档」（类别先行/冗余+先前拒绝双检查/验证主张/needs-info/快速覆盖），吸收 triage 的类型映射表与 bug/feat 正文骨架进 issue-sync.md 单一权威源，状态机五角色压缩进流程步骤；触发词（分诊/triage/新 issue）并入 split。档案见 `.out-of-scope/skill-retirement-dj-triage.md`（含复活条件：外部贡献者 issue 洪流需要独立分诊队列时）。

### 变更

- `verify_skills.py` TAIL_POINTERS 移除 dj-triage 条目；路由表「模式/重复/抽象」改指 dj-audit，issue 分诊改指 dj-split 分诊档；dj-ask 入口匝道同步。

## [1.4.1] — 2026-11-05

全库幽灵命令审计修复批（user 报告「skill 引用的命令不存在」；根因=pi-runtime→纯 skill 迁移清理残留 + 门禁缺口）。

### 修复

- **dj-channel 幽灵 CLI 命令块**（A1）：`dj-channel skill list/spawn/...` 8 条命令 CLI 不存在（pi 时代 `dijiang channel` 改名残留）——重写为「运行形态自适配」三档（平台 CLI / 子代理 spawn / 单 agent 串行降级）+ 通道生命周期语义表；「命令不存在还硬跑」入反例
- **docs/adr/README 规则 4**（A3）：`dijiang mem` → 「ADR 关联记忆经 dj-memory 落录」
- **dj-gov/agent-paths.md 布局表**（B1）：删 pi 时代 `~/.dijiang/AGENTS.md`、`~/.dijiang/skills/`、`.pi/skills/`、`.dijiang/workspace/`；工作区记忆改正 `.dijiang/memory/*.jsonl`（项目 Specs 行经 B2 复核恢复，见下）
- **dj-meta `.dijiang/spec/` 落点（B2，4 处，user 复核裁决保留）**：初判「孤儿落点」有误——dj-spec-bootstrap 退役只终结自动扫描生成流程，落点约定仍由 dj-meta 消费（`.dijiang/` 为每项目 dj-setup 标配目录，项目级辅助规格落此、留在当前项目不回上游库）。保留原语义并补注「项目级落点，不污染 skill 库」；agent-paths.md 恢复「项目 Specs」行
- **dj-gov SKILL.md L41 无 fallback 盲跑**：随 audit-inventory.sh 补齐自然成立

### 新增

- **`scripts/audit-inventory.sh`**（A2 配套）：dj-gov 盘点只读脚本——规则链/Markdown 清单/Git+worktree 状态/软链探测四节，实测通过
- **`scripts/wizard-template.sh`**：dj-wizard 标准模板（**审计新发现**：人工 grep 漏掉、新门禁首跑咬出）——阶段进度/确认门/跨平台 URL/隐藏输入/幂等 .env upsert，实测通过
- **verify_skills.py `phantom-scripts` 门禁**（D 防复发）：skills/、docs/ 与根部三文档的反引号内 `scripts/xxx` 引用存在性检查，幽灵即 FAIL；突变测试 2 用例（咬合 + 绿灯基线）

## [1.4.0] — 2026-11-05

琅嬛知识库吸收批（dj-absorb full 档：238 concepts 六母线 + 35 entities + 3 comparisons 并行拆解，四态判定 + 回声拦截后拍板 29 项 + 1 新技能；工单 `task-20261105-absorb-langhuan`）。

### 新增

- **新技能 `dj-loop`**：无人值守 loop 设计与评审——Fitness（ROI 四条件）/ Design（五件套 LOOP-SPEC）/ Review（九组上线检查），只产出设计文档与评审结论，不建调度器不运行（用户豁免 SCOPE Observed failure 门槛）。技能数 42→43（README/AGENTS/dj-ask catalog 与 routing-table、CONTEXT.md 同步注册）。references 三件：loop-spec / loop-state / agent-risk-review（琅嬛模板精简改写）。
- **新跨技能参考 6 份**（`docs/references/`）：`three-asset-boundaries`（Skill/Memory/State 判别问句+三种退化模式）/ `evidence-gate`（三层证据阶梯+强软验证+结论三态+假完成形态清单，dj-check/dj-audit/finish-work/dj-loop 共用）/ `coverage-ledger`（跨轮 additive 台账+验证发现权分离+失败升级阶梯 L1-L7）/ `loop-design` + `loop-runtime-checklist`（loop 方法论基座）/ `api-doc-template`（示例优先六段）。
- **ADR-008**：记忆 JSONL 字段扩展——`writer` 写入者、`[主题域]` 首标签、skill 相关记忆指针不复制、元记忆层四操作（lookup/merge/expire/review）。
- **ADR 模板三增强**（GH1）：替代方案三态（否决+理由/暂缓+复活条件）、「明确不做」小节、复验日期字段（决策 TTL，巡检归 dj-gov）。
- **references 新增 11 份**：dj-evolve `evolution-criteria`（阴性知识/复现门槛/候选四字段/存量体检）、dj-reason `steelman`（双向钢人）、dj-grill `diverge-first`（发散前段）、dj-regression-guard `jit-probes`（S2.5 临时探针）、dj-audit `git-archaeology` + `audit-playbook`、dj-check `delivery-risk`（pre-mortem）、dj-channel `role-separation`（权限矩阵+trace 协议）、dj-gov `release-checklist`、dj-memory `memory-layers`、dj-meta `extension-levels`（最低权限层选型矩阵）。

### 变更

- **anti-patterns +2 条**：#27 先有结论再找证据（取证推理分离）、#28 并行改同一批文件；#8 三态化（「测了但证据不足写未证实」）。
- **reference-splitting**：增 L1 摘要头约定（L0 name+desc / L1 摘要块 / L2 全文），新 references 必带摘要头。
- **version-management**：CHANGELOG 六类分组补「弃用/安全」，[YANKED] 撤版标记。
- **14 个技能增强**：dj-evolve（第五类挖掘信号=阴性知识、候选必带反例/停止条件/复现次数）、dj-meta（停止条件硬规则+规则条数预算 150-200）、dj-reason（钢人档）、dj-grill（高模糊先发散）、dj-check（checker 不读 maker 自述+修复后增量复扫+结论四态）、dj-regression-guard（S2.5 JiT 探针补假阴性盲区）、dj-audit（+3 类信号：死依赖/死 CSS/非 repo 残留）、dj-fullstack-testing（断言标「需求依据 vs 经验臆测」+台账/阶梯接入）、dj-channel（组织三模式+角色工具边界+过程级 trace 交换）、dj-handoff（「副作用未确认」移交条目）、dj-gov（发版清单+ADR 复验巡检）、dj-hunt（失败升级阶梯铁律）、dj-write（+4 条正向指南）、dj-memory（字段约定指针）。

### 已知债务

- 7 个 SKILL.md 超 3000B 参考上限（WARN 级不阻断）：dj-grill/dj-memory 基线即超；dj-check/dj-fullstack-testing/dj-gov/dj-hunt/dj-regression-guard 由本次吸收推过线（超 5-192B，增量已压缩两轮）。瘦身任务另行安排，不在本批强行硬抠伤内容。

## [未发布] — 2026-10-28

### 移除

- **退役技能 `dj-spec-bootstrap`**（DJ-014）：零使用孤儿——`.dijiang/spec/` 从未产出、全库零入度、消费链已断。SCOPE 退役政策首个实例，档案见 `..out-of-scope/skill-retirement-dj-spec-bootstrap.md`（否决原因/最强理由/复活条件）。技能数 44→43。
- **合并技能 `dj-dispatch` 入 `dj-ask`**（用户提案）：双路由职责重叠（design.md §4 预判的风险）成真——同一份 skill 映射维护两处、触发面模糊。dj-ask 吸收单请求路由职能（显式输出路由决策、混合任务串联、歧义消解、`planning` re-entry 锚点）与触发词；`routing-table.md` 下沉为 dj-ask 的 references；`verify_skills.py` 的 INDEX_FILES 索引载体同步。技能数 43→42，档案见 `.out-of-scope/skill-retirement-dj-dispatch.md`。

## [1.4.0] — 2026-09-20

### 移除

- **归档 5 个本地目录**：`.pi/`（77 文件 Pi Extension + skill 副本）、`.pi-subagents/`（49 文件运行时产物）、`.claude/`（hook 调用不存在的 CLI）、`.codex/`（同前）、`.workbuddy/`——全部移入 `.temp/archived-dirs/`。
- **归档 9 个历史文档**：`docs/architecture.md`（旧版）、`docs/design.md`（旧版）、`docs/guide/index.md`（旧版）、`docs/guide/loop-engineering.md`、`docs/DiJiang优化计划.md`、`docs/dijiang-architecture.md`、`docs/dijiang-trellis-analysis.md`、`docs/trellis-analysis.md`、`docs/DiJiang与Trellis深度调研报告_复核版.md`、`docs/DiJiang与Trellis深度调研报告_grok.md`、`docs/dijiang-loop-engineering-fusion-analysis.md`、`docs/test-criteria.md`——全部移入 `.temp/archived-docs/`。

### 新增

- **重写 `docs/architecture.md`**：纯 skill 架构文档（skill 组织/加载/路由/安全/目录结构），删除全部 Rust CLI / Pi Extension / Trellis 内容。
- **重写 `docs/design.md`**：10 条纯 skill 架构设计决策，替换旧 13 条 Rust 实现决策。
- **重写 `docs/guide/index.md`**：skill 选择流程 + 常见工作流场景，删除 CLI 速查 / Pi Extension / Gate 门禁 / CLI 排查指南。

### 变更

- `docs/references/version-management.md`：重写为纯 skill 版本管理（CHANGELOG 为权威面，删除 Cargo/workspace/CLI 引用）。
- `skills/engineering/dj-meta/references/anti-patterns.md`：移除 `DIJIANG_CONTEXT_ID` 引用。
- `.gitignore`：清理已归档目录的忽略规则。

## [1.3.0] — 2026-09-20

### 变更

- **归档 `dj-debt` 和 `dj-health`**：两者为 11 行兼容别名（委派 dj-audit 的 debt/health profile），现归档到 `.temp/archived-skills/`。dj-audit 直接承载 debt/health profile。
- **修正 `dj-gov`**：description 存在编辑残留（重复段落），已清理。
- `README.md`、`AGENTS.md`、`dj-audit`、`dj-ask`、`docs/guide/index.md`、`docs/design.md`、`docs/architecture.md` 同步移除 dj-debt/dj-health 引用，skill 数量 43→41。

## [1.2.0] — 2026-09-20

### 新增

- **`dj-ask`**：全局 flow 路由图（DiJiang 版 ask-matt）。以主流程/入口匝道/独立工具/词汇层/Session 管理的结构组织全部 skill，回答"这个任务该走什么流程"。与 `dj-dispatch` 分工：dispatch 是逐请求战术路由，dj-ask 是全局战略路由。

### 变更

- `README.md`、`AGENTS.md`、`CLAUDE.md`、`docs/references/model-invocation.md` 同步登记 `dj-ask`。

## [1.1.0] — 2026-09-20

### 新增

- **`dj-regression-guard`**：改码三明治回归协议（S0–S6 + 零基建退路 + 铁律）。改码任务级前置纪律，执行改前基线 → 修改 → 专项验证 → 改后回归。
- **`dj-fullstack-testing`**：全栈回归测试引擎（commit-id 守门 / 功能枚举 / API 深度验证 / UI 双层 / 覆盖度核对）。供 `dj-regression-guard` 引用其 diff 映射表、冒烟最小集与 `docs/project-understanding.md` 格式（引用不复制）。

### 变更

- 改造 `dj-check`、`dj-hunt`、`dj-implement` 收敛回归碎片为引用 `dj-regression-guard`，消除双轨表述。
- `CONTEXT.md` 新增回归三明治、快速层、回归基线、测试债台账等术语。
- `docs/references/model-invocation.md` 登记两个新 skill 为 model-invoked。
- `README.md`、`AGENTS.md`、`CLAUDE.md`、`dj-dispatch` 路由表同步更新。
- 新增 ADR-006 记录融合决策与方案权衡。

## [1.0.0] — 2026-09-17

### 重构

- **从 Rust CLI 运行时迁移到纯 skill 架构**。移除全部 Rust 代码（5 crate：cli/task/mem/configurator/mcp-server），改为基于 mattpocock/skills 的纯 skill 集合。
- 移除 Trellis 兼容层（24 字段 schema、.trellis/ 回退、状态降级映射）。
- Skill 重组到 `skills/<bucket>/<name>/SKILL.md` 格式（engineering + productivity 两个 bucket）。
- Frontmatter 对齐 mattpocock 格式（name/description/disable-model-invocation）。
- 运行时门禁（Route/Git/Capability Gate）下沉为 skill 文本纪律。
- 新增 `dj-setup` skill：项目初始化和旧版迁移。
- 新增 `dj-memory` skill：记忆管理（model-invoked，替代 Rust mem crate）。
- 重写 `dijiang-start`/`dijiang-continue`/`dijiang-finish-work` 为纯 skill，不依赖 CLI。
- task.json 从 24 字段简化为 8 字段（id/title/status/createdAt/completedAt/branch/notes/meta）。
- 新建 `CONTEXT.md` 领域术语表，替代 `.dijiang/glossary.md`。
- ADR 迁移到 `docs/adr/`，参考文件迁移到 `docs/references/`。
- `.dijiang/` 简化为 tasks/ + memory/ + spec/ + config.toml。

### 移除

- 移除 `crates/`（全部 Rust 代码）。
- 移除 `Cargo.toml`、`Cargo.lock`、`Makefile`、`VERSION`、`target/`、`tests/`。
- 移除 `AGENTS.md.example`。
- 移除 5 个 agent 定义文件。
- 移除 workflow.md 独立文件（逻辑分散到 skill 中）。
- 移除 14 个共享参考文件（迁移到 `docs/references/`）。

## [0.14.2] — 2026-08-11

### 新增

- 增加 `dijiang skills --validate`，使用 YAML schema 校验内置 managed skill 的 frontmatter、目录名和字段类型。
- 扩展 `make ci`，统一执行 patch hygiene、workspace check/tests、Pi extension contract 和 managed skill validation。

### 修复

- Context manifest 默认拒绝 `.env*`、credential、secrets 及高风险配置目录，损坏 JSONL 返回带文件行号的错误。
- 未闭合的 embedded skill context 保留为普通用户文本，避免截断真实请求并改变路由。
- `dj-review` 改用 capability 契约：保留两个独立审查维度，并在缺少并行工具时串行退化。

## [0.14.1] — 2026-08-11

### 变更

- 为非平凡实现和质量检查增加明确的 scope boundary，范围外发现仅在阻塞当前交付时进入修复。

### 修复

- 在 active-task pointer 读写、task 加载/保存和文档脚手架边界统一校验 task reference，并阻止绝对路径、目录穿越和 symlink 越界。
- 远程 template 统一使用严格 manifest 路径校验和唯一 staging/backup 目录，完整下载后再替换缓存，失败时保留旧版本。

## [0.14.0] — 2026-08-10

### 新增

- 为 workflow-state、dispatch 与 Pi extension 增加统一 Unicode 字符预算，支持 `DIJIANG_CONTEXT_MAX_CHARS` 配置并优先保留核心路由信息。
- 为六个平台增加 managed artifact inventory，统一 configurator 生成物与 update 受管文件来源。
- 为 Pi、Codex、Claude 增加 compaction 后真实 dialogue 恢复；OpenCode 对未支持的恢复能力返回明确错误。

### 修复

- 使用原子唯一临时目录生成 update 参考项目，消除并行 update 的目录碰撞。

## [0.13.7] — 2026-07-27

### 修复

- 为 provisioned task worktree 链接项目已安装的 `.pi` runtime，保证 Pi extension 与 skills 在 implementation worktree 可用。

## [0.13.6] — 2026-07-23

### 新增

- `finish-work` 硬门禁：`version-impact ≠ none` 时强制根 `CHANGELOG.md` 含目标版本 Keep a Changelog 条目（中英 section）
- 版本权威读取顺序：Cargo workspace → package.json → VERSION；`none` 时禁止相对 HEAD 漂移
- 模板：`check-version.sh` 对齐 workspace/VERSION；version-management / finish-work skill / meta/changelog 约定

### 变更

- Cargo workspace bump 后自动同步根 `VERSION`（若存在）
- e2e 剥离宿主 `DIJIANG_CONTEXT_ID`，避免 session 路径非 hermetic

## [0.13.5] — 2026-07-23

### 变更

- 统一 crate 版本到 Cargo workspace `0.13.5`（ADR 004：workspace 为版本权威面）
- 各 crate 使用 `version.workspace = true`；根 `VERSION` 与 workspace 同号

### 新增

- （回填汇总）0.10.0 之后至 0.13.5：finish-work 路由/门禁、task worktree、dispatch/route gate、mem/session 闭环、configurator update 与模板投影等演进

## [0.13.0] — 2026-07-20

### 变更

- （粗粒度回填）CLI/task/workflow 平台能力持续迭代至 0.13 线；细节见对应任务归档与 git 历史

## [0.12.0] — 2026-07-16

### 变更

- （粗粒度回填）中间次要版本区间汇总；完整逐 commit 说明不在此展开

## [0.11.0] — 2026-07-13

### 变更

- （粗粒度回填）0.10.0 之后功能与修复区间汇总

## [0.10.0] — 2026-07-11

### 新增

- P0: Python 脚本辅助层（.dijiang/scripts/ — task.py, get_context.py, add_session.py, common/{paths,types,io,config,tasks}）
- P0: workflow-state 面包屑（6 个 [workflow-state:...] 标签嵌入 workflow.md）
- P1: JSONL 上下文清单（common/context.py — seed/add/list/validate-context）
- P1: 任务层级（add-subtask/tree — parent/children/subtasks 关系）
- P1: 会话身份识别（common/session.py — 检测 6 平台: pi/claude/cursor/codex/hermes/terminal）
- P2: 可互换 workflow 模板（standard + tdd 模板，common/workflow_templates.py）
- P2: Agent 定义文件（agents/implement.md + check.md — YAML frontmatter, 上下文加载顺序）
- P2: Spec 注册表同步（common/spec_sync.py — hash 漂移检测, registry.jsonl）
- P3: 跨会话记忆（common/memory.py — 按 keyword/task/date/platform/event 检索 session 日志）
- P3: 安全提交模式（safe_commit.py — 分阶段 add/commit, auto-commit 配置控制）

### 变更

- Rust CLI main.rs 拆分为 `commands/` 模块（4402→800 行，15 个命令模块）
- 代码规范：从 Trellis 吸收 10 个关键亮点，落地 P0-P3

## [0.9.0] — 2026-07-08

### 变更

- Python 脚本导入路径（运行从 .dijiang/scripts/）
- Spec 注册表初始结构和 scansory 流程

### 新增

- .dijiang/scripts/ 模块初始化
- 版本号从 0.6.2 → 0.9.0

## [0.6.2] — 2026-07-03

### 新增

- CLI: `dijiang finish-work` 自动化 — 验证、文档同步、版本影响声明
- CLI: `dijiang doc-sync check` 子命令，从 git diff 检测哪些长期文档需要更新
- CLI: `dijiang spec-sync check/record`，追踪 spec 文件 checksum 变更
- CLI: Route Gate Phase 1 — 对 active task 的 dispatch 施加工况阶段约束
- CLI: Git Gate Phase 2 — worktree 就绪/供应/阻塞检测
- CLI: finish-work Phase 4 的 cleanup gate（integrate, push, worktree 清理）
- CLI: `dijiang update` 项目刷新机制（hash 比较 + GitHub 下载）
- Mem: `dijiang mem findings/learn/archive` 子命令
- Mem: 五层记忆架构及双速演化
- Channel: `dijiang channel spawn/list/send/execute` 子命令
- Channel: 带超时的并行执行
- Task: `dijiang task start/status/archive/prune` 子命令
- Skills: 所有 `dj-*` skill 文件归置于 `.dijiang/`
- Templates: session 包装器与规范路径对齐
- CI: 所有 CLI 输出本地化为中文
- Spec: 架构决策记录模板（ADR）
- Spec: backend/frontend/meta 编码规范

### 变更

- Context: 规范工作流投影同步到 workflow.md 和 AGENTS.md
- Dispatch: 模糊请求通过 `dj-grill` 路由，不再直接实现
- Finish-work: 支持 `--no-active-task` 模式
- Task: 路径从遗留 `.trellis/` 迁移到 `.dijiang/`
- Skills: 边界明确；应用 Darwin 优化

### 修复

- CLI: phase jump bug — DispatchDecision `task_status` 硬化为 Planning/Align
- CLI: 从主仓库自动清理任务 worktree
- CLI: finish-work 支持中文 commit message
- Dispatch: 缩小启动和异常路由范围
- Finish-work: 从外部 worktree 发现项目根目录
- Finish-work: 显示 worktree 残留决策门
- Workflow: 过期 active task 检测和 TDD 防漂移
- Workflow: 代码 dispatch 路由时创建 worktree
- Skills: 重复 skill 检测和清理
- Skills: `dj-output` 路径从 `.trellis/` 更新为 `.dijiang/`
- Extension: session 事件实时刷新状态栏和 widget

### 文档

- AGENTS.md 添加范围纪律规范
- 定义规范工作流模型
- Workflow: worktree 任务完成后要求合并回 main checkout
- Workflow: 将 push 与本地集成分开处理
- 验证循环和记忆生命周期 spec 合并

## [0.6.1] — 2026-06-30

### 新增

- CLI: `dijiang update` 命令（项目更新）
- CLI: 模板更新的 hash 比较机制
- CLI: `dijiang update` 的 GitHub 下载支持
- 运行时 workflow 状态注入（`dijiang workflow-state --json`）
- Workflow 状态 session 日志和记忆注入
- 对等工作流 session 面
- 项目级更新工作流

### 变更

- 所有 CLI 输出本地化为中文
- 生成的 Makefile 使用中文本地化目标
- Configurator: 改进平台运行时 hook 可见性
- Init: 冲突检测和 skills 路径共存

### 修复

- `dijiang update` 直接写入模板文件（不再仅为建议）
- 本地更新从当前目录模板文件读取
- 测试夹具与新更新机制对齐
- 重复生成的 skills 报告为警告（强制移除/刷新）
- CLI 命令边界明确

### 文档

- 公开 workflow 入口点对齐
- 规范工作流模型正式化
- Review 和 channel 命令加入 workflow 模板

## [0.6.0] — 2026-06-29

### 新增

- Rust CLI: 初始实现，支持多平台 configurator
- Trellis 兼容性状态映射，active task 双写
- `dijiang init` 带强制覆盖和冲突检测
- `dijiang status` 命令，显示详细状态
- 五层记忆架构（working → episodic → semantic → procedural → meta）
- `dijiang mem findings/learn/archive`（同步：`mem sync`，列表：`mem list`）
- 带 session skills 集成的 mem evolve/finetune 命令
- Agent channel 系统：`channel spawn/list/send/execute`，超时和并行
- Thompson sampling 内置策略（`mem tactic/record`）
- 对抗式和第一性原理审查命令
- CLI 完整工作流 E2E 集成测试（Phase 5）
- 交互式 Init 模板引擎（Phase 0）
- 4 个工作空间 crate: cli, task, mem, configurator

### 变更

- 脱离 Trellis 独立 —— 自有 `.dijiang/` 状态目录
- 任务状态路径从 `.trellis/` 迁移到 `.dijiang/`
- Skills 和 templates 重构至 `.pi/skills/` 和 `.pi/prompts/`

### 文档

- README 更新：定位指南和规范工作流
- 调研文档：DiJiang 与 Trellis 深度对比报告
- 优化计划和迁移分析已记录

### Pre-0.6 时代（2026-06-22 — 2026-06-28）

初始 skill 文件开发阶段。关键里程碑：
- Skill 优化和命名冲突解决
- Dispatch 分类器：双层架构，支持混合任务
- MUSE 五层记忆架构设计
- 证据-结论绑定原则（hunt, check, dispatch）
- dj-grill 追问策略增强
- dj-hunt 代码定位改进
- Karpathy 代码准则合并
- 范围纪律规范制定
