"""Test recording schema, 8 live safety gates, endstop polarity & bed max_power auto-calc, and JSON/MD export."""

TEST_SCHEMA = {
    "groups": [
        {
            "id": "cold_and_mech",
            "title": "A. 断电冷检与机械收口（通电前必过）",
            "desc": "先用万用表确认热床无漏电/短路、包死 Sprite Pro TH0 屏蔽丝，并补齐 A5/A2 机械尺寸。",
            "fields": [
                {"key": "E5_plate_to_ntc_OL", "label": "E5-1：热床铝板 ↔ NTC 蜂鸣绝缘", "type": "select", "default": "未测",
                 "options": ["未测", "PASS（OL 不响）", "FAIL（导通报警！）"], "step": "step_02"},
                {"key": "E5_plate_to_heater_OL", "label": "E5-2：热床铝板 ↔ 加热粗线绝缘", "type": "select", "default": "未测",
                 "options": ["未测", "PASS（OL 不响）", "FAIL（导通报警！）"], "step": "step_02"},
                {"key": "E5_bed_ohm", "label": "E5-3：热床粗加热线冷阻 R", "type": "number", "unit": "Ω", "default": "",
                 "placeholder": "既往 4.0（<4.61须限功率）", "step": "step_02"},
                {"key": "E5_ntc_kohm", "label": "E5-4：热床 NTC 室温阻值", "type": "number", "unit": "kΩ", "default": "",
                 "placeholder": "既往 102（预期 60-150）", "step": "step_02"},
                {"key": "s06_mgn_washer", "label": "06S：MGN12H 4 颗螺丝垫片处理", "type": "select", "default": "未核",
                 "options": ["未核", "已垫片", "用 M3×6", "未处理"], "step": "step_03"},
                {"key": "s06_wiggle", "label": "06S：锁紧后手扳零晃动", "type": "select", "default": "未核",
                 "options": ["未核", "PASS（手扳零晃动）", "FAIL（仍有虚紧晃动）"], "step": "step_03"},
                {"key": "s06_xstop_hit", "label": "06S：手推 X 到左端撞片压响 X-12", "type": "select", "default": "未核",
                 "options": ["未核", "PASS（咔哒触发且不硬顶开关壳）", "FAIL（未触发或碰撞）"], "step": "step_03"},
                {"key": "s06_nozzle_6screws", "label": "06S：喷头 M3×16×2 + M3×8×4 已锁", "type": "select", "default": "未核",
                 "options": ["未核", "PASS（6颗齐备且贴平无翘边）", "FAIL（孔位或长度异常）"], "step": "step_03"},
                {"key": "s21_v2_ready", "label": "21_V2 折叠后托架就绪（详见 06S 说明书 STEP 09）", "type": "select", "default": "未核",
                 "options": ["未核", "PASS（已装21_V2并选定滑垫）", "暂未装（待打印）", "FAIL（折展干涉）"], "step": "step_03"},
                {"key": "TH0_shield_insulated", "label": "TH0 银色屏蔽露丝绝缘", "type": "select", "default": "未核",
                 "options": ["未核", "PASS（电工胶带已缠死）", "FAIL（仍有露丝）"], "step": "step_03"},
                {"key": "A5_z_1rev_mm", "label": "A5：Z 丝杆手转 1 圈升降", "type": "number", "unit": "mm", "default": "",
                 "placeholder": "预期 8.0", "step": "step_03"},
                {"key": "A5_x_travel_mm", "label": "A5：X 轴安全行程", "type": "number", "unit": "mm", "default": "",
                 "placeholder": "左限位到右留 3mm", "step": "step_03"},
                {"key": "A5_y_travel_mm", "label": "A5：Y 轴安全行程", "type": "number", "unit": "mm", "default": "",
                 "placeholder": "前限位到后留 3mm", "step": "step_03"},
                {"key": "A2_zmax_L_mm", "label": "A2：Z-12L 触发高度（左）", "type": "number", "unit": "mm", "default": "",
                 "placeholder": "左柱触发时距 PEI 高度", "step": "step_03"},
                {"key": "A2_zmax_R_mm", "label": "A2：Z-12R 触发高度（右）", "type": "number", "unit": "mm", "default": "",
                 "placeholder": "右柱触发时距 PEI 高度", "step": "step_03"},
            ],
        },
        {
            "id": "wiring_and_boot",
            "title": "B. 断电接线核对与 24V 上电探活",
            "desc": "确认限位未碰 +5V、热床电源极性正确、USB-C 与 VUSB 已拔，随后零 SSH 部署测试配置。",
            "fields": [
                {"key": "wiring_endstops_sig_gnd_only", "label": "M1~M4-STOP 只插 SIG+GND（禁 +5V）", "type": "select", "default": "未核",
                 "options": ["未核", "PASS（4路均避开最右+5V）", "FAIL（接线有误）"], "step": "step_04"},
                {"key": "wiring_bed_power_and_thb", "label": "BED-Power(上-下+) / BED-OUT / THB 复核", "type": "select", "default": "未核",
                 "options": ["未核", "PASS（极性无误且VUSB已拔）", "FAIL（待整改）"], "step": "step_05"},
                {"key": "cb1_ip", "label": "当前 CB1 热点 IP", "type": "text", "default": "10.117.16.1",
                 "placeholder": "如 10.117.16.1", "step": "step_06"},
                {"key": "klipper_ready_ok", "label": "deployBedEndstops 部署与状态", "type": "select", "default": "未测",
                 "options": ["未测", "PASS（ready 且 kinematics: none）", "FAIL（报错或超时）"], "step": "step_06"},
                {"key": "cb1_mcu_temp_text", "label": "CB1_CPU / M8P_MCU 静置温度", "type": "text", "default": "",
                 "placeholder": "如 CB1=45.2C / M8P=38.6C", "step": "step_06"},
            ],
        },
        {
            "id": "endstops_live",
            "title": "C. 4 路 SS-5GL2 限位开关按压实测（自动推导 ! 极性）",
            "desc": "在 Mainsail 运行 BED_ENDSTOPS_STATUS 或直接按压微动开关，记下常态与按下瞬间的状态。",
            "fields": [
                {"key": "endstop_x_idle", "label": "X-12 (PF4) 常态", "type": "select", "default": "未测",
                 "options": ["未测", "RELEASED", "PRESSED"], "step": "step_07"},
                {"key": "endstop_x_pressed", "label": "X-12 (PF4) 手按触发", "type": "select", "default": "未测",
                 "options": ["未测", "PRESSED", "RELEASED"], "step": "step_07"},
                {"key": "endstop_y_idle", "label": "Y-12 右前 (PF3) 常态", "type": "select", "default": "未测",
                 "options": ["未测", "RELEASED", "PRESSED"], "step": "step_07"},
                {"key": "endstop_y_pressed", "label": "Y-12 右前 (PF3) 手按触发", "type": "select", "default": "未测",
                 "options": ["未测", "PRESSED", "RELEASED"], "step": "step_07"},
                {"key": "endstop_zl_idle", "label": "Z-12L 左柱 (PF2) 常态", "type": "select", "default": "未测",
                 "options": ["未测", "RELEASED", "PRESSED"], "step": "step_07"},
                {"key": "endstop_zl_pressed", "label": "Z-12L 左柱 (PF2) 手按触发", "type": "select", "default": "未测",
                 "options": ["未测", "PRESSED", "RELEASED"], "step": "step_07"},
                {"key": "endstop_zr_idle", "label": "Z-12R 右柱 (PF1) 常态", "type": "select", "default": "未测",
                 "options": ["未测", "RELEASED", "PRESSED"], "step": "step_07"},
                {"key": "endstop_zr_pressed", "label": "Z-12R 右柱 (PF1) 手按触发", "type": "select", "default": "未测",
                 "options": ["未测", "PRESSED", "RELEASED"], "step": "step_07"},
            ],
        },
        {
            "id": "bed_live_and_rollback",
            "title": "D. 热床测温、40 °C 首热、60 °C PID 与安全回滚",
            "desc": "先手捂确认 THB 读温方向正确，再依次跑 BED_HEAT_40 与 BED_PID_60，最后回滚安全基线。",
            "fields": [
                {"key": "bed_room_temp_c", "label": "PB1 热床室温显示", "type": "number", "unit": "°C", "default": "",
                 "placeholder": "预期 15-35", "step": "step_08"},
                {"key": "bed_hand_warm_ok", "label": "手掌捂热床 10 秒升温", "type": "select", "default": "未测",
                 "options": ["未测", "PASS（读数稳步上升）", "FAIL（不升/倒降/报错）"], "step": "step_08"},
                {"key": "bed_heat_40_ok", "label": "BED_HEAT_40（20 秒首热）", "type": "select", "default": "未测",
                 "options": ["未测", "PASS（稳定升温无异味）", "FAIL（不升温或触发保护）"], "step": "step_09"},
                {"key": "bed_pid_kp", "label": "60 °C PID：Kp", "type": "number", "unit": "", "default": "",
                 "placeholder": "控制台输出的 pid_Kp", "step": "step_09"},
                {"key": "bed_pid_ki", "label": "60 °C PID：Ki", "type": "number", "unit": "", "default": "",
                 "placeholder": "控制台输出的 pid_Ki", "step": "step_09"},
                {"key": "bed_pid_kd", "label": "60 °C PID：Kd", "type": "number", "unit": "", "default": "",
                 "placeholder": "控制台输出的 pid_Kd", "step": "step_09"},
                {"key": "rollback_safe_ok", "label": "降温后 rollback 至 deploySafe", "type": "select", "default": "未测",
                 "options": ["未测", "PASS（已退温且回到 kinematics: none）", "FAIL（未回滚）"], "step": "step_10"},
                {"key": "operator_notes", "label": "现场备注 / 异常现象", "type": "textarea", "default": "",
                 "placeholder": "记录线色、微动安装方向、热床升温速度或异常信息...", "step": "step_10"},
            ],
        },
    ],
    "step_fields": {
        "step_02": ["E5_plate_to_ntc_OL", "E5_plate_to_heater_OL", "E5_bed_ohm", "E5_ntc_kohm"],
        "step_03": ["s06_mgn_washer", "s06_wiggle", "s06_xstop_hit", "s06_nozzle_6screws", "s21_v2_ready", "TH0_shield_insulated", "A5_z_1rev_mm", "A5_x_travel_mm", "A5_y_travel_mm", "A2_zmax_L_mm", "A2_zmax_R_mm"],
        "step_04": ["wiring_endstops_sig_gnd_only"],
        "step_05": ["wiring_bed_power_and_thb"],
        "step_06": ["cb1_ip", "klipper_ready_ok", "cb1_mcu_temp_text"],
        "step_07": [
            "endstop_x_idle", "endstop_x_pressed",
            "endstop_y_idle", "endstop_y_pressed",
            "endstop_zl_idle", "endstop_zl_pressed",
            "endstop_zr_idle", "endstop_zr_pressed",
        ],
        "step_08": ["bed_room_temp_c", "bed_hand_warm_ok"],
        "step_09": ["bed_heat_40_ok", "bed_pid_kp", "bed_pid_ki", "bed_pid_kd"],
        "step_10": ["rollback_safe_ok", "operator_notes"],
    },
}

