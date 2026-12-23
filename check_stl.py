#!/usr/bin/env python3
"""Check that an STL is a real, printable solid. Needs only numpy.

Usage:
  python3 check_stl.py part.stl
  python3 check_stl.py part.stl --expect 40,25,6 --tol 0.5

Exit code 0 = PASS, 1 = FAIL. Never hand over an STL that fails.
"""
import argparse, struct, sys
from collections import Counter
import numpy as np


def load_stl(path):
    data = open(path, "rb").read()
    # Binary STL: 80-byte header, uint32 count, 50 bytes per triangle.
    if len(data) >= 84:
        n = struct.unpack("<I", data[80:84])[0]
        if 84 + 50 * n == len(data):
            dt = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
            return np.frombuffer(data[84:84 + 50 * n], dtype=dt)["v"].astype(np.float64)
    # Otherwise try ASCII STL.
    try:
        text = data.decode("ascii")
    except UnicodeDecodeError:
        sys.exit("FAIL: not a valid binary STL (size does not match triangle count) and not ASCII")
    pts = [list(map(float, l.split()[1:4])) for l in text.splitlines() if l.strip().startswith("vertex")]
    if not pts or len(pts) % 3:
        sys.exit("FAIL: no triangles found in ASCII STL")
    return np.array(pts).reshape(-1, 3, 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stl")
    ap.add_argument("--expect", help="expected bounding box X,Y,Z in mm (order-independent)")
    ap.add_argument("--tol", type=float, default=0.5, help="tolerance in mm for --expect")
    ap.add_argument("--min-dim", type=float, default=0.5, help="smallest allowed bbox dimension (mm)")
    a = ap.parse_args()

    v = load_stl(a.stl)
    fails = []
    print(f"file: {a.stl}")
    print(f"triangles: {len(v)}")

    if not np.isfinite(v).all():
        fails.append("contains NaN or infinite coordinates")

    lo, hi = v.reshape(-1, 3).min(0), v.reshape(-1, 3).max(0)
    size = hi - lo
    print(f"bbox size mm (X,Y,Z): {size[0]:.3f} x {size[1]:.3f} x {size[2]:.3f}")
    for name, s in zip("XYZ", size):
        if s < a.min_dim:
            fails.append(f"{name} size is {s:.3f} mm: flat or too thin to be a solid")

    area = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1) / 2
    degenerate = int((area < 1e-9).sum())
    print(f"degenerate triangles: {degenerate}")
    if degenerate:
        fails.append(f"{degenerate} zero-area triangles")

    vol = float(np.einsum("ij,ij->i", v[:, 0], np.cross(v[:, 1], v[:, 2])).sum() / 6)
    print(f"signed volume mm3: {vol:.2f}")
    if vol <= 0:
        fails.append("volume is zero or negative (flat, open, or inside-out mesh)")

    # Watertight: each directed edge must be matched by exactly one opposite edge.
    keys = np.round(v.reshape(-1, 3), 5)
    _, inv = np.unique(keys, axis=0, return_inverse=True)
    inv = inv.reshape(-1, 3)
    edges = Counter()
    for t in inv:
        for i in range(3):
            edges[(int(t[i]), int(t[(i + 1) % 3]))] += 1
    open_edges = sum(1 for (p, q), k in edges.items() if edges.get((q, p), 0) != k)
    dup_edges = sum(1 for k in edges.values() if k > 1)
    print(f"open edges: {open_edges}, non-manifold edges: {dup_edges}")
    if open_edges:
        fails.append(f"{open_edges} open edges (mesh is not closed)")
    if dup_edges:
        fails.append(f"{dup_edges} edges shared by more than two faces")

    # Separate shells (print-in-place parts must be separate on purpose).
    parent = list(range(int(inv.max()) + 1))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for t in inv:
        for i in (1, 2):
            ra, rb = find(int(t[0])), find(int(t[i]))
            if ra != rb: parent[ra] = rb
    shells = len({find(int(x)) for x in np.unique(inv)})
    print(f"separate shells: {shells}")

    if a.expect:
        want = sorted(float(x) for x in a.expect.split(","))
        got = sorted(float(s) for s in size)
        for w, g in zip(want, got):
            if abs(w - g) > a.tol:
                fails.append(f"bbox {sorted(round(float(s),2) for s in size)} does not match expected {want} (tol {a.tol})")
                break

    print()
    if fails:
        print("RESULT: FAIL")
        for f in fails: print(" -", f)
        sys.exit(1)
    print("RESULT: PASS")


if __name__ == "__main__":
    main()
