# CB1 V3.1.0 + Manta M8P V2.0 首次验收留证（2026-12-02）

验收时间：2026-12-02 15:52 – 16:22（新加坡时间）  
供电与负载边界：仅通过 PC USB-A 口向 Manta M8P V2.0 + CB1 供电（`5V` / `3.3V` 指示灯常亮）；`LRS-350-24`（24V 电源）、步进电机、热端、热床、风扇均未接入；本次未刷写 M8P 主控固件。

---

## 1. 硬件核验与系统环境

| 项目 | 实测读数 | 说明 |
| --- | --- | --- |
| 核心板型号 | `BIGTREETECH_CB1_V2.2`（背面标签 `2632 V2.2 CB1`） | H616 SoC + 2x GigaDevice `GDP2BFLM` + `RTL8189FTV` 2.4G Wi-Fi；**无板载 eMMC**，仅 MicroSD 启动 |
| 底板 / MCU | `BIGTREETECH Manta M8P V2.0` / `STM32H723` (`stm32h723xx`) | M8P 固件预刷写 Klipper `v0.11.0-267-g01ed8096` |
| 串口开关极性（`SW2`） | 拨向外侧边缘 = `UART to USB` | 串口号 `COM7`（`115200 8N1`） |
| 启动镜像 | `CB1_Debian13_Klipper_kernel7.0_20260430.img.xz` | MicroSD 32 GB（`SOC-CARD`），`armbianEnv.txt` 使用 `sun50i-h616-bigtreetech-cb1-sd.dtb` |
| 系统版本 | `BIGTREETECH-CB1 3.1.0-26.05.0-trunk trixie`（Debian 13） | `/etc/os-release` |
| 内核架构 | `Linux bigtreetech-cb1 7.0.2-vendor-sunxi64 #1 SMP PREEMPT Thu Apr 30 15:24:52 CST 2026 aarch64 GNU/Linux` | `uname -a` |
| 块设备（`lsblk`） | `mmcblk0` (`29.7G`: `256M` `/boot` + `29.2G` `/`)，`zram0` `484.6M`，`zram1` `50M` | 无 `mmcblk1` eMMC |

实拍硬件留证照片：
- 正面丝印 `BIGTREETECH_CB1_V2.2`（H616 + 2x `GDP2BFLM` + `RTL8189FTV`）：[cb1_v22_front_h616_m8p.jpg](hardware_photos/cb1_v22_front_h616_m8p.jpg)
- 核心板背面标签 `2632 V2.2 CB1`（无 eMMC 焊盘/颗粒）：[cb1_v22_rear_label_2632.jpg](hardware_photos/cb1_v22_rear_label_2632.jpg)
- 底板 `Manta M8P V2.0` 标签与 `SOC-CARD` MicroSD 安装位：[m8p_v20_soc_card_label.jpg](hardware_photos/m8p_v20_soc_card_label.jpg)

---

## 2. 网络、Web UI 与 SSH/SCP 验收

| 验证项 | 实测结果 | 留证位置 |
| --- | --- | --- |
| 2.4 GHz Wi-Fi（`wlan0`） | 获取局域网地址 `10.117.16.1/24`（WPA2，`SIGNAL 100`，PC 同网段 `10.117.16.141/24`） | — |
| Mainsail HTTP 服务 | `HTTP/1.1 200 OK`（`Server: nginx`，`Content-Length: 2150`） | — |
| PC 浏览器打开 `http://10.117.16.1` | 页面正常加载，显示初始待配置提示（缺 `generic-bigtreetech-xxx.cfg`） | [pc_mainsail_20261202.png](pc_mainsail_20261202.png) |
| 手机浏览器打开 `http://10.117.16.1` | 页面正常加载，与 PC 端一致 | [phone_mainsail_20261202.jpg](phone_mainsail_20261202.jpg) |
| Windows OpenSSH 登录 | 已写入本机 `sustech_intel_ed25519.pub` 公钥至 `~/.ssh/authorized_keys`，免密 `ssh` 与 `scp` 验证通过（需指定 `-o KexAlgorithms=curve25519-sha256` 适配 Debian 13 OpenSSH `10.0p2`） | — |
| 出厂配置备份 | 已备份至 CB1 `~/config_backup_20261202_factory/` 并 `scp` 拉取至本地 | [factory_config_backup/](factory_config_backup/) |

> 注：本机开启代理时，Windows `curl.exe` 访问 `10.117.16.1` 需加 `--noproxy '*'`。

---

## 3. 只读 M8P MCU 协议握手与软件急停恢复测试

