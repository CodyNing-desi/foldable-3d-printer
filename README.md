# Fold Mix｜模块化可折叠 3D 打印机

第 11 组折叠主机、第 8 组蜡材挤出头与第 7 组烘干理线备料仓的共同设计与工程仓库。当前主线为 Fold Mix R4.0 / R4.0改 与电控盒 v3；早期仿真、R1 缩比 CAD 与历史课程研究均保留在只读归档区。

## 当前状态（截至 2026-12-15）

| 子系统 | 已验证事实 | 证据边界 / 待实测项 |
| --- | --- | --- |
| 机械（R4.0改 基线 + R4.1 局部升级） | 场景 44 全机 BVH 0 碰撞通过；`09B` 主座 + `09B1` 底桥已实物组合确认；`F06W1`（补平 2 mm 限冷试）与 `06B` Sprite Pro（按 `A1 = 55 mm` 重构）已离线审计；已针对原 `06` 初版虚压松动推出 **`06_V2` 优化背板**（浅沉孔 `3.60 mm` + `Ø3.35` + 侧插 M3 螺母耳）并补齐 **`21_左/右` 折叠后托架**（0 支撑 + 全行程 BVH 0 碰撞） | 尚未合并为单一验证后的 R4.1 整机 `.blend`；`06_V2`、`06B` 装车、`F06W1` 冷试、`21` 后托架及 `A2–A5`/`E5` 实机行程待实测 |
| 电控通信（CB1 + M8P + EBB36） | 纯 5V 下三节点 1 Mbps CAN `ready`（`0` 错帧）；`24V` 盒内首通电、前墙直吹双 `4010` 降温、`220V NC` 急停及 Sprite Pro 台架 `Stage 0–5`（含 `202 °C` 进丝）已实测通过 | 热床绝缘 `E5`、四路限位上机接入、带载运动与蜡头温度闭环待实测（原蜡头加热棒已隔离停用） |
| 电机与驱动过筛（T0-3） | Standalone `stageA` 完成：`D2/D4/D5/D6` 主用 + 借入 `D7` 共 5 颗好片（16 细分），`M01–M04` 及 Sprite Pro `Motor5` 均顺滑旋转通过 | 带载多轴联动、热床温控与蜡头冷/热试待实测 |

详细断点、安全门禁与下一步操作见 [HANDOFF.md](HANDOFF.md)。

## 从哪读起

- [HANDOFF.md](HANDOFF.md) — 当前工程断点、实测记录与接手检查清单
- [20_Engineering/00_项目导航.md](20_Engineering/00_项目导航.md) — 在线文档、模型与工程表格总导航
- [R4.1 局部升级与冷试包](20_Engineering/03_CAD_Models/07_主机R4.1_局部升级与冷试包/README.md) · [R4.1 新件公差与结构审查报告](20_Engineering/01_Audit/2026-12-15_R4.1_新件公差与结构审查报告.md) — `F06W1`、`09B1`、`E04/E05`、`21` 折叠后托架说明与全量审计
- [Sprite Pro 转接板与 `06_V2` 背板](20_Engineering/03_CAD_Models/04_PLA打印头_SpritePro转接板_参数化/README.md) — `A1 = 55 mm` 终版 `06B`、`06_V2` 防松优化 STL 及 `M3×25 + 螺母` 更正清单
- [参数基线与电控联调路线 R4.0 v3.0](20_Engineering/02_Specs_and_Electronics/参数基线与电控联调路线_R4.0_v3.0.md) — 现行电控基线与五阶段联调路线
- [Klipper R4.0 配置与台架测试包](20_Engineering/02_Specs_and_Electronics/klipper_config_draft/README.md) — 整机配置草案、电机空载包与台架测试包
- [R4.0改 整机机械基线（路线 1 + 免烙铁 V3）](20_Engineering/03_CAD_Models/03_主机R4.0改_路线1与免烙铁V3/README.md) — 29 个 STL（含 `08_V2`、`10a_V3 4.8 mm`、`09_V2` 改件 A/B）、5 盘 `.3mf` 切片、30 步离线说明书与总装模型
- [全项目已采购与现货总台账](20_Engineering/04_Procurement/2026-12-03_全项目已采购与现货总台账.md) — 三组物料与电控采购前核对口径

