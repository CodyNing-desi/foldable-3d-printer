# Fold Mix R4.0 Machine Passport（机器护照草稿框架）

> **目标与验收标准**：本护照面向**另一组未参与装机的同学**编写，须做到“按本护照与仓库文件，能独立复原硬件拓扑、固件版本、Klipper 配置、机械标定与真实打印”。  
> **当前状态**：`DRAFT / 框架已预填已验证基线，整机 24V 运动、回零、PID 与真实打印均标 PENDING（待实测）`。  
> **2026-12-08 20:08 同步口径**：近期按 **蜡头-only** 尽快收口实测；不改 R4.0 建模，最多加一款传感器，对齐拓竹 A1（开环步进+限位找平+温度 PID+ADXL 扫振），仅蜡头 `42BL343.0-22.5APro` 可选配只读磁编对照（[`2026-12-08_蜡头ADXL与闭环对齐_HANDOFF.md`](../../../20_Engineering/02_Specs_and_Electronics/2026-12-08_蜡头ADXL与闭环对齐_HANDOFF.md)）。  
> **机器序列号（Serial No.）**：`[PENDING — 贴于机架显著位置并入镜一镜到底视频]`｜**终评版本**：`Fold Mix R4.0 + 电控盒 v3`

---

## 1. 项目概况与三组模块边界

| 字段 | 内容（已定案口径） |
|---|---|
| 项目名称 | Fold Mix（折叠式模块化桌面制造平台） |
| 设计成员组别 | 第 11 组（折叠主机、XY/双 Z 运动、电控盒 v3 与上位机）× 第 8 组（蜡材活塞挤出头 / 备选 PLA 头）× 第 7 组（独立烘干理线仓） |
| 核心定位与场景 | 可折叠便携展开的桌面双模式平台：适配香薰蜡材定制成型（核心创新场景）与常规热床耗材制造 |
| 名义构建包络 | 标称 `180 × 180 × 165 mm`（热床物理板 `180 × 180 mm`；**实际可用 XY/Z 行程 `PENDING 上机实测`**） |
| 开源许可证 | 硬件衍生自 Voron/Klipper 生态之代码与配置采用 **`GPL-3.0`**；文档、图纸、照片与视频采用 **`CC BY 4.0`** |

---

## 2. 硬件清单与关键采购/自制件基线

> 完整采购与现货台账唯一事实来源：[`2026-12-03_全项目已采购与现货总台账.md`](../../../20_Engineering/04_Procurement/2026-12-03_全项目已采购与现货总台账.md)；R4.0 打印件 23 件 + 电控盒 6 件总盘点见[`2026-12-06_FoldMix打印件总盘点与入库台账.xlsx`](../../../20_Engineering/03_CAD_Models/06_打印件总盘点与入库管理/2026-12-06_FoldMix打印件总盘点与入库台账.xlsx)。

| 子系统 | 关键器件与型号 | 关键工程实测参数 / 现状 |
|---|---|---|
| **上位机 / 核心板** | `BIGTREETECH CB1 V2.2`（无 eMMC 标准版）+ `32 GB MicroSD` | V3.1.0 镜像（Debian 13 / Klipper `v0.13.0-636` / Mainsail）；`VERIFIED` 纯 5V 网络与 `can0`（`1 Mbps`） |
| **主控板 / 驱动** | `BIGTREETECH Manta M8P V2.0`（`STM32H723`）+ `TMC2209`（共 6 颗备筛，上机 4 颗） | `VERIFIED` 纯 5V CAN Bridge（`canbus_uuid: 5813e9584280`）；6×驱动与 24V `PENDING T0` |
| **工具头 CAN 板** | `BIGTREETECH EBB36 CAN V1.2.1`（`STM32G0B1`, 128 KB Flash） | `VERIFIED` 纯 5V CAN 握手（`canbus_uuid: 2ddc550f83f9`, `v0.12.0-9-gbb4711c5d`）；24V 外设短测已做（[`wax_heater_test_record.md`](../../../20_Engineering/02_Specs_and_Electronics/klipper_config_draft/wax_heater_bench_test/wax_heater_test_record.md)：`FAN2` 启停、`40 °C HE0` 铝件短测、`42BL3403` 1/4 圈）；持续带载、60 °C PID、`PB6` 与融蜡挤出 `PENDING` |
| **电源与物理急停** | 明纬 `LRS-350-24`（`24V 14.6A`）+ `C14`（`T5A`）+ 桌面 `1NC` 急停盒（无 `K1`） | 空载 `24.1 V`（12-06 实测）；带载与物理断电 `PENDING`；PE 接地 `< 0.5 Ω` `PENDING` |
| **电控外箱与散热** | 全 3D 打印双层电控盒 v3（`250×192×124 mm`）+ `2× 4010 24V` 风扇 | CAD 与引脚匹配已核实：`FAN0 PF7`（后扇吹 TMC）/`FAN1 PF9`（前扇吹 CB1），`VF0/VF1 = VIN (24V)`；转向实测 `PENDING` |
| **电机与传动** | `3× 42×42×23 mm`（两相实测 `4.3 Ω`）+ `1× 34 mm`（在途）+ 双 Z `Tr8×8` + GT2 皮带 | 3 台 23 mm 电机线圈已测；实测导程、步进电流、XY 轮齿数均 `PENDING` |
| **热床与限位** | 乐积 `180×180` 铝基热床 + 磁吸 `PEI` + `4× Omron SS-5GL2`（无 Z 探针） | 热床冷态电阻 **`4.0 Ω`**（`144 W@24V`，`max_power: 0.85` → `122.4 W`）；热床 NTC 阻值、限位实测 `PENDING` |
| **挤出工具头** | 第 8 组蜡头（`H-14` 30 mL 注射器 + `24V 30W HE0` + A1 NTC + `T8` 丝杆 + `PB6` NC + `FAN2 PA1`） | `HE0=20.6 Ω`, `TH0=81 kΩ`（12-07 测）；热端结构整改后 60 °C PID、流量与导程 `PENDING`；PLA 头状态 `PENDING` |

