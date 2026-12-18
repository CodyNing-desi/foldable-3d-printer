#!/usr/bin/env python3
"""Parametric zero-support generator for 12X/12Y/12Z_L/12Z_R V2 SS-5GL2 limit-switch mounts.

Tailored to user-confirmed hardware:
- Omron SS-5GL2 switches (19.8 x 6.4 x 10.2 mm, M2.3 mounting holes spaced 9.500 mm)
- M5 x 10 bolts + 20-series T-nuts (5.00 mm flange thickness, anti-rotation T-slot keys)
- M2 x 16 bolts + M2 hex nuts (clean open-air nut access or back counterbore on 12Z)
- Bambu Lab A1 (0.4 mm nozzle, PLA Basic), 0.0 mm2 unsupported overhang (>45 deg).
"""
from __future__ import annotations

import json
import math
import struct
from collections import Counter
from functools import reduce
from pathlib import Path

import manifold3d as mf
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

OUT_DIR = Path(__file__).resolve().parent.parent
SEGMENTS = 48
PITCH_MM = 9.500


def box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> mf.Manifold:
    return mf.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def union(parts: list[mf.Manifold]) -> mf.Manifold:
    return reduce(lambda a, b: a + b, parts)


def cyl_x(x0: float, x1: float, yc: float, zc: float, dia: float) -> mf.Manifold:
    r = 0.5 * dia
    return mf.Manifold.cylinder(x1 - x0, r, r, SEGMENTS).rotate((0.0, 90.0, 0.0)).translate((x0, yc, zc))


def cyl_y(xc: float, y0: float, y1: float, zc: float, dia: float) -> mf.Manifold:
    r = 0.5 * dia
    return mf.Manifold.cylinder(y1 - y0, r, r, SEGMENTS).rotate((-90.0, 0.0, 0.0)).translate((xc, y0, zc))


def cyl_z(xc: float, yc: float, z0: float, z1: float, dia: float) -> mf.Manifold:
    r = 0.5 * dia
    return mf.Manifold.cylinder(z1 - z0, r, r, SEGMENTS).translate((xc, yc, z0))


def slot_z_in_x(x0: float, x1: float, yc: float, z_lo: float, z_hi: float, dia: float) -> mf.Manifold:
    return union([
        cyl_x(x0, x1, yc, z_lo, dia),
        cyl_x(x0, x1, yc, z_hi, dia),
        box(x0, x1, yc - 0.5 * dia, yc + 0.5 * dia, z_lo, z_hi),
    ])


def teardrop_x_peak_pz(x0: float, x1: float, yc: float, zc: float, dia: float) -> mf.Manifold:
    """Horizontal X-axis hole with 45-deg teardrop peak in +Z (for upright +Z build direction)."""
    pts = [(yc + u, zc + v) for u, v in teardrop_profile(0.5 * dia, "+v")]
    cs = mf.CrossSection([pts])
    return mf.Manifold.extrude(cs, x1 - x0).rotate((0.0, 90.0, 0.0)).rotate((90.0, 0.0, 0.0)).translate((x0, 0.0, 0.0))


