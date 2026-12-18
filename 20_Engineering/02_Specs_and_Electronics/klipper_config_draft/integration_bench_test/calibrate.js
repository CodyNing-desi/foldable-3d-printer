const STORAGE_KEY = "foldmix_bed_cal_v1";
const CORNERS = [
  { key: "back_left", label: "左上角", hint: "热床左上角（后左，约 X≈20, Y≈130）" },
  { key: "back_right", label: "右上角", hint: "热床右上角（后右，约 X≈180, Y≈130）" },
  { key: "front_left", label: "左下角", hint: "热床左下角（前左，约 X≈20, Y≈0）" },
  { key: "front_right", label: "右下角", hint: "热床右下角（前右，约 X≈180, Y≈0）" },
];
const M = window.FoldMixCalMath;
const $ = (id) => document.getElementById(id);

const defaultLocal = () => ({
  xyStep: 5,
  zStep: 1,
  zPaper: false,
  note: "",
  homeOrigin: null,
  moves: [],
  points: { back_left: null, back_right: null, front_left: null, front_right: null, center: null },
});

const st = (() => {
  try {
    const raw = JSON.parse(localStorage.getItem(STORAGE_KEY) || "null");
    if (!raw || typeof raw !== "object") return defaultLocal();
    return {
      ...defaultLocal(),
      ...raw,
      moves: Array.isArray(raw.moves) ? raw.moves : [],
      points: { ...defaultLocal().points, ...(raw.points || {}) },
    };
  } catch {
    return defaultLocal();
  }
})();

const live = {
  connOk: false,
  klipperState: "unknown",
  stateMsg: "",
  homedAxes: "",
  pos: [null, null, null, null],
  axisMin: [0, 0, -5],
  axisMax: [180, 150, 128],
  currentEndstop: null,
  extTemp: null,
  extTarget: 0,
  bedTemp: null,
  bedTarget: 0,
  isBusy: false,
  isPolling: false,
  lastSave: null,
};

const saveLocal = () => localStorage.setItem(STORAGE_KEY, JSON.stringify(st));
const isMotionReady = () => live.connOk && live.klipperState === "ready" && live.homedAxes === "xyz" && !live.isBusy;

function appendLog(line) {
  const ts = new Date().toLocaleTimeString("zh-CN", { hour12: false });
  const box = $("console-log");
  box.textContent = (`[${ts}] ${line}\n` + box.textContent).slice(0, 6000);
}

function setFeedback(text, isErr = false) {
  const el = $("jog-feedback");
  el.textContent = text;
  el.classList.remove("hidden", "err");
  if (isErr) el.classList.add("err");
}

async function apiJson(url, opts = {}) {
  const res = await fetch(url, opts);
  const txt = await res.text();
  let data = {};
  try { data = JSON.parse(txt); } catch { data = { raw: txt }; }
  if (!res.ok) {
    const msg = typeof data.error === "string" ? data.error : (data.error?.message || (data.error ? JSON.stringify(data.error) : ""));
    throw new Error(msg || data.raw || `HTTP ${res.status}`);
  }
  return data;
}

async function pollOnce() {
  if (live.isPolling) return;
  live.isPolling = true;
  try {
    const info = await apiJson("/moonraker/printer/info");
    live.connOk = true;
    live.klipperState = info.result?.state || "unknown";
    live.stateMsg = (info.result?.state_message || "").split("\n")[0];
    if (live.klipperState === "ready") {
      const q = await apiJson("/moonraker/printer/objects/query?toolhead&configfile&extruder&heater_bed");
      const s = q.result?.status || {};
      const th = s.toolhead || {};
      live.homedAxes = th.homed_axes || "";
      if (Array.isArray(th.position)) live.pos = th.position;
      if (Array.isArray(th.axis_minimum)) live.axisMin = th.axis_minimum;
      if (Array.isArray(th.axis_maximum)) live.axisMax = th.axis_maximum;
      const zCfg = s.configfile?.settings?.stepper_z;
      live.currentEndstop = zCfg && typeof zCfg.position_endstop === "number" ? zCfg.position_endstop : null;
      live.extTemp = s.extruder?.temperature ?? null;
      live.extTarget = s.extruder?.target ?? 0;
      live.bedTemp = s.heater_bed?.temperature ?? null;
      live.bedTarget = s.heater_bed?.target ?? 0;
    } else {
      live.homedAxes = "";
    }
  } catch (err) {
    live.connOk = false;
    live.klipperState = "offline";
    live.stateMsg = err.message;
  } finally {
    live.isPolling = false;
    render();
  }
}

