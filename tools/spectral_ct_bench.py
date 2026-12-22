#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""能谱 CT 原子序数分离基准 — 测量链验证器 v1.0（C-M1 零硬件阶段）

目的：在合成 phantom（已知原子序数）上验证「原子序数分离误差」测量链本身有效，
即：该指标能否区分光子计数（PC）/ 双能（DE）/ 能量积分单能（EIG）三种探测器代际。
真实设备非劣判据（国产 vs 进口 ≤ 5%）需要三家设备真实数据，走外协（external/），本脚本不替代。

物理模型（【假设】教科书近似，见 docs/审计方法.md）：
  线衰减系数 mu(E) = photo * Z^4 / E^3 + compton   （光电近似 E^-3、Z^4；忽略 K 边精细结构）
  入射谱 phi(E) ∝ E * (kVp - E)（简化韧致谱，【假设】）

探测器模型：
  PC  ：能谱分 bin 光子计数（阈值 20/40/60/90 keV，4 bin），Poisson 噪声
  DE  ：80/140 kVp 双组能量积分，Poisson 噪声
  EIG ：120 kVp 单组能量积分（负对照，结构上 1 方程 2 未知数 -> 不可分）

分解：水 + 碘 双基材料最小二乘初值 + 牛顿精化（精确前向模型重算残差，最多 12 步收敛）。
指标：Z_eff 相对误差 |Z_est - Z_true| / Z_true，材料三分类正确率。

预注册判据（不许事后挪，见 docs/审计方法.md）：
  J1  PC 低噪声（ROI 计数 1e6 量级）碘/水 Z_eff 相对误差 <= 5%（测量链灵敏度）
  J1b PC 三材料（碘/钙/软组织）分类正确率 >= 90%（两基模型对钙是近似，【假设】）
  J2  EIG 必须返回 UNRESOLVED（负对照：单谱不可基分解）-> 指标能区分代际
  J3  DE Z_eff 相对误差 <= 15%（弱于 PC）
  J4  功效分析：5% 非劣判据所需每设备模体数（正态近似）-> 真实数据门

零依赖（Python 3.8+ 标准库）。CLI 用法见 README。
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys

# ---- 预注册阈值（docs/审计方法.md，冻结）----
J1_Z_REL_ERR_MAX = 0.05        # PC 碘/水 Z_eff 相对误差上限
J1B_CLASS_ACC_MIN = 0.90       # PC 三材料分类正确率下限
J3_Z_REL_ERR_MAX = 0.15        # DE Z_eff 相对误差上限
LOW_NOISE_COUNTS = 1.0e6       # 「低噪声」预注册口径：ROI 无衰减计数量级
POWER_ALPHA = 0.05
POWER_BETA = 0.20
POWER_MARGIN_PCT = 5.0         # 非劣界值（国产 vs 进口 Z 误差差 5%）

# ---- 材料（【假设】教科书量级标定：mu(E) = photo*(60/E)^3 + compton，单位 cm^-1）----
# photo/compton 按 60 keV 处总衰减与光电占比反推（水 0.20/40%、碘溶液 0.45/85%、
# 骨钙 0.42/70%、软组织 0.19/40%——教科书 CT 衰减量级【假设】，仅合成层内部自洽）。
MATERIALS = {
    "water":    {"Z": 7.42, "photo": 0.0800, "compton": 0.1200, "label": "水"},
    "iodine":   {"Z": 53.0, "photo": 0.3825, "compton": 0.0675, "label": "碘溶液"},
    "calcium":  {"Z": 20.0, "photo": 0.2940, "compton": 0.1260, "label": "骨/钙"},
    "soft":     {"Z": 7.42, "photo": 0.0760, "compton": 0.1140, "label": "软组织"},
}
BASIS = ("water", "iodine")
ROI_THICKNESS_CM = 0.5        # ROI 插件厚度（低能 bin 不被完全吸收）

