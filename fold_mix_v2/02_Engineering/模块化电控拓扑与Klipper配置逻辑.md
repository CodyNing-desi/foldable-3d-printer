# Fold Mix v2.0 模块化电控拓扑与 Klipper 配置逻辑

> 版本：2026-12-03 / v2.1（`2026-12-03` 已同步取消 `K1` 继电器，统一外置双层电控盒 `250×192×124 mm` 与无 K1 极简配电口径）  
> 适用平台：Fold Mix 桌面折叠制造平台（主机 Manta M8P V2.0 + CB1 V2.2 / 打印头 EBB36 CAN V1.2 / 独立备料站外设）  
> 状态说明：本文件定义 v2.1 电控系统架构、物理急停/软件折叠联锁逻辑与 Klipper 固件配置逻辑（当前架构为 `DECIDED`，具体引脚号、UUID、偏置与加速度阈值须在装机后实测校准，当前标记为 `TARGET/TBD`）。  
> **2026-12-03 基线对齐**：已取消原定 `24V 安全继电器 K1` 方案；主机电源改由外置双层全打印电控盒（`250×192×124 mm`）收纳，220V 侧经 `C14`（`T5A` 慢断）与经后壁 `Ø16 mm` 孔（已定稿改用 3D 打印两片式防拉脱压线塞 `Part 6` + 盒内止退固定，无需外购 `PG9`）引出的桌面急停 `NC` 常闭物理断开，24V 侧采用电源 3 组原生端子星形直供 `M8P`（复用板载插片保险丝）及打印头直插 `5A`（兼可 `7.5A`）保险丝；双柱微动开关改接入 `M8P` GPIO 执行 Klipper 软停机联锁。详见 [`参数基线与验证计划_v2.1_R2.9统一版.md`](参数基线与验证计划_v2.1_R2.9统一版.md) 及 [`../03_CAD_Models/05_电控盒_双层立体全打印方案_BambuA1/README.md`](../03_CAD_Models/05_电控盒_双层立体全打印方案_BambuA1/README.md)。  
> **2026-12-07 R4.0 同步说明**：当前主线已切至 **Fold Mix R4.0 + 电控盒 v3**——整机**无 Z 探针**且 R4.0 暂未设柱脚互锁微动座（物理急停以 220V 桌面急停盒为准），双 Z 改为立柱中上部独立上限位回零找平。现行电控基线与五阶段联调路线见 [`参数基线与电控联调路线_R4.0_v3.0.md`](参数基线与电控联调路线_R4.0_v3.0.md)，现行整机配置草案见 [`klipper_config_draft/printer_r4_draft.cfg`](klipper_config_draft/printer_r4_draft.cfg)。

---

## 1. 电控架构改版背景与核心原则

v1.0 方案采用 `Hirose HR10 12 芯` 硬连线直驱打印头，存在三大工程风险：（1）两路加热 + 两路测温 + 4 线步进电机刚好占满 12 芯，**无独立接地与扩展余量**；（2）单触点目录额定仅 2 A，双温区加热与电机并跑时温升与降额风险高；（3）12 芯粗线束弯折刚度大，不适配龙门 90° 后倒 + 196 mm 回抽折展包络。

