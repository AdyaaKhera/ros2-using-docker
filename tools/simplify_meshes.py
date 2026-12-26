"""Make a copy of the robot models with fewer triangles, used only for drawing.

Usage: python3 simplify_meshes.py /opt/menagerie /opt/menagerie_lite

The physics node still loads the original models, so this cannot change how
the robots move.
"""
import shutil
import sys
from pathlib import Path

import fast_simplification
import numpy as np

# Share of triangles to keep. The legs are drawn four times, so they cost the
# most; the body has the visible details, so it keeps more.
KEEP_BODY = 0.25
KEEP_LEGS = 0.1
SMALL = 1000  # never simplify a mesh below this many triangles


def read_obj(path):
    points, triangles = [], []
    for line in path.read_text().splitlines():
        kind, *parts = line.split() or [""]
        if kind == "v":
            points.append([float(p) for p in parts[:3]])
        elif kind == "f":
            corners = [int(p.split("/")[0]) - 1 for p in parts]
            for i in range(1, len(corners) - 1):
                triangles.append([corners[0], corners[i], corners[i + 1]])
    return np.array(points), np.array(triangles)


def write_obj(path, points, triangles):
    lines = [f"v {x:.6f} {y:.6f} {z:.6f}" for x, y, z in points]
    lines += [f"f {a} {b} {c}" for a, b, c in triangles + 1]
    path.write_text("\n".join(lines) + "\n")


def simplify(path, keep):
    points, triangles = read_obj(path)
    before = len(triangles)
    target = max(SMALL, int(before * keep))
    if before > target:
        # Join points stored twice, so the surface does not tear apart
        points, index = np.unique(points.round(6), axis=0, return_inverse=True)
        triangles = index.reshape(-1)[triangles]
        points, triangles = fast_simplification.simplify(
            points.astype(np.float32), triangles.astype(np.int32),
            target_count=target)
        write_obj(path, points, triangles)
    print(f"{path.name}: {before} -> {len(triangles)} triangles")


def main():
    source, output = Path(sys.argv[1]), Path(sys.argv[2])
    for robot in ("unitree_go2", "skydio_x2"):
        shutil.copytree(source / robot, output / robot, dirs_exist_ok=True)
    # The drone is already low-poly and has a texture, so it stays as it is
    for path in sorted((output / "unitree_go2/assets").glob("*.obj")):
        simplify(path, KEEP_BODY if path.name.startswith("base") else KEEP_LEGS)


if __name__ == "__main__":
    main()
