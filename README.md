# 能谱 CT 原子序数分离基准（医学影像审计）v1.0

> 🏠 [账户主页](https://github.com/YIMENGLAOSHI) ｜ 🗂 [全目录 garden-index](https://github.com/YIMENGLAOSHI/garden-index) ｜ 📜 [运营登记 garden-registry](https://github.com/YIMENGLAOSHI/garden-registry)

> 状态：**RUNNING（执行线，第二批）** ｜ 启动：2026-12-22
> 来源：[`garden-feasibility/scouting`](https://github.com/YIMENGLAOSHI/garden-feasibility) 赛道 13 · Score 3 · Rank 3
> 纪律：所有主张标 E0–E4 与来源日期；无口径 = E0；禁止跨口径比较；不申请专利、不持权益。

## 一句话

把「能谱 CT 原子序数分离精度」从各说各话的宣传数字，变成**可机判的测量链 + 统一基准**
（先零硬件验证测量链有效，再用三家设备真实数据做 5% 非劣判定）——填补 G1 统一基准缺口。

## 为什么立项（三门已过）

- **证据门**：联影 uCT Ultima 已 NMPA 获批（E2），Siemens PCCT 已欧上市，基准可测；
- **缺口门**：三家设备「分离精度」无统一基准（E0），连剂量主张都缺对照口径（M-01/M-03 违规）；
- **交付门**：第一阶段纯合成数据 + 公开主张台账即可交付，无需设备机时。

## 交付物

| 路径 | 内容 |
|---|---|
| [`tools/spectral_ct_bench.py`](tools/spectral_ct_bench.py) | 测量链验证器：合成 phantom（已知 Z）+ PC/DE/EIG 三探测器 + 双基分解 + 四判据 |
| [`tools/claims_audit.py`](tools/claims_audit.py) | 台账审计器：口径完整性 + 剂量对照口径 + E 级不升降 |
| [`ledger/claims.csv`](ledger/claims.csv) | 11 条公开主张（联影/西门子/东软/迈瑞/行业），逐条带来源与口径 |
| [`docs/审计方法.md`](docs/审计方法.md) | 预注册判据 J1–J4 + 台账判据（冻结） |
| [`docs/RESULTS.md`](docs/RESULTS.md) | C-M1 结果 + 6 条实现假象修复记录 |
| [`external/`](external/) | C-M2 外协五件套（三家设备非劣判定，EXTERNAL_NOT_RUN） |

## 复跑（零依赖）

```bash
# 测量链四判据（预期：J1 0.64% / J1b 100% / J2 负对照 20/20 / J3 1.5%）
python tools/spectral_ct_bench.py --mode all --trials 20

# 台账审计（预期：E0=3 / E1=1 / E2=7；M-01/M-03 剂量口径违规）
python tools/claims_audit.py

# 外协判定（无数据 -> EXTERNAL_NOT_RUN）
python external/analyze_medimaging.py

# 测试（15 项）
python -m unittest discover tests -v
```

要求 Python 3.8+，无第三方依赖。

## 预期结果（预先声明，防误读）

1. **测量链 PASS ≠ 厂商优劣结论**：合成层只证明指标有效（PC 0.64% < DE 1.5% ≪ EIG 不可分，负对照成立）；
2. **剂量主张普遍缺口径是审计结论**：联影「90%」与「低剂量」被判跨口径不可比，不是「数字造假」，是「无法比较」；
3. **C-M2 是数据门**：三家设备数据未到前，任何「国产 vs 进口」判定都是越界。

## 边界

1. 合成物理模型是教科书近似【假设】，不做剂量学/临床外推。
2. 不构成投资建议、法律意见或认证结论；不接触患者数据。
3. 判定阈值预注册于 `docs/审计方法.md`，变更须 append-only 勘误，不许事后挪。
4. 账号统一策略：无偿公开模板，不申请专利、不持权益。
