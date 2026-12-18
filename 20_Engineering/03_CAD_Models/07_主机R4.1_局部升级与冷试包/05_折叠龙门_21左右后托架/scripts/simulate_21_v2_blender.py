#!/usr/bin/env python3
"""Blender 4.5 BVHTree full-stroke collision, support continuity, statics, and Workbench renderer for 21_V2."""
import json
import math
import os
import struct
import tempfile
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parents[3]
STL_06S = ROOT / "20_Engineering" / "03_CAD_Models" / "04_PLA打印头_SpritePro转接板_参数化" / "01_兜底方案与参考件" / "06S_SpritePro_专用一体滑车_A1_55mm.stl"
SCRATCH = Path(tempfile.gettempdir()) / "foldmix_21v2_sim"
REPORT_PATH = HERE / "audit" / "simulation_21_v2_report.json"

GANTRY_KWS = (
    "Z立柱", "Z顶固定", "X横梁", "01_立柱根部", "03_柱顶", "04_X桥", "05_X桥", "12X_", "12Z",
    "X直线导轨", "X轴滑块", "X轴GT2", "X轴右", "X轴左", "Z滑块", "Z直线导轨", "Z_TR8", "Z丝杆",
    "Z柱顶轴承", "Z电机", "X限位", "左Z限位", "右Z限位", "左短铰｜01", "右短铰｜01",
)
SKIP_STATIC_KWS = ("治具示意", "蜡头｜", "06_X滑车", "13_EBB36", "14_30mL")


def read_stl_tris(path: Path) -> np.ndarray:
    data = path.read_bytes()
    n = struct.unpack_from("<I", data, 80)[0]
    dt = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("a", "<u2")])
    return np.frombuffer(data, dtype=dt, offset=84, count=n)["v"].copy()


