#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_verify_skills.py — 门禁突变测试（DJ-004 α1）

故意注入损坏夹具，断言每条门禁真的咬合——
"评测管道本身有洞，别把管道的洞当壳不够聪明"（琅嬛 constraints-as-architecture）。

stdlib-only（unittest + tempfile），运行：
  python tests/test_verify_skills.py
"""
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import verify_skills as vs  # noqa: E402

OK_SKILL = """---
name: dj-ok
description: "测试用正常技能。Use when running mutation tests. 触发词：突变测试。"
---

# Ok Skill

正常正文，长度超过五十字符，用于突变测试的正向对照样本。
正常正文，长度超过五十字符，用于突变测试的正向对照样本。
"""

BROKEN_FM = """---
name: dj-broken
description: "frontmatter 不闭合的损坏样本。"
# 缺少闭合的 ---

# Broken

frontmatter 损坏，应报 FAIL。frontmatter 损坏，应报 FAIL。frontmatter 损坏，应报 FAIL。
"""

ABS_PATH_SKILL = """---
name: dj-abs
description: "含绝对路径的样本。Use when testing absolute path detection. 触发词：绝对路径。"
---

# Abs Skill

示例路径：C:\\\\Work\\\\private 与 /Users/cimer/notes 都是绝对路径，应报 WARN。
"""

AP_BROKEN = """# 反模式表（编号断裂样本）

| # | 反模式 | ❌ Wrong | ✅ Right |
|---|--------|----------|----------|
| 1 | **甲** | 错 | 对 |
| 3 | **乙** | 错 | 对 |
"""

AP_EMPTY = """# 反模式表（空表样本）

| # | 反模式 | ❌ Wrong | ✅ Right |
|---|--------|----------|----------|
"""

PHANTOM_SKILL = """---
name: dj-ghosty
description: "引用幽灵脚本的样本。Use when testing phantom script detection. 触发词：幽灵脚本。"
---

# Ghosty Skill

盘点时运行 `scripts/ghost-audit.sh`（此文件不存在，应被 phantom-script 门禁咬出）。
"""

DOC_ROT = """# 样本文档

