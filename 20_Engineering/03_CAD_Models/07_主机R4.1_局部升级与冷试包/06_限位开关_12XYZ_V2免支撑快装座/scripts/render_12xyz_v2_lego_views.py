#!/usr/bin/env python3
"""Render high-contrast LEGO-style assembly & part-ID views for 12XYZ_V2 using Blender 4.5."""
from __future__ import annotations

import json
import sys
from pathlib import Path

if "--compose" in sys.argv:
    from PIL import Image, ImageDraw
else:
    import bpy
    import numpy as np
    from mathutils import Vector

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parents[3]
BLEND_PATH = ROOT / "20_Engineering/03_CAD_Models/03_主机R4.0改_路线1与免烙铁V3/03_总装模型与校验图/模型文件_R4.0改_最终总装.blend"
STL_06S = ROOT / "20_Engineering/03_CAD_Models/04_PLA打印头_SpritePro转接板_参数化/01_兜底方案与参考件/06S_SpritePro_专用一体滑车_A1_55mm.stl"
OUT_DIR = HERE / "audit" / "lego_views"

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


def set_obj_color(obj: bpy.types.Object, color: tuple[float, float, float, float]) -> None:
    obj.color = color
    if obj.data and hasattr(obj.data, "materials"):
        obj.data.materials.clear()
        mat = bpy.data.materials.new(obj.name + "_lego_mat")
        mat.use_nodes = False
        mat.diffuse_color = color
        obj.data.materials.append(mat)