---

## 3. 电气接线、固件与 Klipper 配置复现索引

1. **防烧板致命操作序（复现必读）**：
   - 通 24V 电源前，必须拔除 `M8P` 与 `EBB36` 两块板的 **`USB-C` 线** 与 **`VUSB` 跳线帽**；
   - `M8P` `VF0 / VF1` 跳线帽必须横插最下行 `VIN (24V)`；`Motor1~4` 插 `VM+VBB` 与 `UART` 跳线帽，`DIAG` 留空；
   - `CAN_H / CAN_L` 两端 `120R` 跳线插上，断电总线电阻实测应约 **`58–65 Ω`**（12-07 实测 `58.5 Ω`）；屏蔽层仅电控盒端单端接 `GND`。
   - 详细图解装配手册：[`2026-12-06_电控盒v3盘点与组装指南.md`](../../../20_Engineering/03_CAD_Models/05_电控盒_双层立体全打印方案_BambuA1/2026-12-06_电控盒v3盘点与组装指南.md)。
2. **固件构建与刷写复现**：
   - `CB1`：`CB1_Debian13_Klipper_kernel7.0_20260430.img.xz`（`armbianEnv.txt` 设 `fdtfile=sun50i-h616-bigtreetech-cb1-sd.dtb`）；`/etc/network/interfaces.d/can0` 设 `1 Mbps`、`txqueuelen 1024`。
   - `M8P V2.0`：`STM32H723`、`128 KiB bootloader (0x8020000)`、`25 MHz`、`USB to CAN bridge (PA11/PA12)`、`CAN (PD0/PD1)`、`1 Mbps`；UUID = `5813e9584280`。
   - `EBB36 V1.2.1`：`STM32G0B1`、`8 MHz`、`No bootloader (0x08000000)`、`CAN (PB0/PB1)`、`1 Mbps`；UUID = `2ddc550f83f9`（留证见[`EBB36_V1.2.1_DFU刷写留证`](../../../20_Engineering/02_Specs_and_Electronics/EBB36_V1.2.1_DFU刷写留证_20261204/result.md)）。
3. **冻结配置文件清单（终评前必须填入实际 SHA-256 与冻结参数）**：
   - 主机配置：[`printer_r4_draft.cfg`](../../../20_Engineering/02_Specs_and_Electronics/klipper_config_draft/printer_r4_draft.cfg)（`SHA-256: PENDING`）
   - 工具头配置：[`toolhead_wax_draft.cfg`](../../../20_Engineering/02_Specs_and_Electronics/klipper_config_draft/toolheads/toolhead_wax_draft.cfg) / [`toolhead_pla_draft.cfg`](../../../20_Engineering/02_Specs_and_Electronics/klipper_config_draft/toolheads/toolhead_pla_draft.cfg)（`SHA-256: PENDING`）
   - 宏与自动换头：[`macros_fold_calib_draft.cfg`](../../../20_Engineering/02_Specs_and_Electronics/klipper_config_draft/macros_fold_calib_draft.cfg)、[`macros_wax_extrusion_draft.cfg`](../../../20_Engineering/02_Specs_and_Electronics/klipper_config_draft/macros_wax_extrusion_draft.cfg)、[`macros_temp_fan_linkage_draft.cfg`](../../../20_Engineering/02_Specs_and_Electronics/klipper_config_draft/macros_temp_fan_linkage_draft.cfg)、[`foldmix-head-detect.sh`](../../../20_Engineering/02_Specs_and_Electronics/klipper_config_draft/foldmix-head-detect.sh)