async function sendGcode(script, label, onSuccess) {
  if (live.isBusy) return;
  live.isBusy = true;
  render();
  appendLog(`发送 ${label}: ${script.replace(/\n/g, " | ")}`);
  let ok = false;
  try {
    await apiJson("/moonraker/printer/gcode/script", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ script }),
    });
    ok = true;
    setFeedback(`完成：${label}`);
    appendLog(`完成 ${label}`);
  } catch (err) {
    setFeedback(`失败（${label}）：${err.message}`, true);
    appendLog(`失败 ${label}: ${err.message}`);
  } finally {
    live.isBusy = false;
    await pollOnce();
    if (ok && onSuccess) {
      onSuccess(live.pos);
      saveLocal();
      render();
    }
  }
}

function recordMove(action, startPos, endPos) {
  if (!Array.isArray(startPos) || !Array.isArray(endPos) || startPos[0] === null || endPos[0] === null) return;
  const seq = st.moves.length ? st.moves[st.moves.length - 1].seq + 1 : 1;
  st.moves.push({
    seq,
    action,
    dx: M.roundN(endPos[0] - startPos[0], 2),
    dy: M.roundN(endPos[1] - startPos[1], 2),
    dz: M.roundN(endPos[2] - startPos[2], 3),
    to: [M.roundN(endPos[0], 2), M.roundN(endPos[1], 2), M.roundN(endPos[2], 3)],
    at: new Date().toLocaleTimeString("zh-CN", { hour12: false }),
  });
  st.moves = st.moves.slice(-100);
}

function moveAndTrack(script, label, extraOnSuccess) {
  const startPos = [...live.pos];
  sendGcode(script, label, (endPos) => {
    recordMove(label, startPos, endPos);
    if (extraOnSuccess) extraOnSuccess(endPos);
  });
}

function runHomeAll() {
  sendGcode("G28\nM400", "一键回零 G28 (Z最高→X最左→Y最前)", (endPos) => {
    const origin = [M.roundN(endPos[0], 2), M.roundN(endPos[1], 2), M.roundN(endPos[2], 2)];
    st.homeOrigin = origin;
    st.moves = [{
      seq: 0,
      action: "一键回零 G28",
      dx: 0,
      dy: 0,
      dz: 0,
      to: origin,
      at: new Date().toLocaleTimeString("zh-CN", { hour12: false }),
    }];
  });
}

function jogAxis(idx, axisName, delta) {
  if (!isMotionReady()) return;
  if (idx === 2 && delta < 0) {
    const blocked = M.lowZBlockedReason(live.pos[2], delta);
    if (blocked) { setFeedback(blocked, true); return; }
  }
  const curr = live.pos[idx];
  const target = M.roundN(M.clamp(curr + delta, live.axisMin[idx], live.axisMax[idx]), 2);
  if (Math.abs(target - curr) < 0.005) {
    setFeedback(`已到 ${axisName} 轴软件限位（${target.toFixed(2)} mm），未发送移动。`, true);
    return;
  }
  const speed = idx === 2 ? (curr <= 10.0 ? 120 : 240) : (Math.abs(delta) < 5 ? 600 : 1200);
  moveAndTrack(`G90\nG1 ${axisName}${target.toFixed(2)} F${speed}\nM400`, `${axisName} ${delta >= 0 ? "+" : ""}${delta} -> ${target.toFixed(2)}`);
}

