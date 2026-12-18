# integration_bench_test｜R4.0 整机总测本地交互控制台

配合 [`../printer_r4_integration_sprite_pro.cfg`](../printer_r4_integration_sprite_pro.cfg) 使用的本地 Moonraker 代理、5 步双 Z 同步防误判向导（`wizard_data.js` + `app.js`）与 **床面四角手动标定台**（[`calibrate.html`](calibrate.html) + `calibrate.css` + [`calibrate_math.js`](calibrate_math.js) + `calibrate.js`，支持「一键回零（Z最高→X最左→Y最前）」、直接数字位移输入、每步位移累计记录及「标定/取消标定左上/右上/左下/右下角」8 按钮，自动绑定与 CB1 同网段 WLAN IP 以绕过 Mihomo TUN）。

> **防重发与自动解卡机制**：`server.py` 对运动/`G28` 指令设 `90 s` 超时并严格禁止在发送后自动重试（防止长程回零被 `15 s` 超时重复下发）；`POST /api/recover` 优先尝试 `firmware_restart`，遇 Klipper 互斥锁卡死时自动先重启 `klipper` 服务再补发 `firmware_restart` 复位 MCU。`calibrate.js` 全程使用 `G90` 绝对坐标、软件限位夹紧与低高度防撞锁（`Z ≤ 12 mm` 禁 `10 mm` 下降、`Z ≤ 3 mm` 禁 `≥ 5 mm` 下降）。

## 启动命令

```powershell
python -B server.py --host 127.0.0.1 --port 8765 --cb1-ip 10.171.83.1
```

启动后浏览器访问：
- <http://127.0.0.1:8765/studio/>（**FoldMix Studio 打印控制台**，静态挂载 [`../../foldmix_web_ui/`](../../foldmix_web_ui/README.md) 并直通代理 `/printer/*`、`/server/*`、`/machine/*` 到 CB1，支持 PLA 预热/装退料、G-code 打印、实时首层 Z-Offset 微调与风扇状态监控）
- <http://127.0.0.1:8765/>（验向与回零向导；保存输出 `FoldMix_总测验向结果_latest.json` 及时间戳快照）
- <http://127.0.0.1:8765/calibrate.html>（手动 `X/Y/Z` 点动与 PEI 床面四角/中心标定；通过 `POST /api/save_calibration` 输出 `FoldMix_床面四角标定_latest.json` 及时间戳快照）

> **安全提醒**：`INT_JOG` 已禁止单边 `stepper_z`/`stepper_z1` `FORCE_MOVE`；换装 `06S_V2.3` 上层同步带后严禁直接运行 `G28 X`，须先单步点动 `+5 mm` 复核方向。

## 跨组复用（含第 8 组蜡头建系）

- **换网启动**：将 `--cb1-ip` 改为 CB1 当前所在网络的 IP（例如 `python -B server.py --cb1-ip <CB1_IP>`），或直接在网页顶部地址框里改 IP 后保存；代理会自动绑定与目标同网段的 WLAN 网卡绕过代理分流。
- **推荐建系顺序**：先在 `http://127.0.0.1:8765/` 完成五轴验向与单轴回零停靠 → 再切到 `http://127.0.0.1:8765/calibrate.html` 一键回零并标定热床四角 / 纸片测定 `Z=0` → 最后进入 `http://127.0.0.1:8765/studio/` 跑 `FOLDMIX_MESH_START` 9 点引导调平与挤出/试打。
- **蜡头安全红线**：`../printer_r4_integration_sprite_pro.cfg` 仅适用 R4.0 PLA 直连裸头（**不含 `[mcu EBBCan]` 与蜡头温控护栏**），第 8 组蜡头上机严禁直接套用该配置；更换打印头后须重新实测 Z 总高 `A2`（`position_endstop`）与喷嘴机械偏置，确认净空后再下降 `Z`。
