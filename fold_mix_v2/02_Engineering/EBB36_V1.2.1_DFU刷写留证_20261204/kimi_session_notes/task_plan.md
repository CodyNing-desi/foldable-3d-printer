# Task Plan: EBB36 USB DFU 刷写与验证

## Goal
核实 BIGTREETECH 官方 EBB36 CAN 固件，识别唯一目标 STM32G0B1 DFU 设备，在 0x08000000 安全写入或确认已有镜像一致，并完成读回校验与证据交付。

## Phases
- [x] Phase 1: 读取现场记录，检查工具、USB/DFU 与官方资料（CLI v2.19.0 可用；当前无 DFU 设备）
- [x] Phase 2: 下载并独立核验镜像大小、SHA-256 和 Klipper 内嵌参数
- [x] Phase 3: 识别目标板与 DFU 芯片，写入前只读检查现有 Flash（用户已明确允许覆盖 0x08000000）
- [x] Phase 4: 写入并 Verify，独立读回逐字节比较，全部通过后以 DFU -g 启动应用并退出 DFU
- [x] Phase 5: 生成 flash-log.txt 与 result.md，复核记录并交付

## Key Questions
1. 官方镜像是否精确匹配指定哈希、MCU、64 MHz 时钟、1 Mbps CAN 和版本？
2. 是否只有一个 DFU 设备，且工具确认为 STM32G0B1、128 KB Flash？
3. 现有 Flash 是目标镜像、空白/可确认出厂内容，还是需要用户授权覆盖的未知固件？

## Decisions Made
- 仅使用用户指定的 BIGTREETECH EBB 官方预编译 firmware_canbus.bin，不编译、不使用项目仓库固件。
- 固定无 bootloader 布局与 0x08000000 地址；禁止整片擦除、解除读保护和修改 option bytes。
- 任一镜像身份参数不匹配、目标芯片不匹配、多个 DFU 无法定位或未知现有固件来源不明时停止写入。

## Errors Encountered
- 初始未找到 CLI：用户安装至 `D:\ST\STM32CubeCLT_1.18.0` 后解决；实测 Programmer v2.19.0。
- 安装中首次文件存在性检查返回未找到：稍后文件落盘，版本与 USB 列表命令均退出码 0。
- 初始无 DFU 设备：用户接线并进入 DFU 后，识别到唯一 USB1（SN 205335A05830，Device ID 0x0467）。
- DBGMCU 地址 0xE0042000 直读失败（退出码 1）：DFU 自身已成功返回 Device ID；Flash size 寄存器只读成功，0x0080=128 KB。
- 写入前只读发现现有内容既非目标镜像也非空白：完整只读后仍无法确认来源，按规则暂停；用户明确授权覆盖后，新写入、Verify 和独立读回均通过。

## Status
**Complete** - 官方 CAN 固件新写入、CLI Verify、独立读回 SHA-256/逐字节比较及 DFU 启动均成功；两份 UTF-8 交付文件经自动断言复核通过（DELIVERABLE_VERIFICATION=PASS）。CAN 与冷启动未测试。
