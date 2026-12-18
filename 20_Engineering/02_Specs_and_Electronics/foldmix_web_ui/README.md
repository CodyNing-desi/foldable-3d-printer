# FoldMix Studio Web 控制面板

> **现行本地访问入口（R4.0 联调代理）**：<http://127.0.0.1:8765/studio/>（由 [`integration_bench_test/server.py`](../klipper_config_draft/integration_bench_test/server.py) 静态挂载并直通代理到 CB1 `10.171.83.1:7125`，自动绕过 Mihomo TUN；原版 Mainsail 工程后台保留在 `http://10.171.83.1/`）  
> **参考架构**：Bambu Studio Device 设备控制页的信息层级 + Prusa Connect 清晰状态分栏 + FoldMix 浅色/灰青/暖橙工业配色  
> **特点**：**零外部 CDN 依赖（100% 离线可用）**、全中文交互、兼容早期 `kinematics: none` 蜡头联动演练与当前 R4.0 `Sprite Pro` PLA 打印模式。

## 功能映射（覆盖上位机 7 项需求 + R4.0 打印操作）

1. **顶部安全与状态栏**：主机名称、挂载头状态（自动识别 `PLA 打印头 (Sprite Pro)` / 蜡头 / 空载模式）、回零 / 互锁状态、`Klipper` 状态徽章、`四角标定台`（`/calibrate.html`）与 `Mainsail 后台` 入口、红底【紧急停止】与接入两阶段 `/api/recover` 的【复位恢复】，停机时自动弹出高对比恢复横幅。
2. **设备状态与流程调度（需求 ①③）**：实时显示当前作业、层数进度、耗时与进度条；G-code 文件按修改时间倒序排列（方便直接选中 `FoldMix_CalBlock_20x20x10_PLA.gcode`）；支持 `.gcode` 上传与开始/暂停/恢复/取消；内置**首层 Z-Offset 实时微调条**（`-0.05 / -0.02 / +0.02 / +0.05 mm / 归零` → `SET_GCODE_OFFSET Z_ADJUST=... MOVE=1`）。
3. **温度 PID、实时遥测与 PLA 装退料（需求 ②⑤）**：实时显示 `CB1 CPU`、`M8P MCU`、挤出热端与热床温度及 Canvas 2D 曲线；提供 `PLA 205°C / 床60°C`、`半热调平 150°C / 床60°C`、`全关冷却` 预设，以及带 `≥175 °C` 冷挤防呆锁的热态进料 `+25 mm` / 慢挤出 `+10 mm` / 退料 `-30 mm`。
4. **手动轴控（需求 ②）**：实时 `X / Y / Z` 坐标与回零指示、圆形 `XY` 方向盘 + 中心 `G28` 回零、`0.1 / 1 / 10 / 50 mm` 步距、安全限速 `Z` 升降（`F240`）及一键 `抬升至 Z=50mm（装料位）`（未回零自动拦截点动）。
5. **热床 9 点引导调平（`BED_MESH`）**：支持半热预热（床 `60 °C` / 嘴 `150 °C`）、一键 `FOLDMIX_MESH_START`（自动飞点 `3×3` 覆盖 `X 35..175 × Y 15..135`）、内置 `TESTZ` 微调芯片（带低高度 `-1/-0.5` 自动互锁）、`ACCEPT` 飞下一点、`ABORT` 取消及 `SAVE_CONFIG` 写入主板。
6. **R4.0 风扇与机台安全状态 / 蜡头旧卡自动切换（需求 ④⑥⑦）**：在无 `_TEMP_FAN_STATE` / `PLUNGE_MM` 的 R4.0 `Sprite Pro` 配置下自动显示 `吹料风扇 FAN2`（带 `0% / 50% / 100%` 快捷控制）、`喉管风扇 FAN3`、`电控盒双扇 FAN0/1`、四路限位查询（`QUERY_ENDSTOPS`）与 `M84`；切回蜡头联动配置时自动恢复【蜡材精准下压 `PLUNGE_MM`】与【`>56.0 °C` 温控风扇联动】卡片及红色虚线。
7. **底层 G-code 控制台（需求 ②）**：底部可折叠抽屉，实时查看回显并支持手动输入指令。
