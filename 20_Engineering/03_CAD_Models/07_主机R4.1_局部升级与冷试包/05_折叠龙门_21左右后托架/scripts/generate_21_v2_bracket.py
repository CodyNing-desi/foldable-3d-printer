#!/usr/bin/env python3
"""Parametric generator for 21_V2 Rear Gantry Support Brackets (L/R) & 99/100/101mm Glide Shims."""
import math
import struct
from collections import Counter
from functools import reduce
from pathlib import Path

import manifold3d as mf
import numpy as np

OUT_DIR = Path(__file__).resolve().parent.parent
SEGMENTS = 48

# World-coordinate anchor (right bracket X > 0; mirrors Scene 44 exact dimensions)
X_IN = 175.20
X_OUT = 194.00
X_FLANGE_IN = 155.00
Z_FLANGE_BOT = 39.10
Z_FLANGE_TOP = 43.70  # 4.60 mm clamping thickness for M5x10 / M5x10+washer
Y_FRONT = 120.00
Y_REAR = 186.00
Z_BOT = 21.00
Z_TOP = 98.00         # +2.0 mm standard glide shim -> Z = 100.00 mm
HOLE_D = 5.35
HOLE_YS = (133.00, 173.00)
X_TOP_HOLE = 165.00
Z_SIDE_HOLE = 29.00


def box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> mf.Manifold:
    return mf.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def extrude_yz(poly_yz: list[tuple[float, float]], x0: float, x1: float) -> mf.Manifold:
    """Extrude a (Y, Z) CCW polygon across X in [x0, x1]."""
    cs = mf.CrossSection([poly_yz])
    m = mf.Manifold.extrude(cs, x1 - x0)
    # Map (u=Y, v=Z, w=X-x0) -> (x0+w, Y, Z) via proper rotation (+90 X then +90 Z)
    return m.rotate((90.0, 0.0, 0.0)).rotate((0.0, 0.0, 90.0)).translate((x0, 0.0, 0.0))


def extrude_xz(poly_xz: list[tuple[float, float]], y0: float, y1: float) -> mf.Manifold:
    """Extrude an (X, Z) CCW polygon across Y in [y0, y1]."""
    cs = mf.CrossSection([poly_xz])
    m = mf.Manifold.extrude(cs, y1 - y0)
    return m.rotate((90.0, 0.0, 0.0)).translate((0.0, y1, 0.0))


def cyl_x(x0: float, x1: float, yc: float, zc: float, dia: float) -> mf.Manifold:
    r = 0.5 * dia
    return mf.Manifold.cylinder(x1 - x0, r, r, SEGMENTS).rotate((0.0, 90.0, 0.0)).translate((x0, yc, zc))


def teardrop_z(xc: float, yc: float, z0: float, z1: float, dia: float) -> mf.Manifold:
    """Vertical world-Z hole with 45-deg peak toward -X so horizontal side-lying print needs 0 support."""
    r = 0.5 * dia
    pts = []
    # Circle vertices around (0, 0); peak at -X (because z_print = X_OUT - X)
    for i in range(SEGMENTS):
        ang = 2.0 * math.pi * i / SEGMENTS
        px = r * math.cos(ang)
        py = r * math.sin(ang)
        if px < -r * math.sin(math.radians(45.0)):
            # Extend to 45-deg diamond peak at (-r*sqrt(2), 0)
            px = min(px, -(r * math.sqrt(2.0) - abs(py)))
        pts.append((xc + px, yc + py))
    cs = mf.CrossSection([pts])
    return mf.Manifold.extrude(cs, z1 - z0).translate((0.0, 0.0, z0))


