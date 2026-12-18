"""Static content, BOM parts, 11 LEGO steps, SVG diagrams, and reference tables for 06S + 21_V2 install manual."""

PARTS = [
    {
        "id": "p_06s", "cat": "核心打印件", "code": "06S", "qty": "1 件（主选）",
        "name": "Sprite Pro 专用一体滑车 06S", "dims": "63.8 × 90.5 × 28.0 mm",
        "mat": "PETG 自打（4壁 35-40%）",
        "notes": "融合原红件 06 背面（MGN12H 沉头 + 同步带塔 + 左限位撞片）与实测 6 孔下挂法兰；比 06B 少前伸 13.5 mm、省 4 颗螺丝。",
        "svg_type": "06s"
    },
    {
        "id": "p_06c", "cat": "核心打印件", "code": "06C", "qty": "1 片（5分钟试配）",
        "name": "裸头 6 孔试配薄片 06C", "dims": "58.0 × 35.5 × 5.0 mm",
        "mat": "PETG 自打（约 4.4 g）",
        "notes": "顶部带三角箭头朝上；5 mm 厚度使 M3×8 最多探出 3.0 mm，贴到喷头背面拧 6 颗螺丝零风险验准孔位。",
        "svg_type": "06c"
    },
    {
        "id": "p_06b", "cat": "核心打印件", "code": "06B", "qty": "1 件（兜底备选）",
        "name": "台阶下挂转接板 06B（兜底）", "dims": "58.0 × 91.5 × 13.5 mm",
        "mat": "PETG 备选（免拆同步带）",
        "notes": "仅在不想拆机上旧红件 06 与同步带时启用；需额外用 4 颗螺丝锁上 06，前伸多 13.5 mm。",
        "svg_type": "06b"
    },
    {
        "id": "p_sprite", "cat": "打印头本体", "code": "SP-PRO", "qty": "1 套（已过台架）",
        "name": "Creality Sprite Pro 裸头（S1）", "dims": "84 × 56 × 83.5 mm · 281 g",
        "mat": "已通过 Stage 0–5 与 202°C 进丝",
        "notes": "背面灰体梯形 4 孔 + 平齐黑电机顶 2 孔；正中带凸起内六角螺丝 (◎)；已延长 5 根线并校准 PID。",
        "svg_type": "sprite"
    },
    {
        "id": "p_m3x8", "cat": "螺丝紧固件", "code": "M3×8", "qty": "4 颗（严禁加长）",
        "name": "M3×8 内六角螺丝（锁上排 4 浅孔）", "dims": "螺纹长 8.0 mm",
        "mat": "项目现货（M3 套装）",
        "notes": "专锁灰体上排 o_TL/o_TR（孔深 4.0 mm，探出 3.2 mm）与电机顶 2 孔（孔深 3.5 mm，探出 2.8 mm）。多 2 mm 会顶穿齿轮或电机线圈！",
        "svg_type": "screw_short"
    },
    {
        "id": "p_m3x16", "cat": "螺丝紧固件", "code": "M3×16", "qty": "2 颗（06B用4颗）",
        "name": "M3×16 内六角螺丝（锁下排 2 深孔）", "dims": "螺纹长 16.0 mm",
        "mat": "项目现货（M3 套装）",
        "notes": "专锁灰体下排 o_BL / o_BR 深孔（孔深 18/20 mm，穿过 5 mm 底膜后旋入 11.0 mm 承重）；走 06B 兜底时还需多备 2 颗锁 06 下排。",
        "svg_type": "screw_long"
    },
    {
        "id": "p_mgn_screws", "cat": "螺丝紧固件", "code": "M3-ORIG", "qty": "4 颗（拆自原06）",
        "name": "原 MGN12H 滑块安装螺丝 + 16_X 压齿夹", "dims": "20×20 mm 孔阵",
        "mat": "主机现有（拆旧 06 时收好）",
        "notes": "先用它们从 06S 正面 4 个深沉头孔锁紧 X 滑块；若原机是 M3×8，每颗头下须垫 2 片 DIN433 小垫（Ø6×0.5）或打印垫圈（OD6.4×H1.2），禁放 Ø7 的 DIN125 平垫。螺钉头会沉入表面下，绝不顶住后面的 Sprite Pro。",
        "svg_type": "mgn_screw"
    },
    {
        "id": "p_tools", "cat": "工具与耗材", "code": "TOOL", "qty": "4 样齐备",
        "name": "内六角扳手 / 绝缘胶带 / 扎带 / 拍照手机", "dims": "2.5 mm 内六角 + PVC 胶带",
        "mat": "工作台已有",
        "notes": "2.5 mm 拧 M3 内六角（若用半圆头则为 2.0 mm）；电工胶带用来包死 TH0 屏蔽网露丝；手机在拆旧 06 前拍同步带走线。",
        "svg_type": "tools"
    },
    {
        "id": "p_21v2", "cat": "核心打印件", "code": "21_V2", "qty": "1 对（左+右）",
        "name": "折叠龙门后支撑托架 21_V2（0 支撑）", "dims": "150 × 26 × 81.5 mm（每侧）",
        "mat": "PETG 自打（4壁 40% Gyroid）",
        "notes": "贴紧 2040 底座后端安装：自带 2040 上侧 T 槽抗剪定位键 + 顶面 2×M5 + 隐藏外侧 2×M5（2层桥接沉孔），0 支撑侧躺直打；与 03_柱顶座保持 2.58 mm 3D 净空。",
        "svg_type": "b21v2"
    },
    {
        "id": "p_21v2_shims", "cat": "核心打印件", "code": "21-SHIM", "qty": "6 片（3档各1对）",
        "name": "21_V2 顶面调高滑垫（99/100/101 mm）", "dims": "1/2/3 凹口 = 99/100/101 mm",
        "mat": "PETG 同盘自打（0 支撑）",
        "notes": "倒扣平滑面朝下同盘打印：1 凹口=99 mm（H=2.0）、2 凹口=100 mm（H=3.0 理论基准）、3 凹口=101 mm（H=4.0），按后倒实机落座间隙选同档 1 对扣入顶面滑槽。",
        "svg_type": "shims"
    },
    {
        "id": "p_m5x10", "cat": "螺丝紧固件", "code": "M5×10", "qty": "8 套（每侧4套）",
        "name": "M5×10 内六角 + 1 mm 平垫 + 20 T 螺母", "dims": "壁厚 4.60 mm → 有效旋入 4.4 mm",
        "mat": "项目现货（M5/2040紧固件）",
        "notes": "专锁 21_V2 顶面 2 孔（2040 顶槽）与外侧隐藏沉孔 2 孔（2040 上侧槽）；每颗 M5×10 下加 1 mm 平垫防压伤 PETG；严禁改用 M5×12 顶伤型材槽底！",
        "svg_type": "m5_bolt"
    },
]

