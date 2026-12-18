#!/usr/bin/env python3
"""Blender 4.5 Scene 44 BVHTree collision audit & Workbench render for 22_V1 Rear Gantry Lock Kit."""
import json
import math
import struct
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent.parent
PKG21 = HERE.parent / "05_折叠龙门_21左右后托架"
ROOT = HERE.parents[3]
BLEND = ROOT / "20_Engineering" / "03_CAD_Models" / "03_主机R4.0改_路线1与免烙铁V3" / "03_总装模型与校验图" / "模型文件_R4.0改_最终总装.blend"
REPORT_PATH = HERE / "audit" / "simulation_22_v1_report.json"
PREVIEW_PATH = HERE / "audit" / "preview_22_v1_assembly.png"

GANTRY_ROT_KWS = (
    "Z立柱", "Z顶固定", "X横梁", "01_立柱根部", "03_柱顶", "04_X桥", "05_X桥", "12X_", "12Z",
    "X直线导轨", "X轴滑块", "X轴GT2", "X轴右", "X轴左", "Z滑块", "Z直线导轨", "Z_TR8", "Z丝杆",
    "Z柱顶轴承", "Z电机", "X限位", "左Z限位", "右Z限位",
)
SLIDER_Y_KWS = ("02_回抽滑块", "02左｜", "02右｜", "前端滑块", "后主滑块", "折叠短铰轴", "右短铰", "左短铰", "柱脚")
HIDE_KWS = ("20A_V2", "20B_V3", "20C_V3", "20紧固", "治具示意", "蜡头｜", "06_X滑车", "13_EBB36", "14_30mL", "11_回抽")


def read_stl_tris(path: Path) -> np.ndarray:
    data = path.read_bytes()
    n = struct.unpack_from("<I", data, 80)[0]
    dt = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("a", "<u2")])
    return np.frombuffer(data, dtype=dt, offset=84, count=n)["v"].copy()


def inv_22a(tris: np.ndarray, side: str, y_front: float = 90.00) -> np.ndarray:
    w = np.empty_like(tris)
    w[:, :, 0] = (165.0 - tris[:, :, 0]) if side == "R" else (-165.0 + tris[:, :, 0])
    w[:, :, 1] = tris[:, :, 2] + y_front
    w[:, :, 2] = tris[:, :, 1] + 21.0
    return w


def inv_22b(tris: np.ndarray, side: str, y_rear: float = 3.00) -> np.ndarray:
    w = np.empty_like(tris)
    w[:, :, 0] = (165.0 + tris[:, :, 0]) if side == "R" else (-165.0 - tris[:, :, 0])
    w[:, :, 1] = y_rear - tris[:, :, 2]
    w[:, :, 2] = tris[:, :, 1] + 21.0
    return w


def inv_22c(tris: np.ndarray, side: str, y_knob_rear: float = -22.5) -> np.ndarray:
    """Place press-fit thumb knob over M5x25 socket head clear in front of 22B tower (Y_tower_f=-13, Z=57.5)."""
    w = np.empty_like(tris)
    w[:, :, 0] = (165.0 if side == "R" else -165.0) + tris[:, :, 0]
    w[:, :, 1] = y_knob_rear + tris[:, :, 2]
    w[:, :, 2] = 57.5 + tris[:, :, 1]
    return w


def inv_21(tris: np.ndarray, side: str) -> np.ndarray:
    w = np.empty_like(tris)
    if side == "R":
        w[:, :, 0] = 194.0 - tris[:, :, 2]
        w[:, :, 1] = 153.0 - tris[:, :, 0]
        w[:, :, 2] = tris[:, :, 1] + 59.5
    else:
        w[:, :, 0] = tris[:, :, 2] - 194.0
        w[:, :, 1] = tris[:, :, 0] + 153.0
        w[:, :, 2] = tris[:, :, 1] + 59.5
    return w


def create_obj(name: str, tris: np.ndarray, color) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name + "_m")
    flat = tris.reshape(-1, 3)
    verts, inv = np.unique(np.round(flat, 5), axis=0, return_inverse=True)
    mesh.from_pydata(verts.tolist(), [], inv.reshape(-1, 3).tolist())
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.color = color
    return obj


def bvh_of(obj: bpy.types.Object, xf: Matrix | None = None) -> BVHTree:
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(xf if xf is not None else obj.matrix_world)
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    return bvh


