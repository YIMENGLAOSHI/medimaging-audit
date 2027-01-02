# claims 待登记清单（自动扫描，非结论）

本文件由 `frontier-watch/tools/claim_scan.py` **v0.8.3** 生成，扫描日 2027-01-02。
本次参数：`max_files=14, max_tables=20, schema=on`
**它不是结论，也不判定真伪**——只是把带数字的表述摆出来，让作者决定哪些要登记。

> 版本行的用途：扫描规则变更会改变候选集合（v0.8.2 补量级信号时 13 仓 131 → 160）。
> 清单若由旧版生成，它列出的候选就不完整，而**未列出的数字无法被审阅**。

## 为什么要有这一步

`protocols/claims.json` 为空时，CI 门禁必然通过。这意味着**接入不等于受约束**：
真正的约束从第一条 claim 登记开始。本清单是那个起点。

规则：**未登记进 `claims.json` 的量化表述，对外不构成结论。**

## 扫描范围

本次扫描 6 个 Markdown 文件、2 个表格/JSON 台账文件，共命中 28 条量化表述候选
（Markdown 25 条，台账 3 条）。

台账也算候选，是因为**宣称为不因换了文件格式就不算宣称**。把数字写进 `ledger/*.csv`
或 `registry/*.json` 不会让它消失，只会让只扫 Markdown 的工具漏掉它。

| 位置 | 来源 | 建议 kind | 信号 | 摘录 |
|---|---|---|---|---|
| `README.md:12` | Markdown | stat_test | pct | （先零硬件验证测量链有效，再用三家设备真实数据做 5% 非劣判定）——填补 G1 统一基准缺口。 |
| `README.md:51` | Markdown | stat_test | pct | 1. **测量链 PASS ≠ 厂商优劣结论**：合成层只证明指标有效（PC 0.64% < DE 1.5% ≪ EIG 不可分，负对照成立）； |
| `README.md:52` | Markdown | stat_test | pct | 2. **剂量主张普遍缺口径是审计结论**：联影「90%」与「低剂量」被判跨口径不可比，不是「数字造假」，是「无法比较」； |
| `docs/RESULTS.md:9` | Markdown | stat_test | pct | \| J1 PC 碘 Z_eff 相对误差 \| ≤ 5% \| **0.64%** \| PASS \| |
| `docs/RESULTS.md:10` | Markdown | stat_test | pct | \| J1b PC 三材料分类正确率 \| ≥ 90% \| **100%**（60/60） \| PASS \| |
| `docs/RESULTS.md:12` | Markdown | stat_test | pct | \| J3 DE 碘 Z_eff 相对误差 \| ≤ 15% \| **1.5%** \| PASS \| |
| `docs/RESULTS.md:15` | Markdown | stat_test | pct | （PC 0.64% < DE 1.5% ≪ EIG 不可分），负对照按教科书结构性质成立。 |
| `docs/RESULTS.md:22` | Markdown | stat_test | pct | \| 牛顿迭代不足 \| 线性化初值偏差 28% \| 精化步数 1→12（收敛到 0.64%） \| |
| `docs/RESULTS.md:24` | Markdown | stat_test | pct | \| 正规方程病态 \| DE 两行近平行 → 解飞掉（86% 误差） \| 换数值雅可比高斯-牛顿 \| |
| `docs/RESULTS.md:31` | Markdown | stat_test | pct,compare | - 违规 2 条（跨口径不可比）：联影「剂量降低 90%」（M-01）、「低剂量」（M-03）均缺对照口径 |
| `docs/RESULTS.md:32` | Markdown | stat_test | pct,compare | - 西门子「剂量降低 70%」声明了 vs 传统 CT → 干净（但仍跨设备协议不可比） |
| `docs/RESULTS.md:37` | Markdown | agent_eval | pct | - 合成层 σ=0.66% → 5% 非劣界值下 n=1（**不可信外推**：合成噪声远小于真实设备系统差） |
| `docs/审计方法.md:11` | Markdown | stat_test | pct | \| C-M2 真实设备非劣判定 \| 联影/Siemens/GE 三家设备 phantom 实测，5% 非劣判据 \| **EXTERNAL_NOT_RUN**（数据门，走外协） \| |
| `docs/审计方法.md:17` | Markdown | stat_test | pct | \| **J1** \| PC 碘/水 Z_eff 相对误差 ≤ **5%**（低噪声口径：ROI 无衰减计数 1e6 量级） \| 测量链灵敏度（5% 与立项非劣界值对齐） \| PA... |
| `docs/审计方法.md:18` | Markdown | stat_test | pct | \| **J1b** \| PC 三材料（碘 53/钙 20/软组织 7.42）分类正确率 ≥ **90%** \| 两基模型对钙是近似【假设】，压力测试 \| PASS（实测 100%... |
| `docs/审计方法.md:20` | Markdown | stat_test | pct | \| **J3** \| DE Z_eff 相对误差 ≤ **15%** \| 双能弱于光子计数的教科书预期 \| PASS（实测 1.5%） \| |
| `docs/审计方法.md:21` | Markdown | agent_eval | pct | \| **J4** \| 功效分析：5% 非劣所需每设备模体数 n \| 真实数据需求量（正态近似） \| n=1 @合成σ=0.66%（合成层噪声远小于 5% 界值；真实瓶颈是设备间系... |
| `docs/审计方法.md:36` | Markdown | stat_test | magnitude | **C-M1 台账结果**：11 条；E0=3（价格差/7T/基准缺失）、E1=1、E2=7；违规 2 条 |
| `docs/审计方法.md:37` | Markdown | stat_test | pct,compare | ——联影 M-01「剂量降低 90%」与 M-03「低剂量」均**缺对照口径** → 跨口径不可比（西门子 M-04 声明了 vs 传统 CT，干净）。 |
| `docs/审计方法.md:41` | Markdown | stat_test | pct | - **主判据**：国产 vs 进口 Z 分离误差差 ≤ **5%** = 非劣（立项书原判据，不动） |
| `docs/审计方法.md:43` | Markdown | agent_eval | pct | - 每设备模体数：用真实 σ 替换合成 σ 后按 J4 公式重算（当前合成 σ 0.66% → n=1 不可信，真实 σ 预计更大） |
| `external/PREREGISTRATION.md:9` | Markdown | stat_test | pct | 在统一 phantom 上的原子序数分离误差是否非劣（差 ≤ 5%）？ |
| `external/PREREGISTRATION.md:22` | Markdown | stat_test | pct | \| **J1 主判据** \| 国产 vs 进口 Z 分离误差差 ≤ **5%**（绝对差） \| 非劣（立项书原判据） \| |
| `external/PREREGISTRATION.md:23` | Markdown | stat_test | pct | \| J2 \| 每设备三分类正确率 ≥ 95% \| 链有效性复核 \| |
| `external/PREREGISTRATION.md:37` | Markdown | stat_test | pct | C-M1 已验证测量链（PC 0.64% / DE 1.5% / EIG 不可分，负对照 20/20）。 |
| `ledger/claims.csv:2` | 台账 | stat_test | pct,compare | uCT Ultima 0.2mm 超高分辨率、辐射剂量最高降低 90% |
| `ledger/claims.csv:5` | 台账 | stat_test | pct,compare | 光子计数 CT 临床对比传统 CT 剂量降低 70% 以上 |
| `ledger/claims.csv:10` | 台账 | stat_test | magnitude | uMR Jupiter 5T 累计订单超 7 万套 |


