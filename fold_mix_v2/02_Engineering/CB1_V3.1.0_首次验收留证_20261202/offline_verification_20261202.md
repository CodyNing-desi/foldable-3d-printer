# CB1 V3.1.0 + Manta M8P V2.0 离线深度验证与配置准备留证（2026-12-02）

验收时间：2026-12-02 17:04 – 17:17（新加坡时间）  
通信通道：PC USB-SERIAL CH340（`COM7`，`115200 8N1`）纯离线本地串口控制（CB1 `wlan0` / `eth0` 均为 `DOWN`，无外网、无局域网连接）。  
供电与负载边界：仅 PC USB-A 口供电；`LRS-350-24`（24V 电源）、步进电机、热端、热床、风扇均未接入；CB1 活跃配置严格保持 `kinematics: none`、`max_velocity: 1`、`max_accel: 1`；**未向 Manta M8P V2.0 刷写任何固件**，出厂备份 `~/config_backup_20261202_factory/` 未做任何修改。

---

## 1. 基线系统审计与长时通信稳定性（Step 1）

| 检查项 | 实测读数 | 说明 |
| --- | --- | --- |
| 系统在线时长 | `17:05:11 up 44 min`（load `0.02, 0.06, 0.07`） | 上一轮重启后稳定运行 44 分钟 |
| 时区与 NTP | `Asia/Shanghai (CST, +0800)`，`NTP service: active` | 时区准确 |
| 内存状态（`free -m`） | 总计 `969 MiB` / 已用 `302 MiB` / 空闲 `310 MiB` / 可用 `667 MiB`（zram swap `484 MiB` 未用） | 无触摸屏时 `KlipperScreen`（`134,480 KB`）+ `Xorg`（`95,520 KB`）共占约 `230 MB` RSS（约 `23.1%` 物理内存），待用户确认是否禁用以省内存 |
| 磁盘空间（`df -h`） | `/`（`mmcblk0p2`）：`29G` 总量 / 已用 `4.8G`（`17%`）；`/boot`（`mmcblk0p1`）：`256M` / `95M`（`38%`） | 空间充裕 |
| 网络接口（`ip -br`） | `eth0` `DOWN`、`wlan0` `DOWN`、`lo` `UNKNOWN 127.0.0.1/8` | 纯离线状态；`/etc/network/interfaces.d/can0` 已预置 `bitrate 1000000`、`txqueuelen 1024` |
| 核心服务与本地 HTTP | `klipper` / `klipper-mcu` / `moonraker` / `nginx` / `ssh` / `KlipperScreen` 为 `active`；`sonar` 为 `inactive`；`http://127.0.0.1/` 返回 `HTTP/1.1 200 OK` | `crowsnest` 为 `failed`（`journalctl` 实测原因：`ERROR: No usable Devices Found. Stopping`，即当前未接 `/dev/video0` USB 摄像头，重启 3 次后停止） |
| 44 分钟 MCU 通信统计 | `[mcu]`（`stm32h723xx`, `v0.11.0-267-g01ed8096`）：`send_seq=2743`、`receive_seq=2743`、`bytes_invalid=0`、`freq=399995742`；`[mcu CB1]`（`linux`, `v0.13.0-636-g293e1e9d`）：`send_seq=2783`、`receive_seq=2783`、`bytes_invalid=0` | 零无效包、零丢帧 |

---

## 2. 安全模块化骨架、实时温度遥测与 GPIO 互锁只读读取（Step 2）

已将 Phase-1 只读配置额外备份至 `~/config_backup_20261202_phase1/printer.cfg`（`207` 字节），随后在 `~/printer_data/config/` 部署安全模块化结构（仍保持 `kinematics: none`、`max_velocity: 1`、`max_accel: 1`）：

- `toolheads/toolhead_none.cfg`（提供 `FOLDMIX_STATUS` 宏，无任何加热/挤出/电机段）
- `toolhead_active.cfg` → 软链接指向 `toolheads/toolhead_none.cfg`
- `macros_foldmix_safe.cfg`（提供 `FOLDMIX_SELF_CHECK` 与 `FOLDMIX_INTERLOCK_SIM_TRIP`）
- `printer.cfg` 增配只读监测对象：
  - `[temperature_sensor CB1_CPU]`（`temperature_host`，`/sys/class/thermal/thermal_zone2/temp`）
  - `[temperature_sensor M8P_MCU]`（`temperature_mcu`，`sensor_mcu: mcu`）
  - `[gcode_button fold_interlock_readonly]`（`pin: ^PF0`，仅 `RESPOND TYPE=echo`，不触发 `M112`）

