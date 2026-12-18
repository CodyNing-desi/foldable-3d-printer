#!/usr/bin/env python3
"""Slice 21_V2 L/R brackets + 99/100/101 glide shims on one plate for Creality K1 Max (0.4 mm, PETG Basic) & copy .gcode to USB."""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
STL_INPUTS = [
    ("21_V2_Left.stl", HERE / "21_V2_折叠龙门后支撑托架_左_0支撑.stl"),
    ("21_V2_Right.stl", HERE / "21_V2_折叠龙门后支撑托架_右_0支撑.stl"),
    ("21_V2_Shims_99_100_101.stl", HERE / "21_V2_顶面调高滑垫_99_100_101三档套装_0支撑.stl"),
]
OUT_GCODE_3MF = HERE / "21_V2_合盘_左右托架与三档滑垫__K1Max_0.4__PETG_Basic__0.20mm.gcode.3mf"
OUT_GCODE_NAME = "K1Max_21_V2_合盘_左右托架与三档滑垫_PETG_Basic_0.4_0.20mm.gcode"
OUT_GCODE_PROJ = HERE / OUT_GCODE_NAME
USB_ROOT = os.environ.get("FOLDMIX_USB_ROOT", "")
SCRATCH = Path(tempfile.gettempdir()) / "foldmix_21v2_k1max"


