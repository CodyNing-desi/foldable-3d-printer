#!/usr/bin/env python3
"""Fold Mix R4.0 -> Easy-Mount Monolithic Creality Sprite Pro X-Carriage (06S_V2)."""
import argparse
import hashlib
import json
import math
import struct
from functools import reduce
from pathlib import Path

import manifold3d as mf
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from matplotlib.collections import LineCollection
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT = Path(__file__).resolve().parent
_UPSTREAM_06 = ROOT.parent / "03_主机R4.0改_路线1与免烙铁V3/01_最终打印件_STL/06_X滑车一体快换背板.stl"
REF_PATH = _UPSTREAM_06 if _UPSTREAM_06.exists() else (ROOT / "ref/06_backplate.stl")
BASE_06S_PATH = ROOT / "06S_SpritePro_专用一体滑车_A1_55mm.stl"

SEGMENTS = 96
CLIP_Z = 7.2
REAR_Z = 15.85
TOWER_REAR_Z = 36.24
TOWER_HALF_W = 18.0
TOWER_Y_TOP = -36.40
TOWER_Y_BOT = -27.40
BELT_SLOT_Y = -35.30
BELT_TOOTH_TIP_Y = -36.00
BELT_SLOT_Z0 = 20.85
BELT_SLOT_Z1 = 27.45
BELT_CLAMP_HOLES = [(-7.0, 17.90), (7.0, 17.90), (-7.0, 30.40), (7.0, 30.40)]
BELT_HOLE_R = 1.80
NUT_SLOT_Y0 = -32.20
NUT_SLOT_Y1 = -29.40
NUT_SLOT_H = 5.85
NUT_SLOT_INNER_X = 3.75

PLATE_HALF_W = 29.0
SPRITE_HOLE_D = 3.50
MGN_CBORE_D = 6.80
MGN_CBORE_DEPTH = 3.60
MGN_BRIDGE_T = 0.20
MGN_THRU_D = 3.35
SLEEVE_R = 5.60
SLEEVE_H = 3.00
CHAMFER_H = 0.60
MIN_WALL_MM = 2.0
PETG_DENSITY = 1.27

# Measured 2026-12-14 on physical bare-head (back view: o_TL=(0,0), +X right, +Z up).
SPRITE_HOLES_SP = [
    {"name": "o_TL", "x_sp": 0.000, "z_sp": 0.000, "depth": 4.0, "web": 4.8, "cbore_d": 6.8, "slot_x": 0.0, "screw": "M3x8"},
    {"name": "o_TR", "x_sp": 12.500, "z_sp": 0.000, "depth": 4.0, "web": 4.8, "cbore_d": 6.8, "slot_x": 0.0, "screw": "M3x8"},
    {"name": "o_BL", "x_sp": -0.525, "z_sp": -18.434, "depth": 18.0, "web": 5.0, "cbore_d": 7.2, "slot_x": 0.4, "screw": "M3x16"},
    {"name": "o_BR", "x_sp": 13.936, "z_sp": -18.387, "depth": 20.0, "web": 5.0, "cbore_d": 7.2, "slot_x": 0.4, "screw": "M3x16"},
    {"name": "o_motor_R", "x_sp": -9.500, "z_sp": 2.500, "depth": 3.5, "web": 5.2, "cbore_d": 7.2, "slot_x": 0.4, "screw": "M3x8"},
    {"name": "o_motor_L", "x_sp": -30.000, "z_sp": 2.500, "depth": 3.5, "web": 5.2, "cbore_d": 7.2, "slot_x": 0.4, "screw": "M3x8"},
]
MGN12H_HOLES = [(-10.0, -8.0), (10.0, -8.0), (-10.0, 12.0), (10.0, 12.0)]
CENTER_HEX_SP = (6.25, -9.25)
NOZZLE_SP = (13.500, -58.500)
X_OTL = -9.0

# Wide-channel stepped ribs: (name, x0, x1, yz_profile)
RIB_SPECS = [
    ("upper_cross", -28.0, 28.0, [(19.0, REAR_Z - 0.5), (24.5, REAR_Z - 0.5), (24.5, REAR_Z + 5.0), (19.0, REAR_Z + 5.0)]),
    ("right_main", 9.0, 12.6, [(19.0, REAR_Z - 0.5), (58.0, REAR_Z - 0.5), (58.0, REAR_Z + 2.5), (36.0, REAR_Z + 5.0), (19.0, REAR_Z + 5.0)]),
    ("left_stepped", -16.4, -14.0, [(19.0, REAR_Z - 0.5), (56.0, REAR_Z - 0.5), (56.0, REAR_Z + 2.0), (30.0, REAR_Z + 2.0), (27.0, REAR_Z + 5.0), (19.0, REAR_Z + 5.0)]),
    ("right_edge", 26.5, 29.0, [(19.0, REAR_Z - 0.5), (44.0, REAR_Z - 0.5), (44.0, REAR_Z + 2.0), (19.0, REAR_Z + 4.0)]),
]


def box(x0, x1, y0, y1, z0, z1):
    return mf.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def cylinder(x, y, z0, z1, r0, r1=None):
    r1 = r0 if r1 is None else r1
    return mf.Manifold.cylinder(z1 - z0, r0, r1, SEGMENTS).translate((x, y, z0))


def yz_prism(x0, x1, yz_pts):
    """Extrude a CCW polygon in (Y, Z) along X in [x0, x1]."""
    return mf.CrossSection([yz_pts]).extrude(x1 - x0).rotate((90.0, 0.0, 90.0)).translate((x0, 0.0, 0.0))


def xz_prism(y0, y1, xz_pts):
    """Extrude a CCW polygon in (X, Z) along Y in [y0, y1]."""
    return mf.CrossSection([xz_pts]).extrude(y1 - y0).rotate((90.0, 0.0, 0.0)).translate((0.0, y1, 0.0))