QUICK_TABLE = [
    {"zone": "06S 上半部分正面 4 孔", "target": "X 导轨 MGN12H 滑块 (20×20)", "screw": "原机 4 颗 M3（M3×8 须每颗头下垫 1.0–1.2 mm 垫片）", "depth": "沉头深 4.8 mm / 螺头高 3 mm", "order": "第 1 步先装（从正面拧）", "rule": "沉孔 Ø6.8 深 4.8：M3×8 不垫会顶底虚紧 ~0.65 mm；垫片外径须 ≤6.6 mm；锁后手扳 06S 零晃动"},
    {"zone": "06S 顶部背面 2×2 塔", "target": "X 轴同步带 + 16_X 压齿夹", "screw": "沿用原同步带压块螺丝", "depth": "原位直复装", "order": "第 2 步装同步带", "rule": "压紧不打滑；左端 X=-32.8 撞片要能压响 X-12"},
    {"zone": "电机顶 o_motor_L / R", "target": "黑电机顶部 2 孔（横距 20.5）", "screw": "M3×8 ×2", "depth": "底膜 5.2 mm → 探出 2.8 mm（孔深 3.5）", "order": "第 4 步（从背面拧）", "rule": "严禁换 M3×10！拧贴合即停"},
    {"zone": "灰体上排 o_TL / o_TR", "target": "灰体上排 2 孔（横距 12.5）", "screw": "M3×8 ×2", "depth": "底膜 4.8 mm → 探出 3.2 mm（孔深 4.0）", "order": "第 4 步（从背面拧）", "rule": "严禁换 M3×10！浅孔止于 4 mm"},
    {"zone": "灰体下排 o_BL / o_BR", "target": "灰体下排 2 孔（深 18 / 20 mm）", "screw": "M3×16 ×2", "depth": "底膜 5.0 mm → 探出 11.0 mm（主力承重）", "order": "第 3 步先定位（从背面拧）", "rule": "先拧这 2 颗承重定位，再拧上排 4 颗"},
    {"zone": "正中避让凹坑 (◎)", "target": "Sprite Pro 灰体正中凸起螺丝", "screw": "无需拧螺丝", "depth": "Ø8.0 × 1.5 mm 让位坑", "order": "贴合时自然对位", "rule": "保证背面贴紧 06S 平面不翘边"},
    {"zone": "21_V2 顶法兰 & 侧沉孔（左右各 4 孔）", "target": "2040 底座后段顶槽 & 上侧槽", "screw": "M5×10 + 1 mm 平垫 + 20 T 螺母 ×8", "depth": "壁厚 4.60 mm → 旋入 4.4 mm", "order": "第 9 步先嵌 T 键再交叉锁紧", "rule": "底面 T 槽抗剪键须完整落入上侧槽；禁换 M5×12 顶槽底"},
    {"zone": "21_V2 顶面三档调高滑垫", "target": "托架顶面限位滑槽（左右对称）", "screw": "免螺丝直扣（选定可微胶防丢）", "depth": "1/2/3 凹口 = 99/100/101 mm", "order": "第 9 步先试 2 凹口再微调", "rule": "左右须用同档；过 dy=-127 mm 前须锁前铰 M6 手拧防前倾"},
]

GLOSSARY = [
    {"term": "06S 专用一体滑车 vs 06B 转接板", "plain": "机器原本装的红件 06 是“通用母座”，挂 Sprite Pro 要再加一块 06B 转接板；06S 直接把 06 背面和 Sprite Pro 6 孔融成一整块，少一块板、重心拉近 13.5 mm、少拧 4 颗螺丝。"},
    {"term": "沉头孔底膜厚度（web）", "plain": "螺丝头沉进去后，底下还剩几毫米厚的 PETG 塑料。比如底膜 5.2 mm 时拧 M3×8，多出来的 8 - 5.2 = 2.8 mm 才是真正拧进喷头孔里的深度。"},
    {"term": "浅孔（3.5 / 4.0 mm）防顶穿", "plain": "Sprite Pro 电机顶孔只有 3.5 mm 深、灰体上排孔只有 4.0 mm 深，再往里就是电机线圈和挤出齿轮。如果拿 M3×10 或 M3×12 硬拧，会直接顶坏喷头或把塑料座顶裂。"},
    {"term": "MGN12H 滑块", "plain": "X 轴银色直线导轨上套着的那块黑绿小滑块，正面有 20×20 mm 正方形分布的 4 个 M3 螺孔，整个打印头都靠这 4 颗螺丝挂在导轨上。"},
    {"term": "X_offset = -22.5 mm", "plain": "为了把 84 mm 宽的 Sprite Pro 对称挂在滑车正中（左右不偏沉），黄铜喷嘴会比中心往左偏 22.5 mm。实机手动推左右时要特别看左侧会不会蹭到左 Z 立柱。"},
    {"term": "A1 = 55 mm 与 +9.5 mm 余量", "plain": "你实测红件 06 降到最低极限时离热床 PEI 还有 55 mm；06S 把喷嘴挂在原底边下 64.5 mm，多出 9.5 mm 余量——也就是说喷嘴碰到热床时，Z 滑块离底部限位还远着呢，不会撞底。"},
    {"term": "21_V2 后托架与 T 槽抗剪键", "plain": "龙门后倒 90° 时 3.38 kg 上半部靠后托架稳稳托在 100 mm 高的滑动面（单侧峰值 29.2 N）；底面自带一条凸起抗剪键直接卡死在 2040 上侧槽里，不靠螺丝硬磨抗滑移。"},
    {"term": "99 / 100 / 101 三档滑垫与 dy=-127 mm", "plain": "用 1/2/3 凹口可替换滑垫吸收型材/打印误差，让立柱后倒时刚好平贴；另外龙门往后滑过 dy=-127 mm 重心会越过前铰，记得先锁死前铰 M6 手拧防前倾。"},
]

TROUBLESHOOT = [
    {"title": "1. 06C 试配片对不上 6 孔怎么办？", "fix": "先检查是不是拿反了——06C 顶部那个三角形小尖必须朝上，贴在喷头背面（朝向自己、电机在左灰体在右）。若依然个别孔偏紧，不要拿电钻硬扩，记下哪颗孔偏几毫米发回脚本重导即可。"},
    {"title": "2. 打印出来的树状支撑难拆 / 孔穿不过去？", "fix": "只拆左侧 1.8 mm 限位撞片下方和顶部同步带孔里的少量树状支撑；用 3.2–3.5 mm 钻头或 M3 螺丝手动轻轻旋转清一次孔即可，别把内六角沉头槽捅裂。"},
    {"title": "3. 装上 06S 后忘记先锁 MGN12H 就把喷头拧上去了？", "fix": "必须拆下 Sprite Pro 再重装！因为 Sprite Pro 的黑电机和灰体正好盖住下排两颗 MGN12H 螺丝口，没有“先锁导轨、再挂喷头”根本插不进扳手。"},
    {"title": "4. M3×8 拧不紧或感觉快顶到底了？", "fix": "先拔出螺丝确认拿的真是 8 mm（别混进 10 mm）；再从侧面看孔底有没有残留支撑或打印毛刺，清干净后再轻拧，手感一贴合就停，PETG 靠下排两颗 M3×16 主承重，上排 4 颗无需暴力死拧。"},
    {"title": "5. 挂好后手推 X 轴，喷头撞到 Z 立柱或左限位不响？", "fix": "先看左侧 X=-32.8 撞片能否压中 X-12 限位开关弹片；再左右推到头看 Sprite Pro（左侧黑涡轮扇 +51 mm / 右侧散热片 +33 mm）到 Z 立柱/丝杆的净距，量出安全行程填回总表 A5。"},
    {"title": "6. 万一同步带不好拆或 06S 试装不顺想切回兜底？", "fix": "立刻切用方案 1 兜底：保留机上原红件 06 不动，改打 28.9 g 的 06B_SpritePro_裸头6孔台阶下挂转接板_A1_55mm.stl，正面 4 颗螺丝锁进 06，背面 6 颗锁 Sprite Pro 照样能直接上机。"},
    {"title": "7. 锁完 MGN12H 四颗螺丝 06S 还能晃？", "fix": "PR #27 实测证实：06S 沉孔深 4.80 mm（壁厚 3.85 mm），MGN12H 螺纹盲孔仅 3.50 mm，标准 M3×8 不垫片会先顶到盲孔底留出 ~0.65 mm 虚紧间隙！拆下在每颗 M3×8 头下垫 2 片 DIN433 M3 小垫（Ø6×0.5）或 A1 打印的 06S_MGN12H锁紧垫圈（Ø6.4×1.2）即可锁实（勿用 Ø7 DIN125 平垫，塞不进 Ø6.8 沉孔）。"},
    {"title": "8. 装完 21_V2 后倒落座托空/顶翘，或回抽到底前翘？", "fix": "先查托架底面 T 槽抗剪键是否完整卡入 2040 上侧槽、且与后端面齐平。双侧仍偏低托空换 3 凹口（101 mm），提前顶翘换 1 凹口（99 mm）。龙门后抽过 dy=-127.3 mm 时整机重心会越过前铰，试滑时单手护住立柱并记得锁前铰 M6 手拧。"},
]


