"""Shared SVG thumbnails, base CSS, and client JS runtime for the pre-integration LEGO manual."""


def make_thumb_svg(kind: str) -> str:
    thumbs = {
        "multimeter": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><rect x="38" y="6" width="44" height="58" rx="4" fill="#FACC15" stroke="#191919" stroke-width="2"/><rect x="44" y="12" width="32" height="16" fill="#D1FAE5" stroke="#191919" stroke-width="1.2"/><text x="60" y="24" text-anchor="middle" font-size="10" font-weight="700" fill="#065F46">OL</text><circle cx="60" cy="42" r="10" fill="#374151" stroke="#191919" stroke-width="1.5"/><line x1="60" y1="42" x2="66" y2="36" stroke="#FFF" stroke-width="2"/></svg>',
        "tape": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><circle cx="56" cy="35" r="22" fill="#1F2937" stroke="#191919" stroke-width="2"/><circle cx="56" cy="35" r="9" fill="#F5F4F0" stroke="#191919" stroke-width="1.5"/><rect x="56" y="48" width="42" height="9" fill="#1F2937"/></svg>',
        "ruler": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><rect x="14" y="22" width="92" height="24" rx="2" fill="#CBD5E1" stroke="#191919" stroke-width="2"/><line x1="28" y1="22" x2="28" y2="33" stroke="#191919" stroke-width="1.5"/><line x1="44" y1="22" x2="44" y2="36" stroke="#191919" stroke-width="1.5"/><line x1="60" y1="22" x2="60" y2="33" stroke="#191919" stroke-width="1.5"/><line x1="76" y1="22" x2="76" y2="36" stroke="#191919" stroke-width="1.5"/><line x1="92" y1="22" x2="92" y2="33" stroke="#191919" stroke-width="1.5"/></svg>',
        "endstop": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><rect x="30" y="24" width="54" height="28" rx="3" fill="#1E293B" stroke="#191919" stroke-width="2"/><line x1="36" y1="24" x2="86" y2="12" stroke="#94A3B8" stroke-width="3"/><circle cx="88" cy="12" r="5" fill="#E96A26" stroke="#191919" stroke-width="1.5"/><line x1="42" y1="52" x2="42" y2="64" stroke="#F59E0B" stroke-width="3"/><line x1="70" y1="52" x2="70" y2="64" stroke="#64748B" stroke-width="3"/></svg>',
        "bed": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><rect x="24" y="12" width="72" height="44" rx="3" fill="#94A3B8" stroke="#191919" stroke-width="2"/><rect x="46" y="24" width="28" height="18" rx="2" fill="#F59E0B" stroke="#78350F" stroke-width="1.2"/><line x1="40" y1="56" x2="36" y2="66" stroke="#DC2626" stroke-width="4"/><line x1="80" y1="56" x2="84" y2="66" stroke="#191919" stroke-width="4"/></svg>',
        "wire_power": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><line x1="18" y1="24" x2="102" y2="24" stroke="#191919" stroke-width="6"/><line x1="18" y1="44" x2="102" y2="44" stroke="#DC2626" stroke-width="6"/><text x="14" y="28" font-size="11" font-weight="700" fill="#191919">-</text><text x="14" y="48" font-size="11" font-weight="700" fill="#DC2626">+</text></svg>',
        "estop": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><rect x="34" y="24" width="52" height="36" rx="4" fill="#FACC15" stroke="#191919" stroke-width="2"/><ellipse cx="60" cy="20" rx="20" ry="9" fill="#DC2626" stroke="#191919" stroke-width="2"/></svg>',
        "laptop": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><rect x="26" y="10" width="68" height="40" rx="3" fill="#1E293B" stroke="#191919" stroke-width="2"/><rect x="31" y="15" width="58" height="30" fill="#0F172A"/><text x="60" y="34" text-anchor="middle" font-size="10" font-weight="700" fill="#34D399">HTTP</text><polygon points="16,52 104,52 112,60 8,60" fill="#94A3B8" stroke="#191919" stroke-width="1.5"/></svg>',
    }
    return thumbs[kind]


