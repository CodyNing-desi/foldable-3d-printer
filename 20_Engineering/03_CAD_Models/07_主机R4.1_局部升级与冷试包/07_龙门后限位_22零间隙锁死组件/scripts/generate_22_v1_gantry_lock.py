#!/usr/bin/env python3
"""Parametric generator for 22_V1 Zero-Play Rear Gantry Lock Kit (A/B/C, 0-support)."""
import math
import struct
from collections import Counter
from functools import reduce
from pathlib import Path

import manifold3d as mf
import numpy as np

OUT_DIR = Path(__file__).resolve().parent.parent
SEGMENTS = 48

# Right-rail symmetry centerline (Left & Right pieces are 100% identical)
XC = 165.00
TUNNEL_X = (159.50, 170.50)
TUNNEL_Z = (38.90, 47.00)
HOLE_D = 5.40


def box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> mf.Manifold:
    return mf.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def extrude_yz(poly_yz: list[tuple[float, float]], x0: float, x1: float) -> mf.Manifold:
    cs = mf.CrossSection([poly_yz])
    m = mf.Manifold.extrude(cs, x1 - x0)
    return m.rotate((90.0, 0.0, 0.0)).rotate((0.0, 0.0, 90.0)).translate((x0, 0.0, 0.0))


def teardrop_slot_x(x0: float, x1: float, yc0: float, yc1: float, zc: float, dia: float, peak_sign: int) -> mf.Manifold:
    """X-axis M5 slot with 45-deg roof peak toward peak_sign*Y (+1 for 22A, -1 for 22B)."""
    r = 0.5 * dia
    pts = []
    for i in range(SEGMENTS):
        ang = 2.0 * math.pi * i / SEGMENTS
        py, pz = r * math.cos(ang), r * math.sin(ang)
        if peak_sign < 0 and py < -r * math.sin(math.radians(45.0)):
            py = min(py, -(r * math.sqrt(2.0) - abs(pz)))
        elif peak_sign > 0 and py > r * math.sin(math.radians(45.0)):
            py = max(py, (r * math.sqrt(2.0) - abs(pz)))
        pts.append((py, zc + pz))
    if abs(yc1 - yc0) < 1e-4:
        return extrude_yz([(yc0 + py, pz) for py, pz in pts], x0, x1)
    parts = [
        extrude_yz([(yc0 + py, pz) for py, pz in pts], x0, x1),
        extrude_yz([(yc1 + py, pz) for py, pz in pts], x0, x1),
        box(x0, x1, yc0, yc1, zc - r, zc + r),
    ]
    return reduce(lambda a, b: a + b, parts)


def teardrop_slot_z(xc: float, yc0: float, yc1: float, z0: float, z1: float, dia: float, peak_sign: int) -> mf.Manifold:
    """Vertical world-Z slot with 45-deg roof peak toward peak_sign*Y."""
    r = 0.5 * dia
    pts = []
    for i in range(SEGMENTS):
        ang = 2.0 * math.pi * i / SEGMENTS
        px, py = r * math.cos(ang), r * math.sin(ang)
        if peak_sign < 0 and py < -r * math.sin(math.radians(45.0)):
            py = min(py, -(r * math.sqrt(2.0) - abs(px)))
        elif peak_sign > 0 and py > r * math.sin(math.radians(45.0)):
            py = max(py, (r * math.sqrt(2.0) - abs(px)))
        pts.append((xc + px, py))
    if abs(yc1 - yc0) < 1e-4:
        cs = mf.CrossSection([[(px, yc0 + py) for px, py in pts]])
        return mf.Manifold.extrude(cs, z1 - z0).translate((0.0, 0.0, z0))
    parts = [
        mf.Manifold.extrude(mf.CrossSection([[(px, yc0 + py) for px, py in pts]]), z1 - z0).translate((0.0, 0.0, z0)),
        mf.Manifold.extrude(mf.CrossSection([[(px, yc1 + py) for px, py in pts]]), z1 - z0).translate((0.0, 0.0, z0)),
        box(xc - r, xc + r, yc0, yc1, z0, z1),
    ]
    return reduce(lambda a, b: a + b, parts)


