#!/usr/bin/env python3
"""Slice 06C_V3 coupon and (06S_V2.3 + 16_X_V2) plate for Bambu Lab A1 (0.4 mm, PETG Basic, 0 support)."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
PREVIEW_DIR = Path(tempfile.gettempdir()) / "foldmix_06s_v2_3_a1"

JOBS = [
    {
        "tag": "coupon",
        "inputs": [("06C_V3_Coupon.stl", HERE / "06C_V3_SpritePro_6孔与护罩避让复核薄片_5min.stl")],
        "out": HERE / "06C_V3_6孔与护罩避让试配薄片__A1_0.4__PETG_Basic__0.20mm_0支撑.gcode.3mf",
    },
    {
        "tag": "carriage_plate",
        "inputs": [
            ("06S_V2_3_Carriage.stl", HERE / "06S_V2.3_SpritePro_易装一体滑车_下移25mm_避让护罩螺丝_0支撑.stl"),
            ("16_X_V2_FlatClamp.stl", HERE / "16_X_V2_上带平底压片_0支撑.stl"),
        ],
        "out": HERE / "06S_V2.3_合盘_下移25mm避让护罩螺丝滑车与平底压片__A1_0.4__PETG_Basic__0.20mm_0支撑.gcode.3mf",
    },
]


def find_bambu_studio() -> Path:
    env_exe = os.environ.get("BAMBU_STUDIO_EXE", "")
    candidates = [
        Path(env_exe) if env_exe else None,
        Path(shutil.which("bambu-studio")) if shutil.which("bambu-studio") else None,
        Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Bambu Studio" / "bambu-studio.exe",
        Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Bambu Studio" / "bambu-studio.exe",
    ]
    for p in candidates:
        if p and p.is_file():
            return p
    for root_dir in [os.environ.get("BAMBU_STUDIO_DIR", ""), r"D:\Program Files\Bambu Studio"]:
        if root_dir and (Path(root_dir) / "bambu-studio.exe").is_file():
            return Path(root_dir) / "bambu-studio.exe"
    raise FileNotFoundError("bambu-studio.exe not found; set BAMBU_STUDIO_EXE.")


def find_system_profiles() -> Path:
    appdata = os.environ.get("APPDATA", "")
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
        "wall_loops": "5",
        "top_shell_layers": "6",
        "bottom_shell_layers": "6",
        "sparse_infill_density": "40%",
        "sparse_infill_pattern": "gyroid",
        "enable_support": "0",
        "brim_type": "outer_only",
        "brim_width": "5",
        "elefant_foot_compensation": "0.15",
        "outer_wall_speed": "80",
        "inner_wall_speed": "150",
        "enable_prime_tower": "0",
        "timelapse_type": "0",
        "from": "system",
    })
    proc.pop("inherits", None)
    proc.pop("include", None)

    fila = resolve_profile(bbl_dir / "filament", "Bambu PETG Basic @BBL A1")
    fila.update({
        "filament_settings_id": ["Bambu PETG Basic @BBL A1"],
        "nozzle_temperature": ["250"],
        "nozzle_temperature_initial_layer": ["250"],
        "textured_plate_temp": ["75"],
        "textured_plate_temp_initial_layer": ["75"],
        "from": "system",
    })
    fila.pop("inherits", None)
    fila.pop("include", None)
    return mach, proc, fila


def slice_one(exe: Path, sys_src: Path, job: dict) -> dict:
    for _, p in job["inputs"]:
        if not p.is_file():
            raise FileNotFoundError(f"Missing STL: {p}")

    out_3mf: Path = job["out"]
    with tempfile.TemporaryDirectory(prefix=f"foldmix_a1_{job['tag']}_") as tmp:
        tmp_dir = Path(tmp)
        dd = tmp_dir / "datadir"
        shutil.copytree(sys_src, dd / "system")
        mach, proc, fila = build_a1_configs(dd / "system" / "BBL")

        mach_f, proc_f, fila_f = tmp_dir / "mach.json", tmp_dir / "proc.json", tmp_dir / "fila.json"
        mach_f.write_text(json.dumps(mach, indent=2), encoding="utf-8")
        proc_f.write_text(json.dumps(proc, indent=2), encoding="utf-8")
        fila_f.write_text(json.dumps(fila, indent=2), encoding="utf-8")

        stl_args = []
        for ascii_name, src in job["inputs"]:
            dst = tmp_dir / ascii_name
            shutil.copy2(src, dst)
            stl_args.append(str(dst))

        tmp_out = tmp_dir / "out_plate.gcode.3mf"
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
            raise RuntimeError(f"Bambu Studio slice failed rc={res.returncode}\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}")
        shutil.copy2(tmp_out, out_3mf)

    with zipfile.ZipFile(out_3mf) as z:
        names = set(z.namelist())
        assert "Metadata/plate_1.gcode" in names and "Metadata/plate_1.gcode.md5" in names
        assert "Metadata/plate_2.gcode" not in names, f"{out_3mf.name} split onto plate_2!"
        cfg = json.loads(z.read("Metadata/project_settings.config").decode("utf-8"))
        assert cfg.get("enable_support") == "0", f"enable_support={cfg.get('enable_support')}"
        assert cfg.get("wall_loops") == "5"
        assert cfg.get("sparse_infill_density") == "40%"
        assert cfg.get("sparse_infill_pattern") == "gyroid"

        slice_info = z.read("Metadata/slice_info.config").decode("utf-8", errors="replace")
        assert '<metadata key="support_used" value="false"/>' in slice_info, "Unexpected support_used=true!"
        gcode_txt = z.read("Metadata/plate_1.gcode").decode("utf-8", errors="replace")
        assert len(gcode_txt) > 5000

        PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
        for pn in ("Metadata/plate_1.png", "Metadata/top_1.png"):
            if pn in names:
                (PREVIEW_DIR / f"{job['tag']}_{Path(pn).name}").write_bytes(z.read(pn))

        pred_m = re.search(r'<metadata key="prediction" value="([^"]+)"', slice_info)
        weight_m = re.search(r'<metadata key="weight" value="([^"]+)"', slice_info)
        layers_m = re.search(r";\s*total layer number:\s*(\d+)", gcode_txt)
        return {
            "file": out_3mf.name,
            "bytes": out_3mf.stat().st_size,
            "prediction_s": pred_m.group(1) if pred_m else "unknown",
            "weight_g": weight_m.group(1) if weight_m else "unknown",
            "layers": layers_m.group(1) if layers_m else "unknown",
            "support_used": "false",
        }


def main() -> None:
    exe = find_bambu_studio()
    sys_src = find_system_profiles()
    results = [slice_one(exe, sys_src, job) for job in JOBS]
    print("SLICED_ALL:", json.dumps(results, ensure_ascii=False, indent=2))
    print("PREVIEW_DIR:", PREVIEW_DIR)


if __name__ == "__main__":
    main()
