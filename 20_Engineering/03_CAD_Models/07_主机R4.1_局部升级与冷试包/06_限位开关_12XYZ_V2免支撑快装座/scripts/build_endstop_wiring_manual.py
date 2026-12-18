#!/usr/bin/env python3
"""Build standalone offline LEGO-style HTML tutorial for Fold Mix 4-channel endstop XH2.54 & 12XYZ_V2 mounting."""
import base64
import io
import json
from pathlib import Path

from PIL import Image

from endstop_wiring_content import GLOSSARY, PARTS, QUICK_TABLE, STEPS, TROUBLESHOOT, make_thumb_svg
from endstop_wiring_svg_steps import SVG_STEPS

DIR = Path(__file__).resolve().parent.parent
ENG_ROOT = DIR.parents[2]
WIRING_REF = ENG_ROOT / "02_Specs_and_Electronics" / "klipper_config_draft" / "motor_bench_test" / "m8p_v20_wiring_ref"
REAL_BOARD_PHOTO = ENG_ROOT / "02_Specs_and_Electronics" / "2026-12-02_CB1_V3.1.0_首次验收留证" / "hardware_photos" / "cb1_v22_front_h616_m8p.jpg"
LEGO_VIEWS = DIR / "audit" / "lego_views"
OUT_HTML = DIR / "FoldMix_四路限位开关_XH2.54压接与主板接线_乐高式小白教程.html"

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
.tray-thumb-box { width:100%; height:58px; background:#FFF; border-radius:2px; padding:3px; display:flex; align-items:center; justify-content:center; }
.tray-thumb-box svg { max-width:100%; max-height:100%; display:block; }
.tray-name { font-size:12px; font-weight:600; line-height:1.25; }
.tray-dims { font-family:var(--font-mono); font-size:11px; color:var(--spec-blue); }
.actions-card { background:var(--bg-card); border:1px solid var(--line); border-radius:var(--radius); padding:12px 14px; }
.actions-hdr { font-size:12px; font-weight:700; color:var(--ink-2); margin-bottom:8px; }
.action-list { margin:0; padding-left:18px; display:flex; flex-direction:column; gap:8px; font-size:13.5px; }
.cmd-card { background:#0F172A; color:#F8FAFC; border:1px solid #334155; border-radius:var(--radius); padding:10px 12px; display:flex; flex-direction:column; gap:8px; }
.cmd-card-hdr { display:flex; justify-content:space-between; font-size:11.5px; color:#94A3B8; font-weight:700; }
.cmd-item { background:#1E293B; border:1px solid #334155; border-radius:var(--radius); padding:7px 9px; }
.cmd-item-top { display:flex; justify-content:space-between; align-items:center; gap:8px; font-size:12px; color:#CBD5E1; margin-bottom:4px; }
.btn-copy-cmd { background:#E96A26; border-color:#E96A26; color:#FFF; padding:3px 9px; font-size:11.5px; }
.btn-copy-cmd:hover { background:#CF5717; border-color:#CF5717; }
.cmd-code { margin:0; font-family:var(--font-mono); font-size:12.5px; color:#34D399; white-space:pre-wrap; word-break:break-all; }
.warn-box { background:var(--warn-bg); border:1px solid var(--warn-line); border-left:4px solid var(--warn); border-radius:var(--radius); padding:10px 12px; font-size:12.8px; color:#78350F; }
.warn-title { font-weight:700; margin-bottom:3px; display:block; }
.step-visual-card { background:var(--bg-card); border:1px solid var(--line); border-radius:var(--radius); overflow:hidden; }
.visual-bar { display:flex; justify-content:space-between; align-items:center; padding:8px 12px; border-bottom:1px solid var(--line); background:var(--bg-paper); font-size:12px; color:var(--ink-2); gap:8px; flex-wrap:wrap; }
.canvas-wrap { position:relative; width:100%; aspect-ratio:16/11; background:var(--bg-paper); overflow:hidden; cursor:zoom-in; }
.canvas-wrap > svg { width:100%; height:100%; display:block; }
.step-footer-nav { display:flex; justify-content:space-between; align-items:center; padding:10px 14px; border-top:1px solid var(--line); background:var(--bg-paper); gap:10px; }
.all-steps-container { display:none; flex-direction:column; gap:24px; }
.all-steps-container.active { display:flex; }
.step-spread.hidden { display:none; }
.print-page-block { background:var(--bg-card); border:1px solid var(--line); padding:16px; border-radius:var(--radius); }
.bom-wrap { max-width:1400px; margin:0 auto; padding:22px 24px 48px; }
.section-block { background:var(--bg-card); border:1px solid var(--line); border-radius:var(--radius); padding:18px 20px; margin-bottom:22px; }
.section-title { font-size:16.5px; font-weight:700; margin:0 0 4px; }
.section-sub { font-size:13px; color:var(--ink-2); margin:0 0 14px; }
.bom-controls { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:14px; }
.filter-pills { display:flex; flex-wrap:wrap; gap:6px; }
.search-input { border:1px solid var(--line-strong); border-radius:var(--radius); padding:6px 10px; font-family:inherit; font-size:13px; background:#FFF; min-width:220px; }
.bom-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(265px,1fr)); gap:12px; }
.bom-card { border:1px solid var(--line); background:var(--bg-paper); border-radius:var(--radius); padding:10px 12px; display:flex; flex-direction:column; gap:6px; }
.bom-card.checked { background:var(--ok-bg); border-color:var(--ok); }
.bom-card-top { display:flex; justify-content:space-between; align-items:center; }
.bom-img-wrap { background:#FFF; border:1px solid var(--line); border-radius:2px; height:102px; display:flex; align-items:center; justify-content:center; cursor:zoom-in; padding:8px; }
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
.real-photo-grid { display:grid; grid-template-columns:minmax(280px,460px) 1fr; gap:18px; align-items:center; }
.real-photo-box { border:2px solid var(--ink); border-radius:var(--radius); overflow:hidden; background:#0F172A; cursor:zoom-in; }
.real-photo-box img { width:100%; height:auto; display:block; }
.toast-banner { position:fixed; bottom:20px; left:50%; transform:translateX(-50%); background:#191919; color:#FFF; padding:9px 18px; border-radius:4px; font-size:13px; font-weight:600; z-index:120; opacity:0; pointer-events:none; transition:opacity 160ms ease; }
.toast-banner.show { opacity:1; }
.lightbox { position:fixed; inset:0; z-index:100; background:rgba(25,25,25,.88); display:none; flex-direction:column; padding:18px; }
.lightbox.open { display:flex; }
.lb-bar { display:flex; justify-content:space-between; align-items:center; color:#FFF; padding-bottom:10px; gap:12px; }
.lb-stage { flex:1; overflow:auto; display:flex; align-items:center; justify-content:center; background:var(--bg-paper); border-radius:var(--radius); padding:12px; }
.lb-content { transform-origin:center center; transition:transform 90ms linear; width:92vw; max-width:1280px; }
.lb-content svg,.lb-content img { width:100%; height:auto; max-height:82vh; display:block; }
@media (max-width:1020px) { .asm-layout { grid-template-columns:1fr; } .sidebar { position:static; height:auto; border-right:none; border-bottom:1px solid var(--line); } .step-spread,.cards-2col,.real-photo-grid { grid-template-columns:1fr; } }
@page { size:A4 landscape; margin:8mm; }
@media print {
  body { background:#FFF; font-size:11px; }
  .topbar,.sidebar,.asm-toolbar,.step-footer-nav,.visual-bar,.toast-banner { display:none !important; }
  .asm-layout { display:block; } .asm-main { padding:0; max-width:none; } .view-panel { display:block !important; }
  #view-bom,#view-pano { page-break-before:always; } .step-spread { display:none !important; }
  .all-steps-container { display:flex !important; gap:0; }
  .print-page-block { border:none; padding:0; page-break-after:always; height:188mm; display:grid; grid-template-columns:98mm 1fr; gap:6mm; align-items:start; }
  .tray-thumb-box { height:38px; } .bom-grid { grid-template-columns:repeat(4,1fr); }
}
"""

JS_RUNTIME = """
(function () {
  const DATA = window.MANUAL_DATA;
  const partMap = Object.fromEntries(DATA.parts.map(p => [p.id, p]));
  const STORAGE_DONE = "foldmix_endstop_xh254_v2_done";
  const STORAGE_CUR = "foldmix_endstop_xh254_v2_cur";
  const STORAGE_BOM = "foldmix_endstop_xh254_v2_bom";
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
  function showToast(msg) {
    const el = document.getElementById("toast-banner");
    el.textContent = msg; el.classList.add("show");
    clearTimeout(window.__toastTimer);
    window.__toastTimer = setTimeout(() => el.classList.remove("show"), 2000);
  }
  function copyTextSafe(txt) {
    if (navigator.clipboard && navigator.clipboard.writeText) return navigator.clipboard.writeText(txt).catch(() => {});
    const ta = document.createElement("textarea"); ta.value = txt; document.body.appendChild(ta); ta.select();
    try { document.execCommand("copy"); } catch (_) {}
    ta.remove(); return Promise.resolve();
  }
  function matBadgeClass(mat) {
    if (mat.includes("备选") || mat.includes("方案 B") || mat.includes("须")) return "badge-mat pending-check";
    if (mat.includes("已") || mat.includes("首推") || mat.includes("常备")) return "badge-mat ok-stock";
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
    const W = 1600, H = 1100, boxW = 396, boxH = 74, minGap = 92, topMin = 92, botMax = 650 - boxH;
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
      items.forEach(it => { const ty = Math.max(prevY, Math.min(botMax, it.ay - boxH / 2)); it.ty = ty; prevY = ty + minGap; });
      for (let i = items.length - 2; i >= 0; i--) { if (items[i].ty > items[i + 1].ty - minGap) items[i].ty = Math.max(topMin, items[i + 1].ty - minGap); }
      for (let i = 1; i < items.length; i++) { if (items[i].ty < items[i - 1].ty + minGap) items[i].ty = Math.min(botMax, items[i - 1].ty + minGap); }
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
      const lblFs = fitTextSize(it.label, 18.5, 334), dimFs = fitTextSize(it.dim, 14.5, 334);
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
  function buildPinPointers(pts) {
    if (!showLabels || !pts || !pts.length) return "";
    return pts.map(p => {
      const lx = p.lx, ly = p.ly, tx = p.tx, ty = p.ty, w = p.w || 276, h = p.h || 50;
      const cx = lx >= tx ? (tx + w) : tx;
      const cy = ty + h / 2;
      const midX = (lx + cx) / 2;
      return `<polyline points="${lx},${ly} ${midX},${cy} ${cx},${cy}" fill="none" stroke="#FFF" stroke-width="6" stroke-linejoin="round"/>`
        + `<polyline points="${lx},${ly} ${midX},${cy} ${cx},${cy}" fill="none" stroke="${p.color || '#191919'}" stroke-width="2.8" stroke-linejoin="round"/>`
        + `<circle cx="${lx}" cy="${ly}" r="8" fill="${p.color || '#E96A26'}" stroke="#FFF" stroke-width="3"/>`
        + `<rect x="${tx}" y="${ty}" width="${w}" height="${h}" rx="5" fill="#FFFFFF" fill-opacity="0.96" stroke="${p.color || '#191919'}" stroke-width="2.5"/>`
        + `<text x="${tx + 12}" y="${ty + 22}" fill="${p.color || '#191919'}" font-size="16" font-weight="700">${esc(p.t1)}</text>`
        + `<text x="${tx + 12}" y="${ty + 42}" fill="#191919" font-size="14">${esc(p.t2)}</text>`;
    }).join("");
  }
  function buildStepVisualMarkup(st) {
    if (st.visual_type === "pcb") {
      const p = DATA.pcb_views[st.pcb_key];
      const overlay = buildCalloutSvgOverlay(p.callouts);
      return `<svg viewBox="0 0 1600 1100" preserveAspectRatio="xMidYMid meet" xmlns="http://www.w3.org/2000/svg"><rect width="1600" height="1100" fill="#F5F4F0"/><rect x="40" y="28" width="1520" height="62" rx="6" fill="#191919"/><text x="800" y="68" text-anchor="middle" fill="#FFF" font-size="25" font-weight="700">Manta M8P V2.0 主板实拍限位口局部（左起 M1~M4-STOP · 凸筋朝下 · 禁碰 +5V）</text><rect x="424" y="${p.img_y - 4}" width="${p.img_w}" height="${p.img_h + 8}" rx="4" fill="#FFF" stroke="#191919" stroke-width="2.5"/><image href="${p.uri}" x="424" y="${p.img_y}" width="${p.img_w}" height="${p.img_h}"/>${p.footer_svg}${overlay}</svg>`;
    }
    if (st.visual_type === "photo_mount") {
      const m = DATA.photo_views[st.photo_key];
      const imgs = m.images.map(im => `<rect x="${im.x - 3}" y="${im.y - 3}" width="${im.w + 6}" height="${im.h + 6}" rx="4" fill="#FFF" stroke="#191919" stroke-width="2.5"/><image href="${im.uri}" x="${im.x}" y="${im.y}" width="${im.w}" height="${im.h}"/>`).join("");
      const ov = showLabels ? (m.overlay_svg || "") : "";
      const ptrs = buildPinPointers(m.pointers);
      return `<svg viewBox="0 0 1600 1100" preserveAspectRatio="xMidYMid meet" xmlns="http://www.w3.org/2000/svg"><rect width="1600" height="1100" fill="#F5F4F0"/><rect x="40" y="26" width="1520" height="60" rx="6" fill="${m.hdr_fill || '#191919'}"/><text x="800" y="65" text-anchor="middle" fill="#FFF" font-size="24" font-weight="700">${esc(m.title)}</text>${imgs}${m.footer_svg}${ov}${ptrs}</svg>`;
    }
    return DATA.svg_steps[st.svg_key];
  }
  function renderCommandsCard(cmds) {
    if (!cmds || !cmds.length) return "";
    const items = cmds.map(c => `<div class="cmd-item"><div class="cmd-item-top"><span>${esc(c.label)}</span><button type="button" class="btn-copy-cmd" data-copy-cmd="${esc(c.cmd)}">一键复制</button></div><pre class="cmd-code">${esc(c.cmd)}</pre></div>`).join("");
    return `<div class="cmd-card"><div class="cmd-card-hdr"><span>Klipper 网页控制台核验命令</span><span class="mono" style="color:#9CA3AF">CMD</span></div>${items}</div>`;
  }
  function renderStepMarkup(st, isPrint) {
    const isDone = doneSteps.has(st.id);
    const partsHtml = st.part_ids.map(pid => {
      const p = partMap[pid]; if (!p) return "";
      return `<div class="tray-item" data-zoom-part="${esc(p.id)}"><div class="tray-item-top"><span class="tray-code">${esc(p.code)}</span><span class="tray-qty">${esc(p.qty)}</span></div><div class="tray-thumb-box">${p.img}</div><div class="tray-name">${esc(p.name)}</div><div class="tray-dims">${esc(p.dims)}</div></div>`;
    }).join("");
    const cmdHtml = isPrint ? "" : renderCommandsCard(st.commands);
    const leftHtml = `<div class="step-left"><div class="step-head-card"><div class="step-kicker"><span>${esc(st.booklet)}</span><span class="mono" style="color:${isDone?'var(--ok)':'var(--ink-3)'}">${isDone?'已完成':'待操作'}</span></div><div class="step-big-num">${String(st.num).padStart(2,"0")} <span>/ ${DATA.steps.length}</span></div><h2 class="step-title">${esc(st.title)}</h2></div><div class="parts-tray"><div class="parts-tray-hdr"><span>本步所需件与工具</span><span class="mono">${st.part_ids.length} 项</span></div><div class="parts-tray-grid">${partsHtml}</div></div><div class="actions-card"><div class="actions-hdr">一步步跟着做（现场实操顺序）</div><ol class="action-list">${st.actions.map(a=>`<li>${esc(a)}</li>`).join("")}</ol></div>${cmdHtml}<div class="warn-box"><span class="warn-title">[!] 千万别做错（防呆提醒）</span>${esc(st.warning)}</div></div>`;
    const barLabel = st.visual_type==="pcb" ? "Manta M8P V2.0 官方实拍引脚局部 · <strong>橙点精确指向对应插口</strong>（点击放大）" : (st.visual_type==="photo_mount" ? "乐高高对比度 3D 装配实景图（右图点击可全屏放大 · 可开关引线标注）" : "乐高式图解（点击大图可放大）");
    const rightHtml = `<div class="step-visual-card"><div class="visual-bar"><span>${barLabel}</span><span class="mono">STEP ${String(st.num).padStart(2,"0")}</span></div><div class="canvas-wrap" data-zoom-step="${st.num-1}">${buildStepVisualMarkup(st)}</div>${isPrint?"":`<div class="step-footer-nav"><span class="mono" style="font-size:12px;color:var(--ink-2)">快捷键：← / → 翻页 · 空格 标记完成</span><div style="display:flex;gap:8px"><button type="button" data-action="prev" ${st.num===1?"disabled":""}>← 上一步</button><button type="button" class="btn-accent" data-action="next" ${st.num===DATA.steps.length?"disabled":""}>下一步 →</button></div></div>`}</div>`;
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
    document.getElementById("quick-table").innerHTML = `<thead><tr><th>限位开关位置</th><th>M8P 槽位</th><th>MCU 引脚</th><th>3 针插法（核心防呆）</th><th>Klipper 配置口径</th><th>现场注意</th></tr></thead><tbody>${DATA.quick_table.map(r=>`<tr><td><strong>${esc(r.part)}</strong></td><td class="mono">${esc(r.slot)}</td><td class="mono" style="color:var(--spec-blue);font-weight:700">${esc(r.mcu)}</td><td style="color:#991B1B;font-weight:600">${esc(r.pins)}</td><td class="mono">${esc(r.klipper)}</td><td>${esc(r.rule)}</td></tr>`).join("")}</tbody>`;
  }
  function buildPanoSvg() {
    const p = DATA.pano_board;
    const boxes = p.boxes.map((b, idx) => `<rect x="${b.x}" y="${b.y}" width="${b.w}" height="${b.h}" fill="${b.color}" fill-opacity="0.16" stroke="${b.color}" stroke-width="4" rx="3"/><circle cx="${b.x + 14}" cy="${b.y + 14}" r="14" fill="${b.color}"/><text x="${b.x + 14}" y="${b.y + 19}" text-anchor="middle" fill="#FFF" font-family="Cascadia Mono,monospace" font-size="15" font-weight="700">${idx + 1}</text>`).join("");
    const legend = p.boxes.map((b, idx) => {
      const col = idx % 2 === 0 ? 34 : 695;
      const row = Math.floor(idx / 2) * 38 + p.h + 40;
      return `<circle cx="${col}" cy="${row - 6}" r="11" fill="${b.color}"/><text x="${col}" y="${row - 1}" text-anchor="middle" fill="#FFF" font-family="Cascadia Mono,monospace" font-size="13" font-weight="700">${idx + 1}</text><text x="${col + 19}" y="${row}" fill="#191919" font-size="16.5" font-weight="600">${esc(b.label)}</text>`;
    }).join("");
    const totalH = p.h + 120;
    return `<svg viewBox="0 0 ${p.w} ${totalH}" xmlns="http://www.w3.org/2000/svg"><rect width="${p.w}" height="${totalH}" fill="#F5F4F0"/><image href="${p.uri}" x="0" y="0" width="${p.w}" height="${p.h}"/>${boxes}${legend}</svg>`;
  }
  function renderView3() {
    document.getElementById("pano-audit-wrap").innerHTML = buildPanoSvg();
    document.getElementById("real-notch-img").src = DATA.real_notch_uri;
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
    if (chk) { e.stopPropagation(); const sid = chk.getAttribute("data-chk-id"); chk.checked ? doneSteps.add(sid) : doneSteps.delete(sid); saveState(); renderCurrentStep(); return; }
    const navItem = e.target.closest("[data-step-idx]");
    if (navItem) { curStepIdx = Number(navItem.getAttribute("data-step-idx")); if (showAllMode) { showAllMode = false; document.getElementById("single-spread").classList.remove("hidden"); document.getElementById("all-steps-list").classList.remove("active"); document.getElementById("btn-toggle-all").classList.remove("btn-active"); } saveState(); renderCurrentStep(); return; }
    const actBtn = e.target.closest("[data-action]");
    if (actBtn) { const a = actBtn.getAttribute("data-action"); if (a==="prev"&&curStepIdx>0) curStepIdx--; if (a==="next"&&curStepIdx<DATA.steps.length-1) curStepIdx++; saveState(); renderCurrentStep(); window.scrollTo({top:0}); return; }
    const zoomStep = e.target.closest("[data-zoom-step]");
    if (zoomStep) { const st = DATA.steps[Number(zoomStep.getAttribute("data-zoom-step"))]; openLightbox(`步骤 ${st.num}：${st.title}`, buildStepVisualMarkup(st)); return; }
    const zoomPart = e.target.closest("[data-zoom-part]");
    if (zoomPart) { const p = partMap[zoomPart.getAttribute("data-zoom-part")]; if (p) openLightbox(`${p.name} · ${p.dims}`, `<div style="background:#fff;padding:24px;border-radius:4px;max-width:480px;margin:0 auto">${p.img}<p style="margin-top:12px;font-size:15px">${esc(p.notes)}</p></div>`); return; }
    if (e.target.closest("[data-zoom-pano]")) { openLightbox("Manta M8P V2.0 限位接口全景高亮图", buildPanoSvg()); return; }
    if (e.target.closest("[data-zoom-real]")) { openLightbox("本机 Manta M8P V2.0 实物照片（黑座缺口朝下）", `<img src="${DATA.real_notch_uri}" alt="M8P 实物照片"/>`); return; }
    const bomCat = e.target.closest("[data-bom-cat]");
    if (bomCat) { activeBomCat = bomCat.getAttribute("data-bom-cat"); renderBom(); return; }
  });
  document.addEventListener("change", e => {
    const b = e.target.closest("[data-bom-chk]");
    if (b) { const id = b.getAttribute("data-bom-chk"); b.checked ? bomChecked.add(id) : bomChecked.delete(id); saveState(); renderBom(); }
  });
  document.getElementById("btn-prev").addEventListener("click", () => { if (curStepIdx > 0) { curStepIdx--; saveState(); renderCurrentStep(); } });
  document.getElementById("btn-next").addEventListener("click", () => { if (curStepIdx < DATA.steps.length - 1) { curStepIdx++; saveState(); renderCurrentStep(); } });
  document.getElementById("btn-toggle-done").addEventListener("click", () => { const s = DATA.steps[curStepIdx].id; doneSteps.has(s) ? doneSteps.delete(s) : doneSteps.add(s); saveState(); renderCurrentStep(); });
  document.getElementById("btn-toggle-labels").addEventListener("click", e => { showLabels = !showLabels; e.currentTarget.textContent = showLabels ? "引线标注：开" : "引线标注：关"; e.currentTarget.classList.toggle("btn-active", showLabels); renderCurrentStep(); if (showAllMode) renderAllStepsList(); });
  document.getElementById("btn-toggle-all").addEventListener("click", e => { showAllMode = !showAllMode; e.currentTarget.classList.toggle("btn-active", showAllMode); document.getElementById("single-spread").classList.toggle("hidden", showAllMode); document.getElementById("all-steps-list").classList.toggle("active", showAllMode); if (showAllMode) renderAllStepsList(); });
  document.getElementById("btn-print").addEventListener("click", () => { renderAllStepsList(); window.print(); });
  document.getElementById("bom-search").addEventListener("input", e => { bomQuery = e.target.value || ""; renderBom(); });
  document.getElementById("btn-clear-bom").addEventListener("click", () => { bomChecked.clear(); saveState(); renderBom(); });
  window.addEventListener("keydown", e => {
    if (lbEl.classList.contains("open")) { if (e.key === "Escape") closeLightbox(); return; }
    if (document.activeElement && ["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) return;
    if (!document.getElementById("view-asm").classList.contains("active")) return;
    if (e.key === "ArrowLeft" && curStepIdx > 0) { curStepIdx--; saveState(); renderCurrentStep(); }
    else if (e.key === "ArrowRight" && curStepIdx < DATA.steps.length - 1) { curStepIdx++; saveState(); renderCurrentStep(); }
    else if (e.key === " ") { e.preventDefault(); const s = DATA.steps[curStepIdx].id; doneSteps.has(s) ? doneSteps.delete(s) : doneSteps.add(s); saveState(); renderCurrentStep(); }
  });
  renderCurrentStep(); renderAllStepsList(); renderBom(); renderQuickTable(); renderView3();
})();
"""


def img_crop_webp_uri(src_path: Path, crop_box: tuple[int, int, int, int] | None = None, max_w: int = 1280) -> tuple[str, int, int]:
    im = Image.open(src_path).convert("RGB")
    if crop_box is not None:
        im = im.crop(crop_box)
    orig_w, orig_h = im.size
    if orig_w > max_w:
        im = im.resize((max_w, int(orig_h * max_w / orig_w)), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="WEBP", quality=86, method=6)
    uri = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    return uri, orig_w, orig_h


def project_crop_callouts(crop_w: int, crop_h: int, box_x: float, box_y: float, box_w: float, pts: list[dict]) -> tuple[float, list[dict]]:
    box_h = box_w * (crop_h / crop_w)
    out = []
    for p in pts:
        fx = box_x + (p["px"] / crop_w) * box_w
        fy = box_y + (p["py"] / crop_h) * box_h
        item = {"u": round(fx / 1600.0 * 100.0, 2), "v": round(fy / 1100.0 * 100.0, 2), "n": p["n"], "label": p["label"], "dim": p["dim"]}
        if "side" in p:
            item["side"] = p["side"]
        out.append(item)
    return box_h, out


def build_photo_views() -> dict:
    v1_uri, v1w, v1h = img_crop_webp_uri(LEGO_VIEWS / "view_01_machine_overview.png", max_w=1180)
    v2_uri, v2w, v2h = img_crop_webp_uri(LEGO_VIEWS / "view_02_parts_id.png", max_w=1180)
    v3_uri, v3w, v3h = img_crop_webp_uri(LEGO_VIEWS / "view_03_12x_wide_detail.png", max_w=1220)
    v4_uri, v4w, v4h = img_crop_webp_uri(LEGO_VIEWS / "view_04_12y_wide_detail.png", max_w=1220)
    v5_uri, v5w, v5h = img_crop_webp_uri(LEGO_VIEWS / "view_05_12z_wide_detail.png", max_w=1220)

    # STEP 06: Overview + 4-part identification
    v1_disp_w = 750.0
    v1_disp_h = round(v1_disp_w * v1h / v1w, 1)  # ~415
    v2_disp_w = 766.0
    v2_disp_h = round(v2_disp_w * v2h / v2w, 1)  # ~299
    overview_footer = """
    <rect x="44" y="544" width="750" height="516" rx="8" fill="#FFFFFF" stroke="#191919" stroke-width="2.5"/>
    <text x="72" y="586" fill="#191919" font-size="22" font-weight="700">整机 4 处安装位置一眼对号（站在机器正面看）</text>
    <rect x="72" y="612" width="694" height="94" rx="6" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2.5"/>
    <circle cx="106" cy="659" r="18" fill="#1D4ED8"/><text x="106" y="666" text-anchor="middle" fill="#FFF" font-size="18" font-weight="700">X</text>
    <text x="140" y="652" fill="#1E40AF" font-size="20" font-weight="700">亮蓝 12X_V2 → X 横梁左手边底面</text>
    <text x="140" y="684" fill="#191919" font-size="17.5">M5×10 从下往上锁 · 焊脚朝左 · 红滚轮朝右上（详细看 STEP 07）</text>

    <rect x="72" y="720" width="694" height="94" rx="6" fill="#ECFDF5" stroke="#059669" stroke-width="2.5"/>
    <circle cx="106" cy="767" r="18" fill="#059669"/><text x="106" y="774" text-anchor="middle" fill="#FFF" font-size="18" font-weight="700">Y</text>
    <text x="140" y="760" fill="#065F46" font-size="20" font-weight="700">翡翠绿 12Y_V2 → 右手边最前 Y 轨外侧</text>
    <text x="140" y="792" fill="#191919" font-size="17.5">M5×10 水平从右往左锁 · 焊脚朝最前 · 悬空不碰底框（看 STEP 08）</text>

    <rect x="72" y="828" width="694" height="94" rx="6" fill="#FFF7ED" stroke="#EA580C" stroke-width="2.5"/>
    <circle cx="106" cy="875" r="18" fill="#EA580C"/><text x="106" y="882" text-anchor="middle" fill="#FFF" font-size="17" font-weight="700">ZL</text>
    <text x="140" y="868" fill="#9A3412" font-size="20" font-weight="700">橙红 12Z左_V2 → 左立柱外侧顶部（距顶 53 mm）</text>
    <text x="140" y="900" fill="#191919" font-size="17.5">必须在桌面先从背面反穿 M2 锁开关，再上柱！（看 STEP 09）</text>

    <rect x="72" y="936" width="694" height="94" rx="6" fill="#F5F3FF" stroke="#7C3AED" stroke-width="2.5"/>
    <circle cx="106" cy="983" r="18" fill="#7C3AED"/><text x="106" y="990" text-anchor="middle" fill="#FFF" font-size="17" font-weight="700">ZR</text>
    <text x="140" y="976" fill="#5B21B6" font-size="20" font-weight="700">紫色 12Z右_V2 → 右立柱外侧顶部（与左柱等高）</text>
    <text x="140" y="1008" fill="#191919" font-size="17.5">与 12Z左镜像对称 · 同样必须桌面先锁好开关（看 STEP 09）</text>

    <rect x="816" y="454" width="740" height="606" rx="8" fill="#FFFFFF" stroke="#191919" stroke-width="2.5"/>
    <text x="844" y="498" fill="#191919" font-size="22" font-weight="700">同色打印怎么 2 秒分清 4 个件？（上排=正面 / 下排=背面）</text>
    <rect x="844" y="520" width="684" height="118" rx="6" fill="#F8FAFC" stroke="#94A3B8" stroke-width="2"/>
    <text x="866" y="556" fill="#1D4ED8" font-size="20" font-weight="700">① 唯一带大斜坡长臂（52.5 mm 长）= 12X_V2</text>
    <text x="866" y="590" fill="#191919" font-size="18">一头是扁平横翼（1 颗 M5 孔 + 1 条凸键），一头挂着开关小方板。</text>
    <text x="866" y="620" fill="#5C5C5C" font-size="17">外号：长钩子</text>

    <rect x="844" y="652" width="684" height="118" rx="6" fill="#F8FAFC" stroke="#94A3B8" stroke-width="2"/>
    <text x="866" y="688" fill="#059669" font-size="20" font-weight="700">② 唯一矮胖带斜角台阶块（35 × 30.5 mm）= 12Y_V2</text>
    <text x="866" y="722" fill="#191919" font-size="18">侧面有两条防转凸键 + M5 水平腰孔；垂直立板底角切了 45° 斜坡。</text>
    <text x="866" y="752" fill="#5C5C5C" font-size="17">外号：L 形台阶小块</text>

    <rect x="844" y="784" width="684" height="250" rx="6" fill="#FFFBEB" stroke="#F59E0B" stroke-width="2.5"/>
    <text x="866" y="822" fill="#B45309" font-size="20.5" font-weight="700">③ 两块扁平长方牌（31.5 × 42 mm）= 12Z左 / 12Z右</text>
    <text x="866" y="862" fill="#191919" font-size="18.5" font-weight="700">区分左右口诀：背面（有两条正方形凸起卡键的面）朝上、</text>
    <text x="866" y="894" fill="#191919" font-size="18.5" font-weight="700">大腰孔在上方，平放在桌面上对着自己看：</text>
    <text x="866" y="936" fill="#EA580C" font-size="19.5" font-weight="700">• 凸键 + M5 长孔在【右边】、圆沉孔在【左边】→ 这是 12Z左！</text>
    <text x="866" y="974" fill="#7C3AED" font-size="19.5" font-weight="700">• 凸键 + M5 长孔在【左边】、圆沉孔在【右边】→ 这是 12Z右！</text>
    <text x="866" y="1014" fill="#DC2626" font-size="17.5" font-weight="700">记牢：那 2 个圆凹沉孔，就是用来在桌面先埋头穿入 M2×16 螺丝的！</text>
    """
    overview_overlay = """
    <rect x="820" y="106" width="766" height="32" rx="4" fill="#191919"/>
    <text x="916" y="128" text-anchor="middle" fill="#60A5FA" font-size="16" font-weight="700">12X_V2</text>
    <text x="1108" y="128" text-anchor="middle" fill="#34D399" font-size="16" font-weight="700">12Y_V2</text>
    <text x="1298" y="128" text-anchor="middle" fill="#FB923C" font-size="16" font-weight="700">12Z左_V2</text>
    <text x="1488" y="128" text-anchor="middle" fill="#C084FC" font-size="16" font-weight="700">12Z右_V2</text>
    <rect x="44" y="106" width="236" height="32" rx="4" fill="#191919" fill-opacity="0.86"/>
    <text x="162" y="128" text-anchor="middle" fill="#FFF" font-size="16" font-weight="700">整机正面 4 处颜色对照</text>
    """
    overview_ptrs = [
        {"lx": 212, "ly": 212, "tx": 58, "ty": 152, "w": 168, "h": 46, "color": "#EA580C", "t1": "12Z左_V2", "t2": "左立柱顶部外侧"},
        {"lx": 586, "ly": 204, "tx": 608, "ty": 152, "w": 176, "h": 46, "color": "#7C3AED", "t1": "12Z右_V2", "t2": "右立柱顶部外侧"},
        {"lx": 318, "ly": 350, "tx": 58, "ty": 374, "w": 182, "h": 46, "color": "#1D4ED8", "t1": "12X_V2 (横梁底)", "t2": "X 梁左手边下方"},
        {"lx": 488, "ly": 500, "tx": 584, "ty": 462, "w": 196, "h": 46, "color": "#059669", "t1": "12Y_V2 (最前)", "t2": "右 Y 轨外侧最前端"},
    ]

    # STEP 07: 12X_V2 wide + close-up (view_03: 1518 x 600 -> x=44, y=104, w=1512, h=598)
    w_pair = 1512.0
    h_pair = round(w_pair * v3h / v3w, 1)  # 598
    footer_12x = """
    <rect x="44" y="720" width="1512" height="340" rx="8" fill="#FFFFFF" stroke="#191919" stroke-width="2.5"/>
    <rect x="74" y="746" width="466" height="288" rx="6" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2.5"/>
    <text x="100" y="788" fill="#1E40AF" font-size="22" font-weight="700">1. 先在桌面用 M2×16 锁死开关</text>
    <text x="100" y="834" fill="#191919" font-size="19">• 螺丝方向：从前向后穿，背面拧紧 M2 螺母</text>
    <text x="100" y="874" fill="#191919" font-size="19">• 滚轮朝向：红色滚轮必须在【右上方】</text>
    <text x="100" y="914" fill="#191919" font-size="19">• 焊脚朝向：3 根焊脚全部朝【左边】</text>
    <text x="100" y="954" fill="#15803D" font-size="19" font-weight="700">• 扎带穿过斜臂方孔绑牢焊线防扯断</text>
    <text x="100" y="998" fill="#5C5C5C" font-size="17">提示：9.5 mm 孔距微调已开成水滴防垂孔，直插即可</text>

    <rect x="572" y="746" width="466" height="288" rx="6" fill="#FFF7ED" stroke="#E96A26" stroke-width="2.5"/>
    <text x="598" y="788" fill="#9A3412" font-size="22" font-weight="700">2. 再拿尺量准挂上 X 梁左手边底面</text>
    <text x="598" y="834" fill="#191919" font-size="19">• 顶面一条防转凸键卡进 X 梁【底槽】</text>
    <text x="598" y="874" fill="#191919" font-size="19">• 用 1 颗 M5×10 + 20 系 T 型螺母从下往上锁</text>
    <text x="598" y="914" fill="#DC2626" font-size="19.5" font-weight="700">• 尺规定位：M5 中心距 X 梁左端 = 77.5 mm</text>
    <text x="598" y="954" fill="#191919" font-size="19">  （或打印件最右边缘距 X 梁左端 = 83.0 mm）</text>
    <text x="598" y="998" fill="#5C5C5C" font-size="17">扳手位置：M5 下方全敞开，内六角从下直插！</text>

    <rect x="1070" y="746" width="456" height="288" rx="6" fill="#ECFDF5" stroke="#15803D" stroke-width="2.5"/>
    <text x="1096" y="788" fill="#166534" font-size="22" font-weight="700">3. 装完手推滑车必做 2 项检查</text>
    <text x="1096" y="834" fill="#191919" font-size="19">① 捏住 06S 打印头滑车慢慢往左推到底：</text>
    <text x="1096" y="872" fill="#15803D" font-size="19" font-weight="700">   先压中红滚轮响起「咔哒」声，不撞端块！</text>
    <text x="1096" y="918" fill="#191919" font-size="19">② 确认 3 根焊脚和热缩管距离下方左 Z 电机</text>
    <text x="1096" y="954" fill="#191919" font-size="19">   联轴器有足够安全空隙、绝不擦碰转动轴。</text>
    <text x="1096" y="998" fill="#166534" font-size="17">核验过关即可继续 STEP 08 装 Y 限位。</text>
    """
    ov_12x = """
    <rect x="48" y="108" width="290" height="32" rx="4" fill="#191919" fill-opacity="0.88"/>
    <text x="193" y="130" text-anchor="middle" fill="#FFF" font-size="16" font-weight="700">左图 · 站在正面看 X 横梁左手边</text>
    <rect x="812" y="108" width="330" height="32" rx="4" fill="#1D4ED8" fill-opacity="0.92"/>
    <text x="977" y="130" text-anchor="middle" fill="#FFF" font-size="16" font-weight="700">右图 · 从左前下方仰看怎么拧螺丝</text>
    """
    ptrs_12x = [
        {"lx": 300, "ly": 418, "tx": 56, "ty": 210, "w": 212, "h": 48, "color": "#1D4ED8", "t1": "12X_V2 整件位置", "t2": "X 梁左端底面（06S 左侧）"},
        {"lx": 1156, "ly": 438, "tx": 816, "ty": 524, "w": 228, "h": 48, "color": "#B45309", "t1": "2× M2×16 固定开关", "t2": "由前向后穿，背面拧 M2 螺母"},
        {"lx": 1058, "ly": 362, "tx": 816, "ty": 198, "w": 212, "h": 48, "color": "#0F766E", "t1": "3 根焊脚朝左边", "t2": "避开右侧滚轮，线往左走"},
        {"lx": 1214, "ly": 334, "tx": 1272, "ty": 258, "w": 248, "h": 48, "color": "#DC2626", "t1": "红滚轮在右上方", "t2": "迎接右侧 06S 滑车左移撞击"},
        {"lx": 1302, "ly": 404, "tx": 1220, "ty": 566, "w": 310, "h": 48, "color": "#E96A26", "t1": "1× M5×10 从下往上锁入底槽", "t2": "距 X 梁左端 77.5 mm（防转键在左侧）"},
    ]

    # STEP 08: 12Y_V2 wide + close-up (view_04)
    footer_12y = """
    <rect x="44" y="720" width="1512" height="340" rx="8" fill="#FFFFFF" stroke="#191919" stroke-width="2.5"/>
    <rect x="74" y="746" width="466" height="288" rx="6" fill="#ECFDF5" stroke="#059669" stroke-width="2.5"/>
    <text x="100" y="788" fill="#065F46" font-size="22" font-weight="700">1. 先在桌面用 M2×16 锁死开关</text>
    <text x="100" y="834" fill="#191919" font-size="19">• 螺丝方向：从外侧面穿进去，内侧空档拧螺母</text>
    <text x="100" y="874" fill="#191919" font-size="19">• 焊脚朝向：3 根焊脚全部朝【正前方（朝自己）】</text>
    <text x="100" y="914" fill="#191919" font-size="19">• 滚轮朝向：红色滚轮斜指【后上方（朝热床）】</text>
    <text x="100" y="954" fill="#15803D" font-size="19" font-weight="700">• 底座下面有 45° 切角 + 穿线孔，用扎带绑线</text>
    <text x="100" y="998" fill="#5C5C5C" font-size="17">注意：微动贴在打印件最外侧大立面上</text>

    <rect x="572" y="746" width="466" height="288" rx="6" fill="#FFF7ED" stroke="#E96A26" stroke-width="2.5"/>
    <text x="598" y="788" fill="#9A3412" font-size="22" font-weight="700">2. 锁在右手边最前 Y 轨「外侧面」</text>
    <text x="598" y="834" fill="#DC2626" font-size="19" font-weight="700">• 锁在右纵梁外侧（水平进螺丝），不锁底框前梁！</text>
    <text x="598" y="874" fill="#191919" font-size="19">• 背面 2 条凸键卡进外侧槽，M5×10 从右往左拧</text>
    <text x="598" y="914" fill="#DC2626" font-size="19.5" font-weight="700">• 尺规定位：M5 中心距 Y 轨最前端 = 18.0 mm</text>
    <text x="598" y="954" fill="#191919" font-size="19">  （开关小平台会比 Y 轨端面微微探出 4.0 mm）</text>
    <text x="598" y="998" fill="#5C5C5C" font-size="17">底面距下方前横梁悬空 2.5 mm，绝不碰前横梁</text>

    <rect x="1070" y="746" width="456" height="288" rx="6" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2.5"/>
    <text x="1096" y="788" fill="#1E40AF" font-size="22" font-weight="700">3. 装完拉动热床必做 2 项检查</text>
    <text x="1096" y="834" fill="#191919" font-size="19">① 双手把热床慢慢往前拉到底（朝向自己）：</text>
    <text x="1096" y="872" fill="#15803D" font-size="19" font-weight="700">   下方热床四臂滑台压中红滚轮响起「咔哒」声！</text>
    <text x="1096" y="918" fill="#191919" font-size="19">② 俯视确认热床铝板底部、Y 轴同步带均与</text>
    <text x="1096" y="954" fill="#191919" font-size="19">   12Y_V2 打印座及螺丝完全无刮擦碰撞。</text>
    <text x="1096" y="998" fill="#1E40AF" font-size="17">核验过关即可继续 STEP 09 装左右 Z 限位。</text>
    """
    ov_12y = """
    <rect x="48" y="108" width="316" height="32" rx="4" fill="#191919" fill-opacity="0.88"/>
    <text x="206" y="130" text-anchor="middle" fill="#FFF" font-size="16" font-weight="700">左图 · 站在正面看右手边最前方底框</text>
    <rect x="812" y="108" width="330" height="32" rx="4" fill="#059669" fill-opacity="0.92"/>
    <text x="977" y="130" text-anchor="middle" fill="#FFF" font-size="16" font-weight="700">右图 · 从右前上方看水平锁法与方向</text>
    """
    ptrs_12y = [
        {"lx": 430, "ly": 542, "tx": 468, "ty": 524, "w": 248, "h": 48, "color": "#059669", "t1": "12Y_V2 在右手边最前", "t2": "锁在 Y 右纵梁外侧（非前横梁）"},
        {"lx": 1110, "ly": 474, "tx": 816, "ty": 560, "w": 244, "h": 48, "color": "#0F766E", "t1": "3 根焊脚朝正前方", "t2": "贴着外侧立面，线从切角穿出"},
        {"lx": 1192, "ly": 420, "tx": 816, "ty": 212, "w": 236, "h": 48, "color": "#B45309", "t1": "2× M2×16 外向内穿", "t2": "内侧小空间拧上 M2 螺母"},
        {"lx": 1314, "ly": 320, "tx": 1244, "ty": 196, "w": 266, "h": 48, "color": "#DC2626", "t1": "红滚轮朝后上方", "t2": "迎接热床滑台往前撞击触发"},
        {"lx": 1268, "ly": 488, "tx": 1216, "ty": 584, "w": 312, "h": 48, "color": "#E96A26", "t1": "1× M5×10 水平从右往左锁", "t2": "距 Y 轨最前端 18 mm（悬空不碰底梁）"},
    ]

    # STEP 09: 12Z_L & 12Z_R wide + close-up (view_05)
    footer_12z = """
    <rect x="44" y="720" width="1512" height="340" rx="8" fill="#FFFFFF" stroke="#191919" stroke-width="2.5"/>
    <rect x="74" y="746" width="466" height="288" rx="6" fill="#FEF2F2" stroke="#DC2626" stroke-width="3"/>
    <text x="100" y="788" fill="#B91C1C" font-size="22" font-weight="700">1. ★ 桌面先反穿 M2×16 锁开关！</text>
    <text x="100" y="834" fill="#DC2626" font-size="19" font-weight="700">• 从「带凸键和圆沉孔的背面」反穿出 M2×16</text>
    <text x="100" y="874" fill="#191919" font-size="19">• 套上开关后，在外侧面拧紧 2 颗 M2 六角螺母</text>
    <text x="100" y="914" fill="#191919" font-size="19">• 方向：M5 腰孔在上、3 焊脚朝上、红滚轮朝下</text>
    <text x="100" y="954" fill="#B91C1C" font-size="19" font-weight="700">• 若先锁上立柱再装开关，背面必被铝型材挡死！</text>
    <text x="100" y="998" fill="#5C5C5C" font-size="17">小提示：焊脚上方已留足 ≥7.45 mm 避让 M5 螺头</text>

    <rect x="572" y="746" width="466" height="288" rx="6" fill="#FFF7ED" stroke="#EA580C" stroke-width="2.5"/>
    <text x="598" y="788" fill="#9A3412" font-size="22" font-weight="700">2. 左右立柱外侧等高上锁（M5×10）</text>
    <text x="598" y="834" fill="#191919" font-size="19">• 12Z左 装左立柱外侧，12Z右 装右立柱外侧</text>
    <text x="598" y="874" fill="#191919" font-size="19">• 背面两条凸键卡进立柱外侧 T 槽，拧紧 M5×10</text>
    <text x="598" y="914" fill="#DC2626" font-size="19.5" font-weight="700">• 尺规定位：打印件顶边距离柱顶端 = 53.0 mm</text>
    <text x="598" y="954" fill="#191919" font-size="19">  （M5 螺丝中心距立柱顶端 = 66.0 mm，±2 可调）</text>
    <text x="598" y="998" fill="#9A3412" font-size="17">★ 拿尺量好左右高度完全一致，保证双 Z 上限水平！</text>

    <rect x="1070" y="746" width="456" height="288" rx="6" fill="#ECFDF5" stroke="#15803D" stroke-width="2.5"/>
    <text x="1096" y="788" fill="#166534" font-size="22" font-weight="700">3. 走线余量 + 屏蔽层 + 上推试响</text>
    <text x="1096" y="834" fill="#191919" font-size="19">• 扎带穿过开关上方长槽绑线，顺立柱往下走</text>
    <text x="1096" y="874" fill="#DC2626" font-size="19" font-weight="700">• 柱根铰链处必留 ~25 cm 折叠弯（禁绷直）</text>
    <text x="1096" y="914" fill="#191919" font-size="19">• 若用 24AWG 屏蔽线，插头端银网必用热缩管包死</text>
    <text x="1096" y="954" fill="#15803D" font-size="19" font-weight="700">• 同步手摇双 Z 往上，确认左右同时响「咔哒」</text>
    <text x="1096" y="998" fill="#166534" font-size="17">4 路全部装稳后，进入 STEP 10 插上主板！</text>
    """
    ov_12z = """
    <rect x="48" y="108" width="310" height="32" rx="4" fill="#191919" fill-opacity="0.88"/>
    <text x="203" y="130" text-anchor="middle" fill="#FFF" font-size="16" font-weight="700">左图 · 龙门左右立柱外侧顶部对称装</text>
    <rect x="812" y="108" width="340" height="32" rx="4" fill="#7C3AED" fill-opacity="0.92"/>
    <text x="982" y="130" text-anchor="middle" fill="#FFF" font-size="16" font-weight="700">右图 · 单侧顶部外视图（M5在上·开关在下）</text>
    """
    ptrs_12z = [
        {"lx": 102, "ly": 332, "tx": 60, "ty": 204, "w": 182, "h": 46, "color": "#EA580C", "t1": "橙红 12Z左_V2", "t2": "左柱外侧 · 距顶 53 mm"},
        {"lx": 674, "ly": 334, "tx": 556, "ty": 204, "w": 182, "h": 46, "color": "#7C3AED", "t1": "紫色 12Z右_V2", "t2": "右柱外侧 · 与左等高"},
        {"lx": 1310, "ly": 296, "tx": 1280, "ty": 186, "w": 248, "h": 48, "color": "#E96A26", "t1": "1× M5×10 在上方偏后", "t2": "中心距立柱顶端 66.0 mm"},
        {"lx": 1180, "ly": 434, "tx": 830, "ty": 340, "w": 258, "h": 48, "color": "#0F766E", "t1": "3 焊脚朝上（避开 M5 头）", "t2": "方孔穿扎带绑牢焊线防折断"},
        {"lx": 1242, "ly": 516, "tx": 1280, "ty": 468, "w": 256, "h": 50, "color": "#DC2626", "t1": "M2×16 先由背面反穿！", "t2": "外侧拧紧 M2 六角螺母（必桌面预装）"},
        {"lx": 1148, "ly": 654, "tx": 830, "ty": 566, "w": 256, "h": 48, "color": "#B91C1C", "t1": "红滚轮挂在最底端", "t2": "迎接 X 轴两端升高撞击触发"},
    ]

    return {
        "overview_id": {
            "title": "第 1 步认清 4 个打印件（正面 / 背面）＋ 整机 4 处颜色对照总览",
            "hdr_fill": "#191919",
            "images": [
                {"uri": v1_uri, "x": 44.0, "y": 106.0, "w": v1_disp_w, "h": v1_disp_h},
                {"uri": v2_uri, "x": 816.0, "y": 140.0, "w": v2_disp_w, "h": v2_disp_h},
            ],
            "overlay_svg": overview_overlay,
            "pointers": overview_ptrs,
            "footer_svg": overview_footer,
        },
        "mount_12x": {
            "title": "12X_V2 装法：挂在 X 轴横梁左手边底面（先桌面锁开关 → 再由下往上锁 M5）",
            "hdr_fill": "#1D4ED8",
            "images": [
                {"uri": v3_uri, "x": 44.0, "y": 104.0, "w": w_pair, "h": h_pair},
            ],
            "overlay_svg": ov_12x,
            "pointers": ptrs_12x,
            "footer_svg": footer_12x,
        },
        "mount_12y": {
            "title": "12Y_V2 装法：锁在右手边最前热床纵梁外侧（不锁底部前横梁 · M5 水平进）",
            "hdr_fill": "#059669",
            "images": [
                {"uri": v4_uri, "x": 44.0, "y": 104.0, "w": w_pair, "h": h_pair},
            ],
            "overlay_svg": ov_12y,
            "pointers": ptrs_12y,
            "footer_svg": footer_12y,
        },
        "mount_12z": {
            "title": "12Z左_V2 & 12Z右_V2 装法：左右立柱外侧顶部（必先在桌面反穿 M2 锁开关！）",
            "hdr_fill": "#7C3AED",
            "images": [
                {"uri": v5_uri, "x": 44.0, "y": 104.0, "w": w_pair, "h": h_pair},
            ],
            "overlay_svg": ov_12z,
            "pointers": ptrs_12z,
            "footer_svg": footer_12z,
        },
    }


def main():
    iface_path = WIRING_REF / "m8p_v2_0_interface.webp"
    pin_path = WIRING_REF / "m8p_v2_0_pin.webp"

    end_uri, ew, eh = img_crop_webp_uri(pin_path, (180, 0, 1200, 460), max_w=1020)
    end_h, end_callouts = project_crop_callouts(ew, eh, 424.0, 140.0, 752.0, [
        {"px": 152, "py": 406, "n": 1, "side": "left", "label": "M1-STOP (PF4) → X 轴", "dim": "只插 左SIG + 中GND（禁+5V）"},
        {"px": 222, "py": 406, "n": 2, "side": "left", "label": "M2-STOP (PF3) → Y 轴", "dim": "右前方限位 · 只插 SIG+GND"},
        {"px": 292, "py": 406, "n": 3, "side": "right", "label": "M3-STOP (PF2) → Z 左柱", "dim": "左柱上端 · 只插 SIG+GND"},
        {"px": 364, "py": 406, "n": 4, "side": "right", "label": "M4-STOP (PF1) → Z 右柱", "dim": "右柱上端 · 只插 SIG+GND"},
    ])
    end_footer = """
    <rect x="60" y="690" width="1480" height="366" rx="8" fill="#FFFFFF" stroke="#191919" stroke-width="2.5"/>
    <text x="100" y="744" fill="#191919" font-size="25" font-weight="700">3 针限位座防呆铁律：凸筋朝下（朝 STM32 芯片）｜从左到右「SIG | GND | +5V」</text>
    <rect x="100" y="778" width="430" height="232" rx="6" fill="#ECFDF5" stroke="#15803D" stroke-width="2.5"/>
    <text x="315" y="828" text-anchor="middle" fill="#15803D" font-size="23" font-weight="700">✓ 正确插法：左 1 + 中 2</text>
    <circle cx="215" cy="898" r="22" fill="#15803D"/><text x="215" y="906" text-anchor="middle" fill="#FFF" font-size="16" font-weight="700">SIG</text>
    <circle cx="315" cy="898" r="22" fill="#191919"/><text x="315" y="906" text-anchor="middle" fill="#FFF" font-size="16" font-weight="700">GND</text>
    <circle cx="415" cy="898" r="22" fill="#E5E7EB" stroke="#9CA3AF" stroke-width="2"/><text x="415" y="906" text-anchor="middle" fill="#6B7280" font-size="15">+5V</text>
    <text x="315" y="968" text-anchor="middle" fill="#166534" font-size="19" font-weight="700">最右 +5V 必须永远空着！</text>
    <rect x="570" y="778" width="430" height="232" rx="6" fill="#FEF2F2" stroke="#DC2626" stroke-width="2.5"/>
    <text x="785" y="828" text-anchor="middle" fill="#B91C1C" font-size="23" font-weight="700">❌ 致命插错：中 2 + 右 3</text>
    <circle cx="685" cy="898" r="22" fill="#E5E7EB" stroke="#9CA3AF" stroke-width="2"/><text x="685" y="906" text-anchor="middle" fill="#6B7280" font-size="15">SIG</text>
    <circle cx="785" cy="898" r="22" fill="#DC2626"/><text x="785" y="906" text-anchor="middle" fill="#FFF" font-size="16" font-weight="700">GND</text>
    <circle cx="885" cy="898" r="22" fill="#DC2626"/><text x="885" y="906" text-anchor="middle" fill="#FFF" font-size="16" font-weight="700">+5V</text>
    <text x="785" y="968" text-anchor="middle" fill="#B91C1C" font-size="19" font-weight="700">一按开关即 5V 短路重启/烧板！</text>
    <rect x="1040" y="778" width="460" height="232" rx="6" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2.5"/>
    <text x="1270" y="828" text-anchor="middle" fill="#1E40AF" font-size="23" font-weight="700">插前最后 2 眼复核</text>
    <text x="1072" y="878" fill="#191919" font-size="19">• 3P 胶壳：右 3 孔肉眼可见全空</text>
    <text x="1072" y="918" fill="#191919" font-size="19">• 2P 胶壳：靠左插，右 +5V 金针露空</text>
    <text x="1072" y="958" fill="#15803D" font-size="19" font-weight="700">• 两根开关线不分正负，反接无影响</text>
    """

    pano_uri, pw, ph = img_crop_webp_uri(iface_path, None, max_w=1329)
    pano_board = {
        "uri": pano_uri, "w": pw, "h": ph,
        "boxes": [
            {"x": 256, "y": 302, "w": 276, "h": 42, "color": "#1D4ED8", "label": "M1~M4-STOP（左起前 4 座）：X/Y/ZL/ZR，只插 SIG+GND（禁+5V）"},
            {"x": 534, "y": 302, "w": 136, "h": 42, "color": "#64748B", "label": "M5~M6-STOP（最右 2 座）：本次空着不用，切勿插错"},
            {"x": 1052, "y": 300, "w": 108, "h": 90, "color": "#DC2626", "label": "VUSB 跳线帽 + USB-C 口：接 24V 通电前必须全部拔除"},
            {"x": 68, "y": 118, "w": 114, "h": 470, "color": "#15803D", "label": "方向参照地标：绿色电源大端子永远在主板最左侧（确保主板没拿反）"},
        ],
    }

    real_notch_uri, _, _ = img_crop_webp_uri(REAL_BOARD_PHOTO, (0, 355, 455, 535), max_w=720)
    parts_out = [dict(p, img=make_thumb_svg(p["svg_type"])) for p in PARTS]
    manual_data = {
        "pcb_views": {
            "pcb_endstops": {"uri": end_uri, "img_y": 140.0, "img_w": 752.0, "img_h": round(end_h, 1), "callouts": end_callouts, "footer_svg": end_footer},
        },
        "photo_views": build_photo_views(),
        "pano_board": pano_board,
        "real_notch_uri": real_notch_uri,
        "svg_steps": SVG_STEPS,
        "parts": parts_out,
        "steps": STEPS,
        "quick_table": QUICK_TABLE,
        "glossary": GLOSSARY,
        "troubleshoot": TROUBLESHOOT,
    }

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Fold Mix · 四路限位开关 XH2.54 压接、12XYZ_V2 装机与主板接线乐高式小白教程</title>
  <style>{CSS_TEXT}</style>
</head>
<body>
  <header class="topbar">
    <div class="brand">
      <div class="brand-dot" aria-hidden="true"></div>
      <div>
        <div class="brand-title">FOLD MIX · 四路限位开关 XH2.54 压接、装机与主板接线乐高式小白教程</div>
        <div class="brand-sub">3 册 · {len(STEPS)} 步 · 裸线尾 → 备用 XH2.54 → 12XYZ_V2 分步装机 → Manta M8P V2.0 (M1~M4-STOP)</div>
      </div>
    </div>
    <nav class="nav-tabs" aria-label="主导航">
      <button class="tab-btn active" data-tab="asm">分步安装 &amp; 接线（乐高模式）</button>
      <button class="tab-btn" data-tab="bom">器材清单 &amp; 防错总表</button>
      <button class="tab-btn" data-tab="pano">M8P 全景对照 &amp; 急救</button>
    </nav>
    <div class="top-actions">
      <div class="progress-pill"><span id="prog-text">进度 0 / {len(STEPS)}</span><div class="progress-track"><div class="progress-fill" id="prog-fill"></div></div></div>
      <button id="btn-print" class="btn-accent" type="button">打印 / 导出 PDF</button>
    </div>
  </header>
  <section id="view-asm" class="view-panel active">
    <div class="asm-layout">
      <aside class="sidebar" id="step-sidebar" aria-label="步骤目录"></aside>
      <main class="asm-main">
        <div class="asm-toolbar">
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap"><button id="btn-prev" type="button">← 上一步</button><button id="btn-next" class="btn-accent" type="button">下一步 →</button><button id="btn-toggle-done" type="button">标记本步已完成</button></div>
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap"><button id="btn-toggle-labels" class="btn-active" type="button">引线标注：开</button><button id="btn-toggle-all" type="button">切换全步骤连续总览</button></div>
        </div>
        <div id="single-spread" class="step-spread"></div>
        <div id="all-steps-list" class="all-steps-container"></div>
      </main>
    </div>
  </section>
  <section id="view-bom" class="view-panel">
    <div class="bom-wrap">
      <div class="section-block"><div class="bom-controls"><div><h2 class="section-title" style="margin-bottom:2px">本轮接线所需器材、备用 XH2.54 与工具图鉴（点击可放大）</h2><p class="section-sub" style="margin:0">开工前对照卡片把桌上工具与备用端子备齐，支持逐项勾选“已备齐”。</p></div><div style="display:flex;gap:8px;flex-wrap:wrap"><input id="bom-search" class="search-input" type="search" placeholder="按名称 / 规格筛选..."/><button id="btn-clear-bom" type="button">清空备料勾选</button></div></div><div class="filter-pills" id="bom-filters" style="margin-bottom:14px"></div><div class="bom-grid" id="bom-grid"></div></div>
      <div class="section-block"><h2 class="section-title">四路限位开关 → Manta M8P V2.0 接口防错总表</h2><p class="section-sub">现场插板拿不准时直接查这张表：左起前 4 座对号入座，最右 +5V 永远空着。</p><div style="overflow-x:auto"><table class="spec-table" id="quick-table"></table></div></div>
    </div>
  </section>
  <section id="view-pano" class="view-panel">
    <div class="bom-wrap">
      <div class="section-block"><h2 class="section-title">Manta M8P V2.0 限位接口全景高亮图（点击可放大）</h2><p class="section-sub">先看最左侧绿色大电源端子确认主板没拿反，再找电机驱动槽正下方蓝色框里的左起前 4 个黑座。</p><div class="pano-wrap" id="pano-audit-wrap" data-zoom-pano="audit"></div></div>
      <div class="section-block">
        <h2 class="section-title">本机 Manta M8P V2.0 实物照片对照：看清黑座缺口方向（点击放大）</h2>
        <p class="section-sub">这张就是我们项目这块实板的局部实拍：可以看到同排黑座的「两个开口缺口」全部朝下（朝 STM32 大芯片），实心平滑背墙朝上（朝电机驱动）。</p>
        <div class="real-photo-grid">
          <div class="real-photo-box" data-zoom-real="1"><img id="real-notch-img" alt="Manta M8P V2.0 黑座缺口实拍"/></div>
          <div class="info-card">
            <h3>一句话记住插头朝向（绝不插反）</h3>
            <p style="margin-bottom:10px">1. 主板摆正（左侧绿端子、上方驱动槽、中间白字 BIGTREETECH Manta M8P V2.0）。</p>
            <p style="margin-bottom:10px">2. 白色 XH2.54 插头<strong>两条凸起防呆筋朝下</strong>（对准黑座下方两个缺口），<strong>带小方窗的一面朝上</strong>。</p>
            <p style="color:#B91C1C;font-weight:700">3. 这样摆正看过去：左 1 = SIG（插线）、中 2 = GND（插线）、右 3 = +5V（永远留空）！</p>
          </div>
        </div>
      </div>
      <div class="section-block"><h2 class="section-title">小白术语 1 分钟速懂</h2><div class="cards-2col" id="glossary-grid"></div></div>
      <div class="section-block"><h2 class="section-title">现场接线翻车 8 条急救指南</h2><div class="cards-2col" id="troubleshoot-grid"></div></div>
    </div>
  </section>
  <div id="toast-banner" class="toast-banner" role="status" aria-live="polite"></div>
  <div id="lightbox" class="lightbox" role="dialog" aria-modal="true" aria-label="图片放大检视">
    <div class="lb-bar"><div id="lb-title" style="font-weight:600;font-size:14px"></div><div style="display:flex;gap:8px"><button id="lb-zoom-out" type="button">缩小 -</button><button id="lb-zoom-reset" type="button">100%</button><button id="lb-zoom-in" type="button">放大 +</button><button id="lb-close" class="btn-accent" type="button">关闭 (ESC)</button></div></div>
    <div class="lb-stage"><div class="lb-content" id="lb-content"></div></div>
  </div>
  <script>
    window.MANUAL_DATA = {json.dumps(manual_data, ensure_ascii=False)};
    {JS_RUNTIME}
  </script>
</body>
</html>
"""
    OUT_HTML.write_bytes(html.replace("\r\n", "\n").encode("utf-8"))
    print(f"WROTE {OUT_HTML.name} ({OUT_HTML.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
