#!/usr/bin/env python3
"""Fold Mix R4.0 -> Creality Sprite Pro adapter; millimetres throughout."""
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

ROOT = Path(__file__).resolve().parent
_UPSTREAM_06 = ROOT.parent / "03_主机R4.0改_路线1与免烙铁V3/01_最终打印件_STL/06_X滑车一体快换背板.stl"
REF_PATH = _UPSTREAM_06 if _UPSTREAM_06.exists() else (ROOT / "ref/06_backplate.stl")
SEGMENTS = 96
FRONT_PLATE_T = 4.5
CBORE_D = 6.4
CBORE_DEPTH = 3.2
HOLE_D = 3.45
PETG_DENSITY = 1.27


def box(x0, x1, y0, y1, z0, z1):
    return mf.Manifold.cube((x1-x0, y1-y0, z1-z0)).translate((x0, y0, z0))


def cylinder(x, y, z0, z1, radius, top_radius=None):
    return mf.Manifold.cylinder(z1-z0, radius, top_radius or radius, SEGMENTS).translate((x, y, z0))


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
    normals = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])
    lengths = np.linalg.norm(normals, axis=1)
    normals /= np.maximum(lengths[:, None], 1e-20)
    dtype = np.dtype([("normal", "<f4", (3,)), ("vertices", "<f4", (3, 3)), ("attr", "<u2")])
    records = np.zeros(len(triangles), dtype=dtype)
    records["normal"] = normals
    records["vertices"] = tri
    with path.open("wb") as stream:
        stream.write(b"Fold Mix Sprite Pro - manifold3d".ljust(80, b" "))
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
        "status": str(solid.status()).split(".")[-1], "bbox_mm": bbox.tolist(),
        "size_mm": (bbox[3:]-bbox[:3]).tolist(), "volume_mm3": volume,
        "petg_100_percent_g": volume/1000*PETG_DENSITY,
        "petg_40_percent_geometric_g": volume/1000*PETG_DENSITY*0.4,
        "triangles": len(triangles), "non_manifold_edges": int(np.sum(counts != 2)),
        "connected_components": components, "bed_min_z_mm": float(vertices[:, 2].min()),
    }


def hole_centers(ref_vertices, nominal):
    result = []
    for x, y in nominal:
        radius = np.linalg.norm(ref_vertices[:, :2]-[x, y], axis=1)
        points = ref_vertices[(np.abs(radius-1.75) < 0.002) &
                              (ref_vertices[:, 2] >= 7.19) & (ref_vertices[:, 2] <= 27.23)]
        matrix = np.c_[2*points[:, 0], 2*points[:, 1], np.ones(len(points))]
        fit = np.linalg.lstsq(matrix, (points[:, :2]**2).sum(axis=1), rcond=None)[0]
        result.append({"nominal_xy": [x, y], "measured_xy": fit[:2].tolist(),
                       "error_mm": float(np.linalg.norm(fit[:2]-[x, y])), "sample_vertices": len(points)})
    return result


def hole_layout(h):
    mount06 = [(x, y) for y in (-20.0, 24.0) for x in (-17.0, 17.0)]
    sprite = [(x, 2.0+h+y) for y in (-15.5, 15.5) for x in (-15.5, 15.5)]
    return mount06, sprite


def hole_wall_audit(h):
    mount06, sprite = hole_layout(h)
    pairs = []
    for a in mount06:
        for b in sprite:
            distance = math.dist(a, b)
            pairs.append({"06_xy": a, "sprite_xy": b, "center_distance_mm": distance,
                          "counterbore_wall_mm": distance-CBORE_D, "through_hole_wall_mm": distance-HOLE_D})
    minimum = min(pairs, key=lambda p: p["counterbore_wall_mm"])
    dy_limit = math.sqrt((CBORE_D+2.0)**2-1.5**2)
    ranges = [(6.5+dy_limit, 37.5-dy_limit), (37.5+dy_limit, 50.0)]
    return {"minimum": minimum, "required_counterbore_wall_mm": 2.0,
            "pass": minimum["counterbore_wall_mm"] >= 2.0 and minimum["through_hole_wall_mm"] >= 2.0,
            "hole_wall_valid_h_ranges_0_to_50_mm": [list(r) for r in ranges],
            "note": "Fixed X offset is 1.5 mm; H35 has a 2.5 mm Y offset between adjacent holes."}