实测结果：
- `GET /printer/info`：`state: "ready"`（`Printer is ready`）。
- `GET /printer/objects/query`：
  - `temperature_sensor CB1_CPU`：`54.98 °C`（`min: 52.39`, `max: 57.25`）
  - `temperature_sensor M8P_MCU`：`36.8 °C`（`min: 36.6`, `max: 38.18`）
  - `gcode_button fold_interlock_readonly`：`state: "PRESSED"`（悬空上拉 `^PF0` 高电平在 Klipper 默认高有效下读取为 `PRESSED`——**重要工程提示：正式接入 K1 辅助触点时必须按实际常开/常闭电平核对 `^PF0` 与 `^!PF0` 极性**）。
- `GET /server/temperature_store`：两路传感器均有持续非空历史时序数组。
- `QUERY_BUTTON button=fold_interlock_readonly` → `// fold_interlock_readonly: PRESSED`；`FOLDMIX_STATUS` → `echo: FoldMix Status | profile=toolhead_none | kinematics=none | CB1_CPU=55.0C | M8P_MCU=37.1C`。

---

## 3. 功能 ③ 完整 G-code 调度链路实测（Step 3）

使用零运动、零加热、零挤出的 4 层测试文件 `foldmix_offline_sched_test.gcode`（`653` 字节，含 `SET_PRINT_STATS_INFO`、`M117`、`FOLDMIX_STATUS`、`FOLDMIX_SELF_CHECK`、`G4 P2500`）验证完整作业状态机：

1. **上传与元数据索引**：`POST /server/files/upload` 成功；`/server/files/metadata` 返回 `size: 653`、`uuid: de293834-d623-4a97-8ef5-3ae4709fd636`。
2. **启动 → 暂停 → 恢复 → 完工**：
   - `POST /printer/print/start` → `state: "printing"`，`info: {"total_layer": 4, "current_layer": 2}`，`progress: 0.542`，`display_status.message: "FoldMix Test L2/4"`；
   - `POST /printer/print/pause` → `state: "paused"`，`pause_resume.is_paused: true`；
   - `POST /printer/print/resume` → `state: "printing"`，`info.current_layer: 3`，`pause_resume.is_paused: false`；
   - 自动执行至完工 → `state: "complete"`，`total_duration: 11.1189 s`，`info.current_layer: 4`，`progress: 1.0`，`display_status.message: "FoldMix Test Done"`。
3. **指定层自动暂停（`SET_PAUSE_AT_LAYER`）→ 取消**：
   - 执行 `SET_PAUSE_AT_LAYER ENABLE=1 LAYER=2` 后再次启动打印；
   - 在第 2 层自动转入 `state: "paused"`（`gcode_store` 记录 `echo: PAUSE, forced by pause_at_layer [2]`）；
   - `POST /printer/print/cancel` → `state: "cancelled"`，`is_paused: false`。
4. **打印历史数据库（History DB）持久化**：
   - `GET /server/history/list?limit=5` 返回 `count: 2`（`job_id: "000001"` `status: "completed"`，`job_id: "000002"` `status: "cancelled"`）；
   - `GET /server/history/totals` 返回 `total_jobs: 2.0`，`total_time: 13.77158 s`。

---

## 4. 功能 ⑦ 软件互锁触发（`M112`）与恢复验证（Step 4）

- 下发 `POST /printer/gcode/script?script=FOLDMIX_INTERLOCK_SIM_TRIP`：
  - `GET /printer/info` 立即转入 `state: "shutdown"`（`Shutdown due to M112 command`）；
  - `GET /server/gcode_store` 记录 `!! Fold Mix SAFETY: ...` 与 `// Klipper state: Shutdown`（注：Klipper 内部命令行响应对非 ASCII 中文字符会转为 `?`，后续正式宏告警文本建议采用英文或中英双语 ASCII 关键字以便日志检索）。
- 下发 `POST /printer/firmware_restart`：
  - 约 5 秒内恢复为 `state: "ready"`（`Printer is ready`），`CB1_CPU`（`53.77 °C`）、`M8P_MCU`（`37.64 °C`）与 `fold_interlock_readonly`（`PRESSED`）均正常恢复采集。

---

## 5. Manta M8P V2.0 USB-to-CAN Bridge 固件离线预编译（Step 5 · 未刷写）

在 CB1 上基于本地 Klipper 源码（`v0.13.0-636-g293e1e9d`，编译后 `git status --short` 保持完全干净）完成目标为 **STM32H723 USB-to-CAN bridge** 的离线预编译验证，**未对 M8P 主板执行刷写**：

