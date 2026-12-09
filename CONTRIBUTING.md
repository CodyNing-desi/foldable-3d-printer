# 队友协作

本仓库用于 Fold Mix 模块化可折叠 3D 打印机的共同设计、验证与课程交付。

## 从这里开始

1. 先读根目录 [README.md](README.md)，确认当前主线与历史版本的区别。
2. 当前整机与三组模块协作从 [Fold Mix 文件导航](fold_mix_v2/00_项目导航.md) 进入。
3. 修改前拉取最新 `main`，为新任务建立独立分支，完成后提交 PR。
4. 提交信息说明改动内容和验证状态；不要把数字验证、切片或计划写成实物已通过。

## 修改位置

- `fold_mix_v2/`：当前 Fold Mix 工程、CAD、汇报与采购资料；当前改动优先放在这里。
- `ROUND1_DEMO_CAD/`：R1 缩比 CAD 历史交付；修正时保留版本记录。
- `simulation/`、`simulation_v2/` … `simulation_v3_2_1/`：历史仿真档案；不要改写旧结论，新的纠偏写入对应说明。
- `docs/research/`、`docs/planning/`、`docs/drawing/`：研究、规划与手绘任务。
- `data/`、`evidence/`、`teacher_feedback/`：结构化数据、证据与教师反馈。
- `deliverables/`：课程交付文件。
- `external/`：上游项目快照；不要直接写入自己的修改，保留原许可证、来源和 commit。

## 大文件与安全

- 大体积 CAD 使用仓库已有的 Git LFS 规则。
- 超过 GitHub 限制或不适合入库的源件保留在云盘，并在 `fold_mix_v2/LARGE_FILES_INDEX.md` 记录链接。
- 不提交密钥、密码、无关个人资料、Google 在线文档快捷方式或 `desktop.ini`。
- 不删除历史版本来制造“最新”的表象；通过 README 和版本说明标明当前口径。

## PR 检查

- 链接指向仓库中真实存在的文件。
- 新增交付保留来源、版本、单位和验证边界。
- 代码或 CAD 改动运行对应检查，并在 PR 中记录实际结果。
- 合并不删除原任务分支，除非团队另行确认。
