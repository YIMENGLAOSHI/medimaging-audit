# claims 待登记清单（自动扫描，非结论）

本文件由 `frontier-watch/tools/claim_scan.py` 扫描本仓 Markdown 生成。
**它不是结论，也不判定真伪**——只是把带数字的表述摆出来，让作者决定哪些要登记。

## 为什么要有这一步

`protocols/claims.json` 为空时，CI 门禁必然通过。这意味着**接入不等于受约束**：
真正的约束从第一条 claim 登记开始。本清单是那个起点。

规则：**未登记进 `claims.json` 的量化表述，对外不构成结论。**

## 扫描结果

本仓共扫描 6 个 Markdown 文件，命中 16 条量化表述候选。

| 位置 | 建议 kind | 信号 | 摘录 |
|---|---|---|---|
| `README.md:12` | stat_test | pct | （先零硬件验证测量链有效，再用三家设备真实数据做 5% 非劣判定）——填补 G1 统一基准缺口。 |
| `README.md:51` | stat_test | pct | 1. **测量链 PASS ≠ 厂商优劣结论**：合成层只证明指标有效（PC 0.64% < DE 1.5% ≪ EIG 不可分，负对照成立）； |
| `README.md:52` | stat_test | pct | 2. **剂量主张普遍缺口径是审计结论**：联影「90%」与「低剂量」被判跨口径不可比，不是「数字造假」，是「无法比较」； |
| `docs/RESULTS.md:9` | stat_test | pct | \| J1 PC 碘 Z_eff 相对误差 \| ≤ 5% \| **0.64%** \| PASS \| |
| `docs/RESULTS.md:10` | stat_test | pct | \| J1b PC 三材料分类正确率 \| ≥ 90% \| **100%**（60/60） \| PASS \| |
| `docs/RESULTS.md:12` | stat_test | pct | \| J3 DE 碘 Z_eff 相对误差 \| ≤ 15% \| **1.5%** \| PASS \| |
| `docs/RESULTS.md:15` | stat_test | pct | （PC 0.64% < DE 1.5% ≪ EIG 不可分），负对照按教科书结构性质成立。 |
| `docs/RESULTS.md:22` | stat_test | pct | \| 牛顿迭代不足 \| 线性化初值偏差 28% \| 精化步数 1→12（收敛到 0.64%） \| |
| `docs/RESULTS.md:24` | stat_test | pct | \| 正规方程病态 \| DE 两行近平行 → 解飞掉（86% 误差） \| 换数值雅可比高斯-牛顿 \| |
| `docs/RESULTS.md:31` | stat_test | pct,compare | - 违规 2 条（跨口径不可比）：联影「剂量降低 90%」（M-01）、「低剂量」（M-03）均缺对照口径 |
| `docs/RESULTS.md:32` | stat_test | pct,compare | - 西门子「剂量降低 70%」声明了 vs 传统 CT → 干净（但仍跨设备协议不可比） |
| `docs/RESULTS.md:37` | agent_eval | pct | - 合成层 σ=0.66% → 5% 非劣界值下 n=1（**不可信外推**：合成噪声远小于真实设备系统差） |
| `external/PREREGISTRATION.md:9` | stat_test | pct | 在统一 phantom 上的原子序数分离误差是否非劣（差 ≤ 5%）？ |
| `external/PREREGISTRATION.md:22` | stat_test | pct | \| **J1 主判据** \| 国产 vs 进口 Z 分离误差差 ≤ **5%**（绝对差） \| 非劣（立项书原判据） \| |
| `external/PREREGISTRATION.md:23` | stat_test | pct | \| J2 \| 每设备三分类正确率 ≥ 95% \| 链有效性复核 \| |
| `external/PREREGISTRATION.md:37` | stat_test | pct | C-M1 已验证测量链（PC 0.64% / DE 1.5% / EIG 不可分，负对照 20/20）。 |


## 怎么处理每一条

三种处置，选一种写进 `protocols/claims.json`：

| 处置 | 含义 | 示例 |
|---|---|---|
| 登记为 claim | 这是对外结论，需满足协议字段 | `{"id": "...", "kind": "stat_test", "evidence": "docs/RESULTS.md", ...}` |
| 标 `kind: general` | 是描述性数字，不构成结论 | 阈值、预算、参数设定 |
| 从文档删除 | 既不是结论又不该保留 | 无来源的漂亮数字 |

字段要求见 [docs/90-unified-ci.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/90-unified-ci.md)，
阈值依据见 [docs/91-field-calibration.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/91-field-calibration.md)。

## 建议 kind 的局限

自动给出的 `agent_eval` / `stat_test` 只是按上下文词猜的：

- 猜成 `agent_eval` 但本仓没有 k 次重复试验 → 应改 `stat_test` 或 `general`
- 猜成 `stat_test` 但其实是预注册阈值 → 应改 `general`

## 扫描器的已知漏报与误报

- **漏**：中文数字（"三倍""一半"）、区间表述（"60 到 80"）、表格跨行的数值
- **误**：预注册判据表里的阈值、预算表里的金额、审计判据（如 `≥20%` 是判据不是结果）

清单里出现不等于有问题；清单里不出现也不等于没问题。

## 当前状态

16 条候选，**均未登记**。在登记之前，本仓的量化结论对外不成立。

