#!/usr/bin/env python3
"""Fold Mix R4.0 -> Creality Sprite Pro (Ender-3 S1 bare-head 6-hole) adapter."""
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
from matplotlib.collections import LineCollection
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT = Path(__file__).resolve().parent.parent
_UPSTREAM_06 = ROOT.parent / "03_主机R4.0改_路线1与免烙铁V3/01_最终打印件_STL/06_X滑车一体快换背板.stl"
REF_PATH = _UPSTREAM_06 if _UPSTREAM_06.exists() else (ROOT / "01_兜底方案与参考件/06_backplate.stl")

SEGMENTS = 96
BACK_Z = 7.2
FRONT_PLATE_T = 5.0
FLANGE_TOTAL_T = 8.5
PLATE_HALF_W = 29.0
CBORE_06_D = 6.4
CBORE_06_DEPTH = 3.3
BRIDGE_T = 0.20
HOLE_D = 3.50
MIN_WALL_MM = 2.0
PETG_DENSITY = 1.27

# Measured 2026-12-14 on physical bare-head (back view: o_TL=(0,0), +X right, +Z up).
# BL/BR are least-squares fitted from M1-A1/A2/A3 distances (max residual 0.071 mm).
SPRITE_HOLES_SP = [
    {"name": "o_TL", "x_sp": 0.000, "z_sp": 0.000, "depth": 4.0, "web": 4.8, "cbore_d": 6.8, "slot_x": 0.0, "screw": "M3x8"},
    {"name": "o_TR", "x_sp": 12.500, "z_sp": 0.000, "depth": 4.0, "web": 4.8, "cbore_d": 6.8, "slot_x": 0.0, "screw": "M3x8"},
    {"name": "o_BL", "x_sp": -0.525, "z_sp": -18.434, "depth": 18.0, "web": 5.0, "cbore_d": 7.2, "slot_x": 0.4, "screw": "M3x16"},
    {"name": "o_BR", "x_sp": 13.936, "z_sp": -18.387, "depth": 20.0, "web": 5.0, "cbore_d": 7.2, "slot_x": 0.4, "screw": "M3x16"},
    {"name": "o_motor_R", "x_sp": -9.500, "z_sp": 2.500, "depth": 3.5, "web": 5.2, "cbore_d": 7.2, "slot_x": 0.4, "screw": "M3x8"},
    {"name": "o_motor_L", "x_sp": -30.000, "z_sp": 2.500, "depth": 3.5, "web": 5.2, "cbore_d": 7.2, "slot_x": 0.4, "screw": "M3x8"},
]
CENTER_HEX_SP = (6.25, -9.25)
NOZZLE_SP = (13.500, -58.500)
X_OTL = -9.0  # Centers 84 mm Sprite body symmetrically on X_06 = 0 (nozzle X_offset = -22.5 mm)
RIB_XS = (-15.2, 10.8)


def box(x0, x1, y0, y1, z0, z1):
    return mf.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def cylinder(x, y, z0, z1, radius):
    return mf.Manifold.cylinder(z1 - z0, radius, radius, SEGMENTS).translate((x, y, z0))


def x_slot_solid(x, y, z0, z1, radius, half_slot):
    if half_slot <= 1e-6:
        return cylinder(x, y, z0, z1, radius)
    c1 = cylinder(x - half_slot, y, z0, z1, radius)
    c2 = cylinder(x + half_slot, y, z0, z1, radius)
    mid = box(x - half_slot, x + half_slot, y - radius, y + radius, z0, z1)
    return c1 + c2 + mid


def union(parts):
    return reduce(lambda a, b: a + b, parts)


def read_stl(path):
    data = path.read_bytes()
    count = struct.unpack_from("<I", data, 80)[0]
    dtype = np.dtype([("normal", "<f4", (3,)), ("vertices", "<f4", (3, 3)), ("attr", "<u2")])
    triangles = np.frombuffer(data, dtype=dtype, offset=84, count=count)["vertices"]
    vertices, inverse = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
    mesh = mf.Mesh(vert_properties=vertices.astype(np.float32),
                   tri_verts=inverse.reshape(-1, 3).astype(np.uint32))
    return mf.Manifold(mesh)


