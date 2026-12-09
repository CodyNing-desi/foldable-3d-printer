# EBB36 USB DFU 刷写结果

## 结论
**通过：官方 Klipper CAN 节点固件已新写入 `0x08000000`，CLI Verify 与独立读回逐字节比较均通过。**

| 项目 | 实测/记录 |
|---|---|
| 目标板 | BIGTREETECH EBB36 CAN V1.2 系列；用户确认实物丝印为 **EBB36 CAN V1.2.1** |
| MCU | DFU Device ID `0x0467`，`STM32G0B0xx/B1xx/C1xx`，Cortex-M0+；官方 EBB36 V1.1/V1.2 板系 MCU 为 STM32G0B1CBT6 |
| 实际 Flash 容量 | **128 KB**；只读 `0x1FFF75E0 = 0xFFFF0080`，低 16 位 `0x0080`；CLI 的 512 KB 是 default 显示，未作为实物容量 |
| DFU 设备 | 写入前仅 1 个：USB1，SN `205335A05830`，`VID:PID=0483:DF11` |
| 刷写工具 | `D:\ST\STM32CubeCLT_1.18.0\STM32CubeProgrammer\bin\STM32_Programmer_CLI.exe`；STM32CubeProgrammer **v2.19.0** |
| 镜像仓库 | https://github.com/bigtreetech/EBB |
| 仓库路径 | `EBB CAN V1.1 and V1.2 (STM32G0B1)/firmware_canbus.bin` |
| 文件名 | `firmware_canbus.bin` |
| 本地镜像 | `D:\ebb36_flash_work\ebb36_flash_evidence\firmware\firmware_canbus.bin` |
| 大小 | **33,596 bytes** |
| SHA-256 | `8d61b9479fb56560bde1b3434a332e3a1d4339477e0f8a8a183643c2ef024711` |
| Klipper 版本 | `v0.12.0-9-gbb4711c5d`（内嵌 zlib JSON 字典实测） |
| MCU 字典 | `stm32g0b1xx` |
| Clock | `CLOCK_FREQ=64000000`；`RESERVE_PINS_crystal=PF0,PF1`；官方配置为 **8 MHz crystal** |
| CAN 参数 | **PB0/PB1，1 Mbps**；字典实测 `RESERVE_PINS_CAN=PB0,PB1`、`CANBUS_FREQUENCY=1000000` |
| Bootloader 布局 | **No bootloader**，应用直接位于基址 |
| 写入地址 | **`0x08000000`** |
| 写入前 Flash | 非目标镜像、非空白、非当前官方 USB 镜像；旧内容来源 **未核实**；完整备份已保留 |
| 覆盖授权 | 用户明确回复“允许覆盖 0x08000000” |
| 实际写入 | **新写入**；工具仅擦除镜像所需 sectors `0–16`，未执行整片擦除；退出码 `0` |
| CLI Verify | **通过**；`Download verified successfully`，写入/Verify 命令退出码 `0` |
| 独立读回 | **通过**；从 `0x08000000` 读回 33,596 bytes，退出码 `0` |
| 读回 SHA-256 | `8d61b9479fb56560bde1b3434a332e3a1d4339477e0f8a8a183643c2ef024711` |
| 逐字节比较 | **完全一致**；`exact_byte_match=True`，`cmp` 退出码 `0` |
| 复位/启动 | DFU 下 `-rst` 返回“仅支持 JTAG/SWD”（退出码 `1`，未改 Flash）；随后 `-g 0x08000000` 显示 `Start operation achieved successfully`（退出码 `0`） |
| 启动后枚举 | 无活动 DFU 设备；未把 COM 口作为 CAN 固件成功条件。**冷启动/断电重启未测试** |
| Option bytes / RDP | 未读取修改 option bytes；未解除读保护 |
| M8P ↔ EBB36 CAN 通信 | **未测试**：M8P USB-to-CAN bridge 尚未刷入，两板未接 CAN 线 |

## 证据文件
- 主日志：`D:\ebb36_flash_work\ebb36_flash_evidence\flash-log.txt`
- 写入与 Verify 原始输出：`write-verify.txt`
- 写后独立读回输出：`post-write-read.txt`
- 启动输出：`dfu-go.txt`
- 写后读回二进制：`post_write_0x08000000_33596.bin`
- 写前完整 128 KB 备份：`pre_write_full_0x08000000_128K.bin`
- 固件内嵌字典：`firmware\firmware_dictionary.json`

详细命令、关键输出、退出码及旧内容前 256 字节摘要见 `flash-log.txt`。

## 后续安全操作
**拔掉 USB 线后，在后续接入 24 V 电源 / CAN 脐带线前，必须拔掉 EBB36 上的 VUSB 跳线帽，防止反灌烧口。**
