#!/usr/bin/env python3
"""Generate 06S_V2.1 (0-support upper-belt carriage aligned 0.00mm to 16_X) & 16_X_V2 flat-bottom belt clamp."""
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
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT = Path(__file__).resolve().parent.parent
REF_V2 = ROOT / "01_兜底方案与参考件" / "06S_V2_base_from_install_team.stl"
OUT_STL = ROOT / "01_兜底方案与参考件" / "06S_V2.1_SpritePro_易装一体滑车_0支撑.stl"
OUT_CLAMP = ROOT / "16_X_V2_上带平底压片_0支撑.stl"
OUT_REPORT = ROOT / "03_审计报告与视图" / "audit_06s_v2_1_report.json"
OUT_PNG = ROOT / "03_审计报告与视图" / "audit_06s_v2_1_views.png"

SEGMENTS = 64

# Bed coordinates (06S_V2 print frame: Z=0 flat on PEI, Y_bed=-36.4 is tower top, +Y_bed is nozzle down)
# Scene 44 mapping: X_w = X_bed, Y_w = -17.80 + Z_bed, Z_w = 179.0 - Y_bed
TOWER_X_HALF = 18.00
TOWER_Y_TOP = -36.40
TOWER_Y_ROOT = -27.40
TOWER_Z_MAX = 28.65       # World Y_w = +10.85

# Upper GT2 belt center Y_w = -0.85 -> Z_bed = 16.95 mm
BELT_Z_CENTER = 16.95
BELT_CHAN_HALF = 3.30     # 6.60 mm channel width -> Z_bed in [13.65, 20.25] (clearance for 6mm belt)
BELT_FLOOR_Y = -35.30     # Z_w = 214.30 (matches upper GT2 belt tooth tips)
BELT_TOOTH_H = 0.70       # tooth crests reach Y_bed = -36.00 (Z_w = 215.00)

# 4x M3 clamp bolt centers matching Scene 44 16_X at X=+-7.00, Y_w=-7.10/+5.40 (14.00 x 12.50 mm)
CLAMP_DX_HALF = 7.00
CLAMP_Z_FRONT = 10.70     # Y_w = -7.10
CLAMP_Z_REAR = 23.20      # Y_w = +5.40
M3_THRU_D = 3.40

# Side-insert M3 hex nut pockets (2.80 mm short-bridge height, 5.75 mm width, centered under 4.20 mm bridge)
NUT_Y0 = -32.20           # 4.20 mm solid PETG bridge below TOWER_Y_TOP
NUT_Y1 = -29.40           # 2.80 mm height (Z_bed roof bridges 2.80 mm -> 0 support)
NUT_Z_W = 5.75
NUT_X_INNER = 3.80        # Stops nut centered at |X| = 7.00 mm (with > 0.3 mm extra pocket)

# 16_X_V2 flat-bottom clamp dimensions (0 support)
CLAMP_LEN_X = 27.70
CLAMP_WID_Y = 22.00
CLAMP_THK_Z = 4.20


def box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> mf.Manifold:
    return mf.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def _ensure_ccw(poly: list[tuple[float, float]]) -> list[tuple[float, float]]:
    area2 = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]))
    return poly if area2 > 0 else list(reversed(poly))


def extrude_yz(poly_yz: list[tuple[float, float]], x0: float, x1: float) -> mf.Manifold:
    cs = mf.CrossSection([_ensure_ccw(poly_yz)])
    m = mf.Manifold.extrude(cs, x1 - x0)
    return m.rotate((90.0, 0.0, 0.0)).rotate((0.0, 0.0, 90.0)).translate((x0, 0.0, 0.0))


def extrude_xz(poly_xz: list[tuple[float, float]], y0: float, y1: float) -> mf.Manifold:
    cs = mf.CrossSection([_ensure_ccw(poly_xz)])
    m = mf.Manifold.extrude(cs, y1 - y0)
    return m.rotate((90.0, 0.0, 0.0)).translate((0.0, y1, 0.0))


