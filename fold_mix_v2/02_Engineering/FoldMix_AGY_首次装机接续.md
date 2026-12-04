# FoldMix 首次装机接续 · AGY

更新于 2026-12-02 18:37（新加坡时间）。本记录已在 `CB1 V2.2`（V3.1.0 MicroSD）首次点亮验收、`COM7` 纯离线深度验收及 7 项上位机核心逻辑/运动学仿真验收完成后更新；三份留证报告分别为 [`acceptance_evidence.md`](CB1_V3.1.0_首次验收留证_20261202/acceptance_evidence.md)、[`offline_verification_20261202.md`](CB1_V3.1.0_首次验收留证_20261202/offline_verification_20261202.md) 与 [`functional_verification_20261202.md`](CB1_V3.1.0_首次验收留证_20261202/functional_verification_20261202.md)，正式规格见 [`上位机功能规格与验收矩阵.md`](上位机功能规格与验收矩阵.md)。

## 任务

已完成 `CB1 V2.2`（Debian 13 / Klipper V3.1.0 MicroSD）点亮、局域网/Web UI/SSH/SCP 分层验收、出厂与 Phase-1 配置备份、安全模块化骨架部署（仍保持 `kinematics: none`）、`CB1_CPU`/`M8P_MCU` 实时温度与 `PF0` GPIO 读取、功能 ③ 完整 G-code 调度闭环、功能 ⑦ 软件互锁宏 `M112` 触发/恢复、M8P V2.0 USB-to-CAN 固件离线预编译（未刷写）、[`klipper_config_draft/`](klipper_config_draft/) 台架配置草案与 `foldmix-head-detect.sh` 四用例测试、以及二次干净重启持久化复验。下一阶段：完成 `LRS-350-24` 市电安全接线与空载直流验证（并可选插网线复测 `eth0`、确认是否停用占 ~230 MB 的 `KlipperScreen` 与 `crowsnest`）后，进入台架实测与正式 `printer.cfg` 联调。

## 目标文件

