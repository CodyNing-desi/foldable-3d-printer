"""Generate and verify a 20x20x10 mm PLA calibration cube for Fold Mix R4.0."""

import math
from pathlib import Path
import re

OUT_FILE = Path(__file__).resolve().parent / "FoldMix_CalBlock_20x20x10_PLA.gcode"
CX, CY = 105.0, 75.0
SIZE_X, SIZE_Y, HEIGHT = 20.0, 20.0, 10.0
LAYER_H = 0.20
LAYERS = 50
LINE_W_1 = 0.48
LINE_W = 0.44
FIL_AREA = math.pi * (1.75 / 2.0) ** 2
RETRACT_E = 0.60
F_L1, F_OUT, F_IN, F_FILL, F_TRV, F_RET, F_Z = 900, 1500, 2100, 2400, 3600, 1800, 240


def road_e(dist: float, width: float, height: float = LAYER_H) -> float:
    area = (width - height) * height + math.pi * (height / 2.0) ** 2
    return (dist * area) / FIL_AREA


def rect_loop(x0: float, y0: float, x1: float, y1: float) -> list[tuple[float, float]]:
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]


def infill_pts(x0: float, y0: float, x1: float, y1: float, step: float, horiz: bool) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    if horiz:
        ys, v = [], y0
        while v <= y1 + 1e-6:
            ys.append(min(v, y1))
            v += step
        if ys and y1 - ys[-1] > 0.2:
            ys.append(y1)
        for idx, y in enumerate(ys):
            pts.extend([(x0, y), (x1, y)] if idx % 2 == 0 else [(x1, y), (x0, y)])
    else:
        xs, v = [], x0
        while v <= x1 + 1e-6:
            xs.append(min(v, x1))
            v += step
        if xs and x1 - xs[-1] > 0.2:
            xs.append(x1)
        for idx, x in enumerate(xs):
            pts.extend([(x, y0), (x, y1)] if idx % 2 == 0 else [(x, y1), (x, y0)])
    return pts


def emit_path(lines: list[str], pts: list[tuple[float, float]], lw: float, feed: int, pos: list[float], retracted: list[bool]) -> None:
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
            lines.append(f"G1 X{nx:.3f} Y{ny:.3f} E{road_e(d, lw):.5f} F{feed}")
            pos[0], pos[1] = nx, ny


def generate_gcode() -> Path:
    bx0, bx1 = CX - SIZE_X / 2.0, CX + SIZE_X / 2.0
    by0, by1 = CY - SIZE_Y / 2.0, CY + SIZE_Y / 2.0
    lines = [
        "; Fold Mix R4.0 Calibration Block 20x20x10mm PLA (Sprite Pro 0.4mm)",
        "; Target bounds X95..115 Y65..85 Z0.2..10.0 inside safe bed X30..180 Y5..145",
        "PRINT_START BED=60 EXTRUDER=205",
        "G90",
        "M83",
        "M107",
    ]
    pos = [32.6, 15.0]
    retracted = [True]

    for layer in range(1, LAYERS + 1):
        z = round(layer * LAYER_H, 3)
        lw = LINE_W_1 if layer == 1 else LINE_W
        f_in = F_L1 if layer == 1 else F_IN
        f_out = F_L1 if layer == 1 else F_OUT
        f_fill = F_L1 if layer == 1 else F_FILL

        lines.append(f";LAYER:{layer}")
        if layer == 2:
            lines.append("M106 S128")
        elif layer == 3:
            lines.append("M106 S255")

        if layer == 1:
            sx, sy = bx0 - 4.0, by0 - 4.0
            lines.append(f"G0 X{sx:.3f} Y{sy:.3f} F{F_TRV}")
            pos[0], pos[1] = sx, sy
            lines.append(f"G1 Z{z:.3f} F{F_Z}")
            lines.append(";TYPE:SKIRT")
            for off in (4.0, 4.5):
                emit_path(lines, rect_loop(bx0 - off, by0 - off, bx1 + off, by1 + off), lw, F_L1, pos, retracted)
        else:
            lines.append(f"G1 Z{z:.3f} F{F_Z}")

        lines.append(";TYPE:WALL-INNER")
        in_off = 1.5 * lw
        emit_path(lines, rect_loop(bx0 + in_off, by0 + in_off, bx1 - in_off, by1 - in_off), lw, f_in, pos, retracted)

        lines.append(";TYPE:WALL-OUTER")
        out_off = 0.5 * lw
        emit_path(lines, rect_loop(bx0 + out_off, by0 + out_off, bx1 - out_off, by1 - out_off), lw, f_out, pos, retracted)

        is_solid = layer <= 3 or layer >= 48
        lines.append(";TYPE:SOLID-INFILL" if is_solid else ";TYPE:FILL")
        fill_ins = 2.0 * lw - 0.10
        step = lw if is_solid else lw / 0.20
        pts = infill_pts(bx0 + fill_ins, by0 + fill_ins, bx1 - fill_ins, by1 - fill_ins, step, layer % 2 == 0)
        emit_path(lines, pts, lw, f_fill, pos, retracted)

    if not retracted[0]:
        lines.append(f"G1 E-{RETRACT_E:.4f} F{F_RET}")
    lines.append("PRINT_END")
    OUT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return OUT_FILE


