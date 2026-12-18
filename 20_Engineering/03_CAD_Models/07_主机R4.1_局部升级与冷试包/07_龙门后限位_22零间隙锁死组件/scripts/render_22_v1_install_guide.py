#!/usr/bin/env python3
"""Render and annotate 6 step-by-step LEGO-style 3D assembly views for 22_V1 using Blender 4.5 + PIL."""
from __future__ import annotations

import json
import math
import struct
import sys
from pathlib import Path

if "--compose" in sys.argv:
    from PIL import Image, ImageDraw, ImageFont
else:
    import bpy
    import numpy as np
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent.parent
PKG21 = HERE.parent / "05_折叠龙门_21左右后托架"
ROOT = HERE.parents[3]
BLEND_PATH = ROOT / "20_Engineering/03_CAD_Models/03_主机R4.0改_路线1与免烙铁V3/03_总装模型与校验图/模型文件_R4.0改_最终总装.blend"
OUT_DIR = HERE / "audit" / "guide_views"
ANCHOR_JSON = OUT_DIR / "_tmp_anchors.json"

STL_22A = HERE / "22A_龙门后限位硬止挡_跨轨鞍座_0支撑.stl"
STL_22B = HERE / "22B_龙门前顶紧零间隙锁块_M5顶丝版_0支撑.stl"
STL_22C = HERE / "22C_M5顶丝手拧旋钮帽_0支撑.stl"
STL_21L = PKG21 / "21_V2_折叠龙门后支撑托架_左_0支撑.stl"
STL_21R = PKG21 / "21_V2_折叠龙门后支撑托架_右_0支撑.stl"

C_22A, C_22B, C_22C = (0.04, 0.62, 0.56, 1.0), (0.92, 0.42, 0.10, 1.0), (0.18, 0.22, 0.28, 1.0)
C_GOLD, C_SILVER, C_21 = (0.94, 0.76, 0.12, 1.0), (0.80, 0.83, 0.88, 1.0), (0.42, 0.56, 0.84, 1.0)
C_RAIL, C_MGNR9, C_SLIDER, C_GANTRY, C_FRAME = (0.84, 0.86, 0.89, 1.0), (0.62, 0.66, 0.71, 1.0), (0.55, 0.63, 0.73, 1.0), (0.74, 0.77, 0.80, 1.0), (0.78, 0.80, 0.83, 1.0)

GANTRY_ROT_KWS = (
    "Z立柱", "Z顶固定", "X横梁", "01_立柱根部", "03_柱顶", "04_X桥", "05_X桥", "12X_", "12Z",
    "X直线导轨", "X轴滑块", "X轴GT2", "X轴右", "X轴左", "Z滑块", "Z直线导轨", "Z_TR8", "Z丝杆",
    "Z柱顶轴承", "Z电机", "X限位", "左Z限位", "右Z限位",
)
SLIDER_Y_KWS = ("02_回抽滑块", "02左｜", "02右｜", "前端滑块", "后主滑块", "折叠短铰轴", "右短铰", "左短铰", "柱脚")
HIDE_KWS = ("20A_V2", "20B_V3", "20C_V3", "20紧固", "治具示意", "蜡头｜", "06_X滑车", "13_EBB36", "14_30mL", "11_回抽")


def read_stl_tris(path: Path) -> "np.ndarray":
    data = path.read_bytes()
    n = struct.unpack_from("<I", data, 80)[0]
    dt = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("a", "<u2")])
    return np.frombuffer(data, dtype=dt, offset=84, count=n)["v"].astype(np.float64).copy()


def inv_22a(tris: "np.ndarray", side: str, y_front: float = 90.05) -> "np.ndarray":
    w = np.empty_like(tris)
    w[:, :, 0] = (165.0 - tris[:, :, 0]) if side == "R" else (-165.0 + tris[:, :, 0])
    w[:, :, 1] = tris[:, :, 2] + y_front
    w[:, :, 2] = tris[:, :, 1] + 21.0
    return w


def inv_22b(tris: "np.ndarray", side: str, y_rear: float = 3.00) -> "np.ndarray":
    w = np.empty_like(tris)
    w[:, :, 0] = (165.0 + tris[:, :, 0]) if side == "R" else (-165.0 - tris[:, :, 0])
    w[:, :, 1] = y_rear - tris[:, :, 2]
    w[:, :, 2] = tris[:, :, 1] + 21.0
    return w


