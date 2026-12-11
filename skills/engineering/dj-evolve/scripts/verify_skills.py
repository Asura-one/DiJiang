#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_skills.py — DiJiang 技能库机械校验（stdlib-only）

检查项：
  1. glob 自动发现 skills/*/*/SKILL.md（不维护手工清单，防清单漂移）
  2. frontmatter 完整性（--- 开头 / 闭合 / name 字段）
  3. description 契约（长度 40-500 / 含 "触发词" / 不以 The/A/This 起）
  4. 引用文件存在性（references/ 与 docs/references/ 相对路径真实存在）
  5. 触发词两两 Jaccard 重叠（>= 0.5 报 FAIL，防两技能抢同一触发面）
  6. 反模式表机械完整性（编号连续 / 无重名 / 解析 0 条目即 FAIL）
  7. canary 承重短语守卫（核心纪律短语在 AGENTS.md 与 README.md 双存活）
  8. STOM 三纯净（禁平台斜杠命令 / 禁绝对路径 / 工具用能力描述）+ 3000 正文字符体量上限
  9. docs 防腐（历史变迁词 / 单文档限长）
 10. TTL 复核挂载（review_before frontmatter 过期报 WARN，缺失统计）
 11. 基线数字上下文（PASS/WARN/FAIL 基线必须同行带 SHA 或 HEAD，否则数字无法复核）

用法：
  python scripts/verify_skills.py           # 全量检查，存量 FAIL 以告警清单输出，exit 0
  python scripts/verify_skills.py --strict  # 任何 FAIL 退出码 1（CI/门禁用）
  python scripts/verify_skills.py --root <仓库根>   # 校验指定仓库根（脚本随技能分发到技能目录时用）

副本防漂移：本脚本存在仓库根 scripts/ 与 dj-evolve/scripts/ 两份（live 分发需要技能自包含）。
两份必须逐字节一致，不一致即 FAIL——改任何一份前先同步另一份。

设计来源：Waza checks_content.py（description 契约 + Jaccard）、ponytail check-rule-copies.js（canary）、
琅嬛 skill-token-optimization（STOM）、dsh-agent-notes-maintenance（docs 防腐）、knowledge-base-lifecycle-governance（TTL）

