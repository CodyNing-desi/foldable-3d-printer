let state = loadState();
let actionFeedback = { msg: "", isErr: false };
let homeFeedback = { msg: "", isErr: false };
let klipperMsg = "";
let isMotionBusy = false;
let isRecovering = false;
let isPolling = false;
let logLines = [];
let seenKeys = new Set();

function isControlLocked() {
  return isMotionBusy || isRecovering || state.klipperState !== "ready";
}

function renderLockBanner() {
  if (state.klipperState === "ready") return "";
  const extra = klipperMsg ? `（${klipperMsg}）` : "";
  return `<div class="feedback-line err" style="margin-bottom:12px">主板当前状态：${state.klipperState}${extra}，运动按钮已自动锁定。请先点右上角「恢复启动」。</div>`;
}

function persist() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
}

function logMsg(txt) {
  const ts = new Date().toTimeString().slice(0, 8);
  logLines.push(`[${ts}] ${txt}`);
  if (logLines.length > 120) logLines = logLines.slice(-120);
  const box = document.getElementById("console-log");
  if (box) { box.textContent = logLines.join("\n"); box.scrollTop = box.scrollHeight; }
}

async function apiJson(url, opts = {}) {
  const res = await fetch(url, opts);
  const txt = await res.text();
  let data = null;
  try { data = JSON.parse(txt); } catch { data = { raw: txt }; }
  if (!res.ok) throw new Error(data?.error?.message || data?.error || `请求失败 (${res.status})`);
  return data;
}

async function runGcode(script) {
  logMsg(`>>> ${script.replace(/\n/g, " ; ")}`);
  return apiJson(`/moonraker/printer/gcode/script?script=${encodeURIComponent(script)}`, { method: "POST" });
}

function renderStepBar() {
  const bar = document.getElementById("step-bar");
  bar.innerHTML = "";
  const tabs = [...STEPS.map((s) => ({ id: s.id, text: s.tab })), { id: "summary", text: "5. 完成保存" }];
  tabs.forEach((t, idx) => {
    const btn = document.createElement("button");
    btn.type = "button";
    let cls = "step-tab";
    if (idx === state.stepIdx) cls += " active";
    else if (idx < STEPS.length) {
      const st = state.axes[t.id].status;
      if (st === "ok" || st === "both_up") cls += " done-ok";
      else if (["reversed", "both_down", "left_up_right_down", "left_down_right_up"].includes(st)) cls += " done-warn";
      else if (st !== "untested") cls += " done-err";
    }
    btn.className = cls;
    btn.textContent = t.text;
    btn.addEventListener("click", () => {
      state.stepIdx = idx;
      actionFeedback = { msg: "", isErr: false };
      persist();
      renderAll();
    });
    bar.appendChild(btn);
  });
}