def _svg_step1():
    return '''<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="44" y="44" width="1512" height="1012" rx="10" fill="#FFFFFF" stroke="#D4D1C8" stroke-width="2"/>
  <text x="80" y="106" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="30" font-weight="700" fill="#191919">路线对比：为什么主选 06S 一体滑车（留 06B 作兜底）</text>
  <!-- Left Card: 06S -->
  <rect x="80" y="150" width="690" height="500" rx="8" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="3"/>
  <rect x="80" y="150" width="690" height="54" rx="8" fill="#1D4ED8"/>
  <text x="110" y="187" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="24" font-weight="700" fill="#FFFFFF">主选：06S 专用一体滑车（少悬挑 13.5 mm）</text>
  <!-- Side diagram 06S -->
  <rect x="170" y="260" width="44" height="140" fill="#64748B" stroke="#191919" stroke-width="2"/>
  <text x="192" y="245" text-anchor="middle" font-family="Cascadia Mono, monospace" font-size="18" fill="#334155">MGN12H</text>
  <rect x="214" y="240" width="38" height="270" fill="#0EA5E9" stroke="#191919" stroke-width="2"/>
  <rect x="252" y="340" width="150" height="220" rx="6" fill="#334155" stroke="#191919" stroke-width="2"/>
  <polygon points="315,560 339,560 327,590" fill="#D97706" stroke="#191919" stroke-width="2"/>
  <text x="327" y="455" text-anchor="middle" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="22" font-weight="700" fill="#FFFFFF">Sprite Pro</text>
  <text x="327" y="485" text-anchor="middle" font-family="Cascadia Mono, monospace" font-size="16" fill="#CBD5E1">贴死 Z=7.2</text>
  <text x="455" y="295" font-family="Microsoft YaHei UI, sans-serif" font-size="21" font-weight="700" fill="#1E3A8A">1. 省掉整块转接板</text>
  <text x="455" y="335" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#1E293B">• 喷头贴近导轨 13.5 mm</text>
  <text x="455" y="370" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#1E293B">• 仅需 6 颗喷头螺丝</text>
  <text x="455" y="405" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#1E293B">• 保留原同步带塔与撞片</text>
  <text x="455" y="440" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#15803D" font-weight="700">• 代价：拆装 1 次同步带</text>

  <!-- Right Card: 06B -->
  <rect x="830" y="150" width="690" height="500" rx="8" fill="#FFFBEB" stroke="#D97706" stroke-width="2.5" stroke-dasharray="10 6"/>
  <rect x="830" y="150" width="690" height="54" rx="8" fill="#B45309"/>
  <text x="860" y="187" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="24" font-weight="700" fill="#FFFFFF">兜底：原红件 06 + 06B 转接板</text>
  <rect x="895" y="260" width="44" height="140" fill="#64748B" stroke="#191919" stroke-width="2"/>
  <rect x="939" y="240" width="38" height="170" fill="#DC2626" stroke="#191919" stroke-width="2"/>
  <rect x="977" y="240" width="38" height="270" fill="#0891B2" stroke="#191919" stroke-width="2"/>
  <rect x="1015" y="340" width="150" height="220" rx="6" fill="#334155" stroke="#191919" stroke-width="2"/>
  <polygon points="1078,560 1102,560 1090,590" fill="#D97706" stroke="#191919" stroke-width="2"/>
  <line x1="939" y1="600" x2="1015" y2="600" stroke="#B45309" stroke-width="4"/>
  <text x="977" y="628" text-anchor="middle" font-family="Cascadia Mono, monospace" font-size="18" font-weight="700" fill="#B45309">多前伸 +13.5 mm</text>
  <text x="1205" y="295" font-family="Microsoft YaHei UI, sans-serif" font-size="21" font-weight="700" fill="#9A3412">适用时机（B 计划）：</text>
  <text x="1205" y="335" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#451A03">• 实在不想拆 X 同步带</text>
  <text x="1205" y="370" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#451A03">• 或想现场频繁换回蜡头</text>
  <text x="1205" y="405" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#451A03">• 需多用 4 颗螺丝锁 06</text>

  <!-- Bottom screw bar -->
  <rect x="80" y="690" width="1440" height="320" rx="8" fill="#F8FAFC" stroke="#94A3B8" stroke-width="2"/>
  <text x="115" y="742" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="24" font-weight="700" fill="#191919">桌面上先分两堆摆好 M3 螺丝（千万别混在一起！）</text>
  <rect x="115" y="775" width="410" height="200" rx="6" fill="#FEE2E2" stroke="#DC2626" stroke-width="2.5"/>
  <text x="145" y="820" font-family="Cascadia Mono, monospace" font-size="26" font-weight="700" fill="#B91C1C">短螺丝 M3×8 ×4 颗</text>
  <text x="145" y="862" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#7F1D1D">专拧喷头上方 4 个浅孔</text>
  <text x="145" y="900" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#7F1D1D">（灰体上排 4 mm + 电机 3.5 mm）</text>
  <text x="145" y="942" font-family="Microsoft YaHei UI, sans-serif" font-size="19" font-weight="700" fill="#DC2626">★ 用错长螺丝会直接顶坏喷头！</text>

  <rect x="565" y="775" width="440" height="200" rx="6" fill="#ECFDF5" stroke="#15803D" stroke-width="2.5"/>
  <text x="595" y="820" font-family="Cascadia Mono, monospace" font-size="26" font-weight="700" fill="#15803D">长螺丝 M3×16 ×2 颗</text>
  <text x="595" y="862" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#14532D">专拧灰体下排 2 个深孔</text>
  <text x="595" y="900" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#14532D">（孔深 18/20 mm，旋入 11 mm 承重）</text>
  <text x="595" y="942" font-family="Microsoft YaHei UI, sans-serif" font-size="19" font-weight="700" fill="#15803D">★ 走 06B 兜底时需再多拿 2 颗</text>

  <rect x="1045" y="775" width="440" height="200" rx="6" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2.5"/>
  <text x="1075" y="820" font-family="Cascadia Mono, monospace" font-size="26" font-weight="700" fill="#1D4ED8">原机拆下 4 颗 + 胶带</text>
  <text x="1075" y="862" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#1E3A8A">• MGN12H 滑块原配 4 颗 M3</text>
  <text x="1075" y="900" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#1E3A8A">• 2.5 mm 内六角扳手 + 扎带</text>
  <text x="1075" y="942" font-family="Microsoft YaHei UI, sans-serif" font-size="19" font-weight="700" fill="#1D4ED8">• 电工绝缘胶带（包 TH0 屏蔽丝）</text>
</svg>'''


