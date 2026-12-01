#!/usr/bin/env python3
"""dj-research 验收度量：从 research/score.tsv 计算覆盖度分数。

用法：python3 scripts/measure_research.py <research_dir>

score.tsv 表头：qid / answered / sources / primary / contradict
输出 `METRIC=<0..1>`，明细写 stderr。
"""

import os
import sys

COLUMNS = ("qid", "answered", "sources", "primary", "contradict")
# 权重设计的一条硬要求：只能靠 answered 拿不到及格分。
# 单来源、无反证检索的调研上限是 0.2，必须补出支持证据才动得起来。
WEIGHTS = {"answered": 0.2, "supported": 0.35, "primary": 0.25, "counter": 0.2}


def read_rows(path):
    with open(path, encoding="utf-8") as handle:
        lines = [line.rstrip("\n") for line in handle if line.strip()]
    if not lines:
        return []
    header = [cell.strip() for cell in lines[0].split("\t")]
    missing = [name for name in COLUMNS if name not in header]
    if missing:
        raise SystemExit(f"score.tsv 缺列：{','.join(missing)}")
    index = {name: header.index(name) for name in COLUMNS}
    rows = []
    for line in lines[1:]:
        cells = line.split("\t")
        rows.append({name: (cells[i].strip() if i < len(cells) else "") for name, i in index.items()})
    return rows


def as_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def score(rows):
    if not rows:
        return 0.0, {"answered": 0.0, "supported": 0.0, "primary": 0.0, "counter": 0.0}
    total = len(rows)

    def answered(row):
        return row["answered"].lower() in ("yes", "partial")

    def supported(row):
        return answered(row) and as_int(row["sources"]) >= 2

    def primary(row):
        return as_int(row["sources"]) >= 2 and as_int(row["primary"]) >= 1

    parts = {
        "answered": sum(1 for row in rows if answered(row)) / total,
        "supported": sum(1 for row in rows if supported(row)) / total,
        "primary": sum(1 for row in rows if primary(row)) / total,
        "counter": sum(1 for row in rows if row["contradict"]) / total,
    }
    return sum(WEIGHTS[name] * value for name, value in parts.items()), parts


def main(argv):
    research_dir = argv[1] if len(argv) > 1 else ".dijiang/tasks/current/research"
    path = os.path.join(research_dir, "score.tsv")
    if not os.path.exists(path):
        print(f"缺少 {path}，无法度量", file=sys.stderr)
        print("METRIC=0.0000")
        return 0
    rows = read_rows(path)
    metric, parts = score(rows)
    for name, value in parts.items():
        print(f"{name}={value:.4f}", file=sys.stderr)
    print(f"rows={len(rows)}", file=sys.stderr)
    print(f"METRIC={metric:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
