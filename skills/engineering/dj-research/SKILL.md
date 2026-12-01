---
name: dj-research
description: "技术调研与信息收集。在任务规划或实现期间查找外部信息、比较方案、验证技术可行性。 触发词：调研、研究、比较、对比、可行性、research、investigate、figure out。 Not for：只做原文取回 → dj-read；把外部材料升格为技能 → dj-absorb；纯判断取舍 → dj-reason。"
---

## Outcome Contract

| 项目 | 内容 |
|---|---|
| **Outcome** | 结构化的调研产出，记录在 `{TASK_DIR}/research/` |
| **Done when** | `research/score.tsv` 全部 `answered≠no` 且各 ≥2 来源，发现已写入 research/，剩余不确定性已记录 |
| **Evidence** | research/ 下的文件 |
| **Output** | 每专题一个文件，记录发现、来源、权衡和未决项 |

## Research 流程

### 1. 定义调研问题

明确要回答的 1-3 个具体问题。一次调研回答一组紧密相关的问题，不一次调研整个任务。

### 2. 收集信息

使用可用工具查找信息：

- 代码库内搜索（grep、compose）——先用自己代码
- 外部搜索（web_search）——库文档、最佳实践、社区讨论
- 官方文档（fetch_content）——API 参考、示例
- 项目 history（git log）——历史决策和变更

### 3. 记录发现

每专题一个文件，写入 `{TASK_DIR}/research/<topic>.md`：

- **Context** — 为什么调研这个问题
- **Findings** — 按来源或方案组织的发现
- **Comparison** — 多方案时的对比表
- **Conclusion** — 推荐方案及理由
- **Open questions** — 调研后仍不确定的事项

### 4. 关联回任务

调研结论影响 `prd.md`、`design.md` 或 `implement.md` 时，用 `dj-output` 更新对应文档。调研本身不直接修改这些文档。

## 验收回路

调研有度量，不靠"看起来挺全"。

1. **问题清单先行** — 开工前把调研拆成可判定问题写入 `research/questions.md`，每条标证据门槛：一手来源 / ≥2 独立来源 / 交叉验证。
2. **逐问记分** — 写 `research/score.tsv`，列 `qid / answered / sources / primary / contradict`；`answered` 只填 `yes` / `partial` / `no`。
3. **反证检索** — 每条结论至少检索一次"什么会推翻它"，结果写入 `contradict`；找不到写 `none-found`，不留空。
4. **停止条件 = 目标 + 迭代下限** — 例："全部 answered≠no 且各 ≥2 来源，且已迭代 ≥2 轮"。第一轮就收工视为未完成。

覆盖度由 `scripts/measure_research.py` 从 `score.tsv` 算出并输出 `METRIC`，可用于自动化迭代。
## 调研约定

- 一个调研专题一个文件，命名：`research/<topic-slug>.md`（英文）
- 外部引用标明来源 URL 和获取时间
- 记录库/工具的版本号和已知兼容性约束
- 多方案对比必须包含每个方案的取舍，不能只说最终选择

## 失败模式

| 触发条件 | 一线修复 | 仍失败兜底 |
|---|---|---|
| 外部源不可达 | 换镜像/缓存/官方文档 | 标「源不可达」，用可得信息先答 |
| 多源结论冲突 | 列出分歧点与各自依据 | 标「结论冲突」，建议小规模验证 |
| 调研范围失控 | 收窄到 1-3 个具体问题 | 暂停，交用户确认范围 |

## 边界

- 调研不修改代码或 task artifacts（prd.md、design.md、implement.md）
- 不确定时标注「需要验证」，不把假设写入结论
- 调研期间发现必须修复的 bug → 关联回任务，不在调研中修复

## Hard Rules

1. **先直接回答用户的问题**（给结论/推荐），再把过程性发现写入 `{TASK_DIR}/research/`——不让文件结构拖慢回答
2. 调研产出尽量写入 `{TASK_DIR}/research/`，但**至少要在 answer 里给出可直接用的结论**；两条都不满足才算失败
3. 每个调研主题独立文件，不合并到 prd.md 中
4. 外部信息标明来源 URL
5. 不确定的结论标注「待验证」
6. 调研期间发现 bug 只记录不修复

**下一步**：调研产物（引用文档）是 `dj-grill` 的素材——建议下一步调用 `dj-grill` 把发现折进需求决策（调研喂思考，不替代对齐）。
