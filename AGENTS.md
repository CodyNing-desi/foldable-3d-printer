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
| 审计报告、参数扫描、干涉 JSON | `20_Engineering/01_Audit/` | 按 `YYYY-MM-DD_主题_audit.*` 命名 |
| 参数基线、电控拓扑、Klipper 配置、BOM、联调与验收记录 | `20_Engineering/02_Specs_and_Electronics/` | 台架配置放 `klipper_config_draft/` 子目录 |
| CAD 模型、STL/3MF、安装说明书 | `20_Engineering/03_CAD_Models/<NN_主题>/` | 每个模型包目录必须附带 `README.md` |
| 采购清单、现货台账、BOM 核对表 | `20_Engineering/04_Procurement/` | 新增采购前必先核对已采购与现货总台账 |
| 正式方案文档、开题报告、机器护照 | `30_Deliverables/01_方案文档/` | 正式定稿与历史稿分开命名 |
| 课堂汇报 PPTX、评审 PDF、演示动画 | `30_Deliverables/02_课堂汇报与演示/` | 建议按 `YYYY-MM-DD_活动名/` 建子目录 |
| 工程渲染图集、装配剖视图 | `30_Deliverables/03_工程图集/` | 保留图号前缀（如 `01_...png`） |
| 外部参考、教师点评、案例研究、上游索引 | `10_Reference/` | 只读参考区；确需追加时必须写明来源与许可证 |
| 被取代的旧版本、历史仿真、早期阶段资料 | `90_Archive/` | 只读归档区；只允许整体迁入，严禁改写历史结论 |

- 单个文件 >= 50 MB 时严禁直接提交到 Git，保留在 Google Drive 并在 [20_Engineering/LARGE_FILES_INDEX.md](20_Engineering/LARGE_FILES_INDEX.md) 登记链接。
- 若新材料找不到明确归属目录，不要随意新建顶层目录或堆在根目录，先在 PR / Issue 中询问维护者。

## 4. 根目录白名单（CI 强制检查）

仓库根目录仅允许存在以下 12 个条目，超出即 CI 报错：

`README.md`、`AGENTS.md`、`CLAUDE.md`、`CONTRIBUTING.md`、`HANDOFF.md`、`.gitignore`、`.gitattributes`、`.github/`、`10_Reference/`、`20_Engineering/`、`30_Deliverables/`、`90_Archive/`

## 5. 命名与目录规范

- 文档命名优先使用 `YYYY-MM-DD_主题_vX.Y.ext` 或明确版本前缀（如 `R4.0_`）。
- 专题子目录使用 `NN_主题` 编号形式，新建目录必须包含 `README.md` 说明用途与版本。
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