def build_22a_world() -> mf.Manifold:
    """Build 22A Rear Hard Stop Saddle (world: X[149.75,180.25], Y[90,118], Z[21,62]; prints Y=90 on bed)."""
    x0, x1 = 149.75, 180.25
    in_c, out_c = 154.75, 175.25  # 0.25mm per-side clearance to 2040 [155, 175]
    y_front, y_mid, y_rear = 90.00, 101.50, 118.00
    z_bot, z_deck_b, z_deck_t, z_bridge_t, z_top = 21.00, 39.10, 44.10, 47.00, 62.00

    cheek_l = box(x0, in_c, y_front, y_rear, z_bot, z_bridge_t)
    cheek_r = box(out_c, x1, y_front, y_rear, z_bot, z_bridge_t)
    top_deck = box(x0, x1, y_mid - 0.2, y_rear, z_deck_b, z_deck_t)
    buttress = box(x0, x1, y_front, y_mid, z_bridge_t - 0.2, z_top)
    bridge_base = box(x0, x1, y_front, y_mid, z_deck_b, z_bridge_t)

    # Outer 42-deg ribs + center rear top ramp tapering cleanly upward along Z_print = Y - 90
    rib_poly = [(y_mid - 0.2, z_deck_t - 0.2), (y_rear, z_deck_t - 0.2), (y_rear, z_bridge_t), (y_mid, z_top), (y_mid - 0.2, z_top)]
    rib_l = extrude_yz(rib_poly, x0, 158.00)
    rib_r = extrude_yz(rib_poly, 172.00, x1)

    # T-slot anti-shear key with 45-deg front lead-in ramp (CCW in Y,Z so Z_print = Y - 90 has 0 overhang)
    key_poly = [(103.50, z_deck_b + 0.1), (106.20, 36.40), (118.00, 36.40), (118.00, z_deck_b + 0.1)]
    key = extrude_yz(key_poly, 162.30, 167.70)

    solid = reduce(lambda a, b: a + b, [cheek_l, cheek_r, top_deck, buttress, bridge_base, rib_l, rib_r, key])

    # Single-piece pentagonal tunnel profile (eliminates coplanar junction lip)
    tx0, tx1 = TUNNEL_X
    txm = 0.5 * (tx0 + tx1)
    tunnel_poly = [(tx0, y_front - 0.5), (tx1, y_front - 0.5), (tx1, 101.00), (txm, 101.00 + 0.5 * (tx1 - tx0)), (tx0, 101.00)]
    tunnel = mf.Manifold.extrude(mf.CrossSection([tunnel_poly]), TUNNEL_Z[1] - TUNNEL_Z[0]).translate((0.0, 0.0, TUNNEL_Z[0]))

    cuts = [
        tunnel,
        teardrop_slot_z(XC, 107.50, 110.50, z_deck_b - 0.5, z_deck_t + 0.5, HOLE_D, peak_sign=+1),
        teardrop_slot_x(x0 - 0.5, x1 + 0.5, 96.50, 99.50, 29.00, HOLE_D, peak_sign=+1),
        teardrop_slot_x(x0 - 0.5, x1 + 0.5, 109.50, 112.50, 29.00, HOLE_D, peak_sign=+1),
    ]
    return solid - reduce(lambda a, b: a + b, cuts)


def build_22b_world() -> mf.Manifold:
    """Build 22B Front Sliding Jackscrew Clamp (world: X[149.70,180.30], Y[-24,+3], Z[21,65]; prints Y=3 on bed)."""
    x0, x1 = 149.70, 180.30
    in_c, out_c = 154.70, 175.30  # 0.30mm easy-slide clearance per side
    y_front, y_tower_f, y_rear = -24.00, -13.00, 3.00
    z_bot, z_bridge_b, z_bridge_t, z_top = 21.00, 47.00, 51.00, 65.00

    cheek_l = box(x0, in_c, y_front, y_rear, z_bot, z_bridge_b)
    cheek_r = box(out_c, x1, y_front, y_rear, z_bot, z_bridge_b)
    # Bridge & jackscrew tower share Y[-13,+3] so Y[-24,-13] stays open for thumb-knob finger clearance
    bridge = box(x0, x1, y_tower_f, y_rear, z_bridge_b - 0.2, z_bridge_t)
    tower = box(x0, x1, y_tower_f, y_rear, z_bridge_t - 0.2, z_top)

    solid = reduce(lambda a, b: a + b, [cheek_l, cheek_r, bridge, tower])

    zc_js = 57.50
    js_bore = mf.Manifold.cylinder(20.0, 2.75, 2.75, SEGMENTS).rotate((-90.0, 0.0, 0.0)).translate((XC, y_tower_f - 1.5, zc_js))

    nut_y0, nut_y1 = -8.00, -3.50
    nut_z0, nut_z1 = zc_js - 4.18, z_top + 0.5
    nut_poly = [(-4.18, nut_y1), (-4.18, nut_y0), (0.0, nut_y0 - 4.18), (4.18, nut_y0), (4.18, nut_y1)]
    nut_slot = mf.Manifold.extrude(mf.CrossSection([nut_poly]), nut_z1 - nut_z0).translate((XC, 0.0, nut_z0))

    cuts = [
        box(TUNNEL_X[0], TUNNEL_X[1], y_tower_f - 0.5, y_rear + 0.5, TUNNEL_Z[0], TUNNEL_Z[1]),
        teardrop_slot_x(x0 - 0.5, x1 + 0.5, -18.00, -18.00, 29.00, HOLE_D, peak_sign=-1),
        teardrop_slot_x(x0 - 0.5, x1 + 0.5, -3.00, -3.00, 29.00, HOLE_D, peak_sign=-1),
        js_bore,
        nut_slot,
    ]
    return solid - reduce(lambda a, b: a + b, cuts)


