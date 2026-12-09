# Fold Mix R4.0 GitHub 仓库开源合规与双语 README 检查清单

> 对标课程仓库移交要求（[`开题(1).pdf`](../../../10_Reference/01_课程资料/20261102_智能场景创新设计1_开题(1).pdf) 第 109、131 页）及项目同步规范（[`SYNC_RUNBOOK.md`](../../../40_Releases/01_GitHub_Sync/SYNC_RUNBOOK.md) · [`COLLABORATING.md`](../../../40_Releases/02_Git_Repos/foldable-3d-printer-repo/COLLABORATING.md)）。  
> **目标仓库**：`CodyNing-desi/foldable-3d-printer`（本地克隆 `40_Releases/02_Git_Repos/foldable-3d-printer-repo/`）。

---

## 1. 许可证与归属声明（Submission ⑪ 硬要求）

| 内容类型 | 课程指定开源协议 | 适用范围（本仓库核对） | 状态（☐/待办） |
|---|---|---|---|
| **硬件衍生代码、固件与 Klipper 配置** | **`GPL-3.0`** | `fold_mix_v2/02_Engineering/klipper_config_draft/`、衍生自 Klipper / Voron / FoldaRap / Flatpack 的脚本与结构文件 | [ ] 确认根目录 `LICENSE` 与 `fold_mix_v2/` 内说明一致，保留上游源码来源与 commit |
| **工程文档、图集、照片与视频** | **`CC BY 4.0`** | `Machine Passport`、接线图、装配手册、三连打照片与序列号一镜到底视频 | [ ] 在双语 `README` 与机器护照底部补全 `CC BY 4.0` 版权声明 |
| **上游开源致谢（`external/`）** | 保留原许可证与 commit | Klipper、PositronConfig、FoldaRap、Flatpack、Voron 0.2r1 等 | [ ] 严禁修改受保护的 `external/`、`simulation/`、`teacher_feedback/`、`data/` 目录 |

---

## 2. 双语 `README.md` + `README.zh-CN.md` 同步门禁

课程终评仓库要求同时提供英文 `README.md` 与中文 `README.zh-CN.md`（当前 `foldable-3d-printer-repo/` 根目录仅有中文版 [`README.md`](../../../40_Releases/02_Git_Repos/foldable-3d-printer-repo/README.md)，需在终评冻结后补齐分工）：

- [ ] **新增英文版 `README.md`**（或将当前中文 `README.md` 迁至 `README.zh-CN.md`，根目录 `README.md` 改放标准英文总览并在顶部互链 `README.zh-CN.md`）；
- [ ] **双语内容对等**：英文版必须同步覆盖 Fold Mix R4.0 + 电控盒 v3 架构、三组边界、Machine Passport 直链、复现步骤、CAN UUID/固件配置说明及证据边界（严禁夸大未测项）；
- [ ] **放置 `Machine Passport` 终稿**：在仓库 `deliverables/` 或 `fold_mix_v2/06_方案文档/` 落盘正式版机器护照与 3 连打证据图（视频等 `>= 50 MB` 的二进制文件不入库，改在仓库留可访问链接或登记于 `LARGE_FILES_INDEX.md`）。

---

## 3. 提交前卫生与安全红线复查（推 PR 前逐条跑脚本）

1. [ ] **个人隐私与凭据零泄露**：全量扫描确保无 Wi-Fi 密码、SSH 私钥、`Token`、`C:\Users\<用户名>\...` 本机绝对路径（统一脱敏为 `%USERPROFILE%\...` / `%LOCALAPPDATA%\...`）；
2. [ ] **垃圾文件与大体积文件排除**：确保无 `.gdoc` / `.gsheet` / `.gslides`、无 `desktop.ini`、无 `>= 50 MB` 二进制包（高大渲染图/视频留云盘并在 `LARGE_FILES_INDEX.md` 登记）；
3. [ ] **Git 合规操作**：通过 [`sync_foldmix_to_repo.ps1`](../../../40_Releases/01_GitHub_Sync/sync_foldmix_to_repo.ps1) 同步至独立 `sync/...` 分支 → 开 PR 合入 `main` → **合并不删分支**；
4. [ ] **最终洁癖复核**：另一位同学按公开仓库链接能拉取并找到 `STL + BOM + printer.cfg + 接线图 + 自写 G-code 生成器 + Machine Passport`。
