#!/usr/bin/env python3
"""Fold Mix R4.0 -> Dedicated Monolithic Creality Sprite Pro X-Carriage (06S)."""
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
CLIP_Z = 7.2
REAR_Z = 15.85
PLATE_HALF_W = 29.0
HOLE_D = 3.50
MIN_WALL_MM = 2.0
PETG_DENSITY = 1.27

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
RIB_XS = (-15.2, 10.8)


def box(x0, x1, y0, y1, z0, z1):
    return mf.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def cylinder(x, y, z0, z1, radius):
    return mf.Manifold.cylinder(z1 - z0, radius, radius, SEGMENTS).translate((x, y, z0))


def x_slot_solid(x, y, z0, z1, radius, half_slot):
    if half_slot <= 1e-6:
        return cylinder(x, y, z0, z1, radius)
    return cylinder(x - half_slot, y, z0, z1, radius) + cylinder(x + half_slot, y, z0, z1, radius) + box(x - half_slot, x + half_slot, y - radius, y + radius, z0, z1)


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
        f.write(b"Fold Mix Sprite Pro 06S Monolithic - manifold3d".ljust(80, b" "))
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
            pairs.append({"pair": f"{a['name']}__vs__{b['name']}", "effective_dist_mm": d,
                          "counterbore_wall_mm": d - 0.5 * (a["cbore_d"] + b["cbore_d"]), "through_hole_wall_mm": d - HOLE_D})
    minimum = min(pairs, key=lambda p: p["counterbore_wall_mm"])
    rib_gaps = [abs(rx - h["x"]) - 1.6 - (h["slot_x"] + h["cbore_d"] / 2)
                for rx in RIB_XS for h in holes if h["y"] - h["cbore_d"] / 2 <= 56.5]
    min_rib_gap = min(rib_gaps)
    min_mgn_gap = min(h["y"] - h["cbore_d"] / 2 - 15.5 for h in holes)
    return {
        "minimum_hole_pair": minimum,
        "min_rib_to_cbore_gap_mm": min_rib_gap,
        "min_cbore_to_mgn12h_gap_mm": min_mgn_gap,
        "pass": minimum["counterbore_wall_mm"] >= MIN_WALL_MM and min_rib_gap >= 1.0 and min_mgn_gap >= 10.0,
    }


def build_monolithic(ref, y_otl):
    rear_06 = ref ^ box(-60.0, 60.0, -60.0, 60.0, CLIP_Z, 50.0)
    plugs = [cylinder(x, 24.0, CLIP_Z, REAR_Z, 2.0) for x in (-17.0, 17.0)]
    y_bottom = y_otl + 26.5
    lower_flange = box(-PLATE_HALF_W, PLATE_HALF_W, 28.0, y_bottom, CLIP_Z, REAR_Z)
    ribs = [box(rx - 1.6, rx + 1.6, 19.0, 56.0, REAR_Z - 0.5, REAR_Z + 5.0) for rx in RIB_XS]
    body = union([rear_06] + plugs + [lower_flange] + ribs)

    holes = sprite_hole_layout(y_otl)
    cutters = []
    for h in holes:
        cutters.append(x_slot_solid(h["x"], h["y"], CLIP_Z - 0.1, REAR_Z + 0.1, HOLE_D / 2, h["slot_x"]))
        cutters.append(x_slot_solid(h["x"], h["y"], CLIP_Z + h["web"], REAR_Z + 0.2, h["cbore_d"] / 2, h["slot_x"]))
    hx, hy = X_OTL - CENTER_HEX_SP[0], y_otl - CENTER_HEX_SP[1]
    cutters.append(cylinder(hx, hy, CLIP_Z - 0.1, CLIP_Z + 1.5, 4.0))
    return body - union(cutters), y_bottom, holes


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


def add_section(ax, solid, plane, color, label):
    verts, tris = mesh_arrays(solid)
    ax.add_collection(LineCollection(section_segments(verts, tris, plane[0], plane[1]), colors=color, linewidths=0.75, label=label))


