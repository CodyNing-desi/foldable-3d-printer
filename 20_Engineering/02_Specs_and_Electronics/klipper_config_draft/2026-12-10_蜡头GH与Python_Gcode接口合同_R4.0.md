# Fold Mix R4.0 蜡头 GH / Python 自写 G-code 接口合同（一页版）

> 日期：2026-12-16（更新 `24V 10W` 硅胶片与任务宏口径）｜适用组别：**第 11 组（主机/电控）× 第 8 组（蜡材挤出头）× 算法/场景路径线**  
> 关联配置：[`toolhead_wax_draft.cfg`](toolheads/toolhead_wax_draft.cfg) · [`macros_wax_extrusion_draft.cfg`](macros_wax_extrusion_draft.cfg) · [`printer_r4_draft.cfg`](printer_r4_draft.cfg)｜状态：**离线台架基线对齐（热态温差、耐温上限、导程与流量系数待 `T2/M3` 实测填值）**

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

## 2. 标准作业 G-code 头尾与生命周期分工（禁止各写各的起停）

- **对象区分**：整机联调下蜡头由标准 `[extruder]` 接管（支持标准 `M104/M109` 与 `WAX_PRINT_*` 宏）；当前 `kinematics: none` 独立台架由 `[heater_generic wax_heater]` 接管（须走 `SET_HEATER_TEMPERATURE` / `TEMPERATURE_WAIT`），两套参数与命名不得混用。
- **目标温区说明**：`TH0` 贴在 `24V 10W` 硅胶片表面，片温 $\neq$ 管壁温 $\neq$ 蜡温；在耐温与带料温差验收前，**禁止在作业头写死 `M109 S60`**。

```gcode
; === 作业头（GH / Python 统一输出）===
M83                                       ; 强制相对挤出
G21                                       ; 毫米单位
G90                                       ; XYZ 绝对坐标
WAX_PRINT_START TEMP=<APPROVED_PAD_TEMP>  ; 校验已批准片温（当前台架封顶 55 C）、锁热床、临时放宽空闲超时并等片温到位
G28                                       ; 回零（R4.0 双 Z 上限位 + Y_max 右前；未完成 T2 校准禁下发）
WAX_PRIME_PRELOAD PRELOAD=0.6 SPEED=1.5   ; 废料区预压消丝杆空回

; === 路径主体（由 GH / Python 逐点生成；禁止在路径中重复下发加热指令）===
G1 X... Y... Z... F600                    ; 先到位
G1 X... Y... E0.05 F300                   ; 带挤出路径（低速粘稠挤出）
; 每次长空移前固定三步：
WAX_TRAVEL_DEPRESSURIZE RETRACT=0.45 SPEED=6.0
G1 Z... F300                              ; 微 Z-hop 防刮
G0 X... Y... F1800                        ; 空移到位
G1 Z... F300                              ; 落回层高
WAX_TRAVEL_RECOVER RECOVER=0.42 SPEED=3.0

; === 作业尾（正常结束：先等队列完成并立即关热，再做余温卸压，禁止依赖 600s 空闲超时）===
WAX_PRINT_END RELIEF=2.0                  ; M400 -> TURN_OFF_HEATERS -> 恢复 600s 超时 -> 清 skew -> 卸压 -> 兜底关热
M84                                       ; 释放电机
```

- **暂停与恢复**：暂停即停止挤出；短暂停留限时由联调确认，超时必须关热（禁止无限保温）。恢复前须重新校验目标与实测片温，未达许可温区不得继续推料。
- **取消、报错与预热失败**：一律调用 `WAX_SAFE_ABORT`（第一行无条件 `TURN_OFF_HEATERS` + `SET_IDLE_TIMEOUT TIMEOUT=600` + `SET_SKEW CLEAR=1`），**关热绝不依赖前置回抽或未回零运动是否成功**。

---

## 3. 跨组安全硬边界

1. **温度上限与热保护（`24V 10W` 硅胶片实测基线）**：原 `30W` 加热棒已于 2026-12-14 熔损隔离停用，现用 `24V 10W`（`50×50 mm`）硅胶片（`TH0` 贴片表面、`max_power: 0.75`、`control: watermark`、`max_delta: 1.0`）。在背胶/隔热垫/PETG 支架耐温与带料温差验收前，**`max_temp` 锁在 `60 °C`**（配合 `watermark ±1 °C`，工作目标须 `< 59 °C`，暂定 `WAX_PRINT_START` 上限 `55 °C`），严禁照搬旧 `75 °C` 或靠取消保护通过测试。**严禁关闭 `[verify_heater extruder]`**（当前实测基线 `check_gain_time: 70`、`heating_gain: 1`、`hysteresis: 5`、`max_error: 120`，整机使用前须复核故障响应时间）。
2. **双头全局 `idle_timeout: 600` 隔离**：全局 `[idle_timeout]` 保留 `600 s` 以保护 `200 °C` Sprite Pro PLA 头与 `122 W` 热床；蜡头仅允许在 `WAX_PRINT_START` 内临时放宽超时，任何正常结束、取消、暂停超时或错误退出路径都必须立即关热并恢复 `600 s`。
3. **热床隔离**：蜡模式下 `[gcode_macro M140]` / `[gcode_macro M190]` 会对任何 `S > 0` 直接报错并置零；若仍需兼容第三方切片器模板，请删去模板里的升温行。
4. **活塞行程与拆装**：`wax_plunger_home`（`^EBBCan:PB6`）回零与满程上限待实测标定；任何加注或换筒操作前必须先跑 `WAX_STOP_RELIEF` 卸压，严禁带压拆筒。
5. **未实测项留白原则**：当前片温与蜡温对应关系、耐温上限、`rotation_distance`、喷嘴实际 `Y_offset`、`WAX_TRAVEL_DEPRESSURIZE`/`RECOVER` 参数及 $k_{\text{wax}}$ 均为**草案或台架初值**，须通过实测后再冻结为 `v1.0` 正式合同。