def bvh_min_dist(bvh_a: BVHTree, obj_b: bpy.types.Object, xf_b: Matrix | None = None) -> float:
    mw = xf_b if xf_b is not None else obj_b.matrix_world
    step = max(1, len(obj_b.data.vertices) // 80)
    mn = 1e9
    for i in range(0, len(obj_b.data.vertices), step):
        _, _, _, d = bvh_a.find_nearest(mw @ obj_b.data.vertices[i].co)
        if d < mn:
            mn = d
    return float(mn)


def gantry_mat(deg: float, dy: float) -> Matrix:
    piv = Vector((0.0, 55.0, 95.0))
    return Matrix.Translation((0.0, dy, 0.0)) @ Matrix.Translation(piv) @ Matrix.Rotation(math.radians(-deg), 4, "X") @ Matrix.Translation(-piv)


def render_view(sc, cam, loc, target, out_png: Path) -> None:
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 45.0
    sc.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)


def main() -> None:
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    sc = next((s for s in bpy.data.scenes if s.name.startswith("44")), bpy.data.scenes[0])
    bpy.context.window.scene = sc

    t22a = read_stl_tris(HERE / "22A_龙门后限位硬止挡_跨轨鞍座_0支撑.stl")
    t22b = read_stl_tris(HERE / "22B_龙门前顶紧零间隙锁块_M5顶丝版_0支撑.stl")
    t22c = read_stl_tris(HERE / "22C_M5顶丝手拧旋钮帽_0支撑.stl")
    o22a_r = create_obj("SIM_22A_R", inv_22a(t22a, "R", 90.05), (0.08, 0.62, 0.65, 1.0))
    o22a_l = create_obj("SIM_22A_L", inv_22a(t22a, "L", 90.05), (0.08, 0.62, 0.65, 1.0))
    o22b_r = create_obj("SIM_22B_R", inv_22b(t22b, "R", 3.00), (0.94, 0.44, 0.12, 1.0))
    o22b_l = create_obj("SIM_22B_L", inv_22b(t22b, "L", 3.00), (0.94, 0.44, 0.12, 1.0))
    o22c_r = create_obj("SIM_22C_R", inv_22c(t22c, "R", -22.5), (0.18, 0.22, 0.28, 1.0))
    o22c_l = create_obj("SIM_22C_L", inv_22c(t22c, "L", -22.5), (0.18, 0.22, 0.28, 1.0))

    o21_r = create_obj("SIM_21_V2_R", inv_21(read_stl_tris(PKG21 / "21_V2_折叠龙门后支撑托架_右_0支撑.stl"), "R"), (0.32, 0.46, 0.85, 1.0))
    o21_l = create_obj("SIM_21_V2_L", inv_21(read_stl_tris(PKG21 / "21_V2_折叠龙门后支撑托架_左_0支撑.stl"), "L"), (0.32, 0.46, 0.85, 1.0))

    gantry_rot, slider_y, static_objs = [], [], []
    snap11 = []
    for o in list(sc.objects):
        if o.type != "MESH" or o.name.startswith("SIM_"):
            continue
        if any(k in o.name for k in HIDE_KWS):
            o.hide_render = True
            o.hide_viewport = True
            if "11_回抽" in o.name:
                snap11.append(o)
            continue
        if any(k in o.name for k in GANTRY_ROT_KWS):
            gantry_rot.append(o)
            o.color = (0.70, 0.74, 0.78, 1.0)
        elif any(k in o.name for k in SLIDER_Y_KWS):
            slider_y.append(o)
            o.color = (0.55, 0.60, 0.66, 1.0)
        else:
            static_objs.append(o)
            o.color = (0.42, 0.45, 0.49, 1.0)

    # Check static overlaps (22A/B/C vs base frame, rails, 21_V2, sliders at dy=0)
    new_work = [("22A_R", o22a_r), ("22A_L", o22a_l), ("22B_R", o22b_r), ("22B_L", o22b_l), ("22C_R", o22c_r), ("22C_L", o22c_l)]
    static_bvh = [(o.name, bvh_of(o)) for o in static_objs + slider_y + [o21_r, o21_l]]
    static_hits = []
    for nname, nobj in new_work:
        nb = bvh_of(nobj)
        for sname, sb in static_bvh:
            if nb.overlap(sb):
                static_hits.append((nname, sname))

    # Measure 22A vs 21_V2 gap and 22B vs 02_V3 front gap
    gap_22a_21 = min(bvh_min_dist(bvh_of(o21_r), o22a_r), bvh_min_dist(bvh_of(o21_l), o22a_l))

    # Fold sweep deg 0..90 (dy=0) vs 22A/B/C
    orig_rot = {o.name: o.matrix_world.copy() for o in gantry_rot}
    orig_sli = {o.name: o.matrix_world.copy() for o in slider_y}
    new_bvhs = [(n, bvh_of(o)) for n, o in new_work]
    fold_hits = []
    min_fold_gap = (1e9, -1, "")
    for deg in range(0, 91, 2):
        M = gantry_mat(deg, 0.0)
        for o in gantry_rot:
            mw = M @ orig_rot[o.name]
            gb = bvh_of(o, mw)
            for nname, nb in new_bvhs:
                if nb.overlap(gb):
                    fold_hits.append((deg, nname, o.name))
                d = bvh_min_dist(nb, o, mw)
                if d < min_fold_gap[0]:
                    min_fold_gap = (d, deg, o.name)

    # Retract sweep theta=90, dy=0..-196 vs 22A (stays fixed) & 22B parked forward at Y_rear=-201 (Y[-228,-201])
    o22b_park_r = create_obj("SIM_22B_PARK_R", inv_22b(t22b, "R", -201.00), (0.94, 0.44, 0.12, 1.0))
    o22b_park_l = create_obj("SIM_22B_PARK_L", inv_22b(t22b, "L", -201.00), (0.94, 0.44, 0.12, 1.0))
    o22b_park_r.hide_render = o22b_park_l.hide_render = True
    park_bvhs = [("22A_R", bvh_of(o22a_r)), ("22A_L", bvh_of(o22a_l)), ("22B_PARK_R", bvh_of(o22b_park_r)), ("22B_PARK_L", bvh_of(o22b_park_l))]
    retract_hits = []
    for dy in range(0, -197, -4):
        Mr = gantry_mat(90.0, float(dy))
        Ms = Matrix.Translation((0.0, float(dy), 0.0))
        for o, M in [(x, Mr) for x in gantry_rot] + [(x, Ms) for x in slider_y]:
            gb = bvh_of(o, M @ orig_rot.get(o.name, orig_sli.get(o.name)))
            for pname, pb in park_bvhs:
                if pb.overlap(gb):
                    retract_hits.append((dy, pname, o.name))
    park_vs_static = [sname for sname, sb in [(o.name, bvh_of(o)) for o in static_objs] if bvh_of(o22b_park_r).overlap(sb) or bvh_of(o22b_park_l).overlap(sb)]
    clip11_hits = [o.name for o in snap11 if bvh_of(o22b_park_r).overlap(bvh_of(o)) or bvh_of(o22b_park_l).overlap(bvh_of(o))]

    # Render upright lock closeup + 90-deg folded view
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "OBJECT"
    sc.render.resolution_x = 900
    sc.render.resolution_y = 660
    cam = sc.camera or next((o for o in sc.objects if o.type == "CAMERA"), None)
    if cam is None:
        cd = bpy.data.cameras.new("SIM_CAM")
        cam = bpy.data.objects.new("SIM_CAM", cd)
        sc.collection.objects.link(cam)
    sc.camera = cam

    HERE.joinpath("audit").mkdir(exist_ok=True)
    render_view(sc, cam, (285.0, -75.0, 125.0), (165.0, 48.0, 48.0), HERE / "audit" / "_tmp_v1.png")
    M90 = gantry_mat(90.0, 0.0)
    for o in gantry_rot:
        o.matrix_world = M90 @ orig_rot[o.name]
    render_view(sc, cam, (305.0, 225.0, 150.0), (165.0, 85.0, 62.0), HERE / "audit" / "_tmp_v2.png")

    report = {
        "static_hits": static_hits,
        "gap_22a_to_21v2_mm": round(gap_22a_21, 2),
        "fold_hits": fold_hits,
        "min_fold_clearance_mm": round(min_fold_gap[0], 2),
        "min_fold_clearance_part": f"{min_fold_gap[2]} @ deg={min_fold_gap[1]}",
        "retract_hits_with_22b_parked_y201": retract_hits,
        "park_22b_y201_vs_frame_hits": park_vs_static,
        "note_11_storage_clip_overlap_if_parked_without_removal": clip11_hits,
    }
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("SIM_REPORT:", json.dumps(report, ensure_ascii=False))
    assert not static_hits and not fold_hits and not retract_hits and not park_vs_static, report


if __name__ == "__main__":
    main()