function runCustomDelta() {
  if (!isMotionReady()) return;
  const parseField = (id) => {
    const raw = $(id).value.trim();
    return raw === "" ? 0 : Number(raw);
  };
  const dx = parseField("inp-dx"), dy = parseField("inp-dy"), dz = parseField("inp-dz");
  if (![dx, dy, dz].every(Number.isFinite) || Math.abs(dx) > 180 || Math.abs(dy) > 150 || Math.abs(dz) > 130) {
    setFeedback("位移输入无效或超出单轴行程范围（X≤180 / Y≤150 / Z≤130）。", true);
    return;
  }
  if (Math.abs(dx) < 0.005 && Math.abs(dy) < 0.005 && Math.abs(dz) < 0.005) {
    setFeedback("请至少在 X / Y / Z 中输入一个非零位移量。", true);
    return;
  }
  if (dz < 0) {
    const blocked = M.lowZBlockedReason(live.pos[2], dz);
    if (blocked) { setFeedback(blocked, true); return; }
  }
  const tx = M.roundN(M.clamp(live.pos[0] + dx, live.axisMin[0], live.axisMax[0]), 2);
  const ty = M.roundN(M.clamp(live.pos[1] + dy, live.axisMin[1], live.axisMax[1]), 2);
  const tz = M.roundN(M.clamp(live.pos[2] + dz, live.axisMin[2], live.axisMax[2]), 3);
  const moveXY = Math.abs(tx - live.pos[0]) >= 0.005 || Math.abs(ty - live.pos[1]) >= 0.005;
  const moveZ = Math.abs(tz - live.pos[2]) >= 0.005;
  if (!moveXY && !moveZ) {
    setFeedback("已到软件限位，未发送移动。", true);
    return;
  }
  const xySpeed = Math.max(Math.abs(dx), Math.abs(dy)) < 5 ? 600 : 1200;
  const zSpeed = live.pos[2] <= 10.0 ? 120 : 240;
  const cmds = ["G90"];
  if (moveZ && dz > 0) cmds.push(`G1 Z${tz.toFixed(2)} F${zSpeed}`, "M400");
  if (moveXY) cmds.push(`G1 X${tx.toFixed(2)} Y${ty.toFixed(2)} F${xySpeed}`, "M400");
  if (moveZ && dz < 0) cmds.push(`G1 Z${tz.toFixed(2)} F${zSpeed}`, "M400");
  const tags = [dx ? `X${dx >= 0 ? "+" : ""}${dx}` : "", dy ? `Y${dy >= 0 ? "+" : ""}${dy}` : "", dz ? `Z${dz >= 0 ? "+" : ""}${dz}` : ""].filter(Boolean).join(" ");
  moveAndTrack(cmds.join("\n"), `输入位移 ${tags}`, () => {
    ["inp-dx", "inp-dy", "inp-dz"].forEach((id) => { $(id).value = ""; });
  });
}

function safeMoveTo(x, y, label) {
  if (!isMotionReady()) return;
  const safeZ = M.roundN(Math.min(live.axisMax[2], Math.max(live.pos[2], 15.0)), 2);
  const tx = M.roundN(M.clamp(x, live.axisMin[0], live.axisMax[0]), 2);
  const ty = M.roundN(M.clamp(y, live.axisMin[1], live.axisMax[1]), 2);
  moveAndTrack(`G90\nG1 Z${safeZ.toFixed(2)} F240\nM400\nG1 X${tx.toFixed(2)} Y${ty.toFixed(2)} F1200\nM400`, `${label} (先保底 Z=${safeZ.toFixed(1)})`);
}

function capturePoint(key, label) {
  if (!isMotionReady()) return;
  st.points[key] = { x: M.roundN(live.pos[0], 2), y: M.roundN(live.pos[1], 2), z: M.roundN(live.pos[2], 3), captured_at: new Date().toISOString() };
  saveLocal();
  live.lastSave = null;
  setFeedback(`已标定为${label}：(X=${st.points[key].x.toFixed(2)}, Y=${st.points[key].y.toFixed(2)}, Z=${st.points[key].z.toFixed(2)})`);
  appendLog(`标定${label}: X=${st.points[key].x} Y=${st.points[key].y} Z=${st.points[key].z}`);
  render();
}

