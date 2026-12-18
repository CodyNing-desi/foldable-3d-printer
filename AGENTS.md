# AGENTS.md — 仓库协作与文件放置唯一规范

本文件约束所有接入本仓库的 AI Agent 与人类协作者。开始任何改动前必须通读以下规则。

## 1. 必读顺序

1. [README.md](README.md)（了解当前主线与版本关系）
2. [HANDOFF.md](HANDOFF.md)（确认最新工程断点与安全边界）
3. [20_Engineering/00_项目导航.md](20_Engineering/00_项目导航.md)（定位对应模块文档与表格）

## 2. 仓库与 Google Drive 云盘的关系

`20_Engineering/`、`30_Deliverables/` 与 `HANDOFF.md` 是本机 Google Drive 工作区的 1:1 路径镜像；Google Drive 是唯一事实来源（SSOT）。

- 维护者通过云盘同步脚本向 GitHub 推送更新。
- 协作者或外部 AI 通过 PR 直接修改 `20_Engineering/`、`30_Deliverables/` 或 `HANDOFF.md` 时，必须在 PR 说明中写明“已回写云盘同路径”；若无云盘权限，必须在 PR 中明确标注，由维护者在合并前回写云盘。
- 云盘同步脚本内置防回退检查：检测到 GitHub 上某文件有更新提交时，会跳过覆盖并告警，需先人工回写云盘。

## 3. 文件放置路由表（什么放哪里）

| 文件或产物类型 | 唯一合法路径 | 说明 |
| --- | --- | --- |
| 审计报告、核查与结构审查 | `20_Engineering/01_Audit/` | 按 `YYYY-MM-DD_<主题>_<版本>.*` 命名 |
| 参数基线、电控拓扑、Klipper 配置、BOM、联调与验收记录 | `20_Engineering/02_Specs_and_Electronics/` | 台架配置放 `klipper_config_draft/` 子目录 |
| CAD 模型、STL/3MF、安装说明书 | `20_Engineering/03_CAD_Models/<NN_主题>/` | 每个模型包目录必须附带 `README.md` |
| 采购清单、现货台账、BOM 核对表 | `20_Engineering/04_Procurement/` | 新增采购前必先核对已采购与现货总台账 |
| 正式方案文档、开题报告、机器护照 | `30_Deliverables/01_方案文档/` | 正式定稿与历史稿分开命名 |
| 终评汇报、视觉、手册、双片与广告 | `30_Deliverables/02_课堂汇报与演示/` | 现行按 `01..05_<YYYY-MM-DD>_Fold90_<主题>/` 编号归位 |
| 工程渲染图集、装配剖视图 | `30_Deliverables/03_工程图集/` | 保留图号前缀（如 `01_...png`） |
| 外部参考、教师点评、案例研究、上游索引 | `10_Reference/` | 只读参考区；确需追加时必须写明来源与许可证 |
| 被取代的旧版本、历史仿真、早期阶段资料 | `90_Archive/` | 只读归档区；只允许整体迁入，严禁改写历史结论 |

- 单个文件 >= 50 MB 时严禁直接提交到 Git，保留在 Google Drive 并在 [20_Engineering/LARGE_FILES_INDEX.md](20_Engineering/LARGE_FILES_INDEX.md) 登记链接。
- 若新材料找不到明确归属目录，不要随意新建顶层目录或堆在根目录，先在 PR / Issue 中询问维护者。

## 4. 根目录白名单（CI 强制检查）

仓库根目录仅允许存在以下 12 个条目，超出即 CI 报错：

`README.md`、`AGENTS.md`、`CLAUDE.md`、`CONTRIBUTING.md`、`HANDOFF.md`、`.gitignore`、`.gitattributes`、`.github/`、`10_Reference/`、`20_Engineering/`、`30_Deliverables/`、`90_Archive/`

## 5. 命名与目录规范

- 文档命名优先使用 `YYYY-MM-DD_<主题>_<版本>.<ext>` 或清晰版本号（如 `v3.0`、`R4.0`）。
- 专题子目录使用 `NN_<主题>` 编号形式，目录说明文件名统一为 `README.md`（禁用 `说明.md`/`先读我.md`/`00_先看这里.txt`）。
- 禁用 `final`、`最终版`、`new2`、`副本` 等模糊命名。

## 6. 证据边界红线

