# Fold Mix｜可折叠的模块化 3D 打印机（折印 Fold90）

第 11 组折叠主机、第 8 组蜡材挤出头与第 7 组烘干理线备料仓的共同设计与工程仓库。当前主线为 **Fold Mix R4.0改 / R4.1** 与 **电控盒 v3**；品牌与视觉交付口径为 **层出三维 LayerSpring 3D / 折印 Fold90**；早期仿真、R1 缩比 CAD 与历史课程研究均保留在只读归档区。

## 当前状态（截至 2026-12-18）

| 子系统 | 已验证事实 | 证据边界 / 待实测项 |
| --- | --- | --- |
| 机械（R4.0改 基线 + R4.1 局部升级） | 场景 44 全机 BVH 0 碰撞通过；`09B` 主座 + `09B1` 底桥已实物确认；`F06W1` 限冷试、`21_V2` 后托架与 `12XYZ_V2` 四路限位座已完成；**`06S_V2.3` PLA 一体滑车已装机实打**；**`22_V1` 龙门后限位零间隙锁死组件（`22A/B/C` + A1/P2S 合盘 + 乐高式安装教程）已实体装机** | `22_V1` 装机后 `bed_mesh` 复核与小船零位移试打、尚未合并为单一验证后的 R4.1 整机 `.blend` |
| 电控与台架验收（CB1 + M8P + EBB36） | 五电机方向、四路 `SS-5GL2 NC`、`G28` 全轴建系、行程校尺与 **3×3 `bed_mesh`（9 点手动引导校准写入 `CB1`）** 实测 PASS；自研 **FoldMix Studio**（`/studio/`）、**四角手动标定台**（`/calibrate.html`）与 **总测向导**（`integration_bench_test/`）已上线；已完成 **PLA 首层 `30×30` 与 `20×20×10 mm` 方块实体打印**，`CB1` 已切回 Sprite Pro（`PRINT_START` 加 `Z-Offset` 自动清零），当前正以 `133.25 mm` 实印 `Bambu PLA Basic` 对齐版（`220 °C / 65 °C / 60–80%` 风 + `8 mm Brim`）`FoldMix_3DBenchy_PLA.gcode`；第 8 组蜡头已更新 `24V 10W` 基线与 `0.2 mm/s` 下压宏 | `220 °C / 8 mm Brim` 版 `3DBenchy` 实印完结验收、本地 `133.20 mm`（`+0.05 mm`）推板生效、`20×20×10` 长宽高与 `E` 步距核对、蜡头带料成型与跨组建系实测（`EBB36` 禁直接套用 `sprite_pro.cfg`） |
| 终评交付与广告（Fold90） | 终评渲染原图（20 张）、黑白使用手册（16 页含 `MODULAR SYSTEM`）、第四轮双语主视觉、PR #31 白场广告《一张 A4》（30 s）与 R4D《下次叫我。》（60 s）已按 `01–05` 目录归位 | 现场放映扩声与手册试印核对中；所有设计动画均标注概念示意，不作实机输出证明 |

详细断点、安全门禁与下一步操作见 [HANDOFF.md](HANDOFF.md)。

## 从哪读起

- [HANDOFF.md](HANDOFF.md) — 最新工程断点（2026-12-15..18）、七项功能现状与接手清单
- [20_Engineering/00_项目导航.md](20_Engineering/00_项目导航.md) — 工程文档、模型、脚本与表格总导航
- [R4.1 局部升级与冷试包](20_Engineering/03_CAD_Models/07_主机R4.1_局部升级与冷试包/README.md) · [`22_V1` 龙门锁死组件](20_Engineering/03_CAD_Models/07_主机R4.1_局部升级与冷试包/07_龙门后限位_22零间隙锁死组件/README.md) · [R4.1 新件公差与结构审查报告](20_Engineering/01_Audit/2026-12-15_R4.1_新件公差与结构审查报告.md) — `F06W1`、`09B1`、`21_V2`、`12XYZ_V2` 与 `22_V1` 审计及安装教程
- [Sprite Pro 一体滑车 `06S_V2.3` 与 `06_V2`/`06B` 兜底](20_Engineering/03_CAD_Models/04_PLA打印头_SpritePro转接板_参数化/README.md) — 最新 `06S_V2.3` / `06C_V3` 切片、防松背板及乐高式安装手册
- [参数基线与电控联调路线 R4.0 v3.0](20_Engineering/02_Specs_and_Electronics/2026-12-07_参数基线与电控联调路线_R4.0_v3.0.md) — 现行电控基线、规格与五阶段联调路线
- [Klipper 配置与 FoldMix Studio](20_Engineering/02_Specs_and_Electronics/foldmix_web_ui/README.md) · [integration_bench_test（含蜡头跨组建系指引）](20_Engineering/02_Specs_and_Electronics/klipper_config_draft/integration_bench_test/README.md) — `printer_r4_integration_sprite_pro.cfg`、`FoldMix_3DBenchy_PLA.gcode`、本地 HTTP 控制台与四角标定台
- [R4.0改 整机机械基线（路线 1 + 免烙铁 V3）](20_Engineering/03_CAD_Models/03_主机R4.0改_路线1与免烙铁V3/README.md) — 29 个 STL（含 `08_V2`、`10a_V3 4.8 mm`、`09_V2` 改件 A/B）、5 盘 `.3mf` 切片与总装模型
- [全项目已采购与现货总台账](20_Engineering/04_Procurement/2026-12-03_全项目已采购与现货总台账.md) — 第 11 组采购前防重复核对台账
- [课堂汇报、主视觉与终评双广告（01–05）](30_Deliverables/02_课堂汇报与演示/README.md) · [R4.0 工程图集](30_Deliverables/03_工程图集/README.md) — PR #31《一张 A4》、R4D《下次叫我》、黑白手册与渲染原图

