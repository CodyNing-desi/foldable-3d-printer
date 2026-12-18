#!/usr/bin/env python3
"""Build standalone offline LEGO-style HTML tutorial for Fold Mix pre-integration bench tests."""
import base64
import io
import json
from pathlib import Path

from PIL import Image

from pre_integration_assets import CSS_TEXT, JS_RUNTIME, make_thumb_svg
from pre_integration_manual_content import GLOSSARY, PARTS, QUICK_TABLE, STEPS, TROUBLESHOOT
from pre_integration_svg_steps import SVG_STEPS
from pre_integration_archive_js import ARCHIVE_JS
from pre_integration_test_archive import ARCHIVE_CSS, ARCHIVE_VIEW_HTML, TEST_SCHEMA

DIR = Path(__file__).resolve().parent.parent
WIRING_REF = DIR.parent / "motor_bench_test" / "m8p_v20_wiring_ref"
OUT_HTML = DIR / "FoldMix_联测前最后组件测试_乐高式小白教程.html"


def img_crop_webp_uri(src_path: Path, crop_box: tuple[int, int, int, int] | None = None, max_w: int = 1280) -> tuple[str, int, int]:
    im = Image.open(src_path).convert("RGB")
    if crop_box is not None:
        im = im.crop(crop_box)
    orig_w, orig_h = im.size
    if orig_w > max_w:
        im = im.resize((max_w, int(orig_h * max_w / orig_w)), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="WEBP", quality=85, method=6)
    uri = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    return uri, orig_w, orig_h


def project_crop_callouts(crop_w: int, crop_h: int, box_x: float, box_y: float, box_w: float, pts: list[dict]) -> tuple[float, list[dict]]:
    box_h = box_w * (crop_h / crop_w)
    out = []
    for p in pts:
        fx = box_x + (p["px"] / crop_w) * box_w
        fy = box_y + (p["py"] / crop_h) * box_h
        item = {
            "u": round(fx / 1600.0 * 100.0, 2),
            "v": round(fy / 1100.0 * 100.0, 2),
            "n": p["n"],
            "label": p["label"],
            "dim": p["dim"],
        }
        if "side" in p:
            item["side"] = p["side"]
        out.append(item)
    return box_h, out


