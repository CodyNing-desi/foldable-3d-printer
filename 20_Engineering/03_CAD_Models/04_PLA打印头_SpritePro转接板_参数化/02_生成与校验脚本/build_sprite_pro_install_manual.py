#!/usr/bin/env python3
"""Build standalone offline LEGO-style HTML installation manual for 06S Sprite Pro carriage."""
import base64
import io
import json
import struct
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d import proj3d
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from PIL import Image

from manual_install_content import GLOSSARY, PARTS, QUICK_TABLE, STEPS, SVG_STEPS, TROUBLESHOOT
from manual_test_archive import ARCHIVE_CSS, ARCHIVE_JS, ARCHIVE_VIEW_HTML, TEST_SCHEMA

DIR = Path(__file__).resolve().parent.parent
FALLBACK_DIR = DIR / "01_兜底方案与参考件"
B21_DIR = DIR.parent / "07_主机R4.1_局部升级与冷试包" / "05_折叠龙门_21左右后托架"
OUT_HTML = DIR / "FoldMix_SpritePro_06S一体滑车安装_乐高式小白说明书.html"


def inv_21_right(tris: np.ndarray) -> np.ndarray:
    """Map printed 21_V2 right STL back to upright world orientation (X>0, Y rear, Z up)."""
    out = np.empty_like(tris)
    out[:, :, 0] = 194.0 - tris[:, :, 2]
    out[:, :, 1] = 153.0 - tris[:, :, 0]
    out[:, :, 2] = tris[:, :, 1] + 59.5
    return out


def load_stl(path: Path) -> np.ndarray:
    data = path.read_bytes()
    count = struct.unpack_from("<I", data, 80)[0]
    dt = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("a", "<u2")])
    return np.frombuffer(data, dtype=dt, offset=84, count=count)["v"]


def to_upright(tris: np.ndarray) -> np.ndarray:
    out = np.empty_like(tris)
    out[:, :, 0] = tris[:, :, 0]
    out[:, :, 1] = -tris[:, :, 2]
    out[:, :, 2] = -tris[:, :, 1]
    return out


def render_cad_webp(tris: np.ndarray, elev: float, azim: float, color: str, edge: str, zoom: float, pts: list[dict]) -> tuple[str, list[dict]]:
    verts = tris.reshape(-1, 3)
    bmin, bmax = verts.min(0), verts.max(0)
    cx, cy, cz = (bmin + bmax) / 2
    span = float(np.max(bmax - bmin)) / 2 * zoom
    fig = plt.figure(figsize=(10, 6.875), dpi=130, facecolor="#F5F4F0")
    ax = fig.add_subplot(111, projection="3d", facecolor="#F5F4F0")
    poly = Poly3DCollection(tris, facecolors=color, edgecolors=edge, linewidths=0.025, shade=True, alpha=1.0)
    ax.add_collection3d(poly)
    ax.set_xlim(cx - span, cx + span)
    ax.set_ylim(cy - span, cy + span)
    ax.set_zlim(cz - span, cz + span)
    ax.set_axis_off()
    ax.view_init(elev=elev, azim=azim)
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    fig.canvas.draw()

    callouts = []
    inv_fig = fig.transFigure.inverted()
    proj = ax.get_proj()
    for pt in pts:
        x2, y2, _ = proj3d.proj_transform(pt["xyz"][0], pt["xyz"][1], pt["xyz"][2], proj)
        u, v = inv_fig.transform(ax.transData.transform((x2, y2)))
        item = {"u": round(float(u) * 100, 2), "v": round((1.0 - float(v)) * 100, 2),
                "n": pt["n"], "label": pt["label"], "dim": pt["dim"]}
        if "side" in pt:
            item["side"] = pt["side"]
        callouts.append(item)

    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor="#F5F4F0")
    plt.close(fig)
    buf.seek(0)
    img = Image.open(buf).convert("RGB")
    w_out = io.BytesIO()
    img.save(w_out, format="WEBP", quality=84, method=6)
    uri = "data:image/webp;base64," + base64.b64encode(w_out.getvalue()).decode("ascii")
    return uri, callouts