门禁自愈语义（DJ-004）：检查器自身的"数据缺失/解析失败"路径一律 FAIL 而非 WARN——
"检查器抓不到东西"不等于"没有问题"；--strict 下解析失配必须阻断。
突变测试见 tests/test_verify_skills.py：故意注入损坏夹具断言门禁咬合。
"""
import glob
import json
import os
import re
import subprocess
import sys
import unicodedata
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# canary 承重短语：DiJiang 核心纪律，要求在两个入口文档中逐字存活。
# 改动这些措辞前必须同步两处，否则守卫报警。
CANARY = {
    "worktree": ["AGENTS.md", "README.md"],          # Worktree-First 纪律
    "Conventional Commits": ["AGENTS.md", "README.md"],  # 提交格式约定
    "使用中文编写": ["AGENTS.md", "README.md"],        # 中文提交信息
}

FM_RE = re.compile(r"\n?---\s*\n(.*?)\n---\s*\n", re.S)
REF_RE = re.compile(r"`?([\w\-./]*references/[\w\-./]+\.(?:md|sh|py|fish|json))`?")
TRIGGER_RE = re.compile(r"触发词[：:]\s*(.+)")
# STOM：平台斜杠命令（换行后紧跟 /command 形式）；绝对路径；具体工具名而非能力描述
SLASH_CMD_RE = re.compile(r"\n/[a-z][\w-]+[\s\n]")
ABS_PATH_RE = re.compile(r"[A-Z]:\\\\|/Users/|/home/")
TOOL_NAME_RE = re.compile(r"(?<![A-Za-z0-9_])(Edit|Write|Read|Grep|Glob|Bash)\s*(?:工具|tool|Tool)(?![A-Za-z0-9_])")
# docs 防腐：历史变迁词（历史应进 CHANGELOG，正文只写当前事实）
ROT_WORDS_RE = re.compile(r"不再|以前|曾经|现在改为|已废弃|原先")

BODY_MAX = 3000      # dj-meta 硬上限：SKILL.md 正文字符数（剥掉 YAML frontmatter 后的 body）
DOC_MAX = 2000       # 单篇 docs 文档字数参考上限
TTL_DIRS = ("docs/references", "docs/adr", "skills/engineering/*/references")


def resolve_ref(skill_dir, ref):
    """解析引用真实路径：docs/ 或 skills/ 前缀 -> 仓库根；<技能名>/references/ -> 跨技能引用；references/ -> 本技能目录。

    跨技能引用两种形态（ADR-009）：短形态 `<技能名>/references/X.md` 与完整形态
    `skills/<bucket>/<技能名>/references/X.md`（安装场景下保持可达）。
    """
    if ref.startswith(("docs/", "skills/")):
        return os.path.join(ROOT, ref)
    parts = ref.split("/")
    if len(parts) >= 3 and parts[0] != "references" and parts[1] == "references":
        for bucket in ("engineering", "productivity"):
            cand = os.path.join(ROOT, "skills", bucket, parts[0], *parts[1:])
            if os.path.exists(cand):
                return cand
        return os.path.join(ROOT, "skills", "__missing__", ref)
    return os.path.join(skill_dir, ref)


class Report:
    def __init__(self):
        self.passes, self.warns, self.fails = [], [], []

    def ok(self, msg):
        self.passes.append(msg)

    def warn(self, msg):
        self.warns.append(msg)

    def fail(self, msg):
        self.fails.append(msg)


def discover():
    """glob 自动发现全部 SKILL.md，不维护手工清单。"""
    out = []
    for bucket in sorted(os.listdir(os.path.join(ROOT, "skills"))):
        bdir = os.path.join(ROOT, "skills", bucket)
        if not os.path.isdir(bdir):
            continue
        for name in sorted(os.listdir(bdir)):
            p = os.path.join(bdir, name, "SKILL.md")
            if os.path.isfile(p):
                out.append((bucket, name, p))
    return out


def parse_frontmatter(text):
    """返回 (frontmatter_dict, body)。frontmatter 损坏返回 (None, None)。"""
    if not text.startswith("---"):
        return None, None
    m = FM_RE.match(text)
    if not m:
        return None, None
    fm_text = m.group(1)
    props = {}
    for line in fm_text.splitlines():
        if ":" in line and not line.startswith((" ", "-", "AIGC")):
            k, _, v = line.partition(":")
            props[k.strip()] = v.strip().strip("'\"")
    body = text[m.end():]
    return props, body


def check_frontmatter(rep, bucket, name, path):
    text = open(path, encoding="utf-8").read()
    props, body = parse_frontmatter(text)
    ident = f"{bucket}/{name}"
    if props is None:
        rep.fail(f"[frontmatter] {ident}: frontmatter 缺失或未闭合")
        return None, None
    if not props.get("name"):
        rep.fail(f"[frontmatter] {ident}: 缺 name 字段")
    elif props["name"] != name:
        rep.fail(f"[frontmatter] {ident}: name 字段 ({props['name']}) 与目录名不一致")
    else:
        rep.ok(f"frontmatter {ident}")
    if body is not None and len(body.strip()) < 50:
        rep.warn(f"[body] {ident}: 正文过短（<50 字符）")
    return props, body


def check_description(rep, bucket, name, props):
    desc = (props or {}).get("description", "")
    ident = f"{bucket}/{name}"
    if not desc:
        rep.fail(f"[description] {ident}: description 缺失")
        return ""
    n = len(desc)
    if not (40 <= n <= 500):
        rep.warn(f"[description] {ident}: 长度 {n} 超出 40-500 参考")
    if "触发词" not in desc:
        rep.warn(f"[description] {ident}: 缺 '触发词' 段（dj-ask 路由锚点）")
    if re.match(r"^(The|A|This)\b", desc):
        rep.fail(f"[description] {ident}: 以 The/A/This 起头，应动词开头")
    return desc


def check_refs(rep, bucket, name, path):
    """SKILL.md 引用的 references/ 与 docs/references/ 文件必须真实存在。"""
    text = open(path, encoding="utf-8").read()
    ident = f"{bucket}/{name}"
    skill_dir = os.path.dirname(path)
    for ref in set(REF_RE.findall(text)):
        target = resolve_ref(skill_dir, ref)
        if not os.path.exists(target):
            rep.fail(f"[ref] {ident}: 引用不存在 -> {ref}")
    rep.ok(f"refs {ident}")

# ---------- 引用清单完整性守卫（ref-manifest，KR1 P3） ----------
# 清单是「哪些技能的 SKILL.md 必须引用哪些 references 文件」的权威面：
#   skill_refs           技能 ident -> SKILL.md 必须引用的仓库相对路径
#   reference_inventory  skills/*/*/references/ 下可被 REF_RE 表达的全部文件（登记完整性）
# check_refs 只保证「引用了的能解析到」，本守卫保证「该引用的被引用、存在的被登记」。
REF_MANIFEST_FILE = "scripts/skill_ref_manifest.json"
REF_INVENTORY_EXTS = ("md", "sh", "py", "fish", "json")


def _load_ref_manifest(rep):
    p = os.path.join(ROOT, REF_MANIFEST_FILE)
    if not os.path.isfile(p):
        rep.fail(f"[ref-manifest] {REF_MANIFEST_FILE} 丢失——引用清单权威面不存在")
        return None
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        rep.fail(f"[ref-manifest] {REF_MANIFEST_FILE} 解析失败: {e}")
        return None


def _actual_skill_refs(path):
    """SKILL.md 的 REF_RE 命中项解析为仓库相对路径集合（复用 check_refs 的解析器）。"""
    text = open(path, encoding="utf-8").read()
    skill_dir = os.path.dirname(path)
    return {os.path.relpath(resolve_ref(skill_dir, ref), ROOT) for ref in REF_RE.findall(text)}


def check_ref_manifest(rep, skills):
    """引用清单完整性：清单与实际引用双向一致，且 references/ 文件全部登记。"""
    data = _load_ref_manifest(rep)
    if data is None:
        return
    declared = data.get("skill_refs") or {}
    inventory = set(data.get("reference_inventory") or [])
    idents = {f"{bucket}/{name}": path for bucket, name, path in skills}
    before = len(rep.fails)

    for ident in sorted(set(declared) - set(idents)):
        rep.fail(f"[ref-manifest] 清单含不存在的技能: {ident}——清单与 skills/ 漂移")

    for ident, path in sorted(idents.items()):
        actual = _actual_skill_refs(path)
        want = set(declared.get(ident, []))
        if not actual and not want:
            continue
        if ident not in declared:
            rep.fail(f"[ref-manifest] {ident}: SKILL.md 引用 {len(actual)} 个文件但清单未登记——清单漏项")
            continue
        for ref in sorted(want - actual):
            rep.fail(f"[ref-manifest] {ident}: SKILL.md 未引用清单要求的 {ref}——该引用却没引用")
        for ref in sorted(actual - want):
            rep.fail(f"[ref-manifest] {ident}: SKILL.md 引用了清单外的 {ref}——清单需同步")

    for ref in sorted(set().union(*declared.values()) if declared else set()):
        if not os.path.exists(os.path.join(ROOT, ref)):
            rep.fail(f"[ref-manifest] 清单列出但文件不存在: {ref}")

    on_disk = set()
    for bucket, name, _ in skills:
        base = os.path.join(ROOT, "skills", bucket, name, "references")
        for dirpath, _, files in os.walk(base):
            for fn in files:
                if fn.startswith("."):
                    continue
                if os.path.splitext(fn)[1].lstrip(".") not in REF_INVENTORY_EXTS:
                    continue
                on_disk.add(os.path.relpath(os.path.join(dirpath, fn), ROOT))
    for ref in sorted(on_disk - inventory):
        rep.fail(f"[ref-manifest] references 文件未登记: {ref}——存在但清单没列")
    for ref in sorted(inventory - on_disk):
        rep.fail(f"[ref-manifest] 清单登记的 references 文件不存在: {ref}")

    if len(rep.fails) == before:
        rep.ok(f"ref-manifest 一致（{len(declared)} 技能、{len(inventory)} 个 references 文件）")


def check_stom(rep, bucket, name, body):
    """STOM 三纯净 + 体量上限：平台可移植性 + 跨环境可读性。"""
    ident = f"{bucket}/{name}"
    text = body or ""
    if SLASH_CMD_RE.search("\n" + text):
        rep.warn(f"[stom] {ident}: 疑似平台斜杠命令（/xxx）——纯 skill 库应写能力描述而非平台触发符")
    hits = ABS_PATH_RE.findall(text)
    if hits:
        rep.warn(f"[stom] {ident}: 含绝对路径 {sorted(set(hits))[:3]}——改用仓库相对路径")
    if TOOL_NAME_RE.search(text):
        rep.warn(f"[stom] {ident}: 以具体工具名指代操作——改用能力描述（'修改文件'而非'Edit 工具'）")
    if len(text) > BODY_MAX:
        rep.warn(f"[stom] {ident}: 正文 {len(text)} 字符超过 dj-meta 硬上限 {BODY_MAX} 字符——把深度内容外溢到 references/")
    rep.ok(f"stom {ident}")


def trigger_tokens(desc):
    m = TRIGGER_RE.search(desc or "")
    if not m:
        return []
    return [t for t in re.split(r"[、，,；;/\s]+", m.group(1)) if t]


def check_jaccard(rep, descs):
    """两两技能触发词 Jaccard >= 0.5 报 FAIL（防两技能抢同一触发面）。"""
    keys = sorted(descs)
    reported = 0
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            ta, tb = trigger_tokens(descs[a]), trigger_tokens(descs[b])
            if not ta or not tb:
                continue
            inter = len(set(ta) & set(tb))
            union = len(set(ta) | set(tb))
            j = inter / union if union else 0.0
            if j >= 0.5:
                rep.fail(f"[jaccard] {a} vs {b}: 触发词重叠度 {j:.2f} >= 0.5（{sorted(set(ta) & set(tb))}）")
                reported += 1
    if not reported:
        rep.ok("jaccard 全库无高重叠技能对")


def check_antipatterns(rep):
    p = os.path.join(ROOT, "skills", "engineering", "dj-meta", "references", "anti-patterns.md")
    if not os.path.exists(p):
        rep.fail("[anti-patterns] 文件不存在——承重文档丢失，门禁拒绝放行")
        return
    rows = re.findall(r"^\|\s*(\d+)\s*\|\s*\*{2}(.+?)\*{2}\s*\|", open(p, encoding="utf-8").read(), re.M)
    nums = [int(n) for n, _ in rows]
    names = [nm for _, nm in rows]
    if not nums:
        # 门禁自愈语义（DJ-004）：解析器抓不到东西 ≠ 没有问题
        rep.fail("[anti-patterns] 解析到 0 条目——表格格式漂移导致检查器失明，strict 下必须阻断")
        return
    if nums != list(range(1, len(nums) + 1)):
        rep.fail(f"[anti-patterns] 编号不连续: {nums}")
    else:
        rep.ok(f"anti-patterns 编号连续 1-{len(nums)}")
    dup = {n for n in names if names.count(n) > 1}
    if dup:
        rep.fail(f"[anti-patterns] 条目重名: {sorted(dup)}")
    banned = re.compile(r"DiJiang|Forgejo|pentest")
    for nm in names:
        if banned.search(nm):
            rep.fail(f"[anti-patterns] 条目含项目专名: {nm}")


def check_canary(rep):
    for phrase, files in CANARY.items():
        for fn in files:
            p = os.path.join(ROOT, fn)
            if not os.path.exists(p):
                # 门禁自愈语义（DJ-004）：入口文档丢失必须 FAIL，不能静默跳过
                rep.fail(f"[canary] {fn} 不存在——承重文档丢失，无法核实短语 '{phrase}'")
                continue
            if phrase not in open(p, encoding="utf-8").read():
                rep.fail(f"[canary] 承重短语丢失: '{phrase}' 不在 {fn} —— 核心纪律措辞被改动，检查是否需要同步两处")
    rep.ok("canary 承重短语")


def _iter_docs():
    for fn in ("AGENTS.md", "README.md", "CONTEXT.md", "SCOPE.md"):
        p = os.path.join(ROOT, fn)
        if os.path.isfile(p):
            yield p
    for dirpath, _dirs, files in os.walk(os.path.join(ROOT, "docs")):
        for f in files:
            if f.endswith(".md"):
                yield os.path.join(dirpath, f)


def check_docs_freshness(rep):
    """docs 防腐：历史变迁词（历史进 CHANGELOG，正文写当前事实）+ 单文档限长。"""
    rot_hits = 0
    for p in _iter_docs():
        rel = os.path.relpath(p, ROOT)
        with open(p, encoding="utf-8") as f:
            text = f.read()
        if os.sep + "adr" + os.sep in p:
            # ADR 是决策历史记录，变迁词是其正当用法，只查限长
            words = set()
        else:
            words = {w for w in ROT_WORDS_RE.findall(text)}
        if words:
            rot_hits += 1
            rep.warn(f"[docs-fresh] {rel}: 含历史变迁词 {sorted(words)}——历史应进 CHANGELOG，正文只写当前事实")
        if len(text) > DOC_MAX:
            rep.warn(f"[docs-fresh] {rel}: {len(text)} 字超过 {DOC_MAX} 参考上限——考虑拆分或外溢 references/")
    if rot_hits == 0:
        rep.ok("docs 无历史变迁词")


def check_ttl(rep):
    """TTL 复核挂载：review_before 过期报 WARN；缺失统计（存量逐步补齐，不强制）。"""
    today = date.today()
    missing, expired = [], []
    for d in TTL_DIRS:
        # 支持通配目录（如 skills/engineering/*/references），glob 展开后逐个扫描
        bases = glob.glob(os.path.join(ROOT, d)) if "*" in d else [os.path.join(ROOT, d)]
        for base in bases:
            if not os.path.isdir(base):
                continue
            for fn in sorted(os.listdir(base)):
                if not fn.endswith(".md"):
                    continue
                p = os.path.join(base, fn)
                text = open(p, encoding="utf-8").read()
                props, _ = parse_frontmatter(text) if text.startswith("---") else ({}, None)
                rb = (props or {}).get("review_before", "")
                rel = os.path.relpath(p, ROOT)
                if not rb:
                    missing.append(rel)
                    continue
                try:
                    if date.fromisoformat(rb.strip()) < today:
                        expired.append(rel)
                        rep.warn(f"[ttl] {rel}: review_before={rb} 已过期——复核后四选一留痕（顺延/修订/归档/废止）")
                except ValueError:
                    rep.warn(f"[ttl] {rel}: review_before={rb!r} 非 ISO 日期")
    if expired or missing:
        rep.ok(f"ttl 扫描完成：过期 {len(expired)}，缺 review_before {len(missing)}（存量补齐项，不阻塞）")
    else:
        rep.ok("ttl 全部在册且未过期")




# ---------- 尾部指针与索引覆盖守卫（DJ-016, fusion-chain T6） ----------
# 主流程清单：技能 -> [(指向技能, 边类型)]；model 边写「完成后调用」，user 边写「建议下一步调用」。
TAIL_POINTERS = {
    "dj-grill": [("dj-output", "user")],
    "dj-output": [("dj-split", "user")],
    "dj-split": [("dj-implement", "user")],
    "dj-implement": [("dj-check", "model")],
    "dj-check": [("dijiang-finish-work", "user")],
    "dijiang-finish-work": [("dj-evolve", "user")],
    "dj-wayfinder": [("dj-output", "user")],
    "dj-hunt": [("dj-check", "model")],
    "dj-research": [("dj-grill", "user")],
    "dj-questionnaire": [("dj-grill", "user")],
}

# 指针措辞标记（存在即认可文中已给推荐，不必逐字匹配——文案措辞留给技能作者）
POINTER_HINT = ("建议下一步", "完成后调用", "建议加载", "建议开启")

def check_tail_pointers(rep, skills):
    """尾部指针守卫：清单技能必含下一步指向；指向不存在技能报 FAIL。"""
    all_names = {name for _, name, _ in skills}
    for src, edges in TAIL_POINTERS.items():
        if src not in all_names:
            rep.fail(f"[tail-ptr] 主流程清单含不存在的技能: {src}——清单与 skills/ 漂移")
            continue
        path = None
        for _, name, p in skills:
            if name == src:
                path = p
                break
        text = open(path, encoding="utf-8").read()
        for dst, edge in edges:
            if dst not in all_names:
                rep.fail(f"[tail-ptr] {src} 的指针指向不存在技能: {dst}")
                continue
            # 措辞两型：指向 user-invoked 用「建议」句式；model-invoked 用「完成后调用」
            if dst not in text:
                rep.fail(f"[tail-ptr] {src} 未含指向 {dst} 的下一步推荐——主流程接力断链")
            elif edge == "user" and not any(h in text for h in POINTER_HINT):
                rep.fail(f"[tail-ptr] {src} 指向 user-invoked {dst} 但缺「建议」句式（文字点火而非自动调用）")
    rep.ok(f"tail pointers {len(TAIL_POINTERS)} 项")


# ---------- 技能索引单源（skill-index / skill-counts / version） ----------
# AGENTS.md 的技能表由 skills/*/*/SKILL.md frontmatter 机械渲染，禁止手改；
# 仓库内不再允许手写技能数，任何 `N skills` / `N 个技能` 声明都会被 skill-counts 拦下。
SKILL_INDEX_FILE = "AGENTS.md"
SKILL_INDEX_BEGIN = "<!-- SKILL-INDEX:BEGIN -->"
SKILL_INDEX_END = "<!-- SKILL-INDEX:END -->"
SKILL_LABEL_MAX = 18
COUNT_CLAIM_RE = re.compile(
    r"\d+\s*(?:个\s*)?(?:engineering\s+|productivity\s+)?skills?\b|\d+\s*个\s*(?:工程\s*)?技能"
)
VERSION_DOC = "docs/references/version-management.md"
VERSION_RE = re.compile(r"^##\s*\[(\d+\.\d+\.\d+)\]", re.M)

def skill_label(desc):
    """从 description 取「触发/用途」短标签：去触发词与 Not for 段，取首句首个分句，超长截断。"""
    text = desc or ""
    for marker in ("触发词：", "触发词:", "Not for：", "Not for:"):
        idx = text.find(marker)
        if idx >= 0:
            text = text[:idx]
    first = re.sub(r"\s+", " ", text.strip()).split("。")[0].strip()
    for sep in ("：", "；", "，"):
        head = first.split(sep)[0].strip()
        if len(head) >= 4:
            first = head
            break
    if len(first) > SKILL_LABEL_MAX:
        first = first[:SKILL_LABEL_MAX].rstrip() + "…"
    return first or "-"

def render_skill_index(skills):
    """渲染 AGENTS.md 的技能表块：按 bucket 分组、组内按技能名排序，全部来自 frontmatter。"""
    rows = {}
    for bucket, name, path in skills:
        props, _ = parse_frontmatter(open(path, encoding="utf-8").read())
        props = props or {}
        mode = "user" if str(props.get("disable-model-invocation", "")).lower() == "true" else "model"
        label = skill_label(props.get("description", ""))
        rows.setdefault(bucket, []).append((props.get("name") or name, mode, label))
    lines = [SKILL_INDEX_BEGIN, "", "| Skill | 调用模式 | 触发 / 用途 |", "|-------|---------|-------------|"]
    for bucket in sorted(rows):
        for name, mode, label in sorted(rows[bucket]):
            lines.append(f"| `{name}` | {mode} | {label} |")
    lines += ["", SKILL_INDEX_END]
    return "\n".join(lines)

def replace_skill_index(text, block):
    """把 text 中的生成块替换为 block；缺标记时返回 None。"""
    start = text.find(SKILL_INDEX_BEGIN)
    end = text.find(SKILL_INDEX_END)
    if start < 0 or end < start:
        return None
    return text[:start] + block + text[end + len(SKILL_INDEX_END):]

def check_skill_index(rep, skills):
    """索引单源守卫：生成块必须存在、与 frontmatter 重算一致、且每技能恰好一行。"""
    p = os.path.join(ROOT, SKILL_INDEX_FILE)
    if not os.path.isfile(p):
        rep.fail(f"[skill-index] {SKILL_INDEX_FILE} 丢失——索引载体不存在")
        return
    text = open(p, encoding="utf-8").read()
    block = render_skill_index(skills)
    current = replace_skill_index(text, block)
    if current is None:
        rep.fail(f"[skill-index] {SKILL_INDEX_FILE} 缺 SKILL-INDEX 生成块标记——索引退化回手写")
        return
    if current != text:
        rep.fail(f"[skill-index] {SKILL_INDEX_FILE} 技能表与 skills/*/*/SKILL.md 不一致——运行 python3 scripts/gen_skill_index.py --write")
        return
    names = re.findall(r"^\| `([^`]+)` \|", block, re.M)
    expected = {parse_frontmatter(open(path, encoding="utf-8").read())[0].get("name") or name
                for _, name, path in skills}
    if len(names) != len(expected):
        rep.fail(f"[skill-index] 技能表 {len(names)} 行 != 实际 {len(expected)} 个技能——有重复或缺失行")
    elif set(names) != expected:
        rep.fail(f"[skill-index] 技能表与实际技能集合不一致：缺 {sorted(expected - set(names))} 多 {sorted(set(names) - expected)}")
    else:
        rep.ok(f"skill-index 一致（{len(names)} 个技能，每技能一行）")

def check_skill_counts(rep):
    """计数声明守卫：生成块之外不允许出现手写技能数（历史实测值与正文数字都会漂移）。"""
    hits = []
    for p in _iter_docs():
        rel = os.path.relpath(p, ROOT)
        if rel == "CHANGELOG.md" or rel.startswith(os.path.join("docs", "adr") + os.sep):
            continue
        text = open(p, encoding="utf-8").read()
        if rel == SKILL_INDEX_FILE:
            text = replace_skill_index(text, "") or text
        for lineno, line in enumerate(text.splitlines(), 1):
            m = COUNT_CLAIM_RE.search(line)
            if m:
                hits.append(f"{rel}:{lineno} '{m.group(0)}'")
    if hits:
        rep.fail("[skill-counts] 手写技能数会漂移，改为交给生成块或删掉数字: " + "; ".join(hits))
    else:
        rep.ok("skill-counts 无手写技能数")

def check_version_consistency(rep):
    """版本一致性守卫：version-management.md 的「当前版本」必须等于 CHANGELOG 最新版本标题。"""
    changelog = os.path.join(ROOT, "CHANGELOG.md")
    if not os.path.isfile(changelog):
        rep.fail("[version] CHANGELOG.md 丢失——版本权威面不存在")
        return
    versions = VERSION_RE.findall(open(changelog, encoding="utf-8").read())
    if not versions:
        rep.fail("[version] CHANGELOG.md 无 `## [X.Y.Z]` 版本标题——无法确定当前版本")
        return
    current = versions[0]
    doc = os.path.join(ROOT, VERSION_DOC)
    if not os.path.isfile(doc):
        rep.fail(f"[version] {VERSION_DOC} 丢失")
        return
    m = re.search(r"当前版本[：:]\s*`?(\d+\.\d+\.\d+)`?", open(doc, encoding="utf-8").read())
    if not m:
        rep.fail(f"[version] {VERSION_DOC} 缺「当前版本：X.Y.Z」声明——无法机械校验")
    elif m.group(1) != current:
        rep.fail(f"[version] {VERSION_DOC} 当前版本 {m.group(1)} 与 CHANGELOG 最新 {current} 不一致——bump 时漏同步")
    else:
        rep.ok(f"version 一致性：{current}")

# 索引载体文件（相对仓库根）；索引覆盖守卫用
INDEX_FILES = {
    "agents": "AGENTS.md",
    "ask": [
        "skills/engineering/dj-ask/SKILL.md",
        "skills/engineering/dj-ask/references/routing-table.md",
    ],
}

def check_index_coverage(rep, skills):
    """索引覆盖守卫：每技能至少一层索引有场景行——防孤儿技能只靠单点索引养着。"""
    texts = {}
    for layer, targets in INDEX_FILES.items():
        targets_list = [targets] if isinstance(targets, str) else targets
        for rel in targets_list:
            p = os.path.join(ROOT, rel)
            if not os.path.exists(p):
                rep.fail(f"[index-cov] 索引载体丢失: {rel}——索引层残缺")
                continue
            texts.setdefault(layer, []).append(open(p, encoding="utf-8").read())
    orphans = []
    for _, name, _ in skills:
        hits = any(re.search(r"\b" + re.escape(name) + r"\b", t) for layer in texts for t in texts[layer])
        if not hits:
            orphans.append(name)
    if orphans:
        rep.fail(f"[index-cov] 零索引覆盖孤儿: {orphans}——至少一层索引须有场景行")
    else:
        rep.ok(f"index coverage {len(skills)}/{len(skills)}")


# ---------- 幽灵脚本守卫（phantom-scripts，2026-11 全库审计批） ----------
# 提取 skills/、docs/ 与根部三文档中反引号包裹的仓库相对脚本引用（scripts/xxx.sh 等），
# 核对文件存在性——防「教 agent 跑不存在的命令」类迁移残留（例：dj-channel CLI、
# audit-inventory.sh 缺失）。占位符（含 <>）与 .dijiang/ 惰性路径天然不匹配。
SCRIPT_REF_RE = re.compile(r"`(scripts/[A-Za-z0-9_./-]+\.[A-Za-z0-9]+)`")


def _skill_dir_of(md_path):
    """md 若位于 skills/<bucket>/<name>/ 下，返回该技能目录；否则 None（如 docs/ 或根部文档）。"""
    rel = os.path.relpath(md_path, ROOT)
    parts = rel.split(os.sep)
    if len(parts) >= 4 and parts[0] == "skills":
        return os.path.join(ROOT, *parts[:3])
    return None


def check_phantom_scripts(rep):
    """幽灵脚本守卫：引用的脚本必须存在——技能内文档先解析到技能目录 scripts/，再回退仓库根。

    解析顺序（F2.5 脚本资产吸收约定）：技能内 scripts/ 随 rsync 整目录投放 live，
    技能文档里的 `scripts/xxx.py` 相对本技能目录；仓库级根 scripts/ 只服务根部文档。
    """
    targets = []
    for d in ("skills", "docs"):
        base = os.path.join(ROOT, d)
        if not os.path.isdir(base):
            continue
        for dirpath, _, files in os.walk(base):
            targets.extend(os.path.join(dirpath, fn) for fn in files if fn.endswith(".md"))
    for fn in ("AGENTS.md", "README.md", "CONTEXT.md"):
        p = os.path.join(ROOT, fn)
        if os.path.exists(p):
            targets.append(p)
    ghosts = []
    for p in targets:
        rel = os.path.relpath(p, ROOT)
        try:
            text = open(p, encoding="utf-8").read()
        except OSError as e:
            rep.fail(f"[phantom-script] 读取失败 {rel}: {e}")
            continue
        skill_dir = _skill_dir_of(p)
        for m in SCRIPT_REF_RE.finditer(text):
            ref = m.group(1)
            frag = ref.split("/")
            resolved = None
            if skill_dir is not None:
                cand = os.path.join(skill_dir, *frag)
                if os.path.exists(cand):
                    resolved = cand
            if resolved is None and os.path.exists(os.path.join(ROOT, *frag)):
                resolved = os.path.join(ROOT, *frag)
            if resolved is None:
                ghosts.append(f"{rel} → {ref}")
    if ghosts:
        for g in ghosts:
            rep.fail(f"[phantom-script] 幽灵脚本引用: {g}——技能目录与仓库根均不存在（迁移残留或笔误）")
    else:
        rep.ok(f"phantom scripts：{len(targets)} 文件扫描零幽灵")


def check_skill_size(rep, skills, bodies):
    """SKILL.md 体量红线：正文字符（剥 frontmatter）超 BODY_MAX（存量债务如实暴露，聚合为一条 WARN）。

    body 由 main() 复用 check_frontmatter 的返回值，单位与 check_stom 同一口径（正文字符），
    不再二次读文件、不再把整文件字节数当正文。
    """
    over = []
    for bucket, name, path in skills:
        body = bodies.get(path)
        if body is None:
            rep.fail(f"[size] 正文缺失 {bucket}/{name}——frontmatter 解析失败，无法核实体量")
            continue
        n = len(body)
        if n > BODY_MAX:
            over.append((f"{bucket}/{name}", n))
    if over:
        listing = "、".join(f"{n}({c})" for n, c in sorted(over, key=lambda x: -x[1]))
        rep.warn(f"[size] SKILL.md 正文超 {BODY_MAX} 字符红线 {len(over)} 个：{listing}")
    else:
        rep.ok(f"SKILL.md 正文体量：全部 ≤{BODY_MAX} 字符")


def check_orphan_assets(rep, skills):
    """孤儿资产：技能内 references/ 与 scripts/ 文件未被任何 Markdown 按文件名引用。

    豁免：README.md（目录索引）、隐藏文件。只做 WARN——引用也可能是目录级指针，
    文件名检索不到不等于死资产，交人工判定。
    """
    md_texts = {}
    for d in ("skills", "docs"):
        base = os.path.join(ROOT, d)
        if not os.path.isdir(base):
            continue
        for dirpath, _, files in os.walk(base):
            for fn in files:
                if fn.endswith(".md"):
                    p = os.path.join(dirpath, fn)
                    try:
                        md_texts[p] = open(p, encoding="utf-8").read()
                    except OSError:
                        pass
    for fn in ("AGENTS.md", "README.md", "CONTEXT.md"):  # CHANGELOG 是历史日志，提及≠活引用
        p = os.path.join(ROOT, fn)
        if os.path.exists(p):
            try:
                md_texts[p] = open(p, encoding="utf-8").read()
            except OSError:
                pass

    orphans = []
    checked = 0
    for bucket, name, _path in skills:
        skill_dir = os.path.join(ROOT, "skills", bucket, name)
        for sub in ("references", "scripts"):
            base = os.path.join(skill_dir, sub)
            if not os.path.isdir(base):
                continue
            for dirpath, _, files in os.walk(base):
                for fn in files:
                    if fn.startswith(".") or fn == "README.md":
                        continue
                    checked += 1
                    if not any(fn in text for t_path, text in md_texts.items()
                               if os.path.abspath(t_path) != os.path.abspath(os.path.join(dirpath, fn))):
                        orphans.append(f"{bucket}/{name}/{sub}/{fn}")
    if orphans:
        for o in orphans:
            rep.warn(f"[orphan-asset] {o} 未被任何 Markdown 按文件名引用（死资产或目录级指针，人工判定）")
    else:
        rep.ok(f"orphan assets：{checked} 个技能内资产全部有引用")


def check_replica_consistency(rep):
    """两份副本防漂移：本脚本若位于技能目录（非仓库根 scripts/），必须与仓库根权威副本逐字节一致。"""
    here = os.path.abspath(__file__)
    root_scripts = os.path.join(ROOT, "scripts", "verify_skills.py")
    if os.path.abspath(here) == os.path.abspath(root_scripts):
        return  # 权威副本在仓库根，天然一致
    if not os.path.exists(root_scripts):
        rep.fail("[replica] 找不到仓库根权威副本 scripts/verify_skills.py——本副本漂移无参照")
        return
    with open(here, "rb") as f1, open(root_scripts, "rb") as f2:
        if f1.read() != f2.read():
            rep.fail("[replica] 技能目录副本与仓库根 scripts/verify_skills.py 不一致——改任一份前必须先同步另一份（防漂移）")
        else:
            rep.ok("replica 一致性：技能目录副本与仓库根权威逐字节一致")


# ---------- 基线数字上下文守卫（baseline-head） ----------
# PASS/WARN 随 commit 变化，孤立数字无法复现；引用基线时必须同行给出 SHA 或 HEAD。
BASELINE_RE = re.compile(r"PASS\s*\d+\s*[|/]\s*WARN\s*\d+(?:\s*[|/]\s*FAIL\s*\d+)?")
SHA_RE = re.compile(r"(?<![0-9a-fA-F_])[0-9a-fA-F]{7,40}(?![0-9A-Za-z_])")
HEAD_RE = re.compile(r"(?<![0-9A-Za-z_])HEAD(?![0-9A-Za-z_])")
BASELINE_SKIP = ("CHANGELOG.md", ".temp/", "referens/")


def _iter_tracked_md():
    """受跟踪的 *.md；非 git 环境（突变夹具）回退为目录遍历。"""
    try:
        out = subprocess.run(
            ["git", "-C", ROOT, "ls-files", "-z", "*.md"],
            capture_output=True, check=True,
        ).stdout
    except (OSError, subprocess.SubprocessError):
        out = b""
    rels = [r for r in out.decode("utf-8", "replace").split("\0") if r]
    if rels:
        return [os.path.join(ROOT, r) for r in rels]
    found = []
    for dirpath, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", ".temp", "referens", "__pycache__")]
        found.extend(os.path.join(dirpath, f) for f in files if f.endswith(".md"))
    return found


def check_baseline_head(rep):
    """基线数字上下文：`PASS n | WARN n | FAIL n` 必须同行带 7-40 位 SHA 或 HEAD。

    全角数字/竖线经 NFKC 归一后再匹配；计数本身从候选文本中剥离，避免把长数字误判成 SHA。
    历史日志（CHANGELOG）与外部参考（.temp/、referens/）不在受检范围。
    """
    bad = 0
    for p in _iter_tracked_md():
        rel = os.path.relpath(p, ROOT)
        if any(rel == skip or rel.startswith(skip) for skip in BASELINE_SKIP):
            continue
        try:
            text = open(p, encoding="utf-8").read()
        except OSError as e:
            rep.fail(f"[baseline-head] 读取失败 {rel}: {e}")
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            norm = unicodedata.normalize("NFKC", line)
            m = BASELINE_RE.search(norm)
            if not m:
                continue
            rest = norm[:m.start()] + norm[m.end():]
            if SHA_RE.search(rest) or HEAD_RE.search(rest):
                continue
            bad += 1
            rep.fail(
                f"[baseline-head] {rel}:{lineno}: 基线数字 '{m.group(0).strip()}' 缺可复核上下文"
                f"——同行补 HEAD <sha>（7-40 位十六进制）或日期"
            )
    if not bad:
        rep.ok("baseline-head 基线数字均带 SHA/HEAD")


def main():
    global ROOT
    argv = sys.argv
    strict = "--strict" in argv
    if "--root" in argv:
        idx = argv.index("--root")
        if idx + 1 < len(argv):
            ROOT = os.path.abspath(argv[idx + 1])
    rep = Report()
    skills = discover()
    if not skills:
        print("FATAL: 未发现任何 SKILL.md")
        return 2
    rep.ok(f"发现 {len(skills)} 个技能（glob 自动发现）")

    descs = {}
    bodies = {}
    for bucket, name, path in skills:
        props, body = check_frontmatter(rep, bucket, name, path)
        bodies[path] = body
        desc = check_description(rep, bucket, name, props)
        check_refs(rep, bucket, name, path)
        check_stom(rep, bucket, name, body)
        descs[f"{bucket}/{name}"] = desc
    check_jaccard(rep, descs)
    check_antipatterns(rep)
    check_canary(rep)
    check_docs_freshness(rep)
    check_ttl(rep)
    check_tail_pointers(rep, skills)
    check_index_coverage(rep, skills)
    check_skill_index(rep, skills)
    check_skill_counts(rep)
    check_version_consistency(rep)
    check_phantom_scripts(rep)
    check_skill_size(rep, skills, bodies)
    check_ref_manifest(rep, skills)
    check_orphan_assets(rep, skills)
    check_replica_consistency(rep)
    check_baseline_head(rep)

    print(f"PASS {len(rep.passes)}  |  WARN {len(rep.warns)}  |  FAIL {len(rep.fails)}")
    for w in rep.warns:
        print("WARN ", w)
    for f in rep.fails:
        print("FAIL ", f)
    if not rep.warns and not rep.fails:
        print("ALL CLEAN")
    if strict and rep.fails:
        print("\n--strict 模式：FAIL 阻断（exit 1）")
        return 1
    if strict and rep.warns:
        print("\n--strict 模式：WARN 不阻断，但请清理存量")
    return 0


if __name__ == "__main__":
    sys.exit(main())