#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C-M2 判定脚本：三家设备能谱 CT 非劣判定（外协数据 → 判定回执）。

用法：
    python analyze_medimaging.py --data data_template.csv
    python analyze_medimaging.py            # 无数据 -> EXTERNAL_NOT_RUN

预注册判据（PREREGISTRATION.md，不许事后挪）：
    J1 主判据：国产 vs 进口 Z 分离误差差 <= 5%（绝对差）= 非劣
    J2：每设备三分类正确率 >= 95%
    J3：剂量主张必须带口径（等噪声/等分辨率），缺 -> E0
    J4：样本量不足 -> INSUFFICIENT_DATA
零依赖（Python 3.8+ 标准库）。
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys

J1_MARGIN = 5.0          # 绝对差，百分点
J2_CLASS_ACC_MIN = 0.95
MIN_SAMPLES_PER_VENDOR = 3

DOMESTIC = ("联影", "东软", "united", "neu")
IMPORTED = ("西门子", "GE", "siemens", "ge ")


def _is_domestic(vendor):
    v = vendor.lower()
    return any(k.lower() in v for k in DOMESTIC)


def analyze(rows):
    if not rows:
        return {"status": "EXTERNAL_NOT_RUN", "reason": "无实测数据（数据门未开）"}
    by_vendor = {}
    for r in rows:
        by_vendor.setdefault(r["vendor"], []).append(r)
    small = {v: len(rs) for v, rs in by_vendor.items() if len(rs) < MIN_SAMPLES_PER_VENDOR}
    if small:
        return {"status": "INSUFFICIENT_DATA", "per_vendor_n": {v: len(rs) for v, rs in by_vendor.items()}}

    dom_err, imp_err, class_ok, class_n, dose_missing = [], [], 0, 0, []
    for r in rows:
        try:
            err = float(r["z_rel_err"]) * 100.0
        except (KeyError, ValueError, TypeError):
            return {"status": "INVALID_ROW", "row": r.get("sample_id", "?")}
        if _is_domestic(r["vendor"]):
            dom_err.append(err)
        else:
            imp_err.append(err)
        if r.get("class_pred") and r.get("insert_mat"):
            class_n += 1
            if r["class_pred"] == r["insert_mat"]:
                class_ok += 1
        if r.get("ctdivol_mgy") and not r.get("dose_scope"):
            dose_missing.append(r.get("sample_id", "?"))

    if not dom_err or not imp_err:
        return {"status": "INSUFFICIENT_DATA", "reason": "国产或进口组为空，无法做非劣比较"}
    dom_mean = sum(dom_err) / len(dom_err)
    imp_mean = sum(imp_err) / len(imp_err)
    diff = abs(dom_mean - imp_mean)
    acc = class_ok / class_n if class_n else None

    checks = {
        "J1_noninferiority": {
            "domestic_mean_pct": dom_mean, "imported_mean_pct": imp_mean,
            "abs_diff_pct": diff, "threshold_pct": J1_MARGIN,
            "verdict": "PASS" if diff <= J1_MARGIN else "FAIL"},
        "J2_class_acc": {
            "acc": acc, "threshold": J2_CLASS_ACC_MIN,
            "verdict": ("INSUFFICIENT_DATA" if acc is None else
                        ("PASS" if acc >= J2_CLASS_ACC_MIN else "FAIL"))},
        "J3_dose_scope": {
            "missing_scope_ids": dose_missing,
            "verdict": "PASS" if not dose_missing else "FAIL"},
    }
    overall = ("PASS" if checks["J1_noninferiority"]["verdict"] == "PASS"
               and checks["J2_class_acc"]["verdict"] == "PASS" else "FAIL")
    return {"status": "RUN", "overall": overall, "checks": checks,
            "per_vendor_n": {v: len(rs) for v, rs in by_vendor.items()}}


def main(argv=None):
    ap = argparse.ArgumentParser(description="C-M2 非劣判定脚本")
    ap.add_argument("--data", default=None, help="data_template.csv 回填文件")
    args = ap.parse_args(argv)

    rows = []
    if args.data and os.path.exists(args.data):
        with open(args.data, encoding="utf-8-sig") as f:
            rows = [r for r in csv.DictReader(f) if any(r.values())]
    out = analyze(rows)
    json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
