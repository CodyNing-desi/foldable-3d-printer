#!/usr/bin/env python3
"""Generate 06S_V2.3 (steel-ruler calibrated 6-hole +24.85mm drop, lower shroud-screw L-cutout, 0-support) & 06C_V3 coupon."""
from __future__ import annotations

import hashlib
import json
import math
import struct
from functools import reduce
from pathlib import Path

import manifold3d as mf
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.patches import Polygon as MplPolygon
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT = Path(__file__).resolve().parent.parent
SRC_V21 = ROOT / "01_兜底方案与参考件" / "06S_V2.1_SpritePro_易装一体滑车_0支撑.stl"
OUT_STL = ROOT / "06S_V2.3_SpritePro_易装一体滑车_下移25mm_避让护罩螺丝_0支撑.stl"
OUT_COUPON = ROOT / "06C_V3_SpritePro_6孔与护罩避让复核薄片_5min.stl"
OUT_REPORT = ROOT / "03_审计报告与视图" / "audit_06s_v2_3_report.json"
OUT_PNG = ROOT / "03_审计报告与视图" / "audit_06s_v2_3_views.png"

SEGMENTS = 64
FLANGE_Z_BACK = 8.65
RIB_Z_TOP = 14.00
HOLE_D = 3.50
PLATE_HALF_W = 31.0

# Steel-ruler & 06C_V2 3D-parallax calibrated bare Sprite Pro coordinates
# (origin o_TL=(0,0), +x_sp right toward o_TR, +z_sp UP)
X_OTL = -8.50
Y_OTL = 56.00
NOZZLE_SP = (13.000, -57.800)
CENTER_HEX_SP = (4.800, -8.200)

SPRITE_HOLES_SP = [
    {"name": "o_TL", "x_sp": 0.000, "z_sp": 0.000, "depth": 4.0, "web": 4.80, "cbore_d": 6.30, "slot_x": 0.00, "slot_y": 0.00, "screw": "M3x8"},
    {"name": "o_TR", "x_sp": 12.000, "z_sp": 0.000, "depth": 4.0, "web": 4.80, "cbore_d": 6.40, "slot_x": 0.30, "slot_y": 0.20, "screw": "M3x8"},
    {"name": "o_BL", "x_sp": 0.000, "z_sp": -17.800, "depth": 18.0, "web": 5.00, "cbore_d": 6.40, "slot_x": 0.35, "slot_y": 0.30, "screw": "M3x16"},
    {"name": "o_BR", "x_sp": 13.800, "z_sp": -17.800, "depth": 20.0, "web": 5.00, "cbore_d": 6.40, "slot_x": 0.45, "slot_y": 0.30, "screw": "M3x16"},
    {"name": "o_motor_R", "x_sp": -7.900, "z_sp": -1.500, "depth": 3.5, "web": 5.20, "cbore_d": 6.20, "slot_x": 0.30, "slot_y": 0.25, "screw": "M3x8"},
    {"name": "o_motor_L", "x_sp": -26.900, "z_sp": -1.500, "depth": 3.5, "web": 5.20, "cbore_d": 6.50, "slot_x": 0.50, "slot_y": 0.25, "screw": "M3x8"},
]

# Two protruding Caution Hot shroud screws (from vertical steel ruler P5/P6)
SHROUD_SCREWS_SP = [
    {"name": "shroud_R", "x_sp": -7.900, "z_sp": -26.000, "r_head": 3.40},
    {"name": "shroud_L", "x_sp": -26.900, "z_sp": -26.000, "r_head": 3.40},
]

