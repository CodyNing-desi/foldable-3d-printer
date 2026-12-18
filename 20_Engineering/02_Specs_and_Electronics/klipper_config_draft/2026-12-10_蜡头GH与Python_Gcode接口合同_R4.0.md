# Fold Mix R4.0 蜡头 GH / Python 自写 G-code 接口合同（一页版）

> 日期：2026-12-17（对齐第 8 组 12.17 联调意见：`21 mm` 料筒 / `2.3 mm` 针头 / `40 s` 到温复核 / 取消自动回抽 / `0–28 mm` 行程峰值校验）｜适用组别：**第 11 组（主机/电控）× 第 8 组（蜡材挤出头）× 算法/场景路径线**  
> 关联配置：[`toolhead_wax_draft.cfg`](toolheads/toolhead_wax_draft.cfg) · [`macros_wax_extrusion_draft.cfg`](macros_wax_extrusion_draft.cfg) · [`printer_r4_draft.cfg`](printer_r4_draft.cfg)｜状态：**离线台架与合同对齐（12.17 实机部署及 `mainsail.cfg` 复核待上电后执行；热态温差、耐温升级、空移回抽与流量系数仍待实测）**

---

## 1. 单位、几何换算与 `0–28 mm` 行程峰值校验

1. **全流锁定相对挤出 `M83`**：GH / Python 后处理器输出的每份 `.gcode` 必须在文件头显式下发 `M83`（禁止 `M82` 绝对挤出），且全程禁止手写 `M140` / `M190` 开热床（[`toolhead_wax_draft.cfg`](toolheads/toolhead_wax_draft.cfg) 已通过分离宏先强制 `M140.1 S0` 再报错拦截 `S > 0`），并确保路径与切片模板不启动蜡头工艺冷却风扇 `wax_cooling_fan`。旧 `.gcode` 作业文件必须重新生成，仅改 Klipper 不会改写已有 `E` 值。
2. **`G1 E<mm>` 的唯一物理含义（严禁按管径改导程）**：
   - Klipper 按 `[extruder] rotation_distance: 2.0`（`TR8x2` 丝杆实测机械导程，禁止按料筒内径比例缩放）把 `G1 E<mm>` 换算成步进脉冲；控制台 `PLUNGE_MM` 默认试挤速度已改为 **`0.2 mm/s`**（仅指独立试挤时的活塞轴向速度，理论流量约 `69.27 mm³/s` ≈ `4.16 mL/min`，不得直接当作联动打印的 XY 速度）。
   - **口径锁定为「活塞轴向推进距离 `ΔE_piston`（mm）」**（与 `21 mm` 内径 / `25 mm` 外径料筒及 `2.3 mm` 实测内径针头解耦记录；针头内径 `2.3 mm`、成形线宽与料筒内径 `21 mm` 分别建档，不能直接用 `2.3 mm` 代替成形线宽）：
     - `21 mm` 内径料筒理论截面积：$A_{\text{barrel}} = \pi \times 10.5^2 \approx 346.36\ \text{mm}^2$（活塞每推进 `1 mm` 理论排蜡 `0.346 mL`，可用行程 `28 mm` 理论排量约 `9.70 mL`；实际排量受温度、粘稠压缩、残料与泄漏影响）。
     - 若路径点段长为 $L_i$（mm）、目标等效挤出截面为 $A_{\text{bead}}$（mm²，线宽 $w \times$ 层高 $h$ 乘实测补偿系数 $k_{\text{wax}}$），则该段应输出的活塞进给增量为：
       $$\Delta E_i = \frac{A_{\text{bead}}}{346.36} \cdot L_i \quad (\text{mm})$$
     - 公式校验基准（沿用旧截面示例核对）：$A_{\text{bead}} = 1.08\ \text{mm}^2$、$L_i = 20\ \text{mm}$ 时，$\Delta E_i \approx 0.0624\ \text{mm}$。
3. **带料 `0–28 mm` 有符号累计 `E` 峰值硬拦截（导出前必检）**：
   - 第 8 组确认当前带料可用行程为 **`0–28 mm`**（每次作业前由人工添料、复位并确认滑块物理位置为 `0 mm`）。
   - GH / Python 导出器必须从 `E_cum = 0 mm` 起逐段累加**带符号**的 `E` 位移（计入预压、空移回抽、恢复及宏内动作）：**行程内任意节点出现 `E_cum < 0 mm` 或 `E_cum > 28 mm` 必须直接拒绝导出并报出首个越界段**（例如：先推进 `27 mm`，再推进 `2 mm`，最后退回 `2 mm`，终值虽为 `27 mm` 但过程峰值达 `29 mm`，仍须拦截）。

---

## 2. 标准作业 G-code 头尾与生命周期分工

