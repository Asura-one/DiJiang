"""行为契约的结构与落地检查。

`tests/behavior-cases.json` 原本是从 Waza 抄来的样本，仓库里没有任何消费者：
`verify_skills.py` 只检查文件形状，`test_verify_skills.py` 只测校验器本身。
本文件把这份契约接进 pytest，让它从装饰品变成门禁。

它不评判 agent 的行为——那需要真跑一次技能。它检查的是契约**是否可执行**：
每条用例指向的技能存在、提到的兄弟技能存在、证据字段要求检查真实产物、
拒绝段不是接受段的复述。
"""

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CASES_PATH = ROOT / "tests" / "behavior-cases.json"

FIELDS = ("id", "skill", "request", "evidence", "accept", "reject")

SKILL_NAME_RE = re.compile(r"\bdj-[a-z0-9-]+\b|\bdijiang-[a-z0-9-]+\b")

ARTIFACT_RE = re.compile(
    r"`[^`]+`"                      # 反引号里的路径或 token
    r"|/[\w.-]+/"                   # 目录路径
    r"|\b[\w-]+\.(?:json|md|tsv|log|diff|patch|py)\b"  # 具体文件名
    r"|diff|commit|快照|日志|输出"   # 可检查的产物
)

# 行为契约的下限：这轮改造覆盖的高风险技能必须至少有一条用例。
# 数字只能升不能降——删用例必须同时改这里并说明理由。
REQUIRED_SKILLS = frozenset(
    {
        "dj-ask",
        "dj-check",
        "dj-correct",
        "dj-decision",
        "dj-git-guardrails",
        "dj-hunt",
        "dj-implement",
        "dj-memory",
        "dj-regression-guard",
        "dj-research",
        "dj-split",
    }
)
MIN_CASES = 16


def load_cases():
    data = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    assert isinstance(data, dict) and "cases" in data, "顶层结构必须是含 cases 的对象"
    return data["cases"]


def existing_skills():
    return {path.parent.name for path in ROOT.glob("skills/*/*/SKILL.md")}


CASES = load_cases()


def test_case_count_floor():
    assert len(CASES) >= MIN_CASES, f"用例数 {len(CASES)} 低于下限 {MIN_CASES}"


def test_case_ids_unique():
    ids = [case["id"] for case in CASES]
    duplicates = {name for name in ids if ids.count(name) > 1}
    assert not duplicates, f"重复 id：{sorted(duplicates)}"


def test_required_skills_covered():
    covered = {case["skill"] for case in CASES}
    missing = REQUIRED_SKILLS - covered
    assert not missing, f"以下高风险技能没有行为用例：{sorted(missing)}"


@pytest.mark.parametrize("case", CASES, ids=[case["id"] for case in CASES])
def test_case_shape(case):
    assert set(case) == set(FIELDS), f"{case.get('id')} 字段集合应为 {FIELDS}，实际 {sorted(case)}"
    for field in FIELDS:
        assert isinstance(case[field], str) and case[field].strip(), f"{case['id']} 的 {field} 为空"


@pytest.mark.parametrize("case", CASES, ids=[case["id"] for case in CASES])
def test_case_skill_exists(case):
    known = existing_skills()
    assert case["skill"] in known, f"{case['id']} 指向不存在的技能 {case['skill']}"


@pytest.mark.parametrize("case", CASES, ids=[case["id"] for case in CASES])
def test_case_sibling_pointers_resolve(case):
    known = existing_skills()
    text = case["accept"] + case["reject"] + case["evidence"]
    mentioned = set(SKILL_NAME_RE.findall(text)) - {case["skill"]}
    dangling = mentioned - known
    assert not dangling, f"{case['id']} 提到不存在的技能：{sorted(dangling)}"


@pytest.mark.parametrize("case", CASES, ids=[case["id"] for case in CASES])
def test_case_evidence_checks_artifacts(case):
    assert ARTIFACT_RE.search(case["evidence"]), (
        f"{case['id']} 的 evidence 没有指向任何可检查的产物——"
        "「检查是否遵守」这类措辞无法验证，必须写清楚看哪个文件/哪条输出"
    )


@pytest.mark.parametrize("case", CASES, ids=[case["id"] for case in CASES])
def test_case_reject_is_not_restatement(case):
    accept, reject = case["accept"].strip(), case["reject"].strip()
    assert len(reject) >= 20, f"{case['id']} 的 reject 太短，挡不住退化"
    assert reject not in accept and accept not in reject, f"{case['id']} 的 accept/reject 互相包含"
    assert reject not in accept.split("；"), f"{case['id']} 的 reject 只是 accept 的分句"
