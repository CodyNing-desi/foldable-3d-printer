"""Generate FoldMix_ZLine_StepTest_PLA.gcode for quick Z-offset straight-line calibration."""

from __future__ import annotations

import math
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent
GCODE_PATH = OUT_DIR / "FoldMix_ZLine_StepTest_PLA.gcode"

BED_TEMP = 60
EXTRUDER_TEMP = 205
LAYER_H = 0.20
LINE_W = 0.48
PASS_STEP = 0.46
FILAMENT_D = 1.75
FIL_AREA = math.pi * (FILAMENT_D / 2.0) ** 2
ROAD_AREA = (LINE_W - LAYER_H) * LAYER_H + math.pi * (LAYER_H / 2.0) ** 2

X_START = 60.0
X_END = 160.0
TICK_X0 = 54.0
TICK_DX = 2.0
TICK_HEIGHT = 3.0
RETRACT_E = 0.60
INIT_PRIME_E = 0.80

F_PRINT = 900
F_TRAVEL = 3600
F_Z = 240
F_RETRACT = 1800

STRIPS = [
    (i + 1, round(45.0 + i * 12.0, 1), round(i * 0.05, 2), round(LAYER_H + i * 0.05, 3))
    for i in range(6)
]


def road_e(dist: float) -> float:
    return dist * ROAD_AREA / FIL_AREA


def dist_2d(p0: tuple[float, float], p1: tuple[float, float]) -> float:
    return math.hypot(p1[0] - p0[0], p1[1] - p0[1])


def generate_lines() -> tuple[list[str], float, float]:
    lines = [
        "; FoldMix stepped Z straight-line calibration (6 strips, #6 high -> #1 baseline)",
        f"; Constant extrusion: {LAYER_H:.2f}mm x {LINE_W:.2f}mm (100% flow, {FILAMENT_D:.2f}mm PLA)",
        "; Baseline: Z_endstop=133.25 + bed_mesh default; #1=+0.00mm .. #6=+0.25mm",
        f"PRINT_START BED={BED_TEMP} EXTRUDER={EXTRUDER_TEMP}",
        "G90",
        "M83",
        "M107",
        "SET_GCODE_OFFSET Z=0 MOVE=0",
    ]
    total_e = 0.0
    total_time_s = 120.0
    cur_xy = (32.6, 15.0)
    first_strip = True

    for idx, y, off, z in reversed(STRIPS):
        z_hop = round(z + 0.60, 3)
        lines.append(f"; --- Strip #{idx}: Y={y:.1f} Z={z:.3f} (offset +{off:.2f}mm) ---")
        lines.append(f'RESPOND TYPE=echo MSG="ZLINE #{idx} Y={y:.1f} Z={z:.3f} (+{off:.2f}mm)"')
        lines.append(f"G1 Z{z_hop:.3f} F{F_Z}")
        lines.append(f"G0 X{X_START:.3f} Y{y:.3f} F{F_TRAVEL}")
        total_time_s += dist_2d(cur_xy, (X_START, y)) / (F_TRAVEL / 60.0) + 0.5
        lines.append(f"G1 Z{z:.3f} F{F_Z}")

        prime = INIT_PRIME_E if first_strip else RETRACT_E
        first_strip = False
        lines.append(f"G1 E{prime:.4f} F{F_RETRACT}")
        total_e += prime

        path_pts = [
            (X_START, y),
            (X_END, y),
            (X_END, round(y + PASS_STEP, 3)),
            (X_START, round(y + PASS_STEP, 3)),
        ]
        for a, b in zip(path_pts, path_pts[1:]):
            d = dist_2d(a, b)
            e = road_e(d)
            lines.append(f"G1 X{b[0]:.3f} Y{b[1]:.3f} E{e:.5f} F{F_PRINT}")
            total_e += e
            total_time_s += d / (F_PRINT / 60.0)

        lines.append(f"G1 E{-RETRACT_E:.4f} F{F_RETRACT}")
        total_e -= RETRACT_E
        cur_xy = path_pts[-1]

        y0 = round(y - 1.0, 3)
        y1 = round(y0 + TICK_HEIGHT, 3)
        for k in range(idx):
            xt = round(TICK_X0 - k * TICK_DX, 3)
            lines.append(f"G1 Z{z_hop:.3f} F{F_Z}")
            lines.append(f"G0 X{xt:.3f} Y{y0:.3f} F{F_TRAVEL}")
            total_time_s += dist_2d(cur_xy, (xt, y0)) / (F_TRAVEL / 60.0) + 0.4
            lines.append(f"G1 Z{z:.3f} F{F_Z}")
            lines.append(f"G1 E{RETRACT_E:.4f} F{F_RETRACT}")
            e_tick = road_e(TICK_HEIGHT)
            lines.append(f"G1 X{xt:.3f} Y{y1:.3f} E{e_tick:.5f} F{F_PRINT}")
            lines.append(f"G1 E{-RETRACT_E:.4f} F{F_RETRACT}")
            total_e += e_tick
            total_time_s += TICK_HEIGHT / (F_PRINT / 60.0)
            cur_xy = (xt, y1)

        lines.append(f"G1 Z{z_hop:.3f} F{F_Z}")

    lines.append("PRINT_END")
    return lines, total_e, total_time_s / 60.0