PC_BIN_KEV = (20.0, 40.0, 60.0, 90.0, 120.0)   # 4 个 bin 边界
KVP_PC = 120.0
KVP_DE = (80.0, 140.0)
KVP_EIG = 120.0
E_STEP = 2.0                                     # keV，谱积分步长

# 三分类靶（ROI 的真实材料）
CLASS_TARGETS = ("iodine", "calcium", "soft")


def spectrum(kvp):
    """简化韧致谱 phi(E) = E*(kvp-E)，E in [E_STEP, kvp]。返回 [(E, phi)]。"""
    out = []
    e = E_STEP
    while e <= kvp:
        phi = e * (kvp - e)
        if phi > 0:
            out.append((e, phi))
        e += E_STEP
    return out


def mu(mat_key, e):
    """【假设】mu(E) = photo * (60/E)^3 + compton（cm^-1，教科书光电 E^-3 近似）。"""
    m = MATERIALS[mat_key]
    return m["photo"] * (60.0 / e) ** 3 + m["compton"]


def _poisson(rng, lam):
    """Poisson 采样（Knuth for small lam, normal approx for large lam）。"""
    if lam <= 0:
        return 0
    if lam < 30.0:
        l = math.exp(-lam)
        k, p = 0, 1.0
        while True:
            p *= rng.random()
            if p <= l:
                return k
            k += 1
    # 正态近似 + 非负截断
    v = rng.gauss(lam, math.sqrt(lam))
    return int(max(0.0, round(v)))


def _simulate_counts(rng, layers, kvp, mode, totals=None):
    """前向模拟探测器计数。
    layers: [(mat_key, thickness)]，thickness 任意长度单位。
    mode: 'pc' | 'de' | 'eig'
    totals: 每个 bin / 每组的无衰减计数目标（控制噪声水平）；None -> 由全局谱强度定。
    返回: counts 列表（含 Poisson 噪声）+ 无衰减参考 counts 列表（不含噪声）。
    """
    spec = spectrum(kvp)
    # 能量积分探测器（de/eig）对光子按能量加权；PC 计数不加权（教科书口径）
    e_weight = (lambda e: e) if mode in ("de", "eig") else (lambda e: 1.0)
    if mode == "pc":
        bins = [[] for _ in range(len(PC_BIN_KEV) - 1)]
        for e, phi in spec:
            for j in range(len(PC_BIN_KEV) - 1):
                if PC_BIN_KEV[j] <= e < PC_BIN_KEV[j + 1]:
                    bins[j].append((e, phi))
                    break
        groups = bins
    else:
        groups = [spec]

    # 谱强度标定：使第一组无衰减计数达到目标量级
    raw = []
    for g in groups:
        s = 0.0
        for e, phi in g:
            att = math.exp(-sum(t * mu(m, e) for m, t in layers))
            s += phi * e_weight(e) * att
        raw.append(s)
    raw0 = []
    for g in groups:
        raw0.append(sum(phi * e_weight(e) for e, phi in g))

    if totals is None:
        target = LOW_NOISE_COUNTS if mode != "de" else LOW_NOISE_COUNTS
        scale = target / max(raw0[0], 1e-30)
    else:
        scale = totals[0] / max(raw0[0], 1e-30)

    counts, refs = [], []
    for s, s0 in zip(raw, raw0):
        lam = s * scale
        ref = s0 * scale
        counts.append(float(_poisson(rng, lam)))
        refs.append(ref)
    return counts, refs


def _basis_matrix(layers_flat, spec_group, e_weighted=False):
    """对数线性化雅可比 a[j][k] = bin/组有效 mu_k（谱加权，无衰减加权【假设】）。"""
    a = []
    for g in spec_group:
        num = [0.0] * len(layers_flat)
        den = 0.0
        for e, phi in g:
            w = phi * (e if e_weighted else 1.0)
            den += w
            for k, mk in enumerate(layers_flat):
                num[k] += w * mu(mk, e)
        a.append([n / max(den, 1e-30) for n in num])
    return a


