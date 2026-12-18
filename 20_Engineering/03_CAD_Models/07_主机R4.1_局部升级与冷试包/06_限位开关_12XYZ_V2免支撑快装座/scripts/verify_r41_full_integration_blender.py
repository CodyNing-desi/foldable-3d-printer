#!/usr/bin/env python3
"""Full R4.1 real-mesh integration audit in Blender 4.5 Scene 44.

Loads and BVH-verifies 12XYZ_V2 (+ real M5 heads, 10 mm T-nuts, M2x16+nuts, 10 mm wires) against:
- All Scene 44 entities (including 2020直角角码, 01, 02_V3, 03, 04, 05, 07, 08_V2, 10a, 20A, 20B)
- Real 21_V2 L/R STLs + 101 mm shims
- Real 09B1承托底桥 (from FoldMix_Y_09B1.blend)
- Route A: 06S STL + Sprite Pro
- Route B: 06_V2 STL + 06B STL + Sprite Pro
- Route C: F06W1 (from F06W1_蜡头一体滑车.blend)
- Optional X end blocks: E04 & E05A STLs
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
BLEND_44 = ROOT / "20_Engineering/03_CAD_Models/03_主机R4.0改_路线1与免烙铁V3/03_总装模型与校验图/模型文件_R4.0改_最终总装.blend"
BLEND_09B1 = ROOT / "20_Engineering/03_CAD_Models/07_主机R4.1_局部升级与冷试包/02_Y轴热床与传动_09B1试配与交互/03_装配模型与视频/FoldMix_Y_09B1.blend"
BLEND_F06W1 = ROOT / "20_Engineering/03_CAD_Models/07_主机R4.1_局部升级与冷试包/01_蜡头一体滑车_F06W1_冷试/F06W1_蜡头一体滑车.blend"

STL_06S = ROOT / "20_Engineering/03_CAD_Models/04_PLA打印头_SpritePro转接板_参数化/01_兜底方案与参考件/06S_SpritePro_专用一体滑车_A1_55mm.stl"
STL_06V2 = ROOT / "20_Engineering/03_CAD_Models/04_PLA打印头_SpritePro转接板_参数化/01_兜底方案与参考件/06_V2_X滑车快换背板_浅沉孔与侧插螺母优化版.stl"
STL_06B = ROOT / "20_Engineering/03_CAD_Models/04_PLA打印头_SpritePro转接板_参数化/01_兜底方案与参考件/06B_SpritePro_裸头6孔台阶下挂转接板_A1_55mm.stl"
STL_21L = ROOT / "20_Engineering/03_CAD_Models/07_主机R4.1_局部升级与冷试包/05_折叠龙门_21左右后托架/21_V2_折叠龙门后支撑托架_左_0支撑.stl"
STL_21R = ROOT / "20_Engineering/03_CAD_Models/07_主机R4.1_局部升级与冷试包/05_折叠龙门_21左右后托架/21_V2_折叠龙门后支撑托架_右_0支撑.stl"
STL_E04 = ROOT / "20_Engineering/03_CAD_Models/07_主机R4.1_局部升级与冷试包/03_X轴两端_选配评审/E04_电机端块.stl"
STL_E05A = ROOT / "20_Engineering/03_CAD_Models/07_主机R4.1_局部升级与冷试包/03_X轴两端_选配评审/E05A_固定端块.stl"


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


def append_object(blend_path: Path, obj_name: str, new_name: str, color: tuple[float, float, float, float]) -> bpy.types.Object:
    with bpy.data.libraries.load(str(blend_path), link=False) as (data_from, data_to):
        assert obj_name in data_from.objects, f"{obj_name} not found in {blend_path}"
        data_to.objects = [obj_name]
    obj = data_to.objects[0]
    obj.name = new_name
    bpy.context.scene.collection.objects.link(obj)
    obj.color = color
    mat = bpy.data.materials.new(new_name + "_mat")
    mat.use_nodes = False
    mat.diffuse_color = color
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


def add_box(name: str, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, color: tuple[float, float, float, float]) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)))
    o = bpy.context.active_object
    o.name = name
    o.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(scale=True)
    o.color = color
    mat = bpy.data.materials.new(name + "_mat")
    mat.use_nodes = False
    mat.diffuse_color = color
    o.data.materials.append(mat)
    return o


def add_cyl(name: str, p0: Vector, p1: Vector, dia: float, color: tuple[float, float, float, float]) -> bpy.types.Object:
    vec = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.5 * dia, depth=vec.length, location=0.5 * (p0 + p1))
    o = bpy.context.active_object
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(vec.normalized())
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.color = color
    mat = bpy.data.materials.new(name + "_mat")
    mat.use_nodes = False
    mat.diffuse_color = color
    o.data.materials.append(mat)
    return o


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


def inv_21(t: np.ndarray, side: str) -> np.ndarray:
    w = np.empty_like(t)
    if side == "R":
        w[:, :, 0] = 194.0 - t[:, :, 2]
        w[:, :, 1] = 153.0 - t[:, :, 0]
        w[:, :, 2] = t[:, :, 1] + 59.5
    else:
        w[:, :, 0] = t[:, :, 2] - 194.0
        w[:, :, 1] = t[:, :, 0] + 153.0
        w[:, :, 2] = t[:, :, 1] + 59.5
    return w


def inv_06s(t: np.ndarray) -> np.ndarray:
    w = np.empty_like(t)
    w[:, :, 0] = t[:, :, 0]
    w[:, :, 1] = t[:, :, 2] - 17.80
    w[:, :, 2] = -t[:, :, 1] + 179.00
    return w


def inv_06v2(t: np.ndarray) -> np.ndarray:
    w = np.empty_like(t)
    w[:, :, 0] = t[:, :, 0]
    w[:, :, 1] = t[:, :, 2] - 25.00
    w[:, :, 2] = -t[:, :, 1] + 179.00
    return w


def inv_06b(t: np.ndarray) -> np.ndarray:
    w = np.empty_like(t)
    w[:, :, 0] = t[:, :, 0]
    w[:, :, 1] = t[:, :, 2] - 31.30
    w[:, :, 2] = -t[:, :, 1] + 179.50
    return w


def inv_e04(t: np.ndarray) -> np.ndarray:
    w = np.empty_like(t)
    w[:, :, 0] = t[:, :, 0] - 164.25
    w[:, :, 1] = t[:, :, 1] + 23.75
    w[:, :, 2] = t[:, :, 2] + 162.80
    return w


def inv_e05a(t: np.ndarray) -> np.ndarray:
    w = np.empty_like(t)
    w[:, :, 0] = t[:, :, 0] + 166.75
    w[:, :, 1] = t[:, :, 1] + 15.25
    w[:, :, 2] = t[:, :, 2] + 162.80
    return w


def make_bvh(obj: bpy.types.Object, shift: tuple[float, float, float] = (0.0, 0.0, 0.0), rot: Matrix | None = None) -> BVHTree:
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    if rot is not None:
        bm.transform(rot)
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
    sc.render.resolution_x = 1120
    sc.render.resolution_y = 840
    sc.render.resolution_percentage = 100
    cam_data = bpy.data.cameras.new("IntCam")
    cam_data.lens = 42
    cam = bpy.data.objects.new("IntCam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return cam


def look_at(cam: bpy.types.Object, eye: Vector, target: Vector) -> None:
    cam.location = eye
    cam.rotation_euler = (target - eye).normalized().to_track_quat("-Z", "Y").to_euler()


def main() -> None:
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_44))
    sc = bpy.context.scene

    # Hide replaced Scene 44 parts
    hide_kws = (
        "12X_SS-5GL2", "12Y_SS-5GL2", "12Z左_SS-5GL2", "12Z右_SS-5GL2",
        "06_X滑车", "13_EBB36", "14_30mL", "09_V2_Y轴电机支架改件B_承托底桥",
        "蜡头｜", "治具示意",
    )
    for o in sc.objects:
        if any(k in o.name for k in hide_kws):
            o.hide_viewport = True
            o.hide_render = True
        elif o.type == "MESH":
            o.color = (0.82, 0.84, 0.87, 1.0)

    # Shift Z_L / Z_R switches inward by 0.95 mm
    for nm, dx in [
        ("电控｜右Z限位开关组件_SS-5GL2壳体.001", -0.95),
        ("电控｜右Z限位_滚轮拨杆.001", -0.95),
        ("电控｜左Z限位开关组件_SS-5GL2壳体.001", +0.95),
        ("电控｜左Z限位_滚轮拨杆.001", +0.95),
    ]:
        sc.objects[nm].location.x += dx
    bpy.context.view_layer.update()

    # 1. Load 12XYZ_V2 STLs + hardware + wires
    o12x = make_mesh_obj("R41_12X_V2", inv_12x(read_stl_tris(HERE / "12X_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl")), (0.04, 0.52, 0.92, 1.0))
    o12y = make_mesh_obj("R41_12Y_V2", inv_12y(read_stl_tris(HERE / "12Y_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl")), (0.05, 0.65, 0.55, 1.0))
    o12zl = make_mesh_obj("R41_12Z_L_V2", inv_12zl(read_stl_tris(HERE / "12Z左_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl")), (0.94, 0.45, 0.12, 1.0))
    o12zr = make_mesh_obj("R41_12Z_R_V2", inv_12zr(read_stl_tris(HERE / "12Z右_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl")), (0.94, 0.45, 0.12, 1.0))

    hw_col = (0.88, 0.85, 0.25, 1.0)
    nut_col = (0.62, 0.65, 0.72, 1.0)
    wire_col = (0.85, 0.18, 0.18, 1.0)
    m5_heads = [
        add_cyl("R41_M5_12X", Vector((-97.50, 14.00, 161.95)), Vector((-97.50, 14.00, 156.95)), 8.5, hw_col),
        add_cyl("R41_M5_12Y", Vector((50.10, -187.00, 29.00)), Vector((55.10, -187.00, 29.00)), 8.5, hw_col),
        add_cyl("R41_M5_12ZR", Vector((200.10, 40.00, 333.00)), Vector((205.10, 40.00, 333.00)), 8.5, hw_col),
        add_cyl("R41_M5_12ZL", Vector((-200.10, 40.00, 333.00)), Vector((-205.10, 40.00, 333.00)), 8.5, hw_col),
    ]
    t_nuts = [
        add_box("R41_Tnut_12X", -102.50, -92.50, 9.00, 19.00, 169.10, 173.60, nut_col),
        add_box("R41_Tnut_12Y", 38.40, 42.90, -192.00, -182.00, 24.00, 34.00, nut_col),
        add_box("R41_Tnut_12ZR", 188.20, 192.70, 35.00, 45.00, 328.00, 338.00, nut_col),
        add_box("R41_Tnut_12ZL", -192.70, -188.20, 35.00, 45.00, 328.00, 338.00, nut_col),
    ]
    m2_tails = [
        add_cyl("R41_M2_12ZL", Vector((-195.40, 26.25, 310.50)), Vector((-211.40, 26.25, 310.50)), 2.0, hw_col),
        add_cyl("R41_M2_12ZR", Vector((195.40, 26.25, 310.50)), Vector((211.40, 26.25, 310.50)), 2.0, hw_col),
    ]
    wires = {
        "12X": add_box("R41_WIRE_12X", -158.0, -142.2, -14.0, -7.7, 137.0, 156.5, wire_col),
        "12Y": add_box("R41_WIRE_12Y", 56.9, 63.2, -222.8, -206.9, 33.6, 52.0, wire_col),
        "12ZR": add_box("R41_WIRE_12ZR", 200.2, 206.4, 16.5, 36.0, 313.5, 325.8, wire_col),
        "12ZL": add_box("R41_WIRE_12ZL", -206.4, -200.2, 16.5, 36.0, 313.5, 325.8, wire_col),
    }

    # 2. Load real 21_V2 L/R STLs + 101 mm glide shims, and real 09B1 from FoldMix_Y_09B1.blend
    o21l = make_mesh_obj("R41_21_V2_L", inv_21(read_stl_tris(STL_21L), "L"), (0.10, 0.72, 0.50, 1.0))
    o21r = make_mesh_obj("R41_21_V2_R", inv_21(read_stl_tris(STL_21R), "R"), (0.10, 0.72, 0.50, 1.0))
    s101_l = add_box("R41_21_Shim101_L", -192.2, -175.0, 122.5, 132.0, 96.0, 101.0, (0.12, 0.65, 0.85, 1.0))
    s101_r = add_box("R41_21_Shim101_R", 175.0, 192.2, 122.5, 132.0, 96.0, 101.0, (0.12, 0.65, 0.85, 1.0))
    o09b1 = append_object(BLEND_09B1, "09 B1  |  承托底桥 · 试配版", "R41_09B1", (0.52, 0.38, 0.85, 1.0))

    # 3. Load all 3 toolhead routes & optional E04/E05A (kept hidden for static render except Route A)
    o06s = make_mesh_obj("R41_06S", inv_06s(read_stl_tris(STL_06S)), (0.16, 0.52, 0.92, 1.0))
    osp_a = add_box("R41_SpritePro_A", -42.0, 42.0, -71.80, -17.80, 86.50, 170.00, (0.28, 0.32, 0.38, 1.0))

    o06v2 = make_mesh_obj("R41_06_V2", inv_06v2(read_stl_tris(STL_06V2)), (0.35, 0.55, 0.85, 1.0))
    o06b = make_mesh_obj("R41_06B", inv_06b(read_stl_tris(STL_06B)), (0.45, 0.65, 0.90, 1.0))
    osp_b = add_box("R41_SpritePro_B", -42.0, 42.0, -85.30, -31.30, 85.00, 168.50, (0.28, 0.32, 0.38, 1.0))
    of06w1 = append_object(BLEND_F06W1, "F06W1 一体承力滑车", "R41_F06W1", (0.80, 0.55, 0.25, 1.0))
    oe04 = make_mesh_obj("R41_E04", inv_e04(read_stl_tris(STL_E04)), (0.65, 0.65, 0.70, 1.0))
    oe05a = make_mesh_obj("R41_E05A", inv_e05a(read_stl_tris(STL_E05A)), (0.65, 0.65, 0.70, 1.0))
    for alt in (o06v2, o06b, osp_b, of06w1, oe04, oe05a):
        alt.hide_render = True

    # Build BVHs for all permanent Scene 44 parts (incl. 2020直角角码) + R4.1 real 21_V2 + 09B1
    added = {o12x, o12y, o12zl, o12zr, o21l, o21r, s101_l, s101_r, o09b1, o06s, osp_a, o06v2, o06b, osp_b, of06w1, oe04, oe05a} | set(m5_heads) | set(t_nuts) | set(m2_tails) | set(wires.values())
    switches = {
        sc.objects["电控｜X限位开关组件_SS-5GL2壳体.001"], sc.objects["电控｜X限位_滚轮拨杆.001"],
        sc.objects["电控｜Y限位开关组件_SS-5GL2壳体.001"], sc.objects["电控｜Y限位_滚轮拨杆.001"],
        sc.objects["电控｜右Z限位开关组件_SS-5GL2壳体.001"], sc.objects["电控｜右Z限位_滚轮拨杆.001"],
        sc.objects["电控｜左Z限位开关组件_SS-5GL2壳体.001"], sc.objects["电控｜左Z限位_滚轮拨杆.001"],
    }
    scene_static = [o for o in sc.objects if o.type == "MESH" and not o.hide_viewport and o not in added and o not in switches]
    env_bvhs = {o.name: make_bvh(o) for o in scene_static}
    env_bvhs["R41_21_V2_L"] = make_bvh(o21l)
    env_bvhs["R41_21_V2_R"] = make_bvh(o21r)
    env_bvhs["R41_21_Shim101_L"] = make_bvh(s101_l)
    env_bvhs["R41_21_Shim101_R"] = make_bvh(s101_r)
    env_bvhs["R41_09B1"] = make_bvh(o09b1)

    # Test 1: Static 12XYZ_V2 + M5 heads + T-nuts + wires vs ALL Scene 44 + 21_V2 + 09B1
    static_hits = {}
    for lbl, obj in [("12X_V2", o12x), ("12Y_V2", o12y), ("12Z_L_V2", o12zl), ("12Z_R_V2", o12zr)]:
        ob = make_bvh(obj)
        static_hits[lbl] = [(nm, len(ob.overlap(eb))) for nm, eb in env_bvhs.items() if len(ob.overlap(eb)) > 0]
    static_hits["Tnuts_vs_V2"] = sum(
        len(make_bvh(tn).overlap(make_bvh(br)))
        for tn, br in zip(t_nuts, (o12x, o12y, o12zr, o12zl))
    )
    static_hits["Wires_vs_Frame_and_M5"] = sum(
        len(make_bvh(w).overlap(eb)) for w in wires.values() for eb in env_bvhs.values()
    ) + sum(
        len(make_bvh(w).overlap(make_bvh(m))) for w, m in zip(wires.values(), m5_heads)
    )

    # Test 2: X homing across ALL 3 toolhead routes (06S, 06_V2+06B, F06W1)
    bx_r = make_bvh(sc.objects["电控｜X限位_滚轮拨杆.001"])
    bx_s = make_bvh(sc.objects["电控｜X限位开关组件_SS-5GL2壳体.001"])
    b12x = make_bvh(o12x)
    bx_w = make_bvh(wires["12X"])
    bx_m = make_bvh(m5_heads[0])

    def test_x_route(parts: list[bpy.types.Object]) -> dict:
        first_roller = None
        collisions = []
        for dx in range(0, -98, -2):
            pbs = [make_bvh(p, (dx, 0, 0)) for p in parts]
            hr = sum(len(pb.overlap(bx_r)) for pb in pbs)
            if hr > 0 and first_roller is None:
                first_roller = dx
            c12 = sum(len(pb.overlap(b12x)) for pb in pbs)
            cs = sum(len(pb.overlap(bx_s)) for pb in pbs)
            cw = sum(len(pb.overlap(bx_w)) for pb in pbs)
            cm = sum(len(pb.overlap(bx_m)) for pb in pbs)
            if c12 or cs or cw or cm:
                collisions.append({"dx": dx, "hit_12X": c12, "hit_sw": cs, "hit_wire": cw, "hit_M5": cm})
        return {"first_roller_dx": first_roller, "collisions": collisions}

    x_routes = {
        "RouteA_06S_SpritePro": test_x_route([o06s, osp_a]),
        "RouteB_06V2_06B_SpritePro": test_x_route([o06v2, o06b, osp_b]),
        "RouteC_F06W1_WaxCarriage": test_x_route([of06w1]),
    }

    # Test 3: Z homing with standard 04/05 AND optional E04/E05A
    bzr_r = make_bvh(sc.objects["电控｜右Z限位_滚轮拨杆.001"])
    bzl_r = make_bvh(sc.objects["电控｜左Z限位_滚轮拨杆.001"])
    bzr_s = make_bvh(sc.objects["电控｜右Z限位开关组件_SS-5GL2壳体.001"])
    bzl_s = make_bvh(sc.objects["电控｜左Z限位开关组件_SS-5GL2壳体.001"])
    b12zr, b12zl = make_bvh(o12zr), make_bvh(o12zl)
    z_opts = {}
    for zname, oL, oR in [
        ("Standard_04_05", sc.objects["打印件｜04_X桥左一体升降电机端块.001"], sc.objects["打印件｜05_X桥右一体升降惰轮端块.001"]),
        ("Optional_E04_E05A", oe04, oe05a),
    ]:
        first_dz = None
        cols = []
        for dz in range(118, 136, 2):
            bL = make_bvh(oL, (0, 0, dz))
            bR = make_bvh(oR, (0, 0, dz))
            if len(bL.overlap(bzl_r)) > 0 and len(bR.overlap(bzr_r)) > 0 and first_dz is None:
                first_dz = dz
            if dz <= 132:
                ov = len(bL.overlap(b12zl)) + len(bL.overlap(bzl_s)) + len(bR.overlap(b12zr)) + len(bR.overlap(bzr_s))
                if ov > 0:
                    cols.append({"dz": dz, "ov": ov})
        z_opts[zname] = {"first_roller_dz": first_dz, "collisions_up_to_132": cols}

    # Test 4: Full Fold (0->90) + Retract (0->-196) vs REAL 21_V2 L/R + 101mm shims + 09B1 + 2020角码 + 12Y (20C removed per SOP)
    base_bvh_fold = {nm: eb for nm, eb in env_bvhs.items() if all(k not in nm for k in ("04_", "05_", "X横梁", "X直线", "左Z", "右Z", "01_立柱", "02_回抽", "03_柱顶", "20C_"))}
    base_bvh_fold["R41_12Y_V2"] = make_bvh(o12y)
    base_bvh_fold["R41_12Y_sw"] = make_bvh(sc.objects["电控｜Y限位开关组件_SS-5GL2壳体.001"])
    base_bvh_fold["R41_12Y_wire"] = make_bvh(wires["12Y"])

    gantry_items = [
        ("12X_V2", o12x), ("12X_M5", m5_heads[0]), ("12X_sw", sc.objects["电控｜X限位开关组件_SS-5GL2壳体.001"]), ("12X_wire", wires["12X"]),
        ("12ZL_V2", o12zl), ("12ZL_sw", sc.objects["电控｜左Z限位开关组件_SS-5GL2壳体.001"]), ("12ZL_M2", m2_tails[0]),
        ("12ZR_V2", o12zr), ("12ZR_sw", sc.objects["电控｜右Z限位开关组件_SS-5GL2壳体.001"]), ("12ZR_M2", m2_tails[1]),
    ]
    fold_hits = []
    pivot = Vector((0.0, 40.0, 100.0))
    for ang in range(0, 95, 15):
        rot = Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(ang), 4, "X") @ Matrix.Translation(-pivot)
        dys = (0,) if ang < 90 else tuple(range(0, -200, -20))
        for dy in dys:
            for nm, obj in gantry_items:
                mb = make_bvh(obj, (0, dy, 0), rot)
                for bnm, bb in base_bvh_fold.items():
                    ov = len(mb.overlap(bb))
                    if ov > 0:
                        fold_hits.append({"ang": ang, "dy": dy, "part": nm, "vs": bnm, "tris": ov})

    report = {
        "static_overlaps": static_hits,
        "x_homing_all_3_routes": x_routes,
        "z_homing_standard_and_optional": z_opts,
        "fold_retract_vs_real_21V2_09B1_12Y_base": fold_hits,
    }
    (HERE / "audit" / "r41_full_integration_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("FULL_R41_REPORT:", json.dumps(report, ensure_ascii=False, indent=2))

    # Render Panel 0: Upright Full R4.1 machine
    for w in wires.values():
        w.hide_render = True
    cam = setup_render(sc)
    look_at(cam, Vector((380, -450, 340)), Vector((0, -20, 175)))
    sc.render.filepath = str(HERE / "audit" / "_tmp_full_0.png")
    bpy.ops.render.render(write_still=True)

    # Render Panel 1: Folded 90 deg + Retracted -196 mm (hide 20C, rotate all gantry parts + X/Z switches + 06S)
    rot90 = Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Translation(-pivot)
    for o in sc.objects:
        if "20C_" in o.name:
            o.hide_render = True
    gantry_render_kws = ("01_立柱", "02_回抽", "03_柱顶", "04_", "05_", "X横梁", "X直线", "X轴", "左Z", "右Z", "R41_12X", "R41_12Z", "R41_M5_12X", "R41_M5_12Z", "R41_M2_12Z", "R41_06S", "R41_SpritePro_A", "X限位")
    for o in sc.objects:
        if any(k in o.name for k in gantry_render_kws) and o.type == "MESH":
            o.matrix_world = Matrix.Translation((0, -196.0, 0)) @ rot90 @ o.matrix_world
    bpy.context.view_layer.update()
    look_at(cam, Vector((390, -340, 290)), Vector((0, -30, 100)))
    sc.render.filepath = str(HERE / "audit" / "_tmp_full_1.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
