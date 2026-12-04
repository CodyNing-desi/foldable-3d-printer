# CB1 V3.1.0 + Manta M8P V2.0 上位机核心功能逻辑与运动学仿真留证（2026-12-02）

验收时间：2026-12-02 18:30 – 18:36（新加坡时间）  
通信通道：PC `COM7`（`115200 8N1`）本地串口直连控制  
供电与安全边界：仅 PC USB-A 口供电；`LRS-350-24`（24V 电源）、步进电机、加热棒、风扇均未接入；CB1 活跃 `printer.cfg` 严格保持 `kinematics: none`、`max_velocity: 1`、`max_accel: 1`；未刷写 M8P 固件；出厂及前序配置已保留于 `~/config_backup_20261202_factory/`、`~/config_backup_20261202_phase1/` 与新增 `~/config_backup_20261202_phase2_before_macros/`。

---

## 1. 部署上线交互式控制宏与 `> 56 ℃` 温控联动看门狗（对应需求 ②、④、⑥）

已更新 CB1 `~/printer_data/config/macros_foldmix_safe.cfg`（全 ASCII 控制台回显，彻底消除此前 `gcode_store` 中文 `?` 乱码），重启后 `GET /printer/info` 返回 `state: "ready"`，`/printer/objects/list` 确认注册以下对象：
- `gcode_macro PLUNGE_MM`（网页参数输入框：`MM`、`SPEED`、`LEAD`、`MICROSTEPS`、`STEPS_PER_REV`）
- `gcode_macro _TEMP_FAN_STATE`（状态存储：`enabled`、`threshold`、`hysteresis`、`fan_on`、`fan_speed`、`last_temp`、`trigger_count`、`source`）
- `gcode_macro SET_TEMP_FAN_RULE`（网页参数输入框：`THRESHOLD`、`HYSTERESIS`、`ENABLED`）
- `gcode_macro CHECK_TEMP_FAN_LINKAGE`（支持读取实时 `CB1_CPU` 或注入 `TEST_TEMP` 边界值）
- `delayed_gcode TEMP_FAN_WATCHDOG`（开机 2 s 启动，每 2 s 自动轮询一次）
- `gcode_macro RUN_DEMO_SEQUENCE`（3 步自动联动演示宏）

---

## 2. 需求 ⑥ 实测：`> 56.0 ℃` 自动开风扇看门狗与迟滞防抖（真机逻辑闭环）

### 2.1 `[delayed_gcode]` 看门狗对实时 `CB1_CPU` 温度的自主响应

| 步骤 | 操作指令 | 实时 `CB1_CPU` 温度 | `_TEMP_FAN_STATE` 实测结果 | 控制台日志（`gcode_store`） | 结论 |
| --- | --- | --- | --- | --- | --- |
| 1 | `SET_TEMP_FAN_RULE THRESHOLD=45.0 HYSTERESIS=2.0 ENABLED=1` 后等待 3.5 s（不手动调用检查宏） | `53.93–55.47 °C` | `fan_on: true`, `fan_speed: 1.0`, `trigger_count: 1`, `last_temp: 55.47` | `TEMP_FAN_LINKAGE: ON \| temp=54.25C > threshold=45.0C -> fan_speed=100% (sim_safe)` | 看门狗自主检测到超温并触发开启 |
| 2 | `SET_TEMP_FAN_RULE THRESHOLD=70.0 HYSTERESIS=2.0 ENABLED=1` 后等待 3.5 s | `52.95–54.90 °C` | `fan_on: false`, `fan_speed: 0.0`, `trigger_count: 1`, `last_temp: 54.9` | `TEMP_FAN_LINKAGE: OFF \| temp=53.93C <= off_point=68.0C -> fan_speed=0% (sim_safe)` | 看门狗自主检测到回落并关闭 |

> **自然升温实况补充（18:38）**：恢复默认 `THRESHOLD=56.0 °C` 后，因随后执行第 4 节离线编译导致 CB1 SoC 自然升温至 **`60.97 °C`**，`TEMP_FAN_WATCHDOG` 在无人干预下第三次自主触发开启（`fan_on: true`, `fan_speed: 1.0`, `trigger_count: 3`, `last_temp: 60.97`）。