def mesh_arrays(solid):
    mesh = solid.to_mesh()
    return np.asarray(mesh.vert_properties[:, :3]), np.asarray(mesh.tri_verts)


def write_stl(path, solid):
    vertices, triangles = mesh_arrays(solid)
    tri = vertices[triangles]
    normals = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    lengths = np.linalg.norm(normals, axis=1)
    normals /= np.maximum(lengths[:, None], 1e-20)
    dtype = np.dtype([("normal", "<f4", (3,)), ("vertices", "<f4", (3, 3)), ("attr", "<u2")])
    records = np.zeros(len(triangles), dtype=dtype)
    records["normal"] = normals
    records["vertices"] = tri
    with path.open("wb") as stream:
        stream.write(b"Fold Mix Sprite Pro 6-Hole - manifold3d".ljust(80, b" "))
        stream.write(struct.pack("<I", len(triangles)))
        stream.write(records.tobytes())


def mesh_facts(solid):
    vertices, triangles = mesh_arrays(solid)
    edges = np.sort(np.vstack((triangles[:, [0, 1]], triangles[:, [1, 2]], triangles[:, [2, 0]])), axis=1)
    _, counts = np.unique(edges, axis=0, return_counts=True)
    parent = np.arange(len(vertices))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b in edges:
        parent[root(a)] = root(b)
    components = len({root(i) for i in range(len(vertices))})
    bbox = np.array(solid.bounding_box())
    volume = float(solid.volume())
    return {
        "status": str(solid.status()).split(".")[-1],
        "bbox_mm": bbox.tolist(),
        "size_mm": (bbox[3:] - bbox[:3]).tolist(),
        "volume_mm3": volume,
        "petg_100_percent_g": volume / 1000 * PETG_DENSITY,
        "petg_40_percent_geometric_g": volume / 1000 * PETG_DENSITY * 0.4,
        "triangles": len(triangles),
        "non_manifold_edges": int(np.sum(counts != 2)),
        "connected_components": components,
        "bed_min_z_mm": float(vertices[:, 2].min()),
    }


def hole_centers(ref_vertices, nominal):
    result = []
    for x, y in nominal:
        radius = np.linalg.norm(ref_vertices[:, :2] - [x, y], axis=1)
        points = ref_vertices[(np.abs(radius - 1.75) < 0.002) &
                              (ref_vertices[:, 2] >= 7.19) & (ref_vertices[:, 2] <= 27.23)]
        matrix = np.c_[2 * points[:, 0], 2 * points[:, 1], np.ones(len(points))]
        fit = np.linalg.lstsq(matrix, (points[:, :2] ** 2).sum(axis=1), rcond=None)[0]
        result.append({"nominal_xy": [x, y], "measured_xy": fit[:2].tolist(),
                       "error_mm": float(np.linalg.norm(fit[:2] - [x, y])), "sample_vertices": len(points)})
    return result


def compute_y_otl(a1, clearance):
    # Ensure motor rear counterbores clear 06 bottom (Y=29.0) AND nozzle clears PEI by >= clearance
    return max(36.5, 29.0 + a1 + clearance - (-NOZZLE_SP[1]))


def hole_layout(y_otl):
    mount06 = [{"name": f"06_{i}", "x": x, "y": y, "cbore_d": CBORE_06_D, "slot_x": 0.0}
               for i, (x, y) in enumerate(((-17.0, -20.0), (17.0, -20.0), (-17.0, 24.0), (17.0, 24.0)), 1)]
    sprite = []
    for h in SPRITE_HOLES_SP:
        sprite.append(dict(h, x=X_OTL - h["x_sp"], y=y_otl - h["z_sp"]))
    return mount06, sprite


