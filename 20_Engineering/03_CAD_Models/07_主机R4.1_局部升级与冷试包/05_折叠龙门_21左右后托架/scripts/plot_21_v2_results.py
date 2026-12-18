#!/usr/bin/env python3
"""Generate preview_21_v2_simulation_states.png and preview_21_v2_detail_and_mechanics.png."""
import json
import struct
import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent.parent
SCRATCH = Path(tempfile.gettempdir()) / "foldmix_21v2_sim"
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def load_stl(path: Path) -> np.ndarray:
    data = path.read_bytes()
    n = struct.unpack_from("<I", data, 80)[0]
    return np.frombuffer(data, dtype=np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("a", "<u2")]), offset=84, count=n)["v"]


def inv_21_right(tris: np.ndarray) -> np.ndarray:
    w = np.empty_like(tris)
    w[:, :, 0] = 194.0 - tris[:, :, 2]
    w[:, :, 1] = 153.0 - tris[:, :, 0]
    w[:, :, 2] = tris[:, :, 1] + 59.5
    return w


def plot_mesh(ax, tris: np.ndarray, elev: float, azim: float, color: str, edge: str, title: str):
    poly = Poly3DCollection(tris, facecolors=color, edgecolors=edge, linewidths=0.25, alpha=0.95)
    ax.add_collection3d(poly)
    pts = tris.reshape(-1, 3)
    mn, mx = pts.min(axis=0), pts.max(axis=0)
    ctr = 0.5 * (mn + mx)
    span = max(mx - mn) * 0.58
    ax.set_xlim(ctr[0] - span, ctr[0] + span)
    ax.set_ylim(ctr[1] - span, ctr[1] + span)
    ax.set_zlim(ctr[2] - span, ctr[2] + span)
    ax.set_box_aspect([1, 1, 1])
    ax.view_init(elev=elev, azim=azim)
    ax.set_title(title, fontsize=11, fontweight="bold", pad=6)
    ax.tick_params(labelsize=7)


def make_states_board(rep: dict) -> None:
    panels = [
        (SCRATCH / "state1_upright.png", "1. 直立工作态 (θ=0°, dy=0)", "21_V2 退居 Y=120~186 | 平齐 |X|≤194 | 与 06S+Sprite Pro 全净空"),
        (SCRATCH / "state2_folded_dy0.png", "2. 后倒 90° 落座态 (dy=0)", f"CoG Y={rep['statics']['y0_cog_folded_mm']}mm · 单侧承重 {rep['statics']['peak_dy0_R21_each_N']} N · 阻尼防塌"),
        (SCRATCH / "state3_retracted_dy196.png", "3. 完全回抽收纳态 (dy=-196)", f"03 柱顶座实测净距 {rep['cap_clearance_at_dy196_mm']} mm · 带 06S+SpritePro 高 Z≤{rep['folded_envelope_with_06s_sprite_mm']['z'][1]} mm"),
    ]
    pw, ph, pad, hdr_h = 800, 525, 24, 96
    canvas = Image.new("RGB", (pad * 4 + pw * 3, hdr_h + ph + pad * 2), (248, 250, 252))
    draw = ImageDraw.Draw(canvas)
    try:
        f_title = ImageFont.truetype("msyhbd.ttc", 26)
        f_sub = ImageFont.truetype("msyh.ttc", 16)
        f_lbl = ImageFont.truetype("msyhbd.ttc", 18)
        f_cap = ImageFont.truetype("msyh.ttc", 14)
    except Exception:
        f_title = f_sub = f_lbl = f_cap = ImageFont.load_default()

    draw.rectangle([pad, 20, pad + 8, 72], fill=(234, 88, 12))
    draw.text((pad + 22, 18), "21_V2 折叠龙门后支撑托架 — R4.0改 场景 44 全行程 BVHTree + 06S 实模仿真", fill=(15, 23, 42), font=f_title)
    draw.text((pad + 22, 52), "真实导出 STL 逆变换装机 | 46 帧折叠 + 50 帧回抽除 Z=100.00 滑动承托面外 0 碰撞 | 静力学安全系数 3.6× (无筋保守) / >18× (带筋)", fill=(71, 85, 105), font=f_sub)

    for idx, (img_p, lbl, cap) in enumerate(panels):
        x0 = pad + idx * (pw + pad)
        y0 = hdr_h
        im = Image.open(img_p).convert("RGB").resize((pw, ph), Image.Resampling.LANCZOS)
        canvas.paste(im, (x0, y0 + 52))
        draw.rectangle([x0, y0, x0 + pw, y0 + 52], fill=(255, 255, 255), outline=(203, 213, 225))
        draw.text((x0 + 14, y0 + 6), lbl, fill=(15, 23, 42), font=f_lbl)
        draw.text((x0 + 14, y0 + 29), cap, fill=(3, 105, 161), font=f_cap)

    out = HERE / "audit" / "preview_21_v2_simulation_states.png"
    canvas.save(out, quality=95)
    print("SAVED", out.name)


