# 第 8 组蜡头加热台架测试 · Agent 交接单（错峰复用 CB1 + M8P + EBB36 CAN 方案）

> 更新时间：2026-12-07 17:25（新加坡时间）  
> 适用场景：第 8 组使用自己的笔记本连接同一 2.4 GHz 热点，直接通过 **Moonraker HTTP API + Mainsail 网页**在已打通的 **`CB1 ↔ Manta M8P V2.0 ↔ EBB36 CAN V1.2.1`** 三节点总线上完成蜡头单温区加热（`HE0` `24V 30W` + `TH0` 拓竹 A1 `100K NTC 3950` + `FAN2` `4010` 风扇）温升与 `60 °C` PID 标定。  
> **零凭据依赖**：`CB1` 的 `moonraker.conf` 已信任 `10.0.0.0/8` 局域网段，**不需要第 11 组电脑的 SSH 私钥、不需要 Linux 密码、严禁重新刷写 `EBB36` 固件**。

---

## 1. 给接手 AI Agent 的已知事实（勿重复折腾）

1. **三节点 CAN 总线已于 `2026-12-07 17:07` 实测跑通 `ready`（`1 Mbps`、`0` 错帧）**：
   - 上位机：`BIGTREETECH CB1 V2.2`（Klipper `v0.13.0-636-g293e1e9d`，Moonraker `http://10.117.16.1:7125`，Mainsail `http://10.117.16.1/`）。
   - 主板 CAN 桥：`Manta M8P V2.0`（已刷 `v0.13.0-636` USB-to-CAN Bridge，`canbus_uuid: 5813e9584280`）。
   - 蜡头工具板：`EBB36 CAN V1.2.1`（已刷官方 CAN 固件 `v0.12.0-9-gbb4711c5d`，**`canbus_uuid: 2ddc550f83f9`**，已实测与主机 `v0.13.0-636` 直接兼容握手，**严禁重刷 USB 固件**）。
   - 终端电阻：`M8P` 与 `EBB36` 两端均已插 `120R` 跳线帽，断电实测 `CAN_H–CAN_L = 58.5 Ω`。
2. **本机代理避坑**：若测试电脑开着 Clash / TUN 代理，命令行调用 `curl.exe` 访问 `10.117.16.1` **必须带 `--noproxy '*'`**（本目录脚本 `deploy_wax_heater_http.ps1` 已内置）。
3. **跨组错峰原则**：测试加热的 15–20 分钟窗口内，第 11 组不得插拔主板驱动或断电；本目录测试配置 `printer_bench_wax_heater_only.cfg` 保持 `kinematics: none`、**不使能任何步进电机驱动**，测试完毕必须执行 `rollback` 恢复无加热安全基线归还第 11 组。

---

## 2. 上 24V 前硬件接线与五道死线（通电前人工逐条核对）

> **最高危提醒**：前序三节点通信是在**纯 5V USB** 下测通的，当时两块板都插着 `VUSB` 跳线帽和 USB-C 线！**切 24V 测加热前必须先把它们全部拔掉！**

1. **双拔 USB-C + 双拔 `VUSB` 跳线帽（死线 1）**：
   - 拔掉 `M8P` 和 `EBB36` 上的 **两根 USB-C 线**；
   - 拔掉 **`M8P` 上的 `VUSB` 跳线帽** 与 **`EBB36` 上的 `VUSB` 跳线帽**（防 24V 经板载稳压反灌烧板）；
   - **保留** `M8P` 与 `EBB36` 两块板上的 **`120R` CAN 跳线帽不拔**。
2. **冷态万用表必测两项阻值（死线 2）**：
   - `24V 30W` 加热棒冷态电阻：**`16–23 Ω`**（名义 $24^2 / 30 = 19.2\ \Omega$；若 `< 10 Ω` 短路或 `OL` 断路严禁上电）；
   - 拓竹 A1 `100K NTC 3950` 室温阻值：**`80–125 kΩ`**（`20–25 °C`），且**传感器探头必须已经紧固贴合在加热块/针筒测温孔内**（严禁悬空加热，否则 40 秒内必定热脱耦飞温或触发 `verify_heater` 停机）。
3. **`EBB36 V1.2.1` 外设引脚核对（死线 3，对照同仓 `../EBB36_V1.2.1_DFU刷写留证_20261204/reference/EBB36_CAN_V1.1_V1.2_PIN.png`）**：
   - **加热棒（不分正负）** → 接右下绿端子 **`Hotend 0`（`PB13 / VIN`）**；
   - **`100K NTC 3950`（不分正负）** → 接 **`TH0`（`PA3 / GND`）**，确认旁边 **`PT1000` 跳线帽处于拔除（断开）状态**；
   - **`4010` 24V 散热风扇（注意正负）** → 接 **`FAN2`（`PA1 / VIN`）**（注：V1.2 板上 `FAN1` 是 `PA0`、`FAN2` 是 `PA1`）；
   - **（可选）活塞原点常闭（NC）微动** → 接 5 针 `Endstop` 口相邻的 **`GND` + `PB6`**。
