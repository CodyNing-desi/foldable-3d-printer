#!/usr/bin/env python3
"""Build standalone offline LEGO-style HTML install guide for 22_V1 with base64 embedded 3D views."""
from __future__ import annotations

import base64
import html
import json
from pathlib import Path

DIR = Path(__file__).resolve().parent.parent
VIEWS_DIR = DIR / "audit" / "guide_views"
OUT_HTML = DIR / "FoldMix_22_V1_龙门后限位零间隙锁死_乐高式安装教程.html"

STEPS_DATA = [
    {
        "num": "00", "tag": "装前准备", "title": "零件清点、五金备料与 0.8 mm 修边自检", "img": "step_01_parts_id.png",
        "parts": [
            ("22A 后硬止挡", "×2 · 青绿", "高墙朝前 · 底带 T 槽防剪键"),
            ("22B 前顶紧锁块", "×2 · 亮橙", "顶置 45° M5 螺母槽 · 开放双颊"),
            ("22C 手拧旋钮帽", "×2 · 炭黑", "正面 Ø8.7 沉孔 · 背面 Ø4.5 扳手孔"),
            ("库存 M5 五金", "0 新购", "M5×10×10~14 · T螺母×10~14 · M5×25(20)×2 · 螺母×2"),
        ],
        "actions": [
            "按图核对 6 件打印件（左右完全通用，不区分 L/R）；确认高墙、防剪键与大/小孔朝向。",
            "P2S 0.8 mm 喷嘴件装前在桌面试穿：确认 M5 螺钉滑顺通过 Ø5.4 孔、22B 可顺滑跨过 2040 废段、M5 螺母可落入顶槽、M5×25 螺钉头可平压进 22C。",
            "若孔槽偏紧 ~0.1–0.2 mm，用小锉或倒角刀轻刮修顺再上机，避免硬压。",
        ],
        "warn": "实操提示：M5×10 与 M5×12 别混拧！若用 M5×12，螺钉头下必须垫 1 片 1 mm 平垫防顶穿 T 槽。",
    },
    {
        "num": "01", "tag": "桌面预装", "title": "桌面预装 22B + 22C + M5 顶丝（左右各 1 套）", "img": "step_02_preassemble_22bc.png",
        "parts": [
            ("22B 前锁块", "×2", "先置桌面平放稳"),
            ("标准 M5 六角螺母", "×2", "直接落入菱形顶槽"),
            ("M5×25(或M5×20)", "×2", "先压进 22C 正面 Ø8.7 沉孔"),
            ("22C 旋钮帽", "×2", "背面 Ø4.5 通孔朝外对人"),
        ],
        "actions": [
            "① 将 1 颗银色标准 M5 六角螺母垂直放入 22B 顶塔菱形螺母槽底部。",
            "② 把 M5×25（或 M5×20）圆柱头压入 22C 正面 Ø8.7 大沉孔压平（不晃不松）。",
            "③ 手指按住顶槽螺母防跳出，把 22C+螺钉从 22B 低颊板开放侧旋入螺母，直到螺杆尾端恰好与 22B 背面平齐。",
        ],
        "warn": "防掉技巧：千万不要先拧螺丝再试图侧塞螺母；先投螺母后拧顶丝 5 秒搞定。",
    },
    {
        "num": "02", "tag": "永久装死", "title": "拆旧 20B/20C，在后段永久锁死后止挡 22A", "img": "step_03_install_22a.png",
        "parts": [
            ("22A 后硬止挡", "×2 · 青绿", "高墙朝前 · 后缘距 21_V2 留 ~2 mm"),
            ("M5×10 + T 螺母", "×3/侧 必锁", "外侧 2 颗 + 顶部 1 颗（内侧选装）"),
            ("4 mm 内六角扳手", "×1", "分先外定位、再顶锁死两轮拧紧"),
        ],
        "actions": [
            "将左右龙门架沿导轨前推 6~10 cm 让出后段空间，拆掉旧版插拔件 20B_V3 / 20C_V3。",
            "跨过 MGNR9 导轨放上 22A（高墙朝前对 02_V3，底面防剪键嵌入 2040 顶槽）；若已装蓝色 21_V2，后缘与 21_V2 留 ~2 mm 缝（未装 21_V2 则对齐导轨尾端向后 18 mm）。",
            "锁死外侧 2 颗 + 顶部 1 颗 M5×10（+ T 螺母），内侧 1~2 孔按库存余量选装。22A 装死后日常永不拆。",
        ],
        "warn": "确认 T 螺母已横转 90° 卡紧型材内部，再最终扭矩锁紧顶部与外侧三颗螺丝。",
    },
    {
        "num": "03", "tag": "同步定位", "title": "双侧龙门同步推死贴紧 22A，放装并锁紧 22B", "img": "step_04_seat_gantry_and_22b.png",
        "parts": [
            ("预装 22B+22C", "×2 · 亮橙", "顶丝朝后对准 02_V3 前壁"),
            ("M5×10 + T 螺母", "×2/侧", "锁定 22B 外侧长孔"),
        ],
        "actions": [
            "双手分别扶住左、右立柱根部沿导轨向后平稳推到底，让左右两侧 02_V3 滑座后壁同时紧贴左/右 22A 高墙（严禁一侧悬空）。",
            "将预装好的 22B 跨放到 02_V3 前方的 2040 上（顶丝在后方、22C 旋钮朝前方），留出 ~3 mm 预压缝后用手扶稳。",
            "锁紧 22B 外侧两颗 M5×10 + T 螺母（确认 T 螺母横卡咬紧，此时顶丝先不要顶出压死滑座）。",
        ],
        "warn": "防偏斜底线：务必双手确认左、右 02_V3 都已贴死在 22A 上再锁 22B，这是决定 X 梁方正的唯一机械基准。",
    },
    {
        "num": "04", "tag": "零间隙锁死", "title": "拧紧 22C 顶丝实现零间隙锁死 + 装后 3 项自检", "img": "step_05_zero_play_lock.png",
        "parts": [
            ("已装就位 22B+22C", "双侧", "顶丝出头 ~3 mm 顶死 02_V3"),
            ("4 mm 内六角扳手", "×1", "穿过 22C Ø4.5 通孔加力 1/4 圈"),
        ],
        "actions": [
            "用手指顺时针拧紧 22C，直到感觉 M5 螺杆端面实实顶住 02_V3 前墙；随后用 4 mm 内六角穿入 22C 中心孔再温和顺时针加力 1/4 圈（双侧手感一致）。",
            "自检 ① 晃动测试：轻推拉左右立柱，应完全刚性无任何前后旷量或咔哒声。",
            "自检 ② 导轨间隙：肉眼确认 22C 底缘距 MGNR9 导轨顶保留 ~3.85 mm 净空不刮蹭；打印前建议复跑一次 G28 + FOLDMIX_MESH_START 9 点床网确认零漂移。",
        ],
        "warn": "切忌使用长加力杆死拧顶丝，温和 1/4 圈预紧即可消除全部间隙且不压伤滑座。",
    },
    {
        "num": "05", "tag": "折叠与回抽", "title": "日常折叠 90° 与前移 196 mm 收纳操作", "img": "step_06_fold_and_retract.png",
        "parts": [
            ("22A 后硬止挡", "留原地不拆", "90° 折倒上方净空 24.09 mm"),
            ("22B 前锁块", "仅松半圈", "前推到最前端（留 11 卡扣则提下）"),
        ],
        "actions": [
            "仅对 22B 操作：用 4 mm 内六角逆时针松开 22C 半圈卸力，再拧松 22B 外侧两颗 M5×10 半圈（22A 始终不动）。",
            "情况 A（无旧 11 卡扣）：直接把 22B 顺轨推到 2040 最前端 Y[-228,-201] 轻带紧一颗螺丝；情况 B（保留旧 11 卡扣）：把 22B 向上提下暂放一旁（拧带螺丝防丢 T 螺母）。",
            "将龙门向后折倒 90°（立柱底座自 22A 正上方 24.09 mm 安全越过），再整体向前滑移 196 mm 完成收纳；下次展开推回 22A 顶紧再锁 22B+22C 即可复位。",
        ],
        "warn": "每次重新展开打印，只要确认 02_V3 贴死 22A 再锁紧 22B/22C，即可恢复同一后限位基准。",
    },
]

