---
review_before: 2028-12-10
---

# 教训台账（LESSONS）

> 摘要：记录反复踩到的教训，按不同日期计数；同一教训在第 3 个不同日期出现，就升格进 `docs/references/code-standards.md`，并从本台账移走。

## 记录格式

每条由三部分组成：加粗的规则句、证据 bullets（commit / issue / 日期 / 反例对照）、结尾 `Seen N× (日期列表)`。日期是判重与计数的唯一单位，同一天出现多次只算 1 次。证据必须能在本仓库 `git log` 里查到。

## 条目

**校验器数字必须连同 HEAD 一起报。** PASS/WARN 随 commit 变化，单独一个数字无法复现。
- `14828ef`（2026-11-18）在 CHANGELOG 记录 PASS 142 / WARN 13；同一版本的 `skills/engineering/dj-meta/references/context-diet.md` 记录 PASS 138 / WARN 24，两个数字各自成立。
- `7c36b7b`（2026-12-10）折叠 CHANGELOG 时沿用 142；HEAD `c7473e7` 实跑为 PASS 143 / WARN 12。
- 反例对照：拿旧数字对新代码比对，会得出「PASS 降了」的错误结论。

Seen 2× (2026-11-18, 2026-12-10)

**批量改 skill 必须逐轮差分验证；同款失败模式会按文件各犯一次。** 一轮改完再统一验收，回退成本按文件数放大。
- `9135cd4`（2026-10-28）批量给整库 skill 文档补失败模式，结果 2 处直接 revert。
- 2026-11-19 同款「补检查项导致检查项倒退」在三个文件各复发一次：`771691f`（dj-setup）、`cb00fa4`（dj-domain-modeling）、`339eed1`（dj-teach，连续 2 轮 revert 才停手）。
- 反例对照：把「改完一个文件就验收」扩成整批，单个文件的倒退会被整批的净改进掩盖。

Seen 2× (2026-10-28, 2026-11-19)

## Moved to the code standards

升格后的条目在此留一行指针（规则句 + 升格日期），正文移入 `code-standards.md`。