def _solve_ls(a, y):
    """最小二乘解 min ||A t - y||（正规方程 + 高斯消元，n=2 固定小矩阵）。"""
    n = len(a[0])
    ata = [[0.0] * n for _ in range(n)]
    aty = [0.0] * n
    for row, yi in zip(a, y):
        for i in range(n):
            aty[i] += row[i] * yi
            for j in range(n):
                ata[i][j] += row[i] * row[j]
    # 高斯消元（带主元）
    m = [ata[i][:] + [aty[i]] for i in range(n)]
    for i in range(n):
        piv = max(range(i, n), key=lambda r: abs(m[r][i]))
        if abs(m[piv][i]) < 1e-30:
            return None
        m[i], m[piv] = m[piv], m[i]
        for r in range(n):
            if r != i and abs(m[r][i]) > 1e-30:
                f = m[r][i] / m[i][i]
                for c in range(i, n + 1):
                    m[r][c] -= f * m[i][c]
    return [m[i][n] / m[i][i] for i in range(n)]


def _forward_pred(t, spec_group, e_weighted):
    """精确前向模型的等效对数衰减 y_j = -ln(s_j/s0_j)。能量积分组按 E 加权。"""
    out = []
    for g in spec_group:
        s, s0 = 0.0, 0.0
        for e, phi in g:
            att = math.exp(-(t[0] * mu(BASIS[0], e) + t[1] * mu(BASIS[1], e)))
            w = phi * (e if e_weighted else 1.0)
            s += w * att
            s0 += w
        out.append(-math.log(max(s, 1e-30) / max(s0, 1e-30)))
    return out


def _numeric_jacobian(t, spec_group, e_weighted, eps=1e-4):
    """精确前向模型的数值雅可比（中心差分）。"""
    cols = []
    for k in range(2):
        tp, tm = t[:], t[:]
        tp[k] += eps
        tm[k] -= eps
        yp = _forward_pred(tp, spec_group, e_weighted)
        ym = _forward_pred(tm, spec_group, e_weighted)
        cols.append([(a - b) / (2 * eps) for a, b in zip(yp, ym)])
    n = len(cols[0])
    return [[cols[k][j] for k in range(2)] for j in range(n)]


def _decompose(counts, refs, spec_group, e_weighted, n_iter=12):
    """双基（water, iodine）分解：线性化 LS 初值 + 数值雅可比高斯-牛顿精化。
    返回 (t_water, c_iodine) 或 None（不可分）。
    零计数 bin 从方程组剔除（Poisson 吸收下计数 0 无信息，剔除是测量假象处理而非判据挪动）。"""
    idx = [j for j, (c, r) in enumerate(zip(counts, refs)) if c > 0 and r > 0]
    if len(idx) < 2:
        return None
    layers_flat = list(BASIS)
    a_full = _basis_matrix(layers_flat, spec_group, e_weighted)
    a = [a_full[j] for j in idx]
    y = [-math.log(counts[j] / refs[j]) for j in idx]
    sol = _solve_ls(a, y)
    if sol is None:
        return None
    t = [max(sol[0], 0.0), max(sol[1], 0.0)]
    for _ in range(n_iter):
        pred = _forward_pred(t, spec_group, e_weighted)
        resid = [y[i] - pred[j] for i, j in enumerate(idx)]
        if max(abs(r) for r in resid) < 1e-9:
            break
        jac_full = _numeric_jacobian(t, spec_group, e_weighted)
        jac = [jac_full[j] for j in idx]
        dt = _solve_ls(jac, resid)
        if dt is None:
            break
        t[0] += dt[0]
        t[1] += dt[1]
    return t[0], t[1]