def inv_22c(tris: "np.ndarray", side: str, y_knob_rear: float = -27.8) -> "np.ndarray":
    w = np.empty_like(tris)
    w[:, :, 0] = (165.0 if side == "R" else -165.0) + tris[:, :, 0]
    w[:, :, 1] = y_knob_rear + tris[:, :, 2]
    w[:, :, 2] = 57.5 + tris[:, :, 1]
    return w


def inv_21(tris: "np.ndarray", side: str) -> "np.ndarray":
    w = np.empty_like(tris)
    if side == "R":
        w[:, :, 0], w[:, :, 1], w[:, :, 2] = 194.0 - tris[:, :, 2], 153.0 - tris[:, :, 0], tris[:, :, 1] + 59.5
    else:
        w[:, :, 0], w[:, :, 1], w[:, :, 2] = tris[:, :, 2] - 194.0, tris[:, :, 0] + 153.0, tris[:, :, 1] + 59.5
    return w


def set_color(obj, color) -> None:
    obj.color = color
    if obj.data and hasattr(obj.data, "materials"):
        obj.data.materials.clear()
        mat = bpy.data.materials.new(obj.name + "_mat")
        mat.use_nodes = False
        mat.diffuse_color = color
        obj.data.materials.append(mat)


def make_obj(name: str, tris: "np.ndarray", color):
    mesh = bpy.data.meshes.new(name + "_m")
    flat = tris.reshape(-1, 3)
    verts, inv = np.unique(np.round(flat, 5), axis=0, return_inverse=True)
    mesh.from_pydata(verts.tolist(), [], inv.reshape(-1, 3).tolist())
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    set_color(obj, color)
    return obj


def add_cyl(name: str, p0: "Vector", p1: "Vector", dia: float, color, verts: int = 24, roll_deg: float = 0.0):
    vec = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=0.5 * dia, depth=vec.length, location=0.5 * (p0 + p1))
    obj = bpy.context.active_object
    obj.name, obj.rotation_mode = name, "QUATERNION"
    q = Vector((0, 0, 1)).rotation_difference(vec.normalized())
    if roll_deg:
        q = q @ Matrix.Rotation(math.radians(roll_deg), 3, "Z").to_quaternion()
    obj.rotation_quaternion = q
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    set_color(obj, color)
    return obj


def add_tnut(name: str, center: tuple[float, float, float], size: tuple[float, float, float], color=C_SILVER):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center)
    obj = bpy.context.active_object
    obj.name, obj.scale = name, size
    bpy.ops.object.transform_apply(scale=True)
    set_color(obj, color)
    return obj


def add_m5_screw(prefix: str, head_base: "Vector", tip: "Vector", head_h: float = 5.0, shaft_dia: float = 5.0, head_dia: float = 8.5, color=C_GOLD):
    d = (tip - head_base).normalized()
    return [
        add_cyl(f"{prefix}_hd", head_base - d * head_h, head_base, head_dia, color, verts=28),
        add_cyl(f"{prefix}_sh", head_base, tip, shaft_dia, color, verts=24),
    ]


