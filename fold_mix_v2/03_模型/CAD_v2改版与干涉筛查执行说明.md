# Fold Mix v2.0 CAD 改版与干涉筛查本地执行说明

> 版本：2026-11-27 / v2.0  
> 适用环境：本地 Windows PC（Blender 5.x + Google Drive 桌面版流式挂载盘 `G:\我的云端硬盘\...`）  
> 阻塞说明：当前云端沙箱未安装 Blender / `bpy`（且未开启外网/包安装），无法在沙箱内直接编辑 70.5 MB 的 `.blend` 文件或运行 144 帧网格干涉渲染。本手册提供**一键非破坏性改版脚本**，在本地 Blender 运行后即可自动产出 v2.0 装配副本与 JSON 干涉审计报告。

---

## 1. 源文件与输出路径约定（严禁覆盖原文件）

- **只读源文件**：`G:\我的云端硬盘\模块化3D打印机项目\20_Engineering\03_CAD_Models\Fold Mix.blend`
- **改版脚本**：`G:\我的云端硬盘\模块化3D打印机项目\20_Engineering\03_CAD_Models\fold_mix_v2_cad_update.py`
- **输出 v2.0 副本**：`G:\我的云端硬盘\模块化3D打印机项目\20_Engineering\03_CAD_Models\Fold Mix_v2.0_2026-11-27.blend`
- **干涉筛查报告**：`G:\我的云端硬盘\模块化3D打印机项目\20_Engineering\01_Audit\v2_cad_interference_report.json`

---

## 2. 本地一键执行命令（Windows PowerShell）

在 PowerShell 中直接执行以下命令（若 `blender` 未加入系统 `PATH`，将 `blender` 替换为 `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"`）：

```powershell
$BASE = "G:\我的云端硬盘\模块化3D打印机项目\20_Engineering"

blender --background "$BASE\03_CAD_Models\Fold Mix.blend" `
  --python "$BASE\03_CAD_Models\fold_mix_v2_cad_update.py" -- `
  --output "$BASE\03_CAD_Models\Fold Mix_v2.0_2026-11-27.blend" `
  --report "$BASE\01_Audit\v2_cad_interference_report.json"
```

---

## 3. 脚本自动完成的改版与筛查项

1. **M08 瘦身与 HR10 退场**：自动隐藏名称含 `wick / 烛芯 / 芯孔` 及 `hr10 / hirose / 12芯` 的旧对象，保留纯工程用途的床角排料盒。
2. **新增 `V2_Electronics_Layout` 独立集合**：
   - 右舱 `117 × 299 mm` 双层隔离干区隔板 + 下层 `Manta M8P V2.0 (170 × 102.7 mm) + CB1` + 右侧壁接口引出块；
   - 后底仓 `Mean Well UHP-200-24 (194 × 55 × 26 mm)` + 2 mm 铝散热底板；
   - 换头背板 `XT30(2+2)` 混合快插 + 蜡头 `EBB42 CAN V1.2 (40 × 40 mm)`；
   - 左右 2020 立柱展开硬定位座处 2 枚 `Omron SS-5GL` 串联互锁微动开关；
   - 龙门铰链轴心 `R ≥ 20 mm` 圆弧过渡环（Service Loop）+ L300 导轨侧槽 `Ø6 mm` 4 芯硅胶脐带线；
   - 后侧壁 4 芯 CAN/RS485 备料站扩展通信口。
3. **BVHTree 网格干涉与罩顶净空筛查**：遍历全部新建 v2.0 占位件与现有机箱/热床/导轨/冷头对象，输出重叠三角面列表与罩顶净空估算至 `v2_cad_interference_report.json`。

---

## 4. 运行后人工复核清单（对应 V3 / V4）

1. 打开 `Fold Mix_v2.0_2026-11-27.blend`，切换至合盖动画场景（如场景 `91`），拖动时间轴从第 1 帧至第 144 帧，目视复核：
   - 后底仓 `UHP-200-24` 与前移 196 mm 后的龙门横梁/Y 轴导轨无碰撞；
   - 右舱双层隔板上方停放冷却融合头（厚约 59 mm）后，合盖时顶盖自然落座无顶起；
   - 铰链轴心 4 芯脐带线 Service Loop 在 90° 翻转与前移 196 mm 过程中无夹线。
2. 检查 `v2_cad_interference_report.json` 中的 `interferences` 字段：若有局部坐标微调需求，直接在 Blender 中拖动 `V2_Electronics_Layout` 集合内对应占位件并重新保存即可。
3. 在融合头 Z 轴最高行程位置复测至透明罩顶内壁最小净空，确认 **≥ 2.0 mm**（V3 判据）后，再将 `参数基线与验证计划_v2.md` 中的 CAD 项更新为 `VERIFIED CAD`。