def _svg_step4():
    return '''<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="44" y="44" width="1512" height="1012" rx="10" fill="#FFFFFF" stroke="#D4D1C8" stroke-width="2"/>
  <text x="80" y="102" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="30" font-weight="700" fill="#191919">断电拆旧件：先拍照留底，再拆同步带夹与红件 06</text>
  <!-- X-axis rail kept inside central corridor x=440..1160 -->
  <rect x="440" y="430" width="720" height="80" fill="#CBD5E1" stroke="#475569" stroke-width="3"/>
  <text x="800" y="645" text-anchor="middle" font-family="Cascadia Mono, monospace" font-size="20" fill="#334155">X 轴 MGN12 直线导轨（2020 铝型材）</text>
  <!-- X-12 endstop on left -->
  <rect x="455" y="390" width="60" height="40" rx="4" fill="#1E293B" stroke="#191919" stroke-width="2"/>
  <line x1="515" y1="398" x2="552" y2="380" stroke="#94A3B8" stroke-width="5"/>
  <circle cx="552" cy="380" r="7" fill="#DC2626"/>
  <!-- MGN12H slider -->
  <rect x="690" y="390" width="230" height="160" rx="6" fill="#334155" stroke="#191919" stroke-width="3"/>
  <rect x="690" y="390" width="28" height="160" fill="#15803D"/>
  <rect x="892" y="390" width="28" height="160" fill="#15803D"/>
  <!-- Old red 06 dashed ghost -->
  <rect x="665" y="310" width="280" height="275" rx="8" fill="#FEE2E2" fill-opacity="0.84" stroke="#DC2626" stroke-width="4" stroke-dasharray="12 8"/>
  <text x="805" y="352" text-anchor="middle" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="22" font-weight="700" fill="#B91C1C">旧红件 06（拆下收好）</text>
  <!-- 4 screws -->
  <circle cx="740" cy="424" r="12" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="4"/>
  <circle cx="870" cy="424" r="12" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="4"/>
  <circle cx="740" cy="516" r="12" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="4"/>
  <circle cx="870" cy="516" r="12" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="4"/>
  <!-- Belt -->
  <line x1="440" y1="250" x2="685" y2="250" stroke="#191919" stroke-width="9"/>
  <line x1="925" y1="250" x2="1160" y2="250" stroke="#191919" stroke-width="9"/>
  <rect x="685" y="216" width="240" height="64" rx="6" fill="#FDE68A" stroke="#B45309" stroke-width="3"/>
  <text x="805" y="256" text-anchor="middle" font-family="Microsoft YaHei UI, sans-serif" font-size="19" font-weight="700" fill="#78350F">16_X 压齿夹 &amp; 同步带</text>
  <!-- Bottom tip banner strictly below callouts (y>=840) -->
  <rect x="240" y="840" width="1120" height="170" rx="8" fill="#FEF3C7" stroke="#F59E0B" stroke-width="3"/>
  <text x="276" y="886" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="23" font-weight="700" fill="#92400E">拆前必拍两张照（防装不回同步带）：</text>
  <text x="276" y="932" font-family="Microsoft YaHei UI, sans-serif" font-size="19" fill="#78350F">1. 背面同步带怎么绕过 16_X 压齿夹</text>
  <text x="276" y="972" font-family="Microsoft YaHei UI, sans-serif" font-size="19" fill="#78350F">2. 左端 X-12 限位开关触发片相对高度</text>
  <text x="815" y="932" font-family="Microsoft YaHei UI, sans-serif" font-size="19" font-weight="700" fill="#B45309">• 拆下的 4 颗导轨螺丝立即放进磁吸碗</text>
  <text x="815" y="972" font-family="Microsoft YaHei UI, sans-serif" font-size="19" font-weight="700" fill="#B45309">• 千万别把 MGN12H 滑块推脱出铝轨端头！</text>
</svg>'''


def _svg_step6():
    return '''<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="44" y="44" width="1512" height="1012" rx="10" fill="#FFFFFF" stroke="#D4D1C8" stroke-width="2"/>
  <text x="80" y="102" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="30" font-weight="700" fill="#191919">复装 X 同步带 &amp; 核对左侧 X-12 限位撞片触发</text>
  <!-- Rail kept inside central corridor x=440..1160 -->
  <rect x="440" y="465" width="720" height="72" fill="#CBD5E1" stroke="#475569" stroke-width="3"/>
  <!-- Left X-12 -->
  <rect x="455" y="423" width="66" height="42" rx="4" fill="#1E293B" stroke="#191919" stroke-width="2"/>
  <line x1="521" y1="432" x2="565" y2="412" stroke="#94A3B8" stroke-width="5"/>
  <circle cx="565" cy="412" r="8" fill="#DC2626"/>
  <text x="452" y="580" font-family="Microsoft YaHei UI, sans-serif" font-size="18" font-weight="700" fill="#DC2626">左端 X-12 开关（清脆滴答声）</text>
  <!-- 06S mounted -->
  <rect x="725" y="275" width="280" height="430" rx="8" fill="#E0F2FE" stroke="#0284C7" stroke-width="4"/>
  <!-- Endstop tab on left -->
  <rect x="692" y="405" width="33" height="42" rx="3" fill="#0284C7" stroke="#191919" stroke-width="2"/>
  <!-- Arrow showing push left -->
  <line x1="684" y1="426" x2="594" y2="426" stroke="#E96A26" stroke-width="5" stroke-dasharray="9 5"/>
  <polygon points="594,415 572,426 594,437" fill="#E96A26"/>
  <!-- Belt tower -->
  <rect x="765" y="205" width="200" height="70" rx="6" fill="#BAE6FD" stroke="#0369A1" stroke-width="3"/>
  <line x1="440" y1="240" x2="765" y2="240" stroke="#191919" stroke-width="9"/>
  <line x1="965" y1="240" x2="1160" y2="240" stroke="#191919" stroke-width="9"/>
  <circle cx="810" cy="226" r="8" fill="#191919"/>
  <circle cx="920" cy="226" r="8" fill="#191919"/>
  <circle cx="810" cy="254" r="8" fill="#191919"/>
  <circle cx="920" cy="254" r="8" fill="#191919"/>
  <!-- MGN12H screws recessed -->
  <circle cx="815" cy="365" r="13" fill="#FFFFFF" stroke="#475569" stroke-width="4"/>
  <circle cx="915" cy="365" r="13" fill="#FFFFFF" stroke="#475569" stroke-width="4"/>
  <circle cx="815" cy="465" r="13" fill="#FFFFFF" stroke="#475569" stroke-width="4"/>
  <circle cx="915" cy="465" r="13" fill="#FFFFFF" stroke="#475569" stroke-width="4"/>
  <!-- Clean 6 empty hole hints at bottom of 06S -->
  <circle cx="815" cy="575" r="9" fill="#FFFFFF" stroke="#0369A1" stroke-width="2.5" stroke-dasharray="4 3"/>
  <circle cx="915" cy="575" r="9" fill="#FFFFFF" stroke="#0369A1" stroke-width="2.5" stroke-dasharray="4 3"/>
  <circle cx="835" cy="608" r="9" fill="#FFFFFF" stroke="#0369A1" stroke-width="2.5" stroke-dasharray="4 3"/>
  <circle cx="895" cy="608" r="9" fill="#FFFFFF" stroke="#0369A1" stroke-width="2.5" stroke-dasharray="4 3"/>
  <circle cx="830" cy="660" r="10" fill="#FFFFFF" stroke="#15803D" stroke-width="2.5" stroke-dasharray="4 3"/>
  <circle cx="900" cy="660" r="10" fill="#FFFFFF" stroke="#15803D" stroke-width="2.5" stroke-dasharray="4 3"/>
  <!-- Bottom banner strictly below callouts -->
  <rect x="240" y="845" width="1120" height="150" rx="8" fill="#EFF6FF" stroke="#0284C7" stroke-width="2.5"/>
  <text x="800" y="902" text-anchor="middle" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="22" font-weight="700" fill="#0369A1">下端 6 个喷头沉头孔此时先空着（留待第 3 册挂喷头）</text>
  <text x="800" y="948" text-anchor="middle" font-family="Microsoft YaHei UI, sans-serif" font-size="19" fill="#1E3A8A">先手推全行程确认顺滑不卡皮带，再慢推到最左听见 X-12 微动开关清脆「咔哒」响声</text>
</svg>'''