- 关键 Kconfig 校验值：
  - `CONFIG_MACH_STM32H723=y`（`CONFIG_MCU="stm32h723xx"`）
  - `CONFIG_STM32_FLASH_START_20000=y`（`CONFIG_FLASH_APPLICATION_ADDRESS=0x8020000`，128 KiB Bootloader）
  - `CONFIG_STM32_CLOCK_REF_25M=y`（`CONFIG_CLOCK_REF_FREQ=25000000`，`CONFIG_CLOCK_FREQ=520000000`）
  - `CONFIG_STM32_USBCANBUS_PA11_PA12=y`（`CONFIG_USBCANBUS=y`）
  - `CONFIG_STM32_CMENU_CANBUS_PD0_PD1=y`（`CONFIG_CANBUS_FREQUENCY=1000000`）
- 归档位置（CB1 本地）：`~/firmware_builds_20261202/`
  - `klipper_m8p_v20_canbridge_v0.13.0-636.bin`：`45,724` 字节，SHA-256 `986fea0c278b845defa1537f7c54036b32ea52199bf21e39be3aed6737b45244`
  - `m8p_v20_canbridge.config`：`4,278` 字节，SHA-256 `6eeaee10d991863eddb606de82fb4a444bf9314d74d4501634f45dbb1f1fc20d`
  - `klipper_m8p_v20_canbridge_v0.13.0-636.elf`：`1,791,420` 字节

---

## 6. 正式配置草案包与 `foldmix-head-detect.sh` 四用例自动测试（Step 6）

在本地工程目录 [`../klipper_config_draft/`](../klipper_config_draft/) 建妥完整台架配置草案（含 M8P V2.0 核实引脚、R2.9 待会签标记 `# TBD_R2.9_SIGNOFF`、PLA/蜡材分头配置、折叠标定宏与蜡材无 PA 挤出宏），并在 CB1 上对 [`foldmix-head-detect.sh`](../klipper_config_draft/foldmix-head-detect.sh) 执行 4 组模拟输入测试：

| 用例 | 模拟输入 | 脚本输出角色 | 更新后 `toolhead_active.cfg` 软链目标 | 结果 |
| --- | --- | --- | --- | --- |
| Case 1 | 检出 PLA UUID（`a1b2c3d4e5f6`） | `role=pla` | `toolheads/toolhead_pla.cfg` | 通过 |
| Case 2 | 检出 WAX UUID（`112233445566`） | `role=wax` | `toolheads/toolhead_wax.cfg` | 通过 |
| Case 3 | 无在线节点（`Total 0 uuids found`） | `role=none` | `toolheads/toolhead_none.cfg` | 通过 |
| Case 4 | 未知 UUID（`deadbeefcafe`） | `role=unknown_fallback_none` | `toolheads/toolhead_none.cfg` | 通过 |

测试临时目录 `/tmp/test_head_detect/` 已在验证后清理。

---

## 7. 干净重启与持久化复验（Step 7）

通过 `POST /machine/reboot` 冷重启 CB1 并在 `COM7` 复验：

| 复验项目 | 重启后实测结果 |
| --- | --- |
| `uptime` | `17:15:53 up 1 min`（确认已重启） |
| `systemd-analyze` | `Startup finished in 4.338s (kernel) + 22.489s (userspace) = 26.828s` |
| 核心服务状态 | `klipper`、`klipper-mcu`、`moonraker`、`nginx`、`ssh` 全部 `active` |
| `GET /printer/info` | `state: "ready"`，`Printer is ready` |
| 传感器与 GPIO 复读 | `CB1_CPU: 51.82 °C`、`M8P_MCU: 37.34 °C`、`fold_interlock_readonly: PRESSED` |
| 软链与备份完整性 | `toolhead_active.cfg -> toolheads/toolhead_none.cfg`；`~/config_backup_20261202_factory/` 与 `~/config_backup_20261202_phase1/` 均完好 |

---

## 8. 仍属 `待实测` 边界（不得推断通过）

以下项目必须等 `LRS-350-24` 24V 电源安全接入、机械定稿或实物/网线到位后方可实测：
- **有线网口 `eth0`**（点亮后尚未插路由器网线实测）及无线断线重连（`sonar`）；
- **④ 运动计算**：TMC2209 UART、X/Y/双 Z 方向与限位归零、`rotation_distance`、`Z_TILT_ADJUST`、YZ Skew 与 R2.9 软限位；
- **⑤ 温度 PID**：真实热床、蜡头双温区与 `EBB42/36` NTC/PT1000 测温、PID 整定与 `85 °C` 保护；
- **⑥ 温度联动与宏**：真实风扇调速、蜡材挤出/回抽宏、实际 `can0` 上电自动识别换头；
- **⑦ 硬件安全链**：实体急停按钮（NC）+ 左右柱互锁微动（NO）+ K1 安全继电器物理断电实测；
- **12.11 四项可行性验证（V1–V4）**。