FAQ_DATA = [
    ("22C 旋钮压不进 M5 螺钉头？", "0.8 mm 喷嘴印沉孔时内壁 Z 缝可能微凸，用美工刀刮平沉孔内侧 1 圈，放桌面垂直按下即可。"),
    ("22B 在 2040 型材上推不顺？", "0.30 mm/侧导槽如遇 PETG 拉丝毛刺，用扁锉或刀背轻刮两侧颊板内面即可单指顺滑。"),
    ("拧顶丝时整个 22B 跟着往前跑？", "说明外侧 2 颗 M5×10 的 T 螺母没在型材槽里横转卡住：松半圈晃一下确认咬紧后再顶紧 22C。"),
    ("锁完发现 X 龙门一前一后歪斜？", "松开两侧 22C（不必拆 22B），双手同步将左右 02_V3 死死后推贴住 22A 后，再对称拧紧两侧 22C。"),
]

CSS_TEXT = """
:root{--bg:#F5F4F0;--panel:#ECEAE4;--card:#FFF;--ink:#191919;--ink2:#555;--line:#D4D1C8;--accent:#E96A26;--warn-bg:#FEF3C7;--warn-line:#F59E0B;}
*{box-sizing:border-box}html,body{margin:0;background:var(--bg);color:var(--ink);font-family:"Bahnschrift","Microsoft YaHei UI",sans-serif;font-size:15px;line-height:1.55}
button{font-family:inherit;cursor:pointer;border:1px solid var(--ink);background:var(--card);color:var(--ink);border-radius:3px;padding:6px 12px;font-size:13px;font-weight:600}
button:hover:not(:disabled){background:var(--ink);color:#FFF}button:disabled{opacity:.35;cursor:not-allowed}
button.btn-accent{background:var(--accent);border-color:var(--accent);color:#FFF}
.topbar{position:sticky;top:0;z-index:30;background:var(--bg);border-bottom:2px solid var(--ink);padding:10px 18px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px}
.brand{display:flex;align-items:center;gap:10px}.brand-dot{width:10px;height:10px;border-radius:50%;background:var(--accent)}.brand-t{font-size:17px;font-weight:700}.brand-s{font-size:12px;color:var(--ink2)}
.top-r{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.prog{display:flex;align-items:center;gap:8px;background:var(--card);border:1px solid var(--line);padding:4px 10px;border-radius:3px;font-size:12px}
.track{width:76px;height:6px;background:var(--panel);overflow:hidden;border-radius:2px}.fill{height:100%;background:var(--accent);width:0%;transition:width .15s}
.layout{display:grid;grid-template-columns:270px 1fr;min-height:calc(100vh - 58px)}
.side{background:var(--panel);border-right:1px solid var(--line);padding:12px 10px;position:sticky;top:58px;height:calc(100vh - 58px);overflow-y:auto}
.nav-item{display:grid;grid-template-columns:28px 1fr 18px;gap:6px;align-items:center;padding:8px;border-radius:3px;cursor:pointer;border:1px solid transparent;font-size:13px;margin-bottom:4px}
.nav-item:hover{background:rgba(255,255,255,.7)}.nav-item.active{background:var(--card);border-color:var(--ink);font-weight:700}
.nav-num{font-family:Consolas,monospace;color:var(--accent);font-weight:700;font-size:12px}.nav-chk{width:15px;height:15px;accent-color:var(--accent)}
.main{padding:18px 22px 40px;max-width:1460px}
.spread{display:grid;grid-template-columns:minmax(330px,420px) 1fr;gap:18px;align-items:start}
.col-l{display:flex;flex-direction:column;gap:12px}
.card{background:var(--card);border:1px solid var(--line);border-radius:3px;padding:12px 14px}
.head-card{border-top:3px solid var(--ink)}.big-n{font-family:Consolas,monospace;font-size:26px;font-weight:700}.big-t{font-size:18px;font-weight:700;margin:4px 0 0}
.tray-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px}.tray{background:var(--bg);border:1px solid var(--line);padding:6px 8px;border-radius:3px}
.tray-top{display:flex;justify-content:space-between;font-size:12px;font-weight:700}.tray-qty{background:var(--ink);color:#FFF;padding:1px 5px;border-radius:2px;font-size:11px}.tray-sub{font-size:11.5px;color:var(--ink2);margin-top:2px}
.act-ol{margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:7px;font-size:13.5px}
.warn{background:var(--warn-bg);border:1px solid var(--warn-line);border-left:4px solid #B45309;padding:10px 12px;border-radius:3px;font-size:13px;color:#78350F}
.vis-card{background:var(--card);border:1px solid var(--line);border-radius:3px;overflow:hidden}
.vis-bar{padding:8px 12px;background:var(--bg);border-bottom:1px solid var(--line);display:flex;justify-content:space-between;font-size:12px;color:var(--ink2)}
.vis-img{width:100%;display:block;cursor:zoom-in}
.foot-nav{padding:10px 12px;background:var(--bg);border-top:1px solid var(--line);display:flex;justify-content:space-between;align-items:center}
.all-wrap{display:none;flex-direction:column;gap:22px}.all-wrap.active{display:flex}.spread.hidden{display:none}
.faq-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px;margin-top:18px}
.modal{position:fixed;inset:0;background:rgba(15,15,15,.85);display:none;align-items:center;justify-content:center;z-index:80;padding:20px;cursor:zoom-out}
.modal.open{display:flex}.modal img{max-width:96vw;max-height:94vh;border:2px solid #FFF;border-radius:3px}
@media(max-width:980px){.layout{grid-template-columns:1fr}.side{position:static;height:auto}.spread{grid-template-columns:1fr}}
@media print{.topbar,.side,.foot-nav,#btn-all{display:none!important}.layout{display:block}.all-wrap{display:flex!important}#single-view{display:none!important}}
"""