def find_slicer_exe() -> Path:
    for p in [
        os.environ.get("BAMBU_STUDIO_EXE", ""),
        os.environ.get("ORCA_SLICER_EXE", ""),
        shutil.which("bambu-studio") or "",
        shutil.which("orca-slicer") or "",
        str(Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Bambu Studio" / "bambu-studio.exe"),
        str(Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "OrcaSlicer" / "orca-slicer.exe"),
    ]:
        if p and Path(p).is_file():
            return Path(p)
    raise FileNotFoundError("bambu-studio.exe / orca-slicer.exe not found; set BAMBU_STUDIO_EXE or ORCA_SLICER_EXE.")


def resolve_profile(folder: Path, name: str) -> dict:
    fp = folder / f"{name}.json"
    data = json.loads(fp.read_text(encoding="utf-8"))
    out: dict = {}
    if data.get("inherits"):
        out.update(resolve_profile(folder, data["inherits"]))
    for inc in data.get("include", []):
        inc_p = folder / f"{inc}.json"
        if inc_p.is_file():
            inc_d = json.loads(inc_p.read_text(encoding="utf-8"))
            for k, v in inc_d.items():
                if k not in ("name", "instantiation", "type", "from"):
                    out[k] = v
    out.update(data)
    return out


def build_k1max_configs(cre_dir: Path) -> tuple[dict, dict, dict]:
    mach = resolve_profile(cre_dir / "machine", "Creality K1 Max 0.4 nozzle")
    mach.update({
        "printer_settings_id": "Creality K1 Max 0.4 nozzle",
        "curr_bed_type": "High Temp Plate",
        "thumbnails": ["96x96/PNG", "300x300/PNG"],
        "machine_start_gcode": (
            "M140 S0\nM104 S0\n"
            "START_PRINT EXTRUDER_TEMP=[nozzle_temperature_initial_layer] BED_TEMP=[bed_temperature_initial_layer_single]\n"
            "T[initial_no_support_extruder]\nM204 S2000\nM104 S[nozzle_temperature_initial_layer]"
        ),
        "machine_end_gcode": "END_PRINT",
        "from": "system",
    })
    mach.pop("inherits", None)
    mach.pop("include", None)

    proc = resolve_profile(cre_dir / "process", "0.20mm Standard @Creality K1Max 0.4 nozzle")
    proc.update({
        "print_settings_id": "0.20mm Standard @Creality K1Max 0.4 nozzle",
        "layer_height": "0.2",
        "initial_layer_print_height": "0.2",
        "wall_loops": "4",
        "top_shell_layers": "5",
        "bottom_shell_layers": "5",
        "sparse_infill_density": "40%",
        "sparse_infill_pattern": "gyroid",
        "enable_support": "0",
        "brim_type": "outer_only",
        "brim_width": "5",
        "brim_object_gap": "0.15",
        "outer_wall_speed": "85",
        "inner_wall_speed": "130",
        "sparse_infill_speed": "150",
        "initial_layer_speed": "25",
        "default_acceleration": "4000",
        "outer_wall_acceleration": "2500",
        "enable_prime_tower": "0",
        "timelapse_type": "0",
        "from": "system",
    })
    proc.pop("inherits", None)
    proc.pop("include", None)

    fila = resolve_profile(cre_dir / "filament", "Generic PETG @Creality")
    fila.update({
        "filament_settings_id": ["Bambu PETG Basic @K1 Max Open-Frame"],
        "filament_type": ["PETG"],
        "filament_density": ["1.27"],
        "filament_flow_ratio": ["0.96"],
        "filament_max_volumetric_speed": ["12"],
        "nozzle_temperature": ["250"],
        "nozzle_temperature_initial_layer": ["250"],
        "hot_plate_temp": ["80"],
        "hot_plate_temp_initial_layer": ["85"],
        "textured_plate_temp": ["80"],
        "textured_plate_temp_initial_layer": ["85"],
        "fan_min_speed": ["20"],
        "fan_max_speed": ["35"],
        "overhang_fan_speed": ["70"],
        "additional_cooling_fan_speed": ["0"],
        "close_fan_the_first_x_layers": ["4"],
        "full_fan_speed_layer": ["0"],
        "slow_down_layer_time": ["12"],
        "slow_down_min_speed": ["20"],
        "retraction_length": ["0.8"],
        "retraction_speed": ["40"],
        "filament_start_gcode": [
            "; Bambu PETG Basic Open-Frame K1 Max\nM106 P2 S0 ; ensure aux side fan OFF\nM106 P1 S0 ; ensure chamber exhaust fan OFF\n"
        ],
        "compatible_printers": ["Creality K1 Max 0.4 nozzle"],
        "from": "system",
    })
    fila.pop("inherits", None)
    fila.pop("include", None)
    return mach, proc, fila


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def verify_gcode_text(gcode_txt: str) -> dict:
    for req in ("START_PRINT EXTRUDER_TEMP=250 BED_TEMP=85", "M106 P2 S0", "M106 P1 S0", "END_PRINT"):
        assert req in gcode_txt, f"Missing required K1 Max G-code line: {req}"
    for bad in ("M620", "M1002", "M983"):
        assert bad not in gcode_txt, f"Forbidden Bambu-only G-code found: {bad}"

    xs, ys, zs = [], [], []
    coord_re = re.compile(r"([XYZ])(-?\d+(?:\.\d+)?)")
    for ln in gcode_txt.splitlines():
        s = ln.split(";", 1)[0].strip()
        if s.startswith(("G0 ", "G1 ")):
            for ax, val in coord_re.findall(s):
                v = float(val)
                if ax == "X": xs.append(v)
                elif ax == "Y": ys.append(v)
                elif ax == "Z": zs.append(v)
    bounds = {
        "x": [round(min(xs), 2), round(max(xs), 2)],
        "y": [round(min(ys), 2), round(max(ys), 2)],
        "z": [round(min(zs), 2), round(max(zs), 2)],
    }
    assert 0.0 <= bounds["x"][0] and bounds["x"][1] <= 300.0, f"X out of bounds: {bounds['x']}"
    assert 0.0 <= bounds["y"][0] and bounds["y"][1] <= 300.0, f"Y out of bounds: {bounds['y']}"
    assert 0.0 <= bounds["z"][0] and bounds["z"][1] <= 50.0, f"Z out of bounds: {bounds['z']}"
    return bounds


def main() -> None:
    for _, p in STL_INPUTS:
        if not p.is_file():
            raise FileNotFoundError(f"Missing STL: {p}")

    exe = find_slicer_exe()
    res_profiles = exe.parent / "resources" / "profiles"
    with tempfile.TemporaryDirectory(prefix="foldmix_k1m_") as tmp:
        tmp_dir = Path(tmp)
        dd = tmp_dir / "datadir"
        shutil.copytree(res_profiles, dd / "system")
        mach, proc, fila = build_k1max_configs(dd / "system" / "Creality")

        mach_f, proc_f, fila_f = tmp_dir / "mach.json", tmp_dir / "proc.json", tmp_dir / "fila.json"
        mach_f.write_text(json.dumps(mach, indent=2), encoding="utf-8")
        proc_f.write_text(json.dumps(proc, indent=2), encoding="utf-8")
        fila_f.write_text(json.dumps(fila, indent=2), encoding="utf-8")

        stl_args = []
        for ascii_name, src in STL_INPUTS:
            dst = tmp_dir / ascii_name
            shutil.copy2(src, dst)
            stl_args.append(str(dst))

        tmp_out = tmp_dir / "out_k1max.gcode.3mf"
        cmd = [str(exe), "--datadir", str(dd), "--load-settings", f"{mach_f};{proc_f}",
               "--load-filaments", str(fila_f), "--arrange", "1", "--slice", "0", "--export-3mf", str(tmp_out), *stl_args]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if res.returncode != 0 or not tmp_out.is_file():
            raise RuntimeError(f"Bambu Studio slice failed rc={res.returncode}\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}")
        shutil.copy2(tmp_out, OUT_GCODE_3MF)

    with zipfile.ZipFile(OUT_GCODE_3MF) as z:
        names = set(z.namelist())
        assert "Metadata/plate_1.gcode" in names and "Metadata/plate_2.gcode" not in names
        cfg = json.loads(z.read("Metadata/project_settings.config").decode("utf-8"))
        for k, exp in [("printer_settings_id", "Creality K1 Max 0.4 nozzle"), ("wall_loops", "4"),
                       ("sparse_infill_density", "40%"), ("sparse_infill_pattern", "gyroid"),
                       ("enable_support", "0"), ("layer_height", "0.2")]:
            assert cfg.get(k) == exp, f"{k}: expected {exp!r}, got {cfg.get(k)!r}"

        gcode_bytes = z.read("Metadata/plate_1.gcode")
        gcode_txt = gcode_bytes.decode("utf-8", errors="replace")
        bounds = verify_gcode_text(gcode_txt)

        SCRATCH.mkdir(parents=True, exist_ok=True)
        for pn in ("Metadata/plate_1.png", "Metadata/top_1.png"):
            if pn in names:
                (SCRATCH / f"k1max_{Path(pn).name}").write_bytes(z.read(pn))

        slice_info = z.read("Metadata/slice_info.config").decode("utf-8", errors="replace")

    OUT_GCODE_PROJ.write_bytes(gcode_bytes)
    if USB_ROOT and Path(USB_ROOT).is_dir():
        usb_gcode = Path(USB_ROOT) / OUT_GCODE_NAME
        shutil.copy2(OUT_GCODE_PROJ, usb_gcode)
        h_proj, h_usb = sha256_file(OUT_GCODE_PROJ), sha256_file(usb_gcode)
        assert h_proj == h_usb, f"USB SHA-256 mismatch: {h_proj} vs {h_usb}"
        print(f"USB_GCODE={usb_gcode} ({usb_gcode.stat().st_size} B) sha256={h_usb[:16]}...")

    print(f"OUT_GCODE_3MF={OUT_GCODE_3MF.name} ({OUT_GCODE_3MF.stat().st_size} B)")
    print(f"OUT_GCODE_PROJ={OUT_GCODE_PROJ.name} ({OUT_GCODE_PROJ.stat().st_size} B)")
    print("MOVE_BOUNDS:", bounds)
    print("SLICE_INFO:", slice_info[:1400])


if __name__ == "__main__":
    main()