def y_cylinder(x, y0, y1, z, r0, r1=None):
    """Cylinder aligned with +Y from y0 to y1 at (x, z)."""
    r1 = r0 if r1 is None else r1
    return mf.Manifold.cylinder(y1 - y0, r0, r1, SEGMENTS).rotate((-90.0, 0.0, 0.0)).translate((x, y0, z))


def teardrop_y_hole(cx, cz, y0, y1, r):
    """Horizontal Y-axis hole with +Z_06 45-deg self-supporting teardrop apex."""
    angles = np.linspace(0.75 * math.pi, 2.25 * math.pi, 64)
    pts = [(cx + r * math.cos(a), cz + r * math.sin(a)) for a in angles]
    pts.append((cx, cz + r * math.sqrt(2.0)))
    return xz_prism(y0, y1, pts)


def x_slot_solid(x, y, z0, z1, radius, half_slot):
    if half_slot <= 1e-6:
        return cylinder(x, y, z0, z1, radius)
    return (
        cylinder(x - half_slot, y, z0, z1, radius)
        + cylinder(x + half_slot, y, z0, z1, radius)
        + box(x - half_slot, x + half_slot, y - radius, y + radius, z0, z1)
    )


def x_slot_cone(x, y, z0, z1, r0, r1, half_slot):
    """Tapered x-slotted frustum for 45-deg counterbore entry chamfers."""
    if half_slot <= 1e-6:
        return cylinder(x, y, z0, z1, r0, r1)
    c1 = cylinder(x - half_slot, y, z0, z1, r0, r1)
    c2 = cylinder(x + half_slot, y, z0, z1, r0, r1)
    dz = z1 - z0
    mid = yz_prism(x - half_slot, x + half_slot, [(y - r0, z0), (y + r0, z0), (y + r1, z0 + dz), (y - r1, z0 + dz)])
    return c1 + c2 + mid


def union(parts):
    return reduce(lambda a, b: a + b, parts)


def read_stl(path):
    data = path.read_bytes()
    count = struct.unpack_from("<I", data, 80)[0]
    dtype = np.dtype([("normal", "<f4", (3,)), ("vertices", "<f4", (3, 3)), ("attr", "<u2")])
    tris = np.frombuffer(data, dtype=dtype, offset=84, count=count)["vertices"]
    verts, inv = np.unique(tris.reshape(-1, 3), axis=0, return_inverse=True)
    return mf.Manifold(mf.Mesh(vert_properties=verts.astype(np.float32), tri_verts=inv.reshape(-1, 3).astype(np.uint32)))


def mesh_arrays(solid):
    mesh = solid.to_mesh()
    return np.asarray(mesh.vert_properties[:, :3]), np.asarray(mesh.tri_verts)


def solid_to_trimesh(solid):
    verts, tris = mesh_arrays(solid)
    return trimesh.Trimesh(vertices=verts, faces=tris, process=False)


def write_stl(path, solid):
    verts, tris = mesh_arrays(solid)
    tri = verts[tris]
    normals = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-20)
    dtype = np.dtype([("normal", "<f4", (3,)), ("vertices", "<f4", (3, 3)), ("attr", "<u2")])
    rec = np.zeros(len(tris), dtype=dtype)
    rec["normal"] = normals
    rec["vertices"] = tri
    with path.open("wb") as f:
        f.write(b"Fold Mix Sprite Pro 06S_V2 Easy-Mount - manifold3d".ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        f.write(rec.tobytes())


def mesh_facts(solid):
    verts, tris = mesh_arrays(solid)
    edges = np.sort(np.vstack((tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]])), axis=1)
    _, counts = np.unique(edges, axis=0, return_counts=True)
    parent = np.arange(len(verts))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b in edges:
        parent[root(a)] = root(b)
    bbox = np.array(solid.bounding_box())
    vol = float(solid.volume())
    return {
        "status": str(solid.status()).split(".")[-1],
        "bbox_mm": bbox.tolist(),
        "size_mm": (bbox[3:] - bbox[:3]).tolist(),
        "volume_mm3": vol,
        "petg_100_percent_g": vol / 1000 * PETG_DENSITY,
        "petg_35_percent_est_g": vol / 1000 * PETG_DENSITY * 0.35,
        "triangles": len(tris),
        "non_manifold_edges": int(np.sum(counts != 2)),
        "connected_components": len({root(i) for i in range(len(verts))}),
        "bed_min_z_mm": float(verts[:, 2].min()),
    }


def sprite_hole_layout(y_otl):
    return [dict(h, x=X_OTL - h["x_sp"], y=y_otl - h["z_sp"]) for h in SPRITE_HOLES_SP]


