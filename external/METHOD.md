# 外协包方法说明（METHOD）— 三家设备能谱 CT 非劣判定

> 五件套清单（与 hoptether/external 同构）：

| 文件 | 作用 |
|---|---|
| `PREREGISTRATION.md` | 预注册：判据 J1–J4、偏差控制、判定规则（开跑前冻结） |
| `data_template.csv` | 数据模板：每 ROI 一行，含设备/协议/真实 Z/估计 Z/误差/剂量 |
| `analyze_medimaging.py` | 判定脚本：无数据 EXTERNAL_NOT_RUN / 样本不足 INSUFFICIENT_DATA / 回执带 scope |
| `BUDGET.md` | 预算档位（全部【假设】未询价），合作方执行 |
| `METHOD.md` | 本清单与执行顺序 |

## 执行顺序

1. 合作方确认机时与报价（BUDGET）→ 台账登记；
2. 冻结本目录（git tag）→ 开跑；
3. 按 data_template.csv 回填实测 → 跑 `analyze_medimaging.py`；
4. 回执（JSON）连同原始 CSV 提交归档；失败样本不得删除。

## 与 C-M1 零硬件测量链的关系

C-M1（`tools/spectral_ct_bench.py`）已在合成 phantom 上给出预测：PC 优于 DE、EIG 不可分。
本实验**在真实设备上检验同一测量链**——若方向相反，记录 H-M1 证伪并回流修订模型。
