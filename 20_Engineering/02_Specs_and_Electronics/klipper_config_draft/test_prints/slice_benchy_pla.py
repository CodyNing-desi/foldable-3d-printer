#!/usr/bin/env python3
"""Slice official 3DBenchy STL (60x31x48 mm) for Fold Mix R4.0/R4.1 Klipper + Sprite Pro 0.4 mm PLA."""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT_GCODE = HERE / "FoldMix_3DBenchy_PLA.gcode"
BED_CENTER_X, BED_CENTER_Y = 105.0, 75.0
WIRE_AREA_MM2 = math.pi * (1.75 / 2.0) ** 2
WIN_PATH_RE = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+[^\\/%<$\s]+|/(?:Users|home/(?!biqu\b))[^/\s]+")
COORD_RE = re.compile(r"([XYZE])(-?(?:\d+(?:\.\d*)?|\.\d+))")
FORBIDDEN_TOKENS = (
    "G2 ", "G3 ", "G17", "M620", "M1002", "M983", "M1015", "M1010", "M972", "M1006",
    "M201", "M203", "M205", "M82", "G29", "M900", "EXCLUDE_OBJECT",
    "SET_VELOCITY_LIMIT ACCEL_TO_DECEL", "T0", "M106 P2", "M106 P3",
)
FILTER_PREFIXES = ("T0", "M106 P2", "M106 P3", "M107 P2", "M107 P3")


def find_bambu_studio() -> Path:
    env_exe = os.environ.get("BAMBU_STUDIO_EXE", "")
    candidates = [
        Path(env_exe) if env_exe else None,
        Path(shutil.which("bambu-studio")) if shutil.which("bambu-studio") else None,
        Path(r"D:\Program Files\Bambu Studio\bambu-studio.exe"),
        Path(r"C:\Program Files\Bambu Studio\bambu-studio.exe"),
    ]
    for c in candidates:
        if c and c.is_file():
            return c
    raise FileNotFoundError("bambu-studio.exe not found; set BAMBU_STUDIO_EXE.")


def resolve_profile(folder: Path, name: str) -> dict:
    fp = folder / f"{name}.json"
    data = json.loads(fp.read_text(encoding="utf-8"))
    out: dict = {}
    if data.get("inherits"):
        out.update(resolve_profile(folder, data["inherits"]))
    for inc in data.get("include", []):
        inc_p = folder / f"{inc}.json"
        if inc_p.is_file():
            for k, v in json.loads(inc_p.read_text(encoding="utf-8")).items():
                if k not in ("name", "instantiation", "type", "from"):
                    out[k] = v
    out.update(data)
    return out


def recenter_binary_stl(src_stl: Path, dst_stl: Path, cx: float, cy: float) -> None:
    raw = src_stl.read_bytes()
    n = struct.unpack_from("<I", raw, 80)[0]
    if 84 + n * 50 != len(raw):
        raise ValueError(f"Expected binary STL, got size mismatch on {src_stl}")
    dt = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("a", "<u2")])
    arr = np.frombuffer(raw, dtype=dt, offset=84, count=n).copy()
    v = arr["v"].reshape(-1, 3)
    mn, mx = v.min(axis=0), v.max(axis=0)
    shift = np.array([cx - 0.5 * (mn[0] + mx[0]), cy - 0.5 * (mn[1] + mx[1]), -mn[2]], dtype=np.float32)
    arr["v"] += shift
    out = bytearray(raw[:80] + struct.pack("<I", n))
    out += arr.tobytes()
    dst_stl.write_bytes(bytes(out))