def create_mesh_obj(name: str, tris: np.ndarray, color=(0.92, 0.42, 0.12, 1.0)) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name + "_mesh")
    flat = tris.reshape(-1, 3)
    verts, inv = np.unique(np.round(flat, 5), axis=0, return_inverse=True)
    faces = inv.reshape(-1, 3).tolist()
    mesh.from_pydata(verts.tolist(), [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.color = color
    return obj


def extract_shim_shells(tris: np.ndarray) -> dict[tuple[str, int], np.ndarray]:
    """Split 6-shell shim STL by print-bed quadrant: x_p<0 LEFT / x_p>0 RIGHT, py in {-22, 0, +22}."""
    ctrs = tris.mean(axis=1)
    out = {}
    for side, x_cond in [("L", ctrs[:, 0] < 0), ("R", ctrs[:, 0] > 0)]:
        for h, py_mid in [(99, -22.0), (100, 0.0), (101, 22.0)]:
            mask = x_cond & (np.abs(ctrs[:, 1] - py_mid) < 10.0)
            t = tris[mask].copy()
            # Inverse of shim_to_print_flat + translate((+/-15, py, 0))
            dx = -15.0 if side == "L" else 15.0
            x_mid = -184.0 if side == "L" else 184.0
            extra_h = h - 98.0
            w = np.empty_like(t)
            w[:, :, 0] = x_mid - (t[:, :, 0] - dx)
            w[:, :, 1] = (t[:, :, 1] - py_mid) + 127.25
            w[:, :, 2] = (98.0 + extra_h) - t[:, :, 2]
            out[(side, h)] = w
    return out


def inv_21_print(tris: np.ndarray, side: str) -> np.ndarray:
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


def inv_06s_to_world(tris: np.ndarray) -> np.ndarray:
    """Place flat-printed 06S STL onto Scene 44 carriage: Y_back=+10.24, Z_06_top=+208.00."""
    # From build_sprite_pro_install_manual.py: upright=(x, -z, -y); align to 06 top Z=208, back Y=10.24
    u = np.empty_like(tris)
    u[:, :, 0] = tris[:, :, 0]
    u[:, :, 1] = -tris[:, :, 2]
    u[:, :, 2] = -tris[:, :, 1]
    u[:, :, 1] += 10.24 - u[:, :, 1].max()
    u[:, :, 2] += 208.00 - u[:, :, 2].max()
    return u


def bvh_from_obj(obj: bpy.types.Object, xform: Matrix | None = None) -> BVHTree:
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(xform if xform is not None else obj.matrix_world)
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    return bvh


def bvh_min_dist(bvh_a: BVHTree, pts_b: np.ndarray) -> float:
    mn = 1e9
    for p in pts_b:
        _, _, _, d = bvh_a.find_nearest(Vector((float(p[0]), float(p[1]), float(p[2]))))
        if d < mn:
            mn = d
    return float(mn)


def gantry_matrix(deg: float, dy: float) -> Matrix:
    piv = Vector((0.0, 55.0, 95.0))
    return Matrix.Translation((0.0, dy, 0.0)) @ Matrix.Translation(piv) @ Matrix.Rotation(math.radians(-deg), 4, "X") @ Matrix.Translation(-piv)


def compute_statics() -> dict:
    """Rigid-body CoG, reaction forces, PETG Z-layer tension, cantilever deflection, shear key bearing."""
    # Mass inventory (kg) and CoG in upright world (Y_up, Z_up) -> rotated 90 deg: y'=Z-40+dy, z'=150-Y
    masses = [
        ("2x 2020x300 Z columns", 0.54, 40.0, 249.0),
        ("2x MGN9 Z rails + blocks", 0.36, 26.0, 244.0),
        ("2x TR8x300 leadscrews + nuts", 0.24, 40.0, 299.0),
        ("2x NEMA17 42-40 Z motors + couplers", 0.56, 40.0, 134.0),
        ("2020x350 top brace + 03 corner mounts", 0.42, 20.0, 388.0),
        ("2020x350 X beam + MGNR12 + MGN12H", 0.55, 14.0, 177.0),
        ("42-34 X motor + belt + 04/05 ends", 0.38, 12.0, 196.0),
        ("06S PETG carriage + hardware", 0.05, 0.0, 165.0),
        ("Creality Sprite Pro bare toolhead", 0.281, -22.0, 140.0),
    ]
    g = 9.81
    tot_m = sum(m for _, m, _, _ in masses)
    cog_z_up = sum(m * zu for _, m, _, zu in masses) / tot_m
    y0_cog_folded = cog_z_up - 40.0  # at dy = 0, hinge pivot at Y_hinge = 55.0
    # Dual-support span: hinge at Y=55, 21_V2 pad centered at Y=127.25 (arm L_span = 72.25 mm)
    y_hinge = 55.0
    y_21 = 127.25
    span = y_21 - y_hinge
    curve = []
    for dy in range(0, -197, -4):
        yc = y0_cog_folded + dy
        # Sum moments about Y_hinge: R_21_pair * span = W * (yc - y_hinge)
        r21_tot = tot_m * g * (yc - y_hinge) / span
        r21_each = 0.5 * r21_tot
        rh_tot = tot_m * g - r21_tot
        curve.append({"dy": dy, "y_cog": round(yc, 2), "R21_each_N": round(r21_each, 2), "Rhinge_tot_N": round(rh_tot, 2)})

    peak_each_N = max(c["R21_each_N"] for c in curve)
    retract_each_N = curve[-1]["R21_each_N"]
    # Dynamic 2.0x impact factor on worst-case dy=0 drop/rest load
    f_design = 2.0 * peak_each_N
    # Cantilever bending around X_root = 175.20 to load center X_load = 185.00 (e = 9.8 mm)
    e_mm = 9.8
    # Critical Z-layer cross-section at |X| = 175.20 is the full truss top/side (Y=120..186) + flange root
    # Effective section near front pad: solid column Y=120..126.5 (6.5mm) + rear slope, t_y ~ 14.5 mm along pad, h ~ 55 mm
    # Use conservative section: effective width b=12.0 mm (slotted/truss web) and Z-depth d=54.3 mm (Z=43.7..98.0) -> wait:
    # Actually at X=175.20, the load is applied at Z=98..100, moment M = f_design * e_mm resists across X=175.20..194.0:
    # Vertical compression on outer wall A = 14.5 mm * 18.8 mm = 272.6 mm2;
    # Bending M = f_design * 9.8 N*mm carried by T-flange + shear key at X=175.2: lever arm ~ 48 mm (from Z_side_bolt=29 to Z_top_bolt=43.7? No, top flange pulls up at Y=133!):
    # Cantilever deflection of Z=21..100 plate of thickness b_y=14.5mm (top pad Y=120..134.5), cantilever X=175.2..185 (L=9.8mm), E_PETG = 2100 MPa:
    I_xx = 14.5 * (54.3 ** 3) / 12.0  # vertical wall resisting X-moment? Wait: top bolt at X=165, wall at X=175.2 -> bending in X-Z plane:
    # Flange thickness t=4.60 mm, width b=66.0 mm (Y=120..186), cantilever from X_bolt=165 to X_load=185 (L_eff=20 mm), assisted by 2x 12mm tall gusset ribs!
    # Conservative un-ribbed 4.6mm flange bending vs ribbed root bending (4.6mm + 12mm gusset effective Z_sec)
    sigma_flange_mpa = (f_design * 20.0) / (66.0 * (4.6 ** 2) / 6.0)
    sigma_ribbed_mpa = (f_design * 20.0) / (2 * 66.0 * ((4.6 + 6.0) ** 2) / 6.0)
    E_petg = 2100.0
    I_flange = 66.0 * (4.6 ** 3) / 12.0
    defl_mm = (f_design * (20.0 ** 3)) / (3.0 * E_petg * I_flange)
    # Shear key bearing area: 20.0 mm * 1.60 mm = 32.0 mm2
    shear_key_mpa = f_design / 32.0
    petg_z_strength = 18.0
    return {
        "total_gantry_mass_kg": round(tot_m, 3),
        "masses": [{"part": n, "kg": m, "y_up": y, "z_up": z} for n, m, y, z in masses],
        "y0_cog_folded_mm": round(y0_cog_folded, 2),
        "dy_cog_crosses_hinge_mm": round(y_hinge - y0_cog_folded, 2),
        "peak_dy0_R21_each_N": round(peak_each_N, 2),
        "retract_dy196_R21_each_N": round(retract_each_N, 2),
        "design_load_2x_N": round(f_design, 2),
        "conservative_flange_bending_MPa": round(sigma_flange_mpa, 2),
        "ribbed_root_bending_MPa": round(sigma_ribbed_mpa, 2),
        "petg_z_interlayer_limit_MPa": petg_z_strength,
        "safety_factor_vs_petg_z": round(petg_z_strength / max(sigma_flange_mpa, 1e-6), 1),
        "safety_factor_ribbed": round(petg_z_strength / max(sigma_ribbed_mpa, 1e-6), 1),
        "conservative_tip_deflection_mm": round(defl_mm, 3),
        "shear_key_bearing_MPa": round(shear_key_mpa, 2),
        "curve": curve,
    }


def setup_render(sc, cam_obj, loc, target):
    cam_obj.location = Vector(loc)
    direction = Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = 42.0


def main() -> None:
    sc = next((s for s in bpy.data.scenes if "44" in s.name or len(s.objects) > 150), bpy.data.scenes[0])
    bpy.context.window.scene = sc

    # Import 21_V2 L/R and 99/100/101 shims from generated STLs via inverse print mapping
    t_21r = inv_21_print(read_stl_tris(HERE / "21_V2_折叠龙门后支撑托架_右_0支撑.stl"), "R")
    t_21l = inv_21_print(read_stl_tris(HERE / "21_V2_折叠龙门后支撑托架_左_0支撑.stl"), "L")
    shims = extract_shim_shells(read_stl_tris(HERE / "21_V2_顶面调高滑垫_99_100_101三档套装_0支撑.stl"))

    o_21r = create_mesh_obj("SIM_21_V2_R", t_21r, (0.95, 0.42, 0.08, 1.0))
    o_21l = create_mesh_obj("SIM_21_V2_L", t_21l, (0.95, 0.42, 0.08, 1.0))
    o_s100_r = create_mesh_obj("SIM_SHIM100_R", shims[("R", 100)], (0.12, 0.65, 0.85, 1.0))
    o_s100_l = create_mesh_obj("SIM_SHIM100_L", shims[("L", 100)], (0.12, 0.65, 0.85, 1.0))
    o_s101_r = create_mesh_obj("SIM_SHIM101_R", shims[("R", 101)], (0.12, 0.65, 0.85, 1.0))
    o_s101_l = create_mesh_obj("SIM_SHIM101_L", shims[("L", 101)], (0.12, 0.65, 0.85, 1.0))
    o_s101_r.hide_render = True
    o_s101_l.hide_render = True

    # Import 06S and add Sprite Pro envelope (84 x 56 x 83.5 mm, centered at X_nozzle+22.5 ~ -0.9)
    t_06s = inv_06s_to_world(read_stl_tris(STL_06S))
    o_06s = create_mesh_obj("SIM_06S", t_06s, (0.16, 0.52, 0.92, 1.0))
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.9, -29.0, 134.5))
    o_sp = bpy.context.active_object
    o_sp.name = "SIM_SpritePro_Body"
    o_sp.scale = (84.0, 56.0, 83.5)
    bpy.ops.object.transform_apply(scale=True)
    o_sp.color = (0.22, 0.26, 0.32, 1.0)

    # Identify scene objects & hide skipped items (old 06, jigs, wax head)
    gantry_objs = [o_06s, o_sp]
    static_objs = []
    for o in list(sc.objects):
        if o.type != "MESH" or o.name.startswith("SIM_"):
            continue
        if any(k in o.name for k in SKIP_STATIC_KWS):
            o.hide_render = True
            o.hide_viewport = True
            continue
        if any(k in o.name for k in GANTRY_KWS):
            gantry_objs.append(o)
            o.color = (0.68, 0.72, 0.76, 1.0) if "03_柱顶" not in o.name else (0.18, 0.78, 0.45, 1.0)
        else:
            static_objs.append(o)
            o.color = (0.45, 0.48, 0.52, 1.0)

    orig_mats = {o.name: o.matrix_world.copy() for o in gantry_objs}
    bvh_21_std = [bvh_from_obj(o) for o in (o_21r, o_21l, o_s100_r, o_s100_l)]
    # Sub-0.02 mm clearance check distinguishes true interference from intended Z=100.00 sliding contact
    eps_mat = Matrix.Translation((0.0, 0.0, -0.02))
    bvh_21_clear = [bvh_from_obj(o_21r), bvh_from_obj(o_21l), bvh_from_obj(o_s100_r, o_s100_r.matrix_world @ eps_mat), bvh_from_obj(o_s100_l, o_s100_l.matrix_world @ eps_mat)]
    bvh_21_101 = [bvh_from_obj(o) for o in (o_21r, o_21l, o_s101_r, o_s101_l)]

    # 1. Static collision check vs base frame/electronics
    static_hits = []
    for o in static_objs:
        sb = bvh_from_obj(o)
        for bi, bname in zip(bvh_21_std + bvh_21_101[2:], ["21R", "21L", "S100R", "S100L", "S101R", "S101L"]):
            if bi.overlap(sb):
                static_hits.append((bname, o.name))

    # Precompute vertex samples on 03_柱顶座 & 21_V2+S100 for gap reporting
    col_r_obj = next(o for o in gantry_objs if "右Z立柱" in o.name)
    cap_objs = [o for o in gantry_objs if "03_柱顶" in o.name]

    # 2. Fold sweep theta = 0..90 deg (dy = 0)
    fold_real_hits, fold_contact_hits = [], []
    min_fold_gap = (1e9, -1, "")
    for deg in range(0, 91, 2):
        M = gantry_matrix(deg, 0.0)
        for o in gantry_objs:
            gb = bvh_from_obj(o, M @ orig_mats[o.name])
            if any(bi.overlap(gb) for bi in bvh_21_clear):
                fold_real_hits.append((deg, o.name))
            elif any(bi.overlap(gb) for bi in bvh_21_std):
                fold_contact_hits.append((deg, o.name))
            # Check gap for objects near rear
            step = max(1, len(o.data.vertices) // 40)
            pts_w = np.array([tuple(M @ orig_mats[o.name] @ o.data.vertices[i].co) for i in range(0, len(o.data.vertices), step)])
            if len(pts_w):
                for bi in bvh_21_clear:
                    d = bvh_min_dist(bi, pts_w)
                    if d < min_fold_gap[0]:
                        min_fold_gap = (d, deg, o.name)

    # 3. Retract sweep theta = 90 deg, dy = 0..-196 mm (step 4 mm) + continuous column support check
    retract_real_hits, retract_contact_hits, retract_hits_101 = [], [], []
    cap_clearance_curve = []
    support_check = []
    for dy in range(0, -197, -4):
        M = gantry_matrix(90.0, float(dy))
        for o in gantry_objs:
            gb = bvh_from_obj(o, M @ orig_mats[o.name])
            if any(bi.overlap(gb) for bi in bvh_21_clear):
                retract_real_hits.append((dy, o.name))
            elif any(bi.overlap(gb) for bi in bvh_21_std):
                retract_contact_hits.append((dy, o.name))
            if any(bi.overlap(gb) for bi in bvh_21_101) and "Z立柱" not in o.name:
                retract_hits_101.append((dy, o.name))
        # Exact 3D min gap between 03_柱顶座 and 21_V2 + S100
        cap_pts = []
        for co in cap_objs:
            mw = M @ orig_mats[co.name]
            cap_pts.extend([tuple(mw @ v.co) for v in co.data.vertices])
        d_cap = min(bvh_min_dist(bi, np.array(cap_pts)) for bi in bvh_21_std)
        cap_clearance_curve.append({"dy": dy, "min_3d_gap_mm": round(d_cap, 2)})
        # Z-column span over Y in [120.0, 134.5] and bottom Z
        col_pts = np.array([tuple(M @ orig_mats[col_r_obj.name] @ Vector(c)) for c in col_r_obj.bound_box])
        support_check.append({"dy": dy, "col_y_min": round(float(col_pts[:, 1].min()), 1),
                              "col_y_max": round(float(col_pts[:, 1].max()), 1),
                              "col_z_min": round(float(col_pts[:, 2].min()), 2)})

    # 4. Folded envelope at (theta=90, dy=-196)
    M_end = gantry_matrix(90.0, -196.0)
    all_pts_with_sp, all_pts_no_sp = [], []
    for o in gantry_objs:
        mw = M_end @ orig_mats[o.name]
        pts = [mw @ Vector(c) for c in o.bound_box]
        all_pts_with_sp.extend(pts)
        if o not in (o_06s, o_sp):
            all_pts_no_sp.extend(pts)
    env_sp = {ax: [round(min(getattr(p, ax) for p in all_pts_with_sp), 1), round(max(getattr(p, ax) for p in all_pts_with_sp), 1)] for ax in "xyz"}
    env_nosp = {ax: [round(min(getattr(p, ax) for p in all_pts_no_sp), 1), round(max(getattr(p, ax) for p in all_pts_no_sp), 1)] for ax in "xyz"}

    # 5. Statics & mechanics
    statics = compute_statics()

    # 6. Render 3 states via BLENDER_WORKBENCH
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "OBJECT"
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 840
    sc.render.image_settings.file_format = "PNG"
    cam_data = bpy.data.cameras.new("SimCam")
    cam_obj = bpy.data.objects.new("SimCam", cam_data)
    sc.collection.objects.link(cam_obj)
    sc.camera = cam_obj

    views = [
        ("state1_upright.png", 0.0, 0.0, (580.0, -360.0, 380.0), (10.0, 40.0, 150.0)),
        ("state2_folded_dy0.png", 90.0, 0.0, (540.0, 380.0, 260.0), (20.0, 135.0, 85.0)),
        ("state3_retracted_dy196.png", 90.0, -196.0, (460.0, 280.0, 230.0), (30.0, 70.0, 80.0)),
    ]
    SCRATCH.mkdir(parents=True, exist_ok=True)
    for fn, deg, dy, cloc, ctgt in views:
        M = gantry_matrix(deg, dy) if deg > 0 else Matrix.Identity(4)
        for o in gantry_objs:
            o.matrix_world = M @ orig_mats[o.name]
        setup_render(sc, cam_obj, cloc, ctgt)
        cam_obj.data.lens = 35.0
        sc.render.filepath = str(SCRATCH / fn)
        bpy.ops.render.render(write_still=True)

    report = {
        "static_collisions": static_hits,
        "fold_sweep_real_collisions": fold_real_hits,
        "fold_sweep_tangent_contacts": fold_contact_hits,
        "fold_sweep_min_gap": {"mm": round(min_fold_gap[0], 2), "deg": min_fold_gap[1], "part": min_fold_gap[2]},
        "retract_sweep_real_collisions_100mm": retract_real_hits,
        "retract_sweep_tangent_contacts_frames": len({dy for dy, _ in retract_contact_hits}),
        "retract_sweep_non_column_collisions_101mm": retract_hits_101,
        "min_03_cap_3d_clearance_mm": min(c["min_3d_gap_mm"] for c in cap_clearance_curve),
        "cap_clearance_at_dy196_mm": cap_clearance_curve[-1]["min_3d_gap_mm"],
        "support_continuous_all_50_frames": all(s["col_y_min"] <= 120.0 and s["col_y_max"] >= 134.5 and abs(s["col_z_min"] - 100.0) < 0.05 for s in support_check),
        "folded_envelope_with_06s_sprite_mm": env_sp,
        "folded_envelope_gantry_only_mm": env_nosp,
        "cap_clearance_curve": cap_clearance_curve,
        "statics": statics,
    }
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("SIM_REPORT_OK:", {k: v for k, v in report.items() if k not in ("cap_clearance_curve", "statics")})
    print("STATICS_SUMMARY:", {k: v for k, v in statics.items() if k not in ("masses", "curve")})


if __name__ == "__main__":
    main()