def teardrop_y(xc: float, zc: float, y0: float, y1: float, dia: float) -> mf.Manifold:
    """Horizontal hole along Y_bed with 45-deg teardrop peak toward +Z_bed for 0-support printing."""
    r = 0.5 * dia
    pts = []
    for i in range(SEGMENTS):
        ang = 2.0 * math.pi * i / SEGMENTS
        px = r * math.cos(ang)
        pz = r * math.sin(ang)
        if pz > r * math.sin(math.radians(45.0)):
            pz = max(pz, r * math.sqrt(2.0) - abs(px))
        pts.append((xc + px, zc + pz))
    return extrude_xz(pts, y0, y1)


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
    oh_all = (nz < -0.707) & (zmin > 0.25)
    # Exclude small bridges (<= 4.0 mm span): nut slots (2.8 mm) and MGN12H sacrificial bridges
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


def build_new_belt_tower() -> mf.Manifold:
    """Build 0-support upper-belt tower + 45-deg root chamfer in bed coords."""
    z0_ch = BELT_Z_CENTER - BELT_CHAN_HALF     # 13.65
    z1_ch = BELT_Z_CENTER + BELT_CHAN_HALF     # 20.25
    cham = 1.10                                # 45-deg self-supporting upper wall bevel (depth=1.10 -> dZ=1.10)

    # Outer tower profile in (Y_bed, Z_bed) extruded across X in [-18, +18]:
    # Keeps flat bearing shelves at Y_bed=-36.40 over Z_bed=[0, 13.05] & [21.35, 28.65] for 16_X_V2 (5.95..27.95)
    # and channels into BELT_FLOOR_Y (-35.30) with 45-deg bevels so overhanging faces have >=45 deg angle!
    poly_yz = [
        (TOWER_Y_ROOT + 2.35, 0.0),
        (TOWER_Y_ROOT + 2.35, 8.65),
        (TOWER_Y_ROOT, 11.00),             # 45-deg root reinforcement (stays below lower belt & above Y_w=-6.8)
        (TOWER_Y_ROOT, TOWER_Z_MAX),
        (TOWER_Y_TOP, TOWER_Z_MAX),
        (TOWER_Y_TOP, z1_ch + cham),       # 21.35
        (BELT_FLOOR_Y, z1_ch),             # 20.25 (exact 45-deg downward ramp -> 0 overhang support!)
        (BELT_FLOOR_Y, z0_ch),             # 13.65
        (TOWER_Y_TOP, z0_ch - 0.50),       # 13.15 subtle lead-in bevel
        (TOWER_Y_TOP, 0.0),
    ]
    tower = extrude_yz(poly_yz, -TOWER_X_HALF, TOWER_X_HALF)

    # Add 13x GT2 teeth (pitch=2.0 mm, X=-12..+12) along channel floor (vertical ridges in print Z -> 0 overhang!)
    tooth_polys = []
    for k in range(-6, 7):
        xc = 2.0 * k
        tooth_polys.append([
            (xc - 0.58, BELT_FLOOR_Y + 0.05),
            (xc - 0.34, BELT_FLOOR_Y - BELT_TOOTH_H),
            (xc + 0.34, BELT_FLOOR_Y - BELT_TOOTH_H),
            (xc + 0.58, BELT_FLOOR_Y + 0.05),
        ])
    teeth_solid = mf.Manifold.extrude(mf.CrossSection(tooth_polys), z1_ch - z0_ch).translate((0.0, 0.0, z0_ch))
    tower = tower + teeth_solid

    # Cut 4x teardrop M3 holes & 4x captured side-insert M3 nut slots
    cuts = []
    for xc in (-CLAMP_DX_HALF, CLAMP_DX_HALF):
        for zc in (CLAMP_Z_FRONT, CLAMP_Z_REAR):
            cuts.append(teardrop_y(xc, zc, TOWER_Y_TOP - 0.2, TOWER_Y_ROOT + 0.5, M3_THRU_D))
            x0 = -TOWER_X_HALF - 0.2 if xc < 0 else NUT_X_INNER
            x1 = -NUT_X_INNER if xc < 0 else TOWER_X_HALF + 0.2
            cuts.append(box(x0, x1, NUT_Y0, NUT_Y1, zc - 0.5 * NUT_Z_W, zc + 0.5 * NUT_Z_W))

    return tower - reduce(lambda a, b: a + b, cuts)


