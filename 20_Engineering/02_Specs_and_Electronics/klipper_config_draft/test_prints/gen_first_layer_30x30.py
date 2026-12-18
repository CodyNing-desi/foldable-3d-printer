"""Generate and verify a sticky 2-minute 30x30mm PLA first-layer test patch."""

import math
from pathlib import Path
import re

OUT_FILE = Path(__file__).resolve().parent / "FoldMix_FirstLayer_30x30_PLA.gcode"
CX, CY = 105.0, 75.0
SIZE = 30.0
LAYER_H = 0.24
LINE_W = 0.52
FLOW_MULT = 1.00
FIL_AREA = math.pi * (1.75 / 2.0) ** 2
RETRACT_E = 0.60
F_PRINT, F_TRV, F_RET, F_Z = 840, 3600, 1800, 240


def road_e(dist: float) -> float:
    area = (LINE_W - LAYER_H) * LAYER_H + math.pi * (LAYER_H / 2.0) ** 2
    return (dist * area * FLOW_MULT) / FIL_AREA


def rect_loop(x0: float, y0: float, x1: float, y1: float) -> list[tuple[float, float]]:
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]


def emit_path(lines: list[str], pts: list[tuple[float, float]], pos: list[float], retracted: list[bool]) -> None:
    if len(pts) < 2:
        return
    sx, sy = pts[0]
    dist_trv = math.hypot(sx - pos[0], sy - pos[1])
    if dist_trv > 1.5 and not retracted[0]:
        lines.append(f"G1 E-{RETRACT_E:.4f} F{F_RET}")
        retracted[0] = True
    if dist_trv > 1e-4:
        lines.append(f"G0 X{sx:.3f} Y{sy:.3f} F{F_TRV}")
        pos[0], pos[1] = sx, sy
    if retracted[0]:
        lines.append(f"G1 E{RETRACT_E:.4f} F{F_RET}")
        retracted[0] = False
    for nx, ny in pts[1:]:
        d = math.hypot(nx - pos[0], ny - pos[1])
        if d > 1e-4:
            lines.append(f"G1 X{nx:.3f} Y{ny:.3f} E{road_e(d):.5f} F{F_PRINT}")
            pos[0], pos[1] = nx, ny


def generate_gcode() -> Path:
    x0, x1 = CX - SIZE / 2.0, CX + SIZE / 2.0
    y0, y1 = CY - SIZE / 2.0, CY + SIZE / 2.0
    lines = [
        "; Fold Mix R4.0 First-Layer Adhesion Patch 30x30mm PLA (Sprite Pro 0.4mm)",
        "; Clean 100% flow: BED=60 EXTRUDER=205 Z=0.24mm W=0.52mm 100% flow 14mm/s Fan=0%",
        "PRINT_START BED=60 EXTRUDER=205",
        "G90",
        "M83",
        "M107",
        ";LAYER:1",
    ]
    pos = [32.6, 15.0]
    retracted = [True]

    sx, sy = x0 - 4.1, y0 - 4.1
    lines.append(f"G0 X{sx:.3f} Y{sy:.3f} F{F_TRV}")
    pos[0], pos[1] = sx, sy
    lines.append(f"G1 Z{LAYER_H:.3f} F{F_Z}")

    lines.append(";TYPE:SKIRT")
    for off in (4.1, 3.5):
        emit_path(lines, rect_loop(x0 - off, y0 - off, x1 + off, y1 + off), pos, retracted)

    lines.append(";TYPE:WALL-OUTER")
    out_off = 0.5 * LINE_W
    emit_path(lines, rect_loop(x0 + out_off, y0 + out_off, x1 - out_off, y1 - out_off), pos, retracted)

    lines.append(";TYPE:WALL-INNER")
    in_off = 1.5 * LINE_W
    emit_path(lines, rect_loop(x0 + in_off, y0 + in_off, x1 - in_off, y1 - in_off), pos, retracted)

    lines.append(";TYPE:SOLID-INFILL")
    ix0, ix1 = x0 + 2.0 * LINE_W - 0.12, x1 - 2.0 * LINE_W + 0.12
    iy0, iy1 = y0 + 2.0 * LINE_W - 0.12, y1 - 2.0 * LINE_W + 0.12
    ys, step, v = [], 0.52, iy0
    while v <= iy1 + 1e-6:
        ys.append(min(v, iy1))
        v += step
    if ys and iy1 - ys[-1] > 0.15:
        ys.append(iy1)
    pts: list[tuple[float, float]] = []
    for idx, y in enumerate(ys):
        pts.extend([(ix0, y), (ix1, y)] if idx % 2 == 0 else [(ix1, y), (ix0, y)])
    emit_path(lines, pts, pos, retracted)

    if not retracted[0]:
        lines.append(f"G1 E-{RETRACT_E:.4f} F{F_RET}")
    lines.append("PRINT_END")
    OUT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return OUT_FILE


def verify_gcode(path: Path) -> dict:
    cur = {"X": 0.0, "Y": 0.0, "Z": 2.0, "F": 1800.0}
    xs, ys, zs, total_e, est_sec = [], [], [], 0.0, 50.0
    first_z = last_z = None
    num_re = re.compile(r"([XYZEF])([-+]?\d*\.?\d+)")
    for raw in path.read_text(encoding="utf-8").splitlines():
        ln = raw.strip()
        if not ln.startswith(("G0 ", "G1 ")):
            continue
        vals = {k: float(v) for k, v in num_re.findall(ln) if k in "XYZEF"}
        nx, ny, nz = vals.get("X", cur["X"]), vals.get("Y", cur["Y"]), vals.get("Z", cur["Z"])
        nf, de = vals.get("F", cur["F"]), vals.get("E", 0.0)
        assert -1.0 <= de <= 5.0, f"Single E out of bounds: {de}"
        if "X" in vals:
            assert 30.0 <= nx <= 180.0, f"X out of bounds: {nx}"
            xs.append(nx)
        if "Y" in vals:
            assert 5.0 <= ny <= 145.0, f"Y out of bounds: {ny}"
            ys.append(ny)
        if "Z" in vals:
            assert 0.24 <= nz <= 2.0, f"Z out of bounds: {nz}"
            zs.append(nz)
        if de > 0:
            first_z = nz if first_z is None else first_z
            last_z = nz
        dist = math.hypot(nx - cur["X"], ny - cur["Y"]) + abs(nz - cur["Z"])
        est_sec += (dist / (nf / 60.0)) if dist > 0 else (abs(de) / (nf / 60.0))
        total_e += de
        cur.update(X=nx, Y=ny, Z=nz, F=nf)

    assert abs(first_z - LAYER_H) < 1e-6 and abs(last_z - LAYER_H) < 1e-6, (first_z, last_z)
    return {
        "file": path.name,
        "bytes": path.stat().st_size,
        "x_range": [round(min(xs), 2), round(max(xs), 2)],
        "y_range": [round(min(ys), 2), round(max(ys), 2)],
        "z_range": [min(zs), max(zs)],
        "total_filament_mm": round(total_e, 1),
        "est_minutes": round(est_sec / 60.0, 1),
    }


if __name__ == "__main__":
    out = generate_gcode()
    print("VERIFY_FIRST_LAYER_PASS:", verify_gcode(out))
