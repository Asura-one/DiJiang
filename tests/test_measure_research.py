"""`dj-research` 度量回路的灵敏度证明。

hillclimb 的第一条要求：迭代之前先证明 harness 能分辨好坏。
这里用最小 fixture 把这条要求钉住——如果 `measure_research.py` 对
「只有结论没有来源」和「有多个独立来源且有反证检索」给出同样的分数，
那它就不能用来判断调研质量，整个验收回路是装饰品。
"""

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "engineering" / "dj-research" / "scripts" / "measure_research.py"

HEADER = "qid\tanswered\tsources\tprimary\tcontradict\n"

THIN = HEADER + "q1\tyes\t1\t0\t\n"
PARTIAL = HEADER + "q1\tyes\t2\t1\tnone-found\nq2\tpartial\t1\t0\t\n"
GOOD = (
    HEADER
    + "q1\tyes\t3\t2\tnone-found\n"
    + "q2\tyes\t2\t1\tno-counterexample-in-index\n"
    + "q3\tpartial\t2\t1\tnone-found\n"
)
LIAR = HEADER + "q1\tyes\t0\t0\t\nq2\tyes\t0\t0\t\n"


def run(tmp_path, content):
    research = tmp_path / "research"
    research.mkdir(exist_ok=True)
    (research / "score.tsv").write_text(content, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(research)],
        capture_output=True,
        text=True,
        check=True,
    )
    for line in result.stdout.splitlines():
        if line.startswith("METRIC="):
            return float(line.split("=", 1)[1])
    raise AssertionError(f"没有输出 METRIC，实际输出：{result.stdout!r}")


def test_thin_research_scores_low(tmp_path):
    assert run(tmp_path, THIN) < 0.35, "单来源、无反证检索的调研不该拿到及格分"


def test_partial_beats_thin(tmp_path):
    assert run(tmp_path, PARTIAL) > run(tmp_path, THIN), "补来源与反证检索必须带来分数提升"


def test_good_research_scores_full(tmp_path):
    assert run(tmp_path, GOOD) == pytest.approx(1.0), "全部问题有 ≥2 来源、有反证检索时应满分"


def test_assertions_alone_cannot_pass(tmp_path):
    """只有结论、没有来源的 score.tsv 不得靠 answered=yes 过关。"""
    assert run(tmp_path, LIAR) <= 0.4 + 1e-9, "coverage 权重不得让空口断言通过验收"


def test_missing_score_file_degrades_without_crashing(tmp_path):
    research = tmp_path / "research"
    research.mkdir()
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(research)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, "缺 score.tsv 时应当降级而不是报错退出"
    assert "METRIC=0.0000" in result.stdout


def test_missing_columns_fails_loudly(tmp_path):
    research = tmp_path / "research"
    research.mkdir()
    (research / "score.tsv").write_text("qid\tanswered\nq1\tyes\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(research)],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0, "表头缺列必须报错，不能静默按 0 分处理"
    assert "缺列" in result.stderr