4. **24V 供电与 CAN 接线核对（死线 4）**：
   - 确认 `LRS-350-24` 220V 插头处于拔下状态、绿灯熄灭、侧面档位在 **`230V`**；
   - `24V / GND` 一路接 `M8P` 左侧红盖下第 3 颗 `POWER -`（黑）/ 第 4 颗 `POWER +`（红）（**`MOTOR_POWER` 第 1/2 颗保持空置不接**，物理隔离主机步进电机）；
   - `24V / GND` 另一路（推荐串 `5A` 保险丝）接 `EBB36` 顶部 4 针口 `VIN`（右上）/ `GND`（左上），`M8P CAN_L`（左）↔ `EBB36 CAN-L`（左下），`M8P CAN_H`（右）↔ `EBB36 CAN-H`（右下）；若动过线，断电复测 `CAN_H–CAN_L ≈ 58.5 Ω` 且 `24V/GND` 无短路反接。
5. **温度上限（死线 5）**：蜡头正常工作上限锁定 **`65.0 °C`**（配置已设 `max_temp: 75` 硬切断，宏已拦截 `> 65 °C` 请求）。

---

## 3. 接手电脑快速执行步序（全程纯 HTTP，约 15–20 分钟）

在拉取最新仓库后，将笔记本 Wi-Fi 连到 CB1 所在的 **2.4 GHz 热点**（获取 `10.117.16.x` 地址），在 PowerShell 进入本目录：
`fold_mix_v2\02_Engineering\klipper_config_draft\wax_heater_bench_test`（云盘路径为 `20_Engineering\02_Specs_and_Electronics\klipper_config_draft\wax_heater_bench_test`）。

### Step 1：给 24V 上电，只读检查三节点在线
```powershell
powershell -ExecutionPolicy Bypass -File .\deploy_wax_heater_http.ps1 -Action status
```
看到 `Klipper state : ready` 且 `M8P_MCU`、`EBB36_MCU` 均正常报出芯片温度（约 `30–45 °C`），同时浏览器可打开 `http://10.117.16.1/`。

### Step 2：一键部署单头加热配置并核对室温
```powershell
powershell -ExecutionPolicy Bypass -File .\deploy_wax_heater_http.ps1 -Action deployWaxHeater
```
逐条核对终端弹出的 5 项安全提示后输入大写 `YES`。重启完成后：
- **先看 `wax_heater` 初始温度**：必须在 **`15–35 °C`** 合理室温区间！若显示负数（断路）或 `> 80 °C`（短路/误插 `PT1000` 跳线），**严禁加热**，立刻断电查 `TH0` 接线。

### Step 3：在 Mainsail 控制台（`http://10.117.16.1/`）依次执行测试
1. **测风扇（若已接 `FAN2`）**：在控制台发 `SET_FAN_SPEED FAN=wax_cooling_fan SPEED=1.0` 确认转动，再发 `SET_FAN_SPEED FAN=wax_cooling_fan SPEED=0.0` 关停。
2. **20 秒热耦合防呆快检**：发 `WAX_HEAT_40`，盯紧温度曲线 15–20 秒确认温度平滑上升（证明加热棒与 NTC 导热正常），发 `WAX_OFF` 停热。
3. **`60 °C` PID 自整定（核心数据）**：发 `WAX_PID_60`（等价于自动关风扇并执行 `PID_CALIBRATE HEATER=wax_heater TARGET=60`）。等待约 3–5 分钟振荡结束，**第一时间把控制台输出的 `pid_Kp`、`pid_Ki`、`pid_Kd` 三个数抄进 [`wax_heater_test_record.md`](wax_heater_test_record.md)**！（**切勿只点 `SAVE_CONFIG` 而不抄数**，因为 Step 4 回滚会覆盖 `printer.cfg`！）
4. **（可选）稳态保温与 `> 56 °C` 风扇联动复核**：若需现场装入 `pid_Kp/Ki/Kd` 测 5 分钟 `60 °C` 保温，可在 Mainsail 点 `SAVE_CONFIG` 后发 `WAX_HEAT_60` 观察稳态波动；测完发 `WAX_AUTO_FAN ENABLE=1` 再发 `WAX_OFF`（或手动目标设 `0`），验证 `> 56.0 °C` 自动开风扇、自然冷却至 `<= 54.0 °C` 自动关风扇。

### Step 4：降温并一键回滚归还主控（必做！）
1. 发 `WAX_OFF`（或脚本 `-Action off`），观察 Mainsail 曲线确认 `wax_heater` 降至 **`< 40 °C`**；
2. 执行一键回滚，将 CB1 恢复为无加热、无电机的安全三节点只读基线：
```powershell
powershell -ExecutionPolicy Bypass -File .\deploy_wax_heater_http.ps1 -Action rollback
```
确认终端打印绿字 `Rollback complete`（`kinematics : none`，`wax_heater : (not enabled)`），关闭 220V 等电源灯熄灭，将填好的 [`wax_heater_test_record.md`](wax_heater_test_record.md)（特别是 **`pid_Kp / pid_Ki / pid_Kd`** 和冷态阻值）同步回仓库或发回第 11 组写入 [`../toolheads/toolhead_wax_draft.cfg`](../toolheads/toolhead_wax_draft.cfg)。

---

## 4. 目录文件清单
- `HANDOFF_第8组蜡头加热台架测试_Agent交接单.md` — 本交接说明（Agent 首读入口）
- `deploy_wax_heater_http.ps1` — 零 SSH 纯 HTTP 状态查询 / 部署 / 急停关热 / 回滚脚本（PowerShell 5.1）
- `printer_bench_wax_heater_only.cfg` — 单温区蜡头加热与风扇联动专用配置（零步进驱动使能）
- `printer_safe_3node_can_none.cfg` — 三节点只读安全回滚基线（与 CB1 当前活跃安全态一致）
- `wax_heater_test_record.md` — 冷态阻值、PID 参数与稳态数据记录表
