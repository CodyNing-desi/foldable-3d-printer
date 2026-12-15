"""Self-contained SVG infographics for pre-integration LEGO manual."""

SVG_STEPS = {
    "svg_overview": """<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="40" y="34" width="1520" height="76" rx="6" fill="#191919"/>
  <text x="800" y="82" text-anchor="middle" fill="#FFFFFF" font-size="30" font-weight="700">联调前最后 3 块硬件验收路线（kinematics: none 零运动安全包）</text>
  <rect x="52" y="142" width="470" height="470" rx="8" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="4"/>
  <circle cx="96" cy="186" r="24" fill="#1D4ED8"/><text x="96" y="195" text-anchor="middle" fill="#FFF" font-size="24" font-weight="700">1</text>
  <text x="134" y="194" fill="#1D4ED8" font-size="26" font-weight="700">第 1 块：断电冷检（5 分钟）</text>
  <text x="82" y="255" fill="#191919" font-size="19.5" font-weight="700">• E5 热床双绝缘：铝板↔NTC / 粗线 均 OL</text>
  <text x="82" y="305" fill="#191919" font-size="19.5">• 复核热床冷阻（~4.0 Ω）&amp; NTC（~102 kΩ）</text>
  <text x="82" y="355" fill="#191919" font-size="19.5">• 包死 Sprite Pro TH0 银色屏蔽露丝</text>
  <text x="82" y="405" fill="#5C5C5C" font-size="19">• 顺手补测 A5（Z 1 圈 8mm）/ A2（双 Z 高）</text>
  <rect x="82" y="460" width="410" height="118" rx="6" fill="#EFF6FF" stroke="#93C5FD" stroke-width="2"/>
  <text x="287" y="504" text-anchor="middle" fill="#1E40AF" font-size="22" font-weight="700">门禁不过，绝对不插 220V</text>
  <text x="287" y="544" text-anchor="middle" fill="#1E3A8A" font-size="19">步骤 02 ~ 03 完成</text>

  <rect x="565" y="142" width="470" height="470" rx="8" fill="#FFFFFF" stroke="#E96A26" stroke-width="4"/>
  <circle cx="609" cy="186" r="24" fill="#E96A26"/><text x="609" y="195" text-anchor="middle" fill="#FFF" font-size="24" font-weight="700">2</text>
  <text x="647" y="194" fill="#E96A26" font-size="26" font-weight="700">第 2 块：4 路 SS-5GL2 限位</text>
  <text x="595" y="255" fill="#191919" font-size="19.5" font-weight="700">• M1~M4-STOP：PF4 / PF3 / PF2 / PF1</text>
  <text x="595" y="305" fill="#DC2626" font-size="19.5" font-weight="700">• 只插左 SIG + 中 GND，严禁碰 +5V</text>
  <text x="595" y="355" fill="#191919" font-size="19.5">• 零运动台架逐个按，看 PRESSED/RELEASED</text>
  <text x="595" y="405" fill="#5C5C5C" font-size="19">• 网页自动推导 ^!PFx (NO) 或 ^PFx (NC)</text>
  <rect x="595" y="460" width="410" height="118" rx="6" fill="#FFF7ED" stroke="#FDBA74" stroke-width="2"/>
  <text x="800" y="504" text-anchor="middle" fill="#9A3412" font-size="22" font-weight="700">无 [stepper_*] 配置，绝不误动</text>
  <text x="800" y="544" text-anchor="middle" fill="#9A3412" font-size="19">步骤 04、06、07 完成</text>

  <rect x="1078" y="142" width="470" height="470" rx="8" fill="#FFFFFF" stroke="#15803D" stroke-width="4"/>
  <circle cx="1122" cy="186" r="24" fill="#15803D"/><text x="1122" y="195" text-anchor="middle" fill="#FFF" font-size="24" font-weight="700">3</text>
  <text x="1160" y="194" fill="#15803D" font-size="26" font-weight="700">第 3 块：180×180 热床与 PID</text>
  <text x="1108" y="255" fill="#191919" font-size="19.5" font-weight="700">• 电源第 5(-)/6(+)，输出第 7/8，THB(PB1)</text>
  <text x="1108" y="305" fill="#191919" font-size="19.5">• 先看室温 → 手捂 10 秒看温度上涨</text>
  <text x="1108" y="355" fill="#191919" font-size="19.5">• BED_HEAT_40 盯 20 秒 → BED_PID_60</text>
  <text x="1108" y="405" fill="#5C5C5C" font-size="19">• 退温 &lt;45°C 回滚安全基线，导 .json</text>
  <rect x="1108" y="460" width="410" height="118" rx="6" fill="#ECFDF5" stroke="#86EFAC" stroke-width="2"/>
  <text x="1313" y="504" text-anchor="middle" fill="#166534" font-size="22" font-weight="700">已钳位 max_power: 0.85 (≤125W)</text>
  <text x="1313" y="544" text-anchor="middle" fill="#166534" font-size="19">步骤 05、08 ~ 10 完成</text>

  <rect x="52" y="654" width="1496" height="396" rx="8" fill="#FEF2F2" stroke="#DC2626" stroke-width="4"/>
  <text x="88" y="712" fill="#B91C1C" font-size="28" font-weight="700">动手前必须复核的 5 条保板红线（少一条都别插电）</text>
  <text x="88" y="768" fill="#191919" font-size="23">① M8P 右侧 USB-C 线 与 VUSB 跳线帽 必须同时拔掉，防止 24V 倒灌烧电脑。</text>
  <text x="88" y="820" fill="#191919" font-size="23">② 任何接线、插拔限位或包胶带，必须拔掉 220V 总插排且电源/主板灯彻底熄灭后操作。</text>
  <text x="88" y="872" fill="#191919" font-size="23">③ 第 8 组原蜡头加热棒保持完全断连隔离，本轮不接入、不通电。</text>
  <text x="88" y="924" fill="#191919" font-size="23">④ 限位开关 2 线只插 SIG + GND，绝不碰最右 +5V 针脚。</text>
  <text x="88" y="976" fill="#191919" font-size="23">⑤ 桌面 220V 红色急停盒放在手边；一旦闻到异味或看见冒烟，立刻拍下蘑菇头。</text>
</svg>""",

    "svg_e5_check": """<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="40" y="34" width="1520" height="72" rx="6" fill="#191919"/>
  <text x="800" y="80" text-anchor="middle" fill="#FFF" font-size="28" font-weight="700">E5 热床双绝缘 &amp; 冷阻测量（完全断电 · 万用表 3 步过关）</text>

  <rect x="60" y="140" width="700" height="580" rx="8" fill="#FFFFFF" stroke="#191919" stroke-width="3"/>
  <text x="410" y="186" text-anchor="middle" fill="#191919" font-size="24" font-weight="700">180×180 热床背面（铝基板 + 焊盘）</text>
  <rect x="160" y="220" width="500" height="360" rx="10" fill="#CBD5E1" stroke="#334155" stroke-width="4"/>
  <circle cx="200" cy="260" r="16" fill="#FFF" stroke="#0F172A" stroke-width="4"/>
  <circle cx="620" cy="260" r="16" fill="#FFF" stroke="#0F172A" stroke-width="4"/>
  <circle cx="200" cy="540" r="16" fill="#FFF" stroke="#0F172A" stroke-width="4"/>
  <circle cx="620" cy="540" r="16" fill="#FFF" stroke="#0F172A" stroke-width="4"/>
  <text x="200" y="298" text-anchor="middle" fill="#0F172A" font-size="18" font-weight="700">光亮螺孔</text>
  <rect x="330" y="370" width="160" height="60" rx="4" fill="#F59E0B" stroke="#78350F" stroke-width="2"/>
  <text x="410" y="408" text-anchor="middle" fill="#FFF" font-size="20" font-weight="700">热敏 NTC</text>
  <line x1="380" y1="430" x2="360" y2="680" stroke="#92400E" stroke-width="7"/>
  <line x1="440" y1="430" x2="460" y2="680" stroke="#1E293B" stroke-width="7"/>
  <line x1="250" y1="580" x2="220" y2="680" stroke="#DC2626" stroke-width="14"/>
  <line x1="570" y1="580" x2="600" y2="680" stroke="#191919" stroke-width="14"/>
  <text x="220" y="706" text-anchor="middle" fill="#DC2626" font-size="19" font-weight="700">粗加热线</text>
  <text x="410" y="706" text-anchor="middle" fill="#78350F" font-size="19" font-weight="700">细 NTC 线</text>
  <text x="600" y="706" text-anchor="middle" fill="#191919" font-size="19" font-weight="700">粗加热线</text>
  <path d="M 190 250 C 120 200, 120 420, 150 480" fill="none" stroke="#191919" stroke-width="6" stroke-dasharray="8 6"/>
  <circle cx="195" cy="256" r="12" fill="#E96A26"/>
  <text x="92" y="340" fill="#191919" font-size="20" font-weight="700">黑笔压</text>
  <text x="92" y="368" fill="#191919" font-size="20" font-weight="700">光亮孔</text>

  <rect x="810" y="140" width="730" height="580" rx="8" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="3"/>
  <text x="1175" y="186" text-anchor="middle" fill="#1D4ED8" font-size="24" font-weight="700">万用表三步实测卡（红笔 VΩmA / 黑笔 COM）</text>
  <rect x="845" y="218" width="660" height="138" rx="6" fill="#ECFDF5" stroke="#15803D" stroke-width="2.5"/>
  <circle cx="885" cy="260" r="20" fill="#15803D"/><text x="885" y="268" text-anchor="middle" fill="#FFF" font-size="20" font-weight="700">1</text>
  <text x="922" y="268" fill="#166534" font-size="22" font-weight="700">E5-1/E5-2 绝缘检查：拧到「蜂鸣通断档」</text>
  <text x="922" y="306" fill="#191919" font-size="20">黑笔压铝板光亮螺孔，红笔分别点 NTC 两脚与两条粗线</text>
  <text x="922" y="338" fill="#15803D" font-size="20" font-weight="700">合格标准：全部显示 OL，蜂鸣器绝对不能响！</text>

  <rect x="845" y="378" width="660" height="146" rx="6" fill="#FFF7ED" stroke="#E96A26" stroke-width="2.5"/>
  <circle cx="885" cy="420" r="20" fill="#E96A26"/><text x="885" y="428" text-anchor="middle" fill="#FFF" font-size="20" font-weight="700">2</text>
  <text x="922" y="428" fill="#9A3412" font-size="22" font-weight="700">E5-3 粗线冷阻复核：拧到「Ω 200 档」</text>
  <text x="922" y="466" fill="#191919" font-size="20">两笔夹住热床两条粗加热线裸铜（既往实测 4.0 Ω）</text>
  <text x="922" y="500" fill="#B45309" font-size="20" font-weight="700">若 R &lt; 4.61 Ω（24V &gt; 125W），软件自动设 max_power: 0.85</text>

  <rect x="845" y="546" width="660" height="144" rx="6" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2.5"/>
  <circle cx="885" cy="588" r="20" fill="#1D4ED8"/><text x="885" y="596" text-anchor="middle" fill="#FFF" font-size="20" font-weight="700">3</text>
  <text x="922" y="596" fill="#1E40AF" font-size="22" font-weight="700">E5-4 热敏电阻复核：拧到「Ω 200k 档」</text>
  <text x="922" y="634" fill="#191919" font-size="20">点细 NTC 2P 插头侧面金属窗（既往实测 102 kΩ）</text>
  <text x="922" y="668" fill="#1D4ED8" font-size="20" font-weight="700">合格范围：室温 60–150 kΩ（手捏 5 秒读数应下降）</text>

  <rect x="60" y="760" width="1480" height="280" rx="8" fill="#FFFBEB" stroke="#F59E0B" stroke-width="3"/>
  <text x="96" y="814" fill="#92400E" font-size="25" font-weight="700">为什么一定要测完 E5-1 和 E5-2 才敢通电？</text>
  <text x="96" y="866" fill="#191919" font-size="22">• 铝基板热床表面是一整块导电铝板，如果固定螺母咬破背面绿油漆，24V 加热电压会串到整台打印机金属框架。</text>
  <text x="96" y="914" fill="#191919" font-size="22">• 如果 NTC 引脚碰铝板，就会在 M8P 主控芯片模拟口 PB1 引入 24V 干扰甚至直接烧毁 STM32H723。</text>
  <text x="96" y="962" fill="#B45309" font-size="22" font-weight="700">• 实测全不响（OL）只要 10 秒钟，却是整块热床最重要的保命门禁！</text>
</svg>""",

    "svg_th0_mech": """<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="40" y="34" width="1520" height="72" rx="6" fill="#191919"/>
  <text x="800" y="80" text-anchor="middle" fill="#FFF" font-size="28" font-weight="700">收口两件事：包死 TH0 屏蔽露丝 + 补测机械 A5 / A2</text>

  <rect x="60" y="140" width="720" height="890" rx="8" fill="#FFFFFF" stroke="#DC2626" stroke-width="3.5"/>
  <circle cx="106" cy="188" r="24" fill="#DC2626"/><text x="106" y="197" text-anchor="middle" fill="#FFF" font-size="23" font-weight="700">1</text>
  <text x="144" y="196" fill="#B91C1C" font-size="25" font-weight="700">包死 Sprite Pro TH0 银色屏蔽露丝</text>
  <rect x="110" y="240" width="620" height="220" rx="8" fill="#F8FAFC" stroke="#94A3B8" stroke-width="2"/>
  <rect x="140" y="315" width="220" height="58" rx="6" fill="#334155"/>
  <text x="250" y="352" text-anchor="middle" fill="#FFF" font-size="20">TH0 外皮护套</text>
  <rect x="360" y="324" width="90" height="40" fill="#CBD5E1" stroke="#DC2626" stroke-width="3" stroke-dasharray="6 4"/>
  <text x="405" y="298" text-anchor="middle" fill="#DC2626" font-size="18" font-weight="700">银色屏蔽网露丝</text>
  <line x1="450" y1="334" x2="620" y2="334" stroke="#78350F" stroke-width="8"/>
  <line x1="450" y1="354" x2="620" y2="354" stroke="#1E293B" stroke-width="8"/>
  <rect x="620" y="316" width="80" height="56" rx="4" fill="#EF4444"/>
  <text x="660" y="351" text-anchor="middle" fill="#FFF" font-size="17" font-weight="700">XH2.54</text>
  <text x="110" y="520" fill="#191919" font-size="22" font-weight="700">正确做法（30 秒搞定）：</text>
  <text x="110" y="566" fill="#191919" font-size="21">1. 先把毛刺状银色屏蔽网向后捋顺贴紧黑色护套。</text>
  <text x="110" y="614" fill="#191919" font-size="21">2. 用电工胶带从护套包过露丝处，连续缠绕 3–4 圈彻底盖死。</text>
  <text x="110" y="662" fill="#191919" font-size="21">3. 用手轻拉胶带确认不会滑脱散开。</text>
  <rect x="110" y="730" width="620" height="230" rx="6" fill="#FEF2F2" stroke="#FCA5A5" stroke-width="2"/>
  <text x="136" y="782" fill="#B91C1C" font-size="22" font-weight="700">为什么不能就这么悬空放着？</text>
  <text x="136" y="832" fill="#191919" font-size="20">电控盒里主板密排针脚和 24V 焊点距离很近，一旦这圈</text>
  <text x="136" y="874" fill="#191919" font-size="20">散开的金属丝搭到 24V 端子，瞬间就会把热敏通道</text>
  <text x="136" y="916" fill="#191919" font-size="20">甚至 STM32 主控芯片击穿报废！</text>

  <rect x="820" y="140" width="720" height="890" rx="8" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="3.5"/>
  <circle cx="866" cy="188" r="24" fill="#1D4ED8"/><text x="866" y="197" text-anchor="middle" fill="#FFF" font-size="23" font-weight="700">2</text>
  <text x="904" y="196" fill="#1D4ED8" font-size="25" font-weight="700">补齐机械 A5（导程/行程）与 A2（双 Z 顶高）</text>
  <rect x="860" y="240" width="640" height="220" rx="8" fill="#EFF6FF" stroke="#93C5FD" stroke-width="2"/>
  <text x="890" y="292" fill="#1E40AF" font-size="22" font-weight="700">A5：手转 Z 丝杆整 1 圈（360°）</text>
  <text x="890" y="340" fill="#191919" font-size="21">在联轴器贴一小段胶带当指针，手转一整圈：</text>
  <text x="890" y="388" fill="#15803D" font-size="22" font-weight="700">量横梁上升几 mm → 预期 8.0 mm（Tr8×8）</text>
  <text x="890" y="432" fill="#5C5C5C" font-size="20">顺便量 X、Y 滑块从限位到另一端留 3mm 余量的总行程。</text>

  <rect x="860" y="490" width="640" height="250" rx="8" fill="#FFF7ED" stroke="#FDBA74" stroke-width="2"/>
  <text x="890" y="542" fill="#9A3412" font-size="22" font-weight="700">A2：摇到顶触发 Z-12L / Z-12R 时的高度</text>
  <text x="890" y="592" fill="#191919" font-size="21">① 双手慢速同时把左右 Z 丝杆往上摇；</text>
  <text x="890" y="640" fill="#191919" font-size="21">② 刚听到顶部限位「咔哒」响时立刻停；</text>
  <text x="890" y="688" fill="#191919" font-size="21">③ 量左右两侧喷嘴尖（或 06S 底边）到 PEI 钢板的高度。</text>

  <rect x="860" y="770" width="640" height="190" rx="8" fill="#ECFDF5" stroke="#86EFAC" stroke-width="2"/>
  <text x="890" y="822" fill="#166534" font-size="22" font-weight="700">提示：若 06S 一体滑车还没装上</text>
  <text x="890" y="870" fill="#191919" font-size="20">A2 与 X 行程可以先留空，等 06S 装好再量。</text>
  <text x="890" y="914" fill="#191919" font-size="20">但 Z 丝杆 1 圈升降量与 TH0 绝缘今晚就能直接收口！</text>
</svg>""",

    "svg_deploy": """<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="40" y="34" width="1520" height="72" rx="6" fill="#191919"/>
  <text x="800" y="80" text-anchor="middle" fill="#FFF" font-size="28" font-weight="700">24V 上电探活与零 SSH 一键部署流程（自动绕过 Clash/Mihomo TUN）</text>

  <rect x="60" y="150" width="440" height="440" rx="8" fill="#FFFFFF" stroke="#191919" stroke-width="3"/>
  <circle cx="106" cy="198" r="24" fill="#191919"/><text x="106" y="207" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">1</text>
  <text x="144" y="206" fill="#191919" font-size="24" font-weight="700">热点上电（等 25s）</text>
  <text x="90" y="270" fill="#191919" font-size="21">• 手机开 2.4G 热点「你宁导开的网」</text>
  <text x="90" y="320" fill="#191919" font-size="21">• 电脑 WLAN 连入同一热点</text>
  <text x="90" y="370" fill="#191919" font-size="21">• 插 220V 上电，急停放在手边</text>
  <text x="90" y="420" fill="#1D4ED8" font-size="21" font-weight="700">• 记下热点的 CB1 IP（10.117.16.1）</text>
  <rect x="90" y="468" width="380" height="90" rx="6" fill="#EFF6FF" stroke="#93C5FD" stroke-width="2"/>
  <text x="280" y="520" text-anchor="middle" fill="#1E40AF" font-size="20" font-weight="700">不用拔除 Clash，脚本自动绑定 WLAN</text>

  <path d="M 510 370 L 568 370" stroke="#E96A26" stroke-width="6" marker-end="url(#arr)"/>
  <defs><marker id="arr" markerWidth="10" markerHeight="10" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="#E96A26"/></marker></defs>

  <rect x="580" y="150" width="440" height="440" rx="8" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="3"/>
  <circle cx="626" cy="198" r="24" fill="#1D4ED8"/><text x="626" y="207" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">2</text>
  <text x="664" y="206" fill="#1D4ED8" font-size="24" font-weight="700">-Action status 探活</text>
  <text x="610" y="270" fill="#191919" font-size="21">• 确认 Klipper state: ready</text>
  <text x="610" y="320" fill="#191919" font-size="21">• 确认 M8P CAN UUID 在线</text>
  <text x="610" y="370" fill="#191919" font-size="21">• 读取 CB1_CPU / M8P_MCU 温度</text>
  <text x="610" y="420" fill="#5C5C5C" font-size="21">• 若热点换了 IP，加 -HostIp xxx</text>
  <rect x="610" y="468" width="380" height="90" rx="6" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>
  <text x="800" y="520" text-anchor="middle" fill="#0F172A" font-size="20" font-weight="700">此时尚在安全基线 kinematics: none</text>

  <rect x="1100" y="150" width="440" height="440" rx="8" fill="#FFFFFF" stroke="#E96A26" stroke-width="3"/>
  <circle cx="1146" cy="198" r="24" fill="#E96A26"/><text x="1146" y="207" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">3</text>
  <text x="1184" y="206" fill="#E96A26" font-size="24" font-weight="700">deployBedEndstops</text>
  <text x="1130" y="270" fill="#191919" font-size="21">• 终端会弹出 6 条安全核验清单</text>
  <text x="1130" y="320" fill="#DC2626" font-size="21" font-weight="700">• 逐条核对后输入全大写 YES 回车</text>
  <text x="1130" y="370" fill="#191919" font-size="21">• 自动备份旧配置 + 上传台架配置</text>
  <text x="1130" y="420" fill="#15803D" font-size="21" font-weight="700">• 必须看到室温 15–35°C 与 4 路状态</text>
  <rect x="1130" y="468" width="380" height="90" rx="6" fill="#ECFDF5" stroke="#86EFAC" stroke-width="2"/>
  <text x="1320" y="520" text-anchor="middle" fill="#166534" font-size="20" font-weight="700">无任何电机，G28 彻底禁用！</text>

  <rect x="60" y="640" width="1480" height="400" rx="8" fill="#111827"/>
  <text x="100" y="698" fill="#FBBF24" font-size="25" font-weight="700">终端正常输出示例（看到以下几行即证明部署成功）</text>
  <text x="100" y="756" fill="#E5E7EB" font-family="Cascadia Mono,monospace" font-size="21">Using local WLAN bind IP: 10.117.16.xxx -&gt; 10.117.16.1</text>
  <text x="100" y="798" fill="#34D399" font-family="Cascadia Mono,monospace" font-size="21">Klipper state      : ready (v0.13.0-636-...)</text>
  <text x="100" y="840" fill="#34D399" font-family="Cascadia Mono,monospace" font-size="21">Kinematics         : none</text>
  <text x="100" y="882" fill="#93C5FD" font-family="Cascadia Mono,monospace" font-size="21">heater_bed (PF5/PB1): 24.50 C / target 0.0 C (PWM 0.0%)</text>
  <text x="100" y="924" fill="#93C5FD" font-family="Cascadia Mono,monospace" font-size="21">endstop_x (PF4/M1) : RELEASED  |  endstop_y (PF3/M2) : RELEASED</text>
  <text x="100" y="966" fill="#93C5FD" font-family="Cascadia Mono,monospace" font-size="21">endstop_zl(PF2/M3) : RELEASED  |  endstop_zr(PF1/M4) : RELEASED</text>
</svg>""",

    "svg_endstop_test": """<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="40" y="34" width="1520" height="72" rx="6" fill="#191919"/>
  <text x="800" y="80" text-anchor="middle" fill="#FFF" font-size="28" font-weight="700">4 路 SS-5GL2 限位按压验收与 NO/NC 自动极性判别</text>

  <rect x="60" y="140" width="720" height="440" rx="8" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="3"/>
  <text x="420" y="190" text-anchor="middle" fill="#1D4ED8" font-size="25" font-weight="700">测试口诀：不要同时按两个，逐个按下看控制台</text>
  <rect x="100" y="230" width="290" height="140" rx="6" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2"/>
  <text x="245" y="280" text-anchor="middle" fill="#1E40AF" font-size="23" font-weight="700">① X-12（横梁左侧）</text>
  <text x="245" y="325" text-anchor="middle" fill="#191919" font-size="20">M1-STOP · 引脚 PF4</text>
  <rect x="450" y="230" width="290" height="140" rx="6" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2"/>
  <text x="595" y="280" text-anchor="middle" fill="#1E40AF" font-size="23" font-weight="700">② Y-12（右前方）</text>
  <text x="595" y="325" text-anchor="middle" fill="#191919" font-size="20">M2-STOP · 引脚 PF3</text>
  <rect x="100" y="400" width="290" height="140" rx="6" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2"/>
  <text x="245" y="450" text-anchor="middle" fill="#1E40AF" font-size="23" font-weight="700">③ Z-12L（左立柱上）</text>
  <text x="245" y="495" text-anchor="middle" fill="#191919" font-size="20">M3-STOP · 引脚 PF2</text>
  <rect x="450" y="400" width="290" height="140" rx="6" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2"/>
  <text x="595" y="450" text-anchor="middle" fill="#1E40AF" font-size="23" font-weight="700">④ Z-12R（右立柱上）</text>
  <text x="595" y="495" text-anchor="middle" fill="#191919" font-size="20">M4-STOP · 引脚 PF1</text>

  <rect x="820" y="140" width="720" height="440" rx="8" fill="#111827"/>
  <text x="855" y="192" fill="#FBBF24" font-size="24" font-weight="700">Mainsail Console 实时自动打印（不用手动刷新）</text>
  <text x="855" y="252" fill="#E5E7EB" font-family="Cascadia Mono,monospace" font-size="17">&gt; BED_ENDSTOPS_STATUS</text>
  <text x="855" y="294" fill="#93C5FD" font-family="Cascadia Mono,monospace" font-size="16">BED_ENDSTOPS | X=RELEASED Y=RELEASED ZL=RELEASED ZR=RELEASED</text>
  <text x="855" y="352" fill="#9CA3AF" font-size="18">（用手按下 X-12 开关滚轮臂：）</text>
  <text x="855" y="394" fill="#34D399" font-family="Cascadia Mono,monospace" font-size="16">ENDSTOP X (PF4 / M1-STOP): PRESSED (pin LOW / closed to GND)</text>
  <text x="855" y="452" fill="#9CA3AF" font-size="18">（手松开滚轮臂：）</text>
  <text x="855" y="494" fill="#FDE68A" font-family="Cascadia Mono,monospace" font-size="16">ENDSTOP X (PF4 / M1-STOP): RELEASED (pin HIGH / open)</text>

  <rect x="60" y="620" width="1480" height="420" rx="8" fill="#FFFFFF" stroke="#15803D" stroke-width="3"/>
  <text x="100" y="676" fill="#166534" font-size="26" font-weight="700">两种结果都算通过！本教程第 4 页签会自动帮你换算 Klipper 写法：</text>
  <rect x="100" y="710" width="660" height="285" rx="6" fill="#ECFDF5" stroke="#86EFAC" stroke-width="2"/>
  <text x="130" y="758" fill="#15803D" font-size="23" font-weight="700">情况 A：常开接法（NO · 常见）</text>
  <text x="130" y="808" fill="#191919" font-size="21">• 没按时读出：RELEASED</text>
  <text x="130" y="852" fill="#191919" font-size="21">• 按下时读出：PRESSED</text>
  <text x="130" y="906" fill="#1D4ED8" font-family="Cascadia Mono,monospace" font-size="22" font-weight="700">→ 正式配置用：^!PF4（带感叹号）</text>

  <rect x="840" y="710" width="660" height="285" rx="6" fill="#FFF7ED" stroke="#FDBA74" stroke-width="2"/>
  <text x="870" y="758" fill="#B45309" font-size="23" font-weight="700">情况 B：常闭接法（NC · 防断线更安全）</text>
  <text x="870" y="808" fill="#191919" font-size="21">• 没按时读出：PRESSED</text>
  <text x="870" y="852" fill="#191919" font-size="21">• 按下时读出：RELEASED</text>
  <text x="870" y="906" fill="#1D4ED8" font-family="Cascadia Mono,monospace" font-size="22" font-weight="700">→ 正式配置改：^PF4（去掉感叹号）</text>
</svg>""",

    "svg_bed_hand": """<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="40" y="34" width="1520" height="72" rx="6" fill="#191919"/>
  <text x="800" y="80" text-anchor="middle" fill="#FFF" font-size="28" font-weight="700">热床测温零功率验收：先看室温，再手掌贴床 10 秒看升温</text>

  <rect x="60" y="150" width="710" height="620" rx="8" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="3"/>
  <circle cx="106" cy="198" r="24" fill="#1D4ED8"/><text x="106" y="207" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">1</text>
  <text x="144" y="206" fill="#1D4ED8" font-size="25" font-weight="700">检查 Mainsail 温度曲线（Target = 0 °C）</text>
  <rect x="110" y="246" width="610" height="230" rx="6" fill="#111827"/>
  <text x="140" y="294" fill="#9CA3AF" font-size="20">Heater Bed (PF5 / PB1)</text>
  <text x="140" y="362" fill="#34D399" font-family="Cascadia Mono,monospace" font-size="46" font-weight="700">23.4 °C  /  0 °C</text>
  <path d="M 140 435 L 340 435 Q 420 432, 520 400 L 680 385" fill="none" stroke="#34D399" stroke-width="5"/>
  <text x="535" y="445" fill="#FBBF24" font-size="19" font-weight="700">手捂后平滑上升</text>
  <text x="110" y="532" fill="#191919" font-size="22" font-weight="700">合格标准：</text>
  <text x="110" y="582" fill="#191919" font-size="21">• 室温显示在 15–35 °C，接近真实房间温度；</text>
  <text x="110" y="630" fill="#191919" font-size="21">• 手掌贴上去 10 秒，数字顺滑升高 +1 ~ +3 °C；</text>
  <text x="110" y="678" fill="#15803D" font-size="21" font-weight="700">• 说明热敏型号 Generic 3950 与 PB1 插槽完全正确！</text>

  <rect x="830" y="150" width="710" height="620" rx="8" fill="#FFFFFF" stroke="#DC2626" stroke-width="3"/>
  <circle cx="876" cy="198" r="24" fill="#DC2626"/><text x="876" y="207" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">2</text>
  <text x="914" y="206" fill="#B91C1C" font-size="25" font-weight="700">遇到这 3 种假象，严禁点加热！</text>
  <rect x="870" y="246" width="630" height="140" rx="6" fill="#FEF2F2" stroke="#FCA5A5" stroke-width="2"/>
  <text x="898" y="294" fill="#B91C1C" font-size="22" font-weight="700">❌ 显示 -50 °C 或 报 ADC out of range</text>
  <text x="898" y="342" fill="#191919" font-size="20">THB 插头松了、断线、或错插进上面一格 TH0(PB0)。</text>

  <rect x="870" y="408" width="630" height="140" rx="6" fill="#FEF2F2" stroke="#FCA5A5" stroke-width="2"/>
  <text x="898" y="456" fill="#B91C1C" font-size="22" font-weight="700">❌ 显示 120 °C / 200 °C 以上高温</text>
  <text x="898" y="504" fill="#191919" font-size="20">NTC 两根细线内部或焊盘处短路了，断电复查阻值。</text>

  <rect x="870" y="570" width="630" height="156" rx="6" fill="#FFFBEB" stroke="#F59E0B" stroke-width="2"/>
  <text x="898" y="618" fill="#B45309" font-size="22" font-weight="700">⚠️ 手捂半天纹丝不动，甚至温度乱跳</text>
  <text x="898" y="666" fill="#191919" font-size="20">热敏玻璃珠从热床背面脱落了，用高温胶带重贴紧！</text>

  <rect x="60" y="810" width="1480" height="230" rx="8" fill="#ECFDF5" stroke="#15803D" stroke-width="3"/>
  <text x="98" y="876" fill="#166534" font-size="26" font-weight="700">为什么这 10 秒手捂检查不能省？</text>
  <text x="98" y="932" fill="#191919" font-size="22">它是零风险验证「热床热敏 ↔ M8P THB(PB1) ↔ Klipper 温度曲线」全链路是否一一对应的唯一办法。</text>
  <text x="98" y="982" fill="#15803D" font-size="22" font-weight="700">确认室温与手捂升温都正常后，再放心地进第 9 步开始加热！</text>
</svg>""",

    "svg_bed_pid": """<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="40" y="34" width="1520" height="72" rx="6" fill="#191919"/>
  <text x="800" y="80" text-anchor="middle" fill="#FFF" font-size="28" font-weight="700">热床两步通电验收：40 °C 20 秒首热 → 60 °C PID 自动整定</text>

  <rect x="60" y="140" width="710" height="520" rx="8" fill="#FFFFFF" stroke="#E96A26" stroke-width="3.5"/>
  <circle cx="106" cy="188" r="24" fill="#E96A26"/><text x="106" y="197" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">1</text>
  <text x="144" y="196" fill="#E96A26" font-size="25" font-weight="700">Stage 1：BED_HEAT_40（盯紧前 20 秒）</text>
  <text x="95" y="264" fill="#191919" font-size="22">① 确认热床表面无电线、纸片或杂物。</text>
  <text x="95" y="316" fill="#DC2626" font-size="22" font-weight="700">② 一只手悬停在桌面 220V 红色急停上方！</text>
  <text x="95" y="368" fill="#191919" font-size="22">③ 发送 BED_HEAT_40（已限功率 max_power: 0.85）。</text>
  <text x="95" y="420" fill="#191919" font-size="22">④ 看功率跳至 ~85%、温度稳步爬升、无异味。</text>
  <rect x="95" y="476" width="640" height="142" rx="6" fill="#FFF7ED" stroke="#FDBA74" stroke-width="2"/>
  <text x="125" y="528" fill="#9A3412" font-size="22" font-weight="700">如果 20 秒不升温或闻到焦糊味：</text>
  <text x="125" y="576" fill="#191919" font-size="21">立刻点 BED_OFF（或直接拍下桌面 220V 急停）！</text>

  <rect x="830" y="140" width="710" height="520" rx="8" fill="#FFFFFF" stroke="#15803D" stroke-width="3.5"/>
  <circle cx="876" cy="188" r="24" fill="#15803D"/><text x="876" y="197" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">2</text>
  <text x="914" y="196" fill="#15803D" font-size="25" font-weight="700">Stage 2：BED_PID_60（约 4–8 分钟）</text>
  <text x="865" y="264" fill="#191919" font-size="22">① 发送 BED_PID_60，等待 Klipper 自动控温。</text>
  <text x="865" y="316" fill="#191919" font-size="22">② 热床会自动升到 60 °C 上下震荡 5 个周期。</text>
  <text x="865" y="368" fill="#191919" font-size="22">③ 期间不要用手摸金属板（60 °C 烫手）也别扇风。</text>
  <text x="865" y="420" fill="#1D4ED8" font-size="22" font-weight="700">④ 跑完抄下控制台输出的 pid_Kp / pid_Ki / pid_Kd。</text>
  <rect x="865" y="476" width="640" height="142" rx="6" fill="#ECFDF5" stroke="#86EFAC" stroke-width="2"/>
  <text x="895" y="528" fill="#166534" font-size="22" font-weight="700">不需要点 SAVE_CONFIG：</text>
  <text x="895" y="576" fill="#191919" font-size="21">把 3 个数填进左边卡片即可，最后统一回滚。</text>

  <rect x="60" y="700" width="1480" height="340" rx="8" fill="#111827"/>
  <text x="100" y="758" fill="#FBBF24" font-size="24" font-weight="700">PID 结束时控制台长这样（抄写这 3 个数字到左栏）</text>
  <text x="100" y="822" fill="#34D399" font-family="Cascadia Mono,monospace" font-size="23">PID parameters: pid_Kp=54.321 pid_Ki=1.234 pid_Kd=598.765</text>
  <text x="100" y="882" fill="#9CA3AF" font-family="Cascadia Mono,monospace" font-size="20">The SAVE_CONFIG command will update the printer config file... (台架测试不必 SAVE_CONFIG)</text>
  <text x="100" y="950" fill="#E5E7EB" font-size="22">抄好 Kp / Ki / Kd 后，PID 结束会自动关闭热床；直接点「下一步」进入安全退温与回滚。</text>
</svg>""",

    "svg_rollback": """<svg viewBox="0 0 1600 1100" xmlns="http://www.w3.org/2000/svg">
  <rect width="1600" height="1100" fill="#F5F4F0"/>
  <rect x="40" y="34" width="1520" height="72" rx="6" fill="#191919"/>
  <text x="800" y="80" text-anchor="middle" fill="#FFF" font-size="28" font-weight="700">收官三步：降温 &lt; 45 °C → 一键回滚 → 导出 .json 发回对话</text>

  <rect x="60" y="150" width="460" height="470" rx="8" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="3.5"/>
  <circle cx="108" cy="200" r="24" fill="#1D4ED8"/><text x="108" y="209" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">1</text>
  <text x="148" y="208" fill="#1D4ED8" font-size="25" font-weight="700">先退温再操作</text>
  <text x="92" y="280" fill="#191919" font-size="22">• 确认 BED_OFF 已执行</text>
  <text x="92" y="335" fill="#191919" font-size="22">• 等热床自然降到 &lt; 45 °C</text>
  <text x="92" y="390" fill="#191919" font-size="22">• 确认手背轻触不烫手</text>
  <rect x="92" y="460" width="396" height="120" rx="6" fill="#EFF6FF" stroke="#93C5FD" stroke-width="2"/>
  <text x="290" y="528" text-anchor="middle" fill="#1E40AF" font-size="21" font-weight="700">保留主板通电做下一步回滚</text>

  <rect x="570" y="150" width="460" height="470" rx="8" fill="#FFFFFF" stroke="#15803D" stroke-width="3.5"/>
  <circle cx="618" cy="200" r="24" fill="#15803D"/><text x="618" y="209" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">2</text>
  <text x="658" y="208" fill="#15803D" font-size="25" font-weight="700">一键回滚安全占位</text>
  <text x="602" y="280" fill="#191919" font-size="22">• 运行 -Action rollback</text>
  <text x="602" y="335" fill="#191919" font-size="22">• 回到 safe kinematics: none</text>
  <text x="602" y="390" fill="#15803D" font-size="22" font-weight="700">• 看到绿字 Rollback complete</text>
  <rect x="602" y="460" width="396" height="120" rx="6" fill="#ECFDF5" stroke="#86EFAC" stroke-width="2"/>
  <text x="800" y="528" text-anchor="middle" fill="#166534" font-size="21" font-weight="700">回滚完即可放心拔 220V 总电</text>

  <rect x="1080" y="150" width="460" height="470" rx="8" fill="#FFFFFF" stroke="#E96A26" stroke-width="3.5"/>
  <circle cx="1128" cy="200" r="24" fill="#E96A26"/><text x="1128" y="209" text-anchor="middle" fill="#FFF" font-size="22" font-weight="700">3</text>
  <text x="1168" y="208" fill="#E96A26" font-size="25" font-weight="700">导 .json 直接发回</text>
  <text x="1112" y="280" fill="#191919" font-size="22">• 点顶部「导出存档 (.json)」</text>
  <text x="1112" y="335" fill="#191919" font-size="22">• 本页签已自动算好极性 &amp; 功率</text>
  <text x="1112" y="390" fill="#E96A26" font-size="22" font-weight="700">• 把 .json 拖回对话交给我</text>
  <rect x="1112" y="460" width="396" height="120" rx="6" fill="#FFF7ED" stroke="#FDBA74" stroke-width="2"/>
  <text x="1310" y="528" text-anchor="middle" fill="#9A3412" font-size="21" font-weight="700">立即可合成为 R4.0 整机配置！</text>

  <rect x="60" y="660" width="1480" height="380" rx="8" fill="#FFFFFF" stroke="#191919" stroke-width="3"/>
  <text x="100" y="720" fill="#191919" font-size="26" font-weight="700">测完这一轮，整机所有组件就全部验收齐了：</text>
  <text x="100" y="782" fill="#15803D" font-size="23" font-weight="700">✓ 电源 24V + 急停 + 双盒扇（已过）　　✓ 4 轴电机空载 stageB（已过）　　✓ Sprite Pro 202°C 吃丝（已过）</text>
  <text x="100" y="844" fill="#E96A26" font-size="23" font-weight="700">✓ 本轮补齐：4 路 SS-5GL2 限位极性 + 180×180 热床测温与 60 °C PID（+ A2/A5 行程）</text>
  <text x="100" y="920" fill="#1D4ED8" font-size="22" font-weight="700">→ 导出 .json 发回对话后，下一轮直接上机跑 R4.0 整机联调与首圈 PLA 打印！</text>
</svg>""",
}