def hole_wall_audit(y_otl):
    holes = sprite_hole_layout(y_otl)
    pairs = []
    for i, a in enumerate(holes):
        for b in holes[i + 1:]:
            dx = max(0.0, abs(a["x"] - b["x"]) - (a["slot_x"] + b["slot_x"]))
            dy = abs(a["y"] - b["y"])
            d = math.hypot(dx, dy)
            pairs.append({
                "pair": f"{a['name']}__vs__{b['name']}",
                "effective_dist_mm": d,
                "counterbore_wall_mm": d - 0.5 * (a["cbore_d"] + b["cbore_d"]),
                "through_hole_wall_mm": d - SPRITE_HOLE_D,
            })
    minimum = min(pairs, key=lambda p: p["counterbore_wall_mm"])
    rib_gaps = []
    for name, x0, x1, pts in RIB_SPECS:
        y_min_rib = min(p[0] for p in pts)
        y_max_rib = max(p[0] for p in pts)
        for h in holes:
            dx = max(0.0, x0 - (h["x"] + h["slot_x"] + h["cbore_d"] / 2), (h["x"] - h["slot_x"] - h["cbore_d"] / 2) - x1)
            dy = max(0.0, y_min_rib - (h["y"] + h["cbore_d"] / 2), (h["y"] - h["cbore_d"] / 2) - y_max_rib)
            rib_gaps.append({"rib": name, "hole": h["name"], "gap_mm": math.hypot(dx, dy)})
    min_rib_gap_entry = min(rib_gaps, key=lambda g: g["gap_mm"])
    min_mgn_gap = min(h["y"] - h["cbore_d"] / 2 - 15.5 for h in holes)
    return {
        "minimum_hole_pair": minimum,
        "min_rib_to_cbore_gap_mm": min_rib_gap_entry["gap_mm"],
        "min_rib_to_cbore_detail": min_rib_gap_entry,
        "min_cbore_to_mgn12h_gap_mm": min_mgn_gap,
        "pass": (
            minimum["counterbore_wall_mm"] >= MIN_WALL_MM
            and min_rib_gap_entry["gap_mm"] >= 1.4
            and min_mgn_gap >= 10.0
        ),
    }


def embossed_text_solids(z0, z1):
    """Build crisp 0.6 mm raised tactile screw-length & version marks on flat rear zones."""
    t = 0.80

    def seg(x0, y0, x1, y1):
        return box(x0, x1, y0, y1, z0, z1)

    def digit_8(cx, cy, w=3.2, h=4.6):
        hw, hh = w / 2, h / 2
        return [
            seg(cx - hw, cy - hh, cx + hw, cy - hh + t),
            seg(cx - hw, cy - t / 2, cx + hw, cy + t / 2),
            seg(cx - hw, cy + hh - t, cx + hw, cy + hh),
            seg(cx - hw, cy - hh, cx - hw + t, cy + hh),
            seg(cx + hw - t, cy - hh, cx + hw, cy + hh),
        ]

    def digit_1(cx, cy, h=4.6):
        return [seg(cx - t / 2, cy - h / 2, cx + t / 2, cy + h / 2)]

    def digit_6(cx, cy, w=3.2, h=4.6):
        hw, hh = w / 2, h / 2
        return [
            seg(cx - hw, cy - hh, cx + hw, cy - hh + t),
            seg(cx - hw, cy - t / 2, cx + hw, cy + t / 2),
            seg(cx - hw, cy + hh - t, cx + hw, cy + hh),
            seg(cx - hw, cy - hh, cx - hw + t, cy + hh),
            seg(cx + hw - t, cy - t / 2, cx + hw, cy + hh),
        ]

    def letter_v(cx, cy, w=3.4, h=4.2):
        hw, hh = w / 2, h / 2
        return [
            seg(cx - hw, cy - hh, cx - hw + t, cy + hh - t * 0.5),
            seg(cx + hw - t, cy - hh, cx + hw, cy + hh - t * 0.5),
            seg(cx - hw + t * 0.5, cy + hh - t, cx + hw - t * 0.5, cy + hh),
        ]

    def digit_2(cx, cy, w=3.2, h=4.2):
        hw, hh = w / 2, h / 2
        return [
            seg(cx - hw, cy - hh, cx + hw, cy - hh + t),
            seg(cx + hw - t, cy - hh, cx + hw, cy + t / 2),
            seg(cx - hw, cy - t / 2, cx + hw, cy + t / 2),
            seg(cx - hw, cy - t / 2, cx - hw + t, cy + hh),
            seg(cx - hw, cy + hh - t, cx + hw, cy + hh),
        ]

    parts = []
    parts.extend(digit_8(0.5, 41.4))
    parts.extend(digit_1(0.0, 53.2))
    parts.extend(digit_6(3.5, 53.2))
    parts.extend(letter_v(16.8, 41.6))
    parts.extend(digit_2(21.2, 41.6))
    return parts


