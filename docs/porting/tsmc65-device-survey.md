# TSMC 65nm PDK 调研：LP/GP、器件额定电压、本机可用器件（2026-12-15）

> 目标 PDK：`/home/IC/Tech/TSMC-65nm(OA)`，包名 `PDK_CRN65LP_v1.7a_Official_IC61_20120914`。
> 证据：`runs/2026-12-15-tsmc/`（discover / lut33-pilot / solve33）。

## 1. 是 LP 还是 GP？

**LP（Low Power）**。模型文件头写明：

```
PROCESS : 65nm Mixed Signal RF SALICIDE Low-K IMD (1.2/2.5/over-drive 3.3V) (CRN65LP)
```

包名也是 `PDK_CRN65LP_v1.7a`（CRN65**LP**）；GP 工艺的包名是 `CRN65GP`，本机没有。

## 2. 模型文件支持哪些器件/电压

`models/online/2.5V/spectre/crn65lp_2d5_lk_v1d7.scs` 头部的器件清单：

| 家族 | 额定电压 | 说明 |
|---|---|---|
| 1.2V core SVT / HVT / LVT / mLVT | **1.2 V** | 核心器件（nch/pch 及 hvt/lvt/mlvt 变体） |
| Native NMOS（nch_na / nch_na33） | 1.2 V / 3.3 V | 原生阈值（耗尽型）器件 |
| 1.8V IO（nch_18 / pch_18） | **1.8 V** | 模型文件中有，但本机 OA 库无对应 cell（见第 3 节） |
| 2.5V IO（nch_25 / pch_25） | **2.5 V** | 同上 |
| 2.5V under-drive 1.8V（25ud18） | 2.5 V 器件、1.8V 工作 | |
| 3.3V IO（nch_33 / pch_33） | **3.3 V** | 本机可用 |
| 2.5V over-drive 3.3V（25od33） | 2.5 V 器件、3.3V 工作 | |
| MOS varactor / RF MOS | 1.2 / 2.5V | RF 变体 |

## 3. 本机 OA 库里实际可画的器件

`tsmcN65` 库（883 个 cell）里 MOS 器件只有：

- **1.2V 核心**：`nch` / `pch`，以及 `nch_hvt/lvt/mlvt/na`、`pch_hvt/lvt/mlvt`（带 `_mac` 版）；
- **3.3V IO**：`nch_33` / `pch_33`、`nch_na33`；
- **没有** `nch_18/pch_18/nch_25/pch_25` 等 cell（`ls | grep 18` 为空）——模型文件里有，但本机 PDK 安装的 OA 库未提供这些 cell，原理图里无法直接例化。

**因此本机做 1.8V 设计只能用 3.3V IO 器件 `nch_33/pch_33`（在 1.8V 下用），或用 1.2V 核心器件但供电改 1.2V。**

## 4. 尺寸范围（实测）

- `nch_33`：L = 0.4µm 报 CMI-2440（超出 binning 范围），**L ≥ 0.5µm 正常**；
- `pch_33`：L = 0.4µm 可跑；
- 建议统一 **L ≥ 0.5µm**。

## 5. 对 OPA_D 迁移的结论

| 项 | 设置 |
|---|---|
| 目标 PDK | `TSMC-65nm(OA)` |
| 器件 | **`nch_33` / `pch_33`**（3.3V IO，1.8V 下工作） |
| VDD | 1.8 V |
| 模型 include | `toplevel.scs` section=**tt_lib**（自动识别） |
| 目标器件库 | `tsmcN65` |
| 输出库/cell | `port_pilot` / `OPA_D_tsmc33` |

实测（pilot 网格）：pilot LUT 38 行、8/8 器件求出尺寸、`conv.config` 为
`n18e2r → tsmcN65/nch_33`、`p18e2r → tsmcN65/pch_33`；
产物在 `runs/2026-12-15-tsmc/solve33/`。

## 6. 注意

- 1.8V/2.5V IO 器件如果要用于版图/正式设计，需要完整安装 PDK（含对应 cell）或改用 `_33`；
- 现有 PVT/蒙卡网表生成器仍写死 13mmrf include，TSMC 验收仿真要按 `tt_lib` 重新生成测试台；
- 3.3V 器件在 1.8V 下工作会牺牲速度/面积（和 13mmrf 方案相同的取舍）。
## 7. 「源网表」怎么设置（网页第 4 节）

该字段 = **源设计网表**，用于提取每管工作点（第一约束表），相对项目根目录的 `.scs` 路径。

**格式要求**（Spectre）：

- 第一行 `simulator lang=spectre`，`include` 源 PDK 模型（section=tt）；
- 一个 `subckt`，里面是 MOS 实例（`M… (d g s b) 模型名 w=… l=… fingers=…`）+ 无源器件；
- 顶层有可 DC 收敛的电源/偏置（VDD、VCM/VINP 等）；
- 工具会自动注入 `save *:ids …` 和 `op1 dc`，不需要自己写。

**两种填法**

| 场景 | 源网表路径 |
|---|---|
| 1.8V 设计迁移（推荐先跑） | `runs/2026-11-25-io18-ac/src_net.scs`（默认值） |
| 3.3V 设计迁移 | `runs/2026-12-15-tsmc/src_net_3v3.scs`（本次新建：VDD=3.3、VCM=1.65、器件换成 smic18ee 的 `n33e2r/p33e2r`） |

**注意**

- 3.3V 基线只是"尺寸沿用 1.8V 版本"的粗糙版本：op 能收敛（8 器件全解出），但 p33 器件的 Aint 只有 ~20dB（1.8V 的 p18 是 ~45dB），说明需要按 3.3V 重新设计/加 L 才能得到好结果；
- 换了源网表后，**不要勾"快速验证"**——快速模式会复用旧的约束表/器件表；
- 源网表变化后，重新跑 `tools/source_constraints.py --net <新网表>` 即可刷新约束。

## 8. 生成 TSMC 原理图（2026-12-15 实测）

用 1.8V 源网表（`n18e2r/p18e2r`）+ 目标 `nch_33/pch_33` 跑通用迁移后，网页版会自动执行 SKILL，生成
`port_pilot/OPA_D_tsmc33f`；回读结果 8/8：

| inst | master | w | l |
|---|---|---|---|
| M6 | tsmcN65/nch_33 | 34.990u | 0.500u |
| M4 | tsmcN65/nch_33 | 1.480u | 0.500u |
| M3 | tsmcN65/nch_33 | 1.495u | 0.500u |
| M7 | tsmcN65/pch_33 | 35.576u | 0.500u |
| M8 | tsmcN65/pch_33 | 25.163u | 0.500u |
| M2 | tsmcN65/pch_33 | 9.936u | 0.500u |
| M1 | tsmcN65/pch_33 | 10.037u | 0.500u |
| M5 | tsmcN65/pch_33 | 19.973u | 0.500u |

前提：`abConvertComponentParams.il` 部署到 `/tmp/`、`conv.config` 为 SKILL 列表格式且 `runCallbacks nil`。
若用 3.3V 源网表（n33e2r/p33e2r）提约束，复制的是 1.8V 原理图（n18e2r/p18e2r），需要先把两者器件统一。