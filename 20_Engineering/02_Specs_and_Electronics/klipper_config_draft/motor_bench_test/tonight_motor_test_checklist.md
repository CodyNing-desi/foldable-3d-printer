# Fold Mix R4.0 明早电机与电控盒台架实测记录框架（2026-12-08 · T0 / T1）

> **调度说明**：原 12-07 晚间台架测试因电控盒 v3 装配未完，顺延至 **2026-12-08 明早**执行；**严禁在未完成 `T0-1` 冷态终检前通 24V**。  
> **测试日期**：`2026-12-08 ~ 2026-12-09`　**记录人**：现场负责同学 / AI 协同　**终评 / 目标**：`12.18` 终评 / `12.11` 组内收口

---

## 0. 关键避坑与前置核验结论（开工前必看）

1. **防断连卡死红线（`deploySafe` vs `rollback`）**：只接主机 `M8P`、不接喷头 `EBB36` 时，首上电及收尾请执行 **`deploy_motor_bench_cb1.ps1 -Action deploySafe`**（双节点 `CB1 + M8P` `kinematics: none`），**严禁误跑 `-Action rollback`**（远端三节点基线含 `EBBCan`，不接蜡头会卡在 `MCU 'EBBCan' shutdown: Unable to connect`）。同时 `deploySafe` 还可清掉第 8 组测试残留的 `printer.cfg`。
2. **双 `4010` 盒扇 CAD vs 引脚核验结论（`100% MATCH`，已补入台架配置）**：
   - 核对 [`generate_dual_tier_box.py`](../../../03_CAD_Models/05_电控盒_双层立体全打印方案_BambuA1/03_参数化源码/generate_dual_tier_box.py) 与官方 [`m8p_v2_0_pin.webp`](m8p_v20_wiring_ref/m8p_v2_0_pin.webp)：后扇（CAD 标 `Fan 1 -> TMC`，`Y=115, Z_rel=22`）直吹 `TMC2209` 散热片，接 **`FAN0 (PF7)`**；前扇（CAD 标 `Fan 2 -> CB1`，`Y=67, Z_rel=22`）直吹 `CB1`，接 **`FAN1 (PF9)`**；`VF0/VF1` 跳线必须**横插在最下面一行 `VIN (24V)`**。
   - 现已将 `[fan_generic box_fan_tmc]`（`PF7`）、`[fan_generic box_fan_cb1]`（`PF9`）写入 `printer_safe_kinematics_none.cfg`（含 `CB1_CPU` / `M8P_MCU` 传感器）、`printer_bench_stageA_single_x.cfg` 与 `printer_bench_stageB_4axis.cfg`；`stageA`/`stageB` 亦新增纯 ASCII 宏 **`BENCH_FANS_ON`** / **`BENCH_FANS_OFF`**（注：`safe` 下需用 Mainsail 风扇滑条手控；`RESTART` 后风扇默认归零，测电机前请先开风扇；`BENCH_OFF` 仅断电机 `M84`，不自动关风扇）。
3. **绝对安全边界**：
   - 本表所有实测均在**空载桌面/盒内**执行，**`stageA`/`stageB` 严禁执行 `G28`**（`stageB` 已内置 `[gcode_macro G28]` `action_raise_error` 硬拦截；上电与首次运动前操作员必须**一手悬停桌面 220V 急停盒或电源总闸**）。
   - 任何插拔驱动、电机、跳线或改线操作前，**必须断掉 220V 市电并等电源绿灯完全熄灭**。发现异味、烫手、异响或失控，**立刻拍下桌面 220V 急停或断插排**。

---

## 1. 已知实测基线（预填）与 `T0-1` 冷态终检门禁

### 1.1 已收集实测基线（严禁当作已通过 24V 带载）