def _svg_step8():
    return '''<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="44" y="44" width="1512" height="1012" rx="10" fill="#FFFFFF" stroke="#D4D1C8" stroke-width="2"/>
  <text x="80" y="102" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="30" font-weight="700" fill="#191919">侧视装配顺序：先拧下 2 颗 M3×16 承重，再轻拧上 4 颗 M3×8</text>
  <!-- Rail + MGN12H -->
  <rect x="545" y="290" width="90" height="170" fill="#94A3B8" stroke="#334155" stroke-width="3"/>
  <rect x="465" y="250" width="80" height="230" fill="#475569" stroke="#191919" stroke-width="3"/>
  <text x="505" y="226" text-anchor="middle" font-family="Cascadia Mono, monospace" font-size="20" fill="#334155">MGN12H</text>
  <!-- 06S monolithic -->
  <rect x="390" y="185" width="75" height="620" rx="4" fill="#38BDF8" stroke="#0369A1" stroke-width="3"/>
  <rect x="465" y="185" width="140" height="64" fill="#0284C7" stroke="#0369A1" stroke-width="2"/>
  <text x="535" y="165" text-anchor="middle" font-family="Microsoft YaHei UI, sans-serif" font-size="18" font-weight="700" fill="#0369A1">顶部同步带塔</text>
  <!-- Sprite Pro in front -->
  <rect x="120" y="340" width="270" height="430" rx="8" fill="#334155" stroke="#191919" stroke-width="3"/>
  <rect x="220" y="340" width="170" height="430" fill="#64748B" stroke="#191919" stroke-width="2"/>
  <polygon points="255,770 300,770 277,825" fill="#D97706" stroke="#191919" stroke-width="2.5"/>
  <text x="255" y="555" text-anchor="middle" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="26" font-weight="700" fill="#FFFFFF">Sprite Pro</text>
  <!-- Center hex bump + clean non-overlapping pill -->
  <circle cx="390" cy="600" r="11" fill="#E96A26" stroke="#FFFFFF" stroke-width="3"/>
  <polyline points="390,612 435,875 462,875" fill="none" stroke="#E96A26" stroke-width="3"/>
  <rect x="462" y="845" width="335" height="58" rx="6" fill="#FFF7ED" stroke="#E96A26" stroke-width="2.5"/>
  <text x="480" y="881" font-family="Microsoft YaHei UI, sans-serif" font-size="18" font-weight="700" fill="#9A3412">(◎) 避让凹坑 · 贴平不翘边</text>
  <!-- Allen wrench arrows entering from open rear below MGN12H -->
  <path d="M 620 555 L 430 555" stroke="#DC2626" stroke-width="10"/>
  <polygon points="430,543 407,555 430,567" fill="#DC2626"/>
  <circle cx="652" cy="555" r="18" fill="#DC2626"/>
  <text x="652" y="561" text-anchor="middle" fill="#FFFFFF" font-family="Cascadia Mono, monospace" font-size="19" font-weight="700">2</text>
  <text x="652" y="596" text-anchor="middle" font-family="Cascadia Mono, monospace" font-size="15" font-weight="700" fill="#B91C1C">M3×8</text>
  <path d="M 620 715 L 430 715" stroke="#15803D" stroke-width="12"/>
  <polygon points="430,703 407,715 430,727" fill="#15803D"/>
  <circle cx="652" cy="715" r="18" fill="#15803D"/>
  <text x="652" y="721" text-anchor="middle" fill="#FFFFFF" font-family="Cascadia Mono, monospace" font-size="19" font-weight="700">1</text>
  <text x="652" y="756" text-anchor="middle" font-family="Cascadia Mono, monospace" font-size="15" font-weight="700" fill="#15803D">M3×16</text>
  <!-- Callout text cards on right -->
  <rect x="735" y="245" width="775" height="240" rx="8" fill="#ECFDF5" stroke="#15803D" stroke-width="3"/>
  <text x="770" y="302" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="24" font-weight="700" fill="#15803D">① 第 1 顺位（先拧）：下排 2 颗 M3×16</text>
  <text x="770" y="350" font-family="Microsoft YaHei UI, sans-serif" font-size="19.5" fill="#14532D">• 扳手从 MGN12H 下方敞开区伸入拧 o_BL / o_BR</text>
  <text x="770" y="392" font-family="Microsoft YaHei UI, sans-serif" font-size="19.5" fill="#14532D">• 旋入深 11 mm（孔深 18/20 mm），先把整头托稳</text>
  <text x="770" y="434" font-family="Microsoft YaHei UI, sans-serif" font-size="19.5" fill="#14532D">• 注意正面灰体居中凸起 (◎) 自然落进避让凹坑</text>

  <rect x="735" y="525" width="775" height="255" rx="8" fill="#FEF2F2" stroke="#DC2626" stroke-width="3"/>
  <text x="770" y="582" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="24" font-weight="700" fill="#B91C1C">② 第 2 顺位（后拧）：上排 4 颗 M3×8</text>
  <text x="770" y="630" font-family="Microsoft YaHei UI, sans-serif" font-size="19.5" fill="#7F1D1D">• 灰体上排 o_TL / o_TR（探出 3.2 mm，孔深 4.0）</text>
  <text x="770" y="672" font-family="Microsoft YaHei UI, sans-serif" font-size="19.5" fill="#7F1D1D">• 电机顶 o_motor_L / R（探出 2.8 mm，孔深 3.5）</text>
  <text x="770" y="716" font-family="Microsoft YaHei UI, sans-serif" font-size="19.5" font-weight="700" fill="#DC2626">• 只能轻拧到螺钉头贴合沉头底，严禁加长或蛮力！</text>
</svg>'''


def _svg_step9():
    return '''<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="44" y="44" width="1512" height="1012" rx="10" fill="#FFFFFF" stroke="#D4D1C8" stroke-width="2"/>
  <text x="80" y="102" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="30" font-weight="700" fill="#191919">理线绝缘 &amp; 断电手推 X / Y / Z 极限避让检查</text>
  <!-- Gantry kept strictly inside central corridor x=445..1155, y=155..790 -->
  <rect x="455" y="165" width="45" height="600" fill="#CBD5E1" stroke="#475569" stroke-width="3"/>
  <rect x="1040" y="165" width="45" height="600" fill="#CBD5E1" stroke="#475569" stroke-width="3"/>
  <!-- Red Z bumper stoppers -->
  <rect x="462" y="715" width="31" height="22" rx="4" fill="#DC2626"/>
  <rect x="1047" y="715" width="31" height="22" rx="4" fill="#DC2626"/>
  <!-- X rail -->
  <rect x="500" y="310" width="540" height="45" fill="#94A3B8" stroke="#334155" stroke-width="2"/>
  <!-- Carriage + Sprite Pro -->
  <rect x="715" y="285" width="100" height="145" fill="#0284C7" stroke="#191919" stroke-width="2"/>
  <rect x="660" y="345" width="210" height="175" rx="6" fill="#334155" stroke="#191919" stroke-width="3"/>
  <polygon points="712,520 738,520 725,555" fill="#D97706" stroke="#191919" stroke-width="2"/>
  <!-- PEI bed -->
  <rect x="550" y="557" width="440" height="22" fill="#78716C" stroke="#191919" stroke-width="2.5"/>
  <text x="770" y="618" text-anchor="middle" font-family="Microsoft YaHei UI, sans-serif" font-size="18" font-weight="700" fill="#44403C">PEI 钢板（喷嘴触床时，Z 滑块离底红胶粒还剩 ~14.5 mm）</text>
  <!-- Cable arc staying inside x<=1155 -->
  <path d="M 870 385 Q 1005 320 1125 510 Q 1152 620 1095 705" fill="none" stroke="#191919" stroke-width="9" stroke-linecap="round"/>
  <!-- Red insulation tape band on cable -->
  <rect x="996" y="343" width="28" height="20" rx="3" transform="rotate(18 1010 353)" fill="#DC2626" stroke="#7F1D1D" stroke-width="2"/>
  <circle cx="1115" cy="675" r="34" fill="none" stroke="#E96A26" stroke-width="4" stroke-dasharray="8 6"/>
  <!-- Side-by-side bottom cards strictly below callouts (y>=840) -->
  <rect x="80" y="840" width="560" height="170" rx="8" fill="#FEF2F2" stroke="#DC2626" stroke-width="3"/>
  <text x="112" y="886" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="22" font-weight="700" fill="#B91C1C">必做绝缘：TH0 露丝缠死</text>
  <text x="112" y="932" font-family="Microsoft YaHei UI, sans-serif" font-size="18" fill="#7F1D1D">TH0 黑色线套管出口露出的银色屏蔽丝，</text>
  <text x="112" y="970" font-family="Microsoft YaHei UI, sans-serif" font-size="18" font-weight="700" fill="#DC2626">必须拿电工绝缘胶带缠死，防碰铝型材或主板。</text>

  <rect x="675" y="840" width="845" height="170" rx="8" fill="#ECFDF5" stroke="#15803D" stroke-width="2.5"/>
  <text x="708" y="886" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="22" font-weight="700" fill="#15803D">断电手推三轴确认（不撞即安全）</text>
  <text x="708" y="932" font-family="Microsoft YaHei UI, sans-serif" font-size="18" fill="#14532D">① X 左右推到极限，确认 84 mm 喷头不撞两侧 Z 立柱；</text>
  <text x="708" y="970" font-family="Microsoft YaHei UI, sans-serif" font-size="18" fill="#14532D">② Y 前后拉动不撞、喷嘴轻触 PEI 仍留 ~14.5 mm、铰链圆弧 ≥35 mm。</text>
</svg>'''