这个模块不再使用旧方案，以前是另一套。这个模块不再使用旧方案，以前是另一套。这个模块不再使用旧方案，以前是另一套。这个模块不再使用旧方案，以前是另一套。"""


def build_fixture(tmp, kind):
    """构造夹具仓库结构，返回 (root, rep)。"""
    skills = os.path.join(tmp, "skills", "engineering")
    os.makedirs(os.path.join(skills, "dj-ok"), exist_ok=True)
    with open(os.path.join(skills, "dj-ok", "SKILL.md"), "w", encoding="utf-8") as f:
        f.write(OK_SKILL)

    if kind == "broken-fm":
        os.makedirs(os.path.join(skills, "dj-broken"), exist_ok=True)
        with open(os.path.join(skills, "dj-broken", "SKILL.md"), "w", encoding="utf-8") as f:
            f.write(BROKEN_FM)
    if kind == "abs-path":
        os.makedirs(os.path.join(skills, "dj-abs"), exist_ok=True)
        with open(os.path.join(skills, "dj-abs", "SKILL.md"), "w", encoding="utf-8") as f:
            f.write(ABS_PATH_SKILL)

    refs = os.path.join(tmp, "skills", "engineering", "dj-meta", "references")
    os.makedirs(refs, exist_ok=True)
    ap_path = os.path.join(refs, "anti-patterns.md")
    if kind == "ap-broken":
        with open(ap_path, "w", encoding="utf-8") as f:
            f.write(AP_BROKEN)
    elif kind == "ap-empty":
        with open(ap_path, "w", encoding="utf-8") as f:
            f.write(AP_EMPTY)
    else:
        with open(ap_path, "w", encoding="utf-8") as f:
            f.write(AP_BROKEN.replace("| 3 | **乙**", "| 2 | **乙**"))

    # canary 双入口文档（除 canary-missing 夹具外都提供）
    if kind != "canary-missing":
        for fn in vs.CANARY["worktree"]:
            with open(os.path.join(tmp, fn), "w", encoding="utf-8") as f:
                f.write("worktree 约定。Conventional Commits。使用中文编写提交信息。\n")
    else:
        with open(os.path.join(tmp, "AGENTS.md"), "w", encoding="utf-8") as f:
            f.write("只有 AGENTS，README 缺失。\n")

    if kind == "phantom-script":
        os.makedirs(os.path.join(skills, "dj-ghosty"), exist_ok=True)
        with open(os.path.join(skills, "dj-ghosty", "SKILL.md"), "w", encoding="utf-8") as f:
            f.write(PHANTOM_SKILL)

    if kind == "doc-rot":
        os.makedirs(os.path.join(tmp, "docs"), exist_ok=True)
        with open(os.path.join(tmp, "docs", "sample.md"), "w", encoding="utf-8") as f:
            f.write(DOC_ROT)

    if kind == "ttl-expired":
        os.makedirs(os.path.join(tmp, "docs", "references"), exist_ok=True)
        with open(os.path.join(tmp, "docs", "references", "stale.md"), "w", encoding="utf-8") as f:
            f.write("---\nreview_before: 2020-01-01\n---\n\n# 过期样本\n\n正文。\n")

    rep = vs.Report()
    return rep


class MutationTests(unittest.TestCase):
    """门禁突变测试：每条损坏夹具都必须咬出 FAIL/WARN，否则门禁失明。"""

    def setUp(self):
        self._orig_root = vs.ROOT
        self.tmp = tempfile.mkdtemp(prefix="dj-mutation-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        vs.ROOT = self.tmp

    def tearDown(self):
        vs.ROOT = self._orig_root

    def run_checks(self, kind):
        rep = build_fixture(self.tmp, kind)
        skills = vs.discover()
        for bucket, name, path in skills:
            props, body = vs.check_frontmatter(rep, bucket, name, path)
            vs.check_description(rep, bucket, name, props)
            vs.check_refs(rep, bucket, name, path)
            vs.check_stom(rep, bucket, name, body)
        vs.check_antipatterns(rep)
        vs.check_canary(rep)
        vs.check_docs_freshness(rep)
        vs.check_ttl(rep)
        vs.check_phantom_scripts(rep)
        return rep

    def test_positive_baseline(self):
        """正向基线：正常夹具零 FAIL。"""
        rep = self.run_checks("clean")
        self.assertEqual(rep.fails, [])

    def test_broken_frontmatter_bites(self):
        rep = self.run_checks("broken-fm")
        self.assertTrue(any("frontmatter" in f for f in rep.fails), rep.fails)

    def test_antipatterns_broken_numbering_bites(self):
        rep = self.run_checks("ap-broken")
        self.assertTrue(any("编号不连续" in f for f in rep.fails), rep.fails)

    def test_antipatterns_empty_table_now_fails(self):
        """DJ-004 语义修复验证：解析 0 条目必须 FAIL（旧版只 warn，strict 放行）。"""
        rep = self.run_checks("ap-empty")
        self.assertTrue(any("解析到 0 条目" in f for f in rep.fails), rep.fails)

    def test_canary_missing_file_now_fails(self):
        """DJ-004 语义修复验证：canary 目标文件缺失必须 FAIL（旧版只 warn）。"""
        rep = self.run_checks("canary-missing")
        self.assertTrue(any("不存在" in f and "canary" in f for f in rep.fails), rep.fails)

    def test_absolute_path_warns(self):
        """STOM：绝对路径报 WARN。"""
        rep = self.run_checks("abs-path")
        self.assertTrue(any("绝对路径" in w for w in rep.warns), rep.warns)

    def test_doc_rot_words_warn(self):
        """docs 防腐：历史变迁词报 WARN。"""
        rep = self.run_checks("doc-rot")
        self.assertTrue(any("历史变迁词" in w for w in rep.warns), rep.warns)

    def test_ttl_expired_warns(self):
        """TTL：过期 review_before 报 WARN。"""
        rep = self.run_checks("ttl-expired")
        self.assertTrue(any("已过期" in w for w in rep.warns), rep.warns)

    def test_phantom_script_bites(self):
        """幽灵脚本守卫：SKILL.md 引用不存在的 scripts/ 路径必须 FAIL。"""
        rep = self.run_checks("phantom-script")
        self.assertTrue(any("幽灵脚本" in f and "ghost-audit.sh" in f for f in rep.fails), rep.fails)


class SkillIndexGuardTests(unittest.TestCase):
    """索引单源与版本一致性守卫：生成块、手写技能数、版本号三条都必须咬合。"""

    def setUp(self):
        self._orig_root = vs.ROOT
        self.tmp = tempfile.mkdtemp(prefix="dj-index-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        vs.ROOT = self.tmp

    def tearDown(self):
        vs.ROOT = self._orig_root

    def _write(self, rel, text):
        path = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(path) or self.tmp, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def test_skill_index_drift_bites(self):
        """突变：AGENTS.md 技能表与 frontmatter 不一致 → skill-index FAIL（防手改漂移）。"""
        self._write("AGENTS.md", "# A\n\n<!-- SKILL-INDEX:BEGIN -->\n\n| `dj-stale` | user | 旧索引 |\n\n<!-- SKILL-INDEX:END -->\n")
        self._write("skills/engineering/dj-live/SKILL.md", OK_SKILL)
        rep = vs.Report()
        vs.check_skill_index(rep, vs.discover())
        assert rep.fails, "索引漂移必须被 skill-index 抓住"
        assert any("skill-index" in f for f in rep.fails)

    def test_skill_index_missing_markers_bites(self):
        """突变：删掉生成块标记 → skill-index FAIL（防索引退化成手写清单）。"""
        self._write("AGENTS.md", "# A\n\n| 场景 | Skill |\n|---|---|\n| 甲 | `dj-live` |\n")
        self._write("skills/engineering/dj-live/SKILL.md", OK_SKILL)
        rep = vs.Report()
        vs.check_skill_index(rep, vs.discover())
        assert any("标记" in f for f in rep.fails)

    def test_skill_count_claim_bites(self):
        """突变：正文手写技能数 → skill-counts FAIL（数字会漂移）。"""
        self._write("README.md", "# R\n\n│   ├── engineering/       # 40 skills\n")
        rep = vs.Report()
        vs.check_skill_counts(rep)
        assert rep.fails, "手写技能数必须被抓住"
        assert any("skill-counts" in f for f in rep.fails)

    def test_version_mismatch_bites(self):
        """突变：version-management.md 落后于 CHANGELOG → version FAIL（bump 漏同步）。"""
        self._write("CHANGELOG.md", "# 变更日志\n\n## [未发布]\n\n- 甲\n\n## [2.6.1] — 2026-11-20\n\n- 乙\n")
        self._write("docs/references/version-management.md", "## 权威面\n\n- 当前版本：`2.4.1`\n")
        rep = vs.Report()
        vs.check_version_consistency(rep)
        assert rep.fails, "版本漂移必须被抓住"
        assert any("2.4.1" in f and "2.6.1" in f for f in rep.fails)

    def test_skill_index_green_on_current_repo(self):
        """绿灯基线：当前仓库索引与 frontmatter 一致，且无手写技能数残留。"""
        vs.ROOT = self._orig_root
        rep = vs.Report()
        skills = vs.discover()
        vs.check_skill_index(rep, skills)
        vs.check_skill_counts(rep)
        vs.check_version_consistency(rep)
        assert not rep.fails, f"当前仓库三项新守卫必须全绿：{rep.fails}"


if __name__ == "__main__":
    unittest.main(verbosity=2)


class TestTailPointerGuards:
    """DJ-016 验收：双守卫突变测试——注入损坏必须 FAIL（咬合证明）。"""

    def test_tail_pointer_removed_bites(self, tmp_path, monkeypatch):
        """突变：dj-implement 的指针目标被抹 → tail-ptr FAIL。"""
        rep = vs.Report()
        skills = vs.discover()
        path = [p for _, n, p in skills if n == "dj-implement"][0]
        orig = open(path, encoding="utf-8").read()
        assert "dj-check" in orig, "前提：dj-implement 当前指向 dj-check"
        import io as _io
        monkeypatch.setattr("builtins.open", lambda *a, **k: _io.StringIO(orig.replace("dj-check", "dj-ZZZ")))
        vs.check_tail_pointers(rep, skills)
        assert rep.fails, "指针被抹后必须 FAIL——守卫失明"
        assert any("dj-implement" in f for f in rep.fails)

    def test_dead_pointer_target_bites(self):
        """突变：清单指向不存在技能 → tail-ptr FAIL（防死链）。"""
        rep = vs.Report()
        skills = vs.discover()
        saved = dict(vs.TAIL_POINTERS)
        try:
            vs.TAIL_POINTERS["dj-implement"] = [("dj-ghost-skill", "model")]
            vs.check_tail_pointers(rep, skills)
        finally:
            vs.TAIL_POINTERS.clear()
            vs.TAIL_POINTERS.update(saved)
        assert rep.fails, "死链指针必须被抓住"
        assert any("dj-ghost-skill" in f for f in rep.fails)

    def test_index_orphan_bites(self):
        """突变：孤儿技能名 → index-cov FAIL。"""
        rep = vs.Report()
        fake_skills = [("engineering", "dj-nonexistent-orphan", "/nowhere/SKILL.md")]
        vs.check_index_coverage(rep, fake_skills)
        assert rep.fails, "孤儿技能必须被 index-cov 抓住"
        assert any("dj-nonexistent-orphan" in f for f in rep.fails)

    def test_guards_green_on_current_repo(self):
        """绿灯基线：当前仓库两守卫必须零 FAIL（回归保护）。"""
        rep = vs.Report()
        skills = vs.discover()
        vs.check_tail_pointers(rep, skills)
        vs.check_index_coverage(rep, skills)
        assert not rep.fails, f"基线必须全绿：{rep.fails}"

    def test_phantom_scripts_green_on_current_repo(self):
        """幽灵脚本守卫回归：当前仓库全量扫描必须零 FAIL——
        修复批（audit-inventory.sh 补齐 + dj-channel CLI 残留清理）后引入此门禁，
        再引入幽灵脚本引用会在此处亮红。"""
        rep = vs.Report()
        vs.check_phantom_scripts(rep)
        assert not rep.fails, f"当前仓库基线必须零幽灵: {rep.fails}"


class SizeGuardTests(unittest.TestCase):
    """体量口径守卫：按正文字符（剥 frontmatter）计数，不按整文件字符。"""

    def setUp(self):
        self._orig_root = vs.ROOT
        self.tmp = tempfile.mkdtemp(prefix="dj-size-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        vs.ROOT = self.tmp

    def tearDown(self):
        vs.ROOT = self._orig_root

    def _write(self, rel, text):
        path = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(path) or self.tmp, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def _bodies(self, skills):
        return {path: vs.parse_frontmatter(open(path, encoding="utf-8").read())[1]
                for _, _, path in skills}

    def test_body_over_limit_warns(self):
        """突变：正文字符超 BODY_MAX → [size] WARN。"""
        self._write("skills/engineering/dj-fat/SKILL.md",
                    '---\nname: dj-fat\ndescription: "体量样本。触发词：体量。"\n---\n\n'
                    + "正" * (vs.BODY_MAX + 1))
        rep = vs.Report()
        skills = vs.discover()
        vs.check_skill_size(rep, skills, self._bodies(skills))
        assert rep.warns, "正文字符超限必须被 size 抓住"
        assert any("[size]" in w for w in rep.warns)

    def test_whole_file_over_but_body_under_is_clean(self):
        """反例回归：整文件（含 frontmatter）超阈值但正文不超，不得报 [size]。"""
        self._write("skills/engineering/dj-trim/SKILL.md",
                    '---\nname: dj-trim\ndescription: "' + "长" * 500 + '"\n---\n\n'
                    + "正" * 2500)
        rep = vs.Report()
        skills = vs.discover()
        bodies = self._bodies(skills)
        text_len = len(open(skills[0][2], encoding="utf-8").read())
        assert text_len > vs.BODY_MAX, "前提：整文件字符数超阈值"
        assert len(bodies[skills[0][2]]) <= vs.BODY_MAX, "前提：正文未超阈值"
        vs.check_skill_size(rep, skills, bodies)
        assert not rep.warns, f"整文件超限不应按正文口径报警: {rep.warns}"


class RefManifestGuardTests(unittest.TestCase):
    """引用清单完整性：清单与实际引用双向漂移都必须 FAIL。"""

    def setUp(self):
        self._orig_root = vs.ROOT
        self.tmp = tempfile.mkdtemp(prefix="dj-ref-manifest-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        vs.ROOT = self.tmp

    def tearDown(self):
        vs.ROOT = self._orig_root

    def _write(self, rel, text):
        path = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(path) or self.tmp, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def _good_manifest(self):
        return {
            "skill_refs": {"engineering/dj-ref": [
                "skills/engineering/dj-ref/references/one.md",
                "skills/engineering/dj-ref/references/two.md",
            ]},
            "reference_inventory": [
                "skills/engineering/dj-ref/references/one.md",
                "skills/engineering/dj-ref/references/two.md",
            ],
        }

    def _fixture(self, manifest):
        self._write("skills/engineering/dj-ref/SKILL.md",
                    '---\nname: dj-ref\ndescription: "引用样本。触发词：引用。"\n---\n\n'
                    "深读 `references/one.md`，跨技能见 `skills/engineering/dj-ref/references/two.md`。\n")
        self._write("skills/engineering/dj-ref/references/one.md", "# one\n\n正文。\n")
        self._write("skills/engineering/dj-ref/references/two.md", "# two\n\n正文。\n")
        self._write("scripts/skill_ref_manifest.json", json.dumps(manifest, ensure_ascii=False))
        return vs.Report(), vs.discover()

    def test_manifest_missing_entry_bites(self):
        """突变：清单漏一项（引用与登记双漏）→ ref-manifest FAIL。"""
        manifest = self._good_manifest()
        manifest["skill_refs"]["engineering/dj-ref"].pop()
        manifest["reference_inventory"].pop()
        rep, skills = self._fixture(manifest)
        vs.check_ref_manifest(rep, skills)
        assert rep.fails, "清单漏项必须被 ref-manifest 抓住"
        assert any("[ref-manifest]" in f and "two.md" in f for f in rep.fails)

    def test_manifest_extra_ghost_entry_bites(self):
        """突变：清单多列一个不存在的文件 → ref-manifest FAIL。"""
        manifest = self._good_manifest()
        manifest["skill_refs"]["engineering/dj-ref"].append("skills/engineering/dj-ref/references/ghost.md")
        rep, skills = self._fixture(manifest)
        vs.check_ref_manifest(rep, skills)
        assert rep.fails, "清单多列不存在的文件必须被抓住"
        assert any("[ref-manifest]" in f and "ghost.md" in f for f in rep.fails)

    def test_manifest_green_when_consistent(self):
        """绿灯：清单与实际引用一致时不得报错。"""
        rep, skills = self._fixture(self._good_manifest())
        vs.check_ref_manifest(rep, skills)
        assert not rep.fails, f"一致的清单必须放行: {rep.fails}"

    def test_ref_manifest_green_on_current_repo(self):
        """绿灯基线：当前仓库清单与全部 SKILL.md 引用一致。"""
        vs.ROOT = self._orig_root
        rep = vs.Report()
        vs.check_ref_manifest(rep, vs.discover())
        assert not rep.fails, f"当前仓库引用清单必须全绿: {rep.fails}"


class DescriptionGuardTests(unittest.TestCase):
    """description 契约：缺失 / 以 The 起头必须 FAIL（路由锚点静默退化即失明）。"""

    def setUp(self):
        self._orig_root = vs.ROOT
        self.tmp = tempfile.mkdtemp(prefix="dj-description-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        vs.ROOT = self.tmp

    def tearDown(self):
        vs.ROOT = self._orig_root

    def _write(self, rel, text):
        path = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(path) or self.tmp, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def _run(self):
        rep = vs.Report()
        for bucket, name, path in vs.discover():
            props, _ = vs.check_frontmatter(rep, bucket, name, path)
            vs.check_description(rep, bucket, name, props)
        return rep

    def test_missing_description_bites(self):
        """突变：frontmatter 无 description → [description] FAIL。"""
        self._write("skills/engineering/dj-nodesc/SKILL.md",
                    "---\nname: dj-nodesc\n---\n\n# 无描述技能\n\n" + "正" * 60 + "\n")
        rep = self._run()
        assert any("[description]" in f and "缺失" in f for f in rep.fails), rep.fails

    def test_the_prefix_bites(self):
        """突变：description 以 The 起头 → [description] FAIL（应动词开头）。"""
        self._write("skills/engineering/dj-theory/SKILL.md",
                    '---\nname: dj-theory\ndescription: "The skill explains guard mutation tests. 触发词：突变测试。"\n'
                    "---\n\n# Theory\n\n" + "正" * 60 + "\n")
        rep = self._run()
        assert any("[description]" in f and "The/A/This" in f for f in rep.fails), rep.fails


class JaccardGuardTests(unittest.TestCase):
    """触发词 Jaccard：两技能抢同一触发面必须 FAIL。"""

    def test_identical_trigger_tokens_bite(self):
        """突变：两技能触发词完全相同 → 重叠度 1.00 FAIL。"""
        rep = vs.Report()
        descs = {
            "engineering/dj-a": "甲技能。触发词：路由、守卫。",
            "engineering/dj-b": "乙技能。触发词：路由、守卫。",
        }
        vs.check_jaccard(rep, descs)
        assert any("[jaccard]" in f and "1.00" in f for f in rep.fails), rep.fails

    def test_distinct_trigger_tokens_pass(self):
        """反例回归：触发词互不相交不得报警。"""
        rep = vs.Report()
        descs = {
            "engineering/dj-a": "甲技能。触发词：路由。",
            "engineering/dj-b": "乙技能。触发词：守卫。",
        }
        vs.check_jaccard(rep, descs)
        assert not rep.fails, f"不相交触发词不应报警: {rep.fails}"


class StomGuardTests(unittest.TestCase):
    """STOM 三纯净：平台斜杠命令与具体工具名都必须 WARN（绝对路径分支已有 test_absolute_path_warns 覆盖）。"""

    def test_slash_command_and_tool_name_warn(self):
        """突变：正文含 /command 与「Edit tool」→ 两条 WARN。"""
        body = "\n# 样本\n\n/deploy 一键发布。\n\n修改时用 Edit tool 改文件。\n"
        rep = vs.Report()
        vs.check_stom(rep, "engineering", "dj-stom", body)
        assert any("平台斜杠命令" in w for w in rep.warns), rep.warns
        assert any("具体工具名" in w for w in rep.warns), rep.warns


class ToolNameBoundaryTests(unittest.TestCase):
    """STOM 工具名守卫的词边界：Python 的 \\b 把 CJK 也算 \\w，「使用 Edit 工具」因此漏判。"""

    def test_tool_name_adjacent_to_chinese_warns(self):
        """突变：「使用 Edit 工具修改」中间是半角空格，词边界不得吞掉命中。"""
        assert vs.TOOL_NAME_RE.search("使用 Edit 工具修改"), "中文与工具名之间的空格边界不得吞掉命中"

    def test_tool_name_forms_all_hit(self):
        """「Edit工具」「Edit tool」「use the Edit tool」「用Write工具写」都必须命中。"""
        for text in ("Edit工具", "Edit tool", "use the Edit tool", "用Write工具写"):
            assert vs.TOOL_NAME_RE.search(text), f"{text!r} 应命中工具名"

    def test_longer_identifiers_do_not_hit(self):
        """反例：「Editor 工具」「改用 Editx 工具」「Edits tool」不是工具名，不得误伤。"""
        for text in ("Editor 工具", "改用 Editx 工具", "Edits tool"):
            assert not vs.TOOL_NAME_RE.search(text), f"{text!r} 不应命中工具名"

    def test_chinese_body_warns_in_stom(self):
        """集成：正文写「使用 Edit 工具」时 check_stom 必须报 WARN。"""
        rep = vs.Report()
        vs.check_stom(rep, "engineering", "dj-stom-cn", "\n# 样本\n\n修改时使用 Edit 工具改文件。\n")
        assert any("具体工具名" in w for w in rep.warns), rep.warns


class HashBoundaryTests(unittest.TestCase):
    """SHA_RE/HEAD_RE 词边界：中文紧邻必须命中（\\b 把 CJK 也当 \\w，修前漏判），字母紧邻按字符类规则区分。"""

    def setUp(self):
        self._orig_root = vs.ROOT
        self.tmp = tempfile.mkdtemp(prefix="dj-hash-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        vs.ROOT = self.tmp

    def tearDown(self):
        vs.ROOT = self._orig_root

    def _write(self, rel, text):
        path = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(path) or self.tmp, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def test_sha_adjacent_to_chinese_hits(self):
        """突变：中文紧邻的 SHA 必须命中，修前 \\b 边界不成立导致漏判。"""
        assert vs.SHA_RE.search("见14828ef记录"), "中文紧邻 SHA 必须命中"
        assert vs.SHA_RE.search("14828ef 中"), "空格分隔的 SHA 必须命中"
        assert vs.SHA_RE.search("见abc1234记录"), "中文紧邻字母开头的 SHA 也必须命中"

    def test_sha_letter_boundary_rules(self):
        """边界规则：前接英文单词无空格命中；嵌在长标识符中间或后接字母不命中。"""
        assert vs.SHA_RE.search("commit14828ef"), "前接英文单词无空格也应命中"
        assert not vs.SHA_RE.search("x14828efy"), "嵌在长标识符中间的 hex 不是独立 SHA"
        assert not vs.SHA_RE.search("14828eftool"), "后接字母说明 token 未结束"
        assert not vs.SHA_RE.search("abc_14828ef"), "下划线说明是更长标识符的一部分"

    def test_head_adjacent_to_chinese_hits(self):
        """突变：中文紧邻的 HEAD 必须命中，修前 \\b 边界不成立导致漏判。"""
        assert vs.HEAD_RE.search("HEAD中"), "中文紧邻 HEAD 必须命中"
        assert vs.HEAD_RE.search("HEAD 中"), "空格分隔的 HEAD 必须命中"
        assert not vs.HEAD_RE.search("HEADS"), "后接字母不是独立 HEAD"
        assert not vs.HEAD_RE.search("myHEAD"), "前接字母不是独立 HEAD"

    def test_baseline_line_with_chinese_adjacent_sha_passes(self):
        """集成：同行中文紧邻 SHA 的基线数字不得误报 [baseline-head] FAIL。"""
        self._write("docs/notes.md", "# 笔记\n\n实测 PASS 138  |  WARN 24  |  FAIL 0（见14828ef记录）。\n")
        rep = vs.Report()
        vs.check_baseline_head(rep)
        assert not rep.fails, f"中文紧邻 SHA 的基线不得报警: {rep.fails}"


class OrphanAssetGuardTests(unittest.TestCase):
    """孤儿资产：技能内 references/ 文件零引用必须 WARN。"""

    def setUp(self):
        self._orig_root = vs.ROOT
        self.tmp = tempfile.mkdtemp(prefix="dj-orphan-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        vs.ROOT = self.tmp

    def tearDown(self):
        vs.ROOT = self._orig_root

    def _write(self, rel, text):
        path = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(path) or self.tmp, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def test_unreferenced_asset_warns(self):
        """突变：references/dead-asset.md 无人按文件名引用 → [orphan-asset] WARN。"""
        self._write("skills/engineering/dj-orphan/SKILL.md",
                    '---\nname: dj-orphan\ndescription: "孤儿样本。触发词：孤儿。"\n'
                    "---\n\n# 孤儿\n\n" + "正" * 60 + "\n")
        self._write("skills/engineering/dj-orphan/references/dead-asset.md", "# dead\n\n无人引用。\n")
        rep = vs.Report()
        vs.check_orphan_assets(rep, vs.discover())
        assert any("[orphan-asset]" in w and "dead-asset.md" in w for w in rep.warns), rep.warns

    def test_referenced_asset_passes(self):
        """反例回归：文件名被 SKILL.md 引用即放行。"""
        self._write("skills/engineering/dj-live/SKILL.md",
                    '---\nname: dj-live\ndescription: "活资产样本。触发词：活资产。"\n---\n\n'
                    "深读 `references/live-asset.md`。" + "正" * 40 + "\n")
        self._write("skills/engineering/dj-live/references/live-asset.md", "# live\n\n正文。\n")
        rep = vs.Report()
        vs.check_orphan_assets(rep, vs.discover())
        assert not rep.warns, f"已引用资产不应报警: {rep.warns}"


class ReplicaGuardTests(unittest.TestCase):
    """副本防漂移：技能目录副本与仓库根权威副本不一致必须 FAIL。"""

    def setUp(self):
        self._orig_root = vs.ROOT
        self._orig_file = vs.__file__
        self.tmp = tempfile.mkdtemp(prefix="dj-replica-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        vs.ROOT = self.tmp

    def tearDown(self):
        vs.ROOT = self._orig_root
        vs.__file__ = self._orig_file

    def _write(self, rel, text):
        path = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(path) or self.tmp, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def test_replica_drift_bites(self):
        """突变：技能目录副本与仓库根副本字节不同 → [replica] FAIL。"""
        self._write("scripts/verify_skills.py", "# 权威副本\n")
        vs.__file__ = self._write("skills/engineering/dj-evolve/scripts/verify_skills.py", "# 漂移副本\n")
        rep = vs.Report()
        vs.check_replica_consistency(rep)
        assert any("[replica]" in f for f in rep.fails), rep.fails

    def test_identical_replica_passes(self):
        """反例回归：两份逐字节一致必须放行。"""
        self._write("scripts/verify_skills.py", "# 权威副本\n")
        vs.__file__ = self._write("skills/engineering/dj-evolve/scripts/verify_skills.py", "# 权威副本\n")
        rep = vs.Report()
        vs.check_replica_consistency(rep)
        assert not rep.fails, f"一致副本不应报警: {rep.fails}"


class BaselineHeadGuardTests(unittest.TestCase):
    """基线数字上下文：PASS/WARN 数字必须同行带 7-40 位 SHA 或 HEAD，否则不可复核。"""

    def setUp(self):
        self._orig_root = vs.ROOT
        self.tmp = tempfile.mkdtemp(prefix="dj-baseline-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        vs.ROOT = self.tmp

    def tearDown(self):
        vs.ROOT = self._orig_root

    def _write(self, rel, text):
        path = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(path) or self.tmp, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def test_baseline_without_sha_bites(self):
        """突变：规范格式基线数字无 SHA/HEAD → [baseline-head] FAIL，报行号与建议。"""
        self._write("docs/notes.md", "# 笔记\n\n实测 PASS 138  |  WARN 24  |  FAIL 0。\n")
        rep = vs.Report()
        vs.check_baseline_head(rep)
        assert any("[baseline-head]" in f and "docs/notes.md:3" in f for f in rep.fails), rep.fails
        assert any("HEAD" in f for f in rep.fails), rep.fails

    def test_fullwidth_variant_bites(self):
        """突变：全角数字与全角竖线变体同样必须咬出。"""
        self._write("docs/fw.md", "# 全角\n\nＰＡＳＳ １３８ ｜ ＷＡＲＮ ２４ ｜ ＦＡＩＬ ０。\n")
        rep = vs.Report()
        vs.check_baseline_head(rep)
        assert any("[baseline-head]" in f and "docs/fw.md:3" in f for f in rep.fails), rep.fails

    def test_sha_or_head_on_same_line_passes(self):
        """反例回归：同行带 SHA 或 HEAD 的基线数字放行。"""
        self._write("docs/ok.md", "# 记录\n\nHEAD c7473e7 实跑 PASS 143  |  WARN 12  |  FAIL 0。\n")
        self._write("docs/ok2.md", "# 记录\n\nPASS 138 / WARN 24 / FAIL 0（14828ef，2026-11-18）。\n")
        rep = vs.Report()
        vs.check_baseline_head(rep)
        assert not rep.fails, f"带 SHA/HEAD 的基线不得报警: {rep.fails}"

    def test_changelog_and_ignored_dirs_excluded(self):
        """反例回归：CHANGELOG、.temp/、referens/ 不在受检范围。"""
        self._write("CHANGELOG.md", "# 变更日志\n\nPASS 142  |  WARN 13  |  FAIL 0\n")
        self._write(".temp/scratch.md", "PASS 1  |  WARN 2  |  FAIL 3\n")
        self._write("referens/upstream.md", "PASS 4  |  WARN 5  |  FAIL 6\n")
        rep = vs.Report()
        vs.check_baseline_head(rep)
        assert not rep.fails, f"排除目录不得被扫描: {rep.fails}"

    def test_baseline_head_green_on_current_repo(self):
        """绿灯基线：当前仓库全部基线数字都带 SHA/HEAD。"""
        vs.ROOT = self._orig_root
        rep = vs.Report()
        vs.check_baseline_head(rep)
        assert not rep.fails, f"当前仓库基线必须全绿: {rep.fails}"