function renderBedMap(sum) {
  const maxX = Math.max(10, live.axisMax[0] || 180), maxY = Math.max(10, live.axisMax[1] || 150);
  const toPct = (x, y) => [M.clamp((x / maxX) * 100, 0, 100), M.clamp(((maxY - y) / maxY) * 100, 0, 100)];
  const placeDot = (id, pt) => {
    const dot = $(id);
    if (!pt) { dot.classList.add("hidden"); return; }
    const [px, py] = toPct(pt.x, pt.y);
    dot.style.left = `${px}%`;
    dot.style.top = `${py}%`;
    dot.classList.remove("hidden");
  };
  placeDot("nozzle-dot", live.homedAxes === "xyz" && live.pos[0] !== null ? { x: live.pos[0], y: live.pos[1] } : null);
  for (const k of ["back_left", "back_right", "front_left", "front_right", "center"]) placeDot(`dot-${k}`, st.points[k]);

  const ordered = [st.points.back_left, st.points.back_right, st.points.front_right, st.points.front_left].filter(Boolean);
  const ptsStr = ordered.map((pt) => toPct(pt.x, pt.y).map((n) => n.toFixed(1)).join(",")).join(" ");
  $("bed-polygon").classList.toggle("hidden", ordered.length !== 4);
  $("bed-polyline").classList.toggle("hidden", ordered.length < 2 || ordered.length === 4);
  if (ordered.length === 4) $("bed-polygon").setAttribute("points", ptsStr);
  else if (ordered.length >= 2) $("bed-polyline").setAttribute("points", ptsStr);

  const safeRect = $("bed-safe-rect"), w = sum.ready ? sum.inscribed_safe_window : null;
  if (w && w.width > 0 && w.depth > 0) {
    const [x1, yTop] = toPct(w.x_min, w.y_max), [x2, yBot] = toPct(w.x_max, w.y_min);
    safeRect.setAttribute("x", x1.toFixed(1));
    safeRect.setAttribute("y", yTop.toFixed(1));
    safeRect.setAttribute("width", Math.max(0, x2 - x1).toFixed(1));
    safeRect.setAttribute("height", Math.max(0, yBot - yTop).toFixed(1));
    safeRect.classList.remove("hidden");
  } else {
    safeRect.classList.add("hidden");
  }
}

function cardHtml(title, badge, ok, valsHtml, btnsHtml) {
  return `<div class="corner-card ${ok ? "done" : ""}"><div class="corner-head"><span>${title}</span><span class="pill ${ok ? "pill-ok" : "pill-wait"}">${badge}</span></div><div class="corner-vals">${valsHtml}</div><div class="corner-actions">${btnsHtml}</div></div>`;
}

function renderCards(sum) {
  const ready = isMotionReady();
  $("corner-grid").innerHTML = CORNERS.map(({ key, label, hint }, idx) => {
    const pt = st.points[key], delta = sum.ready ? sum.z_stats.per_corner_delta_vs_mean[key] : null;
    const vals = pt ? `X=${pt.x.toFixed(2)} Y=${pt.y.toFixed(2)} Z=${pt.z.toFixed(2)}${delta === null ? "" : ` | ΔZ ${delta >= 0 ? "+" : ""}${delta.toFixed(2)}`}` : hint;
    const btns = `<button class="btn btn-blue" data-act="cap" data-key="${key}" type="button" ${ready ? "" : "disabled"}>标定为${label}</button><button class="btn btn-outline-red" data-act="clr" data-key="${key}" type="button" ${pt ? "" : "disabled"}>取消标定${label}</button><button class="btn btn-sec" data-act="go" data-key="${key}" type="button" ${ready && pt ? "" : "disabled"}>安全移到此角</button>`;
    return cardHtml(`${idx + 1}. ${label}`, pt ? "已标定" : "未标定", Boolean(pt), vals, btns);
  }).join("");

  const cpt = st.points.center;
  const cVals = cpt ? `X=${cpt.x.toFixed(2)} Y=${cpt.y.toFixed(2)} Z=${cpt.z.toFixed(2)}` : "4 角标定完成后，可一键安全移至中心上方再贴纸微调。";
  const cBtns = `<button class="btn btn-sec" data-act="go-center" type="button" ${ready && sum.ready ? "" : "disabled"}>安全移到四角中心 (Z≥15)</button><button class="btn btn-blue" data-act="cap" data-key="center" type="button" ${ready ? "" : "disabled"}>标定中心</button><button class="btn btn-outline-red" data-act="clr" data-key="center" type="button" ${cpt ? "" : "disabled"}>取消中心</button>`;
  $("center-card-slot").innerHTML = cardHtml("5. 床中心（可选，用于复核 Z=0）", cpt ? "已标定" : "可选", Boolean(cpt), cVals, cBtns);
}