MGN12H_HOLES = [(-10.0, -8.0), (10.0, -8.0), (-10.0, 12.0), (10.0, 12.0)]
V_RIBS = [
    ("outer_L", -31.0, -28.0, 27.50, 80.50),
    ("inner_L", -15.8, -13.2, 18.50, 80.50),
    ("inner_R", 6.5, 10.5, 18.50, 67.50),
    ("outer_R", 26.0, 31.0, 27.50, 67.50),
]
H_RIBS = [
    ("upper_cross", -31.0, 31.0, 27.50, 31.50, RIB_Z_TOP),
    ("mid_cross", -31.0, 31.0, 45.00, 49.00, RIB_Z_TOP),
    ("motor_bottom_lip", -3.2, 31.0, 64.50, 67.50, 12.00),
    ("gray_bottom_lip", -31.0, -7.7, 78.30, 80.50, 12.00),
]


def lower_l_polygon(y_top: float) -> list[tuple[float, float]]:
    """CCW polygon in XY print-bed plane clearing lower-right motor shroud screws."""
    return [
        (-PLATE_HALF_W, y_top),
        (PLATE_HALF_W, y_top),
        (PLATE_HALF_W, 67.50),
        (-3.20, 67.50),
        (-3.20, 76.00),
        (-7.70, 80.50),
        (-PLATE_HALF_W, 80.50),
    ]


def box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> mf.Manifold:
    return mf.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def cyl(x: float, y: float, z0: float, z1: float, r: float) -> mf.Manifold:
    return mf.Manifold.cylinder(z1 - z0, r, r, SEGMENTS).translate((x, y, z0))


def xy_slot_solid(x: float, y: float, z0: float, z1: float, r: float, sx: float, sy: float) -> mf.Manifold:
    """Rounded stadium/rectangle slot along X and Y without creating internal seams."""
    if sx <= 1e-6 and sy <= 1e-6:
        return cyl(x, y, z0, z1, r)
    parts = [
        cyl(x + dx, y + dy, z0, z1, r)
        for dx in ((-sx, sx) if sx > 1e-6 else (0.0,))
        for dy in ((-sy, sy) if sy > 1e-6 else (0.0,))
    ]
    if sx > 1e-6:
        parts.append(box(x - sx, x + sx, y - (r + sy), y + (r + sy), z0, z1))
    if sy > 1e-6:
        parts.append(box(x - (r + sx), x + (r + sx), y - sy, y + sy, z0, z1))
    return reduce(lambda a, b: a + b, parts)


def read_stl(path: Path) -> mf.Manifold:
    data = path.read_bytes()
    count = struct.unpack_from("<I", data, 80)[0]
    dt = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("a", "<u2")])
    tris = np.frombuffer(data, dtype=dt, offset=84, count=count)["v"].copy()
    verts, inv = np.unique(tris.reshape(-1, 3), axis=0, return_inverse=True)
    return mf.Manifold(
        mf.Mesh(
            vert_properties=np.ascontiguousarray(verts, dtype=np.float32),
            tri_verts=np.ascontiguousarray(inv.reshape(-1, 3), dtype=np.uint32),
        )
    )