def _svg_step10():
    return '''<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="44" y="44" width="1512" height="1012" rx="10" fill="#FFFFFF" stroke="#D4D1C8" stroke-width="2"/>
  <text x="80" y="102" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="30" font-weight="700" fill="#191919">整机首次上电联调前 5 项冷测清单（全部 0 通电）</text>
  <!-- 4 left boxes with generous internal padding -->
  <rect x="80" y="150" width="700" height="165" rx="8" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2.5"/>
  <text x="115" y="198" font-family="Cascadia Mono, monospace" font-size="23" font-weight="700" fill="#1D4ED8">1. A5：Z 丝杆 1 圈 + X/Y 安全行程</text>
  <text x="115" y="242" font-family="Microsoft YaHei UI, sans-serif" font-size="18" fill="#1E293B">Z 联轴器贴胶带手拧整 1 圈，看横梁是否升降 8.0 mm；</text>
  <text x="115" y="276" font-family="Microsoft YaHei UI, sans-serif" font-size="18" fill="#1E293B">量装上 06S + Sprite Pro 后的 X、Y 实际安全行程（留 3 mm 余量）。</text>

  <rect x="80" y="345" width="700" height="165" rx="8" fill="#ECFDF5" stroke="#15803D" stroke-width="2.5"/>
  <text x="115" y="393" font-family="Cascadia Mono, monospace" font-size="23" font-weight="700" fill="#15803D">2. A2：双 Z 上限位触发高度</text>
  <text x="115" y="437" font-family="Microsoft YaHei UI, sans-serif" font-size="18" fill="#14532D">同时摇高 X 横梁到左右 Z-12L/R 都响，量喷嘴尖到 PEI 高度</text>
  <text x="115" y="471" font-family="Microsoft YaHei UI, sans-serif" font-size="18" fill="#14532D">（记下来填进 printer_r4_draft.cfg 的 position_endstop）。</text>

  <rect x="80" y="540" width="700" height="165" rx="8" fill="#FEF3C7" stroke="#D97706" stroke-width="2.5"/>
  <text x="115" y="588" font-family="Cascadia Mono, monospace" font-size="23" font-weight="700" fill="#B45309">3. E5：热床铝板绝缘 + 加热电阻 R</text>
  <text x="115" y="632" font-family="Microsoft YaHei UI, sans-serif" font-size="18" fill="#78350F">蜂鸣档点铝板螺孔 ↔ 热床 NTC 须 OL 不响；测粗线冷阻 R，</text>
  <text x="115" y="666" font-family="Microsoft YaHei UI, sans-serif" font-size="18" fill="#78350F">若 R &lt; 4.61 Ω（&gt;125 W）须在配置里下调 max_power。</text>

  <rect x="80" y="735" width="700" height="165" rx="8" fill="#F3E8FF" stroke="#7E22CE" stroke-width="2.5"/>
  <text x="115" y="783" font-family="Cascadia Mono, monospace" font-size="23" font-weight="700" fill="#6B21A8">4. 4 路限位开关 + 驱动轴位复核</text>
  <text x="115" y="827" font-family="Microsoft YaHei UI, sans-serif" font-size="18" fill="#3B0764">接好 PF4(X)/PF3(Y)/PF2(ZL)/PF1(ZR)，Motor1~4 拔 4×3 UART 帽，</text>
  <text x="115" y="861" font-family="Microsoft YaHei UI, sans-serif" font-size="18" fill="#3B0764">34 mm M04 固定接 Motor2(Y)，其余 3 台 23 mm 接 X / Z / Z1。</text>

  <!-- Right summary card -->
  <rect x="830" y="150" width="690" height="750" rx="8" fill="#F8FAFC" stroke="#191919" stroke-width="3"/>
  <text x="870" y="210" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="26" font-weight="700" fill="#191919">然后就能直接开整机联调！</text>
  <text x="870" y="268" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#334155">Sprite Pro 头本身已全部台架 PASS：</text>
  <text x="870" y="312" font-family="Cascadia Mono, monospace" font-size="20" fill="#15803D" font-weight="700">✓ 200°C PID: 21.264 / 1.201 / 94.093</text>
  <text x="870" y="352" font-family="Cascadia Mono, monospace" font-size="20" fill="#15803D" font-weight="700">✓ 挤出方向: dir_pin: PG12 (已实测吃丝)</text>
  <text x="870" y="392" font-family="Cascadia Mono, monospace" font-size="20" fill="#15803D" font-weight="700">✓ FAN2 / FAN3 / Motor5(D7) 全正常</text>
  <line x1="870" y1="435" x2="1480" y2="435" stroke="#CBD5E1" stroke-width="2"/>
  <text x="870" y="485" font-family="Bahnschrift, Microsoft YaHei UI, sans-serif" font-size="22" font-weight="700" fill="#E96A26">联调顺序（先把上面 4 项测数发我）：</text>
  <text x="870" y="535" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#191919">① BENCH_ENDSTOPS 逐颗按压触发核验</text>
  <text x="870" y="578" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#191919">② 部署 printer_r4_draft + sprite_pro 配置</text>
  <text x="870" y="621" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#191919">③ FORCE_MOVE 10 mm 单轴微动核对转向</text>
  <text x="870" y="664" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#191919">④ 首次 G28 回零 + 热床 PID</text>
  <text x="870" y="707" font-family="Microsoft YaHei UI, sans-serif" font-size="20" fill="#191919">⑤ 首层 Z 偏置校准 &amp; PLA 方片试打</text>
  <rect x="870" y="760" width="610" height="100" rx="6" fill="#FFFBEB" stroke="#F59E0B" stroke-width="2"/>
  <text x="895" y="802" font-family="Microsoft YaHei UI, sans-serif" font-size="18" font-weight="700" fill="#92400E">兜底提醒：若中途发现 06S 有任何适配问题，</text>
  <text x="895" y="834" font-family="Microsoft YaHei UI, sans-serif" font-size="18" fill="#78350F">直接换回原红件 06 + 06B 转接板，软件配置无需大改。</text>
</svg>'''


SVG_STEPS = {
    "step_01": _svg_step1(),
    "step_04": _svg_step4(),
    "step_06": _svg_step6(),
    "step_08": _svg_step8(),
    "step_09": _svg_step9(),
    "step_10": _svg_step10(),
}