CSS_TEXT = """
:root { --bg-paper:#F5F4F0; --bg-panel:#ECEAE4; --bg-card:#FFFFFF; --ink:#191919; --ink-2:#5C5C5C; --ink-3:#8A8780;
  --line:#D4D1C8; --line-strong:#191919; --accent:#E96A26; --spec-blue:#1D4ED8; --spec-blue-bg:#EFF6FF;
  --warn:#B45309; --warn-bg:#FEF3C7; --warn-line:#F59E0B; --ok:#15803D; --ok-bg:#ECFDF5;
  --font-sans:"Bahnschrift","DIN Alternate","Segoe UI Variable Display","Microsoft YaHei UI",sans-serif;
  --font-mono:"Cascadia Mono","Consolas","Microsoft YaHei UI",monospace; --radius:3px; }
* { box-sizing:border-box; }
html,body { margin:0; padding:0; background:var(--bg-paper); color:var(--ink); font-family:var(--font-sans); font-size:15px; line-height:1.55; }
.mono { font-family:var(--font-mono); font-variant-numeric:tabular-nums; }
button { font-family:inherit; cursor:pointer; border:1px solid var(--line-strong); background:var(--bg-card); color:var(--ink); border-radius:var(--radius); padding:6px 12px; font-size:13px; font-weight:500; }
button:hover:not(:disabled) { background:var(--ink); color:#FFF; }
button:disabled { opacity:.35; cursor:not-allowed; }
button.btn-accent { background:var(--accent); border-color:var(--accent); color:#FFF; }
button.btn-accent:hover:not(:disabled) { background:#CF5717; border-color:#CF5717; }
button.btn-active { background:var(--ink); color:#FFF; border-color:var(--ink); }
.topbar { position:sticky; top:0; z-index:40; background:var(--bg-paper); border-bottom:2px solid var(--ink); padding:10px 18px; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:10px; }
.brand { display:flex; align-items:center; gap:12px; }
.brand-dot { width:10px; height:10px; border-radius:50%; background:var(--accent); flex-shrink:0; }
.brand-title { font-size:17px; font-weight:600; }
.brand-sub { font-size:12px; color:var(--ink-2); font-family:var(--font-mono); }
.nav-tabs { display:flex; gap:6px; flex-wrap:wrap; }
.tab-btn { border:1px solid var(--line); background:var(--bg-panel); color:var(--ink-2); padding:6px 11px; font-size:13px; }
.tab-btn.active { background:var(--ink); color:#FFF; border-color:var(--ink); }
.top-actions { display:flex; align-items:center; gap:10px; flex-wrap:wrap; }
.progress-pill { display:flex; align-items:center; gap:8px; padding:4px 10px; background:var(--bg-card); border:1px solid var(--line); border-radius:var(--radius); font-size:12px; font-family:var(--font-mono); }
.progress-track { width:72px; height:6px; background:var(--bg-panel); border-radius:2px; overflow:hidden; }
.progress-fill { height:100%; background:var(--accent); width:0%; transition:width 120ms linear; }
.view-panel { display:none; }
.view-panel.active { display:block; }
.asm-layout { display:grid; grid-template-columns:280px 1fr; min-height:calc(100vh - 60px); }
.sidebar { background:var(--bg-panel); border-right:1px solid var(--line); height:calc(100vh - 60px); position:sticky; top:60px; overflow-y:auto; padding:12px 10px 28px; }
.booklet-group { margin-bottom:14px; }
.booklet-hdr { font-size:11.5px; font-weight:700; color:var(--ink-2); padding:6px 8px 4px; border-bottom:1px solid var(--line); margin-bottom:4px; }
.step-nav-item { display:grid; grid-template-columns:26px 1fr 20px; align-items:center; gap:6px; padding:7px 8px; border-radius:var(--radius); cursor:pointer; border:1px solid transparent; font-size:12.5px; line-height:1.35; margin-bottom:2px; }
.step-nav-item:hover { background:rgba(255,255,255,.7); }
.step-nav-item.active { background:var(--bg-card); border-color:var(--ink); font-weight:600; }
.step-nav-num { font-family:var(--font-mono); font-size:11px; color:var(--ink-2); }
.step-nav-item.active .step-nav-num { color:var(--accent); font-weight:700; }
.step-nav-chk { width:16px; height:16px; accent-color:var(--accent); cursor:pointer; margin:0; }
.asm-main { padding:18px 24px 40px; max-width:1480px; }
.asm-toolbar { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:14px; padding-bottom:10px; border-bottom:1px solid var(--line); }
.step-spread { display:grid; grid-template-columns:minmax(340px,430px) 1fr; gap:20px; align-items:start; }
.step-left { display:flex; flex-direction:column; gap:14px; }
.step-head-card { background:var(--bg-card); border:1px solid var(--line); border-top:3px solid var(--ink); border-radius:var(--radius); padding:14px 16px; }
.step-kicker { display:flex; justify-content:space-between; align-items:center; font-size:12px; color:var(--ink-2); margin-bottom:6px; }
.step-big-num { font-family:var(--font-mono); font-size:28px; font-weight:600; line-height:1; }
.step-big-num span { font-size:13px; color:var(--ink-3); font-weight:400; }
.step-title { font-size:18px; font-weight:600; margin:6px 0 0; }
.parts-tray { background:var(--bg-card); border:1.5px solid var(--spec-blue); border-radius:var(--radius); overflow:hidden; }
.parts-tray-hdr { background:var(--spec-blue-bg); border-bottom:1px solid #BFDBFE; padding:7px 12px; display:flex; justify-content:space-between; font-size:12px; font-weight:600; color:var(--spec-blue); }
.parts-tray-grid { display:grid; grid-template-columns:repeat(2,1fr); gap:8px; padding:10px; }
.tray-item { background:var(--bg-paper); border:1px solid var(--line); border-radius:var(--radius); padding:6px 8px 8px; display:flex; flex-direction:column; gap:4px; cursor:zoom-in; }
.tray-item:hover { border-color:var(--ink); }
.tray-item-top { display:flex; justify-content:space-between; align-items:center; gap:4px; }
.tray-code { font-family:var(--font-mono); font-size:10.5px; color:var(--ink-2); background:#FFF; border:1px solid var(--line); padding:1px 4px; border-radius:2px; }
.tray-qty { font-family:var(--font-mono); font-size:11px; font-weight:700; color:#FFF; background:var(--ink); padding:1px 6px; border-radius:2px; }
.tray-thumb-box { width:100%; height:62px; background:#FFF; border-radius:2px; padding:3px; display:flex; align-items:center; justify-content:center; }
.tray-thumb-box svg { max-width:100%; max-height:100%; display:block; }
.tray-name { font-size:12px; font-weight:600; line-height:1.25; }
.tray-dims { font-family:var(--font-mono); font-size:11px; color:var(--spec-blue); }
.actions-card { background:var(--bg-card); border:1px solid var(--line); border-radius:var(--radius); padding:12px 14px; }
.actions-hdr { font-size:12px; font-weight:700; color:var(--ink-2); margin-bottom:8px; }
.action-list { margin:0; padding-left:18px; display:flex; flex-direction:column; gap:8px; font-size:13.5px; }
.warn-box { background:var(--warn-bg); border:1px solid var(--warn-line); border-left:4px solid var(--warn); border-radius:var(--radius); padding:10px 12px; font-size:12.8px; color:#78350F; }
.warn-title { font-weight:700; margin-bottom:3px; display:block; }
.step-visual-card { background:var(--bg-card); border:1px solid var(--line); border-radius:var(--radius); overflow:hidden; }
.visual-bar { display:flex; justify-content:space-between; align-items:center; padding:8px 12px; border-bottom:1px solid var(--line); background:var(--bg-paper); font-size:12px; color:var(--ink-2); gap:8px; flex-wrap:wrap; }
.canvas-wrap { position:relative; width:100%; aspect-ratio:16/11; background:var(--bg-paper); overflow:hidden; cursor:zoom-in; }
.canvas-wrap > svg { width:100%; height:100%; display:block; }
.callout-svg { position:absolute; inset:0; width:100%; height:100%; pointer-events:none; }
.step-footer-nav { display:flex; justify-content:space-between; align-items:center; padding:10px 14px; border-top:1px solid var(--line); background:var(--bg-paper); gap:10px; }
.all-steps-container { display:none; flex-direction:column; gap:24px; }
.all-steps-container.active { display:flex; }
.step-spread.hidden { display:none; }
.print-page-block { background:var(--bg-card); border:1px solid var(--line); padding:16px; border-radius:var(--radius); }
.bom-wrap { max-width:1400px; margin:0 auto; padding:22px 24px 48px; }
.section-block { background:var(--bg-card); border:1px solid var(--line); border-radius:var(--radius); padding:18px 20px; margin-bottom:22px; }
.section-title { font-size:16.5px; font-weight:700; margin:0 0 4px; }
.section-sub { font-size:13px; color:var(--ink-2); margin:0 0 14px; }
.ruler-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(540px,1fr)); gap:20px; }
.ruler-row { display:grid; grid-template-columns:206px minmax(110px,1fr) 210px; align-items:center; gap:10px; margin-bottom:8px; font-size:12.5px; }
.ruler-track { background:var(--bg-paper); height:18px; border:1px solid var(--line); border-radius:2px; display:flex; align-items:center; padding:2px; }
.ruler-bar { height:100%; border-radius:1px; }
.bom-controls { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:14px; }
.filter-pills { display:flex; flex-wrap:wrap; gap:6px; }
.search-input { border:1px solid var(--line-strong); border-radius:var(--radius); padding:6px 10px; font-family:inherit; font-size:13px; background:#FFF; min-width:220px; }
.bom-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(265px,1fr)); gap:12px; }
.bom-card { border:1px solid var(--line); background:var(--bg-paper); border-radius:var(--radius); padding:10px 12px; display:flex; flex-direction:column; gap:6px; }
.bom-card.checked { background:var(--ok-bg); border-color:var(--ok); }
.bom-card-top { display:flex; justify-content:space-between; align-items:center; }
.bom-img-wrap { background:#FFF; border:1px solid var(--line); border-radius:2px; height:110px; display:flex; align-items:center; justify-content:center; cursor:zoom-in; padding:8px; }
.bom-img-wrap svg { max-width:100%; max-height:100%; }
.bom-name { font-size:13.5px; font-weight:600; line-height:1.3; }
.bom-meta { display:flex; flex-wrap:wrap; gap:5px; align-items:center; }
.fastener-chip { font-family:var(--font-mono); font-size:11px; background:var(--spec-blue-bg); color:var(--spec-blue); border:1px solid #BFDBFE; padding:2px 7px; border-radius:2px; }
.badge-mat { font-size:11px; padding:1px 6px; border-radius:2px; border:1px solid var(--line); background:#FFF; }
.badge-mat.ok-stock { background:var(--ok-bg); border-color:#86EFAC; color:var(--ok); font-weight:600; }
.badge-mat.pending-check { background:var(--warn-bg); border-color:var(--warn-line); color:var(--warn); font-weight:600; }
.bom-notes { font-size:12.2px; color:var(--ink-2); line-height:1.45; margin-top:auto; }
table.spec-table { width:100%; border-collapse:collapse; font-size:13px; }
table.spec-table th,table.spec-table td { border:1px solid var(--line); padding:8px 10px; text-align:left; vertical-align:top; }
table.spec-table th { background:var(--bg-panel); font-weight:600; font-size:12px; color:var(--ink-2); }
.cards-2col { display:grid; grid-template-columns:repeat(auto-fit,minmax(420px,1fr)); gap:14px; }
.info-card { background:var(--bg-paper); border:1px solid var(--line); border-radius:var(--radius); padding:12px 14px; }
.info-card h3 { margin:0 0 6px; font-size:14.5px; }
.info-card p { margin:0; font-size:13px; color:var(--ink-2); }
.panic-card { background:#FFFBEB; border:1px solid #FDE68A; border-left:4px solid var(--accent); border-radius:var(--radius); padding:12px 14px; }
.panic-card h3 { margin:0 0 6px; font-size:14.5px; color:#9A3412; }
.panic-card p { margin:0; font-size:13px; color:#451A03; }
.pano-wrap { border:1px solid var(--line); border-radius:var(--radius); background:var(--bg-paper); overflow:hidden; cursor:zoom-in; }
.pano-wrap svg { width:100%; height:auto; display:block; }
.lightbox { position:fixed; inset:0; z-index:100; background:rgba(25,25,25,.88); display:none; flex-direction:column; padding:18px; }
.lightbox.open { display:flex; }
.lb-bar { display:flex; justify-content:space-between; align-items:center; color:#FFF; padding-bottom:10px; gap:12px; }
.lb-stage { flex:1; overflow:auto; display:flex; align-items:center; justify-content:center; background:var(--bg-paper); border-radius:var(--radius); padding:12px; }
.lb-content { transform-origin:center center; transition:transform 90ms linear; width:92vw; max-width:1280px; }
.lb-content svg,.lb-content img { width:100%; height:auto; max-height:82vh; display:block; }
@media (max-width:1020px) { .asm-layout { grid-template-columns:1fr; } .sidebar { position:static; height:auto; border-right:none; border-bottom:1px solid var(--line); } .step-spread,.cards-2col { grid-template-columns:1fr; } }
@page { size:A4 landscape; margin:8mm; }
@media print {
  body { background:#FFF; font-size:11px; }
  .topbar,.sidebar,.asm-toolbar,.step-footer-nav,.visual-bar,.step-quicklog,.toast-banner { display:none !important; }
  .asm-layout { display:block; } .asm-main { padding:0; max-width:none; } .view-panel { display:block !important; }
  #view-bom,#view-fold { page-break-before:always; } .step-spread { display:none !important; }
  .all-steps-container { display:flex !important; gap:0; }
  .print-page-block { border:none; padding:0; page-break-after:always; height:188mm; display:grid; grid-template-columns:98mm 1fr; gap:6mm; align-items:start; }
  .tray-thumb-box { height:38px; } .bom-grid { grid-template-columns:repeat(4,1fr); }
}
"""

