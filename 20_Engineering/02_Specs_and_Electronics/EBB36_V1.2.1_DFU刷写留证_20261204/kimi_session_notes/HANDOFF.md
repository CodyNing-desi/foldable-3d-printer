# EBB36 刷写交接

- 2026-12-04 已完成实物丝印为 **EBB36 CAN V1.2.1** 的 USB DFU 刷写；DFU Device ID `0x0467`，实测 Flash 128 KB，SN `205335A05830`。
- 使用 BTT 官方 `EBB CAN V1.1 and V1.2 (STM32G0B1)/firmware_canbus.bin`，Klipper `v0.12.0-9-gbb4711c5d`，CAN PB0/PB1、1 Mbps，No bootloader，写入 `0x08000000`。
- 写入前旧内容来源未确认；完整 128 KB 已备份。用户明确授权覆盖后，新写入、CLI Verify、独立读回 SHA-256 和逐字节比较均通过。
- DFU `-rst` 不支持，已如实记录；`-g 0x08000000` 启动成功，随后退出 DFU。冷启动未测试。
- M8P ↔ EBB36 CAN 通信未测试；M8P bridge 未配好，两板未接 CAN 线。未修改 M8P、CB1 或 printer.cfg。
- 主交付：`D:\ebb36_flash_work\ebb36_flash_evidence\flash-log.txt`、`D:\ebb36_flash_work\ebb36_flash_evidence\result.md`。
- 后续安全：拔掉 USB 后，在接入 24 V / CAN 脐带线前必须拔掉 VUSB 跳线帽，防止反灌烧口。