def build_configs(voron_dir: Path) -> tuple[dict, dict, dict]:
    mach = resolve_profile(voron_dir / "machine", "Voron 0.1 0.4 nozzle")
    mach.update({
        "printer_settings_id": "Voron 0.1 0.4 nozzle",
        "gcode_flavor": "klipper",
        "use_relative_e_distances": "1",
        "emit_machine_limits_to_gcode": "0",
        "auxiliary_fan": "0",
        "printable_area": ["0x0", "210x0", "210x150", "0x150"],
        "printable_height": "133",
        "nozzle_diameter": ["0.4"],
        "retraction_length": ["0.8"],
        "retraction_speed": ["40"],
        "deretraction_speed": ["40"],
        "z_hop": ["0.4"],
        "z_hop_types": "Normal Lift",
        "retract_lift_below": ["130"],
        "machine_max_speed_x": ["80", "80"],
        "machine_max_speed_y": ["80", "80"],
        "machine_max_speed_z": ["8", "8"],
        "machine_max_speed_e": ["45", "45"],
        "machine_max_acceleration_x": ["1000", "1000"],
        "machine_max_acceleration_y": ["1000", "1000"],
        "machine_max_acceleration_extruding": ["1000", "1000"],
        "machine_max_acceleration_retracting": ["1000", "1000"],
        "machine_max_acceleration_travel": ["1000", "1000"],
        "machine_max_acceleration_z": ["80", "80"],
        "machine_max_acceleration_e": ["3000", "3000"],
        "machine_start_gcode": "PRINT_START BED=[bed_temperature_initial_layer_single] EXTRUDER=[nozzle_temperature_initial_layer]\n; M190 M109 handled inside PRINT_START",
        "machine_end_gcode": "PRINT_END",
        "before_layer_change_gcode": ";BEFORE_LAYER_CHANGE\n;[layer_z]\nG92 E0",
        "layer_change_gcode": ";AFTER_LAYER_CHANGE\n;[layer_z]",
        "change_filament_gcode": "",
        "thumbnails": ["96x96/PNG", "300x300/PNG"],
        "from": "system",
    })
    mach.pop("inherits", None); mach.pop("include", None)

    proc = resolve_profile(voron_dir / "process", "0.20mm Standard @Voron")
    proc.update({
        "print_settings_id": "0.20mm Standard @Voron",
        "layer_height": "0.2", "initial_layer_print_height": "0.2",
        "line_width": "0.42", "outer_wall_line_width": "0.42", "inner_wall_line_width": "0.45",
        "initial_layer_line_width": "0.48", "sparse_infill_line_width": "0.45",
        "internal_solid_infill_line_width": "0.42", "top_surface_line_width": "0.42",
        "wall_loops": "2", "top_shell_layers": "4", "bottom_shell_layers": "3",
        "sparse_infill_density": "15%", "sparse_infill_pattern": "gyroid",
        "enable_support": "0", "brim_type": "outer_only", "brim_width": "8", "brim_object_gap": "0.1",
        "skirt_loops": "0", "skirt_distance": "2", "skirt_height": "1",
        "initial_layer_speed": "15", "initial_layer_infill_speed": "18",
        "outer_wall_speed": "30", "inner_wall_speed": "45", "sparse_infill_speed": "50",
        "internal_solid_infill_speed": "45", "top_surface_speed": "30",
        "gap_infill_speed": "30", "bridge_speed": "25", "travel_speed": "75",
        "overhang_1_4_speed": "30", "overhang_2_4_speed": "22",
        "overhang_3_4_speed": "16", "overhang_4_4_speed": "12",
        "default_acceleration": "800", "outer_wall_acceleration": "600",
        "inner_wall_acceleration": "800", "top_surface_acceleration": "600",
        "travel_acceleration": "1000", "initial_layer_acceleration": "400",
        "default_jerk": "5", "initial_layer_jerk": "5", "outer_wall_jerk": "4",
        "inner_wall_jerk": "5", "infill_jerk": "6", "top_surface_jerk": "4", "travel_jerk": "6",
        "enable_arc_fitting": "0", "accel_to_decel_enable": "0", "gcode_label_objects": "0",
        "exclude_object": "0",
        "reduce_crossing_wall": "1",
        "seam_position": "aligned", "enable_prime_tower": "0", "timelapse_type": "0",
        "from": "system",
    })
    proc.pop("inherits", None); proc.pop("include", None)

    fila = resolve_profile(voron_dir / "filament", "Generic PLA @Voron")
    fila.update({
        "filament_settings_id": ["Generic PLA @Voron"],
        "filament_flow_ratio": ["1.0"],
        "nozzle_temperature_initial_layer": ["220"], "nozzle_temperature": ["220"],
        "textured_plate_temp_initial_layer": ["65"], "textured_plate_temp": ["65"],
        "hot_plate_temp_initial_layer": ["65"], "hot_plate_temp": ["65"],
        "cool_plate_temp_initial_layer": ["65"], "cool_plate_temp": ["65"],
        "eng_plate_temp_initial_layer": ["65"], "eng_plate_temp": ["65"],
        "fan_min_speed": ["60"], "fan_max_speed": ["80"], "overhang_fan_speed": ["100"],
        "close_fan_the_first_x_layers": ["3"], "full_fan_speed_layer": ["6"],
        "additional_cooling_fan_speed": ["0"],
        "slow_down_for_layer_cooling": ["1"], "slow_down_layer_time": ["8"], "slow_down_min_speed": ["10"],
        "filament_z_hop": ["0.4"], "filament_z_hop_types": ["Normal Lift"],
        "filament_start_gcode": [""], "filament_end_gcode": [""],
        "from": "system",
    })
    fila.pop("inherits", None); fila.pop("include", None)
    return mach, proc, fila