在确认未接任何电机/加热/风扇负载的前提下，将 `~/printer_data/config/printer.cfg` 切换为最小安全只读配置（原配置完整保留于 `~/config_backup_20261202_factory/`）：

```ini
[include mainsail.cfg]

[mcu]
serial: /dev/serial/by-id/usb-Klipper_stm32h723xx_370035000F51333033383637-if00

[mcu CB1]
serial: /tmp/klipper_host_mcu

[printer]
kinematics: none
max_velocity: 1
max_accel: 1
```

实测 API 返回：

1. **配置重载（`POST /printer/restart`）**：
   - `GET /server/info`：`klippy_connected: true`，`klippy_state: "ready"`，`moonraker_version: "v0.10.0-19-g1ed102e"`，`api_version_string: "1.5.0"`。
   - `GET /printer/info`：`state: "ready"`，`state_message: "Printer is ready"`，`software_version: "v0.13.0-636-g293e1e9d"`。
2. **MCU 对象查询（`GET /printer/objects/query?mcu&mcu%20CB1`）**：
   - **M8P `[mcu]`**：
     - `mcu_version`: `v0.11.0-267-g01ed8096`
     - `mcu_build_versions`: `gcc: (15:8-2019-q3-1+b1) 8.3.1 20190703 (release) [gcc-8-branch revision 273027] binutils: (2.35.2-2+14+b2) 2.35.2`
     - `MCU`: `stm32h723xx`，`CLOCK_FREQ`: `400000000`（实测 `last_stats.freq`: `399996866`，`bytes_invalid: 0`）
   - **上位机 `[mcu CB1]`**：
     - `mcu_version`: `v0.13.0-636-g293e1e9d`
     - `MCU`: `linux`，`CLOCK_FREQ`: `50000000`（实测 `last_stats.freq`: `50000075`，`bytes_invalid: 0`）
3. **软件急停与恢复链路**：
   - `POST /printer/emergency_stop` → `{"result":"ok"}`，`/printer/info` 状态转为 `state: "shutdown"`（`Shutdown due to webhooks request...`）。
   - `POST /printer/firmware_restart` → `{"result":"ok"}`，`/printer/info` 状态恢复 `state: "ready"`（`Printer is ready`）。

---

## 4. 干净重启与重启后持久性复验

通过 Moonraker 下发 `POST /machine/reboot`（`{"result":"ok"}`），等待重连后在 `10.117.16.1` 实测：

| 复验项目 | 重启后实测结果 |
| --- | --- |
| `uptime` / `/proc/uptime` | `16:21:51 up 0 min` / `45.22 87.28`（确认已冷重启） |
| `systemd-analyze` | `Startup finished in 4.331s (kernel) + 24.583s (userspace) = 28.915s`（首次冷启动为 `31.919s`） |
| 核心服务状态 | `klipper`、`klipper-mcu`、`moonraker`、`nginx`、`ssh` 全部为 `active` |
| M8P USB 枚举（`lsusb`） | `Bus 002 Device 003: ID 1d50:614e OpenMoko, Inc. stm32h723xx` |
| `/dev/serial/by-id/` | `usb-Klipper_stm32h723xx_370035000F51333033383637-if00 -> ../../ttyACM0` |
| `HTTP HEAD /` | `HTTP/1.1 200 OK`（`nginx`） |
| `/server/info` & `/printer/info` | `klippy_connected: true`，`klippy_state: "ready"`，`state: "ready"`，`Printer is ready` |

---

## 5. 当前状态与待实测边界

- 当前 CB1 保留上述安全只读 `printer.cfg`（`kinematics: none`），出厂原始配置完好备份于 `~/config_backup_20261202_factory/` 及本地 `factory_config_backup/`。
- **本轮已验收完成**：CB1 `V2.2` MicroSD 点亮、Debian 13 / Klipper `v0.13.0-636-g293e1e9d` / Moonraker `v0.10.0-19-g1ed102e`、Mainsail Web UI（PC + 手机）、OpenSSH 公钥免密与 `scp`、M8P `stm32h723xx` 只读协议握手及软件急停恢复、干净重启持久性。
- **仍属 `待实测`（待 24V 上电与执行器接入后推进）**：
  - 运动计算（CoreXY 运动学 / TMC 驱动 / 归零与限位）
  - 温度 PID（热端 / 热床加热与测温）
  - 温度联动与宏（风扇温控与安全互锁）
  - 硬件急停回路与真实电机/加热带载测试
  - 正式装机时可按需评估将 M8P `stm32h723xx` 固件由 `v0.11.0-267-g01ed8096` 升级对齐至主机 `v0.13.0`（当前版本已可正常通信，非阻塞）