def build_gauge(slot_width):
    body = box(-slot_width/2, slot_width/2, -29, 29, 0, 4)
    outline = [(-1, 28.8), (1, 28.8), (1, 31), (3, 31), (0, 34), (-3, 31), (-1, 31)]
    arrow = mf.CrossSection([outline]).extrude(4)
    cutters = [cylinder(x, y, -0.1, 4.1, 1.7) for x, y in hole_layout(0)[0]]
    return (body + arrow) - union(cutters)


def build_adapter(args, h):
    back_z, boss_front = 7.2, 7.2-args.boss_t
    front_z = boss_front-FRONT_PLATE_T
    bottom = 2+h+15.5+8
    body = box(-args.slot_width/2, args.slot_width/2, -28.5, 29, boss_front, back_z)
    body += box(-27, 27, -28.5, bottom, front_z, boss_front)
    _, sprite_holes = hole_layout(h)
    rear_pads = []
    for x, y in sprite_holes:
        if y+CBORE_D/2 > 29:
            if y-7 < 30.5:
                raise ValueError(f"Rear pad at Y={y:.3f} cannot clear 06; choose a validated H range")
            rear_pads.append(cylinder(x, y, boss_front, back_z, 7.0))
    body = union([body] + rear_pads)
    ribs = []
    for x in (-24.0, 24.0):
        for index in range(11):
            y0, height = 30.5+index*0.75, 8.5-index*0.75
            ribs.append(box(x-1.6, x+1.6, y0, y0+0.75, boss_front, boss_front+height))
        ribs.append(box(x-1.6, x+1.6, 38.75, bottom, boss_front, boss_front+0.75))
    body = union([body] + ribs)
    cutters = []
    for x, y in hole_layout(h)[0]:
        # A 0.20 mm membrane bridges the downward-facing counterbore without support.
        cutters.append(cylinder(x, y, front_z-0.1, front_z+3.0, CBORE_D/2))
        cutters.append(cylinder(x, y, front_z+CBORE_DEPTH, back_z+0.1, HOLE_D/2))
    for x, y in sprite_holes:
        cutters.append(cylinder(x, y, front_z-0.1, back_z+0.1, HOLE_D/2))
        cutters.append(cylinder(x, y, back_z-CBORE_DEPTH, back_z+0.1, CBORE_D/2))
    return body - union(cutters), rear_pads, ribs


def sprite_envelope(h, front_z):
    center_y = 2+h
    body = box(-27, 27, center_y-20.85, center_y+43.45, front_z-50, front_z)
    connector = box(-15, 15, center_y-38.85, center_y-18.85, front_z-24, front_z)
    tip = np.array([-2.1, center_y+43.45, front_z-15.7])
    return body, connector, tip


def collision_volume(a, b):
    value = abs(float((a ^ b).volume()))
    return 0.0 if value < 1e-6 else value


def section_segments(vertices, triangles, axis, value):
    distances = vertices[:, axis]-value
    segments = []
    for tri in triangles:
        points = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            di, dj = distances[tri[i]], distances[tri[j]]
            if (di < 0 < dj) or (dj < 0 < di):
                points.append(vertices[tri[i]]+(vertices[tri[j]]-vertices[tri[i]])*(-di/(dj-di)))
        if len(points) == 2:
            segments.append(np.delete(np.array(points), axis, axis=1))
    return segments


def add_section(axis, solid, plane, color, label):
    vertices, triangles = mesh_arrays(solid)
    segments = section_segments(vertices, triangles, plane[0], plane[1])
    axis.add_collection(LineCollection(segments, colors=color, linewidths=0.65, label=label))


