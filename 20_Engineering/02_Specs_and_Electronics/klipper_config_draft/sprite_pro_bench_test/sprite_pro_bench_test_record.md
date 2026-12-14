# Creality Sprite Pro 直连 Manta M8P V2.0 台架测试记录表

> 创建日期：2026-12-12  
> 状态：**Stage 0–5 + 热态 PLA 进丝方向（`dir_pin: PG12`）全部 PASS（已安全回滚 `deploySafe`）** — 2026-12-14 已回填 `E1–E4` 冷测阻值、于 `202.38 °C` 插 PLA 丝实测确认 `PG12` 向下吃丝并锁定两份 `.cfg`，退温至 `49.60 °C`（`FAN2=0%`）后再次回滚 `printer_safe_kinematics_none.cfg`（`state: ready`、`kinematics: none`、无 `[extruder]`）；仅 `D7 Vref` 与 `E3` 线色未补录  
> 适用对象：`Creality Sprite Pro` 完整升级套件 → `BIGTREETECH Manta M8P V2.0 + CB1 V2.2`（不经 `EBB36`，`kinematics: none` 零 XYZ 运动台架）  
> 配套配置与脚本：[`printer_bench_sprite_pro.cfg`](printer_bench_sprite_pro.cfg) · [`deploy_sprite_pro_bench_http.ps1`](deploy_sprite_pro_bench_http.ps1)

---

## 零、实物到货形态与 5 根短线识别（2026-12-12 实拍确认）

- **实物形态**：经 4 张实物照片核验，实际到货为 **`Ender-3 S1 / S1 Pro / S1 Plus` 原厂替换裸头**（电机印字 `BJ42D09-20V02`，不含 24P 转接小板、原装钢背板与 `1.3 m` 分立线束）；创想三维官网「完整升级套件」（`SKU: 4001020036` / `4001020042`）面向 `Ender-3 / Pro / V2 / Max`，属于不同配置。
- **不剪线安全警告**：除加热棒大红 2P 插头外，其余 4 个微型插头均为 **`Molex PicoBlade / MX1.25`（`1.25 mm` 间距）**。**严禁硬捅 `2.54 mm` 杜邦公针**（会撑松簧片影响退换，且 `1.25 mm` 间距通 `24V` 极易短路烧毁 `M8P` MOS 管）。
- **机械组提醒**：裸头无原装背板，请直接用卡尺实测背面灰色机身 `4×M3` 螺孔与黑色电机顶部 `2×M3` 螺孔坐标，不要直接套用社区背板 `31×31 mm` 孔距。

| 实拍线束与插头外观 | 功能 | 对应 `M8P` 接口 |
| --- | --- | --- |
| **大红 2P 插头 + 两根最粗红线**（从黑硅胶套加热块引出） | 加热棒（`24V 40W`） | `HE0` (`PA0`) |
| **小红 `MX1.25` 2P 插头 + 最细深褐/黑线**（紧挨加热棒引出） | 热敏电阻 `NTC 100K` | `TH0` (`PB0`) |
| **白 `MX1.25` 4P 插头 + 黑套管（红蓝黄黑 4 线）**（插电机侧面） | 挤出步进电机 | `Motor5`（插借入 `D7`） |
| **白 `MX1.25` 2P 插头 + 红黑细线（带 `F1` 白标签）**（连侧面立装涡轮扇） | 喉管散热扇（吹银色鳍片） | `FAN2` (`PF6`，`VF2=24V`) |
| **白 `MX1.25` 2P 插头 + 红黑细线**（连底部 `Caution Hot` 罩风扇） | 模型吹料扇（吹黄铜喷嘴） | `FAN3` (`PF8`，`VF3=24V`) |

- **`2026-12-14` 线下接线进度**：微信原稿与工作区已归档版 [Fold_Mix_SpritePro_打印头延长线_乐高式小白说明书.html](Fold_Mix_SpritePro_打印头延长线_乐高式小白说明书.html) SHA-256 一致；用户确认昨晚已按手册完成延长线制作并将 `HE0 / TH0 / FAN2 / FAN3 / Motor5` 全部接入 `Manta M8P V2.0`。CB1 启动卡 `E:\system.cfg` 已备份至 `E:\system.cfg.bak_20261214` 并切回 `你宁导开的网`（密钥未写入工作区）。

---

## 一、开箱验件与冷态万用表门禁（通电前必过）