function renderHistory() {
  const d = live.homedAxes === "xyz" ? M.computeDeltaFromHome(live.pos, live.axisMin, live.axisMax, st.homeOrigin) : null;
  $("delta-from-home").textContent = d
    ? `距回零点累计：ΔX ${d.dx >= 0 ? "+" : ""}${d.dx.toFixed(2)} · ΔY ${d.dy >= 0 ? "+" : ""}${d.dy.toFixed(2)} · ΔZ ${d.dz >= 0 ? "+" : ""}${d.dz.toFixed(2)} mm`
    : "距回零点累计：ΔX -- · ΔY -- · ΔZ -- mm（回零后自动统计）";
  const box = $("move-history-list");
  if (!st.moves.length) {
    box.textContent = "暂无位移记录；请先点击「一键回零」。";
    return;
  }
  box.textContent = [...st.moves].reverse().map((m) =>
    `#${m.seq} [${m.at}] ${m.action} | 本步(${m.dx >= 0 ? "+" : ""}${m.dx}, ${m.dy >= 0 ? "+" : ""}${m.dy}, ${m.dz >= 0 ? "+" : ""}${m.dz}) → (${m.to[0]}, ${m.to[1]}, ${m.to[2]})`
  ).join("\n");
}

function renderSummary(sum) {
  const warn = $("z-paper-warn");
  if (!sum.ready) {
    $("summary-box").innerHTML = `已标定 <strong>${sum.recordedCount} / 4</strong> 个角；请补齐左上/右上/左下/右下 4 角以计算打印范围。`;
    $("btn-save-cal").disabled = true;
    warn.classList.add("hidden");
    return;
  }
  const w = sum.inscribed_safe_window, zs = sum.z_stats, validWin = w.width > 0 && w.depth > 0;
  let html = validWin
    ? `<strong>安全内接可打窗</strong>：X <code>${w.x_min} ~ ${w.x_max}</code>（宽 <strong>${w.width} mm</strong>）× Y <code>${w.y_min} ~ ${w.y_max}</code>（深 <strong>${w.depth} mm</strong>），中心 <code>(${w.center_x}, ${w.center_y})</code><br/>`
    : `<span style="color:#991b1b;font-weight:700;">四角坐标顺序异常（宽 ${w.width} × 深 ${w.depth}），请核对左上/右上/左下/右下是否标反！</span><br/>`;
  html += `<strong>四角 Z 高差</strong>：极差 <strong>${zs.spread.toFixed(2)} mm</strong>（均值 ${zs.mean.toFixed(2)} mm；正值代表该角热床偏高、负值代表偏低）`;
  if (sum.suggested_position_endstop !== null) {
    html += `<br/><strong>建议 <code>position_endstop</code></strong>：<strong>${sum.suggested_position_endstop.toFixed(2)} mm</strong>（现行 ${live.currentEndstop} - 基准 Z ${sum.zRef.toFixed(2)}）`;
  } else if (!st.zPaper && !sum.hasHighZ && live.currentEndstop !== null) {
    html += `<br/><span style="color:#475569;">提示：当前四角 Z 均 ≤ 3 mm，若已贴 A4 纸可勾选下方复选框一并计算 Z=0。</span>`;
  }
  $("summary-box").innerHTML = html;
  $("btn-save-cal").disabled = !validWin || live.isBusy;
  warn.textContent = "⚠️ 检测到部分已标定角 Z > 3.0 mm（尚未贴纸到床面），建议取消勾选“已贴 A4 纸”，以免误算 Z=0。";
  warn.classList.toggle("hidden", !(st.zPaper && sum.hasHighZ));
}

