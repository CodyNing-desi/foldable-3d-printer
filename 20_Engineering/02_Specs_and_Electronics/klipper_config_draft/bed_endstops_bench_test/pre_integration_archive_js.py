"""Client-side safety gate evaluator and archive import/export JS for pre-integration manual."""

ARCHIVE_JS = r"""
  const STORAGE_LOG = "foldmix_pre_integration_test_v1_log";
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
  function inferSingleEndstop(name, pin, idleVal, pressedVal) {
    if (idleVal === "未测" || pressedVal === "未测") {
      return { name, pin, state: "pending", type: "PENDING", cfgPin: null, msg: `${name}(${pin}) 待测` };
    }
    if (idleVal === "RELEASED" && pressedVal === "PRESSED") {
      return { name, pin, state: "pass", type: "NO常开", cfgPin: `^!${pin}`, msg: `${name}: 常开NO -> ^!${pin}` };
    }
    if (idleVal === "PRESSED" && pressedVal === "RELEASED") {
      return { name, pin, state: "pass", type: "NC常闭", cfgPin: `^${pin}`, msg: `${name}: 常闭NC -> ^${pin}` };
    }
    return { name, pin, state: "fail", type: "INVALID", cfgPin: null, msg: `${name}(${pin}) 两态相同(${idleVal})，查接线/+5V` };
  }
  function evaluateTestState() {
    // 1. E5 insulation double check
    const ins1 = evalCheckStatus(testLog.E5_plate_to_ntc_OL);
    const ins2 = evalCheckStatus(testLog.E5_plate_to_heater_OL);
    let gBedIns = { id: "bed_ins", title: "1. E5 热床双绝缘门禁", state: "pending", label: "待测", detail: "须测 铝板↔NTC 与 铝板↔加热粗线 均 OL 不响" };
    if (ins1 === "fail" || ins2 === "fail") {
      gBedIns = { ...gBedIns, state: "fail", label: "禁通电！", detail: "检测到导通报警！严禁接通 24V，必须先排查热床绝缘！" };
    } else if (ins1 === "pass" && ins2 === "pass") {
      gBedIns = { ...gBedIns, state: "pass", label: "PASS", detail: "铝板↔NTC 与 铝板↔加热线 均确认 OL 不响" };
    } else if (ins1 === "pass" || ins2 === "pass") {
      gBedIns = { ...gBedIns, state: "warn", label: "缺另一项", detail: "仅完成一项绝缘检查，请补齐另一项后再上电" };
    }

    // 2. E5 bed resistance & max_power
    const bedOhm = numVal("E5_bed_ohm");
    let bedPower = null, bedMaxPower = null;
    let gBedR = { id: "bed_res", title: "2. 热床冷阻与 max_power", state: "pending", label: "待测", detail: "复核热床粗线电阻 R（既往 4.0 Ω -> 144W, max_power: 0.85）" };
    if (bedOhm !== null && bedOhm > 0) {
      bedPower = Math.round((576 / bedOhm) * 10) / 10;
      if (bedOhm < 1.5) {
        gBedR = { ...gBedR, state: "fail", label: "疑似短路！", detail: `R=${bedOhm} Ω（24V 功耗 ${bedPower} W），严禁通电！` };
      } else if (bedOhm < 4.61) {
        bedMaxPower = Math.min(1.0, Math.floor((123.5 / bedPower) * 100) / 100);
        gBedR = { ...gBedR, state: "warn", label: "须限功率", detail: `R=${bedOhm} Ω（24V≈${bedPower} W > 125 W），建议 max_power: ${bedMaxPower}` };
      } else {
        bedMaxPower = 1.0;
        gBedR = { ...gBedR, state: "pass", label: "PASS", detail: `R=${bedOhm} Ω（24V≈${bedPower} W ≤ 125 W，max_power: 1.0）` };
      }
    }

    // 3. TH0 insulation + A5/A2 mechanical
    const th0 = evalCheckStatus(testLog.TH0_shield_insulated);
    const wEnd = evalCheckStatus(testLog.wiring_endstops_sig_gnd_only);
    const wBed = evalCheckStatus(testLog.wiring_bed_power_and_thb);
    const zRev = numVal("A5_z_1rev_mm");
    const zL = numVal("A2_zmax_L_mm"), zR = numVal("A2_zmax_R_mm");
    const zDiff = (zL !== null && zR !== null) ? Math.round(Math.abs(zL - zR) * 100) / 100 : null;
    let gColdMech = { id: "cold_mech", title: "3. TH0 绝缘与机械 A5/A2", state: "pending", label: "待核", detail: "包死 TH0 屏蔽丝、确认 SIG+GND/电源接线、补测 A5/A2" };
    if (th0 === "fail" || wEnd === "fail" || wBed === "fail") {
      gColdMech = { ...gColdMech, state: "fail", label: "存在 FAIL", detail: "TH0 绝缘或断电接线存在 FAIL 项，严禁通电！" };
    } else if (th0 === "pass" && wEnd === "pass" && wBed === "pass") {
      const zOk = zRev === null || (zRev >= 7.5 && zRev <= 8.5);
      const diffOk = zDiff === null || zDiff <= 1.5;
      if (!zOk || !diffOk) {
        gColdMech = { ...gColdMech, state: "warn", label: "机械提醒", detail: `Z导程=${zRev ?? "未填"} mm/rev, 双Z高差=${zDiff ?? "未填"} mm` };
      } else if (zRev !== null && zDiff !== null) {
        gColdMech = { ...gColdMech, state: "pass", label: "PASS", detail: `TH0/接线全过，Z=${zRev} mm/rev，双Z差=${zDiff} mm` };
      } else {
        gColdMech = { ...gColdMech, state: "warn", label: "接线已过", detail: "TH0 与断电接线 PASS；A5/A2 可继续补填" };
      }
    }

    // 4. 4-channel endstop polarity inference
    const esList = [
      inferSingleEndstop("X-12", "PF4", testLog.endstop_x_idle, testLog.endstop_x_pressed),
      inferSingleEndstop("Y-12", "PF3", testLog.endstop_y_idle, testLog.endstop_y_pressed),
      inferSingleEndstop("Z-12L", "PF2", testLog.endstop_zl_idle, testLog.endstop_zl_pressed),
      inferSingleEndstop("Z-12R", "PF1", testLog.endstop_zr_idle, testLog.endstop_zr_pressed),
    ];
    const esPass = esList.filter(x => x.state === "pass").length;
    const esFail = esList.filter(x => x.state === "fail").length;
    let gEndstops = { id: "endstops", title: "4. 4 路限位实测与极性推导", state: "pending", label: `${esPass}/4`, detail: "逐个按下 X/Y/ZL/ZR 后自动输出 ^!PFx 或 ^PFx" };
    if (esFail > 0) {
      gEndstops = { ...gEndstops, state: "fail", label: `${esFail} 路异常`, detail: esList.filter(x => x.state === "fail").map(x => x.msg).join("；") };
    } else if (esPass === 4) {
      gEndstops = { ...gEndstops, state: "pass", label: "4/4 PASS", detail: esList.map(x => x.msg).join(" | ") };
    } else if (esPass > 0) {
      gEndstops = { ...gEndstops, state: "warn", label: `${esPass}/4`, detail: esList.map(x => x.msg).join(" | ") };
    }

    // 5. Bed ambient & 40C heat check
    const roomT = numVal("bed_room_temp_c");
    const handSt = evalCheckStatus(testLog.bed_hand_warm_ok);
    const heat40St = evalCheckStatus(testLog.bed_heat_40_ok);
    let gBedHeat = { id: "bed_heat", title: "5. PB1 测温与 40 °C 首热", state: "pending", label: "待测", detail: "先手捂 10s 看升温，再 BED_HEAT_40 盯 20s" };
    if (handSt === "fail" || heat40St === "fail" || (roomT !== null && (roomT < 5 || roomT > 45))) {
      gBedHeat = { ...gBedHeat, state: "fail", label: "测温/首热异常", detail: `室温=${roomT ?? "空"}°C，手捂=${testLog.bed_hand_warm_ok}，首热=${testLog.bed_heat_40_ok}` };
    } else if (roomT !== null && handSt === "pass" && heat40St === "pass") {
      gBedHeat = { ...gBedHeat, state: "pass", label: "PASS", detail: `室温 ${roomT} °C，手捂升温 & 40 °C 首热均 PASS` };
    } else if (roomT !== null || handSt === "pass") {
      gBedHeat = { ...gBedHeat, state: "warn", label: "进行中", detail: `室温=${roomT ?? "待填"}°C，手捂=${testLog.bed_hand_warm_ok}，40°C=${testLog.bed_heat_40_ok}` };
    }

    // 6. Bed 60C PID
    const kp = numVal("bed_pid_kp"), ki = numVal("bed_pid_ki"), kd = numVal("bed_pid_kd");
    let gPid = { id: "bed_pid", title: "6. 热床 60 °C PID 参数", state: "pending", label: "待测", detail: "执行 BED_PID_60 完成后抄入 Kp / Ki / Kd" };
    if (kp !== null && ki !== null && kd !== null) {
      if (kp > 0 && ki >= 0 && kd >= 0) {
        gPid = { ...gPid, state: "pass", label: "PASS", detail: `Kp=${kp} / Ki=${ki} / Kd=${kd}` };
      } else {
        gPid = { ...gPid, state: "fail", label: "数值异常", detail: "PID 参数必须为正数，请复查抄录" };
      }
    }

    // 7. Rollback & overall progress
    const rb = evalCheckStatus(testLog.rollback_safe_ok);
    const totalFields = Object.keys(LOG_FIELD_META).length;
    const filledFields = Object.keys(LOG_FIELD_META).filter(k => isFieldFilled(LOG_FIELD_META[k], testLog[k])).length;
    let gRollback = { id: "rollback", title: "7. 安全回滚与记录进度", state: rb === "fail" ? "fail" : (rb === "pass" ? "pass" : "pending"),
      label: rb === "pass" ? "已回滚" : `步骤 ${doneSteps.size}/${DATA.steps.length}`,
      detail: rb === "pass" ? `已回滚 deploySafe · 记录 ${filledFields}/${totalFields} 项` : `测试完务必退温后 rollback · 已填 ${filledFields}/${totalFields} 项` };

    // 8. 06S carriage & Sprite Pro mount stability + 21_V2 readiness check
    const s06Washer = String(testLog.s06_mgn_washer || "未核");
    const s06Wiggle = evalCheckStatus(testLog.s06_wiggle);
    const s06Xhit = evalCheckStatus(testLog.s06_xstop_hit);
    const s06Nozzle = evalCheckStatus(testLog.s06_nozzle_6screws);
    const s21Ready = String(testLog.s21_v2_ready || "未核");
    const s21Status = evalCheckStatus(s21Ready);
    let gS06 = { id: "s06_mount", title: "8. 06S 滑车 & 21_V2 机械确认", state: "pending", label: "待核", detail: "按《06S 说明书》确认 MGN12H 垫片、手扳零晃动、左限位撞片、6 颗喷头螺丝与 21_V2 后托架" };
    if (s06Washer === "未处理" || s06Wiggle === "fail" || s06Xhit === "fail" || s06Nozzle === "fail" || s21Status === "fail") {
      gS06 = { ...gS06, state: "fail", label: "装机阻断", detail: `垫片=${s06Washer} · 晃动=${testLog.s06_wiggle} · X撞片=${testLog.s06_xstop_hit} · 6孔=${testLog.s06_nozzle_6screws} · 21_V2=${s21Ready}` };
    } else if ((s06Washer === "已垫片" || s06Washer === "用 M3×6") && s06Wiggle === "pass" && s06Xhit === "pass" && s06Nozzle === "pass") {
      gS06 = { ...gS06, state: "pass", label: "PASS", detail: `${s06Washer}，手扳零晃动，X-12 触发及 6 孔全 PASS · 21_V2=${s21Ready}` };
    } else if (s06Washer !== "未核" || s06Wiggle === "pass" || s06Xhit === "pass" || s06Nozzle === "pass" || s21Ready !== "未核") {
      gS06 = { ...gS06, state: "warn", label: "部分完成", detail: `垫片=${s06Washer} · 21_V2=${s21Ready}，请补齐其余 06S 装机核对项` };
    }

    const gates = [gBedIns, gBedR, gColdMech, gEndstops, gBedHeat, gPid, gRollback, gS06];
    const hasFail = gates.some(g => g.state === "fail");
    const hasWarn = gates.some(g => g.state === "warn");
    const corePass = [gBedIns, gBedR, gEndstops, gBedHeat, gPid, gRollback].every(g => g.state === "pass" || g.state === "warn") && th0 === "pass" && wEnd === "pass" && wBed === "pass";
    const overallStatus = hasFail ? "BLOCKED_DO_NOT_POWER_ON" : (corePass ? (hasWarn ? "READY_WITH_WARNINGS" : "READY_FOR_COMMISSIONING") : "IN_PROGRESS");
    return {
      gates, overallStatus, filledFields, totalFields,
      endstops_inferred: esList,
      klipper_auto_calc: {
        bed_power_24v_w: bedPower,
        bed_max_power_suggested: bedMaxPower,
        z_rotation_distance_ok: zRev !== null ? (zRev >= 7.5 && zRev <= 8.5) : null,
        dual_z_diff_mm: zDiff,
      },
    };
  }
  function buildArchivePayload() {
    const ev = evaluateTestState();
    const pick = gid => Object.fromEntries(LOG_SCHEMA.groups.find(g => g.id === gid).fields.map(f => [f.key, testLog[f.key] ?? ""]));
    return {
      schema: "foldmix_pre_integration_test_v1",
      manual_version: "bed_endstops_v1",
      exported_at: new Date().toISOString(),
      overall_status: ev.overallStatus,
      summary: {
        steps_done: doneSteps.size,
        steps_total: DATA.steps.length,
        bom_checked: bomChecked.size,
        bom_total: DATA.parts.length,
        fields_filled: ev.filledFields,
        fields_total: ev.totalFields,
      },
      cold_and_mech: pick("cold_and_mech"),
      wiring_and_boot: pick("wiring_and_boot"),
      endstops_live: pick("endstops_live"),
      bed_live_and_rollback: pick("bed_live_and_rollback"),
      endstops_inferred: ev.endstops_inferred,
      klipper_auto_calc: ev.klipper_auto_calc,
      gates: ev.gates.map(g => ({ id: g.id, title: g.title, state: g.state, label: g.label, detail: g.detail })),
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
    const c = payload.cold_and_mech;
    const w = payload.wiring_and_boot;
    const b = payload.bed_live_and_rollback;
    const k = payload.klipper_auto_calc;
    const es = payload.endstops_inferred;
    const yamlBlock = [
      "pre_integration_bench_archive:",
      `  exported_at: ${yamlVal(payload.exported_at)}`,
      `  overall_status: ${yamlVal(payload.overall_status)}`,
      `  E5_plate_to_ntc_OL: ${yamlVal(c.E5_plate_to_ntc_OL)}`,
      `  E5_plate_to_heater_OL: ${yamlVal(c.E5_plate_to_heater_OL)}`,
      `  E5_bed_ohm: ${numVal("E5_bed_ohm") ?? "null"}`,
      `  E5_ntc_kohm: ${numVal("E5_ntc_kohm") ?? "null"}`,
      `  s06_mgn_washer: ${yamlVal(c.s06_mgn_washer)}`,
      `  s06_wiggle: ${yamlVal(c.s06_wiggle)}`,
      `  s06_xstop_hit: ${yamlVal(c.s06_xstop_hit)}`,
      `  s06_nozzle_6screws: ${yamlVal(c.s06_nozzle_6screws)}`,
      `  s21_v2_ready: ${yamlVal(c.s21_v2_ready)}`,
      `  TH0_shield_insulated: ${yamlVal(c.TH0_shield_insulated)}`,
      `  A5_X_Y_Z1rev_mm: [${numVal("A5_x_travel_mm") ?? "null"}, ${numVal("A5_y_travel_mm") ?? "null"}, ${numVal("A5_z_1rev_mm") ?? "null"}]`,
      `  A2_Zmax_L_R_mm: [${numVal("A2_zmax_L_mm") ?? "null"}, ${numVal("A2_zmax_R_mm") ?? "null"}]`,
      `  cb1_ip: ${yamlVal(w.cb1_ip)}`,
      `  klipper_ready_ok: ${yamlVal(w.klipper_ready_ok)}`,
      `  endstops_inferred:`,
      ...es.map(x => `    ${x.name} (${x.pin}): ${x.type} -> ${x.cfgPin ?? "PENDING"}`),
      `  bed_room_temp_c: ${numVal("bed_room_temp_c") ?? "null"}`,
      `  bed_hand_warm_ok: ${yamlVal(b.bed_hand_warm_ok)}`,
      `  bed_heat_40_ok: ${yamlVal(b.bed_heat_40_ok)}`,
      `  bed_pid_Kp_Ki_Kd: [${numVal("bed_pid_kp") ?? "null"}, ${numVal("bed_pid_ki") ?? "null"}, ${numVal("bed_pid_kd") ?? "null"}]`,
      `  bed_power_24v_w: ${k.bed_power_24v_w ?? "null"}`,
      `  bed_max_power_suggested: ${k.bed_max_power_suggested ?? "null"}`,
      `  rollback_safe_ok: ${yamlVal(b.rollback_safe_ok)}`,
      `  operator_notes: ${yamlVal(b.operator_notes)}`,
    ].join("\n");
    const cfgSnippet = [
      "# 推荐回填至 printer_r4_draft.cfg：",
      `# [stepper_x]  endstop_pin: ${es[0].cfgPin ?? "^!PF4  # PENDING"}`,
      `# [stepper_y]  endstop_pin: ${es[1].cfgPin ?? "^!PF3  # PENDING"}`,
      `# [stepper_z]  endstop_pin: ${es[2].cfgPin ?? "^!PF2  # PENDING"}`,
      `# [stepper_z1] endstop_pin: ${es[3].cfgPin ?? "^!PF1  # PENDING"}`,
      `# [heater_bed] max_power: ${k.bed_max_power_suggested ?? 0.85}`,
      `# [heater_bed] pid_Kp: ${numVal("bed_pid_kp") ?? "PENDING"} | pid_Ki: ${numVal("bed_pid_ki") ?? "PENDING"} | pid_Kd: ${numVal("bed_pid_kd") ?? "PENDING"}`,
    ].join("\n");
    const gateLines = payload.gates.map(g => `- [${g.label}] ${g.title}：${g.detail}`).join("\n");
    return `# Fold Mix 联测前组件测试实测存档\n\n- 导出时间：${payload.exported_at}\n- 综合门禁状态：\`${payload.overall_status}\`\n- 步骤进度：${payload.summary.steps_done}/${payload.summary.steps_total} · 备料：${payload.summary.bom_checked}/${payload.summary.bom_total} · 记录项：${payload.summary.fields_filled}/${payload.summary.fields_total}\n\n## 8 项自动门禁结果\n${gateLines}\n\n## 结构化参数块 & 推荐 Klipper 配置\n\`\`\`yaml\n${yamlBlock}\n\`\`\`\n\n\`\`\`ini\n${cfgSnippet}\n\`\`\`\n`;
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
    return `<div class="step-quicklog"><div class="step-quicklog-hdr"><span>本步实测录入（实时同步到总存档）</span><button type="button" data-tab="log" style="padding:2px 8px;font-size:11.5px">去导出存档 →</button></div>${rows}</div>`;
  }
  function renderLogGatesAndPreview() {
    const payload = buildArchivePayload();
    const ev = evaluateTestState();
    const badge = document.getElementById("log-tab-badge");
    if (badge) badge.textContent = `${ev.filledFields}/${ev.totalFields}`;
    const sub = document.getElementById("overall-gate-sub");
    if (sub) {
      const msgMap = {
        BLOCKED_DO_NOT_POWER_ON: "⛔ 检测到 FAIL 高危项（绝缘漏电/短路/接线或限位异常），严禁上电或推进，先处理标红项！",
        READY_WITH_WARNINGS: "⚠️ 核心测项已收齐（含限功率或待补项提醒）；导出 .json 发我即可生成整机 Klipper 配置。",
        READY_FOR_COMMISSIONING: "✅ 全部 8 项门禁 PASS！导出 .json 发我即可立即进入 R4.0 整机联调。",
        IN_PROGRESS: `已填 ${ev.filledFields}/${ev.totalFields} 项。可边测边在每步左栏录入，随时支持导出 .json 存档。`,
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
    const fname = `FoldMix_联测前组件测试存档_${exportStamp()}.json`;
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
    const fname = `FoldMix_联测前组件测试汇报_${exportStamp()}.md`;
    downloadTextFile(fname, buildMarkdownReport(buildArchivePayload()), "text/markdown");
    showToast(`已导出 ${fname}`);
  });
  document.getElementById("btn-copy-ai").addEventListener("click", () => {
    copyTextSafe(buildMarkdownReport(buildArchivePayload())).then(() => showToast("已复制 YAML + Klipper 配置片段到剪贴板！"));
  });
  document.getElementById("btn-import-json").addEventListener("click", () => document.getElementById("file-import-json").click());
  document.getElementById("file-import-json").addEventListener("change", e => {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const obj = JSON.parse(String(reader.result || "{}"));
        if (obj.schema && obj.schema !== "foldmix_pre_integration_test_v1") throw new Error("存档版本不匹配");
        const merged = { ...LOG_DEFAULTS };
        ["cold_and_mech", "wiring_and_boot", "endstops_live", "bed_live_and_rollback"].forEach(grp => {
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