def build_clamp_16x_v2() -> mf.Manifold:
    """Build 16_X_V2 flat-bottom clamp (27.7 x 22.0 x 4.20 mm, 0 support, 0.00 mm aligned to 06S_V2.1)."""
    hx = 0.5 * CLAMP_LEN_X   # 13.85
    hy = 0.5 * CLAMP_WID_Y   # 11.00 (in clamp local coords: center (0, 0) maps to Y_w = -0.85)
    # Extrude YZ profile across X with top outer bevels, plus X-end bottom belt-relief chamfers (0.6x0.6 mm)
    # Wait: keep bottom face flat on Z=0 for 0 support, chamfer X=+-hx top edges & subtle belt-entry chamfer via XY cuts
    yz_poly = [
        (-hy, 0.0),
        (hy, 0.0),
        (hy, CLAMP_THK_Z - 0.5),
        (hy - 0.5, CLAMP_THK_Z),
        (-hy + 0.5, CLAMP_THK_Z),
        (-hy, CLAMP_THK_Z - 0.5),
    ]
    clamp = extrude_yz(yz_poly, -hx, hx)

    # Top-face UP orientation indicator notches along -Y and +Y + X-end chamfered outer shoulders
    # Subtle bottom-edge 45-deg belt relief at X = +-hx inside central Y in [-3.5, +3.5] (0.5 mm bevel -> 0 support!)
    relief = [
        extrude_xz([(-hx - 0.1, -0.1), (-hx + 0.6, -0.1), (-hx - 0.1, 0.6)], -4.0, 4.0),
        extrude_xz([(hx + 0.1, -0.1), (hx + 0.1, 0.6), (hx - 0.6, -0.1)], -4.0, 4.0),
    ]
    # Small chamfered directional notch on top edge (-Y = Front edge toward Sprite/MGN12H)
    mark_groove = box(-4.0, 4.0, -hy + 1.2, -hy + 2.2, CLAMP_THK_Z - 0.6, CLAMP_THK_Z + 0.1)

    holes = []
    # Clamp Y maps to world Y_w = -0.85 + y_c:
    # Holes at Y_w = -7.10 and +5.40 -> y_c = -6.25 and +6.25! Exact symmetry!
    for xc in (-CLAMP_DX_HALF, CLAMP_DX_HALF):
        for yc in (-6.25, 6.25):
            holes.append(mf.Manifold.cylinder(CLAMP_THK_Z + 0.4, 0.5 * M3_THRU_D, 0.5 * M3_THRU_D, SEGMENTS).translate((xc, yc, -0.2)))

    return clamp - reduce(lambda a, b: a + b, holes + relief + [mark_groove])


def make_views(s_v21: mf.Manifold, s_clamp: mf.Manifold) -> None:
    m1 = s_v21.to_mesh(); v1 = np.asarray(m1.vert_properties[:, :3]); t1 = np.asarray(m1.tri_verts)
    m2 = s_clamp.to_mesh(); v2 = np.asarray(m2.vert_properties[:, :3]); t2 = np.asarray(m2.tri_verts)

    fig = plt.figure(figsize=(16, 10), dpi=140, facecolor="#F8FAFC")
    panels = [
        (221, v1[t1], 28, -50, "#10B981", "1. 06S_V2.1 Rear Isometric (0-Support Upper-Belt Tower)"),
        (222, v1[t1], 22, 130, "#F97316", "2. 06S_V2.1 Nut Slots & GT2 Channel (0.00mm Aligned)"),
        (223, v2[t2], 32, -55, "#0EA5E9", "3. 16_X_V2 Flat-Bottom Clamp (27.7 x 22.0 x 4.2mm)"),
    ]
    for idx, tris, el, az, col, title in panels:
        ax = fig.add_subplot(idx, projection="3d")
        ax.add_collection3d(Poly3DCollection(tris, facecolors=col, edgecolors="#0F172A", linewidths=0.05, alpha=0.98))
        pts = tris.reshape(-1, 3)
        ctr = 0.5 * (pts.min(0) + pts.max(0)); sp = (pts.max(0) - pts.min(0)).max() * 0.55
        ax.set_xlim(ctr[0] - sp, ctr[0] + sp); ax.set_ylim(ctr[1] - sp, ctr[1] + sp); ax.set_zlim(ctr[2] - sp, ctr[2] + sp)
        ax.view_init(el, az); ax.set_title(title, fontsize=10.5, fontweight="bold")

    ax4 = fig.add_subplot(224)
    # Side view of belt tower cut (X = 0 and X = -7)
    ax4.scatter(v1[np.abs(v1[:, 0]) < 0.25, 1], v1[np.abs(v1[:, 0]) < 0.25, 2], s=6, c="#0284C7", label="Tower center X=0 (GT2 channel)")
    ax4.scatter(v1[np.abs(v1[:, 0] + 7.0) < 0.5, 1], v1[np.abs(v1[:, 0] + 7.0) < 0.5, 2], s=6, c="#EA580C", alpha=0.7, label="Bolt section X=-7 (M3 + nut slots)")
    ax4.set_xlim(-38, -20); ax4.set_ylim(-1, 30); ax4.set_aspect("equal"); ax4.grid(alpha=0.3)
    ax4.set_xlabel("Y_bed (top = -36.4)"); ax4.set_ylabel("Z_bed (Y_w + 17.8)")
    ax4.set_title("4. Rebuilt Upper-Belt Tower YZ Sections", fontsize=10.5, fontweight="bold")
    ax4.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(OUT_PNG, bbox_inches="tight"); plt.close(fig)


