# Fold Mix 标准件来源与接口核查

2026-11-25 原厂件初查，2026-11-26 增补第 8 组融合几何。对应 `BOM_StandardParts.csv` 中的 S01–S06。`VERIFIED` 表示零件尺寸或额定值可追溯到原厂资料。项目选择、装机和实测状态单独记录。价格、交期和未取得样件的装机项记为 `TBD`。

## S01　10 mL 短筒

- 当前试排采用定制短筒。旧 P0 名义直段 60 mm、外径 Ø20 mm、肩径 Ø24 mm、内径 Ø16 mm，旧版名义 50 mm 作为短筒容量记录。融合版推进 40 mm，理论扫量约 8.04 mL，首轮装料和实用容量按密封实测确认。实际可用容积、肩厚、底部余量、推杆行程、密封及额定温压须由样件确认。四联热风预热架和双区夹套的配合尺寸以同一支实测筒为准。 [任务说明](<C:/Users/57657/Desktop/mix/Fold_Mix_Agent_Task_2026-11-25.md>)
- Chemyx 的 10 mL 不锈钢针筒外径 Ø17 mm、内径 Ø12.60 mm、总长 167 mm，超出短筒轮廓。其官网列 280 bar，PDF 列 110 bar，两个值对应版本尚待厂家确认。用途是对照厂家结构和尺寸。 [Chemyx 规格页](https://chemyx.com/resources/knowledge-base/syringe-material-compatibility/chemyx-stainless-steel-syringes-specifications/) · [Chemyx 规格 PDF](https://chemyx.com/downloads/Chemyx-Stainless-Steel-Syringes-Specifications.pdf)
- Hamilton 81620 为 10 mL TLL 玻璃/PTFE 针筒，外径 Ø17.7 mm、内径 Ø14.6 mm、行程 60 mm。原厂条目分别列 13.8 bar 和 10–80 °C，试验条件及实际蜡材适用性待确认。 [Hamilton 81620](https://www.hamiltoncompany.com/syringes/81620)

## S02　两个孔径与防滴

- 同轮制作两支短喷嘴样件，Ø1.20 mm 和 Ø1.35 mm。M6×1 暂用于定制接口试排，螺纹有效长度、端面密封、底帽滞留力和下温区贴合由实物核对。组8 第24页记录 Ø1.35 mm 实验，第25页有试验后孔径建议。 [组8《11.19蜡烛》](<C:/Users/57657/Desktop/mix/11.19蜡烛(1).pdf>)
- Nordson EFD 7018068 为 Ø1.36 mm 的 Luer-Lok 点胶针，露针 12.7 mm。7012198 是同厂针筒出口帽。两者提供实际 Luer-Lok 参照，带塑料的点胶路径温度和材料相容性仍待验证。 [Nordson EFD 点胶针](https://www.nordson.com/en/Products/EFD-Products/General-Purpose-Dispense-Tips) · [Nordson EFD 出口帽](https://www.nordson.com/en/Products/EFD-Products/Optimum-Syringe-Barrel-End-and-Tip-Caps)
- E3D Volcano 黄铜 Ø1.20 mm 是现成对照件，实际螺纹、端面和长度在拿到图纸或样件后再与短筒核对。四联方案的上盖留通气路径，底部另外验证隔滴和抓取。 [E3D Volcano 技术资料](https://e3d-online.com/pages/e3d-classics-support-volcano-nozzles)

## S03　455 mm 定制壳体和候选五金

- 项目外包络为 560 × 455 × 245 mm。旧 440 mm 底梁和 30 mm 下部收纳仓是复核输入。壳体内净尺寸、转角、脚垫、把手/搭扣突起、底仓结构和合盖实测决定加工尺寸。 [任务说明](<C:/Users/57657/Desktop/mix/Fold_Mix_Agent_Task_2026-11-25.md>) · [原始双柱装配记录](<C:/Users/57657/Desktop/mix/课程规划_迁移记录.md:5198>)
- 原柱轴用 Ø10 × 45 mm 做原位尺寸比较。Elesa+Ganter DIN 6325 具有 Ø10 m6、长度45 mm 的规格。轴套间隙、止退和实际支承工况待验配。另列 GN 235-NI-40-45-D-GS（40 × 45，Ø5.3 孔）供壳盖结构对照。 [DIN 6325](https://www.elesa.com/siteassets/PDF/PDF_EN/DIN%206325.pdf) · [GN 235-NI](https://www.elesa.com/siteassets/PDF/PDF_EN/GN%20235-NI.pdf)
- 搭扣南科 E8-10-502-20 图纸 Rev D 约 37 × 95 mm，带 Ø5.2/M5 安装基准和至少 25.4 mm 操作深度。原厂列最大工作载荷 1560 N。提手 GN 425.9-120-NI-B-3-GS 为 180° 折叠、6.4 mm 操作侧通孔安装，目录 l=120 mm、b1=124 mm、m=60 mm。两者均须带原厂结构与壳边、加强背板、手指净空一同评估。 [Southco 安装图](https://media.southco.com/media/static/JDrawing/J-E8-10-502-20.pdf) · [Southco E8 额定表](https://media.southco.com/media/static/Literature/e8.en.pdf) · [Ganter 提手图](https://www.ganternorm.com/en/products/1.2-Operating-by-using-machine-anddevicehandles/Folding-handles/GN-425.9-Folding-Handles-Stainless-Steel?artikelnr=425.9-120-NI-B-3-GS)

## S04　换头滑块和蜡头驱动

- 融合工程采用第 8 组 NEMA17、5→8 联轴器、双 Ø8 导杆、LM8 和滑架几何。原电机可见机身约 42.4 × 42.4 × 50 mm。具体订货型号、铭牌功率、可用推力和导向精度以样件核对。 [第 8 组 Rhino 原件](<../03_CAD/蜡烛挤出头.3dm>)

- X 位用 MGN12H 作为装配基线。滑块 27 × 45.4 mm，总高 13 mm，4-M3×3.5、孔阵20 × 20 mm。额定静力矩 MR/MP/MY 为 38.22/36.26/36.26 N·m。原 MGN9H 相应静力矩 19.60/18.62/18.62 N·m。双滑块备选应结合实际喷嘴悬臂、推力、导轨对齐、固定和有效行程复核。 [HIWIN 目录 G99TE24-2410，第88页](https://www.hiwin.com/wp-content/uploads/HIWIN-Linear-Guideway-Catalog.pdf)
- StepperOnline 17HS08-1004S 是旧版薄型 NEMA17 备选。安装 31 × 31 mm，4-M3、Ø22 止口、Ø5 轴，保持扭矩 0.16 N·m。产品页列厚度 21.5 mm，图纸对应体厚标 20/20.5 mm、±1 mm。CAD 先留足电机最大尺寸、出线和联轴器净空，选样后测挤出工况推力与全行程。 [电机原厂尺寸图](https://www.omc-stepperonline.com/download/17HS08-1004S.pdf) · [电机原厂产品页](https://www.omc-stepperonline.com/nema-17-bipolar-1-8deg-16ncm-22-6oz-in-1a-3-7v-42x42x20mm-4-wires-17hs08-1004s)

## S05　已选 Hirose 12 芯快插

- 保留镀金 `(74)` 配对。头侧面板公针 HR10A-10R-12P(74)，机身线端母座 HR10A-10P-12S(74)。原厂互列配接，规格为 12 芯、2 A，AC100 V/DC140 V、−25 至 85 °C、1000 次，触点无手指防护。工程上按实际加热电流、环境温度、断电互锁、走线和插拔净空校核。两组加热、两组传感和四线电机正好占用 12 个触点，独立接地及备用触点需求另核。现有操作按冷态断电拔插。 [头侧 Hirose 面板座](https://www.hirose.com/en/product/p/CL0110-0404-5-74) · [机身侧 Hirose 线端插头](https://www.hirose.com/en/product/p/CL0110-0402-0-74)

## S06　已有件与占位

- 组7 幻灯片提供 50 W PTC、风扇和旧装配尺寸。实际 PTC、风扇、继电器、超温元件的原厂铭牌及接线还需核查。组8 第31和33页的热区几何提供筒身双温区设计依据。 [组7 演示文件](<C:/Users/57657/Desktop/mix/11.19.pptx>) · [组8《11.19蜡烛》](<C:/Users/57657/Desktop/mix/11.19蜡烛(1).pdf>)
- ESP32-DevKitC V4 和 SHT30-DIS-B 分别是开发板与裸芯片的原厂参照。旧装配里的具体模块、仪表、插头方向、外形和孔位均用实物定。 [Espressif DevKitC V4](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html) · [Sensirion SHT30-DIS-B](https://sensirion.com/jp/products/catalog/SHT30-DIS-B)
- 型材、床台和旧 MGN9 侧轨按既有装配留接口。实际供方、型材截面、热床电压与固件保护、联轴器、活塞密封规格均见 BOM 的未决项。 [旧双柱 Blender 装配](<C:/Users/57657/Desktop/展板/outputs/Fold Mix 采购/Fold Mix 双柱标准件装配.blend>)