ARCHIVE_CSS = """
.tab-badge { display:inline-block; margin-left:5px; padding:1px 6px; border-radius:9px; font-family:var(--font-mono); font-size:11px; background:#E5E7EB; color:var(--ink); font-weight:700; }
.tab-btn.active .tab-badge { background:var(--accent); color:#FFF; }
.step-quicklog { background:var(--bg-card); border:1.5px solid #0284C7; border-radius:var(--radius); padding:10px 12px; }
.step-quicklog-hdr { display:flex; justify-content:space-between; align-items:center; font-size:12px; font-weight:700; color:#0369A1; margin-bottom:8px; border-bottom:1px solid #E0F2FE; padding-bottom:5px; gap:8px; }
.ql-row { display:flex; flex-direction:column; gap:3px; margin-bottom:8px; }
.ql-row:last-child { margin-bottom:0; }
.ql-label { font-size:12px; font-weight:600; color:var(--ink); display:flex; justify-content:space-between; }
.field-ctrl { width:100%; border:1px solid var(--line-strong); border-radius:var(--radius); padding:6px 8px; font-family:inherit; font-size:12.5px; background:#FFF; color:var(--ink); }
.field-ctrl:focus { outline:2px solid rgba(233,106,38,.35); border-color:var(--accent); }
.field-num-wrap { display:flex; align-items:center; gap:6px; }
.field-unit { font-family:var(--font-mono); font-size:12px; color:var(--ink-2); white-space:nowrap; }
.cmd-card { background:#111827; color:#F9FAFB; border:1px solid #1F2937; border-radius:var(--radius); padding:10px 12px; }
.cmd-card-hdr { display:flex; justify-content:space-between; align-items:center; font-size:11.5px; font-weight:700; color:#FBBF24; margin-bottom:8px; }
.cmd-item { display:flex; flex-direction:column; gap:4px; margin-bottom:8px; }
.cmd-item:last-child { margin-bottom:0; }
.cmd-item-top { display:flex; justify-content:space-between; align-items:center; gap:8px; font-size:11.5px; color:#D1D5DB; }
.cmd-code { background:#030712; border:1px solid #374151; border-radius:2px; padding:6px 8px; font-family:var(--font-mono); font-size:11.5px; line-height:1.45; color:#93C5FD; white-space:pre-wrap; word-break:break-all; margin:0; }
.btn-copy-cmd { background:#1F2937; color:#FFF; border:1px solid #4B5563; padding:2px 8px; font-size:11px; border-radius:2px; flex-shrink:0; }
.btn-copy-cmd:hover:not(:disabled) { background:var(--accent); border-color:var(--accent); color:#FFF; }
.log-hero { display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:14px; }
.archive-actions { display:flex; flex-wrap:wrap; gap:8px; align-items:center; }
.btn-danger-outline { border-color:#DC2626; color:#B91C1C; background:#FFF; }
.btn-danger-outline:hover:not(:disabled) { background:#DC2626; color:#FFF; }
.gate-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(250px,1fr)); gap:10px; }
.gate-pill { border:1px solid var(--line); border-left:4px solid var(--ink-3); border-radius:var(--radius); padding:10px 12px; background:var(--bg-paper); }
.gate-pill.pass { background:var(--ok-bg); border-color:#86EFAC; border-left-color:var(--ok); }
.gate-pill.warn { background:var(--warn-bg); border-color:var(--warn-line); border-left-color:var(--warn); }
.gate-pill.fail { background:#FEF2F2; border-color:#FCA5A5; border-left-color:#DC2626; }
.gate-title { display:flex; justify-content:space-between; align-items:center; font-size:13px; font-weight:700; margin-bottom:4px; gap:6px; }
.gate-state { font-family:var(--font-mono); font-size:11px; padding:1px 6px; border-radius:2px; background:#FFF; border:1px solid currentColor; }
.gate-pill.pass .gate-state { color:var(--ok); }
.gate-pill.warn .gate-state { color:var(--warn); }
.gate-pill.fail .gate-state { color:#DC2626; }
.gate-detail { font-size:12px; color:var(--ink-2); line-height:1.4; }
.log-form-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:12px 16px; }
.preview-box { background:#111827; color:#E5E7EB; font-family:var(--font-mono); font-size:12px; line-height:1.5; padding:14px 16px; border-radius:var(--radius); overflow:auto; max-height:420px; white-space:pre; margin:0; }
.toast-banner { position:fixed; right:22px; bottom:22px; z-index:120; background:var(--ink); color:#FFF; padding:10px 16px; border-radius:var(--radius); font-size:13px; border-left:4px solid var(--accent); box-shadow:0 8px 24px rgba(0,0,0,.22); opacity:0; transform:translateY(10px); pointer-events:none; transition:opacity 140ms ease, transform 140ms ease; }
.toast-banner.show { opacity:1; transform:translateY(0); }
"""

