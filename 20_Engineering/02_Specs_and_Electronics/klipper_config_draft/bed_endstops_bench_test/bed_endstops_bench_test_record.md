# Fold Mix R4.0｜联测前最后组件测试台架记录表（热床 + 4 路限位 · `kinematics: none`）

> 更新日期：2026-12-17 00:46｜状态：**4 路限位极性与热床 Stage 0–3（含 `60 °C PID`）全部 `PASS`；当前退温至 `< 45 °C` 中，待回滚或转入总测**  
> 配套乐高式教程：[`FoldMix_联测前最后组件测试_乐高式小白教程.html`](FoldMix_联测前最后组件测试_乐高式小白教程.html)  
> 配套配置：[`printer_bench_bed_endstops.cfg`](printer_bench_bed_endstops.cfg) · 零 SSH 脚本：[`deploy_bed_endstops_http.ps1`](deploy_bed_endstops_http.ps1)

---

## 0. 安全边界（严禁越界）

- 本台架配置锁定 `kinematics: none`，且**不声明任何 `[stepper_*]`**（`G28` 与电机运动从底层阻断）。
- 4 路 `SS-5GL2` 限位开关**只接 `SIG`（左）+ `GND`（中）**，**严禁接触最右 `+5V`**（否则按下直接 5V 对地短路）。
- 严禁未经 `E5` 绝缘复核对热床通 24V；第 8 组原蜡头加热棒保持断连隔离。
- 测试完成后必须退温至 `< 45 °C` 并运行 `-Action rollback` 切回 `printer_safe_kinematics_none.cfg`。

---

## 1. 断电冷检与机械收口门禁（`E5 / A2 / A5` 已回填，`TH0` 现场核对中）

| 编号 | 检查项 | 合格标准 | 实测结果 |
|---|---|---|---|
| `E5-1` | 热床铝板光亮螺孔 ↔ 热敏 `NTC` 两线（蜂鸣档） | **`OL` 不响** | **`PASS（OL 不响）`**（2026-12-16） |
| `E5-2` | 热床铝板光亮螺孔 ↔ 热床粗加热线（蜂鸣档） | **`OL` 不响** | **`PASS（OL 不响）`**（2026-12-16） |
| `E5-3` | 热床加热线冷态电阻 $R$（复核） | `< 4.61 Ω` 须钳位 `≤ 125 W` | **`3.8 Ω`**（24V 约 `151.6 W` → 已钳 **`max_power: 0.81`**，`122.8 W`） |
| `E5-4` | 热床 `NTC` 室温阻值 | `60–150 kΩ` | **`136.5 kΩ`**（2026-12-16，偏凉室温正常） |
| `TH0` | Sprite Pro `TH0` 银色屏蔽露丝绝缘 | 电工胶带包死 | `PENDING`（现场核对中） |
| `A5` | `Z` 手转 1 圈升降量 / `X` 行程 / `Y` 行程 | `Z = 8.0 ± 0.5 mm/rev` | **`Z=8 mm/rev`，`X=192 mm`，`Y=152 mm`**（整机已收紧 `Y` 至 `150 mm`） |
| `A2` | 双 Z 上限位 `Z-12L / Z-12R` 触发高度 | 左右高差 `<= 1.5 mm` | **左 `169 mm` / 右 `169 mm`（差 `0 mm`，喷嘴尖→PEI）** |

---

## 2. 4 路 `SS-5GL2` 限位开关实测与极性推算表（`2026-12-17 00:30` 实测 `PASS`）

> **实测结论**：`10.75.176.1` 在 `^!PFx` 台架配置下逐路按压实测，4 路均呈**常态 `PRESSED` → 按下 `RELEASED` → 松开 `PRESSED`**，确认为**常闭（`NC`）**，正式整机 [`printer_r4_draft.cfg`](../printer_r4_draft.cfg) 锁定 **`^PF4 / ^PF3 / ^PF2 / ^PF1`**。

| 限位名称 | M8P 槽位 & 引脚 | 常态（未触碰） | 手按触发（按住滚轮臂） | 松开恢复 | 判定开关类型与 `printer_r4_draft.cfg` 建议 |
|---|---|---|---|---|---|
| `X-12` | `M1-STOP (PF4)` | `PRESSED` | `00:30:42 RELEASED` | `00:30:43 PRESSED` | **常闭 `NC` → `^PF4`（PASS）** |
| `Y-12`（右前） | `M2-STOP (PF3)` | `PRESSED`（初次曾误触恢复） | `00:30:48 RELEASED` | `00:30:49 PRESSED` | **常闭 `NC` → `^PF3`（PASS）** |
| `Z-12L`（左柱上） | `M3-STOP (PF2)` | `PRESSED` | `00:30:52 RELEASED` | `00:30:54 PRESSED` | **常闭 `NC` → `^PF2`（PASS）** |
| `Z-12R`（右柱上） | `M4-STOP (PF1)` | `PRESSED` | `00:30:55 RELEASED` | `00:30:57 PRESSED` | **常闭 `NC` → `^PF1`（PASS）** |

---

## 3. `180×180` 热床测温、首热与 `60 °C` PID 实测表（Stage 0–3 `PASS`）

| 阶段 | 命令 / 操作 | 实测读数 / 表现 | 结论 |
|---|---|---|---|
| Stage 0 | `printer_bench_bed_endstops.cfg` 上线 + `BENCH_FANS_ON` | `state: ready`（`4 s`）、`kinematics: none`、`max_power: 0.81`、`heater_bed = 18.35 °C / 0.0 °C (0.0%)`、`CB1_CPU = 37.56 °C`、`M8P_MCU = 31.04 °C`、双盒扇 `1.0` | **PASS** |
| Stage 1 | 手掌贴紧热床中心 10 秒 | `heater_bed` 由 `18.27 °C` 平滑升至 `19.45 °C`（`+1.18 °C`，`75` 采样无毛刺） | **PASS** |
| Stage 2 | `BED_HEAT_40` 观察 25 秒 | `t0 = 18.76 °C` → `t+25s = 26.43 °C`（`+7.67 °C`、`81.0%` 限功输出），`verify_heater` 无报错、无异味 | **PASS** |
| Stage 3 | `BED_PID_60` 跑完 `PID_CALIBRATE` | 历时 `604 s`，峰值 `60.31 °C`，输出 **`pid_Kp=57.638`、`pid_Ki=1.289`、`pid_Kd=644.100`**；`BED_OFF` 后 `59.89 °C / tgt 0.0 / pwr 0.0%`（`CB1=37.65 °C`、`M8P=29.36 °C`） | **PASS** |
| Stage 4 | `BED_OFF` 降温至 `< 45 °C` 后执行 `-Action rollback` | 已发 `BED_OFF` 退温中（最近采样 `56.28 °C / tgt 0.0 / pwr 0.0%`）；待 `< 45 °C` 回滚或用户确认切入总测 | `PENDING` |