def write_stl(path: Path, solid: mf.Manifold, header: str) -> None:
    m = solid.to_mesh()
    verts = np.asarray(m.vert_properties[:, :3], dtype=np.float32)
    tris = np.asarray(m.tri_verts, dtype=np.uint32)
    tri_v = verts[tris]
    n = np.cross(tri_v[:, 1] - tri_v[:, 0], tri_v[:, 2] - tri_v[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20)
    dt = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec = np.zeros(len(tris), dtype=dt)
    rec["n"] = n
    rec["v"] = tri_v
    with path.open("wb") as f:
        f.write(header.encode("ascii", errors="ignore")[:80].ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        f.write(rec.tobytes())


def mesh_facts(solid: mf.Manifold) -> dict:
    m = solid.to_mesh()
    verts = np.asarray(m.vert_properties[:, :3])
    tris = np.asarray(m.tri_verts)
    edges = np.sort(np.vstack((tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]])), axis=1)
    _, counts = np.unique(edges, axis=0, return_counts=True)
    parent = np.arange(len(verts))

    def root(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = int(parent[i])
        return i

    for a, b in edges:
        parent[root(int(a))] = root(int(b))

    tri_v = verts[tris]
    cr = np.cross(tri_v[:, 1] - tri_v[:, 0], tri_v[:, 2] - tri_v[:, 0])
    areas = 0.5 * np.linalg.norm(cr, axis=1)
    nz = cr[:, 2] / np.maximum(2.0 * areas, 1e-12)
    zmin = tri_v[:, :, 2].min(axis=1)
    oh_all = (nz < -0.7075) & (zmin > 0.25)
    bb = np.array(solid.bounding_box())
    return {
        "status": str(solid.status()).split(".")[-1],
        "bbox_mm": [[round(float(x), 3) for x in bb[:3]], [round(float(x), 3) for x in bb[3:]]],
        "size_mm": [round(float(x), 3) for x in (bb[3:] - bb[:3])],
        "volume_mm3": round(float(solid.volume()), 2),
        "triangles": len(tris),
        "non_manifold_edges": int(np.sum(counts != 2)),
        "connected_components": len({root(i) for i in range(len(verts))}),
        "bed_min_z_mm": round(float(verts[:, 2].min()), 4),
        "overhang_gt45_area_mm2": round(float(areas[oh_all].sum()), 2),
    }


def sprite_hole_layout() -> list[dict]:
    return [dict(h, x=X_OTL - h["x_sp"], y=Y_OTL - h["z_sp"]) for h in SPRITE_HOLES_SP]


def shroud_screw_layout() -> list[dict]:
    return [dict(s, x=X_OTL - s["x_sp"], y=Y_OTL - s["z_sp"]) for s in SHROUD_SCREWS_SP]


def layout_audit(holes: list[dict], shroud_screws: list[dict]) -> dict:
    hole_pairs = []
    for i, a in enumerate(holes):
        for b in holes[i + 1 :]:
            dx = max(0.0, abs(a["x"] - b["x"]) - (a["slot_x"] + b["slot_x"]))
            dy = max(0.0, abs(a["y"] - b["y"]) - (a["slot_y"] + b["slot_y"]))
            eff = math.hypot(dx, dy)
            hole_pairs.append({
                "pair": f"{a['name']}__vs__{b['name']}",
                "effective_dist_mm": round(eff, 3),
                "cbore_wall_mm": round(eff - 0.5 * (a["cbore_d"] + b["cbore_d"]), 3),
                "thru_wall_mm": round(eff - HOLE_D, 3),
            })
    min_pair = min(hole_pairs, key=lambda p: p["cbore_wall_mm"])

    rib_boxes = [(n, x0, x1, y0, y1) for n, x0, x1, y0, y1 in V_RIBS] + [
        (n, x0, x1, y0, y1) for n, x0, x1, y0, y1, _ in H_RIBS
    ]
    rib_gaps = []
    for h in holes:
        r = 0.5 * h["cbore_d"]
        hx0, hx1 = h["x"] - h["slot_x"] - r, h["x"] + h["slot_x"] + r
        hy0, hy1 = h["y"] - h["slot_y"] - r, h["y"] + h["slot_y"] + r
        for rn, rx0, rx1, ry0, ry1 in rib_boxes:
            gx = max(0.0, max(hx0 - rx1, rx0 - hx1))
            gy = max(0.0, max(hy0 - ry1, ry0 - hy1))
            rib_gaps.append({"hole": h["name"], "rib": rn, "gap_mm": round(math.hypot(gx, gy), 3)})
    min_rib = min(rib_gaps, key=lambda g: g["gap_mm"])

    hx, hy = X_OTL - CENTER_HEX_SP[0], Y_OTL - CENTER_HEX_SP[1]
    dome_gaps = []
    for h in holes:
        dx = max(0.0, abs(hx - h["x"]) - h["slot_x"])
        dy = max(0.0, abs(hy - h["y"]) - h["slot_y"])
        d = math.hypot(dx, dy)
        dome_gaps.append({"hole": h["name"], "gap_mm": round(d - 4.2 - 0.5 * h["cbore_d"], 3)})
    min_dome = min(dome_gaps, key=lambda g: g["gap_mm"])
    min_mgn_gap = min(h["y"] - h["slot_y"] - 0.5 * h["cbore_d"] - 15.4 for h in holes)

    # Shroud screw clearance & o_BL L-cutout wall gates
    sr = next(s for s in shroud_screws if s["name"] == "shroud_R")
    sl = next(s for s in shroud_screws if s["name"] == "shroud_L")
    sr_bevel_gap = ((sr["x"] + sr["y"] - 72.80) / math.sqrt(2.0)) - sr["r_head"]
    sr_vert_gap = (sr["y"] - sr["r_head"]) - 67.50
    sl_vert_gap = (sl["y"] - sl["r_head"]) - 67.50

    obl = next(h for h in holes if h["name"] == "o_BL")
    obl_r = 0.5 * obl["cbore_d"]
    obl_wall_x = (-3.20) - (obl["x"] + obl["slot_x"] + obl_r)
    obl_wall_bevel = ((72.80 - (obl["x"] + obl["slot_x"] + obl["y"] + obl["slot_y"])) / math.sqrt(2.0)) - obl_r
    shroud_check = {
        "shroud_R_bevel_air_gap_mm": round(sr_bevel_gap, 3),
        "shroud_R_vert_air_gap_mm": round(sr_vert_gap, 3),
        "shroud_L_vert_air_gap_mm": round(sl_vert_gap, 3),
        "o_BL_cbore_wall_to_Xcut_mm": round(obl_wall_x, 3),
        "o_BL_cbore_wall_to_bevel_mm": round(obl_wall_bevel, 3),
    }

    ok = (
        min_pair["cbore_wall_mm"] >= 1.4
        and min_pair["thru_wall_mm"] >= 4.0
        and min_rib["gap_mm"] >= 0.9
        and min_dome["gap_mm"] >= 1.5
        and min_mgn_gap >= 35.0
        and sr_bevel_gap >= 2.50
        and sr_vert_gap >= 10.0
        and sl_vert_gap >= 10.0
        and obl_wall_x >= 1.50
        and obl_wall_bevel >= 1.50
    )
    return {
        "min_hole_pair": min_pair,
        "min_rib_gap": min_rib,
        "min_hex_dome_gap": min_dome,
        "min_cbore_to_mgn12h_mm": round(min_mgn_gap, 3),
        "shroud_screw_clearance": shroud_check,
        "pass": ok,
    }


def raycast_z_hits(solid: mf.Manifold, qx: float, qy: float) -> list[float]:
    m = solid.to_mesh()
    verts = np.asarray(m.vert_properties[:, :3])
    tris = np.asarray(m.tri_verts)
    tri_v = verts[tris]
    v0, v1, v2 = tri_v[:, 0, :], tri_v[:, 1, :], tri_v[:, 2, :]
    e0x, e0y = v1[:, 0] - v0[:, 0], v1[:, 1] - v0[:, 1]
    e1x, e1y = v2[:, 0] - v0[:, 0], v2[:, 1] - v0[:, 1]
    det = e0x * e1y - e0y * e1x
    mask = np.abs(det) > 1e-9
    dx, dy = qx - v0[mask, 0], qy - v0[mask, 1]
    u = (dx * e1y[mask] - dy * e1x[mask]) / det[mask]
    v = (e0x[mask] * dy - e0y[mask] * dx) / det[mask]
    hit = (u >= -1e-5) & (v >= -1e-5) & (u + v <= 1.0 + 1e-5)
    zs = v0[mask][hit, 2] + u[hit] * (v1[mask][hit, 2] - v0[mask][hit, 2]) + v[hit] * (v2[mask][hit, 2] - v0[mask][hit, 2])
    return sorted({round(float(z), 3) for z in zs})


def build_06s_v23(src_v21: mf.Manifold, holes: list[dict]) -> mf.Manifold:
    trim_lower = box(-50.0, 50.0, 28.50, 80.0, -1.0, 40.0)
    trim_old_ribs = box(-24.0, 13.5, 18.50, 28.60, FLANGE_Z_BACK + 0.01, 20.0)
    upper = src_v21 - (trim_lower + trim_old_ribs)

    lower_plate = mf.Manifold.extrude(mf.CrossSection([lower_l_polygon(27.50)]), FLANGE_Z_BACK)
    assert lower_plate.volume() > 0.0, "lower_plate inverted winding!"
    ribs = [box(x0, x1, y0, y1, FLANGE_Z_BACK - 0.05, RIB_Z_TOP) for _, x0, x1, y0, y1 in V_RIBS]
    ribs += [box(x0, x1, y0, y1, FLANGE_Z_BACK - 0.05, z1) for _, x0, x1, y0, y1, z1 in H_RIBS]

    hx, hy = X_OTL - CENTER_HEX_SP[0], Y_OTL - CENTER_HEX_SP[1]
    hex_dome = cyl(hx, hy, FLANGE_Z_BACK - 0.05, 10.80, 4.20)
    body = upper + reduce(lambda a, b: a + b, [lower_plate, hex_dome] + ribs)

    cuts = []
    for h in holes:
        cuts.append(xy_slot_solid(h["x"], h["y"], -0.1, RIB_Z_TOP + 0.5, 0.5 * HOLE_D, h["slot_x"], h["slot_y"]))
        cuts.append(xy_slot_solid(h["x"], h["y"], h["web"], RIB_Z_TOP + 0.5, 0.5 * h["cbore_d"], h["slot_x"], h["slot_y"]))
    # Self-supporting 45-deg roof above (◎) pocket: Z=0..3.80 cyl r=4.8 + Z=3.80..8.60 cone r=4.8->0
    cuts.append(cyl(hx, hy, -0.1, 3.80, 4.80))
    cuts.append(mf.Manifold.cylinder(4.80, 4.80, 0.0, SEGMENTS).translate((hx, hy, 3.80)))
    return body - reduce(lambda a, b: a + b, cuts)


def build_coupon_06c_v3(holes: list[dict]) -> mf.Manifold:
    """Build 5-mm thick, 0-support 6-hole + (◎) + shroud-screw L-cutout verification coupon."""
    y0, y1 = 49.00, 80.50
    plate = mf.Manifold.extrude(mf.CrossSection([lower_l_polygon(y0)]), 5.00)
    assert plate.volume() > 0.0, "coupon plate inverted winding!"
    arrow = mf.Manifold.extrude(mf.CrossSection([[(-4.0, y0 + 0.1), (0.0, y0 - 4.5), (4.0, y0 + 0.1)]]), 5.00)
    chamfer_tl = mf.Manifold.extrude(
        mf.CrossSection([[(-PLATE_HALF_W - 0.2, y0 - 0.2), (-PLATE_HALF_W + 5.0, y0 - 0.2), (-PLATE_HALF_W - 0.2, y0 + 5.0)]]),
        5.40,
    ).translate((0.0, 0.0, -0.2))

    cuts = [chamfer_tl]
    for h in holes:
        cuts.append(xy_slot_solid(h["x"], h["y"], -0.2, 5.2, 0.5 * HOLE_D, h["slot_x"], h["slot_y"]))
    hx, hy = X_OTL - CENTER_HEX_SP[0], Y_OTL - CENTER_HEX_SP[1]
    cuts.append(cyl(hx, hy, -0.2, 5.2, 4.80))
    solid = (plate + arrow) - reduce(lambda a, b: a + b, cuts)
    return solid.translate((0.0, -0.5 * (y0 + y1), 0.0))


def verify_raycasts(solid: mf.Manifold, holes: list[dict]) -> dict:
    mgn_hits = {}
    for mx, my in MGN12H_HOLES:
        zs = raycast_z_hits(solid, mx, my)
        assert zs == [3.6, 3.8], f"MGN12H ({mx},{my}) bridge changed: {zs}"
        mgn_hits[f"({mx},{my})"] = zs

    sprite_hits = {}
    for h in holes:
        thru = raycast_z_hits(solid, h["x"], h["y"])
        assert thru == [], f"Sprite hole {h['name']} blocked at center: {thru}"
        rim_x = h["x"] + h["slot_x"] + 0.5 * (0.5 * HOLE_D + 0.5 * h["cbore_d"])
        rim_zs = raycast_z_hits(solid, rim_x, h["y"])
        assert rim_zs and abs(rim_zs[0]) < 1e-4 and abs(rim_zs[1] - h["web"]) < 0.02, f"{h['name']} web mismatch: {rim_zs}"
        sprite_hits[h["name"]] = {"center_thru": thru, "cbore_rim_z": rim_zs}

    hx, hy = X_OTL - CENTER_HEX_SP[0], Y_OTL - CENTER_HEX_SP[1]
    hex_zs = raycast_z_hits(solid, hx, hy)
    assert len(hex_zs) == 2 and hex_zs[0] >= 8.55 and hex_zs[1] >= 10.75, f"(◎) roof/dome invalid: {hex_zs}"
    return {"mgn12h_bridges": mgn_hits, "sprite_holes": sprite_hits, "hex_center_roof": hex_zs}


def make_views(solid: mf.Manifold, coupon: mf.Manifold, holes: list[dict], shroud_screws: list[dict]) -> None:
    m1 = solid.to_mesh()
    v1, t1 = np.asarray(m1.vert_properties[:, :3]), np.asarray(m1.tri_verts)
    m2 = coupon.to_mesh()
    v2, t2 = np.asarray(m2.vert_properties[:, :3]), np.asarray(m2.tri_verts)

    fig = plt.figure(figsize=(16, 11), dpi=150, facecolor="#F8FAFC")
    for idx, tris, el, az, col, title in [
        (221, v1[t1], 28, -50, "#0EA5E9", "1. 06S_V2.3 Rear Isometric (+24.85mm Drop, L-Cutout, 0-Support)"),
        (222, v2[t2], 55, -75, "#10B981", "2. 06C_V3 5-min Coupon (6-Hole + Shroud L-Cutout)"),
    ]:
        ax = fig.add_subplot(idx, projection="3d")
        ax.add_collection3d(Poly3DCollection(tris, facecolors=col, edgecolors="#0F172A", linewidths=0.04, alpha=0.98))
        pts = tris.reshape(-1, 3)
        ctr = 0.5 * (pts.min(0) + pts.max(0))
        sp = (pts.max(0) - pts.min(0)).max() * 0.54
        ax.set_xlim(ctr[0] - sp, ctr[0] + sp)
        ax.set_ylim(ctr[1] - sp, ctr[1] + sp)
        ax.set_zlim(ctr[2] - sp, ctr[2] + sp)
        ax.view_init(el, az)
        ax.set_title(title, fontsize=10.5, fontweight="bold")

    ax3 = fig.add_subplot(223)
    d = v1[:, 2] - 0.5
    segs = []
    for tri in t1:
        pts = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            di, dj = d[tri[i]], d[tri[j]]
            if (di < 0 < dj) or (dj < 0 < di):
                pts.append(v1[tri[i]][:2] + (v1[tri[j]][:2] - v1[tri[i]][:2]) * (-di / (dj - di)))
        if len(pts) == 2:
            segs.append(np.array(pts))
    ax3.add_collection(LineCollection(segs, colors="#0284C7", linewidths=0.85))
    ax3.add_patch(MplPolygon(lower_l_polygon(27.50), closed=True, fill=False, ec="#0369A1", lw=1.0, ls="-"))
    for h in holes:
        ax3.add_patch(plt.Circle((h["x"], h["y"]), 0.5 * h["cbore_d"], fill=False, ec="#EA580C", ls="--", lw=0.9))
        ax3.plot(h["x"], h["y"], "+", c="#EA580C")
        ax3.text(h["x"], h["y"] - 4.2, h["name"], fontsize=7.5, ha="center", color="#9A3412")
    hx, hy = X_OTL - CENTER_HEX_SP[0], Y_OTL - CENTER_HEX_SP[1]
    ax3.add_patch(plt.Circle((hx, hy), 4.80, fill=False, ec="#7C3AED", ls=":", lw=1.1))
    ax3.text(hx, hy + 6.0, "(◎) Ø9.6", fontsize=7.5, ha="center", color="#5B21B6")
    for s in shroud_screws:
        ax3.add_patch(plt.Circle((s["x"], s["y"]), s["r_head"], fill=False, ec="#DC2626", ls="--", lw=1.2))
        ax3.plot(s["x"], s["y"], "x", c="#DC2626", ms=5)
        ax3.text(s["x"], s["y"] + 5.5, s["name"], fontsize=7.5, ha="center", color="#B91C1C")
    for _, rx0, rx1, ry0, ry1 in V_RIBS:
        ax3.add_patch(plt.Rectangle((rx0, ry0), rx1 - rx0, ry1 - ry0, fill=False, ec="#0F766E", ls=":", lw=0.9))
    for _, rx0, rx1, ry0, ry1, _ in H_RIBS:
        ax3.add_patch(plt.Rectangle((rx0, ry0), rx1 - rx0, ry1 - ry0, fill=False, ec="#0F766E", ls=":", lw=0.8))
    ax3.set_xlim(-35, 34)
    ax3.set_ylim(92, -39)
    ax3.set_aspect("equal")
    ax3.grid(alpha=0.25)
    ax3.set_title("3. Front Slice + Calibrated 6-Hole / (◎) / Shroud Screws (Red)", fontsize=10.5, fontweight="bold")
    ax3.set_xlabel("X (mm)")
    ax3.set_ylabel("Y_bed (mm, down +)")

    ax4 = fig.add_subplot(224)
    y_nozzle = Y_OTL - NOZZLE_SP[1]
    d_x = v1[:, 0] - (X_OTL - NOZZLE_SP[0])
    segs_yz = []
    for tri in t1:
        pts = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            di, dj = d_x[tri[i]], d_x[tri[j]]
            if (di < 0 < dj) or (dj < 0 < di):
                pts.append(v1[tri[i]][1:] + (v1[tri[j]][1:] - v1[tri[i]][1:]) * (-di / (dj - di)))
        if len(pts) == 2:
            segs_yz.append(np.array(pts))
    ax4.add_collection(LineCollection(segs_yz, colors="#0284C7", linewidths=1.0, label="06S_V2.3 section"))
    ax4.add_patch(plt.Rectangle((Y_OTL - 26.0, -54.0), 83.5, 54.0, fill=False, ec="#EA580C", lw=1.2, label="Sprite Pro (84x54x83.5)"))
    ax4.scatter([y_nozzle], [-21.5], c="red", s=45, zorder=5, label=f"Nozzle (Y={y_nozzle:.1f}, below06={y_nozzle-29:.1f})")
    ax4.axvline(y_nozzle, color="#15803D", ls="--", lw=1.0, label="Target PEI at Z_print=0 (+24.15mm reach)")
    ax4.set_xlim(-40, 122)
    ax4.set_ylim(-60, 35)
    ax4.set_aspect("equal")
    ax4.grid(alpha=0.25)
    ax4.legend(loc="lower left", fontsize=8)
    ax4.set_title(f"4. YZ Section at X={X_OTL - NOZZLE_SP[0]:.1f}mm (Nozzle Reach)", fontsize=10.5, fontweight="bold")
    ax4.set_xlabel("Y_bed (mm, down +)")
    ax4.set_ylabel("Z_bed (mm)")

    fig.tight_layout()
    fig.savefig(OUT_PNG, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    if not SRC_V21.is_file():
        raise FileNotFoundError(f"Missing base STL: {SRC_V21}")
    holes = sprite_hole_layout()
    shroud_screws = shroud_screw_layout()
    audit = layout_audit(holes, shroud_screws)
    assert audit["pass"], f"Layout gate failed: {audit}"

    src_v21 = read_stl(SRC_V21)
    solid_v23 = build_06s_v23(src_v21, holes)
    coupon = build_coupon_06c_v3(holes)

    f_v23 = mesh_facts(solid_v23)
    f_cpn = mesh_facts(coupon)
    for label, f in [("06S_V2.3", f_v23), ("06C_V3", f_cpn)]:
        assert f["status"] == "NoError", f"{label} status={f['status']}"
        assert f["non_manifold_edges"] == 0, f"{label} non_manifold={f['non_manifold_edges']}"
        assert f["connected_components"] == 1, f"{label} components={f['connected_components']}"
        assert abs(f["bed_min_z_mm"]) < 1e-4, f"{label} bed_min_z={f['bed_min_z_mm']}"
    assert f_cpn["overhang_gt45_area_mm2"] == 0.0, f"Coupon overhang={f_cpn['overhang_gt45_area_mm2']}"

    rays = verify_raycasts(solid_v23, holes)
    write_stl(OUT_STL, solid_v23, "Fold Mix 06S_V2.3 +25mm drop ruler-fixed shroud-cutout 0-support")
    write_stl(OUT_COUPON, coupon, "Fold Mix 06C_V3 5-min 6-hole + shroud-cutout coupon")
    make_views(solid_v23, coupon, holes, shroud_screws)

    y_nozzle = Y_OTL - NOZZLE_SP[1]
    report = {
        "source_ref": SRC_V21.name,
        "source_sha256": hashlib.sha256(SRC_V21.read_bytes()).hexdigest(),
        "nozzle_geometry": {
            "x_otl_mm": X_OTL,
            "y_otl_mm": Y_OTL,
            "nozzle_x_offset_mm": round(X_OTL - NOZZLE_SP[0], 3),
            "nozzle_y_bed_mm": round(y_nozzle, 3),
            "nozzle_below_06_bottom_mm": round(y_nozzle - 29.0, 3),
            "effective_drop_vs_ruler_photo_mm": round(y_nozzle - 89.65, 3),
        },
        "sprite_holes_06s_v23_xy": [{k: h[k] for k in ("name", "x", "y", "web", "cbore_d", "slot_x", "slot_y", "screw")} for h in holes],
        "center_hex_pocket": {"x": round(X_OTL - CENTER_HEX_SP[0], 3), "y": round(Y_OTL - CENTER_HEX_SP[1], 3), "dia_mm": 9.6, "cyl_depth_mm": 3.8, "cone_apex_z_mm": 8.6, "rear_dome_z_mm": 10.8},
        "shroud_screw_cutout": {
            "motor_side_y_max_mm": 67.50,
            "gray_leg_x_max_mm": -3.20,
            "bevel_segment_mm": [[-3.20, 76.00], [-7.70, 80.50]],
            "gray_leg_y_max_mm": 80.50,
            "shroud_screws_bed_xy": [{k: s[k] for k in ("name", "x", "y", "r_head")} for s in shroud_screws],
        },
        "layout_audit": audit,
        "raycast_audit": rays,
        "carriage_06s_v2_3": f_v23,
        "coupon_06c_v3": f_cpn,
    }
    OUT_REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("WROTE:", OUT_STL.name, OUT_COUPON.name, OUT_REPORT.name, OUT_PNG.name)
    print("06S_V2.3_FACTS:", f_v23)
    print("06C_V3_FACTS:", f_cpn)
    print("LAYOUT_AUDIT:", audit)


if __name__ == "__main__":
    main()