def hole_wall_audit(y_otl):
    mount06, sprite = hole_layout(y_otl)
    all_holes = [("06", h) for h in mount06] + [("sprite", h) for h in sprite]
    pairs = []
    for idx, (g1, a) in enumerate(all_holes):
        for g2, b in all_holes[idx + 1:]:
            if g1 == "06" and g2 == "06":
                continue
            dx = max(0.0, abs(a["x"] - b["x"]) - (a["slot_x"] + b["slot_x"]))
            dy = abs(a["y"] - b["y"])
            eff_dist = math.hypot(dx, dy)
            cb_wall = eff_dist - 0.5 * (a["cbore_d"] + b["cbore_d"])
            th_wall = eff_dist - HOLE_D
            pairs.append({"pair": f"{a['name']}__vs__{b['name']}", "effective_dist_mm": eff_dist,
                          "counterbore_wall_mm": cb_wall, "through_hole_wall_mm": th_wall})
    minimum = min(pairs, key=lambda p: p["counterbore_wall_mm"])
    rib_clearances = []
    for rx in RIB_XS:
        for h in sprite:
            if h["y"] - h["cbore_d"] / 2 <= 43.0:
                gap = abs(rx - h["x"]) - 1.6 - (h["slot_x"] + h["cbore_d"] / 2)
                rib_clearances.append({"rib_x": rx, "hole": h["name"], "gap_mm": gap})
    min_rib_gap = min(r["gap_mm"] for r in rib_clearances)
    return {
        "minimum_hole_pair": minimum,
        "min_rib_to_cbore_gap_mm": min_rib_gap,
        "required_counterbore_wall_mm": MIN_WALL_MM,
        "pass": minimum["counterbore_wall_mm"] >= MIN_WALL_MM and minimum["through_hole_wall_mm"] >= MIN_WALL_MM and min_rib_gap >= 1.0,
    }


def build_06_gauge(slot_width):
    body = box(-slot_width / 2, slot_width / 2, -29.0, 29.0, 0.0, 4.0)
    outline = [(-1.0, 28.8), (1.0, 28.8), (1.0, 31.0), (3.0, 31.0), (0.0, 34.0), (-3.0, 31.0), (-1.0, 31.0)]
    arrow = mf.CrossSection([outline]).extrude(4.0)
    cutters = [cylinder(x, y, -0.1, 4.1, 1.75) for x, y in ((-17.0, -20.0), (17.0, -20.0), (-17.0, 24.0), (17.0, 24.0))]
    return (body + arrow) - union(cutters)


def build_6hole_gauge(y_otl):
    _, sprite = hole_layout(y_otl)
    y_min, y_max = y_otl - 6.0, y_otl + 26.0
    plate = box(-PLATE_HALF_W, PLATE_HALF_W, y_min, y_max, 0.0, 5.0)
    # Upward (-Y_06) orientation arrow on top edge (CCW winding for manifold3d)
    top_tab = mf.CrossSection([[(-3.0, y_min + 0.2), (0.0, y_min - 3.5), (3.0, y_min + 0.2)]]).extrude(5.0)
    cutters = [x_slot_solid(h["x"], h["y"], -0.1, 5.1, HOLE_D / 2, h["slot_x"]) for h in sprite]
    hx, hy = X_OTL - CENTER_HEX_SP[0], y_otl - CENTER_HEX_SP[1]
    cutters.append(cylinder(hx, hy, -0.1, 5.1, 4.25))
    solid = (plate + top_tab) - union(cutters)
    return solid.translate((0.0, -0.5 * (y_min + y_max), 0.0))


