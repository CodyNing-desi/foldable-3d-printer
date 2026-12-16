# Fold Mix R4.0 蜡头 GH / Python 自写 G-code 接口合同（一页版）

> **12 月 16 日联调提示**　下方固定 60℃ 的样例仍是整机离线草案，不能直接发送到当前硅胶片台架。请按 [第 8 组温控修改意见](wax_heater_bench_test/2026-12-16_第8组蜡挤出头温度修改意见.md) 核对测温位置、允许温区、任务保温和退出关热。

> 日期：2026-12-10｜适用组别：**第 11 组（主机/电控）× 第 8 组（蜡材挤出头）× 算法/场景路径线**  
> 关联配置：[`toolhead_wax_draft.cfg`](toolheads/toolhead_wax_draft.cfg) · [`macros_wax_extrusion_draft.cfg`](macros_wax_extrusion_draft.cfg) · [`printer_r4_draft.cfg`](printer_r4_draft.cfg)｜状态：**离线冻结草案（导程与流量系数待 `T2/M3` 实测填值）**

---

## 1. 单位与挤出量统一口径（消除 `E` 单位幻觉）

1. **全流锁定相对挤出 `M83`**：GH / Python 后处理器输出的每份 `.gcode` 必须在文件头显式下发 `M83`（禁止 `M82` 绝对挤出），且全程禁止手写 `M140` / `M190` 开热床（[`toolhead_wax_draft.cfg`](toolheads/toolhead_wax_draft.cfg) 已通过宏强拦截 `S > 0`）。
2. **`G1 E<mm>` 的唯一物理含义**：
   - Klipper 按 `[extruder] rotation_distance`（待第 8 组手转一圈丝杆实测确认，当前草案暂定 `2.0 mm/rev`）把 `G1 E<mm>` 换算成步进脉冲；控制台宏 `PLUNGE_MM` 的脉冲回显与旧网页端 `LEAD` 参数仅用于单步诊断，**不改变作业文件里的 `G1 E` 换算**。
   - **口径锁定为「活塞轴向推进距离 `ΔE_piston`（mm）」**（与 `rotation_distance: 2.0` 直接一一对应）：
     - 16 mm 内径料筒理论截面积：$A_{\text{barrel}} = \pi \times 8^2 \approx 201.06\ \text{mm}^2$（即活塞推进 `1 mm` 理论排蜡 `0.201 mL`）。
     - 若路径点段长为 $L_i$（mm）、目标等效挤出截面为 $A_{\text{bead}}$（mm²，例如线宽 $w \times$ 层高 $h$ 乘实测补偿系数 $k_{\text{wax}}$），则该段应输出的活塞进给增量为：
       $$\Delta E_i = \frac{A_{\text{bead}}}{201.06} \cdot L_i \quad (\text{mm})$$
     - 例如目标单道截面 $1.35 \times 0.80 = 1.08\ \text{mm}^2$、长 `20 mm` 的线段，对应 $\Delta E_i \approx 0.107\ \text{mm}$（实测粘稠压缩回弹后统一微调 $k_{\text{wax}}$，不改固件 `rotation_distance`）。

---

## 2. 标准作业 G-code 头尾与空移骨架（禁止各写各的起停）

```gcode
; === 作业头（GH / Python 统一输出）===
M83                               ; 强制相对挤出
G21                               ; 毫米单位
G90                               ; XYZ 绝对坐标
APPLY_HEAD_PROFILE_WAX            ; 限速 40 mm/s、加速度 350、PA=0、Y_offset(待R4.0复核)、关热床
M109 S60                          ; 目标蜡温 <= 65 C（等 60 C PID 稳态）
G28                               ; 回零（R4.0 双 Z 上限位 + Y_max 右前；未完成 T2 校准禁下发）
WAX_PRIME_PRELOAD PRELOAD=0.6 SPEED=1.5   ; 废料区预压消丝杆空回

; === 路径主体（由 GH / Python 逐点生成）===
G1 X... Y... Z... F600            ; 先到位
G1 X... Y... E0.05 F300           ; 带挤出路径（低速粘稠挤出）
; 每次长空移前固定三步：
WAX_TRAVEL_DEPRESSURIZE RETRACT=0.45 SPEED=6.0
G1 Z... F300                      ; 微 Z-hop 防刮
G0 X... Y... F1800                ; 空移到位
G1 Z... F300                      ; 落回层高
WAX_TRAVEL_RECOVER RECOVER=0.42 SPEED=3.0

; === 作业尾 / 暂停 / 取消 ===
WAX_STOP_RELIEF RELIEF=2.0        ; 停机强制大回抽卸压（严禁带压停机）
SET_SKEW CLEAR=1                  ; 清除 YZ 铰链偏斜补偿
M104 S0                           ; 关蜡头加热
M84                               ; 释放电机
```

---

## 3. 跨组安全硬边界

1. **温度上限与热保护**：常规打印目标温度不得高于 **`65 °C`**（`[extruder] max_temp: 75` 为固件硬停线）；**严禁关闭 `[verify_heater extruder]`**（当前窗口 `check_gain_time: 20`、`heating_gain: 1`、`hysteresis: 5`、`max_error: 120`）。
2. **热床隔离**：蜡模式下 `[gcode_macro M140]` / `[gcode_macro M190]` 会对任何 `S > 0` 直接报错并置零；若仍需兼容第三方切片器模板，请删去模板里的升温行。
3. **活塞行程与拆装**：`wax_plunger_home`（`^EBBCan:PB6`）回零与满程上限待实测标定；任何加注或换筒操作前必须先跑 `WAX_STOP_RELIEF` 卸压，严禁带压拆筒。
4. **未实测项留白原则**：当前 `rotation_distance`、喷嘴实际 `Y_offset`、`WAX_TRAVEL_DEPRESSURIZE`/`RECOVER` 参数及 $k_{\text{wax}}$ 均为**草案初值**，须通过单层平行折返线段实测后再冻结为 `v1.0` 正式合同。