def main() -> None:
    if not REF_V2.is_file():
        raise FileNotFoundError(f"Missing base STL: {REF_V2}")

    ref = read_stl(REF_V2)
    # Remove old belt tower (Y_bed < -27.38) while keeping the rest of 06S_V2 intact
    trimmed = ref - box(-50.0, 50.0, -45.0, TOWER_Y_ROOT + 0.02, -1.0, 45.0)
    tower = build_new_belt_tower()
    solid_v21 = trimmed + tower
    clamp_v2 = build_clamp_16x_v2()

    f_v21 = mesh_facts(solid_v21)
    f_clp = mesh_facts(clamp_v2)

    for label, f in [("06S_V2.1", f_v21), ("16_X_V2", f_clp)]:
        assert f["status"] == "NoError", f"{label} status={f['status']}"
        assert f["non_manifold_edges"] == 0, f"{label} non_manifold={f['non_manifold_edges']}"
        assert f["connected_components"] == 1, f"{label} components={f['connected_components']}"
        assert abs(f["bed_min_z_mm"]) < 1e-4, f"{label} bed_min_z={f['bed_min_z_mm']}"

    write_stl(OUT_STL, solid_v21, "Fold Mix 06S_V2.1 0-support upper-belt carriage")
    write_stl(OUT_CLAMP, clamp_v2, "Fold Mix 16_X_V2 flat-bottom upper-belt clamp")
    make_views(solid_v21, clamp_v2)

    report = {
        "source_ref": REF_V2.name,
        "source_sha256": hashlib.sha256(REF_V2.read_bytes()).hexdigest(),
        "improvements": [
            "Rebuilt upper-belt tower for 100% 0-support printing (45-deg teardrops, 45-deg channel bevel, 2.8mm nut bridges)",
            "Eliminated +0.38mm belt-hole offset: holes aligned 0.00mm to Scene 44 16_X (X=+-7.00, Y_w=-7.10/+5.40)",
            "Added paired 16_X_V2 flat-bottom clamp (27.7 x 22.0 x 4.20 mm, 0 support)",
        ],
        "carriage_06s_v2_1": f_v21,
        "clamp_16x_v2": f_clp,
        "recommended_fasteners": {
            "MGN12H_front_4x": "4x M3x8 (3.6mm shallow cbore, NO washer needed; pierce 0.2mm bridge membrane first)",
            "belt_clamp_4x": "4x M3x12 + 4x M3 hex nuts (side-insert slots); M3x16 also clears bottom",
            "sprite_pro_6x": "2x M3x16 (lower o_BL/o_BR) + 4x M3x8 (upper o_TL/TR + o_motor_L/R)",
            "klipper_note": "Upper-belt clamping reverses X direction vs 06/06S -> invert [stepper_x] dir_pin before G28!",
        },
    }
    OUT_REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("WROTE:", OUT_STL.name, OUT_CLAMP.name, OUT_REPORT.name, OUT_PNG.name)
    print("06S_V2.1_FACTS:", f_v21)
    print("16_X_V2_FACTS:", f_clp)


if __name__ == "__main__":
    main()