- **对象区分**：整机联调下蜡头由 `[extruder]` 接管（支持 `M104/M109` 与 `WAX_PRINT_*` 宏）；独立台架 [`printer_bench_wax_heater_only.cfg`](wax_heater_bench_test/printer_bench_wax_heater_only.cfg) 继续使用 `[heater_generic wax_heater]`，两套对象不混用，独立热测试不替代整机带料验收。
- **目标温区与 40 s 到温等待**：大豆蜡水浴预热后，硅胶片常规工作目标为 **`55 °C`**（`TH0` 贴在硅胶片表面，只反映局部片温）。`WAX_PRINT_START` 从 `TH0` 首次有效读数达到 **`>= TEMP`**（不再从 `T - 1.5 °C` 放行）开始闭环保温 **`40 s`**，正常回差波动不重计；`40 s` 后由独立子宏 `_WAX_POST_SOAK_CHECK` 读取最新 `target` 与实测片温（避开 Klipper 单宏预解析旧值），确认目标未变且片温处于 **`T ± 1.0 °C`** 内才放行。`1200 s` 仅作空闲超时保护，不得当作打印时长或预热截止时间。

```gcode
; === 作业头（GH / Python 统一输出）===
M83                                       ; 强制相对挤出
G21                                       ; 毫米单位
G90                                       ; XYZ 绝对坐标
WAX_PRINT_START TEMP=55                   ; 关蜡扇/热床 -> idle_timeout=1200 -> 等>=55C -> 保温40s -> 独立子宏复核55+/-1C
G28                                       ; 回零（R4.0 双 Z 上限位 + Y_max 右前；未完成 T2 校准禁下发）
WAX_PRIME_PRELOAD PRELOAD=0.6 SPEED=1.5   ; 废料区预压消丝杆空回（纳入 0-28 mm 峰值累计）

; === 路径主体（逐点生成；打印全程不覆盖温度、不启蜡头工艺风扇）===
G1 X... Y... Z... F600
G1 X... Y... E0.05 F300
; 长空移前（当前 0.45 / 0.42 为初值，待实测标定；纳入 0-28 mm 峰值累计）：
WAX_TRAVEL_DEPRESSURIZE RETRACT=0.45 SPEED=6.0
G1 Z... F300
G0 X... Y... F1800
G1 Z... F300
WAX_TRAVEL_RECOVER RECOVER=0.42 SPEED=3.0

; === 作业尾（取消自动回抽与复位；不传 RELIEF，不追加负向 E 或滑块回零）===
WAX_PRINT_END                             ; M400 -> 关热/关蜡扇 -> 恢复600s超时 -> 清skew（滑块停留在当前位）
M84                                       ; 释放电机（需实机验证释放后滑块不在余压下自行滑移）
```

- **正常结束与人工卸压**：`WAX_PRINT_END` 已完全移除默认 `2 mm` 回抽参数与自动调用 `WAX_STOP_RELIEF`；滑块停在结束位置，余压处理与复位至 `0 mm` 由人工确认执行，拆筒/添料前仍必须先确认已卸压（可手动调用 `WAX_STOP_RELIEF` 或机械卸压）。
- **取消、报错与预热失败**：`WAX_SAFE_ABORT` 第一时间无条件 `TURN_OFF_HEATERS`、`SET_FAN_SPEED FAN=wax_cooling_fan SPEED=0.0`、`SET_IDLE_TIMEOUT TIMEOUT=600` 与 `SET_SKEW CLEAR=1`（不等待 `M400` 运动完成），凡需中断报错的宏必须先执行 `WAX_SAFE_ABORT`（或 `M140.1 S0`）再由独立子宏 `_WAX_ABORT_RAISE` / `_WAX_BED_BLOCK_RAISE` 触发 `action_raise_error`（防止同宏 Jinja 中断导致关热命令未执行）。CB1 上电后须同步实查 `mainsail.cfg` 的 `CANCEL_PRINT`、`PAUSE` 与 `on_error_gcode` 退出路径。

---

## 3. 保留边界与待验证项

1. **热控与保护边界（不放松现有保护）**：保留 `24V 10W` `50×50 mm` 硅胶片、`2 mm` 发泡硅胶隔热垫、`TH0` 贴片、`max_power: 0.75`、`control: watermark`（`max_delta: 1.0`）、`[verify_heater extruder]`（`check_gain_time: 70`、`heating_gain: 1`、`hysteresis: 5`、`max_error: 120`）。`WAX_PRINT_START` 上限 **`55 °C`** 与 `[extruder] max_temp: 60` 本轮维持不变；`60 °C` 目标 / `65 °C` 保护上限仅作拟定需求记录，未经硅胶片过冲、管壁/蜡温、背胶/支架耐温及独立超温切断验收前**严禁放宽**。
2. **已知热惯性与固件防护备注**：`toolhead_wax_draft.cfg` 已补充 `max_extrude_only_distance: 30.0`（紧贴 `28 mm` 行程上限）与 `max_extrude_only_velocity: 10.0`（防止 Klipper 按 `21 mm / 2.3 mm` 面积比自动把单挤速度压到 `~4.89 mm/s` 误钳位空移回抽）；`watermark ±1.0 °C` 在关断瞬间因热惯性可能出现短暂过冲，若实机 `40 s` 复核在 `56 °C` 附近拦截，须先核实实时温升曲线再定是否调整回差或改 `PID`。
3. **其余保留项**：保留 `^EBBCan:PB6` 触发条件、现行电机方向（顺时针下压、逆时针上移）、电控盒与普通 PLA 头原有散热逻辑，以及启动宏下限 `35 °C` 与 `min_extrude_temp: 38` 的已知差异（`55 °C` 工况不受影响）；暂缓 PID 重调、自动识别互锁与复杂自动恢复。