def build_adapter(args, y_otl):
    boss_front = BACK_Z - args.boss_t
    front_z = boss_front - FRONT_PLATE_T
    flange_back = front_z + FLANGE_TOTAL_T
    y_bottom = y_otl + 26.5

    boss = box(-args.slot_width / 2, args.slot_width / 2, -28.5, 29.0, boss_front, BACK_Z)
    front_plate = box(-PLATE_HALF_W, PLATE_HALF_W, -28.5, y_bottom, front_z, boss_front)
    lower_core = box(-args.slot_width / 2, args.slot_width / 2, 29.0, y_bottom, boss_front, flange_back)
    lower_wings = box(-PLATE_HALF_W, PLATE_HALF_W, 30.2, y_bottom, boss_front, flange_back)
    ribs = []
    for rx in RIB_XS:
        for idx in range(10):
            y0 = 29.0 + idx * 1.3
            z_top = BACK_Z - idx * ((BACK_Z - flange_back) / 10.0)
            ribs.append(box(rx - 1.6, rx + 1.6, y0, y0 + 1.3, flange_back, z_top))
    body = union([boss, front_plate, lower_core, lower_wings] + ribs)

    mount06, sprite = hole_layout(y_otl)
    cutters = []
    for h in mount06:
        cutters.append(cylinder(h["x"], h["y"], front_z - 0.1, front_z + CBORE_06_DEPTH, CBORE_06_D / 2))
        cutters.append(cylinder(h["x"], h["y"], front_z + CBORE_06_DEPTH + BRIDGE_T, BACK_Z + 0.1, HOLE_D / 2))
    for h in sprite:
        cutters.append(x_slot_solid(h["x"], h["y"], front_z - 0.1, flange_back + 0.1, HOLE_D / 2, h["slot_x"]))
        cutters.append(x_slot_solid(h["x"], h["y"], front_z + h["web"], flange_back + 0.1, h["cbore_d"] / 2, h["slot_x"]))
    hx, hy = X_OTL - CENTER_HEX_SP[0], y_otl - CENTER_HEX_SP[1]
    cutters.append(cylinder(hx, hy, front_z - 0.1, front_z + 1.5, 4.0))
    return body - union(cutters), front_z, flange_back, y_bottom, len(ribs)


def sprite_envelope(y_otl, front_z):
    # M2 offsets_L_R_front_top = [51, 33, 54, 26], bbox = [84, 56, 83.5] relative to o_TL
    body = box(X_OTL - 33.0, X_OTL + 51.0, y_otl - 26.0, y_otl + 57.5, front_z - 54.0, front_z)
    tip = np.array([X_OTL - NOZZLE_SP[0], y_otl - NOZZLE_SP[1], front_z - 21.5])
    return body, tip


def collision_volume(a, b):
    value = abs(float((a ^ b).volume()))
    return 0.0 if value < 1e-6 else value


def section_segments(vertices, triangles, axis, value):
    distances = vertices[:, axis] - value
    segments = []
    for tri in triangles:
        points = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            di, dj = distances[tri[i]], distances[tri[j]]
            if (di < 0 < dj) or (dj < 0 < di):
                points.append(vertices[tri[i]] + (vertices[tri[j]] - vertices[tri[i]]) * (-di / (dj - di)))
        if len(points) == 2:
            segments.append(np.delete(np.array(points), axis, axis=1))
    return segments


def add_section(axis, solid, plane, color, label):
    vertices, triangles = mesh_arrays(solid)
    segments = section_segments(vertices, triangles, plane[0], plane[1])
    axis.add_collection(LineCollection(segments, colors=color, linewidths=0.65, label=label))