function render() {
  $("conn-pill").className = "pill " + (!live.connOk ? "pill-err" : live.klipperState === "ready" ? "pill-ok" : live.klipperState === "shutdown" || live.klipperState === "error" ? "pill-err" : "pill-wait");
  $("conn-pill").textContent = !live.connOk ? "未连接 CB1" : live.klipperState === "ready" ? "已连接 · 就绪" : `停机: ${live.klipperState}`;
  $("homed-pill").className = "pill " + (live.homedAxes === "xyz" ? "pill-ok" : "pill-wait");
  $("homed-pill").textContent = live.homedAxes === "xyz" ? "已回零 (XYZ)" : `未全回零 (${live.homedAxes || "无"})`;
  $("temp-summary").textContent = live.extTemp !== null ? `热端 ${live.extTemp.toFixed(1)}/${live.extTarget.toFixed(0)}°C · 热床 ${live.bedTemp.toFixed(1)}/${live.bedTarget.toFixed(0)}°C` : "热端 -- · 热床 --";
  $("btn-recover").classList.toggle("hidden", !live.connOk || (live.klipperState !== "shutdown" && live.klipperState !== "error"));

  const lockMsg = !live.connOk ? `未连接到 CB1 主板（${live.stateMsg}），所有点动与标定按钮已锁定。`
    : live.klipperState !== "ready" ? `主板处于 ${live.klipperState}（${live.stateMsg}），请先点右上角「恢复启动」。`
    : live.homedAxes !== "xyz" ? "安全提示：请手放急停旁先点击「一键回零（Z最高 → X最左 → Y最前）」解锁位移与标定。" : "";
  $("lock-banner").textContent = lockMsg;
  $("lock-banner").classList.toggle("hidden", !lockMsg);

  [["pos-x", 0], ["pos-y", 1], ["pos-z", 2]].forEach(([id, i]) => { $(id).textContent = live.pos[i] !== null ? live.pos[i].toFixed(2) : "--"; });
  $("cur-endstop").textContent = live.currentEndstop !== null ? live.currentEndstop.toFixed(2) : "--";
  $("xy-step-readout").textContent = `${st.xyStep} mm`;
  $("z-plus-label").textContent = `(+${st.zStep} mm)`;
  $("z-minus-label").textContent = `(-${st.zStep} mm)`;
  document.querySelectorAll("[data-xy]").forEach((b) => b.classList.toggle("active", Number(b.dataset.xy) === st.xyStep));
  document.querySelectorAll("[data-z]").forEach((b) => b.classList.toggle("active", Number(b.dataset.z) === st.zStep));

  const ready = isMotionReady(), sysReady = live.connOk && live.klipperState === "ready" && !live.isBusy;
  $("btn-home-all").disabled = !sysReady;
  $("btn-preheat").disabled = !sysReady;
  $("btn-heaters-off").disabled = !live.connOk;
  $("btn-lift-20").disabled = !ready || live.pos[2] >= 19.8;
  $("btn-drop-10").disabled = !ready || live.pos[2] <= 10.5;
  $("btn-run-delta").disabled = !ready;
  ["btn-y-plus", "btn-y-minus", "btn-x-minus", "btn-x-plus", "btn-z-plus"].forEach((id) => { $(id).disabled = !ready; });

  const zBlocked = M.lowZBlockedReason(live.pos[2], -st.zStep);
  const atZMin = live.pos[2] !== null && live.pos[2] <= live.axisMin[2] + 0.01;
  $("btn-z-minus").disabled = !ready || Boolean(zBlocked) || atZMin;
  $("btn-z-minus").classList.toggle("low-z-warn", live.pos[2] !== null && live.pos[2] <= 5.0);
  $("z-guard-note").textContent = zBlocked || (atZMin ? `已到 Z 最低限位 (${live.axisMin[2]} mm)。` : "低高度防撞：Z ≤ 12 mm 自动禁 10 mm 下降；Z ≤ 3 mm 自动禁 ≥ 5 mm 下降。");
  $("z-guard-note").classList.toggle("locked", Boolean(zBlocked || atZMin));

  $("chk-z-paper").checked = st.zPaper;
  if (document.activeElement !== $("cal-note")) $("cal-note").value = st.note;

  const sum = M.computeSummary(st.points, st.zPaper, live.currentEndstop);
  renderBedMap(sum);
  renderCards(sum);
  renderHistory();
  renderSummary(sum);
  $("save-status").textContent = live.lastSave || "";
  $("save-status").classList.toggle("hidden", !live.lastSave);
}

$("xy-step-row").addEventListener("click", (e) => {
  const b = e.target.closest("[data-xy]");
  if (!b) return;
  st.xyStep = Number(b.dataset.xy);
  $("xy-custom-step").value = "";
  saveLocal();
  render();
});
$("xy-custom-step").addEventListener("input", () => {
  const raw = $("xy-custom-step").value.trim(), v = Number(raw);
  if (!raw || !Number.isFinite(v) || v < 0.1 || v > 50) return;
  st.xyStep = M.roundN(v, 2);
  saveLocal();
  render();
});
$("z-step-row").addEventListener("click", (e) => {
  const b = e.target.closest("[data-z]");
  if (!b) return;
  st.zStep = Number(b.dataset.z);
  saveLocal();
  render();
});