def build_monolithic_v2(ref, y_otl):
    # 1. Keep MGN12H main plate + X=-32.8 endstop tab; surgically remove old thin belt tower & upper ears
    rear_06_clean = (
        (ref ^ box(-60.0, 60.0, -19.0, 60.0, CLIP_Z, 16.6))
        - box(-60.0, 60.0, -60.0, -14.0, REAR_Z, 50.0)
    )

    # 2. Sloped shoulder plate (Z in [CLIP_Z, REAR_Z]) connecting raised belt platform to 62 mm body
    shoulder_xy = [
        (-TOWER_HALF_W, TOWER_Y_TOP),
        (TOWER_HALF_W, TOWER_Y_TOP),
        (TOWER_HALF_W, TOWER_Y_BOT),
        (31.0, -19.0),
        (31.0, -18.5),
        (-31.0, -18.5),
        (-31.0, -19.0),
        (-TOWER_HALF_W, TOWER_Y_BOT),
    ]
    shoulder_plate = mf.CrossSection([shoulder_xy]).extrude(REAR_Z - CLIP_Z).translate((0.0, 0.0, CLIP_Z))

    # 3. Raised (+13.10 mm) & thickened (9.00 mm) belt clamp platform + 45-deg root fillet
    belt_tower = box(-TOWER_HALF_W, TOWER_HALF_W, TOWER_Y_TOP, TOWER_Y_BOT, CLIP_Z, TOWER_REAR_Z)
    tower_fillet = yz_prism(-TOWER_HALF_W, TOWER_HALF_W, [(TOWER_Y_BOT - 0.05, 15.80), (-25.90, 15.80), (TOWER_Y_BOT - 0.05, 17.35)])

    # 4. GT2 2.0 mm pitch engagement teeth inside the belt slot (13 teeth, X in [-12, +12])
    gt2_teeth = [
        box(xc - 0.475, xc + 0.475, BELT_TOOTH_TIP_Y, BELT_SLOT_Y + 0.05, BELT_SLOT_Z0, BELT_SLOT_Z1)
        for xc in range(-12, 13, 2)
    ]

    # 5. Plug old MGN12H 4.80 mm counterbores + lower redundant (17, 24) holes
    mgn_plugs = [cylinder(mx, my, CLIP_Z, REAR_Z, 3.55) for mx, my in MGN12H_HOLES]
    lower_06_plugs = [cylinder(x, 24.0, CLIP_Z, REAR_Z, 2.0) for x in (-17.0, 17.0)]

    # 6. Zero-support 45-deg wedge ramp under left X=-32.8 endstop tab
    endstop_ramp = xz_prism(19.0, 25.5, [(-31.0, 9.0), (-31.0, 10.85), (-32.8, 10.85), (-32.8, 10.80)])

    # 7. Lower Sprite Pro flange, wide-channel stepped ribs, arched zip-tie bridge, tactile sleeves & marks
    y_bottom = y_otl + 26.5
    lower_flange = box(-PLATE_HALF_W, PLATE_HALF_W, 28.0, y_bottom, CLIP_Z, REAR_Z)
    ribs = [yz_prism(x0, x1, pts) for _, x0, x1, pts in RIB_SPECS]
    tie_arch = yz_prism(
        19.5, 25.5,
        [
            (46.0, REAR_Z - 0.5), (49.0, REAR_Z - 0.5), (49.0, REAR_Z + 1.6),
            (51.0, REAR_Z + 3.6), (52.0, REAR_Z + 3.6), (54.0, REAR_Z + 1.6),
            (54.0, REAR_Z - 0.5), (57.0, REAR_Z - 0.5), (57.0, REAR_Z + 5.8), (46.0, REAR_Z + 5.8),
        ],
    )
    holes = sprite_hole_layout(y_otl)
    sleeve_clip = box(-PLATE_HALF_W, PLATE_HALF_W, 45.0, y_bottom, REAR_Z - 0.5, REAR_Z + SLEEVE_H)
    sleeves = [
        x_slot_solid(h["x"], h["y"], REAR_Z - 0.5, REAR_Z + SLEEVE_H, SLEEVE_R, h["slot_x"]) ^ sleeve_clip
        for h in holes if h["name"] in ("o_BL", "o_BR")
    ]
    labels = embossed_text_solids(REAR_Z - 0.2, REAR_Z + 0.6)

    # Cut recessed GT2 belt slot before adding GT2 teeth so teeth remain crisp inside slot
    belt_slot_cut = yz_prism(
        -TOWER_HALF_W - 0.1, TOWER_HALF_W + 0.1,
        [
            (TOWER_Y_TOP - 0.1, BELT_SLOT_Z0),
            (BELT_SLOT_Y, BELT_SLOT_Z0),
            (BELT_SLOT_Y, BELT_SLOT_Z1),
            (TOWER_Y_TOP - 0.1, BELT_SLOT_Z1 + (BELT_SLOT_Y - (TOWER_Y_TOP - 0.1))),
        ],
    )
    tower_with_slot = (belt_tower - belt_slot_cut) + union(gt2_teeth)

    body = union(
        [rear_06_clean, shoulder_plate, tower_with_slot, tower_fillet]
        + mgn_plugs + lower_06_plugs
        + [endstop_ramp, lower_flange] + ribs + [tie_arch] + sleeves + labels
    )

    cutters = []
    # A. Side-inserted anti-spin M3 hex nut slots + horizontal teardrop holes + top entry chamfers
    for bx, bz in BELT_CLAMP_HOLES:
        x0_nut = -TOWER_HALF_W - 0.2 if bx < 0 else NUT_SLOT_INNER_X
        x1_nut = -NUT_SLOT_INNER_X if bx < 0 else TOWER_HALF_W + 0.2
        cutters.append(box(x0_nut, x1_nut, NUT_SLOT_Y0, NUT_SLOT_Y1, bz - NUT_SLOT_H / 2, bz + NUT_SLOT_H / 2))
        cutters.append(teardrop_y_hole(bx, bz, TOWER_Y_TOP - 0.1, TOWER_Y_BOT + 0.1, BELT_HOLE_R))
        cutters.append(y_cylinder(bx, TOWER_Y_TOP - 0.05, TOWER_Y_TOP + 0.50, bz, BELT_HOLE_R + 0.55, BELT_HOLE_R))

    # B. 06_V2 shallow MGN12H counterbores (3.60 mm) + 0.20 mm sacrificial bridge + Ø3.35 through-holes
    for mx, my in MGN12H_HOLES:
        cutters.append(cylinder(mx, my, CLIP_Z - 0.1, CLIP_Z + MGN_CBORE_DEPTH, MGN_CBORE_D / 2))
        cutters.append(cylinder(mx, my, CLIP_Z + MGN_CBORE_DEPTH + MGN_BRIDGE_T, REAR_Z + 0.1, MGN_THRU_D / 2))

    # C. Sprite Pro 6 holes with anti-pierce webs & 45-deg rear entry chamfers
    for h in holes:
        top_z = REAR_Z + (SLEEVE_H if h["name"] in ("o_BL", "o_BR") else 0.0)
        cutters.append(x_slot_solid(h["x"], h["y"], CLIP_Z - 0.1, top_z + 0.2, SPRITE_HOLE_D / 2, h["slot_x"]))
        cutters.append(x_slot_solid(h["x"], h["y"], CLIP_Z + h["web"], top_z + 0.2, h["cbore_d"] / 2, h["slot_x"]))
        r_cb = h["cbore_d"] / 2
        cutters.append(x_slot_cone(h["x"], h["y"], top_z - CHAMFER_H, top_z + 0.05, r_cb, r_cb + CHAMFER_H + 0.05, h["slot_x"]))

    # D. Center hex screw relief pocket (Ø8.0 x 1.5 mm) with 45-deg self-supporting cone roof
    hx, hy = X_OTL - CENTER_HEX_SP[0], y_otl - CENTER_HEX_SP[1]
    cutters.append(cylinder(hx, hy, CLIP_Z - 0.1, CLIP_Z + 1.5, 4.0))
    cutters.append(cylinder(hx, hy, CLIP_Z + 1.5, CLIP_Z + 4.3, 4.0, 1.2))

    return body - union(cutters), y_bottom, holes