def png_to_webp_uri(path: Path, max_w: int = 1600) -> str:
    img = Image.open(path).convert("RGB")
    if img.width > max_w:
        img = img.resize((max_w, int(img.height * max_w / img.width)), Image.Resampling.LANCZOS)
    out = io.BytesIO()
    img.save(out, format="WEBP", quality=82, method=6)
    return "data:image/webp;base64," + base64.b64encode(out.getvalue()).decode("ascii")


def make_thumb_svg(kind: str) -> str:
    thumbs = {
        "06s": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><rect x="34" y="8" width="52" height="54" rx="3" fill="#0EA5E9" stroke="#191919" stroke-width="2"/><rect x="42" y="4" width="36" height="8" fill="#0284C7" stroke="#191919" stroke-width="1.5"/><circle cx="48" cy="20" r="3" fill="#FFF"/><circle cx="72" cy="20" r="3" fill="#FFF"/><circle cx="48" cy="34" r="3" fill="#FFF"/><circle cx="72" cy="34" r="3" fill="#FFF"/><circle cx="52" cy="52" r="2.5" fill="#FEF3C7"/><circle cx="68" cy="52" r="2.5" fill="#FEF3C7"/></svg>',
        "06c": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><polygon points="60,5 54,14 66,14" fill="#2563EB"/><rect x="26" y="14" width="68" height="44" rx="3" fill="#60A5FA" stroke="#191919" stroke-width="2"/><circle cx="44" cy="34" r="7" fill="#FFF" stroke="#191919" stroke-width="1.2"/><circle cx="38" cy="22" r="2.5" fill="#FFF"/><circle cx="54" cy="22" r="2.5" fill="#FFF"/><circle cx="66" cy="20" r="2.5" fill="#FFF"/><circle cx="84" cy="20" r="2.5" fill="#FFF"/><circle cx="38" cy="48" r="2.5" fill="#FFF"/><circle cx="54" cy="48" r="2.5" fill="#FFF"/></svg>',
        "06b": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><rect x="24" y="8" width="72" height="54" rx="3" fill="#F59E0B" fill-opacity="0.3" stroke="#B45309" stroke-width="2" stroke-dasharray="4 3"/><text x="60" y="40" text-anchor="middle" font-size="13" font-weight="700" fill="#92400E">06B 兜底</text></svg>',
        "sprite": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><rect x="24" y="12" width="32" height="40" rx="2" fill="#1E293B"/><rect x="56" y="12" width="36" height="40" rx="2" fill="#64748B"/><polygon points="68,52 78,52 73,63" fill="#D97706"/></svg>',
        "screw_short": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><rect x="36" y="24" width="12" height="22" rx="2" fill="#DC2626" stroke="#191919" stroke-width="1.5"/><rect x="48" y="29" width="28" height="12" fill="#FCA5A5" stroke="#191919" stroke-width="1.5"/><text x="86" y="40" font-size="12" font-weight="700" fill="#B91C1C">8mm</text></svg>',
        "screw_long": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><rect x="20" y="24" width="12" height="22" rx="2" fill="#15803D" stroke="#191919" stroke-width="1.5"/><rect x="32" y="29" width="54" height="12" fill="#86EFAC" stroke="#191919" stroke-width="1.5"/><text x="90" y="40" font-size="12" font-weight="700" fill="#15803D">16mm</text></svg>',
        "mgn_screw": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><rect x="28" y="16" width="64" height="38" rx="4" fill="#475569"/><circle cx="44" cy="27" r="4" fill="#FFF"/><circle cx="76" cy="27" r="4" fill="#FFF"/><circle cx="44" cy="43" r="4" fill="#FFF"/><circle cx="76" cy="43" r="4" fill="#FFF"/></svg>',
        "tools": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><path d="M25 50 L25 20 L65 20" fill="none" stroke="#191919" stroke-width="6" stroke-linecap="round"/><circle cx="88" cy="36" r="16" fill="none" stroke="#191919" stroke-width="8"/><circle cx="88" cy="36" r="7" fill="#F5F4F0"/></svg>',
        "b21v2": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><polygon points="24,10 38,10 42,26 86,44 96,44 96,56 24,56" fill="#F97316" stroke="#191919" stroke-width="2"/><polygon points="28,22 52,44 28,44" fill="#F5F4F0" stroke="#191919" stroke-width="1.5"/><rect x="18" y="42" width="6" height="10" fill="#1D4ED8" stroke="#191919" stroke-width="1.2"/></svg>',
        "shims": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><rect x="14" y="18" width="24" height="34" rx="2" fill="#38BDF8" stroke="#191919" stroke-width="1.8"/><circle cx="26" cy="28" r="2.2" fill="#191919"/><rect x="48" y="18" width="24" height="34" rx="2" fill="#0EA5E9" stroke="#191919" stroke-width="1.8"/><circle cx="56" cy="28" r="2.2" fill="#191919"/><circle cx="64" cy="28" r="2.2" fill="#191919"/><rect x="82" y="18" width="24" height="34" rx="2" fill="#0284C7" stroke="#191919" stroke-width="1.8"/><circle cx="88" cy="28" r="2.2" fill="#191919"/><circle cx="94" cy="28" r="2.2" fill="#191919"/><circle cx="100" cy="28" r="2.2" fill="#191919"/></svg>',
        "m5_bolt": '<svg viewBox="0 0 120 70" xmlns="http://www.w3.org/2000/svg"><rect x="18" y="24" width="12" height="22" rx="2" fill="#1D4ED8" stroke="#191919" stroke-width="1.5"/><rect x="30" y="19" width="4" height="32" fill="#94A3B8" stroke="#191919" stroke-width="1.2"/><rect x="34" y="28" width="32" height="14" fill="#93C5FD" stroke="#191919" stroke-width="1.5"/><rect x="74" y="21" width="22" height="28" rx="3" fill="#475569" stroke="#191919" stroke-width="1.5"/><circle cx="85" cy="35" r="4" fill="#FFF"/></svg>',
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
.step-spread { display:grid; grid-template-columns:minmax(340px,420px) 1fr; gap:20px; align-items:start; }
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
.ruler-row { display:grid; grid-template-columns:188px minmax(110px,1fr) 198px; align-items:center; gap:10px; margin-bottom:8px; font-size:12.5px; }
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
.pano-wrap img,.pano-wrap svg { width:100%; height:auto; display:block; }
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
  const STORAGE_DONE = "foldmix_sprite_06s_install_v1_done";
  const STORAGE_CUR = "foldmix_sprite_06s_install_v1_cur";
  const STORAGE_BOM = "foldmix_sprite_06s_install_v1_bom";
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
    if (mat.includes("备选") || mat.includes("需")) return "badge-mat pending-check";
    if (mat.includes("现货") || mat.includes("已有") || mat.includes("通过")) return "badge-mat ok-stock";
    return "badge-mat";
  }
  function fitTextSize(str, basePx, maxPx) {
    let est = 0;
    for (const ch of String(str)) est += ch.charCodeAt(0) > 127 ? 1.0 : 0.56;
    if (est * basePx <= maxPx) return basePx;
    return Math.max(11.5, Math.floor((maxPx / est) * 10) / 10);
  }
  function buildCalloutSvgOverlay(callouts, isSvgStep) {
    if (!showLabels || !callouts || !callouts.length) return "";
    const W = 1600, H = 1100, boxW = 396, boxH = 74, minGap = 90;
    const topMin = isSvgStep ? 126 : 24;
    const botMax = (isSvgStep ? 805 : H - 24) - boxH;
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
        it.elbowX = isLeft ? Math.min(it.ax, it.anchorX + 34) : Math.max(it.ax, it.anchorX - 34);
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
    const overlay = buildCalloutSvgOverlay(st.callouts, st.visual_type === "svg");
    if (st.visual_type === "cad") {
      return `<svg viewBox="0 0 1600 1100" preserveAspectRatio="xMidYMid meet" xmlns="http://www.w3.org/2000/svg"><image href="${DATA.cad_uris[st.cad_key]}" x="0" y="0" width="1600" height="1100"/>${overlay}</svg>`;
    }
    return `${DATA.svg_steps[st.svg_key]}<svg class="callout-svg" viewBox="0 0 1600 1100" preserveAspectRatio="xMidYMid meet">${overlay}</svg>`;
  }
  function renderStepMarkup(st, isPrint) {
    const isDone = doneSteps.has(st.id);
    const partsHtml = st.part_ids.map(pid => {
      const p = partMap[pid]; if (!p) return "";
      return `<div class="tray-item" data-zoom-part="${esc(p.id)}"><div class="tray-item-top"><span class="tray-code">${esc(p.code)}</span><span class="tray-qty">${esc(p.qty)}</span></div><div class="tray-thumb-box">${p.img}</div><div class="tray-name">${esc(p.name)}</div><div class="tray-dims">${esc(p.dims)}</div></div>`;
    }).join("");
    const quickLogHtml = isPrint ? "" : renderStepQuickLog(st.id);
    const leftHtml = `<div class="step-left"><div class="step-head-card"><div class="step-kicker"><span>${esc(st.booklet)}</span><span class="mono" style="color:${isDone?'var(--ok)':'var(--ink-3)'}">${isDone?'已完成':'待操作'}</span></div><div class="step-big-num">${String(st.num).padStart(2,"0")} <span>/ ${DATA.steps.length}</span></div><h2 class="step-title">${esc(st.title)}</h2></div><div class="parts-tray"><div class="parts-tray-hdr"><span>本步所需零件 · PARTS &amp; TOOLS</span><span class="mono">${st.part_ids.length} 项</span></div><div class="parts-tray-grid">${partsHtml}</div></div><div class="actions-card"><div class="actions-hdr">一步步跟着做（小白操作顺序）</div><ol class="action-list">${st.actions.map(a=>`<li>${esc(a)}</li>`).join("")}</ol></div><div class="warn-box"><span class="warn-title">[!] 千万别做错（防呆提醒）</span>${esc(st.warning)}</div>${quickLogHtml}</div>`;
    const rightHtml = `<div class="step-visual-card"><div class="visual-bar"><span>${st.visual_type==="cad"?"实测重构 3D CAD 透视图 · <strong>橙点精确指向对应孔位</strong>（点击放大）":"乐高式装配图解（点击大图可缩放）"}</span><span class="mono">STEP ${String(st.num).padStart(2,"0")}</span></div><div class="canvas-wrap" data-zoom-step="${st.num-1}">${buildStepVisualMarkup(st)}</div>${isPrint?"":`<div class="step-footer-nav"><span class="mono" style="font-size:12px;color:var(--ink-2)">快捷键：← / → 翻页 · 空格 标记完成</span><div style="display:flex;gap:8px"><button type="button" data-action="prev" ${st.num===1?"disabled":""}>← 上一步</button><button type="button" class="btn-accent" data-action="next" ${st.num===DATA.steps.length?"disabled":""}>下一步 →</button></div></div>`}</div>`;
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
    const screwRows = [
      { label: "电机顶 o_motor_L/R (孔深3.5)", val: 2.8, max: 12.0, color: "#DC2626", note: "M3×8 探出 2.8 mm (安全)" },
      { label: "灰体上排 o_TL/TR (孔深4.0)", val: 3.2, max: 12.0, color: "#E96A26", note: "M3×8 探出 3.2 mm (安全)" },
      { label: "灰体下排 o_BL/BR (孔深18/20)", val: 11.0, max: 12.0, color: "#15803D", note: "M3×16 探出 11.0 mm (承重)" },
      { label: "MGN12H 沉头深4.8 vs 螺头3.0", val: 3.0, max: 12.0, color: "#1D4ED8", note: "内缩 1.8 mm 绝不凸出" },
    ];
    const cmpRows = [
      { label: "06S 导轨至喷头前伸", val: 8.65, max: 25.0, color: "#0284C7", note: "8.65 mm（少前伸 13.5）" },
      { label: "旧 06 + 06B 兜底前伸", val: 22.15, max: 25.0, color: "#B45309", note: "22.15 mm（悬挑多 13.5）" },
      { label: "06S 喷嘴下挂 vs A1=55", val: 64.5, max: 70.0, color: "#15803D", note: "64.5 mm (留 +9.5 mm 余量)" },
    ];
    const mk = (t, rows) => `<div><div style="font-weight:700;font-size:13.5px;margin-bottom:10px">${t}</div>${rows.map(r=>`<div class="ruler-row"><span>${esc(r.label)}</span><div class="ruler-track"><div class="ruler-bar" style="width:${Math.max(4,(r.val/r.max*100)).toFixed(1)}%;background:${r.color}"></div></div><span class="mono" style="font-size:11.5px;text-align:right;white-space:nowrap">${esc(r.note)}</span></div>`).join("")}</div>`;
    document.getElementById("ruler-grid").innerHTML = mk("螺丝实际探出长度 vs 实测孔深安全尺", screwRows) + mk("06S 一体滑车 vs 06B 兜底尺寸对比尺", cmpRows);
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
    document.getElementById("quick-table").innerHTML = `<thead><tr><th>位置分区</th><th>锁到哪里</th><th>用哪颗螺丝</th><th>孔深与旋入量</th><th>装机先后顺序</th><th>防错铁律</th></tr></thead><tbody>${DATA.quick_table.map(r=>`<tr><td><strong>${esc(r.zone)}</strong></td><td>${esc(r.target)}</td><td class="mono" style="font-weight:700;color:var(--accent)">${esc(r.screw)}</td><td class="mono">${esc(r.depth)}</td><td>${esc(r.order)}</td><td style="color:#78350F;font-weight:600">${esc(r.rule)}</td></tr>`).join("")}</tbody>`;
  }
  function renderView3() {
    document.getElementById("pano-audit-wrap").innerHTML = `<img src="${DATA.cad_uris.cad_audit_full}" alt="06S 4-panel CAD audit"/>`;
    const simWrap = document.getElementById("pano-21v2-wrap");
    if (simWrap && DATA.cad_uris.cad_21v2_sim) simWrap.innerHTML = `<img src="${DATA.cad_uris.cad_21v2_sim}" alt="21_V2 折展四态 Blender 仿真审计图"/>`;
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
    const zp = e.target.closest("[data-zoom-pano]");
    if (zp) {
      const k = zp.getAttribute("data-zoom-pano");
      if (k === "sim21") openLightbox("21_V2 后托架 Blender 4.5 折展全行程仿真审计图", `<img src="${DATA.cad_uris.cad_21v2_sim}" alt="21_V2 sim audit"/>`);
      else openLightbox("06S 一体滑车四视图布尔与孔壁审计总图", `<img src="${DATA.cad_uris.cad_audit_full}" alt="06S audit"/>`);
      return;
    }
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


def main():
    t_06s = load_stl(FALLBACK_DIR / "06S_SpritePro_专用一体滑车_A1_55mm.stl")
    t_06c = load_stl(FALLBACK_DIR / "06C_SpritePro_裸头6孔试配薄片_5min.stl")
    t_21r = load_stl(B21_DIR / "21_V2_折叠龙门后支撑托架_右_0支撑.stl")
    u_06s = to_upright(t_06s)
    u_06c = to_upright(t_06c)
    u_21r = inv_21_right(t_21r)

    # Note 06C upright coords: original Y_06c = y_orig - 46.5, Z_06c = 0..5 -> upright (X, -Z, -Y)
    cad_06c_uri, c_06c = render_cad_webp(u_06c, 18, -90, "#60A5FA", "#1E3A8A", 0.94, [
        {"xyz": (0.0, -2.5, 19.5), "n": 1, "label": "顶部三角形小尖朝上", "dim": "贴喷头背面，电机在左"},
        {"xyz": (-9.0, -2.5, 10.0), "n": 2, "label": "灰体上排 o_TL / o_TR", "dim": "用 M3×8（最多探出 3mm）"},
        {"xyz": (21.0, -2.5, 12.5), "n": 3, "label": "电机顶 o_motor_L / R", "dim": "用 M3×8（严禁长螺丝）"},
        {"xyz": (-15.25, -2.5, 0.75), "n": 4, "label": "中央大圆孔避让 (◎)", "dim": "Ø8.5 mm 让过凸起内六角"},
        {"xyz": (-8.475, -2.5, -8.434), "n": 5, "label": "灰体下排 o_BL / o_BR", "dim": "用 M3×16 试拧确认顺畅"},
    ])
    cad_06s_print_uri, c_print = render_cad_webp(t_06s, 32, -52, "#38BDF8", "#0F172A", 0.98, [
        {"xyz": (0.0, -20.0, 26.0), "n": 1, "label": "顶部同步带塔穿孔", "dim": "仅此区域开少量树状支撑"},
        {"xyz": (-32.0, 22.0, 6.5), "n": 2, "label": "左侧 1.8 mm 限位撞片", "dim": "底部加一小柱树状支撑"},
        {"xyz": (10.8, 42.0, 13.6), "n": 3, "label": "背面双加强筋（无支撑）", "dim": "5 mm 高 · 避让全部沉头"},
        {"xyz": (-8.475, 53.434, 8.65), "n": 4, "label": "6 个喷头沉头孔朝上", "dim": "0 支撑直出 · 完后清毛刺"},
        {"xyz": (29.0, 61.5, 0.0), "n": 5, "label": "平放底面 Z=0", "dim": "PETG / 4壁 / 35–40% Gyroid"},
    ])
    cad_06s_front_uri, c_front = render_cad_webp(u_06s, 18, 118, "#38BDF8", "#0F172A", 0.82, [
        {"xyz": (-10.0, 0.0, 8.0), "n": 1, "label": "MGN12H 上排沉头孔", "dim": "用原机 M3 螺丝从正面先锁"},
        {"xyz": (10.0, 0.0, -12.0), "n": 2, "label": "MGN12H 下排沉头孔", "dim": "螺丝头须沉入 1.8 mm"},
        {"xyz": (-32.0, -6.5, -22.0), "n": 3, "label": "左侧 X-12 限位撞片", "dim": "朝左安装，压中 X 限位"},
        {"xyz": (-15.25, 0.0, -44.25), "n": 4, "label": "正中 (◎) 避让凹坑", "dim": "Ø8×1.5 mm 让过喷头螺丝"},
        {"xyz": (-8.475, 0.0, -53.434), "n": 5, "label": "下端 6 个过孔（先空着）", "dim": "锁完滑块再从背面拧喷头"},
    ])
    cad_06s_rear_uri, c_rear = render_cad_webp(u_06s, 18, -72, "#FB923C", "#431407", 0.82, [
        {"xyz": (10.0, -8.65, -12.0), "n": 1, "label": "上方 MGN12H 滑块区", "dim": "此时已锁死，留 13.4 mm 避让"},
        {"xyz": (21.0, -8.65, -32.5), "n": 2, "label": "电机顶 o_motor_L / R", "dim": "仅拧 M3×8！（孔深 3.5 mm）"},
        {"xyz": (-9.0, -8.65, -35.0), "n": 3, "label": "灰体上排 o_TL / o_TR", "dim": "仅拧 M3×8！（孔深 4.0 mm）"},
        {"xyz": (10.8, -13.65, -45.0), "n": 4, "label": "背面双加强筋", "dim": "与沉头孔保持 ≥1.1 mm 净距"},
        {"xyz": (-8.475, -8.65, -53.434), "n": 5, "label": "灰体下排 o_BL / o_BR", "dim": "先拧 M3×16×2 定位承重！"},
    ])
    cad_21v2_uri, c_21v2 = render_cad_webp(u_21r, 25, -132, "#FB923C", "#431407", 0.80, [
        {"xyz": (184.0, 127.0, 97.5), "n": 1, "side": "right", "label": "顶面三档调高滑垫槽", "dim": "先装 2凹口(100mm)，按落座换1/3档"},
        {"xyz": (175.2, 120.0, 74.0), "n": 2, "side": "left", "label": "前端竖直面（避让 03 柱顶座）", "dim": "距展开态柱顶座留 2.58 mm 3D 净空"},
        {"xyz": (165.0, 133.0, 43.7), "n": 3, "side": "left", "label": "内侧顶法兰 2×M5 + 2道45°筋", "dim": "用 M5×10+1mm平垫 锁 2040 顶槽"},
        {"xyz": (173.6, 153.0, 29.0), "n": 4, "side": "left", "label": "2040 上侧 T 槽抗剪定位键", "dim": "压入上侧槽分担剪力防前后移位"},
        {"xyz": (175.2, 173.0, 29.0), "n": 5, "side": "right", "label": "隐藏外侧 2×M5 沉孔（清薄膜）", "dim": "外侧伸入 2×M5×10+平垫 锁上侧槽"},
    ])

    callouts_by_key = {
        "cad_06c_gauge": c_06c, "cad_06s_print": c_print, "cad_06s_front": c_front,
        "cad_06s_rear": c_rear, "cad_21v2_bracket": c_21v2,
    }
    steps_out = []
    for st in STEPS:
        item = dict(st)
        if item["visual_type"] == "cad":
            item["callouts"] = callouts_by_key[item["cad_key"]]
        steps_out.append(item)

    parts_out = [dict(p, img=make_thumb_svg(p["svg_type"])) for p in PARTS]
    manual_data = {
        "cad_uris": {
            "cad_06c_gauge": cad_06c_uri,
            "cad_06s_print": cad_06s_print_uri,
            "cad_06s_front": cad_06s_front_uri,
            "cad_06s_rear": cad_06s_rear_uri,
            "cad_21v2_bracket": cad_21v2_uri,
            "cad_audit_full": png_to_webp_uri(DIR / "03_审计报告与视图" / "audit_monolithic_views.png"),
            "cad_21v2_sim": png_to_webp_uri(B21_DIR / "audit" / "preview_21_v2_simulation_states.png"),
        },
        "svg_steps": SVG_STEPS,
        "parts": parts_out,
        "steps": steps_out,
        "quick_table": QUICK_TABLE,
        "glossary": GLOSSARY,
        "troubleshoot": TROUBLESHOOT,
        "test_schema": TEST_SCHEMA,
    }

    js_runtime = JS_RUNTIME.replace("__ARCHIVE_JS_SLOT__", ARCHIVE_JS)
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Fold Mix · Sprite Pro 06S 滑车 &amp; 21_V2 后托架安装乐高式小白说明书</title>
  <style>{CSS_TEXT}{ARCHIVE_CSS}</style>
</head>
<body>
  <header class="topbar">
    <div class="brand">
      <div class="brand-dot" aria-hidden="true"></div>
      <div>
        <div class="brand-title">FOLD MIX · Sprite Pro 06S 滑车 &amp; 21_V2 后托架安装说明书</div>
        <div class="brand-sub">4 册 · 11 个超细步骤 · 06S 实测 6 孔 + 21_V2 折叠后托架版（纯离线单文件）</div>
      </div>
    </div>
    <nav class="nav-tabs" aria-label="主导航">
      <button class="tab-btn active" data-tab="asm">分步装机（乐高模式）</button>
      <button class="tab-btn" data-tab="bom">零件图鉴 &amp; 孔深尺</button>
      <button class="tab-btn" data-tab="fold">四视图 &amp; 21_V2 仿真 &amp; 急救</button>
      <button class="tab-btn" data-tab="log">测试记录 &amp; 导出存档<span id="log-tab-badge" class="tab-badge">0/26</span></button>
    </nav>
    <div class="top-actions">
      <div class="progress-pill"><span id="prog-text">进度 0 / 11</span><div class="progress-track"><div class="progress-fill" id="prog-fill"></div></div></div>
      <button id="btn-top-export" type="button">导出存档 (.json)</button>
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
      <div class="section-block"><h2 class="section-title">螺丝探出深度 vs 实测孔深比例尺（绝不顶穿浅孔）</h2><p class="section-sub">上方 4 个浅孔只有 3.5 / 4.0 mm 深，必须用 M3×8；下排 2 个深孔有 18 / 20 mm，用 M3×16 承担主要拉力。</p><div class="ruler-grid" id="ruler-grid"></div></div>
      <div class="section-block"><div class="bom-controls"><div><h2 class="section-title" style="margin-bottom:2px">打印件、螺丝与工具图鉴（点击可放大）</h2><p class="section-sub" style="margin:0">按卡片把桌面上的 6 颗喷头螺丝与 4 颗原导轨螺丝摆齐，支持打勾“已备齐”。</p></div><div style="display:flex;gap:8px;flex-wrap:wrap"><input id="bom-search" class="search-input" type="search" placeholder="按名称 / 规格筛选..."/><button id="btn-clear-bom" type="button">清空备料勾选</button></div></div><div class="filter-pills" id="bom-filters" style="margin-bottom:14px"></div><div class="bom-grid" id="bom-grid"></div></div>
      <div class="section-block"><h2 class="section-title">06S 一体滑车（10 颗 M3）&amp; 21_V2 后托架（8 颗 M5）“防错速查表”</h2><p class="section-sub">装机时迷糊看这一张表：从哪一面拧、拧哪颗螺丝、先装谁后装谁一目了然。</p><div style="overflow-x:auto"><table class="spec-table" id="quick-table"></table></div></div>
    </div>
  </section>
  <section id="view-fold" class="view-panel">
    <div class="bom-wrap">
      <div class="section-block"><h2 class="section-title">06S 一体滑车四视图布尔与孔壁审计总图（点击可放大）</h2><p class="section-sub">真 3D 布尔穿碰均为 0.0 mm³，最小孔壁 2.437 mm，喷嘴比实测 A1=55 mm 留 +9.5 mm 余量，相对 06B 省去 13.5 mm 前伸悬臂。</p><div class="pano-wrap" id="pano-audit-wrap" data-zoom-pano="audit"></div></div>
      <div class="section-block"><h2 class="section-title">21_V2 折叠龙门后托架 Blender 4.5 折展四态仿真审计图（点击可放大）</h2><p class="section-sub">46 帧折叠 + 50 帧回抽除 Z=100.00 滑动面外 0 碰撞；展开态与 03_柱顶座留 2.58 mm 3D 净距；dy=0 单侧峰值承重 29.21 N。</p><div class="pano-wrap" id="pano-21v2-wrap" data-zoom-pano="sim21"></div></div>
      <div class="section-block"><h2 class="section-title">小白术语翻译小词典（1 分钟看懂行话）</h2><div class="cards-2col" id="glossary-grid"></div></div>
      <div class="section-block"><h2 class="section-title">装机翻车 8 条急救指南</h2><div class="cards-2col" id="troubleshoot-grid"></div></div>
    </div>
  </section>
  {ARCHIVE_VIEW_HTML}
  <div id="toast-banner" class="toast-banner" role="status" aria-live="polite"></div>
  <div id="lightbox" class="lightbox" role="dialog" aria-modal="true" aria-label="图片放大检视">
    <div class="lb-bar"><div id="lb-title" style="font-weight:600;font-size:14px"></div><div style="display:flex;gap:8px"><button id="lb-zoom-out" type="button">缩小 -</button><button id="lb-zoom-reset" type="button">100%</button><button id="lb-zoom-in" type="button">放大 +</button><button id="lb-close" class="btn-accent" type="button">关闭 (ESC)</button></div></div>
    <div class="lb-stage"><div class="lb-content" id="lb-content"></div></div>
  </div>
  <script>
    window.MANUAL_DATA = {json.dumps(manual_data, ensure_ascii=False)};
    {js_runtime}
  </script>
</body>
</html>
"""
    OUT_HTML.write_bytes(html.replace("\r\n", "\n").encode("utf-8"))
    print(f"WROTE {OUT_HTML.name} ({OUT_HTML.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