def setup_workbench(sc):
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light, sc.display.shading.color_type = "STUDIO", "OBJECT"
    sc.display.shading.show_object_outline = True
    sc.display.shading.object_outline_color = (0.08, 0.09, 0.11)
    sc.display.shading.show_cavity, sc.display.shading.cavity_type = True, "BOTH"
    sc.display.shading.cavity_ridge_factor, sc.display.shading.cavity_valley_factor = 0.65, 0.85
    sc.world.use_nodes = False
    sc.world.color = (0.96, 0.955, 0.94)
    sc.render.resolution_percentage = 100
    cd = bpy.data.cameras.new("GuideCam")
    cd.clip_start, cd.clip_end = 1.0, 5000.0
    cam = bpy.data.objects.new("GuideCam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return cam


def render_cam(sc, cam, eye, target, w: int, h: int, path: Path, lens: float = 48.0, proj_pts: dict | None = None) -> dict:
    cam.data.lens = lens
    cam.location = Vector(eye)
    cam.rotation_euler = (Vector(target) - cam.location).normalized().to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = str(path)
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
    out = {}
    if proj_pts:
        for k, (p0, p1) in proj_pts.items():
            uv0 = world_to_camera_view(sc, cam, Vector(p0))
            uv1 = world_to_camera_view(sc, cam, Vector(p1))
            out[k] = ([round(float(uv0.x * w), 1), round(float((1.0 - uv0.y) * h), 1)],
                      [round(float(uv1.x * w), 1), round(float((1.0 - uv1.y) * h), 1)])
    return out


def gantry_mat(deg: float, dy: float) -> "Matrix":
    piv = Vector((0.0, 55.0, 95.0))
    return Matrix.Translation((0.0, dy, 0.0)) @ Matrix.Translation(piv) @ Matrix.Rotation(math.radians(-deg), 4, "X") @ Matrix.Translation(-piv)


def center_tris(tris: "np.ndarray") -> "np.ndarray":
    flat = tris.reshape(-1, 3)
    return tris - 0.5 * (flat.min(axis=0) + flat.max(axis=0))


def render_blender() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    sc = next((s for s in bpy.data.scenes if s.name.startswith("44")), bpy.data.scenes[0])
    bpy.context.window.scene = sc
    cam = setup_workbench(sc)
    t22a, t22b, t22c = read_stl_tris(STL_22A), read_stl_tris(STL_22B), read_stl_tris(STL_22C)

    scene_orig = [o for o in list(sc.objects) if o != cam]
    for o in scene_orig:
        o.hide_render = True

    iso_specs = [
        ("22a", inv_22a(t22a, "R", 90.0), C_22A, (62, -56, 32), (0, 0, 0), (-54, 62, -24), (0, 0, -2), 50.0),
        ("22b", inv_22b(t22b, "R", 3.0), C_22B, (56, -64, 30), (0, -1, 0), (-48, 52, 54), (0, -2, 4), 50.0),
        ("22c", t22c, C_22C, (26, -22, 24), (0, 0, 0), (26, 22, -24), (0, 0, 0), 52.0),
    ]
    for name, tr, col, e1, t1, e2, t2, lens in iso_specs:
        obj = make_obj(f"ISO_{name}", center_tris(tr), col)
        render_cam(sc, cam, e1, t1, 490, 310, OUT_DIR / f"_tmp_p1_{name}_f.png", lens=lens)
        render_cam(sc, cam, e2, t2, 490, 310, OUT_DIR / f"_tmp_p1_{name}_b.png", lens=lens)
        obj.hide_render = True

    anchors: dict = {}
    exp_objs = [
        make_obj("EXP_22B", inv_22b(t22b, "R", 3.0), C_22B),
        add_cyl("EXP_NUT", Vector((165.0, -8.2, 74.0)), Vector((165.0, -3.7, 74.0)), 9.2, C_SILVER, verts=6, roll_deg=30.0),
        *add_m5_screw("EXP_M5", Vector((165.0, -35.0, 57.5)), Vector((165.0, -10.0, 57.5))),
        make_obj("EXP_22C", inv_22c(t22c, "R", -55.0), C_22C),
    ]
    anchors["p2_l"] = render_cam(
        sc, cam, (242.0, -90.0, 92.0), (165.0, -20.0, 54.0), 740, 560, OUT_DIR / "_tmp_p2_left.png", lens=42.0,
        proj_pts={"nut": ((165.0, -5.8, 70.0), (165.0, -5.8, 63.0)), "knob": ((165.0, -45.5, 57.5), (165.0, -40.5, 57.5)), "bore": ((165.0, -20.0, 57.5), (165.0, -13.5, 57.5))},
    )
    for o in exp_objs:
        o.hide_render = True

    pre_objs = [
        make_obj("PRE_22B", inv_22b(t22b, "R", 3.0), C_22B),
        add_cyl("PRE_NUT", Vector((165.0, -7.8, 57.5)), Vector((165.0, -3.8, 57.5)), 8.8, C_SILVER, verts=6, roll_deg=30.0),
        *add_m5_screw("PRE_M5", Vector((165.0, -22.0, 57.5)), Vector((165.0, 3.0, 57.5))),
        make_obj("PRE_22C", inv_22c(t22c, "R", -30.8), C_22C),
    ]
    render_cam(sc, cam, (226.0, -72.0, 86.0), (165.0, -12.0, 46.0), 740, 560, OUT_DIR / "_tmp_p2_right.png", lens=48.0)
    for o in pre_objs:
        o.hide_render = True

    gantry_rot, slider_y = [], []
    for o in scene_orig:
        if o.type != "MESH":
            continue
        if any(k in o.name for k in HIDE_KWS):
            o.hide_render = o.hide_viewport = True
            continue
        o.hide_render = False
        nm = o.name
        if any(k in nm for k in GANTRY_ROT_KWS):
            gantry_rot.append(o); set_color(o, C_GANTRY)
        elif any(k in nm for k in SLIDER_Y_KWS):
            slider_y.append(o); set_color(o, C_SLIDER)
        elif "MGNR9" in nm or "导轨" in nm:
            set_color(o, C_MGNR9)
        elif "型材｜" in nm or "2040" in nm:
            set_color(o, C_RAIL)
        else:
            set_color(o, C_FRAME)

    orig_rot, orig_sli = {o.name: o.matrix_world.copy() for o in gantry_rot}, {o.name: o.matrix_world.copy() for o in slider_y}
    make_obj("ASM_22A_R", inv_22a(t22a, "R", 90.05), C_22A); make_obj("ASM_22A_L", inv_22a(t22a, "L", 90.05), C_22A)
    make_obj("ASM_21_R", inv_21(read_stl_tris(STL_21R), "R"), C_21); make_obj("ASM_21_L", inv_21(read_stl_tris(STL_21L), "L"), C_21)
    add_m5_screw("H22A_TOP", Vector((165.0, 109.0, 44.1)), Vector((165.0, 109.0, 34.1)))
    add_tnut("H22A_TOP_TN", (165.0, 109.0, 36.2), (8.0, 11.0, 4.2))
    add_m5_screw("H22A_OUT1", Vector((180.25, 98.0, 29.0)), Vector((170.25, 98.0, 29.0)))
    add_m5_screw("H22A_OUT2", Vector((180.25, 111.0, 29.0)), Vector((170.25, 111.0, 29.0)))

    m_rot_f, m_sli_f = gantry_mat(0.0, -65.0), Matrix.Translation((0.0, -65.0, 0.0))
    for o in gantry_rot: o.matrix_world = m_rot_f @ orig_rot[o.name]
    for o in slider_y: o.matrix_world = m_sli_f @ orig_sli[o.name]
    render_cam(sc, cam, (305.0, -40.0, 138.0), (165.0, 92.0, 48.0), 740, 560, OUT_DIR / "_tmp_p3_left.png", lens=44.0)
    anchors["p3_r"] = render_cam(
        sc, cam, (222.0, 116.0, 138.0), (166.0, 105.0, 39.0), 740, 560, OUT_DIR / "_tmp_p3_right.png", lens=48.0,
        proj_pts={"top": ((165.0, 109.0, 62.0), (165.0, 109.0, 50.5)), "o1": ((193.0, 98.0, 38.0), (185.5, 98.0, 31.5)), "o2": ((193.0, 111.0, 38.0), (185.5, 111.0, 31.5))},
    )

    for o in gantry_rot: o.matrix_world = orig_rot[o.name]
    for o in slider_y: o.matrix_world = orig_sli[o.name]
    anchors["p4_l"] = render_cam(
        sc, cam, (205.0, 425.0, 285.0), (0.0, 72.0, 55.0), 740, 560, OUT_DIR / "_tmp_p4_left.png", lens=36.0,
        proj_pts={"pushL": ((-165.0, 12.0, 95.0), (-165.0, 82.0, 95.0)), "pushR": ((165.0, 12.0, 95.0), (165.0, 82.0, 95.0))},
    )

    o22b_r, o22b_l = make_obj("ASM_22B_R", inv_22b(t22b, "R", 3.00), C_22B), make_obj("ASM_22B_L", inv_22b(t22b, "L", 3.00), C_22B)
    o22c_r_pre, o22c_l_pre = make_obj("ASM_22C_R_PRE", inv_22c(t22c, "R", -30.8), C_22C), make_obj("ASM_22C_L_PRE", inv_22c(t22c, "L", -30.8), C_22C)
    hw_22b_pre = [
        *add_m5_screw("H22B_OUT1", Vector((180.30, -18.0, 29.0)), Vector((170.30, -18.0, 29.0))),
        *add_m5_screw("H22B_OUT2", Vector((180.30, -3.0, 29.0)), Vector((170.30, -3.0, 29.0))),
        *add_m5_screw("H22B_JS_PRE", Vector((165.0, -22.0, 57.5)), Vector((165.0, 3.0, 57.5))),
        add_cyl("H22B_NUT", Vector((165.0, -7.8, 57.5)), Vector((165.0, -3.8, 57.5)), 8.8, C_SILVER, verts=6, roll_deg=30.0),
    ]
    anchors["p4_r"] = render_cam(
        sc, cam, (268.0, -82.0, 108.0), (166.0, 14.0, 46.0), 740, 560, OUT_DIR / "_tmp_p4_right.png", lens=46.0,
        proj_pts={"o1": ((193.0, -18.0, 38.0), (185.5, -18.0, 31.5)), "o2": ((193.0, -3.0, 38.0), (185.5, -3.0, 31.5))},
    )

    o22c_r_pre.hide_render = o22c_l_pre.hide_render = True
    for o in hw_22b_pre[4:6]: o.hide_render = True
    o22c_r_lock, o22c_l_lock = make_obj("ASM_22C_R_LOCK", inv_22c(t22c, "R", -27.8), C_22C), make_obj("ASM_22C_L_LOCK", inv_22c(t22c, "L", -27.8), C_22C)
    hw_js_lock = add_m5_screw("H22B_JS_LOCK", Vector((165.0, -19.0, 57.5)), Vector((165.0, 6.0, 57.5)))
    anchors["p5_l"] = render_cam(
        sc, cam, (240.0, -68.0, 96.0), (165.0, -2.0, 50.0), 740, 560, OUT_DIR / "_tmp_p5_left.png", lens=52.0,
        proj_pts={"tight": ((165.0, -30.0, 57.5), (165.0, -20.0, 57.5))},
    )
    anchors["p5_r"] = render_cam(
        sc, cam, (315.0, -86.0, 136.0), (165.0, 48.0, 48.0), 740, 560, OUT_DIR / "_tmp_p5_right.png", lens=45.0,
        proj_pts={"front": ((165.0, -28.0, 57.5), (165.0, -10.0, 57.5)), "rear": ((165.0, 114.0, 56.0), (165.0, 92.0, 56.0))},
    )

    m90 = gantry_mat(90.0, 0.0)
    for o in gantry_rot: o.matrix_world = m90 @ orig_rot[o.name]
    anchors["p6_l"] = render_cam(
        sc, cam, (315.0, 228.0, 148.0), (165.0, 86.0, 58.0), 740, 560, OUT_DIR / "_tmp_p6_left.png", lens=44.0,
        proj_pts={"gap": ((165.0, 100.0, 83.0), (165.0, 100.0, 63.0))},
    )

    for o in [o22b_r, o22b_l, o22c_r_lock, o22c_l_lock, *hw_22b_pre[:4], *hw_22b_pre[6:], *hw_js_lock]:
        o.hide_render = True
    make_obj("PARK_22B_R", inv_22b(t22b, "R", -201.0), C_22B); make_obj("PARK_22B_L", inv_22b(t22b, "L", -201.0), C_22B)
    make_obj("PARK_22C_R", inv_22c(t22c, "R", -231.8), C_22C); make_obj("PARK_22C_L", inv_22c(t22c, "L", -231.8), C_22C)
    add_m5_screw("PARK_OUT1", Vector((180.30, -222.0, 29.0)), Vector((170.30, -222.0, 29.0)))
    add_m5_screw("PARK_OUT2", Vector((180.30, -207.0, 29.0)), Vector((170.30, -207.0, 29.0)))
    mr90, ms196 = gantry_mat(90.0, -196.0), Matrix.Translation((0.0, -196.0, 0.0))
    for o in gantry_rot: o.matrix_world = mr90 @ orig_rot[o.name]
    for o in slider_y: o.matrix_world = ms196 @ orig_sli[o.name]
    anchors["p6_r"] = render_cam(
        sc, cam, (395.0, -325.0, 222.0), (145.0, -62.0, 52.0), 740, 560, OUT_DIR / "_tmp_p6_right.png", lens=42.0,
        proj_pts={"slide": ((165.0, -25.0, 95.0), (165.0, -165.0, 95.0))},
    )
    ANCHOR_JSON.write_text(json.dumps(anchors, indent=2), encoding="utf-8")
    print("BLENDER_RAW_VIEWS_OK")


def _fonts():
    return (
        ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 22),
        ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 16),
        ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14),
    )