v2.0 全面转向 **Klipper + CAN-bus 模块化总线架构**：
- **驱动与加热下沉**：将挤出电机驱动（TMC2209）、温控 MOS、测温采集（NTC/PT1000）与加速度计（ADXL345）全部下沉至各打印头本地 CAN 工具板。
- **机身至打印头仅留 4 芯**：`24V`、`GND`、`CAN_H`、`CAN_L`，经 [Amass XT30(2+2)](https://evelta.com/amass-xt30-2-2-fgb-xt30-2-2-pb-mgb-connector-plug-male-female/) 混合快插完成机械与电气同步快换。
- **硬件级折叠安全互锁**：不依赖软件兜底，双立柱展开位硬定位座串联微动开关，物理切断动力与加热供电回路。

---

## 2. 系统电控拓扑与配电架构

### 2.1 整机电气拓扑图

```text
[AC 220V 市电] ──> [C14 三合一(T5A慢断, 独立PE线压接LRS FG)] ──(AC/L火线经Part6防拉塞出盒串桌面急停NC[≥10A/250V核验])──> [Mean Well LRS-350-24 (外置双层盒下层)]
                                                                                                                       │ 24V DC / 14.6A / 350W (长期目标 ≤ 280W)
                   ┌───────────────────────────────────────────────┬───────────────────────────────────────────────────┴──────────────────────┐
                   │ (支路1: 14AWG 直插M8P板载保险)                │ (支路2: 14AWG 直插M8P热床保险)                                             │ (支路3: 16AWG + 5A直插保险丝座)
                   ▼                                               ▼                                                                          ▼
     [Manta M8P V2.0 POWER / MOTOR_POWER]                    [M8P BED_IN]                                                          [4芯脐带线 24V_TOOL] ──┐
      ├── Motor1: X / Motor2: Y / Motor3-4: 双Z (TMC2209)     └── BED_OUT: 180×180 热床 (≤125W核定)                                                        │
      ├── [GPIO限位口 ^!PF0] <── [左柱微动NO] ──串联── [右柱微动NO] (Klipper软停机联锁)                                                                     ├──> [XT30(2+2) 快插]
      ├── [120Ω CAN终端] ──(24AWG双绞屏蔽线 CAN_H / CAN_L)────────────────────────────────────────────────────────────────────────────────────────────────┘         │ (冷态断电快换)
      ├── [后置CAN扩展口] ──> [第7组独立备料站外设 (ESP32 + SHT30 + PTC)]                                                                                             ▼
      └── [右壁I/O窗口] ──> TF卡 / USB-C / LAN 调试直插口                                                                                              [打印头本地 CAN 工具板]
                                                                                                                                                       • 蜡材头: EBB36 CAN V1.2 (120Ω, 30W单区)
                                                                                                                                                       • PLA 头: EBB36 CAN V1.2 (120Ω)
```

### 2.2 核心器件空间与功率校核

| 模块 | 选型参考 | 关键尺寸 / 规格 | 空间布局与工程约束 | 状态 |
|---|---|---|---|---|
| 开关电源 | Mean Well `LRS-350-24`（实购在手，替换原 `UHP-200-24` 假设） | `215 × 115 × 30 mm`，24 V / 14.6 A / 350 W，带风扇散热 | 箱内落位、风道与 R2.9 横置 Y 电机/桥座避让 **`TBD`（待机械负责人结合 R2.9 复核定稿）** | `VERIFIED`（实物铭牌） / `TBD`（装机落位） |
| 主控 + 上位机 | [BIGTREETECH Manta M8P V2.0](https://global.bttwiki.com/M8P-V2_0.html) + **`CB1 V2.2`（标准 TF 卡版，无 eMMC）** | `170 × 102.7 mm`，STM32H723，8 驱动位，原生 CAN；已配 32 GB MicroSD 启动卡 | 置于右舱下层隔离干区；须预留 **`SOC-CARD` TF 卡插拔空间**、散热片高度与 2.4G 天线走位，右舱落位 **`TBD`（待与机械复核 R2.9）** | `VERIFIED`（拆机实拍） / `TBD`（装机与点亮） |
| 4 芯快插 | [Amass XT30(2+2)](https://bharatskytech.com/product/amass-xt3022-female-connector-xt3022-f-g-b-drone-connectors/) | 2 电源（15 A 连续 / 20 A 峰值）+ 2 信号，500 V DC，UL94-V0 | 安装于 MGN12H 换头背板顶部/冷侧；严禁带电热插拔，温升验证见 V2 | `VERIFIED`（规格） / `TBD`（V2 实测） |
| 蜡头工具板 | [BIGTREETECH EBB36 CAN V1.2](https://global.bttwiki.com/EBB%2036%20CAN.html) | `51.5 × 37 mm`，STM32G0B1 + TMC2209 + ADXL345 + MAX31865（单温区暂闲置） | `HE0` 最大 5 A、`FAN1 (PA0)` / `FAN2 (PA1)` 最大 1 A、**单板总电流 < 6 A**；单棒 `24V 30W` 满载 `< 2.0 A` | `VERIFIED`（规格） / `TARGET`（装机） |
| PLA 头工具板 | [BIGTREETECH EBB36 CAN V1.2](https://global.bttwiki.com/EBB%2036%20CAN.html) | `51.5 × 37 mm`，STM32G0B1 + TMC2209 + ADXL345 | 适配轻量挤出头（36 圆电机或背板转接），驱动热端加热、喉管/吹料风扇与限位 | `VERIFIED`（规格） / `TARGET`（装机） |

---

## 3. 接线定义、蜡头单温区功率分配与硬件互锁回路

### 3.1 `XT30(2+2)` 4 芯快插与脐带线定义

| 触点位置 | 信号名称 | 线规与材质建议 | 额定电流 / 电气要求 | 备注 |
|---|---|---|---|---|
| **P+（粗针正极）** | `24V_TOOL` | 机身侧 `16–18 AWG` 高柔硅胶线（红）；喷头侧成品线 `20 AWG` | 负载 `< 2.0 A`（插头额定 15 A 连续，留足降额） | 经主机端 `5A` 保险丝直出 |
| **P-（粗针负极）** | `GND_TOOL` | 机身侧 `16–18 AWG` 高柔硅胶线（黑）；喷头侧成品线 `20 AWG` | 与主机 24 V 负极共地 | 严禁反接 |
| **S1（细针 1）** | `CAN_H` | `22–24 AWG` 双绞线（喷头侧成品线为 `24 AWG`） | 1 Mbps 波特率，两端各接 120 Ω 终端电阻 | 焊入 `XT30(2+2)` 前须万用表实测通断 |
| **S2（细针 2）** | `CAN_L` | `22–24 AWG` 双绞线（喷头侧成品线为 `24 AWG`） | 与 `CAN_H` 组成差分对 | 过铰链轴心处留圆弧 Service Loop |

> **喷头侧成品屏蔽线规范**：第 8 组喷头侧采用带屏蔽网的成品线，一端直插 `EBB36` 的 `Molex` 接口，另一端引出红、黑、蓝、白四根散线及一根屏蔽裸线（`20 AWG` 电源 + `24 AWG` 信号）。焊入 `XT30(2+2)` 前**严禁按线色盲焊**，必须用万用表对照 `EBB36` 引脚逐芯实测通断；**屏蔽裸线采用单端接地**（仅接至主机电控盒端 `GND`，喷头端悬空绝缘），避免形成地环路干扰 CAN 通信。
>
> **走线规范**：严禁在龙门 90° 翻转轴心使用硬质工程拖链硬折。4 芯脐带线在右柱铰链旋转中心做直径 ≥ 35 mm 的圆弧过渡环（Service Loop），随后沿 L300 滑轨外侧槽走低高度柔性拖链入箱体右舱下层干区。

### 3.2 蜡头单温区闭环驱动与安全约束（`EBB36 CAN V1.2`）

根据 [BIGTREETECH EBB36 CAN V1.2 手册](https://global.bttwiki.com/EBB%2036%20CAN.html)，`EBB36 CAN V1.2` 提供 1 路大电流加热口（`HE0`，最大 5 A）、2 路 PWM 风扇口（`FAN1 = PA0` / `FAN2 = PA1`，各最大 1 A）及 `TH0` 100K NTC 测温口（板载 `MAX31865` 暂闲置），**全板总电流须 < 6 A**。蜡材活塞头最终采用**单温区闭环方案**：

- **单温区加热与测温**：仅使用 `1` 根 **`24V 30W` 加热棒**接入 `HE0`（`EBBCan:PB13`，额定电流约 `1.25 A`），搭配拓竹 A1 热敏电阻（`100K NTC 3950`）接入 `TH0`（`EBBCan:PA3`，Klipper `Generic 3950`），无第二路温控；正常工作上限 **`65 °C`**，Klipper `max_temp` 硬停机阈值设为 **`75 °C`**（预留 `10 °C` PID 超调余量）。
- **电机驱动、原点限位与风扇**：NEMA17 步进电机（`42BL343.0-22.5APro`）直插 `EBB36` 板载 `TMC2209` 开环控制，驱动 `T8×2` 丝杆（导程 `2 mm`，`rotation_distance: 2.0`）；活塞原点轻触限位开关采用**常闭（NC）**接法直插 `EBB36` `Endstop` 口相邻的 **`GND` + `PB6`**（以 `[gcode_button wax_plunger_home]` 监测，`pin: ^EBBCan:PB6`）；`4010` 24V 风扇接 `EBB36` **`FAN2`（`EBBCan:PA1`）**。
- **热床分工边界**：热床物理接在主机 `Manta M8P V2.0` 上，热床控温归主机侧统筹，蜡头配置文件不涉全局与热床定义（切换蜡头宏 `APPLY_HEAD_PROFILE_WAX` 强制执行 `M140 S0` 关闭热床）。
- **整头峰值电流核算**：`24V 30W` 加热棒（`1.25 A`）+ `TMC2209`（母线折算约 `0.4 A`）+ 逻辑与风扇（约 `0.2 A`）**< 2.0 A**，与喷头侧 `20 AWG` 线缆及 `XT30(2+2)` 匹配良好。

### 3.3 安全切断与折叠展开位软联锁回路（无 K1 简化基线）

> **设计变更记录（2026-12-03 已核定）**：原方案拟增设的 `24V 安全继电器 K1` 已在团队讨论后取消，改为以下极简两级架构（并明确区分物理断电与软件联锁的安全边界）：

1. **物理级紧急切断（220V 交流侧硬件断电）**：
   - 桌面独立急停盒（`78×72×65 mm`，选用 **NC 常闭触点**）通过电控盒后壁 `Ø16 mm` 孔配合 **3D 打印两片式防拉脱压线塞（`Part 6` + 盒内止退固定，无需外购 `PG9`）** + `RVV 2×0.75~1.0 mm²` 双层护套线直接串入 **`C14 开关` → `LRS-350-24 AC/L` 火线**。
   - 拍下急停开关即物理切断整机 220V 输入（运动、热床、工具头及主控同步失电停机；旋回急停前**须先关闭电源插线板或确认复位安全**，防热机状态误动作）；下单/接线前须由客服或实物丝印确认急停 `NC` 触点额定电流 **`≥ 10 A / 250 V AC`**。
2. **折叠展开位软件联锁（双柱 `SS-5GL2` 串联进 M8P GPIO）**：
   - 在左右 2020 立柱展开定位处串联安装 `2 × SS-5GL2 (NO)` 微动开关，接入 `Manta M8P` 闲置限位口（如 `^!PF0`），由 Klipper `[gcode_button fold_interlock]` 实时监测：折叠状态或松锁瞬间自动执行停机/禁止运动加热（注意：**未接 K1 时该回路属于软件级联锁，不能替代物理急停**）。
3. **24V 星形 3 路配电与保险丝划分**：
   - 利用 `LRS-350-24` 原生 3 组 `+V / -V` 端子独立星形引出：`POWER/MOTOR_POWER`（`14AWG`，受 M8P 板载保险保护）、`BED_IN`（`14AWG`，受 M8P 热床独立板载保险保护）、`24V_TOOL`（`16AWG` 串接 **`5A`**（兼可 `7.5A`）汽车直插保险丝保护喷头侧 `20AWG` 线缆及 `XT30(2+2)`）。
   - 整机长期总功率控制目标 **`≤ 280 W`（电源 80% 降额线）**：实购热床到货须用万用表测量冷态电阻 $R$，若实测功率 $P = 576/R > 125\text{ W}$ 则必须在 Klipper `[heater_bed]` 中设置 `max_power` 限幅至 `≤ 125 W`。

### 3.4 主机后侧壁备料站扩展通信口

在主机后侧壁预留 1 个 4 芯航空/工业快插（如 GX12-4 或 Molex Micro-Fit 4-pin），用于与第 7 组独立备料站（自带独立电源，不占用主机驱动位）联动：
- **Pin 1**：`CAN_H`（或 `RS485_A`）
- **Pin 2**：`CAN_L`（或 `RS485_B`）
- **Pin 3**：`GND_ISO`（信号参考地）
- **Pin 4**：`AUX_SYNC / READY`（备料站温控就绪干接点或备用）

---

## 4. 模块自动识别与 Klipper 固件配置架构

### 4.1 配置文件目录结构

采用主从分层 Include 架构，避免每次换头手动改 `printer.cfg`：

```text
~/printer_data/config/
├── printer.cfg                 # 主机骨架：Manta M8P V2.0、X/Y/双Z、热床、互锁按钮、基础运动学
├── macros_fold_calib.cfg       # 折叠展开自检：Z_TILT_ADJUST、SET_SKEW 标定与加载
├── macros_wax_extrusion.cfg    # 蜡材活塞头专用：关 PA、启动预压、停机/空移定量回抽卸压
├── toolhead_active.cfg         # 由上电自检脚本自动软链接指向 pla 或 wax 配置
├── toolheads/
│   ├── toolhead_pla.cfg        # PLA 头 CAN UUID、单温区热端、Input Shaper、Y 偏置 -12 mm、软限位
│   └── toolhead_wax.cfg        # 蜡材头 CAN UUID、单温区 30W 加热棒、T8x2 活塞与原点限位、Y 偏置 -39 mm
```

### 4.2 上电自动识别打印头逻辑（CAN UUID 方案）

由于两套打印头各自搭载独立的 EBB CAN 工具板，其 STM32 芯片出厂自带全球唯一 12 位十六进制 `canbus_uuid`：
1. **断电换头 → 上电开机**：CB1 启动后，在 `klipper.service` 启动前由 systemd Oneshot 脚本（`foldmix-head-detect.sh`）调用 `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0` 扫描在线节点。
2. **自动匹配与软链接切换**：
   - 检出 `UUID_PLA` → `ln -sf toolheads/toolhead_pla.cfg toolhead_active.cfg`；
   - 检出 `UUID_WAX` → `ln -sf toolheads/toolhead_wax.cfg toolhead_active.cfg`；
   - 未检出任何头（冷态收纳/空载状态）→ 链接至安全空载配置 `toolhead_none.cfg`（禁止加热与挤出，仅允许检修与回零检查）。
3. **备选兜底（识别电阻方案）**：若后续开发无 MCU 的轻量被动执行器，可在工具座预留 1 路 ADC 识别脚，通过不同上拉分压电阻区分模块类型。

---

## 5. 核心 Klipper 配置逻辑与宏模板

> **注意**：下方引脚编号（如 `PF0`、`EBBCan:PB13`）为基于 Manta M8P V2.0 与 EBB36 CAN V1.2 官方原理图的**工程配置模板**，装机通电前必须对照实物丝印逐一复核；Klipper 主机与工具板固件统一对齐 `v0.13.0-636`、CAN 速率 `1 Mbps`，工具头配置仅声明 `[mcu EBBCan]` 及其所属外设，不写全局与 X/Y/Z/热床段。

### 5.1 折叠展开自动标定（双独立 Z 调平 + YZ 垂直度 Skew 补偿）

> **R4.0 替代提示（2026-12-07）**：下方 `[z_tilt]` 与 `probe:z_virtual_endstop` 为 R2.9 历史模板；Fold Mix R4.0 已确认无 Z 探针，改用 [`klipper_config_draft/printer_r4_draft.cfg`](klipper_config_draft/printer_r4_draft.cfg) 中的双 Z 独立上限位回零（`PF2`/`PF1`）及 [`klipper_config_draft/macros_fold_calib_draft.cfg`](klipper_config_draft/macros_fold_calib_draft.cfg)。

每次展开龙门并锁紧 M6 压紧件后，必须执行一次 `FOLD_UNFOLD_CALIBRATE` 宏：

```ini
# === printer.cfg 片段：双独立 Z 轴与 Z_TILT ===
[stepper_z]                     # 左立柱 2020 Z 电机 (Motor3)
step_pin: PB8
dir_pin: PB7
enable_pin: !PE0
microsteps: 16
rotation_distance: 8            # 按实际丝杆导程核对 (TARGET)
endstop_pin: probe:z_virtual_endstop
position_min: -2.0
position_max: 165               # 动态受当前头软限位约束

[stepper_z1]                    # 右立柱 2020 Z 电机 (Motor4，独立驱动)
step_pin: PB4
dir_pin: PB3
enable_pin: !PB6
microsteps: 16
rotation_distance: 8

[z_tilt]
# R2.7–R2.9 实测双 Z 电机/丝杆轴心位于 X ±103 mm（两丝杆中心距 206 mm，而非 2020 立柱中心距 270 mm）
# 按 180 mm 热床原点在左前角 (X=0..180, 床心 X=90) 换算；实际取值待机械确认 R2.9 最终床零点坐标后实填 (TARGET)
z_positions:
    -13, 90
    193, 90
points:
    20, 90
    160, 90
speed: 80
horizontal_move_z: 8
retries: 5
retry_tolerance: 0.02           # 消除折叠复位 ≤0.5 mm 的 X 梁左右倾角

[skew_correction]               # 用于补偿 90° 翻转铰链的固定 YZ 垂直度倾角

# === macros_fold_calib.cfg ===
[gcode_button fold_interlock]
pin: ^!PF0                      # 接安全继电器 K1 辅助状态反馈触点
press_gcode:
    RESPOND TYPE=echo MSG="Fold Mix: 龙门展开互锁已锁紧，动力与加热允许使能。"
release_gcode:
    RESPOND TYPE=error MSG="Fold Mix SAFETY: 检测到龙门互锁断开！强制停机！"
    M112

[gcode_macro FOLD_UNFOLD_CALIBRATE]
description: 每次折叠展开锁紧后执行：回零 -> 双Z调平 -> 加载铰链 YZ Skew 矩阵
gcode:
    G28
    Z_TILT_ADJUST
    G28 Z
    SKEW_PROFILE LOAD=hinge_yz_baseline
    RESPOND TYPE=echo MSG="展开标定完成：已消除 X 梁倾斜并加载 YZ 垂直度补偿。"
```

> **YZ 垂直度 Skew 标定方法**：首次装配锁紧后，用标准直角尺/标定块打印或打表测得 YZ 平面固定倾角（AC、BD、AD 三边长），执行 `CALC_MEASURED_SKEW` 与 `SKEW_PROFILE SAVE=hinge_yz_baseline` 固化至 `printer.cfg`；后续每次展开自动加载，只需机械复位偏差 ≤ 0.5 mm（V1 判据）即可由软件兜底。
>
> **R2.9 运动学输入与软限位提醒（待与机械负责人会签实数）**：
> - **Z 轴**：`rotation_distance` 须按双 Z 实购丝杆导程实填（当前 `8` 仅为占位）；`position_max` 须核对 R2.2/R2.3 报告中相对工作位 `+177 mm` 处 X 拖链托板后翻边与柱顶轴承座的干涉是否已闭环。
> - **Y 轴**：R2.9 横置 Y 传动在 `-90..+90 mm` 窗口内无刚性干涉，触发片在 `-90.5 mm` 碰回零开关触点，右滑座在 `-94.1 mm` 碰开关本体（超程余量仅 `3.6 mm`，回零速度务必调低并实机核对）；蜡盘配置下 `-76.6 mm` 处右侧弹片与回抽驱动法兰存在干涉，须纳入 `toolhead_wax.cfg` 软限位保护。
> - **X 轴**：R2.7 含薄 Z 电机凹槽的加宽立柱内缘伸至 `X ±80.15 mm`（电机高度处两柱间净宽约 `160.3 mm`），有效 X 软限位须结合喷嘴偏置与立柱避让高度和机械共同确认。

### 5.2 分头动力学切换、喷嘴 XY 偏置与动态软限位

```ini
# === toolheads/toolhead_pla.cfg ===
[mcu EBBCan]
canbus_uuid: <TBD_PLA_EBB36_UUID>

[adxl345]
cs_pin: EBBCan:PB12
spi_software_sclk_pin: EBBCan:PB10
spi_software_mosi_pin: EBBCan:PB11
spi_software_miso_pin: EBBCan:PB2

[input_shaper]
# PLA 轻量头独立扫频参数 (实测后替换)
shaper_type_x: mzv
shaper_freq_x: 55.0             # TARGET
shaper_type_y: mzv
shaper_freq_y: 45.0             # TARGET

[gcode_macro APPLY_HEAD_PROFILE_PLA]
description: 加载 PLA 头动力学上限、XY 偏置与软限位
gcode:
    SET_VELOCITY_LIMIT VELOCITY=150 ACCEL=2500 SQUARE_CORNER_VELOCITY=5.0
    # v1 CAD 参考：PLA 喷嘴相对原床中心偏前 12 mm（装机实测后更新）
    SET_GCODE_OFFSET X=0.0 Y=-12.0 Z=0.0 MOVE=0
    RESPOND TYPE=echo MSG="已切换至 PLA 验证头配置 (Y_offset=-12mm, MaxAccel=2500)。"
```

```ini
# === toolheads/toolhead_wax.cfg (EBB36 CAN V1.2) ===
[mcu EBBCan]
canbus_uuid: <TBD_WAX_EBB36_UUID>

[adxl345]
cs_pin: EBBCan:PB12
spi_software_sclk_pin: EBBCan:PB10
spi_software_mosi_pin: EBBCan:PB11
spi_software_miso_pin: EBBCan:PB2

[input_shaper]
# 满载蜡材活塞头质量显著增大，必须单独扫频保存低频整形参数
shaper_type_x: ei
shaper_freq_x: 28.0             # TARGET (实测后替换)
shaper_type_y: mzv
shaper_freq_y: 32.0             # TARGET (实测后替换)

[extruder]
# 第 8 组 NEMA17 + TR8×2 丝杆活塞驱动 (导程 2 mm)，直插 EBB36 板载 TMC2209 开环控制
step_pin: EBBCan:PD0
dir_pin: EBBCan:PD1
enable_pin: !EBBCan:PD2
microsteps: 16
rotation_distance: 2.0          # T8 丝杆导程 2 mm/rev
nozzle_diameter: 1.350          # 候选 1.20 / 1.35 mm
filament_diameter: 16.000       # 短筒内径 Ø16 mm
heater_pin: EBBCan:PB13         # 单温区 24V 30W 加热棒 (HE0)
sensor_type: Generic 3950       # 拓竹 A1 热敏电阻 (100K NTC 3950)
sensor_pin: EBBCan:PA3          # TH0 (板载 MAX31865 暂闲置)
control: pid                    # TARGET (60 C 台架 PID 整定)
pid_Kp: 20.0
pid_Ki: 1.0
pid_Kd: 80.0
min_temp: 5
max_temp: 75                    # 正常工作上限 65 C，留 10 C 超调余量触发急停
min_extrude_temp: 38
pressure_advance: 0.0           # 强制关闭常规 Pressure Advance！

[tmc2209 extruder]
uart_pin: EBBCan:PA15
run_current: 0.800              # TARGET (台架复核温升)
stealthchop_threshold: 999999

[fan_generic wax_cooling_fan]
# 4010 24V 风扇接 EBB36 CAN V1.2 FAN2 (PA1)；注：FAN1 为 PA0
pin: EBBCan:PA1

[gcode_button wax_plunger_home]
# 活塞原点常闭 (NC) 轻触限位开关：直插 EBB36 Endstop 座相邻的 GND + PB6
# 上拉 ^PB6：未触发(闭合接地)读为 RELEASED，触发(或断线)断开读为 PRESSED
pin: ^EBBCan:PB6
press_gcode:
    RESPOND TYPE=echo MSG="WAX_PLUNGER_HOME: plunger reached home switch (NC opened)."
release_gcode:
    RESPOND TYPE=echo MSG="WAX_PLUNGER_HOME: plunger left home switch (NC closed)."

[gcode_macro APPLY_HEAD_PROFILE_WAX]
description: 强制限速限加、加载蜡头 XY 偏置与冷床围边/M08 排料盒避让软限位
gcode:
    # 蜡头质量大且重心偏前，强制限速限加防止失步与过冲
    SET_VELOCITY_LIMIT VELOCITY=40 ACCEL=350 SQUARE_CORNER_VELOCITY=2.0
    SET_PRESSURE_ADVANCE ADVANCE=0.0
    # v1 CAD 参考：蜡头喷嘴相对床心偏前 39 mm（装机实测后更新）
    SET_GCODE_OFFSET X=0.0 Y=-39.0 Z=0.0 MOVE=0
    # 蜡材模式强制关闭热床加热
    M140 S0
    RESPOND TYPE=echo MSG="已切换至蜡材活塞头配置 (PA=0, MaxAccel=350, Y_offset=-39mm, 热床已关闭)。"
```

> **动态软限位保护（防撞冷床围边与 M08 排料盒）**：在 `toolhead_wax.cfg` 中将 `[stepper_x]` / `[stepper_y]` 的有效打印软限位覆盖收紧至扣除冷床防溢围边与床角 M08 排料盒后的安全矩形（目标 `150 × 150 mm`，精确坐标待 v2.0 CAD 重跑与实机标定后填入）；排料动作仅允许通过专用宏 `WAX_PURGE_AT_M08` 以低速抬 Z 越过围边后进入 M08 盒上方执行。

### 5.3 蜡材活塞头挤出控制宏（关闭 PA + 预压 + 定量回抽卸压）

相变蜡材在半熔融态具有明显触变性与可压缩气泡，且 TR8×2 梯形丝杆存在机械背隙，常规 FDM 的 Pressure Advance 会引发高频加减速震荡与滴漏。因此强制关闭 PA，改用**启动预压 + 空移/停机定量回抽卸压**宏：

```ini
# === macros_wax_extrusion.cfg ===
[gcode_macro WAX_PRIME_PRELOAD]
description: 启动前定量预压，消除 TR8×2 丝杆背隙并建立稳定腔压（在 M08 排料盒上方执行）
gcode:
    {% set preload_mm = params.PRELOAD|default(0.6)|float %}   # TARGET: 丝杆轴向推进量 (mm)
    {% set speed_mm_s = params.SPEED|default(1.5)|float %}
    SET_PRESSURE_ADVANCE ADVANCE=0.0
    M83                                                         # 挤出机相对坐标模式
    G1 E{preload_mm} F{speed_mm_s * 60}
    G4 P800                                                     # 静置 0.8s 观察喷嘴出丝连续性
    RESPOND TYPE=echo MSG="蜡头预压完成 (推进 {preload_mm} mm)。"

[gcode_macro WAX_TRAVEL_DEPRESSURIZE]
description: 空移前快速定量回抽卸压，抑制跨区空移滴蜡（切片机 Retraction 钩子调用）
gcode:
    {% set retract_mm = params.RETRACT|default(0.45)|float %}   # TARGET: 实测整定
    {% set speed_mm_s = params.SPEED|default(6.0)|float %}
    M83
    G1 E-{retract_mm} F{speed_mm_s * 60}
    G4 P150                                                     # 短暂泄压等待

[gcode_macro WAX_TRAVEL_RECOVER]
description: 空移到位后恢复腔压（切片机 Unretract 钩子调用）
gcode:
    {% set recover_mm = params.RECOVER|default(0.42)|float %}   # 略小于回抽量以防起笔堆料
    {% set speed_mm_s = params.SPEED|default(3.0)|float %}
    M83
    G1 E{recover_mm} F{speed_mm_s * 60}

[gcode_macro WAX_STOP_RELIEF]
description: 停机、暂停或换筒前强制大幅回退卸压，严禁带压拔出快退销
gcode:
    {% set relief_mm = params.RELIEF|default(2.0)|float %}
    M83
    G1 E-{relief_mm} F360
    M400
    RESPOND TYPE=echo MSG="已完成停机卸压回抽 ({relief_mm} mm)，可安全移动至停靠位。"
```

---

## 6. 装机前电气与固件验收检查清单

1. **互锁优先检查**：不插打印头、不接加热负载，先用万用表通断档验证左右柱展开互锁串联回路，确认任一侧松开 1 mm 即刻断开 K1 线圈。
2. **CAN 终端电阻检查**：断电状态下测 `XT30(2+2)` 的 `CAN_H` 与 `CAN_L` 间直流电阻应为 **60 Ω**（主板端 120 Ω ∥ 工具板端 120 Ω）。
3. **V2 通流与抗干扰测试**：先用模拟单温区满功率负载跑通 30 分钟温升（< 15 °C）与 CAN 零丢包测试，再接入真实蜡头。
4. **蜡头热失控保护**：确认 Klipper `[verify_heater extruder]` 已启用，正常目标温区 ≤ `65 °C`、`max_temp` 硬上限锁死在 `75 °C`。