JS_RUNTIME = """
(function () {
  const DATA = window.MANUAL_DATA;
  const partMap = Object.fromEntries(DATA.parts.map(p => [p.id, p]));
  const STORAGE_DONE = "foldmix_pre_integration_test_v1_done";
  const STORAGE_CUR = "foldmix_pre_integration_test_v1_cur";
  const STORAGE_BOM = "foldmix_pre_integration_test_v1_bom";
  let doneSteps = new Set(JSON.parse(localStorage.getItem(STORAGE_DONE) || "[]"));
  let bomChecked = new Set(JSON.parse(localStorage.getItem(STORAGE_BOM) || "[]"));
  let curStepIdx = Math.max(0, Math.min(DATA.steps.length - 1, Number(localStorage.getItem(STORAGE_CUR) || 0)));
  let showLabels = true, showAllMode = false, activeBomCat = "全部", bomQuery = "", lbScale = 1.0;

  function saveState() {
    localStorage.setItem(STORAGE_DONE, JSON.stringify([...doneSteps]));
    localStorage.setItem(STORAGE_CUR, String(curStepIdx));
    localStorage.setItem(STORAGE_BOM, JSON.stringify([...bomChecked]));
  }
  function esc(str) {
    return String(str).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function matBadgeClass(mat) {
    if (mat.includes("待") || mat.includes("按需")) return "badge-mat pending-check";
    if (mat.includes("已有") || mat.includes("已") || mat.includes("就绪")) return "badge-mat ok-stock";
    return "badge-mat";
  }
  function fitTextSize(str, basePx, maxPx) {
    let est = 0;
    for (const ch of String(str)) est += ch.charCodeAt(0) > 127 ? 1.0 : 0.56;
    if (est * basePx <= maxPx) return basePx;
    return Math.max(11.5, Math.floor((maxPx / est) * 10) / 10);
  }
  function buildCalloutSvgOverlay(callouts) {
    if (!showLabels || !callouts || !callouts.length) return "";
    const W = 1600, H = 1100, boxW = 396, boxH = 74, minGap = 92;
    const topMin = 92, botMax = 650 - boxH;
    const leftItems = [], rightItems = [];
    callouts.forEach(c => {
      const ax = (c.u / 100) * W, ay = (c.v / 100) * H;
      const item = { ...c, ax, ay };
      const isLeft = c.side ? c.side === "left" : ax < W * 0.5;
      if (isLeft) leftItems.push(item); else rightItems.push(item);
    });
    function layoutSide(items, isLeft) {
      items.sort((a, b) => a.ay - b.ay);
      let prevY = topMin;
      items.forEach(it => {
        const ty = Math.max(prevY, Math.min(botMax, it.ay - boxH / 2));
        it.ty = ty; prevY = ty + minGap;
      });
      for (let i = items.length - 2; i >= 0; i--) {
        if (items[i].ty > items[i + 1].ty - minGap) items[i].ty = Math.max(topMin, items[i + 1].ty - minGap);
      }
      for (let i = 1; i < items.length; i++) {
        if (items[i].ty < items[i - 1].ty + minGap) items[i].ty = Math.min(botMax, items[i - 1].ty + minGap);
      }
      items.forEach(it => {
        it.bx = isLeft ? 16 : W - boxW - 16;
        it.anchorX = isLeft ? it.bx + boxW : it.bx;
        it.anchorY = it.ty + boxH / 2;
        it.elbowX = isLeft ? Math.min(it.ax, it.anchorX + 26) : Math.max(it.ax, it.anchorX - 26);
      });
    }
    layoutSide(leftItems, true); layoutSide(rightItems, false);
    return [...leftItems, ...rightItems].map(it => {
      const pts = `${it.ax.toFixed(1)},${it.ay.toFixed(1)} ${it.elbowX.toFixed(1)},${it.anchorY.toFixed(1)} ${it.anchorX.toFixed(1)},${it.anchorY.toFixed(1)}`;
      const lblFs = fitTextSize(it.label, 18.5, 334);
      const dimFs = fitTextSize(it.dim, 14.5, 334);
      return `<polyline points="${pts}" fill="none" stroke="#FFF" stroke-width="5" stroke-linejoin="round" opacity="0.92"/>`
        + `<polyline points="${pts}" fill="none" stroke="#191919" stroke-width="2.2" stroke-linejoin="round"/>`
        + `<circle cx="${it.ax.toFixed(1)}" cy="${it.ay.toFixed(1)}" r="8" fill="#E96A26" stroke="#FFF" stroke-width="3"/>`
        + `<rect x="${it.bx}" y="${it.ty}" width="${boxW}" height="${boxH}" rx="4" fill="#FFF" fill-opacity="0.96" stroke="#191919" stroke-width="2"/>`
        + `<circle cx="${it.bx + 24}" cy="${it.ty + boxH / 2}" r="15" fill="#E96A26"/>`
        + `<text x="${it.bx + 24}" y="${it.ty + boxH / 2 + 6}" text-anchor="middle" fill="#FFF" font-family="Cascadia Mono,monospace" font-size="17" font-weight="700">${it.n}</text>`
        + `<text x="${it.bx + 48}" y="${it.ty + 31}" fill="#191919" font-size="${lblFs}" font-weight="700">${esc(it.label)}</text>`
        + `<text x="${it.bx + 48}" y="${it.ty + 56}" fill="#1D4ED8" font-family="Cascadia Mono,monospace" font-size="${dimFs}">${esc(it.dim)}</text>`;
    }).join("");
  }
  function buildStepVisualMarkup(st) {
    if (st.visual_type === "pcb") {
      const p = DATA.pcb_views[st.pcb_key];
      const overlay = buildCalloutSvgOverlay(p.callouts);
      return `<svg viewBox="0 0 1600 1100" preserveAspectRatio="xMidYMid meet" xmlns="http://www.w3.org/2000/svg"><rect width="1600" height="1100" fill="#F5F4F0"/><rect x="424" y="${p.img_y - 4}" width="${p.img_w}" height="${p.img_h + 8}" rx="4" fill="#FFF" stroke="#191919" stroke-width="2.5"/><image href="${p.uri}" x="424" y="${p.img_y}" width="${p.img_w}" height="${p.img_h}"/>${p.footer_svg}${overlay}</svg>`;
    }
    return DATA.svg_steps[st.svg_key];
  }
  function renderCommandsCard(cmds) {
    if (!cmds || !cmds.length) return "";
    const items = cmds.map(c => `<div class="cmd-item"><div class="cmd-item-top"><span>${esc(c.label)}</span><button type="button" class="btn-copy-cmd" data-copy-cmd="${esc(c.cmd)}">一键复制</button></div><pre class="cmd-code">${esc(c.cmd)}</pre></div>`).join("");
    return `<div class="cmd-card"><div class="cmd-card-hdr"><span>本步可直接复制执行的命令</span><span class="mono" style="color:#9CA3AF">CMD</span></div>${items}</div>`;
  }
  function renderStepMarkup(st, isPrint) {
    const isDone = doneSteps.has(st.id);
    const partsHtml = st.part_ids.map(pid => {
      const p = partMap[pid]; if (!p) return "";
      return `<div class="tray-item" data-zoom-part="${esc(p.id)}"><div class="tray-item-top"><span class="tray-code">${esc(p.code)}</span><span class="tray-qty">${esc(p.qty)}</span></div><div class="tray-thumb-box">${p.img}</div><div class="tray-name">${esc(p.name)}</div><div class="tray-dims">${esc(p.dims)}</div></div>`;
    }).join("");
    const cmdHtml = isPrint ? "" : renderCommandsCard(st.commands);
    const quickLogHtml = isPrint ? "" : renderStepQuickLog(st.id);
    const leftHtml = `<div class="step-left"><div class="step-head-card"><div class="step-kicker"><span>${esc(st.booklet)}</span><span class="mono" style="color:${isDone?'var(--ok)':'var(--ink-3)'}">${isDone?'已完成':'待操作'}</span></div><div class="step-big-num">${String(st.num).padStart(2,"0")} <span>/ ${DATA.steps.length}</span></div><h2 class="step-title">${esc(st.title)}</h2></div><div class="parts-tray"><div class="parts-tray-hdr"><span>本步所需工具与组件</span><span class="mono">${st.part_ids.length} 项</span></div><div class="parts-tray-grid">${partsHtml}</div></div><div class="actions-card"><div class="actions-hdr">一步步跟着做（小白操作顺序）</div><ol class="action-list">${st.actions.map(a=>`<li>${esc(a)}</li>`).join("")}</ol></div>${cmdHtml}<div class="warn-box"><span class="warn-title">[!] 千万别做错（防呆提醒）</span>${esc(st.warning)}</div>${quickLogHtml}</div>`;
    const rightHtml = `<div class="step-visual-card"><div class="visual-bar"><span>${st.visual_type==="pcb"?"Manta M8P V2.0 官方实拍引脚局部 · <strong>橙点精确指向对应插口</strong>（点击放大）":"乐高式图解（点击大图可放大）"}</span><span class="mono">STEP ${String(st.num).padStart(2,"0")}</span></div><div class="canvas-wrap" data-zoom-step="${st.num-1}">${buildStepVisualMarkup(st)}</div>${isPrint?"":`<div class="step-footer-nav"><span class="mono" style="font-size:12px;color:var(--ink-2)">快捷键：← / → 翻页 · 空格 标记完成</span><div style="display:flex;gap:8px"><button type="button" data-action="prev" ${st.num===1?"disabled":""}>← 上一步</button><button type="button" class="btn-accent" data-action="next" ${st.num===DATA.steps.length?"disabled":""}>下一步 →</button></div></div>`}</div>`;
    return leftHtml + rightHtml;
  }
  function renderSidebar() {
    const sb = document.getElementById("step-sidebar"), byB = new Map();
    DATA.steps.forEach((st, idx) => { if (!byB.has(st.booklet)) byB.set(st.booklet, []); byB.get(st.booklet).push({st, idx}); });
    let html = "";
    for (const [bname, items] of byB.entries()) {
      html += `<div class="booklet-group"><div class="booklet-hdr">${esc(bname)}</div>`;
      items.forEach(({st, idx}) => {
        html += `<div class="step-nav-item ${idx===curStepIdx?"active":""}" data-step-idx="${idx}"><span class="step-nav-num">${String(st.num).padStart(2,"0")}</span><span>${esc(st.title)}</span><input class="step-nav-chk" type="checkbox" ${doneSteps.has(st.id)?"checked":""} data-chk-id="${st.id}" title="标记已完成"/></div>`;
      });
      html += `</div>`;
    }
    sb.innerHTML = html;
  }
  function renderCurrentStep() {
    const st = DATA.steps[curStepIdx];
    document.getElementById("single-spread").innerHTML = renderStepMarkup(st, false);
    document.getElementById("btn-prev").disabled = curStepIdx === 0;
    document.getElementById("btn-next").disabled = curStepIdx === DATA.steps.length - 1;
    const doneBtn = document.getElementById("btn-toggle-done"), isDone = doneSteps.has(st.id);
    doneBtn.textContent = isDone ? "已标记完成（点击取消）" : "标记本步已完成";
    doneBtn.classList.toggle("btn-active", isDone);
    renderSidebar();
    document.getElementById("prog-text").textContent = `进度 ${doneSteps.size} / ${DATA.steps.length}`;
    document.getElementById("prog-fill").style.width = `${Math.round((doneSteps.size / DATA.steps.length) * 100)}%`;
  }
  function renderAllStepsList() {
    document.getElementById("all-steps-list").innerHTML = DATA.steps.map(st => `<div class="print-page-block">${renderStepMarkup(st, true)}</div>`).join("");
  }
  function renderRulers() {
    const powerRows = [
      { label: "4.0 Ω 热床 24V 满功率", val: 144.0, max: 160.0, color: "#DC2626", note: "144.0 W（超 125W 红线）" },
      { label: "限位 max_power: 0.85 后", val: 122.4, max: 160.0, color: "#15803D", note: "122.4 W（安全 ≤ 125W）" },
      { label: "整机总功率预算 (24V 14.6A)", val: 280.0, max: 350.0, color: "#1D4ED8", note: "约 210-280 W / 350 W" },
    ];
    const safetyRows = [
      { label: "E5 绝缘蜂鸣合格线", val: 100.0, max: 100.0, color: "#15803D", note: "必须 OL 开路不响" },
      { label: "60 °C PID 退温安全门槛", val: 45.0, max: 100.0, color: "#E96A26", note: "降至 < 45 °C 再回滚" },
      { label: "双 Z 上限位高差容许 (A2)", val: 1.5, max: 5.0, color: "#0284C7", note: "≤ 1.5 mm（可手调平）" },
    ];
    const mk = (t, rows) => `<div><div style="font-weight:700;font-size:13.5px;margin-bottom:10px">${t}</div>${rows.map(r=>`<div class="ruler-row"><span>${esc(r.label)}</span><div class="ruler-track"><div class="ruler-bar" style="width:${Math.max(4,(r.val/r.max*100)).toFixed(1)}%;background:${r.color}"></div></div><span class="mono" style="font-size:11.5px;text-align:right;white-space:nowrap">${esc(r.note)}</span></div>`).join("")}</div>`;
    document.getElementById("ruler-grid").innerHTML = mk("热床功率安全钳位尺（4.0 Ω → 0.85）", powerRows) + mk("安全门槛与机械公差参考尺", safetyRows);
  }
  function renderBom() {
    const cats = ["全部", ...new Set(DATA.parts.map(p => p.cat))];
    document.getElementById("bom-filters").innerHTML = cats.map(c => `<button type="button" class="tab-btn ${activeBomCat===c?"active":""}" data-bom-cat="${esc(c)}">${esc(c)}</button>`).join("");
    const q = bomQuery.trim().toLowerCase();
    const list = DATA.parts.filter(p => (activeBomCat==="全部" || p.cat===activeBomCat) && (!q || (p.name+p.code+p.dims+p.mat+p.notes).toLowerCase().includes(q)));
    document.getElementById("bom-grid").innerHTML = list.map(p => {
      const chk = bomChecked.has(p.id);
      return `<div class="bom-card ${chk?"checked":""}"><div class="bom-card-top"><span class="tray-code">${esc(p.code)}</span><div style="display:flex;align-items:center;gap:8px"><span class="tray-qty">${esc(p.qty)}</span><label style="display:flex;align-items:center;gap:4px;font-size:11.5px;cursor:pointer"><input type="checkbox" ${chk?"checked":""} data-bom-chk="${p.id}" style="accent-color:var(--ok);margin:0"/>已备齐</label></div></div><div class="bom-img-wrap" data-zoom-part="${esc(p.id)}">${p.img}</div><div class="bom-name">${esc(p.name)}</div><div class="bom-meta"><span class="fastener-chip">${esc(p.dims)}</span><span class="${matBadgeClass(p.mat)}">${esc(p.mat)}</span></div><div class="bom-notes">${esc(p.notes)}</div></div>`;
    }).join("");
  }
  function renderQuickTable() {
    document.getElementById("quick-table").innerHTML = `<thead><tr><th>组件/信号</th><th>M8P 槽位 &amp; 引脚</th><th>接线方式</th><th>极性 / 参数口径</th><th>防错铁律</th></tr></thead><tbody>${DATA.quick_table.map(r=>`<tr><td><strong>${esc(r.part)}</strong></td><td class="mono">${esc(r.slot)}</td><td>${esc(r.pins)}</td><td class="mono" style="color:var(--spec-blue);font-weight:700">${esc(r.polarity)}</td><td style="color:#991B1B;font-weight:600">${esc(r.rule)}</td></tr>`).join("")}</tbody>`;
  }
  function buildPanoSvg() {
    const p = DATA.pano_board;
    const boxes = p.boxes.map((b, idx) => `<rect x="${b.x}" y="${b.y}" width="${b.w}" height="${b.h}" fill="${b.color}" fill-opacity="0.16" stroke="${b.color}" stroke-width="4" rx="3"/><circle cx="${b.x + 14}" cy="${b.y + 14}" r="14" fill="${b.color}"/><text x="${b.x + 14}" y="${b.y + 19}" text-anchor="middle" fill="#FFF" font-family="Cascadia Mono,monospace" font-size="15" font-weight="700">${idx + 1}</text>`).join("");
    const legend = p.boxes.map((b, idx) => {
      const col = idx % 2 === 0 ? 40 : 680;
      const row = Math.floor(idx / 2) * 34 + p.h + 36;
      return `<circle cx="${col}" cy="${row - 6}" r="11" fill="${b.color}"/><text x="${col}" y="${row - 1}" text-anchor="middle" fill="#FFF" font-family="Cascadia Mono,monospace" font-size="13" font-weight="700">${idx + 1}</text><text x="${col + 20}" y="${row}" fill="#191919" font-size="18" font-weight="600">${esc(b.label)}</text>`;
    }).join("");
    const totalH = p.h + 170;
    return `<svg viewBox="0 0 ${p.w} ${totalH}" xmlns="http://www.w3.org/2000/svg"><rect width="${p.w}" height="${totalH}" fill="#F5F4F0"/><image href="${p.uri}" x="0" y="0" width="${p.w}" height="${p.h}"/>${boxes}${legend}</svg>`;
  }
  function renderView3() {
    document.getElementById("pano-audit-wrap").innerHTML = buildPanoSvg();
    document.getElementById("glossary-grid").innerHTML = DATA.glossary.map(g=>`<div class="info-card"><h3>${esc(g.term)}</h3><p>${esc(g.plain)}</p></div>`).join("");
    document.getElementById("troubleshoot-grid").innerHTML = DATA.troubleshoot.map(t=>`<div class="panic-card"><h3>${esc(t.title)}</h3><p>${esc(t.fix)}</p></div>`).join("");
  }
  const lbEl = document.getElementById("lightbox"), lbContent = document.getElementById("lb-content"), lbTitle = document.getElementById("lb-title");
  function openLightbox(title, html) { lbScale = 1.0; lbTitle.textContent = title; lbContent.innerHTML = html; lbContent.style.transform = "scale(1)"; lbEl.classList.add("open"); }
  function closeLightbox() { lbEl.classList.remove("open"); lbContent.innerHTML = ""; }
  document.getElementById("lb-close").addEventListener("click", closeLightbox);
  document.getElementById("lb-zoom-in").addEventListener("click", () => { lbScale = Math.min(2.6, lbScale + 0.25); lbContent.style.transform = `scale(${lbScale})`; });
  document.getElementById("lb-zoom-out").addEventListener("click", () => { lbScale = Math.max(0.6, lbScale - 0.25); lbContent.style.transform = `scale(${lbScale})`; });
  document.getElementById("lb-zoom-reset").addEventListener("click", () => { lbScale = 1.0; lbContent.style.transform = "scale(1)"; });
  lbEl.addEventListener("click", e => { if (e.target === lbEl) closeLightbox(); });
  document.addEventListener("click", e => {
    const copyBtn = e.target.closest("[data-copy-cmd]");
    if (copyBtn) { copyTextSafe(copyBtn.getAttribute("data-copy-cmd")).then(() => showToast("已复制命令到剪贴板！")); return; }
    const tabBtn = e.target.closest("[data-tab]");
    if (tabBtn) {
      const targetTab = tabBtn.getAttribute("data-tab");
      document.querySelectorAll(".nav-tabs .tab-btn").forEach(b => b.classList.toggle("active", b.getAttribute("data-tab") === targetTab));
      document.querySelectorAll(".view-panel").forEach(v => v.classList.remove("active"));
      document.getElementById("view-" + targetTab).classList.add("active");
      window.scrollTo({ top: 0 }); return;
    }
    const chk = e.target.closest("[data-chk-id]");
    if (chk) { e.stopPropagation(); const sid = chk.getAttribute("data-chk-id"); chk.checked ? doneSteps.add(sid) : doneSteps.delete(sid); saveState(); renderCurrentStep(); renderLogGatesAndPreview(); return; }
    const navItem = e.target.closest("[data-step-idx]");
    if (navItem) { curStepIdx = Number(navItem.getAttribute("data-step-idx")); if (showAllMode) { showAllMode = false; document.getElementById("single-spread").classList.remove("hidden"); document.getElementById("all-steps-list").classList.remove("active"); document.getElementById("btn-toggle-all").classList.remove("btn-active"); } saveState(); renderCurrentStep(); return; }
    const actBtn = e.target.closest("[data-action]");
    if (actBtn) { const a = actBtn.getAttribute("data-action"); if (a==="prev"&&curStepIdx>0) curStepIdx--; if (a==="next"&&curStepIdx<DATA.steps.length-1) curStepIdx++; saveState(); renderCurrentStep(); window.scrollTo({top:0}); return; }
    const zoomStep = e.target.closest("[data-zoom-step]");
    if (zoomStep) { const st = DATA.steps[Number(zoomStep.getAttribute("data-zoom-step"))]; openLightbox(`步骤 ${st.num}：${st.title}`, buildStepVisualMarkup(st)); return; }
    const zoomPart = e.target.closest("[data-zoom-part]");
    if (zoomPart) { const p = partMap[zoomPart.getAttribute("data-zoom-part")]; if (p) openLightbox(`${p.name} · ${p.dims}`, `<div style="background:#fff;padding:24px;border-radius:4px;max-width:480px;margin:0 auto">${p.img}<p style="margin-top:12px;font-size:15px">${esc(p.notes)}</p></div>`); return; }
    if (e.target.closest("[data-zoom-pano]")) { openLightbox("Manta M8P V2.0 联测前接线全景图", buildPanoSvg()); return; }
    const bomCat = e.target.closest("[data-bom-cat]");
    if (bomCat) { activeBomCat = bomCat.getAttribute("data-bom-cat"); renderBom(); return; }
  });
  document.addEventListener("change", e => {
    const b = e.target.closest("[data-bom-chk]");
    if (b) { const id = b.getAttribute("data-bom-chk"); b.checked ? bomChecked.add(id) : bomChecked.delete(id); saveState(); renderBom(); renderLogGatesAndPreview(); }
  });
  document.getElementById("btn-prev").addEventListener("click", () => { if (curStepIdx > 0) { curStepIdx--; saveState(); renderCurrentStep(); } });
  document.getElementById("btn-next").addEventListener("click", () => { if (curStepIdx < DATA.steps.length - 1) { curStepIdx++; saveState(); renderCurrentStep(); } });
  document.getElementById("btn-toggle-done").addEventListener("click", () => { const s = DATA.steps[curStepIdx].id; doneSteps.has(s) ? doneSteps.delete(s) : doneSteps.add(s); saveState(); renderCurrentStep(); renderLogGatesAndPreview(); });
  document.getElementById("btn-toggle-labels").addEventListener("click", e => { showLabels = !showLabels; e.currentTarget.textContent = showLabels ? "引线标注：开" : "引线标注：关"; e.currentTarget.classList.toggle("btn-active", showLabels); renderCurrentStep(); if (showAllMode) renderAllStepsList(); });
  document.getElementById("btn-toggle-all").addEventListener("click", e => { showAllMode = !showAllMode; e.currentTarget.classList.toggle("btn-active", showAllMode); document.getElementById("single-spread").classList.toggle("hidden", showAllMode); document.getElementById("all-steps-list").classList.toggle("active", showAllMode); if (showAllMode) renderAllStepsList(); });
  document.getElementById("btn-print").addEventListener("click", () => { renderAllStepsList(); window.print(); });
  document.getElementById("bom-search").addEventListener("input", e => { bomQuery = e.target.value || ""; renderBom(); });
  document.getElementById("btn-clear-bom").addEventListener("click", () => { bomChecked.clear(); saveState(); renderBom(); renderLogGatesAndPreview(); });
  window.addEventListener("keydown", e => {
    if (lbEl.classList.contains("open")) { if (e.key === "Escape") closeLightbox(); return; }
    if (document.activeElement && ["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) return;
    if (!document.getElementById("view-asm").classList.contains("active")) return;
    if (e.key === "ArrowLeft" && curStepIdx > 0) { curStepIdx--; saveState(); renderCurrentStep(); }
    else if (e.key === "ArrowRight" && curStepIdx < DATA.steps.length - 1) { curStepIdx++; saveState(); renderCurrentStep(); }
    else if (e.key === " ") { e.preventDefault(); const s = DATA.steps[curStepIdx].id; doneSteps.has(s) ? doneSteps.delete(s) : doneSteps.add(s); saveState(); renderCurrentStep(); renderLogGatesAndPreview(); }
  });
  __ARCHIVE_JS_SLOT__
  renderCurrentStep(); renderAllStepsList(); renderRulers(); renderBom(); renderQuickTable(); renderView3(); renderLogView();
})();
"""