const ACTIONS = {
  "btn-home-all": runHomeAll,
  "btn-run-delta": runCustomDelta,
  "btn-lift-20": () => moveAndTrack(`G90\nG1 Z${Math.min(live.axisMax[2], 20).toFixed(2)} F240\nM400`, "安全抬高 Z=20"),
  "btn-drop-10": () => moveAndTrack("G90\nG1 Z10.00 F240\nM400", "降到近床观察位 Z=10"),
  "btn-preheat": () => sendGcode("M140 S60\nM104 S150", "半热态预热 (床60°C/头150°C)"),
  "btn-heaters-off": () => sendGcode("TURN_OFF_HEATERS", "一键关热"),
  "btn-y-plus": () => jogAxis(1, "Y", st.xyStep),
  "btn-y-minus": () => jogAxis(1, "Y", -st.xyStep),
  "btn-x-minus": () => jogAxis(0, "X", -st.xyStep),
  "btn-x-plus": () => jogAxis(0, "X", st.xyStep),
  "btn-z-plus": () => jogAxis(2, "Z", st.zStep),
  "btn-z-minus": () => jogAxis(2, "Z", -st.zStep),
};
Object.entries(ACTIONS).forEach(([id, fn]) => { $(id).onclick = fn; });

$("btn-estop").onclick = async () => { appendLog("触发紧急停止 M112"); try { await apiJson("/moonraker/printer/emergency_stop", { method: "POST" }); } catch {} pollOnce(); };
$("btn-recover").onclick = async () => {
  live.isBusy = true; render(); appendLog("执行恢复启动...");
  try { setFeedback(`恢复成功 (${(await apiJson("/api/recover", { method: "POST" })).method})`); }
  catch (err) { setFeedback(`恢复失败：${err.message}`, true); }
  finally { live.isBusy = false; await pollOnce(); }
};

document.addEventListener("click", (e) => {
  const b = e.target.closest("[data-act]");
  if (!b) return;
  const { act, key } = b.dataset;
  if (act === "cap") capturePoint(key, key === "center" ? "床中心" : CORNERS.find((c) => c.key === key).label);
  else if (act === "go" && st.points[key]) safeMoveTo(st.points[key].x, st.points[key].y, `安全移到${CORNERS.find((c) => c.key === key).label}`);
  else if (act === "go-center") { const s = M.computeSummary(st.points, st.zPaper, live.currentEndstop); if (s.ready) safeMoveTo(s.inscribed_safe_window.center_x, s.inscribed_safe_window.center_y, "安全移到四角中心"); }
  else if (act === "clr") { st.points[key] = null; live.lastSave = null; saveLocal(); render(); }
});

$("chk-z-paper").onchange = () => { st.zPaper = $("chk-z-paper").checked; saveLocal(); render(); };
$("cal-note").oninput = () => { st.note = $("cal-note").value; saveLocal(); };
$("btn-clear-all").onclick = () => { st.points = defaultLocal().points; st.zPaper = false; st.note = ""; live.lastSave = null; saveLocal(); render(); };

$("btn-save-cal").onclick = async () => {
  const sum = M.computeSummary(st.points, st.zPaper, live.currentEndstop);
  if (!sum.ready) return;
  const payload = {
    saved_at: new Date().toISOString(), mode: st.zPaper ? "xy_and_z_paper" : "xy_corners_only",
    z_paper_calibrated: st.zPaper, note: st.note.trim(), cb1_state: live.klipperState,
    current_position_endstop: live.currentEndstop, axis_limits: { min: live.axisMin, max: live.axisMax },
    home_origin: st.homeOrigin, delta_from_home: M.computeDeltaFromHome(live.pos, live.axisMin, live.axisMax, st.homeOrigin),
    displacement_history: st.moves, temperatures: { extruder: live.extTemp, extruder_target: live.extTarget, bed: live.bedTemp, bed_target: live.bedTarget },
    points: st.points, summary: sum,
  };
  try {
    const res = await apiJson("/api/save_calibration", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
    const w = sum.inscribed_safe_window;
    const clip = `FoldMix 四角标定完成 (${res.latest})：安全窗 X[${w.x_min}, ${w.x_max}] Y[${w.y_min}, ${w.y_max}] (${w.width}x${w.depth}mm)，Z极差=${sum.z_stats.spread}mm${sum.suggested_position_endstop !== null ? `，建议position_endstop=${sum.suggested_position_endstop}` : ""}`;
    try { await navigator.clipboard.writeText(clip); } catch {}
    live.lastSave = `已写入 ${res.latest}（另归档 ${res.archive}），并已复制摘要到剪贴板；请回聊天框说「标定完了」。`;
    appendLog(`保存标定成功: ${res.latest}`);
    render();
  } catch (err) { setFeedback(`保存失败：${err.message}`, true); }
};

pollOnce();
setInterval(pollOnce, 1500);
