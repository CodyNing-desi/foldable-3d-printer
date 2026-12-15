# Fold Mix R4.0｜联测前最后组件测试台架记录表（热床 + 4 路限位 · `kinematics: none`）

> 创建日期：2026-12-15｜状态：**`PENDING`（纯离线准备，尚未通电实测）**  
> 配套乐高式教程：[`Fold_Mix_联测前最后组件测试_乐高式小白教程.html`](Fold_Mix_联测前最后组件测试_乐高式小白教程.html)  
> 配套配置：[`printer_bench_bed_endstops.cfg`](printer_bench_bed_endstops.cfg) · 零 SSH 脚本：[`deploy_bed_endstops_http.ps1`](deploy_bed_endstops_http.ps1)

---

## 0. 安全边界（严禁越界）

- 本台架配置锁定 `kinematics: none`，且**不声明任何 `[stepper_*]`**（`G28` 与电机运动从底层阻断）。
- 4 路 `SS-5GL2` 限位开关**只接 `SIG`（左）+ `GND`（中）**，**严禁接触最右 `+5V`**（否则按下直接 5V 对地短路）。
- 严禁未经 `E5` 绝缘复核对热床通 24V；第 8 组原蜡头加热棒保持断连隔离。
- 测试完成后必须退温至 `< 45 °C` 并运行 `-Action rollback` 切回 `printer_safe_kinematics_none.cfg`。

---

## 1. 断电冷检与机械收口门禁（`PENDING`）

| 编号 | 检查项 | 合格标准 | 实测结果 |
|---|---|---|---|
| `E5-1` | 热床铝板光亮螺孔 ↔ 热敏 `NTC` 两线（蜂鸣档） | **`OL` 不响** | `PENDING` |
| `E5-2` | 热床铝板光亮螺孔 ↔ 热床粗加热线（蜂鸣档） | **`OL` 不响** | `PENDING` |
| `E5-3` | 热床加热线冷态电阻 $R$（复核） | 既往实测 `4.0 Ω`（`< 4.61 Ω` 须限 `max_power: 0.85`） | `PENDING` |
| `E5-4` | 热床 `NTC` 室温阻值 | 既往实测 `102 kΩ`（`60–150 kΩ`） | `PENDING` |
| `TH0` | Sprite Pro `TH0` 银色屏蔽露丝绝缘 | 电工胶带包死 | `PENDING` |
| `A5` | `Z` 手转 1 圈升降量 / `X` 行程 / `Y` 行程 | `Z = 8.0 ± 0.5 mm/rev` | `PENDING` |
| `A2` | 双 Z 上限位 `Z-12L / Z-12R` 触发高度 | 左右高差 `<= 1.5 mm` | `PENDING` |

---

## 2. 4 路 `SS-5GL2` 限位开关实测与极性推算表（`PENDING`）

> 台架配置中引脚统一使用 `^!PFx`：若测出**常态 `RELEASED` → 按下 `PRESSED`**，说明接的是**常开（NO）**，正式配置保留 `^!PFx`；若测出**常态 `PRESSED` → 按下 `RELEASED`**，说明接的是**常闭（NC）**，正式配置需改为 `^PFx`。

| 限位名称 | M8P 槽位 & 引脚 | 常态（未触碰） | 手按触发（按住滚轮臂） | 松开恢复 | 判定开关类型与 `printer_r4_draft.cfg` 建议 |
|---|---|---|---|---|---|
| `X-12` | `M1-STOP (PF4)` | `PENDING` | `PENDING` | `PENDING` | `PENDING` |
| `Y-12`（右前） | `M2-STOP (PF3)` | `PENDING` | `PENDING` | `PENDING` | `PENDING` |
| `Z-12L`（左柱上） | `M3-STOP (PF2)` | `PENDING` | `PENDING` | `PENDING` | `PENDING` |
| `Z-12R`（右柱上） | `M4-STOP (PF1)` | `PENDING` | `PENDING` | `PENDING` | `PENDING` |

---

## 3. `180×180` 热床测温、首热与 `60 °C` PID 实测表（`PENDING`）

| 阶段 | 命令 / 操作 | 实测读数 / 表现 | 结论 |
|---|---|---|---|
| Stage 0 | `.\deploy_bed_endstops_http.ps1 -Action deployBedEndstops` | `CB1_CPU` / `M8P_MCU` / `heater_bed` 室温读数 | `PENDING` |
| Stage 1 | 手掌贴紧热床中心 10 秒 | 温度读数稳步上升 `+1~3 °C` | `PENDING` |
| Stage 2 | `BED_HEAT_40` 观察 20 秒 | 20 秒内明显升温、无异味、`verify_heater` 无报错 | `PENDING` |
| Stage 3 | `BED_PID_60` 跑完 `PID_CALIBRATE` | `pid_Kp=___`, `pid_Ki=___`, `pid_Kd=___` | `PENDING` |
| Stage 4 | `BED_OFF` 降温至 `< 45 °C` 后执行 `-Action rollback` | `kinematics: none`，无 `heater_bed`，`state: ready` | `PENDING` |
