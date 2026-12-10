---
review_before: 2028-12-10
---

# 代码标准

> 摘要：三条可移植的修复纪律，约束「修完」的含义——有红测、不拿 main 当挡箭牌、同款问题一次改完。

规则原文取自 Magpie（yetone/magpie），保留英文以便对照上游；执行方式按 DiJiang 仓库现状落地。

| Rule | What a reviewer looks at |
|---|---|
| A fix comes with a test that fails without it | 把旧代码放回去，新测试必须变红；不红就是没测到修复 |
| A test that fails on main is a bug to fix now | main 上的失败不是基线，是本次要修的 bug |
| A fix reaches every sibling of the bug | grep 同款模式，一次改完所有调用点 |

## 在 DiJiang 的执行方式

**红测**：测试放 `tests/`（仓库根），沿用 `pytest`。提交前做一次灵敏度证明：暂存修复、只还原被测函数，跑新测试确认 FAIL，再恢复。测试绿灯但旧代码也绿，说明断言没打中缺陷。

**main 失败即 bug**：本地先跑 `python3 -m pytest tests -q`。任何失败都当本次工作处理，不写进「已知问题」清单，不标 skip/xfail 混过去。无法在本次修复的，升级为任务，不当作通过。

**兄弟调用点**：定位缺陷后先 `grep` 同款模式（同一 API、同一分支结构、同一默认值），列出全部命中再动手。改完逐个确认，或在测试里逐个覆盖。只改触发报告的那一处视为未完成。

## 与既有守卫的关系

`python3 scripts/verify_skills.py` 的 PASS/FAIL 是仓库级守卫；本文件管单个修复的完成标准。两者同时通过才算交付，worktree 隔离开发时在分支内跑完再合并。