def raycast_mgn12h(orig_tm):
    results = []
    for idx, (mx, my) in enumerate(MGN12H_HOLES, 1):
        def z_hits(r):
            locs, _, _ = orig_tm.ray.intersects_location([[mx + r, my, 0.0]], [[0.0, 0.0, 1.0]])
            return sorted(round(float(z), 4) for z in locs[:, 2])

        h_r0 = z_hits(0.0)
        h_r160 = z_hits(1.60)
        h_r175 = z_hits(1.75)
        h_r250 = z_hits(2.50)
        cbore_depth = round(h_r250[0] - CLIP_Z, 4) if h_r250 else -1.0
        bridge_t = round(h_r0[1] - h_r0[0], 4) if len(h_r0) >= 2 else -1.0
        wall_t = round(REAR_Z - h_r250[0], 4) if h_r250 else -1.0
        thru_ok = (len([z for z in h_r160 if z > CLIP_Z + MGN_CBORE_DEPTH + MGN_BRIDGE_T + 0.05]) == 0) and (
            len(h_r175) >= 2 and abs(h_r175[0] - (CLIP_Z + MGN_CBORE_DEPTH)) < 0.03 and abs(h_r175[-1] - REAR_Z) < 0.03
        )
        ok = abs(cbore_depth - MGN_CBORE_DEPTH) < 0.02 and abs(bridge_t - MGN_BRIDGE_T) < 0.02 and abs(wall_t - 5.05) < 0.02 and thru_ok
        results.append({
            "hole": f"MGN12H_{idx}",
            "xy": [mx, my],
            "cbore_depth_mm": cbore_depth,
            "bridge_thickness_mm": bridge_t,
            "effective_wall_mm": wall_t,
            "through_dia_3_35_ok": thru_ok,
            "z_hits_r0": h_r0,
            "z_hits_r250": h_r250,
            "pass": ok,
        })
    return results


def raycast_belt_clamp(orig_tm):
    """Verify 4x 16_X through-holes, side-inserted M3 nut pockets, and GT2 slot/teeth heights."""
    hole_results = []
    for idx, (bx, bz) in enumerate(BELT_CLAMP_HOLES, 1):
        c_hits, _, _ = orig_tm.ray.intersects_location([[bx, -45.0, bz]], [[0.0, 1.0, 0.0]])
        c_tower = [float(y) for y in c_hits[:, 1] if y < -20.0] if len(c_hits) else []
        dx_wall = -2.3 if bx < 0 else 2.3
        w_hits, _, _ = orig_tm.ray.intersects_location([[bx + dx_wall, -45.0, bz]], [[0.0, 1.0, 0.0]])
        ys = sorted(round(float(y), 4) for y in w_hits[:, 1] if y < -20.0)
        top_wall = round(ys[1] - ys[0], 4) if len(ys) >= 4 else -1.0
        slot_w = round(ys[2] - ys[1], 4) if len(ys) >= 4 else -1.0
        bot_wall = round(ys[3] - ys[2], 4) if len(ys) >= 4 else -1.0
        z_locs, _, _ = orig_tm.ray.intersects_location([[bx + dx_wall, -30.8, bz - 5.0]], [[0.0, 0.0, 1.0]])
        zs = sorted(round(float(z), 4) for z in z_locs[:, 2])
        slot_h = round(min(z for z in zs if z > bz) - max(z for z in zs if z < bz), 4) if any(z > bz for z in zs) and any(z < bz for z in zs) else -1.0
        ok = (
            len(c_tower) == 0
            and abs(top_wall - 4.20) < 0.03
            and abs(slot_w - 2.80) < 0.03
            and abs(bot_wall - 2.00) < 0.03
            and abs(slot_h - NUT_SLOT_H) < 0.03
        )
        hole_results.append({
            "hole": f"BELT_{idx}",
            "xz": [bx, bz],
            "through_open": len(c_tower) == 0,
            "top_clamp_wall_mm": top_wall,
            "nut_slot_depth_mm": slot_w,
            "bottom_wall_mm": bot_wall,
            "nut_slot_height_mm": slot_h,
            "y_hits_r2_3": ys,
            "pass": ok,
        })

    def first_y(x, z):
        locs, _, _ = orig_tm.ray.intersects_location([[x, -45.0, z]], [[0.0, 1.0, 0.0]])
        return round(float(locs[:, 1].min()), 4) if len(locs) else 999.0

    y_slot_floor = first_y(1.0, 24.15)
    y_tooth_tip = first_y(0.0, 24.15)
    y_shoulder_front = first_y(-13.0, 19.50)
    y_shoulder_rear = first_y(-13.0, 34.00)
    slot_ok = (
        abs(y_slot_floor - BELT_SLOT_Y) < 0.02
        and abs(y_tooth_tip - BELT_TOOTH_TIP_Y) < 0.02
        and abs(y_shoulder_front - TOWER_Y_TOP) < 0.02
        and abs(y_shoulder_rear - TOWER_Y_TOP) < 0.02
    )
    return {
        "holes": hole_results,
        "gt2_slot": {
            "slot_floor_y_mm": y_slot_floor,
            "tooth_tip_y_mm": y_tooth_tip,
            "shoulder_front_y_mm": y_shoulder_front,
            "shoulder_rear_y_mm": y_shoulder_rear,
            "raised_vs_06_mm": round(abs(BELT_SLOT_Y - (-22.225)), 3),
            "pass": slot_ok,
        },
        "pass": all(h["pass"] for h in hole_results) and slot_ok,
    }