### 2.2 精确 `56.0 ℃ / 54.0 ℃` 迟滞边界扫描（防抖验证）

暂停看门狗后设定正式规则 `THRESHOLD=56.0 HYSTERESIS=2.0`（开启点 `> 56.0 °C`，关闭点 `<= 54.0 °C`），依次注入 4 个边界温度并查询 `_TEMP_FAN_STATE`：

| 步序 | `TEST_TEMP`（°C） | 预期行为 | 实测 `fan_on` | 实测 `fan_speed` | 实测 `trigger_count` | 控制台回显 |
| --- | ---: | --- | --- | ---: | ---: | --- |
| 1 | `55.5` | 未超 `56.0 °C`，保持关闭 | `false` | `0.0` | `1` | （无切换） |
| 2 | `56.1` | 超过 `56.0 °C`，**触发开启** | **`true`** | **`1.0`** | **`2`** | `TEMP_FAN_LINKAGE: ON \| temp=56.10C > threshold=56.0C -> fan_speed=100% (sim_safe)` |
| 3 | `55.0` | 处于 `54.0–56.0 °C` 迟滞死区，**维持开启防抖** | **`true`** | **`1.0`** | `2` | （无频繁抖动切换） |
| 4 | `53.9` | 低于 `54.0 °C` 关闭点，**触发关闭** | **`false`** | **`0.0`** | `2` | `TEMP_FAN_LINKAGE: OFF \| temp=53.90C <= off_point=54.0C -> fan_speed=0% (sim_safe)` |

测试完毕后已恢复 `UPDATE_DELAYED_GCODE ID=TEMP_FAN_WATCHDOG DURATION=2.0`（默认 `56.0 °C / 2.0 °C`）。

---

## 3. 需求 ② & ④ 实测：参数化下压宏与自动演示宏

| 调用指令 | 实测 `gcode_store` 输出 |
| --- | --- |
| `PLUNGE_MM MM=10 SPEED=2 LEAD=2` | `echo: PLUNGE_MM [none sim_safe] \| dist=10.00mm \| speed=2.00mm/s \| lead=2.00mm/rev \| 16x microstep -> 1600.0 pulses/mm \| total_pulses=16000 \| step_rate=3200.0Hz \| est_time=5.000s` |
| `PLUNGE_MM MM=0.6 SPEED=1.5 LEAD=2` | `echo: PLUNGE_MM [none sim_safe] \| dist=0.60mm \| speed=1.50mm/s \| lead=2.00mm/rev \| 16x microstep -> 1600.0 pulses/mm \| total_pulses=960 \| step_rate=2400.0Hz \| est_time=0.400s` |
| `RUN_DEMO_SEQUENCE` | 依次输出 `FoldMix Status \| profile=toolhead_none \| kinematics=none \| CB1_CPU=53.6C \| M8P_MCU=37.0C`、`PLUNGE_MM ... total_pulses=16000`、`RUN_DEMO_SEQUENCE: 3/3 steps completed.` |

---

## 4. 需求 ④ 离线仿真：Klipper 真实运动规划器 + `STM32H723` 脉冲与加减速曲线验证

使用 CB1 本地 Klipper `v0.13.0-636-g293e1e9d` 源码编译出 `STM32H723`（`CLOCK_FREQ = 520,000,000 Hz`）协议字典 `klipper.dict`（`11 KB`，仅在 `/tmp/sim_h723_build/` 中，**未刷写任何固件**），以 `klippy.py -i ... -o ... -d ...` 批处理模式加载双 Z（`PB8` / `PB4`，`rotation_distance: 8.0`）+ 蜡头活塞轴 `wax_plunge`（`PE9`，`rotation_distance: 2.0`、`200` 步/圈、`16` 细分），执行 `G1 Z10.0 F300` 与 `MANUAL_STEPPER STEPPER=wax_plunge MOVE=10.0 SPEED=2.0 ACCEL=50.0 SYNC=1`，再经 `parsedump.py` 解析底层 `queue_step` 报文：

### 4.1 底层脉冲总数核对

