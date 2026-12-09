# Notes: EBB36 USB DFU 刷写与验证

## 已知现场基线
- 目标：BIGTREETECH EBB36 CAN V1.2，STM32G0B1CBT6，128 KB Flash。
- 仅 USB 连接和供电；无 24 V、无 CAN 脐带线、无负载。
- M8P USB-to-CAN bridge 未刷；两板 CAN 通信固定记为未测试。
- 官方镜像：`EBB CAN V1.1 and V1.2 (STM32G0B1)/firmware_canbus.bin`。

## 实测记录
- 官方固件已下载到 `ebb36_flash_evidence/firmware/firmware_canbus.bin`：33596 bytes；SHA-256 `8d61b9479fb56560bde1b3434a332e3a1d4339477e0f8a8a183643c2ef024711`。
- GitHub Contents API 报告同一文件大小 33596、Git blob SHA `b56f848f1b82ccba4e8c9a1464bd310663b501e8`。
- 镜像在偏移 `0x7014` 含唯一可解码 Klipper JSON zlib 字典；压缩 2934 bytes，解压 8267 bytes。
- 字典实测：`MCU=stm32g0b1xx`、`CLOCK_FREQ=64000000`、`CANBUS_FREQUENCY=1000000`、`RESERVE_PINS_CAN=PB0,PB1`、`RESERVE_PINS_crystal=PF0,PF1`、`version=v0.12.0-9-gbb4711c5d`，全部匹配。
- 向量表：initial SP `0x20024000`，Reset_Handler `0x0800585d`。
- 当前 Windows 无 STM32/DFU/VID_0483 PnP 设备；现有 USB 设备只有 webcam、USB hubs、输入设备、Bluetooth。
- `STM32_Programmer_CLI.exe` 不在 PATH；C 盘默认目录、D:\ST、D:\STM32、D:\Program Files (x86) 等定向检查未找到。`D:\Program Files\STMicroelectronics\STM32Cube` 为空目录；D:\ST 为空目录。
- 本机有 ST 签名安装包 `D:\STM32\st-stm32cubeclt_1.18.0_24403_20250225_1636_x86_64.exe`，565556640 bytes，FileVersion 1.18.0，Authenticode 签名有效。Git Bash 直接 `--help` 返回 126；PowerShell 调用无帮助文本。
- 官方 README 核实 V1.1/V1.2 MCU 为 STM32G0B1CBT6、CAN PB0/PB1、1000K、8 MHz crystal、No bootloader 配置选项；V1.2 hotend IO 为 PB13。
- 用户已将 CubeCLT 安装到 `D:\ST\STM32CubeCLT_1.18.0`；安装过程中文件逐步落盘，随后找到 CLI。
- `STM32_Programmer_CLI.exe --version`：STM32CubeProgrammer v2.19.0，退出码 0。
- `STM32_Programmer_CLI.exe -l usb`：`No STM32 device in DFU mode connected`，退出码 0。
- 官方 EBB36 V1.1 用户手册（仓库同目录同时覆盖 V1.2 板图）第 4.2 节：按住 Boot，点按 RST 进入 DFU；第 3.1 节：VUSB 为 USB 供电选择端，纯 USB 供电时用跳线帽短接。
- 官方板图已保存并查看：`ebb36_flash_evidence/reference/EBB36_CAN_V1.1_V1.2_PIN.png`，可见 BOOT、RST、Type-C、CAN PB0/PB1。
- 用户完成实物接线与 DFU 操作，并确认实际板上丝印为 `EBB36 CAN V1.2.1`（不是字面上的 V1.2，需如实记录；先用芯片只读识别核对硬件）。
- 接线后仅 1 个 DFU：USB1，Bus 001/Address 003，SN `205335A05830`，Product `DFU in FS Mode`，VID:PID `0483:DF11`，Device ID `0x0467`，DFU protocol 1.1。
- Windows 同时有同 SN 的非活动 `USB 串行设备 (COM9)`（VID_0483 PID_5740），不是第二个 DFU。
- `-c port=USB1` 只读连接退出码 0：STM32G0B0xx/B1xx/C1xx，Cortex-M0+；`512 KBytes (default)` 为默认显示，不能当实际容量。
- 只读 `0x1FFF75E0` 返回 `FFFF0080`；低 16 位 `0x0080` = 128 KB。Programmer 数据库 `STM32_Prog_DB_0x467.xml` 将该值映射到 128 KB configuration 4，Flash 范围大小 `0x020000`。
- 直读 `0xE0042000` 失败，退出码 1；没有修改任何内容。
- 写入前上传 `0x08000000`、长度 `0x833C`（33596）成功，退出码 0；读回文件 SHA-256 `b68d9c63735fa6b289ccd933492c391bf18ca0889e62431dca083d5f249db761`。
- 现有内容与目标不同（32895 个不同字节），非全 FF；前 256 bytes SHA-256 `4af8d774ea2f773e284866bc3bc255bc9cf2abbe1bfc166fa4669a9da810e2c1`；old vector SP `0x20024000`、reset `0x08002c21`；此长度内未解出 Klipper 字典，无明文 Katapult/CanBoot。
- BTT 当前官方 `firmware_USB.bin`（34444 bytes，SHA-256 `cf15b81a2eab90b41b1567ce51ba1fe9d1a29ecaa5251727d601bd1747ce282d`）仅作参考；旧内容不匹配其前缀，从未写入该镜像。
- 全 128 KB 只读成功，SHA-256 `76a2af98ef4111ce159f8a21a88d06bf0dea18d7dbaf454beb273aa5cf67caec`；non-FF=65188，last non-FF=0x1042b；全区域无可解 Klipper JSON 字典，无明文 Katapult/CanBoot。基址 reset 不在前 8 KiB，0x08002000 也无效向量表，但来源仍不能确认。
- 已按用户安全规则在写入前暂停；用户随后明确回复“允许覆盖 0x08000000”，授权未知旧内容的覆盖。后续非不可逆操作无需逐项请示。
- 写入前最终 firmware/device guard 均 PASS；目标仍为一机一 DFU、SN 205335A05830、Device ID 0x0467。
- 实际写入命令 `-c port=USB1 -w firmware_canbus.bin 0x08000000 -v` 退出码 0；工具擦除 sectors [0 16]，显示 `Download verified successfully`。
- 写后独立 `-u 0x08000000 0x833C post_write_...bin` 退出码 0；33596 bytes 读回 SHA-256 与目标一致，逐字节比较 PASS。
- `-rst` 在 DFU 下失败：仅支持 JTAG/SWD，退出码 1，无 Flash 修改；改用 `-g 0x08000000` 启动成功，退出码 0。
- 启动后 3 秒 `-l usb` 退出码 0，无活动 DFU；Windows 同 SN 的 DFU/COM9 记录均为非活动 Unknown。
- 2026-12-04T23:09:08+08:00 最终 sha256sum 两者一致，`cmp -s` 退出码 0。CAN 通信未测试，冷启动未测试。
- 最终交付自检：`DELIVERABLE_VERIFICATION=PASS`，退出码 0；flash-log.txt 15523 bytes、result.md 3440 bytes，均可按 UTF-8 严格解码；固件与读回 33596 bytes 完全一致，写前备份 131072 bytes。

## Sources
- https://github.com/bigtreetech/EBB
- 本地基线：D:/ebb36_flash_work/README_CONTEXT.md