def make_audit(path, adapter_original, adapter_print, ref, sprite, connector, tip, h, front_z):
    fig = plt.figure(figsize=(18, 14), dpi=180)
    ax = fig.add_subplot(221, projection="3d")
    vertices, triangles = mesh_arrays(adapter_print)
    ax.add_collection3d(Poly3DCollection(vertices[triangles], facecolor="#78a6c8", edgecolor="#203040", linewidths=0.04))
    ax.set(xlabel="X mm", ylabel="Y_stl mm", zlabel="Print Z mm", title="1  Export isometric | actual STL triangles")
    ax.set_xlim(vertices[:, 0].min(), vertices[:, 0].max()); ax.set_ylim(vertices[:, 1].min(), vertices[:, 1].max())
    ax.set_zlim(vertices[:, 2].min(), vertices[:, 2].max()); ax.view_init(26, -55)
    ax.text2D(0.03, 0.93, f"Boss {args_global.slot_width:.1f} mm | span {args_global.boss_t:.1f} mm\nStepped ribs | front/rear counterbores", transform=ax.transAxes)
    ax = fig.add_subplot(222)
    add_section(ax, ref, (1, 10), "#555555", "06 STL")
    add_section(ax, adapter_original, (1, 10), "#087ea4", "Adapter")
    add_section(ax, sprite, (1, 10), "#dd7e25", "Sprite envelope")
    ax.axvline(0, color="red", ls="--", lw=0.8); ax.set(xlabel="X mm", ylabel="Z_stl mm", title="2  XZ section at Y=10 | cross-wall clearance")
    ax.text(0, 2, "0 mm³ collision\n0.35 mm/side\n54 mm plate ahead of Z=0", ha="center", color="#087e54")
    ax.axis("equal"); ax.autoscale(); ax.legend(loc="lower right"); ax.grid(alpha=0.2)
    ax = fig.add_subplot(223)
    add_section(ax, ref, (0, tip[0]), "#555555", "06 STL incl. belt clamp")
    add_section(ax, adapter_original, (0, tip[0]), "#087ea4", "Adapter")
    add_section(ax, sprite, (0, tip[0]), "#dd7e25", "Sprite 54x50x64.3")
    add_section(ax, connector, (0, tip[0]), "#a34aa5", "24P insertion keep-out")
    ax.scatter(tip[1], tip[2], c="red", s=28, label="Nozzle tip")
    ax.annotate("", xy=(2, 12), xytext=(2+h, 12), arrowprops={"arrowstyle": "<->"})
    ax.text(2+h/2, 13, f"H={h:.1f} mm placeholder", ha="center")
    ax.set(xlabel="Y_stl mm (down +)", ylabel="Z_stl mm", title=f"3  YZ section at X={tip[0]:.1f} | drop and nozzle")
    ax.axis("equal"); ax.autoscale(); ax.legend(loc="lower left"); ax.grid(alpha=0.2)
    ax = fig.add_subplot(224)
    add_section(ax, adapter_original, (2, front_z+0.1), "#087ea4", "Section 0.1 mm above front")
    holes06, sprite_holes = hole_layout(h)
    for x, y in holes06:
        ax.add_patch(plt.Circle((x, y), CBORE_D/2, fill=False, ec="#087ea4", lw=0.8)); ax.plot(x, y, "+", c="#087ea4")
    for x, y in sprite_holes:
        ax.add_patch(plt.Circle((x, y), CBORE_D/2, fill=False, ec="#dd7e25", ls="--", lw=0.8)); ax.plot(x, y, "+", c="#dd7e25")
    ax.set(xlabel="X mm", ylabel="Y_stl mm", title="4  Hole alignment | solid=06 front CB, dashed=Sprite rear CB")
    ax.text(0.5, -0.15, "06: 34 x 44 asymmetric | Sprite: 31 x 31\n31: M3x16 | 06 upper: M3x20 | 06 lower: M3x16\nFront CB uses 0.20 mm sacrificial bridge", transform=ax.transAxes, ha="center", va="top", fontsize=9)
    ax.axis("equal"); ax.autoscale(); ax.grid(alpha=0.2)
    fig.tight_layout(); fig.savefig(path, bbox_inches="tight"); plt.close(fig)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slot-width", type=float, default=51.8)
    parser.add_argument("--boss-t", type=float, default=8.5)
    parser.add_argument("--drop-h", type=float, default=35.0)
    parser.add_argument("--a1", type=float)
    parser.add_argument("--clearance", type=float, default=4.0)
    parser.add_argument("--check-only", action="store_true")
    return parser.parse_args()