---

## 4. 关键标定数值与工艺参数（终评前全量填实）

| 参数项 | 对应 Klipper 键 / 位置 | 实测锁定值（未测保留 `PENDING`） | 标定方法与证据 |
|---|---|---|---:|
| `[stepper_x]` 行程与方向 | `dir_pin`, `position_max` | `PENDING` | 单轴 `FORCE_MOVE` + 限位实测 |
| `[stepper_y]` 方向与 `Y_max` | `dir_pin`, `homing_positive_dir`, `position_endstop` | `PENDING` | 澄清 R4.0 右前 `Y+` 后实测 |
| `[stepper_z]` 主 Z 轴参数 | `[stepper_z]` `rotation_distance`, `position_endstop` | `PENDING`（草案 `8` / `165`） | 手转一圈量尺 + `Z_ENDSTOP_CALIBRATE` |
| `[stepper_z1]` 副 Z 轴（禁止复制 `position_endstop`） | `[stepper_z1]` `rotation_distance`, 电机引脚, `endstop_pin` | `PENDING`（草案 `8` / `^PF1`） | 手转量尺 + 左右限位开关物理齐平 |
| `YZ` 折叠复位 Skew | `SKEW_PROFILE SAVE=hinge_yz_baseline` | `PENDING` | `AC/BD/AD` 测量 + 10 次折叠离散度 |
| `[heater_bed]` PID & 限功 | `max_power`, `pid_Kp/Ki/Kd` | `max_power: 0.85`（`4.0 Ω`）；PID `PENDING` | 60 °C `PID_CALIBRATE` |
| 蜡头 `HE0` PID & 保护 | `pid_Kp/Ki/Kd`, `[verify_heater extruder]` | `PENDING`（禁止关闭 `verify_heater`） | 40 °C 耦合门禁 + 60 °C `PID_CALIBRATE` |
| 挤出导程与材料配方 | `[extruder] rotation_distance`, 温度/速度/回抽 | `PENDING` | 活塞推进实测 + 线段标定表 |

---

## 5. 标准上机操作流与自写 G-code 复现步骤（Playbook）

1. **展开与锁止**：展开左右立柱至机械限位，插入双侧橙色无螺钉挡片（`20C`），目视 `XT30(2+2)` 与 CAN 线束无卡滞。
2. **上电检查**：确认 220V 急停盒处于旋出导通位，插入带 `30 mA` 漏保插座，待 Mainsail（`http://10.117.16.1/`）显示 `state: ready`。
3. **回零与加载 Skew**：执行 `FOLD_UNFOLD_CALIBRATE`（`G28` 双 Z 上限位自动调平 → 加载 `hinge_yz_baseline`）。
4. **场景 G-code 生成与打印**：
   - 生成脚本仓库路径与版本：`[PENDING — 填入 GH/Python 脚本路径、参数快照与输入几何]`
   - 唯一冻结 `.gcode` 文件名与 SHA-256：`[PENDING]`
   - 一键打印与结束复位流程：`[PENDING — 说明调取 PRINT_START → 场景打印 → WAX_STOP_RELIEF → SET_SKEW CLEAR=1]`
5. **收纳折叠**：降温 `< 40 °C` 后执行停机卸压、关闭风扇并拔电，拔出 `20C` 挡片折叠回缩（严禁在高温或通电运动下强行折叠）。

---

## 6. 实机图集与复现踩坑备忘（终评前补拍嵌入）

- `[ ] 整机展开工作态全景照`（清晰露出序列号牌、电控盒 v3、急停盒、第 7/8 组接口）
- `[ ] 电控盒 v3 内部最终接线与跳线实拍`（`VF0/VF1` `24V`、`VUSB` 拔除、`120R` 插上）
- `[ ] 校准件与真实场景成品对比照`
- **前人踩坑提醒（供复现组避坑）**：① `VUSB` 未拔上 24V 必烧口；② `EBB36` 供电 `GND` 虚接会诱发 CAN 超时；③ 蜡头不锈钢套未加铝抱箍/硅脂会导致外表面严重热滞后（`12.9 °C`）；④ `PLUNGE_MM` `LEAD` 仅影响回显脉冲，真实挤出永远以 `[extruder] rotation_distance` 为准。
