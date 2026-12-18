"""Test recording schema, live safety-gate evaluator, and single-file archive export/import for 06S manual."""

TEST_SCHEMA = {
    "groups": [
        {
            "id": "route_and_print",
            "title": "A. 打印路线与 06C 试配记录",
            "desc": "确认采用一体滑车 06S 或 06B 兜底，记录 5 分钟试配片验证结果与 PETG 实际称重。",
            "fields": [
                {"key": "chosen_route", "label": "实际选用装机路线", "type": "select", "default": "06S 一体滑车（主选）",
                 "options": ["06S 一体滑车（主选）", "06B 转接板（兜底）"], "step": "step_03"},
                {"key": "gauge_06c_result", "label": "06C 六孔试配片测试", "type": "select", "default": "未测",
                 "options": ["未测", "PASS（6孔全顺畅）", "局部偏紧", "跳过直打06S"], "step": "step_02"},
                {"key": "gauge_06c_notes", "label": "06C 偏紧/异常说明", "type": "text", "default": "",
                 "placeholder": "如某孔偏紧填孔名与偏几毫米，无则留空", "step": "step_02"},
                {"key": "print_material", "label": "06S 打印耗材", "type": "select", "default": "PETG",
                 "options": ["PETG", "ABS/ASA", "其他"], "step": "step_03"},
                {"key": "print_weight_g", "label": "06S 实称重量", "type": "number", "unit": "g", "default": "",
                 "placeholder": "约 30-35", "step": "step_03"},
                {"key": "holes_cleared", "label": "10 孔支撑与清孔核验", "type": "select", "default": "未核",
                 "options": ["未核", "已清通全部10孔"], "step": "step_03"},
            ],
        },
        {
            "id": "assembly_checks",
            "title": "B. 机械装机与绝缘防呆门禁",
            "desc": "每步装完顺手勾选，防止漏锁 MGN12H、混用长螺丝或遗漏 TH0 屏蔽丝绝缘。",
            "fields": [
                {"key": "mgn12h_flush", "label": "MGN12H 4 颗螺丝沉平", "type": "select", "default": "未核",
                 "options": ["未核", "PASS（4颗沉平无凸起）", "FAIL（有凸起）"], "step": "step_05"},
                {"key": "belt_and_x12_ok", "label": "同步带松紧 & X-12 触发", "type": "select", "default": "未核",
                 "options": ["未核", "PASS（顺滑且X-12清脆响）", "FAIL（卡阻或未压响）"], "step": "step_06"},
                {"key": "sprite_6screws_ok", "label": "Sprite Pro 6 颗螺丝紧固", "type": "select", "default": "未核",
                 "options": ["未核", "PASS（下2×M3×16+上4×M3×8全紧且◎贴平）", "FAIL（孔位或螺丝异常）"], "step": "step_08"},
                {"key": "b21_installed", "label": "21_V2 左右后托架 8×M5 锁固", "type": "select", "default": "未核",
                 "options": ["未核", "PASS（抗剪键落槽+8套M5×10锁实）", "暂未装（待打印）", "FAIL（松动或干涉03柱顶座）"], "step": "step_09"},
                {"key": "b21_shim_selected", "label": "21_V2 选定顶面调高滑垫档位", "type": "select", "default": "未测",
                 "options": ["未测", "1凹口（99 mm）", "2凹口（100 mm 基准）", "3凹口（101 mm）", "暂未装"], "step": "step_09"},
                {"key": "b21_fold_retract_ok", "label": "21_V2 后倒落座 & 滑轨收拢复核", "type": "select", "default": "未核",
                 "options": ["未核", "PASS（双侧平贴+收拢顺滑+前铰已锁）", "暂未装（待打印）", "FAIL（托空/顶翘/刮蹭）"], "step": "step_09"},
                {"key": "th0_shield_insulated", "label": "TH0 银色屏蔽露丝绝缘", "type": "select", "default": "未核",
                 "options": ["未核", "PASS（电工胶带已缠死）", "FAIL（未包绝缘）"], "step": "step_10"},
                {"key": "hinge_arc_ok", "label": "折叠铰链圆弧线束", "type": "select", "default": "未核",
                 "options": ["未核", "PASS（铰链圆弧≥35mm不拉扯）", "FAIL（线束偏紧）"], "step": "step_10"},
                {"key": "manual_xyz_clearance_ok", "label": "断电手推 X/Y 极限避让", "type": "select", "default": "未核",
                 "options": ["未核", "PASS（X/Y手推全行程不撞立柱）", "FAIL（有干涉）"], "step": "step_10"},
                {"key": "nozzle_touch_z_margin_mm", "label": "喷嘴触床时 Z 滑块余量", "type": "number", "unit": "mm", "default": "",
                 "placeholder": "理论 ~14.5", "step": "step_10"},
            ],
        },
        {
            "id": "host_and_electrics_measured",
            "title": "C. 首次通电联调前主机与热床冷测（填完即导存档）",
            "desc": "补齐 A5、A2、E5 与限位驱动核对，导出的 .json 文件直接发回即可生成整机 Klipper 配置。",
            "fields": [
                {"key": "A5_z_1rev_mm", "label": "A5：Z 丝杆手转整 1 圈升降", "type": "number", "unit": "mm", "default": "",
                 "placeholder": "预期 8.0", "step": "step_11"},
                {"key": "A5_x_travel_mm", "label": "A5：装头后 X 安全行程", "type": "number", "unit": "mm", "default": "",
                 "placeholder": "左限位到右留3mm", "step": "step_11"},
                {"key": "A5_y_travel_mm", "label": "A5：热床 Y 安全行程", "type": "number", "unit": "mm", "default": "",
                 "placeholder": "前限位到后留3mm", "step": "step_11"},
                {"key": "A2_ref_point", "label": "A2：Z 上限位测量基准", "type": "select", "default": "喷嘴尖 → PEI钢板",
                 "options": ["喷嘴尖 → PEI钢板", "06S底边 → PEI钢板"], "step": "step_11"},
                {"key": "A2_zmax_L_mm", "label": "A2：Z-12L 触发高度（左）", "type": "number", "unit": "mm", "default": "",
                 "placeholder": "左侧实测", "step": "step_11"},
                {"key": "A2_zmax_R_mm", "label": "A2：Z-12R 触发高度（右）", "type": "number", "unit": "mm", "default": "",
                 "placeholder": "右侧实测", "step": "step_11"},
                {"key": "E5_bed_plate_to_ntc_OL", "label": "E5：热床铝板 ↔ NTC 蜂鸣绝缘", "type": "select", "default": "未测",
                 "options": ["未测", "PASS（OL 不响）", "FAIL（导通报警！）"], "step": "step_11"},
                {"key": "E5_bed_heater_ohm", "label": "E5：热床粗加热线冷阻 R", "type": "number", "unit": "Ω", "default": "",
                 "placeholder": "如 4.8；<4.61须限功率", "step": "step_11"},
                {"key": "endstops_and_drivers_ok", "label": "4 路限位 & UART帽 & M04轴位", "type": "select", "default": "未核",
                 "options": ["未核", "PASS（4限位已接+UART帽已拔+M04在Y）", "FAIL（有缺项）"], "step": "step_11"},
                {"key": "operator_notes", "label": "现场备注 / 异常现象", "type": "textarea", "default": "",
                 "placeholder": "现场遇到的问题、异响、孔位偏差或需要调整的事项...", "step": "step_11"},
            ],
        },
    ],
    "step_fields": {
        "step_02": ["gauge_06c_result", "gauge_06c_notes"],
        "step_03": ["chosen_route", "print_material", "print_weight_g", "holes_cleared"],
        "step_05": ["mgn12h_flush"],
        "step_06": ["belt_and_x12_ok"],
        "step_08": ["sprite_6screws_ok"],
        "step_09": ["b21_installed", "b21_shim_selected", "b21_fold_retract_ok"],
        "step_10": ["th0_shield_insulated", "hinge_arc_ok", "manual_xyz_clearance_ok", "nozzle_touch_z_margin_mm"],
        "step_11": [
            "A5_z_1rev_mm", "A5_x_travel_mm", "A5_y_travel_mm",
            "A2_ref_point", "A2_zmax_L_mm", "A2_zmax_R_mm",
            "E5_bed_plate_to_ntc_OL", "E5_bed_heater_ohm",
            "endstops_and_drivers_ok", "operator_notes",
        ],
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
.log-hero { display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:14px; }
.archive-actions { display:flex; flex-wrap:wrap; gap:8px; align-items:center; }
.btn-danger-outline { border-color:#DC2626; color:#B91C1C; background:#FFF; }
.btn-danger-outline:hover:not(:disabled) { background:#DC2626; color:#FFF; }
.gate-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); gap:10px; }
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
.preview-box { background:#111827; color:#E5E7EB; font-family:var(--font-mono); font-size:12px; line-height:1.5; padding:14px 16px; border-radius:var(--radius); overflow:auto; max-height:380px; white-space:pre; margin:0; }
.toast-banner { position:fixed; right:22px; bottom:22px; z-index:120; background:var(--ink); color:#FFF; padding:10px 16px; border-radius:var(--radius); font-size:13px; border-left:4px solid var(--accent); box-shadow:0 8px 24px rgba(0,0,0,.22); opacity:0; transform:translateY(10px); pointer-events:none; transition:opacity 140ms ease, transform 140ms ease; }
.toast-banner.show { opacity:1; transform:translateY(0); }
"""

ARCHIVE_VIEW_HTML = """
  <section id="view-log" class="view-panel">
    <div class="bom-wrap">
      <div class="section-block">
        <div class="log-hero">
          <div>
            <h2 class="section-title">实测存档与一键回传控制台（填完导出一份文件即可）</h2>
            <p class="section-sub" style="margin-bottom:0">你在分步装机页填写的每项检查与测量数都会实时汇总到这里并自动保存在浏览器本地。全部测完点 <strong>导出测试存档（.json）</strong>，把下载的单个文件直接拖回对话即可。</p>
          </div>
          <div class="archive-actions">
            <button id="btn-export-json" class="btn-accent" type="button">导出测试存档（.json · 首推发我）</button>
            <button id="btn-export-md" type="button">导出汇报（.md）</button>
            <button id="btn-copy-ai" type="button">一键复制给 AI（YAML+摘要）</button>
            <button id="btn-import-json" type="button">导入已有存档（.json）</button>
            <button id="btn-reset-log" class="btn-danger-outline" type="button">清空记录</button>
            <input id="file-import-json" type="file" accept=".json,application/json" style="display:none"/>
          </div>
        </div>
      </div>
      <div class="section-block">
        <h2 class="section-title">自动安全门禁 &amp; Klipper 参数预估</h2>
        <p class="section-sub" id="overall-gate-sub">填写 A5 / A2 / E5 后将自动校验 Z 导程、双 Z 找平差、热床绝缘与限功率系数。</p>
        <div class="gate-grid" id="gate-summary-grid"></div>
      </div>
      <div id="log-form-sections"></div>
      <div class="section-block">
        <div class="bom-controls" style="margin-bottom:10px">
          <div>
            <h2 class="section-title" style="margin-bottom:2px">即将导出 / 复制的回传数据包预览</h2>
            <p class="section-sub" style="margin:0">下面内容与导出的 <code>.md</code> / 复制文本完全一致；推荐直接点上方橙色按钮导出 <code>.json</code> 文件回传。</p>
          </div>
        </div>
        <pre class="preview-box" id="archive-preview"></pre>
      </div>
    </div>
  </section>
"""

ARCHIVE_JS = r"""
  const STORAGE_LOG = "foldmix_sprite_06s_install_v1_log";
  const LOG_SCHEMA = DATA.test_schema;
  const LOG_FIELD_META = {};
  const LOG_DEFAULTS = {};
  LOG_SCHEMA.groups.forEach(g => g.fields.forEach(f => {
    LOG_FIELD_META[f.key] = { ...f, group: g.id };
    LOG_DEFAULTS[f.key] = f.default !== undefined ? f.default : "";
  }));
  let testLog = { ...LOG_DEFAULTS, ...JSON.parse(localStorage.getItem(STORAGE_LOG) || "{}") };
  let toastTimer = null;

  function showToast(msg) {
    const el = document.getElementById("toast-banner");
    if (!el) return;
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 2600);
  }
  function saveLogState() {
    localStorage.setItem(STORAGE_LOG, JSON.stringify(testLog));
  }
  function isFieldFilled(f, val) {
    const s = String(val === undefined || val === null ? "" : val).trim();
    if (!s || s === "未测" || s === "未核") return false;
    return true;
  }
  function numVal(key) {
    const raw = String(testLog[key] ?? "").trim();
    if (!raw) return null;
    const n = Number(raw);
    return Number.isFinite(n) ? n : null;
  }
  function evalCheckStatus(val) {
    const s = String(val || "");
    if (s.startsWith("PASS")) return "pass";
    if (s.startsWith("FAIL")) return "fail";
    return "pending";
  }
  function evaluateTestState() {
    const zRev = numVal("A5_z_1rev_mm");
    let gZ = { id: "z_lead", title: "Z 丝杆导程 (A5)", state: "pending", label: "待测", detail: "手转 1 圈预期 8.0 mm" };
    if (zRev !== null) {
      if (zRev >= 7.5 && zRev <= 8.5) gZ = { ...gZ, state: "pass", label: "PASS", detail: `实测 ${zRev} mm/rev（匹配 rotation_distance: 8）` };
      else gZ = { ...gZ, state: "warn", label: "需改配置", detail: `实测 ${zRev} mm/rev 偏离 8.0！联调前须改 Klipper rotation_distance` };
    }
    const zL = numVal("A2_zmax_L_mm"), zR = numVal("A2_zmax_R_mm");
    let gDualZ = { id: "dual_z", title: "双 Z 上限位找平 (A2)", state: "pending", label: "待测", detail: "摇到顶触发 Z-12L/R 后量左右高度" };
    let zDiff = null;
    if (zL !== null && zR !== null) {
      zDiff = Math.round(Math.abs(zL - zR) * 100) / 100;
      if (zDiff <= 1.5) gDualZ = { ...gDualZ, state: "pass", label: "PASS", detail: `左 ${zL} / 右 ${zR} mm（差 ${zDiff} mm ≤ 1.5）` };
      else gDualZ = { ...gDualZ, state: "warn", label: "偏斜告警", detail: `左右高差 ${zDiff} mm > 1.5 mm，先调平横梁再设 position_endstop` };
    } else if (zL !== null || zR !== null) {
      gDualZ = { ...gDualZ, state: "warn", label: "缺另一侧", detail: `仅记录单侧（左=${zL ?? "空"} / 右=${zR ?? "空"}）` };
    }
    const bedIns = String(testLog.E5_bed_plate_to_ntc_OL || "未测");
    let gBedIns = { id: "bed_ins", title: "热床铝板绝缘 (E5)", state: "pending", label: "待测", detail: "蜂鸣档点铝板螺孔 ↔ NTC 须 OL 不响" };
    if (bedIns.startsWith("PASS")) gBedIns = { ...gBedIns, state: "pass", label: "PASS", detail: "铝板 ↔ NTC 绝缘（OL 不响）" };
    else if (bedIns.startsWith("FAIL")) gBedIns = { ...gBedIns, state: "fail", label: "禁通电！", detail: "检测到导通漏电！严禁通电，必须立刻排查热床焊盘与螺孔绝缘" };

    const bedOhm = numVal("E5_bed_heater_ohm");
    let bedPower = null, bedMaxPower = null;
    let gBedR = { id: "bed_res", title: "热床冷阻与功率门禁 (E5)", state: "pending", label: "待测", detail: "测热床粗线电阻；< 4.61 Ω 须下调 max_power" };
    if (bedOhm !== null && bedOhm > 0) {
      bedPower = Math.round((576 / bedOhm) * 10) / 10;
      if (bedOhm < 1.5) {
        gBedR = { ...gBedR, state: "fail", label: "疑似短路！", detail: `R=${bedOhm} Ω（24V 功耗 ${bedPower} W），严禁通电！` };
      } else if (bedOhm < 4.61) {
        bedMaxPower = Math.min(1.0, Math.round((125 / bedPower) * 100) / 100);
        gBedR = { ...gBedR, state: "warn", label: "须限功率", detail: `R=${bedOhm} Ω（24V≈${bedPower} W > 125 W），须设 max_power: ${bedMaxPower}` };
      } else {
        bedMaxPower = 1.0;
        gBedR = { ...gBedR, state: "pass", label: "PASS", detail: `R=${bedOhm} Ω（24V≈${bedPower} W ≤ 125 W，max_power 可设为 1.0）` };
      }
    }
    const mechKeys = ["mgn12h_flush", "belt_and_x12_ok", "sprite_6screws_ok", "th0_shield_insulated", "hinge_arc_ok", "manual_xyz_clearance_ok", "endstops_and_drivers_ok"];
    const b21Keys = ["b21_installed", "b21_fold_retract_ok"];
    let mPass = 0, mFail = 0, b21Pass = 0, b21Deferred = 0;
    mechKeys.forEach(k => { const st = evalCheckStatus(testLog[k]); if (st === "pass") mPass++; else if (st === "fail") mFail++; });
    b21Keys.forEach(k => {
      const v = String(testLog[k] || "未核");
      const st = evalCheckStatus(v);
      if (st === "pass") { mPass++; b21Pass++; }
      else if (st === "fail") mFail++;
      else if (v.startsWith("暂未装")) b21Deferred++;
    });
    const mechTotal = mechKeys.length + b21Keys.length;
    const coreMechDone = mechKeys.every(k => evalCheckStatus(testLog[k]) === "pass");
    const b21Note = b21Deferred > 0 ? "（含 21_V2 暂未装，不阻断上电）" : "";
    let gMech = { id: "mech_safety", title: "装机与绝缘 9 项安全核验", state: mFail > 0 ? "fail" : (mPass === mechTotal ? "pass" : "warn"),
      label: mFail > 0 ? `${mFail} 项 FAIL` : `${mPass}/${mechTotal}`,
      detail: mFail > 0 ? "存在装机、21_V2 干涉或绝缘 FAIL 项，通电前必须整改！" : `已通过 ${mPass}/${mechTotal} 项${b21Note}` };
    if (mPass === 0 && mFail === 0 && b21Deferred === 0) gMech = { ...gMech, state: "pending", label: `0/${mechTotal}`, detail: "可在第 5–11 步左栏逐项勾选" };

    const totalFields = Object.keys(LOG_FIELD_META).length;
    const filledFields = Object.keys(LOG_FIELD_META).filter(k => isFieldFilled(LOG_FIELD_META[k], testLog[k])).length;
    const gProg = { id: "progress", title: "总体进度与记录完整度", state: filledFields === totalFields && doneSteps.size === DATA.steps.length ? "pass" : "pending",
      label: `步骤 ${doneSteps.size}/${DATA.steps.length}`, detail: `已记录 ${filledFields}/${totalFields} 项字段 · BOM 已备齐 ${bomChecked.size}/${DATA.parts.length}` };

    const gates = [gZ, gDualZ, gBedIns, gBedR, gMech, gProg];
    const hasFail = gates.some(g => g.state === "fail");
    const hasWarn = gates.some(g => g.state === "warn");
    const allCoreDone = [gZ, gDualZ, gBedIns, gBedR].every(g => g.state === "pass" || g.state === "warn") && coreMechDone && b21Keys.every(k => evalCheckStatus(testLog[k]) === "pass" || String(testLog[k] || "").startsWith("暂未装"));
    const overallStatus = hasFail ? "BLOCKED_DO_NOT_POWER_ON" : (allCoreDone ? (hasWarn ? "READY_WITH_WARNINGS" : "READY_FOR_COMMISSIONING") : "IN_PROGRESS");
    return {
      gates, overallStatus, filledFields, totalFields,
      klipper_auto_calc: {
        z_rotation_distance_ok: zRev !== null ? (zRev >= 7.5 && zRev <= 8.5) : null,
        dual_z_diff_mm: zDiff,
        bed_power_24v_w: bedPower,
        bed_max_power_suggested: bedMaxPower,
      },
    };
  }
  function buildArchivePayload() {
    const evalRes = evaluateTestState();
    const pick = gid => Object.fromEntries(LOG_SCHEMA.groups.find(g => g.id === gid).fields.map(f => [f.key, testLog[f.key] ?? ""]));
    return {
      schema: "foldmix_06s_install_report_v1",
      manual_version: "06S_v3_with_21V2",
      exported_at: new Date().toISOString(),
      overall_status: evalRes.overallStatus,
      summary: {
        steps_done: doneSteps.size,
        steps_total: DATA.steps.length,
        bom_checked: bomChecked.size,
        bom_total: DATA.parts.length,
        fields_filled: evalRes.filledFields,
        fields_total: evalRes.totalFields,
      },
      route_and_print: pick("route_and_print"),
      assembly_checks: pick("assembly_checks"),
      host_and_electrics_measured: pick("host_and_electrics_measured"),
      klipper_auto_calc: evalRes.klipper_auto_calc,
      gates: evalRes.gates.map(g => ({ id: g.id, title: g.title, state: g.state, label: g.label, detail: g.detail })),
      completed_steps: [...doneSteps],
      bom_checked: [...bomChecked],
    };
  }
  function yamlVal(v) {
    if (v === null || v === undefined || v === "") return "null";
    if (typeof v === "number" || typeof v === "boolean") return String(v);
    return JSON.stringify(String(v));
  }
  function buildMarkdownReport(payload) {
    const h = payload.host_and_electrics_measured;
    const a = payload.assembly_checks;
    const r = payload.route_and_print;
    const k = payload.klipper_auto_calc;
    const yamlBlock = [
      "host_06s_install_archive:",
      `  exported_at: ${yamlVal(payload.exported_at)}`,
      `  overall_status: ${yamlVal(payload.overall_status)}`,
      `  chosen_route: ${yamlVal(r.chosen_route)}`,
      `  gauge_06c_result: ${yamlVal(r.gauge_06c_result)}`,
      `  gauge_06c_notes: ${yamlVal(r.gauge_06c_notes)}`,
      `  print_material_and_weight_g: [${yamlVal(r.print_material)}, ${numVal("print_weight_g") ?? "null"}]`,
      `  holes_cleared: ${yamlVal(r.holes_cleared)}`,
      `  assembly_mgn12h_flush: ${yamlVal(a.mgn12h_flush)}`,
      `  assembly_belt_and_x12: ${yamlVal(a.belt_and_x12_ok)}`,
      `  assembly_sprite_6screws: ${yamlVal(a.sprite_6screws_ok)}`,
      `  assembly_21v2_installed: ${yamlVal(a.b21_installed)}`,
      `  assembly_21v2_shim: ${yamlVal(a.b21_shim_selected)}`,
      `  assembly_21v2_fold_retract: ${yamlVal(a.b21_fold_retract_ok)}`,
      `  assembly_th0_insulated: ${yamlVal(a.th0_shield_insulated)}`,
      `  assembly_hinge_arc: ${yamlVal(a.hinge_arc_ok)}`,
      `  assembly_xyz_clearance: ${yamlVal(a.manual_xyz_clearance_ok)}`,
      `  nozzle_touch_z_margin_mm: ${numVal("nozzle_touch_z_margin_mm") ?? "null"}`,
      `  A2_ref_point: ${yamlVal(h.A2_ref_point)}`,
      `  A2_Zmax_pei_L_R_mm: [${numVal("A2_zmax_L_mm") ?? "null"}, ${numVal("A2_zmax_R_mm") ?? "null"}]`,
      `  A5_X_Y_travel_and_Z_1rev_mm: [${numVal("A5_x_travel_mm") ?? "null"}, ${numVal("A5_y_travel_mm") ?? "null"}, ${numVal("A5_z_1rev_mm") ?? "null"}]`,
      `  E5_bed_plate_to_ntc_OL: ${yamlVal(h.E5_bed_plate_to_ntc_OL)}`,
      `  E5_bed_heater_ohm: ${numVal("E5_bed_heater_ohm") ?? "null"}`,
      `  endstops_and_drivers_ok: ${yamlVal(h.endstops_and_drivers_ok)}`,
      `  klipper_bed_power_24v_w: ${k.bed_power_24v_w ?? "null"}`,
      `  klipper_bed_max_power_suggested: ${k.bed_max_power_suggested ?? "null"}`,
      `  operator_notes: ${yamlVal(h.operator_notes)}`,
    ].join("\n");
    const gateLines = payload.gates.map(g => `- [${g.label}] ${g.title}：${g.detail}`).join("\n");
    return `# Fold Mix 06S 装机与冷测实测存档\n\n- 导出时间：${payload.exported_at}\n- 综合门禁状态：\`${payload.overall_status}\`\n- 步骤进度：${payload.summary.steps_done}/${payload.summary.steps_total} · 备料：${payload.summary.bom_checked}/${payload.summary.bom_total} · 记录项：${payload.summary.fields_filled}/${payload.summary.fields_total}\n\n## 自动安全门禁结果\n${gateLines}\n\n## 结构化参数块（可直接交回 AI 核验）\n\`\`\`yaml\n${yamlBlock}\n\`\`\`\n`;
  }
  function renderFieldControl(f, compact) {
    const val = testLog[f.key] ?? "";
    let ctrl = "";
    if (f.type === "select") {
      ctrl = `<select class="field-ctrl" data-log-field="${esc(f.key)}">${f.options.map(o => `<option value="${esc(o)}" ${val===o?"selected":""}>${esc(o)}</option>`).join("")}</select>`;
    } else if (f.type === "textarea") {
      ctrl = `<textarea class="field-ctrl" rows="${compact?2:3}" data-log-field="${esc(f.key)}" placeholder="${esc(f.placeholder||"")}">${esc(val)}</textarea>`;
    } else if (f.type === "number") {
      ctrl = `<div class="field-num-wrap"><input class="field-ctrl mono" type="number" step="0.01" data-log-field="${esc(f.key)}" value="${esc(val)}" placeholder="${esc(f.placeholder||"")}"/><span class="field-unit">${esc(f.unit||"")}</span></div>`;
    } else {
      ctrl = `<input class="field-ctrl" type="text" data-log-field="${esc(f.key)}" value="${esc(val)}" placeholder="${esc(f.placeholder||"")}"/>`;
    }
    return `<div class="ql-row"><label class="ql-label"><span>${esc(f.label)}</span></label>${ctrl}</div>`;
  }
  function renderStepQuickLog(stepId) {
    const keys = LOG_SCHEMA.step_fields[stepId];
    if (!keys || !keys.length) return "";
    const rows = keys.map(k => renderFieldControl(LOG_FIELD_META[k], true)).join("");
    return `<div class="step-quicklog"><div class="step-quicklog-hdr"><span>本步测试记录（填完自动同步到总存档）</span><button type="button" data-tab="log" style="padding:2px 8px;font-size:11.5px">去导出存档 →</button></div>${rows}</div>`;
  }
  function renderLogGatesAndPreview() {
    const payload = buildArchivePayload();
    const ev = evaluateTestState();
    const badge = document.getElementById("log-tab-badge");
    if (badge) badge.textContent = `${ev.filledFields}/${ev.totalFields}`;
    const sub = document.getElementById("overall-gate-sub");
    if (sub) {
      const msgMap = {
        BLOCKED_DO_NOT_POWER_ON: "⛔ 检测到 FAIL 高危项（热床短路/漏电或装机未过），严禁上电！先处理标红项。",
        READY_WITH_WARNINGS: "⚠️ 核心测项已收齐，但存在需改配置/偏斜提醒项；导出 .json 发我即可生成对应 Klipper 配置。",
        READY_FOR_COMMISSIONING: "✅ 全部门禁 PASS！导出下方 .json 发我即可直接进入整机通电联调。",
        IN_PROGRESS: `已填 ${ev.filledFields}/${ev.totalFields} 项。可边装机边在每步左栏录入，随时支持导出 .json 存档。`,
      };
      sub.textContent = msgMap[ev.overallStatus];
    }
    const grid = document.getElementById("gate-summary-grid");
    if (grid) {
      grid.innerHTML = ev.gates.map(g => `<div class="gate-pill ${g.state}"><div class="gate-title"><span>${esc(g.title)}</span><span class="gate-state">${esc(g.label)}</span></div><div class="gate-detail">${esc(g.detail)}</div></div>`).join("");
    }
    const prev = document.getElementById("archive-preview");
    if (prev) prev.textContent = buildMarkdownReport(payload);
  }
  function renderLogForm() {
    const host = document.getElementById("log-form-sections");
    if (!host) return;
    host.innerHTML = LOG_SCHEMA.groups.map(g => `<div class="section-block"><h2 class="section-title">${esc(g.title)}</h2><p class="section-sub">${esc(g.desc)}</p><div class="log-form-grid">${g.fields.map(f => renderFieldControl(f, false)).join("")}</div></div>`).join("");
  }
  function renderLogView() {
    renderLogForm();
    renderLogGatesAndPreview();
  }
  function downloadTextFile(filename, content, mime) {
    const blob = new Blob([content], { type: mime + ";charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url; a.download = filename;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  function copyTextSafe(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).catch(() => {
        const ta = document.createElement("textarea");
        ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0";
        document.body.appendChild(ta); ta.select(); document.execCommand("copy"); ta.remove();
      });
    }
    const ta = document.createElement("textarea");
    ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0";
    document.body.appendChild(ta); ta.select(); document.execCommand("copy"); ta.remove();
    return Promise.resolve();
  }
  function exportStamp() {
    const d = new Date(), p = n => String(n).padStart(2, "0");
    return `${d.getFullYear()}${p(d.getMonth()+1)}${p(d.getDate())}_${p(d.getHours())}${p(d.getMinutes())}`;
  }
  function handleExportJson() {
    const payload = buildArchivePayload();
    const fname = `FoldMix_06S_实测存档_${exportStamp()}.json`;
    downloadTextFile(fname, JSON.stringify(payload, null, 2) + "\n", "application/json");
    showToast(`已导出 ${fname}，可直接拖回对话交给我`);
  }
  document.addEventListener("input", e => {
    const fld = e.target.closest("[data-log-field]");
    if (!fld) return;
    const k = fld.getAttribute("data-log-field");
    testLog[k] = fld.value;
    saveLogState();
    document.querySelectorAll(`[data-log-field="${k}"]`).forEach(other => { if (other !== fld) other.value = fld.value; });
    renderLogGatesAndPreview();
  });
  document.addEventListener("change", e => {
    const fld = e.target.closest("[data-log-field]");
    if (!fld) return;
    const k = fld.getAttribute("data-log-field");
    testLog[k] = fld.value;
    saveLogState();
    document.querySelectorAll(`[data-log-field="${k}"]`).forEach(other => { if (other !== fld) other.value = fld.value; });
    renderLogGatesAndPreview();
  });
  document.getElementById("btn-export-json").addEventListener("click", handleExportJson);
  document.getElementById("btn-top-export").addEventListener("click", handleExportJson);
  document.getElementById("btn-export-md").addEventListener("click", () => {
    const fname = `FoldMix_06S_实测汇报_${exportStamp()}.md`;
    downloadTextFile(fname, buildMarkdownReport(buildArchivePayload()), "text/markdown");
    showToast(`已导出 ${fname}`);
  });
  document.getElementById("btn-copy-ai").addEventListener("click", () => {
    copyTextSafe(buildMarkdownReport(buildArchivePayload())).then(() => showToast("已复制 YAML + 安全门禁摘要到剪贴板！"));
  });
  document.getElementById("btn-import-json").addEventListener("click", () => document.getElementById("file-import-json").click());
  document.getElementById("file-import-json").addEventListener("change", e => {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const obj = JSON.parse(String(reader.result || "{}"));
        if (obj.schema && obj.schema !== "foldmix_06s_install_report_v1") throw new Error("存档版本不匹配");
        const merged = { ...LOG_DEFAULTS };
        ["route_and_print", "assembly_checks", "host_and_electrics_measured"].forEach(grp => {
          if (obj[grp] && typeof obj[grp] === "object") {
            Object.entries(obj[grp]).forEach(([k, v]) => { if (k in LOG_FIELD_META) merged[k] = v ?? ""; });
          }
        });
        testLog = merged;
        if (Array.isArray(obj.completed_steps)) doneSteps = new Set(obj.completed_steps.filter(id => DATA.steps.some(s => s.id === id)));
        if (Array.isArray(obj.bom_checked)) bomChecked = new Set(obj.bom_checked.filter(id => partMap[id]));
        saveState(); saveLogState();
        renderCurrentStep(); renderBom(); renderLogView();
        showToast(`已导入存档（恢复 ${Object.keys(merged).filter(k => isFieldFilled(LOG_FIELD_META[k], merged[k])).length} 项记录）`);
      } catch (err) {
        alert("导入失败：" + (err && err.message ? err.message : "JSON 格式无效"));
      }
      e.target.value = "";
    };
    reader.readAsText(file, "utf-8");
  });
  document.getElementById("btn-reset-log").addEventListener("click", () => {
    if (!window.confirm("确定清空所有已填测试数据吗？建议先导出 .json 备份。")) return;
    testLog = { ...LOG_DEFAULTS };
    saveLogState();
    renderCurrentStep(); renderLogView();
    showToast("已清空测试记录");
  });
"""