## 怎么处理每一条

三种处置，选一种写进 `protocols/claims.json`：

| 处置 | 含义 | 示例 |
|---|---|---|
| 登记为 claim | 这是对外结论，需满足协议字段 | `{"id": "...", "kind": "stat_test", "evidence": "docs/RESULTS.md", ...}` |
| 标 `kind: general` | 是描述性数字，不构成结论 | 阈值、预算、参数设定 |
| 从文档删除 | 既不是结论又不该保留 | 无来源的漂亮数字 |

字段要求见 [docs/90-unified-ci.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/90-unified-ci.md)，
阈值依据见 [docs/91-field-calibration.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/91-field-calibration.md)。

**来自台账的候选**多一道工序：台账是自有权威记录，`protocols/claims.json` 只是门禁桥接。
桥接时不要复制台账全文，只登记那些**对外会被人引用**的行；台账其余行留在原地，
但它们同样受这条约束：未桥接 = 对外不构成结论。

## 建议 kind 的局限

自动给出的 `agent_eval` / `stat_test` 只是按上下文词猜的：

- 猜成 `agent_eval` 但本仓没有 k 次重复试验 → 应改 `stat_test` 或 `general`
- 猜成 `stat_test` 但其实是预注册阈值 → 应改 `general`

## 扫描器的已知漏报与误报

- **漏**：中文数字（"三倍""一半"）、区间表述（"60 到 80"）、表格跨行的数值
- **漏**：纯数值列（如 `energy_density_wh_kg=400`）没有百分号或倍数时抓不到，需人工看台账
- **误**：预注册判据表里的阈值、预算表里的金额、审计判据（如 `≥20%` 是判据不是结果）
- **误**：`data/*.json` 类原始采集数据里的统计量，不是本仓宣称

清单里出现不等于有问题；清单里不出现也不等于没问题。

**位置带 ⚠ 前缀的**：该路径在仓库文件树里不存在。登记前必须换成仓库内真实路径，否则 `evidence` 会指向不存在的文件，门禁无法核对。

## 当前状态

28 条候选，**均未登记**。在登记之前，本仓的量化结论对外不成立。