| 类别 | 已知实测值 / 状态 | 实测日期与来源 | 后续待消号项 |
|---|---|---|---|
| `LRS-350-24` 空载电压 | `24.1 V`（在 `24.0 V ±0.5 V` 合格带内） | `2026-12-06` 现场万用表转报 | 带载压降与急停物理断电待 `T0-2` 实测 |
| `180×180` 热床冷态电阻 | **$R = 4.0\ \Omega$**（表笔归零 `0 Ω`；`24V` 全开 `144 W / 6.0 A`） | `2026-12-07` 实测 | [`printer_r4_draft.cfg`](../printer_r4_draft.cfg) 已钳位 `max_power: 0.85`（`122.4 W ≤ 125 W`）；**`2026-12-10` 实测热床 NTC 室温 `102 kΩ`（确认标准 `100K NTC`）；热床两焊盘对铝基板螺孔绝缘与 `PB1` 读温待测** |
| 步进电机实到与冷阻 | **`3` 台 `23 mm` 薄电机**到位，两相线圈均为 **`4.3 Ω`**，相线插脚配对已摸清 | `2026-12-07` 实测 | 第 `4` 台 `34 mm` 电机仍在途（归 `T1`）；6×`TMC2209` 与电机转向待 `T0-3` 过筛 |
| 三节点纯 5V CAN 基线 | 总线冷阻 **`58.5 Ω`**；`M8P = 5813e9584280`、`EBB36 = 2ddc550f83f9` | `2026-12-07 17:07` 纯 5V 实测 | `CB1` SD 卡 Wi-Fi 已还原第 11 组热点；24V 下通信稳定性待测 |

### 1.2 `T0-1` 上 220V / 24V 前冷态终检门禁（全部勾选才可插墙插座）

| 检查项 | 合格标准 / 要求 | 实测读数或确认（☐/填数） | 备注 |
|---|---|---|---|
| **指导教师市电检查签字** | 课程硬红线：220V 接线（`C14`/`T5A`/`LRS`/`PE`/急停盒）已由指导教师检查签字 | [x] 教师已签字　签字人：`钟金宝` | 已通过 |
| 电源与防短路 | `LRS-350-24` 侧拨开关 **`230V`**；`C14` 两脚无短路（`OL`）；地针至电源金属壳 `< 0.5 Ω` | [x] 230V　[x] L/N 不短路（OL）　`PE = 0.1 Ω` | 全部合格 |
| 急停与护盖 | 急停盒拉线夹紧 `Part 6`；下层 `Part 5` / `15_LRS350` 护盖扣严 | [x] 已确认 | 已压紧扣严 |
| **防反灌红线** | **`M8P`（及若接 `EBB36`）`USB-C` 线与 `VUSB` 跳线帽全部拔除** | [x] M8P VUSB+USB-C 已拔　[x] EBB36 未接 | 致命红线已过 |
| `POWER` / `BED-Power` 极性 | 绿端子上 **`-`（黑）** 下 **`+`（红）** 无反接；`7/8` 热床输出口留空；红盖扣回 | [x] 已确认无反接且拉拽牢靠 | `Motor-Power`（1/2）留空 |
| 盒扇跳线与接线 | `VF0`、`VF1` **横插最下面一行 `VIN (24V)`**；后扇（TMC）→ `FAN0 (PF7)`，前扇（CB1）→ `FAN1 (PF9)`；风扇往盒内吹 | [x] VF0/VF1=24V　[x] PF7/PF9 左红右黑 | `Part 4` 顶盖未锁死 |
| 驱动槽预跳线 | `Motor1~4` 仅插 **`VM+VBB`**（右上 2 针）与 **`UART`**（左起第 2 列上 2 针），**`DIAG` 留空**；槽位**先不插 `TMC2209`** | [x] 俯拍图核查通过（注：左红排母=`EN→DIR`，右黑排母=`VM→GND`） | 紫板后切 Standalone 时已拔除 `Motor1` `4×3` UART 帽 |
| **顺手冷测：热床 NTC 与绝缘** | 万用表测热床 NTC 两脚室温阻值 $R_{\text{ntc}}$；热床两焊盘对铝基板螺孔绝缘 | `2026-12-10` 实测 `NTC = 102 kΩ`（`100K NTC` 正常）；热床焊盘对铝基板绝缘待测 | 不阻塞 `T0-2`/`T0-3` |

---

## 2. `T0-2` 首通电切安全基线 + 盒扇与急停验收

经带 **`30 mA` 漏保**插座上电（**上电及首次驱动动作时一手悬停桌面 220V 急停盒/总闸：`[ ]` 已就位**）→ 电脑连回第 11 组热点确认 `http://10.117.16.1/` → 本机运行 `deploy_motor_bench_cb1.ps1 -Action deploySafe`：

