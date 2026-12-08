# Fold Mix｜模块化可折叠 3D 打印机

第 11 组折叠主机、第 8 组挤出头与第 7 组备料仓的共同设计与研究仓库。当前主线已升级为 **Fold Mix R4.0 + 电控盒 v3**；早期仿真、R1 缩比 CAD、R2/v2.1 和课程研究保留为可追溯档案。

## 当前主线：Fold Mix R4.0 + 电控盒 v3

最新 R4.0 / R4.0改 机械终版 STL 与安装说明书、三节点 CAN 实测基线、第 8 组错峰加热测试包、图集和三组采购清单位于 `fold_mix_v2/`。

- **[R4.0改 机械终版：路线 1 + 免烙铁 V3（27 件 STL、30 步离线说明书、总装 .blend 与打印进度）](fold_mix_v2/03_模型/03_主机R4.0改_路线1与免烙铁V3/README.md)**
- **[第 8 组蜡头加热台架测试 · Agent 交接单（零 SSH / HTTP 即用）](fold_mix_v2/02_Engineering/klipper_config_draft/wax_heater_bench_test/HANDOFF_第8组蜡头加热台架测试_Agent交接单.md)**
- **[R4.0 电控参数基线与五阶段联调路线 v3.0（现行口径 · CB1+M8P+EBB36 CAN 已通）](fold_mix_v2/02_Engineering/参数基线与电控联调路线_R4.0_v3.0.md)**
- **[Klipper R4.0 整机草案与电机/加热台架包](fold_mix_v2/02_Engineering/klipper_config_draft/README.md)**
- **[R4.0 主机 23 件源 STL、试配件与工程复核（原版 R4.0 保留）](fold_mix_v2/03_模型/README.md)** · **[工程图集归档入口](fold_mix_v2/04_图集/)**（R4.0 16 张高清大图暂存云盘 `30_Deliverables/03_工程图集/R4.0_2026-12-05/`）
- **[Fold Mix 文件导航与验证边界](fold_mix_v2/00_项目导航.md)**
- [EBB36 V1.2.1 DFU 刷写与官方参考留证包 (2026-12-04)](fold_mix_v2/02_Engineering/EBB36_V1.2.1_DFU刷写留证_20261204/result.md)
- [参数基线与验证计划 v2.1 · R2.9 统一版（历史基线）](fold_mix_v2/02_Engineering/参数基线与验证计划_v2.1_R2.9统一版.md) · [v2 早期基线](fold_mix_v2/02_Engineering/参数基线与验证计划_v2.md)
- [模块化电控拓扑与 Klipper 配置逻辑](fold_mix_v2/02_Engineering/模块化电控拓扑与Klipper配置逻辑.md)
- [首次装机与电控排查交接记录](fold_mix_v2/02_Engineering/FoldMix_AGY_首次装机接续.md)
- [CB1 V3.1.0 首次点亮与只读分层验收留证 (2026-12-02)](fold_mix_v2/02_Engineering/CB1_V3.1.0_首次验收留证_20261202/acceptance_evidence.md)
- [R2 A1 打印与试装包（历史保留）](fold_mix_v2/03_模型/01_折叠组_R2_A1打印与试装/) · [v2.1 CAD 包与预览（历史保留）](fold_mix_v2/03_模型/02_整机_v2.1_CAD包与预览/)
- [课堂汇报与演示](fold_mix_v2/05_课堂汇报与演示/)
- [三组采购清单](fold_mix_v2/07_分组采购清单/)
- [大体积 CAD 源件云盘索引](fold_mix_v2/LARGE_FILES_INDEX.md)

**当前证据边界（2026-12-08）**：机械线已迭代至 **R4.0改（路线 1 + 免烙铁 `02` 侧插 M6 六角螺母 + V3 公差加稳）**，并在 Blender 场景 `44`（215 实体）完成 BVHTree 零穿碰校验与 30 步离线说明书渲染；升级件已打印 `02_V3`（左/右）、`10a_V2`（×4）、`20A_V2`（×4），待补打 `20B_V3`（×4）、`20C_V3`（×2）、`10a_V3` 卡榫（×12）与对中治具（×2），全机实物孔径公差、侧插螺母与双 Z 限位上提 `3 mm` 试装与承载均`待试装实测`。电控已在纯 5V 下跑通 `CB1 ↔ M8P (5813e9584280) ↔ EBB36 (2ddc550f83f9)` `1 Mbps` CAN `ready`（`0` 错帧），但 24V 上板、步进电机/驱动、蜡头加热 PID 与热床仍全部`待实测`（接 24V 前必须拔掉双板 USB-C 线与双板 `VUSB` 跳线帽）。