def make_mesh_obj(name: str, tris: np.ndarray, color: tuple[float, float, float, float]) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name + "_mesh")
    verts = tris.reshape(-1, 3)
    faces = [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(tris))]
    mesh.from_pydata(verts.tolist(), [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    set_obj_color(obj, color)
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


def add_cylinder_part(name: str, p0: Vector, p1: Vector, dia: float, color: tuple[float, float, float, float], verts: int = 24) -> bpy.types.Object:
    vec = p1 - p0
    length = vec.length
    mid = 0.5 * (p0 + p1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=0.5 * dia, depth=length, location=mid)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(vec.normalized())
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    set_obj_color(obj, color)
    return obj


def add_box_part(name: str, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, color: tuple[float, float, float, float]) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(scale=True)
    set_obj_color(obj, color)
    return obj


def world_bbox(obj: bpy.types.Object) -> dict[str, list[float]]:
    pts = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    zs = [p.z for p in pts]
    return {
        "min": [round(min(xs), 2), round(min(ys), 2), round(min(zs), 2)],
        "max": [round(max(xs), 2), round(max(ys), 2), round(max(zs), 2)],
        "size": [round(max(xs) - min(xs), 2), round(max(ys) - min(ys), 2), round(max(zs) - min(zs), 2)],
    }


def setup_render(sc: bpy.types.Scene, bg=(0.96, 0.955, 0.94)) -> bpy.types.Object:
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "OBJECT"
    sc.display.shading.show_object_outline = True
    sc.display.shading.object_outline_color = (0.08, 0.09, 0.11)
    sc.display.shading.show_cavity = True
    sc.display.shading.cavity_type = "BOTH"
    sc.display.shading.cavity_ridge_factor = 0.65
    sc.display.shading.cavity_valley_factor = 0.85
    sc.world.use_nodes = False
    sc.world.color = bg
    sc.render.resolution_percentage = 100
    cam_data = bpy.data.cameras.new("LegoCam")
    cam_data.lens = 45
    cam_data.clip_start = 1.0
    cam_data.clip_end = 5000.0
    cam = bpy.data.objects.new("LegoCam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return cam


def render_view(sc: bpy.types.Scene, cam: bpy.types.Object, eye: Vector, target: Vector, w: int, h: int, out_path: Path, lens: float = 48.0) -> None:
    cam.data.lens = lens
    cam.location = eye
    cam.rotation_euler = (target - eye).normalized().to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)


def compose_views() -> None:
    def paste_panel_pair(left_path: Path, right_path: Path, out_path: Path, gap: int = 18) -> None:
        left_img = Image.open(left_path).convert("RGB")
        right_img = Image.open(right_path).convert("RGB")
        w = left_img.width + gap + right_img.width
        h = max(left_img.height, right_img.height)
        canvas = Image.new("RGB", (w, h), (245, 244, 240))
        canvas.paste(left_img, (0, 0))
        canvas.paste(right_img, (left_img.width + gap, 0))
        draw = ImageDraw.Draw(canvas)
        draw.rectangle([0, 0, left_img.width - 1, left_img.height - 1], outline=(25, 25, 25), width=3)
        draw.rectangle([left_img.width + gap, 0, w - 1, right_img.height - 1], outline=(25, 25, 25), width=3)
        canvas.save(out_path, optimize=True)

    def paste_top_bottom_grid(img_paths: list[Path], out_path: Path, gap: int = 12) -> None:
        imgs = [Image.open(p).convert("RGB") for p in img_paths]
        cols = 4
        pw, ph = imgs[0].size
        w = cols * pw + (cols - 1) * gap
        h = 2 * ph + gap
        canvas = Image.new("RGB", (w, h), (245, 244, 240))
        draw = ImageDraw.Draw(canvas)
        for idx, im in enumerate(imgs):
            r, c = divmod(idx, cols)
            x = c * (pw + gap)
            y = r * (ph + gap)
            canvas.paste(im, (x, y))
            draw.rectangle([x, y, x + pw - 1, y + ph - 1], outline=(25, 25, 25), width=2)
        canvas.save(out_path, optimize=True)

    paste_panel_pair(OUT_DIR / "_tmp_v3_left.png", OUT_DIR / "_tmp_v3_right.png", OUT_DIR / "view_03_12x_wide_detail.png")
    paste_panel_pair(OUT_DIR / "_tmp_v4_left.png", OUT_DIR / "_tmp_v4_right.png", OUT_DIR / "view_04_12y_wide_detail.png")
    paste_panel_pair(OUT_DIR / "_tmp_v5_left.png", OUT_DIR / "_tmp_v5_right.png", OUT_DIR / "view_05_12z_wide_detail.png")
    front_paths = [OUT_DIR / f"_tmp_iso_f{i}.png" for i in range(4)]
    back_paths = [OUT_DIR / f"_tmp_iso_b{i}.png" for i in range(4)]
    paste_top_bottom_grid(front_paths + back_paths, OUT_DIR / "view_02_parts_id.png")
    for p in list(OUT_DIR.glob("_tmp_*.png")):
        p.unlink()
    print("COMPOSED_ALL_VIEWS_OK")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    sc = bpy.context.scene

    # Hide old parts, wax head, jigs, and floating reference cubes (e.g. 测试/辅助/参照/方块)
    for o in sc.objects:
        if o.name in OLD_NAMES or any(k in o.name for k in ("蜡头｜", "治具示意", "辅助", "参考", "尺寸块", "对比")):
            o.hide_viewport = True
            o.hide_render = True
        elif o.type == "MESH" and not o.hide_render:
            bb = world_bbox(o)
            # Hide any tiny floating calibration blocks above X-beam center (X in [-30,60], Z in [200,320], small volume)
            if -20 <= bb["min"][0] and bb["max"][0] <= 60 and 180 <= bb["min"][2] and bb["max"][2] <= 340 and max(bb["size"]) < 90 and "打印件" not in o.name and "型材" not in o.name:
                o.hide_viewport = True
                o.hide_render = True

    # Recolor existing scene for crisp LEGO contrast
    for o in sc.objects:
        if o.type != "MESH" or o.hide_render:
            continue
        nm = o.name
        if "开关组件_SS-5GL2" in nm:
            set_obj_color(o, (0.11, 0.13, 0.17, 1.0))
        elif "滚轮拨杆" in nm:
            set_obj_color(o, (0.93, 0.13, 0.13, 1.0))
        elif "型材｜" in nm:
            set_obj_color(o, (0.83, 0.85, 0.88, 1.0))
        elif "热床平台" in nm or "07_Y热床" in nm:
            set_obj_color(o, (0.58, 0.62, 0.68, 1.0))
        elif "传动｜" in nm or "运动｜" in nm:
            set_obj_color(o, (0.64, 0.67, 0.72, 1.0))
        else:
            set_obj_color(o, (0.76, 0.78, 0.81, 1.0))

    # Align dual Z switches inward by 0.95 mm to match 5.00 mm V2 plates
    for nm, dx in [
        ("电控｜右Z限位开关组件_SS-5GL2壳体.001", -0.95),
        ("电控｜右Z限位_滚轮拨杆.001", -0.95),
        ("电控｜左Z限位开关组件_SS-5GL2壳体.001", +0.95),
        ("电控｜左Z限位_滚轮拨杆.001", +0.95),
    ]:
        sc.objects[nm].location.x += dx
    bpy.context.view_layer.update()

    c_12x = (0.06, 0.45, 0.94, 1.0)
    c_12y = (0.04, 0.64, 0.46, 1.0)
    c_12zl = (0.94, 0.38, 0.08, 1.0)
    c_12zr = (0.56, 0.22, 0.86, 1.0)

    o12x = make_mesh_obj("V2_12X", inv_12x(read_stl_tris(HERE / "12X_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl")), c_12x)
    o12y = make_mesh_obj("V2_12Y", inv_12y(read_stl_tris(HERE / "12Y_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl")), c_12y)
    o12zl = make_mesh_obj("V2_12Z_L", inv_12zl(read_stl_tris(HERE / "12Z左_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl")), c_12zl)
    o12zr = make_mesh_obj("V2_12Z_R", inv_12zr(read_stl_tris(HERE / "12Z右_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl")), c_12zr)
    o06s = make_mesh_obj("V2_06S", inv_06s(read_stl_tris(STL_06S)), (0.48, 0.60, 0.76, 1.0))
    # Do not place an opaque giant box for Sprite Pro so 06S and X-beam stay unobstructed in overview & 12X wide shots

    gold = (0.94, 0.78, 0.12, 1.0)
    silver = (0.86, 0.88, 0.92, 1.0)

    # M2 shafts + M2 screw heads + M2 hex nuts (verts=6 for hex nuts!)
    # 12X: M2x16 inserts from front (-Y) toward back (+Y); nut at back (+Y)
    add_cylinder_part("HW_12X_M2_1", Vector((-139.30, -15.65, 142.00)), Vector((-139.30, 2.00, 142.00)), 2.0, gold)
    add_cylinder_part("HW_12X_M2_1_hd", Vector((-139.30, -15.65, 142.00)), Vector((-139.30, -14.05, 142.00)), 3.8, gold)
    add_cylinder_part("HW_12X_M2_1_nut", Vector((-139.30, -1.55, 142.00)), Vector((-139.30, 0.20, 142.00)), 4.6, silver, verts=6)
    add_cylinder_part("HW_12X_M2_2", Vector((-139.30, -15.65, 151.50)), Vector((-139.30, 2.00, 151.50)), 2.0, gold)
    add_cylinder_part("HW_12X_M2_2_hd", Vector((-139.30, -15.65, 151.50)), Vector((-139.30, -14.05, 151.50)), 3.8, gold)
    add_cylinder_part("HW_12X_M2_2_nut", Vector((-139.30, -1.55, 151.50)), Vector((-139.30, 0.20, 151.50)), 4.6, silver, verts=6)

    # 12Y: M2x16 inserts from outer (+X) toward inner (-X); nut inside (-X)
    add_cylinder_part("HW_12Y_M2_1", Vector((64.85, -204.00, 37.50)), Vector((47.25, -204.00, 37.50)), 2.0, gold)
    add_cylinder_part("HW_12Y_M2_1_hd", Vector((64.85, -204.00, 37.50)), Vector((63.25, -204.00, 37.50)), 3.8, gold)
    add_cylinder_part("HW_12Y_M2_1_nut", Vector((50.75, -204.00, 37.50)), Vector((49.00, -204.00, 37.50)), 4.6, silver, verts=6)
    add_cylinder_part("HW_12Y_M2_2", Vector((64.85, -204.00, 47.00)), Vector((47.25, -204.00, 47.00)), 2.0, gold)
    add_cylinder_part("HW_12Y_M2_2_hd", Vector((64.85, -204.00, 47.00)), Vector((63.25, -204.00, 47.00)), 3.8, gold)
    add_cylinder_part("HW_12Y_M2_2_nut", Vector((50.75, -204.00, 47.00)), Vector((49.00, -204.00, 47.00)), 4.6, silver, verts=6)

    # 12Z_R & 12Z_L: M2x16 inserts from back counterbore (inner) toward outer; nut on outer switch face
    for sgn, pfx in ((1.0, "ZR"), (-1.0, "ZL")):
        for idx, ym in enumerate((21.50, 31.00), 1):
            add_cylinder_part(f"HW_12{pfx}_M2_{idx}", Vector((sgn * 195.40, ym, 310.50)), Vector((sgn * 211.40, ym, 310.50)), 2.0, gold)
            add_cylinder_part(f"HW_12{pfx}_M2_{idx}_nut", Vector((sgn * 206.55, ym, 310.50)), Vector((sgn * 208.30, ym, 310.50)), 4.6, silver, verts=6)

    # M5x10 socket heads
    add_cylinder_part("HW_12X_M5_head", Vector((-97.50, 14.00, 161.95)), Vector((-97.50, 14.00, 156.95)), 8.5, gold)
    add_cylinder_part("HW_12Y_M5_head", Vector((50.10, -187.00, 29.00)), Vector((55.10, -187.00, 29.00)), 8.5, gold)
    add_cylinder_part("HW_12ZR_M5_head", Vector((200.10, 40.00, 333.00)), Vector((205.10, 40.00, 333.00)), 8.5, gold)
    add_cylinder_part("HW_12ZL_M5_head", Vector((-200.10, 40.00, 333.00)), Vector((-205.10, 40.00, 333.00)), 8.5, gold)

    bpy.context.view_layer.update()

    # Measure real reference positions for field ruler instructions
    xbeam_objs = [o for o in sc.objects if o.type == "MESH" and not o.hide_render and ("X横梁" in o.name or "Y右床轨" in o.name or "立柱" in o.name or "前横梁" in o.name or "限位" in o.name)]
    measured = {
        "extrusion_and_switch_bboxes": {o.name: world_bbox(o) for o in sorted(xbeam_objs, key=lambda x: x.name)},
        "v2_brackets": {
            "V2_12X": world_bbox(o12x),
            "V2_12Y": world_bbox(o12y),
            "V2_12Z_L": world_bbox(o12zl),
            "V2_12Z_R": world_bbox(o12zr),
        },
        "v2_06s": world_bbox(o06s),
    }
    (OUT_DIR / "mount_dimensions_measured.json").write_text(json.dumps(measured, ensure_ascii=False, indent=2), encoding="utf-8")

    cam = setup_render(sc)

    # View 01: Full machine overview (pull back + frame top bar & front 12Y completely!)
    render_view(
        sc, cam,
        eye=Vector((-105.0, -980.0, 465.0)),
        target=Vector((0.0, -25.0, 195.0)),
        w=1480, h=820,
        out_path=OUT_DIR / "view_01_machine_overview.png",
        lens=40.0,
    )

    # View 03: 12X wide (left) + close-up (right)
    render_view(
        sc, cam,
        eye=Vector((-110.0, -350.0, 150.0)),
        target=Vector((-105.0, 5.0, 160.0)),
        w=750, h=600,
        out_path=OUT_DIR / "_tmp_v3_left.png",
        lens=44.0,
    )
    render_view(
        sc, cam,
        eye=Vector((-188.0, -96.0, 118.0)),
        target=Vector((-120.0, 4.0, 152.0)),
        w=750, h=600,
        out_path=OUT_DIR / "_tmp_v3_right.png",
        lens=52.0,
    )

    # View 04: 12Y wide (left) + close-up (right)
    render_view(
        sc, cam,
        eye=Vector((185.0, -455.0, 225.0)),
        target=Vector((35.0, -145.0, 42.0)),
        w=750, h=600,
        out_path=OUT_DIR / "_tmp_v4_left.png",
        lens=44.0,
    )
    render_view(
        sc, cam,
        eye=Vector((135.0, -268.0, 82.0)),
        target=Vector((52.0, -195.0, 38.0)),
        w=750, h=600,
        out_path=OUT_DIR / "_tmp_v4_right.png",
        lens=52.0,
    )

    # View 05: 12Z wide gantry top (left) + close-up right column outer top (right, include full roller + top bar)
    render_view(
        sc, cam,
        eye=Vector((0.0, -610.0, 360.0)),
        target=Vector((0.0, 35.0, 285.0)),
        w=750, h=600,
        out_path=OUT_DIR / "_tmp_v5_left.png",
        lens=42.0,
    )
    render_view(
        sc, cam,
        eye=Vector((312.0, -56.0, 344.0)),
        target=Vector((198.0, 30.0, 316.0)),
        w=750, h=600,
        out_path=OUT_DIR / "_tmp_v5_right.png",
        lens=46.0,
    )

    # View 02: Standalone Parts Identification Grid (front & back of all 4 parts at clean studio isolation)
    # Hide everything except a temporary pedestal-free clean showcase of the 4 STL parts
    for o in list(sc.objects):
        if o != cam:
            o.hide_render = True

    def make_isolated(stl_name: str, color: tuple[float, float, float, float]) -> bpy.types.Object:
        tris = read_stl_tris(HERE / stl_name)
        cmin = tris.reshape(-1, 3).min(axis=0)
        cmax = tris.reshape(-1, 3).max(axis=0)
        mid = 0.5 * (cmin + cmax)
        centered = tris - mid
        obj = make_mesh_obj("ISO_" + stl_name[:6], centered, color)
        obj.hide_render = True
        return obj

    iso_specs = [
        ("12X_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl", c_12x, Vector((54, -68, 40)), Vector((-58, 66, -34))),
        ("12Y_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl", c_12y, Vector((52, -62, 34)), Vector((-52, 62, -26))),
        ("12Z左_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl", c_12zl, Vector((-50, -56, 46)), Vector((50, 56, 46))),
        ("12Z右_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl", c_12zr, Vector((50, -56, 46)), Vector((-50, 56, 46))),
    ]
    # For consistent orientation in part-ID shots, load in world space and shift center to (0,0,0)
    iso_objs = []
    inv_map = [inv_12x, inv_12y, inv_12zl, inv_12zr]
    world_cam_offsets = [
        # (front_eye, back_eye) pulled back for 100% framing with clean margins
        (Vector((-70, -108, 34)), Vector((72, 96, -54))),   # 12X: front-left-top / back-bottom (exposes M5+T-slot key)
        (Vector((66, -64, 34)), Vector((-68, 60, 28))),     # 12Y: outer front / inner rail face (exposes 2 T-slot keys)
        (Vector((-74, -56, 30)), Vector((76, -52, 24))),    # 12Z_L: outer front / inner rail face (exposes keys + M2 cbore!)
        (Vector((74, -56, 30)), Vector((-76, -52, 24))),    # 12Z_R: outer front / inner rail face (exposes keys + M2 cbore!)
    ]
    for (stl_nm, col, _, _), inv_fn in zip(iso_specs, inv_map):
        tris = inv_fn(read_stl_tris(HERE / stl_nm))
        mid = 0.5 * (tris.reshape(-1, 3).min(axis=0) + tris.reshape(-1, 3).max(axis=0))
        obj = make_mesh_obj("ISO_" + stl_nm[:6], tris - mid, col)
        obj.hide_render = True
        iso_objs.append(obj)

    sc.world.color = (0.98, 0.98, 0.97)
    for idx, (obj, (f_eye, b_eye)) in enumerate(zip(iso_objs, world_cam_offsets)):
        obj.hide_render = False
        render_view(sc, cam, f_eye, Vector((0, 0, 0)), 370, 290, OUT_DIR / f"_tmp_iso_f{idx}.png", lens=44.0)
        render_view(sc, cam, b_eye, Vector((0, 0, 0)), 370, 290, OUT_DIR / f"_tmp_iso_b{idx}.png", lens=44.0)
        obj.hide_render = True

    print("RENDERED_RAW_LEGO_VIEWS_OK")


if __name__ == "__main__":
    if "--compose" in sys.argv:
        compose_views()
    else:
        main()