STEPS = [
    {
        "id": "step_01", "num": 1, "booklet": "第 1 册｜打印前备料与 5 分钟试配",
        "title": "确认主选 06S 一体滑车路线，桌面上分两堆摆齐 M3 螺丝",
        "part_ids": ["p_06s", "p_m3x8", "p_m3x16", "p_tools"],
        "visual_type": "svg", "svg_key": "step_01",
        "callouts": [],
        "actions": [
            "决定路线：主推用一体母座 06S（喷头贴近导轨 13.5 mm、刚性更好）；如果实在不想拆同步带，切用 06B 兜底即可。",
            "从 M3 螺丝盒里提前挑出 4 颗 M3×8（短）和 2 颗 M3×16（长），拿小纸杯或磁吸碗分开装，绝对不要和桌上的 M3×10/12 混在一起。",
            "准备好 2.5 mm 内六角扳手、电工绝缘胶带和手机（待会拆旧件前要拍照）。",
        ],
        "warning": "Sprite Pro 电机顶两个孔只有 3.5 mm 深、灰体上排只有 4.0 mm 深！把 M3×10 以上长螺丝混进去硬拧，会直接顶坏电机线圈或挤出齿轮！",
    },
    {
        "id": "step_02", "num": 2, "booklet": "第 1 册｜打印前备料与 5 分钟试配",
        "title": "先花 5 分钟打印 06C 六孔试配薄片，零风险验准喷头孔位",
        "part_ids": ["p_06c", "p_sprite", "p_m3x8", "p_m3x16"],
        "visual_type": "cad", "cad_key": "cad_06c_gauge",
        "callouts": [],
        "actions": [
            "在 Bambu Studio 打开 06C_SpritePro_裸头6孔试配薄片_5min.stl（约 4.4 g PETG，5 分钟打完），平放直接切（无需支撑）。",
            "把 06C 拿在手里，确认顶部三角形小尖朝上，贴到 Sprite Pro 裸头背面（电机在左、灰体在右）。",
            "先用 2 颗 M3×16 试拧左下两个深孔（o_BL / o_BR），再用 4 颗 M3×8 试拧上面 4 个浅孔，确认 6 颗全部顺畅入扣、且中央大圆孔刚好套过凸起内六角螺丝 (◎)。",
        ],
        "warning": "06C 故意做成了 5.0 mm 厚，这样 M3×8 拧到底最多也只探出 3.0 mm（低于 3.5 mm 最小孔深），试配绝对不会顶伤喷头；千万别拿 06C 当正式件装机。",
    },
    {
        "id": "step_03", "num": 3, "booklet": "第 1 册｜打印前备料与 5 分钟试配",
        "title": "Bambu A1 切片打印 06S 一体滑车，拆支撑并逐孔清通",
        "part_ids": ["p_06s", "p_tools"],
        "visual_type": "cad", "cad_key": "cad_06s_print",
        "callouts": [],
        "actions": [
            "把 06S_SpritePro_专用一体滑车_A1_55mm.stl 拖进 Bambu Studio，保持默认平放（Z=0 贴床，约 30–35 g PETG）。",
            "切片参数推荐：4 层墙、35–40% Gyroid（螺旋体）填充、开启「仅在需要时自动树状支撑」（只托住左侧 1.8 mm 限位撞片和顶部同步带穿孔，其余全无悬垂）。",
            "打完冷却取下，撕掉左侧小撞片下方和同步带塔孔里的树状支撑；拿一颗 M3 螺丝把全部 10 个孔手拧过一遍，清掉孔内拉丝。",
        ],
        "warning": "不要用 PLA 打印 06S！打印头附近和机箱有热源，PLA 容易软化蠕变导致喷嘴掉高；请使用 PETG（或 ABS/ASA）。",
    },
    {
        "id": "step_04", "num": 4, "booklet": "第 2 册｜拆旧换新：先锁 06S 到 X 轴滑块与同步带",
        "title": "全机断电拍照留底，拆下旧红件 06、同步带夹与 4 颗导轨螺丝",
        "part_ids": ["p_mgn_screws", "p_tools"],
        "visual_type": "svg", "svg_key": "step_04",
        "callouts": [
            {"u": 57.5, "v": 22.8, "side": "right", "n": 1, "label": "先拍同步带与 16_X 压齿夹", "dim": "记清皮带进出与绕法"},
            {"u": 54.4, "v": 46.9, "side": "right", "n": 2, "label": "拧下 MGN12H 正面 4 颗螺丝", "dim": "20×20 mm · 收进磁吸碗"},
            {"u": 32.5, "v": 35.5, "side": "left", "n": 3, "label": "确认左侧 X-12 限位位置", "dim": "勿掰弯金属弹片"},
        ],
        "actions": [
            "确认打印机已拔掉 220V 市电插头（全机 0 电）；用手机从正面、背面、上方给旧红件 06 和 X 同步带走线各拍一张照。",
            "先松开 16_X 压齿夹螺丝退下同步带；再拿内六角扳手拆掉旧 06 正面的 4 颗 MGN12H 固定螺丝，取下旧红件 06。",
            "把拆下来的 4 颗 M3 螺丝和 16_X 压齿夹收好；注意不要把黑色 MGN12H 滑块从银色直线导轨上推脱出来（滚珠会散）。",
        ],
        "warning": "如果滑块不小心滑出导轨一点，立刻用手指托住推回！千万不要把滑块整个撸出导轨端头，一旦掉珠很难复原。",
    },
    {
        "id": "step_05", "num": 5, "booklet": "第 2 册｜拆旧换新：先锁 06S 到 X 轴滑块与同步带",
        "title": "【绝对先做！】把 06S 贴上滑块，从正面锁紧 4 颗 MGN12H 螺丝",
        "part_ids": ["p_06s", "p_mgn_screws", "p_tools"],
        "visual_type": "cad", "cad_key": "cad_06s_front",
        "callouts": [],
        "actions": [
            "把 06S 对准导轨上的 MGN12H 滑块（同步带塔朝上、左侧小撞片朝左、大块光滑平面朝前），严丝合缝贴紧。",
            "从 06S 正面把刚才拆下的 4 颗原机 M3 螺丝穿进 20×20 mm 的 4 个深沉头孔，对角交替拧紧到滑块上。每颗螺丝先在头下垫片再穿入：2 片 DIN433 M3 小垫（Ø6×0.5）叠放，或 A1 打印的 06S_MGN12H锁紧垫圈（Ø6.4×1.2）；常见 DIN125 平垫外径 7 mm 放不进 Ø6.8 沉孔。",
            "拿手指在 06S 正面摸一遍那 4 个螺孔确认沉平无凸出，再双手捏住 06S 上下左右轻扳：必须零晃动；若螺丝已拧不动而 06S 仍晃，即为顶底虚紧，必须加垫。",
        ],
        "warning": "这一步必须在挂 Sprite Pro 之前完成！每颗 M3×8 必须加垫（Ø6.8 沉孔配不垫的 M3×8 会顶死 MGN12H 3.5 mm 盲孔底留 ~0.65 mm 虚紧）；禁放 Ø7 的 DIN125 平垫。",
    },
    {
        "id": "step_06", "num": 6, "booklet": "第 2 册｜拆旧换新：先锁 06S 到 X 轴滑块与同步带",
        "title": "复装 X 同步带并适度拉紧，手推核对左侧 X-12 限位撞片触发",
        "part_ids": ["p_06s", "p_mgn_screws", "p_tools"],
        "visual_type": "svg", "svg_key": "step_06",
        "callouts": [
            {"u": 60.3, "v": 21.8, "side": "right", "n": 1, "label": "顶部 2×2 同步带塔", "dim": "对照照片复装 16_X 压齿夹"},
            {"u": 43.3, "v": 38.7, "side": "left", "n": 2, "label": "左侧 X=-32.8 限位撞片", "dim": "慢推压响 X-12 弹片"},
            {"u": 58.0, "v": 58.0, "side": "right", "n": 3, "label": "下方 6 孔暂空着", "dim": "留待第 3 册从背面拧喷头"},
        ],
        "actions": [
            "对照 STEP 04 拍的照片，把 X 同步带两端挂回 06S 顶部的同步带塔并锁紧 16_X 压齿夹（皮带手指轻弹有低沉琴弦弹性即可，别拽太死增加电机负载）。",
            "手推 06S 在 X 轴全程左右来回滑两遍，确认顺滑无卡阻、皮带不蹭铝型材。",
            "缓慢把 06S 往最左边推，亲耳听见左侧限位开关 X-12 发出清脆的“咔哒”触发声（如果撞片没碰上弹片，及时停手检查）。",
        ],
        "warning": "往左推测试限位时手速一定要慢，确认撞片压的是弹片滚轮或长臂而不是硬撞微动开关塑料外壳。",
    },
    {
        "id": "step_07", "num": 7, "booklet": "第 3 册｜挂上 Sprite Pro 裸头（严控浅孔入深！）",
        "title": "看清 06S 背面敞开区 6 孔分区，逐孔对号认准 M3×8 与 M3×16",
        "part_ids": ["p_06s", "p_m3x8", "p_m3x16"],
        "visual_type": "cad", "cad_key": "cad_06s_rear",
        "callouts": [],
        "actions": [
            "绕到打印机背面（或侧后方俯视 X 导轨下面）：在 MGN12H 滑块下方 13.4 mm 处，能清楚看到一排敞开的 6 个圆沉头孔和两道竖直加强筋。",
            "认准分区（背面视角：原灰体在右侧、黑电机在左侧）：最上面和中间偏上共 4 个浅孔全部用【M3×8】；最下面两个靠近底边的深孔全部用【M3×16】。",
            "先在桌上把 2 颗 M3×16 和 4 颗 M3×8 摆到对应位置，确认手边没有多余的 M3×10/12 混入。",
        ],
        "warning": "再次确认：上方 4 孔（o_TL、o_TR、o_motor_R、o_motor_L）只能拧 M3×8！背面沉头底膜厚度为 4.8 / 5.2 mm，拧 M3×8 刚好旋入 3.2 / 2.8 mm。",
    },
    {
        "id": "step_08", "num": 8, "booklet": "第 3 册｜挂上 Sprite Pro 裸头（严控浅孔入深！）",
        "title": "正面对准 (◎) 凹坑挂上喷头，先拧下 2 颗 M3×16 再轻拧上 4 颗 M3×8",
        "part_ids": ["p_sprite", "p_m3x8", "p_m3x16", "p_tools"],
        "visual_type": "svg", "svg_key": "step_08",
        "callouts": [],
        "actions": [
            "左手托住 Sprite Pro 裸头贴到 06S 正面，确认灰体正中那颗内六角螺丝头 (◎) 顺滑落进正面凹坑里，整块金属背面贴平不翘边。",
            "右手拿 2.5 mm 内六角扳手从 06S 背面敞开区伸入，先把下排两颗 M3×16 拧进 o_BL 和 o_BR（先带 4–5 圈定位，再交替拧紧承重）。",
            "下排托稳后，依次把 4 颗 M3×8 拧进上面 4 个浅孔（若个别微槽孔对位略偏，可轻晃一下喷头对孔再拧；手感一拧到贴合即停，别使死劲）。",
        ],
        "warning": "M3×8 拧入灰体上排只有 3.2 mm 有效螺纹，感觉拧到头就马上停手！主要拉拔承重靠下排那两颗旋入 11 mm 深的 M3×16。",
    },
    {
        "id": "step_09", "num": 9, "booklet": "第 4 册｜21_V2 后托架、理线绝缘与冷态收口",
        "title": "安装 21_V2 左右折叠后支撑托架与三档滑垫，验证后倒落座",
        "part_ids": ["p_21v2", "p_21v2_shims", "p_m5x10", "p_tools"],
        "visual_type": "cad", "cad_key": "cad_21v2_bracket",
        "callouts": [],
        "actions": [
            "区分左右件（斜坡朝后、短垂直立面朝前、内侧底边带 T 槽抗剪键；注意外侧 M5 沉孔内壁有 2 层工艺桥接薄膜，先用 M5 螺丝轻顶清通）；在每侧 2040 底座后段预放入 4 颗 20 船型 T 螺母（顶槽 2 颗 + 外侧上槽 2 颗）。",
            "把托架内侧的 T 槽抗剪键卡入 2040 上侧槽，将托架后端与 2040 底座后端面齐平对齐（前端与展开态 03_柱顶座保留 2.58 mm 净空），用 4 套【M5×10 + 1 mm 平垫】先带 3 圈再交叉锁紧；另一侧对称同装。",
            "先取一对【2 凹口（100 mm 理论基准）】滑垫扣入左右顶面滑槽；在 0 电状态下松开前铰 M6 手拧，缓慢将龙门后倒 90° 落座，若双侧均平稳贴合即可，托空留缝换【3 凹口 / 101 mm】，提前顶翘换【1 凹口 / 99 mm】。",
            "试着把后倒的龙门沿滑轨向后收拢到极限并确认不卡阻、不擦碰托架与线束；立回展开位后务必拧紧前铰 M6 手拧锁定螺丝。",
        ],
        "warning": "每颗 M5×10 都必须加 1 mm 平垫且严禁改用 M5×12（会顶伤 2040 槽底）；龙门后抽过 dy=-127 mm 后重心越过前铰链，试滑时单手扶稳立柱，展开后立即锁死前铰 M6 手拧。",
    },
    {
        "id": "step_10", "num": 10, "booklet": "第 4 册｜21_V2 后托架、理线绝缘与冷态收口",
        "title": "包死 TH0 屏蔽网露丝，理好铰链圆弧线并手推 X/Y/Z 极限避让",
        "part_ids": ["p_sprite", "p_tools"],
        "visual_type": "svg", "svg_key": "step_09",
        "callouts": [
            {"u": 63.1, "v": 32.1, "side": "right", "n": 1, "label": "TH0 露丝拿绝缘胶带包死", "dim": "防碰铝型材或主板短路"},
            {"u": 69.7, "v": 61.4, "side": "right", "n": 2, "label": "铰链处留 ≥35 mm 大圆弧", "dim": "折叠 90° 不拉扯任何电线"},
            {"u": 45.3, "v": 50.5, "side": "left", "n": 3, "label": "喷嘴触床仍留 ~14.5 mm", "dim": "84 mm 机身左右不撞 Z 立柱"},
        ],
        "actions": [
            "拿起延长线里的黑皮 TH0 线，把热缩管口露出的银色屏蔽丝拿电工绝缘胶带紧紧缠绕包死，避免机器震动时擦碰铝型材。",
            "沿 X 横梁上方扎两根松紧适中的扎带把 5 根延长线引向右侧立柱，在立柱底部折叠铰链处留出直径 ≥35 mm 的圆弧（伞绳走线）。",
            "在 0 电状态下：① 缓慢把 X 推到最左和最右，确认 84 mm 宽的 Sprite Pro 不撞左右 Z 立柱；② 手拧双 Z 丝杆把喷嘴降到刚轻触 PEI 钢板，确认此时 Z 滑块离立柱底部红色防撞胶粒还有 ~14.5 mm 安全距离；③ 前后拉动 Y 轴热床和试折一次龙门确认线束不绷紧。",
        ],
        "warning": "因为喷嘴相对滑车中心偏左 22.5 mm、但整个机身居中对称，往最左和最右推 X 时都要实测确认电机和涡轮扇绝不顶撞 Z 立柱或丝杆座！",
    },
    {
        "id": "step_11", "num": 11, "booklet": "第 4 册｜21_V2 后托架、理线绝缘与冷态收口",
        "title": "收尾确认：整机首次通电联调前 5 项冷测收齐 & 06B 兜底备查",
        "part_ids": ["p_06s", "p_06b", "p_tools"],
        "visual_type": "svg", "svg_key": "step_10",
        "callouts": [],
        "actions": [
            "利用装好喷头的机会，一次把总表剩余的 3 组主机数补齐：手拧 Z 丝杆整 1 圈量升降是否 8.0 mm（A5）；量装头后 X/Y 实测安全行程（A5）；摇到顶触发双 Z 上限位量喷嘴到 PEI 距离（A2）。",
            "万用表冷测热床（E5）：蜂鸣档点铝板螺孔 ↔ 热床 NTC 两线必须不响（OL）；测热床粗加热线冷阻 R（若 R < 4.61 Ω 即超过 125 W，发我下调配置 max_power）。",
            "接好 4 路限位开关（PF4/PF3/PF2/PF1）并核对 Motor1~4 已拔 4×3 UART 帽、留 VM+VBB 帽与驱动轴位标签（34 mm 在 Motor2/Y），把测数发给我即可开始整机通电联调。A2/A5/E5 与限位、热床统一在《联测前最后组件测试教程》录入并导出唯一 .json，本说明书存档页这三项可留空。",
        ],
        "warning": "切记：在 4 路限位和单轴 FORCE_MOVE 方向全部核对通过前，严禁在 Mainsail 里直接点 G28 全部归零！",
    },
]
