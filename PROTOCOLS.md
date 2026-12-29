# 协议引用（PROTOCOLS）

本仓是 `frontier-watch` 协议体系的**被审计方**，不是协议定义方。协议正文与版本历史在
[frontier-watch](https://github.com/YIMENGLAOSHI/frontier-watch)，本文件只做两件事：声明本仓适用哪些协议、声明本仓对外数字在哪里。

## 1. 适用协议

| 协议 | 名称 | 对本仓的约束力 |
|---|---|---|
| [REPRO-004](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/40-repro-audit.md) | 复现双门 | **强制**。任何"复现/重现"结论须 `reproduced = numeric_match AND execution_audit_passed`；只对数字不对执行，记 `numeric_only`，不得称复现 |
| [STAT-006](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/60-stat-integrity.md) | 统计完整性 | **强制**。多指标对比须报校正方法（Bonferroni/Holm/FDR）；阴性结论须给 MDE；合并结果须报 `I²`；置信度须报 ECE 与分箱 |
| [EVAL-005](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/50-agent-eval.md) | Agent 评估 | **条件强制**。本仓若使用 LLM/Agent 做抽取、判定、评级，须同时报 `pass@k` 与 `pass^k` 及 95% CI |
| [FA-001](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/10-formal-acceptance.md) | 形式化接受 | **条件强制**。本仓若出现形式化验证/机器证明宣称，须给三证与 `trust_anchor` |
| [DATA-003](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/30-synthetic-data-admission.md) | 合成数据准入 | **条件强制**。本仓若引入合成数据，须过六件套准入，禁止未声明用途的合成样本混入评测 |
| [SIM-002](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/20-residual-attribution.md) | 残差三分解 | **条件强制**。本仓若做仿真/外推，须把误差拆为模型形式、参数、状态漂移三层 |

「条件强制」= 触发即强制，未触发须在 `protocols/claims.json` 里显式写 `not_applicable` 及理由；不写视为未声明。

## 2. 对外数字的声明入口

本仓所有对外宣称的量化结论登记在 [protocols/claims.json](protocols/claims.json)。未登记的数字按描述性信息处理，不构成结论。

字段定义见 [docs/90-unified-ci.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/90-unified-ci.md)。

## 3. CI 门禁

`.github/workflows/protocols.yml` 在每次 push / PR 时调用 `frontier-watch/tools/protocol_check.py`
校验声明文件。退出码 0 通过、1 有警告、2 存在 unsupported。

本地复现：

```bash
python .frontier-watch/tools/protocol_check.py --claims protocols/claims.json --docs .
```

## 4. 反面证据

本仓若产出了被推翻的宣称，须同时登记到 [counter-evidence](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/70-counter-evidence.md) 的格式中：具体数字、可追溯来源、明确失效机制。三者缺一不入库。

## 5. 本仓专属条款

本仓全部结果来自同一条合成层测量链（`seed=20261222`、`trials=20`），另有 1 条跨口径不可引用条目与 1 条空值条目。本节的约束集中在「合成层结果能说什么」与「空值不能被读成通过」。

**5.1 合成层结论不得外推为厂商优劣。** 本仓 `note` 已声明厂商优劣不在可断言范围。引用任何本仓数字时须同时写明 `seed=20261222`、`trials=20` 与合成层测量链；禁止表述为「某厂商机型实测 0.64%」这类归属到具体设备的结论。

**5.2 判据与实测必须成对出现。** J1 判据 ≤5%/实测 0.64%、J1b 判据 ≥90%/实测 100%（60/60）、J3 判据 ≤15%/实测 1.5%，均为「判据—实测」对。只报判据会被读成结论，只报实测会失去可判定性。禁止把实测算符值改写为「误差」「精度」等未经定义的说法。

**5.3 跨口径数字不得引用。** `united-90pct-crosscaliber`（剂量降低 90%）因缺对照口径被判跨口径不可比，`reconciled=false` 且 `can_be_quoted=false`。本仓凡出现「降低 X%」「提升 X 倍」类表述，必须带对照口径与测量基准，否则不得进入任何文档或对外表述。

**5.4 空值不得被读成 0 或通过。** `cm1-j4-power-gap` 的 `value` 与 `source_date` 为空，含义是「未取得结果」。该条目不得在汇总、平均、排序中按 0 处理，不得填默认值，也不得在对外表述中省去；须补齐数据或明确标注为未取得。

**5.5 单一 seed 的 20 次试验不构成分布结论。** 除非另行给出多 seed 结果，本仓不得从 `trials=20` 的数据给出置信区间、显著性检验或总体合格率主张；`100%（60/60）` 只能表述为「本次试验中全部分类正确」。