def z_eff(t_water, c_iodine):
    """【假设】Z_eff = (t_w*Z_w + c_I*Z_I) / (t_w + c_I)（厚度/浓度加权有效原子序数）。"""
    tw, ci = max(t_water, 0.0), max(c_iodine, 0.0)
    denom = tw + ci
    if denom <= 0:
        return None
    zw = MATERIALS[BASIS[0]]["Z"]
    zi = MATERIALS[BASIS[1]]["Z"]
    return (tw * zw + ci * zi) / denom


def _group_spec(mode):
    """按模式返回谱分组（与 _simulate_counts 一致）。"""
    spec = spectrum(KVP_PC if mode == "pc" else KVP_EIG)
    if mode == "pc":
        groups = [[] for _ in range(len(PC_BIN_KEV) - 1)]
        for e, phi in spec:
            for j in range(len(PC_BIN_KEV) - 1):
                if PC_BIN_KEV[j] <= e < PC_BIN_KEV[j + 1]:
                    groups[j].append((e, phi))
                    break
        return groups
    return [spec]


def _group_spec_de():
    """DE 两组谱（80/140 kVp）。"""
    return [spectrum(KVP_DE[0]), spectrum(KVP_DE[1])]


def measure_roi(rng, true_mat, thickness=ROI_THICKNESS_CM, mode="pc"):
    """对一个 ROI 用指定探测器模式测量并分解，返回 dict。
    mode: 'pc' | 'de' | 'eig'。"""
    layers = [(true_mat, thickness)]
    if mode == "de":
        counts_all, refs_all = [], []
        for kvp in KVP_DE:
            c, r = _simulate_counts(rng, layers, kvp, "de")
            counts_all.append(c[0])
            refs_all.append(r[0])
        sol = _decompose(counts_all, refs_all, _group_spec_de(), e_weighted=True)
    elif mode == "eig":
        c, r = _simulate_counts(rng, layers, KVP_EIG, "eig")
        sol = _decompose(c, r, _group_spec("eig"), e_weighted=True)   # 1 方程 2 未知数 -> None
    else:
        c, r = _simulate_counts(rng, layers, KVP_PC, "pc")
        sol = _decompose(c, r, _group_spec("pc"), e_weighted=False)

    if sol is None:
        return {"status": "UNRESOLVED", "z_est": None, "z_true": MATERIALS[true_mat]["Z"],
                "z_rel_err": None, "t_water": None, "c_iodine": None}
    t_w, c_i = sol
    z_true = MATERIALS[true_mat]["Z"]
    ze = z_eff(t_w, c_i)
    rel = abs(ze - z_true) / z_true if ze is not None else None
    return {"status": "OK", "z_est": ze, "z_true": z_true, "z_rel_err": rel,
            "t_water": t_w, "c_iodine": c_i}


def _classify_from_z(z_est):
    """按 Z 最近邻三分类（碘 53 / 钙 20 / 软组织 7.42）。"""
    if z_est is None:
        return None
    best, bd = None, None
    for mat in CLASS_TARGETS:
        d = abs(z_est - MATERIALS[mat]["Z"])
        if bd is None or d < bd:
            best, bd = mat, d
    return best