## 交付导航

| 交付 | 入口 | 定位 |
| --- | --- | --- |
| Fold Mix v2.1 / R2 | [文件导航](fold_mix_v2/00_项目导航.md) | 当前三组融合主线 |
| R1-V6.1 CAD | [CAD README](ROUND1_DEMO_CAD/README.md) · [运动验证](ROUND1_DEMO_CAD/MOTION_VALIDATION_REPORT.md) | 1:2 缩比机械原理演示模型 |
| R1-V6 总装说明书 V2 | [交付目录](deliverables/R1-V6_总装说明书_V2/) | 41 页装配手册、BOM 核对与视觉审查 |
| V3.2.1 仿真归档 | [冻结选型](docs/simulation_history/CURRENT_DECISION.md) · [最终报告](simulation_v3_2_1/FINAL_REPORT_V3_2_1.md) | Fold Mix 之前的历史选型与台架决策资料 |
| 第一轮仿真基线 | [总报告](simulation/REPORT.md) · [过程复盘](simulation/PROCESS_REVIEW.md) | 最早基线，结论已被后续版本取代 |
| 课程研究 | [研究资料](docs/research/) · [执行规划](docs/planning/) · [教师点评](teacher_feedback/) | 案例、算法、图纸、分工与反馈 |
| 交互展示 | [在线演示](https://codyning-desi.github.io/foldable-printer-showcase/) · [展示仓库](https://github.com/CodyNing-desi/foldable-printer-showcase) | 早期方案筛选与 R1 机构的交互式展示 |

## 版本关系

| 版本 | 当前用途 | 不应如何使用 |
| --- | --- | --- |
| Fold Mix v2.1 / R2 | 当前整机与三组模块协作入口 | 不把冷态几何检查写成实物承载或打印通过 |
| R1-V6.1 | 缩比机构、零件与运动验证档案 | 不把 1:2 缩比结论直接移植到 1:1 功能机 |
| V2–V3.2.1 | 历史选型、纠偏与复现资料 | 不替代 Fold Mix 当前方案口径 |
| 第一轮 `simulation/` | 最初筛选基线 | F07/F12 等旧推荐不再作为当前选型依据 |

历史版本中被后续纠正的结论原样保留；版本沿革、结论更正和复现方法见：

- [版本演进历史](docs/simulation_history/VERSION_HISTORY.md)
- [关键结论纠偏记录](docs/simulation_history/RESULT_CORRECTIONS.md)
- [可复现性说明](docs/simulation_history/REPRODUCIBILITY.md)

## 仓库结构

| 路径 | 内容 |
| --- | --- |
| `fold_mix_v2/` | 当前 Fold Mix 工程、CAD、汇报、图集与采购清单 |
| `ROUND1_DEMO_CAD/` | R1 参数化 CAD、STL/STEP、3MF、运动验证与 BOM |
| `simulation/` | 第一轮仿真基线 |
| `simulation_v2/` … `simulation_v3_2_1/` | 后续六轮历史仿真与最终纠错 |
| `docs/` | 研究、规划、手绘任务和仿真版本史 |
| `deliverables/` | 课程交付 PPT 与 R1 总装说明书 |
| `data/`、`evidence/` | 结构化数据、进度图与证据 |
| `teacher_feedback/` | 教师点评整理与转写 |
| `scripts/` | 通用检查脚本 |
| `external/` | 上游项目快照、来源、commit 与许可证记录 |
| `task_plan.md` | 第一轮工作过程记录，属于历史资料 |

## 复现

- Fold Mix：从 [当前文件导航](fold_mix_v2/00_项目导航.md) 进入对应工程与验证说明。
- R1 CAD：先读 [CAD README](ROUND1_DEMO_CAD/README.md) 和 [模型限制](ROUND1_DEMO_CAD/MODEL_LIMITATIONS.md)。
- V3.2.1：进入 `simulation_v3_2_1/`，执行 `sh run_all.sh`；Windows 使用 `run_all.bat`。
- 第一轮：执行 `bash simulation/run_all.sh`。

## 协作与证据边界

协作流程见 [COLLABORATING.md](COLLABORATING.md)。新增实机设计、实验或文档时，应保留来源、版本和验证状态；计划、数字验证、离线切片、实物试装和整机打印必须分开表述。

专利、概念和厂商宣称不等于已验证产品。上游项目保留原许可证、来源链接和 commit；没有明确许可证的内容只保留链接与元数据。不要提交凭据、无关个人资料或云盘自动生成的快捷方式。