def load_b64(name: str) -> str:
    raw = (VIEWS_DIR / name).read_bytes()
    return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")


def main() -> None:
    payload = [{**s, "data_uri": load_b64(s["img"])} for s in STEPS_DATA]
    faq_html = "".join(
        f'<div class="card"><b>{html.escape(q)}</b><div style="margin-top:4px;font-size:13px;color:#444">{html.escape(a)}</div></div>'
        for q, a in FAQ_DATA
    )
    js_code = f"""
const STEPS={json.dumps(payload, ensure_ascii=False)};
const KEY='foldmix_22v1_guide_v1';
let idx=0, allMode=false, done=new Set(JSON.parse(localStorage.getItem(KEY)||'[]'));
const $=id=>document.getElementById(id);
function save(){{localStorage.setItem(KEY,JSON.stringify([...done]));const p=Math.round(done.size/STEPS.length*100);$('p-txt').textContent=`${{done.size}} / ${{STEPS.length}}`;$('p-fill').style.width=p+'%';}}
function cardHtml(s){{
  const trays=s.parts.map(([n,q,d])=>`<div class="tray"><div class="tray-top"><span>${{n}}</span><span class="tray-qty">${{q}}</span></div><div class="tray-sub">${{d}}</div></div>`).join('');
  const acts=s.actions.map(a=>`<li>${{a}}</li>`).join('');
  return `<div class="col-l"><div class="card head-card"><div style="font-size:12px;color:#666">${{s.tag}}</div><div class="big-n">Step ${{s.num}}</div><div class="big-t">${{s.title}}</div></div>`+
    `<div class="card"><b>本步所需件与五金</b><div class="tray-grid">${{trays}}</div></div>`+
    `<div class="card"><b>实操步骤</b><ol class="act-ol">${{acts}}</ol></div>`+
    `<div class="warn"><b>避坑提示：</b>${{s.warn}}</div></div>`+
    `<div class="vis-card"><div class="vis-bar"><span>Blender 4.5 场景 44 实寸图解 · 点击大图放大</span><span>物理打印装机待实测</span></div>`+
    `<img class="vis-img" src="${{s.data_uri}}" alt="${{s.title}}" onclick="zoomImg(this.src)"/>`+
    `<div class="foot-nav"><button onclick="go(idx-1)" ${{idx===0?'disabled':''}}>← 上一步</button><label style="font-size:13px;cursor:pointer"><input type="checkbox" ${{done.has(s.num)?'checked':''}} onchange="toggleDone('${{s.num}}',this.checked)"/> 本步已完成</label><button class="btn-accent" onclick="go(idx+1)" ${{idx===STEPS.length-1?'disabled':''}}>下一步 →</button></div></div>`;
}}
function renderNav(){{
  $('side-nav').innerHTML=STEPS.map((s,i)=>`<div class="nav-item ${{!allMode&&i===idx?'active':''}}" onclick="go(${{i}})"><span class="nav-num">${{s.num}}</span><span>${{s.tag}}｜${{s.title.slice(0,14)}}</span><input class="nav-chk" type="checkbox" ${{done.has(s.num)?'checked':''}} onclick="event.stopPropagation();toggleDone('${{s.num}}',this.checked)"/></div>`).join('');
}}
function render(){{renderNav();save();$('single-view').innerHTML=cardHtml(STEPS[idx]);$('all-view').innerHTML=STEPS.map(s=>`<div class="spread" style="border-bottom:2px solid #D4D1C8;padding-bottom:18px">${{cardHtml(s)}}</div>`).join('');}}
function go(i){{if(i<0||i>=STEPS.length)return;idx=i;allMode=false;$('single-view').classList.remove('hidden');$('all-view').classList.remove('active');$('btn-all').textContent='全部步骤总览 / 打印';render();window.scrollTo({{top:0,behavior:'smooth'}});}}
function toggleAll(){{allMode=!allMode;$('single-view').classList.toggle('hidden',allMode);$('all-view').classList.toggle('active',allMode);$('btn-all').textContent=allMode?'返回单步翻页':'全部步骤总览 / 打印';renderNav();}}
function toggleDone(num,v){{v?done.add(num):done.delete(num);render();}}
function zoomImg(src){{$('modal-img').src=src;$('modal').classList.add('open');}}
document.addEventListener('keydown',e=>{{if(e.key==='ArrowLeft')go(idx-1);else if(e.key==='ArrowRight')go(idx+1);else if(e.key==='Escape')$('modal').classList.remove('open');}});
render();
"""
    html_doc = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>FoldMix 22_V1｜龙门后限位零间隙锁死组件 乐高式安装教程</title><style>{CSS_TEXT}</style></head>
