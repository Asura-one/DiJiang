---
name: dj-audit
description: "全仓审计：默认扫描过度工程和安全性；可按 debt、health 或 pattern profile 补充技术债、仓库健康或重复结构/抽象机会扫描（判「该合的」）。只报告，不修改。 触发词：审计、扫一下、过度工程、安全扫描、技术债、健康检查、audit、代码大检查、模式、重复、重复代码、抽象机会、历史修复。 Not for：已有具体失败现象、要定位根因 → dj-hunt；只验收待交付的这处改动 → dj-check。"
disable-model-invocation: true
---

参考规范：`skills/engineering/dj-ponytail/references/decision-ladder.md`（扫描时评估代码必要性）。

## Outcome Contract

| 项目 | 内容 |
|---|---|
| **Outcome** | 全仓扫描报告（过度工程 + 安全扫描）|
| **Done when** | 全部 git 文件扫描完成，报告输出 |
| **Evidence** | 扫描日志、grep 结果 |
| **Output** | 结构化审计报告（可删除内容列表 + 安全发现 + 每项理由） |

# Audit: 全仓扫描

扫描代码库的过度工程、安全、技术债或仓库健康问题。只报告，不修改。

## 审计 Profile

- 默认：过度工程和安全扫描。
- `debt`：TODO/FIXME/HACK、弃用代码、依赖、测试和构建债务，并按严重度排序。
- `health`：构建、测试、Git、依赖、格式、agent 配置和 CI 状态。
- `pattern`：重复结构/抽象机会扫描（判「该合的」，与 default 档判「该拆的」互补）→ `references/pattern-profile.md`（原 dj-pattern 融合）。
- `dj-debt` 与 `dj-health` 已归档（v1.3.0），其 debt / health profile 现由本 skill 直接承载。

## 工作流

### 1. 过度工程扫描

检查这些信号：
- **死代码** — 从未被引用的导出、不会触发的条件分支
- **过早抽象** — 只有一个调用方的接口/工厂/策略模式
- **过度配置** — 永远只会用默认值的配置项
- **冗余层面** — 可以直接调用的中间层
- **过大文件** — 300 行以上的单一文件
- **死依赖** — 声明但零 import 的依赖（package.json / pyproject / Cargo.toml）
- **死 CSS/资源** — 从未被模板/代码引用的样式与静态资源
- **非 repo 跟踪残留** — 仓库目录内未进版本控制的生成物/编辑器残留

六类扫描的量化基线（可删行数）、接线判定与审计后回归 → `references/audit-playbook.md`；接手陌生库或 debt/health profile 先跑历史诊断五命令 → `references/git-archaeology.md`。

### 2. 安全扫描

搜索这些模式：
- 敏感信息硬编码（密码、token、API key）
- 未校验的外部输入（SQL 拼接、shell 命令拼接）
- 危险的导入（eval、exec、pickle 不安全使用）

### 2.5 shortcut 债务台账收集

```bash
git grep --no-index --exclude-standard -nE '(#|//) ?(shortcut|ponytail):'
```

逐行输出 `<文件:行号> — 简化了什么 / 上限 / 升级触发点`。没有升级触发点的标记 `no-trigger` 并高亮——那是会默默腐烂的简化。declutter/简化类改动较多的仓库，本节为必查项。

### 2.6 覆盖记账与结论分级

跨轮审计按 `references/coverage-ledger.md` 记账（additive ledger：只补缺口、不重扫已审单元）；「无问题/未找到」类结论需走 L1-L7 失败升级阶梯，至少推进到 L4 才准下「没找到」→ `references/coverage-ledger.md`。

### 3. 输出

每项发现包含：
```text
文件：<路径:行号>
类型：<过度工程/安全>
严重度：<高/中/低>
描述：<问题说明>
建议：<修复方向>
```

## 🟢 审计范围确认

```text
扫描目标：<整个代码库 / 指定模块 / 指定类型>
排除：<第三方库 / 生成代码 / 测试代码>
```

参考 `references/HTML-REPORT.md` 查看审计报告 HTML 模板。

## 失败模式

| 触发条件 | 一线修复 | 仍失败兜底 |
|---|---|---|
| 扫描范围过大超时 | 分模块/分类型分批扫 | 标已扫范围，建议续扫 |
| 同一文件多项发现 | 按文件聚合去重 | 保留最高严重度条目 |
| 结果过多无法定性 | 按风险分级取 top | 标样本，建议人工复核 |

## 边界

- 只检查已追踪的文件（git tracked）
- 不检查第三方依赖
- 对 false positive 标注为"疑似"而非"确认"

参考规范：`skills/engineering/dj-meta/references/anti-patterns.md`（跨技能行为约束）。

## Hard Rules

1. 只检查 git tracked 文件，不碰第三方依赖
2. 过度工程信号和安全隐患分两个阶段独立扫描
3. false positive 必须标注"疑似"，不能标"确认"
4. 每项发现必须包含：文件位置、类型、严重度、描述、建议

## Gotchas

| Gotcha | 后果 | 预防 |
|---|---|---|
| 把第三方依赖也扫进去 | 报告噪音太大 | 排除 vendor/node_modules |
| 报了问题不给建议方向 | 用户不知道怎么做 | 每项发现给修复方向 |
| 过度工程和安全一起扫 | 报告混杂，难以决策 | 分两个阶段独立扫描 |

## 反例

| ❌ 不要做 | ✅ 正确做法 |
|---|---|
| 未走完 L4 阶梯就下「没找到」结论 | 按 coverage-ledger 至少推进到 L4 才下「无问题」结论 |
| 把「疑似」标成「确认」 | false positive 必须标「疑似」 |
| 范围外发现混进当前 blocker | 范围外只记录为后续候选 |
| 修改扫到的代码 | 只报告，修复走 dj-implement |
