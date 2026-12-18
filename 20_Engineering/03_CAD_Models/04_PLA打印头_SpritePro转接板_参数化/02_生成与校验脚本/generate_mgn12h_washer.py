#!/usr/bin/env python3
"""Generate 4x MGN12H lock washers (OD6.4 x ID3.4 x H1.2 mm) for 06S Ø6.8 counterbores."""
import argparse
import math
import struct
from collections import Counter
from pathlib import Path

OUT_STL = Path(__file__).resolve().parent.parent / "01_兜底方案与参考件" / "06S_MGN12H锁紧垫圈_OD6.4_ID3.4_H1.2_x4.stl"
HEADER = b"FoldMix 06S MGN12H washer x4 OD6.4 ID3.4 H1.2mm (fits 6.8mm cbore)".ljust(80, b"\x00")[:80]


def ring_tris(cx: float, ro: float = 3.2, ri: float = 1.7, h: float = 1.2, segs: int = 64):
    ang = [2.0 * math.pi * i / segs for i in range(segs)]
    ob = [(cx + ro * math.cos(a), ro * math.sin(a), 0.0) for a in ang]
    ot = [(cx + ro * math.cos(a), ro * math.sin(a), h) for a in ang]
    ib = [(cx + ri * math.cos(a), ri * math.sin(a), 0.0) for a in ang]
    it = [(cx + ri * math.cos(a), ri * math.sin(a), h) for a in ang]
    tris = []
    for i in range(segs):
        j = (i + 1) % segs
        tris += [
            (it[i], ot[i], ot[j]), (it[i], ot[j], it[j]),
            (ib[i], ob[j], ob[i]), (ib[i], ib[j], ob[j]),
            (ob[i], ob[j], ot[j]), (ob[i], ot[j], ot[i]),
            (ib[i], it[j], ib[j]), (ib[i], it[i], it[j]),
        ]
    return tris


def normal(v0, v1, v2):
    ax, ay, az = v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2]
    bx, by, bz = v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2]
    nx, ny, nz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx
    ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return (nx / ln, ny / ln, nz / ln)


def write_stl(path: Path, tris: list) -> None:
    buf = bytearray(HEADER) + struct.pack("<I", len(tris))
    for v0, v1, v2 in tris:
        n = normal(v0, v1, v2)
        buf += struct.pack("<12fH", *n, *v0, *v1, *v2, 0)
    path.write_bytes(bytes(buf))


def check_stl(path: Path) -> None:
    data = path.read_bytes()
    count = struct.unpack_from("<I", data, 80)[0]
    directed, undirected = Counter(), Counter()
    xs, ys, zs = [], [], []
    for idx in range(count):
        vals = struct.unpack_from("<12fH", data, 84 + idx * 50)
        tri = (vals[3:6], vals[6:9], vals[9:12])
        for x, y, z in tri:
            xs.append(x); ys.append(y); zs.append(z)
        for a, b in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
            directed[(a, b)] += 1
            undirected[tuple(sorted((a, b)))] += 1
    bad_edges = sum(1 for c in undirected.values() if c != 2)
    bad_wind = sum(1 for (a, b), c in directed.items() if c != 1 or directed[(b, a)] != 1)
    bbox = (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
    print(f"STL={path.name} tris={count} bbox={bbox[0]:.2f}x{bbox[1]:.2f}x{bbox[2]:.2f}mm z_min={min(zs):.3f} bad_edges={bad_edges} bad_wind={bad_wind}")
    if count != 2048 or bad_edges or bad_wind:
        raise SystemExit(1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    tris = []
    for cx in (-15.0, -5.0, 5.0, 15.0):
        tris.extend(ring_tris(cx))
    write_stl(OUT_STL, tris)
    if args.check:
        check_stl(OUT_STL)


if __name__ == "__main__":
    main()
