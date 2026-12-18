(() => {
  'use strict';

  const state = {
    printerInfo: null,
    objectsList: [],
    hasHeaters: { extruder: false, wax_nozzle: false, heater_bed: false },
    kinematics: 'none',
    jogStep: 1,
    pollTimer: null,
    isPolling: false,
    homedAxes: '',
    extruderTemp: null,
    printState: 'standby',
    hasTempFanMacro: false,
    hasPlungeMacro: false,
    hasDemoMacro: false,
    hasBedMeshObj: false,
    manualProbeActive: false,
    manualProbeZ: null,
    tempHistory: {},
    consoleOpen: false,
    fanThreshold: 56.0,
    rulesInitialized: false,
  };

  const $ = (id) => document.getElementById(id);

  function showToast(msg, type = 'info') {
    const box = $('toast-container');
    const el = document.createElement('div');
    el.className = `toast ${type}`;
    el.textContent = msg;
    box.appendChild(el);
    setTimeout(() => el.remove(), 3400);
  }

  async function apiGet(path) {
    const res = await fetch(path, { cache: 'no-store' });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return res.json();
  }

  async function apiPost(path, body = null) {
    const opts = { method: 'POST' };
    if (body instanceof FormData) {
      opts.body = body;
    }
    const res = await fetch(path, opts);
    const data = await res.json().catch(() => ({}));
    if (!res.ok || data.error) {
      const msg = data?.error?.message || (typeof data?.error === 'string' ? data.error : '') || `HTTP ${res.status}`;
      throw new Error(msg);
    }
    return data;
  }

  async function runGcode(script) {
    await apiPost(`/printer/gcode/script?script=${encodeURIComponent(script)}`);
    await refreshFast();
  }

  function formatDuration(sec) {
    const s = Math.max(0, Math.floor(sec || 0));
    const m = String(Math.floor(s / 60)).padStart(2, '0');
    const r = String(s % 60).padStart(2, '0');
    return `${m}:${r}`;
  }

  function updatePlungePreview() {
    const mm = parseFloat($('input-plunge-mm').value) || 0;
    const speed = parseFloat($('input-plunge-speed').value) || 0;
    const lead = parseFloat($('input-plunge-lead').value) || 0;
    const box = $('plunge-preview');
    if (mm <= 0 || speed <= 0 || lead <= 0) {
      box.innerHTML = '请输入大于 0 的距离、速度和导程参数。';
      return;
    }
    const stepsPerMm = (200 * 16) / lead;
    const totalPulses = Math.round(mm * stepsPerMm);
    const rateHz = (speed * stepsPerMm).toFixed(1);
    const timeS = (mm / speed).toFixed(3);
    box.innerHTML = `换算预览：<strong>${stepsPerMm.toFixed(0)}</strong> 脉冲/mm · 总脉冲 <strong>${totalPulses.toLocaleString()}</strong> · 频率 <strong>${rateHz} Hz</strong> · 预计 <strong>${timeS} s</strong>`;
  }

  function renderHeader(info) {
    const st = info?.state || 'disconnected';
    $('host-subtitle').textContent = `${info?.hostname || 'bigtreetech-cb1'} · ${info?.software_version || ''}`;
    const pill = $('pill-klipper-state');
    pill.className = 'pill';
    const banner = $('alert-banner');

    if (st === 'ready') {
      pill.textContent = '就绪 Ready';
      pill.classList.add('pill-ready');
      banner.classList.add('hidden');
    } else if (st === 'shutdown' || st === 'error') {
      pill.textContent = st === 'shutdown' ? '急停/停机 Shutdown' : '错误 Error';
      pill.classList.add('pill-error');
      $('alert-title').textContent = st === 'shutdown' ? '设备已触发停机保护 (Shutdown)' : 'Klipper 状态异常 (Error)';
      $('alert-message').textContent = (info?.state_message || '请确认安全后点击恢复。').replace(/\n+/g, ' ');
      banner.classList.remove('hidden');
    } else {
      pill.textContent = `状态: ${st}`;
      pill.classList.add('pill-warn');
      banner.classList.add('hidden');
    }
  }

  function renderToolheadAndInterlock(status) {
    const toolBadge = $('pill-toolhead');
    if (state.hasHeaters.wax_nozzle) {
      toolBadge.textContent = '蜡材双温头 (EBB42)';
      toolBadge.className = 'pill pill-ready';
    } else if (state.hasHeaters.extruder) {
      toolBadge.textContent = 'PLA 打印头 (Sprite Pro)';
      toolBadge.className = 'pill pill-ready';
    } else {
      toolBadge.textContent = '空载安全模式 (toolhead_none)';
      toolBadge.className = 'pill';
    }

    const btn = status['gcode_button fold_interlock_readonly'] || status['gcode_button fold_interlock'];
    const interlockPill = $('pill-interlock');
    if (btn) {
      const pressed = btn.state === 'PRESSED';
      interlockPill.textContent = pressed ? 'PF0 互锁口: 高电平/PRESSED' : 'PF0 互锁口: 断开/RELEASED';
      interlockPill.className = `pill ${pressed ? 'pill-ready' : 'pill-warn'}`;
    } else {
      const homed = state.homedAxes === 'xyz';
      interlockPill.title = '三轴回零状态';
      interlockPill.textContent = homed ? '回零: XYZ 就绪' : '未回零 (先 G28)';
      interlockPill.className = `pill ${homed ? 'pill-ready' : 'pill-warn'}`;
    }

    const overlay = $('jog-lock-overlay');
    const kinBadge = $('badge-kinematics');
    kinBadge.textContent = `kinematics: ${state.kinematics}`;
    if (state.kinematics === 'none') {
      overlay.classList.remove('hidden');
      $('badge-plunge-mode').textContent = '安全换算模式 (未接电机)';
    } else {
      overlay.classList.add('hidden');
      $('badge-plunge-mode').textContent = '实机挤出下压模式';
    }
  }

  function renderJob(status) {
    const ps = status.print_stats || {};
    const vsd = status.virtual_sdcard || {};
    const ds = status.display_status || {};
    const pr = status.pause_resume || {};

    const jobState = ps.state || 'standby';
    const fname = ps.filename || '待机中（未选择脚本）';
    $('job-filename').textContent = fname;
    $('job-display-msg').textContent = ds.message || `状态：${jobState}`;

    const curL = ps.info?.current_layer ?? 0;
    const totL = ps.info?.total_layer ?? 0;
    $('job-layer').textContent = `${curL} / ${totL}`;
    $('job-duration').textContent = formatDuration(ps.total_duration);

    const pct = Math.round((vsd.progress || ds.progress || 0) * 100);
    $('job-percent').textContent = `${pct}%`;
    $('job-progress-bar').style.width = `${pct}%`;

    const isPrinting = jobState === 'printing';
    const isPaused = jobState === 'paused' || Boolean(pr.is_paused);
    $('btn-job-start').disabled = isPrinting || isPaused;
    $('btn-job-pause').disabled = !isPrinting;
    $('btn-job-resume').disabled = !isPaused;
    $('btn-job-cancel').disabled = !(isPrinting || isPaused);
  }

  function renderThermals(status) {
    const container = $('thermal-cards');
    const sensors = [];

    if (status['temperature_sensor CB1_CPU']) {
      sensors.push({
        key: 'temperature_sensor CB1_CPU',
        label: 'CB1 核心板 CPU',
        temp: status['temperature_sensor CB1_CPU'].temperature,
        target: null,
        color: '#2b5b64',
      });
    }
    if (status['temperature_sensor M8P_MCU']) {
      sensors.push({
        key: 'temperature_sensor M8P_MCU',
        label: 'M8P 主控 STM32',
        temp: status['temperature_sensor M8P_MCU'].temperature,
        target: null,
        color: '#00ae42',
      });
    }
    if (status.extruder) {
      sensors.push({
        key: 'extruder',
        label: state.hasHeaters.wax_nozzle ? '蜡筒温区 1 (HE0)' : '挤出头热端',
        temp: status.extruder.temperature,
        target: status.extruder.target,
        color: '#e86a24',
      });
    }
    if (status['heater_generic wax_nozzle']) {
      sensors.push({
        key: 'heater_generic wax_nozzle',
        label: '蜡嘴温区 2 (PT1000)',
        temp: status['heater_generic wax_nozzle'].temperature,
        target: status['heater_generic wax_nozzle'].target,
        color: '#d97706',
      });
    }
    if (status.heater_bed) {
      sensors.push({
        key: 'heater_bed',
        label: '热床温度',
        temp: status.heater_bed.temperature,
        target: status.heater_bed.target,
        color: '#2563eb',
      });
    }

    container.innerHTML = sensors
      .map((s) => {
        const val = typeof s.temp === 'number' ? `${s.temp.toFixed(1)}°C` : '--';
        const tgt = typeof s.target === 'number' ? `<span class="thermal-target"> / ${s.target.toFixed(0)}°C</span>` : '';
        return `
          <div class="thermal-tile">
            <div class="thermal-name">
              <span>${s.label}</span>
              <span class="thermal-dot" style="background:${s.color}"></span>
            </div>
            <div class="thermal-value">${val}${tgt}</div>
          </div>`;
      })
      .join('');
  }

  function drawTempChart() {
    const canvas = $('temp-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const w = canvas.width;
    const h = canvas.height;
    ctx.clearRect(0, 0, w, h);

    const seriesMeta = [
      { key: 'temperature_sensor CB1_CPU', color: '#2b5b64', name: 'CB1 CPU' },
      { key: 'temperature_sensor M8P_MCU', color: '#00ae42', name: 'M8P MCU' },
      { key: 'extruder', color: '#e86a24', name: '热端/筒身' },
      { key: 'heater_generic wax_nozzle', color: '#d97706', name: '蜡嘴' },
      { key: 'heater_bed', color: '#2563eb', name: '热床' },
    ];

    const active = seriesMeta
      .map((m) => ({ ...m, vals: (state.tempHistory[m.key]?.temperatures || []).slice(-120) }))
      .filter((m) => m.vals.length > 1);

    const padL = 42, padR = 14, padT = 16, padB = 22;
    const plotW = w - padL - padR;
    const plotH = h - padT - padB;

    let minT = 20;
    let maxT = Math.max(70, state.fanThreshold + 8);
    active.forEach((s) => {
      s.vals.forEach((v) => {
        if (v > 0) {
          minT = Math.min(minT, Math.floor(v - 5));
          maxT = Math.max(maxT, Math.ceil(v + 5));
        }
      });
    });

    const yFor = (t) => padT + plotH - ((t - minT) / Math.max(1, maxT - minT)) * plotH;

    // 网格与刻度
    ctx.strokeStyle = '#e2e8f0';
    ctx.lineWidth = 1;
    ctx.fillStyle = '#64748b';
    ctx.font = '11px sans-serif';
    const steps = 4;
    for (let i = 0; i <= steps; i++) {
      const tVal = minT + ((maxT - minT) * i) / steps;
      const y = yFor(tVal);
      ctx.beginPath();
      ctx.moveTo(padL, y);
      ctx.lineTo(w - padR, y);
      ctx.stroke();
      ctx.fillText(`${tVal.toFixed(0)}°`, 6, y + 4);
    }

    // 56.0°C 风扇联动阈值虚线（仅在启用温度联动宏时显示）
    if (state.hasTempFanMacro) {
      const threshY = yFor(state.fanThreshold);
      if (threshY >= padT && threshY <= h - padB) {
        ctx.save();
        ctx.setLineDash([5, 4]);
        ctx.strokeStyle = '#dc2626';
        ctx.lineWidth = 1.3;
        ctx.beginPath();
        ctx.moveTo(padL, threshY);
        ctx.lineTo(w - padR, threshY);
        ctx.stroke();
        ctx.fillStyle = '#dc2626';
        ctx.fillText(`${state.fanThreshold.toFixed(1)}°C 联动线`, padL + 6, threshY - 5);
        ctx.restore();
      }
    }

    // 绘制曲线
    active.forEach((s) => {
      ctx.strokeStyle = s.color;
      ctx.lineWidth = 2;
      ctx.beginPath();
      s.vals.forEach((v, idx) => {
        const x = padL + (idx / Math.max(1, s.vals.length - 1)) * plotW;
        const y = yFor(v);
        if (idx === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      });
      ctx.stroke();
    });
  }

  function renderFanLinkage(status) {
    const fan = status['gcode_macro _TEMP_FAN_STATE'];
    if (!fan) return;
    state.fanThreshold = Number(fan.threshold ?? 56.0);
    $('temp-chart-hint').textContent = `红色虚线：${state.fanThreshold.toFixed(1)} °C 风扇联动线`;

    const badge = $('badge-fan-status');
    const visual = $('fan-visual');
    const isOn = Boolean(fan.fan_on);
    badge.textContent = isOn ? '已触发开启 100%' : '待机监控中 0%';
    badge.className = `badge ${isOn ? 'badge-green' : ''}`;
    visual.classList.toggle('active', isOn);

    $('fan-source').textContent = fan.source || 'CB1_CPU';
    $('fan-last-temp').textContent = `${Number(fan.last_temp || 0).toFixed(2)} °C`;
    $('fan-speed-pct').textContent = `${Math.round(Number(fan.fan_speed || 0) * 100)}%`;
    $('fan-triggers').textContent = String(fan.trigger_count || 0);

    if (!state.rulesInitialized) {
      $('input-fan-thresh').value = Number(fan.threshold ?? 56.0).toFixed(1);
      $('input-fan-hyst').value = Number(fan.hysteresis ?? 2.0).toFixed(1);
      state.rulesInitialized = true;
    }
  }

  function renderR4Status(status) {
    const zOff = Number(status.gcode_move?.homing_origin?.[2] || 0);
    const zEl = $('z-offset-val');
    if (zEl) {
      const sign = zOff > 0.0005 ? '+' : '';
      zEl.textContent = `${sign}${zOff.toFixed(2)} mm`;
    }

    const pos = status.gcode_move?.gcode_position || status.toolhead?.position;
    const posEl = $('jog-pos-readout');
    if (posEl && Array.isArray(pos) && pos.length >= 3) {
      const hTxt = state.homedAxes === 'xyz' ? 'XYZ 已回零' : state.homedAxes ? `已回零: ${state.homedAxes.toUpperCase()}` : '未回零';
      posEl.textContent = `坐标：X ${Number(pos[0]).toFixed(1)} · Y ${Number(pos[1]).toFixed(1)} · Z ${Number(pos[2]).toFixed(2)} mm（${hTxt}）`;
    }

    const badgeH = $('badge-r4-homed');
    if (badgeH) {
      const ok = state.homedAxes === 'xyz';
      badgeH.textContent = ok ? 'XYZ 已回零' : '未回零';
      badgeH.className = `badge ${ok ? 'badge-green' : ''}`;
    }
    const pf = $('r4-part-fan');
    if (pf) pf.textContent = `${Math.round(Number(status.fan?.speed || 0) * 100)}%`;
    const hf = $('r4-hotend-fan');
    if (hf) hf.textContent = `${Math.round(Number(status['heater_fan sprite_hotend_fan']?.speed || 0) * 100)}%`;
    const bf = $('r4-box-fans');
    if (bf) {
      const s0 = status['fan_generic box_fan_tmc']?.speed;
      const s1 = status['fan_generic box_fan_cb1']?.speed;
      bf.textContent = (typeof s0 === 'number' && typeof s1 === 'number')
        ? `${Math.round(s0 * 100)}% / ${Math.round(s1 * 100)}%`
        : '--';
    }
  }

  function renderBedMesh(status) {
    const card = $('card-bed-mesh');
    if (!card || !state.hasBedMeshObj) return;

    const mp = status.manual_probe || {};
    const bm = status.bed_mesh || {};
    const active = Boolean(mp.is_active);
    state.manualProbeActive = active;
    state.manualProbeZ = typeof mp.z_position === 'number' ? mp.z_position : null;

    $('mesh-active-box')?.classList.toggle('hidden', !active);
    $('mesh-idle-actions')?.classList.toggle('hidden', active);

    const badge = $('badge-mesh-state');
    const summary = $('mesh-summary');
    const prof = bm.profile_name || '';

    if (badge) {
      if (active) {
        badge.textContent = '9 点调平进行中';
        badge.className = 'badge badge-orange';
      } else if (prof) {
        badge.textContent = `已加载 ${prof}`;
        badge.className = 'badge badge-green';
      } else {
        badge.textContent = '未建立网格';
        badge.className = 'badge';
      }
    }

    if (summary) {
      const matrix = Array.isArray(bm.probed_matrix) ? bm.probed_matrix.flat().filter((v) => typeof v === 'number') : [];
      if (active) {
        summary.textContent = '正在执行 3×3 引导式手调网格（X 35..175 · Y 15..135），请按下方提示逐点微调并确认。';
      } else if (prof && matrix.length > 0) {
        const minZ = Math.min(...matrix);
        const maxZ = Math.max(...matrix);
        summary.textContent = `已加载网格 ${prof} · Z 范围 ${minZ.toFixed(2)} ~ ${maxZ.toFixed(2)} mm（高低差 ${(maxZ - minZ).toFixed(2)} mm）`;
      } else if (bm.profiles && Object.keys(bm.profiles).length > 0) {
        summary.textContent = `主板已保存网格：${Object.keys(bm.profiles).join(', ')}（PRINT_START 开打时自动加载）。`;
      } else {
        summary.textContent = '尚未建立 9 点床网：先点 ① 半热预热，床到 60°C 后点 ② 开始 9 点自动飞点调平，完成后点 ③ 保存。';
      }
    }

    const btnSave = $('btn-mesh-save');
    if (btnSave) {
      btnSave.disabled = active || !prof || state.printState === 'printing';
    }

    if (active) {
      const zEl = $('mesh-cur-z');
      if (zEl) {
        zEl.textContent = state.manualProbeZ !== null ? `当前高度：Z ${state.manualProbeZ.toFixed(3)} mm` : '当前高度：Z -- mm';
      }
      const pos = status.toolhead?.position;
      const xyEl = $('mesh-cur-xy');
      if (xyEl && Array.isArray(pos) && pos.length >= 2) {
        xyEl.textContent = `X ${Number(pos[0]).toFixed(1)} · Y ${Number(pos[1]).toFixed(1)}`;
      }
      document.querySelectorAll('.chip-testz').forEach((btn) => {
        const tz = parseFloat(btn.dataset.tz);
        if (state.manualProbeZ === null) {
          btn.disabled = false;
        } else if (tz === -1) {
          btn.disabled = state.manualProbeZ <= 1.2;
        } else if (tz === -0.5) {
          btn.disabled = state.manualProbeZ <= 0.6;
        } else {
          btn.disabled = false;
        }
      });
    }
  }

  async function refreshObjectsMeta() {
    const data = await apiGet('/printer/objects/list');
    state.objectsList = data?.result?.objects || [];
    state.hasHeaters.extruder = state.objectsList.includes('extruder');
    state.hasHeaters.wax_nozzle = state.objectsList.includes('heater_generic wax_nozzle');
    state.hasHeaters.heater_bed = state.objectsList.includes('heater_bed');
    state.hasTempFanMacro = state.objectsList.includes('gcode_macro _TEMP_FAN_STATE');
    state.hasPlungeMacro = state.objectsList.includes('gcode_macro PLUNGE_MM');
    state.hasDemoMacro = state.objectsList.includes('gcode_macro RUN_DEMO_SEQUENCE');
    state.hasBedMeshObj = state.objectsList.includes('bed_mesh');

    $('card-bed-mesh')?.classList.toggle('hidden', !state.hasBedMeshObj);
    $('card-wax-plunge')?.classList.toggle('hidden', !state.hasPlungeMacro && !state.hasHeaters.wax_nozzle);
    $('card-fan-linkage')?.classList.toggle('hidden', !state.hasTempFanMacro);
    $('card-r4-status')?.classList.toggle('hidden', state.hasTempFanMacro);
    $('btn-demo-seq')?.classList.toggle('hidden', !state.hasDemoMacro);
    const chartHint = $('temp-chart-hint');
    if (chartHint && !state.hasTempFanMacro) {
      chartHint.textContent = '图例：热端(橙) · 热床(蓝) · CB1(青) · M8P(绿)';
    }

    const cfgRes = await apiGet('/printer/objects/query?configfile');
    state.kinematics = cfgRes?.result?.status?.configfile?.settings?.printer?.kinematics || 'none';
  }

  async function refreshFast() {
    if (state.isPolling) return;
    state.isPolling = true;
    try {
      const infoRes = await apiGet('/printer/info');
      state.printerInfo = infoRes?.result || {};
      renderHeader(state.printerInfo);

      if (state.objectsList.length === 0) {
        await refreshObjectsMeta();
      }

      const queryKeys = [
        'print_stats',
        'virtual_sdcard',
        'display_status',
        'pause_resume',
        'toolhead',
        'gcode_move',
        'bed_mesh',
        'manual_probe',
        'fan',
        'heater_fan sprite_hotend_fan',
        'fan_generic box_fan_tmc',
        'fan_generic box_fan_cb1',
        'temperature_sensor CB1_CPU',
        'temperature_sensor M8P_MCU',
        'gcode_macro _TEMP_FAN_STATE',
        'gcode_button fold_interlock_readonly',
        'gcode_button fold_interlock',
        'extruder',
        'heater_generic wax_nozzle',
        'heater_bed',
      ].filter((k) => state.objectsList.includes(k));

      if (queryKeys.length > 0) {
        const qs = queryKeys.map((k) => encodeURIComponent(k)).join('&');
        const objRes = await apiGet(`/printer/objects/query?${qs}`);
        const st = objRes?.result?.status || {};
        state.extruderTemp = typeof st.extruder?.temperature === 'number' ? st.extruder.temperature : null;
        state.printState = st.print_stats?.state || 'standby';
        state.homedAxes = st.toolhead?.homed_axes || '';
        renderToolheadAndInterlock(st);
        renderJob(st);
        renderThermals(st);
        renderFanLinkage(st);
        renderR4Status(st);
        renderBedMesh(st);
      }

      const tempStore = await apiGet('/server/temperature_store');
      state.tempHistory = tempStore?.result || {};
      drawTempChart();

      const gcodeRes = await apiGet('/server/gcode_store?count=40');
      renderConsole(gcodeRes?.result?.gcode_store || []);
    } catch (err) {
      $('pill-klipper-state').textContent = '离线';
      $('pill-klipper-state').className = 'pill pill-error';
    } finally {
      state.isPolling = false;
    }
  }

  async function refreshFilesAndHistory() {
    try {
      const filesRes = await apiGet('/server/files/list');
      const files = (filesRes?.result || []).slice().sort((a, b) => (b.modified || 0) - (a.modified || 0));
      const sel = $('select-gcode-file');
      const prev = sel.value;
      if (files.length === 0) {
        sel.innerHTML = '<option value="">暂无 G-code 文件（请先上传）</option>';
      } else {
        sel.innerHTML = files
          .map((f) => `<option value="${f.path}">${f.path} (${f.size} B)</option>`)
          .join('');
        if (prev && files.some((f) => f.path === prev)) sel.value = prev;
      }

      const histRes = await apiGet('/server/history/list?limit=5');
      const jobs = histRes?.result?.jobs || [];
      const list = $('history-list');
      if (jobs.length === 0) {
        list.innerHTML = '<li class="history-empty">暂无历史记录</li>';
      } else {
        list.innerHTML = jobs
          .map((j) => {
            const st = j.status === 'completed' ? '完成' : j.status === 'cancelled' ? '已取消' : j.status;
            return `<li class="history-item"><span>${j.filename}</span><span>${st} · ${Number(j.total_duration || 0).toFixed(1)}s</span></li>`;
          })
          .join('');
      }
    } catch (e) {
      // ignore background error
    }
  }

  function renderConsole(entries) {
    const log = $('console-log');
    if (entries.length > 0) {
      $('console-latest').textContent = entries[entries.length - 1].message;
    }
    const wasBottom = log.scrollHeight - log.scrollTop - log.clientHeight < 28;
    log.innerHTML = entries
      .map((e) => {
        const cls = e.type === 'command' ? 'log-cmd' : String(e.message).startsWith('!!') ? 'log-err' : 'log-res';
        const div = document.createElement('div');
        div.className = `log-line ${cls}`;
        div.textContent = e.type === 'command' ? `> ${e.message}` : e.message;
        return div.outerHTML;
      })
      .join('');
    if (wasBottom || !state.consoleOpen) {
      log.scrollTop = log.scrollHeight;
    }
  }

  function bindEvents() {
    ['input-plunge-mm', 'input-plunge-speed', 'input-plunge-lead'].forEach((id) => {
      $(id).addEventListener('input', updatePlungePreview);
    });

    document.querySelectorAll('.chip-plunge').forEach((btn) => {
      btn.addEventListener('click', () => {
        $('input-plunge-mm').value = btn.dataset.mm;
        $('input-plunge-speed').value = btn.dataset.speed;
        updatePlungePreview();
      });
    });

    $('btn-run-plunge').addEventListener('click', async () => {
      const mm = $('input-plunge-mm').value;
      const speed = $('input-plunge-speed').value;
      const lead = $('input-plunge-lead').value;
      try {
        await runGcode(`PLUNGE_MM MM=${mm} SPEED=${speed} LEAD=${lead}`);
        showToast(`已下发下压换算指令：${mm} mm @ ${speed} mm/s`, 'success');
      } catch (e) {
        showToast(`执行失败：${e.message}`, 'error');
      }
    });

    $('btn-apply-fan-rule').addEventListener('click', async () => {
      const t = $('input-fan-thresh').value;
      const h = $('input-fan-hyst').value;
      try {
        await runGcode(`SET_TEMP_FAN_RULE THRESHOLD=${t} HYSTERESIS=${h} ENABLED=1`);
        await runGcode('CHECK_TEMP_FAN_LINKAGE');
        showToast(`已更新风扇联动阈值：>${t}°C 开 / 回差 ${h}°C`, 'success');
      } catch (e) {
        showToast(`规则更新失败：${e.message}`, 'error');
      }
    });

    document.querySelectorAll('.chip-fan-test').forEach((btn) => {
      btn.addEventListener('click', async () => {
        const temp = btn.dataset.temp;
        try {
          await runGcode('UPDATE_DELAYED_GCODE ID=TEMP_FAN_WATCHDOG DURATION=0');
          await runGcode('SET_TEMP_FAN_RULE THRESHOLD=56.0 HYSTERESIS=2.0 ENABLED=1');
          await runGcode(`CHECK_TEMP_FAN_LINKAGE TEST_TEMP=${temp}`);
          showToast(`已注入边界测试温度：${temp}°C`, 'info');
        } catch (e) {
          showToast(`测试失败：${e.message}`, 'error');
        }
      });
    });

    $('btn-fan-restore').addEventListener('click', async () => {
      try {
        await runGcode('SET_TEMP_FAN_RULE THRESHOLD=56.0 HYSTERESIS=2.0 ENABLED=1');
        await runGcode('UPDATE_DELAYED_GCODE ID=TEMP_FAN_WATCHDOG DURATION=2.0');
        await runGcode('CHECK_TEMP_FAN_LINKAGE');
        showToast('已恢复 56.0°C 实时看门狗监控', 'success');
      } catch (e) {
        showToast(`恢复失败：${e.message}`, 'error');
      }
    });

    document.querySelectorAll('.chip-preset').forEach((btn) => {
      btn.addEventListener('click', async () => {
        if (!state.hasHeaters.extruder && !state.hasHeaters.heater_bed) {
          showToast('当前为空载只读模式 (kinematics: none)，接入热端/热床后启用真实控温。', 'info');
          return;
        }
        const p = btn.dataset.preset;
        try {
          if (p === 'wax55') await runGcode('M104 S55');
          else if (p === 'wax65') await runGcode('M104 S65');
          else if (p === 'pla205' || p === 'pla200') {
            await runGcode('M104 S205');
            if (state.hasHeaters.heater_bed) await runGcode('M140 S60');
          } else if (p === 'level150') {
            await runGcode('M104 S150');
            if (state.hasHeaters.heater_bed) await runGcode('M140 S60');
          } else if (p === 'cool') {
            await runGcode('TURN_OFF_HEATERS');
          }
          showToast('已下发温控预设', 'success');
        } catch (e) {
          showToast(`预设下发失败：${e.message}`, 'error');
        }
      });
    });

    document.querySelectorAll('.chip-filament').forEach((btn) => {
      btn.addEventListener('click', async () => {
        if (state.printerInfo?.state !== 'ready') return showToast('请先等待 Klipper 进入 Ready 状态', 'error');
        if (state.printState === 'printing') return showToast('打印进行中，已拦截手动装退料指令', 'error');
        if (typeof state.extruderTemp !== 'number' || state.extruderTemp < 175) {
          const cur = typeof state.extruderTemp === 'number' ? `${state.extruderTemp.toFixed(1)}°C` : '未知';
          return showToast(`喷嘴温度仅 ${cur}（需 ≥175°C 才允许挤出），请先点“PLA 205°C”预热`, 'error');
        }
        const e = parseFloat(btn.dataset.e);
        const f = parseFloat(btn.dataset.f);
        try {
          await runGcode(`M83\nG1 E${e} F${f}`);
          showToast(e > 0 ? `热态进料 +${e}mm 完成` : `热态退料 ${e}mm 完成`, 'success');
        } catch (err) {
          showToast(`装退料失败：${err.message}`, 'error');
        }
      });
    });

    document.querySelectorAll('.chip-zoff').forEach((btn) => {
      btn.addEventListener('click', async () => {
        const dz = btn.dataset.dz;
        try {
          if (dz === 'reset') {
            await runGcode('SET_GCODE_OFFSET Z=0 MOVE=1');
            showToast('首层 Z-Offset 已归零', 'info');
          } else {
            await runGcode(`SET_GCODE_OFFSET Z_ADJUST=${dz} MOVE=1`);
            showToast(`首层 Z-Offset 已微调 ${Number(dz) > 0 ? '+' : ''}${dz} mm`, 'success');
          }
        } catch (err) {
          showToast(`Z-Offset 调整失败：${err.message}`, 'error');
        }
      });
    });

    document.querySelectorAll('.step-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.step-btn').forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        state.jogStep = parseFloat(btn.dataset.step);
      });
    });

    document.querySelectorAll('.xy-btn, .z-btn').forEach((btn) => {
      btn.addEventListener('click', async () => {
        const axis = btn.dataset.axis;
        if (!state.homedAxes.includes(axis.toLowerCase())) {
          showToast('请先点击中间归零图标 (G28) 再点动', 'error');
          return;
        }
        const delta = (parseFloat(btn.dataset.dir) * state.jogStep).toFixed(2);
        const feed = axis === 'Z' ? 240 : 1800;
        try {
          await runGcode(`G91\nG1 ${axis}${delta} F${feed}\nG90`);
        } catch (e) {
          showToast(`点动失败：${e.message}`, 'error');
        }
      });
    });

    $('btn-lift-z50')?.addEventListener('click', async () => {
      if (!state.homedAxes.includes('z')) return showToast('请先执行 G28 归零再抬升至 Z=50mm', 'error');
      if (state.printState === 'printing') return showToast('打印中禁止手动抬升 Z', 'error');
      try {
        await runGcode('G90\nG1 Z50 F300');
        showToast('喷嘴已抬升至 Z=50mm 装料位', 'success');
      } catch (e) {
        showToast(`抬升失败：${e.message}`, 'error');
      }
    });

    document.querySelectorAll('.chip-part-fan').forEach((btn) => {
      btn.addEventListener('click', async () => {
        const pwm = Number(btn.dataset.pwm);
        try {
          await runGcode(pwm <= 0 ? 'M107' : `M106 S${pwm}`);
          showToast(`吹料风扇已设至 ${Math.round((pwm / 255) * 100)}%`, 'success');
        } catch (e) {
          showToast(`风扇控制失败：${e.message}`, 'error');
        }
      });
    });

    $('btn-r4-endstops')?.addEventListener('click', async () => {
      try {
        await runGcode('QUERY_ENDSTOPS');
        state.consoleOpen = true;
        $('console-drawer').classList.add('open');
        $('console-chevron').textContent = '收起 ▼';
        showToast('已查询四路限位（见底部控制台）', 'success');
      } catch (e) {
        showToast(`查限位失败：${e.message}`, 'error');
      }
    });

    $('btn-r4-motors-off')?.addEventListener('click', async () => {
      if (state.printState === 'printing') return showToast('打印中禁止关闭电机 (M84)', 'error');
      try {
        await runGcode('M84');
        showToast('已发送 M84，电机已松开（重新运动需先 G28）', 'info');
      } catch (e) {
        showToast(`M84 失败：${e.message}`, 'error');
      }
    });

    $('btn-mesh-preheat')?.addEventListener('click', async () => {
      if (!state.hasHeaters.extruder && !state.hasHeaters.heater_bed) return;
      try {
        if (state.hasHeaters.heater_bed) await runGcode('M140 S60');
        if (state.hasHeaters.extruder) await runGcode('M104 S150');
        showToast('已开始半热预热（床60°C / 嘴150°C），等热床到60°C后点②启动调平', 'success');
      } catch (e) {
        showToast(`预热失败：${e.message}`, 'error');
      }
    });

    $('btn-mesh-start')?.addEventListener('click', async () => {
      if (state.printerInfo?.state !== 'ready') return showToast('请先等待 Klipper 进入 Ready 状态', 'error');
      if (state.printState === 'printing') return showToast('打印进行中，禁止启动床网调平', 'error');
      try {
        showToast('已启动 9 点网格调平，机器正在飞往第 1 点…', 'info');
        await runGcode('FOLDMIX_MESH_START');
        showToast('已到达调平测点，请垫 A4 纸微调高度', 'success');
      } catch (e) {
        showToast(`启动调平失败：${e.message}`, 'error');
      }
    });

    document.querySelectorAll('.chip-testz').forEach((btn) => {
      btn.addEventListener('click', async () => {
        if (!state.manualProbeActive) return showToast('当前未处于 9 点调平状态', 'error');
        const tz = btn.dataset.tz;
        try {
          await runGcode(`TESTZ Z=${tz}`);
        } catch (e) {
          showToast(`TESTZ 失败：${e.message}`, 'error');
        }
      });
    });

    $('btn-mesh-accept')?.addEventListener('click', async () => {
      if (!state.manualProbeActive) return showToast('当前未处于 9 点调平状态', 'error');
      try {
        showToast('已记录该点，正在飞往下一个测点…', 'info');
        await runGcode('ACCEPT');
      } catch (e) {
        showToast(`确认失败：${e.message}`, 'error');
      }
    });

    $('btn-mesh-abort')?.addEventListener('click', async () => {
      try {
        await runGcode('ABORT');
        showToast('已取消本次网格调平', 'info');
      } catch (e) {
        showToast(`取消失败：${e.message}`, 'error');
      }
    });

    $('btn-mesh-save')?.addEventListener('click', async () => {
      if (state.printState === 'printing') return showToast('打印中禁止 SAVE_CONFIG', 'error');
      if (!window.confirm('确认将当前 9 点热床网格永久写入主板 printer.cfg 并重启 Klipper？')) return;
      try {
        showToast('正在保存网格并重启 Klipper…', 'info');
        await apiPost(`/printer/gcode/script?script=${encodeURIComponent('SAVE_CONFIG')}`);
      } catch (e) {
        // SAVE_CONFIG restarts Klipper RPC cleanly or drops connection mid-restart
      }
      state.objectsList = [];
      setTimeout(() => refreshFast(), 4000);
    });

    $('btn-home-all').addEventListener('click', async () => {
      try {
        await runGcode('G28');
      } catch (e) {
        showToast(`归零失败：${e.message}`, 'error');
      }
    });

    $('btn-job-start').addEventListener('click', async () => {
      const f = $('select-gcode-file').value;
      if (!f) return showToast('请先选择或上传脚本文件', 'error');
      try {
        await apiPost(`/printer/print/start?filename=${encodeURIComponent(f)}`);
        await refreshFast();
        await refreshFilesAndHistory();
        showToast(`开始执行：${f}`, 'success');
      } catch (e) {
        showToast(`启动失败：${e.message}`, 'error');
      }
    });

    $('btn-job-pause').addEventListener('click', async () => {
      try {
        await apiPost('/printer/print/pause');
        await refreshFast();
      } catch (e) {
        showToast(`暂停失败：${e.message}`, 'error');
      }
    });

    $('btn-job-resume').addEventListener('click', async () => {
      try {
        await apiPost('/printer/print/resume');
        await refreshFast();
      } catch (e) {
        showToast(`恢复失败：${e.message}`, 'error');
      }
    });

    $('btn-job-cancel').addEventListener('click', async () => {
      try {
        await apiPost('/printer/print/cancel');
        await refreshFast();
        await refreshFilesAndHistory();
      } catch (e) {
        showToast(`取消失败：${e.message}`, 'error');
      }
    });

    $('btn-demo-seq').addEventListener('click', async () => {
      try {
        await runGcode('RUN_DEMO_SEQUENCE');
        showToast('已完成 3 步联动演示', 'success');
      } catch (e) {
        showToast(`演示失败：${e.message}`, 'error');
      }
    });

    $('input-gcode-upload').addEventListener('change', async (ev) => {
      const file = ev.target.files?.[0];
      if (!file) return;
      const fd = new FormData();
      fd.append('file', file);
      try {
        await apiPost('/server/files/upload', fd);
        await refreshFilesAndHistory();
        $('select-gcode-file').value = file.name;
        showToast(`上传成功：${file.name}`, 'success');
      } catch (e) {
        showToast(`上传失败：${e.message}`, 'error');
      } finally {
        ev.target.value = '';
      }
    });

    $('btn-refresh-history').addEventListener('click', refreshFilesAndHistory);

    $('btn-self-check').addEventListener('click', async () => {
      try {
        await runGcode('FOLDMIX_SELF_CHECK');
        showToast('自检完成，状态正常', 'success');
      } catch (e) {
        showToast(`自检失败：${e.message}`, 'error');
      }
    });

    $('btn-query-status').addEventListener('click', async () => {
      try {
        await runGcode('FOLDMIX_STATUS');
        await runGcode('QUERY_BUTTON button=fold_interlock_readonly');
        showToast('已刷新状态与 PF0 电平', 'success');
      } catch (e) {
        showToast(`查询失败：${e.message}`, 'error');
      }
    });

    $('btn-sim-interlock').addEventListener('click', async () => {
      if (!window.confirm('确认模拟龙门互锁断开并触发 M112 停机保护？（可随时点击“复位恢复”恢复就绪）')) return;
      try {
        await runGcode('FOLDMIX_INTERLOCK_SIM_TRIP');
      } catch (e) {
        // M112 closes connection mid-command; expected
      } finally {
        await refreshFast();
      }
    });

    $('btn-estop').addEventListener('click', async () => {
      try {
        await apiPost('/printer/emergency_stop');
        showToast('已触发紧急停止 (E-STOP)', 'error');
      } catch (e) {
        showToast(`急停请求异常：${e.message}`, 'error');
      } finally {
        await refreshFast();
      }
    });

    const handleRestart = async () => {
      try {
        showToast('正在两阶段复位恢复 Klipper…', 'info');
        const res = await fetch('/api/recover', { method: 'POST' });
        if (res.status === 404) {
          await apiPost('/printer/firmware_restart');
        } else {
          const data = await res.json().catch(() => ({}));
          if (!res.ok || data.ok === false) {
            throw new Error(data.error || `HTTP ${res.status}`);
          }
        }
        state.objectsList = [];
        await refreshFast();
        showToast('Klipper 已恢复就绪', 'success');
      } catch (e) {
        showToast(`复位失败：${e.message}`, 'error');
      }
    };

    $('btn-fw-restart').addEventListener('click', handleRestart);
    $('btn-banner-restart').addEventListener('click', handleRestart);

    $('console-toggle').addEventListener('click', () => {
      state.consoleOpen = !state.consoleOpen;
      $('console-drawer').classList.toggle('open', state.consoleOpen);
      $('console-chevron').textContent = state.consoleOpen ? '收起 ▼' : '展开 ▲';
    });

    $('console-form').addEventListener('submit', async (ev) => {
      ev.preventDefault();
      const inp = $('input-gcode-cmd');
      const cmd = inp.value.trim();
      if (!cmd) return;
      try {
        await runGcode(cmd);
        inp.value = '';
      } catch (e) {
        showToast(`指令错误：${e.message}`, 'error');
      }
    });
  }

  async function init() {
    updatePlungePreview();
    bindEvents();
    try {
      const cfg = await apiGet('/api/config');
      if (cfg?.cb1_ip && $('link-mainsail')) {
        $('link-mainsail').href = `http://${cfg.cb1_ip}/`;
      }
    } catch (e) {
      // standalone nginx mode without /api/config
    }
    await refreshFast();
    await refreshFilesAndHistory();
    state.pollTimer = setInterval(refreshFast, 1500);
    setInterval(refreshFilesAndHistory, 8000);
  }

  init();
})();
