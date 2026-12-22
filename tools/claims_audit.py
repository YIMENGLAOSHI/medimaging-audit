#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""医学影像公开主张台账审计器 v1.0

对 ledger/claims.csv 逐条做口径完整性审计（预注册判据，见 docs/审计方法.md）：
  1. 关键字段（metric / scope / value）任一缺失 -> 判 E0，不得进入 A/B；
  2. 剂量类主张必须声明对照口径（vs 传统 CT / 等噪声 / 等分辨率 / 其他），
     缺对照口径 -> 记违规「跨口径不可比」，仍可有 E 级但禁止与他人比较；
  3. 证据等级如实登记（NMPA/同行评议=E2，厂商新闻稿/年报=E1，传言/无来源=E0），
     审计器不升级、不降级证据等级，只查完整性；
  4. 统一基准缺失类条目（benchmark_missing）允许 value 为空，但必须登记缺口结论。

零依赖（Python 3.8+ 标准库）。"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys

EVIDENCE_RANK = {"E0": 0, "E1": 1, "E2": 2, "E3": 3, "E4": 4}
DOSE_METRIC_KEYWORDS = ("剂量", "dose", "辐射")
REQUIRED_FIELDS = ("metric", "scope", "value")


def audit_row(row):
    """审计单条主张，返回 dict（grade/violations/notes）。"""
    violations, notes = [], []
    row = {k: (v.strip() if isinstance(v, str) else v) for k, v in row.items()}

    evidence = row.get("evidence", "E0").upper()
    if evidence not in EVIDENCE_RANK:
        evidence = "E0"
        violations.append(f"证据等级「{row.get('evidence','')}」非法 -> 重记 E0")

    claim_type = row.get("claim_type", "claim")   # claim | benchmark_missing
    metric = row.get("metric", "")
    scope = row.get("scope", "")
    value = row.get("value", "")

    if claim_type == "benchmark_missing":
        # 统一基准缺失类：允许 value 空，但必须有 gap 结论
        if not value:
            notes.append("统一基准缺失条目：value 为空是结论（基准不存在），不是数据缺失")
        grade = evidence
    else:
        missing = [f for f in REQUIRED_FIELDS if not row.get(f)]
        if missing:
            violations.append("关键字段缺失：" + "、".join(missing) + " -> 判 E0，不得进入分级")
            grade = "E0"
        else:
            grade = evidence

    # 剂量类主张必须有对照口径
    if any(k in metric for k in DOSE_METRIC_KEYWORDS):
        if not row.get("dose_reference"):
            violations.append("剂量类主张缺对照口径（vs 传统 CT / 等噪声 / 等分辨率）-> 跨口径不可比")

    return {
        "id": row.get("id", "?"),
        "vendor": row.get("vendor", "?"),
        "claim": row.get("claim", ""),
        "grade": grade,
        "violations": violations,
        "notes": notes,
    }


def audit_file(path):
    with open(path, encoding="utf-8-sig") as f:   # utf-8-sig：兼容 BOM（Windows 写出常见）
        rows = list(csv.DictReader(f))
    results = [audit_row(r) for r in rows]
    counts = {k: 0 for k in EVIDENCE_RANK}
    for r in results:
        counts[r["grade"]] = counts.get(r["grade"], 0) + 1
    violations = [{"id": r["id"], "v": v} for r in results for v in r["violations"]]
    return {"n": len(results), "counts": counts,
            "n_violations": len(violations), "violations": violations,
            "results": results}


def main(argv=None):
    ap = argparse.ArgumentParser(description="医学影像主张台账口径审计")
    ap.add_argument("--claims-file", default=os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ledger", "claims.csv"))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    out = audit_file(args.claims_file)
    if args.json:
        json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        print(f"条目 {out['n']} 条；E 级分布 {out['counts']}；违规 {out['n_violations']} 条")
        for r in out["results"]:
            flag = "  [违规]" if r["violations"] else ""
            print(f"  {r['id']} {r['vendor']}: {r['grade']}{flag}")
            for v in r["violations"]:
                print(f"      - {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