## 目录地图

仓库目录与 Google Drive 工作区保持 `20_Engineering/`、`30_Deliverables/` 与 `HANDOFF.md` 1:1 镜像：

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
├── 30_Deliverables/     # 对外与课程交付：01_方案文档 · 02_课堂汇报与演示(01–05) · 03_工程图集
└── 90_Archive/          # 只读：前期仿真、R1 缩比 CAD、R1-V6 说明书、R2/v2.1 与早期研究
```

## 2026-12-17 重构后协作端寻路指南（如何在本仓库找到旧文件）

> 2026-12-17 已按方案 B 完成云盘与本仓库的路径整理：**零工程或视觉原产资产被删**（历史草稿与早期过程件迁至云盘只读归档 `90_Archive/08_过程文件与历史版本归档_20261217/`，仅同步现行资产与双广告轻资产到 GitHub）。如果你是从早期协作对话/脚本回来找文件，请按条线直接定位：

| 协作条线 | 曾用旧路径 / 旧文件名 | 本仓库现行路径 | GitHub vs 云盘说明 |
| :--- | :--- | :--- | :--- |
| **广告 / PR #31《一张 A4》** | `2026-12-13_FoldMix_短片/2026-12-16_Fold90_广告_白场_一张A4/`、`放映说明.md` | [`05_2026-12-16_Fold90_终评广告与双片/01_白场广告_一张A4_30s/`](30_Deliverables/02_课堂汇报与演示/05_2026-12-16_Fold90_终评广告与双片/01_白场广告_一张A4_30s/README.md) | 全部 15 个文件在本仓库；`studio.py` / `finish.py` 已改为新路径 |
| **广告 R4D《下次叫我。》** | `2026-12-16_Fold90_广告第四版_下次叫我/`、`R4D_终版/`、`R4C` 采样 | [`05_.../02_故事广告_下次叫我_R4D_60s/`](30_Deliverables/02_课堂汇报与演示/05_2026-12-16_Fold90_终评广告与双片/02_故事广告_下次叫我_R4D_60s/README.md) | `.blend` / 分镜 / `制作资料` / `配乐采样_R4C` 在本仓库；MP4 与 R4/R4B/R4C 审看片在云盘 `90_Archive/08_*` |
| **双片（12-15）与旧短片** | `2026-12-15_Fold90_双片对照审看/`、`v8`/`v11`/`借过`/`下一盏` | 云盘 `05_.../03_课堂双片_项目与使用_1215/` 与 `90_Archive/08_.../04_短片与广告历史版/` | 仅留 Google Drive；原仓库历史版本可用 `git show d1df469:<旧路径>` 查看 |
| **品牌 / 渲染 / 手册 / 终评答辩** | `第四轮_LayerSpring3D_Fold90`、`Figma终评渲染`、`黑白使用手册`、`折叠打印机终评版` | [`04_2026-12-13_Fold90_品牌主视觉_第四轮/`](30_Deliverables/02_课堂汇报与演示/04_2026-12-13_Fold90_品牌主视觉_第四轮/README.md)、[`02_终评渲染原图/`](30_Deliverables/02_课堂汇报与演示/02_2026-12-16_Fold90_终评渲染原图/README.md)、[`03_黑白使用手册/`](30_Deliverables/02_课堂汇报与演示/03_2026-12-17_Fold90_黑白使用手册/README.md) | 双语标志、20 张渲染图、A4/A5 手册在本仓库；`01_2026-12-18_Fold90_终评答辩与展板/`、`01_方案文档/2026-12-14_Fold90_结课复现与机器护照/` 仅留云盘 |
| **R4.0 工程图集** | `30_Deliverables/03_工程图集/R4.0_2026-12-05/` | [`30_Deliverables/03_工程图集/2026-12-05_FoldMix_R4.0_工程图集/`](30_Deliverables/03_工程图集/2026-12-05_FoldMix_R4.0_工程图集/) | 16 张图在本仓库；早期 21 张散图归入云盘 `90_Archive/08_.../05_工程图集_1126_v2.0/`（旧记录见 `git show d1df469`） |
| **机械 CAD（`04_PLA` / `07_R4.1`）** | `04_PLA` 散放参考 STL/脚本/图；`21`/`12XYZ_V2` 根目录脚本/图与 `README_21_*` 等 | 主用 STL/切片仍在包根目录；[`04_PLA`](20_Engineering/03_CAD_Models/04_PLA打印头_SpritePro转接板_参数化/README.md) 脚本→`02_生成与校验脚本/`、图/报告→`03_审计报告与视图/`、兜底→`01_兜底方案与参考件/`；[`07_主机R4.1`](20_Engineering/03_CAD_Models/07_主机R4.1_局部升级与冷试包/README.md) 脚本→`scripts/`、报告图→`audit/`、`README.md` | 镜像同步；`06S_V2.1/V2.2` 与 `21` V1 过程件在云盘 `90_Archive/08_.../02_CAD中间迭代/` |
| **电控 / 审计 / 采购** | 无日期前缀规范与留证、`printer_bench_draft.cfg`、`Fold_Mix_*.html`、`tonight_motor_test_checklist.md` | 现行 `.cfg` / `integration_bench_test/` / `wax_heater_bench_test/` **原位不动**；规范与 `CB1`/`EBB36` 留证补 `YYYY-MM-DD_`（见 [`20_Engineering/00_项目导航.md`](20_Engineering/00_项目导航.md)）；手册源码→`bed_endstops_bench_test/manual_src/`，HTML→`FoldMix_*.html` | 镜像同步（仅云盘 `.gdoc` 在 `99_云端文档快捷方式/` 排除入库）；采购总台账 [`2026-12-03_全项目已采购与现货总台账.md`](20_Engineering/04_Procurement/2026-12-03_全项目已采购与现货总台账.md) 路径未变 |

- **仅访问 GitHub 的协作端如何追溯整理前旧文件 / `12-01..12-14` 历史断点**：
  - 查看任一旧文件去了哪里：`git log --all --stat -- <原文件名>`
  - 查看整理前云盘基线/旧断点原貌：`git show d1df469:<原相对路径>`（例如 `git show d1df469:HANDOFF.md`）；`PR #31`（《一张 A4》）原始提交路径见 `git show 5cd3fb5:<旧相对路径>`。

