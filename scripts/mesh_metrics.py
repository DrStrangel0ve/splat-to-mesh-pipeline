#!/usr/bin/env python3
"""Report simple mesh metrics for OBJ and PLY files."""

from __future__ import annotations

import argparse
import glob
import json
from pathlib import Path
from typing import Any


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", help="Mesh paths or glob patterns.")
    parser.add_argument("--markdown", action="store_true", help="Emit a Markdown table.")
    return parser.parse_args()


def expand_paths(patterns: list[str]) -> list[Path]:
    paths: list[Path] = []
    for pattern in patterns:
        matches = glob.glob(pattern, recursive=True)
        if matches:
            paths.extend(Path(match) for match in matches)
        else:
            paths.append(Path(pattern))
    return sorted(set(paths))


def update_bounds(bounds: list[list[float]] | None, xyz: tuple[float, float, float]) -> list[list[float]]:
    if bounds is None:
        return [[xyz[0], xyz[1], xyz[2]], [xyz[0], xyz[1], xyz[2]]]
    for axis, value in enumerate(xyz):
        bounds[0][axis] = min(bounds[0][axis], value)
        bounds[1][axis] = max(bounds[1][axis], value)
    return bounds


def obj_metrics(path: Path) -> dict[str, Any]:
    vertices = 0
    faces = 0
    bounds: list[list[float]] | None = None
    with path.open("r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if line.startswith("v "):
                parts = line.split()
                if len(parts) >= 4:
                    xyz = (float(parts[1]), float(parts[2]), float(parts[3]))
                    bounds = update_bounds(bounds, xyz)
                vertices += 1
            elif line.startswith("f "):
                faces += 1
    return {
        "path": str(path),
        "type": "obj",
        "file_bytes": path.stat().st_size,
        "vertices": vertices,
        "faces": faces,
        "bbox": bounds,
    }


def read_ply_header(path: Path) -> tuple[list[str], int]:
    header: list[str] = []
    offset = 0
    with path.open("rb") as handle:
        for raw in handle:
            offset += len(raw)
            line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
            header.append(line)
            if line == "end_header":
                return header, offset
    raise ValueError(f"{path} does not contain a complete PLY header")


def ply_metrics(path: Path) -> dict[str, Any]:
    header, header_bytes = read_ply_header(path)
    fmt = "unknown"
    vertices = 0
    faces = 0
    vertex_properties: list[str] = []
    in_vertex = False
    for line in header:
        parts = line.split()
        if len(parts) >= 3 and parts[0] == "format":
            fmt = parts[1]
        elif len(parts) == 3 and parts[:2] == ["element", "vertex"]:
            vertices = int(parts[2])
            in_vertex = True
        elif len(parts) == 3 and parts[:2] == ["element", "face"]:
            faces = int(parts[2])
            in_vertex = False
        elif in_vertex and len(parts) == 3 and parts[0] == "property":
            vertex_properties.append(parts[2])

    bounds: list[list[float]] | None = None
    if fmt == "ascii" and {"x", "y", "z"}.issubset(vertex_properties):
        x_idx = vertex_properties.index("x")
        y_idx = vertex_properties.index("y")
        z_idx = vertex_properties.index("z")
        with path.open("r", encoding="utf-8", errors="replace") as handle:
            handle.seek(header_bytes)
            for _ in range(vertices):
                parts = handle.readline().split()
                if len(parts) > max(x_idx, y_idx, z_idx):
                    xyz = (float(parts[x_idx]), float(parts[y_idx]), float(parts[z_idx]))
                    bounds = update_bounds(bounds, xyz)

    return {
        "path": str(path),
        "type": "ply",
        "format": fmt,
        "file_bytes": path.stat().st_size,
        "vertices": vertices,
        "faces": faces,
        "bbox": bounds,
    }


def metrics_for(path: Path) -> dict[str, Any]:
    suffix = path.suffix.lower()
    if suffix == ".obj":
        return obj_metrics(path)
    if suffix == ".ply":
        return ply_metrics(path)
    raise ValueError(f"Unsupported mesh extension: {path}")


def print_markdown(rows: list[dict[str, Any]]) -> None:
    print("| Path | Type | Vertices | Faces | File bytes | BBox |")
    print("| --- | --- | ---: | ---: | ---: | --- |")
    for row in rows:
        bbox = "" if row.get("bbox") is None else json.dumps(row["bbox"])
        print(f"| `{row['path']}` | {row['type']} | {row['vertices']} | {row['faces']} | {row['file_bytes']} | `{bbox}` |")


def main() -> None:
    args = parse_args()
    rows = [metrics_for(path) for path in expand_paths(args.paths) if path.exists()]
    if args.markdown:
        print_markdown(rows)
    else:
        print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