def verify_gcode(text: str) -> tuple[list[float], dict[str, tuple[float, float]], float]:
    assert text.isascii(), "Generated G-code contains non-ASCII characters"
    allowed_cmds = {
        "G0", "G1", "G90", "M83", "M107",
        "PRINT_START", "PRINT_END", "RESPOND", "SET_GCODE_OFFSET",
    }
    cx, cy, cz = 32.6, 15.0, 2.0
    xs, ys, es, z_extrudes = [], [], [], set()
    max_area = 0.0

    for raw in text.splitlines():
        line = raw.split(";", 1)[0].strip()
        if not line:
            continue
        assert "C:\\Users" not in line and "Users\\" not in line, f"Path leak: {line}"
        cmd = line.split()[0]
        assert cmd in allowed_cmds, f"Unexpected command: {cmd}"
        if cmd not in {"G0", "G1"}:
            continue
        params: dict[str, float] = {}
        for tok in line.split()[1:]:
            if tok[0] in "XYZE":
                params[tok[0]] = float(tok[1:])
        nx = params.get("X", cx)
        ny = params.get("Y", cy)
        nz = params.get("Z", cz)
        ne = params.get("E")
        if "X" in params:
            xs.append(nx)
        if "Y" in params:
            ys.append(ny)
        if ne is not None:
            es.append(ne)
            assert -1.0 <= ne <= 5.0, f"E out of range: {ne}"
            dist = math.hypot(nx - cx, ny - cy)
            if ne > 0.0 and dist > 0.0:
                area = ne * FIL_AREA / dist
                max_area = max(max_area, area)
                z_extrudes.add(round(nz, 3))
        cx, cy, cz = nx, ny, nz

    assert min(xs) == 44.0 and max(xs) == 160.0, f"X bounds unexpected: {min(xs)}..{max(xs)}"
    assert min(ys) == 44.0 and max(ys) == 107.0, f"Y bounds unexpected: {min(ys)}..{max(ys)}"
    sorted_z = sorted(z_extrudes)
    assert sorted_z == [0.2, 0.25, 0.3, 0.35, 0.4, 0.45], f"Z extrudes unexpected: {sorted_z}"
    assert max_area < 0.12, f"Cross-section too large: {max_area}"
    return sorted_z, {"X": (min(xs), max(xs)), "Y": (min(ys), max(ys)), "E": (min(es), max(es))}, max_area


def main() -> None:
    lines, total_e, est_min = generate_lines()
    content = "\n".join(lines) + "\n"
    z_levels, bounds, max_area = verify_gcode(content)
    GCODE_PATH.write_bytes(content.encode("ascii"))
    print(f"wrote={GCODE_PATH.name} bytes={GCODE_PATH.stat().st_size}")
    print(f"total_filament_mm={total_e:.2f} est_minutes={est_min:.2f}")
    print(f"z_extrude={z_levels} max_area_mm2={max_area:.6f}")
    print(f"bounds={bounds}")


if __name__ == "__main__":
    main()