| 检查项 | 执行操作 / Mainsail 观察 | 实测结果（填数 / 状态） | 结论（PASS/FAIL） |
|---|---|---|---|
| Klipper 握手与温度 | `GET /printer/info` 为 `ready`；读 `CB1_CPU` 与 `M8P_MCU` 静置温度 | `state = ready`；`CB1_CPU = 45.5 °C`；`M8P_MCU = 41.26 °C`（`can0 ERROR-ACTIVE` 0 错帧） | PASS |
| **后扇 `box_fan_tmc`（`FAN0 / PF7`）** | Mainsail 手动滑条拉至 `100% → 0%`（确认向盒内 TMC 区吹风、无擦碰） | 启停 `[x] 正常`　无擦碰；**吹 2 min 后 `M8P_MCU 41.26→41.61 °C`，左墙吹不到主板** | 硬件 PASS / 风道待改 v3.2 |
| **前扇 `box_fan_cb1`（`FAN1 / PF9`）** | Mainsail 手动滑条拉至 `100% → 0%`（确认向盒内 CB1 吹风、无擦碰） | 启停 `[x] 正常`　无擦碰；**吹 2 min 后 `CB1_CPU 45.5→46.96 °C`，左墙吹不到 CB1** | 硬件 PASS / 风道待改 v3.2 |
| **220V 桌面 `NC` 急停实测** | 拍下急停蘑菇头（电源应立即熄灭）→ 旋转复位（恢复供电、CB1 重启 `ready`） | 拍下风扇立即掉速、电容泄放熄灭 `[x]`　旋出恢复 `[x]`　重启后 `state = ready` | PASS |

---

## 3. `T0-3` `stageA` 逐颗过筛：`6× TMC2209 (D1–D6)` × `3× 23 mm` 电机

> **操作口诀**：断电等电源绿灯完全熄灭 → 仅在 **`Motor1`** 插 1 颗 `TMC2209`（核对 `EN/VM` 方向与散热片居中不碰引脚）+ 接 1 台贴胶带旗标的 `23 mm` 空载电机 → 上电跑 `-Action stageA`（首次运行后已上传 `macros_motor_bench_test.cfg`，后续换片重启后直接进 Mainsail）→ **首次执行 `BUZZ/SPIN` 前一手悬停急停/总闸：`[ ]`** → **先运行 `BENCH_FANS_ON`** → 依次执行 **`BENCH_A_TMC`** → **`BENCH_A_BUZZ`** → **`BENCH_A_SPIN`** → `BENCH_A_OFF` → `BENCH_FANS_OFF` 断电轮换。  
> **`DUMP_TMC` 必看项**：确认通信有响应且无过温/短路/开路标志（`DRV_STATUS` 无 `ot`、`otpw`、`s2ga`、`s2gb`、`ola`、`olb`；`GCONF` 含 `en_spreadcycle` / UART 正常读回）。

### 3.1 `6× TMC2209` 驱动芯片与 `3× 23 mm` 电机过筛主表（固定 `Motor1`, `run_current: 0.400 A`）

| 驱动编号 | 搭配电机 (`M01–M03`) | `BENCH_A_TMC` (`DUMP_TMC` 状态) | `BENCH_A_BUZZ` 表现 | `BENCH_A_SPIN` 正反转向与温升 | 筛选结论（主用/备用/淘汰） |
|---|---|---|---|---|---|
| `D1` | `M01` | 紫板 `TMC2209-LA (R110)`；`绿4–绿5` 原不通，短接后扫 `addr 0/1/2/3` 均 `Unable to read GCONF` → 拔 `4×3` 帽切 Standalone（8 细分） | `15:00` `BENCH_A_BUZZ` 实测有抖动 | `15:18–16:00` `SPIN` / `MOVE=200` / `FORCE_MOVE` 均不动；`16:52` 复查插头无松动、`VM ≈ 24 V`、`Vref = 1.34 V`，换 `D2` 后 `M01` 正常 | **疑似故障 / 淘汰待复查** |
| `D2` | `M01` | Standalone（8 细分，`Vref = 1.3 V`） | 跳过（直测连续旋转） | 顺滑连续旋转（二次复测均正常），面向轴端 **`CCW`**，散热片温升不明显 | **PASS（主用 1/4）** |
| `D3` | `M01` | Standalone（8 细分） | 跳过 | `20:16` 发旋转指令（`ok`）无反应，换回 `D2` 对照立刻正常 | **异常 / 淘汰待复查** |
| `D4` | `M01` | Standalone（8 细分） | 跳过 | `20:21` 发旋转指令（`ok`）顺滑旋转 | **PASS（主用 2/4）** |
| `D5` | `M01` | Standalone（8 细分） | 跳过 | `20:25` 发旋转指令（`ok`）顺滑旋转 | **PASS（主用 3/4）** |
| `D6` | `M01` / `M02` / `M03` | Standalone（实测 16 细分） | 跳过 | `20:29–20:41` 依次驱动 `M01`/`M02`/`M03` 均顺滑旋转 | **PASS（主用 4/4）** |
| `D7（借入备用）` | `M01` | 2026-12-10 新盒首测：同模白牌紫板 `addr 0/1/2/3` 均不通 UART；切 Standalone 设 `microsteps: 8` 跑 `DIST=40` 实转 `180°` | `BENCH_A_BUZZ` 正常 | `BENCH_A_SPIN DIST=40 SPEED=10` 正反 `180°` 顺滑回位；顺便实证本批紫板 Standalone 默认为 **`16` 细分** | **PASS（备用 5 号）** |