def make_audit(path, adapter_orig, adapter_print, ref, sprite, tip, y_otl, front_z, a1, args):
    fig = plt.figure(figsize=(18, 14), dpi=180)
    ax = fig.add_subplot(221, projection="3d")
    verts, tris = mesh_arrays(adapter_print)
    ax.add_collection3d(Poly3DCollection(verts[tris], facecolor="#78a6c8", edgecolor="#203040", linewidths=0.04))
    ax.set(xlabel="X mm", ylabel="Y_stl mm", zlabel="Print Z mm", title="1  Export isometric | 6-hole bare-head adapter")
    ax.set_xlim(verts[:, 0].min(), verts[:, 0].max())
    ax.set_ylim(verts[:, 1].min(), verts[:, 1].max())
    ax.set_zlim(verts[:, 2].min(), verts[:, 2].max())
    ax.view_init(26, -55)

    ax = fig.add_subplot(222)
    add_section(ax, ref, (1, 10.0), "#555555", "06 STL")
    add_section(ax, adapter_orig, (1, 10.0), "#087ea4", "Adapter")
    add_section(ax, sprite, (1, 10.0), "#dd7e25", "Sprite 84x54x83.5")
    ax.axvline(0, color="red", ls="--", lw=0.8)
    ax.set(xlabel="X mm", ylabel="Z_06 mm", title="2  XZ section at Y=10 | boss fit & cross-wall clearance")
    ax.axis("equal"); ax.autoscale(); ax.legend(loc="lower right"); ax.grid(alpha=0.2)

    ax = fig.add_subplot(223)
    add_section(ax, ref, (0, tip[0]), "#555555", "06 STL")
    add_section(ax, adapter_orig, (0, tip[0]), "#087ea4", "Adapter")
    add_section(ax, sprite, (0, tip[0]), "#dd7e25", "Sprite envelope")
    ax.scatter(tip[1], tip[2], c="red", s=32, zorder=5, label=f"Nozzle tip (below06={tip[1]-29:.1f})")
    ax.axvline(29.0 + a1, color="#15803d", ls="--", lw=1.2, label=f"PEI bed (A1={a1:.1f}, Y={29+a1:.1f})")
    ax.set(xlabel="Y_06 mm (down +)", ylabel="Z_06 mm", title=f"3  YZ section at X={tip[0]:.1f} | nozzle vs PEI bed")
    ax.axis("equal"); ax.autoscale(); ax.legend(loc="lower left"); ax.grid(alpha=0.2)

    ax = fig.add_subplot(224)
    add_section(ax, adapter_orig, (2, front_z + 0.1), "#087ea4", "Front face slice")
    mount06, sprite_holes = hole_layout(y_otl)
    for h in mount06:
        ax.add_patch(plt.Circle((h["x"], h["y"]), h["cbore_d"] / 2, fill=False, ec="#087ea4", lw=0.9))
        ax.plot(h["x"], h["y"], "+", c="#087ea4")
    for h in sprite_holes:
        ax.add_patch(plt.Circle((h["x"], h["y"]), h["cbore_d"] / 2, fill=False, ec="#dd7e25", ls="--", lw=0.9))
        ax.plot(h["x"], h["y"], "+", c="#dd7e25")
        ax.text(h["x"], h["y"] + 1.2, h["name"], fontsize=7, ha="center", color="#9a3412")
    hx, hy = X_OTL - CENTER_HEX_SP[0], y_otl - CENTER_HEX_SP[1]
    ax.add_patch(plt.Circle((hx, hy), 4.0, fill=False, ec="#7c3aed", ls=":", lw=1.0))
    ax.set(xlabel="X mm", ylabel="Y_06 mm (down +)", title="4  Hole alignment | blue=06 front, orange=Sprite 6-hole rear")
    ax.invert_yaxis()
    ax.axis("equal"); ax.autoscale(); ax.grid(alpha=0.2)
    fig.tight_layout(); fig.savefig(path, bbox_inches="tight"); plt.close(fig)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--a1", type=float, default=55.0)
    parser.add_argument("--slot-width", type=float, default=51.8)
    parser.add_argument("--boss-t", type=float, default=8.5)
    parser.add_argument("--clearance", type=float, default=11.0)
    parser.add_argument("--check-only", action="store_true")
    return parser.parse_args()


