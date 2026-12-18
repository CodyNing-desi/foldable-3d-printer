#!/usr/bin/env python3
"""Slice 22_V1 Zero-Play Rear Gantry Lock Kit (22A x2, 22B x2, 22C x2) for Bambu Lab A1 & P2S."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
STL_INPUTS = [
    ("22A_L.stl", HERE / "22A_龙门后限位硬止挡_跨轨鞍座_0支撑.stl"),
    ("22A_R.stl", HERE / "22A_龙门后限位硬止挡_跨轨鞍座_0支撑.stl"),
    ("22B_L.stl", HERE / "22B_龙门前顶紧零间隙锁块_M5顶丝版_0支撑.stl"),
    ("22B_R.stl", HERE / "22B_龙门前顶紧零间隙锁块_M5顶丝版_0支撑.stl"),
    ("22C_L.stl", HERE / "22C_M5顶丝手拧旋钮帽_0支撑.stl"),
    ("22C_R.stl", HERE / "22C_M5顶丝手拧旋钮帽_0支撑.stl"),
]
PROC_04_STANDARD = {
    "layer_height": "0.2",
    "initial_layer_print_height": "0.2",
    "wall_loops": "4",
    "top_shell_layers": "5",
    "bottom_shell_layers": "5",
}
TARGETS = [
    {
        "tag": "A1",
        "machine": "Bambu Lab A1 0.4 nozzle",
        "process": "0.20mm Standard @BBL A1",
        "filament": "Bambu PETG Basic @BBL A1",
        "out_3mf": HERE / "22_V1_合盘_龙门后限位零间隙锁死组件__A1_0.4__PETG_Basic__0.20mm.gcode.3mf",
        "proc_overrides": PROC_04_STANDARD,
    },
    {
        "tag": "P2S",
        "machine": "Bambu Lab P2S 0.4 nozzle",
        "process": "0.20mm Standard @BBL P2S",
        "filament": "Bambu PETG Basic @BBL P2S 0.4 nozzle",
        "out_3mf": HERE / "22_V1_合盘_龙门后限位零间隙锁死组件__P2S_0.4__PETG_Basic__0.20mm.gcode.3mf",
        "proc_overrides": PROC_04_STANDARD,
    },
    {
        "tag": "P2S_08",
        "machine": "Bambu Lab P2S 0.8 nozzle",
        "process": "0.32mm Balanced Quality @BBL P2S 0.8 nozzle",
        "filament": "Bambu PETG Basic @BBL P2S 0.8 nozzle",
        "out_3mf": HERE / "22_V1_合盘_龙门后限位零间隙锁死组件__P2S_0.8__PETG_Basic__0.32mm.gcode.3mf",
        "proc_overrides": {
            "layer_height": "0.32",
            "initial_layer_print_height": "0.4",
            "wall_loops": "3",
            "top_shell_layers": "4",
            "bottom_shell_layers": "4",
            "wall_generator": "arachne",
        },
    },
]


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
    raise FileNotFoundError("bambu-studio.exe not found; set BAMBU_STUDIO_EXE if installed elsewhere.")


def find_system_profiles(exe: Path) -> Path:
    appdata = os.environ.get("APPDATA")
    if appdata:
        sys_dir = Path(appdata) / "BambuStudio" / "system"
        if (sys_dir / "BBL").is_dir():
            return sys_dir
    res_dir = exe.parent / "resources" / "profiles"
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


def build_configs(
    bbl_dir: Path, mach_name: str, proc_name: str, fila_name: str, proc_overrides: dict[str, str]
) -> tuple[dict, dict, dict]:
    mach = resolve_profile(bbl_dir / "machine", mach_name)
    mach["printer_settings_id"] = mach_name
    mach["curr_bed_type"] = "Textured PEI Plate"
    mach["timelapse_type"] = "0"
    mach["from"] = "system"
    mach.pop("inherits", None)
    mach.pop("include", None)

    proc = resolve_profile(bbl_dir / "process", proc_name)
    proc.update({
        "print_settings_id": proc_name,
        "sparse_infill_density": "40%",
        "sparse_infill_pattern": "gyroid",
        "enable_support": "0",
        "brim_type": "no_brim",
        "enable_prime_tower": "0",
        "timelapse_type": "0",
        "from": "system",
        **proc_overrides,
    })
    proc.pop("inherits", None)
    proc.pop("include", None)

    fila = resolve_profile(bbl_dir / "filament", fila_name)
    fila["filament_settings_id"] = [fila_name]
    fila["from"] = "system"
    fila.pop("inherits", None)
    fila.pop("include", None)
    return mach, proc, fila


def _verify_archive(tag: str, mach_name: str, fila_name: str, expected_nozzle: list[str], proc_overrides: dict[str, str], out_3mf: Path) -> None:
    with zipfile.ZipFile(out_3mf) as z:
        names = set(z.namelist())
        assert "Metadata/plate_1.gcode" in names and "Metadata/plate_1.gcode.md5" in names
        assert "Metadata/plate_2.gcode" not in names, f"[{tag}] split across 2 plates!"
        cfg = json.loads(z.read("Metadata/project_settings.config").decode("utf-8"))
        assert cfg.get("printer_settings_id") == mach_name, f"printer_settings_id mismatch: {cfg.get('printer_settings_id')}"
        assert cfg.get("filament_settings_id") == [fila_name], f"filament mismatch: {cfg.get('filament_settings_id')}"
        assert cfg.get("nozzle_diameter") == expected_nozzle, f"nozzle_diameter mismatch: {cfg.get('nozzle_diameter')}"
        for k in ("layer_height", "wall_loops", "top_shell_layers", "bottom_shell_layers"):
            assert cfg.get(k) == proc_overrides[k], f"{k} mismatch: {cfg.get(k)} != {proc_overrides[k]}"
        if "wall_generator" in proc_overrides:
            assert cfg.get("wall_generator") == proc_overrides["wall_generator"], f"wall_generator={cfg.get('wall_generator')}"
        assert cfg.get("enable_support") == "0" and cfg.get("sparse_infill_density") == "40%"
        assert cfg.get("sparse_infill_pattern") == "gyroid" and cfg.get("curr_bed_type") == "Textured PEI Plate"

        print(f"SLICE_{tag}_PASS: {out_3mf.name} bytes={out_3mf.stat().st_size} nozzle={cfg.get('nozzle_diameter')}")
        if "Metadata/slice_info.config" in names:
            root = ET.fromstring(z.read("Metadata/slice_info.config").decode("utf-8"))
            meta = {m.attrib["key"]: m.attrib.get("value") for m in root.findall("./plate/metadata") if "key" in m.attrib}
            print("  slice_info:", {k: meta.get(k) for k in ("prediction", "weight", "nozzle_diameters") if k in meta})
        gcode_lines = z.read("Metadata/plate_1.gcode").decode("utf-8", errors="replace").splitlines()
        for ln in gcode_lines[:80]:
            low = ln.lower()
            if any(k in low for k in ("estimated printing time", "total layer number", "total filament", "filament used", "nozzle_diameter")):
                print(" ", ln)


def slice_one(exe: Path, sys_src: Path, target: dict) -> None:
    tag, mach_name, proc_name, fila_name = target["tag"], target["machine"], target["process"], target["filament"]
    out_3mf, proc_overrides = target["out_3mf"], target["proc_overrides"]
    with tempfile.TemporaryDirectory(prefix=f"foldmix_{tag}_") as tmp:
        tmp_dir = Path(tmp)
        dd = tmp_dir / "datadir"
        shutil.copytree(sys_src, dd / "system")
        mach, proc, fila = build_configs(dd / "system" / "BBL", mach_name, proc_name, fila_name, proc_overrides)
        expected_nozzle = mach.get("nozzle_diameter", [])

        mach_f, proc_f, fila_f = tmp_dir / "mach.json", tmp_dir / "proc.json", tmp_dir / "fila.json"
        mach_f.write_text(json.dumps(mach, indent=2), encoding="utf-8")
        proc_f.write_text(json.dumps(proc, indent=2), encoding="utf-8")
        fila_f.write_text(json.dumps(fila, indent=2), encoding="utf-8")

        stl_args = []
        for ascii_name, src in STL_INPUTS:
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
            raise RuntimeError(f"[{tag}] slice failed rc={res.returncode}\n{res.stdout}\n{res.stderr}")
        shutil.copy2(tmp_out, out_3mf)

    _verify_archive(tag, mach_name, fila_name, expected_nozzle, proc_overrides, out_3mf)


def main() -> None:
    tags = [t["tag"] for t in TARGETS]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", nargs="+", choices=tags, help="Slice only the specified target tag(s).")
    args = parser.parse_args()

    for _, p in STL_INPUTS:
        if not p.is_file():
            raise FileNotFoundError(f"Missing STL: {p}")
    exe = find_bambu_studio()
    sys_src = find_system_profiles(exe)
    selected = [t for t in TARGETS if not args.only or t["tag"] in args.only]
    for target in selected:
        slice_one(exe, sys_src, target)


if __name__ == "__main__":
    main()
