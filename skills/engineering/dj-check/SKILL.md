---
name: dj-check
description: "交付质量闸门：验证 diff 质量、功能完整性、安全性和回归风险，输出 finish-work 收口证据；也承担 PR/分支审查（Spec 匹配 + 代码质量双轴独立汇报）。 触发词：check、质量门禁、验收、验证、检查交付、finish-work 前检查、审查、检查代码、审一下、code review、帮我看一下代码。 Not for：全栈回归测试 → dj-fullstack-testing；造/维护验证技能 → dj-verify；没有具体现象的全仓健康检查 → dj-audit。"
---

## Outcome Contract

| 项目 | 内容 |
|---|---|
| **Outcome** | 质量门禁报告（各维度 Pass/Fail + 证据） |
| **Done when** | diff 质量、功能完整性、安全性、回归风险全部检查完成；多步交付每步一个独立可验证 PR，不留到最后统一验 |
| **Evidence** | 各维度检查日志、运行命令输出 |
| **Output** | 结构化质量报告给 dijiang-finish-work |

# Check: 交付质量闸门

在交付前验证变更质量、功能完整性、安全性和回归风险。输出收口证据给 `dijiang-finish-work`。

## Recursion Guard

你已身为 dj-check。直接执行质量门禁检查（含 PR/分支审查档），不得再派发另一个 dj-check。发现的问题只报告不修复——修复回 dj-hunt / dj-implement，由主会话裁决。


## 原则

- **可验证** — 每个断言都必须有对应的运行命令或可复核操作
- **不自欺** — 跑不了的测试写 `not run` + 原因，不美化
- **只报告，不改代码** — 发现问题时标注位置和方向，不在本 skill 修
- **证据三态** — 结论按 `references/evidence-gate.md` 三层证据分态：verified / not run / inconclusive，「证据不足」是合法结论；缺验收命令时问用户，不默认通过
- **性能数字** — 报告或据此决策性能数字前，先过 `references/measurement-review.md` 七问，审的是一句话不是「测过没有」
- **建模门槛** `references/formal-model-gate.md`：并发/状态机/重试类先建模
- **验收申报** `references/verification-declaration.md`：已跑/未跑逐项列

## 工作流

### 模式选择

根据审查需求选择模式：

| 模式 | 何时用 | 输出 |
|---|---|---|
| **默认审查** | 常规代码变更 | 标准验证报告（功能+安全+回归） |
| **计划执行** | 大功能上线前全量检查 | 完整验证报告 |
| **发布检查** | 发版前的轻量检查 | Pass/Fail 清单 |
| **项目审计** | 定期全仓质量检查 | 项目级质量报告 |
| **PR/分支审查** | 审 diff/PR、交付前看代码 | 双轴审查报告（Spec 匹配 + 代码质量，独立汇报） |

参考 `references/design-modes.md` 了解模式选择原则。

**PR/分支审查档双轴纪律**：Spec 匹配度与代码质量两轴独立审查再汇总，防互相污染；并行能力不可用时串行，不得省略任一轴；无源可对照时标注后只跑质量轴。全流程与汇总模板 → `references/review-dual-axis.md`。

**交付风险评审**：发布/上线/大特性合并前跑 pre-mortem → `references/delivery-risk.md`；小改动不启用。

### 1. 理解变更

```bash
git status --short --branch
git diff --stat HEAD
```

**遵守 Code Task TDD Contract** — 每个断言必须有对应的运行命令。

对照 PRD、设计和实现记录声明审查 scope：确认必须改变的行为、允许修改的模块和明确排除项。范围外发现只记录为后续候选；只有它直接证明当前变更不安全、不完整或发生回归时，才作为当前交付 blocker。

**上下文护栏**：审查需读取 PRD / 设计 / 报告等任务产物时设字节预算（参考值：单文件 32KB / 总量 128KB）。超预算文件先读索引/结论段；总量超限时超出文件降级为索引行（路径 + 原因 + 大小）并附降级说明——不硬截断、不静默丢弃。
### 2. 按维度验证

**功能完整性** — 改动的功能是否完整可用？
- 验证命令（构建/测试/lint）是否通过（GREEN command）
- 核心路径是否覆盖
- RED/Repro evidence 是否已确认

**安全性** — 是否有新的安全风险？
- 敏感信息硬编码
- 未校验的外部输入
- 新增网络/文件权限

**回归风险** — 改动的副作用范围？
- 被改模块的调用方是否检查过？
- 相关测试是否跑过？
- **改前/改后护送已由 `dj-regression-guard` 完成**：本维度验证改码过程中是否走完了三明治协议（改前基线→改后回归），而非在本 skill 内重复执行基线/回归

### 3. 输出审查报告

报告模板 → `references/report-template.md`；问题分档语义 → `references/review-dual-axis.md`

### 4. finish-work 数据准备

数据面（git 状态/报告摘要/版本决策/issue 结题素材）与三重证据核实流程 → `references/finish-work-handoff.md`。

## 失败模式

| 触发条件 | 一线修复 | 仍失败兜底 |
|---|---|---|
| 平台无法运行验证命令 | 记录 not run + 原因 | 标「未验证」交 finish-work |
| 发现越界改动（超任务范围） | 报告，不自行改 | 停下请用户裁决 |
| 与 finish-work 数据不一致 | 以 git 实际状态为准 | 报告差异 |

## 反例

| ❌ 不要做 | ✅ 正确做法 |
|---|---|
| 验证说"通过"但没跑命令 | 写 `not run` + 理由 |
| 发现问题直接改 | 只报告，不在 check 中修 |
| 只看代码不看测试 | 测试覆盖是质量的核心指标 |

## Hard Rules

1. 只报告，不修复——任何发现的问题不在此处修改
2. 先从任务与项目配置推导验收命令；仍无法确定时再问用户，未运行的检查标 `not run`。
3. 发现安全漏洞必须标为 ❌ 阻塞
4. 问题按 `references/review-dual-axis.md` 分类为阻塞 / 应改 / Nit / FYI，不含糊

参考规范：`references/intensity-levels.md`（强度等级：支持 lite/full/ultra）、`references/output-markers.md`（输出标记）。

**下一步**：质量报告产出后，建议下一步调用 `dijiang-finish-work` 收口（提交/归档/版本决策；issue 镜像复用本报告关单）。