def main():
    args = parse_args()
    y_otl = compute_y_otl(args.a1, args.clearance)
    ref = read_stl(REF_PATH)
    ref_vertices, _ = mesh_arrays(ref)
    walls = hole_wall_audit(y_otl)
    nozzle_below_06 = (y_otl - NOZZLE_SP[1]) - 29.0
    print(f"Y_OTL={y_otl:.3f}; nozzle_below_06={nozzle_below_06:.3f} (A1={args.a1:.1f}, margin={nozzle_below_06 - args.a1:+.1f} mm)")
    print(f"min_hole_wall={walls['minimum_hole_pair']['counterbore_wall_mm']:.3f} mm ({walls['minimum_hole_pair']['pair']}); min_rib_gap={walls['min_rib_to_cbore_gap_mm']:.3f} mm")
    if not walls["pass"]:
        raise SystemExit("REFUSED: hole-wall or rib-clearance gate failed")

    adapter, front_z, flange_back, y_bottom, rib_count = build_adapter(args, y_otl)
    sprite, tip = sprite_envelope(y_otl, front_z)
    collisions = {
        "adapter_vs_06_mm3": collision_volume(adapter, ref),
        "sprite_envelope_vs_06_mm3": collision_volume(sprite, ref),
    }
    mount06, sprite_holes = hole_layout(y_otl)
    alignment = hole_centers(ref_vertices, [(h["x"], h["y"]) for h in mount06])
    print("collision_volume_mm3=" + json.dumps(collisions))
    print("max_hole_center_error_mm=" + str(max(p["error_mm"] for p in alignment)))
    if any(collisions.values()) or max(p["error_mm"] for p in alignment) >= 0.05:
        raise SystemExit("REFUSED: collision or hole-alignment gate failed")

    gauge_06 = build_06_gauge(args.slot_width)
    gauge_6h = build_6hole_gauge(y_otl)
    adapter_print = adapter.translate((0.0, 0.0, -front_z))
    facts = {
        "gauge_06": mesh_facts(gauge_06),
        "gauge_6hole": mesh_facts(gauge_6h),
        "adapter": mesh_facts(adapter_print),
    }
    mesh_pass = all(
        f["status"] == "NoError" and f["non_manifold_edges"] == 0 and f["connected_components"] == 1
        and f["volume_mm3"] > 0 and abs(f["bed_min_z_mm"]) < 1e-5
        for f in facts.values()
    )
    if not mesh_pass:
        raise SystemExit("REFUSED: exported mesh gate failed")

    report = {
        "inputs": vars(args) | {"y_otl_mm": y_otl, "y_bottom_mm": y_bottom, "nozzle_below_06_mm": nozzle_below_06, "nozzle_x_offset_mm": X_OTL - NOZZLE_SP[0]},
        "sprite_holes_06_xy": [{k: h[k] for k in ("name", "x", "y", "depth", "web", "screw")} for h in sprite_holes],
        "reference_sha256": hashlib.sha256(REF_PATH.read_bytes()).hexdigest(),
        "hole_alignment": alignment,
        "hole_wall_audit": walls,
        "collision_volume_mm3": collisions,
        "meshes": facts,
        "rib_count": rib_count,
        "screw_engagement_mm": {
            "o_TL_o_TR_M3x8": "8.0 - 4.8_web = 3.2 mm into 4.0 mm hole (0.8 mm margin)",
            "o_motor_L_R_M3x8": "8.0 - 5.2_web = 2.8 mm into 3.5 mm hole (0.7 mm margin)",
            "o_BL_o_BR_M3x16": "16.0 - 5.0_web = 11.0 mm into 18/20 mm hole",
            "06_lower_M3x16": "16.0 - 10.0_web = 6.0 mm into 8.65 mm hole",
            "06_upper_M3x20": "20.0 - 10.0_web = 10.0 mm through + rear nut",
        },
        "overall_pass": True,
    }
    print(json.dumps(facts, ensure_ascii=False, indent=2))
    if args.check_only:
        print("CHECK_ONLY_PASS: no files written")
        return

    p_g06 = ROOT / "01_兜底方案与参考件" / "06A_SpritePro_06槽试配卡规_5min.stl"
    p_g6h = ROOT / "01_兜底方案与参考件" / "06C_SpritePro_裸头6孔试配薄片_5min.stl"
    p_adp = ROOT / "01_兜底方案与参考件" / f"06B_SpritePro_裸头6孔台阶下挂转接板_A1_{args.a1:g}mm.stl"
    write_stl(p_g06, gauge_06); write_stl(p_g6h, gauge_6h); write_stl(p_adp, adapter_print)
    make_audit(ROOT / "03_审计报告与视图" / "audit_views.png", adapter, adapter_print, ref, sprite, tip, y_otl, front_z, args.a1, args)
    (ROOT / "03_审计报告与视图" / "audit_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"WROTE {p_g06.name}, {p_adp.name}, {p_g6h.name}, audit_views.png, audit_report.json")


if __name__ == "__main__":
    main()