def sanitize_and_verify_gcode(raw_text: str) -> tuple[str, dict]:
    filtered = 0
    spiral_converted = 0
    out_lines: list[str] = [
        "; foldmix-profile: pla_basic_aligned(220C/65C,fan=60-80%,off=1-3,full=6) brim=outer_only(8mm,gap=0.1) z_hop=0.4mm",
    ]
    raw_lines = raw_text.splitlines()
    i = 0
    while i < len(raw_lines):
        ln = raw_lines[i]
        code = ln.split(";", 1)[0].strip()
        if any(code == p or code.startswith(p + " ") for p in FILTER_PREFIXES):
            out_lines.append(f"; [foldmix-filtered] {ln}")
            filtered += 1
        elif code == "G17" and i + 1 < len(raw_lines):
            nxt_code = raw_lines[i + 1].split(";", 1)[0].strip()
            m = re.match(r"^G3\s+Z(-?\d+(?:\.\d+)?)\s+I[^\s]+\s+J[^\s]+\s+P1(?:\s+F\d+(?:\.\d+)?)?$", nxt_code)
            if m and i > len(raw_lines) - 40:
                out_lines.append(f"; [foldmix-converted spiral end lift] {ln}")
                out_lines.append(f"G1 Z{m.group(1)} F480 ; linear safe lift replacing {nxt_code}")
                spiral_converted += 1
                i += 2
                continue
            out_lines.append(ln)
        else:
            out_lines.append(ln)
        i += 1
    clean_text = "\n".join(out_lines) + "\n"

    assert not WIN_PATH_RE.search(clean_text), "Local user path detected in G-code!"

    cmds: set[str] = set()
    xs, ys, zs, ext_zs = [], [], [], []
    cx = cy = cz = 0.0
    max_cross, max_pure_e = 0.0, 0.0
    print_start_idx = print_end_idx = first_extrude_idx = None

    for idx, ln in enumerate(out_lines):
        code = ln.split(";", 1)[0].strip()
        if not code:
            continue
        for bad in FORBIDDEN_TOKENS:
            if code == bad.strip() or code.startswith(bad) or (bad in code and bad not in ("G2 ", "G3 ")):
                raise AssertionError(f"Forbidden token {bad!r} at line {idx + 1}: {ln}")
        cmds.add(code.split()[0])
        if code.startswith("PRINT_START"):
            assert print_start_idx is None, "Multiple PRINT_START"
            print_start_idx = idx
            assert "BED=65" in code and "EXTRUDER=220" in code, code
        elif code == "PRINT_END":
            assert print_end_idx is None, "Multiple PRINT_END"
            print_end_idx = idx
        elif code.startswith(("G0 ", "G1 ")):
            vals = {k: float(v) for k, v in COORD_RE.findall(code)}
            nx, ny, nz = vals.get("X", cx), vals.get("Y", cy), vals.get("Z", cz)
            e = vals.get("E", 0.0)
            dist = math.hypot(nx - cx, ny - cy)
            if e > 0.0:
                if first_extrude_idx is None:
                    first_extrude_idx = idx
                if dist > 1e-6:
                    max_cross = max(max_cross, (e * WIRE_AREA_MM2) / dist)
                    xs.extend([cx, nx]); ys.extend([cy, ny]); zs.append(nz); ext_zs.append(nz)
                else:
                    max_pure_e = max(max_pure_e, e)
            elif "X" in vals or "Y" in vals:
                xs.append(nx); ys.append(ny); zs.append(nz)
            cx, cy, cz = nx, ny, nz

    assert print_start_idx is not None and print_end_idx is not None and first_extrude_idx is not None
    assert print_start_idx < first_extrude_idx < print_end_idx
    pre_start = "\n".join(l.split(";", 1)[0] for l in out_lines[:print_start_idx])
    assert "M190" not in pre_start and "M109" not in pre_start, "Unexpected M190/M109 before PRINT_START"
    assert 45.0 <= min(xs) and max(xs) <= 165.0, f"X out of window: {[min(xs), max(xs)]}"
    assert 25.0 <= min(ys) and max(ys) <= 125.0, f"Y out of window: {[min(ys), max(ys)]}"
    brim_markers = sum(1 for ln in out_lines if re.search(r"^;\s*(?:TYPE|FEATURE)\s*:\s*.*brim", ln, re.I))
    assert brim_markers >= 1, "Expected brim section marker in sliced G-code!"
    assert abs(ext_zs[0] - 0.2) < 1e-3, f"First extrude Z={ext_zs[0]}"
    assert 47.8 <= max(ext_zs) <= 50.0, f"Max Z={max(ext_zs)}"
    assert max_cross < 0.60, f"Cross section too high: {max_cross:.3f}"
    assert max_pure_e <= 10.0, f"Pure E move too long: {max_pure_e:.3f}"

    meta = [ln for ln in out_lines[:60] if ln.startswith("; ") and any(k in ln.lower() for k in ("time", "layer number", "filament"))]
    stats = {
        "filtered_lines": filtered, "spiral_end_lift_converted": spiral_converted, "brim_markers": brim_markers,
        "commands": sorted(cmds),
        "x_range": [round(min(xs), 2), round(max(xs), 2)],
        "y_range": [round(min(ys), 2), round(max(ys), 2)],
        "z_range_extrude": [round(min(ext_zs), 2), round(max(ext_zs), 2)],
        "max_cross_section_mm2": round(max_cross, 4), "max_pure_e_mm": round(max_pure_e, 3),
        "header_summary": meta,
    }
    return clean_text, stats


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stl", type=Path, help="Optional path to binary 3DBenchy.stl")
    parser.add_argument("--preview-out", type=Path, help="Optional scratch path for Bambu preview PNG")
    args = parser.parse_args()

    exe = find_bambu_studio()
    stl_src = args.stl or (exe.parent / "resources" / "model" / "3DBenchy.stl")
    if not stl_src.is_file():
        raise FileNotFoundError(f"3DBenchy STL not found: {stl_src}")

    with tempfile.TemporaryDirectory(prefix="foldmix_benchy_") as tmp:
        td = Path(tmp)
        dd = td / "datadir"
        shutil.copytree(exe.parent / "resources" / "profiles", dd / "system")
        mach, proc, fila = build_configs(dd / "system" / "Voron")
        mf, pf, ff = td / "mach.json", td / "proc.json", td / "fila.json"
        mf.write_text(json.dumps(mach, indent=2), encoding="utf-8")
        pf.write_text(json.dumps(proc, indent=2), encoding="utf-8")
        ff.write_text(json.dumps(fila, indent=2), encoding="utf-8")

        centered_stl = td / "3DBenchy_centered.stl"
        recenter_binary_stl(stl_src, centered_stl, BED_CENTER_X, BED_CENTER_Y)
        out_3mf = td / "benchy.gcode.3mf"
        cmd = [str(exe), "--datadir", str(dd), "--load-settings", f"{mf};{pf}",
               "--load-filaments", str(ff), "--arrange", "1", "--slice", "0",
               "--export-3mf", str(out_3mf), str(centered_stl)]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if res.returncode != 0 or not out_3mf.is_file():
            raise RuntimeError(f"Bambu Studio slice failed rc={res.returncode}\n{res.stdout}\n{res.stderr}")

        with zipfile.ZipFile(out_3mf) as z:
            assert "Metadata/plate_1.gcode" in z.namelist()
            raw_gcode = z.read("Metadata/plate_1.gcode").decode("utf-8", errors="replace")
            if args.preview_out and "Metadata/plate_1.png" in z.namelist():
                args.preview_out.parent.mkdir(parents=True, exist_ok=True)
                args.preview_out.write_bytes(z.read("Metadata/plate_1.png"))

    clean_gcode, stats = sanitize_and_verify_gcode(raw_gcode)
    OUT_GCODE.write_text(clean_gcode, encoding="utf-8", newline="\n")
    print(f"SLICE_BENCHY_PASS: {OUT_GCODE.name} bytes={OUT_GCODE.stat().st_size}")
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