function renderAxisStage(step) {
  const stage = document.getElementById("wizard-stage");
  const rec = state.axes[step.id];
  const locked = isControlLocked();
  stage.innerHTML = `
    <div class="stage-kicker">${step.tab}（${state.stepIdx + 1} / 5）</div>
    <h2 class="stage-title">${step.title}</h2>
    <p class="stage-desc">${step.guide}<br><strong>注意：测方向这一步不会遇限位自动停，请先把部位手推到中间，点一下等按钮恢复再点下一次。</strong></p>
    ${renderLockBanner()}
    <div class="action-area">
      <div class="action-label">第一步：点下面按钮让机器动一下（每次动完会自动松开电机，不烫）</div>
      <div class="action-btns">
        ${step.actions.map((a, i) => `
          <button class="btn ${a.primary ? "btn-blue" : "btn-sec"} act-btn" data-idx="${i}" type="button" ${locked ? "disabled" : ""}>${a.label}</button>
        `).join("")}
      </div>
      ${actionFeedback.msg ? `<div class="feedback-line ${actionFeedback.isErr ? "err" : ""}">${actionFeedback.msg}</div>` : ""}
    </div>
    <div class="action-label">第二步：刚才实际发生了什么？（点选一个）</div>
    <div class="choice-grid">
      ${step.choices.map((c) => {
        const selCls = rec.status === c.val ? `sel-${c.tone}` : "";
        return `<button class="choice-btn ${selCls}" data-val="${c.val}" type="button">${c.label}</button>`;
      }).join("")}
    </div>
    <div id="wrong-axis-wrap" class="${rec.status === "wrong_axis" ? "" : "hidden"}">
      <select id="sel-wrong-axis" class="sub-input">
        <option value="">-- 请选择实际动了哪一个部位 --</option>
        ${STEPS.map((x) => `<option value="${x.id}" ${rec.movedAxis === x.id ? "selected" : ""}>${x.tab}</option>`).join("")}
      </select>
    </div>
    <input id="inp-note" class="sub-input" type="text" placeholder="还有什么想补充的现象？（可不填，例如：有异响/感觉卡住了）" value="${rec.note || ""}" />
    <div class="nav-row">
      <button id="btn-prev" class="btn btn-sec" type="button" ${state.stepIdx === 0 ? "disabled" : ""}>← 上一步</button>
      <button id="btn-next" class="btn btn-blue" type="button">下一步 →</button>
    </div>
  `;

  stage.querySelectorAll(".act-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      if (isMotionBusy) return;
      const act = step.actions[Number(btn.dataset.idx)];
      isMotionBusy = true;
      actionFeedback = { msg: "动作执行中，请勿重复点击，盯住机器...", isErr: false };
      renderAxisStage(step);
      try {
        if (act.kind === "buzz") {
          await runGcode(`INT_BUZZ AXIS=${step.id}`);
          state.axes[step.id].buzzed = true;
          actionFeedback = { msg: `「${act.label}」已执行，请感受电机有没有震动或响声。`, isErr: false };
        } else if (act.kind === "buzz_axis") {
          await runGcode(`INT_BUZZ AXIS=${act.axis}`);
          state.axes[step.id].buzzed = true;
          if (act.axis === "stepper_z") state.axes[step.id].buzzedLeft = true;
          if (act.axis === "stepper_z1") state.axes[step.id].buzzedRight = true;
          actionFeedback = { msg: `「${act.label}」已执行，请感受对应电机有没有震动或响声。`, isErr: false };
        } else if (act.kind === "gcode") {
          await runGcode(act.gcode);
          actionFeedback = { msg: `「${act.label}」已完成并松开电机，请选下面的实际现象。`, isErr: false };
        } else {
          await runGcode(`INT_JOG AXIS=${step.id} DIST=${act.dist} VEL=${act.vel}\nM400\nM84`);
          actionFeedback = { msg: `「${act.label}」已完成并松开电机，请选下面的实际现象。`, isErr: false };
        }
        persist();
      } catch (err) {
        actionFeedback = { msg: `执行失败：${err.message}`, isErr: true };
      } finally {
        await new Promise((r) => setTimeout(r, 600));
        isMotionBusy = false;
        renderAxisStage(step);
      }
    });
  });

  stage.querySelectorAll(".choice-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.axes[step.id].status = btn.dataset.val;
      persist();
      renderAll();
    });
  });

  const selWrong = document.getElementById("sel-wrong-axis");
  if (selWrong) {
    selWrong.addEventListener("change", () => {
      state.axes[step.id].movedAxis = selWrong.value;
      persist();
    });
  }
  document.getElementById("inp-note").addEventListener("input", (e) => {
    state.axes[step.id].note = e.target.value;
    persist();
  });
  document.getElementById("btn-prev").addEventListener("click", () => {
    state.stepIdx = Math.max(0, state.stepIdx - 1);
    actionFeedback = { msg: "", isErr: false };
    persist();
    renderAll();
  });
  document.getElementById("btn-next").addEventListener("click", () => {
    state.stepIdx = Math.min(STEPS.length, state.stepIdx + 1);
    actionFeedback = { msg: "", isErr: false };
    persist();
    renderAll();
  });
}