def draw_badge(draw, xy: tuple[int, int], text: str, font, bg=(25, 25, 25), fg=(255, 255, 255), border=None):
    x, y = xy
    bb = draw.textbbox((0, 0), text, font=font)
    w, h = bb[2] - bb[0] + 16, bb[3] - bb[1] + 10
    draw.rectangle([x, y, x + w, y + h], fill=bg, outline=border or bg, width=2)
    draw.text((x + 8, y + 4), text, font=font, fill=fg)


def draw_arrow(draw, p0: tuple[float, float], p1: tuple[float, float], color=(233, 106, 38), width: int = 5):
    draw.line([p0, p1], fill=color, width=width)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    sz = 14
    pts = [p1, (p1[0] + sz * math.cos(ang + 2.65), p1[1] + sz * math.sin(ang + 2.65)),
           (p1[0] + sz * math.cos(ang - 2.65), p1[1] + sz * math.sin(ang - 2.65))]
    draw.polygon(pts, fill=color)


def make_header_canvas(w: int, h: int, title: str, subtitle: str, f_title, f_sub):
    img = Image.new("RGB", (w, h), (245, 244, 240))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, w, 68], fill=(236, 234, 228))
    draw.line([(0, 68), (w, 68)], fill=(25, 25, 25), width=3)
    draw.rectangle([16, 16, 26, 52], fill=(233, 106, 38))
    draw.text((38, 12), title, font=f_title, fill=(25, 25, 25))
    draw.text((38, 42), subtitle, font=f_sub, fill=(85, 85, 85))
    return img, draw


