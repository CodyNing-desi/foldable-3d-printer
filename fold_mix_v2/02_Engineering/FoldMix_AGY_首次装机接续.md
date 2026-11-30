# FoldMix 首次装机接续 · AGY

更新于 2026-12-01 01:17（新加坡时间）。本记录在 2026-11-30 23:43 只读检查基础上，补充了 `SW2` 切换 `USB-OTG` 后的实测与原理图核对结果。

## 任务

先识别 CB1 eMMC，尽可能启动原系统并备份配置，再完成有线局域网和上位机分层验收。本轮 M8P 只读识别。

## 目标文件

[Google 项目交接文档](https://docs.google.com/document/d/17SRvJUJjB621IxBniB9yOUyS5Kv3R3y27DxKRqW1OfQ/edit) 在“融合方案进度 / 02_Engineering / 电控案例收集夹”。云端原文上次记录到网口灯灭，后续进度见本文件。若 Google 文档无法编辑，提供可直接粘贴的记录。

## 背景与现场

- 实物丝印 BIGTREETECH Manta M8P V2.0。CB1 散热片已装，用户确认 eMMC 版，SOC-CARD 空。未读取 eMMC 容量、分区或已装系统。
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

## 下一步操作

1. 完成以下三项现场核对（仍保持明纬 LRS-350-24 电源、电机及加热负载断开）：
   - 拍一张覆盖 CB1 散热片周边（重点含下方靠近 `HDMI0`/`PWR` 的 Wi-Fi 金属罩/天线座方向）、`SW1`、`VUSB`、Type-C 与 `SW2` 的清晰俯拍照，排除 CB1 180° 装反或 `SW1` 壳体 ON 方向差异。
   - 通电 1–2 分钟后轻触 CB1 散热片确认是否微温，并观察重插瞬间 `ACT` 绿灯与 CB1 板边指示灯状态。
   - 换电脑另一个原生 USB-A 口（优先 USB 2.0/机身直连口）或更短数据线复测 `Get-PnpDevice`；并核对购买记录/包装确认 CB1 为 eMMC 版（非 eMMC 版 103/105 脚为 Host USB1 而非 OTG）及确认手边是否有闲置 MicroSD 卡与读卡器备用。
   - 参考资料：[官方 PinOut](https://github.com/bigtreetech/Manta-M8P/blob/master/V2.0/Hardware/BIGTREETECH%20MANTA%20M8P%20V2.0%20PinOut.png) · [官方原理图](https://github.com/bigtreetech/Manta-M8P/blob/master/V2.0/Hardware/BIGTREETECH%20MANTA%20M8P%20V2.0-SCH.pdf) · [官方手册](https://github.com/bigtreetech/Manta-M8P/blob/master/V2.0/BIGTREETECH%20MANTA%20M8P%20V2.0%20User%20Manual.pdf)
2. 用 Windows 的 Get-PnpDevice -PresentOnly 查看 VID_1F3A&PID_EFE8 是否出现，比较 COM6 是否消失。出现 FEL 后，按 CB1 官方说明核对芯片身份。使用 Windows 驱动工具时精确匹配 FEL ID。优先只读获取 eMMC 的型号、容量、分区和现存配置，有系统先试启动并备份。若 USB 路径无响应，回查 SW2 位置和板端供电，不据此判断 eMMC 为空。进入正常启动前先断电，再将四位开关中的 3、4 拨回 OFF。[CB1 eMMC 官方步骤](https://github.com/bigtreetech/CB1#cb1-emmc-version)
3. 正常启动后从 TL-XDR3010 的 DHCP 客户端记录定位 CB1，向用户发经过实测的访问地址。成功 SSH 后记录实际系统、启动介质和启动时间，备份原配置。正常重启，再测 SSH 和网页。

## 验收标准

分别留证电脑网页、手机同 Wi-Fi 网页（用户实测）、Moonraker /server/info、Klipper 服务、M8P 的 USB/串口枚举（CB1 侧 lsusb 和 /dev/serial/by-id/）及实际 MCU 协议状态。记录原始报错。MCU 握手失败时继续完成上位机验收。最后记录实际系统、板卡丝印、局域网地址、重启后 SSH 和网页结果。

| 功能 | 当前状态 | 证据或待补项目 |
| --- | --- | --- |
| 网页控制 | 待实测 | 尚无已验证的 CB1 网页地址及手机回执。 |
| 手动控制与监控 | 待实测 | 尚无控制台读数及温度、输出回显。 |
| G-code 与流程调度 | 待实测 | 尚无上传及调度回显。 |
| 运动计算 | 待实测 | 台架行程量测尚未进行。 |
| 温度 PID | 待实测 | 尚无蜡头加热曲线。 |
| 温度联动与宏 | 待实测 | 尚无阈值触发和风扇动作记录。 |
| 异常与急停 | 待实测 | 软件停机与硬件断电均未测，急停按钮和 K1 实物待盘点。 |

## 限制

用户未授权覆写任何盘。若需要写入，先报目标磁盘号、型号、容量和将被覆盖的分区及内容，等用户明确确认该介质可清空。M8P 固件、轴运动、蜡头加热和急停实测留给后续台架，电机及加热负载保持断开。共享记录不含密码。