def overhang_audit(tm_print):
    fn = tm_print.face_normals
    tri = tm_print.triangles
    areas = tm_print.area_faces
    z_mean = tri[:, :, 2].mean(axis=1)
    ctrs = tri.mean(axis=1)
    oh = (fn[:, 2] < -0.72) & (z_mean > 0.1)
    total = float(areas[oh].sum())
    zones = {
        "endstop_tab": float(areas[oh & (ctrs[:, 0] < -30.9)].sum()),
        "mgn12h_cbore_closed_bridge": float(areas[oh & (np.abs(z_mean - MGN_CBORE_DEPTH) < 0.15) & (ctrs[:, 0] > -20.0) & (ctrs[:, 1] < 16.0)].sum()),
        "belt_tower_recess_and_nuts": float(areas[oh & (ctrs[:, 1] < -26.0)].sum()),
        "tie_bridge_top_flat": float(areas[oh & (ctrs[:, 0] > 19.0) & (ctrs[:, 1] > 45.0)].sum()),
    }
    return {"total_overhang_area_mm2": round(total, 2), "key_zones_mm2": {k: round(v, 2) for k, v in zones.items()}}


def section_segments(verts, tris, axis, value):
    d = verts[:, axis] - value
    segs = []
    for t in tris:
        pts = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            di, dj = d[t[i]], d[t[j]]
            if (di < 0 < dj) or (dj < 0 < di):
                pts.append(verts[t[i]] + (verts[t[j]] - verts[t[i]]) * (-di / (dj - di)))
        if len(pts) == 2:
            segs.append(np.delete(np.array(pts), axis, axis=1))
    return segs


def add_section(ax, solid, plane, color, label, lw=0.75):
    verts, tris = mesh_arrays(solid)
    ax.add_collection(LineCollection(section_segments(verts, tris, plane[0], plane[1]), colors=color, linewidths=lw, label=label))


def make_audit(path, orig, print_solid, mgn_blk, sprite_env, upper_belt_env, lower_belt_env, tip, y_otl, a1, holes, oh_v2, oh_v1):
    fig = plt.figure(figsize=(18, 14), dpi=170)
    v, t = mesh_arrays(print_solid)

    ax = fig.add_subplot(221, projection="3d")
    ax.add_collection3d(Poly3DCollection(v[t], facecolor="#0ea5e9", edgecolor="#0f172a", linewidths=0.04))
    ax.set(xlabel="X mm", ylabel="Y mm", zlabel="Print Z mm",
           title=f"1  06S_V2 flat Z=0 (raised +13.1 mm GT2 seat & 45-deg endstop, oh={oh_v2['total_overhang_area_mm2']:.1f} vs {oh_v1['total_overhang_area_mm2']:.1f} mm2)")
    ax.set_xlim(v[:, 0].min(), v[:, 0].max()); ax.set_ylim(v[:, 1].min(), v[:, 1].max())
    ax.set_zlim(0, v[:, 2].max()); ax.view_init(25, -55)

    ax = fig.add_subplot(222, projection="3d")
    ax.add_collection3d(Poly3DCollection(v[t], facecolor="#38bdf8", edgecolor="#0f172a", linewidths=0.04))
    ax.set(xlabel="X mm", ylabel="Y mm", zlabel="Print Z mm",
           title="2  Rear features (side-insert M3 nut slots, M3x16 sleeves, wide ribs, tie arch)")
    ax.set_xlim(v[:, 0].min(), v[:, 0].max()); ax.set_ylim(v[:, 1].min(), v[:, 1].max())
    ax.set_zlim(0, v[:, 2].max()); ax.view_init(28, 130)

    ax = fig.add_subplot(223)
    add_section(ax, orig, (0, tip[0]), "#0284c7", "06S_V2 at X=-22.5")
    add_section(ax, orig, (0, -7.0), "#0369a1", "06S_V2 nut slot at X=-7.0", lw=0.6)
    add_section(ax, mgn_blk, (0, -7.0), "#475569", "MGN12H rail block")
    add_section(ax, upper_belt_env, (0, -7.0), "#16a34a", "Upper GT2 belt (level!)")
    add_section(ax, lower_belt_env, (0, -7.0), "#9333ea", "Lower GT2 belt (+3.7 mm clr)")
    add_section(ax, sprite_env, (0, tip[0]), "#ea580c", "Sprite 84x54x83.5")
    ax.scatter(tip[1], tip[2], c="red", s=34, zorder=5, label=f"Nozzle (below06={tip[1]-29:.1f}, X={tip[0]:.1f})")
    ax.axvline(29.0 + a1, color="#15803d", ls="--", lw=1.2, label=f"PEI bed (A1={a1:.1f}, Y={29+a1:.1f})")
    ax.set(xlabel="Y_06 mm (down +)", ylabel="Z_06 mm", title="3  YZ section | Upper GT2 belt seated flush + Lower belt clear + 0.0 mm nozzle delta")
    ax.axis("equal"); ax.autoscale(); ax.legend(loc="lower left", fontsize=8); ax.grid(alpha=0.25)

    ax = fig.add_subplot(224)
    add_section(ax, orig, (2, CLIP_Z + 0.1), "#0284c7", "Front face")
    for mx, my in MGN12H_HOLES:
        ax.add_patch(plt.Circle((mx, my), MGN_CBORE_D / 2, fill=False, ec="#475569", lw=0.9))
        ax.plot(mx, my, "+", c="#475569")
    for h in holes:
        ax.add_patch(plt.Circle((h["x"], h["y"]), h["cbore_d"] / 2, fill=False, ec="#ea580c", ls="--", lw=0.9))
        if h["name"] in ("o_BL", "o_BR"):
            ax.add_patch(plt.Circle((h["x"], h["y"]), SLEEVE_R, fill=False, ec="#15803d", lw=0.9))
        ax.plot(h["x"], h["y"], "+", c="#ea580c")
        ax.text(h["x"], h["y"] + 1.3, h["name"], fontsize=7, ha="center", color="#9a3412")
    for _, x0, x1, pts in RIB_SPECS:
        y0, y1 = min(p[0] for p in pts), max(p[0] for p in pts)
        ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="#0f766e", ls=":", lw=0.9))
    ax.add_patch(plt.Rectangle((19.5, 46.0), 6.0, 11.0, fill=False, ec="#7c3aed", lw=1.0))
    ax.add_patch(plt.Rectangle((-18.0, NUT_SLOT_Y0), 14.25, NUT_SLOT_Y1 - NUT_SLOT_Y0, fill=False, ec="#16a34a", lw=1.0))
    ax.add_patch(plt.Rectangle((3.75, NUT_SLOT_Y0), 14.25, NUT_SLOT_Y1 - NUT_SLOT_Y0, fill=False, ec="#16a34a", lw=1.0))
    hx, hy = X_OTL - CENTER_HEX_SP[0], y_otl - CENTER_HEX_SP[1]
    ax.add_patch(plt.Circle((hx, hy), 4.0, fill=False, ec="#7c3aed", ls=":", lw=1.0))
    ax.set(xlabel="X mm", ylabel="Y_06 mm (down +)", title="4  Hole/rib/sleeve/nut-slot map | green=side-insert M3 nuts & sleeves")
    ax.invert_yaxis(); ax.axis("equal"); ax.autoscale(); ax.grid(alpha=0.25)
    fig.tight_layout(); fig.savefig(path, bbox_inches="tight"); plt.close(fig)


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--a1", type=float, default=55.0)
    p.add_argument("--clearance", type=float, default=9.5)
    p.add_argument("--check-only", action="store_true")
    return p.parse_args()