def compose_views() -> None:
    f_title, f_bold, f_reg = _fonts()
    anc = json.loads(ANCHOR_JSON.read_text(encoding="utf-8"))

    tiles = [
        ("_tmp_p1_22a_f.png", "22A 正面｜高墙贴住滑座 + 跨轨门洞", (10, 158, 143)),
        ("_tmp_p1_22b_f.png", "22B 前面｜开放双颊 + M5 顶丝过孔", (235, 107, 26)),
        ("_tmp_p1_22c_f.png", "22C 正面｜Ø8.7 大沉孔压入螺钉头", (46, 56, 71)),
        ("_tmp_p1_22a_b.png", "22A 底后｜凸起防剪键入 2040 顶槽", (10, 158, 143)),
        ("_tmp_p1_22b_b.png", "22B 顶后｜菱形 45° M5 六角螺母槽", (235, 107, 26)),
        ("_tmp_p1_22c_b.png", "22C 背面｜Ø4.5 通孔供 4mm 扳手加力", (46, 56, 71)),
    ]
    pw, ph, gap, pad = 490, 310, 16, 18
    w1, h1 = pad * 2 + 3 * pw + 2 * gap, 68 + 14 + 2 * (ph + 34) + gap + 52
    c1, d1 = make_header_canvas(w1, h1, "零、装前零件清点与正反面辨认（每样打印 ×2 · 左右通用）",
                                "图例：青绿 = 22A 后止挡 | 亮橙 = 22B 前顶紧锁块 | 炭黑 = 22C 旋钮 | 金 = M5 螺钉 | 银 = 螺母/T 螺母", f_title, f_reg)
    for idx, (fn, cap, swatch) in enumerate(tiles):
        r, c = divmod(idx, 3)
        x, y = pad + c * (pw + gap), 82 + r * (ph + 34 + gap)
        c1.paste(Image.open(OUT_DIR / fn).convert("RGB"), (x, y))
        d1.rectangle([x, y, x + pw - 1, y + ph + 32], outline=(25, 25, 25), width=2)
        d1.rectangle([x, y + ph, x + pw - 1, y + ph + 32], fill=(255, 255, 255))
        d1.rectangle([x + 8, y + ph + 7, x + 22, y + ph + 25], fill=swatch, outline=(25, 25, 25), width=1)
        d1.text((x + 30, y + ph + 6), cap, font=f_bold, fill=(25, 25, 25))
    draw_badge(d1, (pad, h1 - 42), "左右两侧合计所需库存五金：M5×10 圆柱头 ×10~14（含外2+顶1）、20系列 M5 T螺母 ×10~14、M5×25(或M5×20) ×2、标准 M5 六角螺母 ×2",
               f_reg, bg=(254, 243, 199), fg=(120, 53, 15), border=(245, 158, 11))
    c1.save(OUT_DIR / "step_01_parts_id.png", optimize=True)

    pw2, ph2, gap2, pad2 = 740, 560, 20, 18
    xl, xr, y0 = pad2, pad2 + pw2 + gap2, 82

    def pt(panel_key: str, item_key: str, x_off: int):
        a0, a1 = anc[panel_key][item_key]
        return (x_off + a0[0], y0 + a0[1]), (x_off + a1[0], y0 + a1[1])

    pairs = [
        ("step_02_preassemble_22bc.png", "_tmp_p2_left.png", "_tmp_p2_right.png",
         "Step 1｜桌面预装 22B + 22C + M5 顶丝（左右各 1 套）",
         "先在桌面试装防掉螺母；0.8 mm 喷嘴件若孔槽微紧先用小锉/倒角刀轻修顺畅",
         [("1a 爆炸装配顺序", (36, 98), (25, 25, 25), (255, 255, 255)),
          ("① 银色 M5 螺母直接落入顶槽", (36, 138), (255, 255, 255), (25, 25, 25)),
          ("② 22C 大沉孔套压 M5×25 头，再旋入 22B", (36, 594), (255, 255, 255), (25, 25, 25))],
         [("1b 预装完成态（带到机架前）", (796, 98), (21, 128, 61), (255, 255, 255)),
          ("先旋到螺杆尾端与 22B 后壁平齐即可", (796, 594), (255, 255, 255), (25, 25, 25))],
         [pt("p2_l", "nut", xl), pt("p2_l", "knob", xl), pt("p2_l", "bore", xl)]),
        ("step_03_install_22a.png", "_tmp_p3_left.png", "_tmp_p3_right.png",
         "Step 2｜拆旧 20B/20C，永久装死后止挡 22A（先将龙门前推让空）",
         "提示：若暂未装 21_V2（蓝），可使 22A 后端对齐 2040 后段 Y≈118（高墙前壁正对导轨尾后 10 mm）",
         [("2a 跨轨落槽定位（龙门已前移让出后段）", (36, 98), (10, 158, 143), (255, 255, 255)),
          ("后缘距蓝色 21_V2 留约 2 mm 缝，顶部防剪键卡入 T 槽", (36, 594), (255, 255, 255), (25, 25, 25))],
         [("2b 外 2 + 顶 1 三向必锁死", (796, 98), (180, 83, 9), (255, 255, 255)),
          ("锁 3 颗 M5×10 + T螺母（装死后永不拆）", (796, 594), (255, 255, 255), (25, 25, 25))],
         [pt("p3_r", "top", xr), pt("p3_r", "o1", xr), pt("p3_r", "o2", xr)]),
        ("step_04_seat_gantry_and_22b.png", "_tmp_p4_left.png", "_tmp_p4_right.png",
         "Step 3｜双侧龙门同步后推顶紧 22A，在前侧装紧 22B 底座",
         "注意左右两侧必须同时贴死 22A（防 X 龙门斜偏）；22B 后壁距 02_V3 前墙留 ~3 mm 缝再锁外侧",
         [("3a 双侧同步推到底（看左右 02_V3 均贴住 22A）", (36, 98), (25, 25, 25), (255, 255, 255)),
          ("先沿轨推死贴紧后，再装前方 22B", (36, 594), (255, 255, 255), (25, 25, 25))],
         [("3b 跨轨放上 22B 并锁紧外侧 2 颗 M5×10", (796, 98), (235, 107, 26), (255, 255, 255)),
          ("留 ~3 mm 预压缝后锁紧外侧 M5×10（顶丝先别顶）", (796, 594), (255, 255, 255), (25, 25, 25))],
         [pt("p4_l", "pushL", xl), pt("p4_l", "pushR", xl), pt("p4_r", "o1", xr), pt("p4_r", "o2", xr)]),
        ("step_05_zero_play_lock.png", "_tmp_p5_left.png", "_tmp_p5_right.png",
         "Step 4｜拧紧 22C 顶丝实现零间隙锁死 + 自检（左侧完全相同）",
         "22C 底部悬离 MGNR9 导轨顶 3.85 mm 绝不刮轨；锁死后建议复跑一次 9 点床网 FOLDMIX_MESH_START",
         [("4a 顶丝出头紧顶 02_V3 前壁", (36, 98), (235, 107, 26), (255, 255, 255)),
          ("顺时针手拧顶死 + 穿 4mm 内六角拧 1/4 圈", (36, 594), (255, 255, 255), (25, 25, 25))],
         [("4b 前顶后挡夹死滑座 · 手推立柱 0 旷量", (796, 98), (21, 128, 61), (255, 255, 255)),
          ("22A 后硬顶 + 22B 前顶丝双侧夹死完成", (796, 594), (255, 255, 255), (25, 25, 25))],
         [pt("p5_l", "tight", xl), pt("p5_r", "front", xr), pt("p5_r", "rear", xr)]),
        ("step_06_fold_and_retract.png", "_tmp_p6_left.png", "_tmp_p6_right.png",
         "Step 5｜日常折叠 90° 与回抽 196 mm 收纳操作（22A 永不拆卸）",
         "仅需松 22C 顶丝并拧松 22B 外侧两颗 M5×10 半圈：前推 22B 至型材前端（若留旧 11 卡扣则提下 22B）",
         [("5a 直接向后折倒 90°（先过 22A 上方）", (36, 98), (10, 158, 143), (255, 255, 255)),
          ("立柱底座自 22A 顶部 24.09 mm 净空越过", (36, 594), (255, 255, 255), (25, 25, 25))],
         [("5b 松 22B 前移让位 · 整机前滑 196 mm", (796, 98), (25, 25, 25), (255, 255, 255)),
          ("22B 退到 2040 最前段（或提下暂放）· 22A 原位不动", (796, 594), (255, 255, 255), (25, 25, 25))],
         [pt("p6_l", "gap", xl), pt("p6_r", "slide", xr)]),
    ]
    w2, h2 = pad2 * 2 + pw2 * 2 + gap2, 68 + 14 + ph2 + 16
    for out_name, fn_l, fn_r, title, sub, badges_l, badges_r, arrows in pairs:
        img, draw = make_header_canvas(w2, h2, title, sub, f_title, f_reg)
        img.paste(Image.open(OUT_DIR / fn_l).convert("RGB"), (xl, y0))
        img.paste(Image.open(OUT_DIR / fn_r).convert("RGB"), (xr, y0))
        draw.rectangle([xl, y0, xl + pw2 - 1, y0 + ph2 - 1], outline=(25, 25, 25), width=2)
        draw.rectangle([xr, y0, xr + pw2 - 1, y0 + ph2 - 1], outline=(25, 25, 25), width=2)
        for p0, p1 in arrows:
            draw_arrow(draw, p0, p1)
        for txt, xy, bg, fg in badges_l + badges_r:
            draw_badge(draw, xy, txt, f_bold, bg=bg, fg=fg, border=(25, 25, 25))
        img.save(OUT_DIR / out_name, optimize=True)

    for tmp in list(OUT_DIR.glob("_tmp_*.png")) + [ANCHOR_JSON]:
        if tmp.exists():
            tmp.unlink()
    print("COMPOSED_6_GUIDE_VIEWS_PASS")


if __name__ == "__main__":
    compose_views() if "--compose" in sys.argv else render_blender()