| 检查项 | 预期规格 / 判据 | 实测值 / 结论 | 状态 |
| --- | --- | --- | --- |
| 1. 套件完整性 | 原装金属喷头本体（`0.4 mm` 喷嘴、双风扇、24P 插座）、**原装安装背板**、**`1.3 m` 24P 转分立主板端子线束**、`24V` 铭牌 | 到货为 `Ender-3 S1` 替换裸头（实测净重 `281 g`），已按自延线方案直连 `M8P` | PASS（裸头改接） |
| 2. 线束分立端子核对 | E 电机 4 芯、`HEAT±` 2 芯、`TH/NTC` 2 芯、喉管扇 2 芯、模型吹料扇 2 芯（必要时核对 `JST-XH`/`JST-PH` 脚距与红黑极性） | 5 根短线已按 12 步手册延长接妥；`FAN2/FAN3` 已贴标（金属窗朝己红在右） | PASS |
| 3. `HE0` 加热棒冷阻 | 万用表测 `HEAT+` / `HEAT-`：预期 **`12–16 Ω`**（`24V 40W` 标称 `14.4 Ω`）；若测得 `~3.6 Ω` 则是 `12V` 严禁通电 | `11.3 Ω`（24V 约 `51 W`，非 12V；且已过 `200 °C PID` 实测） | PASS |
| 4. `TH0` 热敏冷阻 | 万用表测 `NTC` 两针：室温约 `20–30 °C` 时预期 **`80–125 kΩ`**（`100K NTC 3950`） | `94.3 kΩ`，手捂阻值下降=`是` | PASS |
| 5. `Motor5` 线圈配对 | 测 E 电机线两两导通与线圈电阻（预期两对独立线圈 `A1-A2` / `B1-B2`，对应 `M8P` `1A-1B` / `2A-2B`，不短路不交叉） | 恰 2 对导通：`1–2 (1.5 Ω)`、`3–4 (1.7 Ω)`（线色未补录） | PASS |
| 6. `M8P` 双风扇电压跳线 | **`VF2` 与 `VF3` 跳线帽必须横插在最下面一行 `VIN (24V)`**（禁止插 `+5V` 或 `+12V`） | 已横插 `VIN (24V)`，Stage 1/3 实测双扇正常 | PASS |
| 7. `Motor5` 与借入 `D7` 核对 | 拔除 `Motor5` 下方 **`4×3 UART` 跳线帽**，保留右侧 `VM+VBB` 两针帽；**红 8 针（信号侧）对齐左红、黑 8 针（电源侧）对齐右黑**；`R110 = 0.11 Ω` 下 `I_RMS ≈ Vref / 1.414`，`0.55–0.60 A` 对应 **`Vref = 0.78–0.85 V`**（冷测建议先设 **`0.60–0.80 V`**） | `4×3 UART` 帽已拔、补插 `VM+VBB` 后 Stage 2 与 `202.38 °C` 吃丝 PASS（`Vref` 按省事口径未测） | PASS（`Vref` 未测） |
| 8. 安全与供电门禁 | `M8P` `USB-C` 与 `VUSB` 跳线已拔；热端悬空远离易燃物与线束；盒内双 `4010` 扇正常 | `USB-C`/`VUSB` 已拔、热端悬空、双盒扇 `100%` | PASS |

---

## 二、Manta M8P V2.0 实插引脚对照表

> 参考图：[`m8p_v2_0_interface.webp`](../motor_bench_test/m8p_v20_wiring_ref/m8p_v2_0_interface.webp) · [`m8p_v2_0_pin.webp`](../motor_bench_test/m8p_v20_wiring_ref/m8p_v2_0_pin.webp)

| Sprite Pro 回路 | M8P V2.0 实体接口 | Klipper 引脚 | 极性与跳线要求 |
| --- | --- | --- | --- |
| 挤出步进电机 | **`Motor5`**（左起第 6 个电机座：`M1/M2/M3A/M3B/M4/M5`） | `PG13 / PG12 / !PG15` | 插借入 **`D7`**，拔除 `4×3 UART` 帽，保留 `VM+VBB` |
| 加热棒 `40W` | **`HE0`**（左下角螺钉端子最左侧第 1 组） | `PA0` (`VBB/PA0`) | 无正负之分，压紧不露铜丝、线头不碰邻极 |
| 热敏电阻 `NTC` | **`TH0`**（中间黑排座从下往上第 2 个，`THB` 之上） | `PB0` (`PB0/GND`) | 无正负之分 |
| 喉管散热扇（常转/温控） | **`FAN2`**（左下第 3 个 2-pin 扇座，右数第 2 个，左侧为 `FAN0/FAN1`） | `PF6` (`heater_fan >=50°C`) | 左红正、右黑负；**`VF2` 最下行横插 `VIN (24V)`** |
| 模型吹料扇（可控） | **`FAN3`**（`FAN0..FAN3` 最右侧第 4 个 2-pin 扇座） | `PF8` (`[fan]`) | 左红正、右黑负；**`VF3` 最下行横插 `VIN (24V)`** |

---

## 三、分阶段通电实测记录（Stage 0–5 全部 PASS）