[Google 项目交接文档](https://docs.google.com/document/d/17SRvJUJjB621IxBniB9yOUyS5Kv3R3y27DxKRqW1OfQ/edit) 在“20_Engineering / 02_Specs_and_Electronics / 电控案例收集夹”（原“融合方案进度 / 02_Engineering / 电控案例收集夹”）。云端原文上次记录到网口灯灭，后续进度见本文件。若 Google 文档无法编辑，提供可直接粘贴的记录。

## 背景与现场

- 实物丝印 BIGTREETECH Manta M8P V2.0。此前口头按 eMMC 版排查，**2026-12-01 23:44 拆机实拍已更正**：核心板正面丝印为 **`BIGTREETECH_CB1_V2.2`**、背面标签 **`2632 V2.2 CB1`**，芯片为 Allwinner H616 + 2 颗 GigaDevice `GDP2BFLM` 内存颗粒 + `RTL8189FTV` 2.4G Wi-Fi 模块，**无板载 eMMC 颗粒**（属于必须插 `SOC-CARD` TF 卡启动的标准版 CB1；采购同学正在向商家核对订单）。
- 用户已将有数据能力的 Type-C 线接到 Windows 电脑，反馈 PWR 亮，四位开关下面的 3（RPIBOOT）、4（USBOTG）在 ON。之前用 5 V / 2 A 充电头试过，PWR 亮，当时用户没看到 ACT 亮，网口小灯灭。
- Windows 在 23:42:21 枚举 USB-SERIAL CH340（COM6，VID_1A86&PID_7523），驱动状态 OK、问题码 0。当前及系统保留的硬件记录均无 FEL 的 VID_1F3A&PID_EFE8。115200、8N1，DTR/RTS 关闭，被动监听 12 秒收到 0 字节。此次窗口在插线之后，可能错过早期输出。现有证据证明电脑枚举了串口桥；CB1 是否启动和 MCU 协议连接仍未知。
- 目前磁盘仅 0，KINGSTON OM8PGP41024N-A0，NVMe，1,024,209,543,168 字节，GPT，为 Windows 内置盘。尚无 eMMC 目标盘号。
- 用户试过三个路由器口。相同网线和同一路由器口接电脑 Motorcomm YT6801 可协商 100 Mbps。网线已插回 Manta。Windows Wi-Fi 为 192.168.1.100/24，TL-XDR3010 网关为 192.168.1.1，CB1 地址待查。192.168.1.101 身份未知，HTTP 曾拒绝连接。无 SSH、网页或正常重启的成功记录。
- 明纬 LRS-350-24 铭牌直流 24 V / 14.6 A。用户确认只有金属电源，缺少已装好的市电输入组件。电源保持断开。待合格人员完成保护接地、输入档位与端子防护检查，并实测直流输出电压和极性，再用于空载试机。USB 供电余量未测。无 micro-HDMI 线。
- 备用官方镜像 V3.1.0，Debian 13 Klipper，未写入。临时缓存 %LOCALAPPDATA%\Temp\FoldMix-CB1-V3.1.0\CB1_Debian13_Klipper_kernel7.0_20260430.img.xz。先前已与官方 SHA-256 比对。压缩件为 4219a3c582a777e96a0cf46d6516c4e8037d7709225c0e9c648dddc2dcdd5afc，解压流为 e6b4f1d373998d2c93e09a7def2ce3e99dfc164145f088332c73fa0af723709b。[官方镜像](https://github.com/bigtreetech/CB1/releases/tag/V3.1.0)

## 2026-11-30 23:49 – 2026-12-01 00:12 排查记录

- `23:50` 只读复查：`USB-SERIAL CH340 (COM6)`（`USB\VID_1A86&PID_7523\5&551BC54&0&3`，状态 `OK`）仍在，无 `VID_1F3A&PID_EFE8`，磁盘仍仅内置 Disk 0（`KINGSTON OM8PGP41024N-A0`，NVMe）。
- 核对官方 `BIGTREETECH MANTA M8P V2.0 PinOut.png`、`BIGTREETECH MANTA M8P V2.0-SCH.pdf`（第 3 页）与 `BIGTREETECH MANTA M8P V2.0 User Manual.pdf`（第 9、24 页）：
  - `SW2`（`SS-3390S-L2`）位于 Type-C 正下方、HDMI1 正上方。主板摆正（绿色接线端子在左、Type-C/HDMI 在右）时，靠板内/左侧为 `UART to USB`（CH340E），靠板边/右侧为 `USB-OTG`（经 `U6 RS2227XN` 接 CB1 `USB2_P/N`）。
  - `SW1` 四位拨码从上到下为 `1: eeprom-WP`、`2: NEXTRST`、`3: RPIBOOT`、`4: USBOTG`，右侧为 ON、左侧为 OFF。
  - 主板 `PWR` 红灯（`D3`）直接挂在 5 V 轨（经 `D2 DSS14`、`R2 1K`），亮灯仅说明主板 5 V 轨有电，不代表 CB1 已启动；官方手册第 24 页亦提示电脑 USB 口供电可能不足以完成 eMMC/BOOT 枚举。
- `23:57:35` 首次切换后复测：`COM6` 仍于 `23:57:35` 重新上线，确认当时 `SW2` 仍在 UART 档。
- `00:01` 再次切换 `SW2` 后复测：**`COM6` 彻底消失**，证实 `SW2` 已真正切到 `USB-OTG` 档；但 Windows 端仍未出现 `VID_1F3A&PID_EFE8`（亦无未知/报错 USB 设备，系统事件无新增 USB 枚举报错，磁盘仍仅 Disk 0）。
- `00:10` 用户口头复核：`SW1`（1/2 OFF、3/4 ON）、CB1 已装散热片并拧紧螺丝、`VUSB` 跳线帽已插紧、电脑端直连 USB-A 口、`PWR` 灯亮。不据此判定 eMMC 为空。

## 2026-12-01 19:38 – 23:52 排查与写卡记录

- `20:05` `SW1` 拨至全 OFF、空 `SOC-CARD`、`SW2` 切串口后，`COM7`（CH340）上线并在 39 ms 内打开 `115200 8N1` 只读录制 25 秒，收到 `0` 字节；切回另一端后 `COM7` 消失，仍无 `VID_1F3A&PID_EFE8`。
- `22:30 – 23:15` 经用户授权清空 `Disk 1`（`MXT-USB Storage Device`，31,914,983,424 字节，原 32 GB 拓竹卡），使用官方签名版 Raspberry Pi Imager `v2.0.12` 写入已校验 SHA-256 的官方 V3.1.0 镜像（`CB1_Debian13_Klipper_kernel7.0_20260430.img.xz`）并通过校验，生成 `BOOT`（`E:` 255.7 MB FAT）+ Linux 系统分区（5.47 GB）。
- `23:16 – 23:28` 初次误按 eMMC 版将 `E:\armbianEnv.txt` 设为 `fdtfile=sun50i-h616-bigtreetech-cb1-emmc.dtb`，上电 `COM6` 35 秒 0 字节、换 USB-A 5 V 充电头 `ACT` 仍灭且未见热点设备；拆掉 CB1 时主板左下 `5V`/`3.3V` 亮而右下 `PWR` 灭（`nPWR_LED` 悬空导致 `Q1` 关断，属正常电路现象）。
- `23:44` **拆机 7 张实拍近照一次性定位根因**：
  - 核心板正面丝印为 **`BIGTREETECH_CB1_V2.2`**、背面标签 **`2632 V2.2 CB1`**，芯片为 Allwinner H616 + 2 颗 GigaDevice `GDP2BFLM` + `RTL8189FTV` 2.4G Wi-Fi 模块，**无板载 eMMC**（103/105 脚为 Host USB1 而非 OTG，故永远不出 FEL 且空卡不亮 `ACT`/网口）。
  - 实拍同时确认主板与核心板两排 100-pin 针脚完好、装向正确（H616 在上、Wi-Fi 屏蔽罩在右下）、`VUSB` 跳线帽插紧、`SW1` 1–4 均在左侧 `OFF`、`SOC-CARD` 卡槽正确；实测纠偏确认 **`SW2` 靠板边外侧才是 `UART to USB`**（此前看反了 PinOut 图例滑块颜色）。
- `23:51` 已将 `E:\armbianEnv.txt` 恢复为 **`fdtfile=sun50i-h616-bigtreetech-cb1-sd.dtb`**（3,601 字节，无 BOM、LF 换行）；`E:\system.cfg` 已由用户本地填写 2.4 GHz Wi-Fi（1,471 字节，无 BOM、LF 换行，未记录任何密码）。

## 2026-12-02 15:52 – 16:22 首次点亮与分层验收记录

- **系统点亮与硬件枚举（`COM7` 只读首检 + SSH 复核）**：
  - 插紧 `SOC-CARD` 32 GB MicroSD 上电后，`COM7`（`115200 8N1`）完整捕获启动至 `bigtreetech-cb1 login:`。
  - 实测 `/etc/os-release` 为 `BIGTREETECH-CB1 3.1.0-26.05.0-trunk trixie`（Debian 13），`uname -a` 为 `Linux bigtreetech-cb1 7.0.2-vendor-sunxi64 #1 SMP PREEMPT Thu Apr 30 15:24:52 CST 2026 aarch64 GNU/Linux`，`systemd-analyze` 为 `31.919s`。
  - `lsblk` 仅见 `mmcblk0`（`29.7G`：`mmcblk0p1` `256M` `/boot` + `mmcblk0p2` `29.2G` `/`）及 `zram0`（`484.6M`）、`zram1`（`50M`），再次坐实无板载 eMMC。
  - `lsusb` 枚举到 `ID 1d50:614e OpenMoko, Inc. stm32h723xx`，`/dev/serial/by-id/usb-Klipper_stm32h723xx_370035000F51333033383637-if00 -> ../../ttyACM0`。
- **网络、Mainsail 与 OpenSSH 验收**：
  - `wlan0` 取得 `10.117.16.1/24`（WPA2，`SIGNAL 100`，PC 同子网 `10.117.16.141/24`）；Windows 开代理时 `curl.exe` 需带 `--noproxy '*'`。
  - `HTTP/1.1 200 OK`（`nginx`, `2150` B）；PC 与手机浏览器同网段打开 `http://10.117.16.1` 均正常进入 Mainsail（初始提示缺 `generic-bigtreetech-xxx.cfg`），截图已存证于 [`pc_mainsail_20261202.png`](CB1_V3.1.0_首次验收留证_20261202/pc_mainsail_20261202.png) 与 [`phone_mainsail_20261202.jpg`](CB1_V3.1.0_首次验收留证_20261202/phone_mainsail_20261202.jpg)。
  - 已向 CB1 写入本机 `sustech_intel_ed25519.pub` 公钥，验证通过 `ssh` / `scp`（需加 `-o KexAlgorithms=curve25519-sha256` 适配 Debian 13 OpenSSH `10.0p2`）。
  - 出厂 `~/printer_data/config/` 已完整备份于 CB1 `~/config_backup_20261202_factory/` 及本地 [`factory_config_backup/`](CB1_V3.1.0_首次验收留证_20261202/factory_config_backup/)。
- **只读 M8P MCU 握手与软件急停测试（无电机/加热，未刷 M8P 固件）**：
  - 将 `printer.cfg` 切换为安全最小只读配置（`[include mainsail.cfg]`、`[mcu]` 指向 `by-id`、`[mcu CB1]` `/tmp/klipper_host_mcu`、`kinematics: none`、`max_velocity: 1`、`max_accel: 1`）。
  - `POST /printer/restart` 后 `GET /printer/info` 返回 `state: "ready"`（主机 Klipper `v0.13.0-636-g293e1e9d`，Moonraker `v0.10.0-19-g1ed102e` / API `1.5.0`）。
  - `GET /printer/objects/query?mcu&mcu%20CB1` 成功读取：`[mcu]`（`stm32h723xx`，预刷固件 `v0.11.0-267-g01ed8096`，`CLOCK_FREQ: 400000000`）与 `[mcu CB1]`（`linux`，`v0.13.0-636-g293e1e9d`，`CLOCK_FREQ: 50000000`）。
  - `POST /printer/emergency_stop` → `state: "shutdown"` → `POST /printer/firmware_restart` → `state: "ready"` 恢复通过。
- **干净重启与持久性复验**：
  - 执行 `POST /machine/reboot` 后重新上线 `10.117.16.1`；`uptime` 显示 `up 0 min`（`/proc/uptime` `45.22` s），`systemd-analyze` 为 `28.915s`，`klipper`/`klipper-mcu`/`moonraker`/`nginx`/`ssh` 全部 `active`，M8P USB/串口按原路径重新枚举，`HTTP 200 OK` 且 Klipper 直接处于 `state: "ready"`。

## 2026-12-02 18:30 – 18:37 上位机 7 项需求落盘、`> 56 ℃` 联动与运动学脉冲仿真

- **需求建档**：新建 [`上位机功能规格与验收矩阵.md`](上位机功能规格与验收矩阵.md)，并将 `> 56 ℃` 温控开风扇与 `PLUNGE_MM` 下压宏补入 [`klipper_config_draft/`](klipper_config_draft/)。
- **需求 ⑥ 真机逻辑实测**：CB1 上线全 ASCII 版 `macros_foldmix_safe.cfg`（前序宏已备份至 `~/config_backup_20261202_phase2_before_macros/`），`[delayed_gcode TEMP_FAN_WATCHDOG]` 对实时 `CB1_CPU` 温度完成 `45.0 ℃` 自开 / `70.0 ℃` 自关验证，且通过 `55.5 → 56.1 (ON) → 55.0 (保持) → 53.9 (OFF)` 验证 `> 56.0 ℃` 开 / `<= 54.0 ℃` 关迟滞防抖逻辑。
- **需求 ②/③/④ 交互宏与真实脉冲仿真**：验证 `PLUNGE_MM` 与 `RUN_DEMO_SEQUENCE`；基于 `STM32H723`（`520 MHz`）协议字典跑通 `klippy.py` 批处理仿真，实测 `TR8×2` 下压 `10 mm @ 2 mm/s` 精确输出 `16,000` 脉冲（巡航 `162,500 ticks` = `2.000 mm/s`，对称加减速 `5.0329 s`），双 Z 同步各输出 `4,000` 脉冲。详见 [`functional_verification_20261202.md`](CB1_V3.1.0_首次验收留证_20261202/functional_verification_20261202.md)。

## 2026-12-02 17:04 – 17:17 离线深度验收与配置草案准备（`COM7` 纯串口）

- **基线与长时稳定性审计**：`uptime 44 min` 期间 `M8P`（`send_seq=receive_seq=2743`）与 `CB1`（`send_seq=receive_seq=2783`）`bytes_invalid: 0`；时区 `Asia/Shanghai (CST, +0800)`；内存 `969 MiB` 中可用 `667 MiB`（`KlipperScreen` + `Xorg` 约占 `230 MB` RSS，`crowsnest` 因未接 `/dev/video0` 报错退出）；`/etc/network/interfaces.d/can0` 已配置 `1000000` bps。
- **安全模块化骨架、实时温度遥测与 GPIO 读取**：备份 Phase-1 配置至 `~/config_backup_20261202_phase1/printer.cfg`；部署 `toolheads/toolhead_none.cfg`（`toolhead_active.cfg` 软链指向）、`macros_foldmix_safe.cfg`、`[temperature_sensor CB1_CPU]`（`54.98 °C`）、`[temperature_sensor M8P_MCU]`（`36.8 °C`）及 `[gcode_button fold_interlock_readonly]`（`^PF0` 读出 `PRESSED`），`temperature_store` 连续曲线与 `FOLDMIX_STATUS`/`QUERY_BUTTON` 正常。
- **功能 ③ 完整 G-code 调度链路**：上传 4 层零运动测试文件 `foldmix_offline_sched_test.gcode`（`653` B），依次验证元数据索引、`Start → printing → Pause → paused → Resume → printing → complete`（`11.1189 s`）、`SET_PAUSE_AT_LAYER=2` 自动暂停 → `Cancel`（`cancelled`）及 History DB 持久化（`job_id 000001`/`000002`）。
- **功能 ⑦ 软件互锁触发与恢复**：运行 `FOLDMIX_INTERLOCK_SIM_TRIP` 触发 `M112` 转入 `shutdown`，`POST /printer/firmware_restart` 后恢复 `ready` 且传感器读取正常。
- **M8P V2.0 USB-to-CAN 固件预编译（未刷写）**：以 `STM32H723`、`128KiB` Bootloader（`0x8020000`）、`25 MHz` 晶振、`CONFIG_STM32_USBCANBUS_PA11_PA12=y`、`CONFIG_STM32_CMENU_CANBUS_PD0_PD1=y`（`1 Mbps`）完成离线编译并归档至 CB1 `~/firmware_builds_20261202/`（`.bin` `45,724` B，SHA-256 `986fea0c278b845defa1537f7c54036b32ea52199bf21e39be3aed6737b45244`；`~/klipper` 源码干净）。
- **配置草案与自动换头测试**：于 [`klipper_config_draft/`](klipper_config_draft/) 生成台架 `printer_bench_draft.cfg`、PLA/蜡材分头配置、标定/挤出宏及 `foldmix-head-detect.sh`/`.service`，并在 CB1 上完成 4 组模拟测试（PLA/WAX/空 CAN/未知 UUID 均准确切换软链）。
- **二次冷重启复验**：`POST /machine/reboot` 后 `uptime 1 min`、`systemd-analyze` `26.828s`，5 项核心服务 `active`，Klipper `state: "ready"`，传感器、`toolhead_active.cfg` 软链与备份目录完好。详见 [`offline_verification_20261202.md`](CB1_V3.1.0_首次验收留证_20261202/offline_verification_20261202.md)。

## 下一步操作

1. **电源安全准备**：保持 `LRS-350-24` 断开；待完成市电输入线、保护接地、端子防护、电压档位核对与空载直流 24 V/极性实测后，再按安全顺序接入 M8P `POWER + / -`（先仍不接电机与加热负载）。
2. **正式配置构建**：基于官方 Manta M8P V2.0 引脚定义与项目需求编写完整 `printer.cfg`（目前 CB1 保留安全只读 `kinematics: none` 配置，原厂备份位于 `~/config_backup_20261202_factory/`）；评估是否需要将 M8P `stm32h723xx` 固件由 `v0.11.0-267-g01ed8096` 升级对齐至主机 `v0.13.0`。
3. **台架实测**：依次开展电机方向/归零与运动计算、温度传感器与 PID 调参、风扇温控联动宏及硬件急停/断电保护实测。

## 验收标准

已完成电脑网页、手机同 Wi-Fi 网页、Moonraker `/server/info`、Klipper 服务、M8P 的 `lsusb` 与 `/dev/serial/by-id/`、MCU 只读协议握手与软件急停恢复、出厂配置备份、OpenSSH/SCP 及干净重启后持久性验收，详见证据包 [`acceptance_evidence.md`](CB1_V3.1.0_首次验收留证_20261202/acceptance_evidence.md)。

| 功能 | 当前状态 | 证据或待补项目 |
| --- | --- | --- |
| 网页控制 | 已验证（Wi-Fi & 本地） | `http://10.117.16.1` 与本地 `http://127.0.0.1/` 均 `HTTP/1.1 200 OK`，PC/手机截图留证，两次冷重启后复验通过；**有线网口 `eth0`** 待插网线实测。 |
| 手动控制与监控 | 部分通过（交互宏与遥测层） | 已上线带参数输入框的 `PLUNGE_MM` / `SET_TEMP_FAN_RULE` 按钮；M8P 与 `mcu CB1` 44 min 零丢包；`CB1_CPU`、`M8P_MCU` 实时温度曲线与 `PF0` GPIO 读取已实测；外接 NTC/PT1000、风扇 PWM 及电机状态仍待台架实测。 |
| G-code 与流程调度 | 已验证（纯逻辑调度层） | 上传/元数据、`Start/Pause/Resume/Complete`、`SET_PAUSE_AT_LAYER` 自动暂停、`Cancel` 与 History DB 持久化实测通过；`RUN_DEMO_SEQUENCE` 与 `foldmix-head-detect.sh` 4 用例通过；真实运动/加热作业仍待实测。 |
| 运动计算 | 离线仿真已验证 | `klippy.py` + `STM32H723` 协议字典实跑 `TR8×2` 下压 `10 mm` 精确 `16,000` 脉冲与梯形加减速曲线，双 Z 同步各 `4,000` 脉冲；真机电机位移量具复核仍待 24V 后实测。 |
| 温度 PID | 待实测 | 尚无加热器与热敏接入及加热曲线。 |
| 温度联动与宏 | 真机逻辑闭环已实测 | `[delayed_gcode TEMP_FAN_WATCHDOG]` 对实时 `CB1_CPU` 自触发及 `56.0 ℃` 开 / `54.0 ℃` 关迟滞边界通过；真实 24V 风扇转动仍待实测。 |
| 异常与急停 | 部分通过（软件急停 + 互锁宏） | `emergency_stop` 与 `FOLDMIX_INTERLOCK_SIM_TRIP` → `M112` → `shutdown` → `firmware_restart` → `ready` 已验证；硬件断电、急停按钮及 K1 实物仍待盘点与实测。 |

## 限制

用户未授权覆写任何盘。若需要写入，先报目标磁盘号、型号、容量和将被覆盖的分区及内容，等用户明确确认该介质可清空。M8P 固件、轴运动、蜡头加热和急停实测留给后续台架，电机及加热负载保持断开。共享记录不含密码。