def run_trials(seed=20261222, trials=20):
    """跑 J1/J1b/J3 预注册验证。返回判定 dict。"""
    rng = random.Random(seed)
    result = {"seed": seed, "trials": trials, "checks": {}}

    # J1：PC 碘/水 Z_rel_err
    errs = []
    for _ in range(trials):
        r = measure_roi(rng, "iodine", mode="pc")
        if r["z_rel_err"] is not None:
            errs.append(r["z_rel_err"])
    mean_err = sum(errs) / len(errs) if errs else float("inf")
    result["checks"]["J1_pc_iodine_z_rel_err"] = {
        "mean": mean_err, "threshold": J1_Z_REL_ERR_MAX,
        "n": len(errs), "verdict": "PASS" if mean_err <= J1_Z_REL_ERR_MAX else "FAIL"}

    # J1b：PC 三材料分类
    hits, total = 0, 0
    for mat in CLASS_TARGETS:
        for _ in range(trials):
            r = measure_roi(rng, mat, mode="pc")
            total += 1
            if r["status"] == "OK" and _classify_from_z(r["z_est"]) == mat:
                hits += 1
    acc = hits / total if total else 0.0
    result["checks"]["J1b_pc_class_acc"] = {
        "acc": acc, "threshold": J1B_CLASS_ACC_MIN,
        "n": total, "verdict": "PASS" if acc >= J1B_CLASS_ACC_MIN else "FAIL"}

    # J2：EIG 负对照（必须 UNRESOLVED）
    unresolved = 0
    for _ in range(trials):
        r = measure_roi(rng, "iodine", mode="eig")
        if r["status"] == "UNRESOLVED":
            unresolved += 1
    result["checks"]["J2_eig_unresolved"] = {
        "unresolved": unresolved, "n": trials,
        "verdict": "PASS" if unresolved == trials else "FAIL"}

    # J3：DE Z_rel_err
    errs3 = []
    for _ in range(trials):
        r = measure_roi(rng, "iodine", mode="de")
        if r["z_rel_err"] is not None:
            errs3.append(r["z_rel_err"])
    mean3 = sum(errs3) / len(errs3) if errs3 else float("inf")
    result["checks"]["J3_de_iodine_z_rel_err"] = {
        "mean": mean3, "threshold": J3_Z_REL_ERR_MAX,
        "n": len(errs3), "verdict": "PASS" if mean3 <= J3_Z_REL_ERR_MAX else "FAIL"}

    result["overall"] = "PASS" if all(
        c["verdict"] == "PASS" for c in result["checks"].values()) else "FAIL"
    return result


def power_analysis(sigma_pct=None, seed=20261222, trials=20):
    """J4：5% 非劣判据（配对比较）所需每设备模体数 n。
    正态近似：n = ((z_{1-a} + z_{1-b}) * sigma / delta)^2。
    sigma 由 PC 碘 Z_rel_err 的合成层样本标准差给出（标【假设】真实设备方差需实测替换）。"""
    rng = random.Random(seed)
    if sigma_pct is None:
        errs = []
        for _ in range(trials):
            r = measure_roi(rng, "iodine", mode="pc")
            if r["z_rel_err"] is not None:
                errs.append(r["z_rel_err"] * 100.0)
        if len(errs) < 2:
            return {"status": "INSUFFICIENT_DATA"}
        mean = sum(errs) / len(errs)
        var = sum((e - mean) ** 2 for e in errs) / (len(errs) - 1)
        sigma_pct = math.sqrt(var)
    z_a, z_b = 1.645, 0.842      # alpha=0.05 单侧 / power=0.80（查表冻结）
    delta = POWER_MARGIN_PCT
    n = ((z_a + z_b) * sigma_pct / delta) ** 2
    n_ceil = int(math.ceil(n))
    return {
        "status": "EXTERNAL_NOT_RUN",   # 真实三家设备数据未到位
        "sigma_pct": sigma_pct, "margin_pct": delta,
        "alpha": POWER_ALPHA, "power": 1 - POWER_BETA,
        "n_per_device": n_ceil,
        "note": "sigma 来自合成层（【假设】）；真实非劣判定需 联影/Siemens/GE 三家设备 phantom 实测方差替换 sigma 后重算",
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="能谱 CT 测量链验证器（零硬件）")
    ap.add_argument("--mode", choices=["all", "power"], default="all")
    ap.add_argument("--seed", type=int, default=20261222)
    ap.add_argument("--trials", type=int, default=20)
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args(argv)

    if args.mode == "power":
        out = power_analysis(seed=args.seed, trials=args.trials)
    else:
        out = run_trials(seed=args.seed, trials=args.trials)
        out["power"] = power_analysis(seed=args.seed, trials=args.trials)

    if args.json:
        json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