## 版本关系

| 版本 / 阶段 | 位置 | 说明 |
| --- | --- | --- |
| Fold Mix R4.1 升级包（当前增量） | [20_Engineering/03_CAD_Models/07_主机R4.1_局部升级与冷试包/](20_Engineering/03_CAD_Models/07_主机R4.1_局部升级与冷试包/) · [04_PLA打印头_SpritePro转接板_参数化/](20_Engineering/03_CAD_Models/04_PLA打印头_SpritePro转接板_参数化/) | 含 `F06W1`、`09B1`、`06S_V2.3`、`21_V2` 后托架与 `12XYZ_V2` 限位座 |
| Fold Mix R4.0改（整机基线） | [20_Engineering/03_CAD_Models/03_主机R4.0改_路线1与免烙铁V3/](20_Engineering/03_CAD_Models/03_主机R4.0改_路线1与免烙铁V3/) | 路线 1 + 免烙铁 V3 整机总装与 5 盘 `.3mf` |
| Fold Mix R4.0 原版 | [20_Engineering/03_CAD_Models/01_主机R4.0_机械STL与孔精度切片/01_源STL母版_23件/](20_Engineering/03_CAD_Models/01_主机R4.0_机械STL与孔精度切片/01_源STL母版_23件/) | 23 件源 STL 母版与试配参考 |
| Fold Mix v2.1 / R2 | [90_Archive/06_CAD迭代演进归档_R2至v2.1及早期电控底座_20261207/](90_Archive/06_CAD迭代演进归档_R2至v2.1及早期电控底座_20261207/) | 早期折叠组与底座归档，已由 R4.0 取代 |
| R1-V6.1 缩比演示 | [90_Archive/02_R1缩比CAD与一轮验证/](90_Archive/02_R1缩比CAD与一轮验证/) · [90_Archive/03_R1-V6总装说明书/](90_Archive/03_R1-V6总装说明书/) | 1:2 机械原理演示模型与 41 页说明书 |
| 仿真 v1–v3.2.1 | [90_Archive/01_前期仿真与独立审计/](90_Archive/01_前期仿真与独立审计/) | Fold Mix 之前的历史选型与仿真档案 |
| 早期课程研究与规划 | [90_Archive/07_早期课程研究与规划/](90_Archive/07_早期课程研究与规划/) · [10_Reference/](10_Reference/) | 开题阶段研究、教师点评与早期文件 |

## 展示站与协作入口

- 交互展示站：<https://codyning-desi.github.io/foldable-printer-showcase/>（仓库：<https://github.com/CodyNing-desi/foldable-printer-showcase>）
- AI 与文件放置规范：[AGENTS.md](AGENTS.md)
- 人工协作与 PR 流程：[CONTRIBUTING.md](CONTRIBUTING.md)

> 原 `external/` 上游项目代码快照（约 1.96 GB）已于 2026-12-09 移出 `main` 分支以减轻克隆负担，许可证与来源索引保留在 [上游项目快照索引](10_Reference/03_开源调研与参考库/上游项目快照索引/)，完整历史快照可通过 tag [`pre-reorg-20261209`](https://github.com/CodyNing-desi/foldable-3d-printer/tree/pre-reorg-20261209/external) 查阅。
