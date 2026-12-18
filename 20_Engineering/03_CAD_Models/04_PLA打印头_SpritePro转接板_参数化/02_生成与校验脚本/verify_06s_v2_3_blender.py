#!/usr/bin/env python3
"""Blender 4.5 Scene 44 full real-mesh BVH collision, shroud-screw clearance, X-homing & 90-deg fold audit for 06S_V2.3."""
from __future__ import annotations

import json
import math
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parents[2]
BLEND_44 = ROOT / "20_Engineering/03_CAD_Models/03_主机R4.0改_路线1与免烙铁V3/03_总装模型与校验图/模型文件_R4.0改_最终总装.blend"
BLEND_09B1 = ROOT / "20_Engineering/03_CAD_Models/07_主机R4.1_局部升级与冷试包/02_Y轴热床与传动_09B1试配与交互/03_装配模型与视频/FoldMix_Y_09B1.blend"
DIR_12XYZ = ROOT / "20_Engineering/03_CAD_Models/07_主机R4.1_局部升级与冷试包/06_限位开关_12XYZ_V2免支撑快装座"
DIR_21 = ROOT / "20_Engineering/03_CAD_Models/07_主机R4.1_局部升级与冷试包/05_折叠龙门_21左右后托架"

STL_06S_V21 = HERE / "01_兜底方案与参考件" / "06S_V2.1_SpritePro_易装一体滑车_0支撑.stl"
STL_06S_V23 = HERE / "06S_V2.3_SpritePro_易装一体滑车_下移25mm_避让护罩螺丝_0支撑.stl"
STL_16X_V2 = HERE / "16_X_V2_上带平底压片_0支撑.stl"
REPORT_PATH = HERE / "03_审计报告与视图" / "audit_06s_v2_3_report.json"


def read_stl_tris(path: Path) -> np.ndarray:
    data = path.read_bytes()
    arr = np.frombuffer(data[84:], dtype=[("n", "<3f4"), ("v", "<3f4", (3,)), ("a", "<u2")])
    return arr["v"].astype(np.float64)


def make_mesh_obj(name: str, tris: np.ndarray) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name + "_mesh")
    mesh.from_pydata(tris.reshape(-1, 3).tolist(), [], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(tris))])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def append_object(blend_path: Path, obj_name: str, new_name: str) -> bpy.types.Object:
    with bpy.data.libraries.load(str(blend_path), link=False) as (data_from, data_to):
        assert obj_name in data_from.objects, f"{obj_name} not found in {blend_path}"
        data_to.objects = [obj_name]
    obj = data_to.objects[0]
    obj.name = new_name
    bpy.context.scene.collection.objects.link(obj)
    return obj


def add_box(name: str, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)))
    o = bpy.context.active_object
    o.name = name
    o.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(scale=True)
    return o


def add_shroud_screw_obj(name: str, x_bed: float, y_bed: float, radius: float = 3.40) -> bpy.types.Object:
    """Create 3D cylinder (Z_bed in [-3.5, 0.0], slightly proud to +0.5 inside cutout test) in Scene 44 world coords."""
    # In inv_06s: X_w = X_bed, Y_w = Z_bed - 17.80, Z_w = 179.00 - Y_bed
    # Cylinder axis along bed Z -> world Y! Align length 4.0 mm along Y_w centered at Z_bed in [-3.5, +0.5]
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=radius,
        depth=4.0,
        location=(x_bed, -1.50 - 17.80, 179.00 - y_bed),
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    o = bpy.context.active_object
    o.name = name
    bpy.ops.object.transform_apply(rotation=True)
    return o


def inv_06s(t: np.ndarray) -> np.ndarray:
    w = np.empty_like(t)
    w[:, :, 0] = t[:, :, 0]
    w[:, :, 1] = t[:, :, 2] - 17.80
    w[:, :, 2] = -t[:, :, 1] + 179.00
    return w


def inv_16x_v2(t: np.ndarray) -> np.ndarray:
    w = np.empty_like(t)
    w[:, :, 0] = t[:, :, 0]
    w[:, :, 1] = t[:, :, 1] - 0.85
    w[:, :, 2] = t[:, :, 2] + 215.40
    return w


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


