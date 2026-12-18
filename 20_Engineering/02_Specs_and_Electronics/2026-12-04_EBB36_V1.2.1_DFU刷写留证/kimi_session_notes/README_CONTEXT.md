# EBB36 刷写工作区说明（Kimi Code 上下文基线）

本目录用于独立执行 **BIGTREETECH EBB36 CAN V1.2** 的 Windows USB DFU 固件写入与读回校验。所有核心工程基线已同步至 `CodyNing-desi/foldable-3d-printer`（`main` 分支，PR #8 / PR #9）；虚拟盘本地未同步内容仅为电控盒 3D 打印 CAD，与本轮刷写无关，本轮无需访问中文网盘路径。

## 1. 目标板与口径纠正

- **唯一工具板型号**：`BIGTREETECH EBB36 CAN V1.2`（MCU：`STM32G0B1CBT6`，128 KB Flash）。
- **整机没有 `EBB42`**：项目仓库与部分旧文档中尚残留早期假设的 `EBB42` 字样（后续将统一清理），本轮一律忽略 `EBB42`，以 `EBB36 CAN V1.2` 为准。

## 2. 主机与 CAN 总线基准（已合入 GitHub PR #8 / PR #9 实测口径）

- **上位机**：`BIGTREETECH CB1 V2.2`（无 eMMC，MicroSD 启动，Debian 13，Klipper `v0.13.0-636-g293e1e9d`）。
- **CAN 总线配置**：CB1 `/etc/network/interfaces.d/can0` 已预置 **`1000000` bps（`1 Mbps`）**、`txqueuelen 1024`。
- **主控板**：`Manta M8P V2.0`（`STM32H723`），当前仍运行出厂 USB 串口固件 `v0.11.0-267`；USB-to-CAN bridge 固件已离线预编译保存在 CB1 本地，**尚未刷入 M8P**，且本轮不接 CAN 线、不改动 M8P/CB1。
- **注意**：项目仓库中记录的 `klipper_m8p_v20_canbridge_v0.13.0-636.bin` 仅适用于 M8P（`STM32H723`），**严禁用于 EBB36**。

## 3. 官方预编译固件核验基准（`bigtreetech/EBB`）

- **官方仓库**：`https://github.com/bigtreetech/EBB`
- **固件路径**：`EBB CAN V1.1 and V1.2 (STM32G0B1)/firmware_canbus.bin`
- **预期大小**：`33,596` 字节
- **预期 SHA-256**：`8d61b9479fb56560bde1b3434a332e3a1d4339477e0f8a8a183643c2ef024711`
- **预期内嵌 Klipper 字典与布局**：
  - `MCU`: `stm32g0b1xx`
  - `CLOCK_FREQ`: `64000000`（8 MHz 晶振）
  - `CANBUS_FREQUENCY`: `1000000`（1 Mbps，CAN on `PB0/PB1`）
  - `version`: `v0.12.0-9-gbb4711c5d`
  - **Bootloader 布局**：`No bootloader`（直接写入应用基址 **`0x08000000`**）

## 4. 本轮硬性安全红线

1. **纯 USB 供电与空载**：仅通过电脑 USB 数据线供电与 DFU 刷写，严禁接外部 24 V、CAN 线、步进电机、风扇或加热器（`EBB36 V1.1/V1.2` 进入 DFU 时与加热引脚复用，接 24 V 有误触发风险）。
2. **只读核查优先**：向 `0x08000000` 写入前，必须先用 `STM32_Programmer_CLI.exe` 只读比对现有 Flash 内容；严禁整片擦除、解除读保护或修改 option bytes。
3. **刷后拔 `VUSB` 跳线帽**：刷写验证完成并拔掉 USB 线后，务必提醒用户在后续接入 24 V 电源 / CAN 脐带线前**先拔掉 `EBB36` 上的 `VUSB` 跳线帽**，防止反灌烧口。

## 5. 交付产物路径

- `D:\ebb36_flash_work\ebb36_flash_evidence\flash-log.txt`
- `D:\ebb36_flash_work\ebb36_flash_evidence\result.md`

## 6. 2026-12-04 实际执行结果

- 实物丝印确认为 **EBB36 CAN V1.2.1**；唯一 DFU 设备 SN `205335A05830`，Device ID `0x0467`，实测 Flash 容量 128 KB。
- 指定官方 CAN 镜像已新写入 `0x08000000`；CLI Verify、独立 33,596-byte 读回 SHA-256 与逐字节比较均通过。写入前未知旧内容已完整备份，覆盖已取得用户明确授权。
- DFU 下 `-rst` 不支持；改用 `-g 0x08000000` 启动成功并退出 DFU。冷启动未测试。
- M8P ↔ EBB36 CAN 通信仍为 **未测试**；未修改 M8P、CB1 或 printer.cfg。
- 完整交付记录见 `ebb36_flash_evidence/flash-log.txt` 与 `ebb36_flash_evidence/result.md`；交接摘要见 `HANDOFF.md`。
- 后续接入 24 V / CAN 脐带线前，必须先拔 USB 并拔掉 VUSB 跳线帽，防止反灌烧口。
