#!/usr/bin/env python3
"""按 skills/*/*/SKILL.md frontmatter 重写 AGENTS.md 的 SKILL-INDEX 生成块。

单一事实源是各技能 frontmatter（name / description / disable-model-invocation），
本脚本只负责渲染；漂移由 scripts/verify_skills.py 的 skill-index 检查拦截。

用法：
    python3 scripts/gen_skill_index.py          # 打印重算后的块，有差异退出 1
    python3 scripts/gen_skill_index.py --write  # 直接写回 AGENTS.md
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import verify_skills as vs


def main():
    write = "--write" in sys.argv[1:]
    skills = vs.discover()
    if not skills:
        print("ERROR: 未发现任何 SKILL.md")
        return 2
    block = vs.render_skill_index(skills)
    path = os.path.join(vs.ROOT, vs.SKILL_INDEX_FILE)
    if not os.path.isfile(path):
        print(f"ERROR: {vs.SKILL_INDEX_FILE} 不存在")
        return 2
    text = open(path, encoding="utf-8").read()
    updated = vs.replace_skill_index(text, block)
    if updated is None:
        print(f"ERROR: {vs.SKILL_INDEX_FILE} 缺少 {vs.SKILL_INDEX_BEGIN} / {vs.SKILL_INDEX_END} 标记")
        return 2
    if updated == text:
        print(f"SKILL-INDEX 已是最新（{len(skills)} 个技能）")
        return 0
    if write:
        open(path, "w", encoding="utf-8").write(updated)
        print(f"已重写 SKILL-INDEX（{len(skills)} 个技能）")
        return 0
    print(block)
    print("\n（有差异：加 --write 写回）")
    return 1


if __name__ == "__main__":
    sys.exit(main())