def inv_21(t: np.ndarray, side: str) -> np.ndarray:
    w = np.empty_like(t)
    if side == "R":
        w[:, :, 0] = 194.0 - t[:, :, 2]
        w[:, :, 1] = 153.0 - t[:, :, 0]
    else:
        w[:, :, 0] = t[:, :, 2] - 194.0
        w[:, :, 1] = t[:, :, 0] + 153.0
    w[:, :, 2] = t[:, :, 1] + 59.5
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


def gantry_matrix(deg: float, dy: float) -> Matrix:
    """True backward fold (-deg around X) around rear hinge pivot (0, 55, 95) + retract dy."""
    piv = Vector((0.0, 55.0, 95.0))
    return Matrix.Translation((0.0, dy, 0.0)) @ Matrix.Translation(piv) @ Matrix.Rotation(math.radians(-deg), 4, "X") @ Matrix.Translation(-piv)


def lower_belt_clearance(obj_06s: bpy.types.Object, belt_obj: bpy.types.Object) -> float:
    """Measure Z clearance from 06S upper-belt tower bottom/neck to lower GT2 belt span via BVH raycast."""
    bm = bmesh.new()
    bm.from_mesh(belt_obj.data)
    bm.transform(belt_obj.matrix_world)
    bvh_b = BVHTree.FromBMesh(bm)
    bm.free()
    belt_hits = []
    z = 195.0
    while z < 208.0:
        loc, _, _, _ = bvh_b.ray_cast(Vector((0.0, -0.85, z)), Vector((0.0, 0.0, 1.0)), 208.0 - z)
        if loc is None:
            break
        belt_hits.append(loc.z)
        z = loc.z + 0.05
    if not belt_hits:
        return -1.0
    lower_belt_z_top = max(belt_hits)

    bm0 = bmesh.new()
    bm0.from_mesh(obj_06s.data)
    bm0.transform(obj_06s.matrix_world)
    bvh_0 = BVHTree.FromBMesh(bm0)
    bm0.free()
    min_gap = 999.0
    for x in (-15.0, -7.0, 0.0, 7.0, 15.0):
        for yw in (-3.0, -0.85, 1.5):
            loc, _, _, _ = bvh_0.ray_cast(Vector((x, yw, lower_belt_z_top + 0.05)), Vector((0.0, 0.0, 1.0)), 30.0)
            if loc is not None:
                min_gap = min(min_gap, loc.z - lower_belt_z_top)
    return round(float(min_gap), 3) if min_gap < 900.0 else -1.0