def make_detail_and_mechanics(rep: dict) -> None:
    t_r = load_stl(HERE / "21_V2_折叠龙门后支撑托架_右_0支撑.stl")
    t_sh = load_stl(HERE / "21_V2_顶面调高滑垫_99_100_101三档套装_0支撑.stl")
    fig = plt.figure(figsize=(16, 9), dpi=130, facecolor="#F8FAFC")
    fig.suptitle("21_V2 结构细节、零支撑打印姿态（右件 + 三档滑垫）与全行程力学 / 间隙曲线", fontsize=14, fontweight="bold", y=0.97)

    ax1 = fig.add_subplot(2, 2, 1, projection="3d")
    plot_mesh(ax1, inv_21_right(t_r), 22, -48, "#F97316", "#7C2D12", "装机视角：4.6mm 法兰 + 2×45°筋 + T槽抗剪键 + M5 沉孔")

    ax2 = fig.add_subplot(2, 2, 2, projection="3d")
    t_sh_shift = t_sh.copy()
    t_sh_shift[:, :, 0] += 80.0
    comb = np.concatenate([t_r, t_sh_shift], axis=0)
    plot_mesh(ax2, comb, 26, -55, "#38BDF8", "#0C4A6E", "零支撑打印排盘：21_V2 侧躺 (23.3cm²) + 99/100/101 六只滑垫 (14.7cm²)")

    curve = rep["statics"]["curve"]
    dys = [c["dy"] for c in curve]
    r21s = [c["R21_each_N"] for c in curve]
    rhs = [c["Rhinge_tot_N"] for c in curve]
    ax3 = fig.add_subplot(2, 2, 3)
    ax3.plot(dys, r21s, "-o", markersize=3, color="#EA580C", lw=2.2, label="单只 21_V2 支反力 R_21 (N)")
    ax3.plot(dys, rhs, "--", color="#0284C7", lw=1.8, label="前铰链总支反力 R_hinge (N)")
    ax3.axhline(0, color="#64748B", lw=1, ls=":")
    ax3.axvline(-127.3, color="#94A3B8", lw=1, ls="--")
    ax3.annotate("dy=0 峰值 29.2N/只\n(折倒防塌关键工况)", xy=(0, 29.2), xytext=(-58, 25),
                 arrowprops=dict(arrowstyle="->", color="#EA580C"), fontsize=9, color="#9A3412")
    ax3.annotate("dy=-127.3mm\n重心过前铰链", xy=(-127.3, 0), xytext=(-140, 11),
                 arrowprops=dict(arrowstyle="->", color="#475569"), fontsize=8.5, color="#334155")
    ax3.set_title("回抽过程刚体支反力曲线（总质量 3.38 kg · CoG_0 = 182.3 mm）", fontsize=10.5, fontweight="bold")
    ax3.set_xlabel("回抽位移 dy (mm)"); ax3.set_ylabel("支反力 (N)"); ax3.invert_xaxis()
    ax3.grid(alpha=0.3); ax3.legend(fontsize=8.5)

    ax4 = fig.add_subplot(2, 2, 4)
    c_dys = [c["dy"] for c in rep["cap_clearance_curve"]]
    c_gaps = [c["min_3d_gap_mm"] for c in rep["cap_clearance_curve"]]
    ax4.plot(c_dys, c_gaps, "-s", markersize=3, color="#16A34A", lw=2.2, label="21_V2 + 100mm 滑垫 vs 03_柱顶座 3D 净距")
    ax4.axhline(0, color="#DC2626", lw=1.2, ls="--", label="碰撞红线 (0 mm)")
    ax4.annotate(f"dy=-196mm 最小净距 {rep['cap_clearance_at_dy196_mm']} mm\n(0 碰撞 PASS)",
                 xy=(-196, rep["cap_clearance_at_dy196_mm"]), xytext=(-178, rep["cap_clearance_at_dy196_mm"] + 46),
                 arrowprops=dict(arrowstyle="->", color="#16A34A"), fontsize=9, fontweight="bold", color="#166534")
    ax4.set_title("回抽全行程 03_柱顶座 三维避让净距（50 帧实测）", fontsize=10.5, fontweight="bold")
    ax4.set_xlabel("回抽位移 dy (mm)"); ax4.set_ylabel("3D 最小净距 (mm)"); ax4.invert_xaxis()
    ax4.grid(alpha=0.3); ax4.legend(fontsize=8.5)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    out = HERE / "audit" / "preview_21_v2_detail_and_mechanics.png"
    plt.savefig(out, dpi=130)
    plt.close(fig)
    print("SAVED", out.name)


def main() -> None:
    rep = json.loads((HERE / "audit" / "simulation_21_v2_report.json").read_text(encoding="utf-8"))
    make_states_board(rep)
    make_detail_and_mechanics(rep)


if __name__ == "__main__":
    main()