def main():
    args = parse_args()
    y_otl = max(35.0, 29.0 + args.a1 + args.clearance - (-NOZZLE_SP[1]))
    walls = hole_wall_audit(y_otl)
    nozzle_below_06 = (y_otl - NOZZLE_SP[1]) - 29.0
    print(f"06S_V2: Y_OTL={y_otl:.2f}, nozzle_below_06={nozzle_below_06:.2f} (A1={args.a1:.1f}, margin={nozzle_below_06 - args.a1:+.1f} mm)")
    print(f"min_hole_wall={walls['minimum_hole_pair']['counterbore_wall_mm']:.3f} mm; min_rib_gap={walls['min_rib_to_cbore_gap_mm']:.3f} mm; mgn_gap={walls['min_cbore_to_mgn12h_gap_mm']:.2f} mm")
    if not walls["pass"]:
        raise SystemExit("REFUSED: hole-wall or rib-clearance gate failed")

    ref = read_stl(REF_PATH)
    orig, y_bottom, holes = build_monolithic_v2(ref, y_otl)

    # Endstop trigger X=-32.8 check
    orig_bbox = orig.bounding_box()
    if abs(orig_bbox[0] - (-32.8)) > 0.01:
        raise SystemExit(f"REFUSED: endstop trigger X_min={orig_bbox[0]:.3f} != -32.8")

    # MGN12H & Belt-clamp Z/Y-raycast audits
    orig_tm = solid_to_trimesh(orig)
    mgn_rays = raycast_mgn12h(orig_tm)
    if not all(r["pass"] for r in mgn_rays):
        raise SystemExit("REFUSED: MGN12H raycast gate failed: " + json.dumps(mgn_rays))

    belt_audit = raycast_belt_clamp(orig_tm)
    if not belt_audit["pass"]:
        raise SystemExit("REFUSED: Belt clamp nut-slot or GT2 slot gate failed: " + json.dumps(belt_audit))

    # Anti-pierce engagement gate
    pierce_check = []
    for h in holes:
        screw_len = 8.0 if h["screw"] == "M3x8" else 16.0
        engage = round(screw_len - h["web"], 2)
        margin = round(h["depth"] - engage, 2)
        limit = 3.2 if h["name"] in ("o_TL", "o_TR") else (2.8 if "motor" in h["name"] else 12.0)
        if engage > limit or margin < 0.7:
            raise SystemExit(f"REFUSED: screw engagement unsafe on {h['name']}: engage={engage}, depth={h['depth']}")
        pierce_check.append({"name": h["name"], "screw": h["screw"], "web_mm": h["web"], "engage_mm": engage, "hole_depth_mm": h["depth"], "margin_mm": margin})

    # 3D Boolean collision check (MGN12H, Sprite Pro, Lower GT2 belt + 3.5 mm vertical safety envelope)
    mgn_blk = box(-22.7, 22.7, -11.5, 15.5, REAR_Z + 1e-3, REAR_Z + 13.0)
    sprite_env = box(X_OTL - 33.0, X_OTL + 51.0, y_otl - 26.0, y_otl + 57.5, CLIP_Z - 54.0, CLIP_Z)
    upper_belt_env = box(-40.0, 40.0, -36.68, -35.30, 21.15, 27.15)
    lower_belt_env = box(-40.0, 40.0, -23.70, -22.30, 21.15, 27.15)
    lower_belt_clr_box = box(-40.0, 40.0, -27.20, -11.55, 20.50, 27.80)
    tip = np.array([X_OTL - NOZZLE_SP[0], y_otl - NOZZLE_SP[1], CLIP_Z - 21.5])
    collisions = {
        "carriage_vs_mgn12h_mm3": round(abs(float((orig ^ mgn_blk).volume())), 6),
        "carriage_vs_sprite_mm3": round(abs(float((orig ^ sprite_env).volume())), 6),
        "carriage_vs_lower_belt_mm3": round(abs(float((orig ^ lower_belt_env).volume())), 6),
        "carriage_vs_lower_belt_3_5mm_margin_mm3": round(abs(float((orig ^ lower_belt_clr_box).volume())), 6),
    }
    collisions = {k: (0.0 if v < 1e-5 else v) for k, v in collisions.items()}
    print("collision_volume_mm3=" + json.dumps(collisions))
    if any(collisions.values()):
        raise SystemExit("REFUSED: 3D boolean collision detected")

    print_solid = orig.translate((0.0, 0.0, -CLIP_Z))
    facts = mesh_facts(print_solid)
    if not (facts["status"] == "NoError" and facts["non_manifold_edges"] == 0 and facts["connected_components"] == 1 and abs(facts["bed_min_z_mm"]) < 1e-5):
        raise SystemExit("REFUSED: mesh gate failed")

    oh_v2 = overhang_audit(solid_to_trimesh(print_solid))
    oh_v1 = overhang_audit(trimesh.load(str(BASE_06S_PATH), force="mesh")) if BASE_06S_PATH.exists() else {"total_overhang_area_mm2": -1.0, "key_zones_mm2": {}}
    print("overhang_06S_vs_06S_V2_mm2=", oh_v1["total_overhang_area_mm2"], "->", oh_v2["total_overhang_area_mm2"], oh_v2["key_zones_mm2"])
    print(json.dumps(facts, ensure_ascii=False, indent=2))
    if args.check_only:
        print("CHECK_ONLY_PASS: no files written")
        return

    stl_path = ROOT / f"06S_V2_SpritePro_易装一体滑车_A1_{args.a1:g}mm.stl"
    write_stl(stl_path, print_solid)
    make_audit(
        ROOT / "audit_monolithic_v2_views.png", orig, print_solid, mgn_blk,
        sprite_env, upper_belt_env, lower_belt_env, tip, y_otl, args.a1, holes, oh_v2, oh_v1,
    )
    report = {
        "inputs": vars(args) | {
            "y_otl_mm": y_otl,
            "y_bottom_mm": y_bottom,
            "nozzle_below_06_mm": nozzle_below_06,
            "nozzle_x_offset_mm": X_OTL - NOZZLE_SP[0],
            "offset_delta_vs_06s_mm": {"dx": 0.0, "dy": 0.0, "dz": 0.0},
        },
        "reference_sha256": hashlib.sha256(REF_PATH.read_bytes()).hexdigest(),
        "mgn12h_raycast_audit": mgn_rays,
        "belt_clamp_and_gt2_audit": belt_audit,
        "sprite_anti_pierce_audit": pierce_check,
        "hole_wall_audit": walls,
        "endstop_trigger_x_mm": round(float(orig_bbox[0]), 3),
        "overhang_comparison": {"06S": oh_v1, "06S_V2": oh_v2},
        "collision_volume_mm3": collisions,
        "mesh": facts,
        "screw_list": {
            "MGN12H_front": "4x M3x8 (3.60 mm shallow counterbore + 5.05 mm wall + 0.20 mm bridge, NO washers needed)",
            "16X_belt_clamp": "4x M3x12 + 4x M3 hex nuts (side-inserted anti-spin pockets; compatible with M3x14 or M3x16 + 1-2 mm washers)",
            "o_TL_TR_motor_LR": "4x M3x8 (3.2 / 2.8 mm into 4.0 / 3.5 mm holes)",
            "o_BL_BR": "2x M3x16 (11.0 mm into 18/20 mm holes via +3.0 mm tactile guide sleeves)",
        },
        "assembly_order": [
            "1. Pierce the 4x 0.20 mm sacrificial bridges in MGN12H holes with 2.5 mm hex key or M3 screw.",
            "2. Slide 4x M3 hex nuts into the side-inserted pockets on the raised belt tower until seated against the inner stop (auto-aligned).",
            "3. Mount 06S_V2 onto MGN12H rail block from front using 4x M3x8 (NO washers needed); check zero wobble.",
            "4. Seat upper GT2 belt teeth into the recessed 13-tooth slot (lower run passes freely below) and fasten 16_X clamp with 4x M3x12 (or M3x14 / M3x16+washer); verify X=-32.8 mm tab clicks X-12 endstop cleanly.",
            "5. Align Sprite Pro bare-head onto front face (center hex pocket seats automatically) and fasten 2x M3x16 into the +3.0 mm raised sleeves marked '16' first.",
            "6. Lightly tighten 4x M3x8 into the flush upper holes marked '8' (o_TL/TR, o_motor_L/R) until seated; do NOT over-torque.",
            "7. Route Sprite Pro ribbon/cables through the rear-right tie bridge with zip tie and manually verify X/Y/Z clearance.",
        ],
        "verification_scope": "CAD_GEOMETRY_RAYCAST_BOOLEAN_ONLY (physical print & on-machine trial PENDING)",
        "overall_pass": True,
    }
    (ROOT / "audit_monolithic_v2_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"WROTE {stl_path.name}, audit_monolithic_v2_views.png, audit_monolithic_v2_report.json")


if __name__ == "__main__":
    main()