| 运动轴 | 机械配置 | 指令行程与速度 | 理论脉冲数 | Klipper `queue_step` 实测总脉冲 | 报文包数 | 实测纯运动耗时 |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| `wax_plunge` (`OID=0`, `PE9`) | `TR8×2` 导程 `2.0 mm`，`16` 细分（`1600` pulses/mm） | `10.0 mm` @ `2.0 mm/s`（`a=50 mm/s²`） | `16,000` | **`16,000`**（0 误差） | `35` | `5.0329 s`（`3816001522 - 1198878477` ticks ÷ `520 MHz`，理论 `5.040 s`） |
| `stepper_z` (`OID=9`, `PB8`) | 导程 `8.0 mm`，`16` 细分（`400` pulses/mm） | `10.0 mm` @ `5.0 mm/s`（`F300`） | `4,000` | **`4,000`**（0 误差） | `23` | `2.295000 s` |
| `stepper_z1` (`OID=10`, `PB4`) | 导程 `8.0 mm`，`16` 细分（`400` pulses/mm） | 与 `stepper_z` 同步 | `4,000` | **`4,000`**（0 误差，与 `PB8` 完全一致） | `23` | `2.295000 s` |

### 4.2 `wax_plunge`（`PE9`）梯形加减速脉冲曲线实测切片

`parsedump.py` 原始报文（时钟基准 `520,000,000 Hz`）：
- **加速段起始包（`FIRST_5_PKTS`）**：`[(1198878477, 1, 0), (1345860, 1, 0), (926625, 1, 0), (753193, 1, 0), (651278, 1, 0)]`
  - 步间间隔从 `1,345,860` ticks（`0.241 mm/s`）依次缩短至 `926,625`（`0.351 mm/s`）、`753,193`（`0.431 mm/s`）、`651,278`（`0.499 mm/s`），呈标准恒加速度递增。
- **匀速巡航段（`MID_5_PKTS`）**：`[(162500, 800, 0), (162500, 800, 0), (162500, 800, 0), (162500, 800, 0), (162500, 800, 0)]`
  - 间隔恒定 `162,500` ticks、`add=0`，换算速度 `520,000,000 / (162,500 × 1600) = 2.000 mm/s`（`3,200.0 Hz`），每 `0.25 s` 稳定下发 `800` 脉冲。
- **减速段末尾包（`LAST_5_PKTS`）**：`[(536890, 2, 32630), (663865, 1, 0), (753194, 1, 0), (926624, 1, 0), (1345859, 1, 0)]`
  - 与加速段呈严格对称镜像减速至静止。

全部 `/tmp/sim_*` 临时文件已在验证后清理，`git -C ~/klipper status --short` 保持干净。

---

## 5. Mainsail UI 数据库检查（需求 ① & ②）

读取 Moonraker `mainsail` 数据库命名空间（已备份至 `~/config_backup_20261202_phase2_before_macros/mainsail_db.json`），当前仅包含 `initVersion: "2.17.0"` 与 `gcodeViewer` 缓存；为避免离线直接写入未经前端校验的数据库结构破坏 Mainsail UI 初始化状态，温度预设留待有局域网浏览器访问 Mainsail 设置页时直接点选保存。

---

## 6. 本轮测试后的状态与仍属 `待实测` 边界

- **已实测 / 离线仿真验证完成**：① Web 控制与接口（Wi-Fi & 本地回环）；② 参数化输入宏 + `CB1_CPU`/`M8P_MCU` 实时温度遥测 + `PF0` GPIO 读取；③ G-code 上传/调度/暂停/恢复/层暂停/取消/历史与自动换头脚本；④ `TR8×2` 下压换算与 Klipper `STM32H723` 梯形加减速脉冲仿真；⑥ `> 56.0 °C` 温控开风扇看门狗与 `2.0 °C` 迟滞防抖；⑦ 软件急停与 `M112` 互锁宏恢复。
- **仍属 `待实测`（不可由离线测试推断通过）**：
  - 真实电机接入后的运动方向、机械量具位移校核与限位归零（④）；
  - 真实加热棒与 NTC/PT1000 接入后的温度 PID 闭环调参曲线与 `85 °C` 热保护实测（⑤）；
  - 真实 24V 风扇转动响应（⑥）；
  - 实体急停开关、左右柱微动开关与 K1 安全继电器物理断电（⑦）；
  - 有线网口 `eth0` 与 12.11 四项可行性验证（V1–V4）。