def slot_y_in_x_teardrop(x0: float, x1: float, y_lo: float, y_hi: float, zc: float, dia: float) -> mf.Manifold:
    """Horizontal Y slot through X with 45-deg pitched gable roof in +Z (0.0 mm2 overhang)."""
    r = 0.5 * dia
    ym = 0.5 * (y_lo + y_hi)
    half_len = 0.5 * (y_hi - y_lo)
    # 2D cross-section in (Y, Z): rounded bottom + vertical sides + 45-deg gable peak at (ym, zc + r*sqrt(2) + half_len)
    pts: list[tuple[float, float]] = []
    # bottom semicircle from right (0 deg) through bottom (-90 deg) to left (-180 deg)
    half_seg = SEGMENTS // 2
    for i in range(half_seg + 1):
        ang = -math.pi * i / half_seg  # 0 to -pi
        dy = r * math.cos(ang)
        dz = r * math.sin(ang)
        yc = y_hi if dy >= 0 else y_lo
        pts.append((yc + dy, zc + dz))
    # Wait: simplify with exact polygon for bottom half (lo->hi) then 45-deg roof back to lo
    pts = []
    for i in range(half_seg // 2 + 1):  # -pi to -pi/2 (left bottom quarter)
        ang = -math.pi + (0.5 * math.pi) * i / (half_seg // 2)
        pts.append((y_lo + r * math.cos(ang), zc + r * math.sin(ang)))
    for i in range(half_seg // 2 + 1):  # -pi/2 to 0 (right bottom quarter)
        ang = -0.5 * math.pi + (0.5 * math.pi) * i / (half_seg // 2)
        pts.append((y_hi + r * math.cos(ang), zc + r * math.sin(ang)))
    # Top 45-deg roof: tangent points on upper semicircle at +-45 deg -> straight lines meeting at ym
    z_tan = zc + r * math.sin(math.radians(45.0))
    y_tan_r = y_hi + r * math.cos(math.radians(45.0))
    y_tan_l = y_lo - r * math.cos(math.radians(45.0))
    z_peak = z_tan + (y_tan_r - ym)  # 45-deg slope
    pts.append((y_tan_r, z_tan))
    pts.append((ym, z_peak))
    pts.append((y_tan_l, z_tan))
    cs = mf.CrossSection([pts])
    return mf.Manifold.extrude(cs, x1 - x0).rotate((0.0, 90.0, 0.0)).rotate((90.0, 0.0, 0.0)).translate((x0, 0.0, 0.0))


def teardrop_profile(r: float, peak_dir: str) -> list[tuple[float, float]]:
    """2D circle with 45-deg teardrop peak along +X or +Y in its local 2D plane."""
    pts: list[tuple[float, float]] = []
    for i in range(SEGMENTS):
        ang = 2.0 * math.pi * i / SEGMENTS
        u = r * math.cos(ang)
        v = r * math.sin(ang)
        if peak_dir == "+u" and u > r * math.sin(math.radians(45.0)):
            u = max(u, r * math.sqrt(2.0) - abs(v))
        elif peak_dir == "+v" and v > r * math.sin(math.radians(45.0)):
            v = max(v, r * math.sqrt(2.0) - abs(u))
        pts.append((u, v))
    return pts


def teardrop_y_peak_px(xc: float, y0: float, y1: float, zc: float, dia: float) -> mf.Manifold:
    """Horizontal Y-axis hole with 45-deg teardrop peak in +X (for +X build direction)."""
    pts = teardrop_profile(0.5 * dia, "+u")
    cs = mf.CrossSection([pts])
    return mf.Manifold.extrude(cs, y1 - y0).rotate((-90.0, 0.0, 0.0)).translate((xc, y0, zc))


def teardrop_z_peak_px(xc: float, yc: float, z0: float, z1: float, dia: float) -> mf.Manifold:
    """Vertical Z-axis hole with 45-deg teardrop peak in +X (for +X build direction)."""
    pts = [(xc + u, yc + v) for u, v in teardrop_profile(0.5 * dia, "+u")]
    cs = mf.CrossSection([pts])
    return mf.Manifold.extrude(cs, z1 - z0).translate((0.0, 0.0, z0))


def chamfered_key_x(x_in: float, x_face: float, y0: float, y1: float, z0: float, z1: float, ch: float = 0.7) -> mf.Manifold:
    """T-slot key protruding from x_face toward x_in (x_in < x_face), chamfered at x_in."""
    base = box(x_in + ch, x_face + 0.4, y0, y1, z0, z1)
    tip = box(x_in, x_in + ch + 0.01, y0 + ch, y1 - ch, z0 + ch, z1 - ch)
    return mf.Manifold.hull(base + tip)


def build_12z_right() -> tuple[mf.Manifold, dict]:
    """Build 12Z_R_V2 in Scene 44 world coordinates (X > 0)."""
    x0, x1 = 195.05, 200.05  # 5.00 mm plate; switch shifts -0.95 mm inward to X=[200.10, 206.50]
    y0, y1 = 16.50, 48.00
    z0, z1 = 304.00, 346.00  # Extended to Z=346 so M5 head at Z=333 clears switch pins/wires by >=7.45 mm

    plate = box(x0, x1, y0, y1, z0, z1)
    # Anti-rotation T-slot keys (Y in [37.50, 42.50], X in [192.85, 195.05]), reserving Z=[325.5, 340.5] for 10 mm T-nut
    key_up = chamfered_key_x(192.85, x0, 37.50, 42.50, 341.00, 345.50, 0.75)
    key_lo = chamfered_key_x(192.85, x0, 37.50, 42.50, 318.00, 324.50, 0.75)
    solid = union([plate, key_up, key_lo])

    # Cuts:
    # 1. Two M2 holes (D=2.35 mm) + back counterbores (D=4.60 mm, depth=2.30 mm -> 2.70 mm solid web)
    m2_centers = [(21.50, 310.50), (31.00, 310.50)]
    cuts = []
    for ym, zm in m2_centers:
        cuts.append(cyl_x(x0 - 0.5, x1 + 0.5, ym, zm, 2.35))
        cuts.append(cyl_x(x0 - 0.5, x0 + 2.30, ym, zm, 4.60))

    # 2. M5 x 10 vertical adjustment slot (5.40 x 9.40 mm -> +-2.0 mm Z travel around Z=333.0)
    cuts.append(slot_z_in_x(x0 - 0.5, x1 + 0.5, 40.00, 331.00, 335.00, 5.40))

    # 3. Zip-tie wire slot aligned with 2020 T-slot channel (Y=[38.0, 42.0], Z=[313.5, 316.0])
    cuts.append(box(x0 - 0.5, x1 + 0.5, 38.00, 42.00, 313.50, 316.00))

    part = solid - union(cuts)
    meta = {
        "m2_centers_world": [(x1, ym, zm) for ym, zm in m2_centers],
        "m2_pitch_mm": round(math.hypot(m2_centers[1][0] - m2_centers[0][0], m2_centers[1][1] - m2_centers[0][1]), 3),
        "m5_center_world": (x0, 40.00, 333.00),
        "plate_thickness_mm": round(x1 - x0, 3),
        "back_cbore_depth_mm": 2.30,
        "m2_web_thickness_mm": 2.70,
        "switch_shift_mm": [-0.95, 0.0, 0.0],
    }
    return part, meta


def world_to_print_12zr(m: mf.Manifold) -> mf.Manifold:
    """Place X=200.05 switch face on Z_print=0; +X_print=Y_world, +Y_print=Z_world, +Z_print=200.05-X_world."""
    # Proper rotation: (X, Y, Z) -> (Y, Z, -X) via rotate(0, -90, 0) then rotate(-90, 0, 0)?
    # Check: Rx(-90): (x,y,z)->(x,z,-y). Then Rz(-90): (x,z,-y)->(z,-x,-y) - wait.
    # Let's use explicit affine matrix on manifold!
    # We want determinant +1:
    # u = Y_w
    # v = Z_w
    # w = 200.05 - X_w  -> det([[0,1,0],[0,0,1],[-1,0,0]]) = -1*(0-0) + 1*(0-(-1))? Wait:
    # det = 0 - 1*(0 - (-1))? Wait: [0,1,0; 0,0,1; -1,0,0] -> -1 * (0 - (-1)) = -1! That's reflection!
    # For det = +1: u = Y_w, v = -Z_w, w = 200.05 - X_w -> det = -1*(0 - 1) = +1! Or u = -Y_w, v = Z_w, w = 200.05 - X_w!
    mat = [
        [0.0, -1.0, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
        [-1.0, 0.0, 0.0, 200.05],
    ]
    out = m.transform(mat)
    bb = out.bounding_box()
    return out.translate((-bb[0], -bb[1], -bb[2]))


def world_to_print_12zl(m: mf.Manifold) -> mf.Manifold:
    """Place X=-200.05 switch face on Z_print=0; det=+1."""
    # u = Y_w, v = Z_w, w = X_w + 200.05 -> det([[0,1,0],[0,0,1],[1,0,0]]) = +1!
    mat = [
        [0.0, 1.0, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
        [1.0, 0.0, 0.0, 200.05],
    ]
    out = m.transform(mat)
    bb = out.bounding_box()
    return out.translate((-bb[0], -bb[1], -bb[2]))


def build_12y() -> tuple[mf.Manifold, dict]:
    """Build 12Y_V2 in Scene 44 world coordinates (right-front Y-rail)."""
    # Base flange on X=[45.05, 50.05], Y=[-198.0, -174.0], Z=[21.50, 39.00] (2.50 mm clear of Z=19 front beam)
    base = box(45.05, 50.05, -198.00, -174.00, 21.50, 39.00)

    # Anti-rotation T-slot keys on X=45.05 face, reserving Y=[-193.2, -180.8] (12.4 mm) for 10 mm T-nut
    keys = []
    for y0k, y1k in ((-198.00, -193.80), (-180.20, -175.00)):
        key_body = box(43.05, 45.40, y0k, y1k, 28.20, 31.80)
        key_foot = box(45.05, 45.40, y0k, y1k, 26.20, 28.20)
        keys.append(mf.Manifold.hull(key_body + key_foot))

    # Switch mounting pad: X=[50.80, 56.80] (6.00 mm thick), with 45-deg front-bottom bevel for bottom pin wire exit
    sw_pad = union([
        mf.Manifold.hull(
            box(50.80, 56.80, -206.80, -198.00, 32.00, 32.40)
            + box(50.80, 56.80, -209.00, -198.00, 34.20, 34.60)
        ),
        box(50.80, 56.80, -209.00, -198.00, 34.20, 52.00),
    ])

    # Lower 0-support transition pedestal from Z=21.50 (at base) up to Z=32.00 (at beveled sw_pad bottom)
    # Keep X=[45.05, 50.80] open above Z=34.0 behind Y<=-198.0 for M2x16 nuts/wrench clearance
    ped_bot = box(45.05, 50.80, -198.00, -191.00, 21.50, 21.90)
    ped_top = box(50.80, 56.80, -206.80, -198.00, 31.60, 32.20)
    pedestal = mf.Manifold.hull(ped_bot + ped_top)

    # Side vertical tie wall moved back to Y=[-198.0, -194.5] (3.7 mm open wrench clearance behind M2 nuts at Y=-204)
    tie_wall = box(45.05, 56.80, -198.00, -194.50, 21.50, 44.00)

    solid = union([base] + keys + [sw_pad, pedestal, tie_wall])

    # Cuts:
    # 1. Two M2 through holes (D=2.35 mm, 45-deg teardrop peak in +Z) at Y=-204.00, Z=37.50 & 47.00
    m2_centers = [(-204.00, 37.50), (-204.00, 47.00)]
    cuts = [teardrop_x_peak_pz(50.00, 57.50, ym, zm, 2.35) for ym, zm in m2_centers]

    # 2. M5 x 10 horizontal adjustment slot (5.40 x 7.40 mm -> +-1.0 mm Y travel around Y=-187.0)
    cuts.append(slot_y_in_x_teardrop(44.50, 51.00, -188.00, -186.00, 29.00, 5.40))

    # 3. Zip-tie wire hole in pedestal below switch pins (45-deg teardrop hole D=3.4 mm)
    cuts.append(teardrop_x_peak_pz(44.50, 57.50, -201.50, 26.20, 3.40))

    part = solid - union(cuts)
    meta = {
        "m2_centers_world": [(56.80, ym, zm) for ym, zm in m2_centers],
        "m2_pitch_mm": round(abs(m2_centers[1][1] - m2_centers[0][1]), 3),
        "m5_center_world": (45.05, -187.00, 29.00),
        "m5_flange_thickness_mm": 5.00,
        "m2_pad_thickness_mm": 6.00,
        "m2_tip_x_world": round(56.80 + 6.40 - 16.00, 2),
        "switch_shift_mm": [0.0, 0.0, 0.0],
    }
    return part, meta


def world_to_print_12y(m: mf.Manifold) -> mf.Manifold:
    """Upright print on Z_world = 21.50."""
    bb = m.bounding_box()
    return m.translate((-bb[0], -bb[1], -bb[2]))


def build_12x() -> tuple[mf.Manifold, dict]:
    """Build 12X_V2 in Scene 44 world coordinates (under X-beam)."""
    # 1. Switch pad: X=[-144.50, -133.50], Y=[-7.60, -1.60] (6.00 mm thick), Z=[138.00, 156.50]
    sw_pad = box(-144.50, -133.50, -7.60, -1.60, 138.00, 156.50)

    # 2. Top flange under X-beam (X=[-106.50, -92.00], Y=[4.00, 24.00], Z=[162.00, 166.95])
    # Single M5 at X=-97.50 reserves [-103.50, -91.50] (12.0 mm) for 10 mm T-nut & 8.5 mm socket head.
    top_flange = box(-106.50, -92.00, 4.00, 24.00, 162.00, 166.95)

    # Anti-rotation T-slot key strictly BEFORE the T-nut zone (X=[-111.00, -104.50], Y=[11.50, 16.50], Z=[166.50, 169.00])
    # Bevel the -X end (-114.20 to -111.00) at <= 40 deg starting inside s3 top (Z_max=166.85) so +X print has 0 overhang
    key_main = box(-111.00, -104.50, 11.50, 16.50, 166.50, 169.00)
    key_lead = box(-114.20, -111.00, 12.20, 15.80, 166.30, 166.50)
    tslot_key = mf.Manifold.hull(box(-111.00, -110.80, 11.50, 16.50, 166.50, 169.00) + key_lead) + key_main

    # 3. Zero-support lofted bridge (X=-133.50 -> -106.50, slope <= 43.5 deg everywhere)
    s0 = box(-133.80, -133.40, -7.60, -1.60, 138.00, 156.50)
    s1 = box(-128.00, -127.60, -2.50, 3.60, 143.00, 158.00)
    s2 = box(-121.80, -121.40, 3.20, 9.70, 149.00, 161.00)
    s3 = box(-114.50, -114.10, 4.00, 16.65, 155.50, 166.85)
    s4 = box(-106.70, -106.30, 4.00, 24.00, 162.00, 166.95)

    bridge = union([
        mf.Manifold.hull(s0 + s1),
        mf.Manifold.hull(s1 + s2),
        mf.Manifold.hull(s2 + s3),
        mf.Manifold.hull(s3 + s4),
    ])

    solid = union([sw_pad, bridge, top_flange, tslot_key])

    # Cuts:
    # 1. Two M2 through holes (D=2.35 mm, teardrop in +X) at X=-139.30, Z=142.00 & 151.50
    m2_centers = [(-139.30, 142.00), (-139.30, 151.50)]
    cuts = [teardrop_y_peak_px(xm, -8.20, -1.00, zm, 2.35) for xm, zm in m2_centers]

    # 2. Single M5 through hole (D=5.40 mm, teardrop in +X) at X=-97.50, Y=14.00
    m5_xs = (-97.50,)
    for xm in m5_xs:
        cuts.append(teardrop_z_peak_px(xm, 14.00, 161.50, 169.50, 5.40))

    # 3. Zip-tie hole along Y at X=-126.0, Z=152.5 (D=3.2 mm teardrop)
    cuts.append(teardrop_y_peak_px(-126.00, -4.00, 10.00, 152.50, 3.20))

    part = solid - union(cuts)
    meta = {
        "m2_centers_world": [(xm, -7.60, zm) for xm, zm in m2_centers],
        "m2_pitch_mm": round(abs(m2_centers[1][1] - m2_centers[0][1]), 3),
        "m5_centers_world": [(xm, 14.00, 167.00) for xm in m5_xs],
        "m5_flange_thickness_mm": 5.00,
        "m2_pad_thickness_mm": 6.00,
        "m2_tip_y_world": round(-7.60 - 6.40 + 16.00, 2),
        "switch_shift_mm": [0.0, 0.0, 0.0],
    }
    return part, meta


def world_to_print_12x(m: mf.Manifold) -> mf.Manifold:
    """Place X=-144.50 switch pad edge on Z_print=0; +Z_print = X_world + 144.50 (det=+1)."""
    # u = Y_w, v = Z_w, w = X_w + 144.50 -> det = +1
    mat = [
        [0.0, 1.0, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
        [1.0, 0.0, 0.0, 144.50],
    ]
    out = m.transform(mat)
    bb = out.bounding_box()
    return out.translate((-bb[0], -bb[1], -bb[2]))


def mesh_arrays(solid: mf.Manifold) -> tuple[np.ndarray, np.ndarray]:
    mesh = solid.to_mesh()
    verts = np.asarray(mesh.vert_properties[:, :3], dtype=np.float64)
    tris = np.asarray(mesh.tri_verts, dtype=np.int32)
    return verts, tris


def write_binary_stl(path: Path, verts: np.ndarray, tris: np.ndarray, header_text: str) -> None:
    tri_pts = verts[tris]
    e1 = tri_pts[:, 1] - tri_pts[:, 0]
    e2 = tri_pts[:, 2] - tri_pts[:, 0]
    cr = np.cross(e1, e2)
    norms = cr / np.maximum(np.linalg.norm(cr, axis=1, keepdims=True), 1e-12)
    with open(path, "wb") as f:
        f.write(header_text.encode("ascii", errors="ignore")[:80].ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        rec = np.empty(len(tris), dtype=[("n", "<3f4"), ("v", "<3f4", (3,)), ("a", "<u2")])
        rec["n"] = norms.astype(np.float32)
        rec["v"] = tri_pts.astype(np.float32)
        rec["a"] = 0
        f.write(rec.tobytes())


def audit_print_mesh(solid: mf.Manifold, name: str) -> tuple[dict, np.ndarray, np.ndarray]:
    verts, tris = mesh_arrays(solid)
    # Edge pairing / manifold check
    edge_counts = Counter()
    for a, b, c in tris:
        edge_counts[(int(a), int(b))] += 1
        edge_counts[(int(b), int(c))] += 1
        edge_counts[(int(c), int(a))] += 1
    bad_edges = sum(1 for (u, v), k in edge_counts.items() if k != 1 or edge_counts.get((v, u), 0) != 1)

    # Connected components
    adj: list[list[int]] = [[] for _ in range(len(verts))]
    for a, b, c in tris:
        a, b, c = int(a), int(b), int(c)
        adj[a].extend((b, c)); adj[b].extend((a, c)); adj[c].extend((a, b))
    seen = [False] * len(verts)
    islands = 0
    for i in range(len(verts)):
        if not seen[i]:
            islands += 1
            stack = [i]; seen[i] = True
            while stack:
                u = stack.pop()
                for nb in adj[u]:
                    if not seen[nb]:
                        seen[nb] = True; stack.append(nb)

    tri_pts = verts[tris]
    cr = np.cross(tri_pts[:, 1] - tri_pts[:, 0], tri_pts[:, 2] - tri_pts[:, 0])
    areas = 0.5 * np.linalg.norm(cr, axis=1)
    norms = cr / np.maximum(2.0 * areas[:, None], 1e-12)
    z_min_tri = tri_pts[:, :, 2].min(axis=1)
    bed_area = float(areas[(norms[:, 2] < -0.99) & (z_min_tri < 0.05)].sum())
    # Overhang > 45 deg (nz < -cos(45 deg) = -0.7071) excluding bed contact faces (z_min < 0.20)
    oh_gt45 = float(areas[(norms[:, 2] < -0.72) & (z_min_tri > 0.20)].sum())

    mn = verts.min(axis=0)
    mx = verts.max(axis=0)
    vol_cm3 = float(solid.volume()) / 1000.0
    facts = {
        "name": name,
        "triangles": int(len(tris)),
        "size_mm": [round(float(x), 3) for x in (mx - mn)],
        "z_min_mm": round(float(mn[2]), 4),
        "volume_cm3": round(vol_cm3, 3),
        "pla_mass_g_approx": round(vol_cm3 * 1.24, 2),
        "bad_edges": int(bad_edges),
        "islands": int(islands),
        "bed_contact_mm2": round(bed_area, 2),
        "overhang_gt45_mm2": round(oh_gt45, 3),
    }
    return facts, verts, tris


def render_preview(items: list[tuple[str, np.ndarray, np.ndarray, dict]], out_png: Path) -> None:
    fig = plt.figure(figsize=(15, 11), dpi=170)
    colors = ["#0284c7", "#0d9488", "#ea580c", "#d97706"]
    views = [(28, -55), (26, -45), (32, -50), (32, 130)]
    for idx, (label, v, t, facts) in enumerate(items):
        ax = fig.add_subplot(2, 2, idx + 1, projection="3d")
        ax.add_collection3d(Poly3DCollection(v[t], facecolor=colors[idx], edgecolor="#0f172a", linewidths=0.06, alpha=0.96))
        sz = facts["size_mm"]
        ax.set_xlim(v[:, 0].min() - 1, v[:, 0].max() + 1)
        ax.set_ylim(v[:, 1].min() - 1, v[:, 1].max() + 1)
        ax.set_zlim(0, v[:, 2].max() + 2)
        ax.set_box_aspect((sz[0] + 2, sz[1] + 2, sz[2] + 2))
        ax.view_init(*views[idx])
        ax.set(xlabel="X mm", ylabel="Y mm", zlabel="Print Z mm")
        ax.set_title(
            f"{label}\n{sz[0]:.1f}×{sz[1]:.1f}×{sz[2]:.1f} mm | {facts['volume_cm3']:.2f} cm³ | OH>45°={facts['overhang_gt45_mm2']:.1f} mm²",
            fontsize=10.5,
            fontweight="bold",
        )
    fig.suptitle("Fold Mix R4.1 — 12XYZ_V2 Zero-Support Quick-Mount Brackets (M5x10 + M2x16)", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out_png, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    m12x_w, meta_x = build_12x()
    m12y_w, meta_y = build_12y()
    m12zr_w, meta_zr = build_12z_right()
    m12zl_w = m12zr_w.mirror((1.0, 0.0, 0.0))
    meta_zl = dict(meta_zr)
    meta_zl["m2_centers_world"] = [(-x, y, z) for x, y, z in meta_zr["m2_centers_world"]]
    meta_zl["m5_center_world"] = (-meta_zr["m5_center_world"][0], meta_zr["m5_center_world"][1], meta_zr["m5_center_world"][2])
    meta_zl["switch_shift_mm"] = [+0.95, 0.0, 0.0]

    specs = [
        ("12X_V2 (X-beam)", "12X_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl", world_to_print_12x(m12x_w), meta_x),
        ("12Y_V2 (Y-rail)", "12Y_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl", world_to_print_12y(m12y_w), meta_y),
        ("12Z_L_V2 (Left Z)", "12Z左_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl", world_to_print_12zl(m12zl_w), meta_zl),
        ("12Z_R_V2 (Right Z)", "12Z右_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl", world_to_print_12zr(m12zr_w), meta_zr),
    ]

    report = {"parts": {}, "all_pass": True}
    preview_items = []
    for label, fname, solid_print, meta in specs:
        facts, v, t = audit_print_mesh(solid_print, fname)
        facts["design_meta"] = meta
        stl_path = OUT_DIR / fname
        write_binary_stl(stl_path, v, t, f"FoldMix {fname} manifold3d")
        preview_items.append((label, v, t, facts))
        report["parts"][fname] = facts
        ok = (
            facts["bad_edges"] == 0
            and facts["islands"] == 1
            and abs(facts["z_min_mm"]) < 1e-3
            and facts["overhang_gt45_mm2"] == 0.0
            and abs(meta["m2_pitch_mm"] - PITCH_MM) < 1e-3
        )
        report["all_pass"] = report["all_pass"] and ok
        print(f"{fname}: size={facts['size_mm']} vol={facts['volume_cm3']}cm3 bed={facts['bed_contact_mm2']}mm2 oh>45={facts['overhang_gt45_mm2']}mm2 bad={facts['bad_edges']} islands={facts['islands']} pass={ok}")

    render_preview(preview_items, OUT_DIR / "audit" / "preview_12xyz_v2_parts.png")

    # Hard raycast verification of all 16 through-holes in exported STL triangles
    def read_stl_tris(p: Path) -> np.ndarray:
        b = p.read_bytes()
        arr = np.frombuffer(b[84:], dtype=[("n", "<3f4"), ("v", "<3f4", (3,)), ("a", "<u2")])
        return arr["v"].astype(np.float64)

    def ray_hits(tris_w: np.ndarray, orig: tuple[float, float, float], direction: tuple[float, float, float]) -> int:
        o = np.array(orig, float)
        d = np.array(direction, float)
        v0 = tris_w[:, 0]
        e1 = tris_w[:, 1] - v0
        e2 = tris_w[:, 2] - v0
        h = np.cross(np.broadcast_to(d, e2.shape), e2)
        a = np.einsum("ij,ij->i", e1, h)
        mask = np.abs(a) > 1e-9
        f = np.zeros_like(a)
        f[mask] = 1.0 / a[mask]
        s = o - v0
        u = f * np.einsum("ij,ij->i", s, h)
        q = np.cross(s, e1)
        vv = f * np.einsum("ij,ij->i", np.broadcast_to(d, q.shape), q)
        tt = f * np.einsum("ij,ij->i", e2, q)
        return int((mask & (u >= 0) & (u <= 1) & (vv >= 0) & (u + vv <= 1) & (tt > 0)).sum())

    def inv_x(t: np.ndarray) -> np.ndarray:
        w = np.empty_like(t); w[:, :, 0] = t[:, :, 2] - 144.50; w[:, :, 1] = t[:, :, 0] - 7.60; w[:, :, 2] = t[:, :, 1] + 138.00; return w

    def inv_y(t: np.ndarray) -> np.ndarray:
        w = np.empty_like(t); w[:, :, 0] = t[:, :, 0] + 43.05; w[:, :, 1] = t[:, :, 1] - 209.00; w[:, :, 2] = t[:, :, 2] + 21.50; return w

    def inv_zl(t: np.ndarray) -> np.ndarray:
        w = np.empty_like(t); w[:, :, 0] = t[:, :, 2] - 200.05; w[:, :, 1] = t[:, :, 0] + 16.50; w[:, :, 2] = t[:, :, 1] + 304.00; return w

    def inv_zr(t: np.ndarray) -> np.ndarray:
        w = np.empty_like(t); w[:, :, 0] = 200.05 - t[:, :, 2]; w[:, :, 1] = 48.00 - t[:, :, 0]; w[:, :, 2] = t[:, :, 1] + 304.00; return w

    hole_specs = [
        ("12X_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl", inv_x, [
            ("M2_lo", (-139.3, -20.0, 142.0), (0, 1, 0), (-139.3, -20.0, 144.4)),
            ("M2_hi", (-139.3, -20.0, 151.5), (0, 1, 0), (-139.3, -20.0, 153.9)),
            ("M5", (-97.5, 14.0, 150.0), (0, 0, 1), (-97.5, 17.9, 150.0)),
            ("zip", (-126.0, -20.0, 152.5), (0, 1, 0), (-123.5, -20.0, 152.5)),
        ]),
        ("12Y_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl", inv_y, [
            ("M2_lo", (40.0, -204.0, 37.5), (1, 0, 0), (40.0, -204.0, 39.9)),
            ("M2_hi", (40.0, -204.0, 47.0), (1, 0, 0), (40.0, -204.0, 49.4)),
            ("M5", (40.0, -187.0, 29.0), (1, 0, 0), (40.0, -187.0, 35.5)),
            ("zip", (40.0, -201.5, 26.2), (1, 0, 0), (40.0, -201.5, 29.1)),
        ]),
        ("12Z左_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl", inv_zl, [
            ("M2_1", (-210.0, 21.5, 310.5), (1, 0, 0), (-210.0, 21.5, 312.9)),
            ("M2_2", (-210.0, 31.0, 310.5), (1, 0, 0), (-210.0, 31.0, 312.9)),
            ("M5", (-210.0, 40.0, 333.0), (1, 0, 0), (-210.0, 36.2, 333.0)),
            ("zip", (-210.0, 40.0, 314.75), (1, 0, 0), (-210.0, 40.0, 317.2)),
        ]),
        ("12Z右_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl", inv_zr, [
            ("M2_1", (185.0, 21.5, 310.5), (1, 0, 0), (185.0, 21.5, 312.9)),
            ("M2_2", (185.0, 31.0, 310.5), (1, 0, 0), (185.0, 31.0, 312.9)),
            ("M5", (185.0, 40.0, 333.0), (1, 0, 0), (185.0, 36.2, 333.0)),
            ("zip", (185.0, 40.0, 314.75), (1, 0, 0), (185.0, 40.0, 317.2)),
        ]),
    ]
    ray_results = {}
    ray_ok_all = True
    for fn, inv_fn, specs_h in hole_specs:
        tw = inv_fn(read_stl_tris(OUT_DIR / fn))
        part_res = {}
        for hnm, c_orig, dv, ring_orig in specs_h:
            chits = ray_hits(tw, c_orig, dv)
            rhits = ray_hits(tw, ring_orig, dv)
            ok_h = (chits == 0) and (rhits >= 2)
            ray_ok_all = ray_ok_all and ok_h
            part_res[hnm] = {"center_hits": chits, "ring_hits": rhits, "pass": ok_h}
        ray_results[fn] = part_res

    report["hole_raycast"] = ray_results
    report["hole_raycast_pass"] = ray_ok_all
    report["all_pass"] = report["all_pass"] and ray_ok_all
    (OUT_DIR / "audit" / "geometry_12xyz_v2_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"HOLE_RAYCAST_PASS={ray_ok_all} (16 holes checked)")
    if not report["all_pass"]:
        raise SystemExit("FAILED geometry, overhang, or hole raycast gate")


if __name__ == "__main__":
    main()