def main():
    iface_path = WIRING_REF / "m8p_v2_0_interface.webp"
    pin_path = WIRING_REF / "m8p_v2_0_pin.webp"

    end_uri, ew, eh = img_crop_webp_uri(pin_path, (180, 0, 1200, 460), max_w=1020)
    end_h, end_callouts = project_crop_callouts(ew, eh, 424.0, 140.0, 752.0, [
        {"px": 152, "py": 406, "n": 1, "side": "left", "label": "M1-STOP (PF4) → X-12", "dim": "只插 左SIG + 中GND（禁+5V）"},
        {"px": 222, "py": 406, "n": 2, "side": "left", "label": "M2-STOP (PF3) → Y-12", "dim": "右前方限位 · 只插 SIG+GND"},
        {"px": 292, "py": 406, "n": 3, "side": "right", "label": "M3-STOP (PF2) → Z-12L", "dim": "左柱上端 · 只插 SIG+GND"},
        {"px": 364, "py": 406, "n": 4, "side": "right", "label": "M4-STOP (PF1) → Z-12R", "dim": "右柱上端 · 只插 SIG+GND"},
    ])
    end_footer = """
    <rect x="60" y="690" width="1480" height="360" rx="8" fill="#FFFFFF" stroke="#191919" stroke-width="2.5"/>
    <text x="100" y="746" fill="#191919" font-size="25" font-weight="700">3 针限位座防呆铁律：每座从左到右为「SIG | GND | +5V」</text>
    <rect x="100" y="782" width="430" height="220" rx="6" fill="#ECFDF5" stroke="#15803D" stroke-width="2.5"/>
    <text x="315" y="832" text-anchor="middle" fill="#15803D" font-size="23" font-weight="700">✓ 正确插法：左 1 + 中 2</text>
    <circle cx="215" cy="900" r="22" fill="#15803D"/><text x="215" y="908" text-anchor="middle" fill="#FFF" font-size="16" font-weight="700">SIG</text>
    <circle cx="315" cy="900" r="22" fill="#191919"/><text x="315" y="908" text-anchor="middle" fill="#FFF" font-size="16" font-weight="700">GND</text>
    <circle cx="415" cy="900" r="22" fill="#E5E7EB" stroke="#9CA3AF" stroke-width="2"/><text x="415" y="908" text-anchor="middle" fill="#6B7280" font-size="15">+5V</text>
    <text x="315" y="968" text-anchor="middle" fill="#166534" font-size="19">最右 +5V 必须永远空着！</text>
    <rect x="570" y="782" width="430" height="220" rx="6" fill="#FEF2F2" stroke="#DC2626" stroke-width="2.5"/>
    <text x="785" y="832" text-anchor="middle" fill="#B91C1C" font-size="23" font-weight="700">❌ 致命插错：中 2 + 右 3</text>
    <circle cx="685" cy="900" r="22" fill="#E5E7EB" stroke="#9CA3AF" stroke-width="2"/><text x="685" y="908" text-anchor="middle" fill="#6B7280" font-size="15">SIG</text>
    <circle cx="785" cy="900" r="22" fill="#DC2626"/><text x="785" y="908" text-anchor="middle" fill="#FFF" font-size="16" font-weight="700">GND</text>
    <circle cx="885" cy="900" r="22" fill="#DC2626"/><text x="885" y="908" text-anchor="middle" fill="#FFF" font-size="16" font-weight="700">+5V</text>
    <text x="785" y="968" text-anchor="middle" fill="#B91C1C" font-size="19">一按开关即 5V 直接短路！</text>
    <rect x="1040" y="782" width="460" height="220" rx="6" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2.5"/>
    <text x="1270" y="832" text-anchor="middle" fill="#1E40AF" font-size="23" font-weight="700">4 路与主机位置对应</text>
    <text x="1075" y="882" fill="#191919" font-size="19">M1 (PF4) → X-12 横梁左侧</text>
    <text x="1075" y="922" fill="#191919" font-size="19">M2 (PF3) → Y-12 右前方</text>
    <text x="1075" y="962" fill="#191919" font-size="19">M3 (PF2) / M4 (PF1) → 左/右 Z 柱上端</text>
    """

    bed_uri, bw, bh = img_crop_webp_uri(iface_path, (30, 110, 1180, 640), max_w=1150)
    bed_h, bed_callouts = project_crop_callouts(bw, bh, 424.0, 130.0, 752.0, [
        {"px": 93, "py": 276, "n": 1, "side": "left", "label": "第5颗 BED-Power (-)", "dim": "接 LRS-350-24 黑线 (-V)"},
        {"px": 93, "py": 334, "n": 2, "side": "left", "label": "第6颗 BED-Power (+)", "dim": "接 LRS-350-24 红线 (+V)"},
        {"px": 93, "py": 420, "n": 3, "side": "left", "label": "第7/8颗 BED-OUT (PF5)", "dim": "接热床两根粗加热线（不分正负）"},
        {"px": 1075, "py": 235, "n": 4, "side": "right", "label": "VUSB 与 USB-C 必须拔除", "dim": "禁带 24V 时连电脑 USB！"},
        {"px": 665, "py": 407, "n": 5, "side": "right", "label": "TH0 (PB0) 留给 Sprite Pro", "dim": "先包死根部银色屏蔽露丝"},
        {"px": 665, "py": 453, "n": 6, "side": "right", "label": "最底格 THB (PB1/GND)", "dim": "插热床细 2P NTC 热敏插头"},
    ])
    bed_footer = """
    <rect x="60" y="690" width="1480" height="360" rx="8" fill="#FFFFFF" stroke="#191919" stroke-width="2.5"/>
    <text x="100" y="746" fill="#B91C1C" font-size="25" font-weight="700">左侧 8 颗绿色大螺丝端子全览（记住口诀：永远上负 - 黑、下正 + 红）</text>
    <rect x="100" y="782" width="320" height="220" rx="6" fill="#F3F4F6" stroke="#9CA3AF" stroke-width="2"/>
    <text x="260" y="838" text-anchor="middle" fill="#6B7280" font-size="22" font-weight="700">第 1 / 2 颗</text>
    <text x="260" y="886" text-anchor="middle" fill="#4B5563" font-size="20">Motor Power (-/+)</text>
    <text x="260" y="948" text-anchor="middle" fill="#6B7280" font-size="19">留空不接（48V 专用）</text>
    <rect x="450" y="782" width="320" height="220" rx="6" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2.5"/>
    <text x="610" y="838" text-anchor="middle" fill="#1E40AF" font-size="22" font-weight="700">第 3 / 4 颗 POWER</text>
    <text x="610" y="886" text-anchor="middle" fill="#191919" font-size="20">上 3(-黑) / 下 4(+红)</text>
    <text x="610" y="948" text-anchor="middle" fill="#1D4ED8" font-size="19" font-weight="700">已在前序台架接牢 ✓</text>
    <rect x="800" y="782" width="330" height="220" rx="6" fill="#FEF2F2" stroke="#DC2626" stroke-width="3"/>
    <text x="965" y="838" text-anchor="middle" fill="#B91C1C" font-size="22" font-weight="700">第 5 / 6 颗 BED-Power</text>
    <text x="965" y="886" text-anchor="middle" fill="#191919" font-size="20">上 5(-黑) / 下 6(+红)</text>
    <text x="965" y="948" text-anchor="middle" fill="#B91C1C" font-size="19" font-weight="700">从电源另引一对 14AWG</text>
    <rect x="1160" y="782" width="340" height="220" rx="6" fill="#FFF7ED" stroke="#E96A26" stroke-width="3"/>
    <text x="1330" y="838" text-anchor="middle" fill="#9A3412" font-size="22" font-weight="700">第 7 / 8 颗 BED-OUT</text>
    <text x="1330" y="886" text-anchor="middle" fill="#191919" font-size="20">接热床粗加热线 (PF5)</text>
    <text x="1330" y="948" text-anchor="middle" fill="#9A3412" font-size="19" font-weight="700">拧紧后扣回红色保护盖</text>
    """

    pano_uri, pw, ph = img_crop_webp_uri(iface_path, None, max_w=1329)
    pano_board = {
        "uri": pano_uri, "w": pw, "h": ph,
        "boxes": [
            {"x": 68, "y": 358, "w": 110, "h": 114, "color": "#DC2626", "label": "第5/6颗 BED-Power：上(-黑) 下(+红) 接电源 24V"},
            {"x": 68, "y": 474, "w": 110, "h": 114, "color": "#E96A26", "label": "第7/8颗 BED-OUT (PF5)：接热床粗线，拧紧扣红盖"},
            {"x": 256, "y": 302, "w": 276, "h": 40, "color": "#1D4ED8", "label": "M1~M4-STOP (PF4~PF1)：只接左 SIG + 中 GND（禁+5V）"},
            {"x": 674, "y": 496, "w": 42, "h": 42, "color": "#B45309", "label": "TH0 (PB0)：Sprite Pro 热敏（断电包死根部屏蔽丝）"},
            {"x": 674, "y": 540, "w": 42, "h": 46, "color": "#0F766E", "label": "THB (PB1)：热床 100K NTC 插最底下这一格"},
            {"x": 240, "y": 494, "w": 108, "h": 122, "color": "#7E22CE", "label": "FAN0/1 (PF7/PF9) + VF0/1：双盒扇（跳线在最下行 VIN 24V）"},
            {"x": 1052, "y": 300, "w": 108, "h": 90, "color": "#DC2626", "label": "VUSB 跳线帽 + USB-C 口：接 24V 时必须全部拔除"},
        ],
    }

    parts_out = [dict(p, img=make_thumb_svg(p["svg_type"])) for p in PARTS]
    manual_data = {
        "pcb_views": {
            "pcb_endstops": {"uri": end_uri, "img_y": 140.0, "img_w": 752.0, "img_h": round(end_h, 1), "callouts": end_callouts, "footer_svg": end_footer},
            "pcb_bed": {"uri": bed_uri, "img_y": 130.0, "img_w": 752.0, "img_h": round(bed_h, 1), "callouts": bed_callouts, "footer_svg": bed_footer},
        },
        "pano_board": pano_board,
        "svg_steps": SVG_STEPS,
        "parts": parts_out,
        "steps": STEPS,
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
  <title>Fold Mix · 联测前最后组件测试乐高式小白教程</title>
  <style>{CSS_TEXT}{ARCHIVE_CSS}</style>
</head>
<body>
  <header class="topbar">
    <div class="brand">
      <div class="brand-dot" aria-hidden="true"></div>
      <div>
        <div class="brand-title">FOLD MIX · 联测前最后组件测试乐高式小白教程</div>
        <div class="brand-sub">4 册 · 10 步 · E5冷检 + 4路限位 + 180×180热床PID（kinematics: none 零运动安全包）</div>
      </div>
    </div>
    <nav class="nav-tabs" aria-label="主导航">
      <button class="tab-btn active" data-tab="asm">分步实测（乐高模式）</button>
      <button class="tab-btn" data-tab="bom">器材清单 &amp; 安全尺</button>
      <button class="tab-btn" data-tab="fold">M8P 全景图 &amp; 急救</button>
      <button class="tab-btn" data-tab="log">测试记录 &amp; 导出存档<span id="log-tab-badge" class="tab-badge">0/36</span></button>
    </nav>
    <div class="top-actions">
      <div class="progress-pill"><span id="prog-text">进度 0 / 10</span><div class="progress-track"><div class="progress-fill" id="prog-fill"></div></div></div>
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
      <div class="section-block"><h2 class="section-title">热床功率钳位 &amp; 安全门槛比例尺</h2><p class="section-sub">实测热床冷阻 4.0 Ω 在 24V 下达到 144 W，因此软件强制 max_power: 0.85 将峰值安全限制在 122.4 W（≤ 125 W 预算）。</p><div class="ruler-grid" id="ruler-grid"></div></div>
      <div class="section-block"><div class="bom-controls"><div><h2 class="section-title" style="margin-bottom:2px">本轮所需器材、线束与工具图鉴（点击可放大）</h2><p class="section-sub" style="margin:0">动手前先对照卡片把桌上工具与线束点齐，支持勾选“已备齐”。</p></div><div style="display:flex;gap:8px;flex-wrap:wrap"><input id="bom-search" class="search-input" type="search" placeholder="按名称 / 规格筛选..."/><button id="btn-clear-bom" type="button">清空备料勾选</button></div></div><div class="filter-pills" id="bom-filters" style="margin-bottom:14px"></div><div class="bom-grid" id="bom-grid"></div></div>
      <div class="section-block"><h2 class="section-title">Manta M8P V2.0 接口防错总表</h2><p class="section-sub">接线拿不准插哪格时直接查这张表：槽位、引脚顺序与防烧铁律一清二楚。</p><div style="overflow-x:auto"><table class="spec-table" id="quick-table"></table></div></div>
    </div>
  </section>
  <section id="view-fold" class="view-panel">
    <div class="bom-wrap">
      <div class="section-block"><h2 class="section-title">Manta M8P V2.0 本轮接线全景高亮图（点击可放大）</h2><p class="section-sub">所有本轮会触碰的端子与必拔红线全部用彩色框精确标出，接完对照查一遍再上电。</p><div class="pano-wrap" id="pano-audit-wrap" data-zoom-pano="audit"></div></div>
      <div class="section-block"><h2 class="section-title">小白术语翻译小词典（1 分钟看懂行话）</h2><div class="cards-2col" id="glossary-grid"></div></div>
      <div class="section-block"><h2 class="section-title">实测翻车 8 条急救指南</h2><div class="cards-2col" id="troubleshoot-grid"></div></div>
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
