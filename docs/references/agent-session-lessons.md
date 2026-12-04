---
review_before: 2028-12-03
---

# 跨 Agent 会话可复用经验

> 摘要：多 agent 会话中反复出现的失效模式与对应纪律；规则已落到具体 skill，本文件做索引与检查清单。

本文件从多 agent 复盘中提炼，只保留可迁移规则。详细做法以取用位置的 skill 正文为准。

## 结论

失效集中在交接丢上下文、并行写冲突、验证环境不一致、知识多副本漂移、记忆混入短期信息、诊断跳过证据链。对应底线：工作项单点交接并回执、同一文件单写者、验证与交付同环境、知识单一真相源、记忆只存长期稳定事实、诊断只读且分层归因。

## 检查清单

- 工作项含目标、输入、约束、验收、截止、汇报对象；接收方回执后视为已派发。
- 任务正文进入 worker 初始上下文；启动后复述要点；同一文件单写者，并发上限 4，重试上限 2。
- 平台原生编排优先；消费完成事件，避免轮询 worker。
- 复验与交付同工作树、同配置、同环境；打包交付验安装产物；源码绿不算产物绿。
- 核查结论按条目给属实/部分属实/不属实与证据；现象与根因分开写。
- 状态库只读查询；认证文件不读取；按行为/日志、配置/状态、代码/插件分层归因。
- 记忆只存长期稳定事实；相对时间保留原文，可推断时补日期括注；写入前检索既有记忆。
- 规则一份正文，入口放指针；技能改动需独立会话证据、diff、验证与回滚点。

## 取用位置

| 主题 | 取用位置 |
|------|----------|
| 工作项交接、并发写者 | `skills/engineering/dj-split/references/worker-contract.md` |
| 多 agent 组织模式与竞争择优 | `docs/references/agent-orchestration.md` |
| 同环境验证、假完成形态 | `skills/engineering/dj-check/references/evidence-gate.md` |
| 记忆写入与时间表达 | `skills/engineering/dj-memory/references/quality-gates.md` |
| 分层诊断、只读取证 | `skills/engineering/dj-hunt/references/diagnose-feedback-loop.md` |
| 单一真相源、去来源化 | `docs/references/durable-context-preflight.md` |
| L1 摘要、引用拆分 | `docs/references/reference-splitting.md` |
| 技能改动治理 | `skills/engineering/dj-evolve/references/evolution-criteria.md` |
