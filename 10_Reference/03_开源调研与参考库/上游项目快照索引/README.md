# 上游项目资料

> **2026-12-09 仓库重整说明**：原 `external/` 下的上游项目代码快照（9,080 个文件、约 1.96 GB）已从 `main` 分支移除，以减轻日常克隆与协作负担。`sources.csv` 完整保留了各项目的 `upstream_url`、`commit` 与许可证信息；如需查阅当时的完整静态快照，请访问 tag [`pre-reorg-20261209`](https://github.com/CodyNing-desi/foldable-3d-printer/tree/pre-reorg-20261209/external) 或执行 `git checkout pre-reorg-20261209 -- external/`。

本目录保存与折叠、收纳、箱体集成、快拆和相关运动机构直接有关的上游项目索引与元信息。技术路线先读 `../折叠打印机案例研究/算法基础与技术路线.md`，再按机构需要查阅 `sources.csv`。

2026-11-13 仓库转为公开前，未找到明确许可证的 8 个项目快照已移至工作区 `local_reference_only/`，公开仓库只保留其上游链接和元数据。`sources.csv` 的 `public_status` 字段标明各项目是否保留过公开快照。

每个项目在 `sources.csv` 中记录：

- 上游仓库与原快照目录名称；
- 保存的 commit；
- 下载日期；
- 许可证核验状态；
- 与当前方案的参考关系。

## 使用规则

1. 优先阅读各上游仓库中的原始 README、LICENSE 和文档。
2. 修改或再分发前，必须遵守对应许可证；未找到明确许可证不等于进入公共领域。
3. 历史快照不是上游历史的完整镜像，只保存指定 commit 的工作区快照。
4. 课程实机改造仍需重新测量，不能把上游尺寸直接套到 A1、A1 mini 或 Trident。