def main() -> None:
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_44))
    sc = bpy.context.scene

    hide_kws = (
        "12X_SS-5GL2", "12Y_SS-5GL2", "12Z左_SS-5GL2", "12Z右_SS-5GL2",
        "06_X滑车", "16_X压齿片", "16_X带夹", "13_EBB36", "14_30mL",
        "09_V2_Y轴电机支架改件B_承托底桥", "蜡头｜", "治具示意",
    )
    for o in sc.objects:
        if any(k in o.name for k in hide_kws):
            o.hide_viewport = True

    o06s_v21 = make_mesh_obj("BASE_06S_V21", inv_06s(read_stl_tris(STL_06S_V21)))
    o06s = make_mesh_obj("V23_06S", inv_06s(read_stl_tris(STL_06S_V23)))
    o16x = make_mesh_obj("V23_16X", inv_16x_v2(read_stl_tris(STL_16X_V2)))
    osprite_flush = add_box("V23_SpritePro_Flush", -41.50, 42.50, -71.80, -17.80, 65.20, 148.70)
    osprite_clear = add_box("V23_SpritePro_Clear", -41.50, 42.50, -71.82, -17.82, 65.20, 148.70)
    oshroud_r = add_shroud_screw_obj("V23_ShroudScrew_R", -0.60, 82.00, 3.40)
    oshroud_l = add_shroud_screw_obj("V23_ShroudScrew_L", 18.40, 82.00, 3.40)

    o12x = make_mesh_obj("R41_12X_V2", inv_12x(read_stl_tris(DIR_12XYZ / "12X_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl")))
    o12y = make_mesh_obj("R41_12Y_V2", inv_12y(read_stl_tris(DIR_12XYZ / "12Y_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl")))
    o21l = make_mesh_obj("R41_21_L", inv_21(read_stl_tris(DIR_21 / "21_V2_折叠龙门后支撑托架_左_0支撑.stl"), "L"))
    o21r = make_mesh_obj("R41_21_R", inv_21(read_stl_tris(DIR_21 / "21_V2_折叠龙门后支撑托架_右_0支撑.stl"), "R"))
    o09b1 = append_object(BLEND_09B1, "09 B1  |  承托底桥 · 试配版", "R41_09B1")
    om5_12x = add_box("R41_M5_12X", -101.75, -93.25, 9.75, 18.25, 156.95, 161.95)
    owire_12x = add_box("R41_WIRE_12X", -158.0, -142.2, -14.0, -7.7, 137.0, 156.5)

    b06s_v21 = make_bvh(o06s_v21)
    b06s = make_bvh(o06s)
    b16x_clear = make_bvh(o16x, (0.0, 0.0, 0.02))
    bspr_clear = make_bvh(osprite_clear)
    bshr_r = make_bvh(oshroud_r)
    bshr_l = make_bvh(oshroud_l)

    mgn_obj = sc.objects["运动｜X轴滑块_MGN12H.001"]
    rail_obj = sc.objects["运动｜X直线导轨_MGNR12_L250.001"]
    beam_obj = sc.objects["型材｜X横梁_2020_L350.001"]
    belt_obj = sc.objects["传动｜X轴GT2同步带.001"]

    mgn_bvh = make_bvh(mgn_obj)
    ov_mgn_v21 = len(b06s_v21.overlap(mgn_bvh))
    ov_mgn_v23 = len(b06s.overlap(mgn_bvh))
    ov_rail = len(b06s.overlap(make_bvh(rail_obj)))
    ov_beam = len(b06s.overlap(make_bvh(beam_obj)))
    ov_16x_clear = len(b06s.overlap(b16x_clear))
    ov_sprite_clear = len(b06s.overlap(bspr_clear))
    ov_shroud = len(b06s.overlap(bshr_r)) + len(b06s.overlap(bshr_l))
    belt_gap_mm = lower_belt_clearance(o06s, belt_obj)

    bx_sw = make_bvh(sc.objects["电控｜X限位开关组件_SS-5GL2壳体.001"])
    bx_rl = make_bvh(sc.objects["电控｜X限位_滚轮拨杆.001"])
    b12x = make_bvh(o12x)
    bx_w = make_bvh(owire_12x)
    bx_m = make_bvh(om5_12x)

    first_roller_dx = None
    x_collisions = []
    for dx in range(0, -92, -1):
        b06_dx = make_bvh(o06s, (dx, 0, 0))
        bsp_dx = make_bvh(osprite_flush, (dx, 0, 0))
        if (len(b06_dx.overlap(bx_rl)) > 0 or len(bsp_dx.overlap(bx_rl)) > 0) and first_roller_dx is None:
            first_roller_dx = dx
        for tname, tb in [("12X_V2", b12x), ("12X_switch", bx_sw), ("12X_wire", bx_w), ("12X_M5", bx_m)]:
            c0 = len(b06_dx.overlap(tb))
            c1 = len(bsp_dx.overlap(tb))
            if c0 or c1:
                x_collisions.append({"dx": dx, "target": tname, "06S_tris": c0, "sprite_tris": c1})

    added = {o06s_v21, o06s, o16x, osprite_flush, osprite_clear, oshroud_r, oshroud_l, o12x, o12y, o21l, o21r, o09b1, om5_12x, owire_12x}
    base_bvh_fold = {
        o.name: make_bvh(o)
        for o in sc.objects
        if o.type == "MESH" and not o.hide_viewport and o not in added
        and all(k not in o.name for k in ("04_", "05_", "X横梁", "X直线", "左Z", "右Z", "01_立柱", "02_回抽", "03_柱顶", "20C_", "X限位", "X轴"))
    }
    base_bvh_fold["R41_21_L"] = make_bvh(o21l)
    base_bvh_fold["R41_21_R"] = make_bvh(o21r)
    base_bvh_fold["R41_12Y_V2"] = make_bvh(o12y)
    base_bvh_fold["R41_09B1"] = make_bvh(o09b1)

    fold_hits_no_sprite = []
    fold_hits_with_sprite = []
    for ang in range(0, 95, 15):
        dys = (0,) if ang < 90 else tuple(range(0, -200, -20))
        for dy in dys:
            M = gantry_matrix(ang, float(dy))
            mb = make_bvh(o06s, (0, 0, 0), M)
            ms = make_bvh(osprite_flush, (0, 0, 0), M)
            for bnm, bb in base_bvh_fold.items():
                ov0 = len(mb.overlap(bb))
                if ov0 > 0:
                    fold_hits_no_sprite.append({"ang": ang, "dy": dy, "vs": bnm, "tris": ov0})
                ov1 = len(ms.overlap(bb))
                if ov1 > 0:
                    fold_hits_with_sprite.append({"ang": ang, "dy": dy, "vs": bnm, "tris": ov1})

    M_end = gantry_matrix(90.0, -196.0)
    end_pts = [M_end @ o06s.matrix_world @ Vector(c) for c in o06s.bound_box]
    bed_z_max = max((sc.objects["运动｜热床平台总成.001"].matrix_world @ Vector(c)).z for c in sc.objects["运动｜热床平台总成.001"].bound_box)
    o06_pts = [o06s.matrix_world @ Vector(c) for c in o06s.bound_box]
    z_max_folded = max(p.z for p in end_pts)

    hits_with_sprite_folded = [h for h in fold_hits_with_sprite if h["ang"] > 0]
    unfolded_bed_reach_info = [h for h in fold_hits_with_sprite if h["ang"] == 0]

    passed = (
        ov_mgn_v23 <= ov_mgn_v21
        and ov_rail == 0
        and ov_beam == 0
        and ov_16x_clear == 0
        and ov_sprite_clear == 0
        and ov_shroud == 0
        and belt_gap_mm >= 3.5
        and first_roller_dx == -88
        and not x_collisions
        and not fold_hits_no_sprite
        and not hits_with_sprite_folded
        and z_max_folded <= 168.0
    )

    result = {
        "static_clearances": {
            "mgn12h_baseline_tris_v21": ov_mgn_v21,
            "mgn12h_tris_v23": ov_mgn_v23,
            "x_rail_overlap_tris": ov_rail,
            "x_beam_overlap_tris": ov_beam,
            "clamp_16x_v2_0.02mm_clear_tris": ov_16x_clear,
            "sprite_pro_0.02mm_clear_tris": ov_sprite_clear,
            "shroud_screws_overlap_tris": ov_shroud,
            "lower_gt2_belt_clearance_mm": belt_gap_mm,
        },
        "x_homing": {"first_roller_dx_mm": first_roller_dx, "collisions": x_collisions},
        "fold_90_retract_196": {
            "hits_no_sprite": fold_hits_no_sprite,
            "hits_with_sprite_folded": hits_with_sprite_folded,
            "unfolded_bed_reach_info": unfolded_bed_reach_info,
            "z_max_mm": round(float(z_max_folded), 2),
            "folded_z_range_mm": [round(min(p.z for p in end_pts), 2), round(float(z_max_folded), 2)],
            "folded_y_range_mm": [round(min(p.y for p in end_pts), 2), round(max(p.y for p in end_pts), 2)],
        },
        "scene44_z_reach": {
            "06S_V2.3_world_z_range": [round(min(p.z for p in o06_pts), 2), round(max(p.z for p in o06_pts), 2)],
            "sprite_nozzle_world_z_mm": 65.20,
            "scene44_bed_top_z_mm": round(float(bed_z_max), 2),
            "flange_bottom_above_nozzle_mm": round(min(p.z for p in o06_pts) - 65.20, 2),
        },
        "blender_bvh_pass": passed,
    }

    rpt = json.loads(REPORT_PATH.read_text(encoding="utf-8")) if REPORT_PATH.is_file() else {}
    rpt["blender_scene44_audit"] = result
    REPORT_PATH.write_text(json.dumps(rpt, ensure_ascii=False, indent=2), encoding="utf-8")
    print("BLENDER_V23_BVH:", json.dumps(result, ensure_ascii=False, indent=2))
    assert passed, "Blender Scene 44 BVH audit FAILED!"


if __name__ == "__main__":
    main()