### 3.2 `3× 23 mm` 电机实物建档表（含相线颜色与正转记录，供 `R4.0` 接线核对）

| 电机序号 | 丝印型号 | 机身高度 | 相电阻（已知 `4.3 Ω` 复核） | 相线插脚实际排序 / 是否对调中间两针 | `BENCH_A_SPIN +10` 面向轴端转向（CW / CCW） | 拟分配轴（X / 左Z / 右Z） |
|---|---|---:|---|---|---|---|
| `M01` |  | `23 mm` | A:`4.3 Ω` / B:`4.3 Ω`（复测正常） | 已配好 | **`CCW`**（`D2` 测得；面向轴端） | 待 `T1` 装机分配（X / 左Z / 右Z；PASS） |
| `M02` |  | `23 mm` | A:`4.3 Ω` / B:`4.3 Ω` | 已配好 | 待补记 `CW`/`CCW`（`D6` 实测旋转约 360°） | 待 `T1` 装机分配（PASS） |
| `M03` |  | `23 mm` | A:`4.3 Ω` / B:`4.3 Ω` | 已配好 | 待补记 `CW`/`CCW`（`D6` 实测正常旋转） | 待 `T1` 装机分配（PASS） |
| `M04`（`34 mm` 实到已测） |  | `34 mm` | 线序正常（待补记具体阻值） | 已配好 | 待补记 `CW`/`CCW`（`D6` 实测两次均正常旋转） | 拟 `Y` 轴（**PASS**） |

### 3.3 `T0-4` 收尾门禁（必做，否则不收工）

- [x] 执行 `BENCH_A_OFF`（每次单向旋转后均已执行 `MANUAL_STEPPER STEPPER=test_m1 ENABLE=0`；本次实测盒扇未插）；
- [x] 本机执行 `deploySafe`（`20:51` 通过 Moonraker HTTP 上传 `printer_safe_kinematics_none.cfg` `1,333 B` 至 `printer.cfg` 返回 `create_file` 成功，且 `POST /printer/restart` 返回 `ok`；重启后轮询 `state: ready` 时 `10.221.244.1` 超时离线，下次上电自动以 `kinematics: none` 启动，届时复核 `state: ready` 即可）；
- [ ] 拔掉 220V 插头、确认电源绿灯熄灭；记录贴好 `D1–D6` / `M01–M03` 标签（主用 `D2/D4/D5/D6`，淘汰待复查 `D1/D3`；上线正式用前须将 `D2/D4/D5/D6` `Vref` 调至 `0.56–0.60 V`）。

---

## 4. `T1` 到货补齐预留框架（`34 mm` 电机 + `stageB` 四轴 + `SS-5GL2` + 蜡头返场）

### 4.1 `stageB` 四轴联测与 `34 mm` 电机补筛（配置：`printer_bench_stageB_4axis.cfg` · **已改为 Standalone 16 细分口径：拔 `Motor1~4` 下方 `4×3` 跳线帽、跳过 `BENCH_B_TMC_ALL`；已内置 `G28` 硬拦截，首次 `BENCH_B_MOVE` 前一手悬停急停 `[x]`**）