<body>
<header class="topbar">
  <div class="brand"><div class="brand-dot"></div><div><div class="brand-t">Fold Mix 22_V1 龙门后限位零间隙锁死组件｜乐高式安装教程</div><div class="brand-s">适用：R4.0改 / R4.1 可折叠的模块化 3D 打印机（物理装机待实测）</div></div></div>
  <div class="top-r"><div class="prog"><span>进度</span><div class="track"><div id="p-fill" class="fill"></div></div><b id="p-txt">0 / 6</b></div><button id="btn-all" onclick="toggleAll()">全部步骤总览 / 打印</button></div>
</header>
<div class="layout"><aside class="side" id="side-nav"></aside><main class="main"><div id="single-view" class="spread"></div><div id="all-view" class="all-wrap"></div><div class="faq-grid">{faq_html}</div></main></div>
<div id="modal" class="modal" onclick="this.classList.remove('open')"><img id="modal-img" alt="放大预览"/></div>
<script>{js_code}</script></body></html>"""
    OUT_HTML.write_text(html_doc, encoding="utf-8")
    content = OUT_HTML.read_text(encoding="utf-8")
    assert content.count("data:image/png;base64,") == 6
    assert str(DIR) not in content and str(Path.home()) not in content
    print(f"HTML_BUILD_PASS: {OUT_HTML.name} bytes={len(content.encode('utf-8'))}")


if __name__ == "__main__":
    main()