function renderSummaryStage() {
  const stage = document.getElementById("wizard-stage");
  const all4MotionOk =
    state.axes.stepper_x.status === "ok" &&
    state.axes.stepper_y.status === "ok" &&
    state.axes.dual_z.status === "both_up";
  const locked = isControlLocked();
  stage.innerHTML = `
    <div class="stage-kicker">最后一步（5 / 5）</div>
    <h2 class="stage-title">检查结果并保存发给 AI</h2>
    ${renderLockBanner()}
    <div class="summary-list">
      ${STEPS.map((s) => {
        const r = state.axes[s.id];
        const extra = r.status === "wrong_axis" && r.movedAxis ? `（动了 ${r.movedAxis}）` : "";
        return `<div class="summary-item"><strong>${s.tab}</strong><span>${choiceLabel(s, r.status)}${extra}${r.note ? " · " + r.note : ""}</span></div>`;
      }).join("")}
    </div>
    ${all4MotionOk ? `
      <div class="home-box">
        <strong>四个运动轴方向全对！如果方便，可以按顺序试一下自动回零（每点一个手放急停旁）：</strong>
        ${HOME_ITEMS.map((h) => `
          <div class="home-row">
            <button class="btn btn-amber act-home" data-cmd="${h.cmd}" type="button" ${locked ? "disabled" : ""}>${h.label}</button>
            <select class="sel-home" data-hid="${h.id}">
              ${["未测", "成功停住", "走反了赶紧停了", "撞到了没停"].map((o) => `<option value="${o}" ${state.homing[h.id].result === o ? "selected" : ""}>${o}</option>`).join("")}
            </select>
          </div>
        `).join("")}
        ${homeFeedback.msg ? `<div class="feedback-line ${homeFeedback.isErr ? "err" : ""}">${homeFeedback.msg}</div>` : ""}
      </div>
    ` : `
      <div class="warn-box">还有方向不对或没动的部位，现在<strong>不用测回零</strong>。直接点下面绿色大按钮保存，回聊天框说「测完了」，我来帮你改配置或排查。</div>
    `}
    <button id="btn-save-final" class="btn btn-green btn-lg" type="button">保存全部结果（发给 AI）</button>
    <div id="save-result" class="${state.savedInfo ? "save-ok" : "hidden"}">${state.savedInfo}</div>
    <div class="nav-row" style="margin-top:16px">
      <button id="btn-prev" class="btn btn-sec" type="button">← 返回修改第 4 步</button>
      <span class="muted">保存后直接回聊天框说「测完了」</span>
    </div>
  `;

  stage.querySelectorAll(".act-home").forEach((btn) => {
    btn.addEventListener("click", async () => {
      if (isControlLocked()) return;
      if (!confirm(`确认开始「${btn.textContent}」？请确保手在急停旁！`)) return;
      isMotionBusy = true;
      homeFeedback = { msg: `正在执行「${btn.textContent}」（Z 回顶最长约 30 秒），请盯紧机器、切勿重复点击...`, isErr: false };
      renderSummaryStage();
      try {
        await runGcode(btn.dataset.cmd);
        homeFeedback = { msg: `「${btn.textContent}」已完成，请在下拉框选择实际现象。`, isErr: false };
      } catch (err) {
        homeFeedback = { msg: `回零异常：${err.message}`, isErr: true };
        logMsg(`回零出错: ${err.message}`);
      } finally {
        await new Promise((r) => setTimeout(r, 600));
        isMotionBusy = false;
        await pollStatus();
        renderSummaryStage();
      }
    });
  });
  stage.querySelectorAll(".sel-home").forEach((sel) => {
    sel.addEventListener("change", () => {
      state.homing[sel.dataset.hid].result = sel.value;
      persist();
    });
  });
  document.getElementById("btn-save-final").addEventListener("click", async () => {
    const payload = buildPayload();
    try {
      const res = await apiJson("/api/save_report", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const textSum = STEPS.map((s) => `${s.tab}: ${choiceLabel(s, state.axes[s.id].status)}`).join("\n");
      try { await navigator.clipboard.writeText(textSum); } catch {}
      state.savedInfo = `保存成功（已写入 ${res.latest}，结果也已复制到剪贴板）！现在回到聊天框回复「测完了」即可。`;
      persist();
      renderSummaryStage();
    } catch (err) {
      alert(`保存失败：${err.message}`);
    }
  });
  document.getElementById("btn-prev").addEventListener("click", () => {
    state.stepIdx = STEPS.length - 1;
    persist();
    renderAll();
  });
}

function renderAll() {
  renderStepBar();
  if (state.stepIdx < STEPS.length) renderAxisStage(STEPS[state.stepIdx]);
  else renderSummaryStage();
}

async function pollStatus() {
  if (isPolling) return;
  isPolling = true;
  const pill = document.getElementById("conn-pill");
  const recBtn = document.getElementById("btn-recover");
  const prevState = state.klipperState;
  try {
    const info = (await apiJson("/moonraker/printer/info")).result;
    state.klipperState = info.state;
    klipperMsg = (info.state_message || "").split("\n")[0];
    if (info.state === "ready") {
      pill.textContent = "已连接 · 就绪";
      pill.className = "pill pill-ok";
      recBtn.classList.add("hidden");
    } else {
      pill.textContent = `状态: ${info.state}`;
      pill.className = "pill pill-err";
      recBtn.classList.remove("hidden");
    }
    const q = "/moonraker/printer/objects/query?extruder&heater_bed";
    const st = (await apiJson(q)).result.status;
    document.getElementById("temp-summary").textContent =
      `热端 ${st.extruder.temperature.toFixed(0)}°C · 热床 ${st.heater_bed.temperature.toFixed(0)}°C`;

    const gs = (await apiJson("/moonraker/server/gcode_store?count=15")).result.gcode_store || [];
    gs.forEach((m) => {
      const k = `${m.time}|${m.message}`;
      if (!seenKeys.has(k)) {
        seenKeys.add(k);
        if (m.type === "response") logMsg(`[主板] ${m.message}`);
        if (m.message.includes("stepper_x:")) {
          const pairs = m.message.match(/\b(stepper_x|stepper_y|stepper_z|z1):(open|TRIGGERED)\b/g);
          if (pairs) {
            pairs.forEach((p) => { const [a, v] = p.split(":"); state.endstops[a] = v; });
            document.getElementById("adv-es-text").textContent = `限位状态：${pairs.join(" | ")}`;
            persist();
          }
        }
      }
    });
  } catch {
    state.klipperState = "offline";
    klipperMsg = "";
    pill.textContent = "未连上主板";
    pill.className = "pill pill-err";
  } finally {
    isPolling = false;
    if (state.klipperState !== prevState) renderAll();
  }
}

function bindGlobalEvents() {
  document.getElementById("btn-estop").addEventListener("click", async () => {
    try { await apiJson("/moonraker/printer/emergency_stop", { method: "POST" }); logMsg("已发送紧急停止"); }
    catch (err) { logMsg(`急停出错: ${err.message}`); }
    await pollStatus();
  });
  document.getElementById("btn-recover").addEventListener("click", async () => {
    const btn = document.getElementById("btn-recover");
    if (isRecovering) return;
    isRecovering = true;
    btn.disabled = true;
    btn.textContent = "恢复中...";
    renderAll();
    try {
      const res = await apiJson("/api/recover", { method: "POST" });
      logMsg(`已恢复就绪（方式：${res.method}）`);
      homeFeedback = { msg: "", isErr: false };
      actionFeedback = { msg: "", isErr: false };
    } catch (err) {
      logMsg(`恢复失败: ${err.message}`);
      homeFeedback = { msg: `恢复失败：${err.message}`, isErr: true };
    } finally {
      isRecovering = false;
      btn.disabled = false;
      btn.textContent = "恢复启动";
      await pollStatus();
      renderAll();
    }
  });
  document.getElementById("btn-connect").addEventListener("click", async () => {
    try {
      await apiJson("/api/config", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          cb1_ip: document.getElementById("cb1-ip").value.trim(),
          cb1_port: Number(document.getElementById("cb1-port").value),
        }),
      });
      await pollStatus();
    } catch (err) { logMsg(`重连失败: ${err.message}`); }
  });
  document.getElementById("btn-release-all").addEventListener("click", () => runGcode("M84").catch((e) => logMsg(e.message)));
  document.getElementById("btn-query-es").addEventListener("click", () => runGcode("QUERY_ENDSTOPS").catch((e) => logMsg(e.message)));
  document.getElementById("btn-download-json").addEventListener("click", () => {
    const blob = new Blob([JSON.stringify(buildPayload(), null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `FoldMix_总测验向结果_${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
  });
  document.getElementById("btn-reset").addEventListener("click", () => {
    if (!confirm("确定清空所有步骤重新测吗？")) return;
    state = createDefaultState();
    actionFeedback = { msg: "", isErr: false };
    persist();
    renderAll();
  });
}

(async function init() {
  renderAll();
  bindGlobalEvents();
  try {
    const cfg = await apiJson("/api/config");
    document.getElementById("cb1-ip").value = cfg.cb1_ip;
    document.getElementById("cb1-port").value = cfg.cb1_port;
  } catch {}
  await pollStatus();
  setInterval(pollStatus, 2000);
})();