> **2026-12-11 00:05 实测完成**：四轴（`stepper_x/y/z/z1`）在 Standalone 16 细分下 `BENCH_B_BUZZ` 与正反 `BENCH_B_MOVE`（X/Y `±20 mm`、Z/Z1 `±8 mm`）全部顺滑通过（双盒扇降温下 `CB1_CPU 38.70 °C`、`M8P_MCU 33.03 °C`）；本轮未接 4 路 `SS-5GL2`（`BENCH_ENDSTOPS` 悬空上拉全为 `1`）。**轴位固定原则**：**`34 mm` 电机（`M04`）固定配 `Motor2 / Y` 轴**；**3 台 `23 mm` 薄款电机（`M01–M03`）固定配 `Motor1 / X`、`Motor3 / 左 Z`、`Motor4 / 右 Z`**（长通电前 `23 mm` 对应驱动 `Vref` 调至 `0.56–0.60 V`）。

| 槽位 / 轮换项 | 选定驱动 (`D?`) | 电机序号 | `BENCH_B_TMC_ALL` | `BENCH_B_BUZZ` | `BENCH_B_MOVE` 方向/温升 | 结论 |
|---|---|---|---|---|---|---|
| `Motor1` / `X` | `D2` | `23 mm` (`M01`等) | 跳过（Standalone） | 顺滑抖动 | `±20 mm` 顺滑 | **PASS** |
| `Motor2` / `Y` (`34 mm`) | `D4`（主用） | `M04`（`34 mm`） | 跳过（Standalone） | 顺滑抖动 | `±20 mm` 顺滑 | **PASS（固定 Y）** |
| `Motor3` / `左 Z` | `D5`（主用） | `23 mm` | 跳过（Standalone） | 顺滑抖动 | `±8 mm` 顺滑 | **PASS** |
| `Motor4` / `右 Z` | `D6`（主用） | `23 mm` | 跳过（Standalone） | 顺滑抖动 | `±8 mm` 顺滑 | **PASS** |

### 4.2 四路 `SS-5GL2` 限位快测（仅执行 `BENCH_ENDSTOPS` / `QUERY_ENDSTOPS`，**严禁 `G28`**）

| 限位名 | 引脚 | 常态 (`open` / `TRIGGERED`) | 手按触发 | 松开恢复 | 是否需加/去 `!` |
|---|---|---|---|---|---|
| `M1-STOP` (`X-12`) | `^PF4` |  |  |  |  |
| `M2-STOP` (`Y-12` 右前) | `^PF3` |  |  |  |  |
| `M3-STOP` (`Z-12L` 左柱上) | `^PF2` |  |  |  |  |
| `M4-STOP` (`Z-12R` 右柱上) | `^PF1` |  |  |  |  |

### 4.3 机械参数 & 第 8 组蜡头返场消号项（回填 [`printer_r4_draft.cfg`](../printer_r4_draft.cfg) 前必核）

| 待核验机械 / 联调项 | 实测结果 | 备注 / 对配置影响 |
|---|---|---|
| 实测双 Z 丝杆一圈行程（手转 1 圈量尺） | 左 Z: `____ mm/rev`｜右 Z: `____ mm/rev` | 核验 `Tr8×8`（`rotation_distance: 8`）与两轴同步性 |
| X / Y 同步带轮实测齿数 | X: `____ T`｜Y: `____ T` | 核验 `rotation_distance: 40` |
| **Y 轴坐标系方向纠偏（重要）** | R4.0 `Y-12` 位于右前：`Y+` 物理方向朝前还是朝后？ | 若右前为 `Y_max`（`homing_positive_dir: true`），则 `Y+` 为向前（纠正原路线文案冲突） |
| 盒内全套定型后锁 `Part 4` 顶盖 | `4× M3×12` 锁紧透明观察盖 | `T1` 全部过筛后合盖 |
| 第 8 组热端整改后返场闭环 | 40 °C 20s 热耦合 + 表面温差 → 60 °C `PID_CALIBRATE` → `>56 °C` 风扇 → `PB6` → 导程 → `foldmix-head-detect.sh` | 独立记录回填 [`wax_heater_test_record.md`](../wax_heater_bench_test/wax_heater_test_record.md) |