## 目录地图

仓库目录与 Google Drive 工作区保持 1:1 镜像：

```text
foldable-3d-printer/
├── README.md            # 本文件：项目总览、当前状态与导航
├── AGENTS.md            # AI Agent 与协作者唯一的文件放置、命名与安全规范
├── CLAUDE.md            # Claude Code 入口（指向 AGENTS.md）
├── CONTRIBUTING.md      # 人工协作、clone 与 PR 流程
├── HANDOFF.md           # 当前活跃工程断点与接手/收尾清单
├── .github/             # PR 模板、Copilot 指引与仓库卫生 CI 检查
├── 10_Reference/        # 只读：课程教师点评、折叠案例研究、上游项目索引
├── 20_Engineering/      # 当前主线工程（唯一事实来源）：导航、审计、电控、CAD、采购
├── 30_Deliverables/     # 对外与课程交付：方案文档、课堂汇报演示、工程图集
└── 90_Archive/          # 只读：前期仿真、R1 缩比 CAD、R1-V6 说明书、R2/v2.1 与早期研究
```

## 版本关系

| 版本 / 阶段 | 位置 | 说明 |
| --- | --- | --- |
| Fold Mix R4.1 升级包（当前增量） | [20_Engineering/03_CAD_Models/07_主机R4.1_局部升级与冷试包/](20_Engineering/03_CAD_Models/07_主机R4.1_局部升级与冷试包/) · [04_SpritePro与06_V2/](20_Engineering/03_CAD_Models/04_PLA打印头_SpritePro转接板_参数化/) | 含 `F06W1`、`09B1`、`06_V2` 防松背板、`06B` 及 `21` 后托架 |
| Fold Mix R4.0改（整机基线） | [20_Engineering/03_CAD_Models/03_主机R4.0改_路线1与免烙铁V3/](20_Engineering/03_CAD_Models/03_主机R4.0改_路线1与免烙铁V3/) | 路线 1 + 免烙铁 V3 整机总装与 5 盘 `.3mf` |
| Fold Mix R4.0 原版 | [20_Engineering/03_CAD_Models/01_主机R4.0_机械STL与孔精度切片/](20_Engineering/03_CAD_Models/01_主机R4.0_机械STL与孔精度切片/) | 23 件源 STL 母版与孔精度试配 |
| Fold Mix v2.1 / R2 | [90_Archive/06_CAD迭代演进归档_R2至v2.1及早期电控底座_20261207/](90_Archive/06_CAD迭代演进归档_R2至v2.1及早期电控底座_20261207/) | 早期折叠组与底座归档，已由 R4.0 取代 |
| R1-V6.1 缩比演示 | [90_Archive/02_R1缩比CAD与一轮验证/](90_Archive/02_R1缩比CAD与一轮验证/) · [90_Archive/03_R1-V6总装说明书/](90_Archive/03_R1-V6总装说明书/) | 1:2 机械原理演示模型与 41 页说明书 |
| 仿真 v1–v3.2.1 | [90_Archive/01_前期仿真与独立审计/](90_Archive/01_前期仿真与独立审计/) | Fold Mix 之前的历史选型与仿真档案 |
| 早期课程研究与规划 | [90_Archive/07_早期课程研究与规划/](90_Archive/07_早期课程研究与规划/) · [10_Reference/](10_Reference/) | 开题阶段研究、教师点评与早期文件 |

## 展示站与协作入口

- 交互展示站：<https://codyning-desi.github.io/foldable-printer-showcase/>（仓库：<https://github.com/CodyNing-desi/foldable-printer-showcase>）
- AI 与文件放置规范：[AGENTS.md](AGENTS.md)
- 人工协作与 PR 流程：[CONTRIBUTING.md](CONTRIBUTING.md)

> 原 `external/` 上游项目代码快照（约 1.96 GB）已于 2026-12-09 移出 `main` 分支以减轻克隆负担，许可证与来源索引保留在 [上游项目快照索引](10_Reference/03_开源调研与参考库/上游项目快照索引/)，完整历史快照可通过 tag [`pre-reorg-20261209`](https://github.com/CodyNing-desi/foldable-3d-printer/tree/pre-reorg-20261209/external) 查阅。