ARCHIVE_VIEW_HTML = """
  <section id="view-log" class="view-panel">
    <div class="bom-wrap">
      <div class="section-block">
        <div class="log-hero">
          <div>
            <h2 class="section-title">联测前组件实测存档与一键回传控制台</h2>
            <p class="section-sub" style="margin-bottom:0">每一步左栏填写的测量值会自动同步到这里并保存在浏览器本地。全部测完点 <strong>导出测试存档（.json）</strong> 发回对话，即可直接生成整机联调 <code>printer.cfg</code>。</p>
          </div>
          <div class="archive-actions">
            <button id="btn-export-json" class="btn-accent" type="button">导出测试存档（.json · 首推发我）</button>
            <button id="btn-export-md" type="button">导出汇报（.md）</button>
            <button id="btn-copy-ai" type="button">一键复制给 AI（YAML+配置片段）</button>
            <button id="btn-import-json" type="button">导入已有存档（.json）</button>
            <button id="btn-reset-log" class="btn-danger-outline" type="button">清空记录</button>
            <input id="file-import-json" type="file" accept=".json,application/json" style="display:none"/>
          </div>
        </div>
      </div>
      <div class="section-block">
        <h2 class="section-title">8 项自动安全门禁 &amp; 限位极性 / 热床参数自动推导</h2>
        <p class="section-sub" id="overall-gate-sub">填写冷阻、限位按压与热床 PID 后将自动推导 Klipper endstop_pin 极性与 max_power。</p>
        <div class="gate-grid" id="gate-summary-grid"></div>
      </div>
      <div id="log-form-sections"></div>
      <div class="section-block">
        <div class="bom-controls" style="margin-bottom:10px">
          <div>
            <h2 class="section-title" style="margin-bottom:2px">即将导出 / 复制的回传数据包 &amp; 推荐 Klipper 片段</h2>
            <p class="section-sub" style="margin:0">下面内容与导出的 <code>.md</code> / 一键复制文本完全一致；推荐点上方橙色按钮导出 <code>.json</code> 回传。</p>
          </div>
        </div>
        <pre class="preview-box" id="archive-preview"></pre>
      </div>
    </div>
  </section>
"""