def make_audit(path, orig, print_solid, mgn_blk, sprite_env, tip, y_otl, a1, holes):
    fig = plt.figure(figsize=(18, 14), dpi=170)
    ax = fig.add_subplot(221, projection="3d")
    v, t = mesh_arrays(print_solid)
    ax.add_collection3d(Poly3DCollection(v[t], facecolor="#0ea5e9", edgecolor="#0f172a", linewidths=0.04))
    ax.set(xlabel="X mm", ylabel="Y mm", zlabel="Print Z mm", title="1  Export isometric (06S flat on Z=0, 0-support)")
    ax.set_xlim(v[:, 0].min(), v[:, 0].max()); ax.set_ylim(v[:, 1].min(), v[:, 1].max())
    ax.set_zlim(0, v[:, 2].max()); ax.view_init(25, -55)

    ax = fig.add_subplot(222, projection="3d")
    ax.add_collection3d(Poly3DCollection(v[t], facecolor="#38bdf8", edgecolor="#0f172a", linewidths=0.04))
    ax.set(xlabel="X mm", ylabel="Y mm", zlabel="Print Z mm", title="2  Rear view (MGN12H, belt tower, endstop tab, twin ribs)")
    ax.set_xlim(v[:, 0].min(), v[:, 0].max()); ax.set_ylim(v[:, 1].min(), v[:, 1].max())
    ax.set_zlim(0, v[:, 2].max()); ax.view_init(28, 130)

    ax = fig.add_subplot(223)
    add_section(ax, orig, (0, tip[0]), "#0284c7", "06S carriage")
    add_section(ax, mgn_blk, (0, tip[0]), "#475569", "MGN12H rail block")
    add_section(ax, sprite_env, (0, tip[0]), "#ea580c", "Sprite 84x54x83.5")
    ax.scatter(tip[1], tip[2], c="red", s=34, zorder=5, label=f"Nozzle (below06={tip[1]-29:.1f})")
    ax.axvline(29.0 + a1, color="#15803d", ls="--", lw=1.2, label=f"PEI bed (A1={a1:.1f}, Y={29+a1:.1f})")
    ax.set(xlabel="Y_06 mm (down +)", ylabel="Z_06 mm", title=f"3  YZ section at X={tip[0]:.1f} | -13.5 mm closer vs adapter")
    ax.axis("equal"); ax.autoscale(); ax.legend(loc="lower left"); ax.grid(alpha=0.25)

    ax = fig.add_subplot(224)
    add_section(ax, orig, (2, CLIP_Z + 0.1), "#0284c7", "Front face")
    for mx, my in MGN12H_HOLES:
        ax.add_patch(plt.Circle((mx, my), 3.4, fill=False, ec="#475569", lw=0.9))
        ax.plot(mx, my, "+", c="#475569")
    for h in holes:
        ax.add_patch(plt.Circle((h["x"], h["y"]), h["cbore_d"] / 2, fill=False, ec="#ea580c", ls="--", lw=0.9))
        ax.plot(h["x"], h["y"], "+", c="#ea580c")
        ax.text(h["x"], h["y"] + 1.2, h["name"], fontsize=7, ha="center", color="#9a3412")
    for rx in RIB_XS:
        ax.add_patch(plt.Rectangle((rx - 1.6, 19.0), 3.2, 37.0, fill=False, ec="#0f766e", ls=":", lw=0.9))
    hx, hy = X_OTL - CENTER_HEX_SP[0], y_otl - CENTER_HEX_SP[1]
    ax.add_patch(plt.Circle((hx, hy), 4.0, fill=False, ec="#7c3aed", ls=":", lw=1.0))
    ax.set(xlabel="X mm", ylabel="Y_06 mm (down +)", title="4  Hole & rib map | gray=MGN12H, orange=Sprite 6-hole, teal=ribs")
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
    print(f"06S: Y_OTL={y_otl:.2f}, nozzle_below_06={nozzle_below_06:.2f} (A1={args.a1:.1f}, margin={nozzle_below_06-args.a1:+.1f} mm)")
    print(f"min_hole_wall={walls['minimum_hole_pair']['counterbore_wall_mm']:.3f} mm; min_rib_gap={walls['min_rib_to_cbore_gap_mm']:.3f} mm; mgn_gap={walls['min_cbore_to_mgn12h_gap_mm']:.2f} mm")
    if not walls["pass"]:
        raise SystemExit("REFUSED: hole-wall or rib-clearance gate failed")

    ref = read_stl(REF_PATH)
    orig, y_bottom, holes = build_monolithic(ref, y_otl)
    mgn_blk = box(-22.7, 22.7, -11.5, 15.5, REAR_Z + 1e-3, REAR_Z + 13.0)
    sprite_env = box(X_OTL - 33.0, X_OTL + 51.0, y_otl - 26.0, y_otl + 57.5, CLIP_Z - 54.0, CLIP_Z)
    tip = np.array([X_OTL - NOZZLE_SP[0], y_otl - NOZZLE_SP[1], CLIP_Z - 21.5])
    collisions = {
        "carriage_vs_mgn12h_mm3": round(abs(float((orig ^ mgn_blk).volume())), 6),
        "carriage_vs_sprite_mm3": round(abs(float((orig ^ sprite_env).volume())), 6),
    }
    collisions = {k: (0.0 if v < 1e-5 else v) for k, v in collisions.items()}
    print("collision_volume_mm3=" + json.dumps(collisions))
    if any(collisions.values()):
        raise SystemExit("REFUSED: 3D boolean collision detected")

    print_solid = orig.translate((0.0, 0.0, -CLIP_Z))
    facts = mesh_facts(print_solid)
    if not (facts["status"] == "NoError" and facts["non_manifold_edges"] == 0 and facts["connected_components"] == 1 and abs(facts["bed_min_z_mm"]) < 1e-5):
        raise SystemExit("REFUSED: mesh gate failed")
    print(json.dumps(facts, ensure_ascii=False, indent=2))
    if args.check_only:
        print("CHECK_ONLY_PASS: no files written")
        return

    stl_path = ROOT / "01_兜底方案与参考件" / f"06S_SpritePro_专用一体滑车_A1_{args.a1:g}mm.stl"
    write_stl(stl_path, print_solid)
    make_audit(ROOT / "03_审计报告与视图" / "audit_monolithic_views.png", orig, print_solid, mgn_blk, sprite_env, tip, y_otl, args.a1, holes)
    report = {
        "inputs": vars(args) | {"y_otl_mm": y_otl, "y_bottom_mm": y_bottom, "nozzle_below_06_mm": nozzle_below_06, "nozzle_x_offset_mm": X_OTL - NOZZLE_SP[0]},
        "reference_sha256": hashlib.sha256(REF_PATH.read_bytes()).hexdigest(),
        "hole_wall_audit": walls,
        "collision_volume_mm3": collisions,
        "mesh": facts,
        "screw_list": {"MGN12H_front": "existing 4x M3 screws", "o_TL_TR_motor_LR": "4x M3x8 (3.2 / 2.8 mm into 4.0 / 3.5 mm holes)", "o_BL_BR": "2x M3x16 (11.0 mm into 18/20 mm holes)"},
        "overall_pass": True,
    }
    (ROOT / "03_审计报告与视图" / "audit_monolithic_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"WROTE {stl_path.name}, audit_monolithic_views.png, audit_monolithic_report.json")


if __name__ == "__main__":
    main()
