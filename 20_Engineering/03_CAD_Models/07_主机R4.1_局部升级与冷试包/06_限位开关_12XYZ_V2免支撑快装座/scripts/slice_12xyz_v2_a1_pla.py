#!/usr/bin/env python3
"""Slice 12X/12Y/12Z_L/12Z_R V2 limit-switch mounts on one plate for Bambu Lab A1 (0.4 mm, PLA Basic, 0 support)."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
STL_INPUTS = [
    ("12X_V2.stl", HERE / "12X_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl"),
    ("12Y_V2.stl", HERE / "12Y_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl"),
    ("12Z_L_V2.stl", HERE / "12Z左_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl"),
    ("12Z_R_V2.stl", HERE / "12Z右_V2_SS-5GL2限位座_M5x10_M2x16_0支撑.stl"),
]
OUT_GCODE_3MF = HERE / "12XYZ_V2_合盘_四路限位快装座__A1_0.4__PLA_Basic__0.20mm.gcode.3mf"
OUT_12X_PATCH_3MF = HERE / "12X_V2_单件补打__A1_0.4__PLA_Basic__0.20mm.gcode.3mf"
SCRATCH = Path(tempfile.gettempdir()) / "foldmix_12xyz_v2_a1"


def find_bambu_studio() -> Path:
    env_exe = os.environ.get("BAMBU_STUDIO_EXE", "")
    candidates = [
        Path(env_exe) if env_exe else None,
        Path(shutil.which("bambu-studio")) if shutil.which("bambu-studio") else None,
        Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Bambu Studio" / "bambu-studio.exe",
        Path(r"D:\Program Files\Bambu Studio\bambu-studio.exe"),
        Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Bambu Studio" / "bambu-studio.exe",
    ]
    for c in candidates:
        if c and c.is_file():
            return c
    raise FileNotFoundError("bambu-studio.exe not found; set BAMBU_STUDIO_EXE if installed elsewhere.")


def find_system_profiles() -> Path:
    appdata = os.environ.get("APPDATA")
    if appdata:
        sys_dir = Path(appdata) / "BambuStudio" / "system"
        if (sys_dir / "BBL").is_dir():
            return sys_dir
    res_dir = find_bambu_studio().parent / "resources" / "profiles"
    if (res_dir / "BBL").is_dir():
        return res_dir
    raise FileNotFoundError("Bambu Studio BBL system profiles not found.")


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


def build_a1_configs(bbl_dir: Path) -> tuple[dict, dict, dict]:
    mach = resolve_profile(bbl_dir / "machine", "Bambu Lab A1 0.4 nozzle")
    mach["printer_settings_id"] = "Bambu Lab A1 0.4 nozzle"
    mach["curr_bed_type"] = "Textured PEI Plate"
    mach["timelapse_type"] = "0"
    mach["from"] = "system"
    mach.pop("inherits", None)
    mach.pop("include", None)

    proc = resolve_profile(bbl_dir / "process", "0.20mm Standard @BBL A1")
    proc.update({
        "print_settings_id": "0.20mm Standard @BBL A1",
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
        "enable_prime_tower": "0",
        "timelapse_type": "0",
        "from": "system",
    })
    proc.pop("inherits", None)
    proc.pop("include", None)

    fila = resolve_profile(bbl_dir / "filament", "Bambu PLA Basic @BBL A1")
    fila["filament_settings_id"] = ["Bambu PLA Basic @BBL A1"]
    fila["from"] = "system"
    fila.pop("inherits", None)
    fila.pop("include", None)
    return mach, proc, fila


def slice_bundle(exe: Path, dd: Path, mach_f: Path, proc_f: Path, fila_f: Path, tmp_dir: Path, inputs: list[tuple[str, Path]], out_3mf: Path, tag: str) -> None:
    stl_args = []
    for ascii_name, src in inputs:
        dst = tmp_dir / f"{tag}_{ascii_name}"
        shutil.copy2(src, dst)
        stl_args.append(str(dst))

    tmp_out = tmp_dir / f"{tag}_out.gcode.3mf"
    cmd = [
        str(exe),
        "--datadir", str(dd),
        "--load-settings", f"{mach_f};{proc_f}",
        "--load-filaments", str(fila_f),
        "--arrange", "1",
        "--slice", "0",
        "--export-3mf", str(tmp_out),
        *stl_args,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if res.returncode != 0 or not tmp_out.is_file():
        raise RuntimeError(f"Bambu Studio slice failed ({tag}) rc={res.returncode}\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}")
    shutil.copy2(tmp_out, out_3mf)

    with zipfile.ZipFile(out_3mf) as z:
        names = set(z.namelist())
        assert "Metadata/plate_1.gcode" in names and "Metadata/plate_1.gcode.md5" in names
        assert "Metadata/slice_info.config" in names and "Metadata/project_settings.config" in names
        assert "Metadata/plate_2.gcode" not in names, f"Unexpected plate_2.gcode ({tag}): models split across plates!"

        cfg = json.loads(z.read("Metadata/project_settings.config").decode("utf-8"))
        checks = {
            "printer_settings_id": ("Bambu Lab A1 0.4 nozzle", cfg.get("printer_settings_id")),
            "filament_settings_id": (["Bambu PLA Basic @BBL A1"], cfg.get("filament_settings_id")),
            "filament_type": (["PLA"], cfg.get("filament_type")),
            "curr_bed_type": ("Textured PEI Plate", cfg.get("curr_bed_type")),
            "layer_height": ("0.2", cfg.get("layer_height")),
            "wall_loops": ("4", cfg.get("wall_loops")),
            "sparse_infill_density": ("40%", cfg.get("sparse_infill_density")),
            "sparse_infill_pattern": ("gyroid", cfg.get("sparse_infill_pattern")),
            "enable_support": ("0", cfg.get("enable_support")),
            "brim_type": ("outer_only", cfg.get("brim_type")),
        }
        for k, (exp, got) in checks.items():
            assert got == exp, f"{tag}.{k}: expected {exp!r}, got {got!r}"

        gcode_txt = z.read("Metadata/plate_1.gcode").decode("utf-8", errors="replace")
        head_lines = gcode_txt.splitlines()[:60]
        assert len(gcode_txt) > 10000
        assert "; FEATURE: Support" not in gcode_txt, f"Unexpected support feature in zero-support gcode ({tag})!"

        SCRATCH.mkdir(parents=True, exist_ok=True)
        for png_name in ("Metadata/plate_1.png", "Metadata/top_1.png"):
            if png_name in names:
                (SCRATCH / f"{tag}_{Path(png_name).name}").write_bytes(z.read(png_name))

        print(f"OUT_GCODE_3MF[{tag}]={out_3mf.name} bytes={out_3mf.stat().st_size}")
        print(f"SETTINGS_VERIFIED[{tag}]:", {k: v[1] for k, v in checks.items()})
        print(f"GCODE_HEADER[{tag}]:")
        for ln in head_lines:
            if any(t in ln.lower() for t in ("bambustudio", "estimated printing time", "total layer number", "filament used", "total filament", "nozzle_temperature", "bed_temperature")):
                print(" ", ln)
        print(f"SLICE_INFO[{tag}]:")
        print(z.read("Metadata/slice_info.config").decode("utf-8", errors="replace")[:1500])


def main() -> None:
    for _, p in STL_INPUTS:
        if not p.is_file():
            raise FileNotFoundError(f"Missing STL: {p}")

    exe = find_bambu_studio()
    sys_src = find_system_profiles()
    with tempfile.TemporaryDirectory(prefix="foldmix_a1_") as tmp:
        tmp_dir = Path(tmp)
        dd = tmp_dir / "datadir"
        shutil.copytree(sys_src, dd / "system")
        mach, proc, fila = build_a1_configs(dd / "system" / "BBL")

        mach_f, proc_f, fila_f = tmp_dir / "mach.json", tmp_dir / "proc.json", tmp_dir / "fila.json"
        mach_f.write_text(json.dumps(mach, indent=2), encoding="utf-8")
        proc_f.write_text(json.dumps(proc, indent=2), encoding="utf-8")
        fila_f.write_text(json.dumps(fila, indent=2), encoding="utf-8")

        slice_bundle(exe, dd, mach_f, proc_f, fila_f, tmp_dir, STL_INPUTS, OUT_GCODE_3MF, "all4")
        slice_bundle(exe, dd, mach_f, proc_f, fila_f, tmp_dir, [STL_INPUTS[0]], OUT_12X_PATCH_3MF, "patch12x")


if __name__ == "__main__":
    main()