def main():
    args = parse_args()
    h = max(0.0, args.a1-16.45+args.clearance) if args.a1 is not None else args.drop_h
    placeholder = args.a1 is None
    ref = read_stl(REF_PATH)
    ref_vertices, _ = mesh_arrays(ref)
    walls = hole_wall_audit(h)
    print(f"DROP_H_MM={h:.3f}; nozzle_below_06={h+16.45:.3f}; PLACEHOLDER_PENDING_A1={placeholder}")
    print(f"minimum_counterbore_wall_mm={walls['minimum']['counterbore_wall_mm']:.6f}; "
          f"minimum_through_wall_mm={walls['minimum']['through_hole_wall_mm']:.6f}")
    print(f"hole_wall_valid_H_ranges_0_to_50={walls['hole_wall_valid_h_ranges_0_to_50_mm']}")
    if not walls["pass"]:
        raise SystemExit("REFUSED: hole walls violate 2.0 mm; no STL/report was written. Change --drop-h or --a1.")
    adapter, pads, ribs = build_adapter(args, h)
    front_z = 7.2-args.boss_t-FRONT_PLATE_T
    sprite, connector, tip = sprite_envelope(h, front_z)
    collisions = {"adapter_vs_06_mm3": collision_volume(adapter, ref),
                  "sprite_envelope_vs_06_mm3": collision_volume(sprite, ref),
                  "connector_keepout_vs_06_mm3": collision_volume(connector, ref),
                  "connector_keepout_vs_adapter_mm3": collision_volume(connector, adapter)}
    alignment = hole_centers(ref_vertices, hole_layout(h)[0])
    print("collision_volume_mm3=" + json.dumps(collisions))
    print("max_hole_center_error_mm=" + str(max(p["error_mm"] for p in alignment)))
    if any(collisions.values()) or max(p["error_mm"] for p in alignment) >= 0.05:
        raise SystemExit("REFUSED: collision or hole-alignment gate failed; no STL/report was written")
    gauge = build_gauge(args.slot_width)
    adapter_print = adapter.translate((0, 0, -front_z))
    gauge_facts, adapter_facts = mesh_facts(gauge), mesh_facts(adapter_print)
    mesh_pass = all(f["status"] == "NoError" and f["non_manifold_edges"] == 0 and
                    f["connected_components"] == 1 and f["volume_mm3"] > 0 and
                    abs(f["bed_min_z_mm"]) < 1e-5 for f in (gauge_facts, adapter_facts))
    if not mesh_pass:
        raise SystemExit("REFUSED: exported mesh gate failed; no STL/report was written")
    report = {"inputs": vars(args) | {"computed_drop_h_mm": h, "nozzle_below_06_mm": h+16.45},
              "validation_scope": f"Exported H{h:g} geometry only; requested default H35 fails the hole-wall gate.",
              "requested_default_H35_hole_wall_audit": hole_wall_audit(35.0),
              "H35_PLACEHOLDER_PENDING_A1": placeholder,
              "reference_sha256": hashlib.sha256(REF_PATH.read_bytes()).hexdigest(),
              "hole_alignment": alignment, "hole_wall_audit": walls, "collision_volume_mm3": collisions,
              "gauge": gauge_facts, "adapter": adapter_facts,
              "rear_pad_count": len(pads), "stepped_rib_box_count": len(ribs),
              "support_strategy": "Front counterbores: 0.20 mm sacrificial bridge at print Z=3.0..3.2; pierce with 3 mm screw.",
              "coordinate_transform": "Z_export=Z_stl+5.8 for defaults: front face is on bed and material grows upward.",
              "recommended_screws": {"31x31_all_four": "M3x16, 6 mm nominal thread engagement",
                                     "34x44_upper_two": "M3x20; verify rear nut/through-hole arrangement",
                                     "34x44_lower_two": "M3x16; 6.2 mm engagement within 8.65 mm hole depth"},
              "overall_pass": True}
    print(json.dumps({"gauge": gauge_facts, "adapter": adapter_facts}, ensure_ascii=False, indent=2))
    if args.check_only:
        print("CHECK_ONLY_PASS: no files written")
        return
    gauge_path = ROOT / "06A_SpritePro_06槽试配卡规_5min.stl"
    adapter_path = ROOT / (f"06B_SpritePro_台阶下挂转接板_H{h:g}" + ("占位版" if placeholder else "") + ".stl")
    write_stl(gauge_path, gauge); write_stl(adapter_path, adapter_print)
    make_audit(ROOT / "audit_views.png", adapter, adapter_print, ref, sprite, connector, tip, h, front_z)
    (ROOT / "audit_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"WROTE {gauge_path.name}, {adapter_path.name}, audit_views.png, audit_report.json")


if __name__ == "__main__":
    args_global = parse_args()
    main()