严格区分 **数字几何（CAD）**、**离线仿真**、**离线切片**、**冷态试装** 与 **通电/带载实测**。未经实测的指标必须标注 `PENDING` 或 `待实测`，严禁将仿真、切片或上电灯亮写成整机或硬件已验证通过。

## 7. 禁止入库清单

- 密码、API Token、SSH 私钥、`.env` 等凭据。
- 本机绝对路径与用户名（如 `C:\Users\<name>\...` 须脱敏为 `%USERPROFILE%` 或 `%LOCALAPPDATA%`）。
- 系统与云盘垃圾：`desktop.ini`、`Thumbs.db`、`.DS_Store`、`.gdoc`、`.gsheet`、`.gslides`、`*.log`、`*.tmp`。
- AI Agent 过程文件：`task_plan.md`、`progress.md`、`findings.md`、`scratch/`（`90_Archive` 及既有历史留证文件除外）。

## 8. Git 工作流与结构变更

- 分支命名：`sync/fold-mix-YYYYMMDD-主题`（云盘同步）或 `feat|fix|docs|chore/主题`。
- 严禁直接推送 `main`，所有改动必须通过 PR 合入，使用 merge commit 合并，合并后不删除分支。
- Commit 信息需写明“为什么改”与实际验证状态。
- 任何调整仓库目录结构或根目录白名单的变更，必须单独提交 PR，并同步更新 [README.md](README.md) 目录地图、本文件路由表以及本机 `sync_manifest.json`。

## 9. 硬件安全边界

未经项目维护者明确授权，严禁在 Klipper 配置或测试脚本中解除 `kinematics: none` 安全保护、绕过 24V 门禁或修改急停/限温保护参数。

## 10. 2026-12-17 重构后既有协作端寻路与防回流规则

为避免并行 PR 或跨会话 AI Agent 因记住旧路径而在仓库中“重建历史目录/旧文件名”，所有协作者必须遵守：

1. **禁止重建旧路径与旧说明文件名**：
   - 严禁重新创建 `2026-12-13_FoldMix_短片/`、`2026-12-13_FoldMix_品牌主视觉/`、`电控案例收集夹/`、`说明.md`、`先读我.md`、`00_先看这里.txt`、`00_进度与试装顺序.txt`、`Fold_Mix_*.html`，或把辅助 `.py` / `.json` / `.png` 散落回 `04_PLA` 与 `07_主机R4.1` 包根目录。
2. **先核对现行路线与热路径**：
   - **未改动的热路径**（可直接基于 `main` / 本分支读写）：`klipper_config_draft/` 根 `.cfg` 与 `toolheads/`、[`integration_bench_test/`](20_Engineering/02_Specs_and_Electronics/klipper_config_draft/integration_bench_test/README.md)、`wax_heater_bench_test/{wax_heater_test_record.md,printer_bench_wax_heater_only.cfg}`、`sprite_pro_bench_test/sprite_pro_bench_test_record.md`、`bed_endstops_bench_test/{bed_endstops_bench_test_record.md,*.cfg,*.ps1}`、`20_Engineering/03_CAD_Models/01..07` 顶层目录（含 `03_主机R4.0改_路线1与免烙铁V3/`）、[`2026-12-03_全项目已采购与现货总台账.md`](20_Engineering/04_Procurement/2026-12-03_全项目已采购与现货总台账.md)。
   - **已改名 / 分层的常见位置**：见 [README.md 寻路表](README.md) 与 [20_Engineering/00_项目导航.md](20_Engineering/00_项目导航.md)。
   - **并行 PR 提示**（如第 8 组蜡头 PR #19/#25 等基于整理前基线的分支）：若后续合入 `main` 时发生路径冲突，请将更新合并到上述现行路径，勿恢复已移出的旧文件名或被 `99_云端文档快捷方式/` 排除的 `.gdoc`。
3. **跨环境查找被归档文件**：
   - 完整归档（`90_Archive/08_过程文件与历史版本归档_20261217/`，含 `12-01..12-14` 历史断点与早期草稿/视频/图集）保存在 Google Drive（因仓库体积与只读区保护不经镜像同步改写 GitHub `90_Archive/`）；
   - 仅访问 GitHub 的协作者可通过 `git log --all --stat -- <文件名>` 或 `git show d1df469:<旧路径>`（`PR #31` 旧路径见 `5cd3fb5`）只读查阅或比对历史文件。