def verify_gcode(path: Path) -> dict:
    cur = {"X": 0.0, "Y": 0.0, "Z": 2.0, "F": 1800.0}
    layer, cur_type = 0, ""
    first_ext_z, last_ext_z, total_e, est_sec = None, None, 0.0, 45.0
    xs, ys, zs = [], [], []
    out_x, out_y = [], []
    num_re = re.compile(r"([XYZEF])([-+]?\d*\.?\d+)")

    for raw in path.read_text(encoding="utf-8").splitlines():
        ln = raw.strip()
        if ln.startswith(";LAYER:"):
            layer = int(ln.split(":", 1)[1])
            continue
        if ln.startswith(";TYPE:"):
            cur_type = ln.split(":", 1)[1]
            continue
        if not ln.startswith(("G0 ", "G1 ")):
            continue
        vals = {k: float(v) for k, v in num_re.findall(ln) if k in "XYZEF"}
        nx, ny, nz = vals.get("X", cur["X"]), vals.get("Y", cur["Y"]), vals.get("Z", cur["Z"])
        nf = vals.get("F", cur["F"])
        de = vals.get("E", 0.0)
        assert -1.0 <= de <= 5.0, f"Single E out of bounds: {de} at {ln}"
        if "X" in vals:
            assert 30.0 <= nx <= 180.0, f"X out of safe bed bounds: {nx}"
            xs.append(nx)
        if "Y" in vals:
            assert 5.0 <= ny <= 145.0, f"Y out of safe bed bounds: {ny}"
            ys.append(ny)
        if "Z" in vals:
            assert 0.20 <= nz <= 10.50, f"Z out of bounds: {nz}"
            zs.append(nz)
        if de > 0:
            if first_ext_z is None:
                first_ext_z = nz
            last_ext_z = nz
            if layer >= 2 and cur_type == "WALL-OUTER":
                out_x.append(nx)
                out_y.append(ny)
        dist = math.sqrt((nx - cur["X"]) ** 2 + (ny - cur["Y"]) ** 2 + (nz - cur["Z"]) ** 2)
        est_sec += (dist / (nf / 60.0)) if dist > 0 else (abs(de) / (nf / 60.0))
        total_e += de
        cur.update(X=nx, Y=ny, Z=nz, F=nf)

    assert abs(first_ext_z - 0.20) < 1e-6, f"first_ext_z={first_ext_z}"
    assert abs(last_ext_z - 10.00) < 1e-6, f"last_ext_z={last_ext_z}"
    span_x = round(max(out_x) - min(out_x), 2)
    span_y = round(max(out_y) - min(out_y), 2)
    assert abs(span_x - 19.56) < 1e-6 and abs(span_y - 19.56) < 1e-6, (span_x, span_y)
    return {
        "file": path.name,
        "bytes": path.stat().st_size,
        "x_range": [min(xs), max(xs)],
        "y_range": [min(ys), max(ys)],
        "z_range": [min(zs), max(zs)],
        "outer_centerline_span": [span_x, span_y],
        "outer_finished_mm": [round(span_x + LINE_W, 2), round(span_y + LINE_W, 2), last_ext_z],
        "total_filament_mm": round(total_e, 1),
        "est_minutes": round(est_sec / 60.0, 1),
    }


if __name__ == "__main__":
    out = generate_gcode()
    print("VERIFY_GCODE_PASS:", verify_gcode(out))