def build_22c_print() -> mf.Manifold:
    """Build 22C Ø16mm Press-Fit Thumb-Knob Cap for DIN912 M5 socket head (Ø8.5x5mm) + 4mm hex access."""
    h_tot = 9.00
    c_bot = mf.Manifold.cylinder(0.80, 7.20, 8.00, SEGMENTS)
    c_mid = mf.Manifold.cylinder(h_tot - 1.60, 8.00, 8.00, SEGMENTS).translate((0.0, 0.0, 0.80))
    c_top = mf.Manifold.cylinder(0.80, 8.00, 7.20, SEGMENTS).translate((0.0, 0.0, h_tot - 0.80))
    body = c_bot + c_mid + c_top

    cuts = []
    for k in range(10):
        ang = 2.0 * math.pi * k / 10.0
        fx, fy = 8.45 * math.cos(ang), 8.45 * math.sin(ang)
        cuts.append(mf.Manifold.cylinder(h_tot + 1.0, 1.20, 1.20, 24).translate((fx, fy, -0.5)))

    cuts.append(mf.Manifold.cylinder(5.50, 4.35, 4.35, SEGMENTS).translate((0.0, 0.0, 3.80)))
    cuts.append(mf.Manifold.cylinder(4.20, 2.25, 2.25, 32).translate((0.0, 0.0, -0.20)))
    return body - reduce(lambda a, b: a + b, cuts)


def to_print_front_face(solid_world: mf.Manifold, y_front: float) -> mf.Manifold:
    """Proper rigid rotation (det=+1): front flat face Y=y_front -> print bed Z=0, +Y -> +Z_print."""
    return solid_world.translate((-XC, -y_front, -21.00)).rotate((90.0, 0.0, 0.0)).rotate((0.0, 0.0, 180.0))


def to_print_rear_face(solid_world: mf.Manifold, y_rear: float) -> mf.Manifold:
    """Proper rigid rotation (det=+1): rear flat face Y=y_rear -> print bed Z=0, -Y -> +Z_print."""
    return solid_world.translate((-XC, -y_rear, -21.00)).rotate((-90.0, 0.0, 0.0))


def write_and_audit_stl(path: Path, solid: mf.Manifold, header_note: str) -> dict:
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
    oh_mask = (~bed_mask) & (np.min(tri_pts[:, :, 2], axis=1) > 0.25) & (norms[:, 2] < -0.7314)  # >47 deg from vertical
    oh_area = float(areas[oh_mask].sum())
    shells = len(solid.decompose())
    vol_cm3 = solid.volume() / 1000.0
    info = {
        "file": path.name, "tris": int(len(tris)), "shells": shells, "bad_edges": bad_edges,
        "vol_cm3": round(vol_cm3, 2), "bbox": [round(float(x), 2) for x in (mx - mn)],
        "z_min": round(float(mn[2]), 4), "bed_area_cm2": round(float(areas[bed_mask].sum() / 100.0), 2),
        "oh_gt47_mm2": round(oh_area, 2),
    }
    print(f"WROTE {path.name}: {info}")
    assert shells == 1 and bad_edges == 0 and vol_cm3 > 0 and abs(mn[2]) < 1e-3 and oh_area < 0.1, info
    return info


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    write_and_audit_stl(
        OUT_DIR / "22A_龙门后限位硬止挡_跨轨鞍座_0支撑.stl",
        to_print_front_face(build_22a_world(), 90.00),
        "FoldMix R4.1 22A Cross-Rail Rear Gantry Stop (symmetric L/R, 0-support)",
    )
    write_and_audit_stl(
        OUT_DIR / "22B_龙门前顶紧零间隙锁块_M5顶丝版_0支撑.stl",
        to_print_rear_face(build_22b_world(), 3.00),
        "FoldMix R4.1 22B Front Sliding M5 Jackscrew Clamp (symmetric L/R, 0-support)",
    )
    write_and_audit_stl(
        OUT_DIR / "22C_M5顶丝手拧旋钮帽_0支撑.stl",
        build_22c_print(),
        "FoldMix R4.1 22C Press-Fit M5 Socket-Head Thumb Knob (0-support)",
    )


if __name__ == "__main__":
    main()
