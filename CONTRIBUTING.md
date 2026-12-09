# 协作者指南

本仓库用于 Fold Mix 模块化可折叠 3D 打印机的共同设计、工程留证与课程交付。关于目录路由、命名、硬件安全边界与禁止入库清单，请以 [AGENTS.md](AGENTS.md) 为唯一规范。

## 获取仓库

仓库包含约 1.3 GB 历史对象，建议使用 blobless 模式克隆以加速下载：

```bash
git clone --filter=blob:none https://github.com/CodyNing-desi/foldable-3d-printer.git
```

如仅需拉取当前主线工程（不检出 90_Archive 大体积历史归档），可启用 sparse-checkout。

## 协作流程

1. 开始前先读 [README.md](README.md) 与 [HANDOFF.md](HANDOFF.md)，确认当前主线版本与工程断点。
2. 从最新 `main` 创建独立分支（命名参见 [AGENTS.md](AGENTS.md) 第 8 节），禁止直接推送 `main`。
3. 按 [AGENTS.md](AGENTS.md) 路由表放置文件；若修改 `20_Engineering/`、`30_Deliverables/` 或 `HANDOFF.md`，需在 PR 中写明是否已同步回写 Google Drive 云盘同路径。
4. 提交前确认相关脚本、配置或链接均已自检，并在 PR 模板中如实填写验证级别。
5. 经 CI（`repo-hygiene`）检查通过后使用 merge commit 合并，合并后保留原分支以便追溯。