def build_right_bracket() -> mf.Manifold:
    """Build right-hand 21_V2 bracket in world coordinates (X > 0)."""
    # 1. Outer truss profile in (Y, Z)
    outer_poly = [
        (Y_FRONT, Z_BOT),
        (Y_REAR, Z_BOT),
        (Y_REAR, Z_FLANGE_TOP),
        (161.00, Z_FLANGE_TOP),
        (135.50, 94.00),
        (134.50, Z_TOP),
        (Y_FRONT, Z_TOP),
    ]
    body = extrude_yz(outer_poly, X_IN, X_OUT)

    # Triangle architectural weight-relief window (>= 6.5 mm walls everywhere)
    tri_cut = extrude_yz([(126.50, 48.00), (150.00, 48.00), (126.50, 86.00)], X_IN - 0.5, X_OUT + 0.5)
    body = body - tri_cut

    # Top pocket for swappable glide shim (keeps 1.80 mm outer lip on print bed X=192.2..194.0)
    shim_slot = box(175.00, 192.20, 122.50, 132.00, 96.00, 98.50)
    body = body - shim_slot

    # 2. Top clamping flange (4.60 mm thick) + 2 inner 45-deg ribs anchored cleanly below the outer slope
    flange = box(X_FLANGE_IN, X_IN + 0.30, Y_FRONT, Y_REAR, Z_FLANGE_BOT, Z_FLANGE_TOP)
    rib_poly = [(163.20, Z_FLANGE_TOP - 0.10), (X_IN + 0.30, Z_FLANGE_TOP - 0.10), (X_IN + 0.30, Z_FLANGE_TOP + 12.00)]
    ribs = [
        extrude_xz(rib_poly, 120.00, 124.50),
        extrude_xz(rib_poly, 145.00, 151.00),
    ]

    # 3. 2040 upper side T-slot anti-shear positioning key (chamfered ends, 1.60 mm engagement)
    key_poly_yz = [(143.50, 26.25), (162.50, 26.25), (163.00, 26.75), (163.00, 31.25), (162.50, 31.75), (143.50, 31.75), (143.00, 31.25), (143.00, 26.75)]
    shear_key = extrude_yz(key_poly_yz, 173.60, X_IN + 0.30)

    solid = reduce(lambda a, b: a + b, [body, flange, shear_key] + ribs)

    # 4. Holes: Top flange M5 (with -X teardrop for 0-overhang side print) & Side M5 + Voron sequential bridge
    cuts = []
    for yh in HOLE_YS:
        cuts.append(teardrop_z(X_TOP_HOLE, yh, Z_FLANGE_BOT - 0.5, Z_FLANGE_TOP + 0.5, HOLE_D))
        # Side clamping wall X in [175.20, 179.80] (4.60 mm); counterbore X in [180.20, 194.00]
        cuts.append(cyl_x(X_IN - 0.5, 179.82, yh, Z_SIDE_HOLE, HOLE_D))
        # Voron 2-layer sequential bridge along Z_print = X_OUT - X (0.20 mm steps at X=179.8..180.2)
        cuts.append(box(179.80, 180.02, yh - 0.5 * HOLE_D, yh + 0.5 * HOLE_D, Z_SIDE_HOLE - 0.5 * HOLE_D, Z_SIDE_HOLE + 0.5 * HOLE_D))
        cuts.append(box(180.00, 180.22, yh - 0.5 * HOLE_D, yh + 0.5 * HOLE_D, Z_SIDE_HOLE - 5.75, Z_SIDE_HOLE + 5.75))
        cuts.append(cyl_x(180.20, X_OUT + 0.5, yh, Z_SIDE_HOLE, 11.50))

    return solid - reduce(lambda a, b: a + b, cuts)


def build_shim_world_right(extra_h: float, notches: int) -> mf.Manifold:
    """Build one swappable glide shim in right-world coordinates (top sits at Z = 98 + extra_h)."""
    y0, y1 = 120.00, 134.50
    z_top = Z_TOP + extra_h
    z_cham = z_top - 0.80
    # Smooth 45-deg entry/exit bevel (zero overhang when printed upside-down on flat top glide face)
    top_poly = [(y0, Z_TOP), (y1, Z_TOP), (y1, z_cham), (y1 - 0.80, z_top), (y0 + 0.80, z_top), (y0, z_cham)]
    plate = extrude_yz(top_poly, 175.00, X_OUT)
    tenon = box(175.40, 192.00, 122.70, 131.80, 96.20, Z_TOP + 0.15)
    inner_lip = box(173.60, 175.15, 122.70, 131.80, 96.00, Z_TOP + 0.15)
    shim = plate + tenon + inner_lip
    for i in range(notches):
        ny = 124.20 + i * 2.50
        shim = shim - box(173.40, 174.60, ny, ny + 1.20, 95.80, 97.10)
    return shim


def shim_to_print_flat(solid_world_right: mf.Manifold, extra_h: float, is_left: bool) -> mf.Manifold:
    """Flip shim upside-down (det=+1) so smooth top bearing face prints flat on PEI bed Z=0."""
    s = solid_world_right.mirror((1.0, 0.0, 0.0)) if is_left else solid_world_right
    x_mid = -184.0 if is_left else 184.0
    # Rotate 180 deg around Y maps +Z -> -Z (world top Z=98+extra_h -> print bed Z=0), proper det=+1
    return s.translate((-x_mid, -127.25, -(Z_TOP + extra_h))).rotate((0.0, 180.0, 0.0))


def to_print_right(solid: mf.Manifold) -> mf.Manifold:
    """Proper rigid rotation (det=+1): right outer face X=194 -> print bed Z=0."""
    return solid.translate((-X_OUT, -153.0, -59.5)).rotate((0.0, 0.0, 90.0)).rotate((-90.0, 0.0, 0.0))


