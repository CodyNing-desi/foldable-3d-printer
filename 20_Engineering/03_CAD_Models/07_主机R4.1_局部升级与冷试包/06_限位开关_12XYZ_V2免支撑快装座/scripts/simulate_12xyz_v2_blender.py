#!/usr/bin/env python3
"""Blender 4.5 Scene 44 full physical-space verification for 12XYZ_V2 mounts.

Verifies:
- Static brackets vs extrusions/frame (0 overlaps)
- Real DIN 912 M5 socket heads (D=8.5 x 5.0 mm) vs brackets & soldered wires
- Real 20-series M5 T-nuts (10.0 x 10.0 x 4.5 mm) inside extrusion slots vs V2 T-slot keys
- Real M2x16 screws + M2 nuts (D=4.6 x 1.6 mm) vs extrusions/brackets/wires
- 10 mm soldered wire+heatshrink envelopes vs M5 heads, brackets, frame
- Allen-key / screwdriver straight access corridors
- X/Y/Z homing sweeps (with 06S + Sprite Pro), Z-down -30 mm, fold (0->90 deg) & retract (0->-196 mm, 20C removed per SOP).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parents[3]
BLEND_PATH = ROOT / "20_Engineering/03_CAD_Models/03_主机R4.0改_路线1与免烙铁V3/03_总装模型与校验图/模型文件_R4.0改_最终总装.blend"
STL_06S = ROOT / "20_Engineering/03_CAD_Models/04_PLA打印头_SpritePro转接板_参数化/01_兜底方案与参考件/06S_SpritePro_专用一体滑车_A1_55mm.stl"

OLD_NAMES = {
    "打印件｜12X_SS-5GL2限位座.001",
    "打印件｜12Y_SS-5GL2限位座.001",
    "打印件｜12Z右_SS-5GL2限位座.001",
    "打印件｜12Z左_SS-5GL2限位座.001",
    "打印件｜06_X滑车一体快换背板.001",
    "打印件｜13_EBB36工具板与XT30快插支架.001",
    "打印件｜14_30mL金属注射器前夹座.001",
}


def read_stl_tris(path: Path) -> np.ndarray:
    data = path.read_bytes()
    arr = np.frombuffer(data[84:], dtype=[("n", "<3f4"), ("v", "<3f4", (3,)), ("a", "<u2")])
    return arr["v"].astype(np.float64)


def make_mesh_obj(name: str, tris: np.ndarray, color: tuple[float, float, float, float]) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name + "_mesh")
    verts = tris.reshape(-1, 3)
    faces = [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(tris))]
    mesh.from_pydata(verts.tolist(), [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.color = color
    mat = bpy.data.materials.new(name + "_mat")
    mat.use_nodes = False
    mat.diffuse_color = color
    obj.data.materials.append(mat)
    return obj


def inv_12x(t: np.ndarray) -> np.ndarray:
    w = np.empty_like(t)
    w[:, :, 0] = t[:, :, 2] - 144.50
    w[:, :, 1] = t[:, :, 0] - 7.60
    w[:, :, 2] = t[:, :, 1] + 138.00
    return w


def inv_12y(t: np.ndarray) -> np.ndarray:
    w = np.empty_like(t)
    w[:, :, 0] = t[:, :, 0] + 43.05
    w[:, :, 1] = t[:, :, 1] - 209.00
    w[:, :, 2] = t[:, :, 2] + 21.50
    return w


def inv_12zr(t: np.ndarray) -> np.ndarray:
    w = np.empty_like(t)
    w[:, :, 0] = 200.05 - t[:, :, 2]
    w[:, :, 1] = 48.00 - t[:, :, 0]
    w[:, :, 2] = t[:, :, 1] + 304.00
    return w


def inv_12zl(t: np.ndarray) -> np.ndarray:
    w = np.empty_like(t)
    w[:, :, 0] = t[:, :, 2] - 200.05
    w[:, :, 1] = t[:, :, 0] + 16.50
    w[:, :, 2] = t[:, :, 1] + 304.00
    return w


def inv_06s(t: np.ndarray) -> np.ndarray:
    w = np.empty_like(t)
    w[:, :, 0] = t[:, :, 0]
    w[:, :, 1] = t[:, :, 2] - 17.80
    w[:, :, 2] = -t[:, :, 1] + 179.00
    return w


def add_cylinder_part(name: str, p0: Vector, p1: Vector, dia: float, color: tuple[float, float, float, float]) -> bpy.types.Object:
    vec = p1 - p0
    length = vec.length
    mid = 0.5 * (p0 + p1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.5 * dia, depth=length, location=mid)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(vec.normalized())
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    obj.color = color
    mat = bpy.data.materials.new(name + "_mat")
    mat.use_nodes = False
    mat.diffuse_color = color
    obj.data.materials.append(mat)
    return obj


def add_box_part(name: str, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, color: tuple[float, float, float, float]) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(scale=True)
    obj.color = color
    mat = bpy.data.materials.new(name + "_mat")
    mat.use_nodes = False
    mat.diffuse_color = color
    obj.data.materials.append(mat)
    return obj


def make_bvh(obj: bpy.types.Object, shift: tuple[float, float, float] = (0.0, 0.0, 0.0), rot_xform: Matrix | None = None) -> BVHTree:
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    if rot_xform is not None:
        bm.transform(rot_xform)
    if any(shift):
        sv = Vector(shift)
        for v in bm.verts:
            v.co += sv
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    return bvh


def box_bvh(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, shift: tuple[float, float, float] = (0.0, 0.0, 0.0), rot_xform: Matrix | None = None) -> BVHTree:
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = x0 if v.co.x < 0 else x1
        v.co.y = y0 if v.co.y < 0 else y1
        v.co.z = z0 if v.co.z < 0 else z1
    if rot_xform is not None:
        bm.transform(rot_xform)
    if any(shift):
        sv = Vector(shift)
        for v in bm.verts:
            v.co += sv
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    return bvh


def setup_render(sc: bpy.types.Scene) -> bpy.types.Object:
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "OBJECT"
    sc.display.shading.show_object_outline = True
    sc.display.shading.object_outline_color = (0.12, 0.14, 0.18)
    sc.world.use_nodes = False
    sc.world.color = (0.97, 0.98, 0.99)
    sc.render.resolution_x = 960
    sc.render.resolution_y = 720
    sc.render.resolution_percentage = 100
    cam_data = bpy.data.cameras.new("VerifyCam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("VerifyCam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return cam


def look_at(cam: bpy.types.Object, eye: Vector, target: Vector) -> None:
    cam.location = eye
    direction = (target - eye).normalized()
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def main() -> None:
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    sc = bpy.context.scene

    for o in sc.objects:
        if o.name in OLD_NAMES or "蜡头｜" in o.name or "治具示意" in o.name:
            o.hide_viewport = True
            o.hide_render = True

    # Shift Z_L / Z_R switches inward by 0.95 mm to match 5.00 mm V2 plates
    for nm, dx in [
        ("电控｜右Z限位开关组件_SS-5GL2壳体.001", -0.95),
        ("电控｜右Z限位_滚轮拨杆.001", -0.95),
        ("电控｜左Z限位开关组件_SS-5GL2壳体.001", +0.95),
        ("电控｜左Z限位_滚轮拨杆.001", +0.95),
    ]:
        sc.objects[nm].location.x += dx
    bpy.context.view_layer.update()

    # Load V2 STLs
    o12x = make_mesh_obj("V2_12X", inv_12x(read_stl_tris(HERE / "12X_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl")), (0.05, 0.52, 0.90, 1.0))
    o12y = make_mesh_obj("V2_12Y", inv_12y(read_stl_tris(HERE / "12Y_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl")), (0.05, 0.62, 0.55, 1.0))
    o12zl = make_mesh_obj("V2_12Z_L", inv_12zl(read_stl_tris(HERE / "12Z左_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl")), (0.92, 0.42, 0.12, 1.0))
    o12zr = make_mesh_obj("V2_12Z_R", inv_12zr(read_stl_tris(HERE / "12Z右_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl")), (0.92, 0.42, 0.12, 1.0))

    # Load 06S + Sprite Pro envelope
    o06s = make_mesh_obj("V2_06S", inv_06s(read_stl_tris(STL_06S)), (0.16, 0.52, 0.92, 1.0))
    osp = add_box_part("V2_SpritePro_Env", -42.0, 42.0, -71.80, -17.80, 86.50, 170.00, (0.28, 0.32, 0.38, 1.0))

    # Realistic Fastener Models: M2x16 shafts+nuts, M5x10 shafts + DIN 912 heads (D=8.5x5.0) + 10mm 20-series T-nuts
    hw_col = (0.85, 0.85, 0.25, 1.0)
    nut_col = (0.65, 0.65, 0.72, 1.0)
    wire_col = (0.85, 0.18, 0.18, 1.0)

    # M2x16 shafts + M2 hex nuts (D=4.6 x 1.6 mm)
    m2_parts = [
        add_cylinder_part("HW_12X_M2_1", Vector((-139.30, -14.05, 142.00)), Vector((-139.30, 2.00, 142.00)), 2.0, hw_col),
        add_cylinder_part("HW_12X_M2_1_nut", Vector((-139.30, -1.55, 142.00)), Vector((-139.30, 0.05, 142.00)), 4.6, nut_col),
        add_cylinder_part("HW_12X_M2_2", Vector((-139.30, -14.05, 151.50)), Vector((-139.30, 2.00, 151.50)), 2.0, hw_col),
        add_cylinder_part("HW_12X_M2_2_nut", Vector((-139.30, -1.55, 151.50)), Vector((-139.30, 0.05, 151.50)), 4.6, nut_col),

        add_cylinder_part("HW_12Y_M2_1", Vector((63.25, -204.00, 37.50)), Vector((47.25, -204.00, 37.50)), 2.0, hw_col),
        add_cylinder_part("HW_12Y_M2_1_nut", Vector((50.75, -204.00, 37.50)), Vector((49.15, -204.00, 37.50)), 4.6, nut_col),
        add_cylinder_part("HW_12Y_M2_2", Vector((63.25, -204.00, 47.00)), Vector((47.25, -204.00, 47.00)), 2.0, hw_col),
        add_cylinder_part("HW_12Y_M2_2_nut", Vector((50.75, -204.00, 47.00)), Vector((49.15, -204.00, 47.00)), 4.6, nut_col),

        add_cylinder_part("HW_12ZR_M2_1", Vector((195.40, 21.50, 310.50)), Vector((211.40, 21.50, 310.50)), 2.0, hw_col),
        add_cylinder_part("HW_12ZR_M2_1_nut", Vector((206.55, 21.50, 310.50)), Vector((208.15, 21.50, 310.50)), 4.6, nut_col),
        add_cylinder_part("HW_12ZR_M2_2", Vector((195.40, 31.00, 310.50)), Vector((211.40, 31.00, 310.50)), 2.0, hw_col),
        add_cylinder_part("HW_12ZR_M2_2_nut", Vector((206.55, 31.00, 310.50)), Vector((208.15, 31.00, 310.50)), 4.6, nut_col),

        add_cylinder_part("HW_12ZL_M2_1", Vector((-195.40, 21.50, 310.50)), Vector((-211.40, 21.50, 310.50)), 2.0, hw_col),
        add_cylinder_part("HW_12ZL_M2_1_nut", Vector((-206.55, 21.50, 310.50)), Vector((-208.15, 21.50, 310.50)), 4.6, nut_col),
        add_cylinder_part("HW_12ZL_M2_2", Vector((-195.40, 31.00, 310.50)), Vector((-211.40, 31.00, 310.50)), 2.0, hw_col),
        add_cylinder_part("HW_12ZL_M2_2_nut", Vector((-206.55, 31.00, 310.50)), Vector((-208.15, 31.00, 310.50)), 4.6, nut_col),
    ]

    # M5x10 socket heads (D=8.5 x 5.0 mm) sitting outside bracket flange (0.05 mm clearance)
    m5_heads = {
        "12X_M5_head": add_cylinder_part("HW_12X_M5_head", Vector((-97.50, 14.00, 161.95)), Vector((-97.50, 14.00, 156.95)), 8.5, hw_col),
        "12Y_M5_head": add_cylinder_part("HW_12Y_M5_head", Vector((50.10, -187.00, 29.00)), Vector((55.10, -187.00, 29.00)), 8.5, hw_col),
        "12ZR_M5_head": add_cylinder_part("HW_12ZR_M5_head", Vector((200.10, 40.00, 333.00)), Vector((205.10, 40.00, 333.00)), 8.5, hw_col),
        "12ZL_M5_head": add_cylinder_part("HW_12ZL_M5_head", Vector((-200.10, 40.00, 333.00)), Vector((-205.10, 40.00, 333.00)), 8.5, hw_col),
    }

    # 20-series M5 T-nuts (10.0 x 10.0 x 4.5 mm inside extrusion slot, centered on M5 shaft)
    # Note: T-slot opening on 2020 is 6 mm, T-nut body sits inside the deeper slot cavity (~1.8 mm behind extrusion face)
    t_nuts = {
        "12X_Tnut": add_box_part("HW_12X_Tnut", -102.50, -92.50, 9.00, 19.00, 169.10, 173.60, nut_col),
        "12Y_Tnut": add_box_part("HW_12Y_Tnut", 38.40, 42.90, -192.00, -182.00, 24.00, 34.00, nut_col),
        "12ZR_Tnut": add_box_part("HW_12ZR_Tnut", 188.20, 192.70, 35.00, 45.00, 328.00, 338.00, nut_col),
        "12ZL_Tnut": add_box_part("HW_12ZL_Tnut", -192.70, -188.20, 35.00, 45.00, 328.00, 338.00, nut_col),
    }

    # 10 mm soldered wire + heatshrink envelopes extending from SS-5GL2 pin tips
    wires = {
        "12X_wire": add_box_part("WIRE_12X", -158.0, -142.2, -14.0, -7.7, 137.0, 156.5, wire_col),
        "12Y_wire": add_box_part("WIRE_12Y", 56.9, 63.2, -222.8, -206.9, 33.6, 52.0, wire_col),
        "12ZR_wire": add_box_part("WIRE_12ZR", 200.2, 206.4, 16.5, 36.0, 313.5, 325.8, wire_col),
        "12ZL_wire": add_box_part("WIRE_12ZL", -206.4, -200.2, 16.5, 36.0, 313.5, 325.8, wire_col),
    }

    all_visible = [o for o in sc.objects if o.type == "MESH" and not o.hide_viewport]
    added_objs = {o12x, o12y, o12zl, o12zr, o06s, osp} | set(m2_parts) | set(m5_heads.values()) | set(t_nuts.values()) | set(wires.values())
    switch_objs = {
        sc.objects["电控｜X限位开关组件_SS-5GL2壳体.001"],
        sc.objects["电控｜X限位_滚轮拨杆.001"],
        sc.objects["电控｜Y限位开关组件_SS-5GL2壳体.001"],
        sc.objects["电控｜Y限位_滚轮拨杆.001"],
        sc.objects["电控｜右Z限位开关组件_SS-5GL2壳体.001"],
        sc.objects["电控｜右Z限位_滚轮拨杆.001"],
        sc.objects["电控｜左Z限位开关组件_SS-5GL2壳体.001"],
        sc.objects["电控｜左Z限位_滚轮拨杆.001"],
    }
    static_env = [o for o in all_visible if o not in added_objs and o not in switch_objs]
    env_bvhs = {o.name: make_bvh(o) for o in static_env}

    # 1. Static brackets vs frame/extrusions
    static_bracket_overlaps = {}
    for label, br in [("12X_V2", o12x), ("12Y_V2", o12y), ("12Z_L_V2", o12zl), ("12Z_R_V2", o12zr)]:
        bbvh = make_bvh(br)
        static_bracket_overlaps[label] = [(nm, len(bbvh.overlap(eb))) for nm, eb in env_bvhs.items() if len(bbvh.overlap(eb)) > 0]

    # 2. T-nuts vs V2 brackets (including T-slot keys!)
    tnut_vs_bracket = {}
    for lbl, tn, br in [
        ("12X_Tnut_vs_12X", t_nuts["12X_Tnut"], o12x),
        ("12Y_Tnut_vs_12Y", t_nuts["12Y_Tnut"], o12y),
        ("12ZR_Tnut_vs_12ZR", t_nuts["12ZR_Tnut"], o12zr),
        ("12ZL_Tnut_vs_12ZL", t_nuts["12ZL_Tnut"], o12zl),
    ]:
        ov = len(make_bvh(tn).overlap(make_bvh(br)))
        # Also test slot extremes for 12Y (+-1 mm) and 12Z (+-2 mm)
        ov_ext = 0
        if "12Y" in lbl:
            for dy in (-1.0, 1.0):
                ov_ext += len(make_bvh(tn, (0, dy, 0)).overlap(make_bvh(br)))
        elif "12Z" in lbl:
            for dz in (-2.0, 2.0):
                ov_ext += len(make_bvh(tn, (0, 0, dz)).overlap(make_bvh(br)))
        tnut_vs_bracket[lbl] = {"center": ov, "slot_extremes": ov_ext}

    # 3. M5 socket heads vs brackets, switches, wires, and frame
    m5_head_overlaps = {}
    for lbl, mh, br, wr, sw in [
        ("12X_M5", m5_heads["12X_M5_head"], o12x, wires["12X_wire"], sc.objects["电控｜X限位开关组件_SS-5GL2壳体.001"]),
        ("12Y_M5", m5_heads["12Y_M5_head"], o12y, wires["12Y_wire"], sc.objects["电控｜Y限位开关组件_SS-5GL2壳体.001"]),
        ("12ZR_M5", m5_heads["12ZR_M5_head"], o12zr, wires["12ZR_wire"], sc.objects["电控｜右Z限位开关组件_SS-5GL2壳体.001"]),
        ("12ZL_M5", m5_heads["12ZL_M5_head"], o12zl, wires["12ZL_wire"], sc.objects["电控｜左Z限位开关组件_SS-5GL2壳体.001"]),
    ]:
        shifts = [(0, 0, 0)]
        if "12Y" in lbl:
            shifts = [(0, -1.0, 0), (0, 0, 0), (0, 1.0, 0)]
        elif "12Z" in lbl:
            shifts = [(0, 0, -2.0), (0, 0, 0), (0, 0, 2.0)]
        hits = []
        for s in shifts:
            hb = make_bvh(mh, s)
            for tgt_nm, tb in [("bracket", make_bvh(br)), ("wire", make_bvh(wr)), ("switch", make_bvh(sw))]:
                ov = len(hb.overlap(tb))
                if ov > 0:
                    hits.append((s, tgt_nm, ov))
            for enm, eb in env_bvhs.items():
                ov = len(hb.overlap(eb))
                if ov > 0:
                    hits.append((s, enm, ov))
        m5_head_overlaps[lbl] = hits

    # 4. M2 screws + nuts vs brackets (only nuts should touch face, check vs extrusions/frame) and wires
    m2_env_overlaps = {}
    for m2o in m2_parts:
        mb = make_bvh(m2o)
        hits = [(nm, len(mb.overlap(eb))) for nm, eb in env_bvhs.items() if len(mb.overlap(eb)) > 0]
        if hits:
            m2_env_overlaps[m2o.name] = hits

    # 5. Wire envelopes vs frame & brackets
    wire_overlaps = {}
    for lbl, wr, br in [
        ("12X_wire", wires["12X_wire"], o12x),
        ("12Y_wire", wires["12Y_wire"], o12y),
        ("12ZR_wire", wires["12ZR_wire"], o12zr),
        ("12ZL_wire", wires["12ZL_wire"], o12zl),
    ]:
        wb = make_bvh(wr)
        hits = [(nm, len(wb.overlap(eb))) for nm, eb in env_bvhs.items() if len(wb.overlap(eb)) > 0]
        ov_br = len(wb.overlap(make_bvh(br)))
        if ov_br > 0:
            hits.append(("own_bracket", ov_br))
        wire_overlaps[lbl] = hits

    # 6. Tool access corridors (Allen key / nut driver 50 mm long)
    tool_corridors = {
        "12X_M5_allen_below": box_bvh(-101.5, -93.5, 10.0, 18.0, 112.0, 156.9),
        "12X_M2_front_driver": box_bvh(-143.0, -135.5, -64.0, -14.1, 139.0, 154.5),
        "12X_M2_rear_nut_finger": box_bvh(-144.5, -133.5, 0.1, 8.0, 138.0, 156.5),
        "12Y_M5_allen_side": box_bvh(55.2, 105.0, -191.0, -183.0, 25.0, 33.0),
        "12Y_M2_outer_driver": box_bvh(63.3, 115.0, -206.5, -201.5, 35.0, 49.5),
        "12Y_M2_inner_nut_space": box_bvh(45.5, 49.1, -206.5, -201.5, 35.0, 49.5),
        "12ZR_M5_allen_outer": box_bvh(205.2, 255.0, 36.0, 44.0, 329.0, 337.0),
        "12ZL_M5_allen_outer": box_bvh(-255.0, -205.2, 36.0, 44.0, 329.0, 337.0),
    }
    tool_overlaps = {}
    all_brackets_and_sw = [o12x, o12y, o12zl, o12zr] + list(switch_objs)
    for tnm, tb in tool_corridors.items():
        hits = [(nm, len(tb.overlap(eb))) for nm, eb in env_bvhs.items() if len(tb.overlap(eb)) > 0]
        for bo in all_brackets_and_sw:
            ov = len(tb.overlap(make_bvh(bo)))
            if ov > 0:
                hits.append((bo.name, ov))
        tool_overlaps[tnm] = hits

    # 7. X / Y / Z homing sweeps
    bx_r = make_bvh(sc.objects["电控｜X限位_滚轮拨杆.001"])
    bx_s = make_bvh(sc.objects["电控｜X限位开关组件_SS-5GL2壳体.001"])
    b12x = make_bvh(o12x)
    bx_wire = make_bvh(wires["12X_wire"])
    bx_m5 = make_bvh(m5_heads["12X_M5_head"])
    x_sweep = []
    for dx in range(0, -98, -2):
        b06s = make_bvh(o06s, (dx, 0, 0))
        bsp = make_bvh(osp, (dx, 0, 0))
        x_sweep.append({
            "dx": dx,
            "06s_hit_roller": len(b06s.overlap(bx_r)),
            "06s_hit_12X": len(b06s.overlap(b12x)),
            "06s_hit_sw": len(b06s.overlap(bx_s)),
            "06s_hit_wire": len(b06s.overlap(bx_wire)),
            "06s_hit_M5": len(b06s.overlap(bx_m5)),
            "sp_hit_12X": len(bsp.overlap(b12x)),
            "sp_hit_sw": len(bsp.overlap(bx_s)),
            "sp_hit_wire": len(bsp.overlap(bx_wire)),
        })

    o07 = sc.objects["打印件｜07_Y热床四臂一体滑台与带夹.001"]
    obed = sc.objects["运动｜热床平台总成.001"]
    by_r = make_bvh(sc.objects["电控｜Y限位_滚轮拨杆.001"])
    by_s = make_bvh(sc.objects["电控｜Y限位开关组件_SS-5GL2壳体.001"])
    b12y = make_bvh(o12y)
    by_m5 = make_bvh(m5_heads["12Y_M5_head"])
    y_sweep = []
    for dy in range(0, -98, -2):
        b07 = make_bvh(o07, (0, dy, 0))
        bbed = make_bvh(obed, (0, dy, 0))
        y_sweep.append({
            "dy": dy,
            "07_hit_roller": len(b07.overlap(by_r)),
            "07_hit_12Y": len(b07.overlap(b12y)),
            "bed_hit_12Y": len(bbed.overlap(b12y)),
            "07_hit_sw": len(b07.overlap(by_s)),
            "07_hit_M5": len(b07.overlap(by_m5)),
        })

    o04 = sc.objects["打印件｜04_X桥左一体升降电机端块.001"]
    o05 = sc.objects["打印件｜05_X桥右一体升降惰轮端块.001"]
    bzr_r = make_bvh(sc.objects["电控｜右Z限位_滚轮拨杆.001"])
    bzr_s = make_bvh(sc.objects["电控｜右Z限位开关组件_SS-5GL2壳体.001"])
    bzl_r = make_bvh(sc.objects["电控｜左Z限位_滚轮拨杆.001"])
    bzl_s = make_bvh(sc.objects["电控｜左Z限位开关组件_SS-5GL2壳体.001"])
    b12zr = make_bvh(o12zr)
    b12zl = make_bvh(o12zl)
    z_sweep = []
    for dz in range(118, 136, 2):
        b04m = make_bvh(o04, (0, 0, dz))
        b05m = make_bvh(o05, (0, 0, dz))
        z_sweep.append({
            "dz": dz,
            "05_hit_ZR_roller": len(b05m.overlap(bzr_r)),
            "05_hit_12ZR": len(b05m.overlap(b12zr)),
            "05_hit_ZR_sw": len(b05m.overlap(bzr_s)),
            "04_hit_ZL_roller": len(b04m.overlap(bzl_r)),
            "04_hit_12ZL": len(b04m.overlap(b12zl)),
            "04_hit_ZL_sw": len(b04m.overlap(bzl_s)),
        })

    # 8. Z-down -30 mm
    b01l = make_bvh(sc.objects["打印件｜01_立柱根部平直电机座_左.001"])
    bmzl = make_bvh(sc.objects["传动｜左Z电机与联轴器.001"])
    z_down_hits = []
    for dz in range(0, -32, -2):
        for nm, ob in [("12X", o12x), ("X_sw", sc.objects["电控｜X限位开关组件_SS-5GL2壳体.001"]), ("X_wire", wires["12X_wire"])]:
            bb = make_bvh(ob, (0, 0, dz))
            ov = len(bb.overlap(b01l)) + len(bb.overlap(bmzl))
            if ov > 0:
                z_down_hits.append((dz, nm, ov))

    # 9. Fold (0->90 deg) + retract (0->-196 mm); exclude removable orange 20C_V3 clips (removed before folding per R4.0 SOP)
    base_names = [
        "型材｜Y右床轨纵梁_2020_L400.001", "型材｜底座前横梁_2020_L310.001",
        "型材｜右底座纵梁_2040_L450.001", "型材｜左底座纵梁_2040_L450.001",
        "44｜20A_V2_轨端短角码_右外", "44｜20A_V2_轨端短角码_左外",
        "44｜20B_V3_深榫低侧座_右外", "44｜20B_V3_深榫低侧座_左外",
        "44｜10a_V2_内侧Y导轨一体托槽_右前", "运动｜右Y热床导轨_L250.001",
        "打印件｜07_Y热床四臂一体滑台与带夹.001", "运动｜热床平台总成.001",
    ]
    base_bvhs = {nm: make_bvh(sc.objects[nm]) for nm in base_names if nm in sc.objects}
    base_bvhs["V2_12Y"] = b12y
    base_bvhs["V2_12Y_sw"] = by_s
    base_bvhs["V2_12Y_wire"] = make_bvh(wires["12Y_wire"])
    base_bvhs["SIM_21_V2_R"] = box_bvh(155, 194, 120, 186, 21, 100)
    base_bvhs["SIM_21_V2_L"] = box_bvh(-194, -155, 120, 186, 21, 100)

    moving_gantry = [
        ("12X_V2", o12x),
        ("12X_M5_head", m5_heads["12X_M5_head"]),
        ("12X_sw", sc.objects["电控｜X限位开关组件_SS-5GL2壳体.001"]),
        ("12X_wire", wires["12X_wire"]),
        ("12ZL_V2", o12zl),
        ("12ZL_sw", sc.objects["电控｜左Z限位开关组件_SS-5GL2壳体.001"]),
        ("12ZL_M2_tail", m2_parts[12]),
        ("12ZR_V2", o12zr),
        ("12ZR_sw", sc.objects["电控｜右Z限位开关组件_SS-5GL2壳体.001"]),
        ("12ZR_M2_tail", m2_parts[8]),
    ]
    fold_hits = []
    pivot = Vector((0.0, 40.0, 100.0))
    for ang in (0, 30, 60, 90):
        rot = Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(ang), 4, "X") @ Matrix.Translation(-pivot)
        y_shifts = (0,) if ang < 90 else (0, -60, -120, -196)
        for dy in y_shifts:
            for nm, obj in moving_gantry:
                mb = make_bvh(obj, (0, dy, 0), rot)
                for bnm, bb in base_bvhs.items():
                    ov = len(mb.overlap(bb))
                    if ov > 0:
                        fold_hits.append({"ang": ang, "dy": dy, "part": nm, "vs": bnm, "tris": ov})

    report = {
        "static_bracket_overlaps": static_bracket_overlaps,
        "tnut_vs_bracket": tnut_vs_bracket,
        "m5_head_overlaps": m5_head_overlaps,
        "m2_env_overlaps": m2_env_overlaps,
        "wire_overlaps": wire_overlaps,
        "tool_corridor_overlaps": tool_overlaps,
        "x_homing_first_roller": next((r for r in x_sweep if r["06s_hit_roller"] > 0), None),
        "x_homing_any_collision": [r for r in x_sweep if r["06s_hit_12X"] or r["06s_hit_sw"] or r["06s_hit_wire"] or r["06s_hit_M5"] or r["sp_hit_12X"] or r["sp_hit_sw"] or r["sp_hit_wire"]],
        "y_homing_first_roller": next((r for r in y_sweep if r["07_hit_roller"] > 0), None),
        "y_homing_any_collision": [r for r in y_sweep if r["07_hit_12Y"] or r["bed_hit_12Y"] or r["07_hit_sw"] or r["07_hit_M5"]],
        "z_homing_first_roller": next((r for r in z_sweep if r["05_hit_ZR_roller"] > 0 and r["04_hit_ZL_roller"] > 0), None),
        "z_homing_any_collision_up_to_132": [r for r in z_sweep if r["dz"] <= 132 and (r["05_hit_12ZR"] or r["05_hit_ZR_sw"] or r["04_hit_12ZL"] or r["04_hit_ZL_sw"])],
        "z_down_30mm_hits": z_down_hits,
        "fold_retract_hits_20C_removed": fold_hits,
    }
    (HERE / "audit" / "simulation_12xyz_v2_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("REPORT:", json.dumps(report, ensure_ascii=False, indent=2))

    # Render 2x2 close-up assembly views (hide wire boxes so switch pins stay legible, keep M5 heads + M2 nuts visible)
    for wr in wires.values():
        wr.hide_render = True
    cam = setup_render(sc)
    panels = [
        ("12X_V2 + X-Beam + M5x10 + M2x16", Vector((-205, -95, 118)), Vector((-120, 8, 154))),
        ("12Y_V2 + Y-Rail + M5x10 + M2x16", Vector((125, -265, 80)), Vector((52, -196, 36))),
        ("12Z_L_V2 + Left Z-Col + M5x10 + M2x16", Vector((-275, -35, 345)), Vector((-198, 28, 322))),
        ("12Z_R_V2 + Right Z-Col + M5x10 + M2x16", Vector((275, -35, 345)), Vector((198, 28, 322))),
    ]
    for idx, (_, eye, tgt) in enumerate(panels):
        look_at(cam, eye, tgt)
        p_img = HERE / "audit" / f"_tmp_panel_{idx}.png"
        sc.render.filepath = str(p_img)
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