| 阶段 | 执行命令 / 宏 | 观察与通过判据 | 实测记录 | 状态 |
| --- | --- | --- | --- | --- |
| Stage 0：部署与常温读数 | `.\deploy_sprite_pro_bench_http.ps1 -Action deploySpriteBench -HostIp <CB1_IP>`<br>Mainsail：`BENCH_FANS_ON`、`SPRITE_BENCH_STATUS` | Klipper `state: ready`，`kinematics: none`；`extruder` 室温读数 **`15–35 °C`** 无 `ADC out of range`；双盒扇正常 | `2026-12-14` · `10.75.176.1`：已备份原第 8 组配置并部署 `printer_bench_sprite_pro.cfg`，`state: ready`、`kinematics: none`、`M8P` `v0.13.0-636-g293e1e9d`；`BENCH_FANS_ON` 后 `extruder = 22.27 °C / target 0.0 °C (PWM 0.0%)`、`CB1_CPU = 41.13 °C`、`M8P_MCU = 35.01 °C`、`FAN2 = 0%`、`FAN3 = 0%` | PASS |
| Stage 1：吹料扇 `FAN3` | `SPRITE_PART_FAN SPEED=0.5` → `SPEED=1.0` → `SPEED=0` | `FAN3 (PF8)` 吹料扇顺滑起转与调速，风向对准喷嘴、无擦碰 | `2026-12-14`：`SPRITE_PART_FAN 0.5 → 1.0 → 0`（`fan.speed 0.502 → 1.0 → 0.0`）全部返回 `ok`；用户确认喷料嘴处明显有风且归零停转正常（未细辨半速/全速体感差） | PASS |
| Stage 2：挤出电机冷态核向 | `SPRITE_E_BUZZ`<br>`SPRITE_E_MOVE DIST=10 VEL=3`（或塞一小段耗材观察进退） | 齿轮震动后顺滑单向转动；确认 **`DIST=+10` 为向下进料**（若退料则将 `dir_pin` 改为 `!PG12`） | `2026-12-14`：首轮因漏插 `Motor5` `VM+VBB` 跳线帽无动作，补插后复跑 `SPRITE_E_BUZZ` + `SPRITE_E_MOVE DIST=20 VEL=3` + `M84` 全返回 `ok`；用户确认黑色挤出机大齿轮规律抖动并顺滑连续转动。随后补测 `202.38 °C` 热态插 PLA 丝运行 `SPRITE_E_MOVE DIST=25 VEL=2`，用户确认**往下吃丝**，已锁定 `dir_pin: PG12` 并同步两份 `.cfg` 注释 | PASS |
| Stage 3：`60 °C` 耦合 + `FAN2` 自启 | `SPRITE_HEAT_60`（盯紧 `20–30 s` 温升与温度曲线） | 温度平滑升至 `60 °C`；**`≥50 °C` 时 `FAN2 (PF6)` 喉管散热扇自动满转**；异常随时点 `SPRITE_OFF` | `2026-12-14`：`SPRITE_HEAT_60` 由 `24.63 °C` 起平滑升至 `50.59 °C`（`11 s`）→ `60.44 °C`（`23 s`），峰值 `61.84 °C`（`28 s`）；Klipper `FAN2` 输出 `100%` 且用户确认侧面喉管扇实际转起吹风，随后 `SPRITE_OFF` 切断加热（`target=0.0 °C`，`CB1 51.98 °C` / `M8P 40.96 °C`） | PASS |
| Stage 4：`200 °C` `PID` 标定 | `SPRITE_PID_200`（标定完成后回控制台读出并执行 `SAVE_CONFIG` 或记录） | `PID_CALIBRATE` 无报警完成；记录实测 `pid_Kp / pid_Ki / pid_Kd` | `2026-12-14`：`SPRITE_PID_200`（`FAN3=0%`）历时 `223 s`（峰值 `211.95 °C`）无报警完成；标定后 `target=0.0 °C`（`203.37 °C` 退温中，`FAN2=100%`、`CB1 53.60 °C`、`M8P 41.71 °C`），已回填 `printer_bench_sprite_pro.cfg` 与 `toolhead_sprite_pro_m8p_draft.cfg`：`Kp=21.264` / `Ki=1.201` / `Kd=94.093` | PASS |
| Stage 5：安全收尾回滚 | `SPRITE_OFF` → `.\deploy_sprite_pro_bench_http.ps1 -Action rollback -HostIp <CB1_IP>` | 回到 `printer_safe_kinematics_none.cfg`（`kinematics: none`，无 `[extruder]`） | `2026-12-14`：首轮及热态补测后均验证退温至 `<50 °C`（终轮 `49.60 °C`、`FAN2=0%` 自动停转），实跑修补版 `deploy_sprite_pro_bench_http.ps1 -Action rollback -HostIp 10.75.176.1` 回滚至 `printer_safe_kinematics_none.cfg`：`state: ready`、`kinematics: none`、无 `[extruder]`（`CB1 51.82 °C` / `M8P 42.05 °C`，盒扇保持开启） | PASS |