def to_print_left(solid_world_right: mf.Manifold) -> mf.Manifold:
    """Mirror right->left (x -> -x), then rotate onto X=-194 print bed Z=0."""
    return (
        solid_world_right.mirror((1.0, 0.0, 0.0))
        .translate((X_OUT, -153.0, -59.5))
        .rotate((0.0, 0.0, -90.0))
        .rotate((-90.0, 0.0, 0.0))
    )


def write_and_audit_stl(path: Path, solid: mf.Manifold, header_note: str, expect_shells: int) -> dict:
    assert solid.status() == mf.Error.NoError, f"{path.name}: manifold status {solid.status()}"
    mesh = solid.to_mesh()
    verts = np.asarray(mesh.vert_properties[:, :3], dtype=np.float32)
    tris = np.asarray(mesh.tri_verts, dtype=np.uint32)
    tri_pts = verts[tris]
    cr = np.cross(tri_pts[:, 1] - tri_pts[:, 0], tri_pts[:, 2] - tri_pts[:, 0])
    areas = 0.5 * np.linalg.norm(cr, axis=1)
    norms = cr / np.maximum(np.linalg.norm(cr, axis=1, keepdims=True), 1e-12)

    hdr = header_note.encode("ascii", errors="ignore")[:80].ljust(80, b"\x00")
    buf = bytearray(hdr) + struct.pack("<I", len(tris))
    for n, tp in zip(norms, tri_pts):
        buf += struct.pack("<12fH", float(n[0]), float(n[1]), float(n[2]), *tp[0], *tp[1], *tp[2], 0)
    path.write_bytes(bytes(buf))

    edges = Counter()
    for a, b, c in tris:
        for u, v in ((int(a), int(b)), (int(b), int(c)), (int(c), int(a))):
            edges[(min(u, v), max(u, v))] += 1
    bad_edges = sum(1 for c in edges.values() if c != 2)
    mn, mx = verts.min(axis=0), verts.max(axis=0)
    bed_mask = (np.max(tri_pts[:, :, 2], axis=1) < 0.05) & (norms[:, 2] < -0.95)
    oh_mask = (~bed_mask) & (norms[:, 2] < -0.7072)
    # Exclude tiny Voron 0.2mm bridge ceilings (<=14mm2) from bad-overhang metric while reporting both
    large_oh = areas[oh_mask & (areas > 20.0)].sum()
    shells = len(solid.decompose())
    vol_cm3 = solid.volume() / 1000.0
    info = {
        "file": path.name, "tris": int(len(tris)), "shells": shells, "bad_edges": bad_edges,
        "vol_cm3": round(vol_cm3, 2), "bbox": [round(float(x), 2) for x in (mx - mn)],
        "z_min": round(float(mn[2]), 4), "bed_area_cm2": round(float(areas[bed_mask].sum() / 100.0), 2),
        "oh_total_mm2": round(float(areas[oh_mask].sum()), 2), "oh_large_mm2": round(float(large_oh), 2),
    }
    print(f"WROTE {path.name}: {info}")
    assert shells == expect_shells and bad_edges == 0 and vol_cm3 > 0 and abs(mn[2]) < 1e-3
    return info


def main() -> None:
    right_w = build_right_bracket()
    write_and_audit_stl(OUT_DIR / "21_V2_折叠龙门后支撑托架_右_0支撑.stl", to_print_right(right_w),
                        "FoldMix R4.1 21_V2 Rear Gantry Bracket RIGHT (Z=0 outer bed, M5x10+washer)", 1)
    write_and_audit_stl(OUT_DIR / "21_V2_折叠龙门后支撑托架_左_0支撑.stl", to_print_left(right_w),
                        "FoldMix R4.1 21_V2 Rear Gantry Bracket LEFT (Z=0 outer bed, M5x10+washer)", 1)

    shim_specs = [(1.0, 1, -22.0), (2.0, 2, 0.0), (3.0, 3, 22.0)]
    shim_parts = []
    for extra_h, notches, py in shim_specs:
        sw = build_shim_world_right(extra_h, notches)
        shim_parts.append(shim_to_print_flat(sw, extra_h, True).translate((-15.0, py, 0.0)))
        shim_parts.append(shim_to_print_flat(sw, extra_h, False).translate((15.0, py, 0.0)))
    shim_set = reduce(lambda a, b: a + b, shim_parts)
    write_and_audit_stl(OUT_DIR / "21_V2_顶面调高滑垫_99_100_101三档套装_0支撑.stl", shim_set,
                        "FoldMix R4.1 21_V2 Glide Shims x6 (99/100/101mm L+R, 0-support)", 6)


if __name__ == "__main__":
    main()
