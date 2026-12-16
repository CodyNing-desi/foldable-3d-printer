"""Self-contained 1600x1100 LEGO-style SVG diagrams for Fold Mix endstop XH2.54 wiring manual."""

SVG_STEPS = {
    "svg_step01_prep": """<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="40" y="34" width="1520" height="76" rx="6" fill="#191919"/>
  <text x="800" y="82" text-anchor="middle" fill="#FFFFFF" font-size="30" font-weight="700">四路微动开关从「裸线尾」到「接上主板」4 步路线图</text>

  <rect x="50" y="138" width="352" height="310" rx="8" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="3.5"/>
  <circle cx="92" cy="184" r="22" fill="#1D4ED8"/><text x="92" y="192" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">1</text>
  <text x="128" y="192" fill="#1D4ED8" font-size="23" font-weight="700">测通断 + 贴标签</text>
  <text x="76" y="246" fill="#191919" font-size="19">• 蜂鸣档碰两根裸线尾</text>
  <text x="76" y="286" fill="#191919" font-size="19">• 按滚轮：响 ↔ 不响切换</text>
  <text x="76" y="326" fill="#15803D" font-size="19" font-weight="700">• C+NC 或 C+NO 都合格</text>
  <text x="76" y="366" fill="#191919" font-size="19">• 4 根线分别贴 X/Y/ZL/ZR</text>
  <text x="76" y="416" fill="#5C5C5C" font-size="17">本步完成（约 2 分钟）</text>

  <rect x="432" y="138" width="352" height="310" rx="8" fill="#FFFFFF" stroke="#E96A26" stroke-width="3.5"/>
  <circle cx="474" cy="184" r="22" fill="#E96A26"/><text x="474" y="192" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">2</text>
  <text x="510" y="192" fill="#E96A26" font-size="23" font-weight="700">裸线做 XH2.54 头</text>
  <text x="458" y="246" fill="#191919" font-size="19">• 优先用 3P 胶壳（最防呆）</text>
  <text x="458" y="286" fill="#191919" font-size="19">• 有带线成品：直接对接热缩</text>
  <text x="458" y="326" fill="#191919" font-size="19">• 散装空壳：压簧片「咔哒」装</text>
  <text x="458" y="366" fill="#DC2626" font-size="19" font-weight="700">• 只装左 1 + 中 2，最右留空</text>
  <text x="458" y="416" fill="#5C5C5C" font-size="17">步骤 02 ~ 05</text>

  <rect x="814" y="138" width="352" height="310" rx="8" fill="#FFFFFF" stroke="#0F766E" stroke-width="3.5"/>
  <circle cx="856" cy="184" r="22" fill="#0F766E"/><text x="856" y="192" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">3</text>
  <text x="892" y="192" fill="#0F766E" font-size="23" font-weight="700">装 12XYZ_V2 走线</text>
  <text x="840" y="246" fill="#191919" font-size="19">• M2×16 锁开关，M5×10 锁型材</text>
  <text x="840" y="286" fill="#191919" font-size="19">• Z 柱铰链处留 25 cm 折叠余量</text>
  <text x="840" y="326" fill="#191919" font-size="19">• 屏蔽层金属网包死绝不外露</text>
  <text x="840" y="366" fill="#191919" font-size="19">• 扎带穿过打印座侧槽理顺</text>
  <text x="840" y="416" fill="#5C5C5C" font-size="17">步骤 06</text>

  <rect x="1196" y="138" width="354" height="310" rx="8" fill="#FFFFFF" stroke="#15803D" stroke-width="3.5"/>
  <circle cx="1238" cy="184" r="22" fill="#15803D"/><text x="1238" y="192" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">4</text>
  <text x="1274" y="192" fill="#15803D" font-size="23" font-weight="700">插 M1~M4-STOP</text>
  <text x="1222" y="246" fill="#191919" font-size="19">• M1→X / M2→Y / M3→ZL / M4→ZR</text>
  <text x="1222" y="286" fill="#DC2626" font-size="19" font-weight="700">• 凸筋朝下，最右 +5V 永远空</text>
  <text x="1222" y="326" fill="#191919" font-size="19">• 零运动包手捏验证 4 路触发</text>
  <text x="1222" y="366" fill="#15803D" font-size="19" font-weight="700">• 全部通过前严禁按 G28！</text>
  <text x="1222" y="416" fill="#5C5C5C" font-size="17">步骤 07 ~ 08</text>

  <rect x="50" y="482" width="760" height="572" rx="8" fill="#FFFFFF" stroke="#191919" stroke-width="3"/>
  <text x="430" y="532" text-anchor="middle" fill="#191919" font-size="24" font-weight="700">SS-5GL2 焊脚快速复核（不用返工重焊！）</text>
  <rect x="110" y="578" width="330" height="140" rx="8" fill="#1E293B" stroke="#0F172A" stroke-width="4"/>
  <text x="275" y="640" text-anchor="middle" fill="#F8FAFC" font-size="24" font-weight="700">SS-5GL2</text>
  <text x="275" y="678" text-anchor="middle" fill="#94A3B8" font-size="18">欧姆龙滚轮微动开关</text>
  <line x1="140" y1="578" x2="430" y2="546" stroke="#94A3B8" stroke-width="7"/>
  <circle cx="436" cy="546" r="16" fill="#E96A26" stroke="#191919" stroke-width="3"/>
  <rect x="148" y="718" width="22" height="72" fill="#F59E0B" stroke="#191919" stroke-width="2"/>
  <rect x="264" y="718" width="22" height="72" fill="#94A3B8" stroke="#191919" stroke-width="2"/>
  <rect x="380" y="718" width="22" height="72" fill="#15803D" stroke="#191919" stroke-width="2"/>
  <text x="159" y="822" text-anchor="middle" fill="#B45309" font-size="22" font-weight="700">C (COM)</text>
  <text x="275" y="822" text-anchor="middle" fill="#475569" font-size="22" font-weight="700">NO</text>
  <text x="391" y="822" text-anchor="middle" fill="#15803D" font-size="22" font-weight="700">NC</text>
  <rect x="492" y="576" width="286" height="252" rx="6" fill="#ECFDF5" stroke="#15803D" stroke-width="2.5"/>
  <text x="635" y="618" text-anchor="middle" fill="#166534" font-size="21" font-weight="700">万用表蜂鸣档判断</text>
  <text x="514" y="662" fill="#191919" font-size="18.5">✓ 焊了 C + NC（最佳）</text>
  <text x="530" y="692" fill="#5C5C5C" font-size="17">平时响，按下不响</text>
  <text x="514" y="736" fill="#191919" font-size="18.5">✓ 焊了 C + NO（也能用）</text>
  <text x="530" y="766" fill="#5C5C5C" font-size="17">平时不响，按下响</text>
  <text x="514" y="808" fill="#DC2626" font-size="18.5" font-weight="700">❌ 焊了 NO + NC：永远不响！</text>
  <rect x="86" y="866" width="690" height="154" rx="6" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2"/>
  <text x="114" y="908" fill="#1E40AF" font-size="21" font-weight="700">为什么焊完的两根线「完全不分正负极」？</text>
  <text x="114" y="948" fill="#191919" font-size="19">微动开关内部只是一个纯机械金属弹片（像电灯开关），没有正负二极管。</text>
  <text x="114" y="984" fill="#191919" font-size="19">只要有一根在 C 脚，另两根线尾对调插在 SIG 和 GND 上效果 100% 相同！</text>

  <rect x="846" y="482" width="704" height="572" rx="8" fill="#FEF2F2" stroke="#DC2626" stroke-width="4"/>
  <text x="886" y="540" fill="#B91C1C" font-size="27" font-weight="700">开工前必看的 4 条保板红线（绝不妥协）</text>
  <rect x="884" y="576" width="628" height="98" rx="6" fill="#FFFFFF" stroke="#FCA5A5" stroke-width="2"/>
  <text x="908" y="616" fill="#B91C1C" font-size="22" font-weight="700">① 必须彻底断电操作</text>
  <text x="908" y="654" fill="#191919" font-size="19">拔掉 220V 插头，等电源绿灯和 M8P 主板所有 LED 全灭再动针脚。</text>

  <rect x="884" y="694" width="628" height="98" rx="6" fill="#FFFFFF" stroke="#FCA5A5" stroke-width="2"/>
  <text x="908" y="734" fill="#B91C1C" font-size="22" font-weight="700">② 最右边 +5V 针脚永远不能碰</text>
  <text x="908" y="772" fill="#191919" font-size="19">限位只用最左 SIG + 中间 GND；错接 GND+5V 一按开关即短路烧板！</text>

  <rect x="884" y="812" width="628" height="98" rx="6" fill="#FFFFFF" stroke="#FCA5A5" stroke-width="2"/>
  <text x="908" y="852" fill="#B91C1C" font-size="22" font-weight="700">③ 严禁裸铜丝直接缠绕主板排针</text>
  <text x="908" y="890" fill="#191919" font-size="19">一碰就晃到隔壁 +5V 针；既然备用 XH2.54 管够，一律做好胶壳再插。</text>

  <rect x="884" y="930" width="628" height="98" rx="6" fill="#FFFFFF" stroke="#FCA5A5" stroke-width="2"/>
  <text x="908" y="970" fill="#B91C1C" font-size="22" font-weight="700">④ 4 路按压验证通过前，禁止点 G28 回零</text>
  <text x="908" y="1008" fill="#191919" font-size="19">接错轴或虚接直接 G28 会撞坏滑块与导轨，必须先手捏过零运动测试。</text>
</svg>""",

    "svg_step02_choose": """<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="40" y="34" width="1520" height="76" rx="6" fill="#191919"/>
  <text x="800" y="82" text-anchor="middle" fill="#FFFFFF" font-size="30" font-weight="700">先看手里备用的 XH2.54 是哪一种 → 选 3P 优先、对号走方案 A 或 B</text>

  <rect x="52" y="140" width="1496" height="390" rx="8" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="3.5"/>
  <text x="90" y="190" fill="#1D4ED8" font-size="26" font-weight="700">第一选择：胶壳孔数选 3P 还是 2P？（强烈优先挑 3P 胶壳！）</text>

  <rect x="90" y="218" width="690" height="284" rx="8" fill="#ECFDF5" stroke="#15803D" stroke-width="3"/>
  <text x="120" y="260" fill="#15803D" font-size="24" font-weight="700">★ 首推：XH2.54 3P 胶壳（3 孔只装左 2 孔）</text>
  <rect x="130" y="294" width="230" height="116" rx="6" fill="#FFFFFF" stroke="#191919" stroke-width="3"/>
  <rect x="150" y="324" width="44" height="54" rx="3" fill="#15803D"/>
  <text x="172" y="358" text-anchor="middle" fill="#FFF" font-size="17" font-weight="700">SIG</text>
  <rect x="223" y="324" width="44" height="54" rx="3" fill="#191919"/>
  <text x="245" y="358" text-anchor="middle" fill="#FFF" font-size="17" font-weight="700">GND</text>
  <rect x="296" y="324" width="44" height="54" rx="3" fill="#F3F4F6" stroke="#DC2626" stroke-width="2.5" stroke-dasharray="5 3"/>
  <text x="318" y="358" text-anchor="middle" fill="#DC2626" font-size="16" font-weight="700">空</text>
  <text x="392" y="326" fill="#191919" font-size="20" font-weight="700">物理满槽防呆，绝对插不偏！</text>
  <text x="392" y="366" fill="#191919" font-size="19">• 刚好塞满主板 3 针黑座</text>
  <text x="392" y="402" fill="#191919" font-size="19">• 防呆凸筋卡死方向，插不反</text>
  <text x="392" y="438" fill="#15803D" font-size="19" font-weight="700">• 右边第 3 孔留空，永不碰 +5V</text>
  <text x="130" y="468" fill="#166534" font-size="18.5">手里只要有 3P 胶壳或 3P 成品线，无脑选它！</text>

  <rect x="820" y="218" width="690" height="284" rx="8" fill="#FFFBEB" stroke="#F59E0B" stroke-width="3"/>
  <text x="850" y="260" fill="#B45309" font-size="24" font-weight="700">备选：只有 XH2.54 2P 胶壳（也能用，须靠左对齐）</text>
  <rect x="860" y="294" width="158" height="116" rx="6" fill="#FFFFFF" stroke="#191919" stroke-width="3"/>
  <rect x="880" y="324" width="44" height="54" rx="3" fill="#15803D"/>
  <text x="902" y="358" text-anchor="middle" fill="#FFF" font-size="17" font-weight="700">SIG</text>
  <rect x="953" y="324" width="44" height="54" rx="3" fill="#191919"/>
  <text x="975" y="358" text-anchor="middle" fill="#FFF" font-size="17" font-weight="700">GND</text>
  <circle cx="1058" cy="352" r="18" fill="#FEE2E2" stroke="#DC2626" stroke-width="3"/>
  <text x="1058" y="358" text-anchor="middle" fill="#DC2626" font-size="14" font-weight="700">+5V</text>
  <text x="1058" y="398" text-anchor="middle" fill="#DC2626" font-size="15" font-weight="700">露空!</text>
  <text x="1108" y="326" fill="#191919" font-size="20" font-weight="700">插板时死盯最左两针</text>
  <text x="1108" y="366" fill="#191919" font-size="19">• 2P 胶壳比 3P 黑座窄一格</text>
  <text x="1108" y="402" fill="#B45309" font-size="19" font-weight="700">• 务必紧贴黑座左内壁插到底</text>
  <text x="1108" y="438" fill="#DC2626" font-size="19" font-weight="700">• 确认右侧 +5V 针光秃秃露在外面</text>
  <text x="860" y="468" fill="#92400E" font-size="18.5">提示：2P 壳两侧凸筋可能顶到 3P 座中间，必要时削平单侧细筋再靠左插。</text>

  <rect x="52" y="564" width="724" height="490" rx="8" fill="#FFFFFF" stroke="#E96A26" stroke-width="4"/>
  <rect x="52" y="564" width="724" height="68" rx="6" fill="#E96A26"/>
  <text x="414" y="608" text-anchor="middle" fill="#FFFFFF" font-size="26" font-weight="700">方案 A：手里是「带短线的 XH2.54 成品线」→ 看 STEP 03</text>
  <rect x="110" y="668" width="130" height="72" rx="6" fill="#F8FAFC" stroke="#191919" stroke-width="3"/>
  <text x="175" y="712" text-anchor="middle" fill="#191919" font-size="20" font-weight="700">XH2.54</text>
  <line x1="240" y1="688" x2="410" y2="688" stroke="#15803D" stroke-width="8"/>
  <line x1="240" y1="718" x2="410" y2="718" stroke="#191919" stroke-width="8"/>
  <rect x="408" y="672" width="84" height="62" rx="6" fill="#FEF3C7" stroke="#E96A26" stroke-width="3"/>
  <text x="450" y="710" text-anchor="middle" fill="#9A3412" font-size="18" font-weight="700">热缩对接</text>
  <line x1="492" y1="688" x2="680" y2="688" stroke="#1D4ED8" stroke-width="8"/>
  <line x1="492" y1="718" x2="680" y2="718" stroke="#64748B" stroke-width="8"/>
  <text x="90" y="800" fill="#15803D" font-size="23" font-weight="700">最省事！不用压线钳，1 分钟搞定 1 根</text>
  <text x="90" y="850" fill="#191919" font-size="20">1. 如果是 3 根线的成品头，先把最右 +5V 那根线抽出来（或封死）。</text>
  <text x="90" y="896" fill="#191919" font-size="20">2. 把成品线剩下的 2 根，跟开关裸线尾「错位 15 mm」焊牢。</text>
  <text x="90" y="942" fill="#191919" font-size="20">3. 套上热缩管烤紧，直接跳到 STEP 06 装机插板！</text>
  <text x="90" y="1008" fill="#E96A26" font-size="20" font-weight="700">→ 跳过 STEP 04，直接按「下一步」看 STEP 03</text>

  <rect x="824" y="564" width="724" height="490" rx="8" fill="#FFFFFF" stroke="#191919" stroke-width="4"/>
  <rect x="824" y="564" width="724" height="68" rx="6" fill="#191919"/>
  <text x="1186" y="608" text-anchor="middle" fill="#FFFFFF" font-size="26" font-weight="700">方案 B：手里是「散装空胶壳 + 金属簧片」→ 看 STEP 04~05</text>
  <rect x="890" y="668" width="126" height="72" rx="6" fill="#F8FAFC" stroke="#191919" stroke-width="3"/>
  <text x="953" y="712" text-anchor="middle" fill="#191919" font-size="19" font-weight="700">空 3P 壳</text>
  <text x="1055" y="714" text-anchor="middle" fill="#E96A26" font-size="32" font-weight="700">+</text>
  <rect x="1095" y="684" width="160" height="40" rx="4" fill="#CBD5E1" stroke="#334155" stroke-width="3"/>
  <text x="1175" y="711" text-anchor="middle" fill="#0F172A" font-size="18" font-weight="700">银色金属簧片</text>
  <text x="1296" y="714" text-anchor="middle" fill="#15803D" font-size="32" font-weight="700">→</text>
  <rect x="1334" y="676" width="150" height="56" rx="6" fill="#ECFDF5" stroke="#15803D" stroke-width="3"/>
  <text x="1409" y="712" text-anchor="middle" fill="#15803D" font-size="19" font-weight="700">零接头直出</text>
  <text x="862" y="800" fill="#1D4ED8" font-size="23" font-weight="700">最整洁！无中间焊点，直接压上插头</text>
  <text x="862" y="850" fill="#191919" font-size="20">1. 裸线剥皮 2.5–3 mm，前爪压铜丝、后爪抱绝缘外皮。</text>
  <text x="862" y="896" fill="#191919" font-size="20">2. 没专用压线钳时，可用尖嘴钳卷紧 + 前爪点米粒大锡加固。</text>
  <text x="862" y="942" fill="#191919" font-size="20">3. 先拿空壳上板干试方向，再把簧片「咔哒」推进左 1 和中 2 孔。</text>
  <text x="862" y="1008" fill="#191919" font-size="20" font-weight="700">→ 跳过 STEP 03，直接看 STEP 04 与 STEP 05</text>
</svg>""",

    "svg_step03_splice": """<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="40" y="34" width="1520" height="76" rx="6" fill="#E96A26"/>
  <text x="800" y="82" text-anchor="middle" fill="#FFFFFF" font-size="30" font-weight="700">方案 A（最省事）：带线 XH2.54 成品线与开关裸线对接 3 步法</text>

  <rect x="52" y="140" width="1496" height="276" rx="8" fill="#FFFFFF" stroke="#DC2626" stroke-width="3.5"/>
  <circle cx="96" cy="186" r="22" fill="#DC2626"/><text x="96" y="194" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">1</text>
  <text x="134" y="194" fill="#B91C1C" font-size="25" font-weight="700">如果成品线是 3 根线的 3P 头：先退掉最右边 +5V 那根多余线！</text>
  <rect x="110" y="232" width="210" height="156" rx="8" fill="#F8FAFC" stroke="#191919" stroke-width="3"/>
  <text x="215" y="256" text-anchor="middle" fill="#475569" font-size="16" font-weight="700">有 3 个小方窗的面朝上</text>
  <rect x="134" y="294" width="38" height="44" fill="#15803D" stroke="#191919" stroke-width="2"/>
  <rect x="196" y="294" width="38" height="44" fill="#191919" stroke="#191919" stroke-width="2"/>
  <rect x="258" y="294" width="38" height="44" fill="#FEE2E2" stroke="#DC2626" stroke-width="2.5"/>
  <text x="153" y="370" text-anchor="middle" fill="#15803D" font-size="16" font-weight="700">左 SIG</text>
  <text x="215" y="370" text-anchor="middle" fill="#191919" font-size="16" font-weight="700">中 GND</text>
  <text x="277" y="370" text-anchor="middle" fill="#DC2626" font-size="16" font-weight="700">右 +5V</text>
  <line x1="277" y1="264" x2="277" y2="294" stroke="#E96A26" stroke-width="5"/>
  <polygon points="277,302 269,288 285,288" fill="#E96A26"/>
  <text x="380" y="266" fill="#191919" font-size="21" font-weight="700">退针神技（5 秒抽出多余的第 3 根线，永绝隐患）：</text>
  <text x="380" y="308" fill="#191919" font-size="19.5">• 用尖镊子或牙签，轻轻挑起第 3 孔小方窗里露出的「白色塑料小卡舌」（只需撬起 1 mm，别撬断）。</text>
  <text x="380" y="346" fill="#191919" font-size="19.5">• 同时往后轻拽第 3 根线，金属片会丝滑抽出，留下干净空洞！</text>
  <text x="380" y="384" fill="#5C5C5C" font-size="19">• 实在不想退针？把第 3 根线在离胶壳 15 mm 处剪断，套热缩管烤死封头（确保无裸铜丝），严禁接进开关！</text>

  <rect x="52" y="446" width="1496" height="314" rx="8" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="3.5"/>
  <circle cx="96" cy="492" r="22" fill="#1D4ED8"/><text x="96" y="500" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">2</text>
  <text x="134" y="500" fill="#1D4ED8" font-size="25" font-weight="700">「先套热缩管 + 错位 15 mm 对接」—— 焊完绝对不会相碰短路！</text>

  <rect x="96" y="534" width="1408" height="196" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>
  <rect x="130" y="576" width="120" height="106" rx="6" fill="#FFFFFF" stroke="#191919" stroke-width="3"/>
  <text x="190" y="624" text-anchor="middle" fill="#191919" font-size="18" font-weight="700">XH2.54</text>
  <text x="190" y="654" text-anchor="middle" fill="#15803D" font-size="16" font-weight="700">左 SIG + 中 GND</text>

  <!-- Wire 1 staggered left -->
  <line x1="250" y1="600" x2="510" y2="600" stroke="#15803D" stroke-width="10"/>
  <rect x="510" y="586" width="110" height="28" rx="4" fill="#F59E0B" stroke="#78350F" stroke-width="2.5"/>
  <text x="565" y="606" text-anchor="middle" fill="#FFF" font-size="15" font-weight="700">焊点 1</text>
  <line x1="620" y1="600" x2="1280" y2="600" stroke="#1D4ED8" stroke-width="10"/>
  <rect x="700" y="582" width="150" height="36" rx="6" fill="#191919" fill-opacity="0.85"/>
  <text x="775" y="606" text-anchor="middle" fill="#FACC15" font-size="15" font-weight="700">← 先预套热缩管</text>

  <!-- Wire 2 staggered right by 15mm -->
  <line x1="250" y1="664" x2="880" y2="664" stroke="#191919" stroke-width="10"/>
  <rect x="880" y="650" width="110" height="28" rx="4" fill="#F59E0B" stroke="#78350F" stroke-width="2.5"/>
  <text x="935" y="670" text-anchor="middle" fill="#FFF" font-size="15" font-weight="700">焊点 2</text>
  <line x1="990" y1="664" x2="1280" y2="664" stroke="#64748B" stroke-width="10"/>
  <rect x="1050" y="646" width="150" height="36" rx="6" fill="#191919" fill-opacity="0.85"/>
  <text x="1125" y="670" text-anchor="middle" fill="#FACC15" font-size="15" font-weight="700">← 先预套热缩管</text>

  <!-- Stagger dimension arrow -->
  <line x1="565" y1="556" x2="935" y2="556" stroke="#DC2626" stroke-width="3" stroke-dasharray="6 4"/>
  <text x="750" y="550" text-anchor="middle" fill="#DC2626" font-size="18" font-weight="700">两个焊点错开约 15 mm（天然防短路！）</text>

  <rect x="1280" y="576" width="180" height="106" rx="6" fill="#1E293B" stroke="#0F172A" stroke-width="3"/>
  <text x="1370" y="624" text-anchor="middle" fill="#FFF" font-size="18" font-weight="700">去往微动开关</text>
  <text x="1370" y="654" text-anchor="middle" fill="#94A3B8" font-size="15">两线不分正负</text>

  <rect x="52" y="790" width="1496" height="264" rx="8" fill="#ECFDF5" stroke="#15803D" stroke-width="3.5"/>
  <circle cx="96" cy="836" r="22" fill="#15803D"/><text x="96" y="844" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">3</text>
  <text x="134" y="844" fill="#166534" font-size="25" font-weight="700">焊牢、烤热缩管、最后再复测一遍通断</text>
  <text x="110" y="900" fill="#191919" font-size="21">1. 铜丝交叉拧成麻花，烙铁吃锡焊牢，剪平尖刺毛刺（防止刺穿热缩管）。</text>
  <text x="110" y="946" fill="#191919" font-size="21">2. 把预套的热缩管拉到焊点正中，用热风枪或打火机外焰快速扫匀收紧（最外层还可再套一根粗热缩管防拉脱）。</text>
  <text x="110" y="992" fill="#15803D" font-size="21" font-weight="700">3. 拿万用表表笔点插头金属窗，按一下滚轮确认通/断正常 → 成品线大功告成，直接跳去 STEP 06！</text>
</svg>""",

    "svg_step04_crimp": """<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="40" y="34" width="1520" height="76" rx="6" fill="#191919"/>
  <text x="800" y="82" text-anchor="middle" fill="#FFFFFF" font-size="30" font-weight="700">方案 B（散装压接）：XH2.54 银色金属簧片放大解剖 &amp; 压接手法</text>

  <rect x="52" y="138" width="1496" height="440" rx="8" fill="#FFFFFF" stroke="#191919" stroke-width="3"/>
  <text x="90" y="186" fill="#191919" font-size="25" font-weight="700">把这颗 8 mm 小金属片放大 20 倍看清 4 个部位（千万别压错区！）</text>

  <!-- Metal terminal zoomed anatomy -->
  <rect x="130" y="280" width="320" height="130" rx="6" fill="#CBD5E1" stroke="#0F172A" stroke-width="4"/>
  <rect x="150" y="306" width="240" height="78" rx="3" fill="#E2E8F0" stroke="#475569" stroke-width="2"/>
  <!-- Locking barb on top -->
  <polygon points="330,280 410,236 420,280" fill="#E96A26" stroke="#191919" stroke-width="3"/>
  <!-- Bridge -->
  <rect x="450" y="318" width="110" height="58" fill="#CBD5E1" stroke="#0F172A" stroke-width="3"/>
  <!-- Front copper wings -->
  <path d="M 560 376 L 560 250 L 720 250 L 720 376 Z" fill="#FDE68A" stroke="#B45309" stroke-width="4"/>
  <!-- Bare copper strands inside -->
  <rect x="550" y="324" width="210" height="42" fill="#D97706" stroke="#78350F" stroke-width="2"/>
  <line x1="550" y1="338" x2="760" y2="338" stroke="#FEF3C7" stroke-width="2"/>
  <line x1="550" y1="352" x2="760" y2="352" stroke="#FEF3C7" stroke-width="2"/>
  <!-- Rear insulation wings -->
  <path d="M 760 388 L 760 232 L 940 232 L 940 388 Z" fill="#BFDBFE" stroke="#1D4ED8" stroke-width="4"/>
  <!-- Insulated wire entering from right -->
  <rect x="760" y="308" width="690" height="74" rx="8" fill="#1E293B" stroke="#0F172A" stroke-width="3"/>
  <text x="1220" y="354" text-anchor="middle" fill="#F8FAFC" font-size="22" font-weight="700">开关导线（绝缘外皮）</text>

  <!-- Callouts on terminal -->
  <line x1="290" y1="410" x2="290" y2="432" stroke="#DC2626" stroke-width="3"/>
  <text x="290" y="456" text-anchor="middle" fill="#DC2626" font-size="20" font-weight="700">① 前端方形套筒</text>
  <text x="290" y="486" text-anchor="middle" fill="#B91C1C" font-size="17.5">绝不能压扁、绝不能流进焊锡！</text>

  <text x="390" y="218" text-anchor="middle" fill="#E96A26" font-size="20" font-weight="700">② 小倒钩（装壳时朝小方窗）</text>

  <polyline points="640,378 640,412 630,432" fill="none" stroke="#B45309" stroke-width="3"/>
  <text x="630" y="456" text-anchor="middle" fill="#B45309" font-size="20" font-weight="700">③ 前小爪：只咬裸铜丝</text>
  <text x="630" y="486" text-anchor="middle" fill="#78350F" font-size="17.5">剥皮长度 2.5–3.0 mm 刚好</text>

  <polyline points="850,390 850,412 1030,432" fill="none" stroke="#1D4ED8" stroke-width="3"/>
  <text x="1030" y="456" text-anchor="middle" fill="#1D4ED8" font-size="20" font-weight="700">④ 后大爪：必须抱住胶皮！</text>
  <text x="1030" y="486" text-anchor="middle" fill="#1E40AF" font-size="17.5">负责抗拉，防细铜丝根部折断</text>

  <rect x="90" y="512" width="1420" height="48" rx="4" fill="#FEF2F2" stroke="#FCA5A5" stroke-width="2"/>
  <text x="800" y="544" text-anchor="middle" fill="#B91C1C" font-size="20" font-weight="700">避坑提醒：铜丝前端绝对不要伸进「① 方形套筒」，否则主板金属针顶不进去！</text>

  <!-- Bottom 2 methods: Crimper vs Pliers -->
  <rect x="52" y="612" width="724" height="442" rx="8" fill="#FFFFFF" stroke="#15803D" stroke-width="3.5"/>
  <rect x="52" y="612" width="724" height="62" rx="6" fill="#15803D"/>
  <text x="414" y="652" text-anchor="middle" fill="#FFF" font-size="24" font-weight="700">有专用冷压钳（如 SN-28B / PA-09）—— 最快最标准</text>
  <text x="86" y="726" fill="#191919" font-size="21">1. 先把金属片放进 0.25–0.5 mm² 最小档钳口，轻轻合钳卡住不掉。</text>
  <text x="86" y="778" fill="#191919" font-size="21">2. 剥好 2.5–3 mm 铜丝的线顺着放进去：铜丝对前爪、胶皮对后爪。</text>
  <text x="86" y="830" fill="#191919" font-size="21">3. 一口捏到底（听到棘轮自动弹开），卷成整齐的「心形 B 字压痕」。</text>
  <text x="86" y="882" fill="#15803D" font-size="21" font-weight="700">4. 拉力检查：一手捏金属片、一手轻拽电线，纹丝不动才算合格！</text>
  <rect x="86" y="924" width="656" height="96" rx="6" fill="#ECFDF5" stroke="#86EFAC" stroke-width="2"/>
  <text x="112" y="964" fill="#166534" font-size="19.5" font-weight="700">小技巧：剪下散装簧片时，把尾部连带的金属料带贴根剪平，</text>
  <text x="112" y="998" fill="#166534" font-size="19.5">不然残留的金属尾巴可能顶住塑料壳插不进去。</text>

  <rect x="824" y="612" width="724" height="442" rx="8" fill="#FFFFFF" stroke="#E96A26" stroke-width="3.5"/>
  <rect x="824" y="612" width="724" height="62" rx="6" fill="#E96A26"/>
  <text x="1186" y="652" text-anchor="middle" fill="#FFF" font-size="24" font-weight="700">现场没冷压钳？尖嘴钳 + 微量点锡应急法（照样很牢！）</text>
  <text x="858" y="726" fill="#191919" font-size="21">1. 先用尖嘴钳把「③ 前小爪」左右两片依次向内折弯，紧紧包住铜丝。</text>
  <text x="858" y="778" fill="#191919" font-size="21">2. 在「③ 前小爪」缝隙处用烙铁点「半粒芝麻大」焊锡（别多！）。</text>
  <text x="858" y="830" fill="#DC2626" font-size="21" font-weight="700">3. 严控锡量：只润湿前爪铜丝，绝不能让焊锡流进 ① 方盒或流高卡壳！</text>
  <text x="858" y="882" fill="#191919" font-size="21">4. 再用尖嘴钳把「④ 后大爪」向内卷成圆桶抱死绝缘胶皮，整平侧面。</text>
  <rect x="858" y="924" width="656" height="96" rx="6" fill="#FFF7ED" stroke="#FDBA74" stroke-width="2"/>
  <text x="884" y="964" fill="#9A3412" font-size="19.5" font-weight="700">检验标准：压完后侧面宽度必须 ≤ 1.8 mm（不鼓包），</text>
  <text x="884" y="998" fill="#9A3412" font-size="19.5">否则塞进 XH2.54 塑料胶壳会非常费劲。</text>
</svg>""",

    "svg_step05_housing": """<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="40" y="34" width="1520" height="76" rx="6" fill="#191919"/>
  <text x="800" y="82" text-anchor="middle" fill="#FFFFFF" font-size="30" font-weight="700">装进 XH2.54 塑料壳的 0 出错神技：先拿空壳上板干试，再装左 1 + 中 2！</text>

  <!-- Step 1: Dry-fit empty shell on board -->
  <rect x="52" y="138" width="730" height="510" rx="8" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="3.5"/>
  <circle cx="96" cy="184" r="22" fill="#1D4ED8"/><text x="96" y="192" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">1</text>
  <text x="134" y="192" fill="#1D4ED8" font-size="24" font-weight="700">先拿「空 3P 胶壳」干试 M1-STOP，画叉封死 +5V！</text>

  <!-- Top-down view of PCB black socket -->
  <rect x="120" y="236" width="590" height="250" rx="8" fill="#F8FAFC" stroke="#94A3B8" stroke-width="2"/>
  <text x="415" y="268" text-anchor="middle" fill="#475569" font-size="18" font-weight="700">主板摆正俯视图（上方是 Motor1~8 驱动，下方是 STM32 大芯片）</text>
  <!-- Black PCB socket with bottom cutouts -->
  <path d="M 225 294 L 605 294 L 605 426 L 540 426 L 540 408 L 490 408 L 490 426 L 340 426 L 340 408 L 290 408 L 290 426 L 225 426 Z" fill="#1E293B" stroke="#0F172A" stroke-width="4"/>
  <circle cx="315" cy="354" r="14" fill="#FACC15" stroke="#78350F" stroke-width="2"/>
  <circle cx="415" cy="354" r="14" fill="#FACC15" stroke="#78350F" stroke-width="2"/>
  <circle cx="515" cy="354" r="14" fill="#FACC15" stroke="#78350F" stroke-width="2"/>
  <text x="315" y="330" text-anchor="middle" fill="#86EFAC" font-size="17" font-weight="700">SIG</text>
  <text x="415" y="330" text-anchor="middle" fill="#F8FAFC" font-size="17" font-weight="700">GND</text>
  <text x="515" y="330" text-anchor="middle" fill="#FCA5A5" font-size="17" font-weight="700">+5V</text>
  <text x="415" y="458" text-anchor="middle" fill="#E96A26" font-size="19" font-weight="700">▲ 黑座的两个「开口缺口」朝下（朝 STM32 大芯片）▲</text>
  <text x="86" y="532" fill="#191919" font-size="19.5">• 拿一个空 3P 胶壳轻插 M1-STOP：顺滑落底时，记牢——</text>
  <text x="86" y="572" fill="#1D4ED8" font-size="20" font-weight="700">  两条凸起防呆筋朝下（对黑座缺口），带 3 个小方窗的一面朝上！</text>
  <text x="86" y="612" fill="#DC2626" font-size="20" font-weight="700">• 立刻用记号笔在胶壳最右边第 3 孔画个 ×（永远留空不插线）！</text>

  <!-- Step 2: Insert crimped pins into housing -->
  <rect x="818" y="138" width="730" height="510" rx="8" fill="#FFFFFF" stroke="#15803D" stroke-width="3.5"/>
  <circle cx="862" cy="184" r="22" fill="#15803D"/><text x="862" y="192" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">2</text>
  <text x="900" y="192" fill="#15803D" font-size="24" font-weight="700">簧片倒钩朝「小方窗」，垂直推进左 1 和中 2 孔</text>

  <!-- White housing front view with 3 windows -->
  <rect x="920" y="240" width="520" height="236" rx="10" fill="#F8FAFC" stroke="#191919" stroke-width="3.5"/>
  <text x="1180" y="274" text-anchor="middle" fill="#475569" font-size="18" font-weight="700">胶壳「带 3 个小方窗」的一面朝上看着你（凸筋朝桌面）</text>
  <!-- Slot 1 -->
  <rect x="975" y="298" width="110" height="110" rx="4" fill="#ECFDF5" stroke="#15803D" stroke-width="3"/>
  <rect x="1008" y="328" width="44" height="44" fill="#15803D"/>
  <text x="1030" y="446" text-anchor="middle" fill="#15803D" font-size="20" font-weight="700">左 1：装线</text>
  <!-- Slot 2 -->
  <rect x="1125" y="298" width="110" height="110" rx="4" fill="#F1F5F9" stroke="#191919" stroke-width="3"/>
  <rect x="1158" y="328" width="44" height="44" fill="#191919"/>
  <text x="1180" y="446" text-anchor="middle" fill="#191919" font-size="20" font-weight="700">中 2：装线</text>
  <!-- Slot 3 EMPTY -->
  <rect x="1275" y="298" width="110" height="110" rx="4" fill="#FEF2F2" stroke="#DC2626" stroke-width="3" stroke-dasharray="8 5"/>
  <line x1="1295" y1="318" x2="1365" y2="388" stroke="#DC2626" stroke-width="6"/>
  <line x1="1365" y1="318" x2="1295" y2="388" stroke="#DC2626" stroke-width="6"/>
  <text x="1330" y="446" text-anchor="middle" fill="#DC2626" font-size="20" font-weight="700">右 3：留空!</text>

  <text x="852" y="532" fill="#191919" font-size="19.5">• 金属片「小倒钩」朝向小方窗（朝上），对准左 1 和中 2 孔垂直推到底。</text>
  <text x="852" y="572" fill="#15803D" font-size="20" font-weight="700">• 听到轻微「咔哒」声，往回轻拉电线拽不出来 = 彻底锁死！</text>
  <text x="852" y="612" fill="#5C5C5C" font-size="19.5">• 装错孔了怎么办？用牙签轻挑小方窗塑料舌即可无损抽出重装！</text>

  <!-- Bottom check banner -->
  <rect x="52" y="682" width="1496" height="372" rx="8" fill="#FFFBEB" stroke="#F59E0B" stroke-width="3.5"/>
  <text x="90" y="736" fill="#92400E" font-size="26" font-weight="700">做好 4 个插头后的「10 秒合照自查」（全部对齐再装机！）</text>
  <rect x="90" y="770" width="680" height="248" rx="6" fill="#FFFFFF" stroke="#15803D" stroke-width="2.5"/>
  <text x="118" y="814" fill="#15803D" font-size="22" font-weight="700">✓ 4 个插头排成一排俯视检查（凸筋都朝桌面）</text>
  <text x="118" y="860" fill="#191919" font-size="20">1. 4 个白色胶壳都是「左 2 孔有线、最右 1 孔空洞」。</text>
  <text x="118" y="904" fill="#191919" font-size="20">2. 每个插头两根线往回轻拉都不会脱出胶壳。</text>
  <text x="118" y="948" fill="#191919" font-size="20">3. 插头孔里看不到毛刺铜丝横跨两孔短路。</text>
  <text x="118" y="992" fill="#15803D" font-size="20" font-weight="700">4. 万用表点左 1 + 中 2 金属窗，捏开关 4 路都能正常通断。</text>

  <rect x="810" y="770" width="700" height="248" rx="6" fill="#FEF2F2" stroke="#DC2626" stroke-width="2.5"/>
  <text x="838" y="814" fill="#B91C1C" font-size="22" font-weight="700">⚠️ 特别提醒：如果你装成了 2P 胶壳</text>
  <text x="838" y="860" fill="#191919" font-size="20">• 2P 胶壳两孔都会装满，没有第 3 个空孔做物理挡板。</text>
  <text x="838" y="904" fill="#B91C1C" font-size="20" font-weight="700">• 插到主板 3 针黑座时，必须死盯「靠最左两针」插进去！</text>
  <text x="838" y="948" fill="#191919" font-size="20">• 如果 2P 壳右边那条小凸筋顶住黑座内壁插不进去，</text>
  <text x="838" y="992" fill="#191919" font-size="20">  用美工刀削平 2P 壳右侧凸筋即可顺滑靠左插牢（严禁硬怼弯针！）。</text>
</svg>""",

    "svg_step08_verify": """<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="40" y="34" width="1520" height="76" rx="6" fill="#15803D"/>
  <text x="800" y="82" text-anchor="middle" fill="#FFFFFF" font-size="30" font-weight="700">插完先别点 G28！通电前 4 项终检 + 零运动网页按压验收</text>

  <rect x="52" y="140" width="730" height="460" rx="8" fill="#FFFFFF" stroke="#DC2626" stroke-width="3.5"/>
  <text x="88" y="190" fill="#B91C1C" font-size="25" font-weight="700">一、通电前 1 分钟断电终检（缺一不可）</text>
  <text x="88" y="252" fill="#191919" font-size="21">☐ 1. 俯视 M1~M4-STOP：4 个座子最右 +5V 针全部留空！</text>
  <text x="88" y="312" fill="#191919" font-size="21">☐ 2. 确认主板右侧 USB-C 线 与 VUSB 跳线帽 已全部拔除</text>
  <text x="124" y="346" fill="#5C5C5C" font-size="18.5">（接 24V 时连电脑 USB 可能倒灌烧电脑接口）</text>
  <text x="88" y="406" fill="#191919" font-size="21">☐ 3. 手动慢推 X 滑块、Y 热床、双 Z 横梁撞一下滚轮：</text>
  <text x="124" y="440" fill="#5C5C5C" font-size="18.5">能清脆听到「咔哒」声，支架无歪斜、滚轮无卡死</text>
  <text x="88" y="500" fill="#191919" font-size="21">☐ 4. 确认线束没有卷进同步带、丝杆或立柱折叠夹缝</text>
  <text x="88" y="560" fill="#B91C1C" font-size="21" font-weight="700">☐ 5. 桌面黄色急停按钮盒就在顺手位置</text>

  <rect x="818" y="140" width="730" height="460" rx="8" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="3.5"/>
  <text x="854" y="190" fill="#1D4ED8" font-size="25" font-weight="700">二、零运动安全验机（kinematics: none）</text>
  <text x="854" y="248" fill="#191919" font-size="20.5">1. 上 24V 电后，打开 Mainsail / Fluidd 控制台（确保当前是</text>
  <text x="886" y="282" fill="#1D4ED8" font-size="20.5" font-weight="700">零运动台架配置，电机绝不会突然乱撞）。</text>
  <text x="854" y="336" fill="#191919" font-size="20.5">2. 不按开关时发一次检测命令，记下 4 路初始状态。</text>
  <text x="854" y="390" fill="#191919" font-size="20.5">3. 依次用手按住 1 个限位滚轮不松手，同时再发检测命令：</text>
  <rect x="854" y="416" width="656" height="152" rx="6" fill="#0F172A"/>
  <text x="882" y="454" fill="#34D399" font-family="Cascadia Mono,monospace" font-size="19">按 X-12  → 只有 X  (PF4) 变色翻转 ✓</text>
  <text x="882" y="488" fill="#34D399" font-family="Cascadia Mono,monospace" font-size="19">按 Y-12  → 只有 Y  (PF3) 变色翻转 ✓</text>
  <text x="882" y="522" fill="#34D399" font-family="Cascadia Mono,monospace" font-size="19">按 Z-12L → 只有 ZL (PF2) 变色翻转 ✓</text>
  <text x="882" y="556" fill="#34D399" font-family="Cascadia Mono,monospace" font-size="19">按 Z-12R → 只有 ZR (PF1) 变色翻转 ✓</text>

  <rect x="52" y="634" width="1496" height="418" rx="8" fill="#ECFDF5" stroke="#15803D" stroke-width="3.5"/>
  <text x="90" y="688" fill="#166534" font-size="26" font-weight="700">三、验收通过口诀：怎么判断「接对了」和「软件极性要怎么配」？</text>

  <rect x="90" y="722" width="450" height="292" rx="6" fill="#FFFFFF" stroke="#15803D" stroke-width="2.5"/>
  <text x="315" y="766" text-anchor="middle" fill="#15803D" font-size="22" font-weight="700">情况 1：没按是 open / 按下 triggered</text>
  <text x="116" y="814" fill="#191919" font-size="19.5">• 恭喜！硬件接线和 Klipper 极性</text>
  <text x="116" y="848" fill="#191919" font-size="19.5">  已经 100% 完美匹配！</text>
  <text x="116" y="896" fill="#15803D" font-size="19.5" font-weight="700">• C+NC 焊法对应：^PF4 / ^PF3...</text>
  <text x="116" y="940" fill="#5C5C5C" font-size="18.5">• 4 路全部通过即可进入整机联调。</text>

  <rect x="575" y="722" width="450" height="292" rx="6" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="2.5"/>
  <text x="800" y="766" text-anchor="middle" fill="#1D4ED8" font-size="22" font-weight="700">情况 2：没按 triggered / 按下 open</text>
  <text x="601" y="814" fill="#191919" font-size="19.5">• 接线完全正确！千万别拆线重焊！</text>
  <text x="601" y="848" fill="#191919" font-size="19.5">• 说明现场焊的是 C+NO（或配置反了）</text>
  <text x="601" y="896" fill="#1D4ED8" font-size="19.5" font-weight="700">• 电控组把 ^PFx 改成 ^!PFx 即可</text>
  <text x="601" y="940" fill="#5C5C5C" font-size="18.5">• 只要按压能 100% 稳定翻转就算过关！</text>

  <rect x="1060" y="722" width="450" height="292" rx="6" fill="#FEF2F2" stroke="#DC2626" stroke-width="2.5"/>
  <text x="1285" y="766" text-anchor="middle" fill="#B91C1C" font-size="22" font-weight="700">情况 3：按下去毫无反应 / 串轴</text>
  <text x="1086" y="814" fill="#191919" font-size="19.5">• 串轴：断电对调那两路插头即可。</text>
  <text x="1086" y="848" fill="#191919" font-size="19.5">• 毫无反应：拔电查 XH2.54 金属片</text>
  <text x="1086" y="882" fill="#191919" font-size="19.5">  是不是没推进底退针了，或焊点脱焊。</text>
  <text x="1086" y="932" fill="#DC2626" font-size="19.5" font-weight="700">• 若一按开关主板就重启 = 错接+5V！</text>
  <text x="1086" y="970" fill="#B91C1C" font-size="18.5">  立刻断电拔插头检查左 1 + 中 2！</text>
</svg>""",
}
