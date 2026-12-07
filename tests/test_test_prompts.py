#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test-prompts.json 消费者：把各技能自带的自测 prompt 集接进 pytest。

每个技能目录下的 test-prompts.json 是该技能的触发/行为样本集。此前无人读取，
文件可以静默腐烂；这里把结构契约与技能名引用变成被执行的断言。

校验三类事实：
  1. JSON 结构合法：顶层数组、非空、元素为对象。
  2. 必填字段齐全：id/split/source/prompt/checks 及其类型与取值域。
  3. prompt 指向的技能名在 skills/ 下存在：`dj-*` 与登记过的简写别名。

运行：python3 -m pytest tests -q
"""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
PROMPT_FILES = sorted(SKILLS.glob("*/*/test-prompts.json"))

REQUIRED_FIELDS = ("id", "split", "source", "prompt", "checks")
SPLITS = {"dev", "holdout"}
SOURCES = {"real", "user"}
ID_PATTERN = re.compile(r"^(dev|holdout)-\d+$")

# prompt 里出现的技能简写 → 实际技能目录名
SKILL_ALIASES = {"finish-work": "dijiang-finish-work"}

# 形如技能名但实际是夹具路径或配置值的词元，不做技能解析
NON_SKILL_TOKENS = {"darwin-fixture", "order-export", "grill-me"}

TOKEN_PATTERN = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+")


def discovered_skills():
    return {path.parent.name for path in SKILLS.glob("*/*/SKILL.md")}


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def test_prompt_files_are_discovered():
    """19 个 test-prompts.json 必须全部被本文件收进来，不能有落单文件。"""
    on_disk = sorted(SKILLS.glob("*/*/test-prompts.json"))
    assert on_disk, "skills/ 下找不到任何 test-prompts.json"
    assert PROMPT_FILES == on_disk
    assert len(PROMPT_FILES) >= 19, f"test-prompts.json 少于预期：{len(PROMPT_FILES)}"


@pytest.mark.parametrize("path", PROMPT_FILES, ids=lambda p: p.parent.name)
def test_structure_is_valid(path):
    """顶层为数组，每个元素必填字段齐全、类型与取值域正确、id 唯一且与 split 一致。"""
    data = load(path)
    assert isinstance(data, list), f"{path}: 顶层必须是数组"
    assert data, f"{path}: 不能为空数组"

    seen = set()
    for index, item in enumerate(data):
        where = f"{path}: 第 {index} 项"
        assert isinstance(item, dict), f"{where} 必须是对象"
        missing = [f for f in REQUIRED_FIELDS if f not in item]
        assert not missing, f"{where} 缺必填字段 {missing}"

        assert isinstance(item["id"], str) and ID_PATTERN.match(item["id"]), f"{where} id 格式非法：{item['id']!r}"
        assert item["id"] not in seen, f"{where} id 重复：{item['id']}"
        seen.add(item["id"])

        assert item["split"] in SPLITS, f"{where} split 非法：{item['split']!r}"
        assert item["id"].split("-")[0] == item["split"], f"{where} id 前缀与 split 不一致"
        assert item["source"] in SOURCES, f"{where} source 非法：{item['source']!r}"

        assert isinstance(item["prompt"], str) and item["prompt"].strip(), f"{where} prompt 为空"
        assert isinstance(item["checks"], list) and item["checks"], f"{where} checks 必须是非空数组"
        for check in item["checks"]:
            assert isinstance(check, str) and check.strip(), f"{where} checks 含空项"


@pytest.mark.parametrize("path", PROMPT_FILES, ids=lambda p: p.parent.name)
def test_prompt_skill_references_exist(path):
    """prompt 里点名的技能必须真实存在，避免样本指向已删除或改名的技能。"""
    known = discovered_skills()
    own_skill = path.parent.name
    assert own_skill in known, f"{path}: 所属技能 {own_skill} 不在 skills/ 下"

    for item in load(path):
        for token in TOKEN_PATTERN.findall(item["prompt"]):
            if token in NON_SKILL_TOKENS:
                continue
            target = SKILL_ALIASES.get(token, token)
            assert target in known, f"{path}: prompt 引用了不存在的技能 {token!r} → {target!r}"
